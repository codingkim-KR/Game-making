# Human enemies and bosses of the prologue + chapter 1 (K-GAT remnant soldiers, K-PAL training yard,
# Raul, Rowen).  Built on a scalable copy of the humanoid rig (humanoid.py / knight_anims.py are only
# imported, never modified).
#
# Conventions (same as knight_anims.py): facing right, feet at y=0, y down; pose keys are bone deltas
# in degrees (+ = clockwise on screen), 'bone!' = absolute rotation, 'root' = pelvis offset.
# Extra pose keys resolved by resolve() before rendering:
#   fF / fB : (x, lift[, foot_angle])  ankle targets for the near / far leg (leg IK, knee forward)
#   hF / hB : (x, y[, bend])           wrist targets for the near / far arm (arm IK, elbow back)
#   gB      : d                        far hand grips the near hand's weapon d px along the blade axis
#   gF      : d                        near hand grips the far hand's pole d px along its axis
#   ground  : True                     shift root.y so the lowest point of the body touches y=0
#   hide    : (group, ...)             groups not drawn in this frame
#   v       : (vx, vy)                 body velocity for the cloth simulation (px/tick)
# Animations are lists of (ticks, pose); attacks carry hit=(i, j) (active frames i..j-1), optional
# hits=[(i, j), ...], parts (groups whose bbox is the hit box) and shoot (frame index).
import math
import numpy as np
from rig import Skeleton, Character, Material, apply, shape_bbox
from humanoid import J, mats_erne
from knight_anims import P


def T(s):
    return int(round(s * 60))


def split(total, weights):
    """integer ticks (>=1 each) in proportion to weights, summing exactly to total"""
    w = [float(x) for x in weights]
    s = sum(w)
    raw = [total * x / s for x in w]
    out = [max(1, int(math.floor(r))) for r in raw]
    rem = total - sum(out)
    order = sorted(range(len(w)), key=lambda i: -(raw[i] - math.floor(raw[i])))
    k = 0
    while rem > 0:
        out[order[k % len(out)]] += 1; rem -= 1; k += 1
    while rem < 0:
        i = max(range(len(out)), key=lambda i: out[i])
        out[i] -= 1; rem += 1
    return out


def attack(W, A, R, windup, active, recovery, **kw):
    """windup/active/recovery: lists of (weight, pose).  Ticks follow MJ's windup/active/recovery."""
    fr = []
    for total, part in ((W, windup), (A, active), (R, recovery)):
        ticks = split(total, [w for w, _ in part])
        fr += [(t, p) for t, (_, p) in zip(ticks, part)]
    a = dict(loop=False, frames=fr, hit=(len(windup), len(windup) + len(active)))
    a.update(kw)
    return a


# ------------------------------------------------------------------ materials
def M(ramp, cut=None, **kw):
    kw.setdefault('amb', 0.24)
    kw.setdefault('rim', 0.2)
    return Material(ramp, cut=cut, **kw)


C5 = [0.25, 0.45, 0.66, 0.88]
C4 = [0.3, 0.5, 0.75]


def mats_remnant():
    """abandoned-world soldiers: dark iron, rust, mud leather, faded grey-green / ochre / grey cloth"""
    return {
        'iron': M(['#141218', '#26232a', '#3b3739', '#575049', '#7a7066', '#9c9286'],
                  cut=[0.22, 0.40, 0.58, 0.78, 0.97], spec=0.3, shine=8, rim=0.3, amb=0.16),
        'rust': M(['#1c1210', '#33221a', '#4c3424', '#654731', '#7b5c44'], cut=C5, amb=0.2),
        'leather': M(['#18110d', '#2d2119', '#453325', '#5f4834', '#7a6147'], cut=C5),
        'cloth': M(['#171916', '#2a2e28', '#42473d', '#5d6354', '#7a816b'], cut=C5),
        'ochre': M(['#1f1810', '#3b2e1c', '#5b472a', '#7a623c', '#977e50'], cut=C5),
        'grey': M(['#18181b', '#2c2c31', '#45454a', '#626160', '#827e78'], cut=C5),
        'flag': M(['#221f1c', '#3f3a33', '#5f584b', '#827966', '#a2977d'], cut=C5),
        'skin': M(['#262325', '#433e40', '#625b5c', '#81797a'], cut=C4, amb=0.28),
        'wood': M(['#1c140e', '#34271b', '#504029', '#6d573a', '#88704d'], cut=C5),
        'rope': M(['#2a2016', '#4b3b27', '#6d5b3d', '#8b7752'], cut=C4),
        'blade': M(['#25262c', '#45474e', '#6b6d72', '#95979a', '#bcbcb8'], cut=[0.25, 0.45, 0.66, 0.9],
                   spec=0.5, shine=14, rim=0.3, amb=0.22),
        'grain': M(['#2a2116', '#4a3c27', '#6c5a3a', '#8e7c50', '#aa9a68'], cut=C5),
        'wheat': M(['#5a4524', '#8a6d3a', '#b0935a'], cut=[0.4, 0.7]),
        'coat': M(['#1b1b20', '#2f2f35', '#48484e', '#67666a', '#88857f', '#a8a297'],
                  cut=[0.2, 0.38, 0.56, 0.76, 0.95], amb=0.22),
        'wine': M(['#1a0b0f', '#321219', '#4c1a21', '#66282b'], cut=C4, amb=0.26),
        'brass': M(['#241a12', '#47351f', '#6f5531', '#987a47', '#b99c62'], cut=C5, spec=0.4, shine=8),
        'emblem': M(['#4c4840', '#76705f', '#9b937c', '#bab099'], cut=C4, amb=0.3),
        'dark': M(['#0b0910', '#0b0910'], cut=[2]),
        'eye': M(['#a9b9b6', '#a9b9b6'], cut=[2]),
    }


def mats_kingdom():
    m = mats_erne()     # steel, gold, cloth (ivory), scarf, red, leather, dark, blade
    m.update({
        'ivory': m['cloth'],
        'linen': M(['#3a3128', '#6e604c', '#a3916f', '#cbbd98', '#e6dcbc'], cut=C5, amb=0.25),
        'pad': M(['#3b3129', '#6a5a47', '#998468', '#c0ac8b', '#dac9a8'], cut=C5, amb=0.25),
        'blue': M(['#0f1430', '#1c2a60', '#2b4396', '#3e60c0', '#6889da'], cut=C5, amb=0.25),
        'brown': M(['#1e1512', '#37271e', '#533b2d', '#6f523d', '#8b6b50'], cut=C5),
        'wood': M(['#2b1c10', '#4d3219', '#74502a', '#9c7240', '#bf9157'], cut=C5),
        'skin': M(['#4a2e26', '#7e5040', '#b47c60', '#d9a684', '#eec7a4'], cut=[0.22, 0.42, 0.66, 0.9], amb=0.46, rim=0.15),
        'hair': M(['#120d0e', '#221917', '#372821', '#4c372c'], cut=C4),
        'hairg': M(['#3a383c', '#615f64', '#8d8a8e', '#b9b6b8'], cut=C4),
        'wicker': M(['#3a2a14', '#664c26', '#94763c', '#bc9c56', '#d6bb76'], cut=C5),
        'white': M(['#6c6860', '#a6a196', '#d6d1c4', '#f2efe6'], cut=C4, amb=0.3),
        'eye': M(['#1a1418', '#1a1418'], cut=[2]),
        'scar': M(['#8a5a4a', '#8a5a4a'], cut=[2]),
    })
    return m


# ------------------------------------------------------------------ figure (scaled rig copy)
class Fig:
    """humanoid skeleton scaled by (sx, sy) with extra bones: shield / pole (far hand), back (torso),
    tabard + skirtB (pelvis), cape chain (torso) and optional extra chains."""

    def __init__(self, mats, sx=1.0, sy=1.0, cape=None, skirt=None, pennant=None):
        self.sx, self.sy = sx, sy
        j = {k: (v[0] * sx, v[1] * sy) for k, v in J.items()}
        self.j = j
        s = Skeleton()
        s.add('pelvis', None, j['hip'], -90)
        s.add('torso', 'pelvis', j['waist'], -90)
        s.add('head', 'torso', j['neck'], -90)
        s.add('armF', 'torso', j['shF'], 90); s.add('foreF', 'armF', j['elF'], 90); s.add('handF', 'foreF', j['wrF'], 90)
        s.add('armB', 'torso', j['shB'], 90); s.add('foreB', 'armB', j['elB'], 90); s.add('handB', 'foreB', j['wrB'], 90)
        self.hcF = self.P(2.1, -19.6)        # near hand centre (weapon grip)
        self.hcB = self.P(-0.9, -19.8)       # far hand centre
        s.add('weapon', 'handF', self.hcF, 0)
        s.add('shield', 'handB', self.hcB, 0)
        s.add('pole', 'handB', self.hcB, 0)
        s.add('legF', 'pelvis', j['hipF'], 90); s.add('shinF', 'legF', j['knF'], 90); s.add('footF', 'shinF', j['anF'], 0)
        s.add('legB', 'pelvis', j['hipB'], 90); s.add('shinB', 'legB', j['knB'], 90); s.add('footB', 'shinB', j['anB'], 0)
        s.add('tabard', 'pelvis', self.P(1.0, -23.0), 90)
        s.add('skirtB', 'pelvis', self.P(-1.8, -23.0), 90)
        s.add('back', 'torso', self.P(-3.4, -30.0), -90)
        self.chains = []
        if cape:      # list of rest points, first = attach on the torso
            self._chain(s, 'cape', 'torso', cape, lo=76, hi=272)
        if skirt:     # back coat panel hanging from the pelvis
            self._chain(s, 'skirt', 'pelvis', skirt, lo=84, hi=205, drag=0.03)
        if pennant:   # banner on the back pole
            self._chain(s, 'pen', 'back', pennant, lo=-260, hi=260, drag=0.05)
        self.skel = s
        self.ch = Character(s, mats)
        self.tip = None      # (bone, tip rest point, base rest point) for slash trails
        self.muzzle = None

    def bone(self, name, parent, pivot, raw=False):
        self.skel.add(name, parent, pivot if raw else self.P(*pivot), 0)

    def _chain(self, s, name, parent, pts, lo, hi, drag=0.035):
        pts = [self.P(*p) for p in pts]
        bones, dirs = [], []
        for k in range(len(pts) - 1):
            b = '%s%d' % (name, k)
            s.add(b, parent if k == 0 else bones[-1], pts[k], 90)
            bones.append(b)
            dx, dy = pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]
            dirs.append((math.degrees(math.atan2(dy, dx)), math.hypot(dx, dy)))
        self.chains.append(dict(name=name, parent=parent, bones=bones, pts=pts, dirs=dirs, lo=lo, hi=hi, drag=drag))

    # scaled authoring helpers (coordinates of the 48 px reference figure)
    def P(self, x, y):
        return (x * self.sx, y * self.sy)

    def cap(self, bone, mat, z, p0, p1, r0, r1=None, raw=False, **kw):
        if not raw:
            p0, p1 = self.P(*p0), self.P(*p1)
            r0 = r0 * self.sx; r1 = None if r1 is None else r1 * self.sx
        return self.ch.add(bone, 'capsule', mat, z, p0=p0, p1=p1, r0=r0, r1=r0 if r1 is None else r1, **kw)

    def ell(self, bone, mat, z, c, rx, ry, rot=0, raw=False, **kw):
        if not raw:
            c = self.P(*c); rx *= self.sx; ry *= self.sy
        return self.ch.add(bone, 'ellipse', mat, z, c=c, rx=rx, ry=ry, rot=rot, **kw)

    def poly(self, bone, mat, z, pts, raw=False, **kw):
        if not raw:
            pts = [self.P(*p) for p in pts]
        return self.ch.add(bone, 'poly', mat, z, pts=pts, **kw)

    # weapon authoring relative to the near hand centre (raw px, blade along +x)
    def W(self, dx, dy):
        return (self.hcF[0] + dx, self.hcF[1] + dy)

    def Wb(self, dx, dy):      # relative to the far hand centre (shield / pole)
        return (self.hcB[0] + dx, self.hcB[1] + dy)


# ------------------------------------------------------------------ pose resolution (IK)
def _ik2(S, Tg, L1, L2, bend):
    dx, dy = Tg[0] - S[0], Tg[1] - S[1]
    d = math.hypot(dx, dy)
    d = max(abs(L1 - L2) + 1e-3, min(L1 + L2 - 1e-3, d))
    base = math.atan2(dy, dx)
    ca = (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)
    a = math.acos(max(-1.0, min(1.0, ca)))
    t1 = base - a * bend
    K = (S[0] + L1 * math.cos(t1), S[1] + L1 * math.sin(t1))
    t2 = math.atan2(Tg[1] - K[1], Tg[0] - K[0])
    return math.degrees(t1), math.degrees(t2)


def _seg(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), math.hypot(b[0] - a[0], b[1] - a[1])


def _acc(bones, name):
    return math.degrees(bones[name][1])


def resolve(fig, pose):
    """turn IK targets into bone deltas (in place) and return the pose"""
    j = fig.j
    sk = fig.skel
    # legs
    for side in ('F', 'B'):
        key = 'f' + side
        if key not in pose:
            continue
        spec = pose[key]
        x, lift = spec[0], spec[1]
        fa = spec[2] if len(spec) > 2 else 0.0
        bones = sk.solve(pose)
        Mp = bones['pelvis'][0]
        ap = _acc(bones, 'pelvis')
        hip, kn, an = j['hip' + side], j['kn' + side], j['an' + side]
        H = apply(Mp, hip)
        r1, L1 = _seg(hip, kn)
        r2, L2 = _seg(kn, an)
        t1, t2 = _ik2(H, (x, an[1] - lift), L1, L2, 1)
        d1 = t1 - r1 - ap
        d2 = t2 - r2 - ap - d1
        pose['leg' + side] = d1
        pose['shin' + side] = d2
        pose['foot' + side] = fa - (ap + d1 + d2)
    # arms
    for side, key in (('F', 'hF'), ('B', 'hB')):
        if key not in pose:
            continue
        spec = pose[key]
        _arm(fig, pose, side, (spec[0], spec[1]), spec[2] if len(spec) > 2 else -1)
    if 'gB' in pose:
        bones = sk.solve(pose)
        Mw = bones['weapon'][0]
        tgt = apply(Mw, (fig.hcF[0] + pose['gB'], fig.hcF[1]))
        _arm(fig, pose, 'B', tgt, pose.get('gBb', -1), hand=True)
    if 'gF' in pose:
        bones = sk.solve(pose)
        Mw = bones['pole'][0]
        tgt = apply(Mw, (fig.hcB[0] + pose['gF'], fig.hcB[1]))
        _arm(fig, pose, 'F', tgt, pose.get('gFb', -1), hand=True)
    if 'restleg' in pose:       # (bone, rest length): stretch it straight down to the floor
        b, L = pose['restleg']
        bones = sk.solve(pose)
        piv = apply(bones[b][0], sk.bones[b].pivot)
        sc = dict(pose.get('scale', {}))
        sc[b] = (1.0, max(0.2, -piv[1] / L))
        pose['scale'] = sc
    if pose.get('ground'):
        lo = body_extent(fig, pose)[3]
        rx, ry = pose.get('root', (0, 0))
        pose['root'] = (rx, ry - lo)
    if fig.tip and 'weapon!' in pose and not pose.get('noclamp'):
        # never push the blade through the floor: swing it toward horizontal until the tip clears y=-0.5
        bones = sk.solve(pose)
        M_ = bones['weapon'][0]
        tx, ty = apply(M_, fig.tip[1])
        if ty > -0.5:
            px, py = apply(M_, fig.hcF)
            L = math.hypot(fig.tip[1][0] - fig.hcF[0], fig.tip[1][1] - fig.hcF[1])
            s = max(-1.0, min(1.0, (-0.5 - py) / L))
            a = math.degrees(math.asin(s))
            cur = pose['weapon!']
            pose['weapon!'] = a if math.cos(math.radians(cur)) >= 0 else 180 - a
    return pose


def _arm(fig, pose, side, tgt, bend, hand=False):
    j = fig.j
    bones = fig.skel.solve(pose)
    Mt = bones['torso'][0]
    at = _acc(bones, 'torso')
    sh, el, wr = j['sh' + side], j['el' + side], j['wr' + side]
    S = apply(Mt, sh)
    r1, L1 = _seg(sh, el)
    r2, L2 = _seg(el, wr)
    if hand:
        # aim the hand centre (0.8 px past the wrist) at the target
        dx, dy = tgt[0] - S[0], tgt[1] - S[1]
        d = math.hypot(dx, dy) or 1.0
        tgt = (tgt[0] - dx / d * 0.8 * fig.sy, tgt[1] - dy / d * 0.8 * fig.sy)
    t1, t2 = _ik2(S, tgt, L1, L2, bend)
    d1 = t1 - r1 - at
    d2 = t2 - r2 - at - d1
    pose['arm' + side] = d1
    pose['fore' + side] = d2


def shape_points(s):
    g = s.geo
    if s.kind == 'poly':
        return list(g['pts'])
    if s.kind == 'capsule':
        r = max(g['r0'], g.get('r1', g['r0']))
        out = []
        for (cx, cy) in (g['p0'], g['p1']):
            for k in range(8):
                a = k * math.pi / 4
                out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        return out
    cx, cy = g['c']; rx, ry = g['rx'], g['ry']; rot = math.radians(g.get('rot', 0))
    out = []
    for k in range(12):
        a = k * math.pi / 6
        lx, ly = rx * math.cos(a), ry * math.sin(a)
        out.append((cx + lx * math.cos(rot) - ly * math.sin(rot), cy + lx * math.sin(rot) + ly * math.cos(rot)))
    return out


def part_points(fig, pose, groups=None, bones_only=None, hide=()):
    bones = fig.skel.solve(pose)
    pts = []
    for s in fig.ch.shapes:
        if s.group in hide or s.bone in hide:
            continue
        if groups is not None and s.group not in groups and s.bone not in groups:
            continue
        if s.bone not in bones:
            continue
        M_ = bones[s.bone][0]
        pts += [apply(M_, p) for p in shape_points(s)]
    return pts


def body_extent(fig, pose):
    pts = part_points(fig, pose, hide=tuple(pose.get('hide', ())) + ('pen', 'cape', 'skirt', 'weapon', 'pole',
                                                                    'flagback'))
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


# ------------------------------------------------------------------ secondary motion (cloth chains)
def _clamp_ang(ang, lo, hi):
    # keep ang (deg) inside [lo, hi] (hi may exceed 180)
    a = ang
    while a < lo:
        a += 360
    while a > hi + 1e-9:
        a -= 360
    if lo <= a <= hi:
        return a
    # outside: snap to the nearer limit
    dlo = min(abs((ang - lo + 180) % 360 - 180), 360)
    dhi = min(abs((ang - hi + 180) % 360 - 180), 360)
    return lo if dlo < dhi else hi


def simulate(fig, anim, loops=3, wind=0.0):
    """verlet cloth chains (cape / back skirt / pennant), copied and generalised from
    knight_anims.simulate; also sets the tabard (front skirt) to follow the leading thigh."""
    frames = anim['frames']
    vel0 = anim.get('vel', (0, 0))
    wind = anim.get('wind', getattr(fig, 'wind', wind))
    nl = loops if anim.get('loop') else 1
    for chn in fig.chains:
        pts = prev = None
        out = [None] * len(frames)
        t = 0
        for lp in range(nl):
            for fi, (dur, pose) in enumerate(frames):
                bones = fig.skel.solve(pose)
                M_ = bones[chn['parent']][0]
                ax, ay = apply(M_, chn['pts'][0])
                vx, vy = pose.get('v', vel0)
                if pts is None:
                    pts = [(ax, ay)]
                    for ang, L in chn['dirs']:
                        x, y = pts[-1]
                        pts.append((x + L * math.cos(math.radians(ang)), y + L * math.sin(math.radians(ang))))
                    prev = list(pts)
                for tick in range(dur):
                    t += 1
                    fl = math.sin(t * 0.37) * 0.06 + math.sin(t * 0.91) * 0.04
                    new = [(ax, ay)]
                    for k in range(1, len(pts)):
                        x, y = pts[k]; px_, py_ = prev[k]
                        dxv, dyv = (x - px_) * 0.86, (y - py_) * 0.86
                        air_x = -vx * 0.55 - wind
                        air_y = -vy * 0.30
                        kd = chn['drag'] * k
                        nx = x + dxv + (air_x - dxv) * kd + fl * k * 0.4
                        ny = y + dyv + 0.22 + (air_y - dyv) * kd * 0.5
                        new.append((nx, ny))
                    for it in range(4):
                        new[0] = (ax, ay)
                        for k in range(1, len(new)):
                            x0, y0 = new[k - 1]; x1, y1 = new[k]
                            L = chn['dirs'][k - 1][1]
                            ang = _clamp_ang(math.degrees(math.atan2(y1 - y0, x1 - x0)), chn['lo'], chn['hi'])
                            new[k] = (x0 + L * math.cos(math.radians(ang)), y0 + L * math.sin(math.radians(ang)))
                    prev = pts
                    pts = new
                    if tick == 0 and lp == nl - 1:
                        out[fi] = list(pts)
        for fi, (dur, pose) in enumerate(frames):
            c = out[fi]
            dr = pose.get('drape')
            if dr is not None:       # cloth follows the body rigidly (lying / kneeling poses)
                acc = math.degrees(fig.skel.solve(pose)[chn['parent']][1])
                ex = dr.get(chn['name'], [0] * len(chn['bones'])) if isinstance(dr, dict) else dr
                for k, b in enumerate(chn['bones']):
                    pose[b + '!'] = acc + (ex[k] if k < len(ex) else 0)
                continue
            for k, b in enumerate(chn['bones']):
                (x0, y0), (x1, y1) = c[k], c[k + 1]
                ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
                pose[b + '!'] = ang - chn['dirs'][k][0]
    for dur, pose in frames:
        if 'tabard' not in pose:
            lf, lb = pose.get('legF', 0), pose.get('legB', 0)
            pose['tabard'] = 0.7 * min(lf, lb, 0) + 0.2 * max(lf, lb, 0)
        if 'skirtB' not in pose:
            lf, lb = pose.get('legF', 0), pose.get('legB', 0)
            pose['skirtB'] = 0.5 * max(lf, lb, 0) + 0.25 * min(lf, lb, 0)
    return anim


# ------------------------------------------------------------------ shared limb builders
FAR = 0.24


def legs(F, thigh, shin, boot, rth=(2.7, 2.2), rsh=(2.2, 1.85), knee=None, greave=None, cuff=None,
         wrap=None, big_boot=1.0):
    """both legs. knee/greave/cuff/wrap: material names for optional armour pieces."""
    for side, z, dim in (('B', 10, FAR), ('F', 24, 0.0)):
        hx = 0.9 if side == 'F' else -1.4
        kx = 1.2 if side == 'F' else -1.3
        ax = 0.9 if side == 'F' else -1.6
        F.cap('leg' + side, thigh, z, (hx, -21.5), (kx, -12.2), rth[0], rth[1], dim=dim)
        F.cap('shin' + side, shin, z, (kx, -12.0), (ax, -3.0), rsh[0], rsh[1], dim=dim)
        if greave:
            F.poly('shin' + side, greave, z + 0.3, [(kx - 1.0, -11.0), (kx + 2.5, -11.4), (ax + 2.6, -5.6),
                                                     (ax + 2.2, -3.4), (ax - 1.6, -3.6), (kx - 1.4, -7.0)],
                   bevel=1.4, dim=dim)
        if wrap:
            for yy in (-9.6, -7.4, -5.2):
                F.cap('shin' + side, wrap, z + 0.4, (kx - 2.0 * 0.95, yy - 0.5), (kx + 2.0, yy + 0.4), 0.55,
                      dim=dim, line=False, flat_shade=1)
        if knee:
            F.ell('shin' + side, knee, z + 0.6, (kx + 0.9, -12.1), 2.2, 2.0, dim=dim)
        bb = big_boot
        F.poly('foot' + side, boot, z + 0.4, [(ax - 2.5 * bb, -3.8 * bb), (ax + 1.4, -3.8 * bb), (ax + 4.2 * bb, -1.6),
                                              (ax + 4.4 * bb, 0), (ax - 2.5 * bb, 0)], bevel=1.6, dim=dim)
        if cuff:
            F.cap('shin' + side, cuff, z + 0.5, (ax - 2.2, -5.2), (ax + 2.0, -5.4), 1.0, dim=dim, line=False)


def arms(F, upper, fore, hand, rup=(2.0, 1.8), rfo=(1.8, 1.6), bracer=None, far=True, near=True,
         zF=40, zB=8):
    if far:
        F.cap('armB', upper, zB, (-1.6, -33.4), (-1.4, -26.8), rup[0], rup[1], dim=FAR)
        F.cap('foreB', fore, zB, (-1.4, -26.8), (-1.0, -21.0), rfo[0], rfo[1], dim=FAR)
        if bracer:
            F.cap('foreB', bracer, zB + 0.2, (-1.3, -25.2), (-1.0, -21.6), rfo[0] + 0.25, dim=FAR, line=False)
        F.ell('handB', hand, zB + 0.2, (-0.9, -19.8), 1.8, 1.9, dim=FAR)
    if near:
        F.cap('armF', upper, zF, (1.2, -33.0), (1.6, -26.6), rup[0], rup[1])
        F.ell('foreF', fore, zF + 0.6, (1.8, -26.6), rfo[0] + 0.1, rfo[0])
        F.cap('foreF', fore, zF, (1.6, -26.6), (2.0, -21.0), rfo[0], rfo[1])
        if bracer:
            F.cap('foreF', bracer, zF + 0.3, (1.7, -25.0), (2.0, -21.6), rfo[0] + 0.25, line=False)
        F.ell('handF', hand, zF + 2, (2.1, -19.6), 1.8, 2.0)


# ------------------------------------------------------------------ generic motion pieces
def walk_cycle(base, step=12.0, ticks=6, lift=3.0, bob=0.7, arm=None, rx=0.0, toe=True):
    """8 frame walk with planted feet (IK).  base: upper-body pose; arm(i, phase) -> dict of arm keys.
    The body moves step px per half cycle: speed = step / (4 * ticks) px/tick."""
    frames = []
    for i in range(8):
        u = i / 8.0
        p = dict(base)
        for side, ph in (('F', u), ('B', (u + 0.5) % 1.0)):
            if ph < 0.5:              # stance: foot slides back under the body
                x = step / 2 - step * (ph / 0.5)
                lf, fa = 0.0, 0.0
                if ph == 0.0:
                    fa = -6.0
            else:                     # swing
                q = (ph - 0.5) / 0.5
                x = -step / 2 + step * q
                lf = lift * math.sin(math.pi * q)
                fa = 18.0 * (0.5 - q) if toe else 0.0
                if q == 0.0:          # toe-off
                    lf, fa = 1.0, 28.0
            p['f' + side] = (x + rx + (0.6 if side == 'F' else -0.8), lf, fa)
        dy = 0.25 + bob * math.cos(4 * math.pi * u) * 0.8
        r = base.get('root', (0, 0))
        p['root'] = (r[0] + rx, r[1] + dy)
        if arm:
            p.update(arm(i, 1 if i < 4 else -1))
        frames.append((ticks, p))
    return dict(loop=True, frames=frames, vel=(step / (4.0 * ticks), 0))


def breathe(g, ticks=(12, 10, 12, 10), amp=0.8, arm_keys=('armF',), extra=None):
    """4-frame idle loop around guard g (feet stay planted through IK)"""
    fr = []
    for k, d in enumerate(ticks):
        s = (0, 0.5, 1.0, 0.5)[k]
        p = dict(g)
        r = g.get('root', (0, 0))
        p['root'] = (r[0], r[1] + amp * s)
        for hk in ('hF', 'hB'):
            if hk in g:
                h = g[hk]
                p[hk] = (h[0], h[1] + amp * s * 0.8) + tuple(h[2:])
        p['torso'] = g.get('torso', 0) + 1.5 * s
        p['head'] = g.get('head', 0) - 1.0 * s
        for a in arm_keys:
            p[a] = g.get(a, 0) + 2.0 * s
        if extra:
            p.update(extra(s))
        fr.append((d, p))
    return dict(loop=True, frames=fr)


def Q(base=None, **kw):
    """copy of base with overrides; 'bone_' -> 'bone!'; value None removes the key"""
    p = dict(base or {})
    for k, v in kw.items():
        k2 = k[:-1] + '!' if k.endswith('_') else k
        if v is None:
            p.pop(k2, None)
        else:
            p[k2] = v
    return p


def stance(fx=6.0, bx=-6.0, dy=1.0, rx=0.0, **kw):
    """feet on the ground at x = fx (near) / bx (far), pelvis lowered by dy"""
    return Q(dict(fF=(fx, 0.0), fB=(bx, 0.0), root=(rx, dy)), **kw)


def hurt_pair(g, back=-2.0, hand=None):
    """2-frame flinch, 14 ticks"""
    r = g.get('root', (0, 0))
    a = Q(g, torso=g.get('torso', 0) - 16, head=g.get('head', 0) - 14, root=(r[0] - 2, r[1] + 0.3))
    b = Q(g, torso=g.get('torso', 0) - 9, head=g.get('head', 0) - 7, root=(r[0] - 1, r[1] + 0.6))
    if hand and 'hF' in g:
        a['hF'] = (g['hF'][0] + hand[0], g['hF'][1] + hand[1])
        b['hF'] = (g['hF'][0] + hand[0] * 0.5, g['hF'][1] + hand[1] * 0.5)
    return dict(loop=False, frames=[(4, a), (10, b)], vel=(-1.0, 0))


def _m(d, ex):
    out = dict(d)
    out.update(ex or {})
    return out


def std_stagger(g, kneel_hand=(10.0, -12.0), kneel_w=78, reel_w=-70, drop_w=50, extra=None):
    """posture broken: reel back, drop to the back knee, hold (non-loop, 88 ticks; last frame held)"""
    kneel = Q(g, **_m(dict(fF=(7.0, 0.0), fB=(-8.0, 0.4, 70), root=(0, 9.5), torso=16, head=14, hF=kneel_hand,
                           weapon_=kneel_w, armB=-20, foreB=-40, gB=None, hB=None), extra))
    return dict(loop=False, frames=[
        (6, Q(g, **_m(dict(torso=-18, head=-16, root=(-3, 0.6), fF=(9, 2.5, -10), hF=(4, -27), weapon_=reel_w,
                           armB=-30, foreB=-30, gB=None, hB=None), extra))),
        (10, Q(g, **_m(dict(torso=20, head=10, root=(1, 4.5), fF=(8, 0), fB=(-7, 0.8, 30), hF=(11, -16),
                            weapon_=drop_w, armB=-10, gB=None, hB=None), extra))),
        (36, kneel),
        (36, Q(kneel, torso=19, head=18, root=(0, 10.0), hF=(kneel_hand[0], kneel_hand[1] + 0.5))),
    ])


def std_death(g, w_fall=20, w_lie=4, w_knee=95, w_reel=-80, extra=None, lie_extra=None):
    """3 falling frames + 60 ticks lying face down"""
    return dict(loop=False, frames=[
        (8, Q(g, **_m(dict(torso=-16, head=-20, root=(-2, 0.5), hF=(5, -28), weapon_=w_reel, armB=-40, foreB=-20,
                           gB=None, hB=None), extra))),
        (10, Q(g, **_m(dict(torso=8, head=24, root=(0, 10), fF=(6, 0, 40), fB=(-6, 0.5, 70), hF=(8, -12),
                            weapon_=w_knee, armB=10, foreB=-10, gB=None, hB=None), extra))),
        (12, Q(g, **_m(dict(torso=52, head=20, fF=(5, 0, 50), fB=(-7, 0.4, 75), root=(0, 10.5), hF=(14, -6),
                            weapon_=w_fall, armB=-30, foreB=-30, drape=[0, 10, 20, 30], gB=None, hB=None), extra))),
        (60, Q(g, **_m(_m(dict(pelvis=84, torso=6, head=12, fF=None, fB=None, legF=-4, shinF=8, footF=40, legB=4,
                               shinB=10, footB=50, hF=None, armF=-96, foreF=-14, weapon_=w_lie, armB=-110, foreB=-10,
                               root=(6, 18), ground=True, drape=[-4, 6, 4, 10], gB=None, hB=None), extra), lie_extra))),
    ])


def floor_weapon(F, x0=6.0, groups=('weapon',)):
    """copy the weapon shapes onto a world-fixed pseudo bone, lying on the floor (group 'floorw', shown only
    when a pose sets floorw=True)"""
    from rig import Shape
    hx, hy = F.hcF
    sq = 0.45

    def tp(p):
        return (p[0] - hx + x0, (p[1] - hy) * sq - 1.6)
    for s in list(F.ch.shapes):
        if s.group not in groups:
            continue
        g = dict(s.geo)
        if s.kind == 'poly':
            g['pts'] = [tp(p) for p in g['pts']]
        elif s.kind == 'capsule':
            g['p0'] = tp(g['p0']); g['p1'] = tp(g['p1'])
            g['r0'] = max(0.3, g['r0'] * 0.8); g['r1'] = max(0.3, g.get('r1', g['r0']) * 0.8)
        else:
            g['c'] = tp(g['c']); g['ry'] = g['ry'] * sq
        F.ch.shapes.append(Shape('floor', s.kind, s.mat, 3.0 + s.z * 0.01, normal=s.normal, bevel=s.bevel,
                                 group='floorw', line=s.line, flat_shade=s.flat_shade, **g))


def yield_frames(g, hide_w=('weapon',), extra=None):
    """non-lethal defeat: drops to one knee, weapon on the floor, open hand raised (last frame held)"""
    ex = extra or {}
    kn = Q(g, **_m(dict(fF=(7.5, 0.0), fB=(-7.5, 0.4, 72), root=(0, 9.0), torso=8, head=6, gB=None, hB=None,
                        hF=(9.0, -18.0), weapon_=40, armB=-10, foreB=-30), ex))
    up = Q(kn, hF=None, armF=-128, foreF=-34, head=2, torso=4, hide=tuple(hide_w), floorw=True)
    return dict(loop=False, frames=[
        (8, Q(g, **_m(dict(torso=-14, head=-16, root=(-2, 0.5), gB=None, hB=None, hF=(6, -28), weapon_=-70,
                           armB=-40, foreB=-20), ex))),
        (12, Q(kn, head=14, torso=12)),
        (12, Q(up, armF=-100, foreF=-50, head=8)),
        (60, up),
    ])


# ================================================================== K-GAT-N01 deserter
def build_deserter():
    F = Fig(mats_remnant(), sx=1.0, sy=0.985,
            cape=[(-2.4, -36.6), (-4.0, -27.6), (-5.2, -18.6), (-5.8, -9.6), (-6.2, -2.6)])
    A = F.cap; E = F.ell; Pl = F.poly
    cd = 0.12
    # ---- torn flag cloak: far layer (behind everything, flares out) + near layer (over the back half
    #      of the body, under the near leg and arm)
    def cloak(z, dim, w0, w1, w2, w3, stripes):
        x0, x1 = w0
        Pl('cape0', 'grey', z, [(x0, -37.6), (x1, -38.0), (x1 - 0.6, -27.2), (x0 - 1.2, -27.2)], bevel=2.0, group='cape', dim=dim)
        x0, x1 = w1
        Pl('cape1', 'grey', z, [(x0, -28.0), (x1, -28.0), (x1 - 0.4, -18.2), (x0 - 1.2, -18.2)], bevel=2.0, group='cape', dim=dim)
        x0, x1 = w2
        Pl('cape2', 'grey', z, [(x0, -18.8), (x1, -18.8), (x1 - 0.4, -9.2), (x0 - 1.2, -9.2)], bevel=2.0, group='cape', dim=dim)
        x0, x1 = w3
        n = 9
        pts = [(x0, -9.8), (x1, -9.8)]
        for k in range(n + 1):
            x = x1 - (x1 - x0 + 0.6) * k / n
            y = (-4.6 if k % 2 == 0 else -1.2) - (0.8 if k % 4 == 0 else 0.0) + (0.6 if dim else 0.0) * (k % 3 == 1)
            pts.append((x, y))
        Pl('cape3', 'grey', z, pts, bevel=2.0, group='cape', dim=dim)
        if stripes:
            A('cape1', 'flag', z + 0.2, (w1[0] + 0.2, -21.6), (w1[1] - 0.6, -26.4), 1.2, group='cape', dim=dim, line=False)
            A('cape2', 'flag', z + 0.2, (w2[0] + 0.2, -11.0), (w2[1] - 0.6, -16.6), 1.2, group='cape', dim=dim, line=False)
            A('cape3', 'flag', z + 0.2, (w3[0] + 0.6, -6.4), (w3[1] - 0.6, -9.2), 0.9, group='cape', dim=dim, line=False)
    cloak(0.6, 0.14, (-6.6, 0.4), (-8.2, -0.6), (-9.8, -1.0), (-11.0, -1.0), True)
    cloak(22.0, 0.0, (-6.2, 0.6), (-7.2, 0.2), (-8.4, -0.2), (-9.4, -0.6), True)
    # ---- legs / far arm
    legs(F, 'cloth', 'leather', 'leather', cuff='leather', rth=(2.6, 2.2), rsh=(2.2, 1.9))
    arms(F, 'cloth', 'leather', 'leather', bracer='leather', near=False)
    # ---- torso: tunic, rusty breastplate, belt
    Pl('torso', 'cloth', 19, [(-5.0, -37.0), (2.0, -37.4), (4.6, -34.4), (5.0, -29.6), (4.0, -24.4),
                              (-4.2, -24.4), (-5.4, -29.0), (-5.6, -33.8)], bevel=2.6)
    Pl('torso', 'iron', 20, [(-1.2, -36.4), (2.2, -36.8), (4.8, -34.0), (5.3, -29.6), (4.3, -25.6), (-0.8, -25.8)], bevel=2.2)
    A('torso', 'rust', 20.4, (2.0, -33.6), (4.0, -30.4), 0.45, line=False)
    A('torso', 'rust', 20.4, (0.4, -29.0), (2.6, -27.0), 0.4, line=False)
    Pl('pelvis', 'cloth', 18.5, [(-4.4, -25.0), (3.8, -25.0), (4.4, -18.0), (-4.6, -18.0)], bevel=1.6)
    Pl('tabard', 'cloth', 27, [(-1.4, -23.4), (4.4, -23.4), (5.0, -15.6), (3.6, -13.8), (2.4, -15.2), (1.0, -13.4),
                               (-0.4, -15.0), (-1.8, -16.2)], bevel=2.0)
    Pl('pelvis', 'leather', 21, [(-4.5, -25.4), (4.5, -25.4), (4.7, -23.3), (-4.6, -23.3)], bevel=1.0)
    E('pelvis', 'iron', 21.4, (3.4, -24.3), 1.0, 0.95, line=False)
    Pl('pelvis', 'leather', 21.2, [(-4.2, -23.6), (-2.0, -23.6), (-2.1, -19.8), (-4.3, -19.8)], bevel=1.0)
    # ---- head: scratched sallet, visor slit with a dim glint
    A('head', 'cloth', 29, (0.2, -38.6), (0.4, -36.0), 2.5)
    E('head', 'iron', 33, (0.0, -43.0), 4.5, 4.6)
    Pl('head', 'iron', 32.8, [(-4.0, -42.0), (-6.8, -38.0), (-5.0, -37.0), (-1.0, -38.4), (-1.0, -41.0)], bevel=1.6)
    Pl('head', 'iron', 33.4, [(0.8, -44.6), (4.0, -44.4), (4.9, -41.8), (4.5, -38.2), (1.0, -37.8)], bevel=1.8)
    A('head', 'dark', 33.8, (1.4, -42.5), (4.7, -42.3), 0.62, line=False)
    E('head', 'eye', 34.0, (3.7, -42.4), 0.55, 0.5, line=False)
    A('head', 'rust', 33.6, (-2.8, -46.2), (0.2, -44.6), 0.4, line=False)
    A('head', 'rust', 33.6, (-3.8, -42.4), (-2.0, -40.6), 0.35, line=False)
    # ---- flag mantle over the shoulders (front of the cloak)
    Pl('torso', 'grey', 36, [(-6.2, -38.4), (2.2, -38.8), (3.6, -36.6), (2.2, -33.2), (0.4, -34.6), (-1.2, -32.0),
                             (-3.2, -33.8), (-4.8, -31.6), (-6.6, -33.0)], bevel=1.8)
    A('torso', 'flag', 36.3, (-5.6, -35.0), (2.4, -37.2), 0.9, line=False)
    # ---- near arm
    arms(F, 'cloth', 'leather', 'leather', bracer='leather', far=False)
    E('armF', 'iron', 41, (0.8, -34.6), 3.3, 2.7)
    A('armF', 'rust', 41.3, (-0.6, -35.6), (1.8, -34.0), 0.4, line=False)
    # ---- leather-wrapped army sword
    W = F.W
    A('weapon', 'leather', 41.5, W(-2.0, 0), W(2.4, 0), 0.8, raw=True, group='weapon', line=False)
    E('weapon', 'iron', 41.6, W(-2.7, 0), 1.0, 1.0, raw=True, group='weapon')
    A('weapon', 'iron', 42.4, W(2.9, -3.0), W(2.9, 3.0), 0.7, raw=True, group='weapon')
    Pl('weapon', 'blade', 42.2, [W(3.3, -1.2), W(20.6, -1.0), W(23.4, 0), W(20.6, 1.0), W(3.3, 1.2)], raw=True,
       bevel=1.2, group='weapon')
    for k in range(3):
        x = 4.4 + k * 2.3
        A('weapon', 'leather', 42.5, W(x, -1.3), W(x + 1.0, 1.3), 0.45, raw=True, group='weapon', line=False)
    F.tip = ('weapon', W(23.4, 0), W(3.3, 0))
    return F


def anims_deserter(F):
    g = stance(6.5, -5.5, 1.4, torso=7, head=-5, hF=(8.5, -22.5), weapon_=-24, armB=14, foreB=-26)
    A = {}
    A['idle'] = breathe(g)
    wb = Q(g, hF=(7.5, -21.5), weapon_=12, torso=6, fF=None, fB=None)
    A['walk'] = walk_cycle(wb, step=12, ticks=6, arm=lambda i, ph: dict(
        armB=4 - 16 * math.cos(math.pi * i / 4), foreB=-22,
        hF=(7.5 + 1.2 * math.cos(math.pi * i / 4), -21.5 + 0.4 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-3, -1))
    # stagger: reel, drop to a knee leaning on the sword
    kneel = Q(g, fF=(7.0, 0.0), fB=(-8.0, 0.4, 70), root=(0, 9.5), torso=16, head=14, hF=(10.0, -12.0),
              weapon_=78, armB=-20, foreB=-40)
    A['stagger'] = dict(loop=False, frames=[
        (6, Q(g, torso=-18, head=-16, root=(-3, 0.6), fF=(9, 2.5, -10), hF=(4, -27), weapon_=-70, armB=-30, foreB=-30)),
        (10, Q(g, torso=20, head=10, root=(1, 4.5), fF=(8, 0), fB=(-7, 0.8, 30), hF=(11, -16), weapon_=50, armB=-10)),
        (36, kneel),
        (36, Q(kneel, torso=19, head=18, root=(0, 10.0), hF=(10.0, -11.5))),
    ])
    A['death'] = dict(loop=False, frames=[
        (8, Q(g, torso=-16, head=-20, root=(-2, 0.5), hF=(5, -28), weapon_=-80, armB=-40, foreB=-20)),
        (10, Q(g, torso=8, head=24, root=(0, 10), fF=(6, 0, 40), fB=(-6, 0.5, 70), hF=(8, -12), weapon_=95,
               armB=10, foreB=-10)),
        (12, Q(g, torso=52, head=20, fF=(5, 0, 50), fB=(-7, 0.4, 75), root=(0, 10.5), hF=(14, -6), weapon_=20,
               armB=-30, foreB=-30, drape=[0, 10, 20, 30])),
        (60, Q(g, pelvis=84, torso=6, head=12, fF=None, fB=None, legF=-4, shinF=8, footF=40, legB=4, shinB=10, footB=50,
               hF=None, armF=-96, foreF=-14, weapon_=4, armB=-110, foreB=-10, root=(6, 18), ground=True,
               drape=[-4, 6, 4, 10])),
    ])
    # slash: sweep the cloak back, sword drawn back horizontally -> waist-high arc
    w0 = Q(g, fF=(8.0, 0), fB=(-7.0, 0), root=(-1, 2.0), torso=-6, head=-2, hF=(-5.5, -23.5), weapon_=178,
           armB=-48, foreB=-24)
    w1 = Q(w0, root=(-1.5, 2.5), torso=-9, hF=(-7.5, -24.0), weapon_=175, armB=-56)
    w2 = Q(w1, torso=-10, hF=(-8.0, -24.2), weapon_=174)
    a0 = Q(g, fF=(10.0, 0), fB=(-6.0, 0.4, 20), root=(2, 2.2), torso=12, head=-8, hF=(13.0, -25.5), weapon_=-2,
           armB=30, foreB=-20)
    a1 = Q(a0, root=(2.5, 2.4), torso=16, hF=(11.5, -24.5), weapon_=12, scale={'weapon': (0.62, 1.0)}, armB=40)
    r0 = Q(a1, scale=None, torso=20, head=4, hF=(12.0, -19.0), weapon_=48, armB=46, foreB=-10, root=(2.5, 3.0))
    r1 = Q(g, torso=12, root=(1, 2.0), hF=(10.5, -20.5), weapon_=20)
    A['slash'] = attack(T(0.65), T(0.18), T(0.7), [(10, w0), (17, w1), (12, w2)], [(5, a0), (6, a1)],
                        [(24, r0), (18, r1)], vel=(0.3, 0))
    # thrust: deep front foot, point fixed -> long lunge
    t0 = Q(g, fF=(13.0, 0), fB=(-9.0, 0), root=(0, 4.2), torso=6, head=-6, hF=(-1.5, -23.0), weapon_=-4,
           armB=-72, foreB=-8)
    t1 = Q(t0, root=(-0.5, 4.6), torso=5, hF=(-3.0, -23.2), weapon_=-3)
    t2 = Q(t1, torso=6, hF=(-3.2, -24.3))
    ta = Q(t0, fF=(13.0, 0), fB=(-10.0, 0.3, 25), root=(3, 4.2), torso=14, head=-10, hF=(12.5, -26.0), weapon_=-3,
           armB=35, foreB=-20)
    tb = Q(ta, root=(4.5, 4.6), torso=18, hF=(16.0, -26.0), weapon_=-2, armB=45)
    tr0 = Q(tb, torso=22, head=0, hF=(14.5, -23.5), weapon_=22, root=(4, 4.4), armB=50, foreB=-5)
    tr1 = Q(g, fF=(10.5, 0), fB=(-7.0, 0), torso=14, root=(2, 3.0), hF=(9.5, -22.0), weapon_=4)
    tr2 = Q(g, torso=9, root=(0.5, 2.0), hF=(9.0, -22.0), weapon_=-14)
    A['thrust'] = attack(T(0.9), T(0.18), T(1.0), [(14, t0), (26, t1), (14, t2)], [(4, ta), (7, tb)],
                         [(26, tr0), (20, tr1), (14, tr2)], vel=(0.6, 0))
    return A


# ================================================================== K-GAT-N02 palisade spearman
def build_spear():
    F = Fig(mats_remnant(), sx=1.04, sy=1.06)
    A = F.cap; E = F.ell; Pl = F.poly
    legs(F, 'ochre', 'leather', 'leather', knee='iron', cuff='leather', rth=(2.6, 2.2), rsh=(2.2, 1.9))
    # knee shield on the near knee (small round plate)
    E('shinF', 'iron', 25.2, (2.4, -12.2), 2.7, 2.6)
    E('shinF', 'rust', 25.4, (2.9, -12.6), 0.8, 0.8, line=False)
    arms(F, 'grey', 'grey', 'leather', bracer='leather', near=False)
    Pl('torso', 'grey', 19, [(-5.2, -37.2), (2.2, -37.6), (4.6, -34.6), (5.0, -29.6), (4.2, -23.8),
                             (-4.4, -23.8), (-5.6, -29.0), (-5.8, -34.0)], bevel=2.8)
    Pl('pelvis', 'grey', 18.5, [(-4.4, -25.0), (3.8, -25.0), (4.4, -17.6), (-4.6, -17.6)], bevel=1.6)
    Pl('tabard', 'grey', 27, [(-1.4, -23.4), (4.4, -23.4), (5.0, -16.4), (3.6, -15.0), (2.4, -16.2), (1.0, -14.6),
                              (-0.4, -16.0), (-1.8, -16.8)], bevel=2.0)
    Pl('pelvis', 'leather', 21, [(-4.5, -25.4), (4.5, -25.4), (4.7, -23.3), (-4.6, -23.3)], bevel=1.0)
    Pl('pelvis', 'leather', 21.2, [(-4.2, -23.6), (-1.8, -23.6), (-1.9, -19.6), (-4.3, -19.6)], bevel=1.0)
    # breastplate of two fence boards, rope-tied
    Pl('torso', 'wood', 20.2, [(-0.4, -38.6), (2.8, -39.0), (3.0, -23.4), (-0.2, -23.2)], bevel=0.9)
    Pl('torso', 'wood', 20.4, [(2.8, -38.4), (6.6, -37.8), (7.0, -24.0), (3.0, -23.6)], bevel=0.9)
    A('torso', 'dark', 20.5, (2.9, -38.2), (3.0, -24.0), 0.3, line=False)
    for yy in (-34.4, -27.6):
        A('torso', 'rope', 20.7, (-5.4, yy - 0.2), (6.0, yy + 0.2), 0.6, line=False)
    E('torso', 'iron', 20.8, (1.5, -30.8), 0.5, 0.5, line=False)
    E('torso', 'iron', 20.8, (4.4, -30.6), 0.5, 0.5, line=False)
    # head: padded coif, masked face, wide kettle hat
    A('head', 'grey', 29, (0.2, -38.6), (0.4, -36.0), 2.7)
    E('head', 'grey', 30, (-1.2, -40.0), 3.4, 2.8)
    Pl('head', 'iron', 31, [(0.4, -42.0), (4.2, -41.8), (4.8, -38.8), (4.0, -37.2), (0.8, -37.2)], bevel=1.6)
    A('head', 'dark', 31.4, (2.0, -40.4), (4.6, -40.3), 0.55, line=False)
    E('head', 'eye', 31.6, (3.8, -40.35), 0.5, 0.5, line=False)
    E('head', 'iron', 33, (0.2, -44.4), 3.9, 3.4)
    Pl('head', 'iron', 33.4, [(-6.6, -42.8), (6.8, -43.0), (6.2, -41.5), (-6.0, -41.3)], bevel=1.0)
    A('head', 'rust', 33.6, (-2.6, -46.0), (0.6, -46.8), 0.4, line=False)
    arms(F, 'grey', 'grey', 'leather', bracer='leather', far=False)
    E('armF', 'grey', 40.6, (0.9, -33.6), 2.8, 2.4)
    # long thin spear (raw px from the near hand, blade along +x)
    W = F.W
    A('weapon', 'wood', 41.4, W(-15.0, 0), W(46.0, 0), 0.62, raw=True, group='weapon', line=False)
    E('weapon', 'iron', 41.6, W(-15.4, 0), 0.9, 0.9, raw=True, group='weapon')
    A('weapon', 'rope', 41.7, W(40.4, 0), W(43.4, 0), 0.9, raw=True, group='weapon', line=False)
    A('weapon', 'iron', 41.8, W(43.4, 0), W(45.8, 0), 0.85, raw=True, group='weapon')
    Pl('weapon', 'blade', 42.0, [W(45.4, -0.8), W(47.8, -1.7), W(53.0, 0), W(47.8, 1.7), W(45.4, 0.8)], raw=True,
       bevel=1.0, group='weapon')
    F.tip = ('weapon', W(53.0, 0), W(28.0, 0))
    return F


def anims_spear(F):
    g = stance(6.0, -6.0, 1.2, torso=6, head=-5, hF=(-0.5, -24.0), weapon_=-18, gB=10.0, armB=-40, foreB=-40)
    A = {}
    A['idle'] = breathe(g, amp=0.7)
    wb = Q(g, fF=None, fB=None, hF=(0.0, -23.5), weapon_=-8, gB=9.5, torso=8)
    A['walk'] = walk_cycle(wb, step=11, ticks=7, arm=lambda i, ph: dict(
        hF=(0.0 + 0.8 * math.cos(math.pi * i / 4), -23.5 + 0.5 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(8.0, -16.0), kneel_w=-72, reel_w=-60, drop_w=-40)
    A['death'] = std_death(g, w_fall=6, w_lie=2, w_knee=-62, w_reel=-58)
    # thrust (palisade pierce): pull back, tip trembles, hands come together, long straight thrust
    w0 = Q(g, fF=(7.0, 0), fB=(-7.5, 0), root=(-1.5, 2.2), torso=-2, head=-3, hF=(-7.5, -24.0), weapon_=-6, gB=10.0)
    w1 = Q(w0, weapon_=-3.5, root=(-1.6, 2.3))
    w2 = Q(w0, weapon_=-7.5, root=(-1.6, 2.4))
    w3 = Q(w0, hF=(-8.5, -24.4), weapon_=-5, gB=4.5, root=(-2.0, 2.6), torso=-3)
    a0 = Q(g, fF=(12.0, 0), fB=(-9.0, 0.3, 22), root=(2.5, 3.4), torso=16, head=-12, hF=(5.0, -26.0), weapon_=-4, gB=5.0)
    a1 = Q(a0, root=(3.5, 3.8), torso=20, head=-14, hF=(9.0, -26.0), weapon_=-3, gB=5.0)
    r0 = Q(a1, torso=22, head=-6, weapon_=6, hF=(9.0, -24.5), root=(3.5, 4.2))
    r1 = Q(g, fF=(9.0, 0), fB=(-7.0, 0), torso=12, root=(1.5, 2.6), hF=(2.0, -24.0), weapon_=-6, gB=8.0)
    A['thrust'] = attack(T(0.95), T(0.18), T(0.7), [(14, w0), (12, w1), (12, w2), (19, w3)], [(4, a0), (7, a1)],
                         [(24, r0), (18, r1)], vel=(0.6, 0))
    # sweep (shaft sweep): spear swung behind the body, butt forward -> low arc in front
    s0 = Q(g, fF=(8.0, 0), fB=(-7.0, 0), root=(-1.0, 2.2), torso=-6, head=-2, hF=(1.0, -30.0), weapon_=-128, gB=-7.0)
    s1 = Q(s0, root=(-1.5, 2.8), torso=-9, hF=(-2.5, -28.0), weapon_=-168, gB=-7.5)
    s2 = Q(s1, torso=-10, hF=(-3.0, -28.2), weapon_=-170)
    b0 = Q(g, fF=(11.0, 0), fB=(-8.0, 0.4, 20), root=(2.0, 4.0), torso=16, head=-8, hF=(3.0, -22.0), weapon_=21, gB=8.0)
    b1 = Q(b0, root=(2.5, 4.4), torso=20, hF=(7.0, -22.5), weapon_=12, gB=8.5)
    br0 = Q(b1, torso=24, head=0, hF=(7.0, -21.0), weapon_=19, root=(2.5, 5.0))
    br1 = Q(g, fF=(9.0, 0), fB=(-7.0, 0), torso=12, root=(1.0, 2.6), hF=(1.5, -23.5), weapon_=-4, gB=8.5)
    A['sweep'] = attack(T(0.75), T(0.18), T(0.7), [(15, s0), (18, s1), (12, s2)], [(5, b0), (6, b1)],
                        [(24, br0), (18, br1)], vel=(0.4, 0))
    # backstep: short hop back (~16 ticks; the game moves him back)
    A['backstep'] = dict(loop=False, frames=[
        (4, Q(g, root=(0, 3.4), torso=10, fF=(6, 0), fB=(-6, 0))),
        (6, Q(g, root=(-1, -2.5), torso=2, fF=(4.0, 3.5, -10), fB=(-8.0, 4.5, 10), weapon_=-24)),
        (6, Q(g, root=(0, 3.0), torso=9, fF=(6, 0), fB=(-7, 0))),
    ], vel=(-1.6, 0))
    return A


# ================================================================== K-GAT-N03 tower crossbowman
def build_xbow():
    F = Fig(mats_remnant(), sx=1.03, sy=0.955,
            cape=[(-2.4, -37.0), (-3.8, -31.6), (-4.8, -26.0)])
    A = F.cap; E = F.ell; Pl = F.poly
    W = F.W
    F.bone('xrest', 'weapon', W(9.0, 1.2), raw=True)
    cd = 0.12
    # ---- short tattered grey capelet (far + near layer)
    for z, dim, sh in ((0.6, cd, -1.0), (36.5, 0.0, 0.0)):
        Pl('cape0', 'grey', z, [(-6.4 + sh, -38.4), (1.6, -38.8), (1.0, -31.2), (-7.4 + sh, -31.2)], bevel=2.0, group='cape', dim=dim)
        Pl('cape1', 'grey', z, [(-7.6 + sh, -32.0), (0.8, -32.0), (0.6, -28.2), (-0.6, -26.2), (-1.8, -28.0), (-3.0, -25.4),
                                (-4.4, -27.6), (-5.8, -25.0), (-7.0, -27.4), (-8.0 + sh, -25.8)], bevel=2.0, group='cape', dim=dim)
    legs(F, 'ochre', 'leather', 'leather', cuff='leather', rth=(2.9, 2.4), rsh=(2.3, 1.9))
    arms(F, 'ochre', 'ochre', 'leather', bracer='leather', near=False, rup=(2.2, 1.9), rfo=(1.9, 1.7))
    Pl('torso', 'ochre', 19, [(-5.4, -37.0), (2.2, -37.4), (4.8, -34.4), (5.4, -29.6), (4.6, -23.6),
                              (-4.6, -23.6), (-5.8, -29.0), (-6.0, -33.8)], bevel=3.0)
    A('torso', 'leather', 20.2, (-4.6, -36.4), (4.2, -25.4), 0.7, line=False)     # baldric
    Pl('pelvis', 'ochre', 18.5, [(-4.6, -25.0), (4.0, -25.0), (4.8, -16.6), (-4.8, -16.6)], bevel=1.6)
    Pl('tabard', 'ochre', 27, [(-1.4, -23.4), (4.6, -23.4), (5.2, -16.0), (3.6, -14.8), (2.4, -16.0), (1.0, -14.4),
                               (-0.4, -15.8), (-1.8, -16.4)], bevel=2.0)
    Pl('pelvis', 'leather', 21, [(-4.7, -25.4), (4.7, -25.4), (4.9, -23.3), (-4.8, -23.3)], bevel=1.0)
    Pl('pelvis', 'leather', 21.4, [(-0.6, -23.6), (3.4, -23.6), (3.6, -19.4), (-0.6, -19.4)], bevel=1.2)   # bolt pouch
    # ---- head: round brimmed helm, dark mask with a glint
    A('head', 'grey', 29, (0.2, -38.6), (0.4, -36.0), 2.6)
    Pl('head', 'iron', 31, [(0.6, -41.6), (4.4, -41.4), (4.6, -38.6), (3.8, -37.4), (0.8, -37.6)], bevel=1.5)
    A('head', 'dark', 31.4, (2.0, -40.2), (4.4, -40.1), 0.55, line=False)
    E('head', 'eye', 31.6, (3.7, -40.15), 0.5, 0.5, line=False)
    E('head', 'grey', 30, (-1.4, -39.8), 3.2, 2.6)
    E('head', 'iron', 33, (0.2, -43.4), 4.3, 3.9)
    A('head', 'iron', 33.4, (-5.2, -41.6), (5.4, -41.6), 0.9)
    A('head', 'rust', 33.6, (-2.4, -45.6), (1.4, -46.4), 0.4, line=False)
    # ---- near arm
    arms(F, 'ochre', 'ochre', 'leather', bracer='leather', far=False, rup=(2.2, 1.9), rfo=(1.9, 1.7))
    # ---- crossbow (raw px from the near hand; stock along +x)
    A('weapon', 'wood', 41.4, W(-7.5, 0.4), W(11.0, -0.2), 1.0, raw=True, group='weapon')
    Pl('weapon', 'wood', 41.3, [W(-7.8, -0.6), W(-3.0, -0.6), W(-2.0, 2.4), W(-7.6, 2.2)], raw=True, bevel=1.0, group='weapon')
    E('weapon', 'iron', 41.6, W(-3.4, 1.6), 1.7, 1.7, raw=True, group='weapon')        # windlass wheel
    E('weapon', 'dark', 41.7, W(-3.4, 1.6), 0.5, 0.5, raw=True, group='weapon', line=False)
    A('weapon', 'iron', 41.8, W(11.6, -0.2), W(10.0, -5.6), 0.65, raw=True, group='weapon')   # prod
    A('weapon', 'iron', 41.8, W(11.6, -0.2), W(10.0, 5.2), 0.65, raw=True, group='weapon')
    A('weapon', 'iron', 41.9, W(10.4, -0.2), W(12.2, -0.2), 0.9, raw=True, group='weapon')
    # string: loaded (drawn back to the nut) / released
    A('weapon', 'flag', 41.2, W(10.0, -5.6), W(2.6, -0.4), 0.3, raw=True, group='str_on', line=False, flat_shade=3)
    A('weapon', 'flag', 41.2, W(10.0, 5.2), W(2.6, -0.4), 0.3, raw=True, group='str_on', line=False, flat_shade=3)
    A('weapon', 'flag', 41.2, W(10.0, -5.6), W(10.0, 5.2), 0.3, raw=True, group='str_off', line=False, flat_shade=3)
    # bolt
    A('weapon', 'wood', 42.2, W(2.6, -1.3), W(13.4, -1.3), 0.4, raw=True, group='bolt', line=False)
    Pl('weapon', 'iron', 42.3, [W(13.0, -2.1), W(15.0, -1.3), W(13.0, -0.5)], raw=True, group='bolt', bevel=0.6)
    # metal rest leg (telescoping), authored pointing down, 10 px
    piv = W(9.0, 1.2)
    A('xrest', 'iron', 40.9, piv, (piv[0], piv[1] + 10.0), 0.45, raw=True, group='weapon', line=False)
    A('xrest', 'iron', 41.0, (piv[0] - 1.6, piv[1] + 10.0), (piv[0] + 1.6, piv[1] + 10.0), 0.5, raw=True, group='weapon')
    F.muzzle = ('weapon', W(15.0, -1.3))
    F.tip = None
    return F


def anims_xbow(F):
    fold = lambda w: {'xrest!': w + 100, 'scale': {'xrest': (1.0, 0.75)}}
    g = stance(5.5, -5.5, 1.0, torso=4, head=-3, hF=(3.0, -23.0), weapon_=12, gB=7.5, hide=('str_off',),
               **fold(12))
    A = {}
    A['idle'] = breathe(g, amp=0.7)
    wb = Q(g, fF=None, fB=None, torso=6)
    A['walk'] = walk_cycle(wb, step=10, ticks=7, arm=lambda i, ph: dict(
        hF=(3.0 + 0.6 * math.cos(math.pi * i / 4), -23.0 + 0.5 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(9.0, -12.0), kneel_w=70, reel_w=-50, drop_w=60,
                               extra=dict(hide=('str_off',), **fold(60)))
    A['death'] = std_death(g, w_fall=40, w_lie=8, w_knee=70, w_reel=-40,
                           extra=dict(hide=('str_off',), **fold(40)), lie_extra=fold(8))
    # aim (tower shot): raise to the shoulder, plant the rest leg, aim and hold, release
    up = Q(g, hF=(1.5, -31.0), weapon_=-2, gB=8.5, torso=2, head=4, root=(0, 1.4), **{'xrest!': 50, 'scale': {'xrest': (1.0, 1.4)}})
    aim = Q(g, fF=(7.0, 0), fB=(-6.5, 0), hF=(0.5, -30.0), weapon_=0, gB=8.5, torso=6, head=8, root=(0, 2.2),
            **{'xrest!': 0, 'restleg': ('xrest', 10.0)})
    aim2 = Q(aim, root=(0, 2.5), head=9, hF=(0.5, -29.8))
    rel = Q(aim, hide=('bolt',), weapon_=-7, hF=(-0.8, -31.0), torso=2, head=4, root=(-1.0, 2.0),
            **{'restleg': None, 'xrest!': -4, 'scale': {'xrest': (1.0, 2.6)}})
    rel2 = Q(rel, weapon_=-3, hF=(-0.3, -30.4), torso=4, head=6, hide=('bolt',))
    down = Q(g, hide=('bolt', 'str_on'), hF=(3.0, -24.0), weapon_=16, torso=7, root=(0, 1.6), **fold(16))
    A['aim'] = attack(T(1.3), T(0.18), T(0.7), [(16, up), (16, aim), (24, aim2), (22, aim)], [(5, rel), (6, rel2)],
                      [(22, Q(rel2, hide=('bolt', 'str_on'), weapon_=6, hF=(1.5, -27.0), **fold(6))), (20, down)],
                      shoot=4, box=False)
    for _, p in A['aim']['frames'][:4]:
        p['hide'] = ('str_off',)
    for _, p in A['aim']['frames'][4:6]:
        p['hide'] = ('bolt', 'str_on')
    # elbow push: crossbow swung up and aside, elbow raised, short shove
    e0 = Q(g, gB=None, hF=None, armF=-96, foreF=-146, weapon_=-104, armB=-30, foreB=-60, torso=-4, head=0,
           fF=(6.0, 0), fB=(-6.5, 0), root=(-1.0, 1.6), **fold(-104))
    e1 = Q(e0, armF=-100, foreF=-150, torso=-6, root=(-1.5, 2.0))
    e2 = Q(e0, armF=-86, foreF=-138, torso=16, head=-6, root=(2.0, 2.4), fF=(9.0, 0), fB=(-7.0, 0.4, 20))
    e3 = Q(e2, armF=-84, foreF=-136, torso=19, root=(2.5, 2.6))
    A['elbow'] = attack(T(0.7), T(0.18), T(0.7), [(16, e0), (26, e1)], [(5, e2), (6, e3)],
                        [(24, Q(e3, torso=20, head=2, armF=-70, foreF=-110, root=(2.5, 3.0))),
                         (18, Q(g, torso=8, root=(1.0, 1.6)))], parts=['armF', 'foreF'])
    # reload (~84 ticks): crossbow nose down, crank the windlass, raise loaded
    rl = Q(g, hide=('bolt', 'str_on'), hF=(5.0, -18.0), weapon_=70, gB=None, torso=14, head=10, root=(0, 3.4),
           fF=(7.0, 0), fB=(-6.0, 0), **fold(70))
    fr = [(12, rl)]
    bones = None
    for k in range(6):
        a = math.radians(k * 60)
        # far hand circles the windlass wheel (at ~(2.6,-20.3) for this crossbow pose)
        fr.append((10, Q(rl, hB=(2.4 + 2.6 * math.cos(a), -20.6 + 2.6 * math.sin(a)), torso=14 + (k % 2), head=10)))
    fr.append((12, Q(g, hF=(3.0, -22.0), weapon_=20, root=(0, 1.6), torso=6, hide=('str_off',), **fold(20))))
    A['reload'] = dict(loop=False, frames=fr)
    return A


# ================================================================== K-GAT-N04 ration shieldman
def build_shield():
    F = Fig(mats_remnant(), sx=1.28, sy=1.16)
    A = F.cap; E = F.ell; Pl = F.poly
    Wb = F.Wb; W = F.W
    legs(F, 'ochre', 'leather', 'leather', greave='iron', knee='iron', rth=(2.8, 2.4), rsh=(2.4, 2.1), big_boot=1.1)
    arms(F, 'ochre', 'ochre', 'leather', bracer='leather', near=False, rup=(2.2, 2.0), rfo=(2.0, 1.8))
    Pl('torso', 'ochre', 19, [(-5.4, -37.4), (2.2, -37.8), (4.8, -34.8), (5.4, -29.6), (4.8, -23.6),
                              (-4.8, -23.6), (-5.8, -29.0), (-6.0, -34.0)], bevel=3.2)
    for yy in (-34.0, -30.8, -27.6):
        A('torso', 'grain', 19.5, (-5.2, yy), (5.0, yy + 0.3), 0.35, line=False, flat_shade=1)
    A('torso', 'leather', 20.2, (-5.0, -37.0), (4.6, -25.0), 0.75, line=False)
    A('torso', 'leather', 20.2, (4.0, -37.0), (-4.6, -25.4), 0.75, line=False)
    Pl('pelvis', 'ochre', 18.5, [(-4.8, -25.0), (4.2, -25.0), (5.0, -17.0), (-5.0, -17.0)], bevel=1.6)
    Pl('tabard', 'ochre', 27, [(-1.4, -23.4), (4.8, -23.4), (5.4, -16.6), (-1.8, -16.8)], bevel=2.0)
    Pl('pelvis', 'leather', 21, [(-5.0, -25.6), (5.0, -25.6), (5.2, -23.2), (-5.1, -23.2)], bevel=1.0)
    E('pelvis', 'iron', 21.4, (3.6, -24.4), 1.1, 1.0, line=False)
    Pl('pelvis', 'leather', 21.2, [(-4.6, -23.6), (-2.2, -23.6), (-2.3, -19.4), (-4.7, -19.4)], bevel=1.0)
    # great helm (bucket) with eye slit and a dim glint
    A('head', 'leather', 29, (0.2, -38.6), (0.4, -36.0), 2.6)
    Pl('head', 'iron', 33, [(-4.4, -50.4), (4.0, -50.6), (4.8, -48.6), (5.0, -38.6), (-4.6, -38.4), (-4.8, -48.4)], bevel=2.4)
    A('head', 'dark', 33.6, (0.6, -45.2), (5.0, -45.2), 0.6, line=False)
    E('head', 'eye', 33.8, (3.8, -45.2), 0.5, 0.45, line=False)
    A('head', 'dark', 33.6, (3.6, -42.6), (3.6, -39.6), 0.35, line=False)
    A('head', 'rust', 33.5, (-4.6, -47.8), (4.8, -47.8), 0.5, line=False)
    A('head', 'rust', 33.5, (-4.6, -40.0), (4.9, -40.0), 0.45, line=False)
    arms(F, 'ochre', 'ochre', 'leather', bracer='leather', far=False, rup=(2.2, 2.0), rfo=(2.0, 1.8))
    E('armF', 'leather', 40.7, (0.8, -34.2), 3.0, 2.6)
    # square ration shield padded with grain sacks (wheat emblem), on the far hand
    sh = [Wb(-3.0, -17.0), Wb(9.0, -18.0), Wb(9.6, 11.0), Wb(-2.4, 12.0)]
    Pl('shield', 'grain', 35, sh, raw=True, bevel=2.6, group='shield')
    for (x0, y0, x1, y1) in ((-3.0, -16.4, 9.1, -17.4), (-2.5, 11.4, 9.5, 10.4), (-2.6, -16.6, -2.2, 11.6),
                             (9.0, -17.4, 9.4, 10.6), (-2.8, -6.0, 9.3, -6.8), (-2.6, 3.4, 9.4, 2.8)):
        A('shield', 'leather', 35.4, Wb(x0, y0), Wb(x1, y1), 0.75, raw=True, group='shield', line=False)
    for (x, y) in ((-2.4, -16.0), (8.6, -16.8), (-1.9, 10.8), (8.9, 9.9), (3.2, -6.4), (3.4, 3.1)):
        E('shield', 'iron', 35.6, Wb(x, y), 0.55, 0.55, raw=True, group='shield', line=False)
    A('shield', 'wheat', 35.7, Wb(3.4, -3.6), Wb(3.2, 1.6), 0.35, raw=True, group='shield', line=False, flat_shade=1)
    for (x, y, r) in ((3.4, -4.4, 0), (2.2, -2.8, -30), (4.6, -2.6, 30), (2.4, -0.8, -30), (4.4, -0.6, 30)):
        E('shield', 'wheat', 35.8, Wb(x, y), 0.55, 1.0, rot=r, raw=True, group='shield', line=False)
    for (x, y) in ((1.0, 13.0), (2.8, 14.8), (4.4, 13.6), (0.4, 16.6), (3.6, 17.8)):
        E('shield', 'grain', 34.9, Wb(x, y), 0.5, 0.5, raw=True, group='dust', line=False, flat_shade=3)
    # short spiked mace
    A('weapon', 'wood', 41.5, W(-2.2, 0), W(10.0, 0), 0.85, raw=True, group='weapon', line=False)
    E('weapon', 'iron', 41.6, W(-2.8, 0), 1.0, 1.0, raw=True, group='weapon')
    for a in range(0, 360, 45):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        Pl('weapon', 'iron', 42.3, [W(11.8 + 2.0 * ca - 0.7 * sa, 2.0 * sa + 0.7 * ca), W(11.8 + 3.9 * ca, 3.9 * sa),
                                    W(11.8 + 2.0 * ca + 0.7 * sa, 2.0 * sa - 0.7 * ca)], raw=True, bevel=0.5, group='weapon')
    E('weapon', 'iron', 42.4, W(11.8, 0), 2.6, 2.6, raw=True, group='weapon')
    E('weapon', 'rust', 42.5, W(11.2, -0.8), 0.8, 0.8, raw=True, group='weapon', line=False)
    F.tip = ('weapon', W(15.0, 0), W(5.0, 0))
    return F


def anims_shield(F):
    base = dict(hide=('dust',))
    g = stance(7.5, -7.5, 1.6, torso=6, head=-2, hB=(9.5, -28.0), hF=(3.5, -27.0), weapon_=-78, shield_=4, **base)
    A = {}
    A['idle'] = breathe(g, amp=0.8)
    wb = Q(g, fF=None, fB=None, torso=8)
    A['walk'] = walk_cycle(wb, step=9, ticks=8, lift=2.4, arm=lambda i, ph: dict(
        hB=(9.5, -28.0 + 0.5 * abs(math.sin(math.pi * i / 4))),
        hF=(3.5 + 0.8 * math.cos(math.pi * i / 4), -27.0)))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(9.0, -14.0), kneel_w=-40, reel_w=-110, drop_w=-20,
                               extra=dict(hB=(-4.0, -18.0), shield_=-20, armB=None, foreB=None, **base))
    A['death'] = std_death(g, w_fall=10, w_lie=0, w_knee=-30, w_reel=-120,
                           extra=dict(shield_=-30, **base), lie_extra=dict(shield_=86))
    # bash: shield lifted over the shoulder (grain dust trickles), slam forward
    b0 = Q(g, hB=(5.0, -42.0), shield_=-16, torso=-6, head=-4, fF=(8.5, 0), fB=(-8.0, 0), root=(-1.5, 2.0),
           hF=(1.0, -27.0), hide=())
    b1 = Q(b0, hB=(4.0, -44.0), shield_=-20, torso=-8, root=(-2.0, 2.4))
    b2 = Q(b1, hB=(4.0, -44.4), shield_=-21, hide=('dust',))
    ba = Q(g, hB=(15.0, -31.0), shield_=12, torso=20, head=-8, fF=(12.0, 0), fB=(-9.0, 0.4, 20), root=(3.0, 3.0),
           hF=(5.0, -26.0))
    bb = Q(ba, hB=(17.0, -29.0), shield_=16, torso=23, root=(3.5, 3.4))
    br = Q(bb, hB=(15.5, -24.0), shield_=24, torso=26, head=0, root=(3.5, 4.0))
    A['bash'] = attack(T(1.0), T(0.18), T(1.1), [(18, b0), (24, b1), (18, b2)], [(5, ba), (6, bb)],
                       [(36, br), (30, Q(g, torso=12, root=(1.5, 2.4)))], parts=['shield'], tips=False)
    # smash: mace beside the jaw, raised high, brought straight down
    m0 = Q(g, hF=(4.0, -40.0), weapon_=-100, torso=2, head=-2, root=(0, 1.8))
    m1 = Q(g, hF=(-1.0, -52.0), weapon_=-150, torso=-8, head=-6, root=(-1.0, 1.2), hB=(8.5, -30.0),
           fF=(8.0, 0), fB=(-8.0, 0))
    m2 = Q(m1, hF=(-1.5, -52.6), weapon_=-156)
    ma = Q(g, hF=(14.0, -40.0), weapon_=10, torso=16, head=-6, fF=(11.0, 0), fB=(-8.5, 0.4, 20), root=(2.5, 3.0),
           hB=(10.0, -26.0))
    mb = Q(ma, hF=(16.0, -26.0), weapon_=72, torso=26, head=-2, root=(3.0, 4.6))
    mr = Q(mb, hF=(15.0, -18.0), weapon_=80, torso=32, head=4, root=(3.0, 6.0), hB=(9.0, -21.0))
    A['smash'] = attack(T(1.1), T(0.18), T(1.3), [(18, m0), (30, m1), (18, m2)], [(5, ma), (6, mb)],
                        [(46, mr), (32, Q(g, torso=14, root=(1.5, 2.8)))])
    # guardbreak: shield knocked aside (~40 ticks)
    A['guardbreak'] = dict(loop=False, frames=[
        (6, Q(g, hB=(-7.0, -31.0), shield_=-44, torso=-14, head=-10, root=(-2.5, 1.2), fF=(9.0, 1.5, -8), hF=(2.0, -30.0))),
        (14, Q(g, hB=(-3.0, -20.0), shield_=28, torso=-6, head=-4, root=(-1.5, 2.2), hF=(3.0, -27.0))),
        (20, Q(g, hB=(4.0, -24.0), shield_=14, torso=2, root=(-0.5, 2.0))),
    ], vel=(-0.6, 0))
    return A


# ================================================================== K-GAT-B02 Raul, grey gate commander
def build_raul(flag=True):
    F = Fig(mats_remnant(), sx=1.08, sy=1.04,
            skirt=[(-3.0, -23.6), (-4.4, -15.2), (-5.4, -7.0)],
            pennant=[(-9.8, -54.8), (-9.8, -47.0)] if flag else None)
    A = F.cap; E = F.ell; Pl = F.poly
    W = F.W; Wb = F.Wb
    cd = 0.10
    # ---- flag-spear on the back (behind everything)
    if flag:
        A('back', 'wood', 0.4, (-3.0, -24.0), (-7.6, -58.0), 0.55, group='flagback', dim=cd)
        Pl('back', 'iron', 0.45, [(-7.2, -58.0), (-8.2, -61.8), (-8.4, -58.0), (-7.9, -57.4)], bevel=0.6, group='flagback', dim=cd)
        A('back', 'wood', 0.5, (-7.3, -55.0), (-12.8, -54.4), 0.4, group='flagback', dim=cd)
        Pl('pen0', 'wine', 0.55, [(-7.6, -54.8), (-12.6, -54.4), (-12.2, -47.2), (-11.0, -48.6), (-10.0, -45.8),
                                  (-9.0, -48.2), (-7.8, -46.8)], bevel=1.2, group='flagback', dim=cd)
        Pl('pen0', 'emblem', 0.6, [(-11.4, -52.0), (-8.6, -52.0), (-8.6, -49.4), (-11.4, -49.4)], bevel=0.5,
           group='flagback', dim=cd, line=False)
    # ---- back coat panel
    Pl('skirt0', 'coat', 9, [(-6.2, -24.2), (0.2, -24.2), (-0.2, -14.6), (-7.6, -14.6)], bevel=2.0, group='skirt', dim=0.06)
    Pl('skirt1', 'coat', 9, [(-7.8, -15.4), (-0.2, -15.4), (0.0, -8.2), (-1.2, -6.8), (-2.6, -8.4), (-3.8, -6.4),
                             (-5.2, -8.0), (-6.4, -6.6), (-7.8, -8.6), (-8.6, -11.0)], bevel=2.0, group='skirt', dim=0.06)
    A('skirt1', 'wine', 9.2, (-8.0, -8.8), (-0.4, -8.0), 0.75, group='skirt', line=False, dim=0.06)
    # ---- legs (plate under the coat), far arm
    legs(F, 'coat', 'iron', 'iron', greave='iron', knee='iron', rth=(2.6, 2.2), rsh=(2.2, 1.9))
    arms(F, 'coat', 'iron', 'iron', near=False, rup=(2.1, 1.9))
    # ---- coat body
    Pl('torso', 'coat', 19, [(-5.6, -37.6), (2.4, -38.0), (5.0, -35.0), (5.6, -29.6), (4.8, -23.4),
                             (-4.8, -23.4), (-6.0, -29.0), (-6.2, -34.2)], bevel=3.0)
    A('torso', 'wine', 20.0, (2.2, -37.0), (-4.8, -25.2), 1.15, line=False)
    for yy in (-35.0, -32.4, -29.8, -27.2):
        E('torso', 'brass', 20.4, (2.6, yy), 0.45, 0.45, line=False)
        E('torso', 'brass', 20.4, (4.4, yy + 0.2), 0.45, 0.45, line=False)
    Pl('torso', 'coat', 20.6, [(-3.6, -39.6), (1.8, -39.8), (2.8, -37.0), (-4.0, -36.8)], bevel=1.2)
    Pl('pelvis', 'coat', 18.5, [(-4.8, -25.0), (4.4, -25.0), (5.0, -17.6), (-5.0, -17.6)], bevel=1.6)
    Pl('pelvis', 'leather', 21, [(-5.0, -25.4), (5.0, -25.4), (5.2, -23.2), (-5.1, -23.2)], bevel=1.0)
    E('pelvis', 'brass', 21.4, (3.6, -24.3), 1.0, 0.95, line=False)
    Pl('pelvis', 'leather', 21.2, [(-4.6, -23.6), (-2.2, -23.6), (-2.3, -19.6), (-4.7, -19.6)], bevel=1.0)
    # ---- front coat panel with tattered wine hem and castle heraldry
    Pl('tabard', 'coat', 27, [(-1.6, -23.6), (4.8, -23.6), (6.2, -14.0), (6.6, -7.4), (5.4, -8.6), (4.2, -6.8),
                              (2.8, -8.4), (1.4, -6.8), (0.2, -8.8), (-1.4, -9.2), (-2.4, -14.0)], bevel=2.2)
    A('tabard', 'wine', 27.3, (-1.6, -9.6), (6.4, -8.2), 0.8, line=False)
    A('tabard', 'wine', 27.3, (5.0, -23.0), (6.4, -9.0), 0.55, line=False)
    Pl('tabard', 'emblem', 27.4, [(0.8, -16.2), (1.4, -16.2), (1.4, -15.4), (2.2, -15.4), (2.2, -16.2), (3.0, -16.2),
                                  (3.0, -15.4), (3.8, -15.4), (3.8, -16.2), (4.4, -16.2), (4.4, -11.8), (0.8, -11.8)],
       bevel=0.6, line=False)
    A('tabard', 'dark', 27.5, (2.6, -13.8), (2.6, -12.2), 0.5, line=False)
    # ---- head: barred great helm with a small crest
    A('head', 'iron', 29, (0.2, -38.6), (0.4, -36.0), 2.6)
    Pl('head', 'iron', 33, [(-4.4, -48.6), (2.0, -49.6), (4.4, -47.8), (5.4, -44.0), (5.2, -39.0), (-4.6, -38.6),
                            (-5.0, -44.0)], bevel=3.0)
    A('head', 'dark', 33.5, (1.4, -45.2), (5.2, -45.0), 0.5, line=False)
    for x in (2.4, 3.5, 4.6):
        A('head', 'dark', 33.5, (x, -44.6), (x - 0.1, -41.2), 0.32, line=False)
    E('head', 'eye', 33.7, (3.9, -45.1), 0.5, 0.45, line=False)
    Pl('head', 'iron', 32.8, [(-3.6, -48.8), (1.8, -50.0), (1.4, -52.0), (-2.8, -51.0)], bevel=0.8)
    A('head', 'brass', 33.4, (-4.6, -39.4), (5.0, -39.6), 0.45, line=False)
    # ---- near arm: coat sleeve, pauldron with brass epaulette, gauntlet
    arms(F, 'coat', 'iron', 'iron', far=False, rup=(2.1, 1.9))
    E('armF', 'iron', 41, (0.8, -34.6), 3.5, 2.8)
    A('armF', 'brass', 41.4, (-1.6, -36.6), (3.2, -36.2), 0.6, line=False)
    for x in (-1.0, 0.6, 2.2):
        A('armF', 'brass', 41.3, (x, -36.0), (x - 0.2, -33.4), 0.32, line=False)
    # ---- big straight sword
    A('weapon', 'leather', 41.5, W(-3.0, 0), W(2.6, 0), 0.85, raw=True, group='weapon', line=False)
    E('weapon', 'iron', 41.6, W(-3.7, 0), 1.15, 1.15, raw=True, group='weapon')
    A('weapon', 'iron', 42.4, W(3.0, -3.9), W(3.0, 3.9), 0.75, raw=True, group='weapon')
    Pl('weapon', 'blade', 42.2, [W(3.4, -1.45), W(30.4, -1.15), W(34.0, 0), W(30.4, 1.15), W(3.4, 1.45)], raw=True,
       bevel=1.3, group='weapon')
    A('weapon', 'iron', 42.3, W(5.0, 0), W(24.0, 0), 0.28, raw=True, group='weapon', line=False, flat_shade=1)
    F.tip = ('weapon', W(34.0, 0), W(3.4, 0))
    # ---- half (kite) shield with the castle, on the far forearm
    sh = [Wb(-2.6, -11.0), Wb(4.6, -11.4), Wb(6.8, -8.6), Wb(7.0, -2.0), Wb(5.0, 4.6), Wb(2.0, 9.6),
          Wb(-0.6, 5.6), Wb(-2.4, -1.6)]
    Pl('shield', 'coat', 35, sh, raw=True, bevel=2.2, group='shield')
    A('shield', 'wine', 35.3, Wb(4.2, -10.4), Wb(3.4, 5.0), 1.3, raw=True, group='shield', line=False)
    Pl('shield', 'emblem', 35.5, [Wb(-0.6, -5.4), Wb(0.0, -5.4), Wb(0.0, -4.6), Wb(0.8, -4.6), Wb(0.8, -5.4),
                                  Wb(1.6, -5.4), Wb(1.6, -4.6), Wb(2.4, -4.6), Wb(2.4, -5.4), Wb(3.0, -5.4),
                                  Wb(3.0, -0.6), Wb(-0.6, -0.6)], raw=True, bevel=0.6, group='shield', line=False)
    A('shield', 'dark', 35.6, Wb(1.2, -2.8), Wb(1.2, -0.8), 0.5, raw=True, group='shield', line=False)
    for (a, b) in ((Wb(-2.6, -11.0), Wb(4.6, -11.4)), (Wb(-2.4, -1.6), Wb(-2.6, -11.0)), (Wb(7.0, -2.0), Wb(5.0, 4.6)),
                   (Wb(5.0, 4.6), Wb(2.0, 9.6)), (Wb(2.0, 9.6), Wb(-0.6, 5.6))):
        A('shield', 'brass', 35.4, a, b, 0.5, raw=True, group='shield', line=False)
    # ---- flag-spear in the far hand (hidden unless drawn); spear head at +x
    A('pole', 'wood', 36.4, Wb(-22.0, 0), Wb(13.0, 0), 0.55, raw=True, group='pole')
    E('pole', 'iron', 36.5, Wb(-22.4, 0), 0.7, 0.7, raw=True, group='pole')
    Pl('pole', 'iron', 36.6, [Wb(12.6, -0.7), Wb(14.4, -1.1), Wb(17.4, 0), Wb(14.4, 1.1), Wb(12.6, 0.7)], raw=True,
       bevel=0.6, group='pole')
    A('pole', 'wood', 36.5, Wb(10.4, 0.2), Wb(10.6, -5.4), 0.4, raw=True, group='pole')
    Pl('pole', 'wine', 36.3, [Wb(10.4, -0.4), Wb(10.6, -5.2), Wb(3.0, -4.8), Wb(4.6, -3.8), Wb(2.2, -2.6),
                              Wb(4.4, -1.4), Wb(3.0, -0.4)], raw=True, bevel=1.0, group='pole')
    Pl('pole', 'emblem', 36.35, [Wb(8.6, -1.4), Wb(8.6, -4.0), Wb(6.2, -4.0), Wb(6.2, -1.4)], raw=True, bevel=0.5,
       group='pole', line=False)
    F.flag = flag
    return F


def anims_raul(F, phase2=False):
    hp = ('pole',)
    g = stance(6.5, -6.5, 1.0, torso=2, head=-2, hF=(9.0, -25.5), weapon_=-42, hB=(7.0, -30.5), shield_=2, hide=hp)
    A = {}
    A['idle'] = breathe(g, amp=0.6, ticks=(14, 12, 14, 12))
    wb = Q(g, fF=None, fB=None, hF=(8.0, -23.0), weapon_=26, torso=3)
    A['walk'] = walk_cycle(wb, step=11, ticks=8, lift=2.6, arm=lambda i, ph: dict(
        hF=(8.0 + 0.6 * math.cos(math.pi * i / 4), -23.0 + 0.4 * abs(math.sin(math.pi * i / 4)))))
    h = hurt_pair(g, hand=(-2, 1))
    for _, p in h['frames']:
        p['torso'] = g['torso'] + (p['torso'] - g['torso']) * 0.6
        p['head'] = g['head'] + (p['head'] - g['head']) * 0.6
    A['hurt'] = h
    # stagger: posture broken -> drops to a knee (1.3 s opening), leaning on the sword
    st = std_stagger(g, kneel_hand=(8.0, -20.0), kneel_w=36, reel_w=-60, drop_w=30,
                     extra=dict(hB=(4.0, -20.0), shield_=-10, armB=None, foreB=None, hide=hp))
    st['frames'][2] = (40, st['frames'][2][1])
    st['frames'][3] = (40, st['frames'][3][1])
    A['stagger'] = st
    # kneeling salute (defeat): one knee down, shield set aside, sword raised before the face, held
    kn = dict(fF=(7.5, 0.0), fB=(-7.5, 0.4, 72), root=(0, 9.0), torso=4)
    ks0 = Q(g, **kn, head=10, hF=(10.0, -16.0), weapon_=60, hB=(3.0, -17.0), shield_=-6)
    ks1 = Q(g, **kn, head=12, hF=(9.0, -17.0), weapon_=40, hB=(-6.0, -8.0), shield_=-28)
    ks2 = Q(g, **kn, head=6, hF=(5.0, -24.0), weapon_=-90, hB=(-6.5, -7.5), shield_=-30)
    ks3 = Q(ks2, head=16, hF=(5.0, -24.5), torso=6)
    A['kneel_salute'] = dict(loop=False, frames=[(14, ks0), (18, ks1), (16, ks2), (70, ks3)])
    # death chains from the kneeling salute: sags, then falls forward
    A['death'] = dict(loop=False, frames=[
        (10, Q(ks3, head=24, torso=12, hF=(8.0, -19.0), weapon_=34, root=(0, 9.6))),
        (12, Q(ks3, head=26, torso=36, hF=(13.0, -8.0), weapon_=10, hB=(-2.0, -6.0), root=(0, 10.4))),
        (14, Q(ks3, head=20, torso=58, hF=(16.0, -4.0), weapon_=4, hB=(4.0, -3.0), fF=(5.0, 0, 50), fB=(-7.0, 0.4, 76),
               root=(0, 11.0))),
        (60, Q(g, pelvis=84, torso=6, head=12, fF=None, fB=None, legF=-4, shinF=8, footF=40, legB=4, shinB=10,
               footB=50, hF=None, armF=-96, foreF=-14, weapon_=2, hB=None, armB=-110, foreB=-10, shield_=86,
               root=(6, 18), ground=True, drape=[0, 0])),
    ])
    # slash: sword raised over the shoulder, wrist flips to show the flat, diagonal cut
    s0 = Q(g, hF=(3.0, -38.0), weapon_=-142, torso=-2, head=-2, fF=(7.5, 0), fB=(-7.0, 0), root=(-0.5, 1.4))
    s1 = Q(s0, weapon_=-136, scale={'weapon': (1.0, 1.9)})
    s2 = Q(s1, root=(-0.8, 1.7), torso=-3)
    sa = Q(g, hF=(14.0, -30.5), weapon_=-12, torso=10, head=-6, fF=(10.5, 0), fB=(-7.5, 0.4, 18), root=(2.0, 2.2))
    sb = Q(sa, hF=(13.0, -21.0), weapon_=40, torso=15, root=(2.5, 2.8))
    sr = Q(sb, hF=(10.0, -17.0), weapon_=24, torso=17, head=0, root=(2.5, 3.2), hB=(6.0, -27.0))
    A['slash'] = attack(T(0.7), T(0.18), T(0.7), [(12, s0), (14, s1), (16, s2)], [(5, sa), (6, sb)],
                        [(24, sr), (18, Q(g, torso=8, root=(1.0, 1.8)))])
    # shove: shield-free shoulder drawn back, then a flat shove with the half shield
    v0 = Q(g, torso=-9, head=-2, hB=(2.5, -30.0), shield_=-6, hF=(4.0, -26.0), weapon_=-60, fF=(8.0, 0), fB=(-7.5, 0),
           root=(-1.5, 2.0))
    v1 = Q(v0, torso=-12, hB=(1.5, -30.5), root=(-2.0, 2.4))
    va = Q(g, torso=18, head=-6, hB=(16.0, -30.0), shield_=8, hF=(6.0, -26.0), weapon_=-50, fF=(12.0, 0),
           fB=(-9.0, 0.4, 20), root=(3.0, 3.0))
    vb = Q(va, hB=(18.0, -29.5), shield_=10, torso=21, root=(3.5, 3.2))
    vr = Q(vb, torso=23, head=0, hB=(16.0, -26.0), shield_=16, root=(3.5, 3.8))
    A['shove'] = attack(T(0.9), T(0.18), T(1.0), [(16, v0), (22, v1), (16, v1)], [(5, va), (6, vb)],
                        [(32, vr), (28, Q(g, torso=8, root=(1.0, 1.8)))], parts=['shield'], tips=False)
    # plant (flag-spear division line): far hand draws the flag-spear from the back, stabs the butt into
    # the floor twice (the two lines), presses down (active), pulls it out and returns it
    ph = ('flagback', 'shield') if False else ('flagback',)
    low = dict(hF=(10.0, -22.0), weapon_=38)
    p0 = Q(g, **low, hB=(-5.0, -44.0), armB=None, foreB=None, shield_=None, torso=-2, head=-6, root=(0, 1.2))
    zf = {'armB': 30, 'foreB': 30, 'handB': 30, 'shield': -26}
    p1 = Q(p0, hB=(-1.0, -50.0), pole_=-98, hide=ph, z=zf)
    p2 = Q(p0, hB=(8.0, -44.0), pole_=-89, hide=ph, torso=2, head=-4, z=zf)
    p3 = Q(p2, hB=(10.0, -22.5), pole_=-90, torso=14, head=6, root=(1.0, 3.0), fF=(9.0, 0), fB=(-7.0, 0))
    p4 = Q(p3, hB=(12.0, -32.0), pole_=-90, torso=8, head=0, root=(1.5, 2.0))
    p5 = Q(p3, hB=(14.0, -22.0), pole_=-90, torso=20, head=8, root=(2.0, 3.4), fF=(10.0, 0), fB=(-7.5, 0))
    pa = Q(p5, hB=(14.0, -21.4), torso=21, root=(2.0, 3.8), head=10)
    pr0 = Q(p4, hB=(11.0, -36.0), pole_=-92, torso=4, root=(1.0, 1.6))
    pr1 = Q(p0, hide=hp, hB=(-4.0, -45.0), torso=0)
    if not phase2:
        A['plant'] = attack(T(1.35), T(0.18), T(1.2), [(12, p0), (12, p1), (14, p2), (14, p3), (10, p4), (19, p5)],
                            [(11, pa)], [(36, pr0), (20, pr1), (16, g)], parts=['pole'], tips=False)
    else:
        # phase 2+: the flag already stands in the floor in front of him (a separate prop). He grips it low,
        # wrenches it out, raises it, stabs it down again (the lines) and leaves it standing there.
        zf3 = {'armB': 30, 'foreB': 30, 'handB': 30, 'shield': -26}
        g0 = Q(g, **low, hB=(12.0, -24.0), armB=None, foreB=None, shield_=None, torso=10, head=4, root=(1.0, 2.6),
               fF=(9.0, 0), fB=(-7.0, 0), hide=hp)
        g1 = Q(g0, hide=(), pole_=-90, z=zf3, hB=(12.0, -24.5))
        g2 = Q(g1, hB=(11.0, -36.0), pole_=-91, torso=2, head=-2, root=(0.5, 1.4))
        g3 = Q(g2, hB=(10.0, -40.0), pole_=-89, torso=-2, head=-4, root=(0, 1.0))
        q4 = Q(p3, z=zf3)
        q5 = Q(p5, z=zf3)
        qa_ = Q(pa, z=zf3)
        # released: the flag stays in the boards (prop), his far hand returns to his side
        rel0 = Q(g, hide=hp, hB=(10.0, -26.0), armB=None, foreB=None, shield_=None, torso=12, head=6, root=(1.5, 3.0),
                 hF=(10.0, -22.0), weapon_=38)
        rel1 = Q(g, hide=hp, torso=6, root=(1.0, 1.8))
        A['plant'] = attack(T(1.35), T(0.18), T(1.2), [(12, g0), (12, g1), (14, g2), (14, g3), (10, q4), (19, q5)],
                            [(11, qa_)], [(36, rel0), (20, rel1), (16, g)], parts=['pole'], tips=False)
    # triple (three-beat pursuit): sword upright beside the head, three cuts with three steps
    t0 = Q(g, hF=(4.5, -35.0), weapon_=-92, torso=0, head=-2, fF=(7.0, 0), fB=(-6.5, 0), root=(0, 1.4))
    t1 = Q(t0, root=(0, 1.8), hF=(4.5, -34.6))
    c1 = Q(g, hF=(14.0, -30.0), weapon_=-6, torso=10, head=-6, fF=(10.0, 0), fB=(-7.0, 0.4, 16), root=(2.0, 2.0))
    k1 = Q(g, hF=(6.0, -36.0), weapon_=-118, torso=2, fF=(6.0, 0), fB=(-9.0, 0), root=(0.5, 1.6))
    c2 = Q(g, hF=(14.0, -25.0), weapon_=22, torso=12, head=-6, fF=(11.0, 0), fB=(-7.0, 0.4, 16), root=(2.0, 2.4))
    k2 = Q(g, hF=(7.0, -38.0), weapon_=-104, torso=0, fF=(6.5, 0), fB=(-9.5, 0), root=(0.5, 1.6))
    c3 = Q(g, hF=(15.5, -28.0), weapon_=6, torso=16, head=-8, fF=(12.5, 0), fB=(-8.5, 0.4, 22), root=(3.0, 2.8))
    f3 = Q(c3, hF=(14.0, -19.0), weapon_=34, torso=19, root=(3.0, 3.2))
    tr = Q(f3, hF=(11.0, -16.0), weapon_=22, torso=20, head=0, root=(3.0, 3.6), hB=(5.0, -26.0))
    tri = attack(T(0.85), T(0.9), T(1.5), [(20, t0), (31, t1)], [(7, c1), (11, k1), (7, c2), (11, k2), (7, c3), (11, f3)],
                 [(50, tr), (40, Q(g, torso=8, root=(1.0, 1.8)))])
    tri['hits'] = [(2, 3), (4, 5), (6, 7)]
    tri['hit'] = (2, 3)
    A['triple'] = tri
    # rising (knee-low reverse cut): tip near the floor, far leg folded -> rising diagonal
    r0 = Q(g, hF=(8.0, -15.0), weapon_=20, torso=14, head=-4, fF=(9.0, 0), fB=(-7.5, 0.4, 66), root=(0, 7.0),
           hB=(6.0, -23.0))
    r1 = Q(r0, root=(0, 7.4), hF=(8.0, -14.6))
    ra = Q(g, hF=(14.0, -32.0), weapon_=-48, torso=4, head=-6, fF=(10.0, 0), fB=(-7.0, 0.4, 20), root=(2.0, 1.6))
    rb = Q(ra, hF=(10.0, -41.0), weapon_=-80, torso=-2, root=(2.0, 0.8))
    rr = Q(rb, hF=(6.0, -42.0), weapon_=-112, torso=-6, head=-8, root=(2.0, 0.6), hB=(9.0, -27.0))
    A['rising'] = attack(T(1.0), T(0.18), T(1.3), [(20, r0), (40, r1)], [(5, ra), (6, rb)],
                         [(44, rr), (34, Q(g, torso=4, root=(1.0, 1.4)))])
    # salute thrust: shield dropped, sword vertical before the chest, breath held, straight lunge
    nos = ('shield',) + hp
    q0 = Q(g, hB=(0.0, -16.0), shield_=40, hF=(8.0, -26.0), weapon_=-60, torso=0, head=2)
    q1 = Q(g, hide=nos, hF=(5.5, -30.0), weapon_=-90, hB=(-1.5, -22.0), torso=0, head=4, fF=(6.0, 0), fB=(-6.0, 0),
           root=(0, 1.0))
    q2 = Q(q1, root=(0, 0.7), head=3)
    qa = Q(g, hide=nos, hF=(14.0, -29.0), weapon_=-3, torso=16, head=-8, fF=(13.0, 0), fB=(-10.0, 0.3, 24),
           root=(3.0, 3.6), hB=(-4.0, -27.0))
    qb = Q(qa, hF=(17.5, -29.0), weapon_=-2, torso=20, root=(4.0, 4.0), hB=(-6.0, -28.0))
    qr = Q(qb, hF=(16.0, -25.0), weapon_=14, torso=24, head=2, root=(4.0, 4.6))
    sal = attack(T(1.4), T(0.18), T(1.8), [(14, q0), (16, q1), (54, q2)], [(4, qa), (7, qb)],
                 [(60, qr), (48, Q(g, hide=nos, torso=8, root=(1.0, 1.8), hB=(-1.0, -22.0)))])
    if phase2:
        sal['frames'][0] = (sal['frames'][0][0], Q(q0, hide=nos))
    A['salute_thrust'] = sal
    # salute (phase-3/4 cue): the kingdom sword salute, blade upright before the face, held; no shield
    u0 = Q(g, hide=nos, hF=(6.0, -27.0), weapon_=-70, hB=(-1.5, -22.0), torso=2, head=4)
    u1 = Q(q1, hF=(4.5, -33.0), weapon_=-90, head=8, root=(0, 0.6))
    u2 = Q(u1, head=10, root=(0, 0.8))
    A['salute'] = dict(loop=False, frames=[(12, u0), (14, u1), (44, u2), (10, u1), (10, Q(g, hide=nos, torso=4))])
    # flag_down (phase-2 cue): takes the flag off his back and holds it upright
    d0 = Q(g, hB=(-5.0, -44.0), armB=None, foreB=None, shield_=None, torso=-2, head=-6, hF=(9.0, -22.0), weapon_=36)
    zf2 = {'armB': 30, 'foreB': 30, 'handB': 30, 'shield': -26}
    d1 = Q(d0, hB=(-1.0, -50.0), pole_=-98, hide=('flagback',), z=zf2)
    d2 = Q(d0, hB=(11.0, -33.0), pole_=-90, hide=('flagback',), torso=2, head=-2, z=zf2)
    d3 = Q(d2, hB=(11.0, -33.4), root=(0, 1.3), head=0)
    A['flag_down'] = dict(loop=False, frames=[(12, d0), (12, d1), (16, d2), (40, d3)])
    return A


# ================================================================== K-PAL-B01 Rowen (spar instructor) / H-PAL-B01 old Rowen
def head_bare(F, hair='hair', beard=None, scar=False, z=33):
    A = F.cap; E = F.ell; Pl = F.poly
    A('head', 'skin', 29, (0.3, -38.8), (0.5, -36.0), 2.1)
    E('head', 'skin', z, (0.7, -42.4), 3.5, 4.1)
    E('head', 'skin', z + 0.2, (4.0, -42.0), 0.8, 0.9, line=False)          # nose
    Pl('head', hair, z + 0.5, [(-3.9, -46.4), (1.4, -47.6), (3.9, -46.0), (4.1, -44.4), (2.0, -45.0), (0.0, -44.2),
                               (-1.2, -41.2), (-2.6, -39.0), (-4.0, -39.6), (-4.6, -42.6)], bevel=1.6)
    E('head', 'eye', z + 0.6, (2.9, -42.9), 0.45, 0.5, line=False)
    A('head', hair, z + 0.6, (2.0, -44.0), (3.6, -44.2), 0.32, line=False, flat_shade=1)    # brow
    if beard:
        Pl('head', beard, z + 0.4, [(-0.6, -41.4), (1.2, -40.0), (4.2, -40.2), (4.0, -38.2), (2.0, -37.0), (-0.4, -38.0)],
           bevel=1.0)
    if scar:
        A('head', 'scar', z + 0.7, (1.8, -45.0), (3.2, -40.6), 0.3, line=False)


def build_rowen(old=False):
    F = Fig(mats_kingdom(), sx=1.04, sy=1.02 if not old else 1.06,
            skirt=[(-3.0, -23.6), (-4.2, -15.2), (-5.0, -7.4)])
    A = F.cap; E = F.ell; Pl = F.poly
    W = F.W; Wb = F.Wb
    coat = 'ivory'
    # back coat panel
    Pl('skirt0', coat, 9, [(-6.0, -24.2), (0.2, -24.2), (-0.2, -14.8), (-7.2, -14.8)], bevel=2.0, group='skirt', dim=0.06)
    Pl('skirt1', coat, 9, [(-7.4, -15.6), (-0.2, -15.6), (0.0, -7.6), (-7.8, -7.6)], bevel=2.0, group='skirt', dim=0.06)
    A('skirt1', 'gold', 9.2, (-7.6, -8.4), (-0.2, -8.2), 0.55, group='skirt', line=False, dim=0.06, flat_shade=2)
    if old:
        legs(F, 'steel', 'steel', 'steel', greave='steel', knee='steel', rth=(2.6, 2.2), rsh=(2.2, 1.9))
        arms(F, 'steel', 'steel', 'steel', near=False, rup=(2.1, 1.9))
    else:
        legs(F, 'brown', 'steel', 'leather', greave='steel', rth=(2.5, 2.1), rsh=(2.1, 1.8))
        arms(F, 'linen', 'steel', 'leather', near=False)
    # body
    body = 'steel' if old else coat
    Pl('torso', body, 19, [(-5.4, -37.4), (2.2, -37.8), (4.8, -34.8), (5.3, -29.6), (4.6, -23.4),
                           (-4.6, -23.4), (-5.8, -29.0), (-6.0, -34.0)], bevel=3.0)
    if old:
        Pl('torso', 'ivory', 19.6, [(-1.0, -36.8), (2.6, -37.0), (4.6, -34.4), (5.0, -29.4), (4.2, -24.0), (-0.6, -24.0)],
           bevel=2.0)
        A('torso', 'gold', 20.2, (1.4, -36.0), (3.6, -26.0), 0.45, line=False, flat_shade=2)
    else:
        A('torso', 'blue', 20.2, (2.4, -37.2), (-4.6, -25.4), 1.1, line=False)       # diagonal sash
        for yy in (-34.6, -31.6, -28.6):
            E('torso', 'gold', 20.4, (4.0, yy), 0.42, 0.42, line=False)
    Pl('torso', coat, 20.6, [(-3.4, -39.2), (1.6, -39.4), (2.6, -37.0), (-3.8, -36.8)], bevel=1.2)
    Pl('pelvis', body, 18.5, [(-4.6, -25.0), (4.2, -25.0), (4.8, -17.6), (-4.8, -17.6)], bevel=1.6)
    Pl('pelvis', 'blue', 21, [(-4.9, -25.8), (4.9, -25.8), (5.1, -23.0), (-5.0, -23.0)], bevel=1.0)   # waist sash
    Pl('pelvis', 'blue', 21.2, [(-4.8, -23.6), (-2.6, -23.6), (-3.0, -16.4), (-4.2, -15.4), (-5.2, -16.6)], bevel=1.0)
    A('pelvis', 'leather', 21.4, (-4.9, -23.0), (5.0, -23.0), 0.5, line=False)
    E('pelvis', 'gold', 21.6, (3.6, -23.0), 0.8, 0.7, line=False)
    # front coat panel
    Pl('tabard', coat, 27, [(-1.6, -23.6), (4.6, -23.6), (6.0, -14.0), (6.4, -7.6), (-1.0, -8.4), (-2.2, -14.0)], bevel=2.2)
    A('tabard', 'gold', 27.3, (-1.2, -8.8), (6.2, -8.0), 0.55, line=False, flat_shade=2)
    A('tabard', 'gold', 27.3, (5.0, -23.0), (6.2, -8.8), 0.4, line=False, flat_shade=2)
    if not old:
        A('tabard', 'blue', 27.2, (2.2, -22.6), (2.6, -9.6), 0.9, line=False)
    else:
        A('tabard', 'blue', 27.2, (2.0, -22.6), (2.4, -9.6), 1.3, line=False)
        E('tabard', 'gold', 27.4, (2.2, -16.4), 1.0, 1.0, line=False)
    # head
    head_bare(F, hair='hairg' if old else 'hair', scar=old, beard='hairg' if old else None)
    # near arm
    if old:
        arms(F, 'steel', 'steel', 'steel', far=False, rup=(2.1, 1.9))
    else:
        arms(F, 'linen', 'steel', 'leather', far=False)
    E('armF', 'steel', 41, (0.8, -34.6), 3.5, 2.8)
    E('armF', 'blue', 41.3, (1.0, -33.4), 1.1, 1.0, line=False)
    A('armF', 'gold', 41.2, (-2.4, -33.0), (3.8, -32.4), 0.4, line=False, flat_shade=2)
    # broad straight sword with a white practice cloth
    A('weapon', 'leather', 41.5, W(-2.8, 0), W(2.6, 0), 0.85, raw=True, group='weapon', line=False)
    E('weapon', 'gold', 41.6, W(-3.4, 0), 1.0, 1.0, raw=True, group='weapon')
    A('weapon', 'gold', 42.4, W(3.0, -3.6), W(3.0, 3.6), 0.7, raw=True, group='weapon')
    Pl('weapon', 'blade', 42.2, [W(3.4, -1.65), W(26.0, -1.45), W(29.6, 0), W(26.0, 1.45), W(3.4, 1.65)], raw=True,
       bevel=1.4, group='weapon')
    A('weapon', 'steel', 42.3, W(5.0, 0), W(21.0, 0), 0.3, raw=True, group='weapon', line=False, flat_shade=2)
    if not old:
        A('weapon', 'white', 42.6, W(4.6, -1.9), W(5.4, 1.9), 0.6, raw=True, group='weapon', line=False)
        Pl('weapon', 'white', 42.5, [W(4.6, 1.4), W(5.8, 1.4), W(7.6, 5.0), W(6.4, 5.8)], raw=True, bevel=0.6,
           group='weapon', line=False)
    F.tip = ('weapon', W(29.6, 0), W(3.4, 0))
    floor_weapon(F, x0=7.0)
    if old:   # round guard shield with a laurel, on the far hand
        E('shield', 'steel', 35, Wb(3.2, -2.0), 5.0, 8.6, raw=True, group='shield')
        E('shield', 'gold', 35.2, Wb(3.4, -2.0), 1.6, 1.8, raw=True, group='shield', line=False)
        for k in range(7):
            a = math.radians(-60 + k * 20)
            E('shield', 'gold', 35.3, Wb(3.4 + 3.4 * math.sin(a) * 0.55, -2.0 + 6.2 * -math.cos(a) * 0.0 + 6.0 * (k / 6.0 - 0.5)),
              0.45, 0.7, raw=True, group='shield', line=False)
        A('shield', 'gold', 35.25, Wb(-1.4, -2.0), Wb(8.0, -2.0), 0.0, raw=True, group='shield', line=False)
    return F


def anims_rowen(F, old=False):
    hs = () if old else ()
    g = stance(6.5, -6.5, 1.0, torso=3, head=-3, hF=(9.0, -25.0), weapon_=-36, gB=-3.2)
    if old:
        g = Q(g, gB=None, hB=(7.0, -30.0), shield_=0)
    A = {}
    A['idle'] = breathe(g, amp=0.6, ticks=(14, 12, 14, 12))
    wb = Q(g, fF=None, fB=None, gB=None, hF=(8.0, -22.5), weapon_=34, torso=3, armB=0, foreB=-16)
    if old:
        wb = Q(wb, armB=None, foreB=None, hB=(7.0, -29.0))
    A['walk'] = walk_cycle(wb, step=12, ticks=7, arm=lambda i, ph: ({} if old else dict(
        armB=2 - 16 * math.cos(math.pi * i / 4))))
    h = hurt_pair(g, hand=(-2, 1))
    A['hurt'] = h
    st = std_stagger(g, kneel_hand=(8.0, -19.0), kneel_w=40, reel_w=-60, drop_w=30,
                     extra=dict(gB=None, **({'hB': (4.0, -20.0), 'shield_': -10, 'armB': None, 'foreB': None} if old else {})))
    st['frames'][2] = (40, st['frames'][2][1]); st['frames'][3] = (40, st['frames'][3][1])
    A['stagger'] = st
    # yield (spar over): lowers the sword, small nod
    lowd = Q(g, gB=None, hF=(9.0, -21.0), weapon_=62, torso=1, head=0, armB=4, foreB=-12, fF=(5.0, 0), fB=(-5.0, 0),
             root=(0, 0.4))
    if old:
        lowd = Q(lowd, armB=None, foreB=None, hB=(4.0, -24.0), shield_=6)
    A['yield'] = dict(loop=False, frames=[
        (12, Q(lowd, hF=(10.0, -23.0), weapon_=30, head=-2)),
        (12, lowd),
        (10, Q(lowd, head=16, torso=4)),
        (30, Q(lowd, head=5)),
    ])
    # kneel (cutscene): one knee down, both hands on the hilt, sword tip resting on the floor ahead
    kn = Q(g, fF=(7.5, 0.0), fB=(-7.5, 0.4, 72), root=(0, 9.0), torso=8, head=14, hF=(8.5, -19.5), weapon_=44, gB=-3.0)
    if old:
        kn = Q(kn, gB=None, hB=(-5.0, -8.0), shield_=-30)
    A['kneel'] = dict(loop=True, frames=[(30, kn), (30, Q(kn, root=(0, 9.4), head=16))])
    # death: non-lethal spar -> yields on one knee, sword on the floor, open hand raised
    A['death'] = yield_frames(g, extra=({'hB': (-5.0, -8.0), 'shield_': -30, 'armB': None, 'foreB': None} if old else None))
    # salute: hilt before the chest, blade vertical before the face
    sl = Q(g, gB=None, hF=(5.0, -29.5), weapon_=-90, torso=0, head=0, armB=6, foreB=-14, fF=(4.5, 0), fB=(-4.5, 0),
           root=(0, 0.3))
    if old:
        sl = Q(sl, armB=None, foreB=None, hB=(1.0, -24.0), shield_=4)
    A['salute'] = dict(loop=False, frames=[(10, Q(sl, hF=(8.0, -24.0), weapon_=-60)), (12, sl), (40, Q(sl, head=3))])
    # talk (loop): sword lowered in the near hand, far hand gestures
    tk = Q(g, gB=None, hF=(7.0, -21.0), weapon_=66, torso=1, head=-2, fF=(5.0, 0), fB=(-5.0, 0), root=(0, 0.4))
    if old:
        A['talk'] = dict(loop=True, frames=[(20, Q(tk, hB=(6.0, -29.0), shield_=0)), (16, Q(tk, hB=(6.0, -29.5), shield_=0, head=-4)),
                                             (20, Q(tk, hB=(6.0, -29.0), shield_=0, head=0)), (16, Q(tk, hB=(6.0, -29.2), shield_=0, head=-3))])
    else:
        A['talk'] = dict(loop=True, frames=[
            (20, Q(tk, hB=(8.0, -28.0))), (16, Q(tk, hB=(9.5, -31.0), head=-4)),
            (20, Q(tk, hB=(7.0, -26.5), head=0)), (16, Q(tk, hB=(8.5, -29.5), head=-3))])
    # shoulder (loop): relaxed, sword resting on the shoulder
    sh = Q(g, gB=None, hF=(3.5, -31.0), weapon_=-158, torso=-1, head=-2, fF=(4.5, 0), fB=(-5.0, 0), root=(0, 0.3),
           hB=(-3.5, -24.0))
    if old:
        sh = Q(sh, hB=(3.0, -25.0), shield_=6)
    A['shoulder'] = breathe(sh, amp=0.5, ticks=(16, 14, 16, 14), arm_keys=())
    # tap: taps the floor twice with the sword tip
    tp = Q(g, gB=None, hF=(9.0, -21.0), weapon_=58, torso=4, head=4)
    tu = Q(tp, hF=(9.5, -25.0), weapon_=40, head=2)
    A['tap'] = dict(loop=False, frames=[(10, tu), (8, tp), (8, tu), (8, tp), (16, Q(g, torso=4))])
    # slash: sword laid along the shoulder, toes fixed -> waist-high arc
    s0 = Q(g, hF=(3.0, -33.5), weapon_=178, gB=-3.0, torso=-4, head=-2, fF=(8.0, 0), fB=(-7.0, 0), root=(-0.5, 1.6))
    s1 = Q(s0, root=(-0.8, 1.9), torso=-5)
    sa = Q(g, hF=(14.0, -26.5), weapon_=-4, gB=-3.0, torso=10, head=-6, fF=(10.5, 0), fB=(-7.5, 0.4, 18), root=(2.0, 2.2))
    sb = Q(sa, hF=(12.0, -25.0), weapon_=12, scale={'weapon': (0.62, 1.0)}, torso=14, root=(2.5, 2.4))
    sr = Q(sa, scale=None, hF=(12.0, -20.0), weapon_=40, torso=16, head=0, root=(2.5, 2.8))
    A['slash'] = attack(T(0.75), T(0.18), T(0.7), [(15, s0), (30, s1)], [(5, sa), (6, sb)],
                        [(24, sr), (18, Q(g, torso=8, root=(1.0, 1.6)))])
    # thrust (half-step): point rises from low to aligned, breath held -> straight thrust
    t0 = Q(g, hF=(2.0, -23.0), weapon_=30, torso=2, head=0, fF=(8.0, 0), fB=(-7.0, 0), root=(0, 1.6))
    t1 = Q(t0, hF=(0.5, -25.0), weapon_=-3, root=(-0.5, 2.0))
    t2 = Q(t1, root=(-0.6, 2.2))
    ta = Q(g, hF=(12.0, -27.0), weapon_=-3, torso=12, head=-8, fF=(11.5, 0), fB=(-8.5, 0.3, 20), root=(2.5, 2.6))
    tb = Q(ta, hF=(15.0, -27.0), weapon_=-2, torso=15, root=(3.0, 3.0))
    tr = Q(tb, hF=(13.5, -23.0), weapon_=16, torso=17, head=0, root=(3.0, 3.4))
    A['thrust'] = attack(T(0.85), T(0.18), T(0.7), [(14, t0), (14, t1), (23, t2)], [(4, ta), (7, tb)],
                         [(24, tr), (18, Q(g, torso=8, root=(1.0, 1.6)))])
    # double (two-beat): two arcs 27 ticks apart
    d0 = Q(g, hF=(3.5, -36.0), weapon_=-128, torso=-3, head=-2, fF=(7.5, 0), fB=(-7.0, 0), root=(-0.5, 1.4))
    d1 = Q(d0, root=(-0.6, 1.7))
    c1 = Q(g, hF=(14.0, -28.0), weapon_=8, torso=11, head=-6, fF=(10.0, 0), fB=(-7.0, 0.4, 16), root=(2.0, 2.0))
    k1 = Q(g, hF=(5.0, -24.0), weapon_=160, torso=-2, fF=(7.0, 0), fB=(-9.0, 0), root=(1.0, 1.8), gB=-3.0)
    k2 = Q(k1, hF=(3.0, -27.0), weapon_=178)
    c2 = Q(g, hF=(14.5, -27.0), weapon_=-6, torso=13, head=-6, fF=(11.0, 0), fB=(-7.5, 0.4, 20), root=(2.5, 2.4))
    f2 = Q(c2, hF=(12.5, -21.0), weapon_=30, torso=16, root=(2.5, 2.8))
    dbl = attack(T(0.8), T(0.65), T(1.2), [(24, d0), (24, d1)], [(6, c1), (10, k1), (11, k2), (6, c2), (6, f2)],
                 [(40, Q(f2, hF=(11.0, -18.0), weapon_=26, torso=18, root=(2.5, 3.2))),
                  (32, Q(g, torso=8, root=(1.0, 1.6)))])
    dbl['hits'] = [(2, 3), (5, 6)]
    dbl['hit'] = (2, 3)
    A['double'] = dbl
    # sweep_low: sword lowered until the cloth brushes the floor, ankle-height arc
    w0 = Q(g, hF=(6.0, -15.0), weapon_=14, torso=16, head=-2, fF=(9.0, 0), fB=(-8.0, 0.3, 40), root=(0, 5.6))
    w1 = Q(w0, root=(0, 6.0), hF=(6.0, -14.6))
    wa = Q(g, hF=(13.0, -14.0), weapon_=6, torso=20, head=-6, fF=(11.5, 0), fB=(-8.5, 0.3, 40), root=(2.5, 6.4))
    wbb = Q(wa, hF=(12.0, -13.0), weapon_=10, scale={'weapon': (0.62, 1.0)}, torso=22, root=(3.0, 6.6))
    A['sweep_low'] = attack(T(1.0), T(0.18), T(1.1), [(24, w0), (36, w1)], [(5, wa), (6, wbb)],
                            [(36, Q(wa, hF=(12.0, -12.0), weapon_=14, torso=24, root=(3.0, 6.8))),
                             (30, Q(g, torso=10, root=(1.0, 2.4)))])
    if old:
        for name in ('slash', 'thrust', 'double', 'sweep_low', 'tap', 'idle', 'hurt'):
            for _, p in A[name]['frames']:
                p.pop('gB', None)
                if 'hB' not in p and 'armB' not in p:
                    p['hB'] = (7.0, -30.0)
                p.setdefault('shield!', 0)
        A['guard'] = breathe(Q(g, hB=(9.0, -37.0), shield_=-4, torso=5, head=2, hF=(6.0, -26.0), weapon_=-20), amp=0.5)
    return A


# ================================================================== K-PAL-N01 blue-sash cadet
def build_cadet():
    F = Fig(mats_kingdom(), sx=0.98, sy=0.955)
    A = F.cap; E = F.ell; Pl = F.poly
    W = F.W
    legs(F, 'brown', 'brown', 'leather', wrap='linen', rth=(2.8, 2.4), rsh=(2.1, 1.8))
    arms(F, 'pad', 'pad', 'skin', bracer='leather', near=False)
    Pl('torso', 'pad', 19, [(-5.2, -37.2), (2.2, -37.6), (4.6, -34.6), (5.0, -29.6), (4.4, -23.6),
                            (-4.4, -23.6), (-5.6, -29.0), (-5.8, -34.0)], bevel=3.0)
    for yy in (-34.2, -31.2, -28.2):
        A('torso', 'linen', 19.4, (-5.2, yy), (4.8, yy + 0.2), 0.3, line=False, flat_shade=1)
    for yy in (-35.0, -32.4, -29.8):
        A('torso', 'leather', 19.6, (2.8, yy), (4.6, yy), 0.4, line=False)
    Pl('pelvis', 'pad', 18.5, [(-4.6, -25.0), (4.0, -25.0), (4.8, -17.4), (-4.8, -17.4)], bevel=1.6)
    Pl('tabard', 'pad', 27, [(-1.4, -23.4), (4.6, -23.4), (5.2, -16.8), (-1.8, -17.0)], bevel=2.0)
    Pl('pelvis', 'blue', 21, [(-4.8, -26.0), (4.8, -26.0), (5.0, -23.0), (-4.9, -23.0)], bevel=1.0)
    Pl('tabard', 'blue', 27.5, [(3.2, -23.6), (5.0, -23.6), (5.6, -14.6), (4.8, -13.2), (3.6, -14.4)], bevel=0.9)
    # face + padded round practice helm
    A('head', 'skin', 29, (0.3, -38.8), (0.5, -36.0), 2.0)
    E('head', 'skin', 31, (0.8, -42.4), 3.4, 4.0)
    E('head', 'skin', 31.2, (4.0, -42.0), 0.8, 0.9, line=False)
    E('head', 'eye', 31.6, (2.9, -42.8), 0.45, 0.5, line=False)
    E('head', 'pad', 33, (-0.4, -44.6), 4.6, 3.6)
    Pl('head', 'pad', 32.8, [(-4.8, -44.6), (0.6, -44.0), (0.4, -40.6), (-1.2, -38.4), (-4.0, -38.6), (-5.0, -41.2)], bevel=1.6)
    for x in (-2.8, -0.6, 1.6):
        A('head', 'linen', 33.3, (x, -47.8), (x - 0.4, -42.0), 0.3, line=False, flat_shade=1)
    arms(F, 'pad', 'pad', 'skin', bracer='leather', far=False)
    E('armF', 'pad', 40.6, (0.9, -33.6), 2.7, 2.3)
    # leather-capped wooden sword
    A('weapon', 'leather', 41.5, W(-2.0, 0), W(2.2, 0), 0.75, raw=True, group='weapon', line=False)
    E('weapon', 'wood', 41.6, W(-2.6, 0), 0.9, 0.9, raw=True, group='weapon')
    A('weapon', 'wood', 42.4, W(2.7, -2.8), W(2.7, 2.8), 0.65, raw=True, group='weapon')
    Pl('weapon', 'wood', 42.2, [W(3.0, -1.3), W(18.0, -1.2), W(19.2, 0), W(18.0, 1.2), W(3.0, 1.3)], raw=True,
       bevel=1.0, group='weapon')
    A('weapon', 'white', 42.5, W(16.4, -1.4), W(16.8, 1.4), 0.5, raw=True, group='weapon', line=False)
    E('weapon', 'leather', 42.6, W(19.0, 0), 2.2, 1.6, raw=True, group='weapon')
    F.tip = ('weapon', W(21.2, 0), W(3.0, 0))
    floor_weapon(F, x0=7.0)
    return F


def anims_cadet(F):
    g = stance(6.0, -5.5, 1.2, torso=4, head=-3, hF=(8.5, -23.5), weapon_=-30, armB=10, foreB=-30)
    A = {}
    A['idle'] = breathe(g, amp=0.7)
    wb = Q(g, fF=None, fB=None, hF=(7.5, -21.5), weapon_=24, torso=4)
    A['walk'] = walk_cycle(wb, step=11, ticks=6, arm=lambda i, ph: dict(armB=4 - 18 * math.cos(math.pi * i / 4)))
    A['hurt'] = hurt_pair(g, hand=(-3, -1))
    A['stagger'] = std_stagger(g, kneel_hand=(9.0, -14.0), kneel_w=50, drop_w=40)
    A['death'] = yield_frames(g)
    # slash: shoulder turned, wooden sword shown flat-horizontal, then a horizontal fan
    s0 = Q(g, hF=(0.5, -30.0), weapon_=180, torso=-6, head=-2, fF=(7.5, 0), fB=(-6.5, 0), root=(-0.5, 1.8),
           armB=-40, foreB=-30)
    s1 = Q(s0, root=(-0.8, 2.1), torso=-7, hF=(0.0, -30.2))
    sa = Q(g, hF=(13.0, -27.0), weapon_=-2, torso=10, head=-6, fF=(9.5, 0), fB=(-6.5, 0.4, 18), root=(2.0, 2.0),
           armB=30, foreB=-20)
    sb = Q(sa, hF=(11.5, -26.0), weapon_=14, scale={'weapon': (0.62, 1.0)}, torso=13, root=(2.4, 2.2))
    A['slash'] = attack(T(0.65), T(0.18), T(0.7), [(14, s0), (25, s1)], [(5, sa), (6, sb)],
                        [(24, Q(sa, hF=(11.0, -20.0), weapon_=36, torso=15, head=0, root=(2.4, 2.6))),
                         (18, Q(g, torso=8, root=(1.0, 1.6)))])
    # thrust (stepping-back thrust): weight back, heel stops, tip with the white cloth turns forward
    t0 = Q(g, hF=(1.0, -23.5), weapon_=10, torso=-4, head=-2, fF=(5.0, 0), fB=(-9.0, 0), root=(-2.5, 1.8),
           armB=-50, foreB=-20)
    t1 = Q(t0, hF=(-0.5, -25.0), weapon_=-3, root=(-2.8, 2.1))
    ta = Q(g, hF=(12.5, -26.5), weapon_=-3, torso=12, head=-8, fF=(10.5, 0), fB=(-8.0, 0.3, 20), root=(2.0, 2.4),
           armB=35, foreB=-20)
    tb = Q(ta, hF=(15.0, -26.5), weapon_=-2, torso=15, root=(2.8, 2.6))
    A['thrust'] = attack(T(0.8), T(0.18), T(0.7), [(16, t0), (32, t1)], [(4, ta), (7, tb)],
                         [(24, Q(tb, hF=(14.0, -23.0), weapon_=14, torso=17, head=0, root=(2.8, 3.0))),
                          (18, Q(g, torso=8, root=(1.0, 1.6)))])
    return A


# ================================================================== K-PAL-N02 shield drill sergeant
def build_drill():
    F = Fig(mats_kingdom(), sx=1.22, sy=1.01)
    A = F.cap; E = F.ell; Pl = F.poly
    W = F.W; Wb = F.Wb
    legs(F, 'brown', 'leather', 'leather', cuff='leather', rth=(2.8, 2.4), rsh=(2.3, 2.0), big_boot=1.05)
    arms(F, 'pad', 'pad', 'skin', bracer='leather', near=False, rup=(2.3, 2.0), rfo=(2.1, 1.8))
    Pl('torso', 'pad', 19, [(-5.4, -37.4), (2.2, -37.8), (4.8, -34.8), (5.4, -29.6), (4.8, -23.6),
                            (-4.8, -23.6), (-5.8, -29.0), (-6.0, -34.0)], bevel=3.2)
    Pl('torso', 'blue', 19.8, [(-0.6, -37.0), (2.8, -37.2), (4.8, -34.4), (5.5, -29.4), (5.0, -24.0), (-0.4, -24.0)],
       bevel=2.0)
    A('torso', 'gold', 20.2, (1.0, -33.6), (4.0, -28.4), 0.4, line=False, flat_shade=3)
    A('torso', 'gold', 20.2, (1.0, -28.4), (4.0, -33.6), 0.4, line=False, flat_shade=3)
    Pl('pelvis', 'pad', 18.5, [(-4.8, -25.0), (4.2, -25.0), (5.0, -17.4), (-5.0, -17.4)], bevel=1.6)
    Pl('tabard', 'blue', 27, [(-0.8, -23.4), (5.0, -23.4), (5.6, -14.8), (-0.6, -15.0)], bevel=2.0)
    A('tabard', 'linen', 27.3, (-0.6, -15.4), (5.4, -15.2), 0.5, line=False, flat_shade=2)
    Pl('pelvis', 'leather', 21, [(-5.0, -25.6), (5.0, -25.6), (5.2, -23.2), (-5.1, -23.2)], bevel=1.0)
    E('pelvis', 'steel', 21.4, (3.4, -24.4), 1.0, 0.9, line=False)
    head_bare(F, hair='hair', beard='hair')
    arms(F, 'pad', 'pad', 'skin', bracer='leather', far=False, rup=(2.3, 2.0), rfo=(2.1, 1.8))
    # one thick layered leather shoulder guard (near side)
    E('armF', 'leather', 41.0, (0.4, -34.8), 4.0, 3.2)
    E('armF', 'leather', 41.2, (1.0, -32.2), 3.4, 2.2)
    E('armF', 'leather', 41.4, (1.4, -30.2), 2.8, 1.7)
    # square wicker practice shield
    sh = [Wb(-2.6, -13.0), Wb(8.0, -13.6), Wb(8.4, 9.4), Wb(-2.2, 10.0)]
    Pl('shield', 'wicker', 35, sh, raw=True, bevel=2.2, group='shield')
    for yy in range(-11, 9, 3):
        A('shield', 'wood', 35.2, Wb(-2.2, yy), Wb(8.0, yy - 0.3), 0.28, raw=True, group='shield', line=False, flat_shade=1)
    for (a, b) in ((Wb(-2.6, -13.0), Wb(8.0, -13.6)), (Wb(8.0, -13.6), Wb(8.4, 9.4)), (Wb(8.4, 9.4), Wb(-2.2, 10.0)),
                   (Wb(-2.2, 10.0), Wb(-2.6, -13.0)), (Wb(2.8, -13.2), Wb(3.1, 9.6))):
        A('shield', 'leather', 35.4, a, b, 0.65, raw=True, group='shield', line=False)
    E('shield', 'steel', 35.6, Wb(3.0, -1.8), 0.9, 0.9, raw=True, group='shield', line=False)
    # padded club
    A('weapon', 'wood', 41.5, W(-2.4, 0), W(7.5, 0), 0.8, raw=True, group='weapon', line=False)
    E('weapon', 'pad', 42.3, W(11.2, 0), 4.4, 2.7, raw=True, group='weapon')
    for x in (9.0, 11.4, 13.6):
        A('weapon', 'leather', 42.5, W(x, -2.3), W(x + 0.3, 2.3), 0.28, raw=True, group='weapon', line=False)
    F.tip = ('weapon', W(15.4, 0), W(6.0, 0))
    floor_weapon(F, x0=8.0)
    return F


def anims_drill(F):
    g = stance(7.0, -7.0, 1.4, torso=5, head=-2, hB=(9.0, -27.5), shield_=3, hF=(4.0, -27.0), weapon_=-76)
    A = {}
    A['idle'] = breathe(g, amp=0.7)
    wb = Q(g, fF=None, fB=None, torso=7)
    A['walk'] = walk_cycle(wb, step=10, ticks=8, lift=2.6, arm=lambda i, ph: dict(
        hB=(9.0, -27.5 + 0.5 * abs(math.sin(math.pi * i / 4))), hF=(4.0 + 0.7 * math.cos(math.pi * i / 4), -27.0)))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(9.0, -15.0), kneel_w=-40, reel_w=-110, drop_w=-20,
                               extra=dict(hB=(-3.0, -18.0), shield_=-18, armB=None, foreB=None))
    A['death'] = yield_frames(g, extra=dict(hB=(-4.0, -12.0), shield_=-24, armB=None, foreB=None))
    # bash: taps the shield's lower edge on the floor once, then shoves
    b0 = Q(g, hB=(9.0, -16.5), shield_=6, torso=12, head=2, root=(0.5, 3.0), fF=(8.0, 0), fB=(-7.5, 0))
    b1 = Q(g, hB=(9.5, -26.0), shield_=0, torso=6, root=(0, 2.2))
    b2 = Q(g, hB=(7.5, -28.0), shield_=-4, torso=-2, head=-2, root=(-1.0, 2.6), fF=(8.5, 0), fB=(-8.0, 0))
    ba = Q(g, hB=(15.5, -29.0), shield_=10, torso=19, head=-6, fF=(11.5, 0), fB=(-9.0, 0.4, 20), root=(3.0, 3.0))
    bb = Q(ba, hB=(17.0, -28.0), shield_=12, torso=21, root=(3.5, 3.2))
    A['bash'] = attack(T(0.9), T(0.2), T(1.0), [(16, b0), (16, b1), (22, b2)], [(6, ba), (6, bb)],
                       [(32, Q(bb, hB=(15.0, -24.0), shield_=18, torso=23, head=0, root=(3.5, 3.8))),
                        (28, Q(g, torso=10, root=(1.5, 2.2)))], parts=['shield'], tips=False)
    # club: the club hand shows above the shield first, then a short downward arc
    c0 = Q(g, hF=(5.0, -42.0), weapon_=-118, torso=0, head=-2, root=(0, 1.6))
    c1 = Q(c0, hF=(4.0, -43.0), weapon_=-126, root=(-0.4, 1.8))
    ca = Q(g, hF=(14.0, -33.0), weapon_=8, torso=12, head=-6, fF=(9.5, 0), fB=(-7.5, 0.4, 16), root=(2.0, 2.4))
    cb = Q(ca, hF=(15.0, -25.0), weapon_=52, torso=16, root=(2.5, 2.8))
    A['club'] = attack(T(0.6), T(0.18), T(0.7), [(14, c0), (22, c1)], [(5, ca), (6, cb)],
                       [(24, Q(cb, hF=(14.0, -21.0), weapon_=60, torso=18, head=0, root=(2.5, 3.2))),
                        (18, Q(g, torso=9, root=(1.0, 2.0)))])
    A['guardbreak'] = dict(loop=False, frames=[
        (6, Q(g, hB=(-6.0, -30.0), shield_=-44, torso=-14, head=-10, root=(-2.5, 1.2), fF=(9.0, 1.5, -8), hF=(2.0, -30.0))),
        (14, Q(g, hB=(-2.5, -20.0), shield_=28, torso=-6, head=-4, root=(-1.5, 2.2), hF=(3.0, -27.0))),
        (20, Q(g, hB=(4.0, -24.0), shield_=14, torso=2, root=(-0.5, 2.0))),
    ], vel=(-0.6, 0))
    return A


# ================================================================== registry
def _deserter():
    F = build_deserter()
    return F, anims_deserter(F), dict(range={'slash': 2.6, 'thrust': 3.5})


def _spear():
    F = build_spear()
    return F, anims_spear(F), dict(range={'thrust': 4.3, 'sweep': 2.8})


def _xbow():
    F = build_xbow()
    return F, anims_xbow(F), dict(range={'aim': 7.5, 'elbow': 1.8})


def _shield():
    F = build_shield()
    return F, anims_shield(F), dict(range={'bash': 2.7, 'smash': 3.0})


def _raul():
    F = build_raul(flag=True)
    return F, anims_raul(F), dict(range=RAUL_RANGE)


def _raul2():
    F = build_raul(flag=False)
    return F, anims_raul(F, phase2=True), dict(range=RAUL_RANGE)


RAUL_RANGE = {'slash': 3.0, 'shove': 2.8, 'plant': 6.0, 'triple': 4.2, 'rising': 4.3, 'salute_thrust': 6.0}

def _rowen():
    F = build_rowen()
    return F, anims_rowen(F), dict(range=ROWEN_RANGE)


def _rowen_old():
    F = build_rowen(old=True)
    return F, anims_rowen(F, old=True), dict(range=ROWEN_RANGE)


def _cadet():
    F = build_cadet()
    return F, anims_cadet(F), dict(range={'slash': 2.1, 'thrust': 2.8})


def _drill():
    F = build_drill()
    return F, anims_drill(F), dict(range={'bash': 1.8, 'club': 1.9})


ROWEN_RANGE = {'slash': 2.7, 'thrust': 3.6, 'double': 3.4, 'sweep_low': 3.2}

SHEETS = {
    'mob_deserter': _deserter,
    'mob_spear': _spear,
    'mob_xbow': _xbow,
    'mob_shield': _shield,
    'boss_raul': _raul,
    'boss_raul2': _raul2,
    'rowen': _rowen,
    'mob_cadet': _cadet,
    'mob_drill': _drill,
    'rowen_old': _rowen_old,
}
