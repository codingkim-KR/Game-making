# Story NPC builders + animations (King Alder, Prince Elian, Iris, Mare, guards, townsfolk, Azel,
# Neb, Orik, ...).  Same rig / look as the hero (rig.py + humanoid.py): characters are shapes on a
# humanoid skeleton, rendered by rig.Character with the fixed key + rim light and hand-picked ramps.
#
# Additions over humanoid.py (all local to this module):
#   * parametric joints (adult / woman / child proportions, overall height in px = 25.5 px per metre)
#   * leg IK ('_feet' pose key: ankle targets relative to the rest ankles, feet stay planted) and
#     arm IK ('_hands': wrist targets in body space)
#   * cloth chains (mantles, capes, cloaks, ponytails) driven by a small verlet sim (knight_anims style)
#   * long robes / skirts as per-frame polygons: convex hull of the posed waist + legs, so the
#     cloth follows the legs when walking, kneeling and sitting
#   * poles (spear, cane, bell rope) as per-frame shapes so the butt can stay on the ground
#   * 1-px face decals (eyes, brows, mouth) painted after shading, only where the face is visible
# Pose keys: bone deltas in degrees (+ = clockwise on screen), 'bone!' absolute, 'root', 'scale',
# 'z' as in rig.py, plus '_feet', '_hands', '_hF'/'_hB' (hand shape: rel/fist/open/point),
# '_hide' (groups), '_show' (groups normally hidden), '_mouth' (talk flap), '_pole' (mode).
import math
import numpy as np
from rig import Skeleton, Character, Material, Shape, apply
from humanoid import J, mats_erne
from knight_anims import P

PX_PER_M = 25.5


def _m(ramp, cut=None, **kw):
    return Material(ramp, cut=cut, **kw)


C5 = [0.22, 0.42, 0.64, 0.86]
C4 = [0.30, 0.52, 0.76]


def mats_npc():
    m = dict(mats_erne())        # steel, gold, cloth (ivory), scarf, red, leather, dark, blade
    m.update({
        # ---- skin
        'skin': _m(['#3d2229', '#7c4842', '#b77a5f', '#e0a985', '#f7d4af'], C5, rim=0.16, amb=0.32),
        'skin_f': _m(['#3b2328', '#7a4c47', '#b58068', '#dfb091', '#f5d8bd'], C5, rim=0.16, amb=0.32),
        'skin_old': _m(['#3b252a', '#76504b', '#a97f6c', '#cfa58b', '#e8c7ab'], C5, rim=0.16, amb=0.32),
        'skin_tan': _m(['#2e181b', '#663b31', '#9a6045', '#c58a63', '#e0ac80'], C5, rim=0.16, amb=0.32),
        'skin_kid': _m(['#3d2229', '#80493f', '#c07f60', '#e8b08a', '#fad8b4'], C5, rim=0.16, amb=0.32),
        'skin_shd': _m(['#1d1318', '#3a2827', '#5a4136', '#7a5c49'], C4, rim=0.1, amb=0.3),
        'skin_hood': _m(['#24171b', '#4a302c', '#7a5440', '#a37a5e', '#c29a7c'], C5, rim=0.1, amb=0.26),
        # ---- hair
        'h_white': _m(['#584630', '#9a8152', '#d0b87e', '#ecdcaa', '#fff6d6'], C5, rim=0.2, amb=0.3),
        'h_ash': _m(['#3a2a20', '#735a3d', '#a88b5e', '#d2b787', '#ecdbb0'], C5, rim=0.2, amb=0.3),
        'h_chest': _m(['#1e1315', '#3d2621', '#5f3d2c', '#835a3e'], C4, rim=0.2, amb=0.3),
        'h_grey': _m(['#2b2629', '#5a5251', '#8b837e', '#bab3ac'], C4, rim=0.2, amb=0.3),
        'h_black': _m(['#120e12', '#252026', '#3b3339', '#544a50'], C4, rim=0.2, amb=0.3),
        'h_old': _m(['#3d3b41', '#7b797f', '#b6b5b8', '#e3e2e1'], C4, rim=0.2, amb=0.3),
        'h_brown': _m(['#1f1512', '#3e2a20', '#5e412e', '#7e5a3f'], C4, rim=0.2, amb=0.3),
        'h_azel': _m(['#262224', '#4a4446', '#736b69', '#9d9590'], C4, rim=0.2, amb=0.3),
        # ---- cloth
        'linen': _m(['#3e3434', '#7e705f', '#b9a888', '#e0d4b4', '#f7f0da'], C5, rim=0.2, amb=0.25),
        'royal': _m(['#10142c', '#1c2756', '#2a3f88', '#4263b5', '#6c8fd8'], C5, rim=0.2, amb=0.26),
        'navy': _m(['#0c0f1e', '#161d35', '#233154', '#344a77'], C4, rim=0.2, amb=0.26),
        'ermine': _m(['#4f4b59', '#9e9aa8', '#dbd9df', '#fdfcf8'], C4, rim=0.2, amb=0.32),
        'healer': _m(['#33343e', '#676a76', '#9da0aa', '#cdcfd4', '#eef0f1'], C5, rim=0.2, amb=0.26),
        'woad': _m(['#141d2f', '#253651', '#3a557c', '#5b7aa3'], C4, rim=0.2, amb=0.28),
        'hide': _m(['#1f140e', '#3b2619', '#5b3c26', '#7c5737', '#987150'], C5, rim=0.18, amb=0.28),
        'brown': _m(['#221812', '#3f2d21', '#5f4632', '#7f6247', '#9a7d5d'], C5, rim=0.18, amb=0.26),
        'grey': _m(['#212024', '#3c3b41', '#5b5a60', '#7d7c80', '#9b9a9c'], C5, rim=0.18, amb=0.26),
        'habit': _m(['#1f1e25', '#383740', '#56555e', '#77767d', '#97969b'], C5, rim=0.18, amb=0.26),
        'cloak': _m(['#1a1615', '#322a26', '#4d4239', '#6b5e50', '#877966'], C5, rim=0.18, amb=0.26),
        'wine': _m(['#24101a', '#46202a', '#66323a', '#86484c'], C4, rim=0.2, amb=0.28),
        'slate': _m(['#1b1f27', '#323a47', '#4e5a6b', '#6f7d8f'], C4, rim=0.2, amb=0.28),
        'ochre': _m(['#2a2114', '#4d3d22', '#73603a', '#988455'], C4, rim=0.2, amb=0.28),
        'moss': _m(['#1a2018', '#2e3a2a', '#47573f', '#667858'], C4, rim=0.2, amb=0.28),
        'rope': _m(['#3a2c1c', '#6b5535', '#9a8155', '#c2aa78'], C4, rim=0.1, amb=0.3),
        # ---- hard materials
        'ivory': _m(['#2f2925', '#5f564b', '#968a76', '#c7bb9f', '#e8dec6'], C5, spec=0.35, shine=10, rim=0.3, amb=0.22),
        'oldgold': _m(['#2b2016', '#5a4226', '#8a6a3a', '#b49258'], C4, spec=0.3, shine=8, rim=0.2, amb=0.26),
        'iron': _m(['#141318', '#2b2a31', '#46454d', '#69686f', '#8f8e93'], C5, spec=0.35, shine=8, rim=0.3, amb=0.2),
        'mail': _m(['#1b1b22', '#35363f', '#575965', '#7e818c', '#a7aab3'], C5, spec=0.3, shine=8, rim=0.3, amb=0.22, dither=True),
        'wood': _m(['#24170f', '#4a311f', '#704d31', '#966e47'], C4, rim=0.15, amb=0.3),
        'bread': _m(['#3d2414', '#7a4a22', '#b07535', '#d9a457', '#f0cd86'], C5, rim=0.15, amb=0.3),
        'paper': _m(['#5e5646', '#a89e85', '#ddd4bb', '#f7f2e2'], C4, rim=0.1, amb=0.35),
        'wicker': _m(['#2e2014', '#5c4228', '#8a6a40', '#b59460'], C4, rim=0.1, amb=0.3),
        'gem': _m(['#141c3c', '#2c4d9a', '#7fb0ef'], [0.4, 0.75], spec=0.6, shine=6, amb=0.4),
    })
    return m


# ---------------------------------------------------------------- joints / skeleton
def make_joints(s=1.0, leg=1.0, torso=1.0, arm=None, w=1.0):
    """Joint set for a figure: s = overall scale vs. the base adult (head top ~ -46 px = 1.80 m);
    leg / torso / arm = relative segment lengths (children: short legs, big head); w = width."""
    arm = torso if arm is None else arm
    hy = J['hip'][1] * leg
    j = {}
    for k in ('hipF', 'knF', 'anF', 'hipB', 'knB', 'anB'):
        j[k] = (J[k][0] * w, J[k][1] * leg)
    j['hip'] = (J['hip'][0] * w, hy)
    for k in ('waist', 'neck', 'shF', 'shB'):
        j[k] = (J[k][0] * w, hy + (J[k][1] - J['hip'][1]) * torso)
    for sd in 'FB':
        sh = j['sh' + sd]
        el = (sh[0] + (J['el' + sd][0] - J['sh' + sd][0]) * w, sh[1] + (J['el' + sd][1] - J['sh' + sd][1]) * arm)
        wr = (el[0] + (J['wr' + sd][0] - J['el' + sd][0]) * w, el[1] + (J['wr' + sd][1] - J['el' + sd][1]) * arm)
        j['el' + sd], j['wr' + sd] = el, wr
    return {k: (v[0] * s, v[1] * s) for k, v in j.items()}


class Chain:
    """cloth chain: bones name0..name{n-1} hanging from `parent`; pts = n+1 rest points."""
    def __init__(self, name, parent, pts, damp=0.86, grav=0.22, drag=0.035, flutter=1.0, lim=76, floor=-0.6, stiff=0.0):
        self.name, self.parent, self.pts = name, parent, pts
        self.damp, self.grav, self.drag, self.flutter, self.lim, self.floor = damp, grav, drag, flutter, lim, floor
        self.stiff = stiff
        self.rest = []
        for i in range(len(pts) - 1):
            dx, dy = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
            self.rest.append((math.degrees(math.atan2(dy, dx)), math.hypot(dx, dy)))

    @property
    def n(self):
        return len(self.pts) - 1


def npc_skeleton(j, chains=(), s=1.0):
    k = Skeleton()
    k.add('pelvis', None, j['hip'], -90)
    k.add('torso', 'pelvis', j['waist'], -90)
    k.add('head', 'torso', j['neck'], -90)
    k.add('armB', 'torso', j['shB'], 90); k.add('foreB', 'armB', j['elB'], 90); k.add('handB', 'foreB', j['wrB'], 90)
    k.add('propB', 'handB', j['wrB'], 0)
    k.add('armF', 'torso', j['shF'], 90); k.add('foreF', 'armF', j['elF'], 90); k.add('handF', 'foreF', j['wrF'], 90)
    k.add('weapon', 'handF', j['wrF'], 0)
    k.add('legF', 'pelvis', j['hipF'], 90); k.add('shinF', 'legF', j['knF'], 90); k.add('footF', 'shinF', j['anF'], 0)
    k.add('legB', 'pelvis', j['hipB'], 90); k.add('shinB', 'legB', j['knB'], 90); k.add('footB', 'shinB', j['anB'], 0)
    k.add('tabard', 'pelvis', (j['hip'][0] + 1.0 * s, j['waist'][1]), 90)
    k.add('sheath', 'pelvis', (j['hip'][0] - 2.0 * s, j['hip'][1] - 0.5 * s), 0)
    for c in chains:
        for i in range(c.n):
            k.add('%s%d' % (c.name, i), c.parent if i == 0 else '%s%d' % (c.name, i - 1), c.pts[i], 90)
    return k


# ---------------------------------------------------------------- geometry helpers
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
    """keep the part of poly left of the directed line p0->p1 (screen coords)"""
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


def ease(t):
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- the NPC character
class NPC(Character):
    def __init__(self, key, j, mats, s=1.0, hs=1.0, chains=(), skin='skin'):
        self.key = key
        self.j = j
        self.s = s
        self.hs = hs
        self.chains = list(chains)
        super().__init__(npc_skeleton(j, self.chains, s), mats)
        self.decals = []        # (bone, rest point, colour hex, condition materials or None, tag)
        self.robes = []         # dynamic skirt specs
        self.poles = []         # dynamic pole specs
        self.hidden = set()     # groups hidden unless '_show'
        self.skin = skin
        self.apron_k = 0.75
        self.meta = {}

    def A(self, bone, kind, mat, z, **kw):
        return self.add(bone, kind, mat, z, **kw)

    def decal(self, bone, p, col, cond=None, tag=None):
        self.decals.append((bone, p, col, cond, tag))


# ---------------------------------------------------------------- IK
def _deg(a):
    return math.degrees(a)


def leg_ik(ch, pose, side, target, foot_ang=0.0):
    j = ch.j
    bones = ch.skel.solve({'root': pose.get('root', (0, 0)), 'pelvis': pose.get('pelvis', 0.0)})
    Mp, pa = bones['pelvis']
    hp0, kn0, an0 = j['hip' + side], j['kn' + side], j['an' + side]
    hip = apply(Mp, hp0)
    L1 = math.hypot(kn0[0] - hp0[0], kn0[1] - hp0[1])
    L2 = math.hypot(an0[0] - kn0[0], an0[1] - kn0[1])
    dx, dy = target[0] - hip[0], target[1] - hip[1]
    d = max(abs(L1 - L2) + 1e-3, min(math.hypot(dx, dy), (L1 + L2) * 0.9995))
    a0 = math.atan2(dy, dx)
    ca = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)
    al = math.acos(max(-1.0, min(1.0, ca)))
    th = a0 - al                                   # knee forward
    knee = (hip[0] + L1 * math.cos(th), hip[1] + L1 * math.sin(th))
    sh = math.atan2(target[1] - knee[1], target[0] - knee[0])
    rd1 = math.atan2(kn0[1] - hp0[1], kn0[0] - hp0[0])
    rd2 = math.atan2(an0[1] - kn0[1], an0[0] - kn0[0])
    acc1, acc2 = _deg(th - rd1), _deg(sh - rd2)
    pose['leg' + side] = acc1 - _deg(pa)
    pose['shin' + side] = acc2 - acc1
    pose['foot' + side] = foot_ang - acc2


def arm_ik(ch, pose, side, target, bend=1, hand=None):
    """wrist to target (body space). bend=+1: elbow down/back (natural), -1: elbow up/out."""
    j = ch.j
    q = {k: v for k, v in pose.items() if k in ('root', 'pelvis', 'torso', 'scale')}
    bones = ch.skel.solve(q)
    Mt, ta = bones['torso']
    sh0, el0, wr0 = j['sh' + side], j['el' + side], j['wr' + side]
    sh = apply(Mt, sh0)
    L1 = math.hypot(el0[0] - sh0[0], el0[1] - sh0[1])
    L2 = math.hypot(wr0[0] - el0[0], wr0[1] - el0[1])
    dx, dy = target[0] - sh[0], target[1] - sh[1]
    d = max(abs(L1 - L2) + 1e-3, min(math.hypot(dx, dy), (L1 + L2) * 0.999))
    a0 = math.atan2(dy, dx)
    ca = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)
    al = math.acos(max(-1.0, min(1.0, ca)))
    th = a0 + al * bend
    el = (sh[0] + L1 * math.cos(th), sh[1] + L1 * math.sin(th))
    fa = math.atan2(target[1] - el[1], target[0] - el[0])
    rd1 = math.atan2(el0[1] - sh0[1], el0[0] - sh0[0])
    rd2 = math.atan2(wr0[1] - el0[1], wr0[0] - el0[0])
    acc1, acc2 = _deg(th - rd1), _deg(fa - rd2)
    pose['arm' + side] = acc1 - _deg(ta)
    pose['fore' + side] = acc2 - acc1
    if hand is not None:          # absolute hand rotation (vs rest)
        pose['hand' + side] = hand - acc2


HAND_KINDS = ('rel', 'fist', 'open', 'point', 'grip')


def finalize(ch, pose):
    """resolve IK + special keys -> (render pose, hidden groups, flags)"""
    p = {k: v for k, v in pose.items() if not k.startswith('_')}
    j = ch.j
    feet = pose.get('_feet')
    if feet:
        for sd, t in feet.items():
            an = j['an' + sd]
            leg_ik(ch, p, sd, (an[0] + t[0], an[1] + t[1]), t[2] if len(t) > 2 else 0.0)
    hands = pose.get('_hands')
    if hands:
        for sd, t in hands.items():
            arm_ik(ch, p, sd, t[:2], bend=t[2] if len(t) > 2 else 1, hand=t[3] if len(t) > 3 else None)
    if 'tabard' not in p:
        bones = ch.skel.solve(p)
        aF, aB = _deg(bones['legF'][1]), _deg(bones['legB'][1])
        pa = _deg(bones['pelvis'][1])
        p['tabard'] = ch.apron_k * min(aF - pa, aB - pa, 0)
    hide = set(ch.hidden) - set(pose.get('_show', ()))
    hide |= set(pose.get('_hide', ()))
    for sd in 'FB':
        k = pose.get('_h' + sd, 'rel')
        for kind in HAND_KINDS:
            if kind != k:
                hide.add('hand%s_%s' % (sd, kind))
    flags = {'mouth': pose.get('_mouth', False), 'pole': pose.get('_pole'), 'eyes': pose.get('_eyes', 'open')}
    return p, hide, flags


# ---------------------------------------------------------------- cloth simulation
def sim_chains(ch, frames, loop=False, vel=(0, 0), wind=0.0, loops=3, gust=0.0):
    """frames: list of [dur, pose] (poses already finalized); fills chain angles in place."""
    if not ch.chains:
        return
    vx, vy = vel
    for c in ch.chains:
        pts = prev = None
        out = [None] * len(frames)
        t = 0
        nl = loops if loop else 1
        for lp in range(nl):
            for fi, (dur, pose) in enumerate(frames):
                bones = ch.skel.solve(pose)
                Mpar, pang = bones[c.parent]
                ax, ay = apply(Mpar, c.pts[0])
                if pts is None:
                    pts = [(ax, ay)]
                    for ang, L in c.rest:
                        x, y = pts[-1]
                        pts.append((x + L * math.cos(math.radians(ang)), y + L * math.sin(math.radians(ang))))
                    # settle under gravity before the first frame
                    prev = list(pts)
                for tick in range(dur if (loop or lp == 0) else dur):
                    t += 1
                    fl = (math.sin(t * 0.37) * 0.06 + math.sin(t * 0.91) * 0.04) * c.flutter
                    gw = wind + gust * (0.5 + 0.5 * math.sin(t * 0.21)) * (0.6 + 0.4 * math.sin(t * 0.53))
                    new = [(ax, ay)]
                    for k in range(1, len(pts)):
                        x, y = pts[k]; px_, py_ = prev[k]
                        dxv, dyv = (x - px_) * c.damp, (y - py_) * c.damp
                        air_x = -vx * 0.55 - gw
                        air_y = -vy * 0.30
                        kd = c.drag * k
                        nx = x + dxv + (air_x - dxv) * kd + fl * k * 0.4
                        ny = y + dyv + c.grav + (air_y - dyv) * kd * 0.5
                        new.append((nx, ny))
                    for it in range(4):
                        new[0] = (ax, ay)
                        for k in range(1, len(new)):
                            x0, y0 = new[k - 1]; x1, y1 = new[k]
                            L = c.rest[k - 1][1]
                            ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
                            if c.stiff > 0 and it == 0:
                                # pull toward the rest direction carried by the parent
                                ra = c.rest[k - 1][0] + math.degrees(pang)
                                da = (ra - ang + 540) % 360 - 180
                                ang += da * c.stiff
                            if -90 < ang < c.lim:
                                ang = c.lim
                            nx1 = x0 + L * math.cos(math.radians(ang))
                            ny1 = y0 + L * math.sin(math.radians(ang))
                            if ny1 > c.floor:
                                ny1 = c.floor
                                dyy = max(0.0, min(L, c.floor - y0))
                                nx1 = x0 - math.sqrt(max(L * L - dyy * dyy, 0.0)) if y0 <= c.floor else x0 - L
                            new[k] = (nx1, ny1)
                    prev = pts
                    pts = new
                    if tick == 0 and lp == nl - 1:
                        out[fi] = list(pts)
        for fi, (dur, pose) in enumerate(frames):
            chp = out[fi]
            for k in range(c.n):
                (x0, y0), (x1, y1) = chp[k], chp[k + 1]
                ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
                pose['%s%d!' % (c.name, k)] = ang - c.rest[k][0]


# ---------------------------------------------------------------- dynamic robes / poles
class Robe:
    """long skirt / robe / coat tail drawn per frame from the posed legs.
    length: 0..1 along the thigh, 1..2 along the shin (2 = ankle). flare: extra hem radius."""
    def __init__(self, mat, z=26.0, length=1.9, rt=3.0, rs=2.4, flare=1.2, waist=(-4.3, 4.1), top=-0.5,
                 trim=None, trim_w=1.2, fold=None, front_open=False, rag=0.0, group='robe', bevel=2.4, back=0.0,
                 dim=0.0, front=0.0):
        self.mat, self.z, self.length, self.rt, self.rs, self.flare = mat, z, length, rt, rs, flare
        self.waist, self.top, self.trim, self.trim_w, self.fold = waist, top, trim, trim_w, fold
        self.front_open, self.rag, self.group, self.bevel, self.back, self.dim = front_open, rag, group, bevel, back, dim
        self.front = front


def robe_shapes(ch, bones, rb):
    j, s = ch.j, ch.s
    Mp = bones['pelvis'][0]
    wy = j['waist'][1] + rb.top * s
    hipy = j['hip'][1]
    top = [apply(Mp, (j['hip'][0] + rb.waist[0] * s, wy)), apply(Mp, (j['hip'][0] + rb.waist[1] * s, wy)),
           apply(Mp, (j['hip'][0] + (rb.waist[0] - 0.3) * s, hipy + 1.5 * s)),
           apply(Mp, (j['hip'][0] + (rb.waist[1] + 0.3) * s, hipy + 1.5 * s))]
    upper = list(top)
    lower = []
    hem = []
    thigh_dirs = []
    for sd in 'FB':
        Ml, Msh = bones['leg' + sd][0], bones['shin' + sd][0]
        hp, kn, an = j['hip' + sd], j['kn' + sd], j['an' + sd]
        k0, k1 = apply(Ml, hp), apply(Ml, kn)
        thigh_dirs.append(math.degrees(math.atan2(k1[1] - k0[1], k1[0] - k0[0])))
        L = rb.length
        ts = (0.0, 0.5, 1.0) if L >= 1.0 else (0.0, L * 0.5, L)
        for t in ts:
            p = apply(Ml, lerp2(hp, kn, t))
            fl = rb.flare * (t / L) if L < 1.0 else 0.0
            upper += circ(p, (rb.rt + fl) * s)
        kp = apply(Ml, kn)
        if L >= 1.0:
            lower += circ(kp, rb.rt * 0.95 * s)
            for t in (0.25, 0.5, 0.75, 1.0):
                tt = min(t, L - 1.0)
                p = apply(Msh, lerp2(kn, an, tt))
                f = rb.flare * (tt / max(L - 1.0, 1e-3))
                lower += circ(p, (rb.rs + f) * s)
                if t >= L - 1.0:
                    hem.append(p)
                    break
        else:
            p = apply(Ml, lerp2(hp, kn, L))
            hem.append(p)
    sitting = all(20 < abs(a - 90) for a in thigh_dirs) and all(a < 60 or a > 120 for a in thigh_dirs)
    polys = []
    if sitting and lower:
        polys = [hull(upper), hull(lower)]
    else:
        polys = [hull(upper + lower)]
    polys = [clip_y(pl, -0.2) for pl in polys]
    if rb.back:
        # trailing back panel (coat tails / heavy robes swing behind)
        pass
    shp = []
    for i, pl in enumerate(polys):
        if len(pl) >= 3:
            shp.append(Shape(None, 'poly', rb.mat, rb.z + 0.01 * i, bevel=rb.bevel * s, group=rb.group,
                             dim=rb.dim, pts=pl))
    if rb.rag and polys:
        pl = polys[-1]
        if len(pl) >= 3:
            ymax = max(q[1] for q in pl)
            xs = [q[0] for q in pl if q[1] > ymax - 1.2 * s]
            if xs:
                x0, x1 = min(xs), max(xs)
                n = max(2, int((x1 - x0) / (1.9 * s)))
                for i in range(n):
                    u0 = x0 + (x1 - x0) * i / n
                    u1 = x0 + (x1 - x0) * (i + 1) / n
                    hgt = rb.rag * s * (1.0 if i % 2 == 0 else 0.45) * (0.8 + 0.4 * ((i * 7) % 3) / 2)
                    tip = ((u0 + u1) * 0.5, min(ymax + hgt, -0.2))
                    shp.append(Shape(None, 'poly', rb.mat, rb.z + 0.02, bevel=0.6, group=rb.group, line=False, dim=rb.dim,
                                     pts=[(u0, ymax - 0.8 * s), (u1, ymax - 0.8 * s), tip]))
    # hem trim band: the poly clipped to a band along its lowest edge
    if rb.trim and polys:
        pl = polys[-1]
        if len(pl) >= 3:
            ymax = max(q[1] for q in pl)
            band = clip_half(pl, (1000, ymax - rb.trim_w * s), (-1000, ymax - rb.trim_w * s))
            # keep part below the line y = ymax - trim_w
            band = [q for q in band]
            if len(band) >= 3:
                shp.append(Shape(None, 'poly', rb.trim, rb.z + 0.05, bevel=1.0, group=rb.group, line=False,
                                 dim=rb.dim, pts=band))
    if rb.fold and polys:
        # fold line from the forward knee down to the hem (reads the leg under the cloth)
        kneeF = apply(bones['legF'][0], j['knF']); kneeB = apply(bones['legB'][0], j['knB'])
        kn = kneeF if kneeF[0] >= kneeB[0] else kneeB
        sd = 'F' if kneeF[0] >= kneeB[0] else 'B'
        if rb.length >= 1.2:
            an = apply(bones['shin' + sd][0], lerp2(j['kn' + sd], j['an' + sd], min(1.0, rb.length - 1.0)))
            a = (kn[0] - 0.9 * s, kn[1] + 1.0 * s); b = (an[0] - 1.2 * s, min(an[1] + 0.5 * s, -1.0))
            shp.append(Shape(None, 'capsule', rb.fold, rb.z + 0.04, group=rb.group, line=False, flat_shade=1,
                             p0=a, p1=b, r0=0.45 * s, r1=0.5 * s, dim=rb.dim))
    return shp


class Pole:
    """straight pole held in a hand: spear, cane, bell rope.  mode 'ground': butt on the floor at the
    hand's x, angle from the pose ('_pole_ang'); 'carry': rigid in the hand (length above/below)."""
    def __init__(self, hand='F', length=56.0, below=19.0, r=0.75, mat='wood', head=None, z=41.6, butt=None,
                 up_only=False, group='pole'):
        self.hand, self.length, self.below, self.r, self.mat, self.head = hand, length, below, r, mat, head
        self.z, self.butt, self.up_only, self.group = z, butt, up_only, group


def pole_shapes(ch, bones, pl, mode, ang=0.0):
    s = ch.s
    Mh = bones['hand' + pl.hand][0]
    wr = ch.j['wr' + pl.hand]
    hc = apply(Mh, (wr[0] + 0.1 * s, wr[1] + 1.0 * s))
    a = math.radians(ang)
    ux, uy = math.sin(a), -math.cos(a)                # pole direction (up)
    if mode == 'carry':
        # held off the ground: the grip stays `below` px above the butt, direction absolute
        b = (hc[0] - ux * pl.below * s, hc[1] - uy * pl.below * s)
    else:
        # butt on the floor: slide the grip along the pole
        if abs(uy) < 1e-3:
            uy = -1e-3
        tb = (0.0 - hc[1]) / uy                        # param where the pole meets y=0
        b = (hc[0] + ux * tb, 0.0)
    top = (b[0] + ux * pl.length * s, b[1] + uy * pl.length * s)
    shp = [Shape(None, 'capsule', pl.mat, pl.z, group=pl.group, p0=b, p1=top, r0=pl.r * s, r1=pl.r * s * 0.9)]
    if pl.head:
        mat, hl, hw = pl.head
        tip = (top[0] + ux * hl * s, top[1] + uy * hl * s)
        nx, ny = -uy, ux
        q = [(top[0] + nx * hw * s, top[1] + ny * hw * s), (tip[0], tip[1]),
             (top[0] - nx * hw * s, top[1] - ny * hw * s), (top[0] - ux * 1.0 * s, top[1] - uy * 1.0 * s)]
        shp.append(Shape(None, 'poly', mat, pl.z + 0.2, group=pl.group, bevel=1.0, pts=q))
        shp.append(Shape(None, 'capsule', 'steel', pl.z + 0.3, group=pl.group, line=False,
                         p0=(top[0] - ux * 1.6 * s, top[1] - uy * 1.6 * s), p1=(top[0] - ux * 0.2 * s, top[1] - uy * 0.2 * s),
                         r0=1.0 * s, r1=1.0 * s))
    if pl.butt:
        shp.append(Shape(None, 'capsule', pl.butt, pl.z + 0.1, group=pl.group, line=False,
                         p0=b, p1=(b[0] + ux * 1.4 * s, b[1] + uy * 1.4 * s), r0=pl.r * 1.25 * s, r1=pl.r * 1.25 * s))
    return shp


# ---------------------------------------------------------------- rendering
def render_pose(ch, pose, hide, flags, box):
    bones = ch.skel.solve(pose)
    extra = []
    for rb in ch.robes:
        if rb.group in hide:
            continue
        extra += robe_shapes(ch, bones, rb)
    for pl in ch.poles:
        if pl.group in hide or flags.get('pole') == 'none':
            continue
        mode = flags.get('pole') or 'ground'
        ang = pose.get('_pole_ang', 0.0)
        extra += pole_shapes(ch, bones, pl, mode, ang)
    im = ch.render(pose, box, extra=extra, hide=hide).copy()
    paint_decals(ch, im, bones, box, flags, hide)
    return im


def _ramp_set(ch, names):
    cols = set()
    for n in names:
        for c in ch.mats[n].ramp:
            cols.add(tuple(c))
        if ch.mats[n].outline:
            cols.add(tuple(ch.mats[n].outline))
    return cols


def paint_decals(ch, im, bones, box, flags, hide):
    if not ch.decals:
        return
    px = im.load()
    W, H = im.size
    x0, y0 = box[0], box[1]
    cache = {}
    for bone, p, col, cond, tag in ch.decals:
        if tag == 'mouth' and not flags.get('mouth'):
            continue
        if tag == 'eye' and flags.get('eyes') == 'closed':
            continue
        if tag == 'eye_closed' and flags.get('eyes') != 'closed':
            continue
        if tag and tag.startswith('grp:') and tag[4:] in hide:
            continue
        if bone not in bones:
            continue
        x, y = apply(bones[bone][0], p)
        ix, iy = int(math.floor(x - x0)), int(math.floor(y - y0))
        if not (0 <= ix < W and 0 <= iy < H):
            continue
        cur = px[ix, iy]
        if cur[3] == 0:
            continue
        if cond:
            key = tuple(cond)
            if key not in cache:
                cache[key] = _ramp_set(ch, cond)
            if tuple(cur[:3]) not in cache[key]:
                continue
        from rig import hexrgb
        c = hexrgb(col) if isinstance(col, str) else col
        px[ix, iy] = (c[0], c[1], c[2], 255)


def bake(ch, anim, box):
    """anim: dict(loop, frames=[(dur, pose)], vel, wind) -> list of (dur, image)"""
    fr = []
    meta = []
    for dur, pose in anim['frames']:
        p, hide, flags = finalize(ch, pose)
        if '_pole_ang' in pose:
            p['_pole_ang'] = pose['_pole_ang']
        fr.append([dur, p])
        meta.append((hide, flags))
    sim_chains(ch, fr, anim.get('loop', False), anim.get('vel', (0, 0)), anim.get('wind', 0.0),
               gust=anim.get('gust', 0.0))
    out = []
    for (dur, p), (hide, flags) in zip(fr, meta):
        out.append((dur, render_pose(ch, p, hide, flags, box)))
    return out


# ================================================================ part builders
# coordinates are authored for the base adult (humanoid.J) and mapped through local frames:
#   HL: head-local (origin = neck joint, scaled by hs), TL: torso-local (origin = waist joint),
#   PL: pelvis-local (origin = hip joint).  Limbs use the joints directly.
def frames_of(ch, w=1.0):
    j, s, hs = ch.j, ch.s, ch.hs
    nx, ny = j['neck']
    wx, wy = j['waist']
    tsy = (j['neck'][1] - j['waist'][1]) / (J['neck'][1] - J['waist'][1])
    hx, hy = j['hip']

    def HL(x, y):
        return (nx + x * hs, ny + y * hs)

    def TL(x, y):
        return (wx + x * s * w, wy + y * tsy)

    def PL(x, y):
        return (hx + x * s * w, hy + y * s)
    return HL, TL, PL


HAIR = {
    'short': [(3.7, -6.3), (3.3, -7.9), (1.6, -9.0), (-1.0, -9.1), (-3.2, -7.8), (-3.9, -5.4), (-3.6, -2.8),
              (-2.2, -1.6), (-1.2, -2.4), (-1.0, -4.0), (-0.6, -5.6), (1.0, -6.4), (2.4, -6.2)],
    'royal': [(3.0, -7.4), (2.6, -8.6), (1.0, -9.3), (-1.4, -9.3), (-3.5, -8.0), (-4.3, -5.4), (-4.3, -1.6),
              (-3.7, 0.4), (-2.3, 0.6), (-1.4, -1.6), (-1.1, -3.6), (-0.6, -5.6), (0.6, -6.8), (1.8, -7.2)],
    'swept': [(4.1, -5.6), (4.0, -7.4), (2.6, -9.1), (-0.4, -9.6), (-3.0, -8.6), (-4.1, -6.4), (-4.2, -3.2),
              (-3.4, -1.2), (-1.8, -1.0), (-1.0, -2.8), (-0.9, -4.6), (0.2, -6.2), (1.8, -6.6), (3.2, -6.1)],
    'tied': [(3.6, -6.4), (3.4, -7.9), (1.8, -9.0), (-0.8, -9.3), (-3.0, -8.4), (-4.0, -6.6), (-4.1, -4.6),
             (-3.4, -3.4), (-1.9, -3.0), (-1.2, -3.6), (-0.9, -5.0), (0.2, -6.3), (1.8, -6.7), (2.8, -6.4)],
    'crop': [(3.6, -6.6), (3.0, -8.2), (1.2, -8.9), (-1.2, -8.9), (-3.1, -7.7), (-3.7, -5.6), (-3.4, -3.4),
             (-2.3, -2.4), (-1.3, -3.0), (-1.0, -4.6), (-0.4, -6.0), (1.0, -6.8), (2.4, -6.7)],
    'balding': [(-0.6, -8.4), (-2.6, -7.8), (-3.8, -5.8), (-3.8, -3.2), (-2.8, -1.8), (-1.4, -2.4), (-1.1, -4.0),
                (-0.6, -5.6), (-0.2, -7.2)],
    'tonsure': [(3.4, -6.6), (2.6, -7.6), (1.0, -7.4), (-1.2, -7.6), (-2.9, -7.2), (-3.8, -5.6), (-3.7, -3.0),
                (-2.6, -1.8), (-1.3, -2.4), (-1.0, -4.0), (-0.5, -5.6), (1.0, -6.4), (2.4, -6.4)],
    'messy': [(4.2, -6.0), (3.4, -7.6), (3.9, -8.6), (2.0, -9.0), (1.2, -10.0), (-0.4, -9.3), (-1.8, -9.9),
              (-2.6, -8.6), (-4.0, -8.4), (-3.8, -7.0), (-4.6, -5.6), (-3.9, -4.4), (-4.2, -2.6), (-2.6, -1.6),
              (-1.4, -2.4), (-1.0, -4.0), (-0.4, -5.6), (1.0, -6.6), (2.6, -6.6)],
    'kid': [(4.0, -6.0), (3.6, -7.8), (1.8, -9.1), (-0.8, -9.4), (-3.2, -8.4), (-4.2, -6.4), (-4.2, -3.6),
            (-3.4, -1.8), (-1.6, -1.8), (-1.0, -3.4), (-0.6, -5.2), (0.6, -6.0), (2.0, -6.0), (3.2, -5.4)],
    'long_azel': [(3.4, -6.6), (2.8, -8.2), (1.0, -9.0), (-1.4, -9.0), (-3.4, -7.8), (-4.2, -5.2), (-4.4, -1.6),
                  (-3.8, 1.0), (-2.4, 1.2), (-1.4, -1.0), (-1.0, -3.6), (-0.4, -5.6), (1.0, -6.6), (2.4, -6.6)],
}

BEARD = {
    'full': [(-0.7, -3.3), (0.4, -2.7), (1.8, -2.5), (2.8, -2.7), (3.6, -2.5), (4.4, -2.2), (4.3, -0.8), (3.6, 0.6),
             (2.2, 1.2), (0.8, 0.9), (-0.3, -0.2), (-0.9, -1.8)],
    'long': [(-0.7, -3.3), (0.4, -2.7), (1.8, -2.5), (2.8, -2.7), (3.6, -2.5), (4.5, -2.1), (4.6, -0.4), (4.0, 1.6),
             (3.0, 3.1), (2.0, 3.3), (1.0, 2.0), (-0.2, 0.4), (-0.9, -1.8)],
    'short': [(-0.6, -3.2), (0.4, -2.5), (1.8, -2.3), (2.8, -2.5), (3.6, -2.4), (4.3, -2.0), (4.2, -1.0), (3.5, 0.0),
              (2.2, 0.4), (0.6, 0.1), (-0.4, -1.0), (-0.9, -2.2)],
    'moustache': [(2.7, -3.3), (4.5, -3.0), (4.4, -2.3), (3.1, -2.4)],
    'stubble': [(-0.4, -3.0), (0.6, -2.4), (2.0, -2.2), (3.0, -2.0), (3.5, -1.2), (2.8, -0.3), (1.2, -0.3),
                (0.0, -1.2), (-0.6, -2.2)],
    'grey_full': [(-0.8, -3.3), (0.4, -2.7), (1.8, -2.5), (2.8, -2.7), (3.6, -2.5), (4.4, -2.1), (4.4, -0.6),
                  (3.8, 1.2), (2.6, 2.0), (1.0, 1.6), (-0.2, 0.4), (-1.0, -1.8)],
}


def add_head(ch, skin='skin', hair='h_brown', style='short', beard=None, beard_mat=None, brow=None,
             nose=1.0, z=32.0, neck_r=1.3, ear=True, eye_col='#1b1218', lashes=False, old=False, jaw=1.0,
             mouth=True, shade_face=False, beard_z=None):
    HL, TL, PL = frames_of(ch)
    hs = ch.hs
    A = ch.A
    j = ch.j
    # neck (bound to the torso so it bridges the collar), head mass, jaw, nose, ear
    A('head', 'capsule', skin, z - 3.2, p0=HL(0.1, 1.2), p1=HL(0.4, -2.2), r0=neck_r * hs, dim=0.12)
    A('head', 'ellipse', skin, z, c=HL(0.55, -4.75), rx=3.45 * hs, ry=4.0 * hs)
    A('head', 'ellipse', skin, z + 0.05, c=HL(2.2, -1.7), rx=1.95 * hs * jaw, ry=1.35 * hs)
    if nose:
        A('head', 'ellipse', skin, z + 0.1, c=HL(4.1, -4.0), rx=0.95 * hs * nose, ry=0.72 * hs, line=False)
    if style and style != 'none':
        A('head', 'poly', hair, z + 0.5, pts=[HL(*p) for p in HAIR[style]], bevel=1.6 * hs, group='hair')
        if style == 'tonsure':
            pass
    if ear:
        A('head', 'ellipse', skin, z + 0.6, c=HL(-0.25, -4.2), rx=0.75 * hs, ry=1.15 * hs, dim=0.08, line=False)
    if beard:
        bm = beard_mat or hair
        bz = beard_z if beard_z is not None else z + 0.7
        A('head', 'poly', bm, bz, pts=[HL(*p) for p in BEARD[beard]], bevel=1.4 * hs, group='beard')
        if beard in ('full', 'long', 'grey_full', 'short'):
            # moustache over the lip
            A('head', 'capsule', bm, bz + 0.1, p0=HL(2.9, -2.9), p1=HL(4.4, -2.8), r0=0.55 * hs, group='beard', line=False)
    # face decals (1 px), only drawn where the face is visible
    cond = [skin]
    ch.decal('head', HL(2.75, -4.7), eye_col, cond, 'eye')
    ch.decal('head', HL(2.75, -4.7), _shade(ch, skin, 1), cond, 'eye_closed')
    if brow:
        ch.decal('head', HL(2.85, -5.75), brow, cond + ([hair] if style != 'none' else []), None)
    if mouth and not beard:
        ch.decal('head', HL(3.45, -2.25), _shade(ch, skin, 0), cond, 'mouth')
    elif mouth:
        ch.decal('head', HL(3.6, -2.2), '#1b1218', [skin, beard_mat or hair], 'mouth')


def _shade(ch, mat, k):
    c = ch.mats[mat].ramp[k]
    return '#%02x%02x%02x' % tuple(c)


def add_ponytail(ch, mat, length=7.0, chain=True):
    """tied-back hair: a short tail on a cloth chain hanging from the back of the head"""
    pass


def add_crown(ch, z=35.0, tall=1.0, cap='royal'):
    HL, _, _ = frames_of(ch)
    A = ch.A
    hs = ch.hs
    if cap:
        A('head', 'ellipse', cap, z - 0.2, c=HL(0.3, -9.4), rx=3.0 * hs, ry=1.9 * hs, group='crown')
    band = [HL(-3.5, -7.7), HL(3.8, -7.7), HL(3.9, -9.4), HL(-3.6, -9.4)]
    A('head', 'poly', 'gold', z, pts=band, bevel=0.8 * hs, group='crown')
    for x, h in ((3.3, 2.5 * tall), (0.2, 3.0 * tall), (-2.9, 2.4 * tall)):
        A('head', 'poly', 'gold', z + 0.1, pts=[HL(x - 0.95, -9.2), HL(x + 0.95, -9.2), HL(x + 0.15, -9.2 - h), HL(x - 0.15, -9.2 - h)],
          bevel=0.6 * hs, group='crown')
    ch.decal('head', HL(0.4, -8.5), '#4f7fd6', ['gold'], None)
    ch.decal('head', HL(3.3, -8.5), '#e9f1ff', ['gold'], None)


def add_circlet(ch, z=35.0):
    HL, _, _ = frames_of(ch)
    hs = ch.hs
    ch.A('head', 'poly', 'gold', z, pts=[HL(-3.9, -6.9), HL(4.1, -6.4), HL(4.1, -7.4), HL(-3.9, -7.9)], bevel=0.6 * hs,
         group='crown', line=False)
    ch.A('head', 'ellipse', 'gold', z + 0.1, c=HL(3.7, -7.2), rx=0.8 * hs, ry=0.9 * hs, group='crown', line=False)
    ch.decal('head', HL(3.8, -7.0), '#4f7fd6', ['gold'], None)


def add_kettle(ch, z=36.0, mat='steel'):
    HL, _, _ = frames_of(ch)
    hs = ch.hs
    A = ch.A
    A('head', 'ellipse', mat, z, c=HL(0.5, -7.0), rx=3.9 * hs, ry=3.0 * hs, group='helm')
    A('head', 'poly', mat, z + 0.3, pts=[HL(-5.6, -5.9), HL(-4.4, -6.8), HL(5.4, -6.8), HL(6.6, -5.9), HL(6.4, -5.2),
                                         HL(4.2, -5.6), HL(-3.2, -5.6), HL(-5.4, -5.2)], bevel=0.9 * hs, group='helm')
    A('head', 'capsule', 'leather', z - 0.4, p0=HL(-0.2, -5.0), p1=HL(2.0, -0.6), r0=0.45 * hs, group='helm', line=False)


def add_hood(ch, mat, z=36.5, inner='dark', down=False, peak=1.0, drape=True):
    """hood over the head; leaves the face open.  down=True: hood resting on the shoulders."""
    HL, TL, _ = frames_of(ch)
    hs = ch.hs
    A = ch.A
    if down:
        A('torso', 'poly', mat, 30.5, pts=[TL(-5.6, -14.6), TL(-1.0, -15.6), TL(2.2, -14.2), TL(1.0, -12.4),
                                          TL(-3.0, -11.6), TL(-5.8, -12.0)], bevel=1.6, group='hood')
        return
    pts = [HL(3.6, -7.7), HL(2.6, -9.4 - 0.6 * peak), HL(0.2, -10.4 - 0.4 * peak), HL(-2.6, -10.0), HL(-4.6, -8.2),
           HL(-5.3, -5.0), HL(-5.0, -1.6), HL(-3.6, 1.4), HL(-0.6, 2.0), HL(1.0, 0.6), HL(0.4, -2.0), HL(0.5, -5.0),
           HL(1.6, -7.2)]
    A('head', 'poly', mat, z, pts=pts, bevel=1.8 * hs, group='hood')
    # shadowed rim inside the opening
    A('head', 'poly', inner, z - 0.1, pts=[HL(3.6, -7.8), HL(1.6, -7.4), HL(0.5, -5.2), HL(0.4, -2.2), HL(1.0, -0.2),
                                           HL(0.0, -0.2), HL(-0.4, -5.2), HL(1.2, -8.3)], group='hood', line=False)
    if drape:
        A('torso', 'poly', mat, 30.6, pts=[TL(-5.8, -15.0), TL(0.0, -15.4), TL(2.6, -13.8), TL(1.4, -11.8),
                                          TL(-3.0, -11.0), TL(-6.0, -11.8)], bevel=1.6, group='hood')


def add_kerchief(ch, mat, z=35.5, knot=True):
    HL, _, _ = frames_of(ch)
    hs = ch.hs
    ch.A('head', 'poly', mat, z, pts=[HL(3.4, -6.8), HL(3.0, -8.4), HL(1.0, -9.6), HL(-1.8, -9.6), HL(-3.9, -8.2),
                                      HL(-4.5, -5.6), HL(-4.0, -3.0), HL(-2.4, -2.2), HL(-1.2, -3.4), HL(-0.6, -5.6),
                                      HL(1.2, -6.6)], bevel=1.6 * hs, group='kerchief')
    if knot:
        ch.A('head', 'poly', mat, z + 0.1, pts=[HL(-3.8, -4.0), HL(-5.6, -3.4), HL(-6.2, -1.2), HL(-4.8, -1.6),
                                                HL(-3.6, -2.6)], bevel=1.0 * hs, group='kerchief')


def add_cap(ch, mat, z=35.5, kind='baker'):
    HL, _, _ = frames_of(ch)
    hs = ch.hs
    if kind == 'baker':
        ch.A('head', 'ellipse', mat, z, c=HL(0.0, -9.0), rx=4.2 * hs, ry=2.6 * hs, group='cap')
        ch.A('head', 'poly', mat, z + 0.1, pts=[HL(-3.8, -6.6), HL(3.9, -6.6), HL(3.9, -8.2), HL(-3.8, -8.2)],
             bevel=0.8 * hs, group='cap')
    else:      # soft felt cap with a short brim
        ch.A('head', 'ellipse', mat, z, c=HL(0.2, -8.4), rx=4.0 * hs, ry=2.1 * hs, group='cap')
        ch.A('head', 'poly', mat, z + 0.1, pts=[HL(-3.5, -7.0), HL(5.2, -7.0), HL(5.4, -7.8), HL(-3.6, -8.3)],
             bevel=0.6 * hs, group='cap')


def add_bandage(ch, z=35.2):
    HL, _, _ = frames_of(ch)
    hs = ch.hs
    ch.A('head', 'poly', 'linen', z, pts=[HL(-3.6, -6.0), HL(3.9, -6.6), HL(3.9, -7.8), HL(-3.4, -7.6)],
         bevel=0.7 * hs, group='bandage', line=False)
    ch.decal('head', HL(3.4, -7.2), '#6e2e35', ['linen'], None)


# ---------------------------------------------------------------- body
def add_torso(ch, mat, z=20.0, w=1.0, bust=0.0, belly=0.0, chest=0.0, collar=None, collar_mat=None, stoop=0.0):
    HL, TL, PL = frames_of(ch, w)
    A = ch.A
    pts = [TL(-4.4, -14.2), TL(1.4, -14.6), TL(3.8 + chest * 0.5, -12.6), TL(4.4 + chest + bust, -9.0),
           TL(4.0 + belly + bust * 0.3, -5.2), TL(3.8 + belly, -1.4), TL(4.0, 0.6), TL(-4.3, 0.6), TL(-4.8, -4.4),
           TL(-5.1 - chest * 0.4, -9.6)]
    A('torso', 'poly', mat, z, pts=pts, bevel=2.6 * ch.s)
    A('pelvis', 'poly', mat, z - 1, pts=[PL(-4.4, -3.0), PL(4.0, -3.0), PL(4.2, 2.4), PL(-4.4, 2.6)], bevel=1.8 * ch.s)
    if collar:
        cm = collar_mat or mat
        if collar == 'round':
            A('torso', 'poly', cm, z + 0.4, pts=[TL(-3.2, -14.8), TL(1.8, -15.0), TL(2.8, -13.6), TL(0.8, -12.8),
                                                 TL(-2.6, -13.0)], bevel=0.8, line=False, group='collar')
        elif collar == 'high':
            A('torso', 'poly', cm, 30.2, pts=[TL(-3.0, -16.2), TL(1.8, -16.4), TL(2.6, -14.0), TL(-3.2, -13.6)],
              bevel=0.8, group='collar')
        elif collar == 'v':
            A('torso', 'poly', cm, z + 0.4, pts=[TL(0.6, -14.6), TL(2.6, -13.8), TL(3.4, -11.0), TL(2.4, -11.2)],
              bevel=0.6, line=False, group='collar')


def add_belt(ch, mat='leather', z=28.6, y=0.0, buckle='gold', wid=1.0, w=1.0):
    _, TL, PL = frames_of(ch, w)
    ch.A('pelvis', 'poly', mat, z, pts=[PL(-4.6, -2.4 + y - wid), PL(4.4, -2.4 + y - wid), PL(4.6, -1.8 + y + wid * 0.4),
                                        PL(-4.6, -1.8 + y + wid * 0.4)], bevel=0.8, group='belt')
    if buckle:
        ch.A('pelvis', 'ellipse', buckle, z + 0.2, c=PL(3.6, -2.2 + y), rx=0.9 * ch.s, ry=0.9 * ch.s, group='belt',
             line=False)


def add_arm(ch, side, sleeve, hand_mat='skin', r=(2.05, 1.8, 1.5), cuff=None, cuff_mat=None, z=None,
            shoulder=1.0, bell=0.0, bare_fore=False, fore_mat=None, glove=None, ring=False, hand_scale=1.0):
    """upper arm + forearm + 5 hand variants.  bell: wide sleeve opening (robes)."""
    j, s = ch.j, ch.s
    A = ch.A
    far = side == 'B'
    z = z if z is not None else (8.0 if far else 40.0)
    dim = 0.24 if far else 0.0
    sh, el, wr = j['sh' + side], j['el' + side], j['wr' + side]
    arm, fore, hand = 'arm' + side, 'fore' + side, 'hand' + side
    if shoulder:
        A(arm, 'ellipse', sleeve, z + 0.3, c=(sh[0] - 0.1 * s, sh[1] + 0.3 * s), rx=2.3 * s * shoulder, ry=2.2 * s * shoulder, dim=dim)
    A(arm, 'capsule', sleeve, z, p0=sh, p1=el, r0=r[0] * s, r1=r[1] * s, dim=dim)
    fm = fore_mat or (hand_mat if bare_fore else sleeve)
    A(fore, 'ellipse', fm, z + 0.2, c=el, rx=r[1] * s, ry=r[1] * s, dim=dim)
    A(fore, 'capsule', fm, z, p0=el, p1=wr, r0=r[1] * s * (1.06 if bare_fore else 1.0), r1=r[2] * s, dim=dim)
    if bell:
        # sleeve opening hanging below the forearm
        A(fore, 'poly', sleeve, z + 0.3, pts=[(el[0] - 1.6 * s, el[1] + 1.0 * s), (el[0] + 1.6 * s, el[1] + 1.0 * s),
                                              (wr[0] + (1.8 + bell) * s, wr[1] - 0.2 * s), (wr[0] + (1.2 + bell) * s, wr[1] + 1.3 * s),
                                              (wr[0] - (1.6 + bell) * s, wr[1] + 1.6 * s), (wr[0] - (2.0 + bell * 0.6) * s, wr[1] - 0.6 * s)],
          bevel=1.2 * s, dim=dim)
    if cuff:
        cm = cuff_mat or cuff
        A(fore, 'capsule', cm, z + 0.4, p0=lerp2(el, wr, 0.78), p1=lerp2(el, wr, 0.92), r0=(r[2] + 0.35) * s,
          dim=dim, line=False)
    hm = glove or hand_mat
    hc = (wr[0] + 0.1 * s, wr[1] + 1.0 * s)
    hz = z + 1.8
    q = s * hand_scale
    A(hand, 'ellipse', hm, hz, c=hc, rx=1.35 * q, ry=1.65 * q, dim=dim, group=hand + '_rel')
    A(hand, 'ellipse', hm, hz, c=(hc[0], hc[1] - 0.1 * q), rx=1.5 * q, ry=1.45 * q, dim=dim, group=hand + '_fist')
    A(hand, 'ellipse', hm, hz, c=(hc[0], hc[1] + 0.9 * q), rx=1.25 * q, ry=2.35 * q, dim=dim, group=hand + '_open')
    A(hand, 'capsule', hm, hz + 0.1, p0=(hc[0] + 1.0 * q, hc[1] - 0.6 * q), p1=(hc[0] + 1.6 * q, hc[1] - 0.2 * q),
      r0=0.55 * q, dim=dim, group=hand + '_open', line=False)
    A(hand, 'ellipse', hm, hz, c=hc, rx=1.4 * q, ry=1.45 * q, dim=dim, group=hand + '_point')
    A(hand, 'capsule', hm, hz + 0.1, p0=hc, p1=(hc[0] + 0.1 * q, hc[1] + 3.2 * q), r0=0.55 * q, dim=dim,
      group=hand + '_point', line=False)
    A(hand, 'ellipse', hm, hz, c=(hc[0], hc[1] - 0.1 * q), rx=1.45 * q, ry=1.5 * q, dim=dim, group=hand + '_grip')
    if ring:
        ch.decal(hand, (hc[0] + 0.6 * q, hc[1] + 0.4 * q), '#ffe27a', [hm], 'grp:%s_rel' % hand)
        ch.decal(hand, (hc[0] + 0.7 * q, hc[1] + 0.2 * q), '#ffe27a', [hm], 'grp:%s_fist' % hand)
        ch.decal(hand, (hc[0] + 0.6 * q, hc[1] + 0.9 * q), '#ffe27a', [hm], 'grp:%s_open' % hand)
        ch.decal(hand, (hc[0] + 0.7 * q, hc[1] + 0.2 * q), '#ffe27a', [hm], 'grp:%s_grip' % hand)


def add_leg(ch, side, mat, r=(2.6, 2.15, 1.7), boot=None, boot_top=0.5, shoe='leather', toe=4.0, z=None,
            bare=False, wrap=None):
    j, s = ch.j, ch.s
    A = ch.A
    far = side == 'B'
    z = z if z is not None else (10.0 if far else 24.0)
    dim = 0.24 if far else 0.0
    hp, kn, an = j['hip' + side], j['kn' + side], j['an' + side]
    leg, shin, foot = 'leg' + side, 'shin' + side, 'foot' + side
    A(leg, 'capsule', mat, z, p0=hp, p1=kn, r0=r[0] * s, r1=r[1] * s, dim=dim)
    A(shin, 'ellipse', mat, z + 0.3, c=(kn[0] + 0.3 * s, kn[1]), rx=r[1] * s, ry=r[1] * s, dim=dim)
    A(shin, 'capsule', mat, z, p0=kn, p1=(an[0], an[1] - 0.3 * s), r0=r[1] * s, r1=r[2] * s, dim=dim)
    if boot:
        b0 = lerp2(kn, an, boot_top)
        A(shin, 'capsule', boot, z + 0.2, p0=b0, p1=(an[0], an[1] - 0.2 * s), r0=(r[1] * 0.5 + r[2] * 0.5 + 0.25) * s,
          r1=(r[2] + 0.3) * s, dim=dim)
        A(shin, 'capsule', boot, z + 0.25, p0=(b0[0] - 0.1 * s, b0[1]), p1=(b0[0] + 0.1 * s, b0[1] + 0.6 * s),
          r0=(r[1] * 0.5 + r[2] * 0.5 + 0.55) * s, dim=dim, line=False)
    if wrap:
        A(shin, 'capsule', wrap, z + 0.2, p0=lerp2(kn, an, 0.62), p1=(an[0], an[1] - 0.2 * s), r0=(r[2] + 0.35) * s,
          dim=dim, line=False)
    ax, ay = an
    fm = mat if bare else (boot or shoe)
    pts = [(ax - 1.9 * s, ay - 0.9 * s), (ax + 1.2 * s, ay - 0.9 * s), (ax + (toe - 0.4) * s, ay + 1.2 * s),
           (ax + toe * s, 0.0), (ax - 2.1 * s, 0.0)]
    A(foot, 'poly', fm, z + 0.5, pts=pts, bevel=1.2 * s, dim=dim)


def add_feet_only(ch, mat='leather', toe=4.0):
    """shoes under a floor-length robe (legs hidden)"""
    j, s = ch.j, ch.s
    for side in 'BF':
        far = side == 'B'
        z = 10.0 if far else 24.0
        ax, ay = j['an' + side]
        pts = [(ax - 1.9 * s, ay - 0.9 * s), (ax + 1.2 * s, ay - 0.9 * s), (ax + (toe - 0.4) * s, ay + 1.2 * s),
               (ax + toe * s, 0.0), (ax - 2.1 * s, 0.0)]
        ch.A('foot' + side, 'poly', mat, z + 0.5, pts=pts, bevel=1.2 * s, dim=0.24 if far else 0.0)


# ================================================================ cloth pieces
def mantle_chain(j, s, name='mantle', top=(-2.4, -36.2), bottom_y=-1.6, n=4, back=3.4, parent='torso', **kw):
    """chain points from the upper back down to bottom_y, drifting slightly back"""
    x0, y0 = top[0] * s, top[1] * s
    y1 = bottom_y * s
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 - back * s * (1 - (1 - t) ** 1.6), y0 + (y1 - y0) * t))
    return Chain(name, parent, pts, **kw)


def add_chain_cloth(ch, c, mat, z=1.0, back=(3.6, 6.4), front=(2.0, 3.4), dim=0.1, hem=None, hem_w=1.6,
                    rag=0.0, bevel=2.0, group=None, spots=None, alt_hem=False):
    """cloth on a chain: one poly per segment (widths lerp top->bottom).  The last segment is in group
    <name>_end (hide it when the cloth would pile on the floor, e.g. seated); alt_hem adds a hem on the
    segment above in group <name>_hem2 (hidden unless '_show')."""
    s = ch.s
    g = group or c.name
    n = c.n

    def wid(t):
        return ((back[0] + (back[1] - back[0]) * t) * s, (front[0] + (front[1] - front[0]) * t) * s)
    xs = [p[0] for p in c.pts]
    span = ((min(xs) - back[1] * s * 0.9, c.pts[0][1]), (max(xs) + front[1] * s * 1.3, c.pts[-1][1]))
    for k in range(n):
        p0, p1 = c.pts[k], c.pts[k + 1]
        b0, f0 = wid(k / n)
        b1, f1 = wid((k + 1) / n)
        ov = 1.2 * s
        last = k == n - 1
        if last and rag:
            m = 6
            bot = []
            for i in range(m + 1):
                u = i / m
                x = p1[0] + f1 - (f1 + b1) * u
                y = p1[1] + (rag * s if i % 2 else -rag * 0.4 * s)
                bot.append((x, y))
            pts = [(p0[0] - b0, p0[1] - ov), (p0[0] + f0, p0[1] - ov)] + bot
        else:
            pts = [(p0[0] - b0, p0[1] - ov), (p0[0] + f0, p0[1] - ov), (p1[0] + f1, p1[1] + (0 if last else ov)),
                   (p1[0] - b1, p1[1] + (0 if last else ov))]
        ch.A('%s%d' % (c.name, k), 'poly', mat, z + 0.01 * k, pts=pts, bevel=bevel * s, normal='cylx',
             span=span, group=(g + '_end') if last else g, dim=dim, line=not last)
    if hem:
        for k, grp in ((n - 1, g + '_end'), (n - 2, g + '_hem2')):
            if grp.endswith('_hem2') and not alt_hem:
                continue
            p1 = c.pts[k + 1]
            b1, f1 = wid((k + 1) / n)
            ch.A('%s%d' % (c.name, k), 'poly', hem, z + 0.1, pts=[(p1[0] - b1, p1[1] - hem_w * s), (p1[0] + f1, p1[1] - hem_w * s),
                                                                 (p1[0] + f1, p1[1]), (p1[0] - b1, p1[1])],
                 bevel=0.8, group=grp, dim=dim * 0.5, line=False)
            if spots:
                for i in range(int((b1 + f1) / (2.6 * s))):
                    x = p1[0] + f1 - 1.6 * s - i * 2.6 * s
                    ch.decal('%s%d' % (c.name, k), (x, p1[1] - hem_w * s * 0.5), spots, [hem], 'grp:' + grp)
        if alt_hem:
            ch.hidden.add(g + '_hem2')


def add_ermine_collar(ch, z=43.0, w=1.0, low=0.0):
    _, TL, _ = frames_of(ch, w)
    pts = [TL(-5.8, -15.4), TL(-2.0, -16.2), TL(1.8, -15.8), TL(4.4, -14.2), TL(5.0, -12.2 + low), TL(3.6, -10.6 + low),
           TL(1.0, -10.2 + low), TL(-2.2, -10.4 + low), TL(-5.0, -11.0 + low), TL(-6.4, -12.6)]
    ch.A('torso', 'poly', 'ermine', z, pts=pts, bevel=1.8 * ch.s, group='collar')
    for (x, y) in ((-3.6, -12.0), (-0.6, -11.4), (2.6, -11.6), (-1.8, -14.0), (1.4, -13.8)):
        ch.decal('torso', TL(x, y + low * 0.7), '#17121a', ['ermine'], None)


# ================================================================ animation library
PLANT = {'F': (0.0, 0.0, 0.0), 'B': (0.0, 0.0, 0.0)}


def pz(base, **kw):
    p = P(base, **kw)
    if '_feet' not in p and 'legF' not in p:
        p['_feet'] = dict(PLANT)
    return p


def add_d(base, **kw):
    """pose = base + deltas (added to the base values)"""
    p = dict(base)
    for k, v in kw.items():
        k2 = k.replace('_', '!') if k.endswith('_') else k
        if k2.startswith('_') or k2 in ('root', 'scale', 'z'):
            p[k2] = v
        else:
            p[k2] = p.get(k2, 0.0) + v
    if '_feet' not in p and 'legF' not in p:
        p['_feet'] = dict(PLANT)
    return p


def idle(base, durs=(18, 12, 18, 12), amp=1.0, arm=1.0, extra=None, blink=True):
    """breathing loop (torso stretch + shoulders); with blink: two breaths and one 5-tick blink (~2 s loop)"""
    a = _idle(base, durs, amp, arm, extra)
    if blink and base.get('_eyes', 'open') == 'open':
        fr = a['frames'] + [(d, dict(p)) for d, p in a['frames']]
        d, p = fr[-1]
        fr[-1] = (d - 5, p)
        fr.append((5, P(p, _eyes='closed')))
        a['frames'] = fr
    return a


def _idle(base, durs, amp, arm, extra):
    fr = []
    for i, k in enumerate((0.0, 0.5, 1.0, 0.5)):
        p = dict(base)
        sc = dict(base.get('scale', {}))
        a = sc.get('torso', (1.0, 1.0))
        sc['torso'] = (a[0], a[1] + 0.045 * k * amp)
        p['scale'] = sc
        p['armF'] = base.get('armF', 0.0) - 1.5 * k * arm
        p['armB'] = base.get('armB', 0.0) - 1.5 * k * arm
        p['foreF'] = base.get('foreF', 0.0) - 1.0 * k * arm
        p['head'] = base.get('head', 0.0) - 1.2 * k * amp
        if extra:
            for kk, v in extra.items():
                p[kk] = p.get(kk, 0.0) + v * k
        if '_feet' not in p and 'legF' not in p:
            p['_feet'] = dict(PLANT)
        fr.append((durs[i], p))
    return dict(loop=True, frames=fr)


def walk_cycle(ch, base, v=0.45, d=8, lift=2.0, arm=12.0, fore=10.0, lean=2.0, n=8, heel=1.2, armB=None,
               arms=True, bob=0.0, head=0.0, stride=1.0):
    j, s = ch.j, ch.s
    T = d * n
    S = v * T * 0.5 * stride
    Lsum = {}
    for sd in 'FB':
        hp, kn, an = j['hip' + sd], j['kn' + sd], j['an' + sd]
        Lsum[sd] = math.hypot(kn[0] - hp[0], kn[1] - hp[1]) + math.hypot(an[0] - kn[0], an[1] - kn[1])
    fr = []
    for i in range(n):
        ph = i / n
        fe = {}
        for sd, off in (('F', 0.0), ('B', 0.5)):
            p = (ph + off) % 1.0
            if p < 0.5:
                u = p / 0.5
                x = S / 2 - S * u; y = 0.0; a = -4.0 if u < 0.13 else 0.0
                if u > 0.7:
                    k = (u - 0.7) / 0.3
                    y = -heel * k * s; a = 24 * k
            else:
                u = (p - 0.5) / 0.5
                x = -S / 2 + S * ease(u)
                y = -lift * s * math.sin(math.pi * u) - heel * s * max(0.0, 1 - u * 3) * 0.8
                a = 20 * max(0.0, 1 - u * 1.6) - 6 * u
            fe[sd] = (x, y, a)
        ry = 0.0
        for sd in 'FB':
            an, hp = j['an' + sd], j['hip' + sd]
            tx, ty = an[0] + fe[sd][0], an[1] + fe[sd][1]
            dx = tx - hp[0]
            Lm = 0.992 * Lsum[sd]
            need = (ty - hp[1]) - math.sqrt(max(Lm * Lm - dx * dx, 0.0))
            ry = max(ry, need)
        ry += bob * s * (0.5 - 0.5 * math.cos(4 * math.pi * ph))
        p = dict(base)
        r0 = base.get('root', (0, 0))
        p['root'] = (r0[0], r0[1] + ry)
        p['_feet'] = fe
        c = math.cos(2 * math.pi * ph)
        if arms:
            p['armF'] = base.get('armF', 0.0) + arm * c
            p['foreF'] = base.get('foreF', 0.0) - fore * max(0.0, -c)
            ab = arm if armB is None else armB
            p['armB'] = base.get('armB', 0.0) - ab * c
            p['foreB'] = base.get('foreB', 0.0) - fore * max(0.0, c)
        p['torso'] = base.get('torso', 0.0) + lean + 0.8 * math.cos(4 * math.pi * ph)
        p['head'] = base.get('head', 0.0) - 0.6 * math.cos(4 * math.pi * ph) + head
        fr.append((d, p))
    return dict(loop=True, vel=(v, 0), frames=fr)


def talk_cycle(base, keys, durs, mouth=None):
    """keys: list of delta dicts applied on top of base; mouth: list of bools"""
    fr = []
    for i, kd in enumerate(keys):
        p = add_d(base, **kd)
        if mouth:
            p['_mouth'] = mouth[i % len(mouth)]
        fr.append((durs[i % len(durs)], p))
    return dict(loop=True, frames=fr)


def seq(base, keys, durs, loop=False, **kw):
    fr = []
    for i, kd in enumerate(keys):
        fr.append((durs[i], add_d(base, **kd)))
    a = dict(loop=loop, frames=fr)
    a.update(kw)
    return a


# ================================================================ characters
SHEETS = {}


def sheet(key, box=None):
    def deco(fn):
        SHEETS[key] = {'build': fn, 'anims': fn.anims if hasattr(fn, 'anims') else None}
        if box:
            SHEETS[key]['box'] = box
        return fn
    return deco


def register(key, build, anims, box=None):
    SHEETS[key] = {'build': build, 'anims': anims}
    if box:
        SHEETS[key]['box'] = box


# ---------------------------------------------------------------- royals
def royal_mantle(ch, c):
    add_chain_cloth(ch, c, 'royal', z=1.0, back=(4.4, 9.6), front=(2.6, 3.4), hem='ermine', hem_w=1.9,
                    spots='#17121a', dim=0.06, alt_hem=True)


def build_alder():
    s = 0.99
    j = make_joints(s=s)
    mant = mantle_chain(j, s, top=(-2.6, -35.8), bottom_y=-1.0, n=4, back=4.2, damp=0.82, grav=0.28, drag=0.028,
                        flutter=0.45, stiff=0.3, lim=82)
    ch = NPC('npc_alder', j, mats_npc(), s=s, hs=1.06, chains=[mant], skin='skin_old')
    royal_mantle(ch, mant)
    add_leg(ch, 'B', 'royal', shoe='gold', toe=4.2)
    add_leg(ch, 'F', 'royal', shoe='gold', toe=4.2)
    ch.robes.append(Robe('linen', z=26.0, length=1.93, rt=3.2, rs=2.5, flare=0.7, trim='gold', trim_w=1.3,
                         fold='linen', waist=(-4.6, 4.3)))
    add_torso(ch, 'linen', w=1.04, belly=0.4)
    _, TL, _ = frames_of(ch, 1.04)
    ch.A('torso', 'capsule', 'gold', 20.5, p0=TL(3.0, -12.0), p1=TL(3.4, -1.0), r0=0.55, flat_shade=3, line=False)
    add_belt(ch, 'royal', z=28.6, buckle='gold', wid=1.2)
    add_arm(ch, 'B', 'royal', hand_mat='skin_old', cuff='gold', bell=0.7)
    add_arm(ch, 'F', 'royal', hand_mat='skin_old', cuff='gold', bell=0.7, ring=True)
    add_head(ch, skin='skin_old', hair='h_white', style='royal', beard='long', brow='#fffbe9', beard_z=44.0)
    add_crown(ch, z=35.0)
    add_ermine_collar(ch, z=43.0, w=1.05)
    ch.meta['look'] = 'King Alder: white-blond hair and long beard, gold crown, royal-blue mantle with ermine, cream robe'
    return ch


def alder_base():
    return pz({}, torso=7.0, head=-3.0, armF=-12.0, foreF=-40.0, armB=6.0, foreB=-24.0, root=(0, 0.2))


def king_anims(ch, base, stoop=1.0, walk_v=0.4):
    A = {}
    A['idle'] = idle(base, durs=(20, 14, 20, 14))
    A['walk'] = walk_cycle(ch, base, v=walk_v, d=8, lift=1.6, arm=7.0, fore=6.0, lean=1.0)
    A['walk']['note'] = 'speed %.2f px/tick' % walk_v
    A['talk'] = talk_cycle(base, [
        {}, dict(armF=-14, foreF=-26, _hF='open'), dict(armF=-22, foreF=-34, head=-2, _hF='open'),
        dict(armF=-12, foreF=-16, head=1), dict(armF=-20, foreF=-30, head=-1, _hF='open'), dict(armF=-6, foreF=-8)],
        durs=(10, 10, 14, 10, 12, 10), mouth=[True, False, True, True, False, True])
    up = dict(armF=-118, foreF=-34, handF=-12, _hF='open', head=-6, torso=-3 * stoop)
    A['raise_hand'] = dict(loop=False, frames=[
        (6, add_d(base)),
        (8, add_d(base, armF=8, foreF=-6, head=2)),
        (6, pz(base, armF=-70, foreF=-50, _hF='open', head=base.get('head', 0) - 2)),
        (10, pz(base, **up)),
        (40, pz(base, **dict(up, armF=-116, head=-5))),
    ])
    sit = pz(base, root=(-1.0, 10.2), torso=base.get('torso', 0) - 4, _feet={'F': (9.4, 0.0, 0.0), 'B': (7.6, 0.0, 0.0)},
             _hands={'F': (7.0, -15.4), 'B': (5.4, -15.8)})
    sit['_hide'] = ['mantle_end']
    sit['_show'] = ['mantle_hem2']
    A['sit'] = idle(sit, durs=(22, 16, 22, 16), arm=0.0)
    zf = {'armF': 6, 'foreF': 6, 'handF': 6}
    hd = base.get('head', 0)
    A['grip'] = dict(loop=False, frames=[
        (12, add_d(base)),
        (10, pz(base, _hands={'F': (10.0, -30.0, 1, -140)}, _hF='open', head=hd + 1, z=zf)),
        (18, pz(base, _hands={'F': (13.6, -36.6, 1, -168)}, _hF='open', head=hd + 1, z=zf)),
        (16, pz(base, _hands={'F': (13.6, -36.6, 1, -168)}, _hF='grip', head=hd + 2, z=zf)),
        (12, pz(base, _hands={'F': (13.2, -36.2, 1, -170)}, _hF='fist', head=hd + 3, z=zf)),
        (60, pz(base, _hands={'F': (12.4, -35.6, 1, -172)}, _hF='fist', head=hd + 7, torso=base.get('torso', 0) + 1, z=zf)),
    ])
    return A


register('npc_alder', build_alder, lambda ch: king_anims(ch, alder_base(), walk_v=0.32))


def build_elian(king=False):
    s = 1.0
    j = make_joints(s=s, w=0.96)
    chains = []
    if king:
        mant = mantle_chain(j, s, top=(-2.6, -35.8), bottom_y=-1.0, n=4, back=4.2, damp=0.82, grav=0.28, drag=0.028,
                            flutter=0.45, stiff=0.3, lim=82)
        chains.append(mant)
    else:
        cape = mantle_chain(j, s, name='cape', top=(-2.6, -36.0), bottom_y=-21.5, n=2, back=1.6, damp=0.84,
                            grav=0.24, drag=0.04, flutter=0.8, stiff=0.15)
        chains.append(cape)
    ch = NPC('npc_elian_king' if king else 'npc_elian', j, mats_npc(), s=s, hs=1.04, chains=chains, skin='skin')
    if king:
        royal_mantle(ch, chains[0])
    else:
        add_chain_cloth(ch, chains[0], 'royal', z=1.0, back=(3.8, 5.6), front=(2.6, 3.0), hem='gold', hem_w=1.0, dim=0.05)
    add_leg(ch, 'B', 'linen', boot='leather', boot_top=0.42, r=(2.45, 2.0, 1.6))
    add_leg(ch, 'F', 'linen', boot='leather', boot_top=0.42, r=(2.45, 2.0, 1.6))
    ch.robes.append(Robe('royal', z=26.0, length=0.42, rt=3.0, flare=0.9, trim='gold', trim_w=1.0, waist=(-4.4, 4.2)))
    add_torso(ch, 'royal', w=0.97, chest=0.2, collar='high', collar_mat='linen')
    _, TL, _ = frames_of(ch, 0.97)
    ch.A('torso', 'capsule', 'gold', 20.5, p0=TL(3.4, -12.6), p1=TL(3.8, -1.2), r0=0.5, flat_shade=3, line=False)
    for y in (-10.4, -7.4, -4.4):
        ch.decal('torso', TL(3.3, y), '#fff2b5', ['royal', 'gold'], None)
    add_belt(ch, 'leather', z=28.6, buckle='gold', wid=0.9)
    add_arm(ch, 'B', 'linen', cuff='royal', r=(2.0, 1.75, 1.45))
    add_arm(ch, 'F', 'linen', cuff='royal', r=(2.0, 1.75, 1.45), ring=king)
    add_head(ch, skin='skin', hair='h_ash', style='swept', brow='#8c6f48')
    if king:
        add_crown(ch, z=35.0)
        add_ermine_collar(ch, z=43.0, w=1.0)
        ch.meta['look'] = 'Elian as the cycle-2 king: young face, ash-blond, Alder\'s crown + royal mantle, blue doublet'
    else:
        add_circlet(ch, z=35.0)
        ch.meta['look'] = 'Prince Elian: ash-blond swept hair, gold circlet, royal-blue doublet, cream sleeves/hose, short blue cape'
    return ch


def elian_base():
    return pz({}, torso=-1.0, head=-2.0, armF=-6.0, foreF=-18.0, armB=5.0, foreB=-14.0)


def elian_anims(ch):
    b = elian_base()
    A = {}
    A['idle'] = idle(b, durs=(16, 12, 16, 12))
    A['walk'] = walk_cycle(ch, b, v=0.45, d=7, lift=2.2, arm=14.0, fore=12.0, lean=2.0)
    A['talk'] = talk_cycle(b, [
        {}, dict(armF=-24, foreF=-34, _hF='open', head=-1), dict(armF=-30, foreF=-44, _hF='open', head=-3),
        dict(armF=-10, foreF=-12, head=1, armB=-20, foreB=-30, z={'foreB': 14, 'handB': 14}),
        dict(armF=-26, foreF=-40, _hF='open', head=-2), dict(armF=-14, foreF=-20)],
        durs=(8, 8, 10, 10, 9, 9), mouth=[True, False, True, False, True, False])
    A['bow'] = dict(loop=False, frames=[
        (6, add_d(b)),
        (8, add_d(b, torso=12, head=8, armF=6, foreF=-10, armB=-2)),
        (24, add_d(b, torso=24, head=14, armF=10, foreF=-18, armB=-4, foreB=-10, root=(-0.5, 0.4))),
        (8, add_d(b, torso=10, head=6, armF=4, foreF=-10)),
        (14, add_d(b)),
    ])
    A['stumble'] = dict(loop=False, frames=[
        (6, pz(b, _feet={'F': (3.0, 0, 0), 'B': (-3.0, 0, 6)}, torso=2)),
        (5, pz(b, _feet={'F': (5.0, -2.0, 24), 'B': (-3.5, 0, 0)}, torso=16, head=-8, armF=-50, foreF=-24,
               armB=-44, foreB=-30, root=(0.5, 0.6))),
        (6, pz(b, _feet={'F': (8.0, 0, 0), 'B': (-4.0, -1.0, 18)}, torso=27, head=-12, armF=-96, foreF=-16, _hF='open',
               armB=-76, foreB=-20, root=(2.0, 2.6))),
        (8, pz(b, _feet={'F': (7.0, 0, 0), 'B': (-4.0, 0, 0)}, torso=13, head=-4, armF=-48, foreF=-30, _hF='open',
               armB=36, foreB=-10, root=(1.5, 1.8))),
        (16, pz(b, _feet={'F': (3.5, 0, 0), 'B': (-2.5, 0, 0)}, torso=3, head=6, armF=-10, foreF=-30,
                _hands={'B': (-2.2, -43.0, -1)}, _hB='open', root=(0.6, 0.3))),
        (14, add_d(b)),
    ])
    return A


def elian_king_anims(ch):
    base = pz({}, torso=1.0, head=-1.5, armF=-12.0, foreF=-40.0, armB=6.0, foreB=-24.0)
    return king_anims(ch, base, stoop=0.5, walk_v=0.36)


register('npc_elian', build_elian, elian_anims)
register('npc_elian_king', lambda: build_elian(True), elian_king_anims)


# ---------------------------------------------------------------- Iris (healer)
def add_satchel(ch, strap='leather', bag='hide', z=29.0, w=1.0):
    _, TL, PL = frames_of(ch, w)
    # strap across the chest (near shoulder -> far hip), bag at the back hip
    ch.A('torso', 'capsule', strap, 30.0, p0=TL(1.8, -13.6), p1=TL(-3.2, -1.0), r0=0.5 * ch.s, line=False, group='strap')
    ch.A('pelvis', 'poly', bag, 29.2, pts=[PL(-6.6, -3.6), PL(-2.6, -3.8), PL(-2.4, 1.8), PL(-3.4, 2.6), PL(-6.2, 2.4),
                                           PL(-7.0, 0.6)], bevel=1.4 * ch.s, group='bag')
    ch.A('pelvis', 'poly', bag, 29.3, pts=[PL(-6.8, -3.8), PL(-2.4, -4.0), PL(-2.4, -1.6), PL(-6.9, -1.2)],
         bevel=0.8 * ch.s, group='bag', flat_shade=2)
    ch.decal('pelvis', PL(-4.6, -1.8), '#e6c065', [bag], None)


def build_iris(old=False):
    s = 0.93
    j = make_joints(s=s, w=0.98)
    tail = Chain('tail', 'head', [(j['neck'][0] - 3.4 * s, j['neck'][1] - 6.6 * s), (j['neck'][0] - 4.4 * s, j['neck'][1] - 3.6 * s),
                                  (j['neck'][0] - 4.6 * s, j['neck'][1] - 0.4 * s)],
                 damp=0.8, grav=0.25, drag=0.06, flutter=0.6, stiff=0.35, lim=80)
    chains = [] if old else [tail]
    ch = NPC('npc_iris_old' if old else 'npc_iris', j, mats_npc(), s=s, hs=1.04, chains=chains,
             skin='skin_old' if old else 'skin_f')
    sk = 'skin_old' if old else 'skin_f'
    hair = 'h_grey' if old else 'h_chest'
    ch.apron_k = 0.4
    add_leg(ch, 'B', 'healer', r=(2.3, 1.9, 1.5), shoe='leather', toe=3.6)
    add_leg(ch, 'F', 'healer', r=(2.3, 1.9, 1.5), shoe='leather', toe=3.6)
    ch.robes.append(Robe('healer', z=26.0, length=1.9, rt=3.0, rs=2.4, flare=0.8, fold='healer', waist=(-4.2, 4.0)))
    add_torso(ch, 'healer', w=0.97, bust=0.5 if not old else 0.2, belly=0.3 if old else 0.0, collar='round', collar_mat='linen')
    # blue apron: bib + skirt panel on the 'tabard' bone (follows the forward thigh)
    _, TL, PL = frames_of(ch, 0.97)
    ch.A('torso', 'poly', 'woad', 27.6, pts=[TL(2.6, -11.6), TL(4.1, -11.2), TL(4.9, -6.0), TL(4.5, 0.8), TL(2.2, 0.8),
                                             TL(2.0, -6.0)], bevel=1.0 * s, group='apron')
    hx, hy = j['hip'][0] + 1.0 * s, j['waist'][1]
    ch.A('tabard', 'poly', 'woad', 27.8, pts=[(hx - 0.4 * s, hy - 0.6 * s), (hx + 3.6 * s, hy - 0.6 * s), (hx + 4.6 * s, hy + 9.0 * s),
                                             (hx + 4.6 * s, hy + 15.5 * s), (hx + 0.2 * s, hy + 16.0 * s), (hx - 0.8 * s, hy + 8.0 * s)],
         bevel=1.4 * s, group='apron')
    ch.A('torso', 'capsule', 'woad', 27.7, p0=TL(2.8, -11.4), p1=TL(0.6, -14.4), r0=0.45 * s, group='apron', line=False)
    add_belt(ch, 'linen', z=28.7, buckle=None, wid=0.7)
    add_satchel(ch)
    add_arm(ch, 'B', 'healer', hand_mat=sk, r=(1.85, 1.6, 1.35), cuff='linen')
    add_arm(ch, 'F', 'healer', hand_mat=sk, r=(1.85, 1.6, 1.35), cuff='linen')
    add_head(ch, skin=sk, hair=hair, style='tied', brow=None, nose=0.8, jaw=0.9)
    HL, _, _ = frames_of(ch)
    if old:
        ch.A('head', 'ellipse', hair, 32.6, c=HL(-3.6, -6.0), rx=1.9 * ch.hs, ry=1.8 * ch.hs, group='hair')
        ch.decal('head', HL(-2.0, -7.4), '#5a5251', [hair], None)
        ch.decal('head', HL(0.4, -8.2), '#5f3d2c', [hair], None)
        ch.meta['look'] = 'Iris at 51: greying hair in a bun, grey-white healer robe, blue apron, satchel'
    else:
        for k in range(tail.n):
            p0, p1 = tail.pts[k], tail.pts[k + 1]
            ch.A('tail%d' % k, 'capsule', hair, 2.0 + 0.1 * k, p0=p0, p1=p1, r0=(1.35 - 0.3 * k) * s, r1=(1.05 - 0.3 * k) * s,
                 group='tail')
        ch.A('head', 'ellipse', 'woad', 32.8, c=HL(-3.2, -6.2), rx=0.8 * ch.hs, ry=0.9 * ch.hs, group='hair', line=False)
        ch.meta['look'] = 'Iris (21): dark chestnut hair tied back, grey-white healer robe, blue apron, satchel'
    return ch


def iris_anims(ch, old=False):
    b = pz({}, torso=3.0 if old else 1.0, head=1.0 if old else -1.0, armF=-14.0, foreF=-46.0, armB=-8.0, foreB=-40.0,
           z={'foreB': 14, 'handB': 14})
    A = {}
    A['idle'] = idle(b, durs=(18, 12, 18, 12))
    A['walk'] = walk_cycle(ch, pz(b, armF=-2.0, foreF=-20.0, armB=4.0, foreB=-16.0), v=0.42, d=7, lift=1.8,
                           arm=12.0, fore=10.0, lean=1.5)
    A['talk'] = talk_cycle(b, [
        {}, dict(armF=-10, foreF=-16, _hF='open'), dict(armF=-16, foreF=-22, head=-2, _hF='open'),
        dict(armF=-4, foreF=-4, head=1), dict(armF=-12, foreF=-20, _hF='open', head=-1), dict(armF=-2, foreF=-6)],
        durs=(9, 9, 12, 9, 11, 9), mouth=[True, False, True, False, True, False])
    # write: ledger held in the far hand at chest height, quill in the near hand
    wb = pz(b, head=b['head'] + 12, torso=b['torso'] + 3, _hands={'B': (6.2, -27.0), 'F': (7.4, -28.6)},
            z={'foreB': 21, 'handB': 21, 'propB': 21}, _show=['ledger', 'quill'])
    A['write'] = dict(loop=True, frames=[
        (10, wb), (10, P(wb, _hands={'B': (6.2, -27.0), 'F': (8.4, -28.2)})),
        (10, P(wb, _hands={'B': (6.2, -27.0), 'F': (7.6, -27.8)})), (10, P(wb, _hands={'B': (6.2, -27.0), 'F': (8.8, -28.8)}))])
    # tend: kneel on the back knee, hands forward and down over a patient
    tk = pz(b, root=(0.5, 8.6), torso=b['torso'] + 22, head=b['head'] + 10,
            _feet={'F': (5.0, 0, 0), 'B': (-5.4, -0.6, 62)},
            _hands={'F': (13.0, -12.0), 'B': (11.0, -11.0)}, z={'foreB': 14, 'handB': 14})
    A['tend'] = dict(loop=True, frames=[
        (16, tk), (12, P(tk, _hands={'F': (13.8, -11.2), 'B': (11.6, -10.6)})),
        (16, P(tk, _hands={'F': (14.0, -10.6), 'B': (11.2, -10.2)}, head=tk['head'] + 2)),
        (12, P(tk, _hands={'F': (13.4, -11.6), 'B': (11.0, -10.8)}))])
    return A


def add_ledger(ch, side='B', z=9.5, group='ledger', hidden=True):
    wr = ch.j['wr' + side]
    s = ch.s
    bone = 'propB' if side == 'B' else 'weapon'
    hx, hy = wr[0] + 0.1 * s, wr[1] + 1.0 * s
    ch.A(bone, 'poly', 'hide', z, pts=[(hx - 0.6 * s, hy - 3.6 * s), (hx + 4.8 * s, hy - 4.2 * s), (hx + 5.0 * s, hy + 0.6 * s),
                                       (hx - 0.4 * s, hy + 1.0 * s)], bevel=0.8, group=group)
    ch.A(bone, 'poly', 'paper', z + 0.1, pts=[(hx + 0.2 * s, hy - 3.6 * s), (hx + 4.4 * s, hy - 4.0 * s), (hx + 4.5 * s, hy - 2.8 * s),
                                              (hx + 0.2 * s, hy - 2.4 * s)], bevel=0.5, group=group, line=False)
    if hidden:
        ch.hidden.add(group)


def add_quill(ch, z=43.0, group='quill', hidden=True):
    wr = ch.j['wrF']
    s = ch.s
    hx, hy = wr[0] + 0.1 * s, wr[1] + 1.0 * s
    ch.A('weapon', 'capsule', 'paper', z, p0=(hx - 0.6 * s, hy + 0.4 * s), p1=(hx - 2.8 * s, hy - 3.6 * s), r0=0.5 * s,
         r1=0.7 * s, group=group, line=False)
    if hidden:
        ch.hidden.add(group)


def _iris(old):
    def b():
        ch = build_iris(old)
        add_ledger(ch, 'B')
        add_quill(ch)
        return ch
    return b


register('npc_iris', _iris(False), iris_anims)
register('npc_iris_old', _iris(True), lambda ch: iris_anims(ch, True))


# ---------------------------------------------------------------- Mare (blacksmith)
def add_hammer(ch, z=41.4, group='hammer', bone='weapon', side='F', hidden=False):
    wr = ch.j['wr' + side]
    s = ch.s
    hx, hy = wr[0] + 0.1 * s, wr[1] + 1.0 * s
    ch.A(bone, 'capsule', 'wood', z, p0=(hx, hy - 1.6 * s), p1=(hx, hy + 8.0 * s), r0=0.6 * s, group=group)
    ch.A(bone, 'poly', 'iron', z + 1.2, pts=[(hx - 1.8 * s, hy + 6.6 * s), (hx + 2.2 * s, hy + 6.6 * s), (hx + 2.4 * s, hy + 9.2 * s),
                                           (hx - 2.0 * s, hy + 9.2 * s)], bevel=0.8 * s, group=group)
    if hidden:
        ch.hidden.add(group)


def add_hilt(ch, z=43.0, group='hilt', hidden=True):
    """a sword hilt with a short broken blade, held upright in the near hand"""
    wr = ch.j['wrF']
    s = ch.s
    hx, hy = wr[0] + 0.1 * s, wr[1] + 1.0 * s
    ch.A('weapon', 'ellipse', 'oldgold', z, c=(hx, hy + 2.6 * s), rx=0.9 * s, ry=0.9 * s, group=group)
    ch.A('weapon', 'capsule', 'leather', z - 1.0, p0=(hx, hy + 2.0 * s), p1=(hx, hy - 1.8 * s), r0=0.6 * s, group=group)
    ch.A('weapon', 'capsule', 'oldgold', z + 0.1, p0=(hx - 2.4 * s, hy - 2.2 * s), p1=(hx + 2.4 * s, hy - 2.2 * s), r0=0.55 * s,
         group=group)
    ch.A('weapon', 'poly', 'blade', z, pts=[(hx - 0.9 * s, hy - 2.6 * s), (hx + 0.9 * s, hy - 2.6 * s), (hx + 0.8 * s, hy - 7.4 * s),
                                           (hx + 0.1 * s, hy - 8.2 * s), (hx - 0.8 * s, hy - 6.8 * s)], bevel=0.6 * s, group=group)
    if hidden:
        ch.hidden.add(group)


def build_mare(old=False):
    s = 1.0 if not old else 0.98
    w = 1.1 if not old else 0.98
    j = make_joints(s=s, w=w)
    ch = NPC('npc_mare_old' if old else 'npc_mare', j, mats_npc(), s=s, hs=1.05, skin='skin_old' if old else 'skin_tan')
    sk = 'skin_old' if old else 'skin_tan'
    add_leg(ch, 'B', 'slate', boot='hide', boot_top=0.45, r=(2.7, 2.25, 1.8))
    add_leg(ch, 'F', 'slate', boot='hide', boot_top=0.45, r=(2.7, 2.25, 1.8))
    add_torso(ch, 'linen', w=w * 1.02, chest=0.6 if not old else 0.0, belly=0.3 if old else 0.2, collar='v', collar_mat=sk)
    _, TL, PL = frames_of(ch, w * 1.02)
    # thick leather apron: bib + long panel to the knees
    ch.A('torso', 'poly', 'hide', 27.6, pts=[TL(2.0, -12.0), TL(4.2, -11.8), TL(5.2, -6.6), TL(5.0, 0.8), TL(1.8, 0.8),
                                             TL(1.6, -6.4)], bevel=1.0 * s, group='apron')
    ch.A('torso', 'capsule', 'leather', 27.7, p0=TL(2.6, -11.8), p1=TL(0.0, -14.4), r0=0.5 * s, group='apron', line=False)
    hx, hy = j['hip'][0] + 1.0 * s, j['waist'][1]
    ch.A('tabard', 'poly', 'hide', 27.8, pts=[(hx - 1.6 * s, hy - 0.8 * s), (hx + 4.0 * s, hy - 0.8 * s), (hx + 5.0 * s, hy + 9.0 * s),
                                             (hx + 4.8 * s, hy + 13.4 * s), (hx - 0.6 * s, hy + 13.8 * s), (hx - 2.0 * s, hy + 8.0 * s)],
         bevel=1.4 * s, group='apron')
    ch.A('tabard', 'capsule', 'hide', 27.9, p0=(hx + 0.2 * s, hy + 12.0 * s), p1=(hx + 4.0 * s, hy + 11.8 * s), r0=0.4 * s,
         flat_shade=1, group='apron', line=False)
    add_belt(ch, 'leather', z=28.6, buckle='iron', wid=1.0, w=w)
    r = (2.35, 2.15, 1.8) if not old else (2.05, 1.85, 1.55)
    add_arm(ch, 'B', 'linen', hand_mat=sk, r=r, bare_fore=True, hand_scale=1.1)
    add_arm(ch, 'F', 'linen', hand_mat=sk, r=r, bare_fore=True, hand_scale=1.1)
    for sd, z in (('B', 8.6), ('F', 40.6)):
        el, wr = j['el' + sd], j['wr' + sd]
        ch.A('fore' + sd, 'capsule', 'linen', z, p0=lerp2(el, wr, -0.05), p1=lerp2(el, wr, 0.16), r0=(r[1] + 0.5) * s,
             dim=0.24 if sd == 'B' else 0.0, line=False)
    if old:
        add_head(ch, skin=sk, hair='h_old', style='balding', beard='full', brow='#e3e2e1', jaw=1.0)
        ch.meta['look'] = 'Mare at 64: white full beard, balding, thinner, leather apron, rolled sleeves, hammer'
    else:
        add_head(ch, skin=sk, hair='h_black', style='crop', beard='short', brow='#252026', jaw=1.1)
        ch.meta['look'] = 'Mare (34): broad blacksmith, cropped black hair + short beard, leather apron, bare forearms, hammer'
    add_hammer(ch)
    add_hammer(ch, z=9.0, group='hammer_b', bone='propB', side='B', hidden=True)
    add_hilt(ch)
    # tongs in the far hand (only for the anvil loop)
    wr = j['wrB']
    hx2, hy2 = wr[0] + 0.1 * s, wr[1] + 1.0 * s
    ch.A('propB', 'capsule', 'iron', 9.2, p0=(hx2 - 1.0 * s, hy2), p1=(hx2 + 10.0 * s, hy2 + 0.6 * s), r0=0.5 * s, group='tongs')
    ch.A('propB', 'poly', 'iron', 9.3, pts=[(hx2 + 9.6 * s, hy2 - 0.4 * s), (hx2 + 13.8 * s, hy2 - 0.2 * s), (hx2 + 13.8 * s, hy2 + 1.2 * s),
                                           (hx2 + 9.6 * s, hy2 + 1.4 * s)], bevel=0.6, group='tongs')
    ch.hidden.add('tongs')
    return ch


def mare_anims(ch, old=False):
    st = 5.0 if old else 0.0
    b = pz({}, torso=1.0 + st, head=-1.0 - st * 0.6, armF=-4.0, foreF=-14.0, armB=4.0, foreB=-8.0,
           _feet={'F': (0.6, 0, 0), 'B': (-0.8, 0, 0)}, weapon_=-24.0)
    A = {}
    A['idle'] = idle(b, durs=(18, 12, 18, 12))
    wk = walk_cycle(ch, b, v=0.42 if old else 0.48, d=7, lift=2.0, arm=12.0, fore=10.0, lean=2.0 + st * 0.3)
    for i, (d, p) in enumerate(wk['frames']):
        p['weapon!'] = -20.0 + 10 * math.cos(2 * math.pi * i / 8)
    A['walk'] = wk
    A['talk'] = talk_cycle(b, [
        {}, dict(armB=-24, foreB=-34, _hB='open', z={'foreB': 30, 'handB': 30}),
        dict(armB=-30, foreB=-40, head=-2, _hB='open', z={'foreB': 30, 'handB': 30}),
        dict(armB=-12, foreB=-20, head=1, z={'foreB': 30, 'handB': 30}),
        dict(armB=-28, foreB=-44, _hB='open', z={'foreB': 30, 'handB': 30}), dict(armB=-6, foreB=-8)],
        durs=(9, 9, 12, 9, 11, 9), mouth=[True, False, True, False, True, False])
    # hammer: anvil in front (top ~ y -19 at x 14..22); far hand holds the work in tongs
    hb = pz(b, _show=['tongs'], _hands={'B': (5.0, -21.0)}, propB_=-4.0, z={'foreB': 30, 'handB': 30, 'propB': 30},
            _feet={'F': (2.0, 0, 0), 'B': (-3.0, 0, 0)})
    A['hammer'] = dict(loop=True, frames=[
        (10, P(hb, torso=-6 + st, head=4, _hands=dict(hb['_hands'], F=(1.0, -45.0)), weapon_=-160.0)),
        (5, P(hb, torso=-8 + st, head=5, _hands=dict(hb['_hands'], F=(-0.6, -47.0)), weapon_=-185.0)),
        (3, P(hb, torso=14 + st, head=10, _hands=dict(hb['_hands'], F=(11.0, -25.0)), weapon_=-86.0, root=(0.5, 1.0))),
        (8, P(hb, torso=10 + st, head=8, _hands=dict(hb['_hands'], F=(9.6, -29.0)), weapon_=-108.0, root=(0.3, 0.6))),
    ])
    ib = pz(b, _show=['hilt', 'hammer_b'], _hide=['hammer'], propB_=70.0)
    A['inspect'] = dict(loop=False, frames=[
        (8, P(ib, _hands={'F': (6.0, -26.0, 1, -90)})),
        (8, P(ib, _hands={'F': (8.0, -35.0, 1, -170)}, head=b['head'] - 2)),
        (30, P(ib, _hands={'F': (10.0, -39.6, 1, -178)}, head=b['head'] - 6, torso=b['torso'] - 2)),
        (24, P(ib, _hands={'F': (9.8, -40.0, 1, -160)}, head=b['head'] - 7, torso=b['torso'] - 2)),
        (40, P(ib, _hands={'F': (10.0, -39.6, 1, -186)}, head=b['head'] - 6, torso=b['torso'] - 2)),
    ])
    return A


register('npc_mare', build_mare, mare_anims)
register('npc_mare_old', lambda: build_mare(True), lambda ch: mare_anims(ch, True))


# ---------------------------------------------------------------- guards
def add_sheathed_sword(ch, z=22.5, scab='leather', metal='steel', grip='leather', group='sword_sheathed', broken=False,
                       hidden=False, length=1.0, angle=150.0):
    """sword in a scabbard hanging from the far hip, angled back; hilt at the front of the hip"""
    s = ch.s
    hx, hy = ch.j['hip'][0], ch.j['hip'][1]
    L = 15.0 * length
    p0 = (hx + 2.6 * s, hy - 0.6 * s)                 # scabbard mouth
    ang = math.radians(angle)
    ux, uy = math.cos(ang), math.sin(ang)
    p1 = (p0[0] + ux * L * s, p0[1] + uy * L * s)
    ch.A('sheath', 'capsule', scab, z, p0=p0, p1=p1, r0=1.0 * s, r1=0.85 * s, group='scabbard')
    ch.A('sheath', 'capsule', metal, z + 0.1, p0=lerp2(p0, p1, 0.94), p1=p1, r0=0.95 * s, group='scabbard', line=False)
    # hilt sticking out forward-up from the mouth
    g0 = (p0[0] - ux * 0.4 * s, p0[1] - uy * 0.4 * s)
    g1 = (p0[0] - ux * 4.2 * s, p0[1] - uy * 4.2 * s)
    ch.A('sheath', 'capsule', metal, z + 0.3, p0=(g0[0] - uy * 2.0 * s, g0[1] + ux * 2.0 * s),
         p1=(g0[0] + uy * 2.0 * s, g0[1] - ux * 2.0 * s), r0=0.55 * s, group=group)
    ch.A('sheath', 'capsule', grip, z + 0.2, p0=g0, p1=g1, r0=0.6 * s, group=group)
    ch.A('sheath', 'ellipse', metal if not broken else 'oldgold', z + 0.3, c=(g1[0] - ux * 0.5 * s, g1[1] - uy * 0.5 * s),
         rx=0.9 * s, ry=0.9 * s, group=group)
    if hidden:
        ch.hidden.add(group)
    return p0, (ux, uy)


def build_guard(kind='spear'):
    s = 1.0
    j = make_joints(s=s, w=1.04)
    ch = NPC('npc_guard' if kind == 'spear' else 'npc_guard_sword', j, mats_npc(), s=s, hs=1.04, skin='skin')
    add_leg(ch, 'B', 'grey', boot='leather', boot_top=0.36, r=(2.6, 2.15, 1.75))
    add_leg(ch, 'F', 'grey', boot='leather', boot_top=0.36, r=(2.6, 2.15, 1.75))
    ch.robes.append(Robe('mail', z=25.6, length=0.98, rt=2.9, flare=0.5, waist=(-4.6, 4.4), group='mailskirt'))
    ch.robes.append(Robe('royal', z=26.0, length=0.74, rt=2.9, flare=0.9, trim='gold', trim_w=1.0, waist=(-3.6, 4.6)))
    add_torso(ch, 'mail', w=1.06, chest=0.6)
    _, TL, PL = frames_of(ch, 1.06)
    ch.A('torso', 'poly', 'royal', 20.6, pts=[TL(-3.8, -13.8), TL(1.2, -14.2), TL(3.8, -12.4), TL(4.9, -8.6), TL(4.4, -4.6),
                                              TL(4.2, 0.8), TL(-3.6, 0.8), TL(-4.3, -4.6), TL(-4.6, -9.6)], bevel=2.2 * s,
         group='tabard_top')
    ch.A('torso', 'capsule', 'gold', 20.8, p0=TL(2.6, -11.4), p1=TL(2.9, -3.0), r0=0.5, flat_shade=3, line=False,
         group='tabard_top')
    ch.A('torso', 'capsule', 'gold', 20.8, p0=TL(1.0, -8.4), p1=TL(4.4, -8.4), r0=0.5, flat_shade=3, line=False,
         group='tabard_top')
    add_belt(ch, 'leather', z=28.6, buckle='steel', wid=1.0, w=1.06)
    add_arm(ch, 'B', 'mail', glove='leather', r=(2.15, 1.9, 1.6), cuff='leather')
    add_arm(ch, 'F', 'mail', glove='leather', r=(2.15, 1.9, 1.6), cuff='leather')
    if kind == 'spear':
        add_head(ch, skin='skin', hair='h_brown', style='crop', brow='#3e2a20')
    else:
        add_head(ch, skin='skin_old', hair='h_black', style='crop', brow='#252026', beard='moustache', beard_mat='h_black')
    add_kettle(ch, z=36.0)
    if kind == 'spear':
        ch.poles.append(Pole('F', length=55.0, r=0.72, mat='wood', head=('steel', 5.0, 1.4), butt='iron', z=41.0))
        ch.meta['look'] = 'Kingdom guard: kettle helm, royal-blue tabard with gold cross over mail, spear'
    else:
        add_sheathed_sword(ch)
        ch.meta['look'] = 'Kingdom guard (sword): kettle helm, royal-blue tabard over mail, sword at the hip'
    return ch


def guard_anims(ch, spear=True):
    A = {}
    if spear:
        b = pz({}, torso=0.0, head=-1.0, armB=4.0, foreB=-10.0, _hands={'F': (4.6, -27.0)}, _hF='fist')
    else:
        b = pz({}, torso=0.0, head=-1.0, armB=4.0, foreB=-10.0, _hands={'F': (3.8, -21.6)}, _hF='rel')
    A['idle'] = idle(b, durs=(18, 12, 18, 12), arm=0.0 if spear else 1.0)
    wb = pz(b, _pole='carry', _pole_ang=0.0)
    wk = walk_cycle(ch, wb, v=0.48, d=7, lift=2.2, arm=12.0, fore=10.0, lean=1.5, arms=False)
    for i, (d, p) in enumerate(wk['frames']):
        c = math.cos(2 * math.pi * i / 8)
        p['armB'] = 4.0 - 14.0 * c
        p['foreB'] = -10.0 - 10.0 * max(0.0, c)
        if spear:
            p['_hands'] = {'F': (4.4 + 0.6 * c, -27.2 + 0.4 * abs(c))}
            p['handF'] = 0.0
        else:
            p['_hands'] = {'F': (3.6, -21.6)}
    A['walk'] = wk
    A['talk'] = talk_cycle(b, [
        {}, dict(armB=-26, foreB=-30, _hB='open', z={'foreB': 34, 'handB': 34}),
        dict(armB=-32, foreB=-38, head=-2, _hB='open', z={'foreB': 34, 'handB': 34}),
        dict(armB=-14, foreB=-20, head=1, z={'foreB': 34, 'handB': 34}),
        dict(armB=-28, foreB=-40, _hB='open', z={'foreB': 34, 'handB': 34}), dict(armB=-4, foreB=-6)],
        durs=(9, 9, 12, 9, 11, 9), mouth=[True, False, True, False, True, False])
    att = pz(b, head=-4.0, torso=-1.5, _feet={'F': (0.6, 0, 0), 'B': (-0.2, 0, 0)}, armB=1.0, foreB=-4.0)
    if not spear:
        att['_hands'] = {'F': (2.6, -20.4)}
    A['attention'] = idle(att, durs=(24, 16, 24, 16), amp=0.6, arm=0.0)
    A['salute'] = dict(loop=False, frames=[
        (6, add_d(att)),
        (5, P(att, armB=-40.0, foreB=-70.0, _hB='fist', z={'armB': 34, 'foreB': 34, 'handB': 34})),
        (40, P(att, armB=-78.0, foreB=-128.0, handB=10.0, _hB='fist', head=-6.0, torso=-2.5,
               z={'armB': 34, 'foreB': 34, 'handB': 34})),
        (10, add_d(att)),
    ])
    return A


register('npc_guard', lambda: build_guard('spear'), lambda ch: guard_anims(ch, True))
register('npc_guard_sword', lambda: build_guard('sword'), lambda ch: guard_anims(ch, False))


# ---------------------------------------------------------------- shared helpers for extras
def posed(ch, pose, bone, pt):
    """world position of a rest point on a bone after resolving the body (feet IK) of a pose"""
    q, _, _ = finalize(ch, {k: v for k, v in pose.items() if k != '_hands'})
    return apply(ch.skel.solve(q)[bone][0], pt)


def leg_scale(ch):
    return ch.j['hip'][1] / J['hip'][1]


def kneel_feet(ch, one=False, fwd=5.0):
    """feet targets for kneeling: both knees down, or (one=True) near foot planted forward"""
    j = ch.j
    sl = leg_scale(ch)
    L2 = math.hypot(j['anB'][0] - j['knB'][0], j['anB'][1] - j['knB'][1])
    back = (-L2 + 0.6 * sl, -j['anB'][1] - 1.4 * sl, 165.0)
    if one:
        return {'F': (fwd * sl, 0.0, 0.0), 'B': back}
    return {'F': (back[0] + 0.8 * sl, back[1], 165.0), 'B': back}


def kneel_root(ch, one=False):
    j = ch.j
    L1 = math.hypot(j['knF'][0] - j['hipF'][0], j['knF'][1] - j['hipF'][1])
    # hip ends ~ thigh length above the ground (knee resting at ~1 px)
    kr = 2.3 * ch.s          # knee radius: the knee cap rests on the floor, not in it
    return (0.3 * ch.s, -j['hip'][1] - L1 - kr + (0.6 * ch.s if one else 0.0))


def town_extras(ch, b, robe=False):
    """cower (loop), cheer (loop), kneel_pray (loop) for a townsperson with stance b"""
    HL, TL, _ = frames_of(ch)
    sl = leg_scale(ch)
    A = {}
    cw = pz(b, root=(-1.4 * ch.s, 7.4 * sl), torso=26.0, head=22.0, _feet={'F': (2.4 * sl, 0, 0), 'B': (-3.4 * sl, 0, 10)})
    for k in ('_hands', '_hF', '_hB'):
        cw.pop(k, None)
    hf = posed(ch, cw, 'head', HL(2.6, -8.4))
    hb = posed(ch, cw, 'head', HL(-1.6, -9.0))
    cw['_hands'] = {'F': (hf[0] + 0.6, hf[1] + 0.4, -1), 'B': (hb[0] + 0.8, hb[1] + 0.2, -1)}
    cw['_hF'] = 'open'; cw['_hB'] = 'open'
    cw['_eyes'] = 'closed'
    cw2 = P(cw, root=(cw['root'][0] + 0.5, cw['root'][1] + 0.4), head=17.5)
    cw2['_hands'] = {'F': (hf[0] + 1.0, hf[1] + 0.8, -1), 'B': (hb[0] + 1.2, hb[1] + 0.6, -1)}
    A['cower'] = dict(loop=True, frames=[(5, cw), (4, cw2), (5, P(cw, root=(cw['root'][0] - 0.3, cw['root'][1]))), (4, cw2)])
    up = pz(b, armF=-142.0, foreF=-16.0, armB=-196.0, foreB=-12.0, head=-10.0, torso=-4.0, _hF='open', _hB='open',
            _mouth=True)
    for k in ('_hands',):
        up.pop(k, None)
    hop = P(up, root=(0, -2.2 * sl), _feet={'F': (0.4, -2.2 * sl, 14), 'B': (-0.4, -2.0 * sl, 16)}, armF=-150.0,
            armB=-204.0, foreF=-8.0, foreB=-6.0)
    low = P(up, root=(0, 1.2 * sl), armF=-128.0, armB=-182.0, foreF=-34.0, foreB=-30.0, _mouth=False)
    A['cheer'] = dict(loop=True, frames=[(7, low), (6, up), (8, hop), (6, up)], vel=(0, 0))
    kr = kneel_root(ch)
    kp = pz(b, root=kr, torso=8.0, head=20.0, _feet=kneel_feet(ch))
    for k in ('_hands', '_hF', '_hB'):
        kp.pop(k, None)
    c1 = posed(ch, kp, 'torso', TL(6.6, -9.4))
    kp['_hands'] = {'F': (c1[0], c1[1]), 'B': (c1[0] + 0.4, c1[1] - 0.6)}
    kp['_hF'] = 'grip'; kp['_hB'] = 'grip'
    kp['z'] = {'foreB': 34, 'handB': 34}
    kp['_eyes'] = 'closed'
    if robe:
        kp['_hide'] = list(kp.get('_hide', []))
    A['kneel_pray'] = idle(kp, durs=(30, 20, 30, 20), amp=0.8, arm=0.0)
    return A


def town_base_anims(ch, b, v=0.45, d=7, lift=2.0, arm=12.0, lean=2.0, talk_far=False, walk_base=None):
    A = {}
    A['idle'] = idle(b, durs=(18, 12, 18, 12))
    A['walk'] = walk_cycle(ch, walk_base or b, v=v, d=d, lift=lift, arm=arm, fore=10.0, lean=lean)
    if talk_far:
        zz = {'foreB': 34, 'handB': 34}
        A['talk'] = talk_cycle(b, [
            {}, dict(armB=-24, foreB=-34, _hB='open', z=zz), dict(armB=-30, foreB=-42, head=-2, _hB='open', z=zz),
            dict(armB=-12, foreB=-20, head=1, z=zz), dict(armB=-26, foreB=-40, _hB='open', z=zz), dict(armB=-6, foreB=-8)],
            durs=(9, 9, 12, 9, 11, 9), mouth=[True, False, True, False, True, False])
    else:
        A['talk'] = talk_cycle(b, [
            {}, dict(armF=-20, foreF=-30, _hF='open'), dict(armF=-26, foreF=-40, head=-2, _hF='open'),
            dict(armF=-8, foreF=-12, head=1), dict(armF=-22, foreF=-36, _hF='open', head=-1), dict(armF=-4, foreF=-6)],
            durs=(9, 9, 12, 9, 11, 9), mouth=[True, False, True, False, True, False])
    return A


# ---------------------------------------------------------------- townsfolk
def add_basket(ch, side='B', z=9.4, bread=True, cloth=False, group='basket', hip=False):
    wr = ch.j['wr' + side]
    s = ch.s
    bone = 'propB' if side == 'B' else 'weapon'
    hx, hy = wr[0] + 0.1 * s, wr[1] + 1.0 * s
    # basket hangs below the hand from its handle
    ch.A(bone, 'capsule', 'wicker', z - 0.2, p0=(hx - 2.6 * s, hy + 2.6 * s), p1=(hx, hy - 0.6 * s), r0=0.4 * s, group=group,
         line=False)
    ch.A(bone, 'capsule', 'wicker', z - 0.2, p0=(hx + 2.6 * s, hy + 2.6 * s), p1=(hx, hy - 0.6 * s), r0=0.4 * s, group=group,
         line=False)
    ch.A(bone, 'poly', 'wicker', z, pts=[(hx - 3.6 * s, hy + 2.6 * s), (hx + 3.6 * s, hy + 2.6 * s), (hx + 2.8 * s, hy + 6.6 * s),
                                        (hx - 2.8 * s, hy + 6.6 * s)], bevel=1.2 * s, group=group)
    ch.A(bone, 'capsule', 'wicker', z + 0.1, p0=(hx - 3.4 * s, hy + 4.4 * s), p1=(hx + 3.4 * s, hy + 4.4 * s), r0=0.35 * s,
         flat_shade=1, group=group, line=False)
    if bread:
        ch.A(bone, 'ellipse', 'bread', z - 0.1, c=(hx - 1.4 * s, hy + 1.9 * s), rx=2.0 * s, ry=1.2 * s, rot=-20, group=group)
        ch.A(bone, 'ellipse', 'bread', z - 0.05, c=(hx + 1.6 * s, hy + 1.7 * s), rx=1.8 * s, ry=1.3 * s, rot=15, group=group)
    if cloth:
        ch.A(bone, 'poly', 'linen', z + 0.05, pts=[(hx - 3.4 * s, hy + 2.8 * s), (hx - 1.0 * s, hy + 1.2 * s), (hx + 2.0 * s, hy + 1.6 * s),
                                                  (hx + 3.6 * s, hy + 3.0 * s), (hx + 1.0 * s, hy + 4.0 * s)], bevel=0.8 * s, group=group)


def build_baker():
    s, w = 0.99, 1.12
    j = make_joints(s=s, w=w)
    ch = NPC('npc_baker', j, mats_npc(), s=s, hs=1.06, skin='skin')
    add_leg(ch, 'B', 'brown', shoe='leather', r=(2.8, 2.3, 1.8))
    add_leg(ch, 'F', 'brown', shoe='leather', r=(2.8, 2.3, 1.8))
    ch.robes.append(Robe('brown', z=25.8, length=0.55, rt=3.3, flare=0.6, waist=(-4.8, 5.4)))
    add_torso(ch, 'brown', w=w * 1.04, belly=1.6, chest=0.3)
    _, TL, PL = frames_of(ch, w * 1.04)
    ch.A('torso', 'poly', 'linen', 27.6, pts=[TL(2.4, -11.6), TL(4.2, -11.2), TL(5.2, -6.0), TL(5.6, -2.0), TL(5.3, 0.8),
                                              TL(2.0, 0.8), TL(1.8, -6.0)], bevel=1.2 * s, group='apron')
    hx, hy = j['hip'][0] + 1.0 * s, j['waist'][1]
    ch.A('tabard', 'poly', 'linen', 27.8, pts=[(hx - 0.8 * s, hy - 0.8 * s), (hx + 5.0 * s, hy - 0.8 * s), (hx + 5.6 * s, hy + 8.0 * s),
                                              (hx + 5.2 * s, hy + 12.6 * s), (hx - 0.2 * s, hy + 13.0 * s), (hx - 1.4 * s, hy + 7.0 * s)],
         bevel=1.4 * s, group='apron')
    ch.A('torso', 'capsule', 'linen', 27.7, p0=TL(2.8, -11.4), p1=TL(0.4, -14.4), r0=0.45 * s, group='apron', line=False)
    add_belt(ch, 'linen', z=28.7, buckle=None, wid=0.6, w=w)
    # flour dust
    for bone, p in (('torso', TL(4.6, -4.0)), ('torso', TL(3.4, -8.6)), ('tabard', (hx + 2.0 * s, hy + 5.0 * s)),
                    ('tabard', (hx + 3.6 * s, hy + 9.6 * s)), ('torso', TL(-2.0, -7.4)), ('legF', lerp2(j['hipF'], j['knF'], 0.8))):
        ch.decal(bone, p, '#f7f0da', ['linen', 'brown'], None)
    add_arm(ch, 'B', 'brown', r=(2.3, 2.1, 1.75), bare_fore=True, hand_scale=1.05)
    add_arm(ch, 'F', 'brown', r=(2.3, 2.1, 1.75), bare_fore=True, hand_scale=1.05)
    for sd, z in (('B', 8.6), ('F', 40.6)):
        el, wr = j['el' + sd], j['wr' + sd]
        ch.A('fore' + sd, 'capsule', 'brown', z, p0=lerp2(el, wr, -0.05), p1=lerp2(el, wr, 0.16), r0=2.6 * s,
             dim=0.24 if sd == 'B' else 0.0, line=False)
        ch.decal('fore' + sd, lerp2(el, wr, 0.55), '#f7f0da', ['skin'], None)
    add_head(ch, skin='skin', hair='h_brown', style='short', beard='moustache', beard_mat='h_brown', brow='#3e2a20', jaw=1.15)
    add_cap(ch, 'linen', kind='baker')
    add_basket(ch, 'B', z=9.4, bread=True)
    ch.meta['look'] = 'Baker: stocky, white cap, moustache, brown tunic, flour-dusted white apron, bread basket'
    return ch


def baker_anims(ch):
    b = pz({}, torso=-2.0, head=-1.0, armF=-4.0, foreF=-16.0, _hands={'B': (2.2, -26.6)}, propB_=0.0,
           z={'foreB': 30, 'handB': 30, 'propB': 30})
    A = town_base_anims(ch, b, v=0.42, d=7, lift=1.8, arm=12.0, lean=1.0)
    for d, p in A['walk']['frames']:
        p['_hands'] = {'B': (2.4, -26.4 + 0.3 * math.sin(len(p) * 0.0))}
    A.update(town_extras(ch, b))
    A['cower']['frames'] = [(d, P(p, _hide=['basket'])) for d, p in A['cower']['frames']]
    A['cheer']['frames'] = [(d, P(p, _hide=['basket'])) for d, p in A['cheer']['frames']]
    A['kneel_pray']['frames'] = [(d, P(p, _hide=['basket'])) for d, p in A['kneel_pray']['frames']]
    return A


def build_merchant():
    s, w = 1.0, 1.0
    j = make_joints(s=s, w=w)
    ch = NPC('npc_merchant', j, mats_npc(), s=s, hs=1.04, skin='skin')
    add_leg(ch, 'B', 'slate', boot='leather', boot_top=0.4)
    add_leg(ch, 'F', 'slate', boot='leather', boot_top=0.4)
    ch.robes.append(Robe('wine', z=26.0, length=1.4, rt=3.2, rs=2.8, flare=1.4, trim='oldgold', trim_w=0.9, waist=(-4.6, 4.4),
                         fold='wine'))
    add_torso(ch, 'wine', w=1.04, belly=0.8, collar='high', collar_mat='linen')
    _, TL, PL = frames_of(ch, 1.04)
    ch.A('torso', 'capsule', 'oldgold', 20.5, p0=TL(3.9, -12.4), p1=TL(4.4, -1.0), r0=0.5, flat_shade=2, line=False)
    for y in (-10.4, -7.0, -3.6):
        ch.decal('torso', TL(4.1, y), '#e6c065', ['wine', 'oldgold'], None)
    add_belt(ch, 'leather', z=28.6, buckle='oldgold', wid=0.9)
    ch.A('pelvis', 'poly', 'hide', 28.8, pts=[PL(1.6, -1.6), PL(3.4, -1.6), PL(3.6, 1.6), PL(2.5, 2.4), PL(1.4, 1.6)],
         bevel=0.8, group='purse')
    add_arm(ch, 'B', 'wine', cuff='oldgold', r=(2.0, 1.8, 1.5))
    add_arm(ch, 'F', 'wine', cuff='oldgold', r=(2.0, 1.8, 1.5), ring=True)
    add_head(ch, skin='skin', hair='h_black', style='short', beard='moustache', beard_mat='h_black', brow='#252026', nose=1.25)
    add_cap(ch, 'navy', kind='soft')
    add_ledger(ch, 'B', z=9.5, group='ledger', hidden=False)
    ch.meta['look'] = 'Merchant: long muted-wine coat with gold buttons, navy felt cap, moustache, ledger, purse'
    return ch


def merchant_anims(ch):
    b = pz({}, torso=-1.0, head=-1.0, armF=-8.0, foreF=-26.0, _hands={'B': (3.6, -27.4)}, propB_=-20.0,
           z={'foreB': 30, 'handB': 30, 'propB': 30})
    A = town_base_anims(ch, b, v=0.45, d=7, lift=2.0, arm=12.0, lean=1.5)
    for d, p in A['walk']['frames']:
        p['_hands'] = {'B': (3.6, -27.2)}
    A.update(town_extras(ch, b, robe=True))
    for k in ('cower', 'cheer', 'kneel_pray'):
        A[k]['frames'] = [(d, P(p, _hide=list(p.get('_hide', [])) + ['ledger'])) for d, p in A[k]['frames']]
    return A


def build_woman():
    s, w = 0.92, 0.96
    j = make_joints(s=s, w=w)
    ch = NPC('npc_woman', j, mats_npc(), s=s, hs=1.04, skin='skin_f')
    add_feet_only(ch, 'leather', toe=3.6)
    add_leg(ch, 'B', 'brown', r=(2.3, 1.9, 1.5), toe=3.6)
    add_leg(ch, 'F', 'brown', r=(2.3, 1.9, 1.5), toe=3.6)
    ch.robes.append(Robe('brown', z=26.0, length=1.92, rt=3.2, rs=2.6, flare=1.2, fold='brown', waist=(-4.4, 4.4)))
    add_torso(ch, 'linen', w=0.96, bust=0.6, collar='round', collar_mat='linen')
    _, TL, PL = frames_of(ch, 0.96)
    # shawl over the shoulders, knotted in front
    ch.A('torso', 'poly', 'ochre', 31.0, pts=[TL(-5.6, -14.8), TL(-1.0, -15.6), TL(2.8, -14.6), TL(4.6, -11.0), TL(4.2, -7.4),
                                              TL(2.4, -8.6), TL(-1.0, -9.0), TL(-4.6, -8.2), TL(-6.0, -11.0)], bevel=1.6 * s,
         group='shawl')
    ch.A('torso', 'ellipse', 'ochre', 31.2, c=TL(4.2, -8.2), rx=1.1 * s, ry=1.1 * s, group='shawl', line=False)
    add_belt(ch, 'woad', z=28.6, buckle=None, wid=0.6)
    add_arm(ch, 'B', 'linen', hand_mat='skin_f', r=(1.85, 1.6, 1.35))
    add_arm(ch, 'F', 'linen', hand_mat='skin_f', r=(1.85, 1.6, 1.35))
    add_head(ch, skin='skin_f', hair='h_brown', style='tied', nose=0.8, jaw=0.9)
    add_kerchief(ch, 'linen', z=35.5)
    add_basket(ch, 'B', z=9.4, bread=False, cloth=True)
    ch.meta['look'] = 'Townswoman: cream kerchief + blouse, mustard shawl, long brown skirt, covered basket'
    return ch


def woman_anims(ch):
    b = pz({}, torso=0.0, head=-1.0, armF=-10.0, foreF=-30.0, _hands={'B': (1.8, -23.6)}, propB_=0.0,
           z={'foreB': 30, 'handB': 30, 'propB': 30})
    A = town_base_anims(ch, b, v=0.42, d=7, lift=1.8, arm=12.0, lean=1.5)
    for d, p in A['walk']['frames']:
        p['_hands'] = {'B': (1.8, -23.4)}
    A.update(town_extras(ch, b, robe=True))
    for k in ('cower', 'cheer', 'kneel_pray'):
        A[k]['frames'] = [(d, P(p, _hide=list(p.get('_hide', [])) + ['basket'])) for d, p in A[k]['frames']]
    return A


def build_oldman():
    s, w = 0.97, 0.96
    j = make_joints(s=s, w=w)
    ch = NPC('npc_oldman', j, mats_npc(), s=s, hs=1.05, skin='skin_old')
    add_leg(ch, 'B', 'grey', shoe='leather', r=(2.2, 1.85, 1.5))
    add_leg(ch, 'F', 'grey', shoe='leather', r=(2.2, 1.85, 1.5))
    ch.robes.append(Robe('grey', z=26.0, length=1.72, rt=3.0, rs=2.5, flare=0.9, fold='grey', waist=(-4.4, 4.2)))
    add_torso(ch, 'grey', w=0.98, collar='round', collar_mat='brown')
    add_belt(ch, 'rope', z=28.6, buckle=None, wid=0.6)
    add_arm(ch, 'B', 'grey', hand_mat='skin_old', r=(1.9, 1.65, 1.4))
    add_arm(ch, 'F', 'grey', hand_mat='skin_old', r=(1.9, 1.65, 1.4))
    add_head(ch, skin='skin_old', hair='h_old', style='balding', beard='full', brow='#e3e2e1')
    ch.poles.append(Pole('F', length=27.0, r=0.62, mat='wood', z=41.5, group='cane'))
    HL, _, _ = frames_of(ch)
    ch.meta['look'] = 'Old man: bald with white fringe and beard, grey long tunic with rope belt, strong stoop, cane'
    return ch


def oldman_anims(ch):
    b = pz({}, torso=15.0, head=-12.0, armB=8.0, foreB=-30.0, _hands={'F': (8.6, -21.0)}, _pole_ang=4.0,
           _feet={'F': (0.8, 0, 0), 'B': (-0.8, 0, 0)}, root=(0, 0.6))
    A = {}
    A['idle'] = idle(b, durs=(22, 14, 22, 14), arm=0.0)
    wk = walk_cycle(ch, b, v=0.3, d=8, lift=1.4, arm=0.0, fore=0.0, lean=1.0, arms=False, stride=0.9)
    for i, (d, p) in enumerate(wk['frames']):
        c = math.cos(2 * math.pi * i / 8)
        p['_hands'] = {'F': (8.0 + 1.4 * c, -21.0 + 0.6 * abs(c))}
        p['_pole_ang'] = 4.0 - 6.0 * c
        p['armB'] = 8.0 - 6.0 * c
    A['walk'] = wk
    A['talk'] = talk_cycle(b, [
        {}, dict(armB=-30, foreB=-40, _hB='open', z={'foreB': 34, 'handB': 34}, head=-2),
        dict(armB=-36, foreB=-48, head=-4, _hB='open', z={'foreB': 34, 'handB': 34}),
        dict(armB=-16, foreB=-30, head=0, z={'foreB': 34, 'handB': 34}),
        dict(armB=-32, foreB=-50, _hB='open', z={'foreB': 34, 'handB': 34}, head=-2), dict(armB=-6, foreB=-20)],
        durs=(10, 10, 13, 10, 12, 10), mouth=[True, False, True, False, True, False])
    A.update(town_extras(ch, pz({}, torso=8.0, head=-6.0, armB=8.0, foreB=-30.0), robe=True))
    for k in ('cower', 'cheer', 'kneel_pray'):
        A[k]['frames'] = [(d, P(p, _pole='none')) for d, p in A[k]['frames']]
    return A


def build_child(key='npc_child', neb=False):
    if neb:
        j = make_joints(s=1.0, leg=0.68, torso=0.66, arm=0.66, w=0.86)
        hs = 0.92
    else:
        j = make_joints(s=1.0, leg=0.62, torso=0.6, arm=0.6, w=0.84)
        hs = 0.88
    s = 0.66 if not neb else 0.7
    ch = NPC(key, j, mats_npc(), s=s, hs=hs, skin='skin_kid')
    ch.s = s
    if neb:
        add_leg(ch, 'B', 'skin_kid', r=(2.0, 1.7, 1.4), bare=True, wrap='grey', toe=3.0)
        add_leg(ch, 'F', 'skin_kid', r=(2.0, 1.7, 1.4), bare=True, wrap='grey', toe=3.0)
        ch.robes.append(Robe('brown', z=26.0, length=0.72, rt=3.0, flare=0.8, waist=(-4.4, 4.4), rag=0.6))
        add_torso(ch, 'brown', w=0.9)
        _, TL, PL = frames_of(ch, 0.9)
        ch.decal('torso', TL(2.0, -6.0), '#7d7c80', ['brown'], None)
        ch.decal('torso', TL(-2.0, -9.0), '#3c3b41', ['brown'], None)
        add_belt(ch, 'rope', z=28.6, buckle=None, wid=0.5)
        add_arm(ch, 'B', 'brown', hand_mat='skin_kid', r=(2.0, 1.75, 1.45))
        add_arm(ch, 'F', 'brown', hand_mat='skin_kid', r=(2.0, 1.75, 1.45))
        add_head(ch, skin='skin_kid', hair='h_black', style='messy', nose=0.8, jaw=0.85)
        # folded paper (near hand)
        wr = j['wrF']
        hx, hy = wr[0] + 0.1 * s, wr[1] + 1.0 * s
        ch.A('weapon', 'poly', 'paper', 43.0, pts=[(hx + 0.4 * s, hy - 1.2 * s), (hx + 4.4 * s, hy - 1.6 * s), (hx + 4.6 * s, hy + 1.6 * s),
                                                  (hx + 0.6 * s, hy + 2.0 * s)], bevel=0.6, group='paper')
        ch.A('weapon', 'capsule', 'paper', 43.1, p0=(hx + 2.5 * s, hy - 1.4 * s), p1=(hx + 2.6 * s, hy + 1.8 * s), r0=0.3 * s,
             flat_shade=1, group='paper', line=False)
        ch.meta['look'] = 'Neb (10): refugee boy ~1.3 m, messy black hair, ragged patched brown tunic, wrapped bare feet, folded paper'
    else:
        add_leg(ch, 'B', 'brown', shoe='leather', r=(2.0, 1.7, 1.4), toe=3.2)
        add_leg(ch, 'F', 'brown', shoe='leather', r=(2.0, 1.7, 1.4), toe=3.2)
        ch.robes.append(Robe('moss', z=26.0, length=0.62, rt=3.0, flare=0.8, trim='linen', trim_w=0.9, waist=(-4.4, 4.4)))
        add_torso(ch, 'moss', w=0.9, collar='round', collar_mat='linen')
        add_belt(ch, 'leather', z=28.6, buckle=None, wid=0.6)
        add_arm(ch, 'B', 'moss', hand_mat='skin_kid', r=(2.0, 1.75, 1.45), cuff='linen')
        add_arm(ch, 'F', 'moss', hand_mat='skin_kid', r=(2.0, 1.75, 1.45), cuff='linen')
        add_head(ch, skin='skin_kid', hair='h_ash', style='kid', nose=0.8, jaw=0.85)
        ch.meta['look'] = 'Child ~1.2 m: light-brown bowl cut, moss-green tunic with cream trim, brown hose'
    return ch


def child_anims(ch):
    b = pz({}, torso=-1.0, head=-2.0, armF=-6.0, foreF=-20.0, armB=4.0, foreB=-14.0)
    A = town_base_anims(ch, b, v=0.4, d=6, lift=1.6, arm=16.0, lean=2.0)
    A.update(town_extras(ch, b))
    return A


def build_refugee():
    s, w = 0.96, 0.98
    j = make_joints(s=s, w=w)
    ch = NPC('npc_refugee', j, mats_npc(), s=s, hs=1.04, skin='skin_old')
    add_leg(ch, 'B', 'brown', r=(2.3, 1.9, 1.55), wrap='grey', shoe='hide')
    add_leg(ch, 'F', 'brown', r=(2.3, 1.9, 1.55), wrap='grey', shoe='hide')
    ch.robes.append(Robe('grey', z=26.0, length=1.62, rt=3.1, rs=2.6, flare=1.0, fold='grey', waist=(-4.6, 4.4), rag=0.6))
    add_torso(ch, 'grey', w=1.0, collar='round', collar_mat='brown')
    _, TL, PL = frames_of(ch, 1.0)
    for bone, p, col in (('torso', TL(2.4, -6.4), '#5f4632'), ('torso', TL(2.9, -5.6), '#5f4632'), ('torso', TL(-2.6, -9.0), '#3f2d21'),
                         ('pelvis', PL(1.0, 1.0), '#5f4632')):
        ch.decal(bone, p, col, ['grey'], None)
    add_belt(ch, 'rope', z=28.6, buckle=None, wid=0.6)
    add_arm(ch, 'B', 'brown', hand_mat='skin_old', r=(1.95, 1.7, 1.45))
    add_arm(ch, 'F', 'brown', hand_mat='skin_old', r=(1.95, 1.7, 1.45))
    add_head(ch, skin='skin_old', hair='h_brown', style='short', beard='short', beard_mat='h_brown')
    add_hood(ch, 'grey', z=36.5)
    # bundle on the back, tied with rope across the chest
    ch.A('torso', 'ellipse', 'brown', 0.8, c=TL(-6.4, -8.6), rx=3.6 * s, ry=4.6 * s, rot=-10, group='bundle')
    ch.A('torso', 'ellipse', 'brown', 0.9, c=TL(-6.0, -12.4), rx=2.2 * s, ry=1.6 * s, group='bundle')
    ch.A('torso', 'capsule', 'rope', 1.0, p0=TL(-9.6, -9.4), p1=TL(-3.4, -8.4), r0=0.4 * s, group='bundle', line=False)
    ch.A('torso', 'capsule', 'rope', 30.2, p0=TL(-1.6, -14.0), p1=TL(3.8, -6.6), r0=0.45 * s, group='strap', line=False)
    ch.decal('torso', TL(-7.4, -6.6), '#3c3b41', ['brown'], None)
    ch.meta['look'] = 'Refugee: grey patched hood + long tunic with brown patches, rope belt, wrapped legs, bundle on the back'
    return ch


def refugee_anims(ch):
    b = pz({}, torso=6.0, head=-4.0, armF=-14.0, foreF=-60.0, _hands={'B': (3.4, -30.0)}, _hB='fist',
           z={'foreB': 34, 'handB': 34})
    A = town_base_anims(ch, b, v=0.38, d=8, lift=1.6, arm=10.0, lean=2.0)
    for d, p in A['walk']['frames']:
        p['_hands'] = {'B': (3.6, -30.0)}
    A.update(town_extras(ch, pz({}, torso=6.0, head=-4.0), robe=True))
    return A


register('npc_baker', build_baker, baker_anims)
register('npc_merchant', build_merchant, merchant_anims)
register('npc_woman', build_woman, woman_anims)
register('npc_oldman', build_oldman, oldman_anims)
register('npc_child', build_child, child_anims)
register('npc_refugee', build_refugee, refugee_anims)


# ---------------------------------------------------------------- Azel (the wanderer / first hero)
def add_held_sword(ch, group='blade', z=42.2, hidden=True, length=21.0):
    wr = ch.j['wrF']
    s = ch.s
    hx, hy = wr[0] + 0.1 * s, wr[1] + 1.0 * s
    A = ch.A
    A('weapon', 'capsule', 'leather', 41.5, p0=(hx - 2.0 * s, hy), p1=(hx + 2.4 * s, hy), r0=0.75 * s, group=group, line=False)
    A('weapon', 'ellipse', 'oldgold', 41.6, c=(hx - 2.6 * s, hy), rx=1.0 * s, ry=1.0 * s, group=group)
    A('weapon', 'capsule', 'oldgold', z + 0.2, p0=(hx + 2.9 * s, hy - 3.0 * s), p1=(hx + 2.9 * s, hy + 3.0 * s), r0=0.7 * s, group=group)
    A('weapon', 'poly', 'blade', z, pts=[(hx + 3.3 * s, hy - 1.2 * s), (hx + (length - 3) * s, hy - 1.0 * s), (hx + length * s, hy),
                                        (hx + (length - 3) * s, hy + 1.0 * s), (hx + 3.3 * s, hy + 1.2 * s)], bevel=1.2 * s, group=group)
    # nicks along the old blade
    ch.decal('weapon', (hx + 9.0 * s, hy - 0.9 * s), '#6f7486', ['blade'], 'grp:' + group)
    ch.decal('weapon', (hx + 14.0 * s, hy + 0.9 * s), '#6f7486', ['blade'], 'grp:' + group)
    if hidden:
        ch.hidden.add(group)


def build_azel():
    s = 1.08
    j = make_joints(s=s, w=1.0)
    cloak = mantle_chain(j, s, name='cloak', top=(-2.4, -35.6), bottom_y=-3.4, n=4, back=3.0, damp=0.84, grav=0.24,
                         drag=0.034, flutter=1.0, stiff=0.18, lim=80)
    ch = NPC('npc_azel', j, mats_npc(), s=s, hs=1.04, chains=[cloak], skin='skin_hood')
    add_chain_cloth(ch, cloak, 'cloak', z=1.0, back=(4.0, 7.6), front=(2.8, 3.6), rag=1.3, dim=0.04)
    # armour legs: ivory greaves + sabatons, dark hose above
    add_leg(ch, 'B', 'grey', boot='ivory', boot_top=0.12, r=(2.5, 2.1, 1.7))
    add_leg(ch, 'F', 'grey', boot='ivory', boot_top=0.12, r=(2.5, 2.1, 1.7))
    for sd, z in (('B', 10.6), ('F', 24.6)):
        ch.A('shin' + sd, 'ellipse', 'ivory', z, c=(j['kn' + sd][0] + 0.8 * s, j['kn' + sd][1]), rx=1.9 * s, ry=1.8 * s,
             dim=0.24 if sd == 'B' else 0.0)
        ch.A('shin' + sd, 'capsule', 'oldgold', z + 0.1, p0=lerp2(j['kn' + sd], j['an' + sd], 0.86), p1=lerp2(j['kn' + sd], j['an' + sd], 0.92),
             r0=1.9 * s, line=False, dim=0.24 if sd == 'B' else 0.0)
    ch.robes.append(Robe('cloak', z=26.0, length=1.3, rt=3.3, rs=2.9, flare=1.5, fold='cloak', waist=(-4.8, 4.2), rag=1.6))
    # torso: ivory breastplate, cloak wrapped over shoulders and back, open at the chest
    add_torso(ch, 'ivory', w=1.04, chest=0.6)
    _, TL, PL = frames_of(ch, 1.04)
    ch.A('torso', 'capsule', 'oldgold', 20.4, p0=TL(3.4, -12.0), p1=TL(3.9, -3.0), r0=0.5, flat_shade=2, line=False)
    ch.A('torso', 'poly', 'cloak', 29.0, pts=[TL(-5.6, -15.0), TL(1.2, -15.8), TL(2.0, -13.6), TL(1.0, -8.0), TL(1.4, -1.0),
                                              TL(2.4, 1.4), TL(-4.6, 1.4), TL(-5.4, -5.0), TL(-6.0, -10.0)], bevel=2.0 * s,
         group='wrap')
    ch.A('torso', 'ellipse', 'ivory', 41.2, c=TL(1.2, -12.6), rx=2.6 * s, ry=1.8 * s, group='pauldron')
    ch.A('torso', 'capsule', 'oldgold', 41.3, p0=TL(-0.8, -11.4), p1=TL(3.2, -11.6), r0=0.45 * s, flat_shade=2, line=False,
         group='pauldron')
    add_belt(ch, 'leather', z=29.4, buckle='oldgold', wid=0.9)
    add_sheathed_sword(ch, z=29.6, broken=True, group='sword_sheathed', metal='oldgold', angle=118.0, length=1.1)
    # near arm: wide ragged cloak sleeve over an ivory vambrace; far arm in the cloak
    add_arm(ch, 'B', 'cloak', hand_mat='skin_hood', glove='leather', r=(2.3, 2.0, 1.7), fore_mat='ivory', bell=0.4)
    add_arm(ch, 'F', 'cloak', hand_mat='skin_hood', glove='leather', r=(2.3, 2.0, 1.7), fore_mat='ivory', cuff='oldgold')
    el, wr = j['elF'], j['wrF']
    ch.A('foreF', 'poly', 'cloak', 40.5, pts=[(el[0] - 2.4 * s, el[1] - 1.0 * s), (el[0] + 2.4 * s, el[1] - 1.0 * s),
                                              (el[0] + 2.8 * s, el[1] + 2.8 * s), (el[0] + 1.0 * s, el[1] + 2.2 * s),
                                              (el[0] - 0.4 * s, el[1] + 3.6 * s), (el[0] - 2.6 * s, el[1] + 2.4 * s)], bevel=1.0 * s)
    add_head(ch, skin='skin_hood', hair='h_azel', style='long_azel', beard='grey_full', beard_mat='h_azel', brow='#9d9590')
    add_hood(ch, 'cloak', z=36.5, peak=1.2)
    add_held_sword(ch)
    ch.meta['look'] = ('Azel: tall weary swordsman, ragged grey-brown hooded cloak, grey beard, old ivory-and-gold armour '
                       'glimpsed at chest/forearm/greaves, old sword in a dangling scabbard')
    return ch


def azel_anims(ch):
    j, s = ch.j, ch.s
    b = pz({}, torso=5.0, head=2.0, armF=-14.0, foreF=-26.0, armB=4.0, foreB=-8.0, _hF='grip', root=(0, 0.3))
    A = {}
    A['idle'] = idle(b, durs=(22, 14, 22, 14), amp=0.8)
    A['walk'] = walk_cycle(ch, b, v=0.4, d=8, lift=1.8, arm=8.0, fore=8.0, lean=1.5)
    A['talk'] = talk_cycle(b, [
        {}, dict(armF=-10, foreF=-24, _hF='open', head=-1), dict(armF=-14, foreF=-30, _hF='open', head=-2), dict(head=1),
        dict(armF=-8, foreF=-20, _hF='open'), {}],
        durs=(12, 10, 14, 12, 12, 14), mouth=[True, False, True, False, True, False])
    sl = leg_scale(ch)
    kr = kneel_root(ch, one=True)
    kb = pz(b, root=kr, torso=26.0, head=14.0, _feet=kneel_feet(ch, one=True, fwd=6.0), sheath=40.0)
    kb.pop('_hF', None)
    kn = posed(ch, kb, 'legF', j['knF'])
    A['crouch_help'] = dict(loop=False, frames=[
        (8, add_d(b)),
        (8, pz(b, root=(0.2, kr[1] * 0.5), torso=16.0, head=8.0, _feet={'F': (4.0 * sl, 0, 0), 'B': (-4.0 * sl, -1.4, 30)},
               armF=-30.0, foreF=-20.0, sheath=20.0)),
        (10, P(kb, _hands={'F': (16.0 * s, -6.0), 'B': (kn[0] - 0.5, kn[1] - 1.2)}, _hF='open', z={'foreB': 34, 'handB': 34},
               _hide=['cloak_end'])),
        (60, P(kb, _hands={'F': (16.4 * s, -5.6), 'B': (kn[0] - 0.5, kn[1] - 1.2)}, _hF='open', z={'foreB': 34, 'handB': 34},
               head=16.0, _hide=['cloak_end'])),
    ])
    chest = posed(ch, b, 'torso', frames_of(ch)[1](4.8, -9.8))
    A['salute'] = dict(loop=False, frames=[
        (8, add_d(b)),
        (8, pz(b, _hands={'F': (chest[0] + 2.0, chest[1] + 4.0)}, _hF='fist')),
        (14, pz(b, _hands={'F': (chest[0] + 0.4, chest[1])}, _hF='fist', head=8.0)),
        (60, pz(b, _hands={'F': (chest[0] + 0.4, chest[1])}, _hF='fist', head=18.0, torso=8.0)),
    ])
    A['point'] = dict(loop=False, frames=[
        (8, add_d(b)),
        (6, pz(b, armF=-60.0, foreF=-30.0, _hF='fist', head=-2.0)),
        (40, pz(b, armF=-112.0, foreF=-6.0, handF=-6.0, _hF='point', head=-6.0, torso=3.0)),
    ])
    wb = pz(b, head=-7.0, torso=3.0, armF=-10.0, foreF=-22.0)
    A['watch'] = dict(loop=True, wind=0.5, gust=1.1, frames=[
        (14, wb), (14, P(wb, head=-7.5, scale={'torso': (1.0, 1.02)})), (14, P(wb, head=-8.0, scale={'torso': (1.0, 1.04)})),
        (14, P(wb, head=-7.5, scale={'torso': (1.0, 1.02)}))])
    hilt = posed(ch, b, 'sheath', (j['hip'][0] - 1.0 * s, j['hip'][1] - 2.4 * s))
    gb = pz({}, torso=8.0, head=-4.0, root=(0.0, 2.0), _feet={'F': (5.0 * sl, 0, 0), 'B': (-6.0 * sl, 0, 0)},
            armF=-48.0, foreF=-48.0, weapon_=-24.0, armB=-30.0, foreB=-60.0, _hF='fist', _show=['blade'],
            _hide=['sword_sheathed'], z={'foreB': 34, 'handB': 34})
    A['draw'] = dict(loop=False, frames=[
        (8, add_d(b)),
        (8, pz(b, _hands={'F': (hilt[0] + 0.8, hilt[1] - 0.6)}, _hF='fist', torso=8.0, head=4.0)),
        (5, pz(b, _hands={'F': (hilt[0] + 7.0, hilt[1] - 6.0)}, weapon_=150.0, _hF='fist', _show=['blade'],
               _hide=['sword_sheathed'], torso=4.0, head=0.0, _feet={'F': (2.5 * sl, 0, 0), 'B': (-3.0 * sl, 0, 0)})),
        (5, P(gb, _hands={'F': (12.0, -36.0)}, weapon_=-70.0)),
        (30, gb),
    ])
    A['guard'] = idle(gb, durs=(16, 12, 16, 12), amp=1.0, arm=1.0, extra={'weapon!': -2.0})
    for d, p in A['guard']['frames']:
        p['weapon!'] = gb['weapon!'] - 2.0 * (p.get('scale', {}).get('torso', (1, 1))[1] - 1.0) / 0.045
    return A


register('npc_azel', build_azel, azel_anims)


# ---------------------------------------------------------------- Neb (refugee boy, 10)
def neb_anims(ch):
    b = pz({}, torso=3.0, head=0.0, armF=-10.0, foreF=-36.0, armB=6.0, foreB=-14.0, _hF='grip')
    A = town_base_anims(ch, b, v=0.4, d=6, lift=1.6, arm=14.0, lean=2.5)
    ex = town_extras(ch, b)
    A['cower'] = ex['cower']
    j = ch.j
    HL, TL, _ = frames_of(ch)
    hp = pz(b, torso=-2.0, head=6.0, _hF='grip', _hB='grip', z={'foreB': 34, 'handB': 34})
    c = posed(ch, hp, 'torso', TL(9.0, -8.0))
    hp['_hands'] = {'F': (c[0] + 1.0, c[1]), 'B': (c[0] - 0.4, c[1] + 0.4)}
    A['hold_paper'] = dict(loop=True, frames=[
        (24, hp), (16, P(hp, head=7.0, _hands={'F': (c[0] + 1.3, c[1] - 0.3), 'B': (c[0] - 0.1, c[1] + 0.1)})),
        (24, P(hp, head=7.5)), (16, P(hp, head=7.0, _hands={'F': (c[0] + 1.3, c[1] - 0.3), 'B': (c[0] - 0.1, c[1] + 0.1)}))])
    return A


register('npc_neb', lambda: build_child('npc_neb', neb=True), neb_anims)


# ---------------------------------------------------------------- Orik (royal guard officer)
def add_keys(ch, z=29.4):
    _, _, PL = frames_of(ch)
    s = ch.s
    ch.A('pelvis', 'ellipse', 'iron', z, c=PL(2.2, 0.4), rx=1.1 * s, ry=1.1 * s, group='keys')
    ch.A('pelvis', 'ellipse', 'leather', z + 0.05, c=PL(2.2, 0.4), rx=0.5 * s, ry=0.5 * s, group='keys', line=False)
    for dx, dy, a in ((1.4, 2.6, 0), (2.6, 2.8, 0), (2.0, 3.2, 0)):
        ch.A('pelvis', 'capsule', 'gold', z + 0.1, p0=PL(2.2, 1.2), p1=PL(dx, dy), r0=0.4 * s, group='keys', line=False)


def build_orik():
    s = 1.03
    j = make_joints(s=s, w=1.06)
    cloak = mantle_chain(j, s, name='cloak', top=(-2.6, -35.8), bottom_y=-8.0, n=3, back=2.4, damp=0.84, grav=0.25,
                         drag=0.035, flutter=0.7, stiff=0.2, lim=80)
    ch = NPC('npc_orik', j, mats_npc(), s=s, hs=1.04, chains=[cloak], skin='skin_old')
    add_chain_cloth(ch, cloak, 'navy', z=1.0, back=(4.0, 6.6), front=(2.6, 3.2), hem='gold', hem_w=0.9, dim=0.04)
    add_leg(ch, 'B', 'navy', boot='leather', boot_top=0.3, r=(2.6, 2.15, 1.75))
    add_leg(ch, 'F', 'navy', boot='leather', boot_top=0.3, r=(2.6, 2.15, 1.75))
    for sd, z in (('B', 10.6), ('F', 24.6)):
        ch.A('shin' + sd, 'ellipse', 'steel', z, c=(j['kn' + sd][0] + 0.8 * s, j['kn' + sd][1]), rx=2.0 * s, ry=1.9 * s,
             dim=0.24 if sd == 'B' else 0.0)
    ch.robes.append(Robe('mail', z=25.8, length=0.62, rt=3.1, flare=0.7, waist=(-4.6, 4.4), group='mailskirt'))
    add_torso(ch, 'steel', w=1.1, chest=0.8)
    _, TL, PL = frames_of(ch, 1.1)
    ch.A('torso', 'capsule', 'gold', 20.4, p0=TL(1.0, -12.4), p1=TL(4.4, -10.6), r0=0.5, flat_shade=3, line=False)
    ch.A('torso', 'poly', 'royal', 20.6, pts=[TL(-3.0, -4.6), TL(4.4, -4.6), TL(4.2, -2.0), TL(-3.2, -2.0)], bevel=0.8,
         line=False, group='sash')
    add_belt(ch, 'leather', z=28.6, buckle='gold', wid=1.0, w=1.1)
    add_keys(ch)
    add_sheathed_sword(ch, z=22.6)
    add_arm(ch, 'B', 'steel', glove='leather', r=(2.2, 1.95, 1.65), cuff='gold')
    add_arm(ch, 'F', 'steel', glove='leather', r=(2.2, 1.95, 1.65), cuff='gold')
    sh = j['shF']
    ch.A('armF', 'ellipse', 'steel', 41.0, c=(sh[0] - 0.2 * s, sh[1] - 0.2 * s), rx=3.6 * s, ry=2.9 * s, group='pauldron')
    ch.A('armF', 'ellipse', 'steel', 40.8, c=(sh[0] + 0.2 * s, sh[1] + 2.4 * s), rx=2.8 * s, ry=1.6 * s, group='pauldron')
    ch.A('armF', 'capsule', 'gold', 41.2, p0=(sh[0] - 3.0 * s, sh[1] + 1.6 * s), p1=(sh[0] + 2.8 * s, sh[1] + 1.4 * s), r0=0.4 * s,
         flat_shade=2, line=False, group='pauldron')
    add_head(ch, skin='skin_old', hair='h_grey', style='crop', beard='stubble', beard_mat='h_grey', brow='#3b3339', jaw=1.12)
    ch.meta['look'] = 'Orik: 40s officer, cropped greying hair + stubble, steel half-plate with gold trim, dark-blue cloak, keys, sword'
    return ch


def orik_anims(ch):
    j, s = ch.j, ch.s
    b = pz({}, torso=-1.0, head=-1.5, armF=-6.0, foreF=-12.0, armB=4.0, foreB=-10.0, _feet={'F': (1.0, 0, 0), 'B': (-1.2, 0, 0)})
    A = {}
    A['idle'] = idle(b, durs=(18, 12, 18, 12))
    A['walk'] = walk_cycle(ch, b, v=0.48, d=7, lift=2.2, arm=12.0, fore=10.0, lean=1.5)
    A['talk'] = talk_cycle(b, [
        {}, dict(armF=-22, foreF=-30, _hF='open'), dict(armF=-28, foreF=-40, head=-2, _hF='point'),
        dict(armF=-10, foreF=-14, head=1), dict(armF=-24, foreF=-36, _hF='open', head=-1), dict(armF=-4, foreF=-6)],
        durs=(9, 9, 12, 9, 11, 9), mouth=[True, False, True, False, True, False])
    # pat: taps the shoulder of someone standing in front (their shoulder ~ (15, -34))
    tgt = (15.0 * s, -33.0 * s)
    A['pat'] = dict(loop=False, frames=[
        (8, add_d(b)),
        (8, pz(b, _hands={'F': (tgt[0] - 1.0, tgt[1] - 2.6)}, _hF='open', torso=2.0, head=0.0)),
        (5, pz(b, _hands={'F': (tgt[0], tgt[1])}, _hF='open', torso=3.0, head=1.0)),
        (6, pz(b, _hands={'F': (tgt[0] - 0.4, tgt[1] - 2.4)}, _hF='open', torso=2.5, head=1.0)),
        (5, pz(b, _hands={'F': (tgt[0], tgt[1])}, _hF='open', torso=3.0, head=1.0)),
        (12, pz(b, _hands={'F': (tgt[0] - 0.6, tgt[1] - 0.8)}, _hF='open', torso=2.0, head=0.0)),
        (12, add_d(b)),
    ])
    zz = {'foreB': 34, 'handB': 34}
    A['seal'] = dict(loop=False, frames=[
        (8, add_d(b)),
        (8, pz(b, _hands={'F': (11.0, -30.0), 'B': (9.0, -36.0)}, _hF='open', _hB='open', z=zz, torso=3.0)),
        (8, pz(b, _hands={'F': (12.0, -31.0), 'B': (11.0, -31.4)}, _hF='grip', _hB='grip', z=zz, torso=4.0)),
        (8, pz(b, _hands={'F': (12.0, -31.0, 1, -150), 'B': (11.0, -31.4)}, _hF='fist', _hB='grip', z=zz, torso=4.0,
               head=2.0)),
        (24, pz(b, _hands={'F': (11.6, -30.4, 1, -170), 'B': (10.6, -30.8)}, _hF='fist', _hB='fist', z=zz, torso=4.0,
                head=4.0)),
        (12, add_d(b)),
    ])
    return A


register('npc_orik', build_orik, orik_anims)


# ---------------------------------------------------------------- wounded soldier, bell monk
def build_soldier_hurt():
    s = 1.0
    j = make_joints(s=s, w=1.04)
    ch = NPC('npc_soldier_hurt', j, mats_npc(), s=s, hs=1.04, skin='skin')
    add_leg(ch, 'B', 'grey', boot='leather', boot_top=0.36, r=(2.6, 2.15, 1.75))
    add_leg(ch, 'F', 'grey', boot='leather', boot_top=0.36, r=(2.6, 2.15, 1.75))
    ch.robes.append(Robe('linen', z=25.6, length=0.7, rt=3.0, flare=0.6, waist=(-4.6, 4.4), group='gambeson'))
    ch.robes.append(Robe('royal', z=26.0, length=0.55, rt=2.9, flare=0.9, waist=(-3.6, 4.6), rag=1.2))
    add_torso(ch, 'linen', w=1.06, chest=0.6)
    _, TL, PL = frames_of(ch, 1.06)
    ch.A('torso', 'poly', 'royal', 20.6, pts=[TL(-3.8, -13.8), TL(1.2, -14.2), TL(3.8, -12.4), TL(4.9, -8.6), TL(4.4, -4.6),
                                              TL(4.2, 0.8), TL(-3.6, 0.8), TL(-4.3, -4.6), TL(-4.6, -9.6)], bevel=2.2 * s,
         group='tabard_top')
    ch.A('torso', 'capsule', 'gold', 20.8, p0=TL(2.6, -11.4), p1=TL(2.9, -6.0), r0=0.5, flat_shade=3, line=False,
         group='tabard_top')
    ch.decal('torso', TL(3.6, -3.4), '#46202a', ['royal'], None)
    ch.decal('torso', TL(3.2, -2.6), '#46202a', ['royal'], None)
    for y in (-9.0, -5.0):
        ch.decal('torso', TL(-3.0, y), '#7e705f', ['linen'], None)
    add_belt(ch, 'leather', z=28.6, buckle='steel', wid=1.0, w=1.06)
    add_arm(ch, 'B', 'linen', r=(2.15, 1.9, 1.6), cuff='leather')
    add_arm(ch, 'F', 'linen', r=(2.15, 1.9, 1.6), cuff='leather')
    sh, el = j['shF'], j['elF']
    ch.A('armF', 'capsule', 'paper', 40.4, p0=lerp2(sh, el, 0.5), p1=lerp2(sh, el, 0.6), r0=2.2 * s, line=False,
         group='armband')
    ch.decal('armF', lerp2(sh, el, 0.55), '#6e2e35', ['paper'], None)
    add_head(ch, skin='skin', hair='h_brown', style='short', brow='#3e2a20', beard='stubble', beard_mat='h_brown')
    add_bandage(ch)
    ch.meta['look'] = 'Wounded soldier: bandaged head and arm, torn royal-blue tabard over a quilted gambeson, sits slumped'
    return ch


def soldier_hurt_anims(ch):
    j, s = ch.j, ch.s
    HL, TL, _ = frames_of(ch)
    sit = pz({}, root=(-1.0, 18.0), pelvis=-8.0, torso=-14.0, head=16.0, _feet={'F': (7.6, 0.0, 0.0), 'B': (14.0, 0.0, -6.0)},
             _eyes='closed')
    w = posed(ch, sit, 'torso', TL(4.6, -3.0))
    kn = posed(ch, sit, 'legF', j['knF'])
    sit['_hands'] = {'F': (w[0] + 0.6, w[1]), 'B': (kn[0] - 1.0, kn[1] - 1.0)}
    sit['z'] = {'foreB': 34, 'handB': 34}
    A = {}
    A['idle'] = dict(loop=True, frames=[
        (26, sit), (18, P(sit, scale={'torso': (1.0, 1.035)}, head=15.0)), (26, P(sit, scale={'torso': (1.0, 1.06)}, head=14.0)),
        (18, P(sit, scale={'torso': (1.0, 1.035)}, head=15.0))])
    t = P(sit, head=4.0, _eyes='open')
    A['talk'] = dict(loop=True, frames=[
        (14, P(t, _mouth=True)), (12, P(t, head=5.0)), (14, P(t, _mouth=True, head=3.0,
                                                           _hands={'F': sit['_hands']['F'], 'B': (kn[0] + 3.0, kn[1] - 4.0)},
                                                           _hB='open')),
        (16, P(t, head=6.0))])
    st = pz({}, torso=12.0, head=2.0, _hands={'F': (4.6, -24.0)}, armB=10.0, foreB=-20.0, root=(0, 0.8))
    wk = walk_cycle(ch, st, v=0.28, d=9, lift=1.2, arm=0.0, fore=0.0, lean=2.0, arms=False, stride=0.8)
    for i, (d, p) in enumerate(wk['frames']):
        c = math.cos(2 * math.pi * i / 8)
        p['_hands'] = {'F': (4.6, -24.0 + 0.4 * c)}
        p['armB'] = 10.0 - 10.0 * c
        p['torso'] = 12.0 + 4.0 * max(0.0, -c)          # dips on the bad (far) leg
        p['head'] = 2.0 + 3.0 * max(0.0, -c)
    wk['frames'] = [(d + (4 if i in (2, 3) else 0), p) for i, (d, p) in enumerate(wk['frames'])]
    A['walk'] = wk
    A['stand'] = idle(st, durs=(20, 14, 20, 14), amp=1.4)
    return A


def build_monk():
    s = 0.99
    j = make_joints(s=s, w=1.0)
    ch = NPC('npc_monk', j, mats_npc(), s=s, hs=1.04, skin='skin')
    add_feet_only(ch, 'leather', toe=3.8)
    add_leg(ch, 'B', 'habit', r=(2.4, 2.0, 1.6), shoe='leather', toe=3.8)
    add_leg(ch, 'F', 'habit', r=(2.4, 2.0, 1.6), shoe='leather', toe=3.8)
    ch.robes.append(Robe('habit', z=26.0, length=1.92, rt=3.2, rs=2.7, flare=1.1, fold='habit', waist=(-4.6, 4.4)))
    add_torso(ch, 'habit', w=1.02, collar='round', collar_mat='habit')
    add_hood(ch, 'habit', down=True)
    add_belt(ch, 'rope', z=28.6, buckle=None, wid=0.6)
    _, TL, PL = frames_of(ch)
    ch.A('tabard', 'capsule', 'rope', 28.7, p0=(j['hip'][0] + 3.6 * s, j['waist'][1] + 1.0 * s),
         p1=(j['hip'][0] + 3.9 * s, j['waist'][1] + 9.0 * s), r0=0.45 * s, group='belt', line=False)
    ch.A('tabard', 'ellipse', 'rope', 28.8, c=(j['hip'][0] + 3.9 * s, j['waist'][1] + 9.4 * s), rx=0.7 * s, ry=0.7 * s,
         group='belt', line=False)
    add_arm(ch, 'B', 'habit', r=(2.1, 1.9, 1.6), bell=0.9)
    add_arm(ch, 'F', 'habit', r=(2.1, 1.9, 1.6), bell=0.9)
    add_head(ch, skin='skin', hair='h_brown', style='tonsure', brow='#3e2a20')
    ch.poles.append(Pole('F', length=96.0, below=5.0, r=0.62, mat='rope', z=41.4, group='rope'))
    ch.hidden.add('rope')
    ch.meta['look'] = 'Bell-monastery monk: grey habit, hood down, tonsure, rope belt; pull_rope adds the bell rope'
    return ch


def monk_anims(ch):
    zz = {'foreB': 34, 'handB': 34}
    b = pz({}, torso=3.0, head=2.0, _hands={'F': (4.4, -25.4), 'B': (3.6, -25.0)}, z=zz, _pole='none')
    A = {}
    A['idle'] = idle(b, durs=(22, 14, 22, 14), arm=0.0)
    wk = walk_cycle(ch, b, v=0.36, d=8, lift=1.6, arm=0.0, fore=0.0, lean=1.0, arms=False)
    for d, p in wk['frames']:
        p['_pole'] = 'none'
    A['walk'] = wk
    A['talk'] = talk_cycle(pz({}, torso=2.0, head=0.0, _hands={'B': (3.6, -25.0)}, armF=-10.0, foreF=-36.0, z=zz,
                              _pole='none'), [
        {}, dict(armF=-14, foreF=-24, _hF='open'), dict(armF=-18, foreF=-32, head=-2, _hF='open'),
        dict(armF=-6, foreF=-6, head=1), dict(armF=-14, foreF=-26, _hF='open'), {}],
        durs=(10, 10, 12, 10, 12, 10), mouth=[True, False, True, False, True, False])
    pr = dict(_show=['rope'], _pole='carry', _pole_ang=0.0, _hF='fist', _hB='fist', z=zz)
    A['pull_rope'] = dict(loop=True, frames=[
        (10, pz({}, torso=-4.0, head=-10.0, _hands={'F': (4.2, -55.0), 'B': (4.2, -49.0)},
                _feet={'F': (0.6, -1.0, 16), 'B': (-0.6, -1.2, 18)}, root=(0, -1.0), **pr)),
        (7, pz({}, torso=6.0, head=-2.0, _hands={'F': (4.4, -44.0), 'B': (4.4, -38.0)}, root=(0, 1.0), **pr)),
        (12, pz({}, torso=16.0, head=8.0, _hands={'F': (5.2, -31.0), 'B': (5.2, -25.0)}, root=(0.4, 4.6), **pr)),
        (10, pz({}, torso=6.0, head=0.0, _hands={'F': (4.6, -43.0), 'B': (4.6, -37.0)}, root=(0, 1.4), **pr)),
    ])
    return A


register('npc_soldier_hurt', build_soldier_hurt, soldier_hurt_anims)
register('npc_monk', build_monk, monk_anims, box=(-40, -104, 80, 108))
