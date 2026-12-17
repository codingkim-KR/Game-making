# Cycle 2 chapter 5 "기록과 폐수도원" (R-MON, the bell monastery thirty years after the reversal): the people of the
# monastery who were caught in the reversal and its eave birds / burial goat, and the silent bell-keeper.
# Palette: dull bronze and verdigris-dark bell metal, bone-white sackcloth and paper, rope tan, dark shelf wood, cold
# stone; cloth accents are muted dark maroon / ash. No bright red / orange anywhere in the characters (reserved for
# attack warnings: the keeper's rim notches light orange before the heavy slam, the pulse ring is warning red).
#
#   mob_rm_sparrow   R-MON-N01 종분 참새      eave sparrow regrown with bell dust: bronze scale plumage, a small cracked
#                                             bell for a breastbone, one tall bronze quill in the tail
#   mob_rm_roper     R-MON-N02 종줄 봉사자    gaunt hooded bell-rope labourer, forearms fused into braided bell rope
#                                             ending in knots, a knotted prayer rope at the belt, a hand bell
#   mob_rm_shelf     R-MON-N03 서가 등짐꾼    librarian bent under a whole bookcase strapped to his back, the face
#                                             behind hanging pages, scroll tubes and a satchel
#   mob_rm_goat      R-MON-N06 매장 짐승      the monastery's burial-cart goat (the chapter-4 cliff-goat rig): a cart
#                                             wheel wedged between the horns, stone grave slabs and rolled shrouds
#                                             strapped on its back, a dark funeral cloth
#   mob_rm_archivist R-MON-E02 이름 없는 기록관 narrow funeral robe, the face hidden behind shingled name plates, two
#                                             hinged steel bookmarks (folded / unfolded)
#   boss_bellkeeper  R-MON-B01 무음 종지기    (bell keeper, ~165 px for 7.2 m): a split bronze bell worn over a lean
#                                             bound human torso, a padded bell-hammer arm and a pendulum-weight arm,
#                                             work tally marks on the bell
#   fx_s5            bell plates (idle / rung / lured / dimmed), the hidden wall plates, paper sheets, metal feathers,
#                    gravel, the falling bell weight, name plates + paper bands, the silence wave, the pulse ring,
#                    the fallen bell-shell steps, the record box
#
# Humans: mobs_human.Fig through mobs_c8.Fig8 (robes drawn per frame, optional groups shown by pose['show']).
# Birds / beasts: mobs_beast.QuadSkel / Beast (the goat reuses mobs_c4.build_cliffram). Nothing shared is modified.
import math
import mobs_human as mh
from mobs_human import (Q, stance, breathe, walk_cycle, hurt_pair, std_stagger, std_death, T, legs, arms, M, C4, C5,
                        attack)
import mobs_beast as mb
from mobs_beast import QuadSkel, Beast, merge, fxshape
from mobs_c8 import Fig8, Robe, A_, seq, wingp
import mobs_c4 as c4
from rig import Character, Skeleton, Shape, apply

PX_PER_M = 25.5


# ------------------------------------------------------------------ materials
def mats_mon():
    m = mh.mats_remnant()
    m.update({
        'sack': M(['#2b2723', '#4b453d', '#6f675b', '#958b7a', '#b7ad99', '#d0c7b2'],
                  cut=[0.2, 0.38, 0.56, 0.75, 0.93], amb=0.28),
        'sackd': M(['#1f1c19', '#36312b', '#514a40', '#6d6556', '#877e6c'], cut=C5, amb=0.24),
        'paper': M(['#4a453b', '#7a735f', '#a59c83', '#c9c0a6', '#e2dbc5', '#f1ecdd'],
                   cut=[0.16, 0.34, 0.54, 0.74, 0.92], amb=0.4, rim=0.2),
        'paperd': M(['#3a362e', '#5e584a', '#857d69', '#a89f88'], cut=C4, amb=0.34),
        'rope': M(['#241c13', '#41331f', '#625034', '#85704b', '#a38e65'], cut=C5, amb=0.26),
        'roped': M(['#1a140e', '#2e2418', '#46382a'], cut=[0.4, 0.75]),
        'bronze': M(['#1d1a12', '#383020', '#58492c', '#7a6639', '#9b8549', '#b9a465'],
                    cut=[0.2, 0.38, 0.56, 0.76, 0.94], spec=0.45, shine=10, rim=0.3, amb=0.22),
        'bronzed': M(['#16140f', '#29251a', '#3d3626', '#544a33'], cut=C4, spec=0.25, shine=8, amb=0.2),
        'verd': M(['#16201d', '#24332d', '#36493f', '#4d6253'], cut=C4, amb=0.24),
        'wine': M(['#1a1214', '#2c1e20', '#3e2b2c', '#503a39'], cut=C4, amb=0.24),
        'bell': M(['#121210', '#1f1e19', '#302d23', '#433d2c', '#585036', '#6f6542', '#8a7d52'],
                  cut=[0.14, 0.28, 0.44, 0.6, 0.76, 0.92], spec=0.35, shine=9, rim=0.28, amb=0.2),
        'belld': M(['#0e0e0c', '#191813', '#26241c', '#353125'], cut=C4, amb=0.18),
        'band': M(['#2a2722', '#433f37', '#5f594e', '#7b7465', '#948c7a'], cut=C5, amb=0.28),
        'skin2': M(['#33312f', '#4f4c48', '#6d6964', '#89847d'], cut=C4, amb=0.28),
        'wood2': M(['#2a2826', '#48443e', '#6a645a', '#8c857a', '#a9a195'], cut=C5, amb=0.28),
        'ash': M(['#121214', '#1f1f23', '#2e2e33', '#414146', '#57575c'], cut=C5, amb=0.22),
        'ashd': M(['#0d0d0f', '#17171a', '#222226', '#303035'], cut=C4, amb=0.2),
        'shelf': M(['#140e0a', '#261a12', '#3b2a1c', '#523b28', '#6a4d35'], cut=C5, amb=0.22),
        'spine1': M(['#4a3c28', '#6e5b3c', '#8f7a52', '#a8946a'], cut=C4, amb=0.4),
        'spine2': M(['#353c40', '#4f585e', '#6c777e', '#87929a'], cut=C4, amb=0.4),
        'spine3': M(['#3e2a28', '#5a3e3a', '#74534c', '#8a6a60'], cut=C4, amb=0.4),
        'stone': M(['#24232a', '#3c3b42', '#56555b', '#727077', '#8e8b90', '#a8a4a6'],
                   cut=[0.2, 0.38, 0.56, 0.76, 0.94], amb=0.26),
        'stoned': M(['#1a191e', '#2b2a30', '#3f3e44', '#55535a'], cut=C4, amb=0.22),
        'steel': M(['#22242b', '#3c3f47', '#5f626a', '#878a90', '#aeb0b2', '#d3d4d2'],
                   cut=[0.2, 0.38, 0.56, 0.76, 0.94], spec=0.55, shine=14, rim=0.32, amb=0.22),
        'skin': M(['#2c2522', '#4a3f39', '#6b5d53', '#8b7b6d'], cut=C4, amb=0.3),
        'glint': M(['#d8d4c4', '#f4f1e6'], cut=[0.5], amb=0.9),
        'warnw': M(['#e6e2d6', '#ffffff'], cut=[0.5], amb=0.95),
        'warno': M(['#d4762a', '#ff9a3c', '#ffc47a'], cut=[0.4, 0.75], amb=0.95),
        'warnr': M(['#c23a2e', '#ff4a3a', '#ff8a70'], cut=[0.4, 0.75], amb=0.95),
        'dark': M(['#0b0910', '#0b0910'], cut=[2]),
        'shade': M(['#141016', '#1c171d'], cut=[0.6]),
        'eye': M(['#b8b4a2', '#b8b4a2'], cut=[2]),
    })
    return m


def ragged(F, bone, mat, z, x0, x1, y0, y1, n, seed=0, w=0.9, dim=0.0, group=None):
    """n hanging rag strips between x0..x1 starting at y0, ending around y1 (reference px)"""
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        ln = (y1 - y0) * (0.75 + 0.35 * ((k * 37 + seed * 11) % 7) / 6.0)
        F.cap(bone, mat, z + 0.01 * k, (x, y0), (x + 0.4 * ((k + seed) % 3 - 1), y0 + ln), w, w * 0.55, dim=dim,
              group=group, line=(k % 2 == 0))


def braid(F, bone, z, p0, p1, r, n=4, mat='roped', dim=0.0, group=None):
    """diagonal braid marks across a rope capsule p0 -> p1 (reference px)"""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    for k in range(n):
        t = (k + 0.5) / n
        cx, cy = x0 + dx * t, y0 + dy * t
        F.cap(bone, mat, z, (cx + nx * r * 0.8 - dx / L * 0.6, cy + ny * r * 0.8 - dy / L * 0.6),
              (cx - nx * r * 0.8 + dx / L * 0.6, cy - ny * r * 0.8 + dy / L * 0.6), 0.28, line=False,
              dim=dim, group=group)


def hand_bell(F, bone, z, cx, cy, s=1.0, dim=0.0, group=None, raw=False):
    """a small bronze hand bell hanging mouth down from a short cord, cord top at (cx, cy)"""
    F.cap(bone, 'rope', z, (cx, cy), (cx, cy + 1.6 * s), 0.35 * s, dim=dim, group=group, line=False, raw=raw)
    F.poly(bone, 'bronze', z + 0.1, [(cx - 1.0 * s, cy + 1.4 * s), (cx + 1.0 * s, cy + 1.4 * s),
                                     (cx + 2.0 * s, cy + 4.6 * s), (cx - 2.0 * s, cy + 4.6 * s)],
           bevel=0.8 * s, dim=dim, group=group, raw=raw)
    F.cap(bone, 'bronze', z + 0.2, (cx - 2.3 * s, cy + 4.6 * s), (cx + 2.3 * s, cy + 4.6 * s), 0.55 * s, dim=dim,
          group=group, line=False, raw=raw)
    F.ell(bone, 'bronzed', z + 0.3, (cx + 0.3 * s, cy + 5.4 * s), 0.6 * s, 0.6 * s, dim=dim, group=group, line=False,
          raw=raw)


# ================================================================== R-MON-N02 종줄 봉사자 (bell-rope servant, 2.35 m)
RP_SX, RP_SY = 0.95, 1.22


def rope_line(F, z, pts, r0, r1, group, mat='rope', knot=1.5):
    """a braided rope through raw points (weapon bone), thinning from r0 to r1, a knot at the end"""
    n = len(pts) - 1
    for k in range(n):
        F.cap('weapon', mat, z, pts[k], pts[k + 1], r0 + (r1 - r0) * k / n, r0 + (r1 - r0) * (k + 1) / n, raw=True,
              group=group, line=(k % 2 == 0))
    for k in range(1, n, 2):
        F.ell('weapon', 'roped', z + 0.05, pts[k], 0.45, 0.45, raw=True, group=group, line=False)
    F.ell('weapon', mat, z + 0.1, pts[-1], knot, knot * 0.92, raw=True, group=group)
    F.ell('weapon', 'roped', z + 0.15, pts[-1], knot * 0.4, knot * 0.4, raw=True, group=group, line=False)


def build_roper():
    F = Fig8(mats_mon(), sx=RP_SX, sy=RP_SY)
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W
    # ---- a short ragged sackcloth tunic to the knee, gaunt bare shins with bronze ankle rings
    F.robes.append(Robe('sack', z=26.0, length=1.08, rt=3.0, rs=2.5, flare=2.2, waist=(-4.1, 3.8), trim='sackd',
                        trim_w=0.9))
    legs(F, 'sackd', 'skin', 'skin', rth=(1.9, 1.6), rsh=(1.3, 1.05), cuff='bronze', big_boot=0.85)
    # ---- far arm: sack sleeve, braided hemp forearm ending in a long knotted rope tail
    A('armB', 'sack', 8, (-1.6, -33.4), (-1.4, -27.6), 2.1, 2.3, dim=mh.FAR)
    A('foreB', 'rope', 8, (-1.4, -27.0), (-1.0, -20.6), 1.2, 1.1, dim=mh.FAR)
    braid(F, 'foreB', 8.1, (-1.4, -27.0), (-1.0, -20.6), 1.1, n=3, dim=mh.FAR)
    A('handB', 'rope', 8.15, (-0.9, -20.4), (-1.0, -15.4), 1.0, 0.8, dim=mh.FAR)
    E('handB', 'rope', 8.2, (-1.0, -14.8), 1.7, 1.6, dim=mh.FAR)
    # ---- torso: gaunt, a rope belt, a knotted prayer rope with a small hand bell at the hip
    Pl('torso', 'sack', 19, [(-3.6, -37.0), (1.6, -37.4), (3.4, -34.6), (3.6, -29.6), (2.8, -23.4), (-3.0, -23.4),
                             (-3.9, -29.2), (-4.1, -34.0)], bevel=2.0)
    for x in (-2.0, 0.6):
        A('torso', 'sackd', 19.2, (x, -35.6), (x + 0.4, -25.0), 0.3, line=False)
    Pl('pelvis', 'sack', 18.5, [(-3.6, -25.0), (3.4, -25.0), (3.6, -19.4), (-3.7, -19.4)], bevel=1.2)
    A('torso', 'rope', 20.2, (-3.8, -24.2), (3.6, -24.6), 0.85)
    E('torso', 'rope', 20.5, (3.2, -24.4), 1.2, 1.0)
    A('tabard', 'rope', 27.4, (3.0, -22.6), (3.4, -16.4), 0.45, line=False)
    for y in (-21.0, -18.6):
        E('tabard', 'roped', 27.5, (3.15 + 0.06 * (y + 22), y), 0.85, 0.75)
    hand_bell(F, 'tabard', 27.6, 3.4, -16.6, s=0.95)
    ragged(F, 'tabard', 'sack', 26.4, -2.8, 3.6, -15.6, -12.2, 5, seed=1, w=0.9)
    # hunched shoulders under a short sackcloth shoulder cape
    Pl('torso', 'sack', 30.5, [(-5.6, -37.4), (-1.0, -38.6), (2.6, -37.8), (4.0, -35.0), (3.4, -32.6), (0.6, -31.4),
                               (-3.0, -31.0), (-5.8, -32.4), (-6.4, -35.0)], bevel=1.6)
    A('torso', 'sackd', 30.6, (-5.4, -32.6), (3.2, -32.4), 0.4, line=False)
    # ---- the hood: a limp sack hood, the point falling down the back, the face in shadow, a pale chin
    A('head', 'skin', 29, (0.4, -38.4), (0.6, -36.4), 1.6)
    Pl('head', 'sack', 33, [(-4.0, -36.4), (-4.8, -40.6), (-3.4, -44.6), (0.2, -46.6), (3.6, -46.0), (5.6, -43.2),
                            (6.4, -39.6), (5.2, -37.2), (3.0, -36.6), (0.4, -35.2), (-2.2, -34.4)], bevel=2.0)
    Pl('head', 'sack', 32.6, [(-3.0, -45.0), (-5.6, -43.8), (-7.0, -40.6), (-7.2, -37.0), (-6.0, -36.6),
                              (-5.2, -39.6), (-4.0, -41.6)], bevel=1.0)
    Pl('head', 'shade', 33.4, [(2.0, -44.0), (4.6, -42.8), (5.6, -39.4), (4.2, -37.6), (2.0, -38.4), (1.2, -41.4)],
       bevel=0.6, line=False)
    E('head', 'skin', 33.5, (3.8, -37.8), 1.2, 0.7, line=False)
    A('head', 'sackd', 33.6, (-2.6, -44.6), (5.0, -42.8), 0.32, line=False)
    # ---- near arm: wide sleeve, braided hemp forearm, a long knotted rope tail for a hand
    A('armF', 'sack', 40, (1.2, -33.0), (1.6, -27.4), 2.2, 2.4)
    A('armF', 'sackd', 40.3, (0.0, -27.6), (3.2, -27.0), 0.35, line=False)
    A('foreF', 'rope', 40, (1.6, -26.8), (2.0, -21.0), 1.25, 1.1)
    braid(F, 'foreF', 40.2, (1.6, -26.8), (2.0, -21.0), 1.1, n=3)
    E('handF', 'rope', 42, (2.1, -19.8), 1.5, 1.4)
    A('handF', 'rope', 41.8, (2.1, -19.4), (2.3, -14.6), 1.0, 0.8, group='ropeend')
    E('handF', 'rope', 41.9, (2.3, -14.0), 1.7, 1.6, group='ropeend')
    E('handF', 'roped', 41.95, (2.5, -13.8), 0.6, 0.6, group='ropeend', line=False)
    # ---- A01 rope (from the near hand along +x): 'rope' a slack line, 'ropeL' the tip lagging up through the sweep,
    # 'ropedrop' hanging to the floor and lying in a loose loop (the two floor taps of the tell)
    n, L = 12, 84.0
    rope_line(F, 41.5, [W(L * k / n, 4.0 * math.sin(math.pi * k / n) * (k / n)) for k in range(n + 1)], 1.0, 0.6,
              'rope')
    rope_line(F, 41.5, [W(L * k / n, -16.0 * (k / n) ** 2) for k in range(n + 1)], 1.0, 0.6, 'ropeL')
    drop = [W(0, 0), W(8, -0.6), W(16, -1.2), W(21, -2.6), W(23, -6.0), W(23.6, -11.0), W(23.4, -17.0),
            W(23.8, -23.0), W(23.6, -29.0)]
    rope_line(F, 41.5, drop, 1.0, 0.75, 'ropedrop')
    # ---- A02: the bell weight whirled on a short rope (the flung weight is an fx entity)
    A('weapon', 'rope', 41.5, W(0, 0), W(15.0, 0), 0.8, raw=True, group='whirl')
    weight(F, 'weapon', 41.7, W(15.0, 0), 1.0, group='whirl')
    # coiled rope round the far forearm while he hauls it back
    for k in range(3):
        E('foreB', 'rope', 8.6 + 0.05 * k, (-1.2, -24.6 + 1.3 * k), 2.0, 0.75, dim=mh.FAR * 0.5, group='coil')
    F.opt |= {'rope', 'ropeL', 'ropedrop', 'whirl', 'coil'}
    F.tip = ('weapon', W(L, 0), W(10.0, 0))
    return F


def weight(F, bone, z, at, s=1.0, group=None, dim=0.0):
    """the bronze bell weight (a clapper ball with a hanging loop), its loop at `at` (raw px), hanging along +x"""
    x, y = at
    F.ell(bone, 'bronzed', z, (x + 0.6 * s, y), 1.0 * s, 0.9 * s, raw=True, group=group, dim=dim, line=False)
    F.cap(bone, 'bronze', z + 0.05, (x + 0.8 * s, y), (x + 3.0 * s, y), 0.9 * s, 1.6 * s, raw=True, group=group,
          dim=dim)
    F.ell(bone, 'bronze', z + 0.1, (x + 5.2 * s, y), 3.1 * s, 2.9 * s, raw=True, group=group, dim=dim)
    F.cap(bone, 'bronzed', z + 0.2, (x + 4.0 * s, y - 2.2 * s), (x + 4.0 * s, y + 2.2 * s), 0.4 * s, raw=True,
          group=group, dim=dim, line=False)


def anims_roper(F):
    # stooped low, the long rope arms hanging in front of the knees (raw px hand targets)
    g = stance(5.0, -5.0, 2.0, torso=30, head=-16, hF=(9.0, -24.0), hB=(6.0, -25.0), weapon_=80)
    A = {}
    A['idle'] = breathe(g, amp=0.5, ticks=(16, 12, 16, 12))
    wb = Q(g, fF=None, fB=None)
    A['walk'] = walk_cycle(wb, step=9, ticks=8, lift=1.6, bob=0.5, arm=lambda i, ph: dict(
        hF=(9.0 + 1.8 * math.cos(math.pi * i / 4), -24.0 + 0.6 * abs(math.sin(math.pi * i / 4))),
        hB=(6.0 - 1.8 * math.cos(math.pi * i / 4), -25.0)))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(11.0, -10.0), kneel_w=80, reel_w=-60, drop_w=70,
                               extra=dict(hB=(7.0, -10.0)))
    A['death'] = std_death(g, w_fall=60, w_lie=30, w_knee=80, w_reel=-40,
                           lie_extra=dict(armF=-150, foreF=-10, armB=-160, foreB=-10))
    # A01 정시 당김 (W 0.8 / A 0.2 / R 0.7): the rope dropped to the floor in a loop taps it twice, then it is flung up
    # behind and swept down across the front in a 90-degree fan (the tip lagging), then lies slack
    hd = ('ropeend',)
    k0 = Q(g, hF=(11.0, -24.0), weapon_=90, show=('ropedrop',), hide=hd, noclamp=True)
    k1 = Q(k0, hF=(12.0, -27.0), weapon_=84, root=(0, 2.6))
    up0 = Q(g, hF=(3.0, -52.0), hB=(-2.0, -36.0), weapon_=-132, show=('rope',), hide=hd, torso=6, head=-8,
            root=(-1.0, 0.6), fF=(6.0, 0), fB=(-6.0, 0))
    up1 = Q(up0, hF=(0.0, -54.0), weapon_=-156, torso=0, root=(-1.6, 0.4))
    s0 = Q(g, hF=(13.0, -46.0), weapon_=-62, show=('ropeL',), hide=hd, torso=16, head=-4, root=(1.4, 1.2),
           fF=(8.0, 0), fB=(-6.0, 0.4, 16))
    s1 = Q(s0, hF=(15.0, -34.0), weapon_=-14, torso=26, root=(2.4, 2.0))
    s2 = Q(s1, hF=(15.0, -26.0), weapon_=22, torso=30, root=(2.6, 2.4), show=('rope',))
    r0 = Q(s2, weapon_=42, hF=(14.0, -24.0))
    fr, ix = seq([(10, k0), (6, k1), (10, k0), (6, k1), (8, up0), (8, up1)], [(4, s0), (4, s1), (4, s2)],
                 [(14, r0), (14, Q(r0, weapon_=64, hF=(12.0, -24.0))), (14, Q(g))])
    A['pull'] = A_('pull', fr, [(ix[1], ix[2])], parts=['rope', 'ropeL'])
    # A02 종추 내려놓기 (W 1.05 / A 0.2): the bell weight is whirled overhead on its short rope (a full circle,
    # twice), then flung high toward the marked spot; the weight is the falling fx entity (shoot frame)
    wh = ('whirl',)
    o = Q(g, hF=(4.0, -56.0), hB=(1.0, -40.0), show=wh, hide=hd, torso=6, head=-14, root=(0, 0.6), fF=(6.0, 0),
          fB=(-6.0, 0))
    ring = [Q(o, weapon_=a) for a in (-20, -110, 160, 70)]
    th0 = Q(g, hF=(14.0, -48.0), hB=(-2.0, -34.0), weapon_=-40, show=wh, hide=hd, torso=16, head=-8,
            root=(2.0, 1.4), fF=(9.0, 0), fB=(-6.0, 0.6, 20))
    th1 = Q(th0, hF=(16.0, -40.0), weapon_=-30, show=(), torso=26, root=(2.8, 2.2))
    fr, ix = seq([(9, ring[0]), (8, ring[1]), (8, ring[2]), (8, ring[3]), (8, ring[0]), (7, ring[1]), (7, ring[2]),
                  (8, ring[3])], [(6, th0), (6, th1)],
                 [(14, Q(th1, hF=(14.0, -34.0), torso=28)), (10, Q(g, hide=hd))])
    A['haul'] = A_('haul', fr, [(ix[1], ix[2])], box=False, shoot=[ix[1] + 1, 18, -44])
    # after the throw: he hauls the rope back hand over hand and coils it round the far forearm (cannot turn)
    c0 = Q(g, hF=(12.0, -32.0), hB=(7.0, -30.0), weapon_=60, torso=30, head=-10, root=(0, 2.4), hide=hd,
           show=('coil',))
    c1 = Q(c0, hF=(8.0, -30.0), hB=(11.0, -34.0))
    c2 = Q(c0, hF=(6.0, -34.0), hB=(12.0, -31.0), root=(-0.4, 2.6))
    A['coil'] = dict(loop=True, frames=[(8, c0), (8, c1), (8, c2), (8, c1)])
    return A


def _roper():
    F = build_roper()
    return F, anims_roper(F), dict(range={'pull': 4.0, 'haul': 5.0})


# ================================================================== R-MON-N03 서가 등짐꾼 (shelf bearer, 1.72 m)
SH_SY = 0.92


def books(F, bone, z, x0, x1, ybot, h, seed, group='case'):
    """a row of book spines standing on a shelf at ybot (reference px), heights up to h"""
    x = x0
    k = seed
    mats = ('spine1', 'spine2', 'paper', 'spine3', 'spine1', 'paperd', 'spine2')
    while x < x1 - 0.6:
        w = 0.9 + 0.5 * ((k * 7) % 3) / 2.0
        w = min(w, x1 - x)
        hh = h * (0.8 + 0.2 * ((k * 5) % 4) / 3.0)
        lean = 0.0 if (k % 5) else 0.7
        F.poly(bone, mats[k % len(mats)], z, [(x, ybot), (x + w, ybot), (x + w + lean, ybot - hh), (x + lean, ybot - hh)],
               bevel=0.2, group=group, line=False)
        if k % 3 == 0:
            F.cap(bone, 'paper', z + 0.01, (x + 0.2, ybot - hh * 0.7), (x + w - 0.2, ybot - hh * 0.7), 0.18,
                  group=group, line=False)
        x += w + 0.15
        k += 1


def build_shelf():
    F = Fig8(mats_mon(), sx=1.0, sy=SH_SY)
    A = F.cap; E = F.ell; Pl = F.poly
    # ---- a long ash-dark scribe robe with a pale paper-coloured hem
    F.robes.append(Robe('ash', z=26.0, length=1.9, rt=3.2, rs=2.7, flare=1.6, waist=(-4.4, 4.0), trim='paperd',
                        trim_w=1.0))
    legs(F, 'ashd', 'ashd', 'shelf', rth=(2.3, 2.0), rsh=(1.9, 1.6))
    arms(F, 'ash', 'ash', 'skin', near=False, rup=(1.8, 1.6), rfo=(1.6, 1.4))
    # ---- the bookcase on his back (front face turned to the viewer): frame, three shelves of spines, brass corners
    cx0, cx1, cy0, cy1 = -17.0, -3.0, -57.0, -19.0
    Pl('back', 'shelf', 6, [(cx0, cy0), (cx1, cy0), (cx1, cy1), (cx0, cy1)], bevel=1.0, group='case')
    Pl('back', 'shade', 6.1, [(cx0 + 1.2, cy0 + 1.4), (cx1 - 1.2, cy0 + 1.4), (cx1 - 1.2, cy1 - 1.4),
                              (cx0 + 1.2, cy1 - 1.4)], bevel=0.3, group='case', line=False)
    shelves = (cy0 + 1.4, -47.0, -37.4, -27.8, cy1 - 1.4)
    for k in range(4):
        top, bot = shelves[k], shelves[k + 1]
        books(F, 'back', 6.2, cx0 + 1.3, cx1 - 1.3, bot, (bot - top) - 1.0, seed=k * 3 + 1)
    for y in shelves[1:-1]:
        A('back', 'shelf', 6.4, (cx0 + 0.6, y + 0.4), (cx1 - 0.6, y + 0.4), 0.55, group='case', line=False)
    for (x, y) in ((cx0, cy0), (cx1, cy0), (cx0, cy1), (cx1, cy1)):
        Pl('back', 'bronze', 6.5, [(x - 1.0, y - 1.0), (x + 1.0, y - 1.0), (x + 1.0, y + 1.0), (x - 1.0, y + 1.0)],
           bevel=0.4, group='case')
    A('back', 'shelf', 6.45, (cx0 - 0.6, cy0 - 0.4), (cx1 + 0.6, cy0 - 0.4), 0.9, group='case')
    # loose pages sticking out of the top, a bundle of scroll tubes strapped to the side
    for k, x in enumerate((-14.6, -11.0, -7.4)):
        Pl('back', 'paper', 5.8, [(x, cy0 - 0.5), (x + 2.4, cy0 - 0.2), (x + 2.0 + 0.6 * k, cy0 - 3.0 - k * 0.6),
                                  (x - 0.4, cy0 - 2.4)], bevel=0.3, group='case')
    for k in range(2):
        A('back', 'leather' if k else 'bronzed', 5.6 - 0.1 * k, (cx0 - 1.6 - 1.4 * k, -34.0 + 2.0 * k),
          (cx0 + 2.0 - 1.4 * k, -58.0 + 2.6 * k), 1.0, group='case')
        E('back', 'paper', 5.7, (cx0 + 2.0 - 1.4 * k, -58.0 + 2.6 * k), 0.9, 0.8, group='case')
    # the doors: shut (thin panels over the shelf edges) or swung open to both sides
    for (xa, xb) in ((cx0, cx0 + 3.0), (cx1 - 3.0, cx1)):
        Pl('back', 'shelf', 6.6, [(xa, cy0 + 0.6), (xb, cy0 + 0.6), (xb, cy1 - 0.6), (xa, cy1 - 0.6)], bevel=0.5,
           group='doors')
        E('back', 'bronze', 6.7, ((xa + xb) / 2, -38.0), 0.5, 0.6, group='doors', line=False)
    for (xa, xb) in ((cx0 - 5.0, cx0), (cx1, cx1 + 1.5)):
        Pl('back', 'shelf', 5.9 if xa < cx0 else 6.6, [(xa, cy0 + 2.6), (xb, cy0 + 0.6), (xb, cy1 - 0.6),
                                                        (xa, cy1 - 2.6)], bevel=0.4, group='doorsopen')
    F.opt |= {'doorsopen'}
    # ---- body: a thin stooped scribe, leather straps of the case across the chest, a satchel on the hip
    Pl('torso', 'ash', 19, [(-4.0, -37.0), (1.8, -37.4), (3.6, -34.4), (3.8, -29.4), (3.0, -23.4), (-3.2, -23.4),
                            (-4.2, -29.0), (-4.4, -34.0)], bevel=2.0)
    Pl('pelvis', 'ash', 18.5, [(-3.8, -25.0), (3.6, -25.0), (3.8, -19.4), (-3.9, -19.4)], bevel=1.2)
    A('torso', 'leather', 20.0, (-3.8, -36.6), (3.4, -27.0), 0.75)
    A('torso', 'leather', 20.0, (-4.0, -25.6), (3.2, -24.6), 0.7)
    E('torso', 'bronze', 20.2, (3.2, -27.2), 0.7, 0.7, line=False)
    A('pelvis', 'leather', 27.2, (-1.6, -24.6), (3.8, -19.6), 0.4, line=False)
    Pl('pelvis', 'leather', 27.4, [(2.0, -21.4), (6.0, -21.0), (6.2, -15.6), (2.4, -15.4)], bevel=1.0)
    Pl('pelvis', 'leatherd' if 'leatherd' in F.ch.mats else 'shelf', 27.5, [(1.8, -21.6), (6.2, -21.2), (5.8, -18.6),
                                                                           (2.2, -18.8)], bevel=0.6)
    # ---- head: a cowl, the face hidden behind hanging sheets of paper
    A('head', 'skin', 29, (0.4, -38.4), (0.6, -36.4), 1.6)
    Pl('head', 'ash', 33, [(-4.0, -36.6), (-4.6, -41.0), (-3.4, -45.2), (0.4, -46.6), (3.6, -45.6), (5.0, -42.8),
                           (4.8, -39.4), (3.6, -37.0), (0.6, -35.6), (-2.2, -35.0)], bevel=1.8)
    Pl('head', 'shade', 33.2, [(1.6, -43.6), (4.2, -43.0), (4.4, -38.4), (2.0, -37.8)], bevel=0.5, line=False)
    for k, (x, ln) in enumerate(((2.4, 6.8), (3.6, 7.6), (4.8, 6.2))):
        Pl('head', 'paper', 33.5 + 0.05 * k, [(x - 0.7, -43.4), (x + 0.7, -43.4), (x + 0.8 + 0.2 * k, -43.4 + ln),
                                              (x - 0.6 + 0.2 * k, -43.4 + ln)], bevel=0.25)
        A('head', 'paperd', 33.6 + 0.05 * k, (x - 0.3, -41.6 + k), (x + 0.4, -41.6 + k), 0.16, line=False)
    A('head', 'ashd', 33.7, (1.0, -43.8), (5.2, -43.4), 0.5)
    # ---- near arm
    arms(F, 'ash', 'ash', 'skin', far=False, rup=(1.8, 1.6), rfo=(1.6, 1.4))
    A('foreF', 'ashd', 40.9, (1.7, -22.2), (2.1, -21.4), 1.7, line=False)
    F.muzzle = ('back', F.P(-10.0, -58.0))
    return F


def anims_shelf(F):
    # bent far forward under the case, both hands on the chest straps
    g = stance(4.5, -4.5, 1.4, torso=32, head=-24, hF=(9.0, -27.0), hB=(7.0, -28.0))
    A = {}
    A['idle'] = breathe(g, amp=0.6, ticks=(18, 12, 18, 12))
    wb = Q(g, fF=None, fB=None)
    A['walk'] = walk_cycle(wb, step=7, ticks=9, lift=1.2, bob=0.6)
    A['hurt'] = hurt_pair(g)
    A['stagger'] = std_stagger(g, kneel_hand=(10.0, -10.0), extra=dict(hB=(8.0, -11.0)))
    A['death'] = std_death(g, extra=dict(hB=(4.0, -26.0)), lie_extra=dict(armF=-150, foreF=-10, armB=-160,
                                                                           foreB=-10))
    # A01 책등 밀기 (W 0.75 / A 0.2 / R 0.7): the doors swing half open, the feet scrape back twice, then a deep bow
    # drives the top of the case forward and down like a ram
    op = ('doorsopen',)
    hdd = ('doors',)
    k0 = Q(g, show=op, hide=hdd, fB=(-7.0, 0), torso=36, root=(-0.6, 1.6))
    k1 = Q(k0, fB=(-9.0, 0.6, 20), fF=(4.0, 0), root=(-1.4, 1.8))
    a0 = Q(g, show=op, hide=hdd, torso=58, head=-46, fF=(9.0, 0), fB=(-7.0, 0.6, 30), root=(2.6, 3.0),
           hF=(11.0, -22.0), hB=(9.0, -23.0))
    a1 = Q(a0, torso=74, head=-56, root=(4.0, 4.2))
    a2 = Q(a1, torso=80, root=(4.4, 4.6))
    fr, ix = seq([(12, k0), (10, k1), (12, k0), (11, k1)], [(4, a0), (4, a1), (4, a2)],
                 [(14, a2), (14, Q(a0, torso=50, root=(3.0, 3.0))), (14, Q(g, root=(1.0, 1.6)))])
    A['push'] = A_('push', fr, [(ix[1], ix[2])], parts=['case'])
    # A02 낙장 살포 (W 0.95 / A 0.2 / R 1.15): he straightens, the doors fly open and the case shakes; a shrug flings
    # the loose pages out of the top (the pages are fx entities)
    u0 = Q(g, torso=8, head=-6, root=(0, 0.4), show=op, hide=hdd)
    sh0 = Q(u0, root=(-0.6, 0.6), torso=6)
    sh1 = Q(u0, root=(0.6, 0.2), torso=10)
    t0 = Q(u0, torso=-8, head=0, root=(-1.0, -0.6), hF=(8.0, -31.0), hB=(6.0, -32.0))
    t1 = Q(t0, torso=-4, root=(-0.6, 0.0))
    fr, ix = seq([(12, u0), (9, sh0), (9, sh1), (9, sh0), (9, sh1), (9, sh0)], [(6, t0), (6, t1)],
                 [(23, t1), (23, Q(u0, torso=16)), (23, Q(g))])
    A['scatter'] = A_('scatter', fr, [(ix[1], ix[2])], box=False, shoot=ix[1])
    # struck from behind: the doors are pulled shut, a short shuffle back and he turns
    A['shut'] = dict(loop=False, frames=[(6, Q(g, torso=20, head=-10, root=(-1.0, 1.0))),
                                         (10, Q(g, torso=26, head=-18, root=(-2.0, 1.2), fF=(2.0, 0))),
                                         (8, g)])
    return A


def _shelf():
    F = build_shelf()
    return F, anims_shelf(F), dict(range={'push': 2.7, 'scatter': 6.0})


# ================================================================== R-MON-E02 이름 없는 기록관 (nameless archivist, 2.1 m)
AR_SY = 1.12


def bookmark(F, bone, z, P, group, length=22.0, unfold=0.0, dim=0.0):
    """a steel bookmark blade along +x from the hand (P maps offsets to raw px): a flat ribbon blade with a hinge
    at its end and a cloth tassel at the hilt; unfold > 0 adds the second leaf past the hinge"""
    F.cap(bone, 'ashd', z - 0.2, P(-1.0, 0), P(-4.6, 3.4), 0.5, 0.3, raw=True, group=group, dim=dim, line=False)
    F.cap(bone, 'paperd', z - 0.15, P(-4.6, 3.4), P(-5.2, 6.4), 0.55, 0.25, raw=True, group=group, dim=dim)
    F.cap(bone, 'steel', z, P(0.5, 0), P(2.6, 0), 1.0, raw=True, group=group, dim=dim)
    F.poly(bone, 'steel', z + 0.1, [P(2.4, -1.0), P(length, -0.8), P(length + 0.8, 0), P(length, 0.8), P(2.4, 1.0)],
           raw=True, bevel=0.35, group=group, dim=dim)
    F.cap(bone, 'steel', z + 0.15, P(3.4, -0.1), P(length - 1.0, -0.1), 0.22, raw=True, group=group, dim=dim,
          line=False)
    F.ell(bone, 'steel', z + 0.2, P(length + 0.4, 0), 1.1, 1.1, raw=True, group=group, dim=dim)
    F.ell(bone, 'ashd', z + 0.25, P(length + 0.4, 0), 0.4, 0.4, raw=True, group=group, dim=dim, line=False)
    if unfold:
        L2 = length + unfold
        F.poly(bone, 'steel', z + 0.1, [P(length + 1.0, -0.9), P(L2, -0.6), P(L2 + 2.4, 0), P(L2, 0.6),
                                        P(length + 1.0, 0.9)], raw=True, bevel=0.3, group=group, dim=dim)
        F.cap(bone, 'steel', z + 0.15, P(length + 2.0, -0.1), P(L2 - 0.6, -0.1), 0.2, raw=True, group=group, dim=dim,
              line=False)


def build_archivist():
    F = Fig8(mats_mon(), sx=1.0, sy=AR_SY)
    A = F.cap; E = F.ell; Pl = F.poly
    # ---- a narrow black funeral robe with an ivory hem, a long stole
    F.robes.append(Robe('ash', z=26.0, length=1.97, rt=2.9, rs=2.4, flare=1.4, waist=(-4.0, 3.8), trim='paper',
                        trim_w=0.9))
    legs(F, 'ashd', 'ashd', 'ashd', rth=(2.2, 1.9), rsh=(1.8, 1.5))
    arms(F, 'ash', 'ash', 'skin', near=False, rup=(1.8, 1.6), rfo=(1.6, 1.4))
    A('foreB', 'paper', 8.3, (-1.1, -22.0), (-1.0, -21.2), 1.7, dim=mh.FAR, line=False)
    Pl('torso', 'ash', 19, [(-3.8, -37.0), (1.8, -37.4), (3.6, -34.4), (3.6, -29.4), (2.8, -23.4), (-3.0, -23.4),
                            (-4.0, -29.0), (-4.2, -34.0)], bevel=2.0)
    Pl('pelvis', 'ash', 18.5, [(-3.6, -25.0), (3.4, -25.0), (3.6, -19.4), (-3.7, -19.4)], bevel=1.2)
    # stole: two long dark bands with ivory edging from the neck to below the knee
    A('torso', 'ashd', 27.6, (1.6, -36.6), (2.6, -23.0), 1.1)
    A('tabard', 'ashd', 27.6, (2.6, -23.4), (3.2, -9.0), 1.1, 1.0)
    A('tabard', 'paper', 27.7, (3.2, -10.2), (3.4, -8.8), 1.1, line=False)
    for y in (-33.0, -28.0, -20.0, -14.0):
        A('torso' if y < -23 else 'tabard', 'paperd', 27.8, (1.7 + 0.08 * (y + 37), y), (2.9 + 0.08 * (y + 37), y), 0.22,
          line=False)
    A('torso', 'leather', 20.2, (-3.8, -24.2), (3.6, -24.4), 0.55)
    # ---- head: a hood, the face shingled over with small name plates (ivory and bronze, scored with lines)
    A('head', 'skin', 29, (0.4, -38.4), (0.6, -36.4), 1.5)
    Pl('head', 'ash', 32.8, [(-4.0, -36.4), (-4.4, -41.0), (-3.2, -45.4), (0.4, -46.8), (3.4, -45.8), (4.6, -42.8),
                             (4.4, -39.4), (3.0, -37.0), (0.6, -35.6), (-2.2, -35.0)], bevel=1.8)
    plates = [(1.6, -44.6, 'paper'), (3.6, -44.2, 'bronze'), (0.6, -42.4, 'bronze'), (2.6, -42.0, 'paper'),
              (4.4, -41.6, 'paper'), (1.4, -39.8, 'paper'), (3.4, -39.6, 'bronze'), (2.4, -37.6, 'paper')]
    for k, (x, y, m) in enumerate(plates):
        Pl('head', m, 33.2 + 0.03 * k, [(x - 1.3, y - 0.9), (x + 1.3, y - 0.8), (x + 1.3, y + 0.9), (x - 1.3, y + 0.8)],
           bevel=0.3)
        A('head', 'ashd', 33.21 + 0.03 * k, (x - 0.8, y + 0.05), (x + 0.6, y + 0.05), 0.14, line=False)
    # ---- the near arm and the two bookmark blades (near: weapon bone; far: pole bone on the far hand)
    arms(F, 'ash', 'ash', 'skin', far=False, rup=(1.8, 1.6), rfo=(1.6, 1.4))
    A('foreF', 'paper', 40.9, (1.7, -22.2), (2.1, -21.4), 1.75, line=False)
    bookmark(F, 'weapon', 41.4, F.W, 'blade', 21.0)
    bookmark(F, 'weapon', 41.4, F.W, 'bladeL', 21.0, unfold=20.0)
    E('weapon', 'warnw', 41.8, F.W(21.4, 0), 1.6, 1.6, raw=True, group='hinge', line=False)
    bookmark(F, 'pole', 7.6, F.Wb, 'bladeB', 19.0, dim=mh.FAR * 0.6)
    # ---- the open ledger he reads when calm (held in both hands in front of the chest)
    Pl('handF', 'paper', 43, [(0.6, -22.6), (6.4, -24.2), (6.8, -20.8), (1.0, -19.4)], bevel=0.4, group='ledger')
    Pl('handF', 'leather', 42.9, [(0.2, -22.8), (7.0, -24.6), (7.4, -20.4), (0.6, -18.8)], bevel=0.4, group='ledger')
    for k in range(3):
        A('handF', 'paperd', 43.1, (1.8, -21.6 - 0.5 * k), (5.6, -22.6 - 0.5 * k), 0.15, group='ledger', line=False)
    F.opt |= {'bladeL', 'hinge', 'ledger'}
    F.tip = ('weapon', F.W(22.0, 0), F.W(4.0, 0))
    return F


def anims_archivist(F):
    # upright and narrow, both bookmark blades held low and forward
    g = stance(5.0, -5.0, 0.8, torso=4, head=-2, hF=(10.0, -27.0), weapon_=-8, hB=(7.0, -29.0), pole_=-14)
    A = {}
    A['idle'] = breathe(g, amp=0.5)
    wb = Q(g, fF=None, fB=None)
    A['walk'] = walk_cycle(wb, step=10, ticks=7, lift=1.8, bob=0.5)
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(11.0, -12.0), kneel_w=20, reel_w=-60, drop_w=30,
                               extra=dict(hB=(7.0, -14.0), pole_=30))
    A['death'] = std_death(g, w_fall=10, w_lie=4, w_knee=60, w_reel=-70, extra=dict(hB=(5.0, -26.0), pole_=60))
    # A01 행간 찌르기 (W 0.55 / A 0.2+0.2 / R 0.75): both blades drawn back level (their tips flick open twice),
    # then two straight thrusts in a row, near then far
    b0 = Q(g, hF=(3.0, -31.0), weapon_=-4, hB=(1.0, -32.0), pole_=-6, torso=-2, root=(-1.4, 1.0), fF=(6.0, 0),
           fB=(-6.0, 0))
    b1 = Q(b0, hF=(2.0, -32.0), hB=(0.0, -33.0), root=(-1.8, 1.2))
    t1 = Q(g, hF=(18.0, -31.0), weapon_=0, hB=(4.0, -31.0), pole_=-8, torso=12, head=-8, root=(2.4, 1.6),
           fF=(10.0, 0), fB=(-6.0, 0.4, 20))
    t1b = Q(t1, hF=(19.0, -31.0), root=(2.8, 1.8))
    t2 = Q(t1, hF=(8.0, -30.0), weapon_=-6, hB=(19.0, -33.0), pole_=0, torso=14, root=(3.6, 1.8))
    t2b = Q(t2, hB=(20.0, -33.0), root=(4.0, 2.0))
    fr, ix = seq([(11, b0), (11, b1), (11, b0)], [(6, t1), (6, t1b)], [(6, t2), (6, t2b)],
                 [(15, Q(t2b, torso=10)), (15, Q(g, root=(2.0, 1.0))), (15, g)])
    A['thrust2'] = A_('thrust2', fr, [(ix[1], ix[2]), (ix[2], ix[3])], parts=['blade', 'bladeB'])
    # A02 접힌 쪽 펴기 (W 0.95 / A 0.2 / R 1.3): the folded blade drawn back over the shoulder, its hinge glowing
    # white; a long lunge and the second leaf snaps out mid-thrust (twice the reach); the tip bites the floor
    u0 = Q(g, hF=(0.0, -42.0), weapon_=-170, hB=(8.0, -30.0), pole_=-10, torso=-8, head=-4, root=(-2.0, 0.8),
           fF=(6.0, 0), fB=(-7.0, 0))
    u1 = Q(u0, show=('hinge',), root=(-2.4, 1.0), torso=-10)
    l0 = Q(g, hF=(17.0, -33.0), weapon_=-4, hide=('blade',), show=('bladeL',), hB=(2.0, -30.0), pole_=-30,
           torso=16, head=-10, root=(4.0, 2.4), fF=(12.0, 0), fB=(-8.0, 0.6, 30))
    l1 = Q(l0, hF=(19.0, -30.0), weapon_=6, root=(5.0, 2.8))
    st = Q(l1, hF=(18.0, -26.0), weapon_=18, torso=22, root=(5.0, 3.4))
    fr, ix = seq([(14, u0), (14, u1), (14, u0), (15, u1)], [(6, l0), (6, l1)],
                 [(30, st), (24, Q(st, weapon_=12, hide=())), (24, g)])
    A['unfold'] = A_('unfold', fr, [(ix[1], ix[2])], parts=['bladeL'])
    # A03 기억 봉합 (W 1.3 / A 0.2 / R 1.4): the blades spread wide and low, the masked head tips back while the
    # name plates circle him (fx); the blades cross in front as the paper bands fire
    sp0 = Q(g, hF=(12.0, -22.0), weapon_=40, hB=(-6.0, -22.0), pole_=140, torso=-6, head=-14, root=(0, 0.4))
    sp1 = Q(sp0, head=-20, torso=-8, root=(0, 0.0))
    x0 = Q(g, hF=(8.0, -34.0), weapon_=-40, hB=(9.0, -30.0), pole_=-150, torso=6, head=0, root=(0.6, 1.4))
    fr, ix = seq([(20, sp0), (20, sp1), (19, sp0), (19, sp1)], [(6, x0), (6, Q(x0, root=(0.6, 1.8)))],
                 [(28, Q(x0, torso=10)), (28, Q(sp0, head=-6)), (28, g)])
    A['seal'] = A_('seal', fr, [(ix[1], ix[2])], box=False, shoot=ix[1])
    # calm: reading the open ledger, head bowed (blades hang at the belt)
    rd = Q(g, hF=(7.0, -30.0), weapon_=96, hB=(5.0, -31.0), pole_=100, torso=8, head=20, show=('ledger',))
    A['read'] = dict(loop=True, frames=[(40, rd), (14, Q(rd, head=24)), (40, rd), (20, Q(rd, hF=(7.4, -30.6)))])
    # after two parries: a quick hop back
    A['backstep'] = dict(loop=False, frames=[(6, Q(g, torso=-8, head=-6, root=(-2.0, -1.0), fF=(3.0, 2.0),
                                                   fB=(-7.0, 1.0))), (8, Q(g, root=(-1.0, 1.2)))])
    return A


def _archivist():
    F = build_archivist()
    return F, anims_archivist(F), dict(range={'thrust2': 3.0, 'unfold': 5.0, 'seal': 4.0})


# ================================================================== R-MON-N01 종분 참새 (bell-dust sparrow, 0.62 m)
def build_sparrow():
    s = QuadSkel()
    s.bone('body', None, (-3.6, -8.4), (3.6, -8.4))
    s.bone('head', 'body', (3.4, -10.6), (6.6, -11.6))
    s.bone('beak', 'head', (6.8, -11.4), (9.8, -10.8))
    s.bone('wN', 'body', (0.8, -10.8), (-5.4, -17.4))
    s.bone('wF', 'body', (1.6, -11.2), (-4.4, -17.8))
    s.bone('tail', 'body', (-4.0, -8.8), (-8.6, -8.2))
    s.bone('legN', 'body', (0.8, -5.4), (1.4, 0.0))
    s.bone('legF', 'body', (-0.6, -5.4), (-1.0, 0.0))
    ch = Beast(s, mats_mon(), mb.OUTLINE)
    A = ch.add

    def wing(bone, z, dim, ox, oy):
        P = lambda pts: [(x + ox, y + oy) for x, y in pts]
        Qp = lambda x, y: (x + ox, y + oy)
        g = 'wings'
        A(bone, 'poly', 'bronze', z, pts=P([(1.2, -10.4), (1.6, -13.4), (0.4, -16.4), (-2.6, -18.6), (-5.8, -18.2),
                                           (-7.8, -16.0), (-8.6, -13.2), (-7.0, -12.0), (-5.6, -11.0), (-2.0, -9.8)]),
          bevel=0.9, group=g, dim=dim)
        for k, (a_, b_) in enumerate((((-5.8, -17.6), (-7.6, -13.4)), ((-3.6, -17.8), (-6.0, -12.0)),
                                      ((-1.4, -16.6), (-3.8, -11.0)))):
            A(bone, 'capsule', 'bronzed', z + 0.2, p0=Qp(*a_), p1=Qp(*b_), r0=0.32, r1=0.22, group=g, line=False,
              dim=dim)
        A(bone, 'capsule', 'bronze', z + 0.25, p0=Qp(1.0, -11.0), p1=Qp(-1.4, -16.6), r0=0.8, r1=0.5, group=g, dim=dim)

    wing('wF', 2, 0.3, 0.8, -0.3)
    for leg, z, dim in (('legF', 3.0, 0.25), ('legN', 14.0, 0.0)):
        x0, x1 = (0.8, 1.4) if leg == 'legN' else (-0.6, -1.0)
        A(leg, 'capsule', 'bronzed', z, p0=(x0, -5.4), p1=(x1, -0.5), r0=0.3, r1=0.22, group='legs', dim=dim,
          line=False)
        A(leg, 'capsule', 'bronzed', z + 0.05, p0=(x1, -0.3), p1=(x1 + 1.8, -0.2), r0=0.24, group='legs', dim=dim,
          line=False)
        A(leg, 'capsule', 'bronzed', z + 0.05, p0=(x1, -0.3), p1=(x1 - 1.0, -0.2), r0=0.22, group='legs', dim=dim,
          line=False)
    # tail fan and the one tall bronze quill
    A('tail', 'poly', 'bronzed', 9.4, pts=[(-3.4, -10.0), (-8.6, -9.8), (-9.6, -8.0), (-8.2, -6.8), (-3.6, -7.2)],
      bevel=0.6, group='body')
    A('tail', 'capsule', 'bronze', 9.3, p0=(-4.6, -9.6), p1=(-9.4, -24.6), r0=0.4, r1=0.22, group='quill')
    A('tail', 'poly', 'bronze', 9.25, pts=[(-6.0, -12.6), (-8.2, -16.0), (-9.8, -21.6), (-9.6, -24.4), (-8.6, -21.2),
                                          (-7.0, -16.2), (-5.4, -13.0)], bevel=0.5, group='quill')
    for k in range(3):
        y = -14.6 - 2.8 * k
        A('tail', 'capsule', 'bronzed', 9.35, p0=(-7.2 - 0.85 * k, y), p1=(-8.6 - 0.85 * k, y + 1.4), r0=0.2,
          group='quill', line=False)
    # body: bronze scale plumage, the little cracked bell of the breastbone
    A('body', 'ellipse', 'bronze', 10, c=(-0.2, -8.6), rx=4.6, ry=3.5, rot=-6, group='body')
    for (x, y) in ((-2.4, -10.0), (-0.4, -10.6), (-3.2, -8.0), (-1.2, -8.4), (-2.0, -6.4)):
        A('body', 'capsule', 'bronzed', 10.1, p0=(x - 0.8, y - 0.4), p1=(x + 0.6, y + 0.5), r0=0.28, group='body',
          line=False)
    A('body', 'poly', 'bronze', 10.4, pts=[(1.8, -10.8), (3.2, -10.8), (4.4, -7.8), (5.0, -5.6), (0.6, -5.6),
                                          (1.0, -8.0)], bevel=0.7, group='bell')
    A('body', 'capsule', 'bronze', 10.5, p0=(0.4, -5.6), p1=(5.2, -5.6), r0=0.6, group='bell')
    A('body', 'capsule', 'verd', 10.55, p0=(2.0, -10.2), p1=(1.4, -6.4), r0=0.35, group='bell', line=False)
    A('body', 'capsule', 'dark', 10.6, p0=(3.4, -9.6), p1=(3.0, -7.6), r0=0.18, group='bell', line=False)
    A('body', 'capsule', 'dark', 10.6, p0=(3.0, -7.6), p1=(3.6, -6.2), r0=0.18, group='bell', line=False)
    # the hum of the breastbone (tell): two thin arcs in front of the chest
    for r in (2.4, 4.0):
        pts = [(5.0 + r * math.cos(math.radians(a)), -7.8 + r * math.sin(math.radians(a))) for a in (-50, -17, 17, 50)]
        for k in range(3):
            A('body', 'capsule', 'paper', 10.8, p0=pts[k], p1=pts[k + 1], r0=0.22, group='hum', line=False)
    # three scales lifting before the feather volley (tell)
    for k in range(3):
        A('body', 'poly', 'glint', 10.9, pts=[(-2.8 + 1.6 * k, -12.4 - 0.5 * k), (-1.6 + 1.6 * k, -13.4 - 0.5 * k),
                                             (-1.2 + 1.6 * k, -11.8 - 0.5 * k)], bevel=0.2, group='lift', line=False)
    # head, eye, a short dark beak
    A('head', 'ellipse', 'bronze', 12, c=(5.4, -11.6), rx=2.4, ry=2.1, group='head')
    A('head', 'capsule', 'bronzed', 12.1, p0=(3.6, -13.0), p1=(6.0, -13.4), r0=0.3, group='head', line=False)
    A('head', 'ellipse', 'eye', 12.3, c=(6.2, -12.0), rx=0.45, ry=0.45, group='head', line=False)
    A('beak', 'poly', 'bronzed', 12.2, pts=[(6.8, -12.2), (9.8, -10.9), (6.8, -10.4)], bevel=0.3, group='beak')
    # folded wings (resting / diving)
    A('body', 'poly', 'bronze', 13.0, pts=[(2.2, -11.4), (-0.4, -12.2), (-4.4, -11.4), (-8.4, -9.2), (-5.4, -8.0),
                                          (-0.8, -8.2), (2.0, -9.4)], bevel=0.7, group='fold')
    A('body', 'capsule', 'bronzed', 13.1, p0=(-3.6, -10.6), p1=(-7.8, -9.2), r0=0.3, group='fold', line=False)
    A('body', 'capsule', 'bronzed', 13.1, p0=(1.2, -10.8), p1=(-2.4, -10.4), r0=0.3, group='fold', line=False)
    wing('wN', 20, 0.0, 0.0, 0.0)
    return ch


def anims_sparrow(ch):
    s = ch.skel

    def aim(**kw):
        return {b + '!': d - s.bones[b].angle for b, d in kw.items()}
    A = {}
    beat = [(1.0, 1.2), (0.3, 0.4), (-0.6, -0.6), (0.2, 0.2)]
    trail = {'legN': 60, 'legF': 56}
    H = ('fold', 'hum', 'lift')

    def hov(i, pitch=0.0, dy=0.0, back=0.0, extra=None):
        up, bob = beat[i % 4]
        p = merge(wingp(up, back=back), {'root': (0, -bob + dy), 'body': pitch}, trail, {'hide': H})
        return merge(p, extra) if extra else p
    A['idle'] = dict(loop=True, frames=[(4, hov(i)) for i in range(4)])
    A['fly'] = dict(loop=True, frames=[(4, hov(i, pitch=-8, back=8)) for i in range(4)])
    # on the floor catching its breath: wings folded, the breastbone dull and still (open to every sword)
    rs = {'root': (0, 0), 'head': -4, 'hide': ('wings', 'hum', 'lift'), 'settle': ['legs']}
    A['rest'] = dict(loop=True, frames=[(20, rs), (14, merge(rs, {'body': 4, 'head': 6})),
                                        (20, merge(rs, {'head': -8})), (12, merge(rs, {'body': 2}))])
    A['perch'] = dict(loop=True, frames=list(A['rest']['frames']))
    A['hurt'] = dict(loop=False, frames=[(4, merge(wingp(0.2, back=30), trail, {'root': (-1.5, -1.0), 'body': 18,
                                                                               'head': 10, 'hide': H})),
                                         (10, merge(wingp(0.7, back=10), trail, {'root': (-0.5, 0), 'body': 6,
                                                                                'hide': H}))])
    # A01 처마 쪼기 (W 0.65 / A 0.2 / R 0.75): the breastbone hums twice and the head pulls back, then a low 35-degree
    # stoop with the wings swept back
    def hum(i, k):
        return hov(i, dy=-0.5, extra=merge({'head': -22}, {'hide': ('fold', 'lift') if k else H}))
    dv = merge(wingp(0.35, back=72, lag=0.0, k=0.95), trail, {'body': 35, 'root': (1.0, 0.0), 'hide': H},
               aim(head=30, beak=34))
    dv2 = merge(dv, wingp(0.3, back=78, lag=0.0, k=0.9))
    A['dive'] = dict(loop=False, hit=(7, 9), box=[-6, -15, 18, 13], frames=[
        (6, hum(0, 1)), (6, hum(1, 0)), (6, hum(2, 1)), (6, hum(3, 0)), (7, hov(0, dy=-1.0, back=20)),
        (4, merge(wingp(0.8, back=50, lag=0.0), trail, {'body': 24, 'root': (0.6, -0.6), 'hide': H},
                  aim(head=26, beak=30))), (4, dv),
        (6, dv), (6, dv2),
        (14, merge(wingp(0.2, back=30), trail, {'root': (0.5, 0.4), 'body': 10, 'hide': H})),
        (16, merge(wingp(-0.6, back=6), trail, {'root': (0, 0.6), 'body': -2, 'hide': H})),
        (15, hov(0, dy=-0.6)),
    ])
    # A02 금속 깃털 (W 0.85 / A 0.2 / R 1.1): the wings fold to gather the light, three scales lift off the back, then
    # the wings snap open and the scales fly one after another (fx entities)
    fl = merge({'root': (0, -1.0), 'body': -6, 'head': -6, 'hide': ('wings', 'hum')}, trail)
    sp = merge(wingp(1.1, back=-10, lag=0.0, k=1.05), trail, {'root': (-0.6, -1.4), 'body': -12, 'head': -10,
                                                              'hide': H})
    sp2 = merge(sp, wingp(0.6, back=-4, lag=0.1), {'root': (-0.8, -1.0)})
    A['feather'] = dict(loop=False, hit=(5, 8), frames=[
        (10, merge(fl, {'hide': ('wings', 'hum', 'lift')})), (12, fl), (10, merge(fl, {'root': (0, -1.4)})),
        (10, fl), (9, merge(fl, {'body': -10})),
        (4, sp), (4, sp2), (4, sp),
        (22, hov(1)), (22, hov(2)), (22, hov(3))], shoot=[5, 2, -14], box=False)
    # broken posture: dropped onto the floor, wings splayed
    dn = merge({'root': (0, 0), 'body': 10, 'legN': 50, 'legF': 46, 'hide': H,
                'settle': ['body', 'wings', 'head', 'beak']}, wingp(-0.35, back=-40, lag=0.1), aim(head=4, beak=10))
    A['stagger'] = dict(loop=True, frames=[(18, dn), (6, merge(dn, wingp(0.4, back=-30, lag=0.1),
                                                               {'settle': ['body', 'wings', 'head', 'beak']})),
                                           (14, merge(dn, {'head': 4, 'settle': ['body', 'wings', 'head', 'beak']})),
                                           (8, merge(dn, wingp(0.7, back=-24, lag=0.1),
                                                     {'settle': ['body', 'wings', 'head', 'beak']}))])
    A['death'] = dict(loop=False, frames=[
        (6, merge(wingp(0.2, back=40), trail, {'body': 30, 'head': 20, 'hide': H})),
        (8, merge(wingp(-0.5, back=60), trail, {'root': (0, 2), 'body': 70, 'hide': H})),
        (10, merge(dn, {'body': 12, 'settle': ['body', 'wings', 'head', 'beak']})),
        (60, merge(dn, wingp(-0.25, back=-60, lag=0.1), {'body': 16, 'hide': H,
                                                         'settle': ['body', 'wings', 'head', 'beak']},
                   aim(head=14, beak=18))),
    ])
    return A


def _sparrow():
    ch = build_sparrow()
    return ch, anims_sparrow(ch), dict(range={'dive': 2.4, 'feather': 5.5})


# ================================================================== R-MON-N06 매장 짐승 (burial goat, 2.8 m): the chapter-4 cliff-goat rig
def wheel(A, bone, z, c, rx, ry, rot, spokes, group, dim=0.0):
    """a cart wheel seen at a slant: rim of capsules, hub, spokes at the given angles (deg)"""
    cx, cy = c
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    P = lambda a, k=1.0: (cx + (rx * k * math.cos(a)) * cr - (ry * k * math.sin(a)) * sr,
                          cy + (rx * k * math.cos(a)) * sr + (ry * k * math.sin(a)) * cr)
    n = 14
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        A(bone, 'capsule', 'wood2', z, p0=P(a0), p1=P(a1), r0=1.0, group=group, dim=dim, line=(i % 2 == 0))
        A(bone, 'capsule', 'iron', z + 0.05, p0=P(a0, 1.12), p1=P(a1, 1.12), r0=0.45, group=group, dim=dim, line=False)
    for d in spokes:
        a = math.radians(d)
        A(bone, 'capsule', 'wood2', z - 0.05, p0=P(a, 0.2), p1=P(a, 0.92), r0=0.5, group=group, dim=dim, line=False)
        A(bone, 'capsule', 'wood2', z - 0.05, p0=P(a + math.pi, 0.2), p1=P(a + math.pi, 0.92), r0=0.5, group=group,
          dim=dim, line=False)
    A(bone, 'ellipse', 'iron', z + 0.1, c=(cx, cy), rx=1.4, ry=1.6, group=group, dim=dim)


def build_goat():
    ch = c4.build_cliffram()
    m = ch.mats
    for k, v in mats_mon().items():
        if k not in m:
            m[k] = v
    m['coat'] = M(['#33302a', '#524d43', '#736c5e', '#928a78', '#ada48f', '#c0b7a0'],
                  cut=[0.22, 0.42, 0.60, 0.78, 0.94], rim=0.2, amb=0.3)
    m['coatd'] = M(['#1f1d19', '#38342d', '#544e43', '#71695a', '#8b8270'], cut=[0.26, 0.45, 0.64, 0.86], amb=0.28)
    m['shag'] = M(['#2e2b25', '#4d483e', '#6f685a', '#8f8673', '#aaa08a'], cut=[0.24, 0.45, 0.66, 0.88], amb=0.3)
    A = ch.add
    # the cart wheel wedged slantwise between the horn curls (two spoke sets alternate when it spins)
    for g, sp in (('wheelA', (0, 60, 120)), ('wheelB', (30, 90, 150))):
        wheel(A, 'head', 35.5, (13.0, -58.0), 4.6, 7.6, -18, sp, g)
    # stone grave slabs and a rolled shroud strapped on the back, a dark funeral cloth over the rump
    for k, (x0, x1, top) in enumerate(((-17.0, -9.6, -51.0), (-8.6, -1.6, -48.0))):
        A('body' if k else 'hips', 'poly', 'stone', 21.0 + 0.1 * k,
          pts=[(x0, -36.0), (x1, -36.0), (x1, top + 2.4), (x1 - 1.4, top + 0.4), ((x0 + x1) / 2, top),
               (x0 + 1.4, top + 0.4), (x0, top + 2.4)], bevel=1.0, group='load')
        for j in range(2):
            y = top + 4.0 + 2.4 * j
            A('body' if k else 'hips', 'capsule', 'stoned', 21.05 + 0.1 * k, p0=(x0 + 1.6, y), p1=(x1 - 1.8, y),
              r0=0.22, group='load', line=False)
    A('chest', 'capsule', 'paper', 21.4, p0=(1.0, -40.6), p1=(8.4, -40.2), r0=2.4, group='load')
    A('chest', 'capsule', 'sack', 21.5, p0=(4.6, -42.8), p1=(4.4, -38.2), r0=0.45, group='load', line=False)
    for x in (-12.0, -4.6):
        A('body' if x > -8 else 'hips', 'capsule', 'rope', 21.6, p0=(x, -44.0), p1=(x + 1.0, -24.4), r0=0.5,
          group='load', line=False)
    A('hips', 'poly', 'wine', 20.8, pts=[(-25.0, -37.4), (-12.0, -38.4), (-11.0, -30.0), (-12.6, -25.6),
                                         (-15.4, -27.4), (-18.0, -24.8), (-20.6, -27.6), (-23.6, -25.8),
                                         (-25.4, -30.0)], bevel=0.8, group='load')
    A('hips', 'capsule', 'ash', 20.85, p0=(-24.6, -33.0), p1=(-11.6, -33.4), r0=0.3, group='load', line=False)
    ch.opt_ = ('wheelB',)
    return ch


def anims_goat():
    A = c4.cliffram_anims()
    hideB = ('wheelB',)
    hideA = ('wheelA',)

    def hd(p, h):
        p = dict(p)
        p['hide'] = tuple(p.get('hide', ())) + h
        return p
    for k, a in A.items():
        a['frames'] = [(d, hd(p, hideB)) for d, p in a['frames']]
    # 운반 비탈 돌진 (W 1.15 / A 0.2 / R 1.3): the hooves roll three times and the wheel between the horns turns,
    # then the long downhill run (the sim stops it at a wall: horns stuck)
    ch = A['charge']['frames']
    up, dn = ch[0][1], ch[1][1]

    def spin(p):          # the other spoke set: the wheel has turned a step
        p = dict(p)
        p['hide'] = tuple(h for h in p.get('hide', ()) if h != 'wheelB') + hideA
        return p
    w = [(9, spin(up)), (7, dn), (8, spin(up)), (7, dn), (8, spin(up)), (7, dn), (12, ch[4][1]),
         (11, spin(ch[5][1]))]
    act = [(6, ch[6][1]), (6, ch[7][1])]
    rec = [ch[8], ch[9], ch[10], (20, ch[11][1]), (20, ch[12][1]), (20, ch[13][1])]
    fr = w + act + rec
    A['charge'] = dict(loop=False, hit=(len(w), len(w) + 2), hitparts=['head', 'jaw', 'hornN', 'hornF', 'wheelA'],
                       frames=fr, chains=A['charge']['chains'])
    # horns stuck in a pillar: head low and jammed, legs braced, pulling (loop)
    st = A['stun']['frames']
    A['stuck'] = dict(loop=True, frames=[(12, merge(st[0][1], {'neck': 44, 'head': 24, 'root': (1.0, 2.2)})),
                                         (10, merge(st[0][1], {'neck': 44, 'head': 24, 'root': (-0.4, 2.0),
                                                               'body': -4})),
                                         (12, merge(st[0][1], {'neck': 46, 'head': 26, 'root': (0.4, 2.4)}))],
                      chains=A['stun']['chains'])
    # 짐 털기 (W 0.95 / A 0.2 / R 1.1): the shoulders rise and a little gravel trickles off the load first, then a
    # hard shake throws the gravel low to both sides (fx entities); right under the forelegs stays clear
    base = A['idle']['frames'][0][1]
    rise = merge(base, {'root': (0, -0.6), 'chest': -6, 'neck': -10, 'head': -6, 'body': -2})
    sh0 = merge(rise, {'body': 4, 'hips': 5, 'chest': -9, 'root': (0.6, -0.2)})
    sh1 = merge(rise, {'body': -6, 'hips': -6, 'chest': -3, 'root': (-0.6, -0.8)})
    low = merge(base, {'root': (0, 1.6), 'neck': 10, 'head': 6})
    A['shake'] = dict(loop=False, hit=(5, 7), frames=[(14, rise), (12, merge(rise, {'root': (0, -1.0)})), (11, rise),
                                                      (10, merge(rise, {'root': (0, -1.2), 'neck': -12})),
                                                      (10, rise), (6, sh0), (6, sh1),
                                                      (22, low), (22, merge(low, {'root': (0, 1.0)})), (22, base)],
                      box=False, chains=A['idle']['chains'])
    for k in ('stun', 'kick'):
        A.pop(k, None)
    return A


def _goat():
    return build_goat(), anims_goat(), dict(range={'charge': 6.0, 'shake': 4.0})


# ================================================================== R-MON-B01 무음 종지기 (the silent bell keeper, 7.2 m -> ~165 px)
# The inner human is the scaled humanoid rig (x3); the split bell is a back shell behind the body and a front flap
# hinged at the crown (P1). In phase 2 the flap has fallen (the two shell steps of the arena) and the shell's front
# edge is torn. Telegraph art: three rim notches light orange in turn before the slam (heavy); everything else is
# dull bronze, bandage and bone.
BK_S = 3.0


def build_bellkeeper():
    S = BK_S
    F = Fig8(mats_mon(), sx=S, sy=S)
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W; Wb = F.Wb
    F.bone('flap', 'torso', (4.0, -55.0))
    # ---- legs: heavy, bandaged, wrapped feet
    legs(F, 'band', 'band', 'sackd', rth=(3.0, 2.6), rsh=(2.8, 2.4), big_boot=1.15)
    for side, z, dim in (('B', 10, mh.FAR), ('F', 24, 0.0)):
        kx = 1.2 if side == 'F' else -1.3
        for yy in (-10.0, -6.6):
            A('shin' + side, 'sackd', z + 0.4, (kx - 2.6, yy - 0.8), (kx + 2.4, yy + 0.4), 0.3, dim=dim, line=False)
    # ---- far arm (behind the shell) and the pendulum: a bronze rod-chain with a clapper ball
    A('armB', 'skin2', 6, (-1.6, -33.4), (-1.4, -26.8), 1.5, 1.3, dim=mh.FAR)
    A('foreB', 'band', 6, (-1.4, -26.8), (-1.0, -21.0), 1.4, 1.2, dim=mh.FAR)
    E('handB', 'skin2', 6.2, (-0.9, -19.8), 1.5, 1.6, dim=mh.FAR)
    L = 31.0 * S
    for k in range(10):
        x0, x1 = L * k / 10, L * (k + 1) / 10
        E('pole', 'bronzed' if k % 2 else 'bronze', 7.0, Wb((x0 + x1) / 2, 0), (x1 - x0) * 0.62, 0.9 * S, raw=True,
          group='pend', dim=0.1)
    A('pole', 'iron', 6.9, Wb(0, 0), Wb(L, 0), 0.32 * S, raw=True, group='pend', line=False, dim=0.1)
    E('pole', 'bronze', 7.2, Wb(L + 4.4 * S, 0), 4.6 * S, 4.4 * S, raw=True, group='pend', dim=0.05)
    for k in range(3):
        A('pole', 'bronzed', 7.3, Wb(L + (2.4 + 1.6 * k) * S, -2.8 * S), Wb(L + (2.4 + 1.6 * k) * S, -0.8 * S),
          0.2 * S, raw=True, group='pend', line=False)
    A('pole', 'bronzed', 7.3, Wb(L + 1.6 * S, -2.0 * S), Wb(L + 6.4 * S, -1.2 * S), 0.18 * S, raw=True, group='pend',
      line=False)
    # ---- the back shell of the split bell (crown above the head, the lip flaring to the knees)
    shell = [(-5.0, -55.6), (3.0, -55.6), (7.0, -53.4), (9.0, -48.4), (10.0, -40.0), (11.4, -31.0), (13.0, -24.0),
             (15.6, -18.0), (16.4, -15.0), (-19.4, -15.0), (-18.6, -18.0), (-16.0, -24.0), (-14.2, -31.0),
             (-12.8, -40.0), (-11.8, -48.4), (-9.6, -53.4)]
    Pl('torso', 'bell', 12, shell, bevel=3.0 * S)
    Pl('torso', 'belld', 12.1, [(2.6, -53.6), (6.4, -52.6), (8.2, -48.0), (9.0, -40.0), (10.4, -31.0),
                                  (12.0, -24.0), (14.4, -17.6), (14.6, -16.4), (1.0, -16.4), (0.0, -30.0),
                                  (0.6, -44.0)], bevel=1.0, line=False)
    A('torso', 'bell', 12.2, (-19.6, -15.4), (16.6, -15.4), 1.1)
    A('torso', 'bell', 12.15, (-6.0, -56.0), (3.8, -56.0), 1.0)
    E('torso', 'bell', 12.05, (-1.0, -57.4), 2.0, 1.6)                       # the crown loop
    E('torso', 'dark', 12.06, (-1.0, -57.4), 0.8, 0.6, line=False)
    # verdigris streaks, work tally marks (strokes in fives) and the three rim notches (lit in turn as the tell)
    for (x0, y0, x1, y1) in ((-9.0, -50.0, -10.6, -40.0), (-13.4, -30.0, -15.4, -21.0), (6.2, -50.6, 7.4, -44.0)):
        A('torso', 'verd', 12.3, (x0, y0), (x1, y1), 0.55, 0.35, line=False)
    for row, y in enumerate((-44.0, -37.0, -30.0)):
        x = -10.4 + row * 0.6
        for grp in range(2 - (row == 2)):
            for k in range(4):
                A('torso', 'belld', 12.4, (x + 0.9 * k, y), (x + 0.9 * k + 0.2, y + 2.6), 0.18, line=False)
            A('torso', 'belld', 12.4, (x - 0.4, y + 2.2), (x + 3.4, y + 0.4), 0.18, line=False)
            x += 4.6
    for k, x in enumerate((-16.4, -12.6, -8.8)):
        A('torso', 'dark', 12.5, (x, -16.6), (x + 0.8, -14.6), 0.45, line=False)
        A('torso', 'warno', 12.6, (x - 0.2, -17.2), (x + 1.0, -14.4), 0.75, group='notch%d' % (k + 1), line=False)
    # torn front edge of the shell (phase 2): jagged bronze teeth and the shell's dark inside
    Pl('torso', 'belld', 12.7, [(1.6, -50.0), (3.6, -47.0), (2.0, -43.4), (4.4, -40.0), (2.6, -36.0), (5.0, -31.6),
                                  (3.2, -27.0), (6.4, -22.0), (5.0, -18.6), (8.6, -15.6), (14.6, -16.0), (13.0, -24.0),
                                  (11.4, -31.0), (10.0, -40.0), (9.0, -48.4)], bevel=0.6, group='torn', line=False)
    # rags of the keeper's dark habit hanging under the rim
    ragged(F, 'pelvis', 'wine', 11.5, -14.0, 10.0, -16.0, -10.4, 7, seed=3, w=1.1)
    # ---- the inner human: lean, bound in bandage, the ribcage; head in the crown, eyes and ears wrapped
    Pl('torso', 'skin2', 19, [(-3.6, -37.0), (1.8, -37.4), (3.6, -34.4), (3.4, -29.4), (2.6, -23.4), (-2.8, -23.4),
                             (-3.6, -29.0), (-4.0, -34.0)], bevel=1.8)
    for k, y in enumerate((-35.0, -33.2, -31.4, -29.6)):
        A('torso', 'skind' if 'skind' in F.ch.mats else 'sackd', 19.2, (-1.0, y), (3.2, y + 0.8 + 0.2 * k), 0.32,
          line=False)
        A('torso', 'paperd', 19.3, (-0.6, y - 0.5), (3.0, y + 0.3 + 0.2 * k), 0.26, line=False, group='ribs')
    A('torso', 'band', 19.4, (-3.8, -27.0), (3.2, -25.6), 1.0)
    A('torso', 'band', 19.4, (-3.6, -36.0), (2.6, -31.0), 0.7)
    Pl('pelvis', 'band', 18.5, [(-3.6, -25.0), (3.0, -25.0), (3.4, -19.4), (-3.7, -19.4)], bevel=1.2)
    A('head', 'skin2', 29, (0.2, -38.4), (0.4, -36.4), 1.4)
    E('head', 'skin2', 30, (0.8, -41.4), 3.0, 3.6)
    A('head', 'band', 30.4, (-2.2, -42.6), (3.8, -42.2), 1.0)                 # eyes bound
    E('head', 'band', 30.5, (-0.6, -41.4), 1.4, 1.7)                          # ear wrapped
    A('head', 'sackd', 30.3, (1.6, -38.8), (3.4, -39.0), 0.25, line=False)   # the shut mouth
    # ---- the front flap of the bell (phase 1): hinged at the crown front, covers the torso but a slit
    flap = [(-1.6, -54.8), (4.0, -55.2), (7.0, -53.4), (9.0, -48.4), (10.0, -40.0), (11.4, -31.0), (13.0, -24.0),
            (15.6, -18.0), (16.4, -15.0), (-2.0, -15.0), (-2.6, -20.0), (-3.0, -28.0), (-3.2, -38.0), (-2.8, -48.0)]
    Pl('flap', 'bell', 36, flap, bevel=3.0 * S, group='flap')
    A('flap', 'bell', 36.1, (-2.2, -15.4), (16.6, -15.4), 1.1, group='flap')
    A('flap', 'verd', 36.2, (8.0, -46.0), (9.6, -36.0), 0.5, 0.3, group='flap', line=False)
    A('flap', 'verd', 36.2, (2.0, -30.0), (3.2, -22.0), 0.6, 0.35, group='flap', line=False)
    for k in range(4):
        A('flap', 'belld', 36.3, (5.4 + 1.0 * k, -40.0), (5.6 + 1.0 * k, -37.4), 0.18, group='flap', line=False)
    A('flap', 'belld', 36.3, (5.0, -37.8), (9.0, -39.6), 0.18, group='flap', line=False)
    Pl('flap', 'belld', 36.05, [(-1.6, -54.4), (0.6, -54.6), (-0.4, -48.0), (-0.8, -38.0), (-0.6, -28.0),
                                (-0.2, -20.0), (0.4, -15.6), (-2.0, -15.6), (-2.6, -20.0), (-3.0, -28.0),
                                (-3.2, -38.0), (-2.8, -48.0)], bevel=0.5 * S, group='flap', line=False)
    # ---- near arm (in front): lean, bandaged, the padded bell hammer
    A('armF', 'skin2', 40, (1.2, -33.0), (1.6, -26.6), 1.6, 1.4)
    A('foreF', 'band', 40, (1.6, -26.6), (2.0, -21.0), 1.5, 1.3)
    A('foreF', 'sackd', 40.2, (0.6, -24.6), (2.8, -23.8), 0.25, line=False)
    E('handF', 'skin2', 42, (2.1, -19.6), 1.6, 1.8)
    E('handF', 'warnw', 42.2, (2.0, -21.2), 1.8, 0.8, group='wrist', line=False)    # the open wrist after the slam
    H = 20.0 * S
    A('weapon', 'shelf', 41.0, W(-3.0 * S, 0), W(H, 0), 0.8 * S, raw=True, group='weapon')
    A('weapon', 'iron', 41.05, W(H - 1.0 * S, 0), W(H + 0.6 * S, 0), 1.0 * S, raw=True, group='weapon', line=False)
    A('weapon', 'sack', 41.2, W(H + 3.0 * S, -5.6 * S), W(H + 3.0 * S, 5.6 * S), 3.4 * S, raw=True, group='weapon')
    for k in (-3.6, 0.0, 3.6):
        A('weapon', 'rope', 41.3, W(H + 0.2 * S, k * S), W(H + 5.8 * S, k * S + 0.4 * S), 0.35 * S, raw=True,
          group='weapon', line=False)
    A('weapon', 'sackd', 41.25, W(H + 5.6 * S, -5.0 * S), W(H + 5.6 * S, 5.0 * S), 0.5 * S, raw=True, group='weapon',
      line=False)
    F.opt |= {'notch1', 'notch2', 'notch3', 'torn', 'wrist'}
    F.tip = ('weapon', W(H + 3.0 * S, 5.6 * S), W(H * 0.5, 0))
    F.muzzle = ('torso', F.P(0.0, -15.0))
    return F


def anims_bellkeeper(F):
    S = BK_S
    # raw px targets (the rig is x3): weight low, the hammer held across the front, the pendulum ball resting on
    # the floor behind
    g = stance(7.0 * S, -7.0 * S, 1.0 * S, torso=8, head=4, hF=(9.0 * S, -22.0 * S), weapon_=-30,
               hB=(-6.0 * S, -21.0 * S), pole_=150)
    A = {}
    A['idle'] = breathe(g, amp=0.5 * S, ticks=(22, 16, 22, 16))
    A['still'] = dict(loop=True, frames=[(60, Q(g, head=16, torso=12))])
    wb = Q(g, fF=None, fB=None)
    A['walk'] = walk_cycle(wb, step=10.0 * S, ticks=10, lift=2.4 * S, bob=0.8 * S)
    A['hurt'] = hurt_pair(g, back=-2.0)
    A['stagger'] = std_stagger(g, kneel_hand=(12.0 * S, -10.0 * S), kneel_w=10, reel_w=-60, drop_w=0,
                               extra=dict(hB=(-7.0 * S, -12.0 * S), pole_=170))
    # A01 무음 내려찍기 (W 1.2 / A 0.2 / R 1.5): the hammer goes up over the crown while the three rim notches light
    # in turn; the slam lands 2-4 m in front; the hammer stays down, the wrist open (counter window)
    up0 = Q(g, hF=(3.0 * S, -46.0 * S), weapon_=-150, torso=-4, head=-4, root=(-1.0 * S, 0.6 * S))
    up1 = Q(up0, hF=(1.0 * S, -50.0 * S), weapon_=-170, torso=-8, root=(-1.6 * S, 0.4 * S))
    n1 = Q(up0, show=('notch1',)); n2 = Q(up1, show=('notch1', 'notch2'))
    n3 = Q(up1, show=('notch1', 'notch2', 'notch3'), weapon_=-176)
    s0 = Q(g, hF=(14.0 * S, -40.0 * S), weapon_=-60, torso=14, head=8, root=(2.0 * S, 1.2 * S), fF=(10.0 * S, 0),
           fB=(-7.0 * S, 0.4 * S, 20))
    s1 = Q(s0, hF=(17.0 * S, -26.0 * S), weapon_=8, torso=24, root=(3.0 * S, 2.4 * S))
    s2 = Q(s1, hF=(17.0 * S, -20.0 * S), weapon_=26, torso=28, root=(3.2 * S, 2.8 * S), noclamp=False)
    hold = Q(s2, show=('wrist',))
    fr, ix = seq([(12, up0), (12, n1), (14, n2), (14, n2), (20, n3)], [(4, s0), (4, s1), (4, s2)],
                 [(30, hold), (30, Q(hold, root=(3.0 * S, 2.6 * S))), (30, Q(g, root=(1.0 * S, 1.2 * S)))])
    A['slam'] = A_('slam', fr, [(ix[1], ix[2])])
    # A02 허공 종추 (W 1.0 / A 0.2 / R 1.2): the pendulum is swung up overhead until it knocks on the ceiling (low
    # hum), then a wide sweep across the front, low (jump it) or high (stay under it)
    hk0 = Q(g, hB=(-2.0 * S, -50.0 * S), pole_=-100, torso=-6, head=-8, root=(-1.0 * S, 0.6 * S),
            z={'pend': 30, 'armB': 30, 'foreB': 30, 'handB': 30})
    hk1 = Q(hk0, pole_=-96, root=(-1.0 * S, 0.9 * S))
    hk2 = Q(hk0, pole_=-104)

    def sweep(lo):
        zz = {'pend': 40, 'armB': 34, 'foreB': 34, 'handB': 34}
        if lo:
            a0 = Q(g, hB=(6.0 * S, -32.0 * S), pole_=-40, torso=10, head=4, root=(1.4 * S, 1.4 * S), z=zz)
            a1 = Q(a0, hB=(10.0 * S, -24.0 * S), pole_=26, torso=16, root=(2.4 * S, 2.4 * S))
            a2 = Q(a1, hB=(9.0 * S, -22.0 * S), pole_=40, torso=18)
        else:
            a0 = Q(g, hB=(6.0 * S, -40.0 * S), pole_=-60, torso=4, head=0, root=(1.2 * S, 0.8 * S), z=zz)
            a1 = Q(a0, hB=(11.0 * S, -38.0 * S), pole_=-6, torso=8, root=(2.0 * S, 1.2 * S))
            a2 = Q(a1, hB=(10.0 * S, -36.0 * S), pole_=8, torso=10)
        return a0, a1, a2
    for nm, lo in (('swing_lo', True), ('swing_hi', False)):
        a0, a1, a2 = sweep(lo)
        r0 = Q(a2, pole_=70 if lo else 50, hB=(7.0 * S, -26.0 * S))
        fr, ix = seq([(12, hk0), (10, hk1), (8, hk2), (10, hk1), (10, hk2), (10, hk1)], [(4, a0), (4, a1), (4, a2)],
                     [(24, r0), (24, Q(r0, pole_=110, hB=(-1.0 * S, -24.0 * S))), (24, g)])
        A[nm] = A_(nm, fr, [(ix[1], ix[2])], parts=['pend'])
    # bell flap swung open: the ribcage bared (after the pulse / the echo; the sim holds it)
    op = Q(g, torso=-6, head=-12, hF=(8.0 * S, -20.0 * S), weapon_=40, hB=(-6.0 * S, -20.0 * S), pole_=150,
           flap=-42, root=(0, 0.6 * S))
    A['open'] = dict(loop=True, frames=[(16, op), (14, Q(op, flap=-46, torso=-8, root=(0, 0.3 * S))), (16, op),
                                        (14, Q(op, flap=-40, torso=-5))])
    # phase 1 -> 2: the flap tears off and drops (the sim spawns the two shell steps), the first real breath
    t0 = Q(g, flap=-20, torso=-10, head=-14, root=(-1.0 * S, 0.4 * S))
    t1 = Q(t0, flap=-60, torso=-14, head=-20, root=(-1.4 * S, 0.0))
    A['tear'] = dict(loop=False, frames=[(14, t0), (14, Q(t1, flap=-40)), (14, t1),
                                         (12, Q(g, torso=-4, head=-6, hide=('flap',), show=('torn',))),
                                         (24, Q(g, torso=4, head=4, hide=('flap',), show=('torn',),
                                                root=(0, 1.6 * S))),
                                         (30, Q(g, hide=('flap',), show=('torn',)))])
    A['death'] = std_death(g, w_fall=0, w_lie=-10, w_knee=30, w_reel=-60, extra=dict(hB=(-8.0 * S, -10.0 * S),
                                                                                    pole_=170))
    # ---- phase 2 / 3 versions (flap gone, shell torn) + the new attacks
    def P2(p):
        p = dict(p)
        p['hide'] = tuple(sorted(set(p.get('hide', ())) | {'flap'}))
        p['show'] = tuple(sorted(set(p.get('show', ())) | {'torn'}))
        return p

    def p2anim(a):
        b = dict(a)
        b['frames'] = [(d, P2(p)) for d, p in a['frames']]
        return b
    for k in ('idle', 'still', 'walk', 'hurt', 'stagger', 'slam', 'swing_lo', 'swing_hi', 'death'):
        A[k + '2'] = p2anim(A[k])
    del A['death']
    A['death'] = A.pop('death2')
    # 소거 맥동 (W 1.6 / A 0.2 / R 1.8): crouched, both weights set down on the floor; three slow breaths in while the
    # ring under the feet narrows (fx); then a stamp: the silence runs out along the floor both ways (fx)
    c0 = P2(Q(g, hF=(12.0 * S, -12.0 * S), weapon_=10, hB=(-10.0 * S, -14.0 * S), pole_=170, torso=20, head=10,
              root=(0, 4.0 * S), fF=(8.0 * S, 0), fB=(-8.0 * S, 0)))
    c1 = Q(c0, root=(0, 3.4 * S), torso=16, head=4)
    st0 = P2(Q(g, hF=(10.0 * S, -16.0 * S), weapon_=20, hB=(-9.0 * S, -16.0 * S), pole_=160, torso=6, head=-4,
               root=(0, 1.0 * S), fF=(8.0 * S, 3.0 * S, -10), fB=(-8.0 * S, 0)))
    st1 = Q(st0, fF=(8.0 * S, 0), root=(0, 2.6 * S), torso=12)
    fr, ix = seq([(16, c0), (16, c1), (16, c0), (16, c1), (16, c0), (16, Q(c1, root=(0, 3.0 * S)))],
                 [(6, st0), (6, st1)], [(36, Q(st1, torso=8)), (36, Q(st1, torso=4, root=(0, 2.0 * S))), (36, P2(g))])
    A['pulse'] = A_('pulse', fr, [(ix[1], ix[2])], box=False, shoot=ix[1] + 1)
    op2 = P2(Q(op, flap=0, torso=-14, head=-20, hF=(6.0 * S, -18.0 * S), hB=(-5.0 * S, -18.0 * S),
               root=(0.6 * S, 0.0)))
    A['open2'] = dict(loop=True, frames=[(16, op2), (14, Q(op2, torso=-16, root=(0.6 * S, -0.3 * S))), (16, op2),
                                         (14, Q(op2, torso=-12))])
    # 종속의 사람 (W 1.1 / A 0.2 x2 / R 1.65): the inner human leans out and plants both hands on the floor, then two
    # shoves from inside outward: the near zone, then the far zone (inside the bell is clear on the second)
    lean = P2(Q(g, torso=40, head=10, hF=(16.0 * S, -2.0 * S), weapon_=90, hB=(13.0 * S, -3.0 * S), pole_=120,
                root=(1.0 * S, 3.0 * S), fF=(8.0 * S, 0), fB=(-7.0 * S, 0)))
    lean2 = Q(lean, root=(1.4 * S, 3.6 * S), torso=44)
    p1a = Q(lean, torso=20, head=0, hF=(20.0 * S, -24.0 * S), weapon_=-10, hB=(18.0 * S, -26.0 * S),
            root=(3.0 * S, 1.6 * S), fF=(12.0 * S, 0), fB=(-6.0 * S, 0.4 * S, 20))
    p1b = Q(p1a, hF=(22.0 * S, -26.0 * S), root=(3.6 * S, 1.6 * S))
    mid = Q(p1b, hF=(12.0 * S, -26.0 * S), hB=(11.0 * S, -27.0 * S), torso=14, root=(3.0 * S, 1.4 * S))
    p2a = Q(p1a, hF=(26.0 * S, -22.0 * S), hB=(24.0 * S, -24.0 * S), torso=26, root=(5.0 * S, 2.0 * S),
            fF=(14.0 * S, 0))
    p2b = Q(p2a, hF=(28.0 * S, -22.0 * S), root=(5.6 * S, 2.2 * S))
    fr, ix = seq([(16, lean), (16, lean2), (16, lean), (18, lean2)], [(6, p1a), (6, p1b)], [(10, mid)],
                 [(6, p2a), (6, p2b)], [(30, Q(p2b, torso=30)), (30, Q(lean, root=(2.0 * S, 2.4 * S))),
                                        (29, P2(g))])
    A['push2'] = A_('push2', fr, [(ix[1], ix[2]), (ix[3], ix[4])], parts=['handF', 'handB', 'foreF', 'foreB'],
                    tips=False)
    # phase 2 -> 3: he draws both hands into his chest to stop his own breath
    hu = P2(Q(g, hF=(4.0 * S, -30.0 * S), weapon_=80, hB=(3.0 * S, -31.0 * S), pole_=160, torso=18, head=20,
              root=(0, 1.8 * S)))
    A['hush'] = dict(loop=False, frames=[(14, P2(Q(g, torso=4, head=-6))), (20, hu), (30, Q(hu, torso=22, head=24)),
                                         (26, hu)])
    # 소리 없는 잔향 (W 1.8 / A 0.6 / R 2.2): crouched low, hands spread flat on the floor as he covers the plates in
    # turn (the plates go dark, fx), then a long low push of the last plate's tremor along the floor
    e0 = P2(Q(g, hF=(14.0 * S, -2.0 * S), weapon_=0, hB=(-12.0 * S, -3.0 * S), pole_=180, torso=30, head=14,
              root=(0, 4.4 * S), fF=(9.0 * S, 0), fB=(-9.0 * S, 0)))
    e1 = Q(e0, hF=(18.0 * S, -2.0 * S), torso=34, root=(0.6 * S, 4.8 * S))
    e2 = Q(e0, hB=(-16.0 * S, -3.0 * S), torso=26, root=(-0.6 * S, 4.6 * S))
    ea = Q(e0, hF=(22.0 * S, -6.0 * S), hB=(16.0 * S, -6.0 * S), pole_=60, torso=40, root=(2.0 * S, 4.2 * S),
           z={'pend': 30, 'armB': 30, 'foreB': 30, 'handB': 30})
    fr, ix = seq([(20, e0), (20, e1), (20, e0), (20, e2), (28, e0)], [(12, ea), (12, Q(ea, root=(2.4 * S, 4.4 * S))),
                                                                       (12, ea)],
                 [(44, Q(op2, root=(0, 1.0 * S))), (44, op2), (44, P2(g))])
    A['echo'] = A_('echo', fr, [(ix[1], ix[2])], box=False, shoot=ix[1])
    return A


def _bellkeeper():
    F = build_bellkeeper()
    return F, anims_bellkeeper(F), dict(range={'slam': 5.0, 'swing_lo': 7.0, 'swing_hi': 7.0, 'push2': 5.5})


# ================================================================== fx_s5
FX_BOX = (-40, -46, 80, 52)


class FxS5:
    def __init__(self):
        sk = Skeleton()
        sk.add('root', None, (0, 0), 0)
        self.ch = Character(sk, mats_mon())
        self.skel = sk
        self.tip = None
        self.muzzle = None

    def render(self, pose, box, hide=(), extra=()):
        return self.ch.render({}, box, extra=tuple(extra))


def fx_plate(state, k=0):
    """the lure plate: a small bronze plate hung from a short post. state: idle / ring (swinging, glints) / dark
    (wrapped and silenced)"""
    sw = (0.0, 2.2, -1.6, 1.0)[k % 4] if state == 'ring' else 0.0
    out = [fxshape('capsule', 'wood2', 20, p0=(0, 0), p1=(0, -19.0), r0=1.1, r1=0.9),
           fxshape('capsule', 'wood2', 20.1, p0=(-5.0, -19.0), p1=(5.4, -19.0), r0=0.9),
           fxshape('capsule', 'rope', 20.2, p0=(0.0, -18.6), p1=(sw * 0.4, -16.0), r0=0.35, line=False),
           fxshape('poly', 'stone', 19.5, pts=[(-4.0, 0), (4.0, 0), (3.0, -2.2), (-3.0, -2.2)], bevel=0.6)]
    cx = sw
    m = 'bronze' if state != 'dark' else 'belld'
    out.append(fxshape('poly', m, 21, pts=[(cx - 3.6, -16.2), (cx + 3.6, -16.2), (cx + 4.4, -7.4), (cx - 4.4, -7.4)],
                       bevel=1.0))
    out.append(fxshape('capsule', 'bronzed' if state != 'dark' else 'dark', 21.1, p0=(cx - 2.2, -13.0),
                       p1=(cx + 2.2, -13.0), r0=0.3, line=False))
    out.append(fxshape('capsule', 'bronzed' if state != 'dark' else 'dark', 21.1, p0=(cx - 2.6, -10.4),
                       p1=(cx + 2.6, -10.4), r0=0.3, line=False))
    if state == 'dark':
        out.append(fxshape('poly', 'sackd', 21.3, pts=[(cx - 4.8, -15.0), (cx + 4.6, -12.6), (cx + 4.8, -9.4),
                                                       (cx - 4.6, -11.2)], bevel=0.6))
    if state == 'ring':
        for r in ((7.0, 9.4) if k % 2 == 0 else (8.2, 10.8)):
            for sd in (-1, 1):
                pts = [(cx + sd * r * math.cos(math.radians(a)), -11.8 + r * math.sin(math.radians(a)))
                       for a in (-40, -13, 13, 40)]
                for j in range(3):
                    out.append(fxshape('capsule', 'paper', 22, p0=pts[j], p1=pts[j + 1], r0=0.32, line=False))
    return out


def fx_wallplate(lit):
    out = [fxshape('poly', 'stoned', 18, pts=[(-7.0, -2.0), (7.0, -2.0), (7.6, -13.0), (-7.6, -13.0)], bevel=0.8),
           fxshape('poly', 'bronze' if lit else 'bronzed', 19, pts=[(-5.0, -4.0), (5.0, -4.0), (5.0, -11.0),
                                                                     (-5.0, -11.0)], bevel=0.8)]
    for j in range(3):
        out.append(fxshape('capsule', 'belld', 19.2, p0=(-3.4, -9.4 + 2.0 * j), p1=(3.0 - 0.8 * j, -9.4 + 2.0 * j),
                           r0=0.22, line=False))
    if lit:
        out.append(fxshape('capsule', 'glint', 19.3, p0=(-4.4, -10.4), p1=(-1.4, -10.4), r0=0.3, line=False))
    out.append(fxshape('poly', 'stone', 19.4, pts=[(2.6, -2.0), (8.0, -2.0), (8.4, -6.4), (5.0, -7.6)], bevel=0.8))
    return out


def fx_sheetp(k):
    a = math.radians((0, 35, 80, 130)[k % 4])
    w, h = 4.2, 3.0 * (0.4 + 0.6 * abs(math.cos(a * 1.3)))
    c, s_ = math.cos(a * 0.5), math.sin(a * 0.5)
    pts = [(-w * c + h * s_, -6.0 - w * s_ - h * c), (w * c + h * s_, -6.0 + w * s_ - h * c),
           (w * c - h * s_, -6.0 + w * s_ + h * c), (-w * c - h * s_, -6.0 - w * s_ + h * c)]
    pts = [(x, y) for x, y in pts]
    out = [fxshape('poly', 'paper', 20, pts=pts, bevel=0.4)]
    out.append(fxshape('capsule', 'paperd', 20.1, p0=((pts[0][0] + pts[3][0]) / 2 + 0.6, (pts[0][1] + pts[3][1]) / 2),
                       p1=((pts[1][0] + pts[2][0]) / 2 - 0.6, (pts[1][1] + pts[2][1]) / 2), r0=0.25, line=False))
    out.append(fxshape('capsule', 'paperd', 19.0, p0=(-7.0, -6.0), p1=(-10.0 - k % 2, -5.6), r0=0.3, line=False))
    return out


def fx_feather(k):
    j = (0.0, 0.5)[k % 2]
    return [fxshape('poly', 'bronze', 20, pts=[(-3.6, -3.0), (0.0, -4.4 - j), (3.8, -3.0), (0.0, -1.6 + j)], bevel=0.4),
            fxshape('capsule', 'bronzed', 20.1, p0=(-2.6, -3.0), p1=(3.0, -3.0), r0=0.2, line=False),
            fxshape('capsule', 'paper', 19.0, p0=(-5.0, -3.0), p1=(-9.0, -3.0), r0=0.3, r1=0.15, line=False)]


def fx_gravel(k):
    out = []
    for i, (x, y, r) in enumerate(((-3.0, -2.6, 1.8), (1.2, -3.6, 1.5), (3.6, -1.8, 1.3), (-0.4, -1.4, 1.1))):
        a = k * 0.9 + i
        out.append(fxshape('ellipse', 'stone' if i % 2 else 'stoned', 20 + 0.1 * i,
                           c=(x + 0.5 * math.cos(a), y + 0.5 * math.sin(a)), rx=r, ry=r * 0.8, rot=30 * k + 20 * i))
    out.append(fxshape('capsule', 'sackd', 19.0, p0=(-6.0, -2.0), p1=(-10.0, -1.6), r0=0.4, line=False))
    return out


def fx_weight(k):
    """the falling bell weight (clapper ball with its loop), k: 0 falling, 1..3 the thud on the floor"""
    if k == 0:
        return [fxshape('ellipse', 'bronze', 20, c=(0, -6.6), rx=6.0, ry=6.2),
                fxshape('ellipse', 'bronzed', 20.1, c=(0, -13.6), rx=1.8, ry=1.6),
                fxshape('capsule', 'bronzed', 20.2, p0=(-3.0, -9.6), p1=(3.0, -9.6), r0=0.4, line=False),
                fxshape('capsule', 'rope', 19.6, p0=(0, -15.0), p1=(0, -26.0), r0=0.6, line=False)]
    r = (9.0, 14.0, 17.0)[k - 1]
    out = [fxshape('ellipse', 'bronze', 20, c=(0, -6.0), rx=6.0, ry=5.6),
           fxshape('ellipse', 'bronzed', 20.1, c=(0, -12.4), rx=1.8, ry=1.6)]
    for sd in (-1, 1):
        out.append(fxshape('ellipse', 'sack', 19.0 + 0.1 * k, c=(sd * r * 0.7, -1.6 - 0.6 * k), rx=r * 0.45,
                           ry=2.0 + 0.4 * (3 - k), line=k < 3))
    return out


def fx_nameplate(lit, k=0):
    j = (0.0, 0.3)[k % 2]
    out = [fxshape('poly', 'paper' if not lit else 'warnw', 20, pts=[(-3.0, -5.6 - j), (3.0, -5.2), (3.0, -1.6 + j),
                                                                     (-3.0, -2.0)], bevel=0.4),
           fxshape('capsule', 'bronzed', 20.1, p0=(-2.0, -3.6), p1=(1.8, -3.5), r0=0.22, line=False)]
    return out


def fx_band(k):
    out = []
    n = 6
    for i in range(n):
        x0 = -14.0 + 28.0 * i / n
        x1 = -14.0 + 28.0 * (i + 1) / n
        y0 = -4.0 + 1.0 * math.sin(i * 1.3 + k * 1.6)
        y1 = -4.0 + 1.0 * math.sin((i + 1) * 1.3 + k * 1.6)
        out.append(fxshape('capsule', 'paper', 20, p0=(x0, y0), p1=(x1, y1), r0=1.4, line=(i % 2 == 0)))
        out.append(fxshape('capsule', 'paperd', 20.1, p0=(x0 + 1.0, y0), p1=(x1 - 1.0, y1), r0=0.2, line=False))
    return out


def fx_wave(k, low=False):
    """the silence wave running along the floor (k: 0..2 loop); low: the phase-3 tremor"""
    h = 7.0 if low else 13.0
    out = []
    for j, (dx, sc) in enumerate(((0.0, 1.0), (-7.0, 0.72), (-13.0, 0.48))):
        hh = h * sc * (1.0 + 0.08 * ((k + j) % 3))
        pts = [(dx + 3.0 * sc * math.cos(math.radians(a)), -hh * math.sin(math.radians(a))) for a in range(-80, 81, 20)]
        for i in range(len(pts) - 1):
            out.append(fxshape('capsule', 'paper' if j == 0 else 'paperd', 20 - j, p0=pts[i], p1=pts[i + 1],
                               r0=0.7 * sc + 0.2, line=(j == 0)))
    out.append(fxshape('capsule', 'ash', 18, p0=(-18.0, -0.6), p1=(4.0, -0.6), r0=0.6, line=False))
    return out


def fx_step():
    """a fallen piece of the bell shell lying on the floor: a solid 1.2 m step (4 tiles wide, 2 high)"""
    out = [fxshape('poly', 'bell', 20, pts=[(-32.0, 0), (32.0, 0), (31.0, -14.0), (27.0, -26.0), (20.0, -31.0),
                                            (-20.0, -32.0), (-27.0, -27.0), (-31.0, -15.0)], bevel=6.0),
           fxshape('poly', 'belld', 20.2, pts=[(-30.0, -1.0), (30.0, -1.0), (29.0, -6.0), (-29.0, -6.0)], bevel=1.0,
                   line=False),
           fxshape('capsule', 'bell', 20.3, p0=(-26.0, -31.0), p1=(26.0, -30.4), r0=1.6),
           fxshape('capsule', 'verd', 20.4, p0=(-14.0, -26.0), p1=(-8.0, -12.0), r0=1.0, r1=0.6, line=False),
           fxshape('capsule', 'verd', 20.4, p0=(12.0, -24.0), p1=(16.0, -14.0), r0=0.8, r1=0.5, line=False)]
    for i in range(4):
        x = -6.0 + 2.0 * i
        out.append(fxshape('capsule', 'belld', 20.5, p0=(x, -24.0), p1=(x + 0.4, -18.0), r0=0.4, line=False))
    out.append(fxshape('capsule', 'belld', 20.5, p0=(-7.0, -19.0), p1=(1.6, -23.0), r0=0.4, line=False))
    for x in (-24.0, -10.0, 6.0, 22.0):
        out.append(fxshape('capsule', 'dark', 20.6, p0=(x, -31.6), p1=(x + 2.0, -27.0), r0=0.6, line=False))
    return out


def fx_records():
    return [fxshape('poly', 'shelf', 20, pts=[(-8.0, 0), (8.0, 0), (8.0, -9.0), (-8.0, -9.0)], bevel=1.0),
            fxshape('poly', 'shelf', 20.1, pts=[(-8.6, -8.6), (8.6, -8.6), (7.6, -12.0), (-7.6, -12.0)], bevel=0.8),
            fxshape('capsule', 'bronze', 20.2, p0=(-8.0, -5.0), p1=(8.0, -5.0), r0=0.4, line=False),
            fxshape('ellipse', 'bronze', 20.3, c=(0.0, -8.4), rx=1.2, ry=1.0),
            fxshape('poly', 'paper', 19.9, pts=[(-5.0, -11.6), (4.0, -11.8), (4.4, -13.4), (-4.6, -13.0)], bevel=0.3)]


def fx_anims_s5():
    A = {}
    A['plate'] = dict(loop=True, frames=[(60, {'fx': fx_plate('idle')})])
    A['plate_ring'] = dict(loop=True, frames=[(5, {'fx': fx_plate('ring', k)}) for k in range(4)])
    A['plate_dark'] = dict(loop=True, frames=[(60, {'fx': fx_plate('dark')})])
    A['wallplate'] = dict(loop=True, frames=[(60, {'fx': fx_wallplate(False)})])
    A['wallplate_read'] = dict(loop=True, frames=[(60, {'fx': fx_wallplate(True)})])
    A['sheet'] = dict(loop=True, frames=[(5, {'fx': fx_sheetp(k)}) for k in range(4)])
    A['feather'] = dict(loop=True, frames=[(3, {'fx': fx_feather(k)}) for k in range(2)])
    A['gravel'] = dict(loop=True, frames=[(4, {'fx': fx_gravel(k)}) for k in range(3)])
    A['weight'] = dict(loop=True, frames=[(60, {'fx': fx_weight(0)})])
    A['weight_hit'] = dict(loop=False, frames=[(3, {'fx': fx_weight(1)}), (4, {'fx': fx_weight(2)}),
                                               (5, {'fx': fx_weight(3)}), (30, {'fx': fx_weight(3)[:2]})])
    A['nameplate'] = dict(loop=True, frames=[(6, {'fx': fx_nameplate(False, k)}) for k in range(2)])
    A['nameplate_lit'] = dict(loop=True, frames=[(4, {'fx': fx_nameplate(True, k)}) for k in range(2)])
    A['band'] = dict(loop=True, frames=[(4, {'fx': fx_band(k)}) for k in range(3)])
    A['wave'] = dict(loop=True, frames=[(4, {'fx': fx_wave(k)}) for k in range(3)])
    A['tremor'] = dict(loop=True, frames=[(4, {'fx': fx_wave(k, low=True)}) for k in range(3)])
    A['step'] = dict(loop=True, frames=[(60, {'fx': fx_step()})])
    A['records'] = dict(loop=True, frames=[(60, {'fx': fx_records()})])
    return A


def _fx():
    return FxS5(), fx_anims_s5(), {}


# ================================================================== registry
SHEETS = {
    'fx_s5': ('fx', _fx, FX_BOX),
    'mob_rm_roper': ('fig', _roper, (-60, -120, 200, 140)),
    'mob_rm_shelf': ('fig', _shelf, (-60, -80, 140, 90)),
    'mob_rm_archivist': ('fig', _archivist, (-60, -80, 160, 90)),
    'mob_rm_sparrow': ('beast', _sparrow, (-30, -36, 60, 42)),
    'mob_rm_goat': ('beast', _goat, (-60, -76, 130, 84)),
    'boss_bellkeeper': ('fig', _bellkeeper, (-170, -200, 380, 212)),
}
