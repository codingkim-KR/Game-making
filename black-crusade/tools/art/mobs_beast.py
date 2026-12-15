# Beasts and machines of the prologue / chapter 1 (K-GAT, K-PAL), drawn with the generic rig.
#
#   mob_hound   K-GAT-N05 쐐기 공성개      quadruped, iron wedge head guard, shaggy mane
#   boss_morg   K-GAT-B01 모르그 공성수    giant quadruped siege beast, broken iron harness rings
#   mob_crawler K-GAT-N06 경계 가시등      low burrowing beast, long clawed forelimbs, spine plates
#   mob_target  K-PAL-N03 구리 자동 표적    clockwork training dummy (machine)
#   mob_weasel  K-PAL-N04 연통 흰담비      small marten
#   fx_debris   Morg's flung harness pieces
#
# Quadrupeds use QuadSkel: a spine (body -> chest / hips), neck, head, jaw, tail chain and four
# legs of 3 segments + foot (fN/fF = front near/far, hN/hF = hind near/far).  Legs can be posed
# with IK: pose['ik'] = {leg: (dx, dy, met, foot)} puts the foot pivot at its rest position +
# (dx, dy) in *world* space (so feet stay planted when the body moves), with the lowest segment
# (metacarpal / metatarsal) and the foot at absolute angle offsets (deg) from their rest direction.
# pose['G'] = (sx, sy) scales the whole posed figure about the feet point (turn-in-place frames).
# pose['fx'] = [Shape...] extra world-space shapes (smears, sparks of dust).
# Angles: + = clockwise on screen (head/chest: nose down; tail/hips: tip up).
import math
import numpy as np
import rig
from rig import Skeleton, Character, Material, Shape, apply, inv

OUTLINE = '#140f17'

# ------------------------------------------------------------------ 'tube' capsules
# Capsules with normal='tube' shade like one continuous cylinder: the normal is measured from the
# infinite axis line (not the clamped segment), so chained segments show no ball-joint bands.
# Installed by wrapping rig.shape_eval in this process only (rig.py itself is unchanged).
_shape_eval = rig.shape_eval


def _tube_eval(sh, M, X, Y):
    if sh.kind != 'capsule' or sh.normal != 'tube':
        return _shape_eval(sh, M, X, Y)
    sh.normal = 'auto'
    try:
        inside, _, _, _ = _shape_eval(sh, M, X, Y)
    finally:
        sh.normal = 'tube'
    g = sh.geo
    Mi = inv(M)
    RX = Mi[0, 0] * X + Mi[0, 1] * Y + Mi[0, 2]
    RY = Mi[1, 0] * X + Mi[1, 1] * Y + Mi[1, 2]
    (x0, y0), (x1, y1) = g['p0'], g['p1']
    r0, r1 = g['r0'], g.get('r1', g['r0'])
    vx, vy = x1 - x0, y1 - y0
    L = math.hypot(vx, vy) or 1e-6
    ux, uy = vx / L, vy / L
    t = np.clip(((RX - x0) * ux + (RY - y0) * uy) / L, 0, 1)
    side = (RX - x0) * (-uy) + (RY - y0) * ux
    r = r0 + (r1 - r0) * t
    q = np.clip(np.abs(side) / np.maximum(r, 1e-3), 0, 1)
    nz = np.sqrt(1 - q * q)
    sg = np.sign(side)
    nx, ny = -uy * sg * q, ux * sg * q
    if sh.tilt != (0, 0):
        nx = nx + sh.tilt[0]; ny = ny + sh.tilt[1]
        n = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
        nx, ny, nz = nx / n, ny / n, nz / n
    a, b, c, d = M[0, 0], M[0, 1], M[1, 0], M[1, 1]
    det = abs(a * d - b * c) or 1.0
    sa = 1 / math.sqrt(det)
    return inside, (a * nx + b * ny) * sa, (c * nx + d * ny) * sa, nz


rig.shape_eval = _tube_eval


# ------------------------------------------------------------------ skeleton
class QuadSkel(Skeleton):
    def __init__(self):
        super().__init__()
        self.legs = {}
        self.chains = {}

    def bone(self, name, parent, p0, p1):
        ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        return self.add(name, parent, p0, ang, math.hypot(p1[0] - p0[0], p1[1] - p0[1]))

    def leg(self, name, parent, joints, bend):
        """joints: [top, mid, low, foot pivot, toe tip]; bend +1: middle joint behind (front leg
        elbow), -1: in front (hind leg stifle)."""
        names = [name + s for s in ('_up', '_lo', '_met', '_ft')]
        for i in range(4):
            self.bone(names[i], parent if i == 0 else names[i - 1], joints[i], joints[i + 1])
        self.legs[name] = dict(bones=names, joints=joints, bend=bend, parent=parent)

    def chain(self, name, parent, pts):
        names = []
        for i in range(len(pts) - 1):
            nm = '%s%d' % (name, i)
            self.bone(nm, parent if i == 0 else names[-1], pts[i], pts[i + 1])
            names.append(nm)
        self.chains[name] = names
        return names

    def solve(self, pose):
        ik = pose.get('ik')
        if ik:
            base = Skeleton.solve(self, pose)
            pose = dict(pose)
            for leg, spec in ik.items():
                if spec is None:
                    continue
                pose.update(self.ik_leg(leg, spec, base))
        out = Skeleton.solve(self, pose)
        G = pose.get('G')
        if G:
            sx, sy = G
            S = np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1.0]])
            out = {k: ((S @ np.vstack([M, [0, 0, 1]]))[:2], a) for k, (M, a) in out.items()}
        return out

    def ik_leg(self, leg, spec, base):
        L = self.legs[leg]
        J = L['joints']
        b = [self.bones[n] for n in L['bones']]
        dx, dy = spec[0], spec[1]
        dmet = spec[2] if len(spec) > 2 else 0.0
        dft = spec[3] if len(spec) > 3 else 0.0
        tx, ty = J[3][0] + dx, J[3][1] + dy
        Mp = base[L['parent']][0]
        j0 = apply(Mp, J[0])
        am = math.radians(b[2].angle + dmet)
        j2 = (tx - b[2].length * math.cos(am), ty - b[2].length * math.sin(am))
        L0, L1 = b[0].length, b[1].length
        vx, vy = j2[0] - j0[0], j2[1] - j0[1]
        d = math.hypot(vx, vy)
        d = min(max(d, abs(L0 - L1) + 1e-3), L0 + L1 - 1e-3)
        th = math.atan2(vy, vx)
        al = math.acos(max(-1, min(1, (L0 * L0 + d * d - L1 * L1) / (2 * L0 * d))))
        bend = spec[4] if len(spec) > 4 else L['bend']
        a0 = th + bend * al
        j1 = (j0[0] + L0 * math.cos(a0), j0[1] + L0 * math.sin(a0))
        a1 = math.atan2(j2[1] - j1[1], j2[0] - j1[0])
        n = L['bones']
        return {n[0] + '!': math.degrees(a0) - b[0].angle, n[1] + '!': math.degrees(a1) - b[1].angle,
                n[2] + '!': dmet, n[3] + '!': dft}


class Beast(Character):
    """Character with per-frame world-space extras (pose['fx']) and part masks for hit boxes."""
    def render(self, pose, box, extra=(), hide=(), light=None, outline=True, tint=None):
        fx = list(pose.get('fx', ()))
        hide = tuple(hide) + tuple(pose.get('hide', ()))
        return Character.render(self, pose, box, extra=tuple(extra) + tuple(fx), hide=hide,
                                light=light, outline=outline, tint=tint)

    def part_bbox(self, pose, box, bones):
        """bbox (x0, y0, x1, y1) in world px of the shapes bound to `bones` (no outline)."""
        saved = self.shapes
        self.shapes = [s for s in saved if s.bone in bones or s.group in bones]
        extra = tuple(pose.get('fx', ())) if 'fx' in bones else ()
        try:
            im = Character.render(self, pose, box, extra=extra, outline=False)
        finally:
            self.shapes = saved
        bb = im.getbbox()
        if not bb:
            return None
        return (bb[0] + box[0], bb[1] + box[1], bb[2] + box[0], bb[3] + box[1])

    def point(self, pose, bone, p):
        """posed world position of rest point p bound to bone"""
        return apply(self.skel.solve(pose)[bone][0], p)


def tube(A, bones, pts, radii, mat, z, **kw):
    """capsules along a bone chain; each segment starts inside the previous one so the joints
    read as one smooth tube (no ball-joint bands)"""
    for i, b in enumerate(bones):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        if i > 0:
            dx, dy = x1 - x0, y1 - y0
            d = math.hypot(dx, dy) or 1
            k = min(radii[i] * 0.9, d * 0.45)
            x0, y0 = x0 - dx / d * k, y0 - dy / d * k
        A(b, 'capsule', mat, z, p0=(x0, y0), p1=(x1, y1), r0=radii[i], r1=radii[i + 1], normal='tube', **kw)


def leg_dirs(skel, leg, dirs):
    """'bone!' entries that point the leg segments (up, lo, met, foot) at absolute world
    directions in degrees (0 = forward, 90 = down)."""
    out = {}
    for nm, d in zip(skel.legs[leg]['bones'], dirs):
        if d is not None:
            out[nm + '!'] = d - skel.bones[nm].angle
    return out


def tufts(cx, cy, angles, r0, r1, w, mat='mane', z=26.5):
    """flung fur strands radiating from (cx, cy)"""
    out = []
    for a, k in angles:
        a = math.radians(a)
        ux, uy = math.cos(a), math.sin(a)
        px, py = -uy, ux
        b0 = (cx + ux * r0 + px * w, cy + uy * r0 + py * w)
        b1 = (cx + ux * r0 - px * w, cy + uy * r0 - py * w)
        tip = (cx + ux * r1 * k + px * w * 0.6, cy + uy * r1 * k + py * w * 0.6)
        out.append(fxshape('poly', mat, z, pts=[b0, tip, b1], bevel=0.8, group='fx'))
    return out


def settle(ch, pose, box, floor=0.0):
    """lift/lower the whole figure so the parts named in pose['settle'] rest on the floor"""
    parts = pose.pop('settle', None)
    if not parts:
        return pose
    x0, y0, w, h = box
    bb = ch.part_bbox(pose, (x0, y0, w, h + 160), set(parts))
    if bb:
        rx, ry = pose.get('root', (0, 0))
        pose['root'] = (rx, ry + (floor - bb[3]))
    return pose


def fxshape(kind, mat, z, **kw):
    return Shape(None, kind, mat, z, **kw)


# ------------------------------------------------------------------ secondary motion
def sim_chains(skel, anim, chains, loops=3):
    """Lagging follow-through for chains (tails, manes, cloth).  chains: list of
    (bone names, stiffness 0..1, gravity px/tick^2, damping).  The authored chain angles in each
    frame are the target shape; the sim adds inertia.  Writes 'bone!' angles into each pose."""
    frames = anim['frames']
    vx = anim.get('vel', (0, 0))[0]
    state = {}
    rec = [dict() for _ in frames]
    nloop = loops if anim.get('loop') else 1
    t = 0
    for lp in range(nloop):
        last = lp == nloop - 1
        for fi, (dur, pose) in enumerate(frames):
            bones = skel.solve(pose)
            for ci, (names, stiff, grav, damp) in enumerate(chains):
                # targets: posed joint points of the authored chain
                tgt = []
                for nm in names:
                    b = skel.bones[nm]
                    tgt.append(apply(bones[nm][0], b.pivot))
                b = skel.bones[names[-1]]
                end = (b.pivot[0] + b.length * math.cos(math.radians(b.angle)),
                       b.pivot[1] + b.length * math.sin(math.radians(b.angle)))
                tgt.append(apply(bones[names[-1]][0], end))
                lens = [skel.bones[nm].length for nm in names]
                if ci not in state or pose.get('nosim'):
                    state[ci] = ([p for p in tgt], [p for p in tgt])
                pts, prev = state[ci]
                if pose.get('nosim'):
                    if last:
                        for k, nm in enumerate(names):
                            (x0, y0), (x1, y1) = tgt[k], tgt[k + 1]
                            d = math.degrees(math.atan2(y1 - y0, x1 - x0)) - skel.bones[nm].angle
                            rec[fi][nm + '!'] = (d + 180) % 360 - 180
                    t += dur
                    continue
                sample = min(dur - 1, 2)
                for tick in range(dur):
                    t += 1
                    new = [tgt[0]]
                    for k in range(1, len(pts)):
                        x, y = pts[k]; px_, py_ = prev[k]
                        ux, uy = (x - px_) * damp, (y - py_) * damp
                        # spring toward the authored shape, relative to the (already moved) parent
                        ax = new[k - 1][0] + (tgt[k][0] - tgt[k - 1][0]); ay = new[k - 1][1] + (tgt[k][1] - tgt[k - 1][1])
                        nx = x + ux + (ax - x) * stiff - vx * 0.02 * k
                        ny = y + uy + (ay - y) * stiff + grav
                        new.append((nx, ny))
                    for k in range(1, len(new)):
                        x0, y0 = new[k - 1]; x1, y1 = new[k]
                        d = math.hypot(x1 - x0, y1 - y0) or 1e-6
                        new[k] = (x0 + (x1 - x0) * lens[k - 1] / d, y0 + (y1 - y0) * lens[k - 1] / d)
                    prev, pts = pts, new
                    if last and tick == sample:
                        for k, nm in enumerate(names):
                            (x0, y0), (x1, y1) = pts[k], pts[k + 1]
                            ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
                            d = ang - skel.bones[nm].angle
                            d = (d + 180) % 360 - 180
                            rec[fi][nm + '!'] = d
                state[ci] = (pts, prev)
    for fi, (dur, pose) in enumerate(frames):
        pose.update(rec[fi])
    return anim


# ------------------------------------------------------------------ gait helper
def gait(u, phase, stride, lift, duty, fold, droop=20.0, push=0.0):
    """foot offset (dx, dy, met, foot) at cycle position u for a leg with phase offset.
    stance: foot slides back on the ground; swing: lifts and folds forward."""
    v = (u + phase) % 1.0
    if v < duty:
        s = v / duty
        dx = stride * (0.5 - s)
        return (dx, 0.0, push * max(0.0, s - 0.6) / 0.4, 0.0)
    s = (v - duty) / (1 - duty)
    e = s * s * (3 - 2 * s)
    dx = stride * (-0.5 + e)
    dy = -lift * math.sin(math.pi * s)
    return (dx, dy, fold * math.sin(math.pi * min(1.0, s * 1.15)), droop * math.sin(math.pi * s))


def merge(*ps):
    out = {}
    for p in ps:
        for k, v in p.items():
            if k == 'ik' and 'ik' in out:
                d = dict(out['ik']); d.update(v); out['ik'] = d
            elif k == 'scale' and 'scale' in out:
                d = dict(out['scale']); d.update(v); out['scale'] = d
            elif k == 'z' and 'z' in out:
                d = dict(out['z']); d.update(v); out['z'] = d
            else:
                out[k] = v
    return out


def mats(**ramps):
    return {k: (v if isinstance(v, Material) else Material(*v[0], **v[1])) for k, v in ramps.items()}


def M(ramp, cut=None, **kw):
    return Material(ramp, cut=cut, **kw)


def jag(cx, cy, r0, r1, n, a0=0, a1=360, rot=0.0, wob=0.0):
    """star/jagged ring polygon (fur tufts, smears)"""
    pts = []
    for i in range(n * 2):
        a = math.radians(a0 + (a1 - a0) * i / (n * 2 - 1) + rot)
        r = r1 if i % 2 == 0 else r0
        r += wob * math.sin(i * 2.3)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


# ------------------------------------------------------------------ shared materials
def mats_remnant():
    """ashen beasts of the abandoned world: dull fur, dark iron, rust, mud leather, pale glint"""
    return {
        'fur': M(['#1b171b', '#373032', '#564d4b', '#776c64', '#998d7d', '#b9ad98'],
                 cut=[0.24, 0.42, 0.58, 0.75, 0.93], rim=0.22, amb=0.26),
        'furd': M(['#151216', '#2b2528', '#433b3b', '#5e5450', '#7a6f66'],
                  cut=[0.26, 0.45, 0.64, 0.86], rim=0.18, amb=0.24),
        'mane': M(['#272220', '#4a4038', '#716453', '#978872', '#b9aa8d', '#d3c6a6'],
                  cut=[0.22, 0.40, 0.56, 0.72, 0.9], rim=0.25, amb=0.28),
        'iron': M(['#121016', '#26232a', '#3f3b42', '#5d585c', '#837b78', '#aaa096'],
                  cut=[0.22, 0.40, 0.58, 0.78, 0.97], spec=0.45, shine=9, rim=0.3, amb=0.18),
        'rust': M(['#26170f', '#46291a', '#653d25', '#7f5434'], cut=[0.3, 0.5, 0.75], amb=0.28),
        'leather': M(['#1a120d', '#332319', '#503726', '#6d4e36'], cut=[0.3, 0.5, 0.75], rim=0.15, amb=0.28),
        'bone': M(['#3a342c', '#6f6757', '#a59b84', '#cdc4ac'], cut=[0.3, 0.52, 0.8], amb=0.3),
        'dark': M(['#0b0910', '#0b0910'], cut=[2]),
        'eye': M(['#c3c6b8', '#c3c6b8'], cut=[2]),
        'wine': M(['#1f0f13', '#3a1a1f', '#552729', '#6b3633'], cut=[0.3, 0.52, 0.78], rim=0.12, amb=0.26),
        'dust': M(['#5a5450', '#7d766c', '#9f978a'], cut=[0.45, 0.75], amb=0.5),
    }


# ================================================================== HOUND (K-GAT-N05)
HOUND_LEGS = {
    'fN': [(8.6, -16.4), (6.6, -10.4), (7.6, -3.4), (8.2, -1.5), (11.0, -0.7)],
    'hN': [(-12.4, -18.0), (-9.2, -11.8), (-14.6, -5.4), (-13.6, -1.5), (-10.8, -0.7)],
}
HOUND_LEGS['fF'] = [(x - 2.6, y) for x, y in HOUND_LEGS['fN']]
HOUND_LEGS['hF'] = [(x + 2.4, y) for x, y in HOUND_LEGS['hN']]
HOUND_TAIL = [(-17.4, -21.2), (-20.8, -19.0), (-22.8, -15.4), (-23.8, -11.2), (-24.2, -7.0)]


def mats_hound():
    m = mats_remnant()
    m['fur'] = M(['#18151a', '#2e292d', '#463f41', '#615856', '#7e736b', '#9b8f81'],
                 cut=[0.24, 0.42, 0.58, 0.75, 0.93], rim=0.22, amb=0.26)
    m['furd'] = M(['#141116', '#26212a', '#3a3438', '#524a4a', '#6b6260'],
                  cut=[0.26, 0.45, 0.64, 0.86], rim=0.18, amb=0.24)
    return m


def build_hound():
    s = QuadSkel()
    s.bone('body', None, (0, -17), (6, -17))
    s.bone('chest', 'body', (1, -17), (10, -17))
    s.bone('hips', 'body', (-1, -17), (-12, -17))
    s.bone('neck', 'chest', (9.5, -19.5), (15.5, -27.0))
    s.bone('head', 'neck', (15.5, -27.0), (27, -25.5))
    s.bone('jaw', 'head', (18.0, -25.6), (26, -24.6))
    s.bone('maneN', 'neck', (13.0, -28.5), (10, -19))
    s.bone('maneS', 'chest', (6, -24), (4, -16))
    s.chain('tail', 'hips', HOUND_TAIL)
    legs = HOUND_LEGS
    for k, j in legs.items():
        s.leg(k, 'chest' if k[0] == 'f' else 'hips', j, +1 if k[0] == 'f' else -1)
    ch = Beast(s, mats_hound(), OUTLINE)
    A = ch.add
    far = 0.26

    def leg_shapes(k, z, dim):
        j = legs[k]
        g = k
        if k[0] == 'f':
            A(k + '_up', 'ellipse', 'fur', z + 0.2, c=(j[0][0] - 0.4, j[0][1] + 1.6), rx=2.4, ry=3.4, rot=-12, group=g, dim=dim)
            A(k + '_up', 'capsule', 'fur', z, p0=j[0], p1=j[1], r0=2.0, r1=1.35, group=g, dim=dim)
            A(k + '_lo', 'capsule', 'fur', z, p0=j[1], p1=j[2], r0=1.3, r1=0.95, group=g, dim=dim)
        else:
            A(k + '_up', 'ellipse', 'fur', z + 0.2, c=(j[0][0] + 1.0, j[0][1] + 3.0), rx=3.1, ry=4.4, rot=24, group=g, dim=dim)
            A(k + '_up', 'capsule', 'fur', z, p0=j[0], p1=j[1], r0=2.2, r1=1.5, group=g, dim=dim)
            A(k + '_lo', 'capsule', 'fur', z, p0=j[1], p1=j[2], r0=1.4, r1=0.95, group=g, dim=dim)
        A(k + '_met', 'capsule', 'furd', z, p0=j[2], p1=j[3], r0=0.95, r1=0.95, group=g, dim=dim)
        A(k + '_ft', 'ellipse', 'furd', z + 0.1, c=(j[3][0] + 1.2, j[3][1] + 0.5), rx=1.9, ry=1.05, group=g, dim=dim)
        A(k + '_ft', 'capsule', 'bone', z + 0.15, p0=(j[3][0] + 2.5, j[3][1] + 1.0), p1=(j[3][0] + 3.2, j[3][1] + 1.4),
          r0=0.4, group=g, dim=dim, line=False)

    # far legs
    leg_shapes('fF', 6, far)
    leg_shapes('hF', 5, far)
    # tail: shaggy, hangs low
    t = s.chains['tail']
    tp = HOUND_TAIL
    tube(A, t[:3], tp[:4], [1.7, 1.4, 1.25, 1.1], 'fur', 9, group='tail')
    A(t[1], 'poly', 'furd', 9.2, pts=[(-20.6, -19.6), (-22.2, -18.0), (-24.2, -16.6), (-23.4, -15.6), (-24.6, -13.6),
                                    (-22.6, -14.6), (-21.6, -16.6)], bevel=1.0, group='tail')
    A(t[3], 'poly', 'mane', 9.3, pts=[(-22.6, -12.4), (-24.8, -12.0), (-25.6, -8.8), (-25.6, -5.4), (-24.6, -6.8),
                                    (-24.0, -3.8), (-23.4, -6.4), (-22.4, -5.0), (-22.8, -8.4)], bevel=1.3, group='tail')
    # torso (one group: no inner lines between chest / waist / hips)
    A('hips', 'ellipse', 'fur', 20, c=(-12.6, -19.9), rx=5.6, ry=4.3, group='torso')
    A('body', 'capsule', 'fur', 19.8, p0=(-9.0, -20.3), p1=(2.0, -19.4), r0=3.5, r1=4.2, group='torso')
    A('chest', 'ellipse', 'fur', 20.2, c=(5.0, -18.8), rx=6.6, ry=5.2, group='torso')
    # scars + ribs (flat darker strokes, no lines)
    for p0, p1 in [((-6.4, -21.8), (-4.2, -18.2)), ((-3.6, -22.2), (-1.4, -18.4)), ((-0.8, -22.4), (1.2, -18.6))]:
        A('body', 'capsule', 'furd', 20.5, p0=p0, p1=p1, r0=0.35, flat_shade=1, group='torso', line=False)
    A('hips', 'capsule', 'furd', 20.6, p0=(-15.0, -22.6), p1=(-12.2, -20.2), r0=0.35, flat_shade=0, group='torso', line=False)
    # harness: girth strap + back strap + iron ring + torn flap
    A('chest', 'capsule', 'leather', 22, p0=(2.4, -24.0), p1=(3.2, -13.8), r0=0.8, group='harness')
    A('body', 'capsule', 'leather', 21.8, p0=(2.4, -24.0), p1=(-12.6, -24.0), r0=0.6, group='harness')
    A('chest', 'ellipse', 'iron', 22.4, c=(3.0, -17.0), rx=1.0, ry=1.1, group='harness', line=False)
    A('body', 'poly', 'leather', 22.2, pts=[(-5.0, -24.6), (-1.8, -24.6), (-2.2, -21.0), (-3.2, -21.8), (-4.4, -20.6)],
      bevel=0.8, group='harness')
    A('body', 'ellipse', 'rust', 22.4, c=(-3.4, -23.6), rx=0.5, ry=0.5, flat_shade=2, group='harness', line=False)
    # near legs
    leg_shapes('hN', 30, 0)
    leg_shapes('fN', 31, 0)
    # neck
    A('neck', 'capsule', 'fur', 24, p0=(10.0, -19.5), p1=(15.5, -26.8), r0=3.4, r1=2.8, group='neck')
    # mane: long pale shaggy fringe over neck and shoulders
    A('maneS', 'poly', 'mane', 27, pts=[(10.4, -26.8), (6.8, -26.2), (2.6, -25.8), (-1.6, -25.0), (1.4, -23.6), (-1.2, -21.8),
                                       (2.4, -21.4), (1.2, -17.8), (4.0, -19.6), (4.0, -14.6), (6.0, -18.2),
                                       (7.6, -13.4), (8.6, -17.2), (10.8, -15.0), (11.0, -19.4), (12.4, -22.6)],
      bevel=1.6, group='mane')
    A('maneN', 'poly', 'mane', 28, pts=[(14.0, -32.4), (11.4, -30.6), (8.6, -28.0), (8.0, -25.2), (9.6, -23.4),
                                       (10.0, -19.0), (12.0, -21.2), (12.4, -15.8), (13.8, -19.8), (15.6, -16.4),
                                       (15.8, -20.6), (18.0, -20.0), (16.8, -23.0), (18.6, -24.2), (16.2, -26.4),
                                       (15.4, -29.6)], bevel=1.7, group='mane')
    for b, p0, p1 in [('maneN', (12.6, -29.8), (9.6, -24.8)), ('maneN', (13.6, -26.6), (12.6, -19.6)),
                      ('maneN', (15.4, -24.8), (15.2, -19.0)), ('maneS', (8.8, -25.6), (6.0, -18.6)),
                      ('maneS', (5.0, -25.4), (2.6, -21.8)), ('maneS', (10.2, -23.0), (9.4, -16.6))]:
        A(b, 'capsule', 'mane', 28.3, p0=p0, p1=p1, r0=0.32, flat_shade=1, group='mane', line=False)
    # head: long wolfish skull under a wedge guard
    A('jaw', 'capsule', 'fur', 33, p0=(18.0, -25.4), p1=(25.8, -24.4), r0=1.3, r1=0.9, group='head')
    A('jaw', 'capsule', 'bone', 33.2, p0=(24.6, -25.4), p1=(25.4, -25.2), r0=0.45, group='head', line=False)
    A('head', 'ellipse', 'fur', 34, c=(17.4, -28.2), rx=3.5, ry=3.1, group='head')
    A('head', 'capsule', 'fur', 34, p0=(18.8, -27.4), p1=(26.4, -25.8), r0=2.0, r1=1.4, group='head')
    A('head', 'poly', 'fur', 33.5, pts=[(14.2, -30.6), (14.6, -35.6), (16.8, -31.6)], bevel=1.0, group='head')     # ear
    A('head', 'poly', 'furd', 33.4, pts=[(15.8, -31.0), (16.8, -34.8), (18.0, -31.2)], bevel=1.0, group='head', dim=0.15)
    # wedge iron head guard (riveted plates over brow + muzzle, point past the nose)
    guard = [(15.0, -31.8), (18.6, -33.0), (21.8, -31.2), (28.6, -26.6), (28.2, -24.9), (23.0, -25.5), (19.6, -26.2),
             (16.2, -27.2), (14.4, -29.4)]
    A('head', 'poly', 'iron', 36, pts=guard, bevel=1.5, group='guard')
    A('head', 'capsule', 'iron', 36.2, p0=(18.8, -32.6), p1=(28.2, -26.4), r0=0.45, flat_shade=4, group='guard', line=False)
    A('head', 'capsule', 'iron', 36.3, p0=(21.4, -30.8), p1=(21.6, -26.2), r0=0.4, flat_shade=0, group='guard', line=False)
    A('head', 'capsule', 'iron', 36.3, p0=(25.0, -28.6), p1=(25.0, -25.6), r0=0.4, flat_shade=0, group='guard', line=False)
    for c in [(16.0, -30.0), (23.2, -27.6), (26.6, -26.0)]:
        A('head', 'ellipse', 'rust', 36.4, c=c, rx=0.5, ry=0.5, flat_shade=2, group='guard', line=False)
    A('head', 'ellipse', 'dark', 36.5, c=(18.6, -29.6), rx=1.1, ry=0.75, group='guard', line=False)
    A('head', 'ellipse', 'eye', 36.6, c=(19.0, -29.6), rx=0.45, ry=0.45, group='eyeglint', line=False)
    # leather muzzle straps
    A('head', 'capsule', 'leather', 37, p0=(23.0, -27.6), p1=(23.4, -23.8), r0=0.6, group='strap')
    A('head', 'capsule', 'leather', 37, p0=(16.4, -26.6), p1=(23.2, -24.4), r0=0.5, group='strap')
    return ch


def hound_gait(u, v, T, duty, phases, lift_f, lift_h, fold_f, fold_h, stride_cap=40.0):
    S = min(v * duty * T, stride_cap)
    ik = {}
    for leg, ph in phases.items():
        front = leg[0] == 'f'
        ik[leg] = gait(u, ph, S, lift_f if front else lift_h, duty, fold_f if front else fold_h,
                       droop=26 if front else 16)
    return ik


def hound_anims():
    A = {}
    stand = {'ik': {k: (0, 0) for k in ('fN', 'fF', 'hN', 'hF')}}
    low = merge(stand, {'neck': 16, 'head': 6, 'tail0': -6, 'tail1': 4})
    # ---- idle: head low, breathing (flank rises, jaw parts)
    A['idle'] = dict(loop=True, frames=[
        (12, merge(low, {'root': (0, 0.3)})),
        (10, merge(low, {'root': (0, 0.7), 'neck': 17, 'head': 7, 'scale': {'chest': (1, 1.03), 'body': (1, 1.03)}})),
        (12, merge(low, {'root': (0, 1.0), 'neck': 18, 'head': 8, 'jaw': 5, 'scale': {'chest': (1, 1.05), 'body': (1, 1.05)},
                         'tail0': -4})),
        (10, merge(low, {'root': (0, 0.6), 'neck': 17, 'head': 7, 'jaw': 2, 'scale': {'chest': (1, 1.02), 'body': (1, 1.02)}})),
    ])
    # ---- walk: lateral-sequence prowl, head low.  0.5 px/tick
    T, v = 24, 1.0     # matches enemies.js hound walk 1.0
    fr = []
    for i in range(8):
        u = i / 8
        ik = hound_gait(u, v, T, 0.62, {'hN': 0.0, 'fN': 0.75, 'hF': 0.5, 'fF': 0.25}, 2.6, 2.2, 62, 26)
        bob = 0.5 * math.cos(4 * math.pi * u)
        fr.append((3, {'ik': ik, 'root': (0, 0.4 + bob), 'neck': 14 + 2 * math.sin(4 * math.pi * u), 'head': 4,
                       'body': 1.2 * math.sin(2 * math.pi * u), 'tail0': -4 + 6 * math.sin(2 * math.pi * u), 'tail1': 4}))
    A['walk'] = dict(loop=True, vel=(v, 0), frames=fr)
    # ---- run: rotary gallop, 24-tick loop.  2.6 px/tick
    A['run'] = dict(loop=True, vel=(2.6, 0), frames=hound_gallop(6, 4, 2.6, neck=22, head=-4))
    # ---- dash: the charge's travel loop (ramming gallop, head guard forward)
    A['dash'] = dict(loop=True, vel=(6.0, 0), frames=hound_gallop(4, 3, 6.0, neck=34, head=-12, stride_cap=24, crouch=1.6))
    # ---- 쐐기 돌진 charge: windup 54 (spread forelegs, scrape, coil) / active 11 / recovery 66
    coil = {'root': (-1.0, 3.2), 'body': 6, 'chest': 4, 'hips': 4, 'neck': 34, 'head': -16, 'jaw': 0,
            'tail0': 18, 'tail1': 10, 'scale': {'maneS': (1.1, 1.2), 'maneN': (1.08, 1.15)}}
    scrape = {'fN': (-3.0, -3.2, 76, 34), 'fF': (-3.5, 0), 'hN': (1.5, 0), 'hF': (-0.5, 0)}
    slam = {'fN': (5.5, 0, -12, -8), 'fF': (-3.5, 0), 'hN': (1.5, 0), 'hF': (-0.5, 0)}
    A['charge'] = dict(loop=False, vel=(0, 0), hit=(5, 7), hitparts=['head', 'jaw', 'neck', 'maneN'], frames=[
        (10, merge(coil, {'root': (0, 2.0), 'body': 4, 'neck': 30, 'head': -10, 'jaw': 12,
                          'ik': {'fN': (5.0, 0), 'fF': (-3.5, 0), 'hN': (1.0, 0), 'hF': (-1.0, 0)}})),
        (12, merge(coil, {'jaw': 4, 'ik': scrape})),
        (10, merge(coil, {'jaw': 12, 'head': -12, 'ik': slam, 'fx': dust_puff(15.0, 0.0, -1)})),
        (10, merge(coil, {'jaw': 4, 'ik': scrape})),
        (12, merge(coil, {'root': (-2.0, 4.6), 'body': 8, 'chest': 6, 'hips': 8, 'neck': 38, 'head': -22, 'jaw': 12,
                          'scale': {'maneS': (1.16, 1.3), 'maneN': (1.12, 1.25)},
                          'ik': {'fN': (4.0, 0), 'fF': (-2.0, 0), 'hN': (5.0, 0), 'hF': (3.5, 0)},
                          'fx': dust_puff(13.0, 0.0, -1)})),
        # launch: stretched flat, wedge first
        (5, {'root': (3.0, 1.0), 'body': -2, 'chest': -6, 'hips': 6, 'neck': 40, 'head': -24, 'jaw': 14,
             'tail0': 30, 'tail1': 8, 'ik': {'fN': (11.0, -4.0, 40, 30), 'fF': (8.0, -2.5, 60, 30),
                                               'hN': (-9.0, -1.0, 30, 10), 'hF': (-7.0, 0, 20, 0)},
             'scale': {'maneS': (1.15, 1.1), 'maneN': (1.1, 1.1)}}),
        (6, {'root': (5.0, 1.4), 'body': 0, 'chest': -4, 'hips': 4, 'neck': 42, 'head': -26, 'jaw': 16,
             'tail0': 36, 'tail1': 10, 'ik': {'fN': (13.0, -1.0, 10, 10), 'fF': (10.0, -2.0, 30, 20),
                                                'hN': (-7.0, -2.0, 40, 20), 'hF': (-5.0, -1.0, 30, 10)},
             'scale': {'maneS': (1.15, 1.1), 'maneN': (1.1, 1.1)}}),
        # recovery: brakes on the forelegs, drags the guard along the ground, guard knocked askew
        (14, {'root': (4.0, 4.4), 'body': 10, 'chest': 6, 'hips': -2, 'neck': 50, 'head': -10, 'jaw': 6,
              'tail0': 24, 'tail1': 6, 'ik': {'fN': (10.0, 0, -10, -10), 'fF': (8.0, 0, -10, -10),
                                                 'hN': (-3.0, 0, 20, 0), 'hF': (-1.0, 0, 10, 0)}}),
        (16, {'root': (3.0, 3.4), 'body': 7, 'chest': 4, 'neck': 44, 'head': 10, 'jaw': 2,
              'tail0': 8, 'ik': {'fN': (7.0, 0), 'fF': (5.0, 0), 'hN': (-2.0, 0), 'hF': (0, 0)}}),
        (18, {'root': (2.0, 2.0), 'body': 4, 'neck': 30, 'head': 16, 'jaw': 6,
              'tail0': 0, 'ik': {'fN': (5.0, 0), 'fF': (3.0, 0), 'hN': (-1.0, 0), 'hF': (0, 0)}}),
        (18, merge(low, {'root': (1.0, 0.8), 'neck': 20, 'head': 8, 'jaw': 4,
                         'ik': {'fN': (2.0, 0), 'fF': (1.0, 0), 'hN': (0, 0), 'hF': (0, 0)}})),
    ])
    # ---- 갈기 털기 shake: windup 48 (mane bristles, body leans) / active 11 / recovery 42
    bristle = {'maneS': (1.18, 1.35), 'maneN': (1.15, 1.3)}
    brace = {'fN': (2.5, 0), 'fF': (-1.5, 0), 'hN': (-2.0, 0), 'hF': (1.5, 0)}
    A['shake'] = dict(loop=False, vel=(0, 0), hit=(4, 6), hitparts=['maneN', 'maneS', 'head', 'neck', 'chest', 'hips', 'body', 'tail0', 'tail1', 'tail2', 'tail3', 'fx'],
                      frames=[
        (12, {'root': (0, 1.0), 'neck': 10, 'head': 4, 'tail0': 10, 'ik': brace, 'scale': {'maneS': (1.08, 1.15), 'maneN': (1.06, 1.12)}}),
        (14, {'root': (0, 2.2), 'body': -3, 'neck': 2, 'head': 10, 'jaw': 6, 'tail0': 20, 'ik': merge({'ik': brace}, {'ik': {'fN': (2.5, -0.0), 'hN': (-2.0, 0)}})['ik'],
              'scale': merge({'scale': bristle}, {'scale': {'head': (0.86, 1.0)}})['scale']}),
        (12, {'root': (-1.0, 2.6), 'body': -5, 'chest': -3, 'neck': -14, 'head': 16, 'jaw': 10, 'tail0': 26, 'tail1': 10, 'ik': brace,
              'scale': merge({'scale': bristle}, {'scale': {'head': (0.82, 1.0)}})['scale']}),
        (10, {'root': (-1.2, 2.8), 'body': -6, 'chest': -4, 'neck': -18, 'head': 18, 'jaw': 12, 'tail0': 28, 'tail1': 12, 'ik': brace,
              'scale': merge({'scale': bristle}, {'scale': {'head': (0.8, 1.0)}})['scale']}),
        (5, {'root': (1.0, 1.6), 'body': 3, 'chest': 6, 'neck': 44, 'head': -20, 'jaw': 8, 'tail0': -10, 'tail1': -16, 'ik': brace,
             'scale': {'maneS': (1.3, 1.3), 'maneN': (1.25, 1.2), 'head': (0.75, 1.0)}, 'fx': shake_smear(+1)}),
        (6, {'root': (-1.0, 1.8), 'body': -4, 'chest': -6, 'neck': -10, 'head': 26, 'jaw': 4, 'tail0': 34, 'tail1': 14, 'ik': brace,
             'scale': {'maneS': (1.3, 1.35), 'maneN': (1.25, 1.3), 'head': (0.75, 1.0)}, 'fx': shake_smear(-1)}),
        (14, {'root': (0, 2.0), 'body': 2, 'neck': 30, 'head': 0, 'jaw': 10, 'tail0': -4, 'tail1': 6, 'ik': brace,
              'scale': {'maneS': (1.1, 1.1), 'maneN': (1.05, 1.1)}}),
        (14, {'root': (0, 1.6), 'body': 1, 'neck': 24, 'head': 6, 'jaw': 8, 'tail0': -6, 'ik': brace}),
        (14, merge(low, {'root': (0, 0.8), 'jaw': 4, 'ik': {'fN': (1.0, 0), 'fF': (-0.5, 0), 'hN': (-1.0, 0), 'hF': (0.5, 0)}})),
    ])
    # ---- hurt: flinch back, head jerks up
    A['hurt'] = dict(loop=False, vel=(-1.0, 0), frames=[
        (4, {'root': (-1.6, 0.6), 'body': -6, 'chest': -4, 'neck': -14, 'head': -10, 'jaw': 14, 'tail0': 14,
             'ik': {'fN': (-1.0, -1.2, 30, 10), 'fF': (0, 0), 'hN': (-1.0, 0), 'hF': (0, 0)}}),
        (10, {'root': (-0.8, 0.8), 'body': -2, 'neck': 4, 'head': 0, 'jaw': 6, 'tail0': 6,
              'ik': {'fN': (0.5, 0), 'fF': (0, 0), 'hN': (-0.5, 0), 'hF': (0, 0)}}),
    ])
    # ---- stagger: hindquarters buckle, head hangs, guard askew (loop ~96 ticks)
    sit = {'root': (-1.0, 4.4), 'body': -10, 'chest': 2, 'hips': -8, 'neck': 40, 'head': 20, 'jaw': 10,
           'tail0': 44, 'tail1': 16, 'tail2': 10, 'ik': {'fN': (1.5, 0), 'fF': (0.5, 0), 'hN': (1.0, 0, 50, -30), 'hF': (2.0, 0, 50, -30)}}
    A['stagger'] = dict(loop=True, vel=(0, 0), frames=[
        (30, sit),
        (18, merge(sit, {'root': (-1.0, 4.8), 'neck': 46, 'head': 26, 'jaw': 14})),
        (26, merge(sit, {'root': (-1.0, 4.6), 'neck': 36, 'head': 12, 'jaw': 6, 'scale': {'head': (0.85, 1)}})),
        (22, merge(sit, {'root': (-1.0, 4.2), 'neck': 34, 'head': 22, 'jaw': 10})),
    ])
    # ---- death: rears in pain, legs give way, collapses on its side
    sk = build_hound().skel
    A['death'] = dict(loop=False, vel=(0, 0), frames=[
        (8, {'root': (-1.4, 0.0), 'body': -10, 'chest': -6, 'neck': -18, 'head': -12, 'jaw': 18, 'tail0': 10,
             'ik': {'fN': (1.0, -2.6, 40, 20), 'fF': (-1.0, -1.0, 30, 10), 'hN': (-1.0, 0), 'hF': (0.5, 0)}}),
        (10, {'root': (0.0, 6.0), 'body': 6, 'chest': 8, 'neck': 34, 'head': 10, 'jaw': 10, 'tail0': 6,
              'ik': {'fN': (5.0, 0, -40, -20), 'fF': (3.0, 0, -40, -20), 'hN': (-3.0, 0, 50, -20), 'hF': (-1.0, 0, 50, -20)}}),
        (12, merge(dead_hound(sk, 0.0), {'root': (1.0, 13.4)})),
        (60, dead_hound(sk, 1.0)),
    ])
    A['death']['frames'][-1][1]['hide'] = ('eyeglint',)
    for a in A.values():
        a['chains'] = [(['tail0', 'tail1', 'tail2', 'tail3'], 0.32, 0.05, 0.4)]
    return A


def dead_hound(sk, k):
    p = {'root': (1.0, 12.6 + 0.6 * k), 'body': -5, 'chest': 2, 'hips': 0, 'neck!': 54 + 8 * k, 'head!': 8 + 6 * k,
         'jaw': 10, 'tail0': 34, 'tail1': 8, 'tail2': 6}
    p.update(leg_dirs(sk, 'fN', (18, 6, 2, 40)))
    p.update(leg_dirs(sk, 'fF', (30, 18, 12, 50)))
    p.update(leg_dirs(sk, 'hN', (168 - 6 * k, 176, 178, 190)))
    p.update(leg_dirs(sk, 'hF', (156, 166, 170, 180)))
    return p


def hound_gallop(n, dur, v, neck=22, head=-4, stride_cap=40.0, crouch=0.0):
    T = n * dur
    fr = []
    for i in range(n):
        u = i / n
        ik = hound_gait(u, v, T, 0.36, {'hN': 0.0, 'hF': 0.9, 'fN': 0.5, 'fF': 0.4}, 4.2, 3.6, 80, 40, stride_cap)
        flex = math.cos(2 * math.pi * (u - 0.95))
        fl = math.exp(-((((u - 0.85) + 0.5) % 1 - 0.5) / 0.12) ** 2)
        fr.append((dur, {'ik': ik, 'root': (0, 0.7 + crouch - 2.0 * fl), 'body': 4 * math.cos(2 * math.pi * (u - 0.65)),
                         'chest': 6 * flex, 'hips': -6 * flex, 'neck': neck - 5 * math.cos(2 * math.pi * (u - 0.65)),
                         'head': head, 'jaw': 8, 'tail0': 26 + 8 * flex, 'tail1': 6}))
    return fr


def shake_smear(side):
    """mane flung around the shoulders while shaking (world-space strands)"""
    cx, cy = 10.0, -21.0
    if side > 0:
        ang = [(-150, 1.0), (-118, 1.15), (-88, 1.0), (-58, 1.1), (-28, 0.9), (170, 0.8), (40, 0.8)]
    else:
        ang = [(-165, 1.1), (-135, 1.0), (-102, 1.15), (-72, 0.95), (-40, 0.85), (150, 0.9), (20, 0.75)]
    return tufts(cx, cy, ang, 6.0, 15.0, 1.5)


def dust_puff(x, y, d, n=3, mat='dust', z=45):
    """small grey puffs kicked up behind a scraping paw (d = direction they drift)"""
    out = []
    for i in range(n):
        out.append(fxshape('ellipse', mat, z, c=(x + d * (1.6 + 2.2 * i), y - 0.9 - 0.7 * i), rx=1.5 - 0.25 * i,
                           ry=1.1 - 0.2 * i, group='fx', line=False))
    return out


# ================================================================== MORG (K-GAT-B01)
# 216 px nose -> rump, shoulders ~120 px, belly >= 62 px above the floor between the legs.
MORG_LEGS = {
    'fN': [(44, -84), (34, -54), (40, -17), (43, -9), (60, -3)],
    'hN': [(-72, -84), (-58, -55), (-80, -27), (-74, -9), (-57, -3)],
}
MORG_LEGS['fF'] = [(x - 16, y) for x, y in MORG_LEGS['fN']]
MORG_LEGS['hF'] = [(x + 15, y) for x, y in MORG_LEGS['hN']]
MORG_TAIL = [(-94, -92), (-108, -86), (-120, -76), (-129, -63), (-134, -49), (-136, -36)]
# hoops: (base x on the flank, flank y, top y above the back, forward bulge, parent bone)
MORG_HOOPS = {'ring1': (60, -80, -132, 14, 'neck'), 'ring2': (24, -84, -156, 12, 'chest'),
              'ring3': (-18, -82, -146, 10, 'body')}


def mats_morg():
    m = mats_remnant()
    m['hide'] = M(['#1f191e', '#372d33', '#524448', '#705e5d', '#8e7a73', '#ab978b'],
                  cut=[0.24, 0.42, 0.57, 0.73, 0.91], rim=0.25, amb=0.26)
    m['hided'] = M(['#18131a', '#2a2229', '#41353a', '#5a4b4c', '#726362'],
                   cut=[0.26, 0.45, 0.64, 0.86], rim=0.2, amb=0.24)
    m['fur'] = M(['#201b1c', '#3b3430', '#5a5147', '#7a7062', '#9a8f7c', '#b6aa94'],
                 cut=[0.22, 0.4, 0.56, 0.72, 0.9], rim=0.25, amb=0.27)
    m['fold'] = M(['#1d151b', '#2c2027'], cut=[0.5], amb=0.3)
    m['scar'] = M(['#33202a', '#4a2d35'], cut=[0.5], amb=0.3)
    m['wine'] = M(['#1a1013', '#2c181c', '#402427', '#533331'], cut=[0.3, 0.52, 0.78], rim=0.12, amb=0.26)
    return m


def bez(p0, p1, p2, t):
    return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])


def band(p0, p1, p2, w0, w1, n=10, jag_top=True):
    """thick quadratic band p0 -> p2 (control p1), width w0 -> w1, optional broken (jagged) end"""
    L, R = [], []
    for i in range(n + 1):
        t = i / n
        x, y = bez(p0, p1, p2, t)
        x2, y2 = bez(p0, p1, p2, min(1, t + 0.01))
        x1, y1 = bez(p0, p1, p2, max(0, t - 0.01))
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        w = (w0 + (w1 - w0) * t) / 2
        L.append((x + nx * w, y + ny * w)); R.append((x - nx * w, y - ny * w))
    if jag_top:
        (lx, ly), (rx, ry) = L[-1], R[-1]
        mx, my = (lx + rx) / 2, (ly + ry) / 2
        ux, uy = p2[0] - p1[0], p2[1] - p1[1]
        d = math.hypot(ux, uy) or 1
        ux, uy = ux / d, uy / d
        end = [(lx + ux * 3.5, ly + uy * 3.5), (mx + ux * 0.5, my + uy * 0.5), (rx + ux * 6.0, ry + uy * 6.0)]
        return L + end + R[::-1]
    return L + R[::-1]


def arch(xc, yc, rx, ry, a0, a1, w0, w1, n=12, jag_end=True):
    """thick elliptical arc (screen angles, deg; -90 = top) with a snapped, jagged end at a1"""
    L, R = [], []
    for i in range(n + 1):
        t = i / n
        a = math.radians(a0 + (a1 - a0) * t)
        x, y = xc + rx * math.cos(a), yc + ry * math.sin(a)
        nx, ny = math.cos(a) / rx, math.sin(a) / ry
        d = math.hypot(nx, ny)
        nx, ny = nx / d, ny / d
        w = (w0 + (w1 - w0) * t) / 2
        L.append((x + nx * w, y + ny * w)); R.append((x - nx * w, y - ny * w))
    if jag_end:
        (lx, ly), (rx_, ry_) = L[-1], R[-1]
        a = math.radians(a1 + (3 if a1 > a0 else -3))
        tx, ty = -math.sin(a) * (1 if a1 > a0 else -1), math.cos(a) * (1 if a1 > a0 else -1)
        mx, my = (lx + rx_) / 2, (ly + ry_) / 2
        end = [(lx + tx * 5.0, ly + ty * 5.0), (mx + tx * 1.0, my + ty * 1.0), (rx_ + tx * 2.5, ry_ + ty * 2.5)]
        return L + end + R[::-1]
    return L + R[::-1]


def chain_links(p0, p1, sag, n):
    out = []
    for i in range(n):
        t = (i + 0.5) / n
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t + sag * 4 * t * (1 - t)
        dx = (p1[0] - p0[0]) / n
        dy = (p1[1] - p0[1]) / n + sag * 4 * (1 - 2 * t) / n
        out.append((x, y, math.degrees(math.atan2(dy, dx)), i % 2))
    return out


def hoop_geo(nm):
    bx, by, ty, bul, par = MORG_HOOPS[nm]
    rx = 15.0
    return bx - rx, by, rx, by - ty


def hoop_near(A, nm, z):
    """near leg of a broken hoop: rises from the flank (front side) and snaps off near the apex"""
    xc, yc, rx, ry = hoop_geo(nm)
    A(nm, 'poly', 'iron', z, pts=arch(xc, yc, rx, ry, 8, -64, 11, 9), bevel=2.6, group=nm)
    for k in range(5):
        a = math.radians(4 - k * 15)
        A(nm, 'ellipse', 'rust', z + 0.3, c=(xc + rx * math.cos(a), yc + ry * math.sin(a)), rx=1.3, ry=1.3,
          flat_shade=2, group=nm, line=False)
    A(nm, 'ellipse', 'iron', z + 0.4, c=(xc + rx + 1, yc + 2), rx=4.2, ry=4.6, group=nm + 'eye')
    A(nm, 'ellipse', 'dark', z + 0.5, c=(xc + rx + 1, yc + 2), rx=2.0, ry=2.4, group=nm + 'eye', line=False)


def build_morg():
    s = QuadSkel()
    s.bone('body', None, (0, -88), (10, -88))
    s.bone('chest', 'body', (6, -88), (60, -88))
    s.bone('hips', 'body', (-6, -88), (-80, -88))
    s.bone('neck', 'chest', (56, -98), (80, -76))
    s.bone('head', 'neck', (80, -76), (114, -50))
    s.bone('jaw', 'head', (80, -54), (108, -36))
    for nm, (bx, by, ty, bul, par) in MORG_HOOPS.items():
        s.bone(nm, par, (bx, by), (bx + 4, ty))
    s.bone('cloth2', 'ring2', (24, -104), (24, -70))
    s.bone('cloth3', 'ring3', (-18, -100), (-18, -68))
    s.chain('tail', 'hips', MORG_TAIL)
    legs = MORG_LEGS
    for k, j in legs.items():
        s.leg(k, 'chest' if k[0] == 'f' else 'hips', j, +1 if k[0] == 'f' else -1)
    ch = Beast(s, mats_morg(), OUTLINE)
    A = ch.add
    far = 0.24

    def leg_shapes(k, z, dim):
        j = legs[k]
        g = k
        if k[0] == 'f':
            # shoulder + forearm: heavy columns
            A(k + '_up', 'ellipse', 'hide', z + 0.1, c=(j[0][0] - 2, j[0][1] + 9), rx=15, ry=21, rot=-16, group=g, dim=dim)
            A(k + '_up', 'capsule', 'hide', z, p0=j[0], p1=j[1], r0=14, r1=12, normal='tube', group=g, dim=dim)
            A(k + '_lo', 'capsule', 'hide', z + 0.2, p0=(j[1][0] - 0.5, j[1][1] - 6), p1=j[2], r0=12.0, r1=9.2, normal='tube',
              group=g, dim=dim)
            A(k + '_lo', 'capsule', 'fold', z + 0.3, p0=(j[1][0] - 6, j[1][1] + 9), p1=(j[1][0] + 8, j[1][1] + 6), r0=0.7,
              flat_shade=0, group=g, line=False, dim=dim)
            A(k + '_lo', 'capsule', 'fold', z + 0.3, p0=(j[1][0] - 4, j[1][1] + 14), p1=(j[1][0] + 7, j[1][1] + 12), r0=0.6,
              flat_shade=0, group=g, line=False, dim=dim)
        else:
            A(k + '_up', 'ellipse', 'hide', z + 0.1, c=(j[0][0] + 3, j[0][1] + 10), rx=19, ry=24, rot=24, group=g, dim=dim)
            A(k + '_up', 'capsule', 'hide', z, p0=j[0], p1=j[1], r0=15, r1=11.5, normal='tube', group=g, dim=dim)
            A(k + '_lo', 'capsule', 'hide', z + 0.2, p0=(j[1][0] + 2, j[1][1] - 4), p1=j[2], r0=11.0, r1=8.2, normal='tube',
              group=g, dim=dim)
            A(k + '_lo', 'capsule', 'fold', z + 0.3, p0=(j[1][0] - 7, j[1][1] + 6), p1=(j[1][0] + 6, j[1][1] + 9), r0=0.6,
              flat_shade=0, group=g, line=False, dim=dim)
        A(k + '_met', 'capsule', 'hided', z + 0.1, p0=j[2], p1=j[3], r0=9.0, r1=9.0, normal='tube', group=g, dim=dim)
        # spiked iron cuff above the foot
        cx, cy = j[2][0] + (j[3][0] - j[2][0]) * 0.15, j[2][1] + (j[3][1] - j[2][1]) * 0.15
        A(k + '_met', 'capsule', 'iron', z + 0.4, p0=(cx - 10.5, cy), p1=(cx + 10.5, cy + 0.6), r0=3.2, group=g + 'cuff', dim=dim)
        for dx in (-7, 0, 7):
            A(k + '_met', 'poly', 'iron', z + 0.45, pts=[(cx + dx - 2.4, cy - 2.6), (cx + dx + 0.8, cy - 9.5), (cx + dx + 2.6, cy - 2.6)],
              bevel=1.0, group=g + 'cuff', dim=dim)
        # broad foot with claws
        fx, fy = j[3]
        A(k + '_ft', 'ellipse', 'hided', z + 0.5, c=(fx + 6, fy + 3.4), rx=13.5, ry=6.2, group=g, dim=dim)
        for i, (ox, oy) in enumerate([(3, 4.4), (9.5, 4.8), (16, 4.4)]):
            A(k + '_ft', 'poly', 'bone', z + 0.6 + 0.01 * i, pts=[(fx + ox - 2.6, fy + oy - 3.2), (fx + ox + 3.0, fy + oy - 2.4),
                                                             (fx + ox + 5.6, fy + oy + 2.6), (fx + ox + 0.8, fy + oy + 1.8),
                                                             (fx + ox - 2.0, fy + oy + 1.2)], bevel=1.2, group=g + 'claw', dim=dim)

    # ---- far side: legs, far halves of the hoops (peek above the back)
    leg_shapes('fF', 4, far)
    leg_shapes('hF', 3, far)
    for nm, (bx, by, ty, bul, par) in MORG_HOOPS.items():
        xc, yc, rx, ry = hoop_geo(nm)
        A(nm, 'poly', 'iron', 6, pts=arch(xc, yc, rx, ry, 200, 258, 8, 7), bevel=2.2, group=nm + 'far', dim=0.3)
    # ---- tail: thick root, shaggy end
    t = s.chains['tail']
    tp = MORG_TAIL
    rr = [10.0, 8.0, 6.6, 5.4, 4.6, 4.0]
    tube(A, t, tp, rr, 'hide', 8, group='tail')
    A(t[4], 'poly', 'fur', 8.5, pts=[(-129, -57), (-139, -52), (-142, -42), (-141, -30), (-138, -34), (-137, -23),
                                     (-134, -32), (-132, -21), (-130, -33), (-128, -45)], bevel=2.4, group='tail')
    for p0, p1 in [((-135, -50), (-138, -30)), ((-131, -48), (-132, -28))]:
        A(t[4], 'capsule', 'fur', 8.6, p0=p0, p1=p1, r0=0.6, flat_shade=1, group='tail', line=False)
    # ---- torso: carved masses (bevelled polys) + muscle shapes
    A('hips', 'poly', 'hide', 20, pts=[(-30, -112), (-54, -108), (-76, -103), (-92, -96), (-100, -84), (-98, -72),
                                       (-88, -63), (-68, -61), (-48, -65), (-36, -88)], bevel=8, normal='cyly',
      span=((0, -108), (0, -58)), group='torso')
    A('body', 'poly', 'hide', 19.8, pts=[(16, -124), (-8, -120), (-36, -113), (-50, -100), (-52, -72), (-34, -65),
                                         (-8, -63), (14, -64), (18, -90)], bevel=8, normal='cyly',
      span=((0, -122), (0, -58)), group='torso')
    A('chest', 'poly', 'hide', 20.2, pts=[(64, -114), (48, -126), (30, -129), (10, -125), (2, -110), (2, -72), (18, -63),
                                          (42, -60), (64, -64), (78, -76), (82, -96)], bevel=8, normal='cyly',
      span=((0, -130), (0, -56)), group='torso')
    # shoulder + haunch masses (muscle volume on the barrel)
    A('chest', 'ellipse', 'hide', 20.6, c=(38, -96), rx=24, ry=16, rot=-64, group='mass')
    A('hips', 'ellipse', 'hide', 20.6, c=(-74, -88), rx=24, ry=17, rot=-24, group='mass')
    # ribs / skin folds / scars (flat strokes)
    for b, p0, p1 in [('body', (-10, -110), (-4, -76)), ('body', (-22, -110), (-17, -76)), ('body', (-34, -106), (-30, -78)),
                      ('chest', (6, -112), (8, -80))]:
        A(b, 'capsule', 'fold', 21, p0=p0, p1=p1, r0=0.8, flat_shade=1, group='folds', line=False)
    for b, p0, p1 in [('body', (-40, -100), (-28, -84)), ('body', (-6, -104), (4, -92)), ('hips', (-88, -98), (-76, -80)),
                      ('hips', (-96, -86), (-88, -72)), ('chest', (58, -92), (68, -78)), ('chest', (14, -100), (24, -88))]:
        A(b, 'capsule', 'scar', 21.2, p0=p0, p1=p1, r0=0.9, flat_shade=1, group='scars', line=False)
    # shaggy crest along the spine (hangs over the hump)
    A('chest', 'poly', 'fur', 21.5, pts=[(66, -112), (54, -126), (38, -132), (20, -131), (2, -126), (-14, -121),
                                        (-6, -116), (-16, -110), (-2, -110), (6, -102), (14, -112), (22, -100),
                                        (28, -112), (36, -102), (42, -114), (50, -104), (56, -112), (62, -100)],
      bevel=4.0, group='crest')
    A('body', 'poly', 'fur', 21.4, pts=[(-12, -122), (-34, -116), (-56, -110), (-74, -105), (-62, -101), (-70, -95),
                                       (-52, -99), (-46, -92), (-38, -102), (-28, -97), (-22, -107), (-10, -104)],
      bevel=3.0, group='crest')
    for b, p0, p1 in [('chest', (46, -124), (40, -108)), ('chest', (30, -128), (26, -106)), ('chest', (14, -126), (12, -108)),
                      ('body', (-24, -118), (-28, -104)), ('body', (-44, -114), (-46, -102))]:
        A(b, 'capsule', 'fur', 21.7, p0=p0, p1=p1, r0=0.7, flat_shade=1, group='crest', line=False)
    # plated hide over the shoulders: thick skin plates (seams)
    for p0, p1 in [((44, -112), (60, -96)), ((60, -96), (70, -78)), ((30, -104), (46, -90)), ((46, -90), (52, -72)),
                   ((26, -88), (36, -72))]:
        A('chest', 'capsule', 'fold', 21.3, p0=p0, p1=p1, r0=0.8, flat_shade=1, group='folds', line=False)
    # ---- harness: chains, wine cloth, near halves of the hoops
    for (p0, p1, sag, n, par) in [((22, -92), (-14, -90), 12, 9, 'chest'), ((-20, -88), (-64, -96), 10, 10, 'body'),
                                  ((58, -88), (30, -94), 8, 7, 'chest')]:
        for (x, y, a, odd) in chain_links(p0, p1, sag, n):
            if odd:
                A(par, 'ellipse', 'iron', 24.2, c=(x, y), rx=2.8, ry=1.2, rot=a, group='chain')
            else:
                A(par, 'ellipse', 'iron', 24.1, c=(x, y), rx=3.0, ry=2.1, rot=a, group='chain')
                A(par, 'ellipse', 'dark', 24.15, c=(x, y), rx=1.3, ry=0.6, rot=a, group='chain', line=False)
    A('cloth2', 'poly', 'wine', 25, pts=[(16, -106), (34, -104), (36, -86), (33, -74), (31, -80), (28, -68), (25, -78),
                                        (22, -70), (19, -79), (16, -74), (15, -88)], bevel=2.5, group='cloth')
    A('cloth3', 'poly', 'wine', 25, pts=[(-26, -102), (-9, -102), (-8, -84), (-11, -72), (-13, -78), (-16, -68), (-19, -77),
                                        (-22, -70), (-25, -80)], bevel=2.5, group='cloth')
    for b, p0, p1 in [('cloth2', (21, -102), (21, -78)), ('cloth2', (29, -102), (30, -80)), ('cloth3', (-17, -98), (-17, -74))]:
        A(b, 'capsule', 'wine', 25.2, p0=p0, p1=p1, r0=0.6, flat_shade=0, group='cloth', line=False)
    for nm in ('ring2', 'ring3'):
        hoop_near(A, nm, 26)
    # ---- near legs
    leg_shapes('hN', 30, 0)
    leg_shapes('fN', 46, 0)    # near foreleg is nearer the camera than the midline head
    # ---- neck + head
    A('neck', 'capsule', 'hide', 34, p0=(56, -98), p1=(80, -76), r0=23, r1=18, group='neck')
    A('neck', 'poly', 'fur', 34.5, pts=[(42, -122), (60, -118), (76, -104), (88, -90), (82, -86), (86, -78), (74, -84),
                                       (72, -72), (64, -86), (58, -76), (54, -92), (44, -104)], bevel=3.5, group='neck')
    for p0, p1 in [((58, -114), (62, -92)), ((70, -106), (70, -86)), ((48, -116), (50, -100))]:
        A('neck', 'capsule', 'fur', 34.7, p0=p0, p1=p1, r0=0.7, flat_shade=1, group='neck', line=False)
    hoop_near(A, 'ring1', 36)
    # head: heavy skull, plated wedge snout, tusks
    A('jaw', 'poly', 'hided', 38, pts=[(73.1, -55.3), (93.8, -46.1), (107.6, -36.9), (109.9, -28.9), (96.1, -25.4), (77.7, -32.3), (70.8, -43.8)],
      bevel=3.0, group='head')
    for i, x in enumerate((92, 98, 103)):
        x = 80 + (x - 80) * 1.15
        y = -76 + (-44 + i * 1.6 + 76) * 1.15
        A('jaw', 'poly', 'bone', 38.2, pts=[(x - 1.8, y), (x + 0.7, y - 6.6), (x + 2.5, y)], bevel=0.8, group='head', line=False)
    A('head', 'ellipse', 'hide', 40, c=(84.6, -66.8), rx=20.7, ry=18.4, group='head')
    A('head', 'capsule', 'hide', 40, p0=(89.2, -62.2), p1=(107.6, -50.7), r0=12.6, r1=9.2, group='head')
    A('head', 'poly', 'hided', 39.5, pts=[(63.9, -78.3), (67.3, -96.7), (77.7, -82.9)], bevel=1.5, group='head')   # ear
    # plated muzzle: three overlapping iron plates, the front one a downturned wedge
    A('head', 'poly', 'iron', 42, pts=[(66.2, -82.9), (82.3, -89.8), (93.8, -78.3), (91.5, -59.9), (73.1, -57.6), (66.2, -69.1)], bevel=2.6, group='plate')
    A('head', 'poly', 'iron', 42.5, pts=[(86.9, -82.9), (100.7, -76.0), (107.6, -62.2), (103.0, -48.4), (89.2, -50.7), (84.6, -64.5)], bevel=2.6, group='plate2')
    A('head', 'poly', 'iron', 43, pts=[(100.7, -71.4), (112.2, -62.2), (120.2, -46.1), (121.4, -27.7), (114.5, -36.9), (105.3, -42.7), (99.5, -53.0)],
      bevel=2.6, group='plate3')
    for c in [(73.1, -80.6), (88.0, -66.8), (96.1, -74.8), (104.2, -59.9), (112.2, -53.0)]:
        A('head', 'ellipse', 'rust', 43.4, c=c, rx=1.3, ry=1.3, flat_shade=2, group='plate3', line=False)
    A('head', 'capsule', 'rust', 43.3, p0=(69.7, -73.7), p1=(90.3, -79.5), r0=0.9, flat_shade=1, group='plate', line=False)
    # eye: deep socket with a dim pale glint
    A('head', 'ellipse', 'dark', 42.2, c=(80.0, -71.4), rx=3.4, ry=2.4, group='plate', line=False)
    A('head', 'ellipse', 'eye', 42.3, c=(81.4, -71.6), rx=1.0, ry=0.9, group='eyeglint', line=False)
    # tusks: curve down and forward from the upper jaw, tips turned up
    A('head', 'poly', 'bone', 44, pts=[(91.5, -50.7), (98.4, -46.1), (104.2, -33.5), (107.6, -22.0), (114.5, -16.2), (107.6, -12.8), (99.5, -19.7),
                                       (93.8, -32.3), (89.2, -43.8)], bevel=2.0, group='tusk')
    A('head', 'poly', 'bone', 37.0, pts=[(80.0, -53.0), (86.9, -48.4), (90.3, -36.9), (95.0, -26.6), (100.7, -22.0), (93.8, -19.7), (86.9, -27.7),
                                         (81.2, -40.4)], bevel=1.8, group='tuskfar', dim=0.28)
    # leather strap remnants of the bridle
    A('head', 'capsule', 'leather', 43.6, p0=(61.6, -64.5), p1=(84.6, -54.2), r0=1.6, group='strap')
    A('head', 'ellipse', 'iron', 43.8, c=(72.0, -59.9), rx=2.4, ry=2.4, group='strap')
    return ch


def morg_gait(u, v, T, duty, phases, lift_f, lift_h, fold_f, fold_h, cap=60.0):
    S = min(v * duty * T, cap)
    return {leg: gait(u, ph, S, lift_f if leg[0] == 'f' else lift_h, duty, fold_f if leg[0] == 'f' else fold_h,
                      droop=24 if leg[0] == 'f' else 14) for leg, ph in phases.items()}


def hoop_top(nm, lift=0.0):
    """rest-space point at the snapped top of a hoop's near leg (debris leaves from here)"""
    xc, yc, rx, ry = hoop_geo(nm)
    a = math.radians(-64)
    return (xc + rx * math.cos(a), yc + ry * math.sin(a) - lift)


def morg_anims():
    sk = build_morg().skel
    A = {}
    stand = {'ik': {k: (0, 0) for k in ('fN', 'fF', 'hN', 'hF')}}
    S = lambda **kw: merge(stand, kw)
    # ---- idle: heavy breathing, head low, hoops settle
    A['idle'] = dict(loop=True, frames=[
        (14, S(root=(0, 0.0), neck=0, head=0)),
        (14, S(root=(0, 1.2), neck=2, head=1, jaw=2, scale={'chest': (1, 1.015), 'body': (1, 1.015)}, ring2=-1, ring3=1)),
        (16, S(root=(0, 2.0), neck=3, head=2, jaw=4, scale={'chest': (1, 1.025), 'body': (1, 1.025)}, ring2=-1.5, ring3=1.5, tail0=3)),
        (14, S(root=(0, 1.0), neck=1, head=1, jaw=1, scale={'chest': (1, 1.01), 'body': (1, 1.01)}, ring1=1)),
    ])
    # ---- walk: slow heavy lateral-sequence walk, 8 x 8 ticks, 0.7 px/tick
    T, v = 64, 0.7
    fr = []
    for i in range(8):
        u = i / 8
        ik = morg_gait(u, v, T, 0.68, {'hN': 0.0, 'fN': 0.75, 'hF': 0.5, 'fF': 0.25}, 10, 8, 50, 26)
        fr.append((8, {'ik': ik, 'root': (0, 1.2 + 1.4 * math.cos(4 * math.pi * u)), 'body': 1.2 * math.sin(2 * math.pi * u),
                       'neck': 3 * math.sin(4 * math.pi * u + 1), 'head': 1.5 * math.sin(4 * math.pi * u),
                       'ring1': 2 * math.sin(4 * math.pi * u), 'ring2': -1.5 * math.sin(4 * math.pi * u + 0.6),
                       'ring3': 1.5 * math.sin(4 * math.pi * u + 1.2), 'tail0': 3 * math.sin(2 * math.pi * u)}))
    A['walk'] = dict(loop=True, vel=(v, 0), frames=fr)
    # ---- turn (in place): foreshortens toward the camera, flips, opens out facing left.
    # frames 2-3 are drawn mirrored; after the last frame the game flips the sprite (face = -1).
    A['turn'] = dict(loop=False, frames=[
        (8, S(G=(0.82, 1.0), neck=10, head=6, scale={'head': (0.85, 1)}, root=(0, 1))),
        (10, S(G=(0.5, 1.0), neck=14, head=8, scale={'head': (0.8, 1)}, root=(0, 2))),
        (10, S(G=(0.5, 1.0), neck=12, head=6, scale={'head': (0.8, 1)}, root=(0, 2))),
        (8, S(G=(0.84, 1.0), neck=6, head=2, root=(0, 1))),
    ])   # no pre-mirroring: bosses.js s_turn flips `face` at floor(total/2) = 18 = start of frame 2
    # ---- 공성 돌진 windup (84): head lowers, hoops rattle 3x, paw scrapes, coils
    low = dict(root=(2, 4), body=4, neck=14, head=-30)
    scrape = {'fN': (-9.0, -7.0, 64, 30), 'fF': (-4.0, 0), 'hN': (2.0, 0), 'hF': (1.0, 0)}
    slam = {'fN': (8.0, 0, -8, -6), 'fF': (-4.0, 0), 'hN': (2.0, 0), 'hF': (1.0, 0)}
    rat = lambda k: {'ring1': 7 * k, 'ring2': -6 * k, 'ring3': 6 * k, 'cloth2': -6 * k, 'cloth3': 5 * k}
    A['charge_windup'] = dict(loop=False, frames=[
        (12, merge(low, {'ik': {'fN': (6.0, 0), 'fF': (-4.0, 0), 'hN': (1.0, 0), 'hF': (0, 0)}, 'jaw': 4})),
        (10, merge(low, rat(1), {'ik': slam, 'jaw': 8})),
        (10, merge(low, rat(-1), {'ik': scrape, 'jaw': 2})),
        (10, merge(low, rat(1), {'ik': slam, 'jaw': 8, 'fx': dust_puff(68, 0, -1, mat='dust', n=3)})),
        (10, merge(low, rat(-1), {'ik': scrape, 'jaw': 2})),
        (10, merge(low, rat(1.2), {'ik': slam, 'jaw': 10, 'fx': dust_puff(68, 0, -1, mat='dust', n=3)})),
        (22, merge({'root': (-3, 8), 'body': 7, 'chest': 3, 'hips': 5, 'neck': 22, 'head': -40, 'jaw': 12, 'tail0': 14},
                   rat(0.3), {'ik': {'fN': (7.0, 0), 'fF': (-2.0, 0), 'hN': (10.0, 0), 'hF': (9.0, 0)}})),
    ])
    # ---- charge: the straight run (gallop loop), head lowered as a ram.  ~5 px/tick
    A['charge'] = dict(loop=True, vel=(5.0, 0), hit=(0, 6), hitparts=['head', 'jaw', 'neck'],
                       frames=morg_gallop(6, 4, 5.0))
    # ---- charge_stop: no wall: skids, braces, pants (recovery 96)
    A['charge_stop'] = dict(loop=False, frames=[
        (16, {'root': (6, 6), 'body': -5, 'neck': 6, 'head': -4, 'jaw': 10, 'tail0': 26, 'tail1': 8,
              'ik': {'fN': (22, 0, -20, -10), 'fF': (16, 0, -20, -10), 'hN': (-6, 0), 'hF': (-2, 0)},
              'fx': dust_puff(90, 0, -1, n=3) + dust_puff(74, 0, -1, n=2)}),
        (24, {'root': (4, 4), 'body': -3, 'neck': 2, 'head': 0, 'jaw': 6, 'tail0': 10,
              'ik': {'fN': (14, 0), 'fF': (10, 0), 'hN': (-4, 0), 'hF': (-1, 0)}}),
        (28, {'root': (2, 3), 'body': 1, 'neck': 10, 'head': 4, 'jaw': 10, 'ring1': 3, 'ring2': -2,
              'ik': {'fN': (6, 0), 'fF': (4, 0), 'hN': (-2, 0), 'hF': (0, 0)}}),
        (28, S(root=(0, 1.5), neck=4, head=2, jaw=4)),
    ])
    # ---- crash: rams a wall, recoils (30); then 'broken'
    A['crash'] = dict(loop=False, frames=[
        (6, {'root': (6, 3), 'body': -4, 'neck': -16, 'head': -18, 'jaw': 16, 'ring1': -14, 'ring2': -8, 'ring3': -6,
             'cloth2': 14, 'cloth3': 12, 'tail0': 30, 'tail1': 12,
             'ik': {'fN': (10, 0, -20, -10), 'fF': (6, 0), 'hN': (-6, 0), 'hF': (-3, 0)},
             'fx': dust_puff(112, -40, -1, n=3)}),
        (10, {'root': (0, -1), 'body': -9, 'chest': -3, 'neck': -22, 'head': -10, 'jaw': 20, 'ring1': 10, 'ring2': 8, 'ring3': 6,
              'tail0': 14, 'ik': {'fN': (2, -14, 50, 30), 'fF': (-2, -6, 40, 20), 'hN': (-4, 0), 'hF': (-2, 0)}}),
        (14, {'root': (2, 14), 'body': 8, 'chest': 4, 'neck': 10, 'head': 4, 'jaw': 10, 'ring1': -4, 'ring2': -6,
              'settle': ['head', 'jaw', 'fN_ft', 'fF_ft'],
              'tail0': -6, 'ik': {'fN': (4, 0, -30, -20), 'fF': (0, 0, -30, -20), 'hN': (-2, 0), 'hF': (0, 0)}}),
    ])
    # ---- broken: posture broken, kneels on the forelegs, dazed (96, loops)
    A['broken'] = dict(loop=True, frames=[(32, morg_kneel(sk, 0.0)), (32, morg_kneel(sk, 1.0)), (32, morg_kneel(sk, -0.6))])
    A['stagger'] = dict(alias='broken', loop=True)
    # ---- 앞발 짓누르기 stomp: windup 66 (rears, near forefoot high) / active 11 / recovery 78
    rear = {'root': (-6, -1), 'body': -8, 'chest': -3, 'neck': -26, 'head': -6, 'jaw': 10, 'tail0': -6,
            'ik': {'fF': (-2, 0), 'hN': (4, 0), 'hF': (3, 0)}}
    A['stomp'] = dict(loop=False, hit=(4, 6), hitparts=['fN_ft', 'fN_met'], box_pad=(3, 0, 3, 0), box_ground=True, frames=[
        (14, merge(rear, {'root': (-3, 0), 'body': -4, 'neck': -12, 'head': 0, 'ik': {'fN': (8, -24, 50, 30)}})),
        (16, merge(rear, {'neck': -30, 'ik': {'fN': (22, -54, 70, 50, -1)}})),
        (20, merge(rear, {'root': (-7, -2), 'body': -10, 'neck': -36, 'head': -8, 'ik': {'fN': (28, -66, 76, 56, -1)}, 'jaw': 14})),
        (16, merge(rear, {'root': (-8, -2.5), 'body': -11, 'neck': -38, 'head': -10, 'ik': {'fN': (30, -70, 80, 60, -1)}, 'jaw': 16})),
        (5, {'root': (2, 3), 'body': 2, 'chest': 2, 'neck': -10, 'head': -2, 'jaw': 12, 'tail0': 8,
             'ik': {'fN': (30, -12, 0, 0), 'fF': (-1, 0), 'hN': (1, 0), 'hF': (1, 0)}}),
        (6, {'root': (5, 6), 'body': 5, 'chest': 3, 'neck': 0, 'head': 2, 'jaw': 8, 'tail0': 12,
             'ik': {'fN': (32, 0, -6, -4), 'fF': (0, 0), 'hN': (0, 0), 'hF': (1, 0)},
             'fx': dust_puff(100, 0, 1, n=3) + dust_puff(68, 0, -1, n=3)}),
        (26, {'root': (5, 5), 'body': 5, 'chest': 2, 'neck': 8, 'head': 6, 'jaw': 8, 'tail0': 4,
              'ik': {'fN': (32, 0), 'fF': (0, 0), 'hN': (0, 0), 'hF': (1, 0)}}),
        (26, {'root': (2, 3), 'body': 2, 'neck': 6, 'head': 4, 'jaw': 4,
              'ik': {'fN': (16, -8, 30, 20), 'fF': (0, 0), 'hN': (0, 0), 'hF': (0, 0)}}),
        (26, S(root=(0, 1), neck=2, head=1)),
    ])
    # ---- 마구 파편 흔들기 debris: windup 90 (shakes the head twice) / active 11 (flings) / recovery 84
    tw = lambda k: {'head': (0.66, 1.0), 'jaw': (0.66, 1.0)} if k > 0 else {'head': (0.84, 1.0), 'jaw': (0.84, 1.0)}
    A['debris'] = dict(loop=False, hit=(6, 11), frames=[
        (14, S(root=(-1, 1), neck=-6, head=-2, jaw=4, ring1=-3, ring2=2)),
        (16, S(root=(1, 2), neck=4, head=8, jaw=8, scale=tw(1), ring1=10, ring2=-8, ring3=7, cloth2=-10, cloth3=10)),
        (16, S(root=(-1, 2), neck=-4, head=-6, jaw=4, scale=tw(-1), ring1=-10, ring2=8, ring3=-7, cloth2=10, cloth3=-10)),
        (16, S(root=(1, 2), neck=6, head=10, jaw=10, scale=tw(1), ring1=12, ring2=-10, ring3=9, cloth2=-12, cloth3=12)),
        (16, S(root=(-1, 2), neck=-6, head=-8, jaw=4, scale=tw(-1), ring1=-12, ring2=10, ring3=-9, cloth2=12, cloth3=-12)),
        (12, S(root=(2, 5), body=4, neck=20, head=8, jaw=6, ring1=6, ring2=4, ring3=4)),
        (5, S(root=(-3, 0), body=-5, neck=-28, head=-22, jaw=18, ring1=-16, ring2=-14, ring3=-12, cloth2=16, cloth3=16)),
        (6, S(root=(-4, -1), body=-6, neck=-34, head=-26, jaw=20, ring1=-10, ring2=-10, ring3=-8, cloth2=12, cloth3=12)),
        # the game throws 4 chunks at +0/+10/+22/+32 ticks of the active window (fb [90, 40, 84]): keep tossing
        (11, S(root=(1, 3), body=3, neck=10, head=10, jaw=10, scale=tw(1), ring1=12, ring2=-10, ring3=9, cloth2=-12, cloth3=12)),
        (10, S(root=(-3, 0), body=-5, neck=-26, head=-20, jaw=18, ring1=-14, ring2=-12, ring3=-10, cloth2=16, cloth3=16)),
        (8, S(root=(-4, -1), body=-6, neck=-32, head=-24, jaw=20, ring1=-8, ring2=-8, ring3=-6, cloth2=12, cloth3=12)),
        (28, S(root=(-2, 0), body=-3, neck=-16, head=-10, jaw=10, ring1=-4, ring2=-3, ring3=-3)),
        (28, S(root=(0, 1), neck=-4, head=-2, jaw=6)),
        (28, S(root=(0, 1), neck=2, head=1, jaw=3)),
    ])
    A['debris']['shoots'] = lambda ch: morg_shoots(ch, A['debris'], [(6, 'ring2'), (7, 'ring3'), (9, 'ring1'), (10, 'ring2')])
    A['debris']['shoot'] = lambda ch: morg_shoots(ch, A['debris'], [(6, 'ring2')])[0]
    # ---- 돌아서는 꼬리 tail: windup 66 (hind legs gathered, tail raised high) / active 11 (low sweep behind) / rec 78
    gather = {'fN': (-2, 0), 'fF': (-3, 0), 'hN': (12, 0), 'hF': (10, 0)}
    A['tail'] = dict(loop=False, hit=(4, 6), hitparts=['tail2', 'tail3', 'tail4'], stiff=0.5, frames=[
        (16, {'root': (-2, 3), 'body': 3, 'hips': 6, 'neck': 6, 'head': 2, 'tail0': 40, 'tail1': 16, 'ik': gather}),
        (20, {'root': (-3, 4), 'body': 4, 'hips': 9, 'neck': 8, 'head': 2, 'jaw': 6, 'tail0': 84, 'tail1': 30, 'tail2': 16,
              'tail3': 10, 'ik': gather}),
        (18, {'root': (-3, 4.5), 'body': 4, 'hips': 10, 'neck': 10, 'head': 2, 'jaw': 8, 'tail0': 96, 'tail1': 36,
              'tail2': 20, 'tail3': 14, 'ik': gather}),
        (12, {'root': (-4, 5), 'body': 5, 'hips': 11, 'neck': 12, 'head': 4, 'jaw': 10, 'tail0': 102, 'tail1': 40,
              'tail2': 24, 'tail3': 16, 'ik': gather}),
        (5, {'root': (2, 6), 'body': 2, 'hips': -8, 'neck': 6, 'head': 0, 'jaw': 8, 'tail0!': -7, 'tail1!': 10, 'tail2!': 23,
             'tail3!': 36, 'tail4!': 45, 'ik': {'fN': (-2, 0), 'fF': (-3, 0), 'hN': (4, 0), 'hF': (2, 0)},
             'fx': tail_smear(0), 'nosim': True}),
        (6, {'root': (3, 7), 'body': 3, 'hips': -10, 'neck': 6, 'head': 0, 'jaw': 6, 'tail0!': -17, 'tail1!': -5,
             'tail2!': 5, 'tail3!': 18, 'tail4!': 26, 'ik': {'fN': (-2, 0), 'fF': (-3, 0), 'hN': (0, 0), 'hF': (-2, 0)},
             'fx': tail_smear(1), 'nosim': True}),
        (26, {'root': (2, 5), 'body': 2, 'hips': -6, 'neck': 6, 'jaw': 4, 'tail0!': -27, 'tail1!': -20, 'tail2!': -15,
              'tail3!': -10, 'tail4!': -4, 'ik': {'fN': (-1, 0), 'fF': (-2, 0), 'hN': (-2, 0), 'hF': (-3, 0)}}),
        (26, {'root': (1, 2), 'body': 1, 'hips': -2, 'neck': 4, 'jaw': 2, 'tail0': -6,
              'ik': {'fN': (0, 0), 'fF': (-1, 0), 'hN': (-1, 0), 'hF': (-1, 0)}}),
        (26, S(root=(0, 1))),
    ])
    # ---- roar (phase 2 cue): rears, the shoulder hoop snaps, bellows (60)
    A['roar'] = dict(loop=False, frames=[
        (10, S(root=(-3, 0), body=-4, neck=-12, head=-8, jaw=10, ring2=-6, ring1=-4)),
        (8, S(root=(-6, -2), body=-9, neck=-38, head=-24, jaw=32, ring2=22, ring1=-8, ring3=6, cloth2=20,
              fx=snap_shards(hoop_top('ring2')))),
        (22, S(root=(-6, -2), body=-9, neck=-44, head=-28, jaw=38, ring2=26, ring1=-6, ring3=4, cloth2=24)),
        (20, S(root=(-2, 1), body=-2, neck=-8, head=-4, jaw=12, ring2=10, cloth2=8)),
    ])
    # ---- hurt: a small flinch
    A['hurt'] = dict(loop=False, frames=[
        (4, S(root=(-2, 1), body=-2, neck=-6, head=-6, jaw=10, ring1=-4, ring2=3, tail0=8)),
        (10, S(root=(-1, 1), body=-1, neck=-2, head=-2, jaw=4, ring1=-1)),
    ])
    # ---- death: sways, forelegs buckle, hindquarters give, rolls onto its side (slow, last frame held)
    A['death'] = dict(loop=False, frames=[
        (14, S(root=(-3, 0), body=-5, neck=-14, head=-10, jaw=24, ring1=-6, ring2=4, tail0=10)),
        (20, morg_kneel(sk, 0.4)),
        (22, merge(morg_kneel(sk, 0.8), {'root': (2, 40), 'body': 2, 'ik': {'hN': (-6, 0, 70, -40), 'hF': (-4, 0, 70, -40)},
                                         'settle': ['head', 'jaw', 'fN_ft', 'fF_ft', 'chest', 'body', 'hips']})),
        (26, morg_dead(sk, 0.5)),
        (90, morg_dead(sk, 1.0)),
    ])
    A['death']['frames'][-1][1]['hide'] = ('eyeglint',)
    for nm, a in A.items():
        if 'frames' in a:
            a['chains'] = [(['tail0', 'tail1', 'tail2', 'tail3', 'tail4'], a.get('stiff', 0.35), 0.1, 0.35)]
    return A


def morg_gallop(n, dur, v):
    T = n * dur
    fr = []
    for i in range(n):
        u = i / n
        ik = morg_gait(u, v, T, 0.4, {'hN': 0.0, 'hF': 0.88, 'fN': 0.5, 'fF': 0.38}, 16, 12, 70, 36, cap=44)
        flex = math.cos(2 * math.pi * (u - 0.95))
        fl = math.exp(-((((u - 0.85) + 0.5) % 1 - 0.5) / 0.14) ** 2)
        fr.append((dur, {'ik': ik, 'root': (0, 5.0 - 5.0 * fl), 'body': 3 * math.cos(2 * math.pi * (u - 0.65)),
                         'chest': 3 * flex, 'hips': -3 * flex, 'neck': 20 - 4 * math.cos(2 * math.pi * (u - 0.65)),
                         'head': -40, 'jaw': 10, 'tail0': 30 + 6 * flex, 'tail1': 8,
                         'ring1': 6 * math.sin(2 * math.pi * u), 'ring2': -5 * math.sin(2 * math.pi * u + 1),
                         'ring3': 5 * math.sin(2 * math.pi * u + 2), 'cloth2': -12, 'cloth3': -12}))
    return fr


def morg_kneel(sk, k):
    """posture broken: front knees buckle (carpus on the floor, cannons folded back), hind legs braced,
    head hanging dazed; k sways the head"""
    p = {'root': (2, 20), 'body': 8, 'chest': 3, 'hips': -3, 'neck': 12 + 5 * k, 'head': -14 + 4 * k, 'jaw': 10 + 4 * abs(k),
         'settle': ['fN_lo', 'fN_met', 'fF_lo', 'fF_met'],
         'ring1': 6 * k, 'ring2': -4 * k, 'ring3': 3 * k, 'cloth2': 6, 'cloth3': 4, 'tail0': -6, 'tail1': -4,
         'ik': {'hN': (6, 0, 20, -6), 'hF': (6, 0, 20, -6)}}
    p.update(leg_dirs(sk, 'fN', (98, 80, 176, 186)))
    p.update(leg_dirs(sk, 'fF', (102, 84, 174, 184)))
    return p


def morg_dead(sk, k):
    p = {'root': (6, 52 + 4 * k), 'body': 3 - 3 * k, 'chest': 2, 'hips': -2, 'neck!': -24 - 4 * k, 'head!': -34 - 4 * k,
         'settle': ['chest', 'body', 'hips', 'head', 'jaw'],
         'jaw': 14, 'ring1': 30 * k, 'ring2': 24 * k, 'ring3': 20 * k, 'cloth2': 20, 'cloth3': 20,
         'tail0': 50, 'tail1': 10, 'tail2': 6}
    p.update(leg_dirs(sk, 'fN', (12, 4, 4, 30)))
    p.update(leg_dirs(sk, 'fF', (24, 14, 10, 40)))
    p.update(leg_dirs(sk, 'hN', (162, 172, 176, 190)))
    p.update(leg_dirs(sk, 'hF', (150, 164, 170, 186)))
    return p


def morg_shoots(ch, anim, items):
    out = []
    for fi, nm in items:
        pose = anim['frames'][fi][1]
        x, y = ch.point(pose, nm, hoop_top(nm))
        out.append([fi, int(round(x)), int(round(y))])
    return out


def tail_smear(k):
    """motion arc of the tail sweep (high behind the rump -> low behind)"""
    if k == 0:
        cx, cy, r, a0, a1 = -96, -88, 74, 205, 150
    else:
        cx, cy, r, a0, a1 = -96, -86, 72, 178, 132
    pts_o, pts_i = [], []
    for i in range(7):
        a = math.radians(a0 + (a1 - a0) * i / 6)
        w = 1.0 + 3.0 * i / 6
        pts_o.append((cx + (r + w) * math.cos(a), cy + (r + w) * math.sin(a)))
        pts_i.append((cx + (r - w) * math.cos(a), cy + (r - w) * math.sin(a)))
    return [fxshape('poly', 'fur', 7.5, pts=pts_o + pts_i[::-1], bevel=1.5, group='fx', dim=0.15)]


def snap_shards(p):
    x, y = p
    out = []
    for i, (dx, dy, a) in enumerate([(-6, -12, 30), (8, -16, -20), (2, -24, 60)]):
        cx, cy = x + dx, y + dy
        pts = [(cx - 3, cy - 1.5), (cx + 3, cy - 2.5), (cx + 2, cy + 2), (cx - 2.5, cy + 1.5)]
        out.append(fxshape('poly', 'iron', 50, pts=pts, bevel=1.0, group='fx'))
    return out



# ================================================================== FX: Morg's flung harness debris
def build_debris():
    s = QuadSkel()
    s.bone('chunk', None, (0, 0), (6, 0))
    ch = Beast(s, mats_remnant(), OUTLINE)
    A = ch.add
    # a snapped piece of hoop: curved iron band with rivets, a dangling link, a torn wine rag
    band_pts = arch(0, 6, 9, 9, 200, 300, 4.2, 3.6, n=8)
    A('chunk', 'poly', 'iron', 10, pts=band_pts, bevel=1.4, group='band')
    for a in (220, 255, 285):
        r = math.radians(a)
        A('chunk', 'ellipse', 'rust', 10.5, c=(9 * math.cos(r), 6 + 9 * math.sin(r)), rx=0.7, ry=0.7, flat_shade=2,
          group='band', line=False)
    A('chunk', 'ellipse', 'iron', 9, c=(3.6, -0.6), rx=2.2, ry=1.6, rot=40, group='link')
    A('chunk', 'ellipse', 'dark', 9.1, c=(3.6, -0.6), rx=0.9, ry=0.5, rot=40, group='link', line=False)
    A('chunk', 'poly', 'wine', 8, pts=[(-5, -1), (-1, -2), (-2, 3), (-4, 2), (-5.5, 4)], bevel=1.0, group='rag')
    return ch


def debris_anims():
    return {'spin': dict(loop=True, frames=[(4, {'chunk': a, 'root': (0, -2)}) for a in (0, 90, 180, 270)]),
            'land': dict(loop=False, frames=[(60, {'chunk': 160, 'root': (0, -3)})])}


# ================================================================== CRAWLER (K-GAT-N06)
# ~41 px nose -> rump, back ~19 px, spines to ~25 px; long hooked forelimbs, short hind legs.
CRAWL_LEGS = {
    'fN': [(8.0, -13.6), (4.0, -8.0), (9.8, -3.0), (11.2, -1.4), (14.4, -0.4)],
    'hN': [(-12.0, -11.5), (-8.8, -7.0), (-12.8, -3.2), (-11.8, -1.3), (-9.4, -0.4)],
}
CRAWL_LEGS['fF'] = [(x - 2.6, y) for x, y in CRAWL_LEGS['fN']]
CRAWL_LEGS['hF'] = [(x + 2.2, y) for x, y in CRAWL_LEGS['hN']]
CRAWL_TAIL = [(-17.0, -12.5), (-20.5, -11.0), (-23.0, -8.6)]


def mats_crawler():
    m = mats_remnant()
    m['fur'] = M(['#17141a', '#2b2629', '#433b3c', '#5d5452', '#7a6f69', '#958a80'],
                 cut=[0.24, 0.42, 0.58, 0.75, 0.93], rim=0.22, amb=0.26)
    m['furd'] = M(['#131016', '#221d23', '#342d32', '#483f42', '#5f5555'], cut=[0.26, 0.45, 0.64, 0.86], rim=0.18, amb=0.24)
    m['stripe'] = M(['#4a4642', '#7a7468', '#a7a08f', '#c9c2ae'], cut=[0.3, 0.52, 0.8], amb=0.32)
    m['spine'] = M(['#0e0c12', '#1b1820', '#2c2833', '#46404c', '#625a66'], cut=[0.25, 0.45, 0.66, 0.9],
                   spec=0.3, shine=8, rim=0.35, amb=0.2)
    return m


def spine_row(A, bone, pts, z, h, lean, w=1.8, dim=0.0, g='spines'):
    """thorny plates along a back line: each a dark triangle leaning back"""
    for i, (x, y) in enumerate(pts):
        hh = h[i] if isinstance(h, (list, tuple)) else h
        A(bone, 'poly', 'spine', z + 0.01 * i, pts=[(x - w, y + 0.8), (x + w * 0.9, y + 0.6), (x - lean, y - hh)],
          bevel=1.0, group=g, dim=dim)


def build_crawler():
    s = QuadSkel()
    s.bone('body', None, (0, -12), (6, -12))
    s.bone('chest', 'body', (2, -12), (10, -12))
    s.bone('hips', 'body', (-2, -12), (-12, -12))
    s.bone('neck', 'chest', (9, -13), (13, -11.5))
    s.bone('head', 'neck', (13, -11.5), (22, -8.6))
    s.bone('jaw', 'head', (15, -9.0), (21, -7.6))
    s.bone('sp1', 'chest', (6, -18), (6, -24))
    s.bone('sp2', 'body', (-3, -18.5), (-3, -24))
    s.bone('sp3', 'hips', (-11, -16.5), (-11, -22))
    s.chain('tail', 'hips', CRAWL_TAIL)
    legs = CRAWL_LEGS
    for k, j in legs.items():
        s.leg(k, 'chest' if k[0] == 'f' else 'hips', j, +1 if k[0] == 'f' else -1)
    ch = Beast(s, mats_crawler(), OUTLINE)
    A = ch.add
    far = 0.26

    def leg_shapes(k, z, dim):
        j = legs[k]
        g = k
        if k[0] == 'f':
            A(k + '_up', 'ellipse', 'fur', z + 0.1, c=(j[0][0] - 0.6, j[0][1] + 1.8), rx=2.6, ry=3.4, rot=-30, group=g, dim=dim)
            A(k + '_up', 'capsule', 'fur', z, p0=j[0], p1=j[1], r0=2.0, r1=1.6, normal='tube', group=g, dim=dim)
            A(k + '_lo', 'capsule', 'fur', z, p0=j[1], p1=j[2], r0=1.6, r1=1.2, normal='tube', group=g, dim=dim)
            A(k + '_met', 'capsule', 'furd', z, p0=j[2], p1=j[3], r0=1.2, r1=1.2, group=g, dim=dim)
            fx, fy = j[3]
            A(k + '_ft', 'ellipse', 'furd', z + 0.1, c=(fx + 1.0, fy + 0.4), rx=2.0, ry=1.1, group=g, dim=dim)
            for i, (ox, oy) in enumerate([(1.4, -0.4), (2.2, 0.3), (2.6, 1.0)]):
                A(k + '_ft', 'poly', 'bone', z + 0.2 + i * 0.01,
                  pts=[(fx + ox, fy + oy - 0.6), (fx + ox + 2.4, fy + oy - 0.2), (fx + ox + 4.2, fy + oy + 1.2),
                       (fx + ox + 2.0, fy + oy + 0.5), (fx + ox, fy + oy + 0.5)], bevel=0.6, group=g + 'claw', dim=dim)
        else:
            A(k + '_up', 'ellipse', 'fur', z + 0.1, c=(j[0][0] + 1.2, j[0][1] + 2.2), rx=3.4, ry=3.8, rot=20, group=g, dim=dim)
            A(k + '_up', 'capsule', 'fur', z, p0=j[0], p1=j[1], r0=2.2, r1=1.6, normal='tube', group=g, dim=dim)
            A(k + '_lo', 'capsule', 'fur', z, p0=j[1], p1=j[2], r0=1.5, r1=1.1, normal='tube', group=g, dim=dim)
            A(k + '_met', 'capsule', 'furd', z, p0=j[2], p1=j[3], r0=1.1, r1=1.0, group=g, dim=dim)
            fx, fy = j[3]
            A(k + '_ft', 'ellipse', 'furd', z + 0.1, c=(fx + 1.2, fy + 0.5), rx=1.9, ry=1.0, group=g, dim=dim)
            A(k + '_ft', 'poly', 'bone', z + 0.2, pts=[(fx + 2.4, fy + 0.2), (fx + 4.0, fy + 0.8), (fx + 2.4, fy + 1.3)],
              bevel=0.5, group=g + 'claw', dim=dim)

    leg_shapes('fF', 5, far)
    leg_shapes('hF', 4, far)
    # spines: far-side row (dim) and the main crest
    spine_row(A, 'sp2', [(-6, -17.6), (-1, -18.2)], 6, 4.5, 2.4, dim=0.3, g='spinesfar')
    t = s.chains['tail']
    tube(A, t, CRAWL_TAIL, [2.2, 1.6, 0.8], 'fur', 8, group='tail')
    spine_row(A, t[0], [(-19.0, -12.6)], 8.5, 3.0, 2.0, w=1.2, g='tail')
    # torso: broad, low, flattened
    A('hips', 'ellipse', 'fur', 20, c=(-11.5, -11.6), rx=6.4, ry=5.4, group='torso')
    A('body', 'ellipse', 'fur', 19.8, c=(-3.0, -12.4), rx=10.0, ry=6.2, group='torso')
    A('chest', 'ellipse', 'fur', 20.2, c=(5.5, -12.8), rx=6.6, ry=6.0, group='torso')
    # shaggy belly fringe
    A('body', 'poly', 'furd', 20.4, pts=[(-14, -9.4), (-10, -6.0), (-8, -7.4), (-5, -5.2), (-3, -6.8), (0, -5.0), (2, -6.6),
                                         (5, -5.4), (7, -7.6), (4, -9.0), (-6, -9.0)], bevel=1.2, group='torso')
    # pale side stripe (badger) along the flank
    A('body', 'capsule', 'stripe', 20.6, p0=(9, -15.6), p1=(-8, -16.2), r0=0.7, r1=0.4, flat_shade=1, group='torso', line=False)
    # main crest of spine plates
    spine_row(A, 'sp1', [(2.0, -17.4), (5.0, -17.8), (8.0, -17.0)], 22, [5.0, 5.6, 4.4], 2.8)
    spine_row(A, 'sp2', [(-8.0, -17.6), (-4.6, -18.2), (-1.2, -18.4)], 22.1, [5.4, 6.2, 5.8], 3.0)
    spine_row(A, 'sp3', [(-15.0, -15.8), (-12.0, -16.6)], 22.2, [4.0, 4.8], 2.6)
    # near legs
    leg_shapes('hN', 30, 0)
    leg_shapes('fN', 31, 0)
    # head: wedge badger skull, pale blaze, dark mask, narrow pale eye
    A('neck', 'capsule', 'fur', 24, p0=(8, -13.2), p1=(13, -11.6), r0=4.2, r1=3.6, group='neck')
    A('jaw', 'capsule', 'furd', 33, p0=(15, -8.8), p1=(20.6, -7.6), r0=1.3, r1=0.8, group='head')
    A('jaw', 'poly', 'bone', 33.2, pts=[(19.0, -8.8), (19.6, -7.0), (20.2, -8.6)], bevel=0.5, group='head', line=False)
    A('head', 'ellipse', 'furd', 34, c=(14.8, -11.6), rx=4.6, ry=3.8, group='head')
    A('head', 'capsule', 'furd', 34, p0=(16, -11.2), p1=(21.8, -9.0), r0=2.4, r1=1.3, group='head')
    A('head', 'capsule', 'stripe', 34.5, p0=(11.0, -14.6), p1=(21.4, -9.8), r0=1.1, r1=0.6, group='head', line=False)
    A('head', 'capsule', 'stripe', 34.4, p0=(12.0, -12.4), p1=(15.6, -9.6), r0=0.9, r1=0.6, group='head', line=False)
    A('head', 'poly', 'furd', 33.8, pts=[(11.6, -14.4), (12.4, -16.6), (13.8, -14.8)], bevel=0.8, group='head')
    A('head', 'capsule', 'dark', 34.7, p0=(15.2, -12.4), p1=(17.6, -11.6), r0=0.55, group='head', line=False)
    A('head', 'capsule', 'eye', 34.8, p0=(16.0, -12.3), p1=(17.4, -11.9), r0=0.55, group='eyeglint', line=False)
    A('head', 'ellipse', 'dark', 34.6, c=(21.8, -9.2), rx=0.8, ry=0.7, group='head', line=False)
    return ch



def crawl_fan(k):
    """the 굴뚝 등판 fan: spine shadows slammed out behind the rump"""
    cx, cy = -14.0, -15.0
    out = []
    angs = [(196, 15), (214, 19), (232, 21), (250, 19), (268, 15)] if k == 0 else \
           [(186, 17), (204, 22), (222, 25), (240, 23), (258, 19), (276, 14)]
    for a, L in angs:
        r = math.radians(a)
        ux, uy = math.cos(r), math.sin(r)
        px, py = -uy, ux
        out.append(fxshape('poly', 'spine', 26, pts=[(cx + px * 1.8 + ux * 3, cy + py * 1.8 + uy * 3),
                                                     (cx + ux * L, cy + uy * L),
                                                     (cx - px * 1.8 + ux * 3, cy - py * 1.8 + uy * 3)],
                           bevel=1.0, group='fx'))
    # loose quills flung out in a low fan behind (2.6 m reach): two rings of needles
    for a, r in ([(158, 26), (170, 30), (182, 33), (194, 30), (206, 27)] if k == 0 else
                 [(160, 36), (171, 42), (182, 43), (193, 42), (204, 38), (214, 33)]):
        t = math.radians(a)
        ux, uy = math.cos(t), math.sin(t)
        px, py = -uy, ux
        bx, by = cx + ux * r, cy + uy * r
        out.append(fxshape('poly', 'spine', 26.5, pts=[(bx + px * 0.9, by + py * 0.9), (bx + ux * 7, by + uy * 7),
                                                       (bx - px * 0.9, by - py * 0.9)], group='fx'))
    return out


def crawler_anims():
    A = {}
    stand = {'ik': {k: (0, 0) for k in ('fN', 'fF', 'hN', 'hF')}}
    S = lambda **kw: merge(stand, kw)
    A['idle'] = dict(loop=True, frames=[
        (12, S(root=(0, 0.3), neck=4, head=4)),
        (12, S(root=(0, 0.7), neck=5, head=6, jaw=6, sp1=-3, sp2=-3, scale={'body': (1, 1.04), 'chest': (1, 1.03)})),
        (12, S(root=(0, 0.9), neck=6, head=2, jaw=2, sp1=-4, sp2=-4, sp3=-3, scale={'body': (1, 1.05), 'chest': (1, 1.04)})),
        (12, S(root=(0, 0.5), neck=5, head=5, sp1=-1, sp2=-1, scale={'body': (1, 1.02)})),
    ])
    T, v = 32, 0.8     # matches enemies.js crawler walk 0.8
    fr = []
    for i in range(8):
        u = i / 8
        ik = {leg: gait(u, ph, v * 0.65 * T, 2.6 if leg[0] == 'f' else 1.8, 0.65, 64 if leg[0] == 'f' else 30,
                        droop=30 if leg[0] == 'f' else 14)
              for leg, ph in {'hN': 0.0, 'fN': 0.75, 'hF': 0.5, 'fF': 0.25}.items()}
        fr.append((4, {'ik': ik, 'root': (0, 0.5 + 0.5 * math.cos(4 * math.pi * u)), 'body': 1.5 * math.sin(2 * math.pi * u),
                       'neck': 4 + 3 * math.sin(4 * math.pi * u), 'head': 3, 'sp1': 3 * math.sin(2 * math.pi * u),
                       'sp2': -3 * math.sin(2 * math.pi * u + 1), 'tail0': 6 * math.sin(2 * math.pi * u)}))
    A['walk'] = dict(loop=True, vel=(v, 0), frames=fr)
    # ---- 암거 갈퀴 pounce: windup 66 (crouch, spines spread) / active 11 (leap + diagonal claw) / recovery 42
    spread = {'sp1': (1, 1.25), 'sp2': (1, 1.3), 'sp3': (1, 1.25)}
    claws = ['fN_ft', 'fN_met', 'fF_ft', 'fF_met', 'fNclaw', 'fFclaw']
    A['pounce'] = dict(loop=False, hit=(2, 4), hitparts=claws, frames=[
        (30, {'root': (0, 2.6), 'body': 4, 'neck': 10, 'head': 2, 'jaw': 4, 'sp1': -6, 'sp2': -8, 'sp3': -10,
              'scale': spread, 'ik': {'fN': (1, 0), 'fF': (0, 0), 'hN': (1.5, 0), 'hF': (1.5, 0)}}),
        (36, {'root': (-1.5, 3.6), 'body': 6, 'neck': 14, 'head': -4, 'jaw': 12, 'sp1': -10, 'sp2': -12, 'sp3': -14,
              'scale': spread, 'tail0': 10,
              'ik': {'fN': (-1.5, -3.4, 70, 50), 'fF': (0, 0), 'hN': (3.5, 0), 'hF': (3.0, 0)}}),
        (5, {'root': (2, -4), 'body': -14, 'chest': -4, 'neck': -4, 'head': -6, 'jaw': 16, 'sp1': -18, 'sp2': -20, 'sp3': -22,
             'tail0': -16, 'ik': {'fN': (13, -11, -70, -50), 'fF': (11, -9, -60, -40), 'hN': (-6, -1, 40, 20), 'hF': (-5, -1, 40, 20)}}),
        (6, {'root': (4, -1.5), 'body': 10, 'chest': 4, 'neck': 14, 'head': 4, 'jaw': 10, 'sp1': -10, 'sp2': -12, 'sp3': -14,
             'tail0': 14, 'ik': {'fN': (15, -1.5, 20, 50), 'fF': (13, -3, 10, 40), 'hN': (-5, -2, 40, 20), 'hF': (-4, -1, 40, 20)}}),
        # still airborne (the game's hop lands ~24 ticks after the first active tick): claws reach down
        (13, {'root': (4, -1), 'body': 4, 'chest': 2, 'neck': 10, 'head': 2, 'jaw': 12, 'sp1': -10, 'sp2': -12, 'sp3': -14,
              'tail0': 20, 'ik': {'fN': (14, 1.5, 10, 40), 'fF': (12, 0.5, 0, 30), 'hN': (-4, -2, 40, 20), 'hF': (-3, -1.5, 40, 20)}}),
        (19, {'root': (4, 2.4), 'body': 8, 'chest': 3, 'neck': 14, 'head': 6, 'jaw': 6, 'sp1': -4, 'sp2': -6, 'sp3': -6,
              'ik': {'fN': (14, 0, 30, 24), 'fF': (12, 0, 24, 20), 'hN': (1, 0), 'hF': (2, 0)}}),
        (10, S(root=(1, 1), neck=6, head=4, ik={'fN': (5, -1.6, 40, 20), 'fF': (4, 0), 'hN': (1, 0), 'hF': (1, 0)})),
    ])
    # ---- 굴뚝 등판 spines: windup 54 (spines rise + lean back, long exhale) / active 11 (fan slam behind) / rec 60
    tall = lambda k: {'sp1': (1, 1 + 0.25 * k), 'sp2': (1, 1 + 0.32 * k), 'sp3': (1, 1 + 0.3 * k)}
    A['spines'] = dict(loop=False, hit=(3, 5), hitparts=['sp2', 'sp3', 'fx', 'tail0'], frames=[
        (16, S(root=(0, 1), neck=10, head=6, jaw=8, sp1=-10, sp2=-14, sp3=-18, scale=tall(0.6))),
        (20, S(root=(0.5, 1.6), body=3, neck=14, head=8, jaw=14, sp1=-22, sp2=-28, sp3=-34, scale=tall(1.0), tail0=10)),
        (18, S(root=(1, 2.0), body=4, neck=16, head=10, jaw=16, sp1=-26, sp2=-32, sp3=-40, scale=tall(1.0), tail0=14,
               ik={'fN': (1.5, 0), 'fF': (1, 0), 'hN': (2, 0), 'hF': (2, 0)})),
        (5, {'root': (1.5, 0.5), 'body': 9, 'hips': 10, 'neck': 18, 'head': 6, 'jaw': 6, 'sp1': -40, 'sp2': -54, 'sp3': -66,
             'tail0': 30, 'scale': tall(1.1), 'fx': crawl_fan(0),
             'ik': {'fN': (1.5, 0), 'fF': (1, 0), 'hN': (-1, -1.4, 30, 20), 'hF': (-1, -0.8, 30, 20)}}),
        (6, {'root': (1.5, 0.8), 'body': 8, 'hips': 8, 'neck': 18, 'head': 6, 'jaw': 4, 'sp1': -44, 'sp2': -60, 'sp3': -72,
             'tail0': 34, 'scale': tall(1.15), 'fx': crawl_fan(1),
             'ik': {'fN': (1.5, 0), 'fF': (1, 0), 'hN': (-1, 0), 'hF': (-1, 0)}}),
        (20, S(root=(1, 1.4), body=5, hips=4, neck=14, head=6, jaw=6, sp1=-24, sp2=-30, sp3=-36, scale=tall(0.6), tail0=14)),
        (20, S(root=(0.5, 1.0), body=2, neck=10, head=5, jaw=4, sp1=-10, sp2=-12, sp3=-14, scale=tall(0.3))),
        (20, S(root=(0, 0.5), neck=5, head=4)),
    ])
    A['hurt'] = dict(loop=False, vel=(-1.0, 0), frames=[
        (4, S(root=(-1.2, 0.4), body=-6, neck=-12, head=-8, jaw=12, sp1=-12, sp2=-10, sp3=-8,
              ik={'fN': (-1, -1.6, 40, 20), 'fF': (0, 0), 'hN': (-1, 0), 'hF': (0, 0)})),
        (10, S(root=(-0.6, 0.6), body=-2, neck=0, head=0, jaw=6, sp1=-4, sp2=-4)),
    ])
    flat = {'root': (0, 4.6), 'body': 2, 'neck': 18, 'head': 10, 'jaw': 10, 'sp1': 14, 'sp2': 16, 'sp3': 18,
            'scale': {'sp1': (1, 0.8), 'sp2': (1, 0.8), 'sp3': (1, 0.8)}, 'tail0': -10,
            'ik': {'fN': (3, 0, -30, -20), 'fF': (2, 0, -30, -20), 'hN': (-2, 0, 40, -20), 'hF': (-1, 0, 40, -20)}}
    A['stagger'] = dict(loop=True, frames=[
        (32, flat),
        (32, merge(flat, {'root': (0, 5.0), 'neck': 24, 'head': 16, 'jaw': 14})),
        (32, merge(flat, {'root': (0, 4.4), 'neck': 14, 'head': 4, 'jaw': 6, 'scale': {'head': (0.85, 1)}})),
    ])
    sk = build_crawler().skel
    dead = {'root': (0, 8.4), 'body': -3, 'neck': 22, 'head': 14, 'jaw': 14, 'sp1': 24, 'sp2': 28, 'sp3': 30, 'tail0': -20,
            'scale': {'sp1': (1, 0.7), 'sp2': (1, 0.7), 'sp3': (1, 0.7)}, 'hide': ('eyeglint',),
            'settle': ['body', 'chest', 'hips', 'head', 'jaw']}
    dead.update(leg_dirs(sk, 'fN', (10, 0, 10, 30)))
    dead.update(leg_dirs(sk, 'fF', (24, 10, 20, 40)))
    dead.update(leg_dirs(sk, 'hN', (168, 176, 180, 190)))
    dead.update(leg_dirs(sk, 'hF', (156, 166, 170, 180)))
    A['death'] = dict(loop=False, frames=[
        (8, S(root=(-1, 0), body=-8, neck=-16, head=-12, jaw=18, sp1=-20, sp2=-24, sp3=-28,
              ik={'fN': (1, -2.2, 40, 20), 'fF': (0, 0), 'hN': (0, 0), 'hF': (0, 0)})),
        (10, merge(flat, {'root': (0, 5.4), 'neck': 24, 'head': 14})),
        (12, merge(dead, {'hide': ()})),
        (60, dead),
    ])
    for a in A.values():
        a['chains'] = [(['tail0', 'tail1'], 0.35, 0.04, 0.35)]
    return A



# ================================================================== TARGET (K-PAL-N03) — clockwork training dummy
# 1.3 m = 33 px.  Seen front-on: A-frame wooden stand, copper drum with a clock dial, two folding
# wooden arms with padded ends (right = near arm, left = far arm), brass wind-up key, pendulum weight.
def mats_target():
    return {
        'wood': M(['#1d130e', '#36251a', '#553b29', '#74553b', '#8f6f4f'], cut=[0.26, 0.45, 0.64, 0.86], rim=0.15, amb=0.27),
        'copper': M(['#22140f', '#44281c', '#68412c', '#87593c', '#a37554', '#bf9677'],
                    cut=[0.22, 0.4, 0.57, 0.74, 0.92], spec=0.45, shine=10, rim=0.3, amb=0.22),
        'brass': M(['#2c2114', '#574425', '#826b3b', '#a99257', '#c8b47c'], cut=[0.25, 0.45, 0.68, 0.9], spec=0.5, shine=8,
                   rim=0.2, amb=0.25),
        'iron': M(['#141218', '#2a272e', '#45414a', '#67626a', '#8f8a8c'], cut=[0.22, 0.42, 0.62, 0.85], spec=0.4, amb=0.2),
        'pad': M(['#3f3a33', '#6f685c', '#9d9585', '#c4bca8', '#ddd6c2'], cut=[0.24, 0.44, 0.66, 0.88], rim=0.2, amb=0.3),
        'dial': M(['#8f8670', '#b9b097', '#d6cfb8'], cut=[0.4, 0.75], amb=0.55),
        'cloth': M(['#7d776b', '#b7b0a0', '#e2dccb'], cut=[0.4, 0.72], amb=0.4),
        'dark': M(['#0b0910', '#0b0910'], cut=[2]),
        'spring': M(['#2a272e', '#67626a', '#a9a4a2'], cut=[0.4, 0.75], spec=0.5, amb=0.3),
    }


def build_target():
    s = QuadSkel()
    s.bone('base', None, (0, -8), (0, -16))
    s.bone('pend', 'base', (0, -15), (0, -6))
    s.bone('key', 'base', (7.5, -10), (11, -10))
    s.bone('drum', 'base', (0, -16), (0, -30))
    s.bone('hand', 'drum', (0, -23), (0, -27))
    for side, sx in (('R', 1), ('L', -1)):
        s.bone('arm' + side, 'drum', (sx * 7.4, -26.5), (sx * 13.5, -24))
        s.bone('fore' + side, 'arm' + side, (sx * 13.5, -24), (sx * 19.5, -26))
        s.bone('rod' + side, 'fore' + side, (sx * 19.5, -26), (sx * 23, -26))
    ch = Beast(s, mats_target(), OUTLINE)
    A = ch.add
    # A-frame stand: two legs, cross bar, plinth with iron corners
    A('base', 'poly', 'wood', 10, pts=[(-11.5, -2.4), (11.5, -2.4), (11.0, 0), (-11.0, 0)], bevel=1.2, group='plinth')
    A('base', 'poly', 'wood', 10.2, pts=[(-12.4, -4.6), (12.4, -4.6), (12.0, -2.2), (-12.0, -2.2)], bevel=1.2, group='plinth')
    for x in (-10.6, 10.6):
        A('base', 'poly', 'iron', 10.5, pts=[(x - 1.4, -4.8), (x + 1.4, -4.8), (x + 1.4, -0.2), (x - 1.4, -0.2)], bevel=0.8,
          group='plinthiron')
    A('base', 'poly', 'wood', 12, pts=[(-9.6, -4.4), (-6.6, -4.4), (-2.4, -16.4), (-4.6, -16.4)], bevel=1.4, group='legL')
    A('base', 'poly', 'wood', 12, pts=[(6.6, -4.4), (9.6, -4.4), (4.6, -16.4), (2.4, -16.4)], bevel=1.4, group='legR')
    A('base', 'poly', 'wood', 11, pts=[(-6.4, -9.6), (6.4, -9.6), (6.0, -8.2), (-6.0, -8.2)], bevel=0.8, group='bar')
    A('base', 'poly', 'dark', 9, pts=[(-6.6, -4.4), (6.6, -4.4), (2.4, -16.0), (-2.4, -16.0)], group='gap')
    # pendulum weight on a chain inside the frame
    A('pend', 'capsule', 'iron', 9.5, p0=(0, -15), p1=(0, -9.5), r0=0.45, group='pend', line=False)
    A('pend', 'poly', 'iron', 9.6, pts=[(-1.8, -9.6), (1.8, -9.6), (2.0, -5.4), (-2.0, -5.4)], bevel=0.8, group='pend')
    # wind-up key (brass bow + stem) on the right leg
    A('key', 'capsule', 'brass', 13, p0=(7.5, -10), p1=(10.6, -10), r0=0.6, group='key')
    A('key', 'ellipse', 'brass', 13.2, c=(12.0, -11.0), rx=1.5, ry=1.5, group='key')
    A('key', 'ellipse', 'brass', 13.2, c=(12.0, -8.8), rx=1.5, ry=1.5, group='key')
    A('key', 'ellipse', 'dark', 13.3, c=(12.0, -11.0), rx=0.5, ry=0.5, group='key', line=False)
    # copper drum, rims, cap, dial
    A('drum', 'poly', 'copper', 20, pts=[(-7.4, -29.6), (7.4, -29.6), (7.8, -17.2), (-7.8, -17.2)], bevel=2.6, normal='cylx',
      span=((-7.8, 0), (7.8, 0)), group='drum')
    A('drum', 'capsule', 'brass', 20.4, p0=(-7.8, -17.4), p1=(7.8, -17.4), r0=0.8, group='rim')
    A('drum', 'capsule', 'brass', 20.4, p0=(-7.4, -29.4), p1=(7.4, -29.4), r0=0.8, group='rim')
    A('drum', 'poly', 'copper', 19.8, pts=[(-4.4, -33.2), (4.4, -33.2), (5.6, -30.2), (-5.6, -30.2)], bevel=1.2, group='cap')
    A('drum', 'capsule', 'brass', 19.9, p0=(-3.4, -33.4), p1=(3.4, -33.4), r0=0.6, group='cap')
    A('drum', 'ellipse', 'brass', 21, c=(0, -23.2), rx=5.4, ry=5.0, group='dialrim')
    A('drum', 'ellipse', 'dial', 21.2, c=(0, -23.2), rx=4.4, ry=4.0, group='dial')
    for i in range(12):
        a = math.radians(i * 30)
        A('drum', 'ellipse', 'dark', 21.3, c=(3.4 * math.sin(a), -23.2 - 3.1 * math.cos(a)), rx=0.32, ry=0.32,
          group='dial', line=False)
    A('hand', 'capsule', 'dark', 21.5, p0=(0, -23.2), p1=(0, -26.2), r0=0.4, group='dial', line=False)
    A('drum', 'capsule', 'dark', 21.4, p0=(0, -23.2), p1=(2.0, -22.4), r0=0.4, group='dial', line=False)
    # front lock (exposed after two swings) — iron latch under the dial
    A('drum', 'poly', 'iron', 21.1, pts=[(-1.6, -18.8), (1.6, -18.8), (1.4, -16.6), (-1.4, -16.6)], bevel=0.6, group='lock')
    # four gradation lamps on the lower rim: they light one by one before the low thrust
    for n, x in enumerate((-5.6, -3.2, 3.2, 5.6)):
        A('drum', 'ellipse', 'dial', 20.7, c=(x, -17.4), rx=0.8, ry=0.7, group='lamp%d' % n, line=False)
    # low telescoping thrust rod sliding through the A-frame at knee height (rest position)
    A('base', 'capsule', 'wood', 11.5, p0=(-5.0, -11.5), p1=(5.0, -11.5), r0=0.95, group='low')
    A('base', 'ellipse', 'iron', 11.55, c=(-5.2, -11.5), rx=1.0, ry=1.1, group='low')
    A('base', 'ellipse', 'pad', 11.6, c=(6.6, -11.5), rx=1.7, ry=1.9, group='low')
    # arms: brass shoulder hub, wooden upper + forearm, padded fist, telescoping rod (hidden inside the fist)
    for side, sx, z, dim in (('L', -1, 15, 0.22), ('R', 1, 30, 0.0)):
        A('arm' + side, 'ellipse', 'brass', z + 0.6, c=(sx * 7.6, -26.5), rx=2.2, ry=2.2, group='arm' + side, dim=dim)
        A('arm' + side, 'capsule', 'pad', z, p0=(sx * 8.4, -26.2), p1=(sx * 13.5, -24.2), r0=2.3, r1=2.1, normal='tube',
          group='arm' + side, dim=dim)
        A('arm' + side, 'capsule', 'brass', z + 0.3, p0=(sx * 11.0, -27.6), p1=(sx * 11.4, -22.8), r0=0.55,
          group='arm' + side, dim=dim, line=False)
        A('fore' + side, 'ellipse', 'brass', z + 0.7, c=(sx * 13.5, -24.2), rx=1.6, ry=1.6, group='arm' + side, dim=dim)
        A('fore' + side, 'capsule', 'pad', z + 0.1, p0=(sx * 14.2, -24.4), p1=(sx * 18.0, -25.6), r0=2.0, r1=2.0,
          normal='tube', group='arm' + side, dim=dim)
        A('rod' + side, 'capsule', 'wood', z - 0.5, p0=(sx * 19.0, -26.0), p1=(sx * 23.0, -26.0), r0=0.9,
          group='rod' + side, dim=dim)
        A('fore' + side, 'ellipse', 'pad', z + 0.4, c=(sx * 20.0, -25.8), rx=3.0, ry=3.2, group='fist' + side, dim=dim)
        A('fore' + side, 'capsule', 'pad', z + 0.5, p0=(sx * 18.6, -28.2), p1=(sx * 21.4, -23.4), r0=0.35, flat_shade=1,
          group='fist' + side, dim=dim, line=False)
    return ch


def target_cloth(side_x, y, k):
    """white training cloth unfurled at the stick end (spin telegraph)"""
    out = []
    for sx in (1, -1):
        x = sx * side_x
        pts = [(x, y - 1.2), (x + sx * 4.0 * k, y - 2.4), (x + sx * 6.2 * k, y - 0.4), (x + sx * 4.4 * k, y + 1.2),
               (x + sx * 6.0 * k, y + 2.8), (x, y + 1.6)]
        out.append(fxshape('poly', 'cloth', 31 if sx > 0 else 14, pts=pts, bevel=1.0, group='fx', dim=0 if sx > 0 else 0.2))
    return out


def target_smear(y, r, k):
    """motion arcs of the spinning arms (waist height)"""
    out = []
    for sx in (1, -1):
        pts_o, pts_i = [], []
        for i in range(6):
            a = math.radians(-60 + 120 * i / 5)
            pts_o.append((sx * r * math.cos(a), y + 3.0 * math.sin(a) * k - 0.8))
            pts_i.append((sx * (r - 3) * math.cos(a), y + 2.0 * math.sin(a) * k + 0.8))
        out.append(fxshape('poly', 'pad', 29 if sx > 0 else 13, pts=pts_o + pts_i[::-1], bevel=1.0, group='fx', dim=0.25))
    return out


def target_springs(t):
    out = []
    for (x, y, rot) in ([(-8, -14, 30), (9, -20, -40), (2, -30, 10)] if t else [(-6, -6, 40), (10, -4, -30), (3, -3, 0)]):
        for i in range(4):
            a = math.radians(rot)
            cx, cy = x + i * 1.3 * math.cos(a), y + i * 1.3 * math.sin(a)
            out.append(fxshape('ellipse', 'spring', 40 + i * 0.01, c=(cx, cy), rx=0.9, ry=1.6, rot=rot, group='fx%d%d' % (x, i)))
    return out


def low_rod(xb, xf, y=-11.5):
    """the knee-height thrust rod as world-space shapes (back cap at xb, padded tip at xf)"""
    return [fxshape('capsule', 'wood', 11.5, p0=(xb, y), p1=(xf, y), r0=0.95, group='fx'),
            fxshape('ellipse', 'iron', 11.55, c=(xb, y), rx=1.0, ry=1.1, group='fx'),
            fxshape('capsule', 'brass', 11.56, p0=(xf - 1.4, y - 1.2), p1=(xf - 1.4, y + 1.2), r0=0.5, group='fx'),
            fxshape('ellipse', 'pad', 11.6, c=(xf + 0.6, y), rx=1.8, ry=2.0, group='fx')]


def target_anims():
    A = {}
    arms = lambda u, f: {'armR': u, 'foreR': f, 'armL': -u, 'foreL': -f}
    rods = lambda k: {'scale': {'rodR': (k, 1), 'rodL': (k, 1)}}
    A['idle'] = dict(loop=True, frames=[(15, merge(arms(0, 0), {'hand': 30 * i, 'pend': (6, -4, -6, 4)[i],
                                                                 'root': (0, (0, 0.3, 0, 0.3)[i])})) for i in range(4)])
    A['walk'] = dict(alias='idle', loop=True)
    # ---- 회전 훈련봉 spin: windup 60 (three winding clicks of the key, then the training sticks
    # telescope out to full reach and the white cloths unfurl) / active 11 (arms whirl at waist height)
    # / recovery 42 (sticks droop and retract).  Sticks reach x = +-56, cloth/smear to +-62.
    ext = merge(arms(14, -14), rods(10.4))
    tip = 55.0
    A['spin'] = dict(loop=False, hit=(4, 6), hitparts=['armR', 'foreR', 'rodR', 'armL', 'foreL', 'rodL', 'fx'], frames=[
        (14, merge(arms(-6, 10), {'key': 120, 'hand': 30, 'pend': 8})),
        (14, merge(arms(-10, 14), {'key': 240, 'hand': 60, 'pend': -8, 'root': (0, 0.4)})),
        (14, merge(arms(-14, 18), {'key': 360, 'hand': 90, 'pend': 8})),
        (18, merge(ext, {'key': 360, 'hand': 120, 'pend': -4, 'fx': target_cloth(tip, -24.6, 1.0)})),
        (5, merge(ext, {'scale': {'drum': (0.8, 1), 'rodR': (10.4, 1), 'rodL': (10.4, 1)}, 'hand': 200,
                        'fx': target_smear(-25.0, 60.0, 1) + target_cloth(tip, -24.6, 0.7)})),
        (6, merge(arms(18, -18), {'scale': {'drum': (0.65, 1), 'rodR': (4.0, 1), 'rodL': (4.0, 1)},
                                  'hand': 290, 'fx': target_smear(-24.0, 60.0, -1)})),
        (14, merge(arms(20, -10), rods(10.4), {'hand': 330, 'pend': 10})),
        (14, merge(arms(28, 10), rods(5.0), {'hand': 330, 'pend': -8})),
        (14, merge(arms(36, 40), {'hand': 330, 'pend': 4, 'root': (0, 0.4)})),
    ])
    # ---- 낮은 왕복봉 sweep: windup 66 (the lower lamps light one by one while the knee-height rod is
    # cocked back out of the stand's rear) / active 11 (rod shoots forward to x = 66) / recovery 42
    # (rod stays out, then slides home).
    brace = lambda u: merge(arms(-8 - u, 12 + u), {'hide': ('low',)})
    A['sweep'] = dict(loop=False, hit=(4, 6), hitparts=['fx'], frames=[
        (16, merge(brace(0), {'lit': 1, 'base': -1, 'hand': 30, 'fx': low_rod(-14, 4)})),
        (16, merge(brace(4), {'lit': 2, 'base': -2, 'hand': 60, 'fx': low_rod(-20, 0)})),
        (16, merge(brace(8), {'lit': 3, 'base': -2, 'hand': 90, 'fx': low_rod(-24, -2), 'pend': -6})),
        (18, merge(brace(10), {'lit': 4, 'base': -3, 'hand': 120, 'fx': low_rod(-26, -3), 'pend': -8})),
        (5, merge(arms(10, -12), {'lit': 4, 'hide': ('low',), 'base': 2, 'hand': 150, 'fx': low_rod(-2, 46), 'pend': 10})),
        (6, merge(arms(14, -16), {'lit': 4, 'hide': ('low',), 'base': 3, 'hand': 150, 'fx': low_rod(6, 66), 'pend': 12})),
        (14, merge(arms(10, -8), {'lit': 2, 'hide': ('low',), 'base': 2, 'hand': 150, 'fx': low_rod(4, 62), 'pend': 4})),
        (14, merge(arms(4, 0), {'lit': 0, 'hide': ('low',), 'base': 1, 'hand': 150, 'fx': low_rod(-2, 30)})),
        (14, merge(arms(0, 0), {'lit': 0, 'hide': ('low',), 'base': 0, 'hand': 150, 'fx': low_rod(-5, 6)})),
    ])
    A['hurt'] = dict(loop=False, frames=[
        (4, merge(arms(-16, 20), {'base': -8, 'pend': 16, 'hand': 45})),
        (10, merge(arms(-6, 8), {'base': 4, 'pend': -10, 'hand': 45})),
    ])
    A['stagger'] = dict(loop=True, frames=[
        (24, merge(arms(50, 30), {'base': -6, 'drum': -6, 'hand': 0, 'pend': 12, 'key': 40})),
        (24, merge(arms(56, 36), {'base': 5, 'drum': 4, 'hand': 120, 'pend': -12, 'key': 80, 'scale': {'drum': (0.85, 1)}})),
        (24, merge(arms(48, 26), {'base': -3, 'drum': -2, 'hand': 240, 'pend': 8, 'key': 120})),
        (24, merge(arms(54, 34), {'base': 6, 'drum': 6, 'hand': 330, 'pend': -10, 'key': 160, 'scale': {'drum': (0.85, 1)}})),
    ])
    allp = ['base', 'drum', 'armR', 'foreR', 'armL', 'foreL', 'key', 'pend', 'hand', 'rodR', 'rodL']
    A['death'] = dict(loop=False, frames=[
        (8, merge(arms(-30, 40), {'base': -6, 'hand': 200, 'pend': 30, 'key': 200, 'fx': target_springs(1)})),
        (10, merge(arms(40, 50), {'base': 30, 'drum': 6, 'hand': 260, 'pend': -20, 'key': 260,
                                  'fx': target_springs(1), 'settle': allp})),
        (12, merge(arms(80, 40), {'base': 66, 'drum': 10, 'hand': 300, 'pend': -50, 'key': 300, 'settle': allp})),
        (60, merge(arms(96, 20), {'base': 88, 'drum': 4, 'hand': 300, 'pend': -80, 'key': 300,
                                  'fx': target_springs(0), 'settle': allp})),
    ])
    for a in A.values():
        for _, p in a.get('frames', ()):
            lit = p.pop('lit', 0)
            p['hide'] = tuple(p.get('hide', ())) + tuple('lamp%d' % n for n in range(lit, 4))
    return A
