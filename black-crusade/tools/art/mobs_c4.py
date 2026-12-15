# Chapter 4 normal enemies: the bell monastery on the sunlit cliff (K-MON: remnant intruders and beasts, dusty
# and desaturated) and the first threshold, the mirror border (B-VER: pale silver, grey-blue, cracked mirror
# glints, stitched membranes).
#
#   mob_graverobber   K-MON-N01 묘표 도굴꾼     hooded thief, rack of stolen grave plaques, narrow pick (+ *_bare)
#   mob_lanternman    K-MON-N03 등롱 차광꾼     closed scale helm, indigo cloak, box shutter lantern shield,
#                                               short spear (+ *_dark: shuttered, a silhouette)
#   mob_cliffram      K-MON-N04 절벽 뿔양       big ash-white cliff goat, backward-curving horns
#   mob_bellswift     K-MON-N05 종루 은날개     charcoal bell-tower bat, silver-edged wings (flyer)
#   mob_mirrorscratch B-VER-N01 경면 긁개       six-legged glass-shelled scraper, two unequal iron hooks
#   mob_verspear      B-VER-N02 반출봉 창수     customs spearman, ceramic mask, forked measuring staff, tags
#   mob_stitchbat     B-VER-N04 봉합 박쥐       seam bat, one oversized stitched mirror wing, frayed scale tail
#   fx_c4             thrown plaque, bell echo ring, lantern flash, mirror crack decal
#
# Humans are built on mobs_human.Fig (IK keys fF/fB/hF/hB/gB, see mobs_human.py), beasts and flyers on
# mobs_beast.QuadSkel/Beast.  Nothing in those modules is modified.  Attack timings are MJ's windup / active /
# recovery seconds x 60 (the same numbers as the fallback `fb` in js/data/enemies_c4.js).  No bright red or
# orange anywhere (reserved for attack warnings); the lantern's light is a pale cream.
import math
import mobs_human as mh
from mobs_human import (Fig, Q, stance, breathe, walk_cycle, hurt_pair, std_stagger, std_death, attack, T,
                        legs, arms, M, C4, C5, FAR)
import mobs_beast as mb
from mobs_beast import QuadSkel, Beast, tube, gait, merge, fxshape, leg_dirs

PX_PER_M = 25.5


# ------------------------------------------------------------------ materials
def mats_kmon():
    """intruders around the sunlit cliff monastery: dusty wool, sun-bleached linen, worn leather, pale stone"""
    return {
        'wool': M(['#191416', '#2c2426', '#433839', '#5b4e4c', '#756661', '#8f7f77'], cut=[0.22, 0.40, 0.58, 0.78, 0.95]),
        'woold': M(['#141012', '#221b1d', '#33292a', '#463b3b', '#5a4d4b'], cut=C5),
        'linen': M(['#29241e', '#4a4237', '#6f6655', '#958a74', '#b2a68c'], cut=C5, amb=0.25),
        'lineng': M(['#1d1915', '#342e27', '#4d4539'], cut=[0.45, 0.75]),
        'leather': M(['#1a120d', '#30221a', '#4a3527', '#654a37', '#7f6249'], cut=C5),
        'skin': M(['#2b2120', '#4e3c36', '#715a4e', '#927766', '#ad927d'], cut=[0.22, 0.42, 0.66, 0.9], amb=0.4, rim=0.15),
        'hair': M(['#141011', '#241d1b', '#382d28', '#4b3e36'], cut=C4),
        'stone': M(['#2a2927', '#44423e', '#615e58', '#827e75', '#a29d92', '#bfb9ac'],
                   cut=[0.22, 0.40, 0.58, 0.78, 0.95], amb=0.3),
        'carve': M(['#1f1e1c', '#35332f'], cut=[0.6], amb=0.3),
        'wood': M(['#1c140e', '#34271b', '#504029', '#6d573a', '#88704d'], cut=C5),
        'rope': M(['#2a2016', '#4b3b27', '#6d5b3d', '#8b7752'], cut=C4),
        'iron': M(['#141218', '#26232a', '#3b3739', '#575049', '#7a7066', '#9c9286'],
                  cut=[0.22, 0.40, 0.58, 0.78, 0.97], spec=0.3, shine=8, rim=0.3, amb=0.16),
        'steel': M(['#25262c', '#45474e', '#6b6d72', '#95979a', '#bcbcb8'], cut=[0.25, 0.45, 0.66, 0.9],
                   spec=0.5, shine=14, rim=0.3, amb=0.22),
        'knot': M(['#09080b', '#141217', '#201d24'], cut=[0.5, 0.8], amb=0.2),
        'dark': M(['#0b0910', '#0b0910'], cut=[2]),
        'eye': M(['#a9b9b6', '#a9b9b6'], cut=[2]),
        'dust': M(['#5a5450', '#7d766c', '#9f978a'], cut=[0.45, 0.75], amb=0.5),
    }


# ------------------------------------------------------------------ placing a prop in any frame
# A prop is a list of primitives in its own local frame: (kind, mat, z, geometry, extra kwargs).  place() moves
# and turns it, then it is bound to a bone (to_bone) or drawn as world-space fx for one frame (to_fx).
def _prims():
    P = []

    def cap(mat, z, p0, p1, r0, r1=None, **kw):
        P.append(('capsule', mat, z, dict(p0=p0, p1=p1, r0=r0, r1=r0 if r1 is None else r1), kw))

    def ell(mat, z, c, rx, ry, rot=0.0, **kw):
        P.append(('ellipse', mat, z, dict(c=c, rx=rx, ry=ry, rot=rot), kw))

    def poly(mat, z, pts, **kw):
        P.append(('poly', mat, z, dict(pts=list(pts)), kw))
    return P, cap, ell, poly


def place(prims, ox, oy, ang=0.0, sx=1.0, sy=1.0, dz=0.0):
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def tp(p):
        x, y = p[0] * sx, p[1] * sy
        return (ox + x * c - y * s, oy + x * s + y * c)
    out = []
    for kind, mat, z, g, kw in prims:
        g2 = dict(g)
        if kind == 'poly':
            g2['pts'] = [tp(p) for p in g['pts']]
        elif kind == 'capsule':
            g2['p0'] = tp(g['p0']); g2['p1'] = tp(g['p1'])
            g2['r0'] = g['r0'] * sx; g2['r1'] = g['r1'] * sx
        else:
            g2['c'] = tp(g['c']); g2['rx'] = g['rx'] * sx; g2['ry'] = g['ry'] * sy
            g2['rot'] = g.get('rot', 0.0) + ang
        out.append((kind, mat, z + dz, g2, kw))
    return out


def to_bone(ch, bone, prims, group=None, dim=0.0):
    for kind, mat, z, g, kw in prims:
        kw = dict(kw)
        if group:
            kw['group'] = group
        if dim:
            kw['dim'] = max(kw.get('dim', 0.0), dim)
        ch.add(bone, kind, mat, z, **g, **kw)


def to_fx(prims, group='fx'):
    out = []
    for kind, mat, z, g, kw in prims:
        kw = dict(kw)
        kw.setdefault('group', group)
        out.append(fxshape(kind, mat, z, **g, **kw))
    return out


# ================================================================== K-MON-N01 grave-marker thief (1.76 m)
# Crouched walk under a lashed pole rack of stolen grave plaques; narrow pick in the near hand; black cord knot
# round the near wrist; dusty mauve-brown hood and ragged tunic, linen-wrapped shins.
def rack_prims():
    """the marker rack, local frame: bottom centre at (0, 0), up = -y; a lashed pole frame 11 px wide, 34 px
    tall, four stolen grave plaques in two rows, the upper ones poking out over the top bar"""
    P, cap, ell, poly = _prims()
    for y in (-9.0, -26.0):                                    # back bars (behind the plaques)
        cap('wood', 0.0, (-5.8, y), (5.8, y + 0.4), 0.5, line=False)
    # stone plaques: (x0, x1, bottom, top, top shape, tilt, sign)
    slabs = [(-4.7, -0.7, -1.8, -15.6, 'arch', -3.0, 'cross'), (0.2, 4.4, -2.4, -19.0, 'point', 4.0, 'ring'),
             (-4.9, -0.9, -16.2, -38.4, 'arch', -6.0, 'ring'), (0.5, 4.7, -19.8, -41.6, 'point', 5.0, 'cross')]
    for i, (x0, x1, yb, yt, top, tilt, sign) in enumerate(slabs):
        xc, hw = (x0 + x1) / 2, (x1 - x0) / 2
        c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))

        def R(x, y):
            dx, dy = x - xc, y - yb
            return (xc + dx * c - dy * s, yb + dx * s + dy * c)
        if top == 'arch':
            pts = [(x0, yb), (x1, yb), (x1, yt + hw)]
            for k in range(1, 6):
                a = math.radians(k * 30)
                pts.append((xc + hw * math.cos(a), yt + hw - hw * math.sin(a)))
            pts.append((x0, yt + hw))
        else:
            pts = [(x0, yb), (x1, yb), (x1, yt + hw * 1.2), (xc, yt), (x0, yt + hw * 1.2)]
        z = 1.0 + 0.02 * i
        poly('stone', z, [R(*p) for p in pts], bevel=1.0)
        ys = yt + hw * 2.0 + 1.0
        if sign == 'cross':
            cap('carve', z + 0.01, R(xc, ys - 1.2), R(xc, ys + 2.0), 0.3, line=False, flat_shade=1)
            cap('carve', z + 0.01, R(xc - 1.1, ys - 0.2), R(xc + 1.1, ys - 0.2), 0.3, line=False, flat_shade=1)
        else:
            ell('carve', z + 0.01, R(xc, ys), 1.05, 1.05, line=False, flat_shade=1)
            ell('stone', z + 0.012, R(xc, ys), 0.5, 0.5, line=False, flat_shade=3)
        cap('carve', z + 0.01, R(xc - hw * 0.5, ys + 3.4), R(xc + hw * 0.5, ys + 3.4), 0.22, line=False, flat_shade=1)
    # side poles (ends poke above the top bar) + front bars + rope lashings
    for x in (-5.4, 5.4):
        cap('wood', 2.0, (x, 0.8), (x * 0.97, -37.0), 0.72)
    for y in (-1.2, -17.6, -33.6):
        cap('wood', 2.1, (-6.2, y), (6.2, y - 0.3), 0.6)
    for x in (-5.4, 5.4):
        for y in (-1.2, -17.6, -33.6):
            ell('rope', 2.3, (x, y - 0.1), 1.0, 0.8, line=False)
    return P


RACK_REST = (-10.4, -12.6, -5.0)      # rack origin (bottom centre) on his back in the rest pose, lean angle
RACK_FLOOR = (0.0, -0.4, -7.0)        # the rack standing on the floor (the c4rack entity's own frame)


def build_graverobber():
    F = Fig(mats_kmon(), sx=1.0, sy=0.97)
    A = F.cap; E = F.ell; Pl = F.poly
    W, Wb = F.W, F.Wb
    F.bone('rack', 'torso', (-6.0, -33.0))
    # ---- legs: dark breeches, linen-wrapped shins, worn boots; far arm (sleeve + bare forearm)
    legs(F, 'woold', 'linen', 'leather', wrap='lineng', rth=(2.6, 2.2), rsh=(2.1, 1.8))
    arms(F, 'wool', 'skin', 'skin', near=False, rup=(2.0, 1.8), rfo=(1.7, 1.5))
    # ---- the rack (between the far arm and the body) and its shoulder straps
    ox, oy, ang = RACK_REST
    to_bone(F.ch, 'rack', place(rack_prims(), ox, oy * F.sy, ang, dz=12.0), group='rack')
    # ---- body: ragged tunic, back hem, belt and pouch
    Pl('skirtB', 'wool', 9.6, [(-4.6, -23.4), (-0.6, -23.4), (-0.4, -15.4), (-1.6, -13.6), (-2.6, -15.0), (-3.8, -12.8),
                                (-4.8, -14.8), (-5.4, -16.4)], bevel=1.8, dim=0.12)
    Pl('torso', 'wool', 19, [(-5.2, -37.4), (2.2, -37.6), (4.8, -34.6), (5.2, -29.6), (4.4, -23.6),
                             (-4.6, -23.6), (-5.8, -29.0), (-6.0, -34.0)], bevel=2.6)
    A('torso', 'woold', 19.4, (-4.0, -30.6), (3.6, -28.6), 0.35, line=False, flat_shade=1)
    A('torso', 'woold', 19.4, (-3.0, -27.0), (2.6, -25.8), 0.3, line=False, flat_shade=1)
    Pl('pelvis', 'wool', 18.5, [(-4.6, -25.0), (4.0, -25.0), (4.6, -17.0), (-4.8, -17.0)], bevel=1.6)
    Pl('tabard', 'wool', 27, [(-1.6, -23.6), (4.8, -23.6), (5.6, -14.2), (4.4, -11.8), (3.4, -13.8), (2.2, -11.0),
                              (1.2, -13.6), (0.0, -11.8), (-1.0, -14.2), (-2.0, -15.2)], bevel=1.8)
    A('tabard', 'woold', 27.2, (2.6, -21.0), (3.4, -13.6), 0.3, line=False, flat_shade=1)
    Pl('pelvis', 'leather', 21, [(-4.7, -25.6), (4.7, -25.6), (4.9, -23.4), (-4.8, -23.4)], bevel=1.0)
    E('pelvis', 'iron', 21.4, (2.0, -24.5), 0.8, 0.8, line=False)
    Pl('tabard', 'leather', 27.4, [(3.0, -23.0), (6.0, -23.2), (6.3, -18.6), (3.2, -18.4)], bevel=0.9)     # pouch
    A('tabard', 'leather', 27.5, (3.0, -22.2), (6.1, -22.4), 0.35, line=False, flat_shade=3)
    # rack straps: over the shoulder, across the chest, round the waist
    A('torso', 'leather', 21, (-4.6, -38.0), (3.8, -26.6), 0.72, group='rackstrap')
    A('torso', 'leather', 21, (-6.2, -27.0), (4.6, -26.2), 0.6, group='rackstrap')
    E('torso', 'iron', 21.2, (3.6, -27.0), 0.6, 0.6, group='rackstrap', line=False)
    # ---- head: deep dusty hood, face in its shadow, beard, nose
    A('head', 'skin', 29, (0.3, -38.8), (0.6, -36.0), 2.1)
    Pl('head', 'wool', 31, [(-5.8, -43.6), (-4.6, -47.6), (-0.4, -49.4), (3.6, -48.4), (5.6, -45.8), (5.6, -41.6),
                            (3.8, -37.6), (-1.0, -36.2), (-5.4, -37.2), (-6.6, -40.4)], bevel=2.2)
    E('head', 'skin', 32, (2.0, -41.8), 2.9, 3.6)
    Pl('head', 'woold', 32.4, [(0.0, -46.2), (5.4, -45.6), (5.2, -43.2), (3.0, -43.6), (0.6, -42.6)], line=False,
       flat_shade=1)                                                                  # shadow under the brim
    Pl('head', 'hair', 32.6, [(0.2, -41.0), (2.2, -40.2), (4.8, -40.6), (4.6, -38.4), (2.6, -37.0), (0.4, -38.0)],
       bevel=1.0)                                                                     # beard
    E('head', 'skin', 32.7, (4.9, -41.6), 0.8, 0.9, line=False)                         # nose
    E('head', 'eye', 32.8, (3.5, -42.9), 0.42, 0.42, line=False)
    Pl('head', 'wool', 33, [(-0.4, -49.4), (3.6, -48.4), (5.9, -45.8), (6.2, -44.0), (4.6, -44.8), (1.6, -46.4),
                            (-1.6, -46.6)], bevel=1.2)                                   # hood brim
    A('head', 'woold', 33.2, (-3.8, -46.4), (-5.2, -40.0), 0.3, line=False, flat_shade=1)
    # hood cape over the shoulders, ragged edge
    Pl('torso', 'wool', 36, [(-6.6, -38.6), (2.6, -39.0), (4.4, -36.4), (3.0, -33.0), (1.4, -34.6), (-0.4, -31.6),
                             (-2.4, -33.8), (-4.0, -31.2), (-5.6, -33.4), (-7.0, -33.0)], bevel=1.8)
    A('torso', 'woold', 36.2, (-5.6, -35.4), (2.0, -37.0), 0.35, line=False, flat_shade=1)
    # ---- near arm: ragged sleeve, bare forearm, black cord knot round the wrist
    arms(F, 'wool', 'skin', 'skin', far=False, rup=(2.0, 1.8), rfo=(1.7, 1.5))
    E('armF', 'wool', 40.6, (0.9, -34.0), 2.8, 2.5)
    Pl('armF', 'wool', 40.7, [(-1.4, -32.6), (3.2, -32.4), (3.0, -29.6), (2.0, -30.6), (1.0, -29.2), (-0.2, -30.6),
                              (-1.2, -29.8)], bevel=1.0)
    A('foreF', 'knot', 40.9, (0.0, -22.6), (3.9, -22.2), 0.8, line=False)
    A('foreF', 'knot', 41.0, (3.4, -22.4), (4.6, -20.4), 0.4, line=False)
    A('foreF', 'knot', 41.0, (3.6, -22.6), (5.2, -21.4), 0.35, line=False)
    # ---- narrow pick: ash haft, iron socket, one long point (leading side, local +y), short back spike
    A('weapon', 'wood', 41.5, W(-4.0, 0), W(16.2, 0), 0.72, raw=True, group='weapon', line=False)
    E('weapon', 'wood', 41.6, W(-4.4, 0), 0.95, 0.95, raw=True, group='weapon')
    Pl('weapon', 'iron', 42.2, [W(14.6, -2.0), W(17.6, -2.0), W(17.8, 1.8), W(14.4, 1.8)], raw=True, bevel=0.6,
       group='weapon')
    Pl('weapon', 'steel', 42.4, [W(15.0, 1.2), W(17.4, 1.2), W(17.6, 4.8), W(17.0, 8.6), W(16.0, 11.8), W(15.4, 8.4),
                                 W(15.2, 4.6)], raw=True, bevel=0.6, group='weapon')
    Pl('weapon', 'iron', 42.3, [W(15.0, -1.8), W(17.2, -1.8), W(16.8, -4.4), W(16.1, -5.2), W(15.4, -4.0)], raw=True,
       bevel=0.5, group='weapon')
    F.tip = ('weapon', W(16.0, 11.8), W(16.0, 0))
    # ---- a small blank plaque pinched in the far hand (throw windup only)
    Pl('shield', 'stone', 8.6, [Wb(-1.4, -5.0), Wb(1.8, -5.2), Wb(2.0, 0.4), Wb(-1.2, 0.6)], raw=True, bevel=0.5,
       group='plaq')
    A('shield', 'carve', 8.7, Wb(-0.4, -2.6), Wb(1.0, -2.7), 0.25, raw=True, group='plaq', line=False, flat_shade=1)
    F.muzzle = ('handB', F.hcB)
    return F


def rack_fx(ox, oy, ang, z=12.0):
    return to_fx(place(rack_prims(), ox, oy, ang, dz=z), group='rackfx')


BARE = ('rack', 'rackstrap')


def anims_graverobber(F):
    base = dict(hide=('plaq',))
    g = stance(6.0, -6.5, 2.6, torso=16, head=-12, hF=(8.5, -19.5), weapon_=14, armB=10, foreB=-30, **base)
    A = {}
    A['idle'] = breathe(g, amp=0.8, extra=lambda s: {'rack': 1.0 * s})
    wb = Q(g, fF=None, fB=None, torso=18, head=-13)
    A['walk'] = walk_cycle(wb, step=11, ticks=6, lift=2.6, arm=lambda i, ph: dict(
        armB=6 - 14 * math.cos(math.pi * i / 4), foreB=-26,
        hF=(8.0 + 1.0 * math.cos(math.pi * i / 4), -19.5 + 0.4 * abs(math.sin(math.pi * i / 4))),
        rack=1.6 * math.sin(math.pi * i / 2)))
    A['hurt'] = hurt_pair(g, hand=(-3, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(10.0, -11.0), kneel_w=70, reel_w=-60, drop_w=40, extra=dict(base))
    A['death'] = std_death(g, w_fall=20, w_lie=4, w_knee=90, w_reel=-80, extra=dict(base))
    # 묘표 곡괭이 (W 0.85 / A 0.18 / R 0.7): the pick point stood beside the head, waist bent back, a vertical
    # arc that ends with the point in the ground
    w0 = Q(g, hF=(4.0, -35.0), weapon_=-80, torso=6, head=-6, root=(-0.5, 2.2), fF=(7.0, 0), fB=(-7.0, 0))
    w1 = Q(g, hF=(-2.0, -40.0), weapon_=-112, torso=-8, head=0, root=(-1.5, 1.6), fF=(8.0, 0), fB=(-7.5, 0),
           armB=-30, foreB=-50, rack=-4)
    w2 = Q(w1, hF=(-2.6, -40.6), weapon_=-116, torso=-10, root=(-1.8, 1.5))
    a0 = Q(g, hF=(12.0, -33.0), weapon_=-28, torso=14, head=-8, root=(1.5, 2.6), fF=(11.0, 0), fB=(-7.0, 0.4, 20),
           armB=20, foreB=-20, rack=4)
    a1 = Q(a0, hF=(15.0, -18.0), weapon_=42, torso=30, head=-6, root=(2.5, 4.6), rack=6)
    r0 = Q(a1, torso=32, root=(2.6, 5.0), hF=(15.0, -16.5), weapon_=46)
    r1 = Q(g, torso=24, root=(1.5, 3.6), hF=(11.0, -20.0), weapon_=30, fF=(9.5, 0), fB=(-7.0, 0))
    A['pick'] = attack(51, 11, 42, [(14, w0), (22, w1), (15, w2)], [(5, a0), (6, a1)], [(22, r0), (20, r1)],
                       vel=(0.3, 0))
    # 빈 명패 던지기 (W 1.0 / A 0.18 / R 0.7): a blank plaque from the rack, pinched at eye level, flicked flat
    sh = dict(hide=())
    t0 = Q(g, hB=(-5.0, -45.0), armB=None, foreB=None, torso=8, head=-10, root=(0, 2.4), **sh)
    t1 = Q(g, hB=(9.0, -40.0), armB=None, foreB=None, torso=4, head=-4, root=(0, 2.0), fF=(7.5, 0), fB=(-7.0, 0), **sh)
    t2 = Q(t1, hB=(9.2, -40.5), head=-5)
    t3 = Q(g, hB=(-1.0, -36.5), armB=None, foreB=None, torso=-6, head=-2, root=(-1.0, 2.0), fF=(8.0, 0),
           fB=(-7.5, 0), **sh)
    ta = Q(g, hB=(15.0, -36.0), armB=None, foreB=None, torso=14, head=-8, root=(1.5, 2.4), fF=(9.5, 0),
           fB=(-7.0, 0.4, 20))
    tb = Q(ta, hB=(16.5, -34.5), torso=17)
    tr0 = Q(tb, hB=(13.0, -28.0), torso=18, root=(1.2, 2.6))
    A['throw'] = attack(60, 11, 42, [(12, t0), (20, t1), (14, t2), (14, t3)], [(5, ta), (6, tb)], [(22, tr0), (20, g)],
                        shoot=4, box=False)
    # short hop back
    A['backstep'] = dict(loop=False, frames=[
        (4, Q(g, root=(0, 3.6), torso=20, fF=(6, 0), fB=(-6, 0))),
        (8, Q(g, root=(-1, -2.0), torso=10, fF=(4.0, 3.5, -10), fB=(-8.0, 4.5, 10), weapon_=-20)),
        (6, Q(g, root=(0, 3.2), torso=18, fF=(6, 0), fB=(-7, 0))),
    ], vel=(-1.6, 0))
    # drop (36 ticks): shrugs the rack off and sets it down upright behind him; from tick 22 (60 %) the rack is the
    # separate c4rack entity 9 px behind him
    nob = dict(hide=('plaq',) + BARE)
    d0 = Q(g, torso=4, head=-8, root=(0, 1.2), hB=(-2.6, -36.0), armB=None, foreB=None, rack=-4)
    d1 = Q(g, torso=8, head=-6, root=(0, 3.4), hB=(-6.0, -27.0), armB=None, foreB=None, fF=(7.0, 0), fB=(-7.0, 0),
           **nob)
    d1['fx'] = rack_fx(-9.6, -6.4, -6.0)
    d2 = Q(d1, root=(0, 3.0), hB=(-6.4, -24.0))
    d2['fx'] = rack_fx(-9.0, -0.4, -7.0)
    d3 = Q(g, torso=12, head=-10, root=(0.5, 2.0), **nob)
    A['drop'] = dict(loop=False, frames=[(8, d0), (7, d1), (7, d2), (14, d3)])
    # pickup (100 ticks): crouches in front of the standing rack (the entity, 9 px behind him), arms through the
    # straps, heaves; at tick 70 the rack is his again
    c0 = Q(g, torso=22, head=-6, root=(0, 5.0), fF=(7.0, 0), fB=(-6.0, 0), hB=(-6.0, -30.0), armB=None, foreB=None,
           **nob)
    c1 = Q(c0, torso=28, head=-2, root=(0, 8.0), fF=(8.0, 0), fB=(-7.0, 0.4, 40), hB=(-7.4, -27.0),
           hF=(3.0, -26.0), weapon_=60)
    c2 = Q(c1, root=(0, 8.4), torso=30, hB=(-7.6, -26.0))
    up0 = Q(c2, hide=('plaq',), root=(0, 6.0), torso=26, head=-8, rack=-6)
    up1 = Q(g, torso=20, head=-12, root=(0, 3.6), rack=-3)
    A['pickup'] = dict(loop=False, frames=[(12, c0), (30, c1), (28, c2), (10, up0), (10, up1), (10, g)])
    # the rack on its own (drawn by the c4rack entity from this sheet)
    rk = Q(g, hide=tuple(F.skel.bones.keys()) + ('plaq', 'rack', 'rackstrap', 'floorw'))
    rk['fx'] = rack_fx(*RACK_FLOOR)
    A['rack'] = dict(loop=False, frames=[(60, rk)])
    # without the rack: the same frames and timing with the rack and straps hidden
    for nm in ('idle', 'walk', 'hurt', 'stagger', 'death', 'pick', 'throw', 'backstep'):
        src = A[nm]
        b = dict(src)
        b['frames'] = [(d, Q(p, hide=tuple(p.get('hide', ())) + BARE)) for d, p in src['frames']]
        A[nm + '_bare'] = b
    return A


def _graverobber():
    F = build_graverobber()
    return F, anims_graverobber(F), dict(range={'pick': 2.5, 'throw': 5.5})


# ================================================================== K-MON-N03 shutter-lantern inspector (1.85 m)
# Closed helm with a graduated rondel, dark indigo coat and mantle with dull brass trim, plate shins and gauntlets.
# Near arm: a box lantern carried as a shield (front louvres, bright rim when lit).  Far hand: a short narrow
# spear.  Shuttered (`*_dark`) he is a silhouette; only the white rim of the spearhead shows in the thrust windup.
def mats_lantern():
    m = mats_kmon()
    m.update({
        'indigo': M(['#111120', '#1c1c31', '#2a2a44', '#3a3958', '#4d4b6b', '#625f7d'], cut=[0.22, 0.40, 0.58, 0.78, 0.95]),
        'indigod': M(['#0d0d18', '#161626', '#212136', '#2d2c46'], cut=C4),
        'trim': M(['#2a2216', '#4a3d26', '#6e5c3a', '#918050'], cut=C4, amb=0.3),
        'plate': M(['#16161b', '#27272f', '#3d3d47', '#585862', '#77767e', '#9a98a0'],
                   cut=[0.22, 0.40, 0.58, 0.78, 0.97], spec=0.4, shine=9, rim=0.3, amb=0.16),
        'brass': M(['#241a12', '#47351f', '#6f5531', '#987a47', '#b99c62'], cut=C5, spec=0.4, shine=8),
        'shutter': M(['#1d140e', '#36281b', '#53402b', '#6f583c', '#8a7150'], cut=C5),
        'light': M(['#a49b76', '#cdc59c', '#e6e0bf', '#f6f2dc'], cut=[0.3, 0.55, 0.8], amb=0.85, rim=0.0),
        'lighthot': M(['#f2eed8', '#fbf9ee'], cut=[0.6], amb=0.95, rim=0.0),
        'rim': M(['#f6f6f0', '#f6f6f0'], cut=[2]),
        'eye': M(['#8d9590', '#8d9590'], cut=[2]),
    })
    return m


def lantern_prims():
    """the box lantern, local frame: grip (hand centre) at (0, 0), front = +x; 11 x 18 px.  Two louvred doors
    with a lit slit between them; 'shut' pieces close the slit and darken the louvre gaps."""
    P, cap, ell, poly = _prims()
    poly('shutter', 0.0, [(-1.4, -9.0), (2.0, -10.4), (2.0, 6.4), (-1.4, 5.4)], bevel=0.8, dim=0.18)   # side face
    poly('iron', 0.5, [(1.6, -10.8), (11.0, -10.8), (11.4, 7.2), (1.4, 7.2)], bevel=0.9)                # frame
    poly('light', 0.55, [(2.4, -9.8), (10.2, -9.8), (10.4, 6.2), (2.2, 6.2)], bevel=0.3, group='glow')  # lamp glow
    poly('indigod', 0.54, [(2.4, -9.8), (10.2, -9.8), (10.4, 6.2), (2.2, 6.2)], bevel=0.3, group='shut', flat_shade=1)
    for (x0, x1) in ((2.6, 5.6), (7.4, 10.2)):                                                    # two doors
        poly('shutter', 0.6, [(x0, -9.4), (x1, -9.4), (x1, 5.8), (x0, 5.8)], bevel=0.5)
        for k in range(4):
            y = -7.4 + k * 3.8
            cap('light', 0.66, (x0 + 0.5, y + 1.4), (x1 - 0.5, y + 1.4), 0.62, line=False, group='glow')
            cap('shutter', 0.7, (x0 + 0.2, y), (x1 - 0.2, y), 0.75, line=False, flat_shade=1)
    poly('plate', 0.9, [(5.4, -9.6), (7.6, -9.6), (7.6, 6.0), (5.4, 6.0)], bevel=0.5, group='shut')    # closing bar
    # the bright rim pushed forward (push windup): a hot band along the front edge
    poly('lighthot', 1.2, [(10.0, -10.6), (12.8, -9.6), (13.0, 6.2), (10.2, 7.0)], bevel=0.3, group='glowhot', line=False)
    # brass corners, cap and ring, graduated dial under the doors
    for (x, y) in ((1.8, -10.6), (11.0, -10.6), (1.6, 7.0), (11.2, 7.0)):
        ell('brass', 1.0, (x, y), 1.1, 1.1, line=False)
    poly('iron', 1.0, [(2.4, -11.0), (10.6, -11.0), (8.4, -13.6), (4.6, -13.6)], bevel=0.6)
    ell('brass', 1.1, (6.5, -14.6), 1.3, 1.1)
    ell('dark', 1.12, (6.5, -14.6), 0.55, 0.45, line=False)
    ell('brass', 1.1, (6.3, 8.6), 1.9, 1.5)
    for a in (-60, -20, 20, 60):
        r = math.radians(a + 90)
        cap('dark', 1.15, (6.3 + 1.0 * math.cos(r), 8.6 + 0.8 * math.sin(r)), (6.3 + 1.6 * math.cos(r), 8.6 + 1.3 * math.sin(r)),
            0.18, line=False)
    return P


def build_lanternman():
    F = Fig(mats_lantern(), sx=1.04, sy=1.0, skirt=[(-3.2, -23.4), (-4.6, -15.0), (-5.4, -7.0)])
    A = F.cap; E = F.ell; Pl = F.poly
    W, Wb = F.W, F.Wb
    # ---- spear in the far hand (behind the body), white rim for the dark windup
    A('pole', 'wood', 7.0, Wb(-22.0, 0), Wb(30.0, 0), 0.6, raw=True, group='spear', line=False, dim=0.1)
    A('pole', 'iron', 7.1, Wb(-22.6, 0), Wb(-20.6, 0), 0.75, raw=True, group='spear', dim=0.1)
    A('pole', 'brass', 7.1, Wb(27.6, 0), Wb(30.4, 0), 0.8, raw=True, group='spear', dim=0.1)
    head = [Wb(30.0, -0.9), Wb(33.0, -1.5), Wb(38.6, 0), Wb(33.0, 1.5), Wb(30.0, 0.9)]
    Pl('pole', 'steel', 7.3, head, raw=True, bevel=0.8, group='spear')
    rim = [Wb(29.2, -1.8), Wb(33.0, -2.6), Wb(40.4, 0), Wb(33.0, 2.6), Wb(29.2, 1.8)]
    Pl('pole', 'rim', 7.2, rim, raw=True, bevel=0.3, group='rim', line=False)
    # ---- legs: plate shins and knees, armoured boots; far arm in plate
    legs(F, 'indigod', 'plate', 'leather', knee='plate', greave='plate', rth=(2.7, 2.3), rsh=(2.2, 1.9), big_boot=1.08)
    arms(F, 'indigo', 'plate', 'plate', near=False, rup=(2.1, 1.9), rfo=(1.9, 1.7))
    # ---- long indigo coat: back panel (cloth chain), body, front panel to mid-shin with brass trim
    for k, (pts, z) in enumerate(((((-3.4, -23.6), (0.4, -23.6), (0.0, -15.0), (-4.6, -15.2)), 8.6),
                                  (((-4.6, -15.4), (0.0, -15.2), (-0.6, -6.8), (-5.6, -7.2)), 8.7))):
        Pl('skirt%d' % k, 'indigo', z, list(pts), bevel=1.6, group='skirt', dim=0.14)
    Pl('skirt1', 'trim', 8.8, [(-5.6, -8.4), (-0.4, -8.0), (-0.5, -6.8), (-5.6, -7.2)], bevel=0.4, group='skirt',
       line=False, dim=0.1)
    Pl('torso', 'indigo', 19, [(-5.4, -37.6), (2.4, -38.0), (5.0, -34.8), (5.4, -29.6), (4.8, -23.6),
                               (-4.8, -23.6), (-5.8, -29.0), (-6.0, -34.0)], bevel=2.8)
    A('torso', 'trim', 19.4, (4.2, -35.6), (4.6, -24.4), 0.45, line=False)               # coat front edge
    for y in (-33.0, -30.0, -27.0):
        A('torso', 'trim', 19.5, (2.8, y), (4.2, y - 0.2), 0.25, line=False, flat_shade=2)   # tick marks
    Pl('pelvis', 'indigo', 18.5, [(-4.8, -25.0), (4.2, -25.0), (4.8, -17.0), (-5.0, -17.0)], bevel=1.6)
    Pl('tabard', 'indigo', 27, [(-1.6, -23.6), (4.8, -23.6), (5.8, -7.0), (-1.4, -7.4)], bevel=1.8)
    A('tabard', 'trim', 27.3, (-1.2, -8.2), (5.6, -7.8), 0.55, line=False)
    A('tabard', 'trim', 27.3, (4.8, -22.6), (5.6, -8.6), 0.4, line=False)
    for y in (-19.0, -15.0, -11.0):
        A('tabard', 'trim', 27.4, (3.4, y), (5.0, y - 0.3), 0.22, line=False, flat_shade=2)
    A('tabard', 'indigod', 27.2, (1.2, -21.4), (1.6, -9.0), 0.3, line=False, flat_shade=1)
    Pl('pelvis', 'leather', 21, [(-4.9, -25.6), (4.9, -25.6), (5.1, -23.4), (-5.0, -23.4)], bevel=1.0)
    Pl('pelvis', 'brass', 21.3, [(2.4, -25.8), (4.2, -25.8), (4.2, -23.2), (2.4, -23.2)], bevel=0.5)
    # ---- closed helm: rounded skull, visor with a slit, graduated brass rondel, low crest
    A('head', 'indigod', 29, (0.2, -38.6), (0.4, -36.0), 2.6)
    E('head', 'plate', 33, (-0.2, -44.0), 4.6, 4.7)
    Pl('head', 'plate', 33.4, [(0.6, -46.4), (4.4, -45.8), (5.6, -43.4), (5.4, -39.4), (3.2, -38.0), (0.0, -38.4)],
       bevel=1.6)                                                                          # visor
    A('head', 'dark', 33.8, (1.6, -43.6), (5.4, -43.4), 0.5, line=False)
    E('head', 'eye', 34.0, (4.2, -43.5), 0.45, 0.4, line=False)
    for y in (-41.4, -40.0):
        A('head', 'dark', 33.7, (2.6, y), (5.0, y + 0.1), 0.22, line=False, flat_shade=0)
    Pl('head', 'plate', 33.2, [(-3.6, -48.6), (1.4, -49.2), (2.8, -48.4), (-2.6, -47.2)], bevel=0.6)   # crest
    E('head', 'brass', 34.2, (-1.0, -43.2), 1.9, 1.9)                                     # rondel
    E('head', 'dark', 34.3, (-1.0, -43.2), 0.5, 0.5, line=False)
    for a in range(0, 360, 45):
        r = math.radians(a)
        A('head', 'dark', 34.4, (-1.0 + 1.1 * math.cos(r), -43.2 + 1.1 * math.sin(r)),
          (-1.0 + 1.6 * math.cos(r), -43.2 + 1.6 * math.sin(r)), 0.15, line=False)
    # ---- mantle over the shoulders with a brass clasp
    Pl('torso', 'indigo', 36, [(-6.8, -38.8), (2.6, -39.4), (4.6, -37.0), (3.8, -34.0), (1.6, -33.4), (-1.4, -32.4),
                               (-4.4, -32.8), (-7.0, -33.6)], bevel=2.0)
    A('torso', 'trim', 36.3, (-6.6, -33.8), (3.6, -34.2), 0.42, line=False)
    E('torso', 'brass', 36.5, (2.8, -37.4), 1.15, 1.15)
    E('torso', 'dark', 36.6, (2.8, -37.4), 0.4, 0.4, line=False)
    # ---- near arm in plate, lantern on the near hand (in front of everything)
    arms(F, 'indigo', 'plate', 'plate', far=False, rup=(2.1, 1.9), rfo=(1.9, 1.7))
    E('armF', 'plate', 40.6, (0.8, -34.2), 3.1, 2.7)
    A('armF', 'plate', 40.8, (-1.4, -33.0), (2.8, -33.4), 0.4, line=False, flat_shade=1)
    hx, hy = F.hcF
    to_bone(F.ch, 'weapon', place(lantern_prims(), hx, hy, 0.0, dz=43.0), group='lantern')
    # group fix-up: the glow / shut / glowhot pieces keep their own group names for hiding
    for sh in F.ch.shapes:
        if sh.bone != 'weapon' or sh.group != 'lantern':
            continue
        if sh.mat in ('light', 'lighthot'):
            sh.group = 'glowhot' if sh.mat == 'lighthot' else 'glow'
        elif (sh.mat == 'indigod') or (sh.mat == 'plate' and sh.kind == 'poly' and abs(sh.z - 43.9) < 0.01):
            sh.group = 'shut'
    F.tip = ('pole', Wb(38.6, 0), Wb(20.0, 0))
    return F


DARK = 0.88                               # how far the shuttered figure sinks toward the silhouette colour
LIT = ('shut', 'glowhot', 'rim')          # hidden while lit
SHUT = ('glow', 'glowhot', 'rim')         # hidden while shuttered


def anims_lanternman(F):
    g = stance(6.0, -6.0, 1.2, torso=4, head=-2, hF=(6.5, -27.0), weapon_=0, hB=(-1.4, -22.0), pole_=-88,
               hide=LIT)
    A = {}
    A['idle'] = breathe(g, amp=0.7, arm_keys=())
    wb = Q(g, fF=None, fB=None, torso=6)
    A['walk'] = walk_cycle(wb, step=10, ticks=7, lift=2.2, arm=lambda i, ph: dict(
        hF=(6.5 + 0.5 * math.cos(math.pi * i / 4), -27.0 + 0.5 * abs(math.sin(math.pi * i / 4))),
        hB=(-1.4 + 0.8 * math.cos(math.pi * i / 4), -22.0)))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(9.0, -15.0), kneel_w=40, reel_w=-30, drop_w=20,
                               extra=dict(hB=(-4.0, -20.0), pole_=-60, armB=None, foreB=None, hide=LIT))
    A['death'] = std_death(g, w_fall=30, w_lie=80, w_knee=40, w_reel=-40,
                           extra=dict(pole_=-30, hide=LIT), lie_extra=dict(pole_=10))
    # 등롱 밀기 (W 0.9 / A 0.18 / R 1.1): the back shutters fold and the bright rim runs to the front edge; the lit
    # lantern is shoved out (flash: c4flash entity); heavy
    hot = dict(hide=('shut', 'rim'))
    p0 = Q(g, hF=(4.0, -26.0), torso=-4, head=-2, root=(-1.0, 1.8), fF=(7.5, 0), fB=(-7.0, 0), **hot)
    p1 = Q(p0, hF=(2.4, -27.0), torso=-8, root=(-1.6, 2.4), weapon_=-4)
    p2 = Q(p1, hF=(2.0, -27.4), torso=-9, root=(-1.8, 2.5))
    pa = Q(g, hF=(14.5, -27.5), torso=16, head=-6, root=(2.5, 2.6), fF=(11.0, 0), fB=(-7.0, 0.4, 20), weapon_=2,
           hide=LIT)
    pb = Q(pa, hF=(16.0, -27.0), torso=19, root=(3.0, 2.8))
    pr0 = Q(pb, hF=(15.0, -25.0), torso=20, root=(3.0, 3.2), weapon_=6)
    pr1 = Q(g, hF=(10.0, -26.0), torso=12, root=(1.5, 2.2), fF=(9.0, 0), fB=(-7.0, 0))
    A['push'] = attack(54, 11, 66, [(14, p0), (24, p1), (16, p2)], [(5, pa), (6, pb)], [(36, pr0), (30, pr1)],
                       parts=['lantern', 'glow'], tips=False, box=[8, -40, 30, 32])
    # 차광 뒤 찌르기 (W 0.9 / A 0.18 / R 0.7), drawn shuttered: spear brought level at the hip, only its white rim
    # shows through the windup; a long thrust
    dk = dict(dark=DARK)
    rimv = dict(hide=('glow', 'glowhot'))
    t0 = Q(g, hB=(-3.0, -25.0), pole_=-6, torso=0, root=(-0.5, 1.6), fF=(8.0, 0), fB=(-7.0, 0), hF=(5.5, -28.0),
           **rimv, **dk)
    t1 = Q(t0, hB=(-5.0, -25.4), pole_=-3, torso=-3, root=(-1.4, 2.2))
    t2 = Q(t1, pole_=-5, hB=(-5.2, -25.6))
    ta = Q(g, hB=(13.0, -27.0), pole_=-2, torso=14, head=-6, root=(4.0, 3.0), fF=(13.0, 0), fB=(-8.0, 0.4, 22),
           hF=(9.0, -29.0), hide=SHUT, **dk)
    tb = Q(ta, hB=(16.0, -27.0), torso=17, root=(5.0, 3.2))
    tr0 = Q(tb, hB=(13.0, -26.0), pole_=4, torso=16, root=(4.5, 3.4))
    tr1 = Q(g, hB=(3.0, -24.0), pole_=-40, torso=8, root=(1.5, 2.2), hide=SHUT, **dk)
    # the box is the front of the spear only (a narrow line at the height of the point; the butt does no harm)
    A['thrust'] = attack(54, 11, 42, [(14, t0), (24, t1), (16, t2)], [(5, ta), (6, tb)], [(24, tr0), (18, tr1)],
                         parts=['spear'], tipdef=F.tip, box=[18, -33, 40, 8])
    # shade (30 ticks; dark from tick 18): lantern drawn in, the louvre door shut, he sinks into a silhouette
    s0 = Q(g, hF=(5.0, -28.5), weapon_=-6, torso=2, root=(-0.4, 1.6))
    s1 = Q(s0, hF=(4.0, -29.0), hide=SHUT, dark=0.45)
    s2 = Q(s0, hF=(5.0, -27.6), weapon_=0, hide=SHUT, dark=DARK)
    A['shade'] = dict(loop=False, frames=[(9, s0), (9, s1), (12, s2)])
    # relight (66 ticks; lit from tick 46): spear grounded, the hand leaves the grip to open the door
    gd = Q(g, hide=SHUT, dark=DARK)
    l0 = Q(gd, hF=(4.0, -21.0), weapon_=10, torso=8, head=6, root=(0, 2.4), hB=(-1.0, -24.0))
    l1 = Q(l0, hF=(3.4, -20.4), weapon_=14, head=8)
    l2 = Q(l0, hide=LIT, dark=0.0, weapon_=8, head=4)
    A['relight'] = dict(loop=False, frames=[(10, Q(gd, root=(0, 1.8), torso=6)), (18, l0), (18, l1), (10, l2),
                                            (10, Q(g, torso=6, root=(0, 1.6)))])
    # shuttered variants (same frames and timing): idle, walk, hurt
    for nm in ('idle', 'walk', 'hurt'):
        src = A[nm]
        b = dict(src)
        b['frames'] = [(d, Q(p, hide=SHUT, dark=DARK)) for d, p in src['frames']]
        A[nm + '_dark'] = b
    return A


def _lanternman():
    F = build_lanternman()
    return F, anims_lanternman(F), dict(range={'push': 2.4, 'thrust': 3.6})


# ================================================================== K-MON-N04 cliff ram (2.3 m to the horn tops)
# Big ash-white goat: long legs, broad chest, short coat, a beard, dark hooves and two ridged horns sweeping up and
# back.  ~62 px nose to rump, back at ~38 px, horn tops at ~58 px.
RAM_LEGS = {
    'fN': [(13.0, -28.0), (11.4, -19.0), (13.4, -9.6), (13.8, -3.2), (16.6, -0.4)],
    'hN': [(-18.0, -30.0), (-12.4, -20.0), (-18.8, -10.6), (-17.6, -3.2), (-15.0, -0.4)],
}
RAM_LEGS['fF'] = [(x - 3.0, y) for x, y in RAM_LEGS['fN']]
RAM_LEGS['hF'] = [(x + 2.8, y) for x, y in RAM_LEGS['hN']]
RAM_TAIL = [(-25.6, -35.0), (-28.0, -37.8), (-29.4, -38.8)]
RAM_HORN = [(23.4, -48.0), (21.4, -52.4), (17.4, -55.6), (12.4, -56.8), (7.6, -55.6), (4.0, -52.4), (2.4, -48.4),
            (2.6, -45.0)]


def mats_ram():
    m = mb.mats_remnant()
    m.update({
        'coat': mb.M(['#36332f', '#55514b', '#77726a', '#989288', '#b5aea1', '#cbc4b6'],
                     cut=[0.22, 0.42, 0.60, 0.78, 0.94], rim=0.22, amb=0.3),
        'coatd': mb.M(['#211f1d', '#3a3733', '#57534d', '#77726a', '#948e83'], cut=[0.26, 0.45, 0.64, 0.86], rim=0.18, amb=0.28),
        'shag': mb.M(['#36332f', '#5c5851', '#837e74', '#a8a296', '#c9c2b4'], cut=[0.24, 0.45, 0.66, 0.88], rim=0.25, amb=0.32),
        'horn': mb.M(['#1d1915', '#342d26', '#51473b', '#6f6351', '#8a7e69', '#a39780'],
                     cut=[0.22, 0.40, 0.58, 0.78, 0.95], spec=0.25, shine=8, rim=0.25, amb=0.24),
        'hornd': mb.M(['#16130f', '#2a241e'], cut=[0.6]),
        'hoof': mb.M(['#121014', '#221e22', '#35302f', '#4a4440'], cut=[0.3, 0.55, 0.8], spec=0.3, shine=8, amb=0.2),
        'eye': mb.M(['#8f8667', '#8f8667'], cut=[2]),
        'nose': mb.M(['#1e1a1a', '#332d2b', '#4a4240'], cut=[0.45, 0.75]),
    })
    return m


def horn_shapes(A, bone, pts, z, dim=0.0, g='horn'):
    """a thick ridged horn along pts, tapering from the base"""
    n = len(pts)
    for k in range(n - 1):
        r0 = 2.7 - 2.0 * k / (n - 1); r1 = 2.7 - 2.0 * (k + 1) / (n - 1)
        A(bone, 'capsule', 'horn', z + 0.01 * k, p0=pts[k], p1=pts[k + 1], r0=r0, r1=r1, normal='tube', group=g, dim=dim)
    for k in range(1, n - 2):                       # ridges across the horn
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
        for t in (0.3, 0.75):
            cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L, dx / L
            r = 2.6 - 2.0 * (k + t) / (n - 1)
            A(bone, 'capsule', 'hornd', z + 0.2, p0=(cx + nx * r * 0.9, cy + ny * r * 0.9),
              p1=(cx - nx * r * 0.5, cy - ny * r * 0.5), r0=0.22, group=g, line=False, flat_shade=1, dim=dim)


def build_cliffram():
    s = QuadSkel()
    s.bone('body', None, (0, -30), (6, -30))
    s.bone('chest', 'body', (2, -30), (14, -30))
    s.bone('hips', 'body', (-2, -30), (-18, -30))
    s.bone('neck', 'chest', (15.0, -33.0), (23.0, -44.0))
    s.bone('head', 'neck', (23.0, -44.0), (34.0, -40.5))
    s.bone('jaw', 'head', (27.0, -41.4), (33.4, -39.4))
    s.bone('hornN', 'head', (23.6, -48.0), (14.8, -58.6))
    s.bone('hornF', 'head', (22.4, -48.6), (13.6, -59.0))
    s.bone('ear', 'head', (21.8, -46.0), (17.0, -45.0))
    s.chain('tail', 'hips', RAM_TAIL)
    legs = RAM_LEGS
    for k, j in legs.items():
        s.leg(k, 'chest' if k[0] == 'f' else 'hips', j, +1 if k[0] == 'f' else -1)
    ch = Beast(s, mats_ram(), mb.OUTLINE)
    A = ch.add
    far = 0.24

    def leg_shapes(k, z, dim):
        j = legs[k]
        g = k
        ln = dim > 0       # the far legs keep their inner line against the body, the near ones blend in
        if k[0] == 'f':
            A(k + '_up', 'ellipse', 'coat', z + 0.2, c=(j[0][0] - 0.2, j[0][1] + 2.4), rx=3.4, ry=4.8, rot=-8, group=g, dim=dim,
              line=ln)
            A(k + '_up', 'capsule', 'coat', z, p0=j[0], p1=j[1], r0=2.8, r1=1.8, group=g, dim=dim, line=ln, normal='tube')
            A(k + '_lo', 'capsule', 'coat', z, p0=j[1], p1=j[2], r0=1.7, r1=1.2, group=g, dim=dim, normal='tube')
        else:
            A(k + '_up', 'ellipse', 'coat', z + 0.2, c=(j[0][0] + 1.6, j[0][1] + 4.0), rx=4.4, ry=6.0, rot=20, group=g, dim=dim,
              line=ln)
            A(k + '_up', 'capsule', 'coat', z, p0=j[0], p1=j[1], r0=3.2, r1=2.0, group=g, dim=dim, line=ln, normal='tube')
            A(k + '_lo', 'capsule', 'coat', z, p0=j[1], p1=j[2], r0=1.8, r1=1.2, group=g, dim=dim, normal='tube')
        A(k + '_met', 'capsule', 'coatd', z, p0=j[2], p1=j[3], r0=1.15, r1=1.05, group=g, dim=dim, normal='tube')
        fx, fy = j[3]
        A(k + '_ft', 'poly', 'hoof', z + 0.2, pts=[(fx - 1.6, fy - 0.6), (fx + 1.4, fy - 0.8), (fx + 3.4, fy + 2.4),
                                                    (fx + 3.0, fy + 3.2), (fx - 1.4, fy + 3.2)], bevel=0.7, group=g, dim=dim)
        A(k + '_ft', 'capsule', 'hoof', z + 0.25, p0=(fx + 0.8, fy + 0.6), p1=(fx + 1.2, fy + 3.0), r0=0.2,
          group=g, dim=dim, line=False, flat_shade=0)

    leg_shapes('fF', 6, far)
    leg_shapes('hF', 5, far)
    horn_shapes(A, 'hornF', [(x - 1.2, y - 0.6) for x, y in RAM_HORN], 7.5, dim=0.3, g='hornF')
    # tail: short, upturned
    t = s.chains['tail']
    tube(A, t, RAM_TAIL, [1.6, 1.3, 0.8], 'coat', 9, group='tail')
    A(t[1], 'poly', 'shag', 9.2, pts=[(-27.0, -36.4), (-29.6, -40.0), (-30.4, -38.0), (-29.0, -36.2)], bevel=0.6,
      group='tail', line=False)
    # torso: broad deep chest, short barrel, round rump
    A('hips', 'ellipse', 'coat', 20, c=(-17.4, -31.0), rx=8.4, ry=7.6, group='torso')
    A('body', 'capsule', 'coat', 19.8, p0=(-12.0, -30.4), p1=(5.0, -30.0), r0=7.6, r1=8.2, group='torso', normal='tube')
    A('chest', 'ellipse', 'coat', 20.2, c=(10.6, -30.0), rx=8.6, ry=8.8, group='torso')
    A('body', 'poly', 'coatd', 20.4, pts=[(-12.0, -24.0), (-4.0, -22.6), (4.0, -22.4), (8.0, -23.2), (4.0, -24.4),
                                          (-4.0, -24.6), (-11.0, -25.6)], bevel=0.8, group='torso', line=False)   # belly shade
    A('body', 'capsule', 'coatd', 20.5, p0=(-5.0, -35.6), p1=(-2.6, -31.0), r0=0.3, group='torso', line=False, flat_shade=2)
    # near legs
    leg_shapes('hN', 30, 0)
    leg_shapes('fN', 31, 0)
    # neck: thick, a shaggy fringe down the front
    A('neck', 'capsule', 'coat', 24, p0=(13.6, -31.6), p1=(23.0, -44.0), r0=6.0, r1=3.8, group='neck', line=False)
    A('neck', 'poly', 'shag', 24.4, pts=[(18.6, -36.0), (21.6, -38.4), (22.6, -33.8), (21.2, -30.4), (19.6, -26.6),
                                         (18.4, -29.0), (17.0, -25.8), (16.2, -30.0)], bevel=1.0, group='neck', line=False)
    # head: long goat face, ear, eye, nostril, beard
    A('jaw', 'capsule', 'coat', 33, p0=(27.0, -41.0), p1=(33.0, -39.6), r0=1.4, r1=1.0, group='head')
    A('jaw', 'poly', 'shag', 33.2, pts=[(28.0, -40.0), (31.6, -39.4), (31.0, -35.8), (30.0, -33.2), (29.0, -35.6),
                                        (27.6, -37.4)], bevel=0.8, group='head')   # beard
    A('head', 'ellipse', 'coat', 34, c=(24.6, -45.4), rx=3.8, ry=3.4, group='head')
    A('head', 'capsule', 'coat', 34, p0=(25.6, -44.8), p1=(33.6, -41.4), r0=2.4, r1=1.6, group='head')
    A('head', 'ellipse', 'nose', 34.3, c=(33.4, -41.8), rx=0.6, ry=0.5, group='head', line=False)
    A('head', 'capsule', 'coatd', 34.2, p0=(27.2, -46.6), p1=(32.4, -43.2), r0=0.35, group='head', line=False, flat_shade=1)
    A('head', 'ellipse', 'dark', 34.5, c=(26.2, -46.2), rx=0.95, ry=0.7, group='head', line=False)
    A('head', 'ellipse', 'eye', 34.6, c=(26.4, -46.3), rx=0.5, ry=0.32, group='eyeglint', line=False)
    A('ear', 'poly', 'coat', 33.6, pts=[(22.4, -46.8), (17.2, -46.4), (16.2, -45.2), (21.8, -44.6)], bevel=0.8,
      group='head')
    horn_shapes(A, 'hornN', RAM_HORN, 36.0, g='hornN')
    return ch


def ram_gait(u, v, T, duty, phases, lift_f, lift_h, fold_f, fold_h, cap=30.0):
    S = min(v * duty * T, cap)
    return {leg: gait(u, ph, S, lift_f if leg[0] == 'f' else lift_h, duty, fold_f if leg[0] == 'f' else fold_h,
                      droop=24 if leg[0] == 'f' else 14) for leg, ph in phases.items()}


def ram_dust(x, d, k=0):
    return mb.dust_puff(x, 0.0, d, n=3 + k)


def cliffram_anims():
    A = {}
    stand = {'ik': {k: (0, 0) for k in ('fN', 'fF', 'hN', 'hF')}}
    S = lambda **kw: merge(stand, kw)
    A['idle'] = dict(loop=True, frames=[
        (14, S(root=(0, 0.2))),
        (12, S(root=(0, 0.6), neck=1, head=1, scale={'chest': (1, 1.02), 'body': (1, 1.02)})),
        (14, S(root=(0, 0.8), neck=2, head=2, jaw=3, ear=-8, scale={'chest': (1, 1.04), 'body': (1, 1.03)})),
        (12, S(root=(0, 0.4), neck=1, head=1, ear=4)),
    ])
    # walk: lateral-sequence stride, 0.7 px/tick (enemies_c4.js cliffram walk 0.7)
    T_, v = 32, 0.7
    fr = []
    for i in range(8):
        u = i / 8
        ik = ram_gait(u, v, T_, 0.62, {'hN': 0.0, 'fN': 0.75, 'hF': 0.5, 'fF': 0.25}, 2.8, 2.4, 56, 24)
        fr.append((4, {'ik': ik, 'root': (0, 0.3 + 0.5 * math.cos(4 * math.pi * u)), 'neck': 2 * math.sin(4 * math.pi * u),
                       'head': 1, 'body': 1.0 * math.sin(2 * math.pi * u), 'tail0': -6 + 6 * math.sin(2 * math.pi * u)}))
    A['walk'] = dict(loop=True, vel=(v, 0), frames=fr)
    # run: a heavy trot, 1.4 px/tick
    T_, v = 24, 1.4
    fr = []
    for i in range(6):
        u = i / 6
        ik = ram_gait(u, v, T_, 0.5, {'fN': 0.0, 'hF': 0.0, 'fF': 0.5, 'hN': 0.5}, 4.4, 3.6, 70, 30)
        fr.append((4, {'ik': ik, 'root': (0, 0.2 - 1.2 * abs(math.sin(2 * math.pi * u))), 'neck': 4 - 3 * math.cos(4 * math.pi * u),
                       'head': 2, 'body': 1.5 * math.sin(4 * math.pi * u), 'tail0': -12}))
    A['run'] = dict(loop=True, vel=(v, 0), frames=fr)
    # stamp (54 ticks; the hooves land at 30 % and 62 %: ticks 16 and 33): first meeting, no attack
    up = S(root=(0, -0.4), neck=-6, head=-4, ik={'fN': (2.0, -7.0, 60, 40), 'fF': (0, 0), 'hN': (0, 0), 'hF': (0, 0)})
    dn = S(root=(0, 1.2), neck=6, head=4, ik={'fN': (3.0, 0), 'fF': (0, 0), 'hN': (0, 0), 'hF': (0, 0)}, fx=ram_dust(17.0, 1))
    A['stamp'] = dict(loop=False, frames=[(8, S(root=(0, 0.6), neck=2)), (8, up), (8, dn), (9, up),
                                          (10, merge(dn, {'fx': ram_dust(17.0, 1, 1)})), (11, S(root=(0, 0.6), neck=4, head=2))])
    # 뿔 돌진 charge (W 1.2 / A 0.18 / R 1.4): stamps twice, horn tips to the ground, then a low straight run
    lowh = {'neck': 50, 'head': 22, 'ear': 12}      # head down at chest height, the horn curls forward like a ram's beam
    c_up = merge(up, {'neck': 12, 'head': 8})
    c_dn = merge(dn, {'neck': 26, 'head': 14})
    coil = S(root=(-1.5, 2.4), body=4, chest=3, hips=6, tail0=-20,
             ik={'fN': (3.0, 0), 'fF': (1.0, 0), 'hN': (4.0, 0, 20, 0), 'hF': (5.0, 0, 20, 0)}, **lowh)
    coil2 = merge(coil, {'root': (-2.2, 3.0), 'neck': 56, 'head': 26, 'fx': ram_dust(-18.0, -1)})
    la = {'root': (3.0, 1.2), 'body': -4, 'chest': -2, 'hips': 4, 'neck': 50, 'head': 20, 'ear': 14, 'tail0': -26,
          'ik': {'fN': (12.0, -5.0, 40, 30), 'fF': (9.0, -3.0, 60, 30), 'hN': (-9.0, -1.0, 30, 10), 'hF': (-7.0, 0, 20, 0)}}
    lb = merge(la, {'root': (5.0, 1.6), 'body': -2, 'ik': {'fN': (14.0, -1.0, 10, 10), 'fF': (11.0, -2.0, 30, 20),
                                                            'hN': (-7.0, -2.0, 40, 20), 'hF': (-5.0, -1.0, 30, 10)}})
    gal = []
    for i in range(3):
        u = i / 3
        ik = ram_gait(u, 4.0, 18, 0.36, {'hN': 0.0, 'hF': 0.9, 'fN': 0.5, 'fF': 0.4}, 4.6, 4.0, 80, 40, cap=26)
        gal.append((6, {'ik': ik, 'root': (0, 1.0 - 1.6 * math.sin(2 * math.pi * u)), 'neck': 48, 'head': 20, 'ear': 14,
                        'tail0': -24, 'body': 3 * math.cos(2 * math.pi * u)}))
    brake = {'root': (3.0, 3.4), 'body': 8, 'chest': 5, 'hips': -4, 'neck': 34, 'head': 14, 'tail0': -10,
             'ik': {'fN': (11.0, 0, -20, -10), 'fF': (9.0, 0, -20, -10), 'hN': (-2.0, 0, 20, 0), 'hF': (0.0, 0, 10, 0)},
             'fx': ram_dust(20.0, 1, 1)}
    A['charge'] = dict(loop=False, hit=(6, 8), hitparts=['head', 'jaw', 'hornN', 'hornF'], frames=[
        (10, c_up), (8, c_dn), (10, c_up), (8, merge(c_dn, {'fx': ram_dust(17.0, 1, 1)})), (20, coil), (16, coil2),
        (5, la), (6, lb),
        gal[0], gal[1], gal[2],
        (20, brake), (24, S(root=(1.5, 1.6), body=3, neck=10, head=4, ik={'fN': (5.0, 0), 'fF': (3.0, 0), 'hN': (0, 0), 'hF': (0, 0)})),
        (22, S(root=(0.5, 0.6), neck=2, head=1)),
    ])
    # 뒷발 차기 kick (W 0.9 / A 0.18 / R 1.1): tail up, hind knees fold, both hind hooves thrown back
    k0 = S(root=(1.0, 1.6), body=-6, hips=-8, neck=-6, head=-10, tail0=-40, tail1=-20,
           ik={'fN': (1.0, 0), 'fF': (0, 0), 'hN': (3.0, -1.0, 40, 20), 'hF': (3.5, -0.6, 40, 20)})
    k1 = merge(k0, {'root': (2.0, 3.0), 'body': -10, 'hips': -12, 'neck': -10, 'head': -14,
                    'ik': {'fN': (1.0, 0), 'fF': (0, 0), 'hN': (5.0, -3.0, 70, 40), 'hF': (5.5, -2.4, 70, 40)}})
    ka = {'root': (2.0, 1.0), 'body': 12, 'chest': 4, 'hips': 18, 'neck': 20, 'head': 10, 'tail0': -34,
          'ik': {'fN': (3.0, 0), 'fF': (2.0, 0), 'hN': (-18.0, -20.0, -80, -40), 'hF': (-16.0, -17.0, -80, -40)},
          'fx': ram_dust(-12.0, -1)}
    kb = merge(ka, {'root': (2.4, 1.2), 'hips': 20,
                    'ik': {'fN': (3.0, 0), 'fF': (2.0, 0), 'hN': (-21.0, -17.0, -90, -50), 'hF': (-19.0, -14.0, -90, -50)}})
    A['kick'] = dict(loop=False, hit=(2, 4), hitparts=['hN', 'hF', 'hN_ft', 'hF_ft'], frames=[
        (24, k0), (30, k1), (5, ka), (6, kb),
        (20, S(root=(3.0, 2.4), body=6, hips=6, tail0=-14, ik={'fN': (2.0, 0), 'fF': (1.0, 0), 'hN': (-6.0, -4.0, -20, -10),
                                                               'hF': (-5.0, -3.0, -20, -10)})),
        (24, S(root=(1.5, 1.4), body=2, ik={'fN': (1.0, 0), 'fF': (0.5, 0), 'hN': (-1.0, 0), 'hF': (-0.5, 0)})),
        (22, S(root=(0.5, 0.4))),
    ])
    # stun (loop, 1.4 s in the sim): dazed after a wall, head low and swaying, legs splayed
    dz = S(root=(-1.0, 2.6), body=-2, neck=30, head=30, ear=20, tail0=10,
           ik={'fN': (4.0, 0, -10, 0), 'fF': (-2.0, 0, 10, 0), 'hN': (-2.0, 0), 'hF': (2.0, 0)})
    A['stun'] = dict(loop=True, frames=[
        (14, dz), (12, merge(dz, {'neck': 26, 'head': 22, 'root': (-0.6, 2.2), 'body': 2})),
        (14, merge(dz, {'neck': 34, 'head': 36, 'root': (-1.2, 2.9), 'body': -3})),
        (12, merge(dz, {'neck': 28, 'head': 26, 'root': (-0.8, 2.4)})),
    ])
    # leap (crouch 18 ticks, then airborne until it lands; last frame held)
    cr = S(root=(-1.0, 4.0), body=-6, chest=-2, hips=-6, neck=-6, head=-8, tail0=-16,
           ik={'fN': (1.0, 0, -20, 0), 'fF': (0, 0, -20, 0), 'hN': (3.0, 0, 30, 0), 'hF': (3.5, 0, 30, 0)})
    air = {'root': (0, -2.0), 'body': -12, 'chest': -6, 'hips': -4, 'neck': -8, 'head': -6, 'tail0': -20,
           'ik': {'fN': (4.0, -9.0, 80, 60), 'fF': (2.0, -8.0, 80, 60), 'hN': (-6.0, -2.0, -40, -20), 'hF': (-4.0, -2.0, -40, -20)}}
    A['leap'] = dict(loop=False, frames=[(8, merge(stand, {'root': (0, 1.0)})), (10, cr), (60, air)])
    A['hurt'] = dict(loop=False, vel=(-1.0, 0), frames=[
        (4, S(root=(-1.6, 0.6), body=-5, neck=-12, head=-10, jaw=10, tail0=12,
              ik={'fN': (-1.0, -1.6, 30, 10), 'fF': (0, 0), 'hN': (-1.0, 0), 'hF': (0, 0)})),
        (10, S(root=(-0.8, 0.8), body=-2, neck=2, head=0, jaw=4, tail0=4)),
    ])
    sit = {'root': (-1.0, 6.0), 'body': -12, 'chest': 2, 'hips': -10, 'neck': 26, 'head': 20, 'jaw': 8, 'tail0': 20,
           'ik': {'fN': (1.5, 0), 'fF': (0.5, 0), 'hN': (1.0, 0, 60, -30), 'hF': (2.0, 0, 60, -30)}}
    A['stagger'] = dict(loop=True, frames=[
        (30, sit), (18, merge(sit, {'root': (-1.0, 6.6), 'neck': 32, 'head': 26, 'jaw': 12})),
        (26, merge(sit, {'root': (-1.0, 6.2), 'neck': 22, 'head': 14})), (22, merge(sit, {'neck': 24, 'head': 22})),
    ])
    sk = build_cliffram().skel
    dead = {'root': (2.0, 19.0), 'body': -4, 'chest': 2, 'hips': 0, 'neck!': 40, 'head!': 30, 'jaw': 8, 'tail0': 30,
            'hide': ('eyeglint',), 'settle': ['torso', 'head', 'neck', 'hornN']}
    dead.update(leg_dirs(sk, 'fN', (20, 10, 4, 40)))
    dead.update(leg_dirs(sk, 'fF', (32, 20, 12, 50)))
    dead.update(leg_dirs(sk, 'hN', (166, 174, 178, 190)))
    dead.update(leg_dirs(sk, 'hF', (154, 164, 170, 180)))
    A['death'] = dict(loop=False, frames=[
        (8, S(root=(-1.4, 0.0), body=-10, chest=-6, neck=-16, head=-12, jaw=14, tail0=10,
              ik={'fN': (1.0, -2.6, 40, 20), 'fF': (-1.0, -1.0, 30, 10), 'hN': (-1.0, 0), 'hF': (0.5, 0)})),
        (10, S(root=(0.0, 8.0), body=6, chest=8, neck=30, head=16, jaw=10,
               ik={'fN': (5.0, 0, -40, -20), 'fF': (3.0, 0, -40, -20), 'hN': (-3.0, 0, 50, -20), 'hF': (-1.0, 0, 50, -20)})),
        (12, merge(dead, {'hide': (), 'root': (2.0, 17.0)})),
        (60, dead),
    ])
    for a in A.values():
        a['chains'] = [(['tail0', 'tail1'], 0.4, 0.03, 0.4)]
    return A


def _cliffram():
    return build_cliffram(), cliffram_anims(), dict(range={'charge': 5.5, 'kick': 2.6})


# ================================================================== bats (K-MON-N05 bell-tower bat, B-VER-N04 seam bat)
# Anchor (0, 0) = bottom centre of the 14 px flying body box; the sim lifts it.  The near wing is drawn raised in the
# rest pose and flaps by scaling its height (1 up .. 0 edge-on .. <0 below the body), as the chapter-3 moth does.
def ring_fx(cx, cy, r, mat='silver', w=0.45, n=18, z=46.0, a0=0.0, a1=360.0):
    out = []
    for k in range(n):
        t0 = math.radians(a0 + (a1 - a0) * k / n); t1 = math.radians(a0 + (a1 - a0) * (k + 0.6) / n)
        out.append(fxshape('capsule', mat, z, p0=(cx + r * math.cos(t0), cy + r * math.sin(t0)),
                           p1=(cx + r * math.cos(t1), cy + r * math.sin(t1)), r0=w, r1=w, line=False, group='fx'))
    return out


def bat_wing_pose(up, back=0.0, far_lag=0.25, far_scale=0.92, fold=1.0):
    f = max(-1.0, min(1.1, up))
    fy = f if abs(f) > 0.16 else (0.16 if f >= 0 else -0.16)
    g = max(-1.0, min(1.1, up - far_lag))
    gy = g if abs(g) > 0.16 else (0.16 if g >= 0 else -0.16)
    return {'scale': {'wN': (fold, fy), 'wF': (fold * far_scale, gy * far_scale)}, 'wN': -back, 'wF': -back * 0.9}


def mats_bell():
    m = mb.mats_remnant()
    m.update({
        'fur': mb.M(['#100f12', '#1c1a1e', '#2a272c', '#3b373d', '#4f4a50'], cut=[0.26, 0.45, 0.64, 0.86], rim=0.25, amb=0.28),
        'memb': mb.M(['#24232a', '#34323b', '#46444e', '#5a5862', '#6f6d77'], cut=[0.26, 0.45, 0.64, 0.86], rim=0.2, amb=0.34),
        'finger': mb.M(['#0e0d11', '#1d1b21', '#2c2a31'], cut=[0.45, 0.75]),
        'silver': mb.M(['#6f7176', '#9a9ca0', '#c4c6c8', '#e6e7e6'], cut=[0.3, 0.55, 0.8], spec=0.5, shine=10, rim=0.3, amb=0.45),
        'earin': mb.M(['#3a3033', '#52464a', '#6a5d5f'], cut=[0.45, 0.75], amb=0.36),
        'eye': mb.M(['#b8bcc0', '#b8bcc0'], cut=[2]),
        'throat': mb.M(['#2a272c', '#3d393f', '#544f55', '#6c666c'], cut=[0.3, 0.55, 0.8], amb=0.35),
    })
    return m


BELL_WING = [(0.5, -10.5), (-0.6, -18.0), (2.6, -24.6), (5.4, -31.4), (1.6, -29.8), (-2.8, -35.4), (-5.4, -30.2),
             (-11.4, -31.8), (-10.2, -26.0), (-15.6, -22.6), (-10.8, -17.6), (-6.0, -11.0)]
BELL_WRIST = (-0.6, -19.0)
BELL_TIPS = [(5.4, -31.4), (-2.8, -35.4), (-11.4, -31.8), (-15.6, -22.6)]


def build_bellswift():
    s = QuadSkel()
    s.bone('body', None, (-1.0, -8.0), (4.0, -8.0))
    s.bone('head', 'body', (3.4, -9.0), (8.0, -9.0))
    s.bone('jaw', 'head', (5.4, -8.0), (8.0, -7.6))
    s.bone('throat', 'head', (5.0, -6.6), (5.0, -5.0))
    s.bone('earN', 'head', (3.2, -11.0), (2.0, -16.0))
    s.bone('earF', 'head', (4.2, -11.2), (3.4, -16.2))
    s.bone('wN', 'body', (0.5, -10.5), (-3.0, -35.0))
    s.bone('wF', 'body', (1.7, -11.1), (-1.8, -35.6))
    s.bone('legs', 'body', (-3.0, -6.5), (-5.0, -3.0))
    ch = Beast(s, mats_bell(), mb.OUTLINE)
    A = ch.add

    def wing(bone, z, dim, ox, oy):
        P = lambda pts: [(x + ox, y + oy) for x, y in pts]
        Qp = lambda x, y: (x + ox, y + oy)
        g = 'wings'
        A(bone, 'poly', 'memb', z, pts=P(BELL_WING), bevel=0.9, group=g, dim=dim)
        A(bone, 'capsule', 'fur', z + 0.3, p0=Qp(0.5, -10.5), p1=Qp(*BELL_WRIST), r0=0.9, r1=0.6, group=g, dim=dim)
        for (tx, ty) in BELL_TIPS:
            wx, wy = BELL_WRIST
            mx, my = wx + (tx - wx) * 0.45, wy + (ty - wy) * 0.45
            A(bone, 'capsule', 'finger', z + 0.2, p0=Qp(wx, wy), p1=Qp(mx, my), r0=0.38, r1=0.3, group=g, line=False, dim=dim)
            A(bone, 'capsule', 'silver', z + 0.25, p0=Qp(mx, my), p1=Qp(tx, ty), r0=0.5, r1=0.36, group=g, line=False,
              dim=dim * 0.5)
        A(bone, 'ellipse', 'silver', z + 0.3, c=Qp(*BELL_WRIST), rx=0.6, ry=0.6, group=g, line=False, dim=dim * 0.5)
        # pale reflective trailing edge near the tips
        for (a, b) in (((1.6, -29.8), (5.0, -30.8)), ((-5.4, -30.2), (-3.0, -34.6)), ((-10.2, -26.0), (-11.0, -31.0))):
            A(bone, 'capsule', 'silver', z + 0.22, p0=Qp(*a), p1=Qp(*b), r0=0.32, group=g, line=False, dim=dim * 0.5)

    wing('wF', 2, 0.32, 1.2, -0.6)
    # body: charcoal fur, small feet, tail membrane
    A('legs', 'capsule', 'finger', 8, p0=(-3.0, -6.5), p1=(-5.2, -3.4), r0=0.5, group='legs')
    A('legs', 'poly', 'memb', 7.8, pts=[(-4.6, -8.6), (-7.6, -5.6), (-5.0, -3.6), (-3.0, -6.0)], bevel=0.5, group='legs', dim=0.1)
    A('body', 'ellipse', 'fur', 10, c=(-0.8, -7.6), rx=5.0, ry=3.7, rot=-6, group='body')
    A('body', 'poly', 'fur', 10.2, pts=mb.jag(-0.4, -7.6, 3.2, 4.6, 6, a0=-150, a1=40, wob=0.3), bevel=0.6, group='body',
      line=False)
    A('body', 'ellipse', 'throat', 10.3, c=(0.6, -5.6), rx=3.4, ry=1.5, rot=-4, group='body', line=False)
    A('throat', 'ellipse', 'throat', 11.5, c=(5.0, -6.4), rx=1.6, ry=1.4, group='throat')
    A('head', 'ellipse', 'fur', 12, c=(4.8, -9.4), rx=3.0, ry=2.7, group='head')
    A('jaw', 'capsule', 'fur', 11.8, p0=(5.4, -8.0), p1=(7.8, -7.8), r0=0.9, r1=0.6, group='head')
    A('head', 'capsule', 'fur', 12.2, p0=(5.6, -9.4), p1=(8.2, -8.8), r0=1.2, r1=0.8, group='head')
    A('head', 'ellipse', 'dark', 12.4, c=(8.2, -9.2), rx=0.5, ry=0.4, group='head', line=False)
    A('head', 'ellipse', 'eye', 12.5, c=(5.8, -10.0), rx=0.42, ry=0.42, group='eyeglint', line=False)
    for (bone, z, dim, dx) in (('earF', 11.0, 0.25, 1.0), ('earN', 12.6, 0.0, 0.0)):
        A(bone, 'ellipse', 'fur', z, c=(2.6 + dx, -14.0), rx=2.3, ry=3.4, rot=-16, group='head', dim=dim)
        A(bone, 'ellipse', 'earin', z + 0.1, c=(2.9 + dx, -13.6), rx=1.2, ry=2.3, rot=-16, group='head', line=False, dim=dim)
    wing('wN', 20, 0.0, 0.0, 0.0)
    return ch


def bellswift_anims():
    A = {}
    beat = [(1.0, 1.4), (0.3, 0.4), (-0.55, -0.6), (0.2, 0.2)]

    def hov(i, pitch=0.0, dy=0.0, back=0.0, lag=0.25, k=1.0):
        up, bob = beat[i % 4]
        return merge(bat_wing_pose(up * k, back=back, far_lag=lag), {'root': (0, -bob + dy), 'body': pitch})
    A['idle'] = dict(loop=True, frames=[(4, hov(i)) for i in range(4)])
    A['fly'] = dict(loop=True, frames=[(4, hov(i, pitch=-6, back=8)) for i in range(4)])
    A['rest'] = dict(loop=True, frames=[(6, hov(i, k=0.8)) for i in range(4)])
    A['hurt'] = dict(loop=False, frames=[(4, merge(bat_wing_pose(0.2, back=30), {'root': (-1.5, -1.0), 'body': 18, 'head': 10})),
                                         (10, merge(bat_wing_pose(0.7, back=10), {'root': (-0.5, 0), 'body': 6}))])
    # 은날개 가르기 dive (W 0.9 / A 0.18 / R 0.7): the silver tips rise in a V with a short cry, the wings fold back,
    # a straight dive along the locked line
    vee = merge(bat_wing_pose(1.1, back=-6, far_lag=0.0), {'root': (0, -1.4), 'body': -10, 'jaw': 16, 'head': -8})
    A['dive'] = dict(loop=False, hit=(4, 6), box=[-8, -12, 20, 10], frames=[
        (12, merge(bat_wing_pose(0.6), {'root': (0, -0.6), 'body': -4})),
        (14, vee),
        (14, merge(vee, {'root': (0, -1.8), 'jaw': 10, 'scale': {'wN': (1.0, 1.15), 'wF': (0.92, 1.05)}})),
        (14, merge(bat_wing_pose(0.8, back=34, far_lag=0.05), {'root': (0, -1.0), 'body': 16, 'jaw': 0})),
        (5, merge(bat_wing_pose(0.5, back=78, far_lag=0.0, fold=0.8), {'root': (1.0, 0), 'body': 32, 'head': 6,
            'fx': [fxshape('capsule', 'silver', 3, p0=(-10, -14), p1=(-24, -20), r0=0.45, r1=0.3, line=False, flat_shade=1),
                   fxshape('capsule', 'silver', 3, p0=(-12, -8), p1=(-25, -13), r0=0.45, r1=0.3, line=False, flat_shade=1)]})),
        (6, merge(bat_wing_pose(0.45, back=80, far_lag=0.0, fold=0.8), {'root': (1.0, 0), 'body': 32, 'head': 6})),
        (14, merge(bat_wing_pose(0.2, back=30), {'root': (0.5, 0.4), 'body': 8})),
        (14, merge(bat_wing_pose(-0.6, back=6), {'root': (0, 0.6), 'body': -2})),
        (14, merge(bat_wing_pose(0.9), {'root': (0, -1.0), 'body': -4})),
    ])
    # perched on a low wall top: hunched, wings folded down the sides like a cloak
    pr = {'root': (0, -1.6), 'body': -70, 'head': 62, 'earN': -6, 'earF': -6, 'legs': 70,
          'scale': {'wN': (0.42, 0.46), 'wF': (0.4, 0.44)}, 'wN!': 194, 'wF!': 190, 'settle': ['body', 'legs', 'wings']}
    A['perch'] = dict(loop=True, frames=[(26, pr), (18, merge(pr, {'root': (0, -1.4), 'head': 48, 'earN': 4})),
                                         (22, merge(pr, {'head': 54, 'earF': 6}))])
    # 종음 되돌림 echo (W 1.3 / A 0.18 / R 1.2): clinging to the wall the throat swells and a round outline spreads
    # twice (ticks 20 and 46), then the bell's ring is thrown back (the c4wave entity)
    def throat(k):
        return {'throat': (1 + k, 1 + k)}
    hc = (6.6, -11.0)

    def echo_frames(base, rel):
        hx, hy = rel
        def B(**kw):
            p = merge(base, kw)
            if 'tsc' in kw:
                p.pop('tsc')
                sc = dict(p.get('scale', {}))
                sc['throat'] = (1 + kw['tsc'], 1 + kw['tsc'])
                p['scale'] = sc
            return p
        return [
            (10, B(head=base.get('head', 0) - 6)),
            (10, B(tsc=0.35, jaw=4)),
            (6, B(tsc=0.5, jaw=8, fx=ring_fx(hx, hy, 4.0))),
            (10, B(tsc=0.3, jaw=4, fx=ring_fx(hx, hy, 8.0, w=0.4))),
            (10, B(tsc=0.55, jaw=6)),
            (8, B(tsc=0.65, jaw=10, fx=ring_fx(hx, hy, 4.5))),
            (12, B(tsc=0.5, jaw=6, fx=ring_fx(hx, hy, 9.0, w=0.4))),
            (12, B(tsc=0.75, jaw=4)),
            (5, B(tsc=0.1, jaw=26, fx=ring_fx(hx + 4, hy, 5.0, w=0.55, a0=-70, a1=70, n=8))),
            (6, B(tsc=0.0, jaw=24, fx=ring_fx(hx + 7, hy, 7.5, w=0.5, a0=-60, a1=60, n=8))),
            (24, B(tsc=0.0, jaw=6)),
            (24, B(tsc=0.1, jaw=2)),
            (24, B()),
        ]
    A['echo'] = dict(loop=False, hit=(8, 10), box=False, frames=echo_frames(pr, (4.6, -15.6)))
    A['echo_air'] = dict(loop=False, hit=(8, 10), box=False,
                         frames=echo_frames(merge(bat_wing_pose(0.6, back=4), {'root': (0, -0.6)}), hc))
    # the bell (fold): wings wrapped tight, it drops and lies still on the floor
    fd = {'root': (0, 3.4), 'body': 12, 'head': 30, 'earN': 20, 'earF': 20, 'legs': 30,
          'scale': {'wN': (0.5, -0.5), 'wF': (0.45, -0.45)}, 'wN': 20, 'wF': 18, 'settle': ['body', 'head', 'wings']}
    A['fold'] = dict(loop=True, frames=[(30, fd), (6, merge(fd, {'scale': {'wN': (0.55, -0.6), 'wF': (0.5, -0.5)}})),
                                        (24, merge(fd, {'head': 24})), (6, merge(fd, {'earN': 30}))])
    dn = {'root': (0, 3.0), 'body': 6, 'head': 16, 'earN': 10, 'legs': 20,
          'scale': {'wN': (1.0, -0.35), 'wF': (0.9, -0.3)}, 'wN': -50, 'wF': -46, 'settle': ['body', 'head', 'wings']}
    A['stagger'] = dict(loop=True, frames=[(18, dn), (6, merge(dn, {'scale': {'wN': (1.0, 0.4), 'wF': (0.9, 0.35)}, 'wN': -30})),
                                           (14, merge(dn, {'head': 10})), (8, merge(dn, {'scale': {'wN': (1.0, 0.7), 'wF': (0.9, 0.6)}}))])
    A['death'] = dict(loop=False, frames=[
        (6, merge(bat_wing_pose(0.2, back=40), {'body': 30, 'head': 20})),
        (8, merge(bat_wing_pose(-0.5, back=60), {'root': (0, 2), 'body': 70})),
        (10, merge(dn, {'body': 12})),
        (60, merge(dn, {'body': 14, 'scale': {'wN': (1.0, -0.25), 'wF': (0.9, -0.2)}, 'wN': -70, 'wF': -66,
                        'hide': ('eyeglint',)})),
    ])
    return A


def _bellswift():
    return build_bellswift(), bellswift_anims(), dict(range={'dive': 4.7, 'echo': 4.5})


# ================================================================== B-VER-N01 mirror scratcher (0.6 m)
# Low six-legged scraper under a domed shell of mirror-glass tiles, a worn bronze transport band and ring scar on
# top, a pale opaque belly, two unequal iron hook forelegs.  It waits in a mirror crack (the crack is the fx_c4
# 'crack' decal once it has come out).
def mats_border():
    m = mb.mats_remnant()
    m.update({
        'glass': mb.M(['#1f262b', '#34414a', '#4d5e68', '#6e808a', '#93a3aa', '#bcc8cb'],
                      cut=[0.22, 0.40, 0.58, 0.78, 0.95], spec=0.6, shine=12, rim=0.35, amb=0.24),
        'glassd': mb.M(['#161b1f', '#232a30'], cut=[0.6]),
        'glint': mb.M(['#e9eeee', '#ffffff'], cut=[0.6], amb=0.9),
        'bronze': mb.M(['#211a14', '#3d3026', '#5c4a39', '#7a6650', '#957f63'], cut=[0.25, 0.45, 0.66, 0.88],
                       spec=0.3, shine=8, amb=0.24),
        'belly': mb.M(['#3e3c39', '#67645f', '#908c84', '#b8b3a8', '#d5d0c3'], cut=[0.25, 0.45, 0.66, 0.88], amb=0.34),
        'hook': mb.M(['#1a1a1f', '#2e2e35', '#46464f', '#64646d', '#86868e', '#a8a8ae'], cut=[0.22, 0.40, 0.58, 0.78, 0.95],
                     spec=0.5, shine=10, rim=0.35, amb=0.24),
        'chitin': mb.M(['#1d1a15', '#332d24', '#4b4335', '#655a47', '#7d715a'], cut=[0.26, 0.45, 0.64, 0.86], amb=0.26),
        'crackin': mb.M(['#0b0d10', '#13171b'], cut=[0.6]),
        'eye': mb.M(['#c9d2d0', '#c9d2d0'], cut=[2]),
    })
    return m


SCR_LEGS = {
    'fN': [(6.0, -7.0), (11.4, -13.0), (17.4, -9.6), (19.4, -4.8), (16.2, -0.4)],
    'mN': [(0.6, -6.4), (3.4, -10.6), (6.6, -5.6), (7.4, -2.0), (9.0, -0.3)],
    'hN': [(-5.6, -6.4), (-8.8, -10.4), (-12.4, -5.4), (-13.2, -2.0), (-15.0, -0.3)],
}
SCR_LEGS['fF'] = [(x - 2.4, y + (0.6 if i > 0 else 0)) for i, (x, y) in enumerate(SCR_LEGS['fN'])]
SCR_LEGS['mF'] = [(x + 1.6, y) for x, y in SCR_LEGS['mN']]
SCR_LEGS['hF'] = [(x + 2.6, y) for x, y in SCR_LEGS['hN']]
SCR_SHELL = [(-13.6, -6.6), (-13.8, -9.4), (-12.2, -12.8), (-8.6, -15.6), (-3.6, -17.0), (1.6, -16.8), (6.4, -15.0),
             (9.6, -11.8), (11.0, -8.0), (10.4, -6.2)]


def crack_prims(w=1.0):
    """the mirror crack on the wall behind, standing on the floor: a dark hole with pale crack lines"""
    P, cap, ell, poly = _prims()
    hole = [(-9.0, 0.0), (-10.6, -4.0), (-7.4, -6.2), (-8.6, -10.4), (-4.0, -9.2), (-2.2, -14.6), (0.8, -9.8),
            (4.6, -13.0), (4.4, -8.0), (9.6, -7.6), (6.8, -3.6), (10.0, 0.0)]
    poly('crackin', 0.0, [(x * w, y) for x, y in hole], bevel=0.3, line=False)
    for (a, b) in (((0, -5), (-14.0, -9.0)), ((0, -5), (-6.0, -19.0)), ((0, -5), (3.0, -20.0)), ((0, -5), (11.6, -15.0)),
                   ((0, -5), (15.0, -5.0)), ((0, -5), (-15.0, -2.0)), ((-6.0, -19.0), (-9.6, -22.6)),
                   ((11.6, -15.0), (14.6, -19.6)), ((-14.0, -9.0), (-18.0, -11.0))):
        cap('glass', 0.2, (a[0] * w, a[1]), (b[0] * w, b[1]), 0.4, 0.25, line=False)
    for (x, y) in ((-5.4, -12.6), (6.6, -11.0), (-11.0, -6.6), (2.4, -16.6), (10.6, -4.6)):
        ell('glint', 0.3, (x * w, y), 0.55, 0.55, line=False)
    return P


def build_mirrorscratch():
    s = QuadSkel()
    s.bone('body', None, (-1.0, -7.0), (5.0, -7.0))
    s.bone('shell', 'body', (-12.6, -8.0), (8.0, -8.0))
    s.bone('head', 'body', (8.6, -7.0), (13.0, -6.4))
    legs = SCR_LEGS
    for k, j in legs.items():
        s.leg(k, 'body', j, -1 if k[0] == 'h' else +1)
    ch = Beast(s, mats_border(), mb.OUTLINE)
    A = ch.add

    def leg_shapes(k, z, dim):
        j = legs[k]
        g = k
        big = k == 'fN'
        if k[0] == 'f':
            r = (1.5, 1.2, 1.0) if big else (1.1, 0.9, 0.75)
            A(k + '_up', 'capsule', 'chitin', z, p0=j[0], p1=j[1], r0=r[0], r1=r[1], group=g, dim=dim)
            A(k + '_lo', 'capsule', 'hook', z, p0=j[1], p1=j[2], r0=r[1], r1=r[2], group=g, dim=dim)
            A(k + '_met', 'capsule', 'hook', z, p0=j[2], p1=j[3], r0=r[2], r1=r[2] * 0.8, group=g, dim=dim)
            fx, fy = j[3]; tx, ty = j[4]
            sc = 1.0 if big else 0.72
            # a crescent hook: outer curve forward and down, point turned back
            pts = [(fx - 1.2 * sc, fy - 1.0 * sc), (fx + 1.6 * sc, fy - 0.8 * sc), (fx + 2.6 * sc, fy + 1.6 * sc),
                   (fx + 1.8 * sc, fy + 3.6 * sc), (fx + (tx - fx) * sc, fy + (ty - fy) * sc),
                   (fx + 0.2 * sc, fy + 2.4 * sc), (fx - 0.8 * sc, fy + 0.8 * sc)]
            A(k + '_ft', 'poly', 'hook', z + 0.1, pts=pts, bevel=0.6, group=g, dim=dim)
            A(k + '_ft', 'capsule', 'glint', z + 0.15, p0=(fx + 1.4 * sc, fy - 0.2 * sc), p1=(fx + 2.0 * sc, fy + 1.8 * sc),
              r0=0.28, group=g, dim=dim, line=False)
        else:
            A(k + '_up', 'capsule', 'chitin', z, p0=j[0], p1=j[1], r0=0.9, r1=0.75, group=g, dim=dim)
            A(k + '_lo', 'capsule', 'chitin', z, p0=j[1], p1=j[2], r0=0.75, r1=0.6, group=g, dim=dim)
            A(k + '_met', 'capsule', 'chitin', z, p0=j[2], p1=j[3], r0=0.6, r1=0.45, group=g, dim=dim)
            A(k + '_ft', 'capsule', 'hook', z, p0=j[3], p1=j[4], r0=0.45, r1=0.25, group=g, dim=dim)

    for k, z in (('hF', 4), ('mF', 4.2), ('fF', 4.4)):
        leg_shapes(k, z, 0.28)
    # belly + head under the shell
    A('body', 'ellipse', 'belly', 10, c=(-1.6, -6.2), rx=11.0, ry=3.6, group='belly')
    for x in (-8.0, -4.0, 0.0, 4.0):
        A('body', 'capsule', 'glassd', 10.2, p0=(x, -3.4), p1=(x + 0.6, -8.4), r0=0.25, group='belly', line=False, flat_shade=1)
    A('head', 'ellipse', 'chitin', 11, c=(10.6, -6.8), rx=3.0, ry=2.4, group='head')
    A('head', 'capsule', 'hook', 11.2, p0=(12.0, -5.4), p1=(14.0, -4.2), r0=0.5, r1=0.3, group='head', line=False)
    A('head', 'ellipse', 'dark', 11.3, c=(11.8, -7.6), rx=0.9, ry=0.8, group='head', line=False)
    A('head', 'ellipse', 'eye', 11.4, c=(12.0, -7.8), rx=0.4, ry=0.4, group='eyeglint', line=False)
    A('head', 'ellipse', 'eye', 11.4, c=(10.4, -8.4), rx=0.32, ry=0.32, group='eyeglint', line=False)
    # shell: mirror tiles, cracks, glints, bronze band and the transport ring
    A('shell', 'poly', 'glass', 14, pts=SCR_SHELL, bevel=2.4, group='shell')
    for (a, b) in (((-12.6, -9.6), (-3.4, -14.4)), ((-3.4, -14.4), (6.6, -13.6)), ((-10.2, -7.4), (-6.4, -15.2)),
                   ((-1.0, -7.2), (0.4, -16.6)), ((4.4, -7.0), (5.6, -14.8)), ((-6.0, -11.0), (8.4, -10.4))):
        A('shell', 'capsule', 'glassd', 14.2, p0=a, p1=b, r0=0.2, group='shell', line=False, flat_shade=0)
    for (x, y, r) in ((-6.8, -13.4, 0.6), (2.6, -15.2, 0.55), (7.4, -11.6, 0.5), (-10.6, -9.6, 0.45)):
        A('shell', 'ellipse', 'glint', 14.3, c=(x, y), rx=r, ry=r, group='shell', line=False)
    A('shell', 'poly', 'bronze', 14.5, pts=[(-2.8, -17.4), (1.0, -17.4), (2.6, -6.4), (-1.4, -6.2)], bevel=0.6, group='shell')
    for y in (-15.0, -12.0, -9.0):
        A('shell', 'ellipse', 'chitin', 14.6, c=(-0.6 + (y + 17) * 0.12, y), rx=0.4, ry=0.4, group='shell', line=False)
    A('shell', 'ellipse', 'bronze', 13.8, c=(-0.8, -19.6), rx=2.6, ry=2.4, group='shell')
    A('shell', 'ellipse', 'crackin', 13.9, c=(-0.8, -19.6), rx=1.4, ry=1.2, group='shell', line=False)
    # the white gap under the shell edge (shown when the shell lifts)
    A('body', 'poly', 'belly', 13.0, pts=[(-12.8, -7.6), (10.0, -7.0), (10.6, -9.6), (-12.4, -10.4)], bevel=0.6,
      group='gap')
    for k, z in (('hN', 30), ('mN', 30.2), ('fN', 31)):
        leg_shapes(k, z, 0.0)
    return ch


def scratch_gait(u, v, T, duty=0.5, lift=1.6, cap=10.0):
    S = min(v * duty * T, cap)
    ph = {'fN': 0.0, 'mF': 0.0, 'hN': 0.0, 'fF': 0.5, 'mN': 0.5, 'hF': 0.5}
    return {leg: gait(u, p, S, lift, duty, 30, droop=10) for leg, p in ph.items()}


def mirrorscratch_anims():
    A = {}
    LEGS6 = ('fN', 'fF', 'mN', 'mF', 'hN', 'hF')
    stand = {'ik': {k: (0, 0) for k in LEGS6}, 'hide': ('gap',)}
    S = lambda **kw: merge(stand, kw)
    A['idle'] = dict(loop=True, frames=[
        (12, S(root=(0, 0.2))),
        (10, S(root=(0, 0.5), head=4, ik={'fN': (0.6, -1.2, 20, 10), 'fF': (0, 0), 'mN': (0, 0), 'mF': (0, 0), 'hN': (0, 0), 'hF': (0, 0)})),
        (12, S(root=(0, 0.3), head=-2)),
        (10, S(root=(0, 0.5), ik={'fN': (0, 0), 'fF': (0.6, -1.0, 20, 10), 'mN': (0, 0), 'mF': (0, 0), 'hN': (0, 0), 'hF': (0, 0)})),
    ])
    for nm, v, T_, n, d in (('walk', 1.0, 16, 4, 4), ('run', 2.0, 12, 4, 3)):
        fr = []
        for i in range(n):
            u = i / n
            fr.append((d, S(ik=scratch_gait(u, v, T_), root=(0, 0.3 + 0.4 * math.cos(4 * math.pi * u)),
                            body=1.2 * math.sin(2 * math.pi * u))))
        A[nm] = dict(loop=True, vel=(v, 0), frames=fr)
    # in the crack: only the crack, two eye glints and the hook tips show (alpha 1, a visible ambush)
    ck = to_fx(place(crack_prims(), 0.0, 0.0, dz=2.0), group='crackfx')
    peek = [fxshape('ellipse', 'eye', 3.0, c=(-1.2, -6.4), rx=0.5, ry=0.5, line=False),
            fxshape('ellipse', 'eye', 3.0, c=(1.4, -6.8), rx=0.45, ry=0.45, line=False),
            fxshape('capsule', 'hook', 3.0, p0=(3.4, -3.4), p1=(5.6, -1.2), r0=0.5, r1=0.3, line=False),
            fxshape('capsule', 'hook', 3.0, p0=(-3.2, -3.0), p1=(-5.0, -1.0), r0=0.4, r1=0.25, line=False)]
    allb = tuple(build_mirrorscratch().skel.bones.keys())
    A['lurk'] = dict(loop=True, frames=[(40, {'hide': allb, 'fx': ck + peek}),
                                        (10, {'hide': allb, 'fx': ck + peek[2:]}),
                                        (30, {'hide': allb, 'fx': ck + peek})])
    # emerge (72 ticks = the signal state): steps out of the crack (behind it: the c4crack decal), still mirror-dark,
    # then raises the shell edge as the warning and scrapes
    up = S(root=(0, 0.4), shell=-14, hide=(), ik={'fN': (1.0, -1.6, 30, 20), 'fF': (0.6, -1.2, 30, 20), 'mN': (0, 0),
                                                 'mF': (0, 0), 'hN': (0, 0), 'hF': (0, 0)})
    A['emerge'] = dict(loop=False, frames=[
        (4, merge(stand, {'root': (-5.0, 3.0), 'dark': 0.9, 'clip': 0.0, 'fx': ck})),
        (12, merge(stand, {'root': (-3.4, 1.6), 'dark': 0.7, 'body': -6})),
        (12, merge(stand, {'root': (-1.4, 0.6), 'dark': 0.4, 'body': -3})),
        (12, S(root=(0, 0.2), dark=0.1)),
        (10, up), (8, merge(up, {'shell': -18, 'ik': {'fN': (2.0, 0), 'fF': (1.0, 0), 'mN': (0, 0), 'mF': (0, 0), 'hN': (0, 0), 'hF': (0, 0)}})),
        (14, merge(up, {'shell': -16})),
    ])
    # 긁힘 돌진 rush (W 0.7 / A 0.15 / R 0.65): both hooks scrape the floor three times, then a low straight rush
    sc0 = S(root=(0, 1.0), body=4, ik={'fN': (3.0, -2.6, 40, 30), 'fF': (2.4, -2.0, 40, 30), 'mN': (0, 0), 'mF': (0, 0),
                                      'hN': (-0.6, 0), 'hF': (-0.6, 0)})
    sc1 = S(root=(0, 1.4), body=6, ik={'fN': (-1.6, 0, -20, -10), 'fF': (-2.0, 0, -20, -10), 'mN': (0, 0), 'mF': (0, 0),
                                      'hN': (-0.6, 0), 'hF': (-0.6, 0)}, fx=mb.dust_puff(14.0, 0.0, -1, n=2))
    ra = S(root=(4.0, 1.6), body=4, shell=4, ik={'fN': (7.0, -3.0, -40, -30), 'fF': (6.0, -2.4, -40, -30), 'mN': (-2.0, 0),
                                                'mF': (-2.0, 0), 'hN': (-4.0, -1.0, 30, 0), 'hF': (-4.0, -1.0, 30, 0)},
           fx=[fxshape('capsule', 'glass', 3, p0=(-14, -6), p1=(-26, -6), r0=0.4, r1=0.25, line=False, flat_shade=2),
               fxshape('capsule', 'glass', 3, p0=(-14, -12), p1=(-24, -12.6), r0=0.4, r1=0.25, line=False, flat_shade=2)])
    A['rush'] = dict(loop=False, hit=(6, 7), parts=['fN', 'fF', 'head', 'shell'], frames=[
        (7, sc0), (7, sc1), (7, sc0), (7, sc1), (7, sc0), (7, sc1),
        (9, ra),
        (14, S(root=(3.0, 1.2), body=-4, ik={'fN': (5.0, 0, -20, -10), 'fF': (4.0, 0, -20, -10), 'mN': (1.0, 0), 'mF': (1.0, 0),
                                            'hN': (-1.0, 0), 'hF': (-1.0, 0)}, fx=mb.dust_puff(16.0, 0.0, 1, n=2))),
        (13, S(root=(1.5, 0.6), body=-2)),
        (12, S(root=(0.4, 0.3))),
    ])
    # 등각 젖힘 flip (W 0.9 / A 0.15 / R 0.9): the shell edge opens on a white gap, then the shell is flung forward
    # in a low fan; after it the creature stays reared back on an open shell, the pale belly bare
    gap = dict(hide=())
    f0 = S(root=(-0.4, 0.4), shell=-12, head=-6, **gap)
    f1 = S(root=(-1.0, 0.0), shell=-26, body=-8, head=-10, **gap,
           ik={'fN': (1.0, -2.0, 30, 20), 'fF': (0.6, -1.6, 30, 20), 'mN': (0, 0), 'mF': (0, 0), 'hN': (0.6, 0), 'hF': (0.6, 0)})
    fan = [fxshape('poly', 'glass', 40, pts=[(12.0, -14.0), (24.0, -12.0), (36.0, -5.0), (38.0, -1.0), (30.0, -2.6),
                                             (20.0, -6.0), (11.0, -8.0)], bevel=0.6, group='fx'),
           fxshape('capsule', 'glint', 40.2, p0=(16.0, -12.0), p1=(34.0, -4.0), r0=0.4, line=False, group='fx')]
    fa = S(root=(5.0, 1.4), body=10, shell=26, head=8, ik={'fN': (6.0, 0, -30, -20), 'fF': (5.0, 0, -30, -20), 'mN': (-1.0, 0),
                                                          'mF': (-1.0, 0), 'hN': (-4.0, -0.6, 30, 0), 'hF': (-4.0, -0.6, 30, 0)},
           fx=fan)
    op = S(root=(2.0, -1.0), body=-30, shell=-62, head=-20, **gap,
           ik={'fN': (2.0, -4.6, 50, 40), 'fF': (1.6, -4.0, 50, 40), 'mN': (0.4, -1.4, 30, 20), 'mF': (0.4, -1.0, 30, 20),
               'hN': (2.0, 0), 'hF': (2.0, 0)})
    A['flip'] = dict(loop=False, hit=(3, 5), box=[0, -22, 40, 18], frames=[
        (16, f0), (20, f1), (18, merge(f1, {'shell': -30, 'root': (-1.4, 0)})),
        (4, fa), (5, merge(fa, {'shell': 30, 'root': (6.0, 1.6)})),
        (22, op), (16, merge(op, {'shell': -50, 'body': -24})), (16, S(root=(1.0, 0.4), shell=-10, body=-6, **gap)),
    ])
    A['hurt'] = dict(loop=False, vel=(-1.0, 0), frames=[
        (4, S(root=(-1.4, -0.4), body=-10, shell=-8, head=-12)),
        (10, S(root=(-0.6, 0.2), body=-3, shell=-2)),
    ])
    # stagger: knocked onto its back, legs waving (loop)
    sk = build_mirrorscratch().skel
    def onback(k):
        p = {'root': (0, -1.0), 'body!': 180 + 6 * k, 'hide': ('gap',), 'settle': ['shell', 'belly']}
        for leg, d in (('fN', (-70, -40, -20, 20)), ('fF', (-80, -50, -30, 10)), ('mN', (-100, -70, -60, -40)),
                       ('mF', (-95, -65, -50, -30)), ('hN', (-120, -100, -90, -80)), ('hF', (-115, -95, -85, -75))):
            p.update(leg_dirs(sk, leg, tuple(a + (12 if (k % 2) else -8) for a in d)))
        return p
    A['stagger'] = dict(loop=True, frames=[(10, onback(0)), (10, onback(1)), (10, onback(2)), (10, onback(3))])
    dd = onback(0)
    dd['hide'] = ('gap', 'eyeglint')
    for leg in ('fN', 'fF', 'mN', 'mF', 'hN', 'hF'):
        for seg in ('_lo', '_met'):
            dd[leg + seg + '!'] = dd.get(leg + seg + '!', 0) + 40
    A['death'] = dict(loop=False, frames=[(6, S(root=(-1.0, -1.0), body=-20, shell=-20)), (8, onback(1)), (60, dd)])
    return A


def _mirrorscratch():
    return build_mirrorscratch(), mirrorscratch_anims(), dict(range={'rush': 4.0, 'flip': 1.6})


# ================================================================== B-VER-N02 export-staff spearman (1.85 m)
# A border customs guard: flat cap, cracked ceramic mask, mismatched leather and a ceramic pauldron, baggy trousers
# into wrapped boots, a long forked measuring staff with brass graduation bands, confiscation tags on the belt and
# the staff (they hang still while he aims).
def mats_customs():
    m = mats_kmon()
    m.update({
        'coatv': M(['#17191a', '#272b2b', '#3b403e', '#525853', '#6b716a', '#868b82'], cut=[0.22, 0.40, 0.58, 0.78, 0.95]),
        'coatvd': M(['#121414', '#1e2121', '#2d3130', '#3e4341'], cut=C4),
        'ceramic': M(['#3d3b37', '#6b6862', '#97938a', '#bdb8ac', '#dcd7ca'], cut=[0.22, 0.42, 0.64, 0.86], amb=0.34,
                     spec=0.25, shine=10),
        'ceramicd': M(['#34322e', '#57544d', '#7b776d', '#9c978a', '#b3ad9e'], cut=[0.22, 0.42, 0.64, 0.86], amb=0.3,
                      spec=0.2, shine=10),
        'cap': M(['#121318', '#1e2028', '#2d303a', '#3f4350'], cut=C4),
        'paper': M(['#4a4639', '#7a7360', '#a59d85', '#cbc3a8'], cut=C4, amb=0.34),
        'ink': M(['#2a2522', '#3d3530'], cut=[0.6]),
        'scarf': M(['#1d1916', '#332c27', '#4c433b', '#655a4f'], cut=C4),
        'brass': M(['#241a12', '#47351f', '#6f5531', '#987a47', '#b99c62'], cut=C5, spec=0.4, shine=8),
    })
    return m


def tag_shapes(F, bone, z, x, y, h=4.4, w=2.4, rot=0.0, string=1.6, dim=0.0, g='tags'):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def r(px, py):
        return (x + px * c - py * s, y + px * s + py * c)
    F.cap(bone, 'rope', z - 0.05, r(0, -string), r(0, 0), 0.2, line=False, flat_shade=1, group=g, dim=dim, raw=True)
    F.poly(bone, 'paper', z, [r(-w / 2, 0), r(w / 2, 0), r(w / 2, h), r(0, h + 0.8), r(-w / 2, h)], bevel=0.5, group=g,
           dim=dim, raw=True)
    F.cap(bone, 'ink', z + 0.05, r(-w * 0.25, h * 0.35), r(w * 0.25, h * 0.35), 0.2, line=False, group=g, dim=dim, raw=True)
    F.cap(bone, 'ink', z + 0.05, r(-w * 0.2, h * 0.62), r(w * 0.15, h * 0.62), 0.18, line=False, group=g, dim=dim, raw=True)


def build_verspear():
    F = Fig(mats_customs(), sx=1.02, sy=1.0)
    A = F.cap; E = F.ell; Pl = F.poly
    W = F.W
    F.bone('tagP', 'pelvis', (4.2, -22.6))
    F.bone('tagQ', 'pelvis', (1.0, -22.8))
    F.bone('tagB', 'pelvis', (-3.8, -22.8))
    F.bone('tagW', 'weapon', F.W(41.0, 0.0), raw=True)
    F.bone('tagV', 'weapon', F.W(33.0, 0.0), raw=True)
    # far-side tag at the hip and the satchel on the back hip
    tag_shapes(F, 'tagB', 9.4, *F.P(-3.8, -22.8), h=7.0, w=2.4, dim=0.2)
    Pl('pelvis', 'leather', 9.8, [(-8.6, -23.4), (-3.4, -23.6), (-3.0, -16.8), (-8.2, -16.4)], bevel=1.2, dim=0.1)
    A('pelvis', 'leather', 9.9, (-8.6, -21.6), (-3.2, -21.8), 0.5, line=False, dim=0.25)
    A('pelvis', 'brass', 10.0, (-5.8, -21.0), (-5.8, -20.0), 0.35, line=False)
    # ---- legs: baggy grey-green trousers into linen-wrapped boots; far arm in mismatched leather
    legs(F, 'coatv', 'linen', 'leather', wrap='lineng', rth=(3.0, 2.6), rsh=(2.5, 1.9), big_boot=1.05)
    for side, z, dim in (('B', 10.2, FAR), ('F', 24.2, 0.0)):
        kx = 1.2 if side == 'F' else -1.3
        F.ell('shin' + side, 'coatv', z, (kx + 0.2, -10.6), 2.9, 2.2, dim=dim)          # trouser blousing over the wraps
    arms(F, 'leather', 'leather', 'leather', near=False, rup=(2.0, 1.8), rfo=(1.8, 1.6))
    # ---- coat, belt, scarf
    Pl('torso', 'coatv', 19, [(-5.4, -37.6), (2.4, -38.0), (5.0, -34.8), (5.4, -29.6), (4.8, -23.6),
                              (-4.8, -23.6), (-5.8, -29.0), (-6.0, -34.0)], bevel=2.8)
    A('torso', 'leather', 19.6, (-5.2, -32.0), (4.8, -30.6), 1.6, line=False)               # leather jerkin band
    Pl('pelvis', 'coatv', 18.5, [(-4.8, -25.0), (4.2, -25.0), (4.8, -16.4), (-5.0, -16.4)], bevel=1.6)
    Pl('tabard', 'coatv', 27, [(-1.6, -23.6), (4.8, -23.6), (5.6, -14.6), (4.2, -12.8), (3.0, -14.4), (1.6, -12.6),
                               (0.2, -14.2), (-1.4, -15.0)], bevel=1.8)
    A('tabard', 'coatvd', 27.2, (2.0, -21.4), (2.6, -14.0), 0.3, line=False, flat_shade=1)
    Pl('pelvis', 'leather', 21, [(-4.9, -25.6), (4.9, -25.6), (5.1, -23.4), (-5.0, -23.4)], bevel=1.0)
    # ---- head: flat cap, cracked ceramic mask (round eye holes), scarf wound high
    A('head', 'scarf', 29, (0.2, -38.6), (0.4, -36.0), 2.7)
    E('head', 'coatvd', 32, (0.2, -42.4), 3.6, 4.0)
    Pl('head', 'ceramic', 33, [(1.2, -46.0), (4.2, -45.4), (5.4, -42.4), (5.0, -39.0), (3.2, -37.4), (0.8, -38.4),
                               (0.4, -42.0)], bevel=1.6)
    E('head', 'dark', 33.4, (3.6, -43.0), 0.85, 0.8, line=False)
    E('head', 'eye', 33.5, (3.8, -43.1), 0.3, 0.3, line=False)
    A('head', 'dark', 33.4, (4.4, -40.0), (5.0, -39.8), 0.3, line=False)
    A('head', 'ink', 33.5, (2.0, -45.4), (2.8, -41.6), 0.18, line=False)                    # crack
    A('head', 'ink', 33.5, (2.8, -41.6), (2.2, -39.6), 0.18, line=False)
    Pl('head', 'cap', 34, [(-4.4, -45.4), (-3.6, -48.4), (1.0, -49.4), (4.6, -48.0), (5.2, -46.2), (-4.0, -45.0)], bevel=1.4)
    Pl('head', 'cap', 34.2, [(1.0, -46.6), (7.0, -46.2), (6.6, -45.2), (1.0, -45.4)], bevel=0.6)    # brim
    Pl('torso', 'scarf', 36, [(-6.2, -39.4), (2.8, -40.0), (4.2, -37.6), (2.8, -35.0), (-1.0, -34.4), (-5.6, -35.4)], bevel=1.6)
    A('torso', 'scarf', 35.8, (-5.6, -37.0), (-8.6, -31.0), 0.9, line=False)                 # scarf tail
    # ---- near arm: ceramic pauldron (mismatched), leather sleeve
    arms(F, 'coatv', 'leather', 'leather', far=False, rup=(2.1, 1.9), rfo=(1.9, 1.7))
    Pl('armF', 'ceramicd', 40.6, [(-2.8, -36.4), (1.0, -38.0), (3.8, -36.6), (4.0, -33.2), (2.6, -31.4), (-1.8, -31.2),
                                  (-3.2, -33.4)], bevel=1.4)
    A('armF', 'ceramic', 40.7, (-1.4, -36.4), (1.4, -37.2), 0.35, line=False)          # glazed top edge
    A('armF', 'ink', 40.8, (0.0, -36.0), (1.4, -32.6), 0.18, line=False)
    A('armF', 'ink', 40.8, (1.4, -32.6), (3.0, -31.6), 0.16, line=False)
    # long seizure tags on the belt (silhouette: 허리의 긴 압류표); each hangs from its own bone so it can swing
    tag_shapes(F, 'tagQ', 27.7, *F.P(1.0, -22.8), h=6.4, w=2.4, string=1.0)
    tag_shapes(F, 'tagP', 27.8, *F.P(4.2, -22.6), h=8.0, w=2.6, string=1.4)
    # ---- the forked measuring staff (raw px from the near hand, along +x)
    A('weapon', 'wood', 41.4, W(-20.0, 0), W(49.6, 0), 0.62, raw=True, group='weapon', line=False)
    E('weapon', 'brass', 41.6, W(-20.4, 0), 0.85, 0.85, raw=True, group='weapon')
    for x in (8.0, 20.0, 32.0, 44.0):
        A('weapon', 'brass', 41.7, W(x, 0), W(x + 1.6, 0), 0.8, raw=True, group='weapon', line=False)
        A('weapon', 'ink', 41.8, W(x + 0.8, -0.7), W(x + 0.8, 0.7), 0.15, raw=True, group='weapon', line=False)
    A('weapon', 'brass', 41.8, W(47.6, 0), W(49.6, 0), 0.9, raw=True, group='weapon')            # collar
    A('weapon', 'iron', 41.85, W(50.4, -2.9), W(50.4, 2.9), 0.6, raw=True, group='weapon')     # fork yoke (a U)
    for dy in (-2.9, 2.9):
        Pl('weapon', 'iron', 41.9, [W(50.0, dy - 0.55), W(59.0, dy - 0.45), W(61.6, dy * 0.92), W(59.0, dy + 0.45),
                                    W(50.0, dy + 0.55)], raw=True, bevel=0.4, group='weapon')
    # two tags tied to the staff; they hang plumb ('tagW!' / 'tagV!' absolute in every pose)
    for bn, d, z, h, w, st in (('tagW', 41.0, 41.5, 5.0, 2.3, 2.0), ('tagV', 33.0, 41.45, 4.2, 2.2, 2.8)):
        tx, ty = F.W(d, 0.0)
        tag_shapes(F, bn, z, tx, ty + st, h=h, w=w, string=st, g='tags')     # string runs down from the tie point
    F.tip = ('weapon', W(61.4, 0), W(30.0, 0))
    return F


def anims_verspear(F):
    g = stance(6.0, -6.5, 1.2, torso=5, head=-4, hF=(4.0, -25.0), weapon_=-62, gB=8.0, armB=-30, foreB=-40)
    lo = Q(g, hF=(2.0, -25.0), weapon_=-6, gB=9.0, torso=10, head=-8, root=(-0.5, 2.2), fF=(8.0, 0), fB=(-8.0, 0))
    sway = lambda k: {'tagP': 10 * k, 'tagQ': -6 * k, 'tagB': -8 * k, 'tagW!': 16 * k, 'tagV!': -12 * k}
    A = {}
    A['idle'] = breathe(g, amp=0.7, extra=lambda s_: sway(s_ - 0.5))
    A['idle_low'] = breathe(lo, amp=0.6, extra=lambda s_: sway(0.6 * (s_ - 0.5)))
    wb = Q(g, fF=None, fB=None, torso=7)
    A['walk'] = walk_cycle(wb, step=11, ticks=6, arm=lambda i, ph: dict(
        hF=(4.0 + 0.8 * math.cos(math.pi * i / 4), -25.0 + 0.5 * abs(math.sin(math.pi * i / 4))),
        **sway(math.sin(math.pi * i / 2))))
    wl = Q(lo, fF=None, fB=None)
    A['walk_low'] = walk_cycle(wl, step=9, ticks=7, lift=2.2, arm=lambda i, ph: dict(
        hF=(2.0 + 0.6 * math.cos(math.pi * i / 4), -25.0), **sway(0.6 * math.sin(math.pi * i / 2))))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(8.0, -16.0), kneel_w=-76, reel_w=-60, drop_w=-50)
    A['death'] = std_death(g, w_fall=6, w_lie=2, w_knee=-66, w_reel=-58)
    # 검역 찌르기 thrust (W 0.65 / A 0.15 / R 0.65): the staff levelled, the tags go still, a straight thrust
    w0 = Q(lo, hF=(-2.0, -25.6), weapon_=-3, gB=9.0, torso=4, root=(-1.5, 2.4), fF=(8.0, 0), fB=(-8.0, 0))
    w1 = Q(w0, hF=(-4.0, -25.8), weapon_=-2, root=(-2.0, 2.6), torso=2)
    a0 = Q(g, hF=(10.0, -27.0), weapon_=-2, gB=6.0, torso=18, head=-12, root=(3.0, 3.4), fF=(12.5, 0), fB=(-9.0, 0.3, 22))
    a1 = Q(a0, hF=(14.0, -27.0), root=(4.0, 3.8), torso=21)
    r0 = Q(a1, torso=20, weapon_=4, hF=(12.0, -25.5), root=(3.6, 3.8))
    r1 = Q(lo, torso=12, root=(1.5, 2.6))
    # box: the forked end only (MJ: 봉끝 안쪽으로 회피 - inside the tip is safe)
    A['thrust'] = attack(39, 9, 39, [(16, w0), (23, w1)], [(4, a0), (5, a1)], [(22, r0), (17, r1)], vel=(0.6, 0),
                         box=[36, -34, 42, 9])
    # 들어올린 짐 lift (W 0.95 / A 0.15 / R 1.0): staff tip lowered to the ground, the shoulder turned, then heaved
    # up in a half circle from below
    l0 = Q(g, hF=(5.0, -18.0), weapon_=26, gB=7.0, torso=18, head=-6, root=(-0.5, 3.6), fF=(8.0, 0), fB=(-8.0, 0))
    l1 = Q(l0, hF=(3.0, -17.0), weapon_=30, torso=22, root=(-1.0, 4.4))
    l2 = Q(l1, hF=(2.6, -16.8), weapon_=31)
    la = Q(g, hF=(9.0, -30.0), weapon_=-30, gB=6.0, torso=0, head=-10, root=(2.0, 1.6), fF=(11.0, 0), fB=(-8.0, 0.4, 20))
    lb = Q(la, hF=(6.0, -40.0), weapon_=-74, torso=-12, head=-14, root=(2.4, 0.8))
    lr0 = Q(lb, hF=(4.0, -41.0), weapon_=-86, torso=-14, root=(2.0, 1.0))
    lr1 = Q(g, torso=4, root=(1.0, 1.6), hF=(4.0, -27.0), weapon_=-70)
    A['lift'] = attack(57, 9, 60, [(16, l0), (24, l1), (17, l2)], [(4, la), (5, lb)], [(34, lr0), (26, lr1)],
                       vel=(0.3, 0), box=[4, -101, 62, 82])
    # aimup (held): the staff points straight up at a knight on a plank overhead
    au = Q(g, hF=(3.0, -33.0), weapon_=-86, gB=10.0, torso=-4, head=-30, root=(0, 1.8), fF=(6.0, 0), fB=(-7.0, 0))
    A['aimup'] = breathe(au, amp=0.5, arm_keys=())
    # upthrust (30 / 9 / 39 ticks): from aimup, driven straight up
    u0 = Q(au, hF=(2.4, -30.0), root=(0, 3.0), torso=0)
    ua = Q(au, hF=(3.4, -44.0), root=(0, -0.6), torso=-6, head=-34, fF=(6.0, 1.2, 20), fB=(-7.0, 1.6, 30))
    ub = Q(ua, hF=(3.6, -46.0), root=(0, -1.2))
    A['upthrust'] = attack(30, 9, 39, [(14, au), (16, u0)], [(4, ua), (5, ub)], [(22, Q(au, root=(0, 2.4))), (17, au)])
    A['backstep'] = dict(loop=False, frames=[
        (4, Q(lo, root=(0, 3.4), torso=12, fF=(6, 0), fB=(-6, 0))),
        (6, Q(lo, root=(-1, -2.5), torso=4, fF=(4.0, 3.5, -10), fB=(-8.0, 4.5, 10))),
        (6, Q(lo, root=(0, 3.0), torso=10, fF=(6, 0), fB=(-7, 0))),
    ], vel=(-1.6, 0))
    return A


def plumb_tags(A, keys=('tagW!', 'tagV!')):
    # tags tied to the staff hang plumb unless a pose sways them (absolute angle 0 = hanging straight down)
    for a in A.values():
        for _, p in a['frames']:
            for k in keys:
                p.setdefault(k, 0.0)
    return A


def _verspear():
    F = build_verspear()
    return F, plumb_tags(anims_verspear(F)), dict(range={'thrust': 3.4, 'lift': 2.7})


# ================================================================== B-VER-N04 seam bat (0.85 m with the wing up)
# A slender grey-brown fox-bodied bat with tall upright ears; ONE oversized membrane wing gone hard under a skin of
# mirror scales, stitched down the middle; the far wing a shrivelled stub; a long tail of loose mirror shards
# (조각난 꼬리).  Anchor (0, 0) = bottom centre of the 16 x 14 flying body box.  The near wing flaps by scaling its
# height like the bell swift's.
def mats_seam():
    m = mb.mats_remnant()
    m.update({
        'fur': mb.M(['#1a1713', '#2b2620', '#3f3830', '#564e43', '#6e6556', '#867c6b'], cut=[0.2, 0.38, 0.56, 0.76, 0.92],
                    rim=0.25, amb=0.34),
        'furl': mb.M(['#3a352e', '#544e45', '#70695e', '#8a8276'], cut=[0.3, 0.55, 0.8], amb=0.36),
        'memb': mb.M(['#2f333b', '#434852', '#5a606b', '#737a85', '#8f96a0', '#aab0b8'], cut=[0.18, 0.36, 0.56, 0.76, 0.92],
                     rim=0.25, amb=0.4, spec=0.3, shine=10),
        'membd': mb.M(['#1f2127', '#2d3038', '#3d414a', '#4f535c'], cut=[0.3, 0.55, 0.8], amb=0.3),
        'mirhi': mb.M(['#b4bec6', '#d9e0e4'], cut=[0.5], amb=0.7),
        'mirlo': mb.M(['#444a55', '#515864'], cut=[0.5], amb=0.5),
        'mirtint': mb.M(['#767c90', '#8e93a8'], cut=[0.5], amb=0.55),
        'finger': mb.M(['#17130f', '#29231d', '#3d352d', '#51483e'], cut=[0.3, 0.55, 0.8]),
        'thread': mb.M(['#16120f', '#231d18'], cut=[0.6]),
        'stitch': mb.M(['#8e8574', '#aea592'], cut=[0.5], amb=0.6),
        'earin': mb.M(['#3f3434', '#594a4a', '#716060'], cut=[0.45, 0.75], amb=0.36),
        'eye': mb.M(['#c3c8cc', '#c3c8cc'], cut=[2]),
        'nose': mb.M(['#100e0e', '#1c1918'], cut=[0.6]),
    })
    return m


SEAM_S = (1.4, -9.4)                     # shoulder
SEAM_WR = (3.4, -19.8)                   # wrist
SEAM_TIPS = [(-4.6, -31.6), (-13.8, -29.8), (-19.8, -22.6), (-21.4, -13.8)]
SEAM_BACK = (-6.6, -8.6)                 # the membrane joins the flank here
SEAM_TAIL = [(-5.8, -7.0), (-9.8, -6.4), (-13.8, -5.6), (-17.6, -4.6), (-21.2, -3.4), (-24.6, -2.2)]


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def seam_outline(S=SEAM_S, WR=SEAM_WR, TIPS=SEAM_TIPS, BACK=SEAM_BACK):
    pts = [S, WR, (WR[0] - 0.4, WR[1] - 1.8)]
    for k, t in enumerate(TIPS):
        pts.append(t)
        nxt = TIPS[k + 1] if k + 1 < len(TIPS) else BACK
        mid = _lerp(t, nxt, 0.5)
        pull = WR if k + 1 < len(TIPS) else S
        pts.append(_lerp(mid, pull, 0.1 if k + 1 < len(TIPS) else 0.1))
    pts.append(BACK)
    return pts


def _inside(pts, x, y):
    n, c = len(pts), False
    for i in range(n):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


def build_stitchbat():
    s = QuadSkel()
    s.bone('body', None, (-1.0, -7.0), (5.0, -7.0))
    s.bone('head', 'body', (4.8, -8.2), (9.0, -8.2))
    s.bone('jaw', 'head', (7.6, -7.4), (10.0, -6.9))
    s.bone('earN', 'head', (5.4, -10.4), (5.0, -17.4))
    s.bone('earF', 'head', (6.4, -10.6), (6.2, -17.4))
    s.bone('wN', 'body', SEAM_S, (-4.6, -31.6))
    s.bone('wF', 'body', (2.6, -9.8), (-1.0, -22.0))
    s.bone('lfN', 'body', (2.8, -5.0), (2.4, -0.4))
    s.bone('lfF', 'body', (3.8, -5.2), (3.4, -0.8))
    s.bone('lhN', 'body', (-4.4, -5.4), (-5.6, -0.4))
    s.bone('lhF', 'body', (-3.4, -5.6), (-4.6, -0.8))
    s.chain('tail', 'body', SEAM_TAIL)
    ch = Beast(s, mats_seam(), mb.OUTLINE)
    A = ch.add
    outline = seam_outline()
    # ---- the far wing: a shrivelled dark stub of the same shape
    fs = lambda p: (2.6 + (p[0] - SEAM_S[0]) * 0.5, -9.8 + (p[1] - SEAM_S[1]) * 0.52)
    far = [fs(p) for p in outline]
    A('wF', 'poly', 'membd', 2.0, pts=far, bevel=0.6, group='wings', dim=0.2)
    A('wF', 'capsule', 'finger', 2.2, p0=fs(SEAM_S), p1=fs(SEAM_WR), r0=0.6, r1=0.45, group='wings', line=False, dim=0.2)
    for t in SEAM_TIPS[:3]:
        A('wF', 'capsule', 'finger', 2.1, p0=fs(SEAM_WR), p1=fs(t), r0=0.3, r1=0.2, group='wings', line=False, dim=0.2)
    # ---- far legs, tail, body
    def leg(bone, z, dim, fore):
        if fore:
            p0, p1, p2 = s.bones[bone].pivot, None, None
            x, y = p0
            A(bone, 'capsule', 'fur', z, p0=(x, y), p1=(x + 0.8, y + 2.6), r0=1.0, r1=0.6, group='legs', dim=dim, normal='tube')
            A(bone, 'capsule', 'fur', z + 0.1, p0=(x + 0.8, y + 2.6), p1=(x - 0.2, y + 4.6), r0=0.5, r1=0.4, group='legs',
              dim=dim, line=False)
            A(bone, 'ellipse', 'finger', z + 0.2, c=(x + 0.2, y + 4.8), rx=0.8, ry=0.45, group='legs', dim=dim, line=False)
        else:
            x, y = s.bones[bone].pivot
            A(bone, 'capsule', 'fur', z, p0=(x, y), p1=(x - 1.8, y + 2.6), r0=1.3, r1=0.7, group='legs', dim=dim, normal='tube')
            A(bone, 'capsule', 'fur', z + 0.1, p0=(x - 1.8, y + 2.6), p1=(x - 1.0, y + 4.8), r0=0.55, r1=0.4, group='legs',
              dim=dim, line=False)
            A(bone, 'ellipse', 'finger', z + 0.2, c=(x - 0.6, y + 5.0), rx=0.8, ry=0.45, group='legs', dim=dim, line=False)
    leg('lhF', 4.0, 0.3, False)
    leg('lfF', 4.2, 0.3, True)
    # tail: a thin furred core under a frayed run of mirror shards that thins out and breaks off at the end
    names = s.chains['tail']
    tube(A, names, SEAM_TAIL, [1.4, 1.15, 0.9, 0.7, 0.5, 0.35], 'fur', 6.0, group='tail')

    def shard(bone, z, c, ang, L, W, mat, dim=0.0):
        a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
        pts = [(c[0] - ux * L * 0.2, c[1] - uy * L * 0.2), (c[0] + px * W, c[1] + py * W), (c[0] + ux * L, c[1] + uy * L),
               (c[0] - px * W * 0.7, c[1] - py * W * 0.7)]
        A(bone, 'poly', mat, z, pts=pts, bevel=0.3, group='tail', dim=dim)
    k = 0
    for i, nm in enumerate(names):
        (x0, y0), (x1, y1) = SEAM_TAIL[i], SEAM_TAIL[i + 1]
        dirn = math.degrees(math.atan2(y1 - y0, x1 - x0))
        n = 3 if i < 3 else 2
        for j in range(n):
            t = (j + 0.3) / n
            if i == len(names) - 1 and j == 1:
                t = 1.05                                # a loose shard past the break
            c = _lerp((x0, y0), (x1, y1), t)
            side = 1 if k % 2 else -1
            L = 4.6 - 0.4 * i; W = 1.8 - 0.18 * i
            mat = ('memb', 'mirtint', 'memb', 'mirlo', 'mirtint', 'mirhi')[k % 6]
            shard(nm, 6.3 + 0.01 * k, (c[0], c[1] + side * 0.5), dirn + side * 30, L, W, mat)
            k += 1
    # body
    A('body', 'ellipse', 'fur', 10, c=(-0.6, -6.8), rx=5.7, ry=2.9, rot=-6, group='body')
    A('body', 'poly', 'fur', 10.2, pts=mb.jag(3.0, -6.6, 2.2, 3.4, 5, a0=-40, a1=140, wob=0.2), bevel=0.5, group='body',
      line=False)                                         # chest ruff
    A('body', 'ellipse', 'furl', 10.3, c=(0.4, -5.0), rx=4.0, ry=1.1, rot=-6, group='body', line=False)
    A('body', 'capsule', 'fur', 10.4, p0=(3.0, -7.4), p1=(5.6, -8.4), r0=1.8, r1=1.5, group='body', line=False)
    leg('lhN', 12.0, 0.0, False)
    leg('lfN', 12.2, 0.0, True)
    # head: a fox-like muzzle, dark eye with a pale glint, tall upright ears
    A('earF', 'poly', 'fur', 12.6, pts=[(5.8, -10.6), (5.3, -14.2), (6.2, -17.8), (7.4, -14.4), (7.6, -10.8)], bevel=0.6,
      group='head', dim=0.25)
    A('earF', 'poly', 'earin', 12.7, pts=[(6.2, -11.4), (6.0, -14.2), (6.3, -16.4), (7.0, -14.2), (7.0, -11.4)], bevel=0.4,
      group='head', dim=0.25, line=False)
    A('head', 'ellipse', 'fur', 14, c=(6.6, -8.9), rx=2.8, ry=2.4, group='head')
    A('jaw', 'capsule', 'furl', 13.8, p0=(7.6, -7.3), p1=(10.0, -6.8), r0=0.7, r1=0.45, group='head')
    A('head', 'capsule', 'fur', 14.2, p0=(7.4, -8.6), p1=(10.8, -7.7), r0=1.25, r1=0.65, group='head')
    A('head', 'capsule', 'furl', 14.25, p0=(7.6, -7.6), p1=(10.2, -7.2), r0=0.55, r1=0.35, group='head', line=False)
    A('head', 'ellipse', 'nose', 14.4, c=(10.9, -7.8), rx=0.5, ry=0.42, group='head', line=False)
    A('head', 'ellipse', 'nose', 14.4, c=(7.7, -9.3), rx=0.55, ry=0.5, group='head', line=False)
    A('head', 'ellipse', 'eye', 14.5, c=(7.9, -9.5), rx=0.25, ry=0.25, group='eyeglint', line=False)
    A('earN', 'poly', 'fur', 15.0, pts=[(4.4, -10.4), (3.8, -14.0), (4.8, -18.0), (6.2, -14.2), (6.6, -10.6)], bevel=0.6,
      group='head')
    A('earN', 'poly', 'earin', 15.1, pts=[(4.9, -11.2), (4.6, -14.0), (5.0, -16.6), (5.8, -14.0), (5.9, -11.2)], bevel=0.4,
      group='head', line=False)
    # ---- the near wing: mirror-scaled membrane, finger bones, the seam down the middle
    g = 'wings'
    A('wN', 'poly', 'memb', 20.0, pts=outline, bevel=0.8, group=g)
    import random
    rnd = random.Random(404)
    tiles = 0
    while tiles < 34:
        x, y = rnd.uniform(-21, 3), rnd.uniform(-31, -9)
        if not _inside(outline, x, y) or not _inside(outline, x + 1.2, y + 1.2) or not _inside(outline, x - 1.2, y - 1.2):
            continue
        r = rnd.uniform(0.75, 1.25); a = rnd.uniform(0, 90)
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        pts = [(x + ca * r, y + sa * r), (x - sa * r * 0.8, y + ca * r * 0.8), (x - ca * r, y - sa * r),
               (x + sa * r * 0.8, y - ca * r * 0.8)]
        mat = ('mirlo', 'mirtint', 'mirlo', 'mirtint', 'mirhi', 'mirlo')[tiles % 6]
        A('wN', 'poly', mat, 20.1 + 0.001 * tiles, pts=pts, group=g, line=False, flat_shade=1)
        tiles += 1
    A('wN', 'capsule', 'finger', 20.4, p0=SEAM_S, p1=SEAM_WR, r0=1.0, r1=0.7, group=g)
    A('wN', 'capsule', 'finger', 20.45, p0=SEAM_WR, p1=(SEAM_WR[0] + 1.6, SEAM_WR[1] - 0.6), r0=0.45, r1=0.2, group=g,
      line=False)                                          # thumb claw
    for t in SEAM_TIPS:
        A('wN', 'capsule', 'finger', 20.3, p0=SEAM_WR, p1=t, r0=0.55, r1=0.3, group=g, line=False)
    # the seam: a dark thread line with pale cross stitches from the top finger down to the flank
    seam = [_lerp(SEAM_WR, SEAM_TIPS[0], 0.42), (-6.4, -24.4), (-9.0, -18.0), (-9.2, -12.0)]
    for a_, b_ in zip(seam, seam[1:]):
        A('wN', 'capsule', 'thread', 20.5, p0=a_, p1=b_, r0=0.3, r1=0.3, group=g, line=False, flat_shade=1)
        L = math.hypot(b_[0] - a_[0], b_[1] - a_[1]); n = max(1, int(L / 2.2))
        ux, uy = (b_[0] - a_[0]) / L, (b_[1] - a_[1]) / L
        for j in range(n):
            c = _lerp(a_, b_, (j + 0.5) / n)
            A('wN', 'capsule', 'stitch', 20.6, p0=(c[0] - uy * 0.9, c[1] + ux * 0.9), p1=(c[0] + uy * 0.9, c[1] - ux * 0.9),
              r0=0.2, r1=0.2, group=g, line=False, flat_shade=1)
    # cracks across the scales
    for a_, b_ in (((-14.0, -26.6), (-11.4, -23.0)), ((-17.6, -18.6), (-14.2, -16.8)), ((-2.6, -25.4), (-1.0, -22.0))):
        A('wN', 'capsule', 'thread', 20.55, p0=a_, p1=b_, r0=0.2, r1=0.18, group=g, line=False, flat_shade=1)
    return ch


def seam_wing(up, back=0.0, far_lag=0.3, fold=1.0, far=None):
    f = max(-1.0, min(1.15, up))
    fy = f if abs(f) > 0.16 else (0.16 if f >= 0 else -0.16)
    gq = max(-1.0, min(1.1, up - far_lag)) if far is None else far
    gy = gq if abs(gq) > 0.18 else (0.18 if gq >= 0 else -0.18)
    return {'scale': {'wN': (fold, fy), 'wF': (fold, gy)}, 'wN': -back, 'wF': -back * 0.8}


def stitchbat_anims():
    A = {}
    beat = [(1.0, 1.6), (0.35, 0.5), (-0.5, -0.7), (0.25, 0.2)]
    TAIL = [(SEAM_TAIL and ['tail0', 'tail1', 'tail2', 'tail3', 'tail4'], 0.32, 0.03, 0.5)]

    def hov(i, pitch=0.0, dy=0.0, back=0.0, k=1.0, **kw):
        up, bob = beat[i % 4]
        p = merge(seam_wing(up * k, back=back), {'root': (0, -bob * k + dy), 'body': pitch,
                                                 'lfN': 10, 'lfF': 14, 'lhN': 14, 'lhF': 18})
        p.update(kw)
        return p
    A['idle'] = dict(loop=True, frames=[(6, hov(i)) for i in range(4)], chains=TAIL)
    A['fly'] = dict(loop=True, frames=[(5, hov(i, pitch=-6, back=6, lfN=30, lfF=34, lhN=34, lhF=38)) for i in range(4)],
                    chains=TAIL, vel=(1.2, 0))
    # 소리가 난 지점 위에서 1초: hangs over the noise, ears pricked forward, a short call, head tilted down
    A['listen'] = dict(loop=False, chains=TAIL, frames=[
        (6, hov(0, pitch=4, earN=16, earF=14, head=18, jaw=24)),
        (6, hov(1, pitch=4, earN=16, earF=14, head=18, jaw=18)),
        (6, hov(2, pitch=4, earN=12, earF=10, head=20, jaw=4)),
        (6, hov(3, pitch=4, earN=18, earF=16, head=22)),
        (6, hov(0, pitch=4, earN=14, earF=12, head=20)),
        (6, hov(1, pitch=4, earN=20, earF=18, head=22)),
        (6, hov(2, pitch=4, earN=10, earF=8, head=20)),
        (6, hov(3, pitch=4, earN=16, earF=14, head=22)),
        (6, hov(0, pitch=4, earN=18, earF=16, head=20)),
        (6, hov(1, pitch=4, earN=14, earF=12, head=22)),
        (6, hov(2, pitch=4, earN=16, earF=14, head=20)),
    ])
    # resting low at the knight's height: slow, tired beats, ears laid back, tail hanging
    A['rest'] = dict(loop=True, chains=TAIL, frames=[(8, hov(i, k=0.75, pitch=6, earN=-14, earF=-12, head=8,
                                                             lfN=4, lfF=6, lhN=6, lhF=8)) for i in range(4)])
    A['hurt'] = dict(loop=False, chains=TAIL, frames=[
        (4, merge(seam_wing(0.2, back=26), {'root': (-1.5, -1.0), 'body': 16, 'head': 12, 'earN': -20, 'earF': -18})),
        (10, merge(seam_wing(0.7, back=8), {'root': (-0.5, 0), 'body': 6}))])
    # 접힌 급강하 dive (W 0.85 / A 0.15 / R 0.65): the wing spread all the way with a short cry, then folded, a straight
    # dive along the locked line
    spread = merge(seam_wing(1.15, back=-8, far=1.0), {'root': (0, -1.6), 'body': -8, 'jaw': 28, 'head': -10,
                                                       'earN': 8, 'earF': 8, 'lfN': 20, 'lhN': 24, 'lfF': 22, 'lhF': 26})
    tuck = {'lfN': 70, 'lfF': 74, 'lhN': 60, 'lhF': 64, 'earN': -30, 'earF': -28}
    dive_fold = merge(seam_wing(0.5, back=74, fold=0.85, far=0.3), {'root': (1.0, 0), 'body': 30, 'head': 4}, tuck)
    A['dive'] = dict(loop=False, hit=(4, 6), box=[-8, -12, 20, 10], chains=TAIL, frames=[
        (11, hov(0, pitch=-2)),
        (13, spread),
        (12, merge(spread, {'root': (0, -2.0), 'jaw': 16, 'scale': {'wN': (1.0, 1.18)}})),
        (15, merge(seam_wing(0.85, back=36, far=0.4), {'root': (0, -1.0), 'body': 14, 'jaw': 0, 'head': -2}, tuck)),
        (4, merge(dive_fold, {'fx': [fxshape('capsule', 'mirhi', 3, p0=(-9, -13), p1=(-23, -20), r0=0.45, r1=0.3,
                                             line=False, flat_shade=1),
                                     fxshape('capsule', 'mirhi', 3, p0=(-11, -7), p1=(-24, -12), r0=0.45, r1=0.3,
                                             line=False, flat_shade=1)]})),
        (5, dive_fold),
        (12, merge(seam_wing(0.45, back=50, fold=0.9, far=0.3), {'root': (0.6, 0), 'body': 22, 'head': 2}, tuck)),
        (14, merge(seam_wing(0.1, back=20), {'root': (0, 0.6), 'body': 6})),
        (13, hov(0, pitch=-2)),
    ])
    # 막날개 튕김 flick (W 0.7 / A 0.15 / R 0.85): sinks low and folds the wing tips forward over its head, then
    # snaps the membrane out level in front of it
    low = {'root': (0, 2.6), 'body': 8, 'head': 10, 'earN': -8, 'earF': -6, 'lfN': -4, 'lhN': -6}
    f0 = merge(seam_wing(0.9, back=-34, fold=0.8, far=0.5), low)
    f1 = merge(seam_wing(0.95, back=-48, fold=0.72, far=0.4), low, {'root': (-0.6, 3.2), 'body': 12})
    fa = merge(seam_wing(1.0, back=-96, fold=0.4, far=0.2), {'root': (1.6, 1.4), 'body': 0, 'head': -4})
    fb = merge(seam_wing(1.05, back=-100, fold=0.36, far=0.2), {'root': (2.0, 1.2), 'body': -2, 'head': -6})
    A['flick'] = dict(loop=False, hit=(3, 5), box=[2, -10, 30, 14], chains=TAIL, frames=[
        (14, merge(hov(1, k=0.6), low)),
        (14, f0),
        (14, f1),
        (4, merge(fa, {'fx': [fxshape('capsule', 'mirhi', 3, p0=(14, -10), p1=(30, -6), r0=0.4, r1=0.3, line=False,
                                      flat_shade=1),
                              fxshape('capsule', 'mirhi', 3, p0=(14, -1), p1=(31, 0), r0=0.4, r1=0.3, line=False,
                                      flat_shade=1)]})),
        (5, fb),
        (18, merge(seam_wing(0.75, back=-70), {'root': (1.0, 1.4)})),
        (17, merge(seam_wing(0.9, back=-24), {'root': (0.4, 0.6)})),
        (16, hov(0, k=0.8)),
    ])
    dn = {'root': (0, 3.0), 'body': 6, 'head': 18, 'earN': -24, 'earF': -20, 'lfN': -40, 'lfF': -36, 'lhN': 60, 'lhF': 56,
          'scale': {'wN': (1.0, -0.3), 'wF': (1.0, -0.3)}, 'wN': -56, 'wF': -50, 'settle': ['body', 'head', 'wings']}
    A['stagger'] = dict(loop=True, chains=TAIL, frames=[
        (18, dn), (6, merge(dn, {'scale': {'wN': (1.0, 0.35), 'wF': (1.0, 0.3)}, 'wN': -34})),
        (14, merge(dn, {'head': 12, 'earN': -16})), (8, merge(dn, {'scale': {'wN': (1.0, 0.65), 'wF': (1.0, 0.5)}}))])
    A['death'] = dict(loop=False, chains=TAIL, frames=[
        (6, merge(seam_wing(0.2, back=40), {'body': 28, 'head': 20})),
        (8, merge(seam_wing(-0.5, back=60), {'root': (0, 2), 'body': 40})),
        (10, merge(dn, {'body': 12})),
        (60, merge(dn, {'body': 14, 'scale': {'wN': (1.0, -0.22), 'wF': (1.0, -0.2)}, 'wN': -72, 'wF': -66,
                        'hide': ('eyeglint',)})),
    ])
    return A


def _stitchbat():
    return build_stitchbat(), stitchbat_anims(), dict(range={'dive': 5.0, 'flick': 2.0})


# ================================================================== fx_c4
# Entity sheet for js/sim/mobs_c4.js: 'plaque' (the thrown grave plaque, spinning; centred at (0, -4) = the 8 x 8
# projectile body's centre), 'wave' (the bell echo: a ring centred on the entity, r = 6 + 0.85 t as in c4wave),
# 'flash' / 'flash_small' (the lantern's light thrown forward from the lantern face; the entity fades it),
# 'crack' (the mirror crack decal a scratcher climbed out of; bottom at the floor).
class FxBeast(Beast):
    def render(self, pose, box, extra=(), hide=(), light=None, outline=True, tint=None):
        return Beast.render(self, pose, box, extra=extra, hide=hide, light=light,
                            outline=outline and not pose.get('nooutline'), tint=tint)


def mats_fx():
    m = mats_kmon()
    m.update(mats_border())
    lm = mats_lantern()
    m.update({k: lm[k] for k in ('light', 'lighthot')})
    m.update({
        'silver': mb.M(['#8d9398', '#b4b9bd', '#d6d9db', '#eef0f0'], cut=[0.3, 0.55, 0.8], amb=0.7, rim=0.0),
        'silverd': mb.M(['#6c7378', '#8b9196'], cut=[0.5], amb=0.7, rim=0.0),
    })
    return m


def plaque_prims():
    """a small arch-topped grave plaque, centred on (0, 0)"""
    P, cap, ell, poly = _prims()
    hw, yb, yt = 2.7, 3.8, -3.8
    pts = [(-hw, yb), (hw, yb), (hw, yt + hw)]
    for k in range(1, 6):
        a = math.radians(k * 30)
        pts.append((hw * math.cos(a), yt + hw - hw * math.sin(a)))
    pts.append((-hw, yt + hw))
    poly('stone', 1.0, pts, bevel=1.0)
    cap('carve', 1.01, (0, -2.4), (0, 0.8), 0.3, line=False, flat_shade=1)
    cap('carve', 1.01, (-1.1, -1.4), (1.1, -1.4), 0.3, line=False, flat_shade=1)
    cap('carve', 1.01, (-1.2, 2.3), (1.2, 2.3), 0.22, line=False, flat_shade=1)
    return P


def wave_ring(r, front=1.0):
    out = []
    n = max(12, int(r * 2.2))
    for k in range(n):
        a0 = 360.0 * k / n; a1 = 360.0 * (k + 1.05) / n
        am = math.radians((a0 + a1) / 2)
        w = 0.45 + 0.5 * front * max(0.0, math.cos(am))            # the leading arc is heavier
        t0, t1 = math.radians(a0), math.radians(a1)
        out.append(fxshape('capsule', 'silver', 3.0, p0=(r * math.cos(t0), r * math.sin(t0)),
                           p1=(r * math.cos(t1), r * math.sin(t1)), r0=w, r1=w, line=False, flat_shade=1, group='fx'))
    ri = r * 0.68
    m = max(8, int(ri * 1.4))
    for k in range(m):
        if k % 2:
            continue
        t0 = math.radians(360.0 * k / m); t1 = math.radians(360.0 * (k + 0.8) / m)
        out.append(fxshape('capsule', 'silverd', 2.0, p0=(ri * math.cos(t0), ri * math.sin(t0)),
                           p1=(ri * math.cos(t1), ri * math.sin(t1)), r0=0.32, r1=0.32, line=False, flat_shade=1,
                           group='fx'))
    return out


def flash_shapes(k, sc=1.0):
    """the lantern's square light thrown forward (+x) from the lantern face at (0, 0); k = 0..3 stage"""
    out = []
    L = [10.0, 22.0, 30.0, 34.0][k] * sc
    core = [4.2, 3.6, 2.4, 0.0][k] * sc
    if core:
        out.append(fxshape('poly', 'lighthot', 3.0, pts=[(-core * 0.4, -core), (core * 0.9, -core), (core * 0.9, core),
                                                         (-core * 0.4, core)], bevel=0.6, line=False, flat_shade=1,
                           group='fx'))
    rays = [(-4.6, 0.75), (-2.3, 1.0), (0.0, 0.85), (2.3, 1.0), (4.6, 0.75)]
    for j, (dy, f) in enumerate(rays):
        if k == 3 and j % 2 == 0:
            continue
        y = dy * sc * (1.0 + 0.25 * k)
        x0 = (2.0 + 3.0 * k) * sc; x1 = x0 + L * f
        w = [0.6, 0.5, 0.38, 0.3][k]
        out.append(fxshape('capsule', 'light' if j % 2 else 'lighthot', 2.5, p0=(x0, y), p1=(x1, y * 1.12), r0=w, r1=w * 0.5,
                           line=False, flat_shade=1, group='fx'))
    if k in (1, 2):
        for (x, y) in ((8.0, -7.4), (15.0, 6.8), (21.0, -4.0), (12.0, 1.4)):
            out.append(fxshape('ellipse', 'light', 2.6, c=(x * sc * (0.8 + 0.3 * k), y * sc), rx=0.5, ry=0.5, line=False,
                               flat_shade=1, group='fx'))
    return out


def build_fx():
    s = QuadSkel()
    s.bone('root', None, (0.0, 0.0), (1.0, 0.0))
    return FxBeast(s, mats_fx(), mb.OUTLINE)


def fx_anims():
    A = {}
    pl = plaque_prims()
    A['plaque'] = dict(loop=True, frames=[(2, {'fx': to_fx(place(pl, 0.0, -4.0, ang=45.0 * k))}) for k in range(8)])
    # the ring keeps the dark outline so it reads on the sunlit stone as well as on the dark tower walls
    A['wave'] = dict(loop=False, frames=[(2, {'fx': wave_ring(6.0 + 0.85 * (2 * k + 1))}) for k in range(8)])
    A['flash'] = dict(loop=False, frames=[(d, {'fx': flash_shapes(k), 'nooutline': True})
                                          for k, d in enumerate((3, 4, 5, 8))])
    A['flash_small'] = dict(loop=False, frames=[(d, {'fx': flash_shapes(k, 0.6), 'nooutline': True})
                                                for k, d in enumerate((3, 4, 5, 8))])
    A['crack'] = dict(loop=True, frames=[(60, {'fx': to_fx(crack_prims())})])
    return A


def _fx():
    return build_fx(), fx_anims(), dict(range={})


# ================================================================== registry
SHEETS = {
    'mob_graverobber': ('fig', _graverobber, (-80, -90, 160, 100)),
    'mob_lanternman': ('fig', _lanternman, (-80, -90, 170, 100)),
    'mob_cliffram': ('beast', _cliffram, (-80, -90, 170, 100)),
    'mob_bellswift': ('beast', _bellswift, (-50, -60, 100, 80)),
    'mob_mirrorscratch': ('beast', _mirrorscratch, (-60, -50, 120, 60)),
    'mob_verspear': ('fig', _verspear, (-90, -130, 200, 140)),
    'mob_stitchbat': ('beast', _stitchbat, (-60, -60, 120, 80)),
    'fx_c4': ('beast', _fx, (-30, -40, 80, 62)),
}
