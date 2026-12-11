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


if __name__ == '__main__':
    rid = sys.argv[1] if len(sys.argv) > 1 else 'K-GAT'
    out = sys.argv[2] if len(sys.argv) > 2 else '/tmp/look'
    os.makedirs(out, exist_ok=True)
    im = load_sheet(rid)
    p = split(im)
    bg = bg_color(p['fg'])
    print('bg', bg)
    res = {}
    for name, sc in (('far', 0.8), ('mid', 0.5), ('mat', 0.5), ('fg', 0.5)):
        pan = p[name]
        al = None if name == 'far' else key_alpha(pan, bg)
        rgb, m = downscale(pan, sc, al)
        res[name] = (rgb, m)
    allpix = np.concatenate([np.asarray(res[k][0]).reshape(-1, 3)[(res[k][1].reshape(-1) if res[k][1] is not None else slice(None))] for k in res])
    pal = palette_of(Image.fromarray(allpix.reshape(-1, 1, 3)), None, n=56)
    for name, (rgb, m) in res.items():
        q = quantize(rgb, pal)
        a = np.full(q.shape[:2], 255, np.uint8) if m is None else (m * 255).astype(np.uint8)
        Image.fromarray(np.dstack([q, a]), 'RGBA').save(os.path.join(out, f'{rid}_{name}.png'))
    print('ok')


# ---------------------------------------------------------------- export for the game
# crops are in the scaled material panel's coordinates (art px)
CFG = {
    'K-GAT': dict(face=(2, 244, 136, 60), cap=(0, 62, 192, 9), plat=(194, 95, 92, 8),
                  fog=(178, 194, 214), haze_mid=0.50, haze_far=0.45, deep=(22, 26, 36), sky=(150, 178, 210)),
}


def kit_pieces(rgba, min_area=60):
    """connected opaque components of a keyed panel -> list of (bbox, image)"""
    from scipy import ndimage
    a = np.asarray(rgba)
    m = a[..., 3] > 0
    lab, n = ndimage.label(m, structure=np.ones((3, 3), bool))
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        if sl is None:
            continue
        sub = (lab[sl] == i + 1)
        if sub.sum() < min_area:
            continue
        crop = a[sl].copy()
        crop[..., 3] = np.where(sub, crop[..., 3], 0)
        out.append(((sl[1].start, sl[0].start, sl[1].stop - sl[1].start, sl[0].stop - sl[0].start), Image.fromarray(crop, 'RGBA')))
    return out


def haze(img_rgba, col, amt):
    a = np.asarray(img_rgba).astype(np.float32)
    a[..., :3] = a[..., :3] * (1 - amt) + np.array(col, np.float32) * amt
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')


def export(rid):
    import json
    cfg = CFG[rid]
    out = os.path.join(ROOT, 'assets', 'regions', rid)
    os.makedirs(out, exist_ok=True)
    im = load_sheet(rid)
    p = split(im)
    bg = bg_color(p['fg'])
    res = {}
    for name, sc in (('far', cfg.get('far_scale', 0.8)), ('mid', cfg.get('mid_scale', 0.5)),
                     ('mat', cfg.get('mat_scale', 0.5)), ('fg', cfg.get('fg_scale', 0.5))):
        pan = p[name]
        al = None if name == 'far' else key_alpha(pan, bg)
        rgb, m = downscale(pan, sc, al)
        res[name] = (rgb, m)
    allpix = np.concatenate([np.asarray(res[k][0]).reshape(-1, 3)[(res[k][1].reshape(-1) if res[k][1] is not None else slice(None))] for k in res])
    pal = palette_of(Image.fromarray(allpix.reshape(-1, 1, 3)), None, n=cfg.get('colors', 56))
    layers = {}
    for name, (rgb, m) in res.items():
        q = quantize(rgb, pal)
        a = np.full(q.shape[:2], 255, np.uint8) if m is None else (m * 255).astype(np.uint8)
        layers[name] = Image.fromarray(np.dstack([q, a]), 'RGBA')
    haze(layers['far'], cfg['fog'], cfg['haze_far']).save(os.path.join(out, 'far.png'), optimize=True)
    haze(layers['mid'], cfg['fog'], cfg['haze_mid']).save(os.path.join(out, 'mid.png'), optimize=True)
    mat = layers['mat']
    def crop(r):
        return mat.crop((r[0], r[1], r[0] + r[2], r[1] + r[3]))
    crop(cfg['face']).save(os.path.join(out, 'face.png'), optimize=True)
    crop(cfg['cap']).save(os.path.join(out, 'cap.png'), optimize=True)
    crop(cfg['plat']).save(os.path.join(out, 'plat.png'), optimize=True)
    # kit pieces (material + foreground panels) packed into one atlas
    import atlas as A
    pieces = []
    for src in ('mat', 'fg'):
        for i, (bb, img) in enumerate(kit_pieces(layers[src])):
            pieces.append((f'{src}{i}', img, bb))
    A.save(os.path.join(out, 'kit.png'), [(n, im_) for n, im_, bb in pieces], max_w=1024)
    meta = dict(id=rid, fog=cfg['fog'], deep=cfg['deep'], sky=cfg.get('sky', cfg['fog']),
                far=layers['far'].size, mid=layers['mid'].size,
                kit={n: bb for n, im_, bb in pieces})
    with open(os.path.join(out, 'region.json'), 'w') as f:
        json.dump(meta, f)
    # labelled contact sheet of kit pieces for level authoring
    sheet = Image.new('RGBA', (1024, 1024), (255, 0, 255, 255))
    from PIL import ImageDraw
    d = ImageDraw.Draw(sheet)
    x = y = 4; rowh = 0
    for n, img, bb in pieces:
        if x + img.size[0] + 4 > 1024:
            x = 4; y += rowh + 14; rowh = 0
        sheet.alpha_composite(img, (x, y + 10))
        d.text((x, y), n, fill=(255, 255, 0, 255))
        x += max(img.size[0], 30) + 6; rowh = max(rowh, img.size[1])
    sheet.crop((0, 0, 1024, min(1024, y + rowh + 16))).save(os.path.join('/tmp/look', f'kit_{rid}.png'))
    print(rid, 'kit pieces', len(pieces))
