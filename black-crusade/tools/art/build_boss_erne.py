# Demon Erne (마왕 에른), the first encounter (B-VER-B01, cycle 2): render his sheets into atlases and write
# js/data/anim_erne.js (frame timing shared with the simulation, hit windows, hit boxes, blade tips, chest light).
#   usage: python3 build_boss_erne.py [key,key,...] [--sheets]     (default: every sheet; --sheets also writes
#          zoomed contact sheets to /tmp/erne/ for review)
# Sheets:
#   boss_erne_long / boss_erne_great / boss_erne_rapier  one per form of the record (BC.erneRecord().form): the
#       player's own cycle-1 motions of that form (knight_anims.py poses on the same skeleton, 1.29x), re-timed
#       to MJ's windups, plus the boss-only moves (the lowered-point dash, the double plant, the retreat)
#   boss_erne_fx   the floor resonance wave (A03), the vibrating sword-tip ring, the dark he steps into (PIL)
# Look: tools/art/erne_demon.py (shared with his giant final form).
#
# Anims (every form):
#   idle walk hurt stagger | oath (A01 낯익은 서약베기: the form's heavy / rapier cut, a shoulder freeze where the
#   swords ring) | step (A02 한걸음 단죄: point lowered, then the form's charged release / rapier lunge as a fixed
#   dash) | break (A03 공명 꺾기: two plants of the sword, the second kneeling like at a rest altar) | execute
#   (A04 멈춘 처형: overhead, the chest light shrinks, the chop) | listen, chest (phase cues) | finisher_hold,
#   pause, look_away, backstep, walk_slow, draw (the end and the entrance)
# Per frame exports: tips [tipX, tipY, baseX, baseY] of the broken blade and chest [x, y] of the grail light
# (body px from the feet, facing right). Timings (ticks): oath 60/9/60, step 72/12/69, break 84 + 39 / 66,
# execute 108/9/90 (MJ windup / active / recovery x 60).
import json, math, os, sys, time
from PIL import Image, ImageDraw
import atlas
import knight_anims as KA
from knight_anims import (P, KP, arm_ik, two_hand, polar, tip_to, legs_ik, grounded, _fist_chest, GRIP2, HC,
                          mirror_legs, bone_pt)
from rig import blend
import erne_demon as ED

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT_JS = os.path.join(ROOT, 'js', 'data', 'anim_erne.js')
SCRATCH = '/tmp/erne'
K = ED.K
RBOX = (-84, -124, 196, 130)          # render window (scaled px, feet at 0)
FORMS = ('long', 'great', 'rapier')
STAND = legs_ik(3, -4, 0.5, 0, 4)


# ------------------------------------------------------------------ pose helpers (rest figure px)
def cp(p):
    q = dict(p)
    if 'z' in q:
        q['z'] = dict(q['z'])
    return q


def grip(p, w):
    """both hands on the grip (the great sword always; the others for the plants and the execute)"""
    two_hand(p, GRIP2[w])
    return p


def low_tip(p, w, y=-1.0, back=False):
    """blade angle that puts the broken tip at height y (in front: back=False)"""
    L = ED.blade_tip(w)
    lo, hi = (92.0, 178.0) if back else (2.0, 88.0)
    q = dict(p)
    for _ in range(30):
        mid = (lo + hi) / 2
        q['weapon!'] = mid
        ty = bone_pt(q, 'weapon', (HC['F'][0] + L, HC['F'][1]))[1]
        if (ty > y) == back:
            lo = mid
        else:
            hi = mid
    p['weapon!'] = round((lo + hi) / 2, 2)
    return p


def plant(p, w, tx, ang=84.0):
    """sword planted point-down: the broken tip just touching the floor at x = tx (body px)"""
    L = ED.blade_tip(w)
    p['weapon!'] = ang
    a = math.radians(ang)
    hx, hy = tx - L * math.cos(a), 0.4 - L * math.sin(a)
    for _ in range(3):
        arm_ik(p, 'F', (hx, hy), 'down')
        tip = bone_pt(p, 'weapon', (HC['F'][0] + L, HC['F'][1]))
        hx += tx - tip[0]; hy += 0.4 - tip[1]
    grip(p, w)
    return p


def seg(pose, w):
    """(tip, base) of the broken blade, scaled px"""
    L0, L1 = ED.BLADE0[w], ED.blade_tip(w)
    t = bone_pt(pose, 'weapon', (HC['F'][0] + L1, HC['F'][1]))
    b = bone_pt(pose, 'weapon', (HC['F'][0] + L0, HC['F'][1]))
    return (t[0] * K, t[1] * K), (b[0] * K, b[1] * K)


def chest_pt(pose):
    x, y = bone_pt(pose, 'torso', ED.CHEST)
    return [round(x * K, 1), round(y * K, 1)]


def walk_legs(src, i):
    """legs + root of frame i of the player's walk cycle"""
    f = src['walk']['frames'][i][1]
    return {k: f[k] for k in ('legF', 'shinF', 'footF', 'legB', 'shinB', 'footB', 'root') if k in f}


def fr(dur, pose, glow=None, vel=None):
    return (dur, pose, glow, vel)


# ------------------------------------------------------------------ the anims of one form
def boss_anims(w):
    A = KA.anims(w)
    g = KA.guard(w)
    idle0 = cp(A['idle']['frames'][0][1])
    F = lambda name, i: cp(A[name]['frames'][i][1])
    out = {}

    def anim(name, frames, loop=False, hit=None, hits=None, vel=(0, 0), lit=()):
        out[name] = dict(loop=loop, frames=frames, hit=hit, hits=hits, vel=vel, lit=list(lit))

    # ---- idle / walk / hurt: the player's own (the guard walk: the guard on the walk cycle's legs, slower)
    anim('idle', [fr(d, cp(p)) for d, p in A['idle']['frames']], loop=True)
    wf = []
    for i in range(8):
        p = cp(g)
        p.update(walk_legs(A, i))
        p['torso'] = g.get('torso', 0) + 2
        p['head'] = g.get('head', 0) - 1
        if w == 'great':
            grip(p, w)
        wf.append(fr(8, p))
    anim('walk', wf, loop=True, vel=(0.9, 0))
    anim('hurt', [fr(d, cp(p)) for d, p in A['hurt']['frames']])

    # ---- the chest clutch (the betrayal's pain pose, sword lowered): stagger and the phase-3 cue
    def clutch(tor=16, hd=14, legs=None, rx=0.0):
        p = KP(legs or legs_ik(5, -7, 1.2, 0, 8), torso=tor, head=hd, hf=(98, 13.2), root=(rx, 0), gnd=True)
        _fist_chest(p)
        return low_tip(p, w, -1.0, back=True)
    anim('stagger', [fr(4, F('hurt', 0)), fr(10, F('hurt', 1)), fr(36, clutch(rx=-1.0), 1.7),
                     fr(20, clutch(20, 20, legs_ik(3, -8, 2.2, 0, 12), -1.6), 1.25), fr(14, cp(idle0))], lit=['foreB', 'handB'])

    # ---- A01 낯익은 서약베기: the form's heavy (rapier: its cut), the shoulders freeze while the swords ring
    if w in ('long', 'great'):
        H = A['heavy']['frames']
        hp = [cp(p) for _, p in H]
        fz = cp(hp[1])
        if w == 'great':
            oath = [fr(16, hp[0]), fr(22, cp(fz), 1.5), fr(12, cp(fz), 1.25), fr(8, cp(fz)), fr(2, hp[2]),
                    fr(5, hp[3], 1.3), fr(4, hp[4]), fr(30, hp[5]), fr(18, hp[6]), fr(12, cp(idle0))]
        else:
            oath = [fr(16, hp[0]), fr(22, cp(fz), 1.5), fr(12, cp(fz), 1.25), fr(8, cp(fz)), fr(2, hp[2]),
                    fr(5, hp[3], 1.3), fr(4, hp[4]), fr(34, hp[5]), fr(26, cp(idle0))]
        anim('oath', oath, hit=(5, 7), vel=(1.2, 0))
    else:
        a3 = [cp(p) for _, p in A['a3']['frames']]
        oath = [fr(16, blend(idle0, a3[0], 0.55)), fr(22, cp(a3[0]), 1.5), fr(12, cp(a3[0]), 1.25), fr(10, cp(a3[0])),
                fr(5, a3[1], 1.3), fr(4, a3[2]), fr(30, a3[3]), fr(18, a3[4]), fr(12, cp(idle0))]
        anim('oath', oath, hit=(4, 6), vel=(1.0, 0))

    # ---- A02 한걸음 단죄: the point drops toward the floor, the weight goes back, then the dash
    def lowered(legs, tor, hd, hf, y):
        p = KP(legs, torso=tor, head=hd, hf=hf, gnd=True)
        low_tip(p, w, y, back=False)
        if w != 'rapier':
            grip(p, w)
        else:
            arm_ik(p, 'B', polar(p, 'B', -150, 11.6), 'down')
        return p
    lw1 = lowered(legs_ik(9, -11, 2.4, -4, 18), 5, -3, (60, 11.8), -2.0)
    lw2 = lowered(legs_ik(10, -13, 3.6, -6, 28), 9, -5, (64, 12.2), -1.2)
    if w == 'rapier':
        hv = [cp(p) for _, p in A['heavy']['frames']]
        strike = [fr(6, hv[3], 1.3, (6.5, 0)), fr(6, hv[4], None, (5.0, 0)), fr(40, hv[5], None, (1.5, 0))]
    else:
        rl = [cp(p) for _, p in A['release']['frames']]
        strike = [fr(6, rl[1], 1.3, (6.5, 0)), fr(6, rl[2], None, (5.0, 0)), fr(40, rl[3], None, (1.5, 0))]
    anim('step', [fr(14, blend(idle0, lw1, 0.5)), fr(30, lw1), fr(28, lw2, 1.3)] + strike + [fr(29, cp(idle0))],
         hit=(3, 5))

    # ---- A03 공명 꺾기: the sword turned point-down and raised, two plants (the second kneeling)
    def up(hf, tor, hd, legs=None):
        p = KP(legs or legs_ik(5, -9, 1.0, 0, 8), torso=tor, head=hd, hf=hf, gnd=True)
        p['weapon!'] = 90
        return grip(p, w)
    r1 = up((-30, 11.4), -3, -4)
    if w == 'great':   # the long blade hangs in front of him: hands forward of the helm, not over it
        r2 = up((-54, 13.6), -7, -10)
        r2b = up((-57, 13.7), -8, -11)
    else:
        r2 = up((-78, 13.2), -7, -10)
        r2b = up((-80, 13.3), -8, -11)
    pl1 = KP(legs_ik(4, -16, 7.6, 0, 44), torso=22, head=8, gnd=True)
    plant(pl1, w, 13.0, 82)
    pull = KP(legs_ik(5, -14, 5.2, 0, 34), torso=8, head=0, hf=(16, 11.0), gnd=True)
    pull['weapon!'] = 90
    grip(pull, w)
    kn = cp(A['kneel']['frames'][0][1])
    kn['torso'] = 22; kn['head'] = 12
    plant(kn, w, 11.5, 86)
    anim('break', [fr(24, blend(idle0, r1, 0.7)), fr(30, r2, 0.8), fr(30, r2b, 0.6), fr(9, pl1, 1.8), fr(14, cp(pl1), 1.3),
                   fr(16, pull, 0.8), fr(9, kn, 1.9), fr(30, cp(kn), 1.4), fr(36, blend(kn, idle0, 0.6))],
         hits=[(3, 4), (6, 7)])

    # ---- A04 멈춘 처형: overhead (long a3 / great a2 / rapier raised high), the chest light shrinks, the chop
    if w == 'long':
        a = [cp(p) for _, p in A['a3']['frames']]
        raise0, raised, swing, chop, follow, end = a[0], a[1], a[2], a[3], a[4], a[5]
    elif w == 'great':
        a = [cp(p) for _, p in A['a2']['frames']]
        raise0, raised, swing, chop, follow, end = a[0], a[1], a[2], a[3], a[4], a[5]
    else:
        a = [cp(p) for _, p in A['a3']['frames']]
        raised = KP(legs_ik(6, -10, 1.4, 0, 10), torso=-8, head=-10, hf=(-96, 13.4), hb=(-60, 11.0), gnd=True)
        raised['weapon!'] = -112
        raise0 = KP(legs_ik(5, -9, 1.0, 0, 8), torso=-4, head=-6, hf=(-58, 12.4), hb=(-40, 10.0), gnd=True)
        raise0['weapon!'] = -84
        swing = KP(legs_ik(7, -10, 1.8, 0, 12), torso=4, head=-4, hf=(-46, 13.8), hb=(-100, 10.0), gnd=True)
        swing['weapon!'] = -58
        chop, follow, end = a[1], a[2], a[3]
    tr = cp(raised); tr['root'] = (tr.get('root', (0, 0))[0], tr.get('root', (0, 0))[1] + 0.35)
    anim('execute', [fr(20, raise0, 0.9), fr(34, cp(raised), 0.72), fr(30, cp(tr), 0.55), fr(22, cp(raised), 0.42),
                     fr(2, swing, 0.42), fr(5, chop, 1.8), fr(4, follow, 1.4), fr(50, end), fr(40, cp(idle0))],
         hit=(5, 7), vel=(0.8, 0))

    # ---- phase cues: 15 s he lowers the sword and listens; 30 s the chest answers, he looks away
    lis0 = KP(STAND, torso=2, head=4, hf=(66, 13.2), gnd=True)
    low_tip(lis0, w, -1.0, back=False)
    if w == 'great':
        grip(lis0, w)
    lis1 = cp(lis0); lis1['head'] = 16; lis1['torso'] = 4
    anim('listen', [fr(14, blend(idle0, lis0, 0.8)), fr(36, lis1, 1.2), fr(16, blend(lis1, idle0, 0.5))])
    ch0 = clutch(10, 8, STAND)
    ch1 = clutch(12, 30, STAND)
    anim('chest', [fr(16, ch0, 1.9), fr(40, ch1, 1.35), fr(20, blend(ch1, idle0, 0.55), 1.0)], lit=['foreB', 'handB'])

    # ---- the end: the raised sword held over the knight, stopped, the look away, the steps back, the walk away
    t2 = cp(raised); t2['root'] = (t2.get('root', (0, 0))[0], t2.get('root', (0, 0))[1] + 0.3)
    anim('finisher_hold', [fr(12, cp(raised), 0.5), fr(12, t2, 0.45)], loop=True)
    sl = cp(raised)
    for k in ('armF', 'foreF', 'armB', 'foreB'):
        if k in sl:
            sl[k] = sl[k] + 6
    sl['weapon!'] = sl.get('weapon!', 0) + 8
    if w == 'great':
        grip(sl, w)
    anim('pause', [fr(20, cp(raised), 1.9), fr(46, sl, 1.3)])
    la0 = KP(STAND, torso=4, head=8, hf=(52, 12.0), gnd=True)
    low_tip(la0, w, -6.0, back=False)
    la1 = KP(STAND, torso=6, head=30, hf=(90, 13.4), gnd=True)
    low_tip(la1, w, -0.8, back=False)
    if w == 'great':
        grip(la0, w); grip(la1, w)
    anim('look_away', [fr(20, la0, 1.0), fr(60, la1, 0.9)])
    ws = A['walk_slow']['frames']
    bs = []
    for j, i in enumerate((6, 4, 2, 0)):          # the walk cycle backwards: steps back, still facing the knight
        p = cp(ws[i][1])
        p['head'] = 18
        bs.append(fr(8, p, None, (-0.7, 0)))
    anim('backstep', bs, loop=True, vel=(-0.7, 0))
    anim('walk_slow', [fr(d, cp(p)) for d, p in ws], loop=True, vel=(0.7, 0))
    anim('draw', [fr(8, cp(ws[0][1])), fr(8, blend(ws[0][1], idle0, 0.5)), fr(14, cp(idle0))])

    # the great sword stays in both hands whenever it is held in front
    if w == 'great':
        for name in ('idle', 'hurt', 'draw'):
            for f in out[name]['frames']:
                grip(f[1], w)
    return out


# ------------------------------------------------------------------ render one form
def pulse(t, period):
    return 1.0 + 0.2 * math.sin(2 * math.pi * t / period)


def blade_box(segs, hw):
    xs, ys = [], []
    for (tx, ty), (bx, by) in segs:
        L = math.hypot(tx - bx, ty - by) or 1.0
        nx, ny = -(ty - by) / L * hw, (tx - bx) / L * hw
        for px, py in ((tx, ty), (bx, by)):
            xs += [px + nx, px - nx]; ys += [py + ny, py - ny]
    x0, y0, x1, y1 = math.floor(min(xs)), math.floor(min(ys)), math.ceil(max(xs)), math.ceil(max(ys))
    return [int(x0), int(y0), int(x1 - x0), int(y1 - y0)]


def sheet_form(w):
    base = ED.build_demon(w)                 # 48 px rig: cloth simulation, tips
    big = ED.scaled(base)                    # 62 px: rendering
    hw = {'long': 1.3, 'great': 2.1, 'rapier': 0.8}[w] * K
    frames, meta = [], {}
    for name, a in boss_anims(w).items():
        sim = {'loop': a['loop'], 'vel': a['vel'], 'frames': [(f[0], f[1]) for f in a['frames']]}
        if any(f[3] is not None for f in a['frames']):
            sim['fvel'] = [f[3] if f[3] is not None else a['vel'] for f in a['frames']]
        KA.simulate(base.skel, sim, soft=True)
        total = sum(f[0] for f in a['frames'])
        period = total if a['loop'] else 54
        lit = set(a['lit'])
        t = 0
        fl, tips, chest = [], [], []
        for i, (dur, pose, glow, _) in enumerate(a['frames']):
            s = glow if glow is not None else pulse(t + dur / 2, period)
            t += dur
            p = ED.scale_pose(pose)
            p['scale'] = dict(p.get('scale') or {}, grail=(s, s))
            front = pose.get('z', {})
            saved = [(sh, sh.dim) for sh in big.shapes if sh.bone in lit and front.get(sh.bone, 0) > 0]
            for sh, _ in saved:
                sh.dim = 0.0
            im = big.render(p, RBOX)
            for sh, d in saved:
                sh.dim = d
            fn = '%s/%d' % (name, i)
            frames.append((fn, im))
            fl.append([fn, int(dur)])
            (tx, ty), (bx, by) = seg(pose, w)
            tips.append([round(tx, 1), round(ty, 1), round(bx, 1), round(by, 1)])
            chest.append(chest_pt(pose))
        ent = {'loop': bool(a['loop']), 'frames': fl, 'tips': tips, 'chest': chest}
        wins = a['hits'] or ([a['hit']] if a['hit'] else None)
        if wins:
            ent['hit'] = list(wins[0])
            if a['hits']:
                ent['hits'] = [list(h) for h in a['hits']]
            segs = []
            for i0, i1 in wins:
                if i0 > 0:
                    p0, p1 = a['frames'][i0 - 1][1], a['frames'][i0][1]
                    for u in (0.5, 0.75):
                        segs.append(seg(blend(p0, p1, u), w))
                for i in range(i0, i1):
                    segs.append(seg(a['frames'][i][1], w))
            ent['box'] = blade_box(segs, hw)
        meta[name] = ent
    return frames, meta, (-RBOX[0], -RBOX[1])


# ------------------------------------------------------------------ fx sheet (PIL)
def rgba(h, a=255):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def fx_frames():
    G = ED.PAL['glow']
    frames, meta = [], {}
    W, H = 64, 48                       # canvas; anchor at the bottom centre (32, 46)
    AX, AY = 32, 46

    def canvas():
        return Image.new('RGBA', (W, H), (0, 0, 0, 0))

    # wave: the floor answers the plant - a sheet of cold light rises along 44 px of floor and breaks up
    import random
    rnd = random.Random(7)
    cols = [(x, rnd.random(), rnd.random()) for x in range(-22, 23)]
    wl = []
    for i, (dur, hmax, fade) in enumerate(((2, 4, 0), (2, 14, 0), (3, 26, 0), (3, 30, 0.15), (3, 26, 0.4), (4, 18, 0.65), (4, 10, 0.85))):
        im = canvas(); d = ImageDraw.Draw(im)
        for x, r1, r2 in cols:
            h = int(hmax * (0.55 + 0.45 * r1) * (1.0 - 0.35 * abs(x) / 22))
            if h <= 0:
                continue
            gap = fade > 0 and r2 < fade
            for y in range(h):
                if gap and y > h * 0.4:
                    break
                k = y / max(1, h)
                c = G[3] if k < 0.25 else G[2] if k < 0.55 else G[1] if k < 0.85 else G[0]
                if fade > 0.5 and (x + y) % 2:
                    continue
                d.point((AX + x, AY - y), fill=rgba(c))
        d.line([(AX - 22, AY + 1), (AX + 22, AY + 1)], fill=rgba(G[3] if i < 4 else G[1]))
        if fade > 0:
            for _ in range(int(10 * fade)):
                mx, my = rnd.randint(-20, 20), rnd.randint(int(hmax * 0.4), int(hmax * 1.3) + 1)
                d.point((AX + mx, AY - my), fill=rgba(G[2]))
        fn = 'wave/%d' % i
        frames.append((fn, im)); wl.append([fn, dur])
    meta['wave'] = {'loop': False, 'frames': wl}

    # ring: a sword tip shivering - a glint with short tremor arcs that swap sides every frame
    rl = []
    for i in range(6):
        im = canvas(); d = ImageDraw.Draw(im)
        cx, cy = AX, AY - 20
        o = 1 if i % 2 else -1
        d.point((cx, cy), fill=rgba(G[3]))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            d.point((cx + dx, cy + dy), fill=rgba(G[2]))
        r = 3 + (i % 3)
        for k in (-1, 1):
            x = cx + k * r + (o if k > 0 else -o)
            d.line([(x, cy - 2), (x, cy + 2)], fill=rgba(G[2] if i < 4 else G[1]))
        if i < 3:
            d.point((cx + o * (r + 2), cy - 3), fill=rgba(G[1]))
            d.point((cx - o * (r + 2), cy + 3), fill=rgba(G[1]))
        fn = 'ring/%d' % i
        frames.append((fn, im)); rl.append([fn, 3])
    meta['ring'] = {'loop': True, 'frames': rl}

    # mist: the dark he steps into - a pool of shadow on the floor and thin dithered wisps rising out of it
    ml = []
    ink, ink2 = ED.PAL['ink'], ED.PAL['mantle'][1]
    wisps = [(rnd.uniform(-13, 13), rnd.uniform(0.6, 1.4), rnd.uniform(10, 30), rnd.randint(0, 3)) for _ in range(14)]
    for i in range(8):
        im = canvas(); d = ImageDraw.Draw(im)
        grow = min(1.0, (i + 1) / 3)
        fade = 1.0 if i < 4 else 1.0 - (i - 3) / 5
        # the pool: a flat ellipse, solid in the middle, dithered at the rim
        rx, ry = 8 + 12 * grow, 2.2
        for yy in range(int(AY - ry), int(AY + 1)):
            for xx in range(int(AX - rx), int(AX + rx) + 1):
                q = ((xx - AX) / rx) ** 2 + ((yy - AY + 0.5) / ry) ** 2
                if q > 1:
                    continue
                if q > 0.55 and (xx + yy + i) % 2:
                    continue
                d.point((xx, yy), fill=rgba(ink, int(190 * fade)))
        # the wisps: thin columns rising from the pool, thinning (dithered) toward the top
        for k, (wx, sp, ln, ph) in enumerate(wisps):
            if (i + ph) < 1:
                continue
            x = int(round(AX + wx * (0.6 + 0.4 * grow)))
            top = AY - 2 - (ln * grow + i * 2.2 * sp)
            bot = AY - 2 - i * 1.4 * sp
            for yy in range(int(top), int(bot) + 1):
                u = (bot - yy) / max(1.0, bot - top)          # 0 at the root, 1 at the tip
                if u > 0.45 and (yy + i + k) % 2:
                    continue
                if u > 0.8 and (yy + k) % 3:
                    continue
                xo = x + (1 if (yy // 4 + k + i) % 3 == 0 else 0)
                col = ink if u < 0.6 else ink2
                d.point((xo, yy), fill=rgba(col, int((200 - 90 * u) * fade)))
                if u < 0.3 and k % 3 == 0:
                    d.point((xo + 1, yy), fill=rgba(ink, int(150 * fade)))
        fn = 'mist/%d' % i
        frames.append((fn, im)); ml.append([fn, 6])
    meta['mist'] = {'loop': False, 'frames': ml}
    return frames, meta, (AX, AY)


# ------------------------------------------------------------------ save / js / review
def crop_save(key, frames, meta, anchor0):
    bb = None
    for _, im in frames:
        b = im.getbbox()
        if b:
            bb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
    x0, y0, x1, y1 = bb[0] - 1, bb[1] - 1, bb[2] + 1, bb[3] + 1
    frames = [(n, im.crop((x0, y0, x1, y1))) for n, im in frames]
    anchor = [anchor0[0] - x0, anchor0[1] - y0]
    asz = atlas.save(os.path.join(ROOT, 'assets', 'sprites', key + '.png'), frames)
    return {'anchor': anchor, 'size': [x1 - x0, y1 - y0], 'anims': meta}, frames, asz


def contact(key, entry, frames, zoom=3):
    """one row per anim, frames left to right, the floor line and the anchor marked"""
    byname = dict(frames)
    rows = []
    for name, an in entry['anims'].items():
        rows.append([byname[f[0]] for f in an['frames']])
    W, H = entry['size']
    cols = max(len(r) for r in rows)
    M = Image.new('RGBA', (cols * W, len(rows) * H), (86, 92, 104, 255))
    d = ImageDraw.Draw(M)
    ax, ay = entry['anchor']
    for j, r in enumerate(rows):
        d.line([(0, j * H + ay), (cols * W, j * H + ay)], fill=(60, 64, 72, 255))
        for i, im in enumerate(r):
            M.alpha_composite(im, (i * W, j * H))
    M = M.resize((M.width * zoom, M.height * zoom), Image.NEAREST)
    os.makedirs(SCRATCH, exist_ok=True)
    path = os.path.join(SCRATCH, key + '_contact.png')
    M.save(path)
    return path


SHEETS = {
    'boss_erne_long': lambda: sheet_form('long'),
    'boss_erne_great': lambda: sheet_form('great'),
    'boss_erne_rapier': lambda: sheet_form('rapier'),
    'boss_erne_fx': fx_frames,
}


def write_js(entries):
    allv = {}
    if os.path.exists(OUT_JS):
        txt = open(OUT_JS).read()
        try:
            allv = json.loads(txt[txt.index('{}, ') + 4:txt.rindex(');')])
        except Exception:
            allv = {}
    allv.update(entries)
    order = [k for k in SHEETS if k in allv]
    body = ',\n'.join('  %s: %s' % (json.dumps(k), json.dumps(allv[k], separators=(',', ':'))) for k in order)
    with open(OUT_JS, 'w') as f:
        f.write('// generated by tools/art/build_boss_erne.py (demon Erne, the first encounter B-VER-B01, cycle 2)\n')
        f.write('BC.ANIM_MOBS = Object.assign(BC.ANIM_MOBS || {}, {\n' + body + '\n});\n')


def report(key, entry):
    lines = []
    for name, an in entry['anims'].items():
        d = [f[1] for f in an['frames']]
        s = '  %-14s %3d ticks' % (name, sum(d))
        if 'hits' in an or 'hit' in an:
            starts = [sum(d[:i]) for i in range(len(d))]
            wins = an.get('hits') or [an['hit']]
            s += '  act ' + ' '.join('%d-%d' % (starts[i0], starts[i1] if i1 < len(d) else sum(d)) for i0, i1 in wins)
        if 'box' in an:
            s += '  box %s' % an['box']
        lines.append(s)
    return '\n'.join(lines)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    keys = args[0].split(',') if args else list(SHEETS)
    entries = {}
    for k in keys:
        t0 = time.time()
        frames, meta, anchor0 = SHEETS[k]()
        entry, frames, asz = crop_save(k, frames, meta, anchor0)
        entries[k] = entry
        print('%-17s %3d frames  canvas %s anchor %s  atlas %s  %.1fs' % (k, len(frames), entry['size'], entry['anchor'], asz, time.time() - t0))
        print(report(k, entry))
        if '--sheets' in sys.argv:
            print('   contact:', contact(k, entry, frames))
    write_js(entries)
    print('wrote', OUT_JS)
