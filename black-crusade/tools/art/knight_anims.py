# Knight animation set (heroes Erne/Sein, demon Erne).  Frames are explicit key poses with
# durations in 60 Hz ticks, so the JS simulation can share the exact timing (exported JSON).
# Pose keys: bone deltas in degrees (+ = clockwise on screen), 'bone!' absolute rotation,
# 'root': (dx, dy) body offset, 'z': {group: z offset}.  Cape/tabard are filled in by simulate().
import math
from humanoid import J

# ---------------------------------------------------------------- base stances
def guard(w):
    if w == 'great':
        return {'armF': -20, 'foreF': -55, 'armB': -35, 'foreB': -50, 'weapon!': -62, 'torso': 4,
                'legF': -14, 'shinF': 4, 'legB': 16, 'shinB': 8, 'footB': -6, 'root': (0, 0.6)}
    if w == 'rapier':
        return {'armF': -62, 'foreF': -22, 'armB': 25, 'foreB': -70, 'weapon!': -12, 'torso': 2,
                'legF': -16, 'shinF': 6, 'legB': 18, 'shinB': 6, 'footB': -6}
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
    return A


# ---------------------------------------------------------------- secondary motion
REST_DIRS = []
_cp = [J['cape0'], J['cape1'], J['cape2'], J['cape3'], (-5.0, -8.6)]
for i in range(4):
    dx, dy = _cp[i + 1][0] - _cp[i][0], _cp[i + 1][1] - _cp[i][1]
    REST_DIRS.append((math.degrees(math.atan2(dy, dx)), math.hypot(dx, dy)))


def simulate(skel, anim, loops=3, wind=0.0):
    """fill cape*/tabard angles for each frame of anim (in place)."""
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
