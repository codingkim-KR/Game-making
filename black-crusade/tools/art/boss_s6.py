# Cycle 2 chapter 6 (R-GAT, the fallen grey gate): the successor gate captain and the props of his last gate.
#
#   boss_captain  R-GAT-B01 문턱 수비대장   4.2 m: Erne-era gate armour gone wrong - slate surcoat, blackened plate, a rank
#                                         tag on the chest strap, a great helm with a narrow visor; on the far arm a broken
#                                         threshold beam as a shield (an iron-banded slab with a slit for the spear, an
#                                         evacuation tag hung on it), in the near hand a narrow spear; the far hand is
#                                         clamped into the evacuation-gate handle (iron collar + lever stub) whose chain
#                                         hangs from his belt.
#   fx_s6         the last evacuation gate (the handle's socket), the two door pillars (open / chain pulled / shut),
#                 the falling evacuation tag, a puff of dust, the shield-push shock.
#
# Built on mobs_human.Fig like the other bosses; nothing in the shared modules is modified. Palette: blackened iron,
# rust, slate cloth, weathered oak, pale tags; no bright red / orange on the character (the pillar warning red is an
# attack warning on purpose).
import math
import mobs_human as mh
from mobs_human import (Fig, Q, stance, breathe, walk_cycle, hurt_pair, std_stagger, T, legs, arms, attack, M, C4, C5)
from mobs_beast import fxshape
from rig import Character, Skeleton
import mobs_c5 as c5

PX_PER_M = 25.5
SX, SY = 2.1, 2.0            # 4.2 m: the 48 px reference figure scaled to ~100 px (helm crest ~ -106 px)


def S(x, y):
    """reference-figure coordinates (48 px knight) -> this figure's px"""
    return (x * SX, y * SY)


def mats_cap():
    m = c5.mats_smuggler()
    m.update({
        'plate': M(['#0d0c10', '#1b1a20', '#2c2a31', '#423f43', '#5d5853', '#7b746c'], cut=[0.22, 0.40, 0.58, 0.78, 0.96],
                   spec=0.28, shine=8, rim=0.28, amb=0.16),
        'plated': M(['#09080b', '#131217', '#1e1d23', '#2d2b31'], cut=C4, amb=0.14),
        'rust': M(['#1c1210', '#33221a', '#4c3424', '#654731', '#7b5c44'], cut=C5, amb=0.2),
        'oak': M(['#15100b', '#271c13', '#3d2c1c', '#57402a', '#725638'], cut=C5, amb=0.22),
        'oakd': M(['#0e0a07', '#1a130d', '#2a1f15', '#3b2c1e'], cut=C4, amb=0.2),
        'sash': M(['#10141a', '#1b222c', '#2a3441', '#3d4a5b', '#55657a'], cut=C5, amb=0.26),
        'sashd': M(['#0b0e12', '#141920', '#1e2630', '#2b3542'], cut=C4, amb=0.24),
        'tagp': M(['#3b3327', '#675a43', '#938261', '#bbaa84', '#d2c39c'], cut=C5, amb=0.36),
        'line': M(['#7d7a72', '#aaa69a', '#cfcbbd', '#eeeadc'], cut=C4, amb=0.6),
    })
    return m


# ------------------------------------------------------------------ the threshold-beam shield (raw px around the far hand)
SHX, SHY = 6.0, 4.0           # the slab centre relative to the far hand centre
SH_PTS = [(-11, -42), (-4, -45), (4, -43), (12, -45), (14, -40), (14, 44), (-11, 44), (-13, 38), (-13, -36)]


def build_cap():
    F = Fig(mats_cap(), sx=SX, sy=SY, skirt=[(-3.0, -23.6), (-4.2, -15.2), (-5.0, -7.0)])
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W; Wb = F.Wb
    F.bone('hchain', 'pelvis', (-3.4, -23.2))
    # ---- back panel of the surcoat (slate, torn hem)
    Pl('skirt0', 'sash', 9, [(-6.0, -24.2), (0.0, -24.2), (-0.2, -15.0), (-7.0, -15.0)], bevel=2.0, group='skirt', dim=0.08)
    Pl('skirt1', 'sash', 9, [(-7.2, -15.8), (-0.2, -15.8), (0.0, -7.0), (-5.6, -6.2), (-6.4, -7.4), (-8.0, -6.8)], bevel=2.0, group='skirt', dim=0.08)
    # ---- the handle chain on the belt (hangs behind the far leg; spun in the 손잡이 사수): chain links + a T handle bar
    for k in range(7):
        E('hchain', 'iron', 17.6, (-3.4 - 0.2 * k, -23.0 + 1.55 * k), 0.5, 0.75, group='hchain', line=(k % 2 == 0))
    A('hchain', 'plate', 17.7, (-5.8, -11.9), (-1.8, -11.9), 0.5, group='hchain')
    A('hchain', 'plate', 17.7, (-3.8, -11.9), (-3.8, -8.6), 0.55, group='hchain')
    E('hchain', 'rust', 17.8, (-3.8, -8.4), 0.8, 0.8, group='hchain', line=False)
    # ---- legs: heavy plate, rust at the knees
    legs(F, 'plate', 'plate', 'plate', greave='plate', rth=(2.9, 2.5), rsh=(2.4, 2.0), big_boot=1.15)
    for side, z, dim in (('B', 10.7, mh.FAR), ('F', 24.7, 0.0)):
        kx = 1.2 if side == 'F' else -1.3
        Pl('leg' + side, 'plate', z, [(-1.6, -21.8), (3.8, -21.4), (3.6, -14.4), (-1.2, -14.8)], bevel=1.2, dim=dim)
        A('leg' + side, 'plated', z + 0.1, (-1.2, -18.0), (3.6, -17.8), 0.3, line=False, dim=dim)
        E('shin' + side, 'plate', z + 0.6, (kx + 0.9, -12.1), 2.4, 2.1, dim=dim)
        E('shin' + side, 'rust', z + 0.7, (kx + 1.0, -11.6), 1.2, 0.9, dim=dim, line=False)
    # ---- far arm (holds the shield, clamped to the gate handle): plate sleeve, iron collar, lever stub
    arms(F, 'plate', 'plate', 'plate', near=False, rup=(2.4, 2.1), rfo=(2.2, 1.9))
    E('armB', 'plate', 8.6, (-1.2, -34.6), 3.4, 2.6, dim=mh.FAR)
    E('foreB', 'rust', 8.4, (-1.2, -24.0), 2.5, 1.7, dim=mh.FAR, line=False)
    A('foreB', 'plated', 8.5, (-1.4, -23.4), (-1.0, -21.2), 2.6, dim=mh.FAR)       # the collar
    A('foreB', 'brass', 8.6, (-1.4, -23.1), (-1.0, -21.6), 0.4, dim=mh.FAR, line=False)
    A('foreB', 'plate', 8.55, (-1.0, -21.0), (-0.6, -15.6), 0.9, dim=mh.FAR)       # the lever stub down from the fist
    E('foreB', 'rust', 8.6, (-0.6, -15.4), 1.0, 1.0, dim=mh.FAR, line=False)
    # ---- breastplate + surcoat: slate, pale vertical threshold bar, rank tag on a strap
    Pl('torso', 'plate', 19, [(-6.2, -38.6), (2.8, -39.2), (6.2, -36.2), (7.0, -30.6), (6.0, -23.8), (-5.4, -23.6),
                              (-6.9, -29.0), (-7.3, -34.8)], bevel=3.4)
    A('torso', 'plated', 19.2, (2.8, -38.6), (4.4, -31.0), 0.32, line=False)
    Pl('torso', 'sash', 19.4, [(-5.8, -31.6), (6.4, -32.4), (6.8, -29.6), (5.8, -23.8), (-5.2, -23.6), (-6.3, -28.6)], bevel=1.6)
    A('torso', 'rust', 19.6, (-5.6, -31.8), (6.6, -32.6), 0.34, line=False)
    Pl('torso', 'plate', 20.4, [(-4.0, -40.4), (2.2, -40.6), (3.8, -38.0), (-4.4, -37.6)], bevel=1.2)         # gorget
    A('torso', 'leather', 20.8, (-5.4, -38.0), (5.4, -29.6), 0.55)                                          # strap
    c5.cargo_tag(F, 'torso', 21.0, 4.0, -28.6, w=1.9, h=2.6, rot=-8, mat='tagp', string=False)             # the rank tag
    Pl('pelvis', 'plate', 18.5, [(-5.4, -25.0), (5.0, -25.0), (5.6, -17.4), (-5.6, -17.4)], bevel=1.6)
    for yy in (-21.6, -19.0):
        A('pelvis', 'plated', 18.7, (-5.2, yy), (5.2, yy), 0.28, line=False)
    Pl('pelvis', 'leather', 21, [(-5.6, -25.8), (5.6, -25.8), (5.8, -23.4), (-5.7, -23.4)], bevel=1.0)
    E('pelvis', 'iron', 21.3, (-3.4, -24.6), 0.9, 0.9, line=False)                                          # the chain's ring
    # front tabard: slate, a pale bar, ragged hem
    Pl('tabard', 'sash', 27, [(-1.8, -23.6), (6.4, -23.6), (6.8, -14.0), (6.2, -8.4), (4.6, -9.4), (3.0, -7.6), (1.2, -9.2), (-0.4, -7.8), (-1.6, -9.6), (-2.6, -14.0)], bevel=2.0)
    A('tabard', 'line', 27.2, (2.4, -22.8), (2.6, -9.6), 0.5, line=False, flat_shade=1)
    A('tabard', 'sashd', 27.15, (-1.2, -22.6), (-1.6, -10.8), 0.4, line=False, flat_shade=1)
    # ---- head: great helm, narrow visor, a short bristle crest, a worn chin strap
    A('head', 'plate', 29, (0.2, -38.8), (0.4, -36.0), 2.9)
    E('head', 'plate', 33, (0.2, -43.8), 4.7, 5.2)
    Pl('head', 'plate', 33.4, [(0.6, -47.0), (4.6, -46.8), (5.8, -44.0), (5.6, -40.4), (3.2, -38.4), (0.8, -39.4)], bevel=1.4)
    A('head', 'dark', 33.7, (1.4, -44.6), (5.6, -44.4), 0.5, line=False)
    E('head', 'eye', 33.9, (4.4, -44.5), 0.5, 0.45, line=False)
    for (x, y) in ((3.4, -41.4), (4.4, -41.7), (3.9, -40.3)):
        E('head', 'dark', 33.8, (x, y), 0.26, 0.26, line=False)
    Pl('head', 'plate', 32.6, [(-4.2, -49.0), (-0.6, -51.0), (2.6, -50.4), (2.8, -48.4), (-4.0, -47.0)], bevel=0.8)        # the crest
    for k in range(5):
        A('head', 'rust', 32.5, (-3.4 + k * 1.3, -50.0 - (k % 2) * 0.6), (-3.6 + k * 1.3, -52.6 - (k % 2) * 1.0), 0.34, line=False)
    A('head', 'rust', 33.95, (-4.4, -40.0), (5.4, -40.2), 0.4, line=False)
    A('head', 'plated', 33.6, (-3.4, -47.4), (-4.4, -41.0), 0.3, line=False)
    # ---- near arm: plate, big pauldron
    arms(F, 'plate', 'plate', 'plate', far=False, rup=(2.4, 2.1), rfo=(2.2, 1.9))
    E('armF', 'plate', 41, (0.6, -35.0), 4.0, 3.2)
    E('armF', 'plate', 41.2, (1.0, -32.4), 3.4, 1.7)
    A('armF', 'rust', 41.3, (-2.8, -36.4), (3.8, -36.0), 0.5, line=False)
    E('foreF', 'plate', 41.4, (1.8, -26.6), 2.4, 2.0)
    # ---- the spear (raw px from the near hand): a shaft from a rear butt to a leaf head; shaft front + head = the hit group
    A('weapon', 'oak', 41.5, W(-34.0, 0), W(44.0, 0), 1.35, raw=True, group='spear', line=False)
    E('weapon', 'iron', 41.6, W(-35.0, 0), 1.6, 1.6, raw=True, group='spear')
    A('weapon', 'iron', 41.7, W(8.0, 0), W(10.0, 0), 1.7, raw=True, group='spear', line=False)       # rings by the hand
    A('weapon', 'oak', 41.5, W(44.0, 0), W(100.0, 0), 1.35, raw=True, group='spearhead', line=False)
    A('weapon', 'iron', 41.8, W(96.0, 0), W(103.0, 0), 1.9, raw=True, group='spearhead')
    A('weapon', 'rust', 41.85, W(97.0, 0), W(98.5, 0), 1.9, raw=True, group='spearhead', line=False)
    Pl('weapon', 'blade', 42.2, [W(102.0, -1.6), W(112.0, -4.6), W(124.0, 0), W(112.0, 4.6), W(102.0, 1.6)], raw=True,
       bevel=1.4, group='spearhead')
    A('weapon', 'plated', 42.3, W(104.0, 0), W(120.0, 0), 0.4, raw=True, group='spearhead', line=False, flat_shade=1)
    F.tip = ('weapon', W(124.0, 0), W(56.0, 0))
    # ---- the threshold-beam shield on the far hand (between the body and the near arm)
    hx, hy = F.hcB[0] + SHX, F.hcB[1] + SHY

    def add(kind, mat, z, group='shield', **geo):
        g = dict(geo)
        if kind == 'poly':
            g['pts'] = [(hx + x, hy + y) for x, y in g['pts']]
        elif kind == 'capsule':
            g['p0'] = (hx + g['p0'][0], hy + g['p0'][1]); g['p1'] = (hx + g['p1'][0], hy + g['p1'][1])
        else:
            g['c'] = (hx + g['c'][0], hy + g['c'][1])
        kw = {k: g.pop(k) for k in ('bevel', 'line', 'flat_shade') if k in g}
        F.ch.add('shield', kind, mat, z, group=group, **kw, **g)
    z = 35
    add('poly', 'oak', z, pts=SH_PTS, bevel=2.4)
    for xx in (-6.0, 2.0, 9.0):                                                         # plank seams
        add('capsule', 'oakd', z + 0.1, p0=(xx, -40.0), p1=(xx + 0.4, 42.0), r0=0.4, r1=0.4, line=False, flat_shade=1)
    for yy in (-30.0, 22.0):                                                            # iron bands
        add('poly', 'plate', z + 0.3, pts=[(-13, yy), (14, yy - 0.6), (14, yy + 5.4), (-13, yy + 5.0)], bevel=0.9)
        for xx in (-9.0, 0.0, 9.0):
            add('ellipse', 'brass', z + 0.4, c=(xx, yy + 2.6), rx=0.9, ry=0.9, line=False)
    add('poly', 'dark', z + 0.35, pts=[(0.4, -12.0), (3.6, -12.0), (3.6, 10.0), (0.4, 10.0)], bevel=0.3, line=False)      # the spear slit
    add('poly', 'plate', z + 0.4, pts=[(-1.2, -14.0), (5.2, -14.0), (5.2, -12.0), (-1.2, -12.0)], bevel=0.5)
    add('poly', 'plate', z + 0.4, pts=[(-1.2, 10.0), (5.2, 10.0), (5.2, 12.0), (-1.2, 12.0)], bevel=0.5)
    add('capsule', 'plated', z + 0.2, p0=(10.5, -20.0), p1=(11.5, -8.0), r0=0.5, r1=0.4, line=False)          # cracks / chips
    add('capsule', 'plated', z + 0.2, p0=(-9.0, 4.0), p1=(-6.0, 14.0), r0=0.45, r1=0.35, line=False)
    add('poly', 'oakd', z + 0.2, pts=[(8, -45), (13, -44), (14, -38), (10, -40)], bevel=0.4, line=False)
    # the foot edge: a plain strip that shows white when he plants the beam (telegraph; group 'wline')
    add('poly', 'line', z + 0.5, pts=[(-12.0, 40.0), (13.4, 40.0), (13.4, 43.0), (-12.0, 43.0)], bevel=0.3, line=False, group='wline')
    # the evacuation tag, hung by a cord from the upper edge (falls off in phase 2)
    add('capsule', 'rope', z + 0.6, p0=(11.0, -38.0), p1=(12.4, -33.0), r0=0.4, r1=0.4, line=False, group='tag')
    add('poly', 'tagp', z + 0.7, pts=[(8.6, -33.0), (15.4, -33.4), (15.6, -23.0), (12.0, -21.4), (8.4, -23.0)], bevel=0.6, group='tag')
    add('capsule', 'dark', z + 0.75, p0=(10.0, -30.0), p1=(14.0, -30.0), r0=0.35, r1=0.35, line=False, group='tag')
    add('capsule', 'dark', z + 0.75, p0=(10.0, -27.0), p1=(14.0, -27.0), r0=0.35, r1=0.35, line=False, group='tag')
    add('ellipse', 'dark', z + 0.75, c=(12.0, -24.4), rx=0.55, ry=0.55, line=False, group='tag')
    return F


def anims_cap(F):
    HID = ('wline',)                                      # groups hidden by default
    HIDT = HID + ('tag',)
    g = stance(13.0, -13.0, 2.2, torso=5, head=-2, hB=S(6.5, -27.5), shield_=0, hF=S(9.0, -22.5), weapon_=-6, hide=HID)
    A = {}
    A['idle'] = breathe(g, amp=1.0, ticks=(16, 14, 16, 14))
    wb = Q(g, fF=None, fB=None, torso=6)
    A['walk'] = walk_cycle(wb, step=16, ticks=9, lift=3.4, bob=1.0, arm=lambda i, ph: dict(
        hF=S(9.0 + 0.5 * math.cos(math.pi * i / 4), -22.5 + 0.3 * abs(math.sin(math.pi * i / 4))),
        hB=S(6.5, -27.5 + 0.3 * abs(math.sin(math.pi * i / 4)))))
    h = hurt_pair(g, hand=(-2, 1))
    for _, p_ in h['frames']:
        p_['torso'] = g['torso'] + (p_['torso'] - g['torso']) * 0.4
        p_['head'] = g['head'] + (p_['head'] - g['head']) * 0.5
    A['hurt'] = h
    # a clang on the shield (the sim shows it when a strike is turned)
    A['block'] = dict(loop=False, frames=[(4, Q(g, hB=S(6.0, -27.8), torso=2, root=(-2.0, 2.4))), (8, Q(g, hB=S(6.3, -27.6), torso=4, root=(-1.0, 2.3)))])
    # the knee turn: he sets the near knee down, pivots the beam round on the floor, and rises facing the other way
    k0 = Q(g, fF=(13.0, 0), fB=(-13.0, 0), root=(0, 6.0), torso=14, head=6, hB=S(5.5, -22.0), shield_=10, hF=S(8.0, -19.0), weapon_=-14)
    k1 = Q(g, fF=(9.0, 0), fB=(-15.0, 0.6, 60), root=(0, 14.0), torso=18, head=10, hB=S(6.0, -17.0), shield_=18, hF=S(8.0, -16.0), weapon_=-10)
    A['turn'] = dict(loop=False, frames=[(8, k0), (12, k1), (8, k0), (6, g)])
    # posture broken: the spear point drops to the floor, the beam sags, down on one knee
    kn = Q(g, fF=(13.0, 0), fB=(-14.0, 0.6, 70), root=(0, 22.0), torso=18, head=16, hF=S(9.0, -18.0), weapon_=58, hB=S(5.0, -18.0), shield_=22)
    A['stagger'] = dict(loop=False, frames=[
        (6, Q(g, torso=-12, head=-12, root=(-3.0, 1.2), hF=S(7.0, -26.0), weapon_=-30, hB=S(5.0, -28.0), shield_=-16)),
        (10, Q(g, torso=12, head=8, root=(1.0, 10.0), fF=(14.0, 0), fB=(-13.0, 0.6, 40), hF=S(9.0, -19.0), weapon_=36, hB=S(5.5, -22.0), shield_=10)),
        (40, kn), (40, Q(kn, head=22, torso=20, root=(0, 23.0)))])
    # intro: stands easy facing the knight, the spear taps the floor twice, then the beam comes up
    i0 = Q(g, fF=(10.0, 0), fB=(-10.0, 0), root=(0, 0.8), torso=0, head=4, hF=S(8.0, -19.0), weapon_=-78, hB=S(5.0, -22.0), shield_=18)
    i1 = Q(i0, hF=S(8.0, -17.0), weapon_=-86, head=8)
    A['intro'] = dict(loop=False, frames=[(40, i0), (10, i1), (10, i0), (10, i1), (28, i0), (20, Q(g, torso=2, head=2, root=(0, 2.8))), (20, g)])

    # ---------------- 문턱 방패 (W 1.1 / A 0.2 / R 0.7): feet wide, the beam's foot shows a white line, a forward shove, then
    # the beam is driven into the floor and the threshold rings; he locks into the 검사 자세 (the sim holds 'inspect')
    s0 = Q(g, fF=(18.0, 0), fB=(-18.0, 0), root=(0, 6.0), torso=8, head=0, hB=S(5.5, -24.0), shield_=-8, hF=S(7.0, -21.0), weapon_=-30, hide=())
    s1 = Q(s0, fF=(20.0, 0), fB=(-20.0, 0.4, 8), root=(-1.0, 7.4), torso=-6, head=-4, hB=S(4.0, -28.0), shield_=-18, hide=())
    s2 = Q(s1, root=(-1.4, 8.0), torso=-8, hB=S(3.5, -29.0), shield_=-22, hide=())
    sh = Q(g, fF=(22.0, 0), fB=(-16.0, 0.6, 14), root=(2.4, 7.0), torso=22, head=8, hB=S(10.0, -22.0), shield_=6, hF=S(8.0, -20.0), weapon_=-24)
    sh2 = Q(sh, root=(3.0, 7.4), torso=26, hB=S(12.0, -21.0), shield_=10)
    A['slam'] = attack(T(1.1), T(0.2), T(0.7), [(20, s0), (18, s1), (28, s2)], [(6, sh), (6, sh2)],
                       [(16, Q(sh2, root=(3.0, 6.4), torso=22, hB=S(11.0, -20.0), shield_=14)), (14, Q(sh2, torso=14, root=(2.0, 6.0))),
                        (12, Q(g, torso=8, root=(1.0, 3.0)))], parts=['shield'], tips=False)
    A['slam']['hide_default'] = HID
    # 검사 자세: a still stance - the spear planted upright, the beam grounded and angled away, the flank plate hanging open
    ins0 = Q(g, fF=(16.0, 0), fB=(-12.0, 0), root=(1.0, 3.6), torso=-6, head=10, hB=S(3.0, -18.0), shield_=36, hF=S(8.0, -20.0), weapon_=-90, hide=HID)
    A['inspect'] = dict(loop=True, frames=[(26, ins0), (26, Q(ins0, root=(1.0, 3.2), head=12, torso=-5)), (26, ins0), (26, Q(ins0, root=(1.0, 3.9), head=8))])

    # ---------------- 후임의 창 (W 0.85 / A 0.2 / R 0.7): the point slides slowly through the slit, low, then a long thrust
    t0 = Q(g, fF=(14.0, 0), fB=(-14.0, 0), root=(0, 5.0), torso=6, hF=S(5.0, -17.5), weapon_=-2, hB=S(5.5, -26.0), shield_=-4, head=0)
    t1 = Q(t0, hF=S(7.0, -16.5), weapon_=2, root=(-0.6, 5.4), torso=2)
    t2 = Q(t0, hF=S(3.0, -17.5), weapon_=-2, root=(-1.2, 5.6), torso=-2, fB=(-16.0, 0.4, 10))
    th = Q(g, fF=(24.0, 0, -4), fB=(-14.0, 1.0, 16), root=(3.0, 6.8), torso=30, head=10, hF=S(18.0, -16.5), weapon_=4, hB=S(6.5, -24.0), shield_=-2)
    th2 = Q(th, hF=S(20.0, -16.0), root=(3.6, 7.0), torso=34)
    A['spear'] = attack(T(0.85), T(0.2), T(0.7), [(16, t0), (16, t1), (20, t2)], [(5, th), (7, th2)],
                        [(14, Q(th2, torso=28)), (14, Q(th2, torso=18, hF=S(14.0, -17.0))), (14, Q(g, torso=8, root=(1.0, 3.0)))],
                        parts=['spearhead'], tips=False)

    # ---------------- 피난문 닫힘 (W 1.8 / A 0.2 / R 0.7): he hauls the handle - the lever stub high, the other arm pulling back
    c0 = Q(g, hB=S(2.0, -36.0), shield_=-12, hF=S(6.0, -22.0), weapon_=-50, torso=-4, head=-4, root=(0, 2.8), fF=(12.0, 0), fB=(-14.0, 0))
    c1 = Q(g, hB=S(1.0, -42.0), shield_=-30, hF=S(5.0, -21.0), weapon_=-70, torso=-10, head=-8, root=(-0.8, 3.4), fF=(12.0, 0), fB=(-15.0, 0))
    c2 = Q(c1, hB=S(-0.5, -44.0), shield_=-40, torso=-14, head=-10, root=(-1.2, 3.8))
    A['close'] = attack(T(1.8), T(0.2), T(0.7), [(20, c0), (18, c1), (14, c2), (16, c1), (14, c2), (24, c1)],
                        [(8, Q(g, hB=S(6.0, -22.0), shield_=6, hF=S(8.0, -21.0), weapon_=-40, torso=16, head=6, root=(1.0, 5.4), fF=(14.0, 0), fB=(-14.0, 0)))],
                        [(18, Q(g, hB=S(5.0, -24.0), shield_=0, torso=18, head=8, root=(1.0, 5.0))), (24, Q(g, torso=8, root=(0, 3.0)))],
                        box=False, tips=False)
    # ---------------- 손잡이 사수 (W 1.1 / A 0.2 / R 1.5): the chain wound round the waist, one low whirl, then a thrust
    w0 = Q(g, fF=(14.0, 0), fB=(-14.0, 0), root=(0, 5.6), torso=10, head=2, hB=S(3.0, -24.0), shield_=-6, hF=S(6.0, -22.0), weapon_=-24, hchain_=60)
    w1 = Q(w0, torso=4, hchain_=140, root=(0, 6.2), hB=S(2.0, -24.0))
    w2 = Q(w0, torso=-6, hchain_=250, root=(-0.6, 6.6), head=-2)
    wh = Q(g, fF=(20.0, 0), fB=(-14.0, 0.4, 12), root=(1.0, 8.0), torso=24, head=4, hB=S(8.0, -22.0), shield_=0, hF=S(10.0, -17.0), weapon_=-4, hchain_=-80)
    wh2 = Q(wh, torso=28, hchain_=-150, root=(1.4, 8.2))
    wt = Q(g, fF=(24.0, 0, -4), fB=(-14.0, 1.0, 16), root=(3.0, 6.8), torso=32, head=10, hF=S(19.0, -16.5), weapon_=4, hB=S(6.5, -24.0), shield_=-2, hchain_=-170)
    wt2 = Q(wt, hF=S(21.0, -16.0), root=(3.6, 7.0), torso=36)
    A['whirl'] = attack(T(1.1), T(0.2), T(1.5), [(14, w0), (14, w1), (14, w2), (12, Q(w2, hchain_=300))], [(6, wh), (6, wh2)],
                        [(8, Q(wh2, hchain_=-200, torso=20)), (6, wt), (8, wt2), (22, Q(wt2, torso=28, hchain_=-160)), (28, Q(g, torso=14, root=(2.0, 5.0), hchain_=-90)), (16, Q(g, torso=8, root=(1.0, 3.0)))],
                        hits=[(4, 6), (7, 9)], parts=['spearhead'], tips=False, boxes=False)
    # phase 2 cue: the spear taps the gate twice, the evacuation tag drops off the beam
    p0 = Q(g, hF=S(11.0, -22.0), weapon_=-30, torso=2, head=2, root=(0, 2.4), hB=S(6.0, -27.0), shield_=0)
    p1 = Q(p0, hF=S(13.0, -17.0), weapon_=6, torso=10, head=8, root=(0.6, 3.0))
    A['phase2'] = dict(loop=False, frames=[(14, p0), (8, p1), (8, p0), (8, p1), (16, Q(g, torso=6, head=12, root=(0, 2.6), shield_=-10, hB=S(5.0, -26.0), hide=HIDT)),
                                            (18, Q(g, torso=8, head=10, hide=HIDT, shield_=-4)), (10, Q(g, hide=HIDT))])
    # defeat: he lets go of the handle only when he falls - down on the knees, the beam on the floor, the spear laid down
    d0 = Q(g, torso=-12, head=-14, root=(-2, 1.4), hF=S(7.0, -26.0), weapon_=-40, hB=S(4.0, -28.0), shield_=-20, hide=HIDT)
    d1 = Q(g, fF=(11.0, 0), fB=(-12.0, 0.6, 72), root=(0, 24.0), torso=10, head=14, hF=S(9.0, -14.0), weapon_=70, hB=S(4.0, -16.0), shield_=40, hide=HIDT)
    d2 = Q(d1, head=24, torso=18, root=(0, 25.0), hF=S(8.0, -12.0), hB=S(5.0, -10.0), shield_=60)
    A['defeat'] = dict(loop=False, frames=[(10, d0), (16, d1), (70, d2)])
    A['death'] = dict(loop=False, frames=[(10, d0), (12, d1), (14, Q(d2, torso=38, head=26, hF=S(14.0, -8.0), weapon_=14)),
        (70, Q(g, pelvis=84, torso=6, head=12, fF=None, fB=None, legF=-4, shinF=8, footF=40, legB=4, shinB=10, footB=50, hF=None, hB=None,
               armF=-96, foreF=-14, weapon_=4, armB=-110, foreB=-10, shield_=12, root=(8, 40), ground=True, hide=HIDT, drape=[-4, 6, 4, 10, 12]))])
    return A


# ================================================================== fx_s6: the last gate, the pillars, the tag, dust
class FxSheet(c5.FxSheet):
    def __init__(self):
        sk = Skeleton()
        sk.add('root', None, (0, 0), 0)
        self.ch = Character(sk, mats_cap())
        self.skel = sk
        self.tip = None
        self.muzzle = None


fx_cap, fx_ell, fx_poly = c5.fx_cap, c5.fx_ell, c5.fx_poly


def fx_gate(k=0, pull=False):
    """the last evacuation gate (feet at y = 0, ~100 px tall): a stone arch round a sealed iron door, and on its right
    jamb the handle socket (the empty bracket the lever used to sit in); a chain stub on the floor"""
    out = []
    dx = (k % 2) * 0.8 if pull else 0.0
    out.append(fx_poly('slate', 18, [(-34, 0), (34, 0), (34, -74), (22, -98), (-22, -98), (-34, -74)], bevel=2.0, line=True))
    out.append(fx_poly('lead', 18.5, [(-26, 0), (26, 0), (26, -72), (16, -90), (-16, -90), (-26, -72)], bevel=1.6, line=True))
    for yy in (-14, -34, -54, -74):
        out.append(fx_cap('dark', 18.7, (-26, yy), (26, yy), 0.45))
    out.append(fx_poly('iron', 19, [(-22 + dx, 0), (22 + dx, 0), (22 + dx, -68), (12 + dx, -84), (-12 + dx, -84), (-22 + dx, -68)], bevel=1.4, line=True))
    out.append(fx_cap('dark', 19.4, (0 + dx, -84), (0 + dx, 0), 0.7))
    for yy in (-22, -48, -70):
        out.append(fx_poly('plate', 19.6, [(-22 + dx, yy), (22 + dx, yy), (22 + dx, yy + 4), (-22 + dx, yy + 4)], bevel=0.6, line=True))
        for xx in (-16, -6, 6, 16):
            out.append(fx_ell('brass', 19.8, (xx + dx, yy + 2), 0.9, 0.9))
    # the handle socket on the right jamb: bracket, ring, the stub of a lever
    out.append(fx_poly('plate', 20, [(26, -52), (40, -52), (42, -38), (26, -34)], bevel=1.0, line=True))
    out.append(fx_ell('dark', 20.5, (35, -43), 3.0, 3.0))
    out.append(fx_ell('brass', 20.6, (35, -43), 4.4, 4.4, line=False)) if False else None
    out.append(fx_cap('rust', 20.6, (33, -43), (47, -43), 1.8, line=True))
    out.append(fx_ell('iron', 20.7, (48, -43), 2.4, 2.4))
    # a few chain links across the floor towards the arena
    for i in range(6):
        out.append(fx_ell('iron', 22, (46 + i * 4.6, -1.8 - (i % 2) * 0.6), 1.8, 1.0, line=(i % 2 == 0)))
    return [o for o in out if o is not None]


def fx_pillar(mode, k=0):
    """a door pillar at an arena end, its inner face towards +x (feet at y = 0, 104 px): stone with iron strips, a chain
    hanging from the top.  modes: open, pull (the chain taut, the lamp flashes the warning), shut (an iron leaf slid across)"""
    out = [fx_poly('slate', 20, [(-12, 0), (12, 0), (11, -100), (-11, -100)], bevel=1.6, line=True),
           fx_poly('lead', 20.4, [(-8, 0), (8, 0), (7.5, -96), (-8, -96)], bevel=1.2, line=False),
           fx_poly('plate', 20.8, [(-13, -92), (13, -92), (12, -104), (-12, -104)], bevel=1.0, line=True)]
    for yy in (-18, -50, -78):
        out.append(fx_poly('plate', 21, [(-12.4, yy), (12.4, yy), (12.2, yy + 4), (-12.4, yy + 4)], bevel=0.6, line=True))
    if mode == 'shut':
        out.append(fx_poly('iron', 22, [(10, 0), (70, 0), (70, -96), (10, -96)], bevel=1.8, line=True))
        for xx in (22, 40, 58):
            out.append(fx_cap('dark', 22.4, (xx, -92), (xx, -4), 0.6))
        for yy in (-24, -52, -80):
            out.append(fx_poly('plate', 22.6, [(10, yy), (70, yy), (70, yy + 5), (10, yy + 5)], bevel=0.7, line=True))
            for xx in (20, 36, 52, 66):
                out.append(fx_ell('brass', 22.8, (xx, yy + 2.5), 1.0, 1.0))
    if mode in ('open', 'pull'):
        # chain: from the top inner corner hanging down; taut and straight when pulled
        if mode == 'pull':
            pts = [(11, -100), (16, -80), (20, -58), (22, -36), (22, -18)]
        else:
            pts = [(11, -100), (13, -82), (12, -64), (14, -46), (13, -30)]
        for a, b in zip(pts, pts[1:]):
            out.append(fx_cap('iron', 22, a, b, 0.9, line=True))
        for p in pts[1:]:
            out.append(fx_ell('lead', 22.5, p, 1.3, 1.5, line=False))
        # a ring lamp at the head of the pillar
        on = mode == 'pull' and k % 2 == 0
        out.append(fx_ell('dark', 21.5, (0, -96), 3.2, 3.2))
        out.append(fx_ell('warn' if on else 'lamp', 21.8, (0, -96), 2.2, 2.2, line=False))
        if on:
            out.append(fx_ell('white', 22, (0, -96), 1.0, 1.0, line=False))
    return out


def fx_tag(k):
    """the evacuation tag, tumbling"""
    c, s = (1.0, 0.0) if k == 0 else (0.0, 1.0)
    pts = [(-3.4, -5.2), (3.4, -5.6), (3.6, 4.6), (0, 6.2), (-3.6, 4.6)] if k == 0 else [(-5.2, -3.0), (5.0, -3.4), (5.2, 3.0), (0, 4.4), (-5.0, 3.2)]
    return [fx_poly('tagp', 30, pts, bevel=0.6, line=True), fx_ell('dark', 30.5, (0, 0.5), 0.6, 0.6, line=False)]


def fx_dust(k):
    out = []
    for i in range(6):
        out.append(fx_ell('smoke', 33, (-18 + 7 * i, -3 - 2 * k - (i % 2)), 2.8 + 0.9 * k, 1.8 + 0.7 * k))
    return out


def fx_shock(k):
    """a low shove wave of dust and chips along the floor, +x"""
    out = []
    for i in range(5):
        out.append(fx_ell('smoke', 33, (-4 + 8 * i + 3 * k, -4 - (i % 2) * 2 - k), 3.0 + i * 0.4, 2.2 + k * 0.6))
    out.append(fx_poly('line', 33.5, [(-8, -1), (30, -1), (34, -2.4), (30, -3.2), (-8, -3.2)], bevel=0.4, line=False))
    return out


def fx_anims():
    A = {}
    A['gate'] = dict(loop=True, frames=[(60, {'fx': fx_gate()})])
    A['gate_pull'] = dict(loop=True, frames=[(3, {'fx': fx_gate(0, True)}), (3, {'fx': fx_gate(1, True)})])
    A['pillar'] = dict(loop=True, frames=[(60, {'fx': fx_pillar('open')})])
    A['pillar_pull'] = dict(loop=True, frames=[(6, {'fx': fx_pillar('pull', 0)}), (6, {'fx': fx_pillar('pull', 1)})])
    A['pillar_shut'] = dict(loop=True, frames=[(60, {'fx': fx_pillar('shut')})])
    A['tag'] = dict(loop=True, frames=[(6, {'fx': fx_tag(0)}), (6, {'fx': fx_tag(1)})])
    A['dust'] = dict(loop=False, frames=[(5, {'fx': fx_dust(k)}) for k in range(3)])
    A['shock'] = dict(loop=False, frames=[(4, {'fx': fx_shock(k)}) for k in range(3)])
    return A


FX_BOX = (-50, -112, 150, 118)


def _fx():
    return FxSheet(), fx_anims(), {}


# ================================================================== registry
def _cap():
    F = build_cap()
    return F, anims_cap(F), dict(range={'slam': 5.0, 'spear': 5.5, 'whirl': 5.0})


def _cap2():
    """phase 2: the evacuation tag has fallen off the beam (every pose hides the 'tag' group)"""
    F, A, info = _cap()
    for a in A.values():
        for _, pose in a['frames']:
            pose['hide'] = tuple(pose.get('hide', ())) + (('tag',) if 'tag' not in pose.get('hide', ()) else ())
    return F, A, info


SHEETS = {
    'fx_s6': ('fx', _fx, FX_BOX),
    'boss_captain': ('fig', _cap, (-150, -150, 330, 170)),
    'boss_captain2': ('fig', _cap2, (-150, -150, 330, 170)),
}
