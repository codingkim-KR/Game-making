# Chapter 8 "대칭 왕궁과 검은 왕" normal enemies (E-PAL, the demon king's mirrored palace: the old kingdom's
# palace rebuilt as its reflection - black lacquer, cold silver, dim gold, wax ivory, deep violet, mirror
# cyan-grey).  No bright red / orange anywhere (reserved for attack warnings): flames are cold ivory-white.
#
#   mob_waxservant  E-PAL-N01 촛농 시종      palace maid under a tiered helmet of dripped wax with a candle on top,
#                                            puffed violet sleeves, lacquer bodice, brocade dress + pale apron,
#                                            a tall three-candle candelabra staff
#   mob_crestknight E-PAL-N02 문장 판금검사  narrow black-lacquer plate with dim gold filigree, a crested sallet,
#                                            a long pale brocade cape on one shoulder, a long straight sword
#   mob_drapespear  E-PAL-N03 휘장 창수      very tall guard in a long violet robe over lacquer plate, a tall
#                                            silver gorget, closed helm, a long spear with a black pennon under
#                                            the head (pennon at the waist = ground thrust, overhead = leap)
#   mob_coretuner   E-PAL-N04 성핵 조율자    stooped old tuner: feathered beret, grey beard, long plum coat, a round
#                                            resonator on the chest whose ring has four segments (lit in order
#                                            before the floor band), a tuning-peg rod
#   mob_mirrormaid  E-PAL-N05 거울면 여종    hunched maid: head scarf, apron, a large gold-framed oval hand mirror
#                                            (a pale hand reaches inside it before the reflected strike), a rag
#   mob_needlebird  E-PAL-N06 수여 바늘새    heron-like flyer: lacquer plumage, a long silver needle beak, a small
#                                            birdcage collar with a tassel, a pale shard glowing in the breast
#   fx_c8           ember + burst, floor band burst, the tuner's ward + pulse, the maid's reflected arm and
#                   glyphs (one frame per distance), the spear's landing line, the bird's three notes
#
# Humans: mobs_human.Fig (scaled humanoid rig, IK keys fF/fB/hF/hB/gB) through Fig8, which adds long dresses
# drawn per frame from the posed legs (Robe), optional groups shown by pose['show'], and flame bones that stay
# upright.  The bird: mobs_beast.QuadSkel/Beast.  Nothing in those modules is modified.
import math
import os
import mobs_human as mh
from mobs_human import (Fig, Q, stance, breathe, walk_cycle, hurt_pair, std_stagger, std_death, T, legs, arms, M,
                        C4, C5, _m)
import mobs_beast as mb
from mobs_beast import QuadSkel, Beast, merge, fxshape
from rig import Character, Skeleton, Shape, apply

PX_PER_M = 25.5


# ------------------------------------------------------------------ materials
def mats_pal():
    return {
        'lacq': M(['#09080d', '#141119', '#211c28', '#302938', '#443b4e', '#5d5369'],
                  cut=[0.2, 0.38, 0.56, 0.76, 0.95], spec=0.55, shine=16, rim=0.32, amb=0.16),
        'lacqd': M(['#08070b', '#100e14', '#19151f', '#241e2c'], cut=C4, spec=0.3, shine=10, amb=0.14),
        'silver': M(['#262832', '#41444f', '#636773', '#8a8f99', '#b4b8bf', '#dadde1'],
                    cut=[0.2, 0.38, 0.56, 0.76, 0.95], spec=0.55, shine=14, rim=0.32, amb=0.2),
        'gold': M(['#211c14', '#3b3423', '#5a5036', '#7a6e48', '#988c5e'], cut=C5, spec=0.4, shine=10, rim=0.25,
                  amb=0.22),
        'goldd': M(['#1a1610', '#2e281b', '#463e2a', '#5e543a'], cut=C4, spec=0.3, shine=8, amb=0.2),
        'wax': M(['#47433c', '#746e5e', '#a09883', '#c7bfa7', '#e2dbc4', '#f2eee1'],
                 cut=[0.16, 0.34, 0.54, 0.74, 0.92], amb=0.42, rim=0.2),
        'waxd': M(['#38342d', '#5a5549', '#7f7866', '#a19a84'], cut=C4, amb=0.36),
        'violet': M(['#110c19', '#1d152a', '#2b1f3d', '#3c2c52', '#4f3c69'], cut=C5, amb=0.24),
        'violetd': M(['#0c0912', '#150f1e', '#1f172b', '#2a2039'], cut=C4, amb=0.2),
        'plum': M(['#140f17', '#221a26', '#332738', '#45364b', '#594760'], cut=C5, amb=0.24),
        'brocade': M(['#2a2731', '#46424f', '#6b6674', '#938e99', '#b8b3ba', '#d2cdd0'],
                     cut=[0.18, 0.36, 0.56, 0.76, 0.94], amb=0.3),
        'linen': M(['#3a3740', '#5f5c64', '#8a868b', '#b1acab', '#cfcac4'], cut=C5, amb=0.3),
        'apron': M(['#2c2932', '#47434e', '#6a6570', '#8e8990', '#aaa5a7'], cut=C5, amb=0.28),
        'mirror': M(['#26343b', '#405860', '#61818a', '#8eaeb5', '#bcd5d9', '#e4f1f1'],
                    cut=[0.2, 0.38, 0.56, 0.76, 0.94], spec=0.7, shine=18, rim=0.35, amb=0.3),
        'skin': M(['#29232a', '#463d46', '#6a5e66', '#8f8287', '#b0a3a4'], cut=[0.22, 0.42, 0.66, 0.9], amb=0.36,
                  rim=0.15),
        'hairg': M(['#2e2c33', '#4f4c55', '#7a7680', '#a5a1a8', '#c6c2c6'], cut=C5, amb=0.3),
        'flame': M(['#a9c2c4', '#dcece9', '#fbfffd'], cut=[0.3, 0.62], amb=0.95, rim=0.0),
        'glow': M(['#6f8c95', '#a3c3c8', '#d3eaea', '#f3fbfa'], cut=[0.3, 0.55, 0.8], amb=0.85),
        'shard': M(['#6c6d90', '#a2a5cb', '#d3d6ef', '#f1f2fb'], cut=[0.3, 0.55, 0.8], amb=0.85),
        'ghost': M(['#5d7880', '#86a6ad', '#b3cfd3', '#dcecec'], cut=[0.3, 0.55, 0.8], amb=0.7, rim=0.2),
        'dark': M(['#0b0910', '#0b0910'], cut=[2]),
        'eye': M(['#cfe2e0', '#cfe2e0'], cut=[2]),
    }


# ------------------------------------------------------------------ geometry helpers (dresses)
def hull(pts):
    p = sorted(set((round(x, 3), round(y, 3)) for x, y in pts))
    if len(p) <= 2:
        return p

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo = []
    for q in p:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    up = []
    for q in reversed(p):
        while len(up) >= 2 and cr(up[-2], up[-1], q) <= 0:
            up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]


def clip_y(poly, ymax):
    out = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        ia, ib = a[1] <= ymax, b[1] <= ymax
        if ia:
            out.append(a)
        if ia != ib:
            t = (ymax - a[1]) / (b[1] - a[1])
            out.append((a[0] + t * (b[0] - a[0]), ymax))
    return out


def clip_half(poly, p0, p1):
    """keep the part of poly on the right-hand side of the directed line p0 -> p1 (screen coords, y down)"""
    def side(q):
        return (p1[0] - p0[0]) * (q[1] - p0[1]) - (p1[1] - p0[1]) * (q[0] - p0[0])
    out = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        sa, sb = side(a), side(b)
        if sa <= 0:
            out.append(a)
        if (sa <= 0) != (sb <= 0):
            t = sa / (sa - sb)
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return out


def circ(c, r, n=10):
    return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def lerp2(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def inside(poly, x, y):
    c = False
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


def edge_dist(poly, x, y):
    best = 1e9
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        dx, dy = x1 - x0, y1 - y0
        L = dx * dx + dy * dy or 1e-9
        t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / L))
        best = min(best, math.hypot(x - x0 - t * dx, y - y0 - t * dy))
    return best


class Robe:
    """a long dress / robe / coat drawn per frame as the hull of the waist and the posed legs.
    length: 0..1 along the thigh, 1..2 along the shin (2 = ankle); flare: extra hem radius (reference px);
    legs: which legs it covers ('FB' dress, 'F' a front apron); dots: material of a small brocade pattern."""
    def __init__(self, mat, z=26.0, length=1.9, rt=3.0, rs=2.4, flare=1.2, waist=(-4.3, 4.1), top=-0.5, legs='FB',
                 trim=None, trim_w=1.0, group='robe', bevel=2.0, dim=0.0, dots=None, dot_step=(2.6, 2.8), hem=-0.25):
        self.mat, self.z, self.length, self.rt, self.rs, self.flare = mat, z, length, rt, rs, flare
        self.waist, self.top, self.legs, self.trim, self.trim_w = waist, top, legs, trim, trim_w
        self.group, self.bevel, self.dim, self.dots, self.dot_step, self.hem = group, bevel, dim, dots, dot_step, hem


def robe_shapes(F, bones, rb):
    j, s = F.j, F.sx
    Mp = bones['pelvis'][0]
    hip = j['hip']
    wy = j['waist'][1] + rb.top * F.sy
    pts = [apply(Mp, (hip[0] + rb.waist[0] * s, wy)), apply(Mp, (hip[0] + rb.waist[1] * s, wy)),
           apply(Mp, (hip[0] + (rb.waist[0] - 0.3) * s, hip[1] + 1.5 * F.sy)),
           apply(Mp, (hip[0] + (rb.waist[1] + 0.3) * s, hip[1] + 1.5 * F.sy))]
    L = rb.length
    for sd in rb.legs:
        Ml, Ms = bones['leg' + sd][0], bones['shin' + sd][0]
        hp, kn, an = j['hip' + sd], j['kn' + sd], j['an' + sd]
        if L < 1.0:
            for t in (0.0, L * 0.5, L):
                pts += circ(apply(Ml, lerp2(hp, kn, t)), (rb.rt + rb.flare * t / L) * s)
            continue
        for t in (0.0, 0.5, 1.0):
            pts += circ(apply(Ml, lerp2(hp, kn, t)), (rb.rt + 0.25 * rb.flare * t) * s)
        for t in (0.34, 0.67, 1.0):
            tt = min(t, L - 1.0)
            f = rb.flare * (tt / max(L - 1.0, 1e-3))
            pts += circ(apply(Ms, lerp2(kn, an, tt)), (rb.rs + f) * s, 12)
            if t >= L - 1.0:
                break
    pl = clip_y(hull(pts), rb.hem)
    if len(pl) < 3:
        return []
    out = [Shape(None, 'poly', rb.mat, rb.z, bevel=rb.bevel * s, group=rb.group, dim=rb.dim, pts=pl)]
    ymax = max(q[1] for q in pl)
    if rb.trim:
        band = clip_half(pl, (1000, ymax - rb.trim_w * s), (-1000, ymax - rb.trim_w * s))
        if len(band) >= 3:
            out.append(Shape(None, 'poly', rb.trim, rb.z + 0.02, bevel=0.5, group=rb.group, line=False, dim=rb.dim,
                             pts=band))
    if rb.dots:
        ox, oy = apply(Mp, hip)
        sx_, sy_ = rb.dot_step
        for gy in range(-2, 14):
            for gx in range(-5, 6):
                x = ox + (gx + 0.5 * (gy % 2)) * sx_ * s
                y = oy - 1.0 * F.sy + gy * sy_ * F.sy
                if y > ymax - rb.trim_w * s - 1.2 or not inside(pl, x, y) or edge_dist(pl, x, y) < 1.3:
                    continue
                out.append(Shape(None, 'ellipse', rb.dots, rb.z + 0.03, group=rb.group, line=False, dim=rb.dim,
                                 flat_shade=1, c=(x, y), rx=0.42, ry=0.5))
    return out


class Fig8(Fig):
    """Fig + per-frame dresses (robes), optional groups (hidden unless pose['show'] lists them) and flame
    bones that point up whatever the candle does (pose 'flean' leans them, + = toward the front)"""
    def __init__(self, mats, **kw):
        super().__init__(mats, **kw)
        self.robes = []
        self.opt = set()
        self.flames = []
        self._fc = 0

    def flame(self, name, parent, pivot, mat='flame', z=50.0, size=1.0, raw=True, group='flames'):
        """a cold candle flame on its own bone (rest: pointing +x from the wick); drawn upright by post()"""
        self.bone(name, parent, pivot, raw=raw)
        bx, by = pivot if raw else self.P(*pivot)
        k = size
        self.ch.add(name, 'ellipse', 'glow', z - 0.1, c=(bx + 1.9 * k, by), rx=2.7 * k, ry=1.9 * k, group=group,
                    line=False)
        self.ch.add(name, 'poly', mat, z, pts=[(bx + 0.2 * k, by - 0.7 * k), (bx + 1.0 * k, by - 1.25 * k),
                                               (bx + 2.4 * k, by - 0.9 * k), (bx + 4.6 * k, by),
                                               (bx + 2.4 * k, by + 0.9 * k), (bx + 1.0 * k, by + 1.25 * k),
                                               (bx + 0.2 * k, by + 0.7 * k)], bevel=0.5, group=group, line=False)
        self.ch.add(name, 'ellipse', mat, z + 0.1, c=(bx + 1.2 * k, by), rx=0.8 * k, ry=0.6 * k, group=group,
                    line=False, flat_shade=2)
        self.flames.append(name)

    def post(self, pose):
        hide = set(pose.get('hide', ())) | (self.opt - set(pose.get('show', ())))
        pose['hide'] = tuple(sorted(hide))
        self._fc += 1
        lean = pose.get('flean', 0.0)
        for k, b in enumerate(self.flames):
            if b + '!' not in pose:
                pose[b + '!'] = -90 + lean + 5.0 * math.sin(self._fc * 1.7 + k * 2.1)
        self.floor_chains(pose)
        rfx = []
        if self.robes:
            bones = self.skel.solve(pose)
            for rb in self.robes:
                if rb.group in hide:
                    continue
                rfx += robe_shapes(self, bones, rb)
        pose['rfx'] = rfx
        return pose


def _floor_chains(F, pose):
    """cloth chains (cape) that the simulation let sink below the floor are laid along it instead"""
    for chn in F.chains:
        bones = F.skel.solve(pose)
        x, y = apply(bones[chn['parent']][0], chn['pts'][0])
        for k, b in enumerate(chn['bones']):
            rest, L = chn['dirs'][k]
            d = pose.get(b + '!', rest)
            if b + '!' in pose:
                d = pose[b + '!'] + rest
            a = math.radians(d)
            ex, ey = x + L * math.cos(a), y + L * math.sin(a)
            if ey > -0.4:
                s = max(-1.0, min(1.0, (-0.4 - y) / L))
                na = math.degrees(math.asin(s))
                na = 180.0 - na if math.cos(a) <= 0 else na
                pose[b + '!'] = na - rest
                a = math.radians(na)
                ex, ey = x + L * math.cos(a), y + L * math.sin(a)
            x, y = ex, ey


Fig8.floor_chains = _floor_chains


def A_(n, frames, hits, **kw):
    """attack anim from (ticks, pose) frames with explicit hit windows [(i, j), ...]"""
    a = dict(loop=False, frames=list(frames), hit=(hits[0][0], hits[-1][1]))
    if len(hits) > 1:
        a['hits'] = [tuple(h) for h in hits]
    a.update(kw)
    return a


def seq(*parts):
    """frames from (ticks, pose) pairs and lists of them; returns (frames, index of each part start)"""
    fr, idx = [], []
    for p in parts:
        idx.append(len(fr))
        if isinstance(p, list):
            fr += p
        else:
            fr.append(p)
    return fr, idx


def ticks(frames):
    return sum(d for d, _ in frames)


# ================================================================== E-PAL-N01 촛농 시종 (wax servant)
WAX_SY = 0.9


def build_waxservant():
    F = Fig8(mats_pal(), sx=1.0, sy=WAX_SY)
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W
    # ---- dress + apron (drawn per frame from the legs)
    F.robes.append(Robe('violet', z=26.0, length=1.97, rt=3.4, rs=2.9, flare=2.6, waist=(-4.4, 4.0), trim='gold',
                        trim_w=1.1, dots='goldd', dot_step=(2.4, 2.9)))
    F.robes.append(Robe('apron', z=26.6, length=1.3, rt=2.1, rs=1.8, flare=0.8, waist=(0.0, 3.8), legs='F',
                        group='apron', bevel=1.2, trim='wax', trim_w=0.8))
    legs(F, 'lacqd', 'lacqd', 'lacq', rth=(2.3, 2.0), rsh=(1.9, 1.6))
    arms(F, 'violet', 'lacq', 'skin', near=False, rup=(1.8, 1.6), rfo=(1.6, 1.4))
    E('armB', 'violet', 8.4, (-1.8, -32.2), 2.9, 3.3, dim=mh.FAR)                    # far puffed sleeve
    A('armB', 'goldd', 8.5, (-2.6, -34.4), (-2.4, -30.0), 0.3, line=False, dim=mh.FAR)
    # ---- lacquer bodice with gold lacing, pale ruff
    Pl('torso', 'lacq', 19, [(-4.2, -37.4), (2.0, -37.8), (4.0, -34.6), (4.2, -29.6), (3.2, -23.6), (-3.4, -23.6),
                             (-4.6, -29.0), (-4.8, -34.2)], bevel=2.4)
    for y in (-35.2, -32.4, -29.6, -26.8):
        A('torso', 'gold', 19.4, (2.2, y), (3.8, y + 1.6), 0.26, line=False)
        A('torso', 'gold', 19.4, (3.8, y), (2.2, y + 1.6), 0.26, line=False)
    A('torso', 'gold', 19.3, (-4.0, -24.2), (3.4, -24.2), 0.5, line=False)
    Pl('pelvis', 'lacq', 18.5, [(-4.0, -25.0), (3.6, -25.0), (3.8, -19.0), (-4.0, -19.0)], bevel=1.4)
    E('torso', 'linen', 28.2, (0.6, -37.4), 3.6, 1.3)
    for x in (-2.0, -0.4, 1.2, 2.8):
        A('torso', 'waxd', 28.3, (x, -38.4), (x + 0.3, -36.4), 0.22, line=False)
    # ---- head: pale face under a tiered helmet of dripped wax, a candle on top
    A('head', 'skin', 29, (0.4, -38.6), (0.6, -36.6), 1.8)
    E('head', 'skin', 30, (1.6, -41.4), 3.4, 3.7)
    A('head', 'dark', 30.4, (2.2, -41.4), (4.9, -41.2), 0.6, line=False)
    E('head', 'eye', 30.6, (3.6, -41.3), 0.5, 0.45, line=False)
    Pl('head', 'wax', 33, [(-4.6, -38.0), (-5.4, -42.4), (-4.2, -46.0), (-0.6, -47.8), (3.2, -47.2), (5.4, -45.0),
                           (5.8, -43.2), (4.8, -43.0), (2.6, -43.6), (0.6, -43.0), (-1.2, -41.6), (-3.0, -38.2)],
       bevel=1.8)
    for (x0, y0, x1, y1, r) in ((5.4, -43.6, 5.6, -40.6, 0.55), (1.6, -43.4, 1.5, -40.2, 0.5),
                                (-1.0, -41.6, -1.2, -37.4, 0.65), (-3.6, -39.0, -3.8, -35.8, 0.7),
                                (-5.0, -40.0, -5.2, -36.8, 0.55)):
        A('head', 'wax', 33.2, (x0, y0), (x1, y1), r, r * 1.25)
    Pl('head', 'wax', 33.6, [(-3.6, -46.6), (-3.2, -49.2), (-1.0, -50.6), (1.8, -50.4), (3.6, -48.6), (3.8, -46.8),
                             (2.4, -46.2), (0.6, -47.0), (-1.4, -46.2)], bevel=1.4)
    for (x0, y0, x1, y1, r) in ((3.4, -47.4, 3.6, -45.0, 0.5), (-2.8, -47.2, -3.0, -44.6, 0.55),
                                (0.4, -47.4, 0.3, -45.8, 0.45)):
        A('head', 'wax', 33.8, (x0, y0), (x1, y1), r, r * 1.2)
    E('head', 'waxd', 33.9, (0.4, -50.4), 2.6, 1.2)
    A('head', 'wax', 34.2, (0.3, -50.4), (0.3, -54.8), 1.4, 1.25)
    A('head', 'waxd', 34.3, (1.4, -53.4), (1.5, -51.2), 0.45, 0.6)
    A('head', 'dark', 34.4, (0.3, -55.0), (0.3, -56.2), 0.3, line=False)
    F.flame('hfl', 'head', F.P(0.3, -56.2), size=0.95, group='hatflame')
    # ---- near arm, puffed sleeve
    arms(F, 'violet', 'lacq', 'skin', far=False, rup=(1.8, 1.6), rfo=(1.6, 1.4))
    E('armF', 'violet', 40.6, (1.2, -32.2), 3.0, 3.4)
    for x in (-0.2, 1.4, 2.8):
        A('armF', 'gold', 40.8, (x, -34.6), (x + 0.2, -29.8), 0.28, line=False)
    A('foreF', 'linen', 40.9, (1.6, -22.0), (2.2, -21.6), 0.9, line=False)
    # ---- the ember hidden in the far palm / a new wick
    E('handB', 'glow', 8.6, (0.2, -20.2), 1.5, 1.4, group='ember', line=False)
    E('handB', 'flame', 8.7, (0.3, -20.4), 0.8, 0.7, group='ember', line=False)
    A('handB', 'wax', 8.6, (-0.4, -20.0), (1.2, -23.2), 0.35, group='wick', line=False)
    F.opt |= {'ember', 'wick'}
    # ---- the candelabra staff (raw px from the near hand, head along +x)
    A('weapon', 'lacq', 41.4, W(-14.0, 0), W(24.0, 0), 0.75, raw=True, group='weapon')
    E('weapon', 'gold', 41.6, W(-14.4, 0), 1.1, 1.1, raw=True, group='weapon')
    for x in (6.0, 15.0):
        A('weapon', 'gold', 41.6, W(x, 0), W(x + 1.4, 0), 1.05, raw=True, group='weapon', line=False)
    E('weapon', 'gold', 41.7, W(24.4, 0), 1.6, 1.4, raw=True, group='weapon')
    for sg in (-1, 1):       # U-shaped arms with drip pans and candles
        A('weapon', 'gold', 41.6, W(24.6, 0), W(25.4, 3.6 * sg), 0.6, raw=True, group='weapon', line=False)
        A('weapon', 'gold', 41.6, W(25.4, 3.6 * sg), W(27.4, 6.2 * sg), 0.6, raw=True, group='weapon', line=False)
        A('weapon', 'gold', 41.7, W(27.6, 4.6 * sg), W(27.6, 7.8 * sg), 0.5, raw=True, group='weapon', line=False)
        A('weapon', 'wax', 41.9, W(28.2, 6.2 * sg), W(32.0, 6.2 * sg), 1.0, 0.95, raw=True, group='weapon')
        A('weapon', 'waxd', 42.0, W(29.6, 7.1 * sg), W(30.2, 7.3 * sg), 0.35, raw=True, group='weapon', line=False)
        A('weapon', 'dark', 42.0, W(32.0, 6.2 * sg), W(33.0, 6.2 * sg), 0.3, raw=True, group='weapon', line=False)
        F.flame('fl%d' % (0 if sg < 0 else 2), 'weapon', W(33.2, 6.2 * sg))
    A('weapon', 'gold', 41.6, W(24.6, 0), W(29.6, 0), 0.65, raw=True, group='weapon', line=False)
    A('weapon', 'gold', 41.7, W(30.0, -1.8), W(30.0, 1.8), 0.5, raw=True, group='weapon', line=False)
    A('weapon', 'wax', 41.9, W(30.6, 0), W(35.2, 0), 1.05, 1.0, raw=True, group='weapon')
    A('weapon', 'dark', 42.0, W(35.2, 0), W(36.2, 0), 0.3, raw=True, group='weapon', line=False)
    F.flame('fl1', 'weapon', W(36.4, 0))
    F.tip = ('weapon', W(37.0, 0), W(12.0, 0))
    F.muzzle = ('handB', F.hcB)
    return F


def anims_waxservant(F):
    sy = WAX_SY
    g = stance(3.6, -3.6, 0.6, torso=3, head=-3, hF=(7.0, -20.5), weapon_=-88, gB=-6.0)
    A = {}
    A['idle'] = breathe(g, amp=0.6)
    wb = Q(g, fF=None, fB=None)
    A['walk'] = walk_cycle(wb, step=8, ticks=7, lift=1.4, bob=0.5, arm=lambda i, ph: dict(
        hF=(7.0 + 0.4 * math.cos(math.pi * i / 4), -20.5 + 0.4 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(9.0, -12.0), kneel_w=-72, reel_w=-118, drop_w=-80)
    dth = std_death(g, w_fall=8, w_lie=4, w_knee=-66, w_reel=-120)
    for k, (d, p) in enumerate(dth['frames']):
        if k >= 2:
            p['hide'] = ('flames', 'hatflame')
    A['death'] = dth
    # turned away (the sim faces it away from the knight): hunched over the candelabra, flames sheltered
    sh = Q(g, torso=22, head=14, hF=(5.0, -19.0), weapon_=-70, gB=-5.0, root=(-0.6, 1.6), flean=-8)
    A['shelter'] = dict(loop=True, frames=[(16, sh), (16, Q(sh, root=(-0.6, 2.0), torso=24, head=16))])
    # A01 기울인 촛대 (heavy, W 0.85 / A 0.15 / R 0.95): the staff lifted back over the shoulder, the flames lean
    # far back; then a wide diagonal sweep down across the front
    w1 = Q(g, torso=-6, head=-6, hF=(3.0, -30.0), weapon_=-112, gB=-6.0, root=(-0.6, 0.3), flean=-24)
    w2 = Q(g, fF=(5.0, 0), fB=(-6.0, 0), torso=-14, head=-9, hF=(-1.0, -32.0), weapon_=-146, gB=-6.0,
           root=(-2.2, 0.4), flean=-44)
    w3 = Q(w2, torso=-16, root=(-2.6, 0.6), flean=-56, hF=(-1.6, -32.4))
    a1 = Q(g, fF=(9.0, 0), fB=(-6.0, 0.4, 20), torso=12, head=-4, hF=(10.0, -26.0), weapon_=-58, gB=-6.0,
           root=(2.4, 1.8), flean=30)
    a2 = Q(a1, torso=22, head=-2, hF=(11.0, -18.0), weapon_=8, root=(3.8, 3.2), flean=56)
    r1 = Q(a2, torso=26, hF=(10.0, -14.0), weapon_=30, root=(3.8, 3.6), flean=40)
    r2 = Q(g, fF=(8.0, 0), fB=(-5.0, 0), torso=14, head=-2, hF=(9.0, -18.0), weapon_=-40, gB=-6.0, root=(2.0, 2.0),
           flean=10)
    fr, ix = seq([(14, w1), (16, w2), (21, w3)], [(4, a1), (5, a2)], [(18, r1), (20, r2), (19, Q(g, torso=6))])
    A['tilt'] = A_('tilt', fr, [(ix[1], ix[2])])
    # A02 꺼지지 않는 심지 (W 1.0 / A 0.15 / R 0.65): she pinches the flame off her own hat candle, the ember hidden in
    # the cupped palm, a low back-swing and an underhand lob (the ember itself is the c8ember entity)
    p1 = Q(g, hB=(1.6, -44.0), head=-8, torso=0, show=('ember',), hide=('hatflame',))
    p0 = Q(g, hB=(1.0, -43.2), head=-6, torso=0)
    cup = Q(g, hB=(4.2, -26.0), torso=8, head=4, show=('ember',), hide=('hatflame',))
    bk = Q(g, hB=(-7.0, -15.0), torso=10, head=0, root=(-0.4, 1.4), fB=(-5.0, 0), show=('ember',), hide=('hatflame',))
    bk2 = Q(bk, hB=(-8.0, -14.0), root=(-0.6, 1.8))
    t1 = Q(g, hB=(9.0, -19.0), torso=-2, head=-4, fF=(6.0, 0), root=(1.0, 0.8), hide=('hatflame',))
    t2 = Q(t1, hB=(10.0, -25.0), torso=-5)
    fr, ix = seq([(12, p0), (12, p1), (16, cup), (12, bk), (8, bk2)], [(4, t1), (5, t2)],
                 [(20, Q(t2, hB=(8.0, -24.0), torso=-2)), (19, Q(g, hide=('hatflame',)))])
    A['wick'] = A_('wick', fr, [(ix[1], ix[2])], box=False, shoot=ix[1])
    # after the lob: a new wick pushed into the hat candle, her chest open (fixed in place)
    rw0 = Q(g, hB=(2.0, -22.0), torso=6, head=6, hide=('hatflame',), show=('wick',))
    rw1 = Q(g, hB=(1.4, -43.0), torso=-4, head=-10, hide=('hatflame',), show=('wick',), hF=(7.0, -19.0))
    rw2 = Q(rw1, hB=(1.0, -43.6), head=-12, root=(0, 0.4))
    rw3 = Q(rw1, hB=(2.4, -40.0), head=-6, hide=())
    A['rewick'] = dict(loop=False, frames=[(12, rw0), (18, rw1), (12, rw2), (10, rw1), (14, rw3)])
    return A


def _waxservant():
    F = build_waxservant()
    return F, anims_waxservant(F), dict(range={'tilt': 3.1})



# ================================================================== E-PAL-N02 문장 판금검사 (crest knight)
CK_SY = 1.12


def build_crestknight():
    F = Fig8(mats_pal(), sx=1.0, sy=CK_SY,
             cape=[(-2.2, -37.4), (-4.0, -28.4), (-5.2, -19.4), (-6.0, -10.4), (-6.4, -2.8)])
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W
    # ---- long pale brocade cape hanging from the far shoulder (behind everything), dim gold border
    segs = [((-5.8, 0.8), -38.0, -27.6), ((-7.0, 0.2), -28.4, -18.8), ((-8.0, -0.4), -19.4, -9.8),
            ((-8.8, -0.8), -10.4, -2.0)]
    for k, ((x0, x1), y0, y1) in enumerate(segs):
        Pl('cape%d' % k, 'brocade', 0.6 + 0.01 * k, [(x0, y0), (x1, y0), (x1 - 0.4, y1), (x0 - 1.0, y1)], bevel=2.0,
           group='cape', dim=0.1)
        A('cape%d' % k, 'goldd', 0.7, (x0 + 0.2, y0), (x0 - 0.8, y1), 0.45, group='cape', dim=0.1, line=False)
        for yy in ((y0 + y1) / 2,):
            E('cape%d' % k, 'silver', 0.72, ((x0 + x1) / 2 - 0.4, yy), 0.7, 1.0, group='cape', dim=0.1, line=False)
    A('cape3', 'gold', 0.75, (-9.6, -2.4), (-1.2, -2.2), 0.55, group='cape', dim=0.1, line=False)
    # ---- plate legs, pointed sabatons, far arm
    legs(F, 'lacq', 'lacq', 'lacq', greave='lacq', knee='silver', rth=(2.4, 2.1), rsh=(2.0, 1.7))
    for side, z, dim in (('B', 10.8, mh.FAR), ('F', 24.8, 0.0)):
        ax = 0.9 if side == 'F' else -1.6
        A('foot' + side, 'goldd', z, (ax - 2.2, -3.6), (ax + 3.8, -1.2), 0.3, dim=dim, line=False)
    arms(F, 'lacq', 'lacq', 'lacq', bracer='silver', near=False, rup=(2.0, 1.8), rfo=(1.8, 1.6))
    E('armB', 'lacq', 8.6, (-1.8, -33.6), 2.6, 2.2, dim=mh.FAR)
    # ---- narrow ornate cuirass: gold filigree, a mirrored-sun crest on the chest
    Pl('torso', 'lacq', 19, [(-4.4, -37.6), (2.0, -38.0), (4.0, -35.2), (4.4, -30.0), (3.0, -24.2), (-3.6, -24.2),
                             (-4.6, -29.4), (-5.0, -34.4)], bevel=2.2)
    A('torso', 'gold', 19.3, (3.6, -35.4), (2.8, -25.0), 0.35, line=False)
    for (p0, p1) in (((-3.8, -36.4), (2.2, -36.8)), ((-4.2, -26.0), (2.6, -25.6))):
        A('torso', 'goldd', 19.3, p0, p1, 0.3, line=False)
    E('torso', 'gold', 19.5, (1.0, -31.6), 1.6, 1.7)
    E('torso', 'lacq', 19.6, (1.0, -31.6), 0.8, 0.9, line=False)
    for a in range(0, 360, 60):
        r = math.radians(a)
        A('torso', 'gold', 19.55, (1.0 + 1.7 * math.cos(r), -31.6 + 1.8 * math.sin(r)),
          (1.0 + 2.6 * math.cos(r), -31.6 + 2.7 * math.sin(r)), 0.22, line=False)
    # faulds + front tassets
    Pl('pelvis', 'lacq', 18.5, [(-4.2, -25.2), (3.6, -25.2), (4.2, -19.0), (-4.4, -19.0)], bevel=1.4)
    for k, y in enumerate((-24.6, -22.6, -20.6)):
        A('pelvis', 'goldd', 18.8, (-4.2, y), (3.8 + 0.2 * k, y + 0.2), 0.25, line=False)
    Pl('tabard', 'lacq', 27, [(-0.6, -23.6), (4.6, -23.6), (5.0, -15.8), (3.6, -14.6), (-0.4, -15.4)], bevel=1.6)
    A('tabard', 'gold', 27.2, (-0.4, -15.6), (4.8, -15.8), 0.32, line=False)
    A('tabard', 'goldd', 27.2, (2.2, -22.8), (2.3, -16.4), 0.25, line=False)
    # ---- crested sallet: long tail, visor slit, silver bevor, a tall fan crest
    A('head', 'lacqd', 29, (0.2, -38.6), (0.4, -36.0), 2.3)
    Pl('head', 'lacq', 33, [(-6.8, -39.4), (-4.6, -44.6), (-0.6, -47.2), (3.0, -46.6), (4.8, -43.6), (4.8, -40.8),
                            (2.0, -40.6), (-1.4, -41.0), (-4.8, -38.6)], bevel=2.0)
    A('head', 'dark', 33.4, (0.8, -43.0), (4.8, -42.8), 0.5, line=False)
    E('head', 'eye', 33.6, (3.6, -42.9), 0.45, 0.42, line=False)
    Pl('head', 'silver', 33.2, [(0.6, -41.2), (5.0, -41.2), (4.6, -37.8), (2.0, -36.6), (0.0, -38.0)], bevel=1.2)
    A('head', 'goldd', 33.3, (-6.0, -39.6), (-1.4, -41.4), 0.3, line=False)
    Pl('head', 'silver', 32.8, [(-3.4, -45.8), (-4.6, -49.6), (-3.6, -52.8), (-1.0, -54.4), (1.6, -53.6), (2.6, -50.8),
                                (1.8, -46.8)], bevel=1.2)
    for (x0, y0, x1, y1) in ((-2.8, -46.4, -3.2, -52.2), (-1.0, -46.8, -0.8, -53.8), (0.8, -46.8, 1.6, -52.6)):
        A('head', 'gold', 32.9, (x0, y0), (x1, y1), 0.28, line=False)
    # ---- near arm: lacquer plate, gold-edged pauldron, silver couter
    arms(F, 'lacq', 'lacq', 'lacq', bracer='silver', far=False, rup=(2.0, 1.8), rfo=(1.8, 1.6))
    Pl('armF', 'lacq', 40.6, [(-2.2, -36.2), (2.0, -37.0), (4.0, -34.4), (3.4, -31.4), (-1.8, -31.0), (-3.0, -33.2)],
       bevel=1.6)
    A('armF', 'gold', 40.8, (-2.6, -31.6), (3.6, -31.8), 0.32, line=False)
    E('foreF', 'silver', 41.0, (1.7, -26.6), 1.5, 1.3)
    # ---- long straight sword
    A('weapon', 'lacqd', 41.5, W(-2.6, 0), W(2.2, 0), 0.75, raw=True, group='weapon', line=False)
    E('weapon', 'gold', 41.6, W(-3.4, 0), 1.1, 1.1, raw=True, group='weapon')
    Pl('weapon', 'gold', 42.4, [W(2.2, -3.6), W(3.4, -3.4), W(3.0, 0), W(3.4, 3.4), W(2.2, 3.6), W(2.6, 0)], raw=True,
       bevel=0.4, group='weapon')
    Pl('weapon', 'silver', 42.2, [W(3.2, -1.25), W(31.0, -0.95), W(34.6, 0), W(31.0, 0.95), W(3.2, 1.25)], raw=True,
       bevel=1.0, group='weapon')
    A('weapon', 'lacq', 42.3, W(4.0, 0), W(24.0, 0), 0.25, raw=True, group='weapon', line=False, flat_shade=2)
    F.tip = ('weapon', W(34.6, 0), W(4.0, 0))
    return F


def anims_crestknight(F):
    g = stance(6.5, -6.0, 1.4, torso=4, head=-3, hF=(9.5, -28.0), weapon_=-36, hB=(-1.0, -27.0))
    A = {}
    A['idle'] = breathe(g, amp=0.7)
    wb = Q(g, fF=None, fB=None)
    A['walk'] = walk_cycle(wb, step=11, ticks=7, lift=2.4, bob=0.6, arm=lambda i, ph: dict(
        hF=(9.5 + 0.6 * math.cos(math.pi * i / 4), -28.0 + 0.5 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(10.0, -14.0), kneel_w=62, reel_w=-84, drop_w=40)
    A['death'] = std_death(g, w_fall=10, w_lie=4, w_knee=80, w_reel=-96)
    # A01 문장 쌍획 (W 0.65 / A 0.15 x2, 0.32 s apart / R 0.65): the sword laid back on the shoulder by the cape,
    # a 0.2 s stop of the wrist, then two level cuts
    s1 = Q(g, torso=-3, head=-4, hF=(4.5, -37.0), weapon_=-164, hB=(-1.5, -28.0))
    s2 = Q(s1, root=(0, 1.6), hF=(4.4, -36.6))
    s3 = Q(g, fF=(7.0, 0), fB=(-7.0, 0), torso=-9, head=-5, root=(-1.2, 1.8), hF=(2.6, -37.2), weapon_=-172,
           hB=(-2.0, -28.0))
    c1 = Q(g, fF=(9.0, 0), fB=(-6.5, 0.3, 16), torso=6, head=-4, root=(1.4, 2.0), hF=(11.5, -34.0), weapon_=-30)
    c2 = Q(c1, torso=10, root=(2.0, 2.2), hF=(14.0, -32.0), weapon_=2)
    m1 = Q(c2, torso=2, hF=(7.0, -37.0), weapon_=-140)
    m2 = Q(s3, root=(0.6, 2.0), torso=-6)
    d1 = Q(g, fF=(10.0, 0), fB=(-6.0, 0.3, 20), torso=8, head=-4, root=(2.4, 2.2), hF=(13.0, -34.0), weapon_=-26)
    d2 = Q(d1, torso=12, root=(2.8, 2.4), hF=(15.5, -31.5), weapon_=4)
    r1 = Q(d2, torso=14, weapon_=18, hF=(14.0, -29.0))
    fr, ix = seq([(10, s1), (12, s2), (17, s3)], [(4, c1), (5, c2)], [(5, m1), (5, m2)], [(4, d1), (5, d2)],
                 [(20, r1), (19, Q(g, root=(1.0, 1.6)))])
    A['pair'] = A_('pair', fr, [(ix[1], ix[2]), (ix[3], ix[4])], boxclip=2)
    # A02 늦은 서약 (W 1.0 + 0.35 / A 0.15 / R 1.0): the sword held upright before the chest a long extra moment,
    # then a long straight lunge; slow to bring the sword back
    o1 = Q(g, fF=(5.0, 0), fB=(-5.0, 0), torso=0, head=-2, hF=(6.0, -33.0), weapon_=-90, gB=-3.0, hB=None)
    o2 = Q(o1, root=(0, 1.0))
    o3 = Q(o1, root=(0, 0.8), head=-4, hF=(6.0, -33.4))
    o4 = Q(g, fF=(8.0, 0), fB=(-8.0, 0), torso=-8, head=-4, root=(-2.0, 2.0), hF=(-1.0, -32.0), weapon_=0, gB=-3.0,
           hB=None)
    o5 = Q(o4, torso=-10, root=(-2.4, 2.6), hF=(-3.0, -31.0))
    t1 = Q(g, fF=(13.0, 0), fB=(-10.0, 0.3, 24), torso=14, head=-8, root=(2.6, 3.2), hF=(14.0, -32.0), weapon_=-1,
           gB=-3.0, hB=None)
    t2 = Q(t1, torso=18, root=(3.0, 3.6), hF=(17.0, -32.0))
    fr, ix = seq([(14, o1), (22, o2), (15, o3), (16, o4), (14, o5)], [(4, t1), (5, t2)],
                 [(24, Q(t2, weapon_=6, hF=(16.0, -30.0))), (20, Q(g, root=(1.4, 2.0), torso=8, hF=(10.0, -28.0),
                                                                   weapon_=-12)), (16, Q(g))])
    A['oath'] = A_('oath', fr, [(ix[1], ix[2])], boxclip=4)
    # after a parry: the sword back to the chest, measuring the distance again (played while stepping back)
    mb_ = Q(g, fF=None, fB=None, hF=(6.5, -32.0), weapon_=-80, gB=-3.0, hB=None, torso=0)
    wk = walk_cycle(mb_, step=8, ticks=7, lift=1.6, bob=0.4)
    wk['frames'] = list(reversed(wk['frames']))
    wk['vel'] = (-wk['vel'][0], 0)
    A['measure'] = wk
    return A


def _crestknight():
    F = build_crestknight()
    return F, anims_crestknight(F), dict(range={'pair': 2.8, 'oath': 3.4})


# ================================================================== E-PAL-N03 휘장 창수 (drape spearman)
DS_SY = 1.22


def build_drapespear():
    F = Fig8(mats_pal(), sx=0.98, sy=DS_SY)
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W
    F.robes.append(Robe('violet', z=26.0, length=1.9, rt=3.1, rs=2.6, flare=2.0, waist=(-4.4, 4.0), trim='gold',
                        trim_w=0.9))
    F.robes.append(Robe('lacqd', z=26.5, length=1.85, rt=1.4, rs=1.3, flare=0.5, waist=(0.6, 3.6), legs='F',
                        group='panel', bevel=1.0, trim='gold', trim_w=0.8))
    legs(F, 'lacq', 'lacq', 'lacq', greave='lacq', rth=(2.3, 2.0), rsh=(1.9, 1.6))
    arms(F, 'violet', 'lacq', 'lacq', bracer='silver', near=False, rup=(1.9, 1.7), rfo=(1.7, 1.5))
    # ---- lacquer cuirass, a tall silver gorget up to the helm
    Pl('torso', 'lacq', 19, [(-4.4, -37.4), (2.0, -37.8), (4.0, -35.0), (4.2, -29.6), (3.2, -24.0), (-3.6, -24.0),
                             (-4.6, -29.2), (-4.8, -34.4)], bevel=2.2)
    for y in (-33.6, -30.4, -27.2):
        E('torso', 'silver', 19.3, (3.0, y), 0.45, 0.45, line=False)
    A('torso', 'goldd', 19.3, (-4.0, -24.6), (3.2, -24.4), 0.4, line=False)
    Pl('pelvis', 'lacq', 18.5, [(-4.0, -25.0), (3.6, -25.0), (3.8, -19.0), (-4.0, -19.0)], bevel=1.4)
    Pl('torso', 'silver', 31.0, [(-2.4, -36.6), (3.2, -36.8), (3.6, -40.6), (2.8, -41.6), (-2.0, -41.4), (-2.8, -40.0)],
       bevel=1.4)
    for y in (-37.6, -39.2, -40.6):
        A('torso', 'lacq', 31.2, (-2.4, y), (3.4, y - 0.1), 0.18, line=False, flat_shade=1)
    # ---- tall closed helm: narrow T slit, silver finial
    Pl('head', 'lacq', 33, [(-3.4, -40.6), (-4.0, -45.6), (-2.8, -49.4), (0.2, -50.6), (3.0, -49.6), (4.4, -46.4),
                            (4.6, -41.2), (2.6, -40.0), (-1.4, -40.2)], bevel=1.8)
    A('head', 'dark', 33.4, (1.2, -45.0), (4.6, -44.8), 0.45, line=False)
    A('head', 'dark', 33.4, (3.6, -45.0), (3.7, -42.0), 0.35, line=False)
    E('head', 'eye', 33.6, (3.2, -44.9), 0.42, 0.4, line=False)
    A('head', 'goldd', 33.3, (0.2, -50.2), (3.8, -46.8), 0.28, line=False)
    A('head', 'silver', 33.5, (0.0, -50.4), (0.0, -53.2), 0.6, 0.35)
    E('head', 'silver', 33.6, (0.0, -53.4), 0.7, 0.7)
    # ---- near arm
    arms(F, 'violet', 'lacq', 'lacq', bracer='silver', far=False, rup=(1.9, 1.7), rfo=(1.7, 1.5))
    E('armF', 'lacq', 40.6, (0.8, -34.2), 2.8, 2.3)
    A('armF', 'goldd', 40.8, (-1.6, -32.4), (3.0, -32.6), 0.3, line=False)
    # ---- long spear, a black pennon under the head (head along +x)
    A('weapon', 'lacq', 41.4, W(-34.0, 0), W(48.0, 0), 0.62, raw=True, group='weapon', line=False)
    E('weapon', 'silver', 41.5, W(-34.4, 0), 0.85, 0.85, raw=True, group='weapon')
    A('weapon', 'silver', 41.6, W(45.0, 0), W(48.6, 0), 0.85, 0.75, raw=True, group='weapon', line=False)
    A('weapon', 'gold', 41.7, W(47.0, -2.2), W(47.0, 2.2), 0.4, raw=True, group='weapon', line=False)
    Pl('weapon', 'silver', 42.0, [W(48.4, -1.1), W(51.6, -1.8), W(57.4, 0), W(51.6, 1.8), W(48.4, 1.1)], raw=True,
       bevel=0.9, group='weapon')
    pen = [W(30.5, 0.8), W(46.0, 0.8), W(45.2, 10.0), W(43.0, 15.6), W(39.0, 11.0), W(34.6, 15.8), W(31.2, 9.6)]
    Pl('weapon', 'lacq', 41.2, pen, raw=True, bevel=1.2, group='pennon')
    A('weapon', 'violet', 41.25, W(38.6, 2.2), W(38.8, 10.4), 1.0, raw=True, group='pennon', line=False)
    A('weapon', 'gold', 41.3, W(30.5, 1.2), W(46.0, 1.2), 0.4, raw=True, group='pennon', line=False)
    A('weapon', 'goldd', 41.3, W(45.0, 10.2), W(43.0, 15.2), 0.3, raw=True, group='pennon', line=False)
    A('weapon', 'goldd', 41.3, W(31.4, 9.8), W(34.4, 15.4), 0.3, raw=True, group='pennon', line=False)
    E('weapon', 'gold', 41.35, W(38.7, 5.6), 1.2, 1.7, raw=True, group='pennon', line=False)
    E('weapon', 'lacq', 41.4, W(38.7, 5.6), 0.55, 0.95, raw=True, group='pennon', line=False)
    F.tip = ('weapon', W(57.4, 0), W(30.0, 0))
    return F


def anims_drapespear(F):
    g = stance(6.0, -6.5, 1.6, torso=5, head=-3, hF=(6.5, -32.0), weapon_=-46, gB=-12.0)
    A = {}
    A['idle'] = breathe(g, amp=0.7)
    wb = Q(g, fF=None, fB=None)
    A['walk'] = walk_cycle(wb, step=12, ticks=7, lift=2.2, bob=0.6, arm=lambda i, ph: dict(
        hF=(6.5 + 0.5 * math.cos(math.pi * i / 4), -32.0 + 0.4 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(9.0, -36.0), kneel_w=-84, reel_w=-80, drop_w=-62)
    A['death'] = std_death(g, w_fall=4, w_lie=2, w_knee=-40, w_reel=-70)
    # A01 휘장 낮추기 (W 0.8 / A 0.15 / R 0.65): the spear lowered level at the waist, the pennon hanging at his hip,
    # then a long level thrust
    l1 = Q(g, torso=4, head=-4, hF=(3.0, -31.0), weapon_=2, gB=-12.0, fF=(7.0, 0), fB=(-7.5, 0))
    l2 = Q(l1, root=(-2.0, 2.0), torso=0, hF=(-2.0, -30.0), fF=(8.0, 0), fB=(-8.5, 0))
    l3 = Q(l2, root=(-2.4, 2.4), hF=(-3.0, -29.6))
    t1 = Q(g, fF=(13.0, 0), fB=(-10.0, 0.3, 22), root=(2.6, 3.2), torso=14, head=-10, hF=(13.0, -31.5), weapon_=0,
           gB=-12.0)
    t2 = Q(t1, root=(3.0, 3.6), torso=18, hF=(16.0, -31.0))
    fr, ix = seq([(16, l1), (18, l2), (14, l3)], [(4, t1), (5, t2)],
                 [(20, Q(t2, torso=20, weapon_=6, hF=(15.0, -29.0))), (19, Q(g, torso=8, root=(1.4, 2.2)))])
    A['low'] = A_('low', fr, [(ix[1], ix[2])], boxclip=6)
    # A02 수여 창대 (heavy, W 1.1 / A 0.15 / R 1.1): spear raised overhead (the pennon above his head), a crouch,
    # a leap and a diagonal stab down into the marked spot; the spear sticks and is wrenched out
    h1 = Q(g, torso=-2, head=-6, hF=(3.0, -52.0), weapon_=-14, gB=-12.0, fF=(5.0, 0), fB=(-6.0, 0))
    h2 = Q(h1, root=(0, 1.0), hF=(2.6, -52.6))
    cr = Q(h1, root=(0, 6.0), torso=14, head=-8, hF=(4.0, -45.0), fF=(6.0, 0), fB=(-7.0, 0.4, 30))
    air = Q(g, fF=(4.0, 7.0, 30), fB=(-7.0, 10.0, 60), root=(0, -3.0), torso=6, head=4, hF=(6.0, -50.0), weapon_=30,
            gB=-12.0)
    air2 = Q(air, torso=12, hF=(8.0, -48.0), weapon_=42)
    da = Q(g, fF=(10.0, 0), fB=(-8.0, 0.4, 40), root=(2.0, 6.0), torso=26, head=4, hF=(13.0, -36.0), weapon_=50,
           gB=-12.0)
    db = Q(da, root=(2.4, 7.0), torso=30, hF=(15.0, -33.0), weapon_=52)
    stuck = Q(db, root=(2.2, 8.0), torso=32, head=10, hF=(14.0, -32.0), weapon_=52)
    pull = Q(g, fF=(8.0, 0), fB=(-8.0, 0), root=(0.6, 3.0), torso=-6, head=-6, hF=(11.0, -36.0), weapon_=40, gB=-12.0)
    fr, ix = seq([(16, h1), (14, h2), (16, cr), (10, air), (10, air2)], [(4, da), (5, db)],
                 [(28, stuck), (14, Q(stuck, torso=34, root=(2.2, 8.4))), (14, pull), (10, Q(g, torso=6))])
    A['leap'] = A_('leap', fr, [(ix[1], ix[2])], boxclip=4)
    # after two attacks: the spear set upright on the floor, leaning on it, head bowed (no turning)
    le = Q(g, fF=(5.0, 0), fB=(-5.0, 0), torso=10, head=14, hF=(9.0, -34.0), weapon_=-88, gB=-6.0, root=(0, 1.8))
    A['lean'] = dict(loop=True, frames=[(24, le), (24, Q(le, root=(0, 2.4), head=18, torso=12))])
    return A


def _drapespear():
    F = build_drapespear()
    return F, anims_drapespear(F), dict(range={'low': 4.2, 'leap': 4.0})


# ================================================================== E-PAL-N04 성핵 조율자 (core tuner)
CT_SY = 0.98
RES_C = (6.2, -27.8)       # resonator centre (reference px, torso bone)


def build_coretuner():
    F = Fig8(mats_pal(), sx=1.02, sy=CT_SY)
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W
    F.robes.append(Robe('plum', z=26.0, length=1.62, rt=3.3, rs=2.8, flare=1.9, waist=(-4.6, 4.2), trim='gold',
                        trim_w=0.9))
    legs(F, 'lacqd', 'lacqd', 'lacq', rth=(2.3, 2.0), rsh=(1.9, 1.6))
    arms(F, 'plum', 'plum', 'skin', near=False, rup=(1.9, 1.7), rfo=(1.7, 1.5))
    A('foreB', 'goldd', 8.4, (-1.2, -22.4), (-1.0, -21.6), 1.4, line=False, dim=mh.FAR)
    # ---- plum coat over a lacquer waistcoat, violet shoulder cape
    Pl('torso', 'plum', 19, [(-4.6, -37.0), (2.0, -37.4), (4.2, -34.4), (4.6, -29.4), (3.8, -23.6), (-3.8, -23.6),
                             (-5.0, -29.0), (-5.2, -34.0)], bevel=2.4)
    Pl('torso', 'lacq', 19.2, [(0.6, -36.8), (3.4, -36.6), (4.4, -30.0), (3.6, -24.0), (0.8, -24.0)], bevel=1.4)
    Pl('pelvis', 'plum', 18.5, [(-4.2, -25.0), (3.8, -25.0), (4.0, -19.0), (-4.2, -19.0)], bevel=1.4)
    Pl('torso', 'violet', 36, [(-6.4, -38.6), (2.4, -39.0), (4.4, -36.6), (3.6, -33.6), (0.6, -32.8), (-2.6, -32.4),
                               (-5.6, -33.0), (-6.8, -34.6)], bevel=1.8)
    A('torso', 'goldd', 36.2, (-6.2, -33.4), (3.4, -33.8), 0.35, line=False)
    # ---- the resonator: a round lacquer belly with a gold rim; four ring segments around the rose (lit in order)
    cx, cy = RES_C
    E('torso', 'gold', 40.7, (cx, cy), 4.5, 4.8)
    E('torso', 'waxd', 40.8, (cx, cy), 3.7, 4.0, line=False)
    E('torso', 'dark', 40.9, (cx, cy), 1.0, 1.05, line=False)
    for k in range(4):
        a0 = -90 + k * 90 + 10
        a1 = a0 + 70
        for m in range(3):
            t0 = math.radians(a0 + (a1 - a0) * m / 3.0)
            t1 = math.radians(a0 + (a1 - a0) * (m + 1) / 3.0)
            p0 = (cx + 2.45 * math.cos(t0), cy + 2.6 * math.sin(t0))
            p1 = (cx + 2.45 * math.cos(t1), cy + 2.6 * math.sin(t1))
            A('torso', 'goldd', 41.0, p0, p1, 0.5, line=False)
            A('torso', 'glow', 41.1, p0, p1, 0.75, line=False, group='lit%d' % (k + 1))
    E('torso', 'glow', 40.95, (cx, cy), 1.4, 1.5, line=False, group='lit4')
    F.opt |= {'lit1', 'lit2', 'lit3', 'lit4'}
    A('torso', 'gold', 41.2, (cx - 0.2, cy - 4.6), (cx - 2.6, cy - 6.6), 0.3, line=False)
    # ---- old head: long grey beard, big nose, feathered beret
    E('head', 'skin', 30, (1.6, -41.0), 3.4, 3.7)
    A('head', 'skin', 30.2, (4.2, -41.6), (5.6, -39.6), 0.8, 0.7)
    A('head', 'hairg', 30.4, (2.0, -43.0), (4.4, -42.6), 0.4, line=False)
    A('head', 'dark', 30.5, (3.0, -41.8), (4.0, -41.7), 0.35, line=False)
    E('head', 'eye', 30.6, (3.6, -41.8), 0.32, 0.3, line=False)
    Pl('head', 'hairg', 30.8, [(-1.0, -40.4), (2.0, -39.4), (4.8, -39.2), (5.0, -37.2), (4.0, -34.2), (2.6, -32.6),
                               (1.4, -34.6), (-0.4, -37.4)], bevel=1.2)
    A('head', 'hairg', 30.7, (-2.2, -42.0), (-1.6, -38.6), 0.9, line=False)
    E('head', 'violet', 33.0, (0.2, -46.4), 4.2, 2.2)
    E('head', 'violet', 33.2, (0.8, -45.0), 5.8, 1.7, rot=-6)
    A('head', 'gold', 33.4, (-3.8, -44.8), (4.6, -45.6), 0.35, line=False)
    Pl('head', 'wax', 33.6, [(-1.0, -47.6), (-4.6, -49.6), (-8.6, -50.2), (-11.2, -48.6), (-8.0, -48.8), (-4.4, -47.4),
                             (-1.4, -46.4)], bevel=0.8)
    A('head', 'silver', 33.7, (-1.2, -47.0), (-10.4, -49.2), 0.2, line=False)
    # ---- near arm
    arms(F, 'plum', 'plum', 'skin', far=False, rup=(1.9, 1.7), rfo=(1.7, 1.5))
    A('foreF', 'gold', 40.9, (1.8, -22.4), (2.0, -21.6), 1.4, line=False)
    # ---- the tuning-peg rod (head along +x)
    A('weapon', 'silver', 41.4, W(-19.4, 0), W(14.0, 0), 0.55, raw=True, group='weapon', line=False)
    E('weapon', 'gold', 41.5, W(-19.8, 0), 0.8, 0.8, raw=True, group='weapon')
    for x in (-6.0, 4.0):
        A('weapon', 'gold', 41.6, W(x, 0), W(x + 1.0, 0), 0.8, raw=True, group='weapon', line=False)
    Pl('weapon', 'lacq', 41.7, [W(13.6, -1.4), W(19.4, -1.2), W(19.4, 1.2), W(13.6, 1.4)], raw=True, bevel=0.5,
       group='weapon')
    for x in (15.0, 17.6):
        for sg in (-1, 1):
            A('weapon', 'gold', 41.8, W(x, 1.2 * sg), W(x, 2.8 * sg), 0.45, raw=True, group='weapon', line=False)
            E('weapon', 'gold', 41.9, W(x, 3.0 * sg), 0.7, 0.55, raw=True, group='weapon', line=False)
    E('weapon', 'gold', 41.8, W(20.0, 0), 1.0, 0.9, raw=True, group='weapon')
    F.tip = ('weapon', W(20.0, 0), W(6.0, 0))
    return F


def lit(p, n):
    return Q(p, show=tuple('lit%d' % k for k in range(1, n + 1)))


def anims_coretuner(F):
    g = stance(5.0, -5.0, 1.2, torso=9, head=-8, hF=(10.0, -19.6), weapon_=-92, hB=(-0.4, -21.0))
    A = {}
    A['idle'] = breathe(g, amp=0.6)
    wb = Q(g, fF=None, fB=None)
    A['walk'] = walk_cycle(wb, step=9, ticks=8, lift=1.8, bob=0.5, arm=lambda i, ph: dict(
        hF=(10.0 + 0.6 * math.cos(math.pi * i / 4), -19.6 - 0.8 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(9.0, -12.0), kneel_w=-80, reel_w=-110, drop_w=-80)
    A['death'] = std_death(g, w_fall=6, w_lie=2, w_knee=-70, w_reel=-100)
    # A01 넷째 울림 (unblockable, W 1.2 / A 0.15 / R 1.3): the four segments of the chest ring light one by one,
    # the rod is lifted and struck down on the floor (the band itself is the c8band entity)
    r0 = Q(g, hF=(10.4, -24.0), weapon_=-88, torso=4, head=-4)
    r1 = Q(r0, root=(0, 0.6), hF=(10.4, -25.0))
    r2 = Q(r0, hF=(10.6, -27.0), torso=2)
    up = Q(r0, hF=(10.6, -31.0), weapon_=-86, torso=-2, head=-6, root=(0, -0.4))
    hit_ = Q(g, hF=(11.0, -17.4), weapon_=-90, torso=12, head=-6, root=(0.4, 1.4), fF=(6.0, 0))
    fr, ix = seq([(12, lit(r0, 1)), (16, lit(r1, 2)), (16, lit(r2, 3)), (16, lit(up, 4)), (12, lit(up, 4))],
                 [(4, lit(hit_, 4)), (5, lit(hit_, 4))],
                 [(26, Q(hit_, torso=10)), (26, Q(g, torso=8)), (26, Q(g))])
    A['ring'] = A_('ring', fr, [(ix[1], ix[2])], box=False)
    # A02 조율봉 밀기 (W 0.7 / A 0.15 / R 0.65): the rod level in both hands, one short shove
    p1 = Q(g, hF=(5.0, -25.0), weapon_=0, gB=-9.0, hB=None, torso=4, head=-6)
    p2 = Q(p1, hF=(0.0, -25.0), root=(-1.2, 1.4), torso=0)
    p3 = Q(p2, hF=(-1.0, -24.6))
    s1 = Q(g, fF=(10.0, 0), fB=(-7.0, 0.3, 16), hF=(11.0, -25.6), weapon_=0, gB=-9.0, hB=None, torso=12, head=-8,
           root=(1.6, 1.8))
    s2 = Q(s1, hF=(13.0, -25.6), torso=14, root=(2.0, 2.0))
    fr, ix = seq([(14, p1), (16, p2), (12, p3)], [(4, s1), (5, s2)], [(20, Q(s2, torso=12)), (19, Q(g))])
    A['push'] = A_('push', fr, [(ix[1], ix[2])], boxclip=4)
    # tuning his allies: the rod raised, a peg twisted, the ring lit all round, a pulse (support, no hit)
    u1 = Q(g, hF=(5.0, -36.0), weapon_=-84, torso=0, head=-10)
    u2 = Q(u1, hF=(5.4, -38.0), weapon_=-80, hB=(4.0, -40.0))
    u3 = Q(u2, weapon_=-88, hB=(4.6, -40.6))
    A['tune'] = dict(loop=False, frames=[(12, u1), (10, lit(u2, 2)), (10, lit(u3, 4)), (14, lit(u2, 4)),
                                         (14, Q(g, torso=6))], shoot=3)
    return A


def _coretuner():
    F = build_coretuner()
    return F, anims_coretuner(F), dict(range={'push': 2.2})


# ================================================================== E-PAL-N05 거울면 여종 (mirror maid)
MM_SY = 0.95


def build_mirrormaid():
    F = Fig8(mats_pal(), sx=1.0, sy=MM_SY)
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W
    F.robes.append(Robe('plum', z=26.0, length=1.96, rt=3.3, rs=2.8, flare=2.3, waist=(-4.4, 4.0), trim='goldd',
                        trim_w=0.9))
    F.robes.append(Robe('apron', z=26.6, length=1.5, rt=2.2, rs=1.9, flare=0.9, waist=(0.2, 3.9), legs='F',
                        group='apron', bevel=1.2, trim='wax', trim_w=0.7))
    legs(F, 'lacqd', 'lacqd', 'lacq', rth=(2.3, 2.0), rsh=(1.9, 1.6))
    arms(F, 'violetd', 'violetd', 'skin', near=False, rup=(1.8, 1.6), rfo=(1.6, 1.4))
    # ---- the rag in the far hand
    Pl('handB', 'linen', 8.7, [(-1.6, -20.4), (0.8, -20.8), (1.4, -17.6), (0.4, -15.4), (-0.6, -16.8), (-1.8, -15.8)],
       bevel=0.6, dim=0.1)
    # ---- bodice, apron bib, pale collar
    Pl('torso', 'violetd', 19, [(-4.4, -37.2), (2.0, -37.6), (4.0, -34.6), (4.2, -29.6), (3.4, -23.6), (-3.6, -23.6),
                                (-4.6, -29.0), (-4.8, -34.0)], bevel=2.4)
    Pl('torso', 'apron', 19.4, [(0.8, -33.6), (3.6, -33.8), (3.6, -24.4), (1.0, -24.4)], bevel=0.8)
    A('torso', 'apron', 19.5, (1.0, -33.6), (-1.6, -37.0), 0.4, line=False)
    Pl('pelvis', 'violetd', 18.5, [(-4.0, -25.0), (3.6, -25.0), (3.8, -19.0), (-4.0, -19.0)], bevel=1.4)
    E('torso', 'linen', 28.4, (0.8, -37.4), 3.0, 1.1)
    # ---- head: downcast pale face, dark head scarf knotted at the back
    A('head', 'skin', 29, (0.4, -38.6), (0.6, -36.6), 1.7)
    E('head', 'skin', 30, (1.8, -41.4), 3.3, 3.6)
    A('head', 'dark', 30.4, (3.0, -41.4), (4.6, -41.0), 0.32, line=False)
    A('head', 'skin', 30.3, (4.4, -41.2), (5.2, -39.6), 0.6, 0.5)
    Pl('head', 'violet', 33, [(-4.4, -38.6), (-4.8, -43.4), (-3.0, -46.4), (0.6, -47.2), (3.6, -46.0), (5.0, -43.6),
                              (4.4, -42.6), (2.0, -43.8), (-0.4, -43.0), (-1.6, -40.0), (-2.6, -37.6)], bevel=1.6)
    A('head', 'violetd', 33.2, (4.6, -43.4), (-3.8, -46.0), 0.3, line=False)
    E('head', 'violet', 33.4, (-4.8, -40.4), 1.5, 1.3)
    A('head', 'violet', 32.8, (-5.2, -40.0), (-7.0, -35.6), 0.8, 0.5)
    A('head', 'violet', 32.8, (-4.6, -39.6), (-5.6, -34.6), 0.7, 0.45)
    # ---- near arm
    arms(F, 'violetd', 'violetd', 'skin', far=False, rup=(1.8, 1.6), rfo=(1.6, 1.4))
    A('foreF', 'linen', 40.9, (1.8, -22.4), (2.0, -21.8), 1.0, line=False)
    # ---- the hand mirror: gold oval frame on a handle (glass along +x); things seen in the glass
    mc = W(10.6, 0)
    A('weapon', 'gold', 41.4, W(-1.6, 0), W(4.6, 0), 0.75, raw=True, group='weapon')
    E('weapon', 'gold', 41.5, W(-2.0, 0), 0.9, 0.9, raw=True, group='weapon')
    E('weapon', 'gold', 41.6, mc, 6.6, 5.0, raw=True, group='weapon')
    E('weapon', 'mirror', 41.8, mc, 5.5, 3.9, raw=True, group='weapon', line=False)
    A('weapon', 'linen', 41.9, W(7.4, -2.2), W(13.0, -1.6), 0.35, raw=True, group='weapon', line=False)
    E('weapon', 'gold', 41.7, W(17.6, 0), 0.9, 0.8, raw=True, group='weapon')
    # the glyph (the same mark as on the floor), the pale hand reaching inside, the flash
    E('weapon', 'glow', 42.0, mc, 2.3, 2.3, raw=True, group='mglyph', line=False)
    E('weapon', 'mirror', 42.05, mc, 1.6, 1.6, raw=True, group='mglyph', line=False)
    Pl('weapon', 'glow', 42.1, [W(10.6, -1.0), W(11.6, 0), W(10.6, 1.0), W(9.6, 0)], raw=True, group='mglyph',
       line=False, bevel=0.3)
    E('weapon', 'ghost', 42.2, W(11.4, 0.4), 1.8, 1.6, raw=True, group='mhand', line=False)
    for k, dy in enumerate((-1.6, -0.5, 0.6, 1.7)):
        A('weapon', 'ghost', 42.2, W(12.6, dy * 0.8), W(14.6 - 0.4 * abs(k - 1.5), dy), 0.4, raw=True,
          group='mhand', line=False)
    A('weapon', 'ghost', 42.2, W(10.6, -1.6), W(9.0, -3.0), 0.4, raw=True, group='mhand', line=False)
    E('weapon', 'glow', 42.4, mc, 5.3, 3.7, raw=True, group='mflash', line=False)
    F.opt |= {'mglyph', 'mhand', 'mflash'}
    F.tip = ('weapon', W(17.6, 0), W(4.0, 0))
    F.mirror_c = mc
    return F


def anims_mirrormaid(F):
    g = stance(4.0, -4.0, 0.8, torso=14, head=6, hF=(6.0, -19.0), weapon_=84, hB=(1.4, -21.0))
    A = {}
    A['idle'] = breathe(g, amp=0.6)
    wb = Q(g, fF=None, fB=None)
    A['walk'] = walk_cycle(wb, step=8, ticks=8, lift=1.2, bob=0.6, arm=lambda i, ph: dict(
        hF=(6.0 + 0.5 * math.cos(math.pi * i / 4), -19.0 + 0.4 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(9.0, -10.0), kneel_w=40, reel_w=-60, drop_w=30)
    A['death'] = std_death(g, w_fall=20, w_lie=10, w_knee=70, w_reel=-60)
    # A01 반사 손끝 (unblockable, W 1.1 / A 0.15 / R 1.1): she reads where the knight stands and lifts the mirror;
    # the floor mark shows in the glass, a pale hand reaches inside it, then the reflected arm strikes the spot
    m1 = Q(g, torso=6, head=-4, hF=(8.0, -27.0), weapon_=-70, hB=(1.0, -22.0))
    m2 = Q(m1, show=('mglyph',), root=(0, 0.4))
    m3 = Q(m1, show=('mglyph', 'mhand'), hF=(8.4, -27.6))
    m4 = Q(m1, show=('mglyph', 'mhand'), hF=(8.8, -28.4), torso=4)
    f1 = Q(m4, show=('mflash',), hF=(9.4, -28.6))
    rr = Q(g, torso=10, head=2, hF=(7.0, -23.0), weapon_=-20)
    fr, ix = seq([(14, m1), (18, m2), (18, m3), (16, m4)], [(4, f1), (5, f1)],
                 [(24, Q(m1, hF=(8.6, -27.4))), (22, rr), (20, Q(g))])
    A['reach'] = A_('reach', fr, [(ix[1], ix[2])], box=False)
    # A02 손거울 쳐내기 (W 0.8 / A 0.15 / R 0.65): the mirror tucked behind her back, then a close half-circle swat
    s1 = Q(g, torso=12, head=4, hF=(-4.0, -22.0), weapon_=160, hB=(2.0, -22.0))
    s2 = Q(s1, root=(-1.0, 1.2), torso=14, hF=(-5.0, -21.0))
    a1 = Q(g, fF=(7.0, 0), fB=(-5.0, 0), torso=0, head=-2, hF=(8.0, -30.0), weapon_=-58, root=(1.0, 0.6))
    a2 = Q(a1, torso=10, hF=(11.0, -21.0), weapon_=28, root=(1.6, 1.4))
    fr, ix = seq([(16, s1), (18, s2), (14, Q(s2, hF=(-5.4, -21.4)))], [(4, a1), (5, a2)],
                 [(20, Q(a2, weapon_=60, hF=(9.0, -17.0))), (19, Q(g))])
    A['swat'] = A_('swat', fr, [(ix[1], ix[2])])
    # after the reflected strike: bent over, wiping the glass with the rag, the back of her neck open
    w0 = Q(g, torso=24, head=30, hF=(6.0, -21.0), weapon_=-6, hB=(9.0, -23.0), root=(-0.4, 1.4))
    A['wipe'] = dict(loop=True, frames=[(10, w0), (10, Q(w0, hB=(12.6, -22.0))), (10, Q(w0, hB=(11.0, -21.0))),
                                        (10, Q(w0, hB=(13.0, -23.4)))])
    # the echo: the mirror held up toward the knight while his own last move plays out of it (c8ghost)
    e1 = Q(g, torso=4, head=-4, hF=(9.0, -27.0), weapon_=-76, hB=(1.4, -22.0))
    A['echo'] = dict(loop=True, frames=[(8, Q(e1, show=('mflash',))), (8, e1), (8, Q(e1, show=('mglyph',)))])
    return A


def mirror_origin(F, A):
    """posed centre of the glass on the reach's strike frame (feet = (0, 0), facing right)"""
    a = A['reach']
    pose = dict(a['frames'][a['hit'][0]][1])
    mh.resolve(F, pose)
    x, y = apply(F.skel.solve(pose)['weapon'][0], F.mirror_c)
    return [int(round(x)), int(round(y))]


def _mirrormaid():
    F = build_mirrormaid()
    A = anims_mirrormaid(F)
    A['reach']['mark'] = mirror_origin(F, A)
    return F, A, dict(range={'swat': 2.2})


# ================================================================== E-PAL-N06 수여 바늘새 (needle bird)
def build_needlebird():
    s = QuadSkel()
    s.bone('body', None, (-3.0, -11.0), (3.0, -11.0))
    s.bone('neck0', 'body', (2.4, -12.4), (3.6, -16.2))
    s.bone('neck1', 'neck0', (3.6, -16.2), (4.6, -19.6))
    s.bone('head', 'neck1', (4.6, -19.6), (7.0, -20.0))
    s.bone('beak', 'head', (6.6, -20.0), (16.4, -19.7))
    s.bone('wN', 'body', (0.6, -13.0), (-4.4, -27.2))
    s.bone('wF', 'body', (1.6, -13.4), (-3.4, -27.6))
    s.bone('tail', 'body', (-4.0, -11.4), (-8.4, -10.6))
    s.bone('legN', 'body', (0.6, -8.4), (1.6, 0.0))
    s.bone('legF', 'body', (-0.6, -8.4), (-1.8, 0.0))
    ch = Beast(s, mats_pal(), mb.OUTLINE)
    A = ch.add

    def wing(bone, z, dim, ox, oy):
        P = lambda pts: [(x + ox, y + oy) for x, y in pts]
        Qp = lambda x, y: (x + ox, y + oy)
        g = 'wings'
        A(bone, 'poly', 'lacq', z, pts=P([(0.6, -12.6), (1.8, -16.2), (1.0, -21.2), (-1.2, -25.4), (-4.4, -27.2),
                                         (-6.0, -25.2), (-7.4, -21.8), (-6.8, -18.4), (-5.6, -15.0), (-2.8, -12.2)]),
          bevel=1.0, group=g, dim=dim)
        A(bone, 'capsule', 'lacq', z + 0.2, p0=Qp(0.8, -13.0), p1=Qp(1.4, -20.6), r0=1.0, r1=0.7, group=g, dim=dim)
        for (a, b) in (((-4.4, -27.2), (-6.4, -22.4)), ((-6.2, -24.8), (-7.6, -19.6)), ((-7.0, -21.4), (-7.0, -16.8))):
            A(bone, 'capsule', 'silver', z + 0.25, p0=Qp(*a), p1=Qp(*b), r0=0.45, r1=0.35, group=g, line=False,
              dim=dim * 0.6)
        A(bone, 'capsule', 'violet', z + 0.22, p0=Qp(0.2, -17.0), p1=Qp(-3.8, -16.0), r0=0.45, group=g, line=False,
          dim=dim)

    wing('wF', 2, 0.3, 0.8, -0.4)
    for leg, z, dim in (('legF', 3.0, 0.25), ('legN', 14.0, 0.0)):
        x0, x1 = (0.6, 1.6) if leg == 'legN' else (-0.6, -1.8)
        A(leg, 'capsule', 'gold', z, p0=(x0, -8.4), p1=(x1, -0.6), r0=0.42, r1=0.3, group='legs', dim=dim)
        A(leg, 'capsule', 'silver', z + 0.1, p0=(x0 + (x1 - x0) * 0.45, -4.9), p1=(x0 + (x1 - x0) * 0.5, -4.4),
          r0=0.45, group='legs', line=False, dim=dim)
        A(leg, 'capsule', 'gold', z + 0.05, p0=(x1, -0.4), p1=(x1 + 2.4, -0.3), r0=0.3, group='legs', dim=dim)
        A(leg, 'capsule', 'gold', z + 0.05, p0=(x1, -0.4), p1=(x1 - 1.2, -0.3), r0=0.26, group='legs', dim=dim)
    A('tail', 'poly', 'lacq', 9.5, pts=[(-3.6, -12.6), (-8.6, -12.0), (-9.4, -10.4), (-8.2, -9.4), (-3.4, -10.0)],
      bevel=0.6, group='body')
    A('tail', 'capsule', 'silver', 9.6, p0=(-5.0, -11.4), p1=(-9.0, -10.8), r0=0.3, group='body', line=False)
    A('body', 'ellipse', 'lacq', 10, c=(-0.2, -11.2), rx=4.8, ry=3.1, rot=-8, group='body')
    A('body', 'ellipse', 'violet', 10.2, c=(1.2, -9.8), rx=3.0, ry=1.6, rot=-6, group='body', line=False)
    A('body', 'ellipse', 'glow', 10.4, c=(2.8, -10.6), rx=1.6, ry=1.4, group='shard', line=False)
    A('body', 'poly', 'shard', 10.5, pts=[(2.8, -12.0), (3.7, -10.6), (2.8, -9.2), (1.9, -10.6)], bevel=0.4,
      group='shard', line=False)
    A('neck0', 'capsule', 'lacq', 11, p0=(2.4, -12.4), p1=(3.6, -16.2), r0=1.35, r1=1.0, group='neck')
    A('neck0', 'capsule', 'linen', 11.1, p0=(3.4, -12.8), p1=(4.2, -15.6), r0=0.45, group='neck', line=False)
    A('neck1', 'capsule', 'lacq', 11.2, p0=(3.6, -16.2), p1=(4.6, -19.6), r0=1.0, r1=0.85, group='neck')
    A('neck1', 'capsule', 'linen', 11.3, p0=(4.3, -16.4), p1=(5.0, -18.8), r0=0.35, group='neck', line=False)
    # birdcage collar + tassel
    for (x0, y0, x1, y1) in ((1.0, -12.4, 1.8, -15.6), (2.6, -12.0, 3.2, -15.8), (4.2, -12.4, 4.6, -15.4)):
        A('neck0', 'capsule', 'gold', 11.6, p0=(x0, y0), p1=(x1, y1), r0=0.3, group='collar', line=False)
    A('neck0', 'ellipse', 'gold', 11.5, c=(2.8, -12.4), rx=2.1, ry=0.8, group='collar')
    A('neck0', 'ellipse', 'gold', 11.5, c=(3.2, -15.6), rx=1.6, ry=0.6, group='collar')
    A('neck0', 'capsule', 'violet', 11.7, p0=(2.8, -11.8), p1=(3.0, -8.8), r0=0.5, r1=0.7, group='collar')
    A('neck0', 'ellipse', 'gold', 11.8, c=(2.8, -11.8), rx=0.6, ry=0.6, group='collar', line=False)
    # head, plume, needle beak (the tip blinks before the dive)
    A('head', 'ellipse', 'lacq', 12, c=(5.6, -19.9), rx=2.0, ry=1.5, group='head')
    A('head', 'capsule', 'silver', 11.9, p0=(4.4, -20.8), p1=(0.6, -22.6), r0=0.4, r1=0.2, group='head', line=False)
    A('head', 'ellipse', 'eye', 12.3, c=(6.0, -20.4), rx=0.42, ry=0.42, group='head', line=False)
    A('beak', 'poly', 'silver', 12.1, pts=[(6.6, -20.7), (11.0, -20.1), (16.4, -19.7), (11.0, -19.3), (6.6, -19.1)],
      bevel=0.4, group='beak')
    A('beak', 'ellipse', 'glow', 12.4, c=(15.6, -19.7), rx=1.4, ry=1.2, group='blink', line=False)
    A('beak', 'ellipse', 'flame', 12.5, c=(15.8, -19.7), rx=0.6, ry=0.6, group='blink', line=False)
    # folded wings (perched / diving): a long dark fold over the back
    A('body', 'poly', 'lacq', 13.0, pts=[(2.6, -13.6), (0.0, -14.4), (-4.4, -13.6), (-9.6, -11.2), (-6.4, -10.4),
                                         (-1.0, -10.6), (2.4, -11.4)], bevel=0.8, group='fold')
    A('body', 'capsule', 'silver', 13.1, p0=(-4.6, -12.6), p1=(-9.2, -11.2), r0=0.4, group='fold', line=False)
    A('body', 'capsule', 'violet', 13.1, p0=(1.6, -12.8), p1=(-2.8, -12.4), r0=0.4, group='fold', line=False)
    wing('wN', 20, 0.0, 0.0, 0.0)
    ch.skel_ = s
    return ch


def wingp(up, back=0.0, lag=0.25, k=1.0):
    f = max(-1.0, min(1.1, up))
    fy = f if abs(f) > 0.16 else (0.16 if f >= 0 else -0.16)
    gq = max(-1.0, min(1.1, up - lag))
    gy = gq if abs(gq) > 0.16 else (0.16 if gq >= 0 else -0.16)
    return {'scale': {'wN': (k, fy * k), 'wF': (k * 0.92, gy * 0.92 * k)}, 'wN': -back, 'wF': -back * 0.9}


def anims_needlebird(ch):
    s = ch.skel

    def aim(**kw):
        out = {}
        for b, d in kw.items():
            out[b + '!'] = d - s.bones[b].angle
        return out
    A = {}
    beat = [(1.0, 1.4), (0.3, 0.4), (-0.6, -0.7), (0.2, 0.2)]
    trail = {'legN': 64, 'legF': 60}
    sneck = {'neck0': -14, 'neck1': 22, 'head': -8}

    def hov(i, pitch=0.0, dy=0.0, back=0.0, extra=None, show=()):
        up, bob = beat[i % 4]
        p = merge(wingp(up, back=back), {'root': (0, -bob + dy), 'body': pitch}, trail, sneck,
                  {'hide': ('fold', 'blink')})
        if extra:
            p = merge(p, extra)
        return p
    A['idle'] = dict(loop=True, frames=[(4, hov(i)) for i in range(4)])
    A['fly'] = dict(loop=True, frames=[(4, hov(i, pitch=-8, back=8)) for i in range(4)])
    A['rest'] = dict(loop=True, frames=[(6, hov(i, extra={'scale': {'wN': (0.9, beat[i][0] * 0.8 or 0.2)}}))
                                        for i in range(4)])
    A['hurt'] = dict(loop=False, frames=[(4, merge(wingp(0.2, back=30), trail, {'root': (-1.5, -1.0), 'body': 18,
                                                                               'head': 10, 'hide': ('fold', 'blink')})),
                                         (10, merge(wingp(0.7, back=10), trail, sneck, {'root': (-0.5, 0), 'body': 6,
                                                                                       'hide': ('fold', 'blink')}))])
    # perched on a low ledge or the floor: standing on its long legs, wings folded, no flapping
    pr = merge({'root': (0, 0), 'neck0': -6, 'neck1': 10, 'head': -4, 'hide': ('wings', 'blink'),
                'settle': ['legs']})
    A['perch'] = dict(loop=True, frames=[(26, pr), (18, merge(pr, {'neck0': -10, 'neck1': 16, 'head': -8})),
                                         (22, merge(pr, {'head': 4}))])
    # A01 세음 낙하 (W 1.0 / A 0.15 / R 0.65): three small notes (the beak tip blinks with each), the wings fold
    # back and it drops along a fixed 40-degree line
    def note(i, k):
        return hov(i, dy=-0.6, extra=merge({'neck0': -26, 'neck1': 34, 'head': -10},
                                           {'hide': ('fold',) if k else ('fold', 'blink')}))
    dv = merge(wingp(0.4, back=70, lag=0.0, k=0.95), trail, {'body': 40, 'root': (1.0, 0.0), 'hide': ('fold', 'blink')},
               aim(neck0=40, neck1=40, head=40, beak=40))
    dv2 = merge(dv, wingp(0.3, back=76, lag=0.0, k=0.9))
    A['dive'] = dict(loop=False, hit=(8, 10), box=[-6, -16, 20, 14], frames=[
        (8, note(0, 0)), (6, note(1, 1)), (12, note(2, 0)), (6, note(3, 1)), (12, note(0, 0)), (6, note(1, 1)),
        (6, hov(2, dy=-1.0, back=20)), (4, merge(wingp(0.8, back=50, lag=0.0), trail, {'body': 28, 'root': (0.6, -0.6),
                                                                                      'hide': ('fold', 'blink')},
                                               aim(neck0=34, neck1=36, head=38, beak=40))),
        (4, dv), (5, dv2),
        (14, merge(wingp(0.2, back=30), trail, {'root': (0.5, 0.4), 'body': 10, 'hide': ('fold', 'blink')})),
        (14, merge(wingp(-0.6, back=6), trail, sneck, {'root': (0, 0.6), 'body': -2, 'hide': ('fold', 'blink')})),
        (11, hov(0, dy=-0.6)),
    ])
    # A02 횃대 바늘 (W 0.65 / A 0.15 / R 0.65): on the perch the collar rings once, the head drawn back, then a
    # straight stab of the needle
    pb = merge(pr, {'neck0': -40, 'neck1': 30, 'head': 10, 'root': (-0.6, 0)})
    st1 = merge(pr, aim(neck0=-14, neck1=-6, head=-2, beak=0), {'body': 8, 'root': (1.4, 0)})
    st2 = merge(st1, aim(neck0=-6, neck1=-2, head=0, beak=2), {'root': (2.0, 0)})
    A['needle'] = dict(loop=False, hit=(3, 5), frames=[
        (14, merge(pr, {'neck0': -20, 'neck1': 20})), (14, pb), (11, merge(pb, {'neck0': -44, 'neck1': 34})),
        (4, st1), (5, st2), (20, merge(st2, {'root': (1.6, 0)})), (19, pr)], hitparts=['beak', 'head'], box_pad=(0, 1, 1, 1))
    # broken posture: dropped onto the floor, wings splayed
    dn = merge({'root': (0, 0), 'body': 10, 'legN': 50, 'legF': 46,
                'hide': ('fold', 'blink'), 'settle': ['body', 'wings', 'neck', 'head', 'beak']},
               wingp(-0.35, back=-40, lag=0.1), aim(neck0=12, neck1=4, head=0, beak=6))
    A['stagger'] = dict(loop=True, frames=[(18, dn), (6, merge(dn, wingp(0.4, back=-30, lag=0.1), {'settle': ['body', 'wings', 'neck', 'head', 'beak']})),
                                           (14, merge(dn, {'head': 4, 'settle': ['body', 'wings', 'neck', 'head', 'beak']})),
                                           (8, merge(dn, wingp(0.7, back=-24, lag=0.1), {'settle': ['body', 'wings', 'neck', 'head', 'beak']}))])
    A['death'] = dict(loop=False, frames=[
        (6, merge(wingp(0.2, back=40), trail, {'body': 30, 'head': 20, 'hide': ('fold', 'blink')})),
        (8, merge(wingp(-0.5, back=60), trail, {'root': (0, 2), 'body': 70, 'hide': ('fold', 'blink')})),
        (10, merge(dn, {'body': 12, 'settle': ['body', 'wings', 'neck', 'head', 'beak']})),
        (60, merge(dn, wingp(-0.25, back=-60, lag=0.1), {'body': 16, 'hide': ('fold', 'blink', 'shard'),
                                                         'settle': ['body', 'wings', 'neck', 'head', 'beak']},
                   aim(neck0=22, neck1=14, head=8, beak=10))),
    ])
    return A


def _needlebird():
    ch = build_needlebird()
    return ch, anims_needlebird(ch), dict(range={'dive': 4.6, 'needle': 2.0})


# ================================================================== fx_c8
FX_BOX = (-44, -76, 210, 90)
RT_DISTS = list(range(30, 151, 10))          # the reflected arm: one frame set per horizontal distance (px)


class FxSheet8:
    def __init__(self):
        sk = Skeleton()
        sk.add('root', None, (0, 0), 0)
        self.ch = Character(sk, mats_pal())
        self.skel = sk
        self.tip = None
        self.muzzle = None

    def render(self, pose, box, hide=(), extra=()):
        if 'img' in pose:
            return pose['img']
        return self.ch.render({}, box, extra=tuple(extra))


def fx_ember(k):
    j = (0.0, 0.4, -0.3)[k % 3]
    return [fxshape('ellipse', 'glow', 30, c=(0, -4.0), rx=2.8 + 0.2 * k, ry=2.6, line=False),
            fxshape('poly', 'flame', 30.5, pts=[(-1.4, -3.4), (0.0, -6.8 - j), (1.4, -3.4), (0.6, -2.4), (-0.6, -2.4)],
                    bevel=0.4, line=False),
            fxshape('ellipse', 'flame', 30.6, c=(0, -3.6), rx=1.0, ry=0.9, line=False, flat_shade=2),
            fxshape('capsule', 'glow', 29.8, p0=(-2.0, -4.6), p1=(-5.0 - k, -5.6 + j), r0=0.6, r1=0.3, line=False),
            fxshape('ellipse', 'glow', 29.8, c=(-6.4 - k, -6.4), rx=0.5, ry=0.5, line=False)]


def fx_emberburst(k):
    r = [5.0, 9.0, 12.0, 13.0][k]
    out = [fxshape('ellipse', 'glow', 29, c=(0, -0.6), rx=r, ry=max(1.0, r * 0.22), line=False)]
    for i in range(11):
        a = math.pi * (0.05 + 0.9 * i / 10.0)
        x = -math.cos(a) * r * (0.7 + 0.3 * ((i * 3) % 4) / 3)
        y = -abs(math.sin(a)) * r * (0.8 if i % 2 else 1.0) - 1.0
        rr = (1.8 - 0.35 * k) * (0.8 + 0.2 * (i % 3))
        if rr <= 0.3:
            continue
        out.append(fxshape('ellipse', 'flame' if (i + k) % 3 == 0 else 'wax', 30 + 0.05 * i, c=(x, y), rx=rr,
                           ry=rr * 1.2, line=k < 2))
    return out


def fx_band(k, half=25):
    hs = [10.0, 22.0, 15.0, 7.0][k]
    out = [fxshape('capsule', 'glow', 29, p0=(-half, -0.6), p1=(half, -0.6), r0=0.8 if k < 3 else 0.5, line=False)]
    for i, x in enumerate(range(-half + 1, half, 4)):
        h = hs * (0.55 + 0.45 * ((i * 5 + k) % 4) / 3.0)
        dx = (1.2 if (i + k) % 2 else -1.2)
        out.append(fxshape('capsule', 'mirror' if i % 2 else 'glow', 30 + 0.01 * i, p0=(x, -1.0), p1=(x + dx, -h),
                           r0=0.55 if k < 3 else 0.4, r1=0.25, line=k < 2))
    return out


def fx_band_tele(k, half=25):
    out = []
    for i, x in enumerate(range(-half, half, 5)):
        y = -1.2 - (0.8 if (i + k) % 2 else 0.0)
        out.append(fxshape('capsule', 'mirror', 30, p0=(x + k * 2, y), p1=(x + k * 2 + 2.6, y), r0=0.35, line=False))
    return out


def dash_ring(cx, cy, rx, ry, n, off, mat, w=0.45, z=40.0, frac=0.55):
    out = []
    for i in range(n):
        t0 = 2 * math.pi * (i + off) / n
        t1 = 2 * math.pi * (i + off + frac) / n
        out.append(fxshape('capsule', mat, z, p0=(cx + rx * math.cos(t0), cy + ry * math.sin(t0)),
                           p1=(cx + rx * math.cos(t1), cy + ry * math.sin(t1)), r0=w, r1=w, line=False))
    return out


def fx_ward(k):
    out = dash_ring(0, -30, 15.0, 31.0, 18, k / 3.0, 'mirror', w=0.5)
    for i in range(4):
        a = 2 * math.pi * (i / 4.0 + k / 12.0)
        x, y = 15.0 * math.cos(a), -30 + 31.0 * math.sin(a)
        out.append(fxshape('poly', 'glow', 40.5, pts=[(x, y - 1.4), (x + 1.0, y), (x, y + 1.4), (x - 1.0, y)],
                           bevel=0.3, line=False))
    return out


def fx_wardbreak(k):
    out = []
    for i in range(14):
        a = 2 * math.pi * i / 14.0
        r = 1.0 + 0.25 * k
        x, y = 15.0 * r * math.cos(a), -30 + 31.0 * (1.0 + 0.12 * k) * math.sin(a) + 2.0 * k * k * 0.3
        s = 1.6 - 0.35 * k
        if (i + k) % 4 == 3 or s <= 0.3:
            continue
        out.append(fxshape('poly', 'mirror' if i % 2 else 'glow', 40, pts=[(x - s, y), (x, y - s * 1.6), (x + s * 0.8, y + s * 0.4)],
                           bevel=0.3, line=k < 2))
    return out


def fx_pulse(k):
    r = [6.0, 12.0, 19.0, 26.0][k]
    return dash_ring(0, -30, r, r * 1.1, 14 - 2 * k, 0.2 * k, 'glow' if k < 2 else 'mirror', w=0.6 - 0.08 * k, frac=0.6)


def seg_pts(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def glyph(x, y, k=0, mat='glow'):
    out = dash_ring(x, y - 0.8, 7.0, 1.8, 10, k / 2.0, mat, w=0.4, z=30)
    out.append(fxshape('poly', mat, 30.5, pts=[(x, y - 4.0), (x + 1.6, y - 1.6), (x, y + 0.2), (x - 1.6, y - 1.6)],
                       bevel=0.3, line=False))
    out.append(fxshape('poly', 'mirror', 30.6, pts=[(x, y - 2.9), (x + 0.8, y - 1.6), (x, y - 0.5), (x - 0.8, y - 1.6)],
                       bevel=0.2, line=False))
    return out


def fx_rtele(d, mc, k):
    a, b = (float(mc[0]), float(mc[1])), (float(d), -1.0)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(3, int(L / 5))
    out = []
    for i in range(n):
        t0 = (i + 0.5 * k) / n
        t1 = t0 + 0.35 / n
        if t1 > 1.0:
            continue
        out.append(fxshape('capsule', 'glow', 31, p0=seg_pts(a, b, t0), p1=seg_pts(a, b, t1), r0=0.4, line=False))
    return out + glyph(d, 0, k)


def fx_rarm(d, mc, k):
    a, b = (float(mc[0]), float(mc[1])), (float(d), -2.0)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = -uy, ux
    f = [0.55, 1.0, 1.0, 1.0][k]
    e = seg_pts(a, b, f)
    w0, w1 = [(2.6, 1.9), (2.8, 2.0), (2.5, 1.8), (1.3, 0.9)][k]
    out = [fxshape('capsule', 'ghost', 32, p0=a, p1=e, r0=w0, r1=w1, line=True)]
    out.append(fxshape('capsule', 'glow', 32.2, p0=seg_pts(a, e, 0.1), p1=seg_pts(a, e, 0.95), r0=0.45, line=False))
    if k < 3:
        hx, hy = e[0] + ux * 1.2, e[1] + uy * 1.2
        out.append(fxshape('ellipse', 'ghost', 32.4, c=(hx, hy), rx=3.0, ry=2.6, line=True))
        for j, s in enumerate((-1.5, -0.5, 0.5, 1.5)):
            p0 = (hx + ux * 1.8 + nx * s * 1.1, hy + uy * 1.8 + ny * s * 1.1)
            ln = 4.0 - 0.6 * abs(s)
            p1 = (p0[0] + ux * ln + nx * s * 0.6, p0[1] + uy * ln + ny * s * 0.6)
            out.append(fxshape('capsule', 'ghost', 32.5, p0=p0, p1=p1, r0=0.65, r1=0.5, line=True))
    if k >= 2:
        r = 10.0 if k == 2 else 13.0
        out += dash_ring(d, -2.0, r, r * 0.55, 12, 0.3 * k, 'glow', w=0.5, z=33, frac=0.6)
    return out


def fx_landline(k, half=20):
    out = [fxshape('capsule', 'gold', 30, p0=(-half, -0.4), p1=(half, -0.4), r0=0.8, line=False),
           fxshape('capsule', 'flame', 30.2, p0=(-half + 2, -0.8), p1=(half - 2, -0.8), r0=0.45, line=False)]
    for i, x in enumerate(range(-half + 3, half, 6)):
        h = 2.0 + 1.6 * ((i + k) % 3)
        out.append(fxshape('capsule', 'glow', 30.4, p0=(x + 2 * k, -1.2), p1=(x + 2 * k, -1.2 - h), r0=0.35, r1=0.2,
                           line=False))
    return out


def fx_note(k):
    y = -2.5 * k
    s = 1.0 - 0.2 * k
    return [fxshape('ellipse', 'glow', 30, c=(0, y), rx=1.4 * s, ry=1.0 * s, rot=-20, line=True),
            fxshape('capsule', 'glow', 30.1, p0=(1.1 * s, y - 0.2), p1=(1.2 * s, y - 4.6 * s), r0=0.35, line=False),
            fxshape('capsule', 'glow', 30.2, p0=(1.2 * s, y - 4.6 * s), p1=(2.8 * s, y - 3.0 * s), r0=0.35, line=False)]


def fx_anims(mc):
    A = {}
    A['ember'] = dict(loop=True, frames=[(4, {'fx': fx_ember(k)}) for k in range(3)])
    A['emberburst'] = dict(loop=False, frames=[(3, {'fx': fx_emberburst(0)}), (4, {'fx': fx_emberburst(1)}),
                                               (5, {'fx': fx_emberburst(2)}), (7, {'fx': fx_emberburst(3)})])
    A['band'] = dict(loop=False, frames=[(2, {'fx': fx_band(0)}), (3, {'fx': fx_band(1)}), (4, {'fx': fx_band(2)}),
                                         (5, {'fx': fx_band(3)})])
    A['band_tele'] = dict(loop=True, frames=[(5, {'fx': fx_band_tele(0)}), (5, {'fx': fx_band_tele(1)})])
    A['ward'] = dict(loop=True, frames=[(6, {'fx': fx_ward(k)}) for k in range(3)])
    A['ward_break'] = dict(loop=False, frames=[(3, {'fx': fx_wardbreak(k)}) for k in range(4)])
    A['pulse'] = dict(loop=False, frames=[(3, {'fx': fx_pulse(0)}), (4, {'fx': fx_pulse(1)}), (4, {'fx': fx_pulse(2)}),
                                          (5, {'fx': fx_pulse(3)})])
    for d in RT_DISTS:
        A['rtele%d' % d] = dict(loop=True, frames=[(6, {'fx': fx_rtele(d, mc, 0)}), (6, {'fx': fx_rtele(d, mc, 1)})])
        A['rarm%d' % d] = dict(loop=False, frames=[(2, {'fx': fx_rarm(d, mc, 0)}), (3, {'fx': fx_rarm(d, mc, 1)}),
                                                   (5, {'fx': fx_rarm(d, mc, 2)}), (5, {'fx': fx_rarm(d, mc, 3)})])
    A['landline'] = dict(loop=True, frames=[(5, {'fx': fx_landline(0)}), (5, {'fx': fx_landline(1)}),
                                            (5, {'fx': fx_landline(2)})])
    A['note'] = dict(loop=False, frames=[(5, {'fx': fx_note(0)}), (5, {'fx': fx_note(1)}), (6, {'fx': fx_note(2)})])
    return A


def _fx():
    F = build_mirrormaid()
    mc = mirror_origin(F, anims_mirrormaid(F))
    return FxSheet8(), fx_anims(mc), {}


SHEETS = {
    'fx_c8': ('fx', _fx, FX_BOX),
    'mob_waxservant': ('fig', _waxservant, (-70, -80, 150, 90)),
    'mob_crestknight': ('fig', _crestknight, (-70, -90, 160, 100)),
    'mob_drapespear': ('fig', _drapespear, (-80, -104, 190, 114)),
    'mob_coretuner': ('fig', _coretuner, (-70, -80, 150, 90)),
    'mob_mirrormaid': ('fig', _mirrormaid, (-70, -80, 150, 90)),
    'mob_needlebird': ('beast', _needlebird, (-40, -46, 84, 54)),
}
