# Region source sheets (MJ's layered pixel-art sheets) -> game layers at art resolution.
# Each sheet is 2x2 panels: far vista | mid architecture / material kit | foreground framing.
# The game renders at 480x270 art pixels; the sheets were drawn for 960x540 (54 px per metre),
# so play-depth panels are halved and re-quantised to a per-region palette, which turns the soft
# generated "pixel art" into a clean pixel grid that matches the hand-built sprites.
import json, os, sys
import numpy as np
from PIL import Image

SRC = os.environ.get('BC_SRC', '/home/user/bc_src/regions')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))


def load_sheet(rid):
    im = Image.open(os.path.join(SRC, rid, 'source_sheet.png')).convert('RGB')
    return im


def split(im, inset=5):
    W, H = im.size
    mx, my = W // 2, H // 2
    return {
        'far': im.crop((inset, inset, mx - inset, my - inset)),
        'mid': im.crop((mx + inset, inset, W - inset, my - inset)),
        'mat': im.crop((inset, my + inset, mx - inset, H - inset)),
        'fg': im.crop((mx + inset, my + inset, W - inset, H - inset)),
    }


def bg_color(fg_panel):
    a = np.asarray(fg_panel).reshape(-1, 3)
    # the empty centre of the foreground panel is the key colour
    w, h = fg_panel.size
    c = np.asarray(fg_panel.crop((w // 3, h // 3, 2 * w // 3, 2 * h // 3))).reshape(-1, 3)
    q = (c // 4).astype(np.int32)
    key = q[:, 0] * 4096 + q[:, 1] * 64 + q[:, 2]
    vals, cnt = np.unique(key, return_counts=True)
    k = vals[cnt.argmax()]
    sel = c[key == k]
    return sel.mean(axis=0)


def key_alpha(panel, bg, tight=18, loose=34, open_px=5):
    """alpha mask: background-coloured pixels connected to clear background become transparent.
    A morphological opening first cuts thin dark lines (mortar, rope gaps) away from the
    background so they stay opaque."""
    from scipy import ndimage
    a = np.asarray(panel).astype(np.float32)
    d = np.sqrt(((a - bg) ** 2).sum(axis=2))
    hard = d < tight
    soft = d < loose
    st = np.ones((open_px, open_px), bool)
    soft_o = ndimage.binary_opening(soft, structure=st)
    lab, n = ndimage.label(soft_o)
    keep = np.zeros(n + 1, bool)
    keep[np.unique(lab[hard & soft_o])] = True
    keep[0] = False
    clear = keep[lab]
    # grow back to the object edges, only through soft pixels
    clear = ndimage.binary_dilation(clear, iterations=2) & soft
    return ~clear


def sky_clear(panel, tol=40, smooth=7):
    """painted sky in a mid panel: smooth pixels close to the top rows' dominant colour,
    connected to the top edge (architecture touching the top edge is textured, so it stays)"""
    from scipy import ndimage
    if tol is True:
        tol = 40
    if isinstance(tol, (tuple, list)):
        tol, smooth = tol
    a = np.asarray(panel).astype(np.float32)
    top = a[:2].reshape(-1, 3)
    q = (top // 12).astype(np.int32)
    k = q[:, 0] * 10000 + q[:, 1] * 100 + q[:, 2]
    vals, cnt = np.unique(k, return_counts=True)
    ref = top[k == vals[cnt.argmax()]].mean(0)
    samp = top[np.sqrt(((top - ref) ** 2).sum(-1)) < 28][::3]
    d = np.full(a.shape[:2], 1e9, np.float32)
    for c in samp:
        d = np.minimum(d, np.sqrt(((a - c) ** 2).sum(-1)))
    mu = ndimage.uniform_filter(a, size=(3, 3, 1))
    var = ndimage.uniform_filter(a * a, size=(3, 3, 1)) - mu * mu
    lstd = np.sqrt(np.clip(var, 0, None)).mean(-1)
    cand = (d < tol) & (lstd < smooth)
    cand = ndimage.binary_opening(cand, structure=np.ones((3, 3), bool))
    lab, n = ndimage.label(cand)
    keep = np.zeros(n + 1, bool)
    keep[np.unique(lab[:3])] = True
    keep[0] = False
    clear = keep[lab]
    # close small holes (cloud speckle) inside the cleared sky, then grow 1 px into soft edges
    clear = ndimage.binary_closing(clear, structure=np.ones((5, 5), bool)) & (d < tol * 1.2)
    return ndimage.binary_dilation(clear, iterations=1) & (d < tol * 1.3)


def palette_of(img_rgb, mask=None, n=48, seed=1):
    a = np.asarray(img_rgb).reshape(-1, 3).astype(np.float32)
    if mask is not None:
        a = a[mask.reshape(-1)]
    rng = np.random.default_rng(seed)
    if len(a) > 60000:
        a = a[rng.choice(len(a), 60000, replace=False)]
    # k-means in a roughly perceptual space
    w = np.array([0.30, 0.59, 0.11]) ** 0.5
    x = a * w
    c = x[rng.choice(len(x), n, replace=False)]
    for _ in range(18):
        d = ((x[:, None, :] - c[None]) ** 2).sum(-1)
        l = d.argmin(1)
        for k in range(n):
            s = x[l == k]
            if len(s):
                c[k] = s.mean(0)
    return np.clip(c / w, 0, 255)


def quantize(img_rgb, pal):
    a = np.asarray(img_rgb).astype(np.float32)
    h, w, _ = a.shape
    wgt = np.array([0.30, 0.59, 0.11]) ** 0.5
    x = (a * wgt).reshape(-1, 3)
    p = pal * wgt
    out = np.empty((x.shape[0],), np.int32)
    for i in range(0, len(x), 65536):
        d = ((x[i:i + 65536, None, :] - p[None]) ** 2).sum(-1)
        out[i:i + 65536] = d.argmin(1)
    return pal[out].reshape(h, w, 3).round().astype(np.uint8)


def downscale(img, scale, alpha=None):
    w, h = img.size
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    if alpha is None:
        return img.resize((nw, nh), Image.LANCZOS), None
    rgba = np.dstack([np.asarray(img), (alpha * 255).astype(np.uint8)])
    # premultiplied resize so key colour does not bleed into edges
    pm = rgba.astype(np.float32)
    pm[..., :3] *= pm[..., 3:4] / 255
    big = Image.fromarray(pm.clip(0, 255).astype(np.uint8), 'RGBA')
    sm = np.asarray(big.resize((nw, nh), Image.BOX)).astype(np.float32)
    al = sm[..., 3]
    rgb = sm[..., :3] / np.maximum(al[..., None], 1) * 255
    return Image.fromarray(rgb.clip(0, 255).astype(np.uint8), 'RGB'), al > 140


# ---------------------------------------------------------------- export for the game
# Regenerate:  python3 tools/art/regions.py export all      (or: export K-CIT K-PAL ...)
# Writes assets/regions/<ID>/{far,mid,face,cap,plat,kit}.png (8-bit palette PNGs), kit.json
# (Phaser JSON-hash atlas, frame names = kit piece names) and region.json; review images
# (mock_<ID>.png: 480x270 scene x2, kit_<ID>.png / kit1_<ID>.png: labelled kit contact sheets)
# and a panel cache go to $BC_WORK (default /tmp/regions_work).
# Helpers: review ID (gridded panels + tiling-crop candidates), find ID face|cap|plat x y w h
# (best tiling crops inside a sub-rect of the mat panel), mock ID.
#
# CFG[rid] keys (all rects are (x, y, w, h) in the scaled panel's coordinates, art px):
#   face  pattern texture for solid tiles (tiles both ways; edges on mortar lines)
#   cap   strip along walkable tops (2 px lip above the surface), wraps horizontally at its width
#   plat  one-way platform beam; terrain.js draws 16 px slices at (x*16) % (w-16), so a width of
#         16k+16 whose column 16k repeats column 0 tiles without seams
#   kit   {name: (panel, x, y, w, h[, scale])}, panel in mat / fg / mid; kit_scale {panel: s}
#         re-cuts mat/fg pieces from the full-resolution sheet at scale s (the foreground panels
#         are drawn larger than the play layer, so props are brought to the hero's scale:
#         48 px hero, ~25 px per metre, barrels ~25-30 px, doors ~60 px)
#   far_scale / mid_scale / mat_scale / fg_scale  panel resampling (default 0.8 / 0.5 / 0.5 / 0.5)
#   key=(tight, loose, open_px)  key-colour flood fill thresholds; nokey=('mat',) keeps a panel
#         unkeyed for the tiling crops when its dark masonry is close to the key colour
#   mid_sky=(tol, smooth)  also clears a painted sky connected to the mid panel's top edge
#   fog, haze_far, haze_mid, desat_far, desat_mid  far/mid grading: desaturate, then mix toward
#         fog. Daylight K-* regions haze toward a pale sky; the dark regions (E-*, R-*, H-*,
#         B-TOM, B-MKT) grade toward a deep colour so the play layer and characters keep contrast
#   sky / deep  default to the graded far image's top rows / the face's darkest tones
#   mid   True (auto wrap seam), (x0, x1) (manual sub-range that wraps), False (no tiling strip;
#         region.json gets "mid": false and mid.png is a 1x1 transparent placeholder)
#   mock_kit  kit pieces stood on the floor of the mock scene
DEF = dict(far_scale=0.8, mid_scale=0.5, mat_scale=0.5, fg_scale=0.5, colors=56, inset=5, mid_sky=False,
           key=(18, 34, 5), nokey=(),
           haze_far=0.45, haze_mid=0.35, desat_far=0.0, desat_mid=0.0, mid=True, dark=False)

CFG = {
    'K-CIT': dict(name='Dawn City', face=(8, 118, 64, 52), cap=(16, 222, 62, 8), plat=(14, 178, 80, 6),
                  fog=(206, 220, 232), haze_far=0.40, haze_mid=0.55, mid_sky=40,
                  kit_scale={'fg': 0.27},
                  kit={'window_shutter': ('mat', 126, 40, 46, 46), 'arch_windows': ('mat', 212, 12, 96, 84),
                       'carved_balustrade': ('mat', 176, 100, 132, 38), 'arcade_wall': ('mat', 166, 138, 142, 46),
                       'fence_cross': ('mat', 0, 180, 128, 48), 'ring_door': ('mat', 236, 184, 72, 40),
                       'water_spout': ('mat', 80, 268, 36, 40),
                       'lantern': ('fg', 59, 72, 17, 33), 'banner_blue': ('fg', 18, 50, 30, 62),
                       'bracket_beam': ('fg', 0, 0, 90, 50), 'barrel': ('fg', 8, 210, 40, 60),
                       'wheat_basket': ('fg', 48, 222, 48, 56), 'balcony_flowers': ('fg', 220, 20, 88, 80),
                       'awning': ('fg', 228, 98, 80, 40), 'herb_bundles': ('fg', 244, 118, 48, 60),
                       'rope_bollards': ('fg', 198, 226, 66, 52), 'crate_stack': ('fg', 262, 232, 46, 60),
                       'bell_tower': ('mid', 8, 0, 64, 170), 'bread_ovens': ('mid', 20, 180, 92, 80),
                       'waterwheel': ('mid', 200, 180, 108, 100), 'market_awnings': ('mid', 88, 140, 150, 40)},
                  mock_kit=('barrel', 'wheat_basket', 'crate_stack')),
    'K-PAL': dict(name='Dawn Palace', face=(2, 250, 80, 32), cap=(10, 216, 120, 10), plat=(188, 115, 80, 6),
                  fog=(214, 222, 236), haze_far=0.40, haze_mid=0.50,
                  kit_scale={'fg': 0.27},
                  kit={'gothic_window': ('mat', 228, 10, 60, 78), 'sun_relief': ('mat', 86, 56, 52, 52),
                       'leaf_relief': ('mat', 186, 56, 40, 56), 'pilaster_relief': ('mat', 0, 118, 32, 112),
                       'arched_niche': ('mat', 34, 40, 52, 70), 'library_door': ('mat', 130, 112, 50, 46),
                       'bookshelf': ('mat', 184, 116, 56, 74), 'wood_stair': ('mat', 180, 180, 80, 70),
                       'brass_lantern': ('mat', 254, 166, 26, 40), 'dumbwaiter_cage': ('mat', 256, 110, 52, 136),
                       'balustrade': ('mat', 0, 216, 190, 34),
                       'armillary_desk': ('fg', 18, 190, 70, 112), 'flower_urn': ('fg', 236, 180, 72, 70),
                       'balustrade_end': ('fg', 196, 232, 112, 64), 'banner_sun': ('fg', 262, 0, 34, 92),
                       'ivy_pillar': ('fg', 0, 0, 30, 220),
                       'hero_relief': ('mid', 36, 40, 90, 100), 'tall_windows': ('mid', 120, 50, 150, 80),
                       'chain_hoist': ('mid', 250, 40, 58, 210), 'banner_mid': ('mid', 0, 40, 34, 90)},
                  mock_kit=('flower_urn', 'brass_lantern')),
    'K-FOR': dict(name='Red Furnace Keep', face=(6, 60, 48, 32), cap=(135, 257, 110, 7), plat=(153, 21, 80, 6),
                  fog=(196, 200, 210), haze_far=0.42, haze_mid=0.48,
                  kit_scale={'fg': 0.33},
                  kit={'crenel_wall': ('mat', 0, 0, 140, 50), 'fan_window': ('mat', 20, 100, 72, 50),
                       'iron_grate': ('mat', 18, 166, 72, 88), 'stone_pillar': ('mat', 106, 58, 40, 200),
                       'arch_doorway': ('mat', 140, 114, 100, 142), 'hammer_pillar': ('mat', 228, 92, 44, 164),
                       'banner_tattered': ('mat', 270, 110, 34, 66), 'pipe_elbow': ('mat', 148, 226, 82, 30),
                       'barrel': ('mat', 268, 220, 32, 36), 'timber_truss': ('mat', 150, 20, 150, 82),
                       'gantry_left': ('fg', 0, 4, 96, 304), 'chain_hook': ('fg', 60, 4, 30, 82),
                       'lantern': ('fg', 24, 110, 28, 54), 'tool_crate': ('fg', 18, 218, 54, 72),
                       'keg': ('fg', 66, 258, 26, 32), 'pipe_bracket': ('fg', 214, 2, 94, 62),
                       'banner_hanging': ('fg', 234, 64, 42, 86), 'ore_cart': ('fg', 208, 226, 74, 64),
                       'lamp_bracket': ('fg', 250, 128, 54, 62),
                       'giant_bellows': ('mid', 34, 38, 152, 92), 'valve_wheels': ('mid', 134, 98, 102, 52),
                       'furnace_window': ('mid', 186, 178, 62, 92), 'banner_arch': ('mid', 116, 172, 56, 64)},
                  mock_kit=('ore_cart', 'keg')),
    'K-MIN': dict(name='Blackvein Mine', key=(7, 16, 5), nokey=('mat',), face=(72, 248, 48, 52), cap=(6, 220, 70, 8),
                  plat=(209, 172, 80, 7), fog=(150, 160, 174), haze_far=0.35, haze_mid=0.40, desat_mid=0.2,
                  kit={'timber_post': ('mat', 160, 0, 40, 308), 'iron_grate': ('mat', 196, 176, 112, 90),
                       'crystal_cluster': ('mat', 16, 16, 34, 34), 'timber_brace': ('mat', 196, 18, 112, 112),
                       'stone_wall': ('mat', 0, 222, 132, 86), 'crystals_b': ('mat', 126, 176, 30, 30),
                       'beam_corner': ('fg', 0, 0, 137, 79), 'chain_swag': ('fg', 105, 0, 91, 41),
                       'chain_frame': ('fg', 211, 0, 97, 148), 'rock_post_right': ('fg', 180, 143, 128, 165),
                       'rope_post_rocks': ('fg', 0, 184, 122, 124),
                       'vent_tower': ('mid', 62, 50, 60, 104), 'vent_tower2': ('mid', 138, 50, 60, 104), 'pipe_run': ('mid', 0, 8, 182, 62),
                       'hoist_frame': ('mid', 232, 0, 76, 250), 'mine_carts': ('mid', 94, 250, 80, 30)},
                  mock_kit=('crystal_cluster',)),
    'K-MON': dict(name='Bell Monastery', face=(12, 186, 64, 36), cap=(27, 92, 56, 8), plat=(198, 157, 64, 6),
                  fog=(212, 222, 232), haze_far=0.40, haze_mid=0.48, mid_sky=(44, 16),
                  kit_scale={'fg': 0.33},
                  kit={'rose_window': ('mat', 176, 14, 56, 100), 'colonnade': ('mat', 0, 98, 132, 56),
                       'small_arcade': ('mat', 60, 8, 64, 34), 'carved_panels': ('mat', 132, 150, 64, 66),
                       'balustrade': ('mat', 190, 204, 72, 48), 'banner_wheat': ('mat', 262, 154, 44, 90),
                       'bell_ropes': ('mat', 252, 28, 56, 124), 'timber_bracket': ('mat', 192, 112, 80, 54),
                       'cliff_rock': ('mat', 0, 240, 270, 66),
                       'flower_vine': ('fg', 0, 0, 124, 232), 'stone_lantern': ('fg', 24, 214, 38, 66),
                       'low_balustrade': ('fg', 24, 266, 110, 40), 'hanging_lantern': ('fg', 168, 0, 140, 160),
                       'urn': ('fg', 246, 226, 56, 54), 'candles': ('fg', 216, 244, 44, 32),
                       'great_bell': ('mid', 100, 24, 66, 74), 'small_bell': ('mid', 20, 92, 40, 46),
                       'counterweights': ('mid', 236, 2, 64, 150), 'pennant': ('mid', 10, 204, 28, 58)},
                  mock_kit=('urn', 'stone_lantern')),
    'B-VER': dict(name='Mirror Threshold', face=(196, 270, 64, 32), cap=(196, 268, 62, 8), plat=(108, 200, 64, 6),
                  fog=(196, 192, 214), haze_far=0.40, haze_mid=0.45, desat_mid=0.1, mid_sky=(40, 20),
                  kit_scale={'fg': 0.35},
                  kit={'gothic_pillar': ('mat', 6, 0, 50, 170), 'name_tablets': ('mat', 64, 74, 120, 76),
                       'survey_dial': ('mat', 186, 84, 62, 62), 'mirror_slab': ('mat', 250, 76, 58, 130),
                       'balustrade_arches': ('mat', 56, 156, 136, 36), 'chain_ring': ('mat', 228, 208, 24, 62),
                       'small_arcade': ('mat', 248, 224, 60, 44), 'iron_beam': ('mat', 18, 204, 220, 18),
                       'arch_frame': ('fg', 0, 0, 112, 190), 'hanging_lantern': ('fg', 50, 10, 36, 100),
                       'torn_banners': ('fg', 204, 10, 74, 160), 'ring_dial': ('fg', 268, 80, 40, 72),
                       'cross_post': ('fg', 8, 168, 44, 84), 'mirror_shard': ('fg', 38, 222, 38, 60),
                       'armillary_pedestal': ('fg', 224, 196, 64, 110), 'low_balustrade': ('fg', 158, 256, 70, 42),
                       'hanging_lamp': ('mid', 50, 28, 36, 80), 'armillary_tower': ('mid', 172, 0, 92, 226),
                       'mirror_slab_mid': ('mid', 134, 52, 40, 100)},
                  mock_kit=('mirror_shard', 'cross_post')),
    'B-MKT': dict(name='Overlapped Smuggler Market', key=(7, 16, 5), nokey=('mat',), dark=True,
                  face=(112, 4, 64, 32), cap=(131, 232, 90, 8), plat=(133, 166, 64, 6),
                  fog=(30, 28, 46), haze_far=0.50, haze_mid=0.45, desat_far=0.25, desat_mid=0.25,
                  kit_scale={'fg': 0.32, 'mat': 0.36},
                  kit={'arch_window': ('mat', 0, 92, 62, 64), 'relief_arch_panel': ('mat', 120, 58, 80, 36),
                       'indigo_cloths': ('mat', 100, 164, 112, 50), 'hanging_rug': ('mat', 58, 148, 40, 70),
                       'door_rings': ('mat', 2, 194, 46, 44), 'barrel': ('mat', 230, 198, 34, 42),
                       'crate_stack': ('mat', 260, 178, 48, 60), 'crates': ('mat', 58, 198, 82, 40),
                       'wicker_lattice': ('mat', 174, 212, 54, 28), 'sewer_arch': ('mat', 0, 246, 72, 60),
                       'drain_spout': ('mat', 190, 246, 50, 60),
                       'pillar_lantern': ('fg', 4, 0, 39, 129), 'cargo_net': ('fg', 40, 26, 50, 52),
                       'small_lantern': ('fg', 22, 54, 12, 37), 'hoist_basket': ('fg', 196, 38, 62, 54),
                       'canopy_arch': ('fg', 228, 0, 82, 200), 'post_lantern_cloth': ('fg', 0, 153, 106, 151),
                       'barrel_fg': ('fg', 250, 234, 42, 54), 'clay_pot': ('fg', 208, 248, 38, 42),
                       'crate_fg': ('fg', 178, 258, 36, 40), 'street_lamp': ('fg', 204, 178, 46, 74),
                       'hoist_crate': ('mid', 178, 40, 52, 58), 'crane_frame': ('mid', 222, 16, 88, 204)},
                  mock_kit=('barrel_fg', 'clay_pot')),
    'E-SALT': dict(name='Saltwind Remnant', dark=True, key=(12, 24, 5),
                   face=(108, 260, 92, 40), cap=(107, 253, 90, 7), plat=(221, 127, 80, 6),
                   fog=(18, 26, 38), haze_far=0.50, haze_mid=0.36, desat_far=0.3, desat_mid=0.2,
                   kit_scale={'fg': 0.3},
                  kit={'salt_arcade': ('mat', 100, 18, 172, 64), 'banner_salt': ('mat', 96, 18, 40, 92),
                        'chain_swag': ('mat', 60, 168, 72, 62), 'iron_ring': ('mat', 268, 194, 32, 40),
                        'braced_timber': ('mat', 6, 136, 58, 110), 'salt_ledge': ('mat', 0, 94, 308, 32),
                        'gallows_beam': ('fg', 0, 0, 100, 150), 'tattered_banner': ('fg', 18, 70, 40, 84),
                        'hanging_lantern': ('fg', 208, 38, 44, 84), 'chain_frame': ('fg', 200, 0, 108, 150),
                        'barrel': ('fg', 18, 206, 44, 52), 'crates': ('fg', 58, 222, 54, 74),
                        'bollard_rope': ('fg', 104, 246, 64, 54), 'cage_trap': ('fg', 198, 234, 54, 66),
                        'salt_post': ('fg', 248, 168, 60, 132),
                        'hanging_cage': ('mid', 154, 94, 48, 60), 'water_wheel': ('mid', 236, 40, 72, 112),
                        'ruined_arch': ('mid', 0, 30, 140, 112)},
                   mock_kit=('barrel', 'cage_trap')),
    'E-ASH': dict(name='Ashen Citadel', dark=True, key=(7, 16, 5),
                  face=(144, 216, 48, 32), cap=(117, 205, 72, 8), plat=(114, 147, 80, 6),
                  fog=(24, 24, 32), haze_far=0.50, haze_mid=0.42, desat_far=0.35, desat_mid=0.3,
                  kit_scale={'fg': 0.4},
                  kit={'banner_arches': ('mat', 38, 66, 130, 92), 'heraldic_relief': ('mat', 228, 56, 76, 76),
                       'crenellations': ('mat', 0, 0, 310, 42), 'timber_xbrace': ('mat', 108, 144, 112, 58),
                       'iron_bars': ('mat', 218, 138, 92, 64), 'low_arcade': ('mat', 0, 254, 180, 52),
                       'arch_chains': ('fg', 0, 0, 100, 80), 'torn_banner': ('fg', 18, 60, 38, 100),
                       'chain_ring': ('fg', 58, 8, 24, 62), 'gibbet_cage': ('fg', 241, 44, 23, 59),
                       'gallows_right': ('fg', 220, 20, 90, 124), 'barrel': ('fg', 166, 248, 34, 46),
                       'spear_rack': ('fg', 198, 222, 42, 74), 'crate_stack': ('fg', 228, 226, 64, 72),
                       'pennant_pole': ('fg', 228, 166, 32, 64), 'rubble': ('fg', 0, 228, 72, 72),
                       'cannon': ('mid', 248, 60, 58, 30), 'cannon_low': ('mid', 246, 156, 60, 32),
                       'siege_elevator': ('mid', 124, 2, 86, 184)},
                  mock_kit=('barrel', 'spear_rack')),
    'E-PAL': dict(name='Karden Mirror Palace', dark=True, key=(7, 16, 5),
                  face=(30, 258, 64, 32), cap=(183, 160, 66, 7), plat=(217, 168, 64, 6),
                  fog=(24, 20, 36), haze_far=0.50, haze_mid=0.45, desat_far=0.3, desat_mid=0.25,
                  kit_scale={'fg': 0.35},
                  kit={'king_relief': ('mat', 58, 70, 126, 102), 'gold_panel': ('mat', 186, 76, 70, 88),
                       'leaf_panel': ('mat', 254, 76, 52, 88), 'fluted_pillar': ('mat', 0, 72, 46, 102),
                       'arcade_frieze': ('mat', 0, 22, 306, 44), 'balustrade': ('mat', 0, 166, 100, 48),
                       'quatrefoil_frieze': ('mat', 204, 164, 100, 38), 'banner_gold': ('mat', 106, 202, 48, 100),
                       'pilaster': ('mat', 216, 204, 46, 106),
                       'arch_drapes': ('fg', 0, 0, 133, 161), 'mirror_pendant': ('fg', 66, 36, 34, 70),
                       'mirror_column': ('fg', 248, 36, 59, 230), 'candelabra': ('fg', 250, 182, 36, 106),
                       'urn': ('fg', 238, 248, 20, 38), 'broken_arch': ('fg', 178, 0, 129, 72),
                       'shattered_slab': ('fg', 0, 186, 62, 114),
                       'mirror_core': ('mid', 208, 0, 84, 204), 'queen_relief': ('mid', 114, 144, 66, 94),
                       'hanging_mirror': ('mid', 75, 0, 13, 84)},
                  mock_kit=('urn', 'candelabra')),
    'K-LAK': dict(name='Salt Lake Landing', face=(104, 42, 56, 44), cap=(186, 84, 74, 7), plat=(183, 228, 96, 6),
                  fog=(222, 234, 238), haze_far=0.38, haze_mid=0.42, mid_sky=(40, 12),
                  kit_scale={'fg': 0.35},
                  kit={'arch_pair': ('mat', 170, 8, 132, 88), 'frieze_panel': ('mat', 70, 8, 100, 34),
                       'timber_panel': ('mat', 118, 94, 68, 66), 'xbrace_panel': ('mat', 186, 94, 60, 66),
                       'shutter_panel': ('mat', 246, 94, 62, 66), 'iron_grate': ('mat', 248, 158, 58, 58),
                       'mooring_ring': ('mat', 188, 208, 44, 30), 'plank_door': ('mat', 68, 164, 84, 72),
                       'pier_piles': ('mat', 110, 250, 198, 58),
                       'beam_banner': ('fg', 0, 0, 84, 120), 'lantern': ('fg', 57, 38, 20, 34),
                       'sail_canopy': ('fg', 170, 0, 112, 110), 'mooring_post': ('fg', 268, 0, 40, 300),
                       'glass_float': ('fg', 250, 100, 40, 52), 'reeds': ('fg', 0, 186, 72, 120),
                       'bollard_rope': ('fg', 58, 240, 44, 62), 'salt_basket': ('fg', 198, 246, 48, 56),
                       'crate_stack': ('fg', 244, 228, 64, 70),
                       'watchtower': ('mid', 128, 0, 90, 220), 'crane_net': ('mid', 232, 46, 76, 106),
                       'boathouse': ('mid', 0, 140, 92, 86)},
                  mock_kit=('salt_basket', 'bollard_rope')),
    'K-CAN': dict(name='Edra Canals', dark=True, key=(10, 20, 5), face=(0, 122, 48, 32), cap=(207, 148, 92, 8),
                  plat=(19, 204, 64, 7), fog=(26, 42, 48), haze_far=0.42, haze_mid=0.36, desat_mid=0.15,
                  kit_scale={'fg': 0.3},
                  kit={'stone_arch': ('mat', 0, 26, 84, 110), 'quatrefoil_panel': ('mat', 172, 58, 56, 46),
                       'arch_windows': ('mat', 222, 24, 84, 62), 'low_arcade': ('mat', 176, 150, 130, 46),
                       'timber_xbrace': ('mat', 84, 196, 70, 54), 'ladder': ('mat', 148, 196, 34, 56),
                       'sluice_grate': ('mat', 186, 196, 56, 56), 'plank_door': ('mat', 12, 208, 68, 44),
                       'timber_frame': ('mat', 240, 196, 66, 56),
                       'vine_arch': ('fg', 0, 0, 100, 200), 'iron_ring': ('fg', 8, 158, 30, 44),
                       'pulley_lantern': ('fg', 236, 38, 70, 134), 'barrel': ('fg', 18, 208, 40, 50),
                       'rope_coil': ('fg', 40, 248, 32, 56), 'crate': ('fg', 56, 234, 26, 26),
                       'bollard': ('fg', 188, 234, 34, 44), 'sacks_crate': ('fg', 218, 208, 74, 64),
                       'waterwheel': ('mid', 216, 116, 90, 150), 'pipe_valve': ('mid', 12, 32, 76, 190),
                       'lantern_mid': ('mid', 62, 46, 28, 34)},
                  mock_kit=('barrel', 'sacks_crate')),
    'H-CORE': dict(name='Three Crowns Chalice Hall', dark=True, key=(5, 12, 3), nokey=('mat',),
                   face=(34, 160, 48, 32), cap=(144, 176, 102, 7), plat=(205, 250, 80, 6),
                   fog=(14, 18, 30), haze_far=0.50, haze_mid=0.40, desat_far=0.25, desat_mid=0.2,
                   kit_scale={'fg': 0.35},
                  kit={'crown_banner': ('mat', 28, 58, 54, 104), 'three_kings_relief': ('mat', 82, 60, 80, 90),
                        'gothic_window': ('mat', 160, 62, 44, 86), 'marble_column': ('mat', 228, 58, 54, 96),
                        'gold_column': ('mat', 268, 16, 40, 136), 'crown_frieze': ('mat', 94, 150, 214, 24),
                        'arcade': ('mat', 94, 174, 144, 44), 'gold_conduits': ('mat', 218, 188, 90, 114),
                        'low_arcade': ('mat', 94, 248, 124, 58), 'white_pillar': ('mat', 194, 0, 34, 152),
                        'arch_banner': ('fg', 0, 0, 91, 158), 'hanging_lamp': ('fg', 54, 8, 28, 84),
                        'lamp_right': ('fg', 224, 30, 32, 74), 'crystal_lamp_post': ('fg', 2, 218, 34, 76),
                        'balustrade': ('fg', 2, 246, 96, 50), 'chalice_urn': ('fg', 248, 228, 54, 64),
                        'small_urns': ('fg', 214, 252, 50, 42), 'gold_pipe': ('fg', 268, 178, 40, 114),
                        'banner_right': ('fg', 266, 56, 42, 112),
                        'gear_wheel': ('mid', 146, 148, 50, 54), 'crystal_candle': ('mid', 2, 176, 26, 42)},
                   mock_kit=('chalice_urn', 'crystal_lamp_post')),
    'B-TOM': dict(name='Inheritance Ossuary', dark=True, key=(7, 16, 5), mat_scale=0.3, fg_scale=0.35,
                  face=(76, 92, 60, 32), cap=(24, 76, 82, 9), plat=(194, 58, 64, 7),
                  fog=(22, 18, 30), haze_far=0.50, haze_mid=0.40, desat_far=0.25, desat_mid=0.2,
                  kit={'arched_niches': ('mat', 0, 18, 104, 56), 'laurel_relief': ('mat', 104, 14, 52, 64),
                       'iron_gate': ('mat', 154, 0, 50, 130), 'glass_plates': ('mat', 206, 0, 57, 60),
                       'balustrade_arches': ('mat', 196, 56, 67, 26), 'low_arcade': ('mat', 196, 80, 67, 50),
                       'arch_pillar': ('fg', 0, 0, 90, 152), 'banner_star': ('fg', 30, 58, 32, 72),
                       'lantern': ('fg', 50, 10, 24, 44), 'helmet_sarcophagus': ('fg', 28, 108, 74, 44),
                       'scales': ('fg', 208, 104, 34, 38), 'armillary': ('fg', 234, 94, 44, 58),
                       'glass_plate_frame': ('fg', 260, 38, 47, 114), 'torn_banner': ('fg', 238, 0, 44, 52),
                       'pulley_weights': ('mid', 54, 0, 64, 136), 'bookshelf': ('mid', 146, 28, 34, 114),
                       'armor_niches': ('mid', 210, 30, 74, 108), 'sarcophagus': ('mid', 214, 136, 60, 38),
                       'hanging_scales': ('mid', 372, 0, 46, 60), 'glass_plates_mid': ('mid', 336, 76, 82, 78)},
                  mock_kit=('helmet_sarcophagus', 'scales')),
    'E-CIT': dict(name='Buried Old Capital', dark=True, key=(10, 20, 5),
                  face=(154, 236, 72, 48), cap=(111, 159, 64, 8), plat=(5, 211, 96, 7),
                  fog=(14, 22, 32), haze_far=0.50, haze_mid=0.38, desat_far=0.25, desat_mid=0.2,
                  kit_scale={'fg': 0.3, 'mat': 0.36},
                  kit={'relief_frieze': ('mat', 0, 8, 190, 54), 'ornate_door': ('mat', 182, 80, 60, 84),
                       'carved_pillar': ('mat', 186, 0, 56, 80), 'roof_tile_wall': ('mat', 246, 20, 62, 140),
                       'timber_brace': ('mat', 0, 150, 84, 62), 'arcade': ('mat', 98, 168, 132, 48),
                       'pillar_frame': ('fg', 0, 0, 80, 290), 'chain_weights': ('fg', 29, 30, 20, 68),
                       'round_lantern': ('fg', 50, 38, 38, 56), 'banner': ('fg', 20, 128, 42, 104),
                       'banners_right': ('fg', 234, 0, 74, 99), 'water_urn': ('fg', 18, 218, 54, 64),
                       'balustrade': ('fg', 188, 208, 84, 62), 'street_lamp': ('fg', 238, 108, 62, 164),
                       'water_bell_scales': ('mid', 88, 70, 96, 150), 'rising_water': ('mid', 170, 0, 34, 260),
                       'wall_lantern': ('mid', 6, 170, 22, 42)},
                  mock_kit=('water_urn',)),
    'H-ARK': dict(name='Preservation Archive', dark=True, key=(10, 20, 5),
                  face=(92, 248, 64, 32), cap=(35, 240, 70, 9), plat=(23, 218, 80, 7),
                  fog=(20, 26, 32), haze_far=0.50, haze_mid=0.42, desat_far=0.3, desat_mid=0.25,
                  kit_scale={'fg': 0.3},
                  kit={'banner_leaf': ('mat', 8, 8, 64, 92), 'leaf_reliefs': ('mat', 86, 24, 72, 56),
                       'fluted_pilaster': ('mat', 152, 0, 46, 128), 'laurel_crown_panel': ('mat', 238, 26, 66, 98),
                       'bookshelf': ('mat', 0, 126, 110, 74), 'lattice_cabinet': ('mat', 108, 124, 50, 74),
                       'drawer_cabinet': ('mat', 156, 124, 78, 74), 'iron_cabinet': ('mat', 236, 128, 70, 66),
                       'vessel_tube': ('mat', 0, 194, 160, 44), 'iron_doors': ('mat', 158, 194, 76, 58),
                       'lattice_vent': ('mat', 232, 204, 76, 32),
                       'pillar_drape': ('fg', 0, 0, 100, 290), 'hanging_lamp': ('fg', 58, 30, 30, 74),
                       'lamp_right': ('fg', 234, 20, 36, 92), 'iv_stand': ('fg', 50, 188, 36, 94),
                       'balustrade': ('fg', 114, 248, 114, 46), 'lamp_post': ('fg', 218, 214, 34, 74),
                       'vessel_column': ('fg', 264, 98, 44, 194),
                       'preservation_vessels': ('mid', 34, 70, 130, 64), 'great_vessel': ('mid', 228, 90, 66, 116),
                       'relief_door': ('mid', 228, 206, 68, 100), 'gurney': ('mid', 44, 266, 60, 32)},
                  mock_kit=('iv_stand', 'lamp_post')),
    'H-ASH': dict(name='Capital After the Chalice', dark=True, mid_sky=(36, 14),
                  face=(22, 148, 48, 36), cap=(11, 88, 52, 7), plat=(162, 182, 112, 6),
                  fog=(24, 26, 34), haze_far=0.50, haze_mid=0.50, desat_far=0.3, desat_mid=0.3,
                  kit_scale={'fg': 0.4, 'mat': 0.35},
                  kit={'banner_fleur': ('mat', 92, 14, 40, 84), 'fleur_relief': ('mat', 162, 38, 56, 60),
                       'capital_pilaster': ('mat', 128, 0, 44, 124), 'arch_windows': ('mat', 218, 14, 90, 80),
                       'stone_arch': ('mat', 0, 192, 122, 82), 'barn_door': ('mat', 190, 180, 72, 122),
                       'shutters': ('mat', 258, 188, 50, 64), 'lattice': ('mat', 256, 250, 52, 52),
                       'frieze_arcade': ('mat', 0, 108, 130, 32),
                       'lamp_banner': ('fg', 0, 60, 70, 170), 'lantern': ('fg', 39, 74, 15, 33),
                       'balustrade_post': ('fg', 10, 218, 82, 62), 'flour_sacks': ('fg', 14, 250, 50, 40),
                       'crate': ('fg', 60, 252, 34, 40), 'barrel': ('fg', 88, 256, 30, 36),
                       'market_stall': ('fg', 214, 138, 94, 124), 'broken_arch': ('fg', 208, 0, 100, 142),
                       'statue_plinth': ('mid', 192, 16, 116, 136), 'house_front': ('mid', 0, 98, 82, 188),
                       'broken_wheel': ('mid', 244, 172, 64, 74), 'street_lamp': ('mid', 76, 170, 24, 40)},
                  mock_kit=('flour_sacks', 'barrel')),
    'H-CAN': dict(name='Silenced Return Canals', dark=True, key=(10, 20, 5),
                  face=(42, 6, 48, 32), cap=(229, 76, 58, 7), plat=(236, 127, 64, 7),
                  fog=(16, 26, 32), haze_far=0.50, haze_mid=0.40, desat_far=0.25, desat_mid=0.2,
                  kit_scale={'fg': 0.32, 'mat': 0.35},
                  kit={'fleur_relief': ('mat', 122, 12, 52, 66), 'pillar_capital': ('mat', 168, 0, 44, 92),
                       'arcade_frieze': ('mat', 118, 84, 190, 38), 'stone_arch': ('mat', 0, 88, 62, 60),
                       'iron_shutter': ('mat', 64, 124, 58, 88), 'x_panel': ('mat', 120, 124, 82, 88),
                       'plank_door': ('mat', 206, 124, 78, 88), 'mooring_ring': ('mat', 26, 212, 34, 44),
                       'iron_bars': ('mat', 218, 206, 90, 54), 'sluice_crate': ('mat', 218, 254, 64, 54),
                       'lamp_post': ('fg', 0, 0, 72, 250), 'lantern': ('fg', 38, 18, 30, 56),
                       'chain_bollard': ('fg', 28, 218, 84, 62), 'evidence_tag': ('fg', 18, 118, 34, 54),
                       'hook_crane': ('fg', 208, 0, 100, 152), 'banner_fleur': ('fg', 260, 48, 44, 104),
                       'barrels_crates': ('fg', 188, 208, 104, 74), 'quay_stones': ('fg', 0, 250, 112, 58),
                       'pressure_tank': ('mid', 78, 26, 100, 92), 'search_lamp': ('mid', 216, 2, 92, 60),
                       'sluice_gate': ('mid', 94, 160, 126, 128), 'banner_mid': ('mid', 16, 12, 40, 116)},
                  mock_kit=('barrels_crates',)),
    'R-GAT': dict(name='Fallen Grey Gate', dark=True, key=(7, 16, 5),
                  face=(54, 2, 56, 32), cap=(4, 60, 60, 8), plat=(176, 184, 64, 6),
                  fog=(16, 22, 30), haze_far=0.50, haze_mid=0.40, desat_far=0.3, desat_mid=0.25,
                  kit_scale={'fg': 0.4},
                  kit={'cracked_slab': ('mat', 144, 0, 45, 67), 'pillars': ('mat', 170, 0, 108, 68),
                       'memorial_relief': ('mat', 170, 68, 135, 67), 'thin_column': ('mat', 279, 0, 15, 68),
                       'torn_banners': ('mat', 298, 0, 81, 67), 'arch_ring': ('mat', 383, 2, 55, 93),
                       'capital_block': ('mat', 310, 72, 27, 25), 'pillar_stub': ('mat', 335, 61, 33, 36),
                       'column_short': ('mat', 369, 50, 23, 47), 'laurel_medallion': ('mat', 309, 101, 43, 39),
                       'chains': ('mat', 360, 100, 24, 60), 'arch_fragment': ('mat', 395, 100, 43, 23),
                       'mossy_wall': ('mat', 0, 134, 59, 79), 'plank_door': ('mat', 62, 133, 39, 57),
                       'plank_panel': ('mat', 103, 136, 32, 53), 'crate_x': ('mat', 168, 140, 31, 34),
                       'crate_x2': ('mat', 202, 140, 30, 34), 'crate_small': ('mat', 249, 140, 29, 26),
                       'shutter': ('mat', 283, 140, 21, 39), 'iron_portcullis': ('mat', 389, 129, 49, 56),
                       'arcade_bridge': ('mat', 169, 178, 87, 35), 'iron_crate': ('mat', 279, 183, 36, 30),
                       'ring_plate': ('mat', 359, 165, 24, 26), 'broken_arch_low': ('mat', 394, 189, 44, 24),
                       'ruin_wall_left': ('fg', 0, 32, 164, 181), 'hanging_lantern': ('fg', 18, 100, 30, 50),
                       'gallows_lantern': ('fg', 360, 8, 78, 110), 'crates': ('fg', 306, 172, 50, 42),
                       'cart_wheel': ('fg', 368, 176, 40, 38),
                       'sideways_portcullis': ('mid', 200, 70, 84, 120), 'memorial_wall': ('mid', 322, 100, 116, 90),
                       'supply_cart': ('mid', 8, 174, 52, 36)},
                  mock_kit=('crate_x', 'iron_crate')),
    'H-CIT': dict(name='Locked Down Capital', dark=True, key=(10, 20, 5),
                  face=(100, 42, 56, 32), cap=(204, 82, 52, 9), plat=(60, 130, 80, 6),
                  fog=(26, 24, 30), haze_far=0.50, haze_mid=0.42, desat_far=0.3, desat_mid=0.25,
                  kit_scale={'fg': 0.33},
                  kit={'crown_crest': ('mat', 196, 38, 76, 56), 'pilaster': ('mat', 148, 14, 36, 80),
                       'arch_windows': ('mat', 36, 96, 116, 44), 'barricade_xframe': ('mat', 0, 140, 96, 60),
                       'shutter_left': ('mat', 146, 118, 52, 72), 'shutter_right': ('mat', 196, 116, 58, 80),
                       'lattice_window': ('mat', 260, 136, 46, 56), 'cloth_drape': ('mat', 196, 196, 96, 40),
                       'beam_cloth': ('fg', 0, 0, 90, 100), 'lantern': ('fg', 56, 30, 30, 50),
                       'rope_cloth_right': ('fg', 220, 0, 87, 150), 'wheat_crate': ('fg', 10, 190, 72, 100),
                       'barrel': ('fg', 60, 240, 44, 50), 'crates_wheel': ('fg', 210, 190, 97, 100),
                       'patrol_bridge': ('mid', 120, 60, 180, 60), 'medical_tent': ('mid', 110, 210, 150, 90),
                       'bell_tower': ('mid', 228, 0, 79, 200), 'hoist_crate': ('mid', 196, 150, 80, 80)},
                  mock_kit=('barrel', 'wheat_crate')),
    'H-PAL': dict(name='Royal Guard Palace', dark=True, mid_sky=(40, 16),
                  face=(0, 228, 60, 40), cap=(97, 180, 102, 10), plat=(133, 61, 80, 6),
                  fog=(18, 22, 34), haze_far=0.50, haze_mid=0.45, desat_far=0.3, desat_mid=0.25,
                  kit_scale={'fg': 0.32},
                  kit={'crest_laurels': ('mat', 72, 16, 158, 52), 'pilaster_left': ('mat', 24, 0, 60, 190),
                       'pilaster_right': ('mat', 228, 0, 60, 190), 'balustrade_band': ('mat', 0, 184, 160, 36),
                       'drape_banner': ('fg', 0, 0, 100, 110), 'lantern_bracket': ('fg', 190, 0, 118, 140),
                       'banner_right': ('fg', 274, 56, 34, 112), 'weapon_rack': ('fg', 14, 188, 60, 100),
                       'shield': ('fg', 44, 234, 42, 54), 'crate': ('fg', 72, 254, 34, 34),
                       'barrels': ('fg', 228, 228, 74, 66), 'sacks': ('fg', 206, 258, 40, 36),
                       'portcullis_gate': ('mid', 140, 90, 104, 124), 'banner_mid': ('mid', 108, 88, 34, 92),
                       'spear_rack': ('mid', 64, 168, 64, 52), 'training_posts': ('mid', 240, 176, 68, 52),
                       'winch_frame': ('mid', 240, 58, 68, 124)},
                  mock_kit=('barrels', 'weapon_rack')),
    'R-CIT': dict(name='Remnant Dawn City', dark=True, key=(7, 16, 5),
                  face=(4, 110, 72, 32), cap=(109, 62, 78, 8), plat=(179, 225, 64, 6),
                  fog=(24, 22, 32), haze_far=0.50, haze_mid=0.40, desat_far=0.3, desat_mid=0.25,
                  kit_scale={'fg': 0.3},
                  kit={'tile_roof': ('mat', 150, 0, 90, 40), 'stone_arch': ('mat', 110, 0, 70, 62),
                       'arcade_ruin': ('mat', 0, 150, 120, 62), 'wheat_pilaster': ('mat', 110, 145, 50, 90),
                       'timber_xbrace': ('mat', 160, 140, 96, 90), 'lattice_window': ('mat', 252, 140, 52, 54),
                       'gothic_windows': ('mat', 160, 240, 80, 62), 'bread_oven': ('mat', 30, 240, 92, 62),
                       'torn_cloth': ('mat', 240, 200, 70, 62),
                       'vine_post': ('fg', 0, 0, 60, 290), 'lantern': ('fg', 34, 98, 34, 50),
                       'cloth_line': ('fg', 60, 0, 120, 70), 'broken_arch': ('fg', 190, 0, 121, 250),
                       'hanging_basket': ('fg', 224, 116, 54, 60), 'wheat_crate': ('fg', 10, 180, 82, 110),
                       'grain_sack': ('fg', 56, 230, 28, 56), 'basket': ('fg', 76, 262, 34, 28),
                       'fence_cloth': ('fg', 176, 208, 104, 84), 'urn': ('fg', 248, 218, 60, 82),
                       'grain_scales': ('mid', 160, 128, 100, 92), 'grain_hopper': ('mid', 218, 88, 64, 64),
                       'folded_house': ('mid', 56, 36, 108, 114)},
                  mock_kit=('urn', 'basket')),
    'R-FOR': dict(name='Fallen Furnace Keep', dark=True, key=(7, 16, 5), nokey=('mat',),
                  face=(126, 12, 60, 36), cap=(96, 52, 92, 9), plat=(24, 230, 64, 6),
                  fog=(20, 22, 26), haze_far=0.50, haze_mid=0.40, desat_far=0.3, desat_mid=0.25,
                  kit_scale={'fg': 0.3},
                  kit={'arch_pillars': ('mat', 0, 60, 112, 70), 'anvil_gear_relief': ('mat', 110, 56, 84, 66),
                       'tool_rack': ('mat', 190, 60, 118, 72), 'timber_xbrace': ('mat', 0, 134, 100, 82),
                       'lattice_grate': ('mat', 108, 138, 84, 64), 'pipe_run': ('mat', 0, 208, 200, 32),
                       'slag_rubble': ('mat', 0, 248, 308, 60),
                       'gantry_chains': ('fg', 0, 0, 92, 120), 'wall_lantern': ('fg', 28, 108, 42, 56),
                       'pulley_hook': ('fg', 190, 0, 118, 140), 'torn_banner': ('fg', 8, 206, 42, 62),
                       'crate_pickaxe': ('fg', 2, 198, 72, 96),
                       'barrel': ('fg', 42, 234, 28, 54), 'anvil': ('fg', 136, 264, 56, 34),
                       'twin_lamps': ('fg', 238, 138, 54, 80), 'railing': ('fg', 186, 228, 122, 64),
                       'slag_shell': ('mid', 56, 186, 150, 100), 'torn_pipe': ('mid', 40, 46, 112, 80),
                       'freight_lift': ('mid', 186, 76, 84, 128)},
                  mock_kit=('anvil', 'barrel')),
    'R-MON': dict(name='Abandoned Bell Monastery', dark=True, key=(7, 16, 5),
                  face=(18, 110, 60, 32), cap=(2, 108, 64, 8), plat=(149, 222, 64, 6),
                  fog=(22, 22, 30), haze_far=0.50, haze_mid=0.42, desat_far=0.3, desat_mid=0.25,
                  kit_scale={'fg': 0.33},
                  kit={'prayer_relief': ('mat', 0, 40, 140, 72), 'torn_banner': ('mat', 174, 46, 34, 64),
                       'gothic_arches': ('mat', 120, 128, 92, 56), 'split_bell': ('mat', 228, 116, 82, 84),
                       'quatrefoil_rail': ('mat', 128, 180, 92, 40), 'fused_ropes': ('mat', 220, 0, 90, 120),
                       'iron_rings': ('mat', 146, 248, 64, 42),
                       'bells_beam': ('fg', 0, 0, 90, 160), 'rope_garland': ('fg', 130, 0, 181, 72),
                       'vine_pillar': ('fg', 248, 28, 63, 266), 'broken_cart': ('fg', 8, 196, 84, 96),
                       'bench_crate': ('fg', 80, 246, 64, 46), 'lantern': ('fg', 226, 206, 36, 50),
                       'wheel': ('fg', 248, 196, 60, 84), 'rubble_steps': ('fg', 176, 226, 84, 66),
                       'split_great_bell': ('mid', 140, 0, 140, 112), 'windlass': ('mid', 148, 136, 104, 76),
                       'hanging_basket': ('mid', 256, 146, 48, 60)},
                  mock_kit=('bench_crate', 'lantern')),
    'R-PAL': dict(name='Ern Remnant Palace', dark=True, key=(7, 16, 5), nokey=('mat',),
                  face=(12, 26, 48, 32), cap=(45, 136, 96, 8), plat=(49, 209, 80, 6),
                  fog=(20, 18, 32), haze_far=0.50, haze_mid=0.42, desat_far=0.3, desat_mid=0.25,
                  kit_scale={'fg': 0.33},
                  kit={'hero_mural': ('mat', 50, 56, 170, 84), 'columns': ('mat', 170, 0, 80, 70),
                       'arch_frame': ('mat', 250, 0, 60, 70), 'laurel_medallion': ('mat', 0, 150, 50, 60),
                       'kneeling_relief': ('mat', 40, 150, 200, 62), 'gold_pilaster': ('mat', 210, 140, 46, 110),
                       'gold_window': ('mat', 252, 140, 58, 130), 'arcade': ('mat', 0, 208, 140, 42),
                       'timber_xbrace': ('mat', 0, 240, 100, 67),
                       'vine_arch_banner': ('fg', 0, 0, 116, 148), 'ring_chains': ('fg', 206, 0, 104, 140),
                       'crystal_pillar': ('fg', 4, 208, 60, 99), 'gold_shrine': ('fg', 248, 216, 62, 91),
                       'crystal_rubble': ('fg', 136, 246, 110, 54), 'broken_block': ('fg', 36, 246, 64, 44),
                       'gravity_rings': ('mid', 180, 0, 130, 120), 'crystal_chandelier': ('mid', 226, 60, 84, 104),
                       'sun_disc': ('mid', 106, 56, 84, 84)},
                  mock_kit=('gold_shrine',)),
    'K-GAT': dict(name='Grey Gate', face=(2, 238, 92, 32), cap=(35, 67, 126, 8), plat=(194, 95, 92, 8),
                  fog=(178, 194, 214), haze_mid=0.50, haze_far=0.45, deep=(22, 26, 36), sky=(150, 178, 210),
                  kit_scale={'fg': 0.39},
                  kit={'portcullis': ('mat', 0, 160, 72, 78), 'arched_door': ('mat', 148, 104, 42, 58),
                       'relief_panel': ('mat', 0, 94, 52, 66), 'arcade': ('mat', 54, 102, 94, 58),
                       'crenel_wall': ('mat', 0, 14, 192, 50), 'timber_truss': ('mat', 198, 94, 84, 66),
                       'rope_hook': ('mat', 282, 104, 24, 64), 'banner_ochre': ('mat', 262, 158, 40, 82),
                       'timber_gate': ('mat', 148, 160, 52, 80), 'sandbags': ('mat', 150, 244, 96, 62),
                       'cloth_drape': ('mat', 252, 236, 54, 36),
                       'crane_left': ('fg', 0, 0, 128, 104), 'cage_lantern': ('fg', 10, 104, 26, 46),
                       'crane_pulley': ('fg', 196, 0, 111, 112), 'ruin_wall': ('fg', 268, 100, 39, 210),
                       'rubble': ('fg', 0, 240, 52, 70), 'fence': ('fg', 36, 262, 64, 48),
                       'barrel': ('fg', 100, 262, 28, 42), 'crates': ('fg', 186, 268, 56, 42),
                       'stall_cloth': ('fg', 236, 248, 70, 62), 'pennant': ('fg', 218, 222, 30, 60),
                       'hoist_basket': ('mid', 228, 160, 54, 76), 'winch_tower': ('mid', 60, 14, 50, 200)},
                  mock_kit=('barrel', 'crates')),
}

WORK = os.environ.get('BC_WORK', '/tmp/regions_work')


def conf(rid):
    c = dict(DEF)
    c.update(CFG.get(rid, {}))
    return c


def layers(rid, cfg=None):
    """keyed, scaled and palette-quantised panels {far, mid, mat, fg} (RGBA), cached in WORK."""
    cfg = cfg or conf(rid)
    keys = ('far_scale', 'mid_scale', 'mat_scale', 'fg_scale', 'colors', 'inset', 'mid_sky', 'key', 'nokey')
    par = {k: cfg[k] for k in keys}
    cdir = os.path.join(WORK, 'cache', rid)
    pj = os.path.join(cdir, 'params.json')
    names = ('far', 'mid', 'mat', 'fg')
    names = names + tuple(n + 'k' for n in cfg['nokey'])
    if os.path.exists(pj) and json.load(open(pj)) == par and os.path.exists(os.path.join(cdir, 'pal.npy')) \
            and all(os.path.exists(os.path.join(cdir, n + '.png')) for n in names):
        return {n: Image.open(os.path.join(cdir, n + '.png')).convert('RGBA') for n in names}
    im = load_sheet(rid)
    p = split(im, cfg['inset'])
    bg = bg_color(p['fg'])
    res = {}
    for name in ('far', 'mid', 'mat', 'fg'):
        pan = p[name]
        kt, kl, ko = cfg['key']
        al = None if name == 'far' else key_alpha(pan, bg, kt, kl, ko)
        if name in cfg.get('nokey', ()):
            # keyed copy kept for kit pieces, unkeyed for the tiling crops
            res[name + 'k'] = downscale(pan, cfg[name + '_scale'], al)
            al = np.ones(al.shape, bool)
        if name == 'mid' and cfg.get('mid_sky'):
            al = al & ~sky_clear(pan, cfg['mid_sky'])
        res[name] = downscale(pan, cfg[name + '_scale'], al)
    allpix = np.concatenate([np.asarray(res[k][0]).reshape(-1, 3)[(res[k][1].reshape(-1) if res[k][1] is not None else slice(None))] for k in res])
    pal = palette_of(Image.fromarray(allpix.reshape(-1, 1, 3)), None, n=cfg['colors'])
    out = {}
    os.makedirs(cdir, exist_ok=True)
    np.save(os.path.join(cdir, 'pal.npy'), pal)
    for name, (rgb, m) in res.items():
        q = quantize(rgb, pal)
        a = np.full(q.shape[:2], 255, np.uint8) if m is None else (m * 255).astype(np.uint8)
        q[a == 0] = 0
        out[name] = Image.fromarray(np.dstack([q, a]), 'RGBA')
        out[name].save(os.path.join(cdir, name + '.png'))
    json.dump(par, open(pj, 'w'))
    return out


def grade(img_rgba, col, amt, desat=0.0):
    a = np.asarray(img_rgba).astype(np.float32).copy()
    rgb = a[..., :3]
    if desat:
        l = (rgb * np.array([0.30, 0.59, 0.11], np.float32)).sum(-1, keepdims=True)
        rgb = rgb * (1 - desat) + l * desat
    rgb = rgb * (1 - amt) + np.array(col, np.float32) * amt
    a[..., :3] = rgb
    return Image.fromarray(a.round().clip(0, 255).astype(np.uint8), 'RGBA')


haze = grade


def crop(img, r):
    return img.crop((r[0], r[1], r[0] + r[2], r[1] + r[3]))


def opaque(img, fill=None):
    """force full alpha; transparent pixels take the darkest opaque colour (or fill)"""
    a = np.asarray(img).copy()
    m = a[..., 3] < 128
    if m.any():
        if fill is None:
            op = a[~m][:, :3].astype(np.float32)
            fill = op[(op * [0.3, 0.59, 0.11]).sum(1).argmin()] if len(op) else (0, 0, 0)
        a[m, :3] = fill
    a[..., 3] = 255
    return Image.fromarray(a, 'RGBA')


def clean_piece(img, frag=0.06):
    """drop small opaque fragments that touch the crop border (bits of neighbouring props),
    then trim to the alpha bounding box"""
    from scipy import ndimage
    a = np.asarray(img).copy()
    m = a[..., 3] > 127
    lab, n = ndimage.label(m, structure=np.ones((3, 3), bool))
    if n > 1:
        sizes = ndimage.sum(m, lab, range(1, n + 1))
        big = sizes.max()
        edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
        for i in range(1, n + 1):
            if (i in edge and sizes[i - 1] < frag * big) or sizes[i - 1] < 4:
                a[lab == i, 3] = 0
    a[a[..., 3] < 128] = 0
    im = Image.fromarray(a, 'RGBA')
    bb = im.getbbox()
    return im.crop(bb) if bb else im


def recut(panel, bg, pal, cfg, r, pscale, scale):
    """cut a kit piece from the full-resolution panel (rect r is in pscale coordinates), key it,
    resample it at `scale` and quantise it to the region palette"""
    x0, y0 = int(round(r[0] / pscale)), int(round(r[1] / pscale))
    x1, y1 = int(round((r[0] + r[2]) / pscale)), int(round((r[1] + r[3]) / pscale))
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(panel.size[0], x1), min(panel.size[1], y1)
    sub = panel.crop((x0, y0, x1, y1))
    kt, kl, ko = cfg['key']
    al = key_alpha(sub, bg, kt, kl, ko)
    rgb, m = downscale(sub, scale, al)
    q = quantize(rgb, pal)
    a = (m * 255).astype(np.uint8)
    q[a == 0] = 0
    return Image.fromarray(np.dstack([q, a]), 'RGBA')


def auto_deep(face):
    a = np.asarray(face.convert('RGB')).reshape(-1, 3).astype(np.float32)
    l = a @ np.array([0.30, 0.59, 0.11], np.float32)
    d = a[l <= np.percentile(l, 6)].mean(0) * 0.55
    ld = float(d @ np.array([0.30, 0.59, 0.11]))
    if ld > 34:
        d = d * 34 / ld
    return tuple(int(v) for v in d)


def auto_sky(far):
    a = np.asarray(far).astype(np.float32)[:8]
    m = a[..., 3] > 127
    return tuple(int(v) for v in a[m][:, :3].mean(0))


def export(rid, verbose=True):
    import atlas as A
    import region_tools as RT
    cfg = conf(rid)
    out = os.path.join(ROOT, 'assets', 'regions', rid)
    os.makedirs(out, exist_ok=True)
    L = layers(rid, cfg)
    fog = cfg['fog']
    far = grade(L['far'], fog, cfg['haze_far'], cfg['desat_far'])
    RT.save_png(far, os.path.join(out, 'far.png'))
    meta = dict(id=rid, name=cfg.get('name', rid), dark=bool(cfg['dark']), fog=list(fog))
    midc = cfg['mid']
    if midc is False:
        RT.save_png(Image.new('RGBA', (1, 1)), os.path.join(out, 'mid.png'))
        meta['mid'] = False
    else:
        m = L['mid']
        if midc is True:
            x0, x1, _ = RT.mid_seam(m)
        else:
            x0, x1 = midc
        m = m.crop((x0, 0, x1, m.size[1]))
        if cfg.get('mid_top'):
            m = m.crop((0, cfg['mid_top'], m.size[0], m.size[1]))
        # drop empty rows under the architecture so its base sits at the strip's bottom
        rows = np.where((np.asarray(m)[..., 3] > 0).mean(1) > 0.02)[0]
        if len(rows):
            m = m.crop((0, 0, m.size[0], int(rows[-1]) + 1))
        mid = grade(m, fog, cfg['haze_mid'], cfg['desat_mid'])
        RT.save_png(mid, os.path.join(out, 'mid.png'))
        meta['mid'] = True
        meta['midSize'] = list(mid.size)
    mat = L['mat']
    face = opaque(crop(mat, cfg['face']))
    cap = crop(mat, cfg['cap'])
    plat = opaque(crop(mat, cfg['plat']))
    RT.save_png(face, os.path.join(out, 'face.png'))
    RT.save_png(cap, os.path.join(out, 'cap.png'))
    RT.save_png(plat, os.path.join(out, 'plat.png'))
    deep = cfg.get('deep') or auto_deep(face)
    sky = cfg.get('sky') or auto_sky(far)
    meta.update(deep=[int(v) for v in deep], sky=[int(v) for v in sky], far=list(far.size))
    # named kit pieces -> kit.png / kit.json (frame names = piece names)
    pieces = []
    ks = cfg.get('kit_scale', {})
    src = None
    for name, spec in cfg.get('kit', {}).items():
        pan, x, y, w, h = spec[:5]
        sc = spec[5] if len(spec) > 5 else ks.get(pan)
        if sc and pan != 'mid' and abs(sc - cfg[pan + '_scale']) > 1e-6:
            if src is None:
                src = split(load_sheet(rid), cfg['inset'])
                bgc = bg_color(src['fg'])
                pal = np.load(os.path.join(WORK, 'cache', rid, 'pal.npy'))
            pieces.append((name, clean_piece(recut(src[pan], bgc, pal, cfg, (x, y, w, h), cfg[pan + '_scale'], sc))))
        else:
            pieces.append((name, clean_piece(crop(L.get(pan + 'k', L[pan]), (x, y, w, h)))))
    if pieces:
        A.save(os.path.join(out, 'kit.png'), pieces, max_w=1024)
        RT.save_png(Image.open(os.path.join(out, 'kit.png')), os.path.join(out, 'kit.png'))
    meta['kit'] = {n: list(im.size) for n, im in pieces}
    with open(os.path.join(out, 'region.json'), 'w') as f:
        json.dump(meta, f, separators=(',', ':'))
    os.makedirs(WORK, exist_ok=True)
    if pieces:
        RT.kit_sheet(pieces, '%s kit (%d pieces), x2' % (rid, len(pieces))).save(os.path.join(WORK, 'kit_%s.png' % rid))
        RT.kit_sheet(pieces, '%s kit x1' % rid, width=960, zoom=1).save(os.path.join(WORK, 'kit1_%s.png' % rid))
    if verbose:
        print(rid, 'far', far.size, 'mid', meta.get('midSize'), 'face', face.size, 'cap', cap.size, 'plat', plat.size, 'kit', len(pieces), 'deep', deep, 'sky', sky)
    return meta


def review(rid):
    """gridded views of the scaled panels with tiling-crop candidates, for choosing rects"""
    import region_tools as RT
    cfg = conf(rid)
    L = layers(rid, cfg)
    mat = L['mat']
    rects = []
    for i, (c, r) in enumerate(RT.search_face(mat, top=4)):
        rects.append(('F%d' % i, r))
    for i, (c, r) in enumerate(RT.search_strip(mat, hs=(8, 9), periods=range(64, 193, 2), top=3)):
        rects.append(('C%d' % i, r))
    for i, (c, r) in enumerate(RT.search_strip(mat, hs=(7,), periods=(48, 64, 80, 96), extra=16, top=3)):
        rects.append(('P%d' % i, r))
    for k in ('face', 'cap', 'plat'):
        if k in cfg:
            rects.append((k, cfg[k]))
    print(rid, 'panels', {k: v.size for k, v in L.items()})
    for n, r in rects:
        print(' ', n, r)
    v1 = RT.grid_view(mat, rects=rects, title=rid + ' mat (scaled)')
    comps = {}
    for pan in ('fg', 'mid'):
        comps[pan] = components(L[pan], min_area=150 if pan == 'fg' else 400)
        for i, r in enumerate(comps[pan]):
            print('  %s%d %s' % (pan, i, (pan,) + r))
    kit = cfg.get('kit', {})
    def kr(pan):
        if kit:
            return [(n, r) for n, (p_, *r) in kit.items() if p_ == pan]
        return [('%s%d' % (pan, i), r) for i, r in enumerate(comps.get(pan, []))]
    if kit:
        rects = [x for x in rects if x[0] in ('face', 'cap', 'plat')] + kr('mat')
        v1 = RT.grid_view(mat, rects=rects, title=rid + ' mat (scaled)')
    v2 = RT.grid_view(L['fg'], title=rid + ' fg', rects=kr('fg'))
    v3 = RT.grid_view(L['mid'], title=rid + ' mid', rects=kr('mid'))
    RT.hstack([v1, v2, v3]).save(os.path.join(WORK, 'review_%s.png' % rid))
    return rects


def components(rgba, min_area=150):
    from scipy import ndimage
    m = np.asarray(rgba)[..., 3] > 127
    lab, n = ndimage.label(m, structure=np.ones((3, 3), bool))
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sl is None:
            continue
        a = (lab[sl] == i + 1).sum()
        if a < min_area:
            continue
        out.append((sl[1].start, sl[0].start, sl[1].stop - sl[1].start, sl[0].stop - sl[0].start))
    out.sort(key=lambda r: (r[1] // 40, r[0]))
    return out


def mock(rid, kit_show=None):
    import region_tools as RT
    cfg = conf(rid)
    out = os.path.join(ROOT, 'assets', 'regions', rid)
    if kit_show is None:
        kit_show = cfg.get('mock_kit', ())
    im = RT.mock_scene(out, kit_show)
    big = im.resize((960, 540), Image.NEAREST)
    big.save(os.path.join(WORK, 'mock_%s.png' % rid))
    return big


ORDER = ['K-CIT', 'K-PAL', 'K-GAT', 'K-FOR', 'K-MIN', 'K-MON', 'B-VER', 'B-MKT', 'E-SALT', 'E-ASH', 'E-PAL',
         'K-LAK', 'K-CAN', 'H-CORE', 'B-TOM', 'E-CIT', 'H-ARK', 'H-ASH', 'H-CAN', 'H-CIT', 'H-PAL',
         'R-CIT', 'R-FOR', 'R-GAT', 'R-MON', 'R-PAL']


if __name__ == '__main__':
    # python3 tools/art/regions.py export [all | ID ...]   -> assets/regions/<ID>/ (+ mock & kit sheets in WORK)
    # python3 tools/art/regions.py review ID ...          -> WORK/review_<ID>.png (crop candidates on a grid)
    # python3 tools/art/regions.py mock ID ...
    # python3 tools/art/regions.py find ID face|cap|plat x y w h
    sys.path.insert(0, HERE)
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'export'
    ids = sys.argv[2:] or ['all']
    if ids == ['all']:
        ids = [r for r in ORDER if r in CFG]
    for rid in ids:
        if cmd == 'export':
            export(rid)
            mock(rid)
        elif cmd == 'review':
            review(rid)
        elif cmd == 'mock':
            mock(rid)
        elif cmd == 'find':
            # find ID face|cap|plat x y w h  -> best tiling crops inside that region of the mat panel
            import region_tools as RT
            kind = sys.argv[3]; reg = tuple(int(v) for v in sys.argv[4:8])
            mat = layers(rid)['mat']
            if kind == 'face':
                r = RT.search_face(mat, top=5, region=reg)
            elif kind == 'cap':
                r = RT.search_strip(mat, hs=(7, 8, 9, 10), periods=range(48, 193, 2), top=5, region=reg)
            else:
                r = RT.search_strip(mat, hs=(6, 7, 8), periods=(48, 64, 80, 96), extra=16, top=5, need_edge=False, region=reg)
            for c, rr in r:
                print(kind, rr, round(c, 1))
            break
