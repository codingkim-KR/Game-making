# Demon Erne (마왕 에른): the shared look of cycle 1's hero reborn around the cloned grail.
# Used by build_boss_erne.py (the first encounter, B-VER-B01, cycle 2) and later by his giant final form.
#
# He is the knight of humanoid.build_knight('erne') -- MJ's "Dawn Mantle": bell helm with the T slit, the
# armband on the sword arm, the ivory mantle and tabard -- on the same skeleton, so every pose of
# knight_anims.py (the player's own motions for each form) fits him unchanged. Turned dark:
#   - blackened cold steel, the gold trim tarnished to dark bronze
#   - the bell helm cracked from the crown, a chip out of its back rim; the T slit stays dark (a faint
#     cold glint only)
#   - the mantle blackened, longer and torn into strips, with holes; a trace of the old ivory in its lit folds
#   - the armband faded to dark wine (never a bright red: red / orange are attack warnings)
#   - the ivory tabard rotted to a dark rag, and one long armour-skirt panel hanging on the near side
#   - the holy sword broken (the last quarter of the blade gone, a jagged end, a crack along the fuller)
#   - an opening in the breastplate: the cloned grail glows cold pale through it and pulses ('grail' bone:
#     pose['scale']['grail'] = (s, s) sets the pulse per frame), thin cracks of the same light around it
# Height 2.45 m = 62 px: the 48 px knight scaled by K (scaled(): skeleton pivots and shape geometry x K;
# scale_pose(): pose root offsets x K; pose angles are scale-free).
import copy
from rig import Material, Character, Skeleton
from humanoid import skeleton as knight_skeleton

K = 1.29                         # 2.45 m / 1.88 m (62 px / 48 px)
CHEST = (4.5, -30.9)             # the grail opening at the front of the breastplate, rest figure (torso space)
BROKEN = {'long': 0.74, 'great': 0.72, 'rapier': 0.74}   # how much of each blade is left (base -> break)
HAND = (2.1, -19.6)              # sword hand centre (humanoid.weapon_shapes)
BLADE0 = {'long': 3.4, 'great': 4.0, 'rapier': 3.0}     # blade base / full tip from the hand (knight_anims.BLADE)
BLADE1 = {'long': 25.4, 'great': 33.5, 'rapier': 27.6}

# palette (hex) shared with the fx sheet and the giant form
PAL = {
    'glow': ['#4f6a80', '#90b2ca', '#d2e6f3', '#f5fbff'],      # the cloned grail's cold pale light
    'steel': ['#0a0b0f', '#14171d', '#1f232b', '#2c313b', '#3c434f', '#566070', '#7d8898'],
    'mantle': ['#0c0b0d', '#171518', '#232023', '#312d2d', '#433d39', '#5c554d'],
    'rag': ['#121013', '#1d1a1c', '#2a2624', '#3a342f', '#4e463e', '#685e50'],
    'trim': ['#17130f', '#2a2219', '#3e3324', '#56482f', '#71613f'],
    'wine': ['#170a0e', '#2b1017', '#3f1720', '#541e29'],
    'leather': ['#0f0c0b', '#1c1614', '#2b221e', '#3b2f28'],
    'blade': ['#14161c', '#262a34', '#3c4250', '#5a6272', '#8a94a6', '#c8d4e2'],
    'ink': '#08070b',
}


def blade_tip(weapon):
    """distance from the hand centre to the broken end of the blade (rest px)"""
    b0, b1 = BLADE0[weapon], BLADE1[weapon]
    return b0 + (b1 - b0) * BROKEN[weapon]


def mats_demon():
    P = PAL
    return {
        'steel': Material(P['steel'], cut=[0.14, 0.27, 0.40, 0.54, 0.70, 0.90], spec=0.42, shine=10, rim=0.42, amb=0.18),
        'trim': Material(P['trim'], cut=[0.25, 0.45, 0.68, 0.92], spec=0.3, shine=8, rim=0.2, amb=0.22),
        'mantle': Material(P['mantle'], cut=[0.2, 0.36, 0.52, 0.70, 0.90], rim=0.24, amb=0.22),
        'rag': Material(P['rag'], cut=[0.2, 0.36, 0.52, 0.70, 0.90], rim=0.2, amb=0.22),
        'wine': Material(P['wine'], cut=[0.3, 0.5, 0.78], amb=0.3),
        'leather': Material(P['leather'], cut=[0.3, 0.5, 0.75], amb=0.3),
        'blade': Material(P['blade'], cut=[0.2, 0.38, 0.55, 0.72, 0.92], spec=0.6, shine=16, rim=0.4, amb=0.2),
        'glow': Material(P['glow'], cut=[0.3, 0.55, 0.8], amb=1.0),
        'crack': Material([P['ink'], P['ink']], cut=[2]),
        'dark': Material([P['ink'], P['ink']], cut=[2]),
    }


def demon_skeleton():
    s = knight_skeleton()
    s.add('grail', 'torso', CHEST, -90)        # the pulsing light (scaled per frame)
    return s


# ------------------------------------------------------------------ shapes (rest figure, 48 px scale)
def build_demon(weapon='long'):
    ch = Character(demon_skeleton(), mats_demon(), outline=PAL['ink'])
    A = ch.add
    far, cd = 0.24, 0.10
    # ---- mantle (behind everything): blackened, longer, torn into strips, two holes
    A('cape0', 'poly', 'mantle', 0.5, pts=[(-5.8, -36.8), (-1.2, -37.0), (-1.6, -27.6), (-6.4, -27.6)], bevel=1.5, group='cape', dim=cd)
    A('cape0', 'poly', 'mantle', 1.0, pts=[(-5.2, -36.2), (-1.4, -36.4), (-1.8, -27.6), (-5.9, -27.6)], bevel=2.0, group='cape', dim=cd)
    A('cape1', 'poly', 'mantle', 1.0, pts=[(-6.1, -28.4), (-1.8, -28.4), (-2.2, -19.7), (-6.9, -19.7)], bevel=2.0, group='cape', dim=cd)
    A('cape1', 'ellipse', 'crack', 1.2, c=(-4.6, -24.0), rx=0.55, ry=0.8, group='cape', line=False)
    A('cape2', 'poly', 'mantle', 1.0, pts=[(-6.9, -20.5), (-2.2, -20.5), (-2.0, -11.9), (-7.8, -11.9)], bevel=2.0, group='cape', dim=cd)
    A('cape2', 'capsule', 'mantle', 1.1, p0=(-5.4, -19.5), p1=(-5.9, -12.5), r0=0.5, flat_shade=3, group='cape', line=False)
    A('cape2', 'ellipse', 'crack', 1.2, c=(-3.6, -15.4), rx=0.5, ry=0.7, group='cape', line=False)
    A('cape3', 'poly', 'mantle', 1.0, pts=[(-8.1, -12.6), (-1.9, -12.6), (-1.7, -7.2), (-2.6, -8.6), (-3.2, -4.6),
                                           (-4.0, -7.8), (-4.9, -5.6), (-5.6, -9.0), (-6.5, -3.8), (-7.2, -7.6),
                                           (-8.5, -6.2)], bevel=2.0, group='cape', dim=cd)
    A('cape3', 'capsule', 'trim', 1.2, p0=(-7.8, -10.9), p1=(-5.9, -10.9), r0=0.45, flat_shade=1, group='cape', line=False)
    A('cape3', 'capsule', 'trim', 1.2, p0=(-3.6, -10.9), p1=(-2.2, -10.9), r0=0.45, flat_shade=1, group='cape', line=False)
    # ---- far leg
    A('legB', 'capsule', 'steel', 10, p0=(-1.4, -21.5), p1=(-1.3, -12.2), r0=2.6, r1=2.1, dim=far)
    A('shinB', 'capsule', 'steel', 10, p0=(-1.3, -12.0), p1=(-1.6, -3.0), r0=2.1, r1=1.8, dim=far)
    A('shinB', 'ellipse', 'steel', 10.5, c=(-0.7, -12.0), rx=2.0, ry=1.9, dim=far)
    A('footB', 'poly', 'steel', 10.4, pts=[(-3.5, -3.6), (-0.1, -3.6), (2.6, -1.5), (2.8, 0), (-3.5, 0)], bevel=1.6, dim=far)
    # ---- far arm
    A('armB', 'ellipse', 'steel', 8.5, c=(-2.4, -34.6), rx=3.4, ry=3.0, dim=far)
    A('armB', 'capsule', 'steel', 8, p0=(-1.6, -33.4), p1=(-1.4, -26.8), r0=2.0, r1=1.8, dim=far)
    A('foreB', 'capsule', 'steel', 8, p0=(-1.4, -26.8), p1=(-1.0, -21.0), r0=1.8, r1=1.6, dim=far)
    A('handB', 'ellipse', 'steel', 8.2, c=(-0.9, -19.8), rx=1.8, ry=1.9, dim=far)
    # ---- torso: the breastplate opened at the sternum, the grail's light inside
    A('pelvis', 'poly', 'steel', 19, pts=[(-4.0, -25.0), (3.6, -25.0), (4.2, -19.8), (-4.2, -19.8)], bevel=1.8)
    A('torso', 'poly', 'steel', 20, pts=[(-4.8, -36.8), (2.2, -37.2), (4.8, -34.4), (5.3, -29.8), (4.0, -24.6),
                                       (-4.0, -24.6), (-5.2, -29.0), (-5.5, -33.8)], bevel=3.0)
    A('torso', 'capsule', 'trim', 20.4, p0=(0.4, -35.4), p1=(0.5, -26.6), r0=0.45, flat_shade=2, line=False)
    A('torso', 'capsule', 'trim', 20.4, p0=(-1.4, -32.6), p1=(1.2, -32.6), r0=0.45, flat_shade=2, line=False)
    cx, cy = CHEST
    A('torso', 'poly', 'crack', 20.6, pts=[(cx - 1.6, cy - 2.6), (cx - 0.2, cy - 2.2), (cx + 1.1, cy - 1.0), (cx + 0.9, cy + 0.6),
                                         (cx + 0.9, cy + 2.2), (cx - 0.6, cy + 1.7), (cx - 1.8, cy + 2.6), (cx - 1.5, cy + 0.6),
                                         (cx - 2.5, cy - 0.8)], line=False)
    A('grail', 'ellipse', 'glow', 20.8, c=CHEST, rx=1.8, ry=2.3, flat_shade=1, line=False)
    A('grail', 'ellipse', 'glow', 20.9, c=(cx + 0.1, cy), rx=1.2, ry=1.6, flat_shade=2, line=False)
    A('grail', 'ellipse', 'glow', 21.0, c=(cx + 0.2, cy), rx=0.7, ry=1.0, flat_shade=3, line=False)
    # thin cracks of the same light: up to the collar, down the front of the plate to the belt
    for p0, p1 in (((cx + 0.3, cy - 1.8), (cx + 0.2, cy - 3.4)), ((cx + 0.2, cy - 3.4), (cx - 0.8, cy - 5.6)),
                   ((cx - 1.6, cy + 1.9), (cx - 2.6, cy + 3.8)), ((cx - 2.0, cy - 1.0), (cx - 4.2, cy - 2.6)),
                   ((cx + 0.4, cy + 1.8), (cx + 0.3, cy + 3.9)), ((cx + 0.3, cy + 3.9), (cx - 0.5, cy + 6.0))):
        A('torso', 'capsule', 'glow', 20.7, p0=p0, p1=p1, r0=0.3, flat_shade=1, line=False)
    A('torso', 'capsule', 'crack', 20.5, p0=(-3.8, -36.0), p1=(-2.2, -31.4), r0=0.22, line=False)
    A('pelvis', 'poly', 'leather', 21, pts=[(-4.3, -24.8), (4.3, -24.8), (4.5, -22.8), (-4.4, -22.8)], bevel=1.0)
    A('pelvis', 'ellipse', 'trim', 21.5, c=(3.2, -23.8), rx=1.1, ry=1.0, line=False)
    A('pelvis', 'poly', 'leather', 21.2, pts=[(-4.0, -23.2), (-2.0, -23.2), (-2.1, -19.6), (-4.1, -19.6)], bevel=1.0)
    # ---- near leg
    A('legF', 'capsule', 'steel', 24, p0=(0.9, -21.5), p1=(1.2, -12.2), r0=2.7, r1=2.2)
    A('shinF', 'capsule', 'steel', 24, p0=(1.2, -12.0), p1=(0.9, -3.0), r0=2.2, r1=1.85)
    A('shinF', 'ellipse', 'steel', 24.6, c=(2.0, -12.0), rx=2.1, ry=2.0)
    A('shinF', 'ellipse', 'trim', 24.8, c=(2.8, -12.1), rx=0.7, ry=0.7, line=False)
    A('footF', 'poly', 'steel', 24.5, pts=[(-1.1, -3.6), (2.3, -3.6), (5.1, -1.5), (5.3, 0), (-1.3, 0)], bevel=1.6)
    # ---- the old tabard, a dark rag now, and one long armour-skirt panel on the near side
    A('tabard', 'poly', 'steel', 26.4, pts=[(-0.9, -23.2), (3.9, -23.2), (4.5, -17.4), (-0.8, -18.0)], bevel=1.4)
    A('tabard', 'poly', 'steel', 26.5, pts=[(-0.7, -18.6), (4.4, -17.9), (4.9, -11.8), (-0.4, -12.6)], bevel=1.4)
    A('tabard', 'poly', 'steel', 26.6, pts=[(-0.2, -13.2), (4.8, -12.3), (5.5, -5.6), (3.4, -4.2), (0.8, -5.4)], bevel=1.4)
    A('tabard', 'capsule', 'trim', 26.7, p0=(0.9, -5.6), p1=(5.2, -5.4), r0=0.4, flat_shade=1, line=False)
    for c in ((3.6, -21.6), (3.9, -16.6), (4.1, -11.0)):
        A('tabard', 'ellipse', 'trim', 26.8, c=c, rx=0.42, ry=0.42, flat_shade=2, line=False)
    A('tabard', 'capsule', 'crack', 26.9, p0=(2.2, -12.2), p1=(1.4, -8.0), r0=0.22, line=False)
    rag = [(-1.6, -23.2), (1.2, -23.2), (1.0, -18.6), (0.2, -16.4), (-0.6, -18.2), (-1.3, -15.6), (-2.0, -17.6)]
    A('tabard', 'poly', 'rag', 27, pts=rag, bevel=1.6)
    # ---- neck, collar, head: the bell helm, cracked from the crown, a chip out of the back rim
    A('head', 'capsule', 'steel', 29, p0=(0.2, -38.4), p1=(0.4, -36.0), r0=2.6)
    A('torso', 'poly', 'mantle', 31, pts=[(-5.4, -37.6), (2.6, -38.0), (3.9, -35.4), (1.2, -33.2), (-2.8, -32.8), (-5.6, -33.8)], bevel=1.8)
    helm = [(-3.0, -47.6), (-1.9, -47.8), (-1.3, -46.5), (-0.6, -47.9), (2.4, -47.9), (3.6, -46.4), (3.9, -41.8),
            (5.6, -38.7), (5.3, -37.9), (-5.0, -37.9), (-5.3, -38.7), (-3.8, -41.8), (-3.8, -46.4)]
    A('head', 'poly', 'steel', 33, pts=helm, bevel=3.2)
    A('head', 'capsule', 'trim', 33.4, p0=(-4.8, -38.5), p1=(5.0, -38.5), r0=0.55, flat_shade=1, line=False)
    A('head', 'capsule', 'dark', 33.6, p0=(1.0, -43.4), p1=(4.4, -43.4), r0=0.6, line=False)
    A('head', 'capsule', 'dark', 33.6, p0=(2.8, -43.2), p1=(2.8, -39.8), r0=0.55, line=False)
    A('head', 'ellipse', 'glow', 33.7, c=(3.7, -43.4), rx=0.55, ry=0.42, flat_shade=1, line=False)
    for p0, p1 in (((0.3, -47.6), (-0.6, -45.4)), ((-0.6, -45.4), (0.2, -43.9)), ((0.2, -43.9), (-0.8, -41.4))):
        A('head', 'capsule', 'crack', 33.5, p0=p0, p1=p1, r0=0.24, line=False)
    # ---- near arm: the armband faded to dark wine, the pauldron cracked
    A('armF', 'capsule', 'steel', 40, p0=(1.2, -33.0), p1=(1.6, -26.6), r0=2.0, r1=1.8)
    A('armF', 'capsule', 'wine', 40.4, p0=(1.25, -31.0), p1=(1.35, -29.4), r0=2.25, line=False)
    A('foreF', 'ellipse', 'steel', 40.6, c=(1.8, -26.6), rx=1.9, ry=1.8)
    A('foreF', 'capsule', 'steel', 40, p0=(1.6, -26.6), p1=(2.0, -21.0), r0=1.8, r1=1.6)
    A('foreF', 'capsule', 'trim', 40.3, p0=(1.95, -22.2), p1=(2.05, -21.4), r0=1.85, flat_shade=1, line=False)
    A('handF', 'ellipse', 'steel', 42, c=(2.1, -19.6), rx=1.8, ry=2.0)
    A('armF', 'ellipse', 'steel', 41, c=(1.0, -34.4), rx=4.2, ry=3.3, bevel=2)
    A('armF', 'ellipse', 'steel', 40.8, c=(1.4, -31.6), rx=3.3, ry=1.9)
    A('armF', 'ellipse', 'trim', 41.3, c=(0.4, -35.6), rx=0.8, ry=0.8, line=False)
    A('armF', 'capsule', 'crack', 41.4, p0=(2.2, -37.0), p1=(3.0, -34.0), r0=0.22, line=False)
    weapon_shapes(ch, weapon)
    return ch


def weapon_shapes(ch, weapon):
    """the holy sword in this form, broken: the last quarter gone, a jagged end, a crack along the fuller"""
    A = ch.add
    hx, hy = HAND
    b0, e = BLADE0[weapon], blade_tip(weapon)
    hw = {'long': 1.3, 'great': 2.1, 'rapier': 0.8}[weapon]
    if weapon == 'long':
        A('weapon', 'capsule', 'leather', 41.5, p0=(hx - 2.0, hy), p1=(hx + 2.6, hy), r0=0.8, group='weapon', line=False)
        A('weapon', 'ellipse', 'trim', 41.6, c=(hx - 2.6, hy), rx=1.0, ry=1.0, group='weapon')
        A('weapon', 'capsule', 'trim', 42.4, p0=(hx + 3.0, hy - 3.4), p1=(hx + 3.0, hy + 3.4), r0=0.75, group='weapon')
    elif weapon == 'great':
        A('weapon', 'capsule', 'leather', 41.5, p0=(hx - 4.6, hy), p1=(hx + 2.6, hy), r0=0.85, group='weapon', line=False)
        A('weapon', 'ellipse', 'trim', 41.6, c=(hx - 5.2, hy), rx=1.2, ry=1.2, group='weapon')
        A('weapon', 'poly', 'trim', 42.4, pts=[(hx + 2.6, hy - 4.6), (hx + 4.0, hy - 4.2), (hx + 4.0, hy + 4.2), (hx + 2.6, hy + 4.6)], bevel=1, group='weapon')
    else:
        A('weapon', 'capsule', 'leather', 41.5, p0=(hx - 1.8, hy), p1=(hx + 2.0, hy), r0=0.7, group='weapon', line=False)
        A('weapon', 'ellipse', 'trim', 41.6, c=(hx - 2.3, hy), rx=0.9, ry=0.9, group='weapon')
        A('weapon', 'ellipse', 'trim', 42.5, c=(hx + 2.4, hy + 0.8), rx=1.6, ry=2.4, group='weapon')
        A('weapon', 'ellipse', 'dark', 42.6, c=(hx + 2.4, hy + 0.8), rx=0.7, ry=1.4, group='weapon', line=False)
    # the blade up to the break: straight edges, then a jagged end (one long splinter on the top edge)
    x0, x1 = hx + b0, hx + e
    pts = [(x0, hy - hw), (x1 + 1.6, hy - hw * 0.85), (x1 + 0.3, hy - hw * 0.25), (x1 + 0.8, hy + hw * 0.2),
           (x1 - 0.6, hy + hw * 0.6), (x1 - 1.0, hy + hw), (x0, hy + hw)]
    A('weapon', 'poly', 'blade', 42.2, pts=pts, bevel=max(0.8, hw), group='weapon')
    A('weapon', 'capsule', 'crack', 42.3, p0=(x0 + 1.2, hy - 0.1), p1=(x0 + (x1 - x0) * 0.55, hy + 0.15),
      r0=0.2 if weapon != 'great' else 0.3, group='weapon', line=False)
    A('weapon', 'capsule', 'crack', 42.3, p0=(x1 - 3.2, hy + hw * 0.1), p1=(x1 - 0.8, hy - hw * 0.5),
      r0=0.2, group='weapon', line=False)


# ------------------------------------------------------------------ scale
def scaled(ch, k=K):
    """a copy of the character k times bigger (bone pivots and shape geometry scaled)"""
    sk = Skeleton()
    for name in ch.skel.order:
        b = ch.skel.bones[name]
        sk.add(name, b.parent, (b.pivot[0] * k, b.pivot[1] * k), b.angle, b.length * k)
    out = Character(sk, ch.mats)
    out.outline = ch.outline
    for s in ch.shapes:
        t = copy.copy(s)
        g = dict(s.geo)
        for key in ('p0', 'p1', 'c'):
            if key in g:
                g[key] = (g[key][0] * k, g[key][1] * k)
        for key in ('r0', 'r1', 'rx', 'ry'):
            if key in g:
                g[key] = g[key] * k
        if 'pts' in g:
            g['pts'] = [(x * k, y * k) for x, y in g['pts']]
        if 'span' in g:
            g['span'] = tuple((x * k, y * k) for x, y in g['span'])
        t.geo = g
        t.bevel = s.bevel * k
        out.shapes.append(t)
    return out


def scale_pose(pose, k=K):
    q = dict(pose)
    r = q.get('root')
    if r:
        q['root'] = (r[0] * k, r[1] * k)
    return q
