# Knight animation set (heroes Erne/Sein, demon Erne).  Frames are explicit key poses with
# durations in 60 Hz ticks, so the JS simulation can share the exact timing (exported JSON).
# Pose keys: bone deltas in degrees (+ = clockwise on screen), 'bone!' absolute rotation,
# 'root': (dx, dy) body offset, 'z': {group: z offset}.  Cape/tabard are filled in by simulate().
#
# Forms: 'long' (직검, hand-keyed), 'great' (대검, two-handed: the far hand is put on the grip by
# arm IK) and 'rapier' (세검, fencing guard).  Great/rapier attacks and the story poses are keyed
# with KP(): the hand is placed in polar coords around the shoulder (hf/hb = (deg, px); 0 = forward,
# 90 = down) and the arm angles are solved, grounded poses are snapped onto the floor (feet y = 0).
import math
from humanoid import J

# ---------------------------------------------------------------- weapon geometry (humanoid.weapon_shapes)
HC = {'F': (2.1, -19.6), 'B': (-0.9, -19.8)}                                  # hand centres, rest figure
BLADE = {'long': (3.4, 25.4), 'great': (4.0, 33.5), 'rapier': (3.0, 27.6)}    # blade base / tip from the hand
GRIP2 = {'long': -1.6, 'great': -3.6, 'rapier': -1.2}                         # second hand on the grip
_CACHE = {}


# ---------------------------------------------------------------- base stances
def guard(w):
    if w == 'great':     # two-handed middle guard, blade raised forward, low wide stance
        if 'g_great' not in _CACHE:
            _CACHE['g_great'] = KP({'torso': 4, 'head': -2, 'legF': -18, 'shinF': 8, 'legB': 20, 'shinB': 12, 'footB': -8},
                                   hf=(58, 10.6), w=-54, grip=GRIP2['great'], gnd=True)
        return dict(_CACHE['g_great'])
    if w == 'rapier':    # en garde: sword arm extended, point forward, off hand raised behind
        if 'g_rapier' not in _CACHE:
            _CACHE['g_rapier'] = KP({'torso': 1, 'head': -2, 'legF': -22, 'shinF': 10, 'legB': 24, 'shinB': 10, 'footB': -8},
                                    hf=(16, 12.4), w=-9, hb=(-142, 12.2), eB='down', gnd=True)
        return dict(_CACHE['g_rapier'])
    return {'armF': -28, 'foreF': -48, 'armB': 12, 'foreB': -20, 'weapon!': -28, 'torso': 3,
            'legF': -12, 'shinF': 5, 'legB': 15, 'shinB': 7, 'footB': -6, 'root': (0, 0.4)}


def P(base, **kw):
    p = dict(base)
    for k, v in kw.items():
        p[k.replace('_', '!') if k.endswith('_') else k] = v
    return p


def mirror_legs(p):
    q = dict(p)
    for a, b in (('legF', 'legB'), ('shinF', 'shinB'), ('footF', 'footB')):
        q[a], q[b] = p.get(b, 0), p.get(a, 0)
    for a, b in (('armF', 'armB'),):
        pass
    return q


# ---------------------------------------------------------------- pose helpers (IK, grounding, blade)
def _sk():
    if 'sk' not in _CACHE:
        from humanoid import skeleton
        _CACHE['sk'] = skeleton()
    return _CACHE['sk']


def _wrap(a):
    a = (a + 180.0) % 360.0 - 180.0
    return a


def bone_pt(pose, bone, pt):
    """posed world position of a rest-figure point carried by bone"""
    from rig import apply
    return apply(_sk().solve(pose)[bone][0], pt)


def shoulder(pose, side='F'):
    return bone_pt(pose, 'torso', J['sh' + side])


def arm_ik(pose, side, target, elbow='down'):
    """set arm<side>/fore<side> (in place) so the hand centre lands on target (posed world px).
    elbow picks the bend: 'down' | 'up' | 'back' | 'fwd'."""
    from rig import apply
    pose.pop('arm' + side + '!', None); pose.pop('fore' + side + '!', None)
    bones = _sk().solve(pose)
    M, tacc = bones['torso']
    sx, sy = apply(M, J['sh' + side])
    sh, el, hc = J['sh' + side], J['el' + side], HC[side]
    L1 = math.hypot(el[0] - sh[0], el[1] - sh[1]); a1r = math.atan2(el[1] - sh[1], el[0] - sh[0])
    L2 = math.hypot(hc[0] - el[0], hc[1] - el[1]); a2r = math.atan2(hc[1] - el[1], hc[0] - el[0])
    tx, ty = target
    d = math.hypot(tx - sx, ty - sy)
    dc = min(max(d, abs(L1 - L2) + 0.05), L1 + L2 - 0.02)
    phi = math.atan2(ty - sy, tx - sx)
    al = math.acos(max(-1.0, min(1.0, (L1 * L1 + dc * dc - L2 * L2) / (2 * L1 * dc))))
    best = None
    for A1 in (phi + al, phi - al):
        ex, ey = sx + L1 * math.cos(A1), sy + L1 * math.sin(A1)
        sc = {'down': ey, 'up': -ey, 'back': -ex, 'fwd': ex}[elbow]
        if best is None or sc > best[0]:
            best = (sc, A1, ex, ey)
    _, A1, ex, ey = best
    A2 = math.atan2(ty - ey, tx - ex)
    pose['arm' + side] = round(float(_wrap(math.degrees(A1 - a1r - tacc))), 2)
    pose['fore' + side] = round(float(_wrap(math.degrees((A2 - a2r) - (A1 - a1r)))), 2)
    return float(d - dc)


def polar(pose, side, ang, dist):
    sx, sy = shoulder(pose, side)
    a = math.radians(ang)
    return sx + dist * math.cos(a), sy + dist * math.sin(a)


def grip_point(pose, off):
    """point on the weapon axis, off px from the sword hand along the blade (negative = pommel side)"""
    return bone_pt(pose, 'weapon', (HC['F'][0] + off, HC['F'][1]))


def two_hand(pose, off=GRIP2['great'], elbow='down'):
    return arm_ik(pose, 'B', grip_point(pose, off), elbow)


def blade_seg(pose, w):
    """(tip, base) of the blade in posed world px"""
    b0, b1 = BLADE[w]
    return (bone_pt(pose, 'weapon', (HC['F'][0] + b1, HC['F'][1])),
            bone_pt(pose, 'weapon', (HC['F'][0] + b0, HC['F'][1])))


def _ground_char():
    if 'gch' not in _CACHE:
        from humanoid import build_knight
        _CACHE['gch'] = build_knight('erne', 'long')
    return _CACHE['gch']


def lowest(pose, skip=('weapon', 'cape', 'tabard')):
    """lowest posed y of the body silhouette (approximate: shape vertices / capsule caps)"""
    from rig import apply
    ch = _ground_char()
    bones = ch.skel.solve(pose)
    m = -1e9
    for s in ch.shapes:
        if s.group in skip or s.bone in skip:
            continue
        M = bones[s.bone][0]; g = s.geo
        if s.kind == 'poly':
            pts = [(x, y, 0.0) for x, y in g['pts']]
        elif s.kind == 'capsule':
            pts = [(g['p0'][0], g['p0'][1], g['r0']), (g['p1'][0], g['p1'][1], g.get('r1', g['r0']))]
        else:
            pts = [(g['c'][0], g['c'][1], min(g['rx'], g['ry']))]
        for x, y, r in pts:
            m = max(m, apply(M, (x, y))[1] + r * 0.8)
    return m


ARMS = ('armF', 'foreF', 'handF', 'armB', 'foreB', 'handB')


def grounded(pose, y=0.0):
    """shift root y so the lowest body point (arms, weapon and cloth ignored) rests on the floor"""
    r = pose.get('root', (0, 0))
    pose['root'] = (r[0], round(float(r[1] - (lowest(pose, skip=('weapon', 'cape', 'tabard') + ARMS) - y)), 2))
    return pose


def KP(base, hf=None, w=None, hb=None, grip=None, eF='down', eB='down', gnd=False, hbt=None, hft=None, **kw):
    """keyed pose: base + overrides (P-style), sword hand at polar hf / point hft, blade angle w
    (absolute, 0 = forward, -90 = up), far hand on the grip (grip = offset) or at polar hb / point hbt."""
    p = P(base, **kw)
    if gnd:
        grounded(p)
    if hf is not None:
        arm_ik(p, 'F', polar(p, 'F', *hf), eF)
    elif hft is not None:
        arm_ik(p, 'F', hft, eF)
    if w is not None:
        p['weapon!'] = w
    if grip is not None:
        two_hand(p, grip, eB)
    elif hb is not None:
        arm_ik(p, 'B', polar(p, 'B', *hb), eB)
    elif hbt is not None:
        arm_ik(p, 'B', hbt, eB)
    return p


def tip_to(pose, w, y, back=True):
    """weapon angle that puts the blade tip at height y (sword lowered, behind or in front)"""
    lo, hi = (92.0, 178.0) if back else (2.0, 88.0)
    p = dict(pose)
    def ty(a):
        p['weapon!'] = a
        return blade_seg(p, w)[0][1]
    # tip height falls monotonically away from straight down
    for _ in range(30):
        mid = (lo + hi) / 2
        if (ty(mid) > y) == back:
            lo = mid
        else:
            hi = mid
    return round((lo + hi) / 2, 2)


def mk(frames, hit=None, loop=False, vel=(0, 0), **extra):
    """anim dict from [(ticks, pose[, (vx, vy)]), ...]; per-frame velocities drive the soft cape sim"""
    a = dict(loop=loop, vel=vel, frames=[(f[0], f[1]) for f in frames])
    if any(len(f) > 2 for f in frames):
        a['fvel'] = [f[2] if len(f) > 2 else vel for f in frames]
    if hit:
        a['hit'] = hit
    a.update(extra)
    return a


# ---------------------------------------------------------------- animations
def anims(w):
    g = guard(w)
    A = {}
    # idle: 4 breathing poses
    A['idle'] = dict(loop=True, vel=(0, 0), frames=[
        (10, P(g)),
        (8, P(g, root=(0, 0.9), torso=g['torso'] + 1, armF=g['armF'] + 2)),
        (10, P(g, root=(0, 1.4), torso=g['torso'] + 2, armF=g['armF'] + 3, foreF=g['foreF'] + 2)),
        (8, P(g, root=(0, 0.9), torso=g['torso'] + 1, armF=g['armF'] + 2)),
    ])
    # run: 8 frames, sword trailing low behind
    wr = {'long': 150, 'great': 168, 'rapier': 140}[w]
    run_arm = {'long': 18, 'great': 24, 'rapier': 14}[w]
    cyc = [
        dict(legF=-40, shinF=10, footF=-8, legB=30, shinB=34, footB=-8, root=(0, 0.0)),
        dict(legF=-24, shinF=26, footF=0, legB=26, shinB=66, footB=-14, root=(0, 1.6)),
        dict(legF=2, shinF=26, footF=4, legB=-6, shinB=88, footB=-10, root=(0, 0.6)),
        dict(legF=24, shinF=22, footF=10, legB=-34, shinB=50, footB=0, root=(0, -1.4)),
    ]
    frames = []
    for i in range(8):
        c = dict(cyc[i % 4])
        if i >= 4:
            c = mirror_legs(c)
        ph = 1 if i < 4 else -1
        f = dict(torso=11, head=-6, **c)
        f['armF'] = run_arm - 22 * ph
        f['foreF'] = -36
        f['armB'] = -26 * ph + 6
        f['foreB'] = -60
        f['weapon!'] = wr + 6 * ph
        frames.append((4, f))
    A['run'] = dict(loop=True, vel=(2.75, 0), frames=frames)
    # walk (cutscenes): calmer, sword lowered
    wf = []
    wcyc = [dict(legF=-24, shinF=6, legB=20, shinB=14, footB=-6, root=(0, 0)),
            dict(legF=-12, shinF=14, legB=14, shinB=30, footB=-8, root=(0, 0.8)),
            dict(legF=2, shinF=10, legB=-2, shinB=36, root=(0, 0.2)),
            dict(legF=16, shinF=8, legB=-18, shinB=18, root=(0, -0.6))]
    for i in range(8):
        c = dict(wcyc[i % 4])
        if i >= 4:
            c = mirror_legs(c)
        ph = 1 if i < 4 else -1
        f = dict(torso=3, **c)
        f['armF'] = 12 - 10 * ph; f['foreF'] = -26
        f['armB'] = -12 * ph; f['foreB'] = -20
        f['weapon!'] = 78 if w != 'great' else 100
        wf.append((7, f))
    A['walk'] = dict(loop=True, vel=(1.1, 0), frames=wf)
    # jump / fall
    A['jump'] = dict(loop=False, vel=(1.5, -5), frames=[
        (4, P(g, legF=-50, shinF=70, legB=10, shinB=60, footB=-20, torso=6, armF=g['armF'] - 20, armB=-30, root=(0, -1))),
        (6, P(g, legF=-40, shinF=80, legB=20, shinB=70, footB=-25, torso=4, armF=g['armF'] - 30, armB=-40, root=(0, -2))),
    ])
    A['apex'] = dict(loop=False, vel=(1.5, 0), frames=[
        (6, P(g, legF=-30, shinF=60, legB=10, shinB=50, torso=2, armF=g['armF'] - 34, armB=-55, foreB=-40, root=(0, -2))),
    ])
    A['fall'] = dict(loop=True, vel=(1.5, 5), frames=[
        (5, P(g, legF=-16, shinF=24, legB=14, shinB=28, footB=-10, torso=0, armF=g['armF'] - 40, armB=-70, foreB=-30, root=(0, -2))),
        (5, P(g, legF=-18, shinF=26, legB=16, shinB=30, footB=-10, torso=0, armF=g['armF'] - 44, armB=-76, foreB=-34, root=(0, -2.5))),
    ])
    A['land'] = dict(loop=False, vel=(0, 0), frames=[
        (4, P(g, legF=-30, shinF=56, footF=-26, legB=36, shinB=40, footB=-36, torso=16, root=(0, 5))),
        (5, P(g, legF=-20, shinF=30, footF=-12, legB=24, shinB=22, footB=-20, torso=9, root=(0, 2.5))),
    ])
    # dodge: low dash with the mantle trailing (ground), 24 ticks total
    A['dodge'] = dict(loop=False, vel=(4.0, 0), frames=[
        (3, P(g, torso=22, head=-10, legF=-50, shinF=40, legB=40, shinB=30, armF=30, armB=-10, root=(0, 3), weapon_=160)),
        (6, P(g, torso=34, head=-18, legF=-70, shinF=70, footF=-20, legB=55, shinB=20, armF=50, foreF=-20, armB=20, root=(0, 8), weapon_=170)),
        (6, P(g, torso=36, head=-18, legF=-60, shinF=90, footF=-30, legB=60, shinB=40, armF=55, foreF=-20, armB=26, root=(0, 9), weapon_=172)),
        (5, P(g, torso=20, head=-8, legF=-40, shinF=50, legB=40, shinB=30, armF=30, armB=0, root=(0, 4), weapon_=150)),
        (4, P(g, torso=9, legF=-20, shinF=20, legB=24, shinB=18, root=(0, 1.5))),
    ])
    A['airdodge'] = dict(loop=False, vel=(4.0, 0), frames=[
        (4, P(g, torso=30, head=-14, legF=-40, shinF=60, legB=30, shinB=70, armF=45, armB=10, root=(0, 2), weapon_=168)),
        (10, P(g, torso=40, head=-18, legF=-30, shinF=70, legB=40, shinB=80, armF=55, armB=20, root=(0, 2), weapon_=172)),
        (6, P(g, torso=18, legF=-30, shinF=40, legB=20, shinB=40, armF=10, armB=-20, root=(0, 0))),
    ])
    A['hurt'] = dict(loop=False, vel=(-1.5, 0), frames=[
        (4, P(g, torso=-16, head=-14, armF=g['armF'] + 30, armB=40, legF=-24, legB=10, root=(-2, 0))),
        (10, P(g, torso=-10, head=-8, armF=g['armF'] + 20, armB=26, legF=-18, legB=12, root=(-1, 0.5))),
    ])
    A['wall'] = dict(loop=True, vel=(0, 2), frames=[
        (8, P(g, torso=-6, legF=-40, shinF=50, legB=-10, shinB=60, armF=-60, foreF=-40, armB=-150, foreB=-20, root=(0, -2), weapon_=110)),
    ])
    A['hang'] = dict(loop=True, vel=(0, 0), frames=[
        (12, {'armF': -168, 'foreF': -6, 'armB': -172, 'foreB': -4, 'torso': -4, 'legF': -10, 'shinF': 12,
              'legB': 8, 'shinB': 16, 'root': (0, 4), 'weapon!': 100}),
        (12, {'armF': -168, 'foreF': -6, 'armB': -172, 'foreB': -4, 'torso': -3, 'legF': -8, 'shinF': 14,
              'legB': 10, 'shinB': 18, 'root': (0, 4.5), 'weapon!': 100}),
    ])
    A['climb'] = dict(loop=False, vel=(0, -2), frames=[
        (5, {'armF': -150, 'foreF': -40, 'armB': -150, 'foreB': -40, 'torso': 10, 'legF': -60, 'shinF': 80, 'legB': 10, 'shinB': 30, 'root': (2, -2), 'weapon!': 120}),
        (5, {'armF': -100, 'foreF': -80, 'armB': -90, 'foreB': -80, 'torso': 26, 'legF': -90, 'shinF': 100, 'legB': 0, 'shinB': 60, 'root': (5, -6), 'weapon!': 130}),
        (5, P(g, torso=20, legF=-50, shinF=60, legB=30, shinB=50, root=(8, 1))),
    ])
    A['heal'] = dict(loop=False, vel=(0, 0), frames=[
        (8, P(g, armB=-60, foreB=-80, torso=0, head=-6)),
        (12, P(g, armB=-100, foreB=-110, torso=-6, head=-24)),
        (14, P(g, armB=-104, foreB=-118, torso=-7, head=-28, root=(0, 0.5))),
        (17, P(g, armB=-30, foreB=-50, torso=2, head=0)),
    ])
    A['parry'] = dict(loop=False, vel=(0, 0), frames=[
        (3, P(g, armF=-92, foreF=-70, weapon_=-82, armB=-40, foreB=-60, torso=-4, legF=-20, legB=22)),
        (9, P(g, armF=-96, foreF=-76, weapon_=-88, armB=-46, foreB=-64, torso=-6, legF=-22, legB=24, root=(-1, 0.5))),
        (8, P(g, armF=-70, foreF=-60, weapon_=-60, torso=0)),
    ])
    A['riposte'] = dict(loop=False, vel=(0, 0), frames=[   # parry success flourish
        (4, P(g, armF=-100, foreF=-70, weapon_=-100, torso=-10, legF=-22, legB=26, root=(-2, 0.5))),
        (8, P(g, armF=-60, foreF=-50, weapon_=-50, torso=-2, legF=-18, legB=20, root=(-1, 0))),
    ])
    A['death'] = dict(loop=False, vel=(0, 0), frames=[
        (8, P(g, torso=-14, head=-20, armF=20, armB=30, legF=-20, legB=10, root=(-2, 0))),
        (10, P(g, torso=20, head=20, armF=10, foreF=-10, armB=20, legF=-60, shinF=100, footF=-30, legB=30, shinB=90, root=(0, 10), weapon_=90)),
        (12, P(g, torso=40, head=30, armF=-10, foreF=0, armB=10, legF=-80, shinF=130, footF=-40, legB=40, shinB=110, root=(2, 16), weapon_=95)),
        (60, P(g, torso=70, head=20, armF=-30, foreF=0, armB=-10, legF=-80, shinF=150, footF=-60, legB=40, shinB=140, root=(6, 22), weapon_=0)),
    ])
    A['kneel'] = dict(loop=True, vel=(0, 0), frames=[   # rest altar / cutscene
        (30, {'torso': 18, 'head': 14, 'legF': -84, 'shinF': 90, 'footF': -6, 'legB': 6, 'shinB': 100, 'footB': -60,
              'armF': -40, 'foreF': -50, 'armB': -20, 'foreB': -60, 'weapon!': 90, 'root': (0, 9)}),
    ])
    A.update(attacks(w, g))
    fixups(A, w)
    A.update(story(w, g))
    return A


def attacks(w, g):
    A = {}
    if w == 'long':
        A['a1'] = dict(loop=False, vel=(0.6, 0), hit=(2, 3), frames=[
            (3, P(g, armF=40, foreF=-70, weapon_=-150, torso=-6, head=4, legF=-14, legB=16)),
            (2, P(g, armF=10, foreF=-60, weapon_=-120, torso=-2, legF=-18, legB=18)),
            (3, P(g, armF=-86, foreF=-6, weapon_=6, torso=12, head=-6, legF=-34, shinF=14, legB=26, root=(3, 1))),
            (4, P(g, armF=-56, foreF=-8, weapon_=52, torso=14, head=-6, legF=-34, shinF=16, legB=26, root=(3, 1.4))),
            (6, P(g, armF=-40, foreF=-30, weapon_=30, torso=8, legF=-24, legB=20, root=(2, 1))),
        ])
        A['a2'] = dict(loop=False, vel=(0.6, 0), hit=(2, 3), frames=[
            (3, P(g, armF=-40, foreF=-10, weapon_=70, torso=12, legF=-30, shinF=12, legB=24, root=(2, 1.5))),
            (2, P(g, armF=-60, foreF=-10, weapon_=40, torso=8, legF=-30, legB=24, root=(2, 1))),
            (3, P(g, armF=-150, foreF=-10, weapon_=-62, torso=-6, head=4, legF=-26, legB=26, root=(3, 0))),
            (4, P(g, armF=-170, foreF=-16, weapon_=-104, torso=-8, head=6, legF=-22, legB=22, root=(3, -0.5))),
            (6, P(g, armF=-90, foreF=-40, weapon_=-70, torso=-2, legF=-18, legB=20, root=(2, 0))),
        ])
        A['a3'] = dict(loop=False, vel=(1.0, 0), hit=(3, 4), frames=[
            (4, P(g, armF=-170, foreF=-30, armB=-150, foreB=-30, weapon_=-150, torso=-12, head=8, legF=-20, legB=20, root=(0, -0.5))),
            (4, P(g, armF=-178, foreF=-34, armB=-160, foreB=-34, weapon_=-170, torso=-14, head=8, legF=-22, legB=22, root=(0, -1))),
            (1, P(g, armF=-130, foreF=-10, armB=-120, foreB=-10, weapon_=-80, torso=4, legF=-34, legB=28, root=(3, 0))),
            (3, P(g, armF=-70, foreF=-4, armB=-64, foreB=-8, weapon_=24, torso=20, head=-8, legF=-44, shinF=30, legB=34, shinB=10, root=(6, 3))),
            (5, P(g, armF=-40, foreF=-4, armB=-36, foreB=-8, weapon_=66, torso=22, head=-8, legF=-44, shinF=34, legB=34, shinB=12, root=(6, 4))),
            (10, P(g, armF=-34, foreF=-30, weapon_=40, torso=12, legF=-30, legB=26, root=(4, 2))),
        ])
        A['air1'] = dict(loop=False, vel=(1.5, 0), hit=(1, 2), frames=[
            (3, P(g, armF=30, foreF=-70, weapon_=-140, torso=-4, legF=-30, shinF=50, legB=10, shinB=50, root=(0, -2))),
            (3, P(g, armF=-90, foreF=-6, weapon_=10, torso=10, legF=-30, shinF=50, legB=10, shinB=50, root=(2, -2))),
            (4, P(g, armF=-50, foreF=-8, weapon_=60, torso=12, legF=-28, shinF=46, legB=12, shinB=46, root=(2, -2))),
            (6, P(g, armF=-40, foreF=-30, weapon_=30, torso=6, legF=-26, shinF=40, legB=12, shinB=40, root=(1, -2))),
        ])
        A['air2'] = dict(loop=False, vel=(1.5, 0), hit=(1, 2), frames=[
            (3, P(g, armF=-40, foreF=-10, weapon_=70, torso=10, legF=-30, shinF=50, legB=10, shinB=50, root=(1, -2))),
            (3, P(g, armF=-150, foreF=-10, weapon_=-62, torso=-6, legF=-26, shinF=50, legB=14, shinB=50, root=(2, -2))),
            (4, P(g, armF=-170, foreF=-16, weapon_=-104, torso=-8, legF=-24, shinF=46, legB=14, shinB=46, root=(2, -2))),
            (6, P(g, armF=-90, foreF=-40, weapon_=-70, torso=-2, legF=-24, shinF=40, legB=14, shinB=40, root=(1, -2))),
        ])
        A['up'] = dict(loop=False, vel=(0, 0), hit=(1, 2), frames=[
            (4, P(g, armF=-20, foreF=-60, weapon_=60, torso=6, root=(0, 1))),
            (3, P(g, armF=-150, foreF=-10, weapon_=-80, torso=-6, head=-8, legF=-14, legB=20, root=(0, -1))),
            (4, P(g, armF=-176, foreF=-6, weapon_=-120, torso=-12, head=-14, legF=-12, legB=22, root=(-1, -1))),
            (8, P(g, armF=-110, foreF=-40, weapon_=-90, torso=-4)),
        ])
        A['down'] = dict(loop=False, vel=(0, 3), hit=(1, 2), frames=[
            (4, P(g, armF=-150, foreF=-40, armB=-140, foreB=-40, weapon_=-90, torso=-6, legF=-50, shinF=80, legB=0, shinB=90, root=(0, -3))),
            (3, P(g, armF=-60, foreF=-10, armB=-50, foreB=-20, weapon_=86, torso=14, legF=-50, shinF=90, legB=-10, shinB=100, root=(0, -4))),
            (5, P(g, armF=-40, foreF=-4, armB=-36, foreB=-10, weapon_=90, torso=16, legF=-48, shinF=90, legB=-8, shinB=96, root=(0, -4))),
            (6, P(g, armF=-50, foreF=-30, weapon_=70, torso=8, legF=-30, shinF=60, legB=10, shinB=50, root=(0, -3))),
        ])
        A['heavy'] = dict(loop=False, vel=(1.4, 0), hit=(3, 4), frames=[
            (6, P(g, armF=70, foreF=-50, armB=40, foreB=-60, weapon_=-170, torso=-14, head=6, legF=-26, shinF=10, legB=30, shinB=20, root=(-2, 1))),
            (8, P(g, armF=84, foreF=-56, armB=50, foreB=-60, weapon_=-180, torso=-18, head=8, legF=-28, shinF=12, legB=34, shinB=24, root=(-3, 1.5))),
            (1, P(g, armF=-20, foreF=-20, weapon_=-60, torso=6, legF=-40, legB=34, root=(2, 1.5))),
            (4, P(g, armF=-96, foreF=-4, armB=-60, foreB=-10, weapon_=18, torso=22, head=-8, legF=-52, shinF=30, legB=40, shinB=14, root=(8, 4))),
            (6, P(g, armF=-60, foreF=-4, armB=-40, weapon_=60, torso=24, head=-8, legF=-52, shinF=34, legB=40, shinB=16, root=(8, 4.5))),
            (12, P(g, armF=-40, foreF=-24, weapon_=40, torso=12, legF=-34, legB=28, root=(5, 2))),
        ])
        A['charge'] = dict(loop=True, vel=(0, 0), frames=[
            (4, P(g, armF=74, foreF=-54, armB=46, foreB=-60, weapon_=-176, torso=-16, head=6, legF=-30, shinF=14, legB=34, shinB=24, root=(-3, 2))),
            (4, P(g, armF=76, foreF=-55, armB=47, foreB=-61, weapon_=-177, torso=-17, head=6, legF=-30, shinF=15, legB=34, shinB=25, root=(-3, 2.4))),
        ])
        A['release'] = dict(loop=False, vel=(3.0, 0), hit=(1, 3), frames=[
            (2, P(g, armF=-20, foreF=-20, weapon_=-60, torso=8, legF=-44, legB=36, root=(4, 2))),
            (5, P(g, armF=-100, foreF=-4, armB=-70, foreB=-10, weapon_=14, torso=26, head=-10, legF=-60, shinF=34, legB=46, shinB=16, root=(10, 4.5))),
            (6, P(g, armF=-64, foreF=-4, armB=-44, weapon_=58, torso=26, head=-10, legF=-60, shinF=38, legB=46, shinB=18, root=(10, 5))),
            (14, P(g, armF=-40, foreF=-24, weapon_=40, torso=12, legF=-34, legB=28, root=(6, 2))),
        ])
    elif w == 'great':
        A.update(attacks_great(g))
    elif w == 'rapier':
        A.update(attacks_rapier(g))
    return A


# ---------------------------------------------------------------- clean-up pass over the base set
def pin_feet(pose, ref):
    """re-solve the legs of pose so both feet stay exactly where they are in ref (in place)"""
    from rig import apply
    sk = _sk()
    br = sk.solve(ref)
    for side in 'FB':
        hip, kn, an = J['hip' + side], J['kn' + side], J['an' + side]
        tx, ty = apply(br['foot' + side][0], an)
        facc = br['foot' + side][1]
        b = sk.solve(pose)
        Mp, pacc = b['pelvis']
        hx, hy = apply(Mp, hip)
        L1 = math.hypot(kn[0] - hip[0], kn[1] - hip[1]); a1r = math.atan2(kn[1] - hip[1], kn[0] - hip[0])
        L2 = math.hypot(an[0] - kn[0], an[1] - kn[1]); a2r = math.atan2(an[1] - kn[1], an[0] - kn[0])
        d = math.hypot(tx - hx, ty - hy)
        dc = min(max(d, abs(L1 - L2) + 0.05), L1 + L2 - 0.01)
        phi = math.atan2(ty - hy, tx - hx)
        al = math.acos(max(-1.0, min(1.0, (L1 * L1 + dc * dc - L2 * L2) / (2 * L1 * dc))))
        A1 = max((phi + al, phi - al), key=lambda a: hx + L1 * math.cos(a))
        ex, ey = hx + L1 * math.cos(A1), hy + L1 * math.sin(A1)
        A2 = math.atan2(ty - ey, tx - ex)
        pose['leg' + side] = round(math.degrees(A1 - a1r - pacc), 2)
        pose['shin' + side] = round(math.degrees((A2 - a2r) - (A1 - a1r)), 2)
        pose['foot' + side] = round(math.degrees(facc - (A2 - a2r)), 2)
    return pose


GROUND_ATTACKS = ('a1', 'a2', 'a3', 'a4', 'up', 'heavy', 'charge', 'release')


def fixups(A, w):
    """floor contact and grip fixes applied to every form (feet never sink, blades never cut the floor)"""
    # idle breathing: knees give instead of the feet sinking into the floor
    ref = grounded(dict(A['idle']['frames'][0][1]))
    for _, p in A['idle']['frames']:
        pin_feet(p, ref)
    if 'charge' in A:
        ref = dict(A['charge']['frames'][0][1])
        for _, p in A['charge']['frames']:
            pin_feet(p, ref)
    for name in ('land', 'dodge', 'hurt', 'death', 'heal', 'parry', 'riposte'):
        for _, p in A[name]['frames']:
            if lowest(p, skip=('weapon', 'cape', 'tabard') + ARMS) > 0.3:
                grounded(p)
    if w == 'great':     # both hands on the grip whenever the sword is held in front
        for name in ('idle', 'jump', 'apex', 'fall', 'land', 'parry', 'riposte'):
            for _, p in A[name]['frames']:
                two_hand(p, GRIP2['great'])
    # walk: the blade is carried clear of the floor (great sword rests on the shoulder)
    for i, (_, p) in enumerate(A['walk']['frames']):
        if w == 'great':
            arm_ik(p, 'F', polar(p, 'F', 58 + (i % 4) * 1.5, 7.6))
            p['weapon!'] = -126 + (i % 4)
        else:
            p['weapon!'] = tip_to(p, w, -3.0, back=True)
    # kneel (rest altar): sword planted just into the floor, both hands on the pommel
    for _, p in A['kneel']['frames']:
        p['weapon!'] = 90
        ty = 1.2 - BLADE[w][1]
        for _ in range(4):
            arm_ik(p, 'F', (8.4 + p['root'][0], ty))
            ty -= blade_seg(p, w)[0][1] - 1.2
        two_hand(p, -1.8 if w != 'great' else -3.0)
    for name in ('death',) + GROUND_ATTACKS:
        if name in A:
            for _, p in A[name]['frames']:
                _floor_safe(p, w)


# ---------------------------------------------------------------- great sword / rapier attack sets
def _floor_safe(p, form, y=-0.6):
    """keep the blade above the floor in grounded poses (tip resting on it at worst)"""
    tip, base = blade_seg(p, form)
    if max(tip[1], base[1]) > y:
        p['weapon!'] = tip_to(p, form, y, back=p.get('weapon!', 0) % 360 > 90 and p.get('weapon!', 0) % 360 < 270)
    return p


def _kp(form, legs, gnd=True, **kw):
    p = KP(legs, gnd=gnd, **kw)
    if gnd:
        _floor_safe(p, form)
    return p


_SOLE = {'F': [(-1.3, 0.0), (5.3, 0.0)], 'B': [(-3.5, 0.0), (2.8, 0.0)]}   # foot sole ends (rest figure)


def legs_ik(fx, bx, drop, ftilt=0.0, btilt=0.0, lean=0.0):
    """leg deltas planting both feet on the floor: ankles at x = fx / bx (body px, hip x = 0), hips
    lowered by drop px, feet tilted by ftilt / btilt degrees (+ = toe down).  Knees bend forward."""
    out = {'root': (0.0, float(drop))}
    for side, ax, tilt in (('F', fx, ftilt), ('B', bx, btilt)):
        hip, kn, an = J['hip' + side], J['kn' + side], J['an' + side]
        L1 = math.hypot(kn[0] - hip[0], kn[1] - hip[1]); a1r = math.atan2(kn[1] - hip[1], kn[0] - hip[0])
        L2 = math.hypot(an[0] - kn[0], an[1] - kn[1]); a2r = math.atan2(an[1] - kn[1], an[0] - kn[0])
        t = math.radians(tilt)
        low = max((px - an[0]) * math.sin(t) + (py - an[1]) * math.cos(t) for px, py in _SOLE[side])
        tx, ty = ax, -low
        hx, hy = hip[0], hip[1] + drop
        d = math.hypot(tx - hx, ty - hy)
        dc = min(max(d, abs(L1 - L2) + 0.05), L1 + L2 - 0.01)
        phi = math.atan2(ty - hy, tx - hx)
        al = math.acos(max(-1.0, min(1.0, (L1 * L1 + dc * dc - L2 * L2) / (2 * L1 * dc))))
        A1 = max((phi + al, phi - al), key=lambda a: hx + L1 * math.cos(a))      # knee forward
        ex, ey = hx + L1 * math.cos(A1), hy + L1 * math.sin(A1)
        A2 = math.atan2(ty - ey, tx - ex)
        out['leg' + side] = round(math.degrees(A1 - a1r), 2)
        out['shin' + side] = round(math.degrees((A2 - a2r) - (A1 - a1r)), 2)
        out['foot' + side] = round(tilt - math.degrees(A2 - a2r), 2)
    return out


# leg sets shared by the keyed attacks: planted stances (legs_ik) and airborne tucks (raw deltas)
LEGS = {
    'gN': legs_ik(7, -10, 1.8, 0, 8),
    'gBK': legs_ik(11, -6, 3.0, -4, 10),
    'gBK2': legs_ik(12, -5, 4.8, -8, 12),
    'gLG': legs_ik(10, -13, 2.8, -6, 26),
    'gDP': legs_ik(12, -16, 4.6, -8, 36),
    'gDP2': legs_ik(13, -18, 6.2, -10, 42),
    'gCR': legs_ik(5, -14, 5.2, 0, 34),
    'gCR2': legs_ik(4, -16, 7.6, 0, 44),
    'gUP': legs_ik(5, -11, 0.8, 0, 34),
    'gTK': dict(legF=-40, shinF=62, legB=6, shinB=60, footB=-12),
    'gTKH': dict(legF=-66, shinF=104, legB=-22, shinB=104, footB=-10),
    'gHOP': dict(legF=-16, shinF=10, legB=28, shinB=34, footB=-22),
    'gHOP2': dict(legF=-58, shinF=70, legB=-6, shinB=74, footB=-10),
    'rG': legs_ik(8, -10, 1.6, 0, 8),
    'rL1': legs_ik(10, -12, 2.4, -4, 18),
    'rL': legs_ik(12, -14, 3.6, -6, 30),
    'rD': legs_ik(14, -16, 5.6, -8, 44),
    'rC': legs_ik(10, -7, 3.8, -4, 12),
    'rC2': legs_ik(10, -6, 5.4, -6, 14),
    'rT': dict(legF=-34, shinF=56, legB=12, shinB=52, footB=-10),
    'rTH': dict(legF=-62, shinF=100, legB=-18, shinB=100, footB=-10),
}


def attacks_great(g):
    """대검: big anticipation, wide committed two-handed swings, heavy follow-through, slow recovery"""
    G = GRIP2['great']
    L = LEGS

    def K(legs, gnd=True, **kw):
        kw.setdefault('grip', G)
        return _kp('great', L[legs], gnd=gnd, **kw)
    A = {}
    # a1: diagonal descending cut from over the back shoulder (32 t, active 12-16)
    A['a1'] = mk([
        (4, K('gN', torso=-4, head=0, hf=(-62, 10.6), w=-118, root=(-1, 0))),
        (8, K('gBK', torso=-12, head=4, hf=(-120, 11.2), w=-164, root=(-2, 0))),
        (3, K('gLG', torso=10, head=-4, hf=(-22, 13.8), w=-26, root=(3, 0)), (3.0, 0)),
        (2, K('gDP', torso=20, head=-6, hf=(32, 13.8), w=30, root=(5, 0)), (2.4, 0)),
        (7, K('gDP', torso=24, head=-6, hf=(64, 13.2), w=40, root=(5, 0)), (1.0, 0)),
        (8, K('gLG', torso=12, head=-2, hf=(60, 11.4), w=6, root=(3, 0)), (0.2, 0)),
    ], hit=(2, 4), vel=(0.5, 0))
    # a2: vertical overhead chop into the floor (35 t, active 12-17)
    A['a2'] = mk([
        (5, K('gN', torso=-6, head=-2, hf=(-82, 12.2), w=-96, root=(1, 0))),
        (7, K('gUP', torso=-10, head=2, hf=(-96, 13.8), w=-116, root=(0, 0))),
        (3, K('gLG', torso=8, head=-2, hf=(-58, 14), w=-56, root=(3, 0)), (2.6, 0)),
        (3, K('gDP', torso=22, head=-6, hf=(12, 14), w=22, root=(5, 0)), (2.0, 0)),
        (8, K('gDP', torso=26, head=-6, hf=(50, 13.6), w=34, root=(5, 0)), (0.6, 0)),
        (9, K('gLG', torso=12, head=-2, hf=(56, 11.6), w=4, root=(3, 0)), (0.1, 0)),
    ], hit=(2, 4), vel=(0.5, 0))
    # a3: leaping wheel slam - low coil, spring, over-the-top arc, slam into the floor (45 t, active 17-22)
    A['a3'] = mk([
        (5, K('gCR', torso=-2, head=0, hf=(104, 9.8), w=150, root=(-1, 0))),
        (9, K('gCR2', torso=-8, head=2, hf=(112, 9.4), w=158, root=(-2, 0))),
        (3, K('gHOP', gnd=False, torso=-12, head=2, hf=(-112, 13.6), w=-124, root=(2, -6)), (2.0, -2.5)),
        (3, K('gHOP2', gnd=False, torso=8, head=-2, hf=(-46, 14), w=-40, root=(5, -5)), (2.0, 0.4)),
        (3, K('gDP2', torso=30, head=-8, hf=(26, 14), w=46, root=(7, 0)), (0.6, -0.6)),
        (10, K('gDP2', torso=32, head=-8, hf=(56, 13.6), w=40, root=(7, 0)), (0.0, 0)),
        (12, K('gLG', torso=14, head=-2, hf=(58, 11.6), w=10, root=(4, 0)), (0.0, 0)),
    ], hit=(3, 5), vel=(0.6, 0))
    # air1: wide descending cut; air2: rising cut
    A['air1'] = mk([
        (5, K('gTK', gnd=False, torso=-8, head=2, hf=(-120, 11.4), w=-165, root=(0, -2))),
        (3, K('gTK', gnd=False, torso=8, head=-2, hf=(-18, 14), w=-20, root=(1, -2))),
        (3, K('gTK', gnd=False, torso=14, head=-4, hf=(38, 13.6), w=40, root=(1, -2))),
        (10, K('gTK', gnd=False, torso=8, head=-2, hf=(52, 12), w=30, root=(1, -2))),
    ], hit=(1, 3), vel=(1.5, 0))
    A['air2'] = mk([
        (5, K('gTK', gnd=False, torso=8, head=-2, hf=(50, 12.4), w=52, root=(1, -2))),
        (3, K('gTK', gnd=False, torso=-2, head=-6, hf=(-28, 14), w=-44, root=(1, -2))),
        (3, K('gTK', gnd=False, torso=-10, head=-10, hf=(-96, 13.6), w=-112, root=(0, -2))),
        (10, K('gTK', gnd=False, torso=-6, head=-6, hf=(-80, 12.4), w=-96, root=(0, -2))),
    ], hit=(1, 3), vel=(1.5, 0))
    # up: rising anti-air cut from a low back guard
    A['up'] = mk([
        (6, K('gCR', torso=6, head=0, hf=(102, 10.2), w=146)),
        (3, K('gN', torso=-6, head=-10, hf=(-58, 14), w=-70)),
        (3, K('gUP', torso=-14, head=-18, hf=(-96, 14), w=-100)),
        (12, K('gN', torso=-6, head=-8, hf=(-84, 12.4), w=-92)),
    ], hit=(1, 3))
    # down: plunging stab (pogo)
    A['down'] = mk([
        (5, K('gTK', gnd=False, torso=-6, head=0, hf=(-92, 12.4), w=-92, root=(0, -3))),
        (3, K('gTKH', gnd=False, torso=10, head=8, hf=(82, 12.6), w=90, root=(0, -5))),
        (6, K('gTKH', gnd=False, torso=11, head=9, hf=(83, 12.8), w=90, root=(0, -5))),
        (6, K('gTK', gnd=False, torso=6, head=4, hf=(72, 12), w=74, root=(0, -4))),
    ], hit=(1, 3), vel=(0, 3))
    # heavy: coiled low-back guard -> horizontal cleave with a big step (chargeFrom 1)
    coil = dict(torso=-10, head=4, hf=(142, 9.4), w=178, root=(-3, 0))
    hold = dict(torso=-14, head=5, hf=(146, 9.8), w=182, root=(-4, 0))
    swing = dict(torso=6, head=-2, hf=(36, 11.6), w=-4, root=(2, 0), scale={'weapon': (0.34, 1.0)})
    A['heavy'] = mk([
        (7, K('gBK', **coil)),
        (10, K('gBK2', **hold)),
        (2, K('gLG', **swing), (3.0, 0)),
        (4, K('gDP', torso=18, head=-6, hf=(2, 14), w=2, root=(7, 0)), (3.6, 0)),
        (3, K('gDP', torso=16, head=-6, hf=(-28, 13.6), w=-36, root=(7, 0)), (2.0, 0)),
        (9, K('gDP', torso=10, head=-4, hf=(-62, 12.6), w=-74, root=(7, 0)), (0.4, 0)),
        (10, K('gLG', torso=6, head=-2, hf=(52, 11), w=-24, root=(4, 0)), (0, 0)),
    ], hit=(3, 5), vel=(1.0, 0))
    A['charge'] = mk([
        (4, K('gBK2', **hold)),
        (4, K('gBK2', **dict(hold, torso=-15, root=(-4, 0.5), hf=(147, 9.8)))),
    ], loop=True)
    A['release'] = mk([
        (2, K('gLG', **dict(swing, root=(3, 0))), (5.0, 0)),
        (5, K('gDP2', torso=22, head=-6, hf=(2, 14.1), w=2, root=(9, 0)), (5.0, 0)),
        (5, K('gDP2', torso=18, head=-6, hf=(-30, 13.6), w=-40, root=(9, 0)), (2.5, 0)),
        (16, K('gLG', torso=8, head=-2, hf=(40, 11.4), w=-30, root=(5, 0)), (0.3, 0)),
    ], hit=(1, 3), vel=(3.0, 0))
    return A


def attacks_rapier(g):
    """세검: almost no windup, long lunging thrusts, quick recovery; off hand balances behind"""
    L = LEGS

    def K(legs, gnd=True, **kw):
        return _kp('rapier', L[legs], gnd=gnd, **kw)
    up_b = dict(hb=(-142, 12.2))          # off hand raised behind (en garde)
    back_b = dict(hb=(168, 12.6))         # off hand flung back on the lunge
    A = {}
    # a1: straight thrust (15 t, active 4-6)
    A['a1'] = mk([
        (2, K('rG', torso=-3, hf=(52, 7.2), w=-4, root=(-1, 0), **up_b)),
        (2, K('rL1', torso=6, hf=(8, 11.4), w=-2, hb=(-150, 9.6), root=(1, 0)), (2.0, 0)),
        (3, K('rL', torso=14, hf=(2, 14.3), w=0, root=(4, 0), **back_b), (2.6, 0)),
        (3, K('rL', torso=12, hf=(4, 14), w=1, root=(4, 0), hb=(164, 12.2)), (0.8, 0)),
        (5, K('rL1', torso=5, hf=(12, 12.2), w=-6, root=(2, 0), hb=(-140, 9.2)), (0.2, 0)),
    ], hit=(2, 3), vel=(0.8, 0))
    # a2: rising thrust at head height (16 t, active 4-6)
    A['a2'] = mk([
        (2, K('rG', torso=-2, hf=(72, 8.2), w=6, root=(0, 0), **up_b)),
        (2, K('rL1', torso=4, hf=(-4, 11.4), w=-10, hb=(-150, 10), root=(1, 0)), (2.0, 0)),
        (3, K('rL', torso=10, head=-6, hf=(-14, 14.3), w=-18, root=(4, 0), **back_b), (2.4, 0)),
        (3, K('rL', torso=9, head=-6, hf=(-12, 14), w=-16, root=(4, 0), hb=(164, 12.2)), (0.8, 0)),
        (6, K('rL1', torso=4, hf=(14, 12), w=-8, root=(2, 0), hb=(-140, 9.2)), (0.2, 0)),
    ], hit=(2, 3), vel=(0.8, 0))
    # a3: quick diagonal flick cut (18 t, active 3-7)
    A['a3'] = mk([
        (3, K('rG', torso=-4, head=-2, hf=(-64, 10.6), w=-128, hb=(-150, 9), root=(-1, 0))),
        (3, K('rL1', torso=8, hf=(-12, 13.6), w=-22, hb=(170, 11), root=(2, 0)), (2.2, 0)),
        (2, K('rL', torso=14, hf=(22, 13.8), w=34, hb=(160, 12), root=(3, 0)), (1.8, 0)),
        (4, K('rL', torso=14, hf=(34, 13), w=46, hb=(160, 12), root=(3, 0)), (0.5, 0)),
        (6, K('rL1', torso=6, hf=(18, 12), w=-4, hb=(-136, 9), root=(1, 0)), (0.1, 0)),
    ], hit=(1, 3), vel=(0.8, 0))
    # a4: committed lunge (fleche) finisher (24 t, active 9-15)
    A['a4'] = mk([
        (3, K('rC', torso=-6, head=-2, hf=(70, 6.4), w=-3, hb=(-120, 8.4), root=(-2, 0))),
        (4, K('rC2', torso=-8, head=-2, hf=(76, 6.0), w=-2, hb=(-116, 8.2), root=(-3, 0))),
        (2, K('rL', torso=16, head=-2, hf=(4, 12), w=0, hb=(175, 11), root=(4, 0)), (4.0, 0)),
        (3, K('rD', torso=26, head=-6, hf=(0, 14.3), w=0, hb=(160, 13), root=(8, 0)), (4.0, 0)),
        (3, K('rD', torso=26, head=-6, hf=(1, 14.3), w=1, hb=(158, 13), root=(8, 0)), (1.5, 0)),
        (9, K('rL', torso=16, head=-4, hf=(14, 13.2), w=8, hb=(150, 11), root=(6, 0)), (0.2, 0)),
    ], hit=(3, 5), vel=(1.2, 0))
    # air thrusts
    A['air1'] = mk([
        (2, K('rT', gnd=False, torso=-4, hf=(52, 7), w=-4, root=(0, -2), **up_b)),
        (3, K('rT', gnd=False, torso=10, hf=(2, 14.2), w=0, root=(1, -2), hb=(170, 12.4))),
        (3, K('rT', gnd=False, torso=10, hf=(4, 14), w=2, root=(1, -2), hb=(168, 12.2))),
        (6, K('rT', gnd=False, torso=4, hf=(14, 12), w=-6, root=(0, -2), hb=(-136, 9))),
    ], hit=(1, 3), vel=(1.5, 0))
    A['air2'] = mk([
        (2, K('rT', gnd=False, torso=-2, hf=(40, 7), w=20, root=(0, -2), **up_b)),
        (3, K('rT', gnd=False, torso=16, head=6, hf=(34, 14.2), w=36, root=(1, -2), hb=(-170, 12))),
        (3, K('rT', gnd=False, torso=16, head=6, hf=(35, 14), w=37, root=(1, -2), hb=(-170, 12))),
        (6, K('rT', gnd=False, torso=6, hf=(16, 12), w=4, root=(0, -2), hb=(-136, 9))),
    ], hit=(1, 3), vel=(1.5, 0))
    # up: vertical thrust
    A['up'] = mk([
        (3, K('rC', torso=4, hf=(56, 8.6), w=-50, root=(0, 0), **up_b)),
        (3, K('rG', torso=-8, head=-14, hf=(-84, 14.2), w=-87, hb=(150, 11))),
        (3, K('rG', torso=-9, head=-15, hf=(-86, 14.2), w=-89, hb=(150, 11))),
        (8, K('rG', torso=-3, head=-6, hf=(-50, 12), w=-60, hb=(-130, 9))),
    ], hit=(1, 3))
    # down: downward stab under the feet (pogo)
    A['down'] = mk([
        (3, K('rT', gnd=False, torso=-4, hf=(-30, 9), w=80, root=(0, -3), **up_b)),
        (3, K('rTH', gnd=False, torso=8, head=8, hf=(84, 13.4), w=90, hb=(-150, 10), root=(0, -4))),
        (5, K('rTH', gnd=False, torso=9, head=9, hf=(85, 13.4), w=90, hb=(-150, 10), root=(0, -4))),
        (6, K('rT', gnd=False, torso=4, head=4, hf=(60, 11), w=70, hb=(-136, 9), root=(0, -3))),
    ], hit=(1, 3), vel=(0, 3))
    # heavy: deep coil -> long lunge thrust (chargeFrom 1)
    coil = dict(torso=-8, head=-2, hf=(96, 6.4), w=-3, hb=(-110, 8.4), root=(-3, 0))
    hold = dict(torso=-10, head=-2, hf=(100, 6.2), w=-2, hb=(-108, 8.2), root=(-4, 0))
    A['heavy'] = mk([
        (5, K('rC', **coil)),
        (10, K('rC2', **hold)),
        (2, K('rL', torso=18, hf=(2, 12.4), w=0, hb=(175, 11), root=(5, 0)), (4.0, 0)),
        (4, K('rD', torso=28, head=-6, hf=(0, 14.3), w=0, hb=(162, 13), root=(9, 0)), (4.0, 0)),
        (3, K('rD', torso=28, head=-6, hf=(1, 14.3), w=1, hb=(160, 13), root=(9, 0)), (1.0, 0)),
        (12, K('rL', torso=16, head=-4, hf=(14, 13), w=8, hb=(150, 11), root=(6, 0)), (0.1, 0)),
    ], hit=(3, 5), vel=(1.2, 0))
    A['charge'] = mk([
        (4, K('rC2', **hold)),
        (4, K('rC2', **dict(hold, torso=-11, hf=(101, 6.0), root=(-4, 0.4)))),
    ], loop=True)
    A['release'] = mk([
        (2, K('rL', torso=20, hf=(2, 12.6), w=0, hb=(175, 11), root=(6, 0)), (6.0, 0)),
        (4, K('rD', torso=30, head=-6, hf=(0, 14.3), w=0, hb=(162, 13.2), root=(10, 0)), (6.0, 0)),
        (4, K('rD', torso=30, head=-6, hf=(1, 14.3), w=1, hb=(160, 13.2), root=(10, 0)), (2.0, 0)),
        (14, K('rL', torso=16, head=-4, hf=(14, 13), w=8, hb=(150, 11), root=(6, 0)), (0.2, 0)),
    ], hit=(1, 3), vel=(3.0, 0))
    return A


# ---------------------------------------------------------------- story poses (cutscenes, every form)
CHEST = (5.4, -30.6)          # in front of the breastplate, torso space (fist to the chest)


def _fist_chest(p):
    arm_ik(p, 'B', bone_pt(p, 'torso', CHEST), 'down')
    z = dict(p.get('z', {})); z.update({'foreB': 27, 'handB': 27}); p['z'] = z
    return p


def _low(p, w, y=-2.0, back=True):
    p['weapon!'] = tip_to(p, w, y, back=back)
    return p


def story(w, g):
    A = {}
    stand = legs_ik(3, -4, 0.5, 0, 4)
    # salute: the kingdom's old salute - fist to the chest, head bowed (sword lowered in the other hand)
    sal = []
    for dur, tor, hd, chest in ((6, 0, 2, False), (8, 2, 8, True), (40, 5, 16, True)):
        p = KP(stand, torso=tor, head=hd, hf=(86, 13.6), hb=(64, 11.0), gnd=True)
        if chest:
            _fist_chest(p)
        sal.append((dur, _low(p, w)))
    A['salute'] = mk(sal, lit=['foreB', 'handB'])
    # receive: kneeling, both hands raised to receive the holy sword (own sword not drawn)
    kn = {'legF': -84, 'shinF': 90, 'footF': -6, 'legB': 6, 'shinB': 100, 'footB': -60}
    A['receive'] = mk([
        (14, KP(kn, torso=16, head=18, hf=(70, 12.4), hb=(66, 12.4), gnd=True)),
        (10, KP(kn, torso=8, head=8, hf=(12, 12.6), hb=(14, 12.6), gnd=True)),
        (60, KP(kn, torso=4, head=-4, hf=(-28, 13.2), hb=(-24, 13.2), gnd=True)),
    ], hide=['weapon'])
    # pain (betrayal): hand clutching the chest, staggering half-step back and forth (loop)
    pn = []
    lift = lambda d, a: dict(d, legF=d['legF'] - a * 0.6, shinF=d['shinF'] + a)
    for dur, legs, rx, tor, hd in ((12, legs_ik(5, -7, 1.2, 0, 8), 0, 16, 14),
                                   (8, lift(legs_ik(3, -8, 2.0, 0, 10), 26), -1.2, 20, 18),
                                   (12, legs_ik(1, -9, 2.6, 0, 14), -2.2, 22, 20),
                                   (8, lift(legs_ik(3, -8, 1.8, 0, 10), 22), -1.0, 18, 16)):
        p = KP(legs, torso=tor, head=hd, hf=(98, 13.2), root=(rx, 0), gnd=True)
        _fist_chest(p)
        pn.append((dur, _low(p, w, -1.0)))
    A['pain'] = mk(pn, loop=True, lit=['foreB', 'handB'])
    # collapse: knees give, kneels, slumps forward onto a hand, falls prone (last frame held)
    c0 = KP(legs_ik(4, -8, 4.2, 0, 16), torso=20, head=18, hf=(96, 13.2), gnd=True)
    _fist_chest(c0); _low(c0, w, -1.0)
    knees = {'legF': -14, 'shinF': 104, 'footF': -30, 'legB': 4, 'shinB': 106, 'footB': -34}
    c1 = KP(knees, torso=22, head=22, hf=(94, 12.8), gnd=True)
    _fist_chest(c1); _low(c1, w, -0.8)
    c2 = KP(knees, torso=50, head=26, gnd=True)
    arm_ik(c2, 'F', (13 + c2['root'][0], -2.2), 'up'); arm_ik(c2, 'B', (9 + c2['root'][0], -2.0), 'up')
    _low(c2, w, -0.8, back=False)
    c3 = KP(dict(knees, legF=10, shinF=96, legB=24, shinB=96), pelvis=34, torso=36, head=18, gnd=True)
    arm_ik(c3, 'F', (17 + c3['root'][0], -2.0), 'up'); arm_ik(c3, 'B', (13 + c3['root'][0], -2.0), 'up')
    _low(c3, w, -0.8, back=False)
    c4 = KP({'legF': 4, 'shinF': 10, 'footF': 20, 'legB': -6, 'shinB': 16, 'footB': 26}, pelvis=86, torso=-2, head=-16, gnd=True)
    arm_ik(c4, 'F', (30 + c4['root'][0], -2.0), 'up'); arm_ik(c4, 'B', (12 + c4['root'][0], -1.6), 'up')
    _low(c4, w, -0.8, back=False)
    A['collapse'] = mk([(14, c0), (16, c1), (16, c2), (14, c3), (120, c4)], lit=['foreB', 'handB'])
    # reach: weak, hunched, the free hand reaching forward (trembling loop)
    A['reach'] = mk([
        (16, _low(KP(legs_ik(7, -7, 2.4, -4, 14), torso=18, head=-6, hf=(98, 13.0), hb=(-6, 13.4), gnd=True), w, -1.0)),
        (16, _low(KP(legs_ik(7, -7, 2.6, -4, 14), torso=19, head=-4, hf=(98, 13.0), hb=(-1, 13.0), gnd=True), w, -1.0)),
    ], loop=True)
    # look_up: looks up at something tall
    A['look_up'] = mk([
        (10, _low(KP(stand, torso=-2, head=-12, hf=(88, 13.6), hb=(94, 13.6), gnd=True), w)),
        (60, _low(KP(stand, torso=-6, head=-28, hf=(90, 13.6), hb=(96, 13.6), gnd=True), w)),
    ])
    # walk_slow: tired walk, head down, sword tip dragging on the floor (loop)
    wcyc = [dict(legF=-17, shinF=5, legB=14, shinB=10, footB=-4, root=(0, 0)),
            dict(legF=-8, shinF=10, legB=10, shinB=22, footB=-6, root=(0, 0.6)),
            dict(legF=2, shinF=7, legB=-2, shinB=26, root=(0, 0.2)),
            dict(legF=11, shinF=6, legB=-13, shinB=13, root=(0, -0.4))]
    ws = []
    for i in range(8):
        c = dict(wcyc[i % 4])
        if i >= 4:
            c = mirror_legs(c)
        ph = 1 if i < 4 else -1
        p = KP(c, torso=10, head=12, hf=(94 - 4 * ph, 13.2), hb=(92 + 5 * ph, 13.4))
        ws.append((9, _low(p, w, -0.6)))
    A['walk_slow'] = mk(ws, loop=True, vel=(0.7, 0))
    return A


# ---------------------------------------------------------------- secondary motion
REST_DIRS = []
_cp = [J['cape0'], J['cape1'], J['cape2'], J['cape3'], (-5.0, -8.6)]
for i in range(4):
    dx, dy = _cp[i + 1][0] - _cp[i][0], _cp[i + 1][1] - _cp[i][1]
    REST_DIRS.append((math.degrees(math.atan2(dy, dx)), math.hypot(dx, dy)))


def simulate(skel, anim, loops=3, wind=0.0, soft=False):
    """fill cape*/tabard angles for each frame of anim (in place).
    soft=True (opt-in, used by build_knights): body motion between key poses is eased, the cape is
    sampled mid-frame, kept behind the back line relative to the torso lean (clamped to the nearest
    edge, so it never snaps from up to down), limited in bend between segments and kept above the
    floor; per-frame body velocities come from anim['fvel'] when present."""
    if soft:
        return _simulate_soft(skel, anim, loops, wind)
    from rig import apply
    frames = anim['frames']
    vx, vy = anim.get('vel', (0, 0))
    total = sum(d for d, _ in frames)
    # chain points in body space
    pts = None
    prev = None
    out = [None] * len(frames)
    t = 0
    for lp in range(loops if anim.get('loop') else 1):
        for fi, (dur, pose) in enumerate(frames):
            bones = skel.solve(pose)
            M = bones['torso'][0]
            ax, ay = apply(M, J['cape0'])
            if pts is None:
                pts = [(ax, ay)]
                for ang, L in REST_DIRS:
                    x, y = pts[-1]
                    pts.append((x + L * math.cos(math.radians(ang)), y + L * math.sin(math.radians(ang))))
                prev = [p for p in pts]
            for tick in range(dur):
                t += 1
                # verlet: air moves against body velocity (+ small flutter)
                fl = math.sin(t * 0.37) * 0.06 + math.sin(t * 0.91) * 0.04
                new = [(ax, ay)]
                for k in range(1, len(pts)):
                    x, y = pts[k]; px_, py_ = prev[k]
                    dxv, dyv = (x - px_) * 0.86, (y - py_) * 0.86
                    # drag toward the moving air: body moving +vx means air flows -vx
                    air_x = -vx * 0.55 - wind
                    air_y = -vy * 0.30
                    k_drag = 0.035 * k
                    nx = x + dxv + (air_x - dxv) * k_drag + fl * k * 0.4
                    ny = y + dyv + 0.22 + (air_y - dyv) * k_drag * 0.5
                    new.append((nx, ny))
                # constraints: fixed segment lengths, cape stays behind the body
                for it in range(4):
                    new[0] = (ax, ay)
                    for k in range(1, len(new)):
                        x0, y0 = new[k - 1]; x1, y1 = new[k]
                        L = REST_DIRS[k - 1][1]
                        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
                        if -90 < ang < 76:
                            ang = 76
                        new[k] = (x0 + L * math.cos(math.radians(ang)), y0 + L * math.sin(math.radians(ang)))
                prev = pts
                pts = new
                if tick == 0 and (lp == (loops - 1 if anim.get('loop') else 0)):
                    out[fi] = list(pts)
    for fi, (dur, pose) in enumerate(frames):
        ch = out[fi]
        for k in range(4):
            (x0, y0), (x1, y1) = ch[k], ch[k + 1]
            ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
            pose['cape%d!' % k] = ang - REST_DIRS[k][0]
        lf, lb = pose.get('legF', 0), pose.get('legB', 0)
        pose['tabard'] = 0.6 * min(lf, lb, 0) + 0.15 * max(lf, lb, 0) - 0.25 * pose.get('torso', 0) * 0
    return anim


def _sector(ang, lo, hi):
    """clamp angle (deg) into the arc lo..hi (lo < hi, measured clockwise), to the nearest edge"""
    a = lo + (ang - lo) % 360.0
    if a <= hi:
        return a
    return hi if (a - hi) < (lo + 360.0 - a) else lo


def _simulate_soft(skel, anim, loops=3, wind=0.0):
    from rig import apply
    frames = anim['frames']
    loop = bool(anim.get('loop'))
    n = len(frames)
    fvel = anim.get('fvel') or [anim.get('vel', (0, 0))] * n
    body = []
    for dur, pose in frames:
        bones = skel.solve(pose)
        M, tacc = bones['torso']
        body.append((apply(M, J['cape0']), math.degrees(tacc)))
    pts = prev = None
    out = [None] * n
    t = 0
    nl = loops if loop else 1
    floor = -0.6
    for lp in range(nl):
        for fi, (dur, pose) in enumerate(frames):
            (ax1, ay1), tw1 = body[fi]
            if fi > 0:
                (ax0, ay0), tw0 = body[fi - 1]
            elif loop and lp > 0:
                (ax0, ay0), tw0 = body[-1]
            else:
                (ax0, ay0), tw0 = body[fi]
            if pts is None:
                pts = [(ax1, ay1)]
                for ang, L in REST_DIRS:
                    x, y = pts[-1]
                    pts.append((x + L * math.cos(math.radians(ang)), y + L * math.sin(math.radians(ang))))
                prev = list(pts)
            vx, vy = fvel[fi]
            ease_n = min(3, dur)
            cap = min(dur - 1, max(0, dur // 2))
            for tick in range(dur):
                t += 1
                u = min(1.0, (tick + 1) / ease_n)
                u = u * u * (3 - 2 * u)
                ax, ay = ax0 + (ax1 - ax0) * u, ay0 + (ay1 - ay0) * u
                tw = tw0 + (tw1 - tw0) * u
                # the cloth is carried along with most of the body's in-place motion (less whip)
                dax, day = ax - pts[0][0], ay - pts[0][1]
                for k in range(1, len(pts)):
                    f, fy = 0.5 - 0.05 * k, 0.74 - 0.05 * k     # vertical in-place moves whip less
                    pts[k] = (pts[k][0] + dax * f, pts[k][1] + day * fy)
                    prev[k] = (prev[k][0] + dax * f, prev[k][1] + day * fy)
                fl = math.sin(t * 0.37) * 0.06 + math.sin(t * 0.91) * 0.04
                new = [(ax, ay)]
                for k in range(1, len(pts)):
                    x, y = pts[k]; px_, py_ = prev[k]
                    dxv, dyv = (x - px_) * 0.86, (y - py_) * 0.86
                    air_x = -vx * 0.55 - wind
                    air_y = -vy * 0.30
                    kd = 0.035 * k
                    nx = x + dxv + (air_x - dxv) * kd + fl * k * 0.4
                    ny = y + dyv + 0.22 + (air_y - dyv) * kd * 0.5
                    new.append((nx, ny))
                for it in range(4):
                    new[0] = (ax, ay)
                    pa = None
                    for k in range(1, len(new)):
                        x0, y0 = new[k - 1]; x1, y1 = new[k]
                        L = REST_DIRS[k - 1][1]
                        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
                        if it == 0:                 # weak return toward hanging (once per tick)
                            rest = REST_DIRS[k - 1][0] + tw * 0.5
                            ang += ((rest - ang + 180.0) % 360.0 - 180.0) * 0.01
                        if pa is not None:          # limited bend between segments
                            d = (ang - pa + 180.0) % 360.0 - 180.0
                            ang = pa + max(-36.0, min(36.0, d))
                        lo = 80.0 + tw * (0.9, 0.55, 0.3, 0.15)[k - 1]
                        ang = _sector(ang, lo, lo + 140.0)
                        nx, ny = x0 + L * math.cos(math.radians(ang)), y0 + L * math.sin(math.radians(ang))
                        if ny > floor:              # lie on the floor rather than sink into it
                            ny = floor
                            ddx = math.sqrt(max(L * L - (ny - y0) ** 2, 0.0))
                            nx = x0 - ddx if nx <= x0 else x0 + ddx
                            ang = math.degrees(math.atan2(ny - y0, nx - x0))
                        new[k] = (nx, ny)
                        pa = ang
                prev = pts
                pts = new
                if tick == cap and lp == nl - 1:
                    out[fi] = list(pts)
    for fi, (dur, pose) in enumerate(frames):
        chn = out[fi]
        for k in range(4):
            (x0, y0), (x1, y1) = chn[k], chn[k + 1]
            ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
            pose['cape%d!' % k] = ang - REST_DIRS[k][0]
        lf, lb = pose.get('legF', 0), pose.get('legB', 0)
        pose['tabard'] = 0.6 * min(lf, lb, 0) + 0.15 * max(lf, lb, 0)
    return anim
