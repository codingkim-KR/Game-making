# Chapter 3 "홍로성 공방" enemies and the boss Hagen (K-FOR Red Furnace Keep, K-MIN black-vein mine).
#
#   mob_enforcer    K-FOR-N01 임금문 집행검     wage-gate swordsman (square wage-token breastplate)
#   mob_slagshield  K-FOR-N02 슬래그 방패꾼     2.6 m slag-shield guard, bucket helm, short hammer
#   mob_chainhauler K-FOR-N03 사슬 운탄꾼       hooded chain hauler, coal hook on a long chain
#   mob_ventbow     K-FOR-N04 배기 석궁수       goggles, accordion heat shield on the back, crossbow
#   mob_ashwing     K-FOR-N06 굴뚝 재날개       chimney ash moth (flyer)
#   mob_ironboar    K-MIN-N03 철분 굴돼지       large burrowing boar, mineral snout, iron-stained plates
#   boss_hagen      K-FOR-B01 하겐 — 홍로성 권양주 (+ boss_hagen_s: plates stripped, boss_hagen3: broken frame)
#   fx_c3           valve with its pressure plate, steam column, the thrown ledger
#
# Humans are built on mobs_human.Fig (a scaled copy of the humanoid rig: IK keys fF/fB/hF/hB/gB, see the
# header of mobs_human.py); beasts on mobs_beast.QuadSkel/Beast.  Nothing in those modules is modified.
# Colours: kingdom-side enforcers in a forge -> soot cloth, brown leather, dull brass, blued iron, sooty
# linen; beasts desaturated.  No bright red/orange (reserved for attack warnings).
import math
import mobs_human as mh
from mobs_human import (Fig, Q, stance, breathe, walk_cycle, hurt_pair, std_stagger, std_death, attack, T,
                        legs, arms, head_bare, M, C4, C5, _m)
import mobs_beast as mb
from mobs_beast import QuadSkel, Beast, tube, gait, merge, fxshape, leg_dirs

PX_PER_M = 25.5


# ------------------------------------------------------------------ materials
def mats_forge():
    """the furnace keep's private troops: soot, brown leather, dull brass, blued iron, sooty linen"""
    return {
        'soot': M(['#121014', '#201d22', '#322e34', '#47424a', '#5f5961'], cut=C5, amb=0.22),
        'cloth': M(['#17120f', '#2b221c', '#41342a', '#5a493a', '#74614d'], cut=C5),
        'linen': M(['#2a241f', '#4d4439', '#766a58', '#9e917a', '#bdb196'], cut=C5, amb=0.25),
        'leather': M(['#1a110c', '#331f16', '#4f3222', '#6c4730', '#885e40'], cut=C5),
        'leatherd': M(['#120c09', '#241711', '#38251a', '#4e3526'], cut=C4),
        'brass': M(['#211810', '#44331e', '#6d552f', '#957645', '#b5975e'], cut=C5, spec=0.4, shine=8),
        'blued': M(['#0f1118', '#1c202c', '#2d3444', '#434c5f', '#626b7e', '#88909e'],
                   cut=[0.22, 0.40, 0.58, 0.78, 0.97], spec=0.35, shine=9, rim=0.3, amb=0.16),
        'iron': M(['#131216', '#26242a', '#3b383d', '#56514f', '#776f68', '#978d82'],
                  cut=[0.22, 0.40, 0.58, 0.78, 0.97], spec=0.3, shine=8, rim=0.3, amb=0.16),
        'blade': M(['#25262c', '#45474e', '#6b6d72', '#95979a', '#bcbcb8'], cut=[0.25, 0.45, 0.66, 0.9],
                   spec=0.5, shine=14, rim=0.3, amb=0.22),
        'skin': M(['#33221d', '#5e3f33', '#86604c', '#a98068', '#c49d80'], cut=[0.22, 0.42, 0.66, 0.9],
                  amb=0.4, rim=0.15),
        'hair': M(['#0f0c0c', '#1d1715', '#2e241f', '#3f322a'], cut=C4),
        'slag': M(['#110f13', '#211e24', '#333036', '#4a464b', '#646063', '#817c7b'],
                  cut=[0.24, 0.42, 0.60, 0.80, 0.97], spec=0.15, shine=6, rim=0.25, amb=0.2),
        'heat': M(['#6e6a66', '#a29d94', '#cfcabd', '#ebe7dc'], cut=C4, amb=0.6),        # pale heat cracks
        'wood': M(['#1c140e', '#34271b', '#504029', '#6d573a', '#88704d'], cut=C5),
        'rope': M(['#2a2016', '#4b3b27', '#6d5b3d', '#8b7752'], cut=C4),
        'paper': M(['#4a4436', '#7a705a', '#a89c80', '#cfc4a6'], cut=C4, amb=0.3),
        'glass': M(['#0e1216', '#1f2a31', '#3a4c55', '#7d929b'], cut=[0.3, 0.55, 0.85], spec=0.6, shine=12, amb=0.2),
        'wine': M(['#1a0b0f', '#321219', '#4c1a21', '#66282b'], cut=C4, amb=0.26),
        'lamp': M(['#3a3222', '#6a5c3c', '#9a8c62', '#c9bc8e'], cut=C4, amb=0.55),
        'dark': M(['#0b0910', '#0b0910'], cut=[2]),
        'eye': M(['#a9b9b6', '#a9b9b6'], cut=[2]),
        'white': M(['#8c8880', '#bab5aa', '#dedad0', '#f2efe6'], cut=C4, amb=0.45),
        'steam': M(['#7e7c78', '#a8a59e', '#cbc8c0', '#e6e3dc'], cut=C4, amb=0.6),
    }


# ------------------------------------------------------------------ small shared pieces
def wage_tag(F, bone, z, x, y, w=1.6, h=2.2, rot=0, string=True):
    """paper debt / wage tag hanging on a string"""
    Pl = F.poly; A = F.cap
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def r(px, py):
        return (x + px * c - py * s, y + px * s + py * c)
    if string:
        A(bone, 'rope', z - 0.05, r(0, -1.6), r(0, 0), 0.22, line=False, flat_shade=1)
    Pl(bone, 'paper', z, [r(-w / 2, 0), r(w / 2, 0), r(w / 2, h), r(-w / 2, h)], bevel=0.5)
    A(bone, 'dark', z + 0.05, r(-w * 0.25, h * 0.45), r(w * 0.25, h * 0.45), 0.18, line=False)


# ================================================================== K-FOR-N01 wage-gate enforcer
def build_enforcer():
    F = Fig(mats_forge(), sx=1.02, sy=1.0)
    A = F.cap; E = F.ell; Pl = F.poly
    W = F.W
    # ---- legs: baggy soot trousers, linen wraps, leather boots; far arm
    legs(F, 'soot', 'linen', 'leather', wrap='leatherd', rth=(2.9, 2.4), rsh=(2.3, 1.9), big_boot=1.1)
    arms(F, 'skin', 'skin', 'leather', bracer='leather', near=False, rup=(2.1, 1.9), rfo=(1.9, 1.7))
    F.cap('foreB', 'leather', 8.4, (-1.4, -26.4), (-1.0, -21.4), 2.35, dim=mh.FAR, line=False)   # thick forearm guard
    # ---- torso: rough linen shirt with short torn sleeves, leather harness
    Pl('torso', 'linen', 19, [(-5.2, -37.4), (2.0, -37.8), (4.6, -34.8), (5.0, -29.6), (4.2, -23.6),
                              (-4.4, -23.6), (-5.6, -29.0), (-5.8, -34.0)], bevel=2.8)
    A('torso', 'cloth', 19.4, (-5.0, -30.0), (3.8, -29.4), 0.35, line=False, flat_shade=1)   # soot stain fold
    A('torso', 'leather', 20.2, (-3.4, -37.6), (-3.8, -24.2), 0.75, line=False)               # shoulder strap
    A('torso', 'leather', 20.2, (2.6, -37.6), (4.2, -33.0), 0.7, line=False)
    # square black wage-token breastplate with a brass centre stud
    Pl('torso', 'blued', 20.6, [(1.2, -36.4), (6.6, -36.0), (7.0, -27.2), (1.6, -27.0)], bevel=1.4)
    Pl('torso', 'brass', 20.8, [(3.6, -33.4), (5.8, -33.2), (5.9, -30.6), (3.7, -30.6)], bevel=0.7)
    E('torso', 'dark', 20.9, (4.8, -31.9), 0.35, 0.35, line=False)
    for (x, y) in ((1.8, -35.8), (6.2, -35.5), (2.1, -27.7), (6.4, -27.7)):
        E('torso', 'brass', 20.85, (x, y), 0.35, 0.35, line=False)
    # belt + pouches
    Pl('pelvis', 'soot', 18.5, [(-4.6, -25.0), (4.0, -25.0), (4.8, -16.8), (-4.8, -16.8)], bevel=1.6)
    Pl('tabard', 'cloth', 27, [(-1.4, -23.4), (4.6, -23.4), (5.2, -14.8), (3.8, -13.4), (2.4, -14.6), (1.0, -13.2),
                               (-0.4, -14.6), (-1.8, -15.6)], bevel=2.0)
    Pl('pelvis', 'leather', 21, [(-4.8, -25.6), (4.8, -25.6), (5.0, -23.2), (-4.9, -23.2)], bevel=1.0)
    E('pelvis', 'brass', 21.4, (3.4, -24.4), 1.0, 0.95, line=False)
    Pl('pelvis', 'leather', 21.2, [(-4.6, -23.6), (-1.6, -23.6), (-1.7, -19.8), (-4.7, -19.8)], bevel=1.0)
    Pl('tabard', 'leather', 27.4, [(3.0, -23.0), (5.6, -23.0), (5.8, -19.6), (3.0, -19.6)], bevel=0.9)   # front pouch
    # ---- head: bare, stubble, dark cloth headband
    head_bare(F, hair='hair', beard='hair', z=33)
    Pl('head', 'cloth', 33.8, [(-4.2, -45.8), (1.0, -47.2), (3.8, -46.2), (4.0, -44.2), (0.4, -44.8), (-3.8, -43.6)], bevel=1.2)
    Pl('head', 'cloth', 33.7, [(-4.4, -44.4), (-6.8, -43.0), (-6.4, -41.6), (-4.0, -42.6)], bevel=0.8)   # knot tails
    A('head', 'leatherd', 33.9, (-3.6, -44.4), (3.8, -45.0), 0.3, line=False, flat_shade=1)
    # ---- near arm: bare upper arm, thick laced leather forearm guard with a wage tag
    arms(F, 'skin', 'skin', 'leather', bracer='leather', far=False, rup=(2.1, 1.9), rfo=(1.9, 1.7))
    A('foreF', 'leather', 40.5, (1.7, -26.2), (2.0, -21.4), 2.35, line=True)
    for yy in (-25.2, -23.6, -22.0):
        A('foreF', 'leatherd', 40.7, (-0.4, yy), (4.0, yy + 0.3), 0.3, line=False, flat_shade=1)
    E('armF', 'linen', 40.8, (0.9, -34.4), 2.9, 2.5)                 # torn short sleeve
    wage_tag(F, 'foreF', 40.9, 3.6, -25.6, w=1.6, h=2.0, rot=-8)
    # ---- short broad army sword
    A('weapon', 'leather', 41.5, W(-2.4, 0), W(2.2, 0), 0.85, raw=True, group='weapon', line=False)
    E('weapon', 'brass', 41.6, W(-3.0, 0), 1.0, 1.0, raw=True, group='weapon')
    A('weapon', 'iron', 42.4, W(2.8, -3.0), W(2.8, 3.0), 0.75, raw=True, group='weapon')
    Pl('weapon', 'blade', 42.2, [W(3.2, -1.9), W(17.6, -1.8), W(21.0, 0), W(17.6, 1.8), W(3.2, 1.9)], raw=True,
       bevel=1.3, group='weapon')
    A('weapon', 'iron', 42.3, W(4.6, 0), W(15.0, 0), 0.3, raw=True, group='weapon', line=False, flat_shade=1)
    F.tip = ('weapon', W(21.0, 0), W(3.2, 0))
    return F


def anims_enforcer(F):
    g = stance(6.5, -5.5, 1.4, torso=6, head=-4, hF=(9.0, -23.0), weapon_=-34, armB=12, foreB=-34)
    A = {}
    A['idle'] = breathe(g)
    wb = Q(g, hF=(8.0, -22.0), weapon_=-10, torso=7, fF=None, fB=None)
    A['walk'] = walk_cycle(wb, step=12, ticks=6, arm=lambda i, ph: dict(
        armB=6 - 18 * math.cos(math.pi * i / 4), foreB=-26,
        hF=(8.0 + 1.0 * math.cos(math.pi * i / 4), -22.0 + 0.4 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-3, -1))
    A['stagger'] = std_stagger(g, kneel_hand=(10.0, -12.0), kneel_w=78, reel_w=-70, drop_w=50)
    A['death'] = std_death(g, w_fall=20, w_lie=4, w_knee=95, w_reel=-80)
    # 집행 가로검 (W 0.6 / A 0.18 / R 0.7): the tagged arm pulled far back, blade flat shown, waist-high arc
    w0 = Q(g, fF=(8.0, 0), fB=(-7.0, 0), root=(-1, 2.0), torso=-8, head=-2, hF=(-6.0, -24.0), weapon_=176,
           armB=40, foreB=-60)
    w1 = Q(w0, root=(-1.6, 2.5), torso=-11, hF=(-8.0, -24.6), weapon_=172)
    a0 = Q(g, fF=(10.5, 0), fB=(-6.0, 0.4, 20), root=(2, 2.2), torso=12, head=-8, hF=(13.0, -25.0), weapon_=-4,
           armB=-30, foreB=-20)
    a1 = Q(a0, root=(2.5, 2.5), torso=16, hF=(11.5, -23.5), weapon_=14, scale={'weapon': (0.7, 1.0)}, armB=-40)
    r0 = Q(a1, scale=None, torso=20, head=4, hF=(12.0, -18.0), weapon_=52, armB=-44, foreB=-10, root=(2.5, 3.2))
    r1 = Q(g, torso=12, root=(1, 2.0), hF=(10.5, -20.0), weapon_=24)
    A['slash'] = attack(T(0.6), T(0.18), T(0.7), [(14, w0), (22, w1)], [(5, a0), (6, a1)], [(26, r0), (16, r1)],
                        vel=(0.3, 0))
    # 봉급함 발차기 (W 0.8 / A 0.18 / R 0.9): back foot gathered, knee to the chest, flat push kick (no parry)
    k0 = Q(g, fF=(5.0, 0), fB=(-2.0, 0), root=(-0.5, 1.6), torso=-6, head=-2, hF=(6.0, -24.0), weapon_=4)
    k1 = Q(k0, fF=(3.5, 10.0, -30), fB=(-2.4, 0), root=(-1.5, 0.8), torso=-14, head=0, hF=(2.0, -24.0), weapon_=24,
           armB=-30, foreB=-40)
    k2 = Q(k1, fF=(4.5, 12.5, -36), root=(-2.0, 0.6), torso=-16)
    ka = Q(k2, fF=(17.0, 10.5, 4), fB=(-3.4, 0), root=(-3.0, 1.0), torso=-20, head=4, hF=(-1.0, -27.0), weapon_=-12)
    kb = Q(ka, fF=(18.0, 9.0, 8), root=(-3.2, 1.2), torso=-22)
    kr0 = Q(g, fF=(14.0, 1.2, 10), fB=(-4.0, 0), root=(1.0, 3.0), torso=4, head=-2, hF=(7.0, -24.0), weapon_=-40)
    kr1 = Q(g, fF=(11.0, 0), fB=(-5.0, 0), root=(1.0, 2.2), torso=8, hF=(8.0, -22.0), weapon_=-24)
    A['kick'] = attack(T(0.8), T(0.18), T(0.9), [(14, k0), (18, k1), (16, k2)], [(5, ka), (6, kb)],
                       [(30, kr0), (24, kr1)], parts=['legF', 'shinF', 'footF'], tips=False, vel=(0.2, 0))
    # backstep: after his first swing is parried he opens the distance and shows the windup again
    A['backstep'] = dict(loop=False, frames=[
        (4, Q(g, root=(0, 3.4), torso=10, fF=(6, 0), fB=(-6, 0))),
        (8, Q(g, root=(-1, -2.5), torso=0, fF=(4.0, 3.5, -10), fB=(-8.0, 4.5, 10), weapon_=-40)),
        (6, Q(g, root=(0, 3.0), torso=9, fF=(6, 0), fB=(-7, 0))),
    ], vel=(-1.6, 0))
    return A


# ================================================================== K-FOR-N02 slag-shield guard (2.6 m)
SLAG_SH = [(-3.2, -21.0), (2.6, -23.6), (9.4, -21.6), (12.2, -13.4), (11.0, -4.2), (12.6, 5.0),
           (10.2, 13.2), (4.2, 16.8), (-1.4, 14.2), (-3.6, 5.2), (-2.4, -5.8), (-4.2, -13.6)]


def slag_shield(mp, mk, z=35.0):
    """the slag shield's shapes; mp maps shield-local px to points, mk(kind, mat, z, group, **kw) adds one"""
    mk('poly', 'slag', z, 'shield', pts=[mp(*q) for q in SLAG_SH], bevel=1.4)
    mk('poly', 'slag', z + 0.1, 'shield', pts=[mp(*q) for q in ((-2.8, -20.4), (2.6, -22.8), (8.8, -21.0), (6.4, -12.0),
                                                                (-1.0, -9.6), (-3.6, -13.4))],
       bevel=0.8, line=False, normal=(-0.35, -0.55, 0.76))
    mk('poly', 'slag', z + 0.1, 'shield', pts=[mp(*q) for q in ((-3.0, 5.6), (4.0, 3.0), (12.0, 5.4), (9.8, 12.6),
                                                                (4.2, 16.0), (-1.2, 13.6))],
       bevel=0.8, line=False, normal=(0.25, 0.55, 0.8))
    for (x, y, r) in ((2.8, -16.4, 1.9), (8.0, -8.4, 1.6), (1.4, -2.0, 2.2), (8.2, 2.6, 1.5), (3.6, 9.6, 1.8),
                      (-1.4, -9.8, 1.1)):
        mk('ellipse', 'slag', z + 0.3, 'shield', c=mp(x - 0.3, y - 0.3), rx=r + 0.5, ry=r * 0.85 + 0.4, rot=0,
           line=False, normal=(-0.4, -0.5, 0.77))
        mk('ellipse', 'dark', z + 0.4, 'shield', c=mp(x + 0.3, y + 0.3), rx=r * 0.62, ry=r * 0.52, rot=0, line=False)
    for (p0, p1) in (((-0.6, -21.4), (2.2, -17.2)), ((2.2, -17.2), (1.2, -12.6)), ((6.2, -22.2), (8.4, -15.0)),
                     ((8.4, -15.0), (10.8, -12.4)), ((3.8, -22.8), (4.8, -19.6))):
        mk('capsule', 'heat', z + 0.5, 'heat', p0=mp(*p0), p1=mp(*p1), r0=0.36, r1=0.36, line=False)


def floor_slag(cx, steam=0):
    """the slag shield standing on its rim at x=cx (world px), as extra world shapes (cooling pose)"""
    out = []
    mp = lambda dx, dy: (cx + dx, dy - 16.8)
    slag_shield(mp, lambda kind, mat, z, group, **kw: out.append(fxshape(kind, mat, z, **kw)) if group != 'heat'
                else None)
    for k, (x0, x1, h, r) in enumerate(((2.0, 0.6, 9.0, 0.6), (6.0, 7.6, 12.0, 0.75), (9.6, 9.0, 7.0, 0.5))):
        if (k + steam) % 3 == 2:
            continue
        y0 = -23.0 - 16.8 - (steam % 2) * 1.5
        out.append(fxshape('capsule', 'steam', 36.0, p0=(cx + x0, y0), p1=(cx + x1, y0 - h), r0=r, r1=r * 0.55,
                           line=False))
    return out


def build_slagshield():
    F = Fig(mats_forge(), sx=1.36, sy=1.30)
    A = F.cap; E = F.ell; Pl = F.poly
    Wb = F.Wb; W = F.W
    # ---- legs: padded soot trousers, iron greaves, shackled iron ankle cuffs with a chain stub
    legs(F, 'soot', 'iron', 'leather', greave='blued', knee='blued', rth=(3.0, 2.6), rsh=(2.6, 2.3), big_boot=1.2)
    for side, z, dim in (('B', 10.8, mh.FAR), ('F', 24.8, 0.0)):
        ax = 0.9 if side == 'F' else -1.6
        A('shin' + side, 'iron', z, (ax - 2.6, -4.4), (ax + 2.6, -4.6), 1.35, dim=dim)
        for k in range(3):
            E('shin' + side, 'iron', z + 0.1, (ax - 3.2 - k * 1.3, -3.4 + k * 0.9), 0.75, 0.55, dim=dim, line=False)
    arms(F, 'soot', 'iron', 'leather', bracer='blued', near=False, rup=(2.4, 2.2), rfo=(2.2, 2.0))
    # ---- body: padded coat, leather apron, big buckle, hanging linen
    Pl('torso', 'soot', 19, [(-6.0, -37.8), (2.4, -38.2), (5.2, -35.0), (5.8, -29.6), (5.0, -23.2),
                             (-5.0, -23.2), (-6.2, -29.0), (-6.6, -34.4)], bevel=3.2)
    Pl('torso', 'leather', 20.0, [(-0.6, -37.6), (4.0, -37.6), (6.0, -33.0), (6.2, -24.0), (0.0, -24.0)], bevel=1.8)
    A('torso', 'leatherd', 20.2, (0.4, -37.0), (-4.8, -30.4), 0.6, line=False)
    Pl('pelvis', 'soot', 18.5, [(-5.0, -25.0), (4.4, -25.0), (5.2, -16.6), (-5.2, -16.6)], bevel=1.6)
    Pl('tabard', 'leather', 27, [(-1.4, -23.6), (5.2, -23.6), (6.0, -12.0), (-1.6, -12.4)], bevel=1.8)
    Pl('tabard', 'linen', 27.2, [(1.4, -23.0), (4.6, -23.0), (5.0, -15.4), (4.0, -14.0), (3.0, -15.6), (2.0, -14.2),
                                 (1.2, -15.8)], bevel=1.2)
    Pl('pelvis', 'leather', 21, [(-5.2, -25.8), (5.2, -25.8), (5.4, -23.0), (-5.3, -23.0)], bevel=1.0)
    Pl('pelvis', 'brass', 21.4, [(2.6, -25.6), (5.0, -25.6), (5.0, -23.2), (2.6, -23.2)], bevel=0.6)
    # ---- head: tall forge-bucket helm with a grille of short vertical slits at the front
    A('head', 'leather', 29, (0.2, -38.6), (0.4, -36.0), 2.7)
    Pl('head', 'blued', 33, [(-4.0, -49.8), (3.8, -50.2), (4.6, -48.4), (4.8, -38.4), (-4.4, -38.2), (-4.6, -48.0)], bevel=2.0)
    A('head', 'iron', 33.5, (-4.4, -48.4), (4.6, -48.6), 0.45, line=False)
    A('head', 'iron', 33.5, (-4.4, -39.4), (4.7, -39.4), 0.5, line=False)
    for x in (1.7, 2.9, 4.1):
        A('head', 'dark', 33.6, (x, -46.2), (x, -43.6), 0.36, line=False)
    E('head', 'eye', 33.8, (2.9, -45.0), 0.3, 0.3, line=False)
    for x in (-2.6, 0.2, 3.0):
        E('head', 'brass', 33.7, (x, -48.5), 0.3, 0.3, line=False)
    # ---- near arm: riveted pauldron, iron bracer, short dense square hammer
    arms(F, 'soot', 'iron', 'leather', bracer='blued', far=False, rup=(2.4, 2.2), rfo=(2.2, 2.0))
    E('armF', 'blued', 41, (0.6, -34.6), 3.8, 3.2)
    E('armF', 'blued', 41.1, (1.0, -32.0), 3.2, 1.8)
    for x in (-1.6, 0.8, 3.0):
        E('armF', 'brass', 41.3, (x, -36.4 + abs(x) * 0.2), 0.32, 0.32, line=False)
    A('weapon', 'wood', 41.5, W(-2.6, 0), W(12.0, 0), 1.0, raw=True, group='weapon')
    E('weapon', 'iron', 41.6, W(-3.2, 0), 1.15, 1.15, raw=True, group='weapon')
    Pl('weapon', 'iron', 42.3, [W(11.0, -5.2), W(17.6, -5.4), W(18.0, 5.2), W(11.0, 5.4)], raw=True, bevel=1.4,
       group='weapon')
    Pl('weapon', 'blued', 42.35, [W(11.4, -4.8), W(14.0, -4.9), W(14.0, 4.9), W(11.4, 5.0)], raw=True, bevel=0.8,
       group='weapon', normal=(-0.4, -0.3, 0.86))
    A('weapon', 'brass', 42.4, W(15.0, -5.0), W(15.0, 5.0), 0.45, raw=True, group='weapon', line=False)
    F.tip = ('weapon', W(18.0, 0), W(6.0, 0))
    # ---- faceted lump of cooled slag (far hand): lit upper facet, shaded lower facet, pitted craters
    slag_shield(lambda dx, dy: Wb(dx, dy),
                lambda kind, mat, z, group, **kw: F.ch.add('shield', kind, mat, z, group=group, **kw))
    return F


def anims_slagshield(F):
    base = dict(hide=('heat', 'haze'))
    g = stance(7.5, -7.5, 1.8, torso=6, head=-2, hB=(10.0, -27.0), hF=(2.5, -25.0), weapon_=78, shield_=2, **base)
    A = {}
    A['idle'] = breathe(g, amp=0.8)
    wb = Q(g, fF=None, fB=None, torso=8)
    A['walk'] = walk_cycle(wb, step=9, ticks=9, lift=2.2, arm=lambda i, ph: dict(
        hB=(10.0, -27.0 + 0.5 * abs(math.sin(math.pi * i / 4))),
        hF=(2.5 + 0.8 * math.cos(math.pi * i / 4), -25.0)))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(9.0, -14.0), kneel_w=80, reel_w=60, drop_w=86,
                               extra=dict(hB=(-4.0, -18.0), shield_=-20, armB=None, foreB=None, **base))
    A['death'] = std_death(g, w_fall=86, w_lie=10, w_knee=80, w_reel=60,
                           extra=dict(shield_=-30, **base), lie_extra=dict(shield_=86))
    # 광재 방패 밀기 (W 1.0 / A 0.18 / R 1.2): heat cracks on the shield's top brighten, braced, flat slam
    b0 = Q(g, hB=(6.0, -36.0), shield_=-14, torso=-6, head=-4, fF=(9.0, 0), fB=(-8.5, 0), root=(-1.5, 2.2),
           hF=(0.0, -24.0), hide=('haze',))
    b1 = Q(b0, hB=(5.0, -37.0), shield_=-18, torso=-9, root=(-2.2, 2.6))
    b2 = Q(b1, hB=(5.0, -37.4), shield_=-19)
    ba = Q(g, hB=(17.0, -30.0), shield_=10, torso=20, head=-8, fF=(13.0, 0), fB=(-10.0, 0.4, 20), root=(3.0, 3.0),
           hF=(5.0, -24.0), hide=('haze',))
    bb = Q(ba, hB=(19.0, -28.0), shield_=14, torso=23, root=(3.5, 3.4))
    br = Q(bb, hB=(17.0, -23.0), shield_=22, torso=26, head=0, root=(3.5, 4.0), hide=('heat', 'haze'))
    A['bash'] = attack(T(1.0), T(0.18), T(1.2), [(20, b0), (22, b1), (18, b2)], [(5, ba), (6, bb)],
                       [(40, br), (32, Q(g, torso=12, root=(1.5, 2.4)))], parts=['shield'], tips=False)
    # 두 번의 냉각망치 (W 1.05 / A 0.6 / R 1.4): hammer up on the shoulder, the arm shakes twice, then two
    # straight-down blows past the shield (the shield arm swings low and back to clear the way)
    h0 = Q(g, hF=(3.0, -44.0), weapon_=-118, torso=-2, head=-2, root=(-0.5, 1.8), hB=(9.0, -27.0))
    h1 = Q(h0, hF=(2.2, -45.2), weapon_=-128, torso=-4)
    h2 = Q(h0, hF=(3.6, -43.4), weapon_=-112, torso=-1)
    up = Q(g, hF=(6.0, -58.0), weapon_=-88, torso=-6, head=-6, root=(0, 1.0), fF=(9.0, 0), fB=(-8.0, 0),
           hB=(6.0, -24.0), shield_=-6)
    d1 = Q(g, hF=(21.0, -30.0), weapon_=74, torso=24, head=-2, fF=(12.0, 0), fB=(-8.5, 0.4, 20), root=(3.5, 4.0),
           hB=(2.0, -22.0), shield_=-10)
    mid = Q(g, hF=(10.0, -56.0), weapon_=-92, torso=2, head=-6, root=(1.5, 1.6), fF=(11.0, 0), fB=(-8.0, 0),
            hB=(4.0, -24.0), shield_=-6)
    d2 = Q(d1, hF=(22.0, -27.0), weapon_=82, torso=28, root=(4.0, 4.6))
    hr = Q(d2, hF=(20.0, -20.0), weapon_=92, torso=30, head=4, root=(4.0, 6.0), hB=(3.0, -19.0))
    ham = attack(T(1.05), T(0.6), T(1.4), [(16, h0), (8, h1), (8, h2), (8, h1), (8, h2), (15, up)],
                 [(6, d1), (14, Q(d1, hF=(20.5, -29.0), weapon_=78)), (10, mid), (6, d2)],
                 [(48, hr), (36, Q(g, torso=14, root=(1.5, 2.8)))])
    ham['hits'] = [(6, 7), (9, 10)]
    ham['hit'] = (6, 7)
    A['hammer'] = ham
    # cooling (~90 ticks loop): the shield set down on its rim in front, both forearms resting on its top,
    # steam wisps rising, the guard open
    cl = Q(g, hide=('heat', 'haze', 'shield'), hB=(14.0, -39.0), torso=16, head=8, root=(-1.0, 3.0),
           fF=(8.0, 0), fB=(-9.0, 0), hF=(6.0, -27.0), weapon_=84, fx=floor_slag(15.0, 0))
    cl2 = Q(cl, root=(-1.0, 3.6), torso=18, head=11, hB=(14.0, -38.6), fx=floor_slag(15.0, 1))
    cl3 = Q(cl, fx=floor_slag(15.0, 2))
    A['cool'] = dict(loop=True, frames=[(16, cl), (14, cl2), (16, cl3), (14, Q(cl2, fx=floor_slag(15.0, 3)))])
    # set down / pick up (~18 ticks each)
    A['cooldown'] = dict(loop=False, frames=[(8, Q(g, hB=(13.0, -24.0), shield_=0, torso=12, root=(0, 3.0))),
                                             (10, Q(cl, fx=floor_slag(15.0, 0)))])
    A['guardbreak'] = dict(loop=False, frames=[
        (6, Q(g, hB=(-7.0, -31.0), shield_=-44, torso=-14, head=-10, root=(-2.5, 1.2), fF=(9.0, 1.5, -8), hF=(0.0, -26.0))),
        (14, Q(g, hB=(-3.0, -20.0), shield_=28, torso=-6, head=-4, root=(-1.5, 2.2))),
        (20, Q(g, hB=(4.0, -24.0), shield_=14, torso=2, root=(-0.5, 2.0))),
    ], vel=(-0.6, 0))
    return A


# ================================================================== K-FOR-N03 chain hauler (2.05 m)
CHAIN_LEN = 140.0


def build_chainhauler():
    F = Fig(mats_forge(), sx=1.08, sy=1.06,
            skirt=[(-3.0, -23.6), (-4.6, -14.6), (-5.8, -5.4)])
    A = F.cap; E = F.ell; Pl = F.poly
    W = F.W
    F.bone('line', 'handF', F.hcF, raw=True)
    hx, hy = F.hcF
    # ---- back coat panel (tattered)
    Pl('skirt0', 'soot', 9, [(-6.6, -24.2), (0.2, -24.2), (-0.2, -14.6), (-8.0, -14.6)], bevel=2.0, group='skirt', dim=0.06)
    Pl('skirt1', 'soot', 9, [(-8.2, -15.4), (-0.2, -15.4), (0.0, -6.2), (-1.4, -4.6), (-2.8, -6.6), (-4.2, -4.4),
                             (-5.6, -6.2), (-7.0, -4.6), (-8.4, -6.8), (-9.0, -10.0)], bevel=2.0, group='skirt', dim=0.06)
    legs(F, 'soot', 'leather', 'leather', cuff='leatherd', rth=(2.6, 2.2), rsh=(2.2, 1.9), big_boot=1.1)
    arms(F, 'soot', 'soot', 'leather', bracer='leather', near=False, rup=(2.2, 2.0), rfo=(2.0, 1.8))
    # ---- long hooded coat
    Pl('torso', 'soot', 19, [(-6.0, -37.6), (2.2, -38.0), (4.8, -35.0), (5.4, -29.6), (4.8, -23.2),
                             (-5.0, -23.2), (-6.2, -29.0), (-6.6, -34.4)], bevel=3.0)
    Pl('pelvis', 'soot', 18.5, [(-5.0, -25.0), (4.4, -25.0), (5.0, -16.6), (-5.2, -16.6)], bevel=1.6)
    Pl('tabard', 'soot', 27, [(-1.6, -23.6), (5.0, -23.6), (6.4, -12.0), (6.8, -5.6), (5.4, -6.8), (4.0, -4.8),
                              (2.6, -6.6), (1.2, -4.6), (0.0, -6.8), (-1.6, -7.6), (-2.4, -13.0)], bevel=2.2)
    Pl('tabard', 'linen', 27.3, [(0.6, -23.0), (4.4, -23.0), (5.0, -13.0), (4.0, -11.6), (3.0, -13.2), (2.0, -11.4),
                                 (0.8, -13.4)], bevel=1.4)
    Pl('pelvis', 'leather', 21, [(-5.2, -25.8), (5.0, -25.8), (5.2, -23.2), (-5.3, -23.2)], bevel=1.0)
    E('pelvis', 'iron', 21.6, (4.2, -21.4), 1.4, 1.4)                                  # iron ring on the belt
    E('pelvis', 'dark', 21.7, (4.2, -21.4), 0.6, 0.6, line=False)
    # ---- chain worn as a bandolier (near shoulder -> far hip) with a short coil bundle at the shoulder
    for k in range(9):
        t = k / 8.0
        cx, cy = 2.6 - 7.4 * t, -36.4 + 13.0 * t
        E('torso', 'iron', 36.2 + (0.05 if k % 2 else 0), (cx, cy), 1.0 if k % 2 == 0 else 0.55, 0.75,
          rot=-30, dim=0.25, line=(k % 2 == 0))
    for k in range(3):
        E('torso', 'iron', 36.4, (1.6 + k * 0.5, -35.6 + k * 0.8), 2.0, 1.0, rot=-20, dim=0.2)
        E('torso', 'dark', 36.45, (1.6 + k * 0.5, -35.6 + k * 0.8), 1.2, 0.35, rot=-20, line=False)
    # ---- head: deep hood, shadowed face with a dim glint
    A('head', 'soot', 29, (0.2, -38.6), (0.4, -36.0), 2.8)
    Pl('head', 'soot', 33, [(-5.0, -41.0), (-3.6, -47.6), (0.6, -49.4), (3.8, -47.6), (5.4, -43.0), (5.0, -38.6),
                            (2.0, -37.4), (-4.4, -37.8)], bevel=2.2)
    Pl('head', 'dark', 33.4, [(1.2, -45.8), (4.4, -45.0), (5.0, -41.0), (4.2, -38.6), (1.4, -39.6)], bevel=0.8)
    Pl('head', 'skin', 33.5, [(3.0, -42.2), (4.8, -42.0), (4.8, -39.4), (3.6, -39.0)], bevel=0.6, dim=0.25)
    E('head', 'eye', 33.7, (3.9, -43.6), 0.42, 0.38, line=False)
    A('head', 'cloth', 33.6, (-3.6, -47.0), (0.4, -48.8), 0.4, line=False, flat_shade=1)
    # ---- near arm
    arms(F, 'soot', 'soot', 'leather', bracer='leather', far=False, rup=(2.2, 2.0), rfo=(2.0, 1.8))
    E('armF', 'soot', 40.6, (0.9, -33.8), 2.9, 2.5)
    # ---- the chain line: slack (idle) or straight at lengths 40 / 90 / 140, coal hook at the end
    def links(group, x0, x1, step=2.4, droop=None, z=41.2):
        n = max(1, int((x1 - x0) / step))
        for k in range(n + 1):
            x = x0 + (x1 - x0) * k / n
            y = 0.0 if droop is None else droop(x)
            if k % 2 == 0:
                E('line', 'iron', z, (hx + x, hy + y), 1.25, 0.8, raw=True, group=group)
            else:
                E('line', 'iron', z + 0.05, (hx + x, hy + y), 1.0, 0.45, raw=True, group=group, line=False,
                  normal=(0.0, -0.6, 0.8))
        return (hx + x1, hy + (0.0 if droop is None else droop(x1)))

    def hook(group, ex, ey, z=41.4):
        Pl('line', 'blued', z, [(ex - 1.2, ey - 1.4), (ex + 3.2, ey - 1.6), (ex + 4.2, ey + 2.6), (ex + 2.6, ey + 6.2),
                                (ex - 1.4, ey + 7.4), (ex - 3.4, ey + 5.4), (ex - 1.6, ey + 4.6), (ex + 1.4, ey + 3.6),
                                (ex + 1.0, ey + 0.8), (ex - 1.0, ey + 0.6)], raw=True, bevel=1.0, group=group)
        E('line', 'iron', z + 0.1, (ex - 0.6, ey - 0.4), 1.2, 1.2, raw=True, group=group)
    # slack: hangs from the hand (authored for line! = 90, i.e. pointing down)
    e = links('slack', 0.8, 9.0, droop=lambda x: 0.0)
    hook('slack', e[0] + 1.0, e[1])
    for nm, L in (('ln1', 40.0), ('ln2', 90.0), ('ln3', CHAIN_LEN)):
        e = links(nm, 0.8, L)
        hook(nm, e[0] + 1.2, e[1] - 0.6)
    F.tip = ('line', (hx + CHAIN_LEN, hy), (hx + CHAIN_LEN - 30, hy))
    return F


def anims_chainhauler(F):
    LN = ('ln1', 'ln2', 'ln3')
    slack = dict(hide=LN, line_=84)
    g = stance(6.0, -6.0, 1.4, torso=8, head=-2, hF=(7.0, -21.0), armB=-10, foreB=-30, **slack)
    A = {}
    A['idle'] = breathe(g, amp=0.7, extra=lambda s: {'line!': 84 + 4 * s})
    wb = Q(g, fF=None, fB=None, torso=9)
    A['walk'] = walk_cycle(wb, step=10, ticks=7, arm=lambda i, ph: {
        'hF': (7.0 + 0.8 * math.cos(math.pi * i / 4), -21.0), 'line!': 84 + 6 * math.sin(math.pi * i / 4)})
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(9.0, -12.0), kneel_w=90, reel_w=60, drop_w=90, extra=slack)
    A['death'] = std_death(g, w_fall=80, w_lie=10, w_knee=90, w_reel=70, extra=slack, lie_extra={'line!': 10})
    for an in (A['stagger'], A['death']):
        for _, p in an['frames']:
            p.pop('weapon!', None)
    # 탄통 갈고리 (W 0.9 / A 0.18 / R 0.7): two loose swings of the chain, the tip glints, straight throw
    s0 = Q(g, hF=(4.0, -30.0), torso=2, head=-2, root=(-0.5, 1.6), fF=(8.0, 0), fB=(-7.0, 0), **{'line!': 150})
    s1 = Q(s0, hF=(2.0, -36.0), **{'line!': 230})
    s2 = Q(s0, hF=(6.0, -33.0), **{'line!': 330})
    s3 = Q(s0, hF=(1.0, -36.5), **{'line!': 410})
    s4 = Q(s0, hF=(-4.0, -31.0), torso=-6, root=(-1.5, 2.0), **{'line!': 200})
    ta = Q(g, hF=(14.0, -29.0), torso=16, head=-8, fF=(11.0, 0), fB=(-8.0, 0.4, 20), root=(2.5, 2.4),
           hide=('slack', 'ln1', 'ln3'), **{'line!': -2})
    tb = Q(ta, hide=('slack', 'ln1', 'ln2'), **{'line!': -1})
    tr0 = Q(ta, hF=(13.0, -24.0), torso=18, hide=('slack', 'ln1', 'ln2'), **{'line!': 9})
    tr1 = Q(g, hF=(10.0, -22.0), torso=12, root=(1.0, 2.0), hide=('slack', 'ln2', 'ln3'), **{'line!': 22})
    A['hook'] = attack(T(0.9), T(0.18), T(0.7), [(12, s0), (10, s1), (10, s2), (10, s3), (12, s4)], [(4, ta), (7, tb)],
                       [(24, tr0), (18, tr1)], parts=['ln3', 'ln2'], tips=True, vel=(0.4, 0))
    # 긴 사슬 회수 (W 1.1 / A 0.18 / R 1.3): the hook lies out on the floor, two bracing steps, both arms heave
    low = {'line!': 8.5}
    l0 = Q(g, hF=(12.0, -22.0), gB=None, hB=(10.0, -22.5), torso=14, head=-4, fF=(9.0, 0), fB=(-7.0, 0), root=(1.0, 2.4),
           hide=('slack', 'ln1', 'ln2'), **low)
    l1 = Q(l0, fF=(6.0, 0), fB=(-9.0, 0), root=(-1.0, 2.8), torso=4, hF=(9.0, -23.0), hB=(7.0, -23.5), **{'line!': 8.2})
    l2 = Q(l1, fF=(3.0, 0), fB=(-11.0, 0), root=(-3.0, 3.2), torso=-4, hF=(6.0, -24.0), hB=(4.0, -24.5), **{'line!': 7.9})
    l3 = Q(l2, root=(-3.4, 3.4), torso=-6, **{'line!': 8.0})
    pa = Q(l2, fF=(2.0, 0), fB=(-12.0, 0), root=(-5.0, 2.6), torso=-20, head=-8, hF=(-2.0, -28.0), hB=(-4.0, -28.5),
           hide=('slack', 'ln1', 'ln3'), **{'line!': 12})
    pb = Q(pa, root=(-5.4, 2.4), torso=-24, hF=(-4.0, -30.0), hB=(-6.0, -30.5), hide=('slack', 'ln2', 'ln3'), **{'line!': 26})
    pr0 = Q(pb, hide=('ln1', 'ln2', 'ln3'), hF=(-1.0, -27.0), hB=(-3.0, -27.5), torso=-16, root=(-4.0, 2.4), **{'line!': 60})
    pr1 = Q(g, torso=4, root=(-1.0, 1.8))
    A['haul'] = attack(T(1.1), T(0.18), T(1.3), [(14, l0), (16, l1), (14, l2), (22, l3)], [(5, pa), (6, pb)],
                       [(44, pr0), (34, pr1)], parts=['ln2', 'ln1'], tips=False, vel=(-0.3, 0),
                       box=[8, -12, 128, 12])
    # reel: the hook came back (after a catch or a miss), chain coiled back into the hand (~24 ticks)
    A['reel'] = dict(loop=False, frames=[(8, Q(g, hF=(9.0, -26.0), hide=('slack', 'ln2', 'ln3'), **{'line!': 20})),
                                         (8, Q(g, hF=(6.0, -27.0), torso=6, **{'line!': 40})),
                                         (8, g)])
    return A


# ================================================================== K-FOR-N04 vent crossbowman (1.85 m)
def build_ventbow():
    F = Fig(mats_forge(), sx=1.0, sy=0.97)
    A = F.cap; E = F.ell; Pl = F.poly
    W = F.W
    F.bone('fanb', 'torso', F.P(-3.6, -33.0))
    # ---- accordion heat shield on the back: folded narrow (idle) / opened up over the head (reload)
    cx, cy = F.P(-4.6, -32.0)

    def fan(group, a_lo, a_hi, n, r1, z):
        st = (a_hi - a_lo) / n
        for k in range(n):
            a0 = math.radians(a_lo + k * st)
            a1 = math.radians(a_lo + k * st + st * 0.86)
            r0 = 2.6
            pts = [(cx + r0 * math.cos(a0), cy + r0 * math.sin(a0)), (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0)),
                   (cx + (r1 + 1.2) * math.cos((a0 + a1) / 2), cy + (r1 + 1.2) * math.sin((a0 + a1) / 2)),
                   (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1)), (cx + r0 * math.cos(a1), cy + r0 * math.sin(a1))]
            Pl('fanb', 'iron' if k % 2 else 'blued', z + (0.05 if k % 2 else 0), pts, raw=True, bevel=0.9, group=group,
               normal=(0.5, -0.3, 0.8) if k % 2 else (-0.4, -0.2, 0.9), dim=0.12)
        E('fanb', 'brass', z + 0.3, (cx, cy), 1.9, 1.9, raw=True, group=group)
    fan('fan', -158, -84, 7, 12.0, 0.5)
    fan('fanopen', -196, -4, 11, 13.5, 36.5)
    A('fanb', 'leather', 0.75, (cx + 1.0, cy - 2.0), (cx + 4.0, cy + 6.0), 0.7, raw=True, group='fan', line=False)
    # ---- legs: baggy soot trousers into wrapped linen leggings, boots
    legs(F, 'soot', 'linen', 'leather', wrap='leatherd', rth=(2.9, 2.4), rsh=(2.3, 1.9))
    arms(F, 'soot', 'soot', 'leather', bracer='leather', near=False, rup=(2.2, 1.9), rfo=(1.9, 1.7))
    # ---- padded coat, linen apron, satchel
    Pl('torso', 'soot', 19, [(-5.4, -37.0), (2.2, -37.4), (4.8, -34.4), (5.4, -29.6), (4.6, -23.6),
                             (-4.6, -23.6), (-5.8, -29.0), (-6.0, -33.8)], bevel=3.0)
    A('torso', 'leather', 20.2, (-4.6, -36.4), (4.2, -25.4), 0.7, line=False)     # baldric
    Pl('pelvis', 'soot', 18.5, [(-4.6, -25.0), (4.0, -25.0), (4.8, -16.6), (-4.8, -16.6)], bevel=1.6)
    Pl('tabard', 'linen', 27, [(-1.4, -23.4), (4.6, -23.4), (5.4, -14.4), (4.0, -12.8), (2.6, -14.2), (1.2, -12.6),
                               (-0.2, -14.2), (-1.8, -15.2)], bevel=2.0)
    A('tabard', 'cloth', 27.2, (0.6, -21.0), (3.6, -15.0), 0.35, line=False, flat_shade=1)      # soot streak
    Pl('pelvis', 'leather', 21, [(-4.7, -25.4), (4.7, -25.4), (4.9, -23.3), (-4.8, -23.3)], bevel=1.0)
    Pl('pelvis', 'leather', 21.4, [(-5.4, -23.4), (-1.0, -23.4), (-0.8, -18.6), (-5.6, -18.8)], bevel=1.4)   # satchel
    A('pelvis', 'leatherd', 21.5, (-5.2, -22.0), (-1.0, -22.0), 0.35, line=False)
    # ---- head: cap, round brass-rimmed heat goggles, cream scarf wrapped over the chin
    head_bare(F, hair='hair', z=33)
    E('head', 'soot', 33.8, (0.4, -45.6), 4.2, 2.6)
    A('head', 'soot', 33.9, (-3.4, -44.4), (3.8, -45.4), 1.1)
    E('head', 'brass', 34.2, (3.0, -43.2), 1.6, 1.6)
    E('head', 'glass', 34.3, (3.2, -43.2), 1.05, 1.05, line=False)
    E('head', 'eye', 34.4, (3.6, -43.6), 0.35, 0.35, line=False)
    A('head', 'leatherd', 34.1, (-3.8, -43.4), (1.6, -43.2), 0.45, line=False)
    Pl('head', 'linen', 35, [(-4.0, -40.6), (2.0, -40.8), (4.8, -40.0), (5.0, -37.6), (2.6, -35.6), (-2.6, -35.4),
                             (-5.0, -37.0)], bevel=1.6)
    Pl('head', 'linen', 34.8, [(-4.6, -38.2), (-7.4, -35.0), (-6.2, -32.6), (-3.6, -36.0)], bevel=1.0)       # scarf tail
    A('head', 'cloth', 35.2, (-2.0, -39.4), (3.6, -38.6), 0.3, line=False, flat_shade=1)
    # ---- near arm
    arms(F, 'soot', 'soot', 'leather', bracer='leather', far=False, rup=(2.2, 1.9), rfo=(1.9, 1.7))
    E('armF', 'soot', 40.6, (0.9, -33.8), 2.8, 2.4)
    # ---- compact crossbow (raw px from the near hand; stock along +x), white sight vane (shown while aiming)
    A('weapon', 'wood', 41.4, W(-7.0, 0.4), W(10.0, -0.2), 1.0, raw=True, group='weapon')
    Pl('weapon', 'wood', 41.3, [W(-7.4, -0.6), W(-2.6, -0.6), W(-1.8, 2.4), W(-7.2, 2.2)], raw=True, bevel=1.0, group='weapon')
    E('weapon', 'brass', 41.6, W(-3.0, 1.6), 1.6, 1.6, raw=True, group='weapon')
    A('weapon', 'blued', 41.8, W(10.6, -0.2), W(9.0, -5.2), 0.65, raw=True, group='weapon')
    A('weapon', 'blued', 41.8, W(10.6, -0.2), W(9.0, 4.8), 0.65, raw=True, group='weapon')
    A('weapon', 'iron', 41.9, W(9.4, -0.2), W(11.2, -0.2), 0.9, raw=True, group='weapon')
    A('weapon', 'rope', 41.2, W(9.0, -5.2), W(2.4, -0.4), 0.3, raw=True, group='str_on', line=False, flat_shade=3)
    A('weapon', 'rope', 41.2, W(9.0, 4.8), W(2.4, -0.4), 0.3, raw=True, group='str_on', line=False, flat_shade=3)
    A('weapon', 'rope', 41.2, W(9.0, -5.2), W(9.0, 4.8), 0.3, raw=True, group='str_off', line=False, flat_shade=3)
    A('weapon', 'wood', 42.2, W(2.4, -1.3), W(12.4, -1.3), 0.4, raw=True, group='bolt', line=False)
    Pl('weapon', 'iron', 42.3, [W(12.0, -2.1), W(14.0, -1.3), W(12.0, -0.5)], raw=True, group='bolt', bevel=0.6)
    A('weapon', 'white', 42.4, W(1.0, -2.2), W(1.6, -5.6), 0.35, raw=True, group='sight', line=False, flat_shade=3)
    A('weapon', 'white', 42.4, W(1.6, -5.6), W(3.0, -5.6), 0.3, raw=True, group='sight', line=False, flat_shade=3)
    F.muzzle = ('weapon', W(14.0, -1.3))
    # ---- the heat shield swung to the front for the ram (near forearm), hidden otherwise
    F.bone('fanf', 'foreF', F.P(2.0, -22.0))
    fx, fy = F.P(5.0, -23.0)
    for k in range(7):
        y0 = fy - 10.0 + k * 3.0
        Pl('fanf', 'blued', 43.0 + (0.05 if k % 2 else 0), [(fx - 1.6, y0), (fx + 1.8, y0 - 0.4), (fx + 2.2, y0 + 3.2),
                                                         (fx - 1.4, y0 + 3.4)], raw=True, bevel=0.8, group='fanfront',
           normal=(0.3, -0.5, 0.8) if k % 2 else (0.3, 0.4, 0.85))
    A('fanf', 'brass', 43.2, (fx - 1.8, fy - 10.4), (fx - 1.8, fy + 11.0), 0.45, raw=True, group='fanfront', line=False)
    return F


def anims_ventbow(F):
    hid = ('str_off', 'sight', 'fanfront', 'fanopen')
    g = stance(5.5, -5.5, 1.0, torso=4, head=-3, hF=(3.0, -23.0), weapon_=12, gB=7.5, hide=hid)
    A = {}
    A['idle'] = breathe(g, amp=0.7)
    wb = Q(g, fF=None, fB=None, torso=6)
    A['walk'] = walk_cycle(wb, step=10, ticks=7, arm=lambda i, ph: dict(
        hF=(3.0 + 0.6 * math.cos(math.pi * i / 4), -23.0 + 0.5 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(9.0, -12.0), kneel_w=70, reel_w=-50, drop_w=60, extra=dict(hide=hid))
    A['death'] = std_death(g, w_fall=40, w_lie=8, w_knee=70, w_reel=-40, extra=dict(hide=hid))
    # 배기 틈 쇠뇌 (W 1.15 / A 0.18 / R 0.7): steam goes quiet, the white sight vane unfolds, aim and hold, release
    up = Q(g, hF=(1.5, -31.0), weapon_=-2, gB=8.5, torso=2, head=4, root=(0, 1.4))
    aim = Q(g, fF=(7.0, 0), fB=(-6.5, 0), hF=(0.5, -30.0), weapon_=0, gB=8.5, torso=6, head=8, root=(0, 2.2),
            hide=('str_off', 'fanfront', 'fanopen'))
    aim2 = Q(aim, root=(0, 2.5), head=9, hF=(0.5, -29.8))
    rel = Q(aim, hide=('bolt', 'str_on', 'fanfront', 'fanopen'), weapon_=-7, hF=(-0.8, -31.0), torso=2, head=4, root=(-1.0, 2.0))
    rel2 = Q(rel, weapon_=-3, hF=(-0.3, -30.4), torso=4, head=6)
    down = Q(g, hide=('bolt', 'str_on', 'sight', 'fanfront', 'fanopen'), hF=(3.0, -24.0), weapon_=16, torso=7, root=(0, 1.6))
    A['aim'] = attack(T(1.15), T(0.18), T(0.7), [(14, up), (14, aim), (22, aim2), (19, aim)], [(5, rel), (6, rel2)],
                      [(22, Q(rel2, hide=('bolt', 'str_on', 'sight', 'fanfront', 'fanopen'), weapon_=6, hF=(1.5, -27.0))),
                       (20, down)],
                      shoot=4, box=False)
    A['aim']['frames'][0] = (14, Q(up, hide=hid))
    # reload (~84 ticks): nose down, crank, the heat shield's folds hide his face (side approach)
    rl = Q(g, hide=('bolt', 'str_on', 'sight', 'fanfront', 'fan'), hF=(5.0, -18.0), weapon_=70, gB=None, torso=16,
           head=14, root=(0, 3.4), fF=(7.0, 0), fB=(-6.0, 0))
    fr = [(12, Q(rl, hide=('bolt', 'str_on', 'sight', 'fanfront', 'fanopen')))]
    for k in range(6):
        a = math.radians(k * 60)
        fr.append((10, Q(rl, hB=(2.4 + 2.6 * math.cos(a), -20.6 + 2.6 * math.sin(a)), torso=16 + (k % 2), head=14)))
    fr.append((12, Q(g, hF=(3.0, -22.0), weapon_=20, root=(0, 1.6), torso=6)))
    A['reload'] = dict(loop=False, frames=fr)
    # 방열판 들이받기 (W 0.8 / A 0.18 / R 1.0): the back fan swung round to the front, shoulder ram
    sw = ('str_off', 'sight', 'fan', 'fanopen')
    r0 = Q(g, hide=('str_off', 'sight', 'fanfront', 'fanopen'), torso=-8, head=-2, root=(-1.0, 1.8), hF=(-2.0, -26.0), weapon_=60,
           gB=None, hB=(-6.0, -30.0), fF=(7.0, 0), fB=(-7.0, 0))
    r1 = Q(g, hide=sw, gB=None, hB=None, armB=-20, foreB=-60, hF=(6.0, -27.0), weapon_=110, torso=-10, head=-2,
           root=(-1.6, 2.2), fF=(7.0, 0), fB=(-7.5, 0))
    r2 = Q(r1, root=(-2.0, 2.6), torso=-12)
    ra = Q(r1, hF=(12.0, -27.0), torso=18, head=-6, root=(3.0, 2.8), fF=(11.0, 0), fB=(-9.0, 0.4, 20))
    rb = Q(ra, hF=(13.5, -26.5), torso=21, root=(3.6, 3.0))
    rr = Q(rb, hF=(12.0, -24.0), torso=24, head=2, root=(3.6, 3.6))
    A['ram'] = attack(T(0.8), T(0.18), T(1.0), [(16, r0), (16, r1), (16, r2)], [(5, ra), (6, rb)],
                      [(34, rr), (26, Q(g, torso=10, root=(1.0, 2.0)))], parts=['fanfront'], tips=False)
    return A


# ================================================================== K-FOR-N06 chimney ash moth (1.4 m, flyer)
# Anchor (0, 0) = bottom centre of its body box; it hovers, the sim lifts it.  Wings flap about the body
# axis, so seen from the side a wingbeat is the wing's height scaling 1 -> 0.4 -> -0.4 (below the body).
def mats_moth():
    m = mb.mats_remnant()
    m.update({
        'wing': mb.M(['#100e11', '#1b181c', '#282428', '#383336', '#4a4447'], cut=[0.26, 0.45, 0.66, 0.88], rim=0.15, amb=0.3),
        'wingv': mb.M(['#0b090c', '#141116', '#1e1a1f'], cut=[0.45, 0.75], amb=0.3),
        'chalk': mb.M(['#5d5a55', '#8e8a82', '#b9b4a9', '#d4cfc3'], cut=[0.3, 0.5, 0.75], amb=0.45),
        'fluff': mb.M(['#252324', '#413d3d', '#625c58', '#857d75', '#a39a8f'], cut=[0.26, 0.45, 0.64, 0.86], rim=0.25, amb=0.32),
        'ash': mb.M(['#3e3a38', '#5d5853', '#7d776f', '#9a948a'], cut=[0.3, 0.55, 0.8], amb=0.5),
    })
    return m


MOTH_WING = [(-0.5, -12.5), (-3.0, -22.0), (-6.4, -30.0), (-9.4, -35.0), (-12.6, -33.6), (-16.4, -28.4), (-19.4, -22.4),
             (-15.0, -17.4), (-9.0, -14.4), (-4.0, -13.0)]
MOTH_HIND = [(-1.5, -11.0), (-7.0, -15.6), (-13.6, -19.2), (-18.4, -18.8), (-21.2, -14.4), (-20.6, -9.4), (-17.4, -6.4),
             (-12.0, -6.6), (-6.0, -8.2)]


def build_ashwing():
    s = QuadSkel()
    s.bone('body', None, (0, -10), (4, -10))
    s.bone('head', 'body', (3.0, -10.6), (7.0, -10.6))
    s.chain('abd', 'body', [(-1.6, -9.4), (-5.4, -7.8), (-8.8, -6.0), (-11.8, -4.4)])
    for side, (ox, oy) in (('F', (1.4, -0.8)), ('N', (0.0, 0.0))):
        s.bone('w' + side, 'body', (-0.5 + ox, -12.5 + oy), (-9.4 + ox, -35.0 + oy))
        s.bone('h' + side, 'body', (-1.5 + ox, -11.0 + oy), (-18.0 + ox, -14.0 + oy))
        s.bone('ant' + side, 'head', (5.0 + ox * 0.6, -12.6 + oy), (9.0 + ox * 0.6, -19.0 + oy))
    ch = Beast(s, mats_moth(), mb.OUTLINE)
    A = ch.add

    def wing(side, z, dim):
        ox, oy = (1.4, -0.8) if side == 'F' else (0.0, 0.0)
        P = lambda pts: [(x + ox, y + oy) for x, y in pts]
        Q_ = lambda x, y: (x + ox, y + oy)
        g = 'wings'
        # hind wing (under), then fore wing
        A('h' + side, 'poly', 'wing', z, pts=P(MOTH_HIND), bevel=1.0, group=g, dim=dim)
        A('h' + side, 'capsule', 'chalk', z + 0.2, p0=Q_(-13.8, -17.6), p1=Q_(-12.6, -7.4), r0=0.95, r1=0.8, group=g,
          line=False, dim=dim * 0.6)
        for (a, b) in (((-2.0, -11.0), (-17.0, -16.6)), ((-3.0, -10.0), (-18.6, -10.4))):
            A('h' + side, 'capsule', 'wingv', z + 0.1, p0=Q_(*a), p1=Q_(*b), r0=0.3, group=g, line=False, flat_shade=1, dim=dim)
        A('w' + side, 'poly', 'wing', z + 1, pts=P(MOTH_WING), bevel=1.0, group=g, dim=dim)
        A('w' + side, 'poly', 'chalk', z + 1.2, pts=P([(-5.6, -25.4), (-7.4, -26.6), (-10.2, -22.0), (-13.4, -17.6),
                                                      (-11.8, -16.4), (-8.8, -20.4)]), bevel=0.5, group=g, line=False,
          dim=dim * 0.6)
        for (a, b) in (((-1.0, -13.4), (-8.8, -33.4)), ((-1.6, -13.2), (-15.2, -27.0)), ((-2.0, -12.8), (-17.4, -20.0))):
            A('w' + side, 'capsule', 'wingv', z + 1.1, p0=Q_(*a), p1=Q_(*b), r0=0.3, group=g, line=False, flat_shade=1,
              dim=dim)
        for (x, y) in ((-12.0, -31.0), (-15.6, -26.0), (-17.6, -21.6)):
            A('w' + side, 'ellipse', 'wingv', z + 1.15, c=Q_(x, y), rx=0.8, ry=0.6, group=g, line=False, dim=dim)
        # feathery antenna
        a0, a1 = Q_(5.0 - ox * 0.4, -12.6), Q_(9.0 - ox * 0.4, -19.0)
        A('ant' + side, 'capsule', 'fluff', z + 3, p0=a0, p1=a1, r0=0.35, group='ant', line=False, dim=dim)
        for k in range(5):
            t = 0.2 + 0.16 * k
            cx, cy = a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t
            A('ant' + side, 'capsule', 'fluff', z + 3, p0=(cx, cy), p1=(cx + 1.6 - 0.2 * k, cy + 0.6), r0=0.3,
              group='ant', line=False, dim=dim)
            A('ant' + side, 'capsule', 'fluff', z + 3, p0=(cx, cy), p1=(cx - 1.2 + 0.15 * k, cy - 0.9), r0=0.3,
              group='ant', line=False, dim=dim)
    wing('F', 2, 0.35)
    # abdomen: charcoal segments with pale fluff bands, tapering
    ab = s.chains['abd']
    pts = [(-1.6, -9.4), (-5.4, -7.8), (-8.8, -6.0), (-11.8, -4.4)]
    tube(A, ab, pts, [3.2, 2.9, 2.2, 1.2], 'fluff', 10, group='body')
    for i, (x, y) in enumerate(pts[1:3]):
        A(ab[i], 'capsule', 'wingv', 10.2, p0=(x + 0.4, y - 2.6 + i * 0.3), p1=(x - 0.2, y + 2.6 - i * 0.3), r0=0.45,
          group='body', line=False, flat_shade=1)
    # legs: three thin dark legs under the thorax
    for (x0, x1, y1) in ((1.6, 4.2, -2.6), (0.2, 0.8, -2.0), (-1.2, -3.6, -2.8)):
        A('body', 'capsule', 'wingv', 9, p0=(x0, -7.6), p1=(x1, y1), r0=0.4, group='legs', line=True)
    # thorax: fluffy pale ruff
    A('body', 'ellipse', 'fluff', 12, c=(0.4, -10.2), rx=4.4, ry=3.8, group='body')
    A('body', 'poly', 'fluff', 12.2, pts=mb.jag(1.0, -10.0, 3.2, 4.8, 7, a0=-60, a1=150, wob=0.4), bevel=0.8,
      group='body', line=False)
    # head + big black eye
    A('head', 'ellipse', 'fluff', 13, c=(4.6, -10.8), rx=2.7, ry=2.5, group='body')
    A('head', 'ellipse', 'dark', 13.3, c=(5.6, -11.0), rx=1.35, ry=1.4, group='body', line=False)
    A('head', 'ellipse', 'eye', 13.4, c=(5.3, -11.6), rx=0.4, ry=0.4, group='eyeglint', line=False)
    A('head', 'capsule', 'wingv', 13.2, p0=(6.6, -9.4), p1=(7.4, -8.2), r0=0.4, group='body', line=False)
    wing('N', 20, 0.0)
    return ch


def wing_pose(up, back=0.0, far_lag=0.0, hind=0.0):
    """wing height factor up (1 = raised, 0 = edge-on, <0 = below the body), back = sweep angle"""
    f = max(-1.0, min(1.0, up))
    fy = f if abs(f) > 0.18 else (0.18 if f >= 0 else -0.18)
    g = max(-1.0, min(1.0, up - far_lag))
    gy = g if abs(g) > 0.18 else (0.18 if g >= 0 else -0.18)
    return {'scale': {'wN': (1.0, fy), 'hN': (1.0, 0.75 + 0.25 * fy), 'wF': (1.0, gy * 0.92), 'hF': (1.0, 0.75 + 0.25 * gy)},
            'wN': -back, 'wF': -back * 0.9, 'hN': -back * 0.6 - hind, 'hF': -back * 0.55 - hind}


def ash_fall(k, top=0.0, n=22, h=44.0, w=6.0):
    """a narrow column of grey wing-scales falling below the moth (world shapes)"""
    out = []
    rnd = [(0.13, 0.71), (0.52, 0.23), (0.91, 0.55), (0.37, 0.88), (0.68, 0.06), (0.05, 0.41), (0.79, 0.94),
           (0.44, 0.62), (0.21, 0.17), (0.96, 0.33), (0.58, 0.79), (0.29, 0.49), (0.84, 0.12), (0.63, 0.37),
           (0.09, 0.95), (0.47, 0.03)]
    for i in range(n):
        u, v = rnd[i % len(rnd)]
        y = top + ((v * h + k * 9.0) % h)
        x = (u - 0.5) * 2 * w * (0.6 + 0.4 * y / h)
        r = 0.8 + 0.5 * ((i * 7) % 3) / 2
        out.append(fxshape('ellipse', 'chalk' if i % 3 == 0 else 'ash', 40, c=(x, y), rx=r, ry=r * 0.7, rot=(i * 37) % 180,
                           line=False))
    for i in range(3):
        y = top + ((i * 15.0 + k * 6.0) % h)
        out.append(fxshape('ellipse', 'ash', 39.5, c=(((i * 5) % 7 - 3) * 0.8, y), rx=2.6, ry=1.8, line=False,
                           flat_shade=1))
    return out


def ashwing_anims():
    A = {}
    # wingbeat: 4 frames x 4 ticks, the body bobs against the beat
    beat = [(1.0, 0.0, 0.0), (0.35, 0.0, 0.9), (-0.45, 0.0, 1.4), (0.3, 0.0, 0.6)]

    def hov(i, pitch=0.0, dy=0.0, back=0.0, lag=0.25):
        up, _, bob = beat[i % 4]
        return merge(wing_pose(up, back=back, far_lag=lag), {'root': (0, -bob + dy), 'body': pitch,
                                                             'abd0': 4 * math.sin(i * 1.6), 'abd1': 3})
    A['idle'] = dict(loop=True, frames=[(4, hov(i)) for i in range(4)])
    A['fly'] = dict(loop=True, frames=[(4, hov(i, pitch=-8, back=6)) for i in range(4)])
    A['hurt'] = dict(loop=False, frames=[(4, merge(wing_pose(0.2, back=30), {'root': (-1.5, -1.0), 'body': 18, 'abd0': 14})),
                                         (10, merge(wing_pose(0.7, back=10), {'root': (-0.5, 0), 'body': 6}))])
    # 재날개 횡단 swoop (W 1.0 / A 0.18 / R 0.7): wings raised together (the white stripes line up into one),
    # the body tips forward, then a flat dash at chest height, wings swept back
    up2 = merge(wing_pose(1.0, back=-8, far_lag=0.0), {'root': (0, -1.0), 'body': -4})
    A['swoop'] = dict(loop=False, hit=(5, 7), frames=[
        (10, merge(wing_pose(0.4, back=0), {'root': (0, 0), 'body': 0})),
        (14, up2),
        (14, merge(up2, {'root': (-1.0, -1.6), 'body': -10})),
        (12, merge(up2, {'root': (-1.5, -1.8), 'body': -14, 'abd0': 10, 'abd1': 8})),
        (10, merge(wing_pose(0.9, back=6, far_lag=0.0), {'root': (-1.0, -1.0), 'body': -18})),
        (5, merge(wing_pose(0.45, back=62, far_lag=0.05), {'root': (2.0, 0), 'body': -6, 'abd0': -8, 'abd1': -6,
                                                            'fx': [fxshape('capsule', 'ash', 3, p0=(-12, -13), p1=(-30, -12),
                                                                           r0=0.5, r1=0.3, line=False, flat_shade=2),
                                                                   fxshape('capsule', 'ash', 3, p0=(-14, -7), p1=(-28, -6.5),
                                                                           r0=0.5, r1=0.3, line=False, flat_shade=2)]})),
        (6, merge(wing_pose(0.4, back=66, far_lag=0.05), {'root': (2.0, 0), 'body': -4, 'abd0': -8, 'abd1': -6})),
        (12, merge(wing_pose(-0.3, back=20), {'root': (1.0, 0.5), 'body': 4})),
        (10, merge(wing_pose(1.0, back=0), {'root': (0.5, -1.0), 'body': 2})),
        (10, merge(wing_pose(0.3, back=0), {'root': (0, 0), 'body': 0})),
    ])
    A['swoop']['parts'] = ['body', 'head', 'wN', 'wF', 'hN', 'hF']
    # 회색 비늘비 ash rain (W 1.3 / A 0.18 / R 1.2): wings shaken twice (a few scales already drift), then a
    # hard downbeat dumps a narrow column of scales straight down
    sh0 = merge(wing_pose(1.0, back=-4), {'root': (0, -1.5), 'body': 4})
    sh1 = merge(wing_pose(0.55, back=10), {'root': (0, 0.5), 'body': 8, 'fx': ash_fall(0, top=2, n=4, h=12)})
    A['ash'] = dict(loop=False, hit=(8, 10), frames=[
        (10, merge(wing_pose(0.6), {'root': (0, 0)})),
        (12, sh0), (8, sh1), (10, sh0), (8, merge(sh1, {'fx': ash_fall(1, top=3, n=5, h=14)})),
        (12, merge(wing_pose(1.0, back=-10), {'root': (0, -2.5), 'body': 2})),
        (10, merge(wing_pose(1.0, back=-12), {'root': (0, -3.0), 'body': 0})),
        (8, merge(wing_pose(0.9, back=-12), {'root': (0, -3.0), 'body': 0})),
        (5, merge(wing_pose(-0.6, back=8), {'root': (0, 1.0), 'body': 6, 'fx': ash_fall(0, top=0, h=30)})),
        (6, merge(wing_pose(-0.7, back=10), {'root': (0, 1.5), 'body': 6, 'fx': ash_fall(1, top=0, h=44)})),
        (16, merge(wing_pose(0.3, back=0), {'root': (0, 0.5), 'body': 2, 'fx': ash_fall(2, top=6, h=40, n=12)})),
        (16, merge(wing_pose(1.0, back=0), {'root': (0, -0.5), 'body': 0, 'fx': ash_fall(3, top=16, h=30, n=8)})),
        (14, merge(wing_pose(0.3), {'root': (0, 0.5), 'fx': ash_fall(4, top=28, h=18, n=5)})),
        (12, merge(wing_pose(-0.4), {'root': (0, 1.0)})),
        (14, merge(wing_pose(0.6), {'root': (0, 0)})),
    ])
    A['ash']['box'] = [-8, -4, 16, 48]
    # downed (knocked out of the air): lying on the floor, wings tented back, twitching (loop)
    dn = {'root': (0, 5.6), 'body': 4, 'abd0': -6, 'abd1': -4, 'abd2': -2, 'head': 8,
          'scale': {'wN': (1.0, 0.55), 'wF': (1.0, 0.5), 'hN': (1.0, 0.6), 'hF': (1.0, 0.55)},
          'wN': -64, 'wF': -60, 'hN': -26, 'hF': -22, 'antN': 30, 'antF': 34}
    A['downed'] = dict(loop=True, frames=[
        (18, dn),
        (6, merge(dn, {'scale': {'wN': (1.0, 0.75), 'wF': (1.0, 0.7)}, 'wN': -50, 'wF': -48})),
        (14, merge(dn, {'head': 4, 'antN': 24})),
        (8, merge(dn, {'scale': {'wN': (1.0, 0.85), 'wF': (1.0, 0.8)}, 'wN': -42, 'wF': -40, 'root': (0, 5.2)})),
    ])
    A['stagger'] = A['downed']
    A['rise'] = dict(loop=False, frames=[
        (6, merge(dn, {'scale': {'wN': (1.0, 1.0), 'wF': (1.0, 1.0)}, 'wN': -20, 'wF': -18})),
        (5, merge(wing_pose(-0.4, back=10), {'root': (0, 3.0), 'body': -6})),
        (5, merge(wing_pose(1.0, back=0), {'root': (0, 1.0), 'body': -4})),
        (5, merge(wing_pose(-0.45), {'root': (0, 0.0), 'body': -2})),
    ])
    A['death'] = dict(loop=False, frames=[
        (6, merge(wing_pose(0.2, back=40), {'root': (0, 0), 'body': 30, 'abd0': 20})),
        (8, merge(wing_pose(-0.5, back=60), {'root': (0, 2), 'body': 70, 'abd0': 24})),
        (10, merge(dn, {'body': 12, 'root': (0, 5.8)})),
        (60, merge(dn, {'body': 14, 'root': (0, 6.0), 'scale': {'wN': (1.0, 0.35), 'wF': (1.0, 0.3)}, 'wN': -74, 'wF': -70,
                        'hide': ('eyeglint',)})),
    ])
    return A


def _ashwing():
    return build_ashwing(), ashwing_anims(), dict(range={'swoop': 4.5, 'ash': 3.6})


# ================================================================== K-MIN-N03 iron-dust burrow boar (large)
# ~78 px snout to rump, ~42 px to the top of the back plates.  Shaggy brown-grey coat, overlapping
# iron-stained plates down the back, a flat mineral-crusted shovel snout and upturned tusks.
BOAR_LEGS = {
    'fN': [(13.0, -19.0), (12.0, -11.0), (13.4, -4.4), (13.8, -1.4), (16.4, -0.6)],
    'hN': [(-22.0, -21.0), (-18.6, -12.6), (-21.8, -5.4), (-21.2, -1.4), (-18.6, -0.6)],
}
BOAR_LEGS['fF'] = [(x - 4.0, y) for x, y in BOAR_LEGS['fN']]
BOAR_LEGS['hF'] = [(x + 4.0, y) for x, y in BOAR_LEGS['hN']]
BOAR_TAIL = [(-33.0, -32.0), (-35.6, -29.0), (-36.6, -25.4)]
BOAR_PLATES = [(-30.0, -35.0, 14), (-22.0, -39.6, 6), (-13.0, -42.0, 0), (-4.0, -42.6, -4), (5.0, -42.0, -8),
               (13.0, -39.4, -16)]


def mats_boar():
    m = mb.mats_remnant()
    m.update({
        'fur': mb.M(['#141110', '#26201d', '#3a312c', '#504540', '#685b53', '#81736a'],
                    cut=[0.24, 0.42, 0.58, 0.76, 0.93], rim=0.22, amb=0.26),
        'furd': mb.M(['#0f0c0c', '#1d1816', '#2c2522', '#3e3530', '#524840'], cut=[0.26, 0.45, 0.64, 0.86], rim=0.18, amb=0.24),
        'mane': mb.M(['#1d1a19', '#383230', '#564e48', '#766c63', '#958a7e'], cut=[0.24, 0.44, 0.62, 0.82], rim=0.25, amb=0.28),
        'plate': mb.M(['#1a1411', '#2e231d', '#45352b', '#5d4839', '#775d4a', '#8f7560'],
                      cut=[0.22, 0.42, 0.62, 0.8, 0.95], spec=0.3, shine=7, rim=0.3, amb=0.18),
        'crystal': mb.M(['#2e2d31', '#55545a', '#85848a', '#b2b0ae', '#d6d3cb'], cut=[0.25, 0.45, 0.68, 0.9],
                        spec=0.6, shine=14, rim=0.3, amb=0.3),
        'hoof': mb.M(['#0e0c0e', '#1d1a1d', '#2e2a2d', '#433e40'], cut=[0.3, 0.55, 0.8], spec=0.3, shine=8, amb=0.22),
        'dirt': mb.M(['#1d1814', '#352c24', '#4f4236', '#6a5a4a', '#857360'], cut=[0.25, 0.45, 0.66, 0.88], amb=0.3),
    })
    return m


def build_ironboar():
    s = QuadSkel()
    s.bone('body', None, (0, -26), (8, -26))
    s.bone('chest', 'body', (4, -26), (18, -26))
    s.bone('hips', 'body', (-2, -26), (-26, -26))
    s.bone('neck', 'chest', (14, -30), (22, -24))
    s.bone('head', 'neck', (21, -26), (37, -14))
    s.bone('jaw', 'head', (26, -18), (35, -11))
    s.chain('tail', 'hips', BOAR_TAIL)
    for k, j in BOAR_LEGS.items():
        s.leg(k, 'chest' if k[0] == 'f' else 'hips', j, +1 if k[0] == 'f' else -1)
    ch = Beast(s, mats_boar(), mb.OUTLINE)
    A = ch.add
    far = 0.3

    def leg_shapes(k, z, dim):
        j = BOAR_LEGS[k]
        g = k
        if k[0] == 'f':
            A(k + '_up', 'capsule', 'fur', z, p0=(j[0][0] - 0.6, j[0][1] - 3.0), p1=j[1], r0=4.6, r1=2.9, group=g, dim=dim,
              normal='tube')
            A(k + '_lo', 'capsule', 'furd', z, p0=j[1], p1=j[2], r0=2.7, r1=2.0, group=g, dim=dim, normal='tube')
        else:
            A(k + '_up', 'capsule', 'fur', z, p0=(j[0][0] + 1.0, j[0][1] - 2.0), p1=j[1], r0=5.4, r1=3.0, group=g, dim=dim,
              normal='tube')
            A(k + '_lo', 'capsule', 'furd', z, p0=j[1], p1=j[2], r0=2.7, r1=1.9, group=g, dim=dim, normal='tube')
        A(k + '_met', 'capsule', 'furd', z, p0=j[2], p1=j[3], r0=1.9, r1=1.8, group=g, dim=dim)
        A(k + '_ft', 'poly', 'hoof', z + 0.1, pts=[(j[3][0] - 1.9, j[3][1] - 0.8), (j[3][0] + 2.2, j[3][1] - 0.9),
                                                   (j[3][0] + 3.4, j[3][1] + 1.4), (j[3][0] - 1.9, j[3][1] + 1.4)],
          bevel=0.6, group=g, dim=dim)
        A(k + '_lo', 'poly', 'mane', z + 0.3, pts=[(j[1][0] - 2.6, j[1][1] - 2.0), (j[1][0] + 2.4, j[1][1] - 2.2),
                                                  (j[1][0] + 1.6, j[1][1] + 3.0), (j[1][0] + 0.4, j[1][1] + 1.6),
                                                  (j[1][0] - 0.6, j[1][1] + 3.4), (j[1][0] - 1.8, j[1][1] + 1.4)],
          bevel=0.6, group=g, dim=dim + 0.12, line=False)

    leg_shapes('fF', 6, far)
    leg_shapes('hF', 5, far)
    t = s.chains['tail']
    tube(A, t, BOAR_TAIL, [1.4, 1.0, 0.8], 'furd', 9, group='tail')
    A(t[1], 'poly', 'mane', 9.2, pts=mb.jag(-36.4, -25.0, 1.0, 2.6, 5, a0=40, a1=200, wob=0.3), bevel=0.6, group='tail')
    # torso: a wedge - massive humped shoulders, smaller rump
    A('hips', 'ellipse', 'fur', 20, c=(-22.0, -26.4), rx=11.6, ry=10.6, group='torso')
    A('body', 'capsule', 'fur', 19.8, p0=(-15.0, -27.0), p1=(4.0, -29.6), r0=10.8, r1=13.4, group='torso')
    A('chest', 'ellipse', 'fur', 20.2, c=(8.6, -30.0), rx=12.8, ry=14.6, group='torso')
    fr = [(-30.0, -21.0), (-27.0, -15.6), (-24.6, -18.0), (-21.6, -14.4), (-18.6, -17.6), (-15.4, -14.2), (-12.4, -17.2),
          (-9.2, -13.6), (-6.2, -17.0), (-3.0, -13.0), (0.0, -16.6), (3.0, -12.6), (6.0, -16.2), (9.4, -12.4),
          (12.4, -16.4), (16.6, -14.6), (17.0, -21.0), (-28.0, -25.0)]
    A('body', 'poly', 'mane', 20.4, pts=fr, bevel=1.0, group='torso', dim=0.2)
    for (a, b) in (((-28.0, -27.0), (-25.6, -22.0)), ((-24.0, -30.0), (-21.0, -24.0)), ((4.0, -34.0), (6.6, -27.0)),
                   ((9.0, -36.0), (11.8, -29.0)), ((13.6, -33.0), (16.2, -27.6))):
        A('body', 'capsule', 'furd', 20.6, p0=a, p1=b, r0=0.45, group='torso', line=False, flat_shade=1)
    # shaggy crest along the spine, under the plates, and a pale ruff at the neck
    A('body', 'poly', 'mane', 21, pts=mb.jag(-6.0, -40.0, 4.0, 6.0, 9, a0=170, a1=370, wob=0.6), bevel=0.8,
      group='mane', dim=0.1)
    A('neck', 'poly', 'mane', 21.2, pts=[(12.0, -42.0), (17.0, -41.0), (22.4, -35.0), (25.0, -29.0), (21.6, -27.6),
                                        (23.0, -24.6), (18.6, -25.4), (18.2, -21.6), (14.6, -26.0), (11.0, -30.0)],
      bevel=1.2, group='mane')
    # back plates: overlapping shingles pointing back (front over rear), each its own group so the edges get
    # depth lines; a dark cast shadow just behind every free rear edge
    for i, (cx, cy, rot) in enumerate(BOAR_PLATES):
        bone = 'hips' if cx < -10 else ('body' if cx < 4 else 'chest')
        c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        R = lambda x, y: (cx + x * c - y * sn, cy + x * sn + y * c)
        z = 23 + i * 0.8
        g = 'plate%d' % i
        pts = [R(-9.0, 2.6), R(-10.0, 0.2), R(-8.0, -1.0), R(-8.8, -3.4), R(-5.0, -5.6), R(1.0, -6.4), R(5.6, -4.6),
               R(7.4, -0.6), R(6.4, 3.2), R(1.6, 4.4), R(-3.6, 4.0)]
        A(bone, 'poly', 'plate', z, pts=pts, bevel=1.8, group=g, normal=(0.15, -0.4, 0.9) if i % 2 else (-0.1, -0.2, 0.97))
        A(bone, 'capsule', 'furd', z - 0.1, p0=R(-10.4, -2.6), p1=R(-10.6, 2.2), r0=0.6, group=g, line=False)
        A(bone, 'capsule', 'plate', z + 0.1, p0=R(-4.0, -4.8), p1=R(4.2, -4.0), r0=0.55, group=g, line=False,
          flat_shade=5)
        if i in (1, 3, 5):
            A(bone, 'poly', 'crystal', z + 0.15, pts=mb.jag(*R(-2.0, -1.0), 0.5, 1.2, 3, rot=i * 40), bevel=0.3,
              group=g, line=False)
    # head: a deep wedge - ears high, forehead sloping straight down to a broad shovel snout crusted with
    # mineral crystals; tusks curving up out of the jaw
    A('jaw', 'capsule', 'furd', 30, p0=(24.0, -17.0), p1=(33.0, -11.4), r0=3.0, r1=2.0, group='head')
    A('head', 'poly', 'fur', 31, pts=[(15.6, -33.0), (20.4, -35.0), (25.0, -31.0), (33.6, -22.4), (35.0, -15.0),
                                      (31.0, -11.6), (24.0, -14.6), (17.0, -19.0), (14.0, -26.0)], bevel=2.4, group='head')
    A('head', 'poly', 'mane', 31.3, pts=[(13.0, -30.0), (17.0, -36.4), (22.0, -35.2), (19.6, -31.0), (16.6, -26.0)],
      bevel=0.8, group='head')
    A('head', 'poly', 'fur', 31.4, pts=[(18.0, -32.0), (17.6, -39.0), (22.0, -33.6)], bevel=0.8, group='head')     # ear
    A('head', 'poly', 'furd', 31.45, pts=[(18.8, -33.0), (18.6, -37.0), (20.8, -33.8)], bevel=0.5, group='head', line=False)
    A('head', 'capsule', 'furd', 31.5, p0=(22.6, -28.0), p1=(26.6, -26.8), r0=0.5, group='head', line=False, flat_shade=1)
    A('head', 'ellipse', 'dark', 31.6, c=(24.6, -26.0), rx=0.95, ry=0.85, group='head', line=False)
    A('head', 'ellipse', 'eye', 31.7, c=(24.8, -26.3), rx=0.35, ry=0.35, group='eyeglint', line=False)
    sn = [(31.0, -23.6), (35.6, -24.0), (39.6, -21.0), (41.8, -16.0), (42.0, -10.6), (39.4, -8.0), (35.0, -8.6),
          (32.2, -11.4), (31.0, -16.0)]
    A('head', 'poly', 'crystal', 32, pts=sn, bevel=1.0, group='snout', normal=(0.55, -0.2, 0.81))
    for (x, y, r) in ((37.6, -20.4, 1.5), (40.6, -15.0, 1.4), (39.6, -10.0, 1.2), (34.4, -11.0, 1.0), (35.4, -17.0, 1.0),
                      (33.0, -21.6, 0.9)):
        A('head', 'poly', 'crystal', 32.2, pts=mb.jag(x, y, r * 0.5, r * 1.3, 3, rot=x * 7), bevel=0.4, group='snout',
          line=False, normal=(-0.4, -0.5, 0.75))
    for (x, y) in ((39.6, -13.2), (39.2, -11.2)):
        A('head', 'ellipse', 'dark', 32.4, c=(x, y), rx=0.5, ry=0.7, group='snout', line=False)
    A('jaw', 'poly', 'bone', 33, pts=[(29.0, -12.6), (31.6, -13.8), (34.0, -18.0), (34.4, -23.0), (32.6, -19.4),
                                      (30.4, -15.8), (29.2, -14.6)], bevel=0.6, group='tusk')
    leg_shapes('hN', 30, 0)
    leg_shapes('fN', 31, 0)
    return ch


def boar_gait(u, v, T, duty, phases, lift_f, lift_h, fold_f, fold_h, cap=26.0):
    S = min(v * duty * T, cap)
    ik = {}
    for leg, ph in phases.items():
        front = leg[0] == 'f'
        ik[leg] = gait(u, ph, S, lift_f if front else lift_h, duty, fold_f if front else fold_h,
                       droop=20 if front else 12)
    return ik


def dirt_mound(x, h, k=0, w=14.0):
    """a heap of churned dirt on the floor (h = height), a few clods jumping"""
    out = [fxshape('poly', 'dirt', 50, pts=[(x - w, 0.6), (x - w * 0.6, -h * 0.6), (x - w * 0.2, -h), (x + w * 0.3, -h * 0.9),
                                            (x + w * 0.7, -h * 0.5), (x + w, 0.6)], bevel=1.6)]
    for i in range(3):
        a = (k * 2.1 + i * 2.3) % 6.28
        out.append(fxshape('ellipse', 'dirt', 50.5, c=(x + math.cos(a) * w * 0.6, -h - 1.5 - (i + k) % 3 * 1.6),
                           rx=1.2, ry=1.0, line=False))
    return out


def dirt_spray(x, k):
    out = []
    for i in range(9):
        a = math.radians(-160 + i * 17.5 + k * 5)
        r = 10 + (i * 7 + k * 5) % 9 + k * 6
        out.append(fxshape('ellipse', 'dirt', 52, c=(x + math.cos(a) * r, -2 + math.sin(a) * r * 0.9),
                           rx=1.8 - 0.1 * (i % 4), ry=1.4, line=False))
    out += mb.dust_puff(x - 12, 0, -1, n=3) + mb.dust_puff(x + 12, 0, 1, n=3)
    return out


def ironboar_anims():
    A = {}
    stand = {'ik': {k: (0, 0) for k in ('fN', 'fF', 'hN', 'hF')}}
    low = merge(stand, {'neck': 6, 'head': 4, 'tail0': -10})
    A['idle'] = dict(loop=True, frames=[
        (14, merge(low, {'root': (0, 0.2)})),
        (10, merge(low, {'root': (0, 0.6), 'head': 6, 'scale': {'chest': (1, 1.02), 'body': (1, 1.02)}})),
        (14, merge(low, {'root': (0, 0.8), 'head': 9, 'jaw': 4, 'scale': {'chest': (1, 1.03), 'body': (1, 1.03)}})),
        (10, merge(low, {'root': (0, 0.4), 'head': 5, 'tail0': -4})),
    ])
    T_, v = 32, 0.8
    fr = []
    for i in range(8):
        u = i / 8
        ik = boar_gait(u, v, T_, 0.64, {'hN': 0.0, 'fN': 0.75, 'hF': 0.5, 'fF': 0.25}, 2.4, 2.0, 50, 24)
        fr.append((4, {'ik': ik, 'root': (0, 0.4 + 0.5 * math.cos(4 * math.pi * u)), 'neck': 6 + 2 * math.sin(4 * math.pi * u),
                       'head': 4, 'body': 1.0 * math.sin(2 * math.pi * u), 'tail0': -6 + 8 * math.sin(2 * math.pi * u)}))
    A['walk'] = dict(loop=True, vel=(v, 0), frames=fr)

    def gallop(n, dur, v, neck=10, head=-2, crouch=0.0, cap=30.0):
        T2 = n * dur
        out = []
        for i in range(n):
            u = i / n
            ik = boar_gait(u, v, T2, 0.4, {'hN': 0.0, 'hF': 0.9, 'fN': 0.5, 'fF': 0.4}, 4.0, 3.4, 70, 34, cap)
            flex = math.cos(2 * math.pi * (u - 0.95))
            out.append((dur, {'ik': ik, 'root': (0, 0.6 + crouch - 1.6 * max(0, math.sin(2 * math.pi * u))),
                              'body': 3 * math.cos(2 * math.pi * (u - 0.65)), 'chest': 4 * flex, 'hips': -4 * flex,
                              'neck': neck - 4 * math.cos(2 * math.pi * (u - 0.65)), 'head': head, 'tail0': 30 + 8 * flex}))
        return out
    A['run'] = dict(loop=True, vel=(2.6, 0), frames=gallop(6, 4, 2.6))
    # 굴코 돌진 charge (W 1.1 / A 0.18 / R 1.4): the snout knocks the floor twice (mineral dust), coils, launches
    # low; then skids and the snout ploughs into the ground and sticks (flanks open)
    tap_up = merge(stand, {'root': (0, 0.4), 'neck': -6, 'head': -10, 'jaw': 4,
                           'ik': {'fN': (1.0, 0), 'fF': (-1.0, 0), 'hN': (0, 0), 'hF': (0, 0)}})
    tap_dn = merge(stand, {'root': (0.8, 2.4), 'body': 4, 'neck': 18, 'head': 22, 'jaw': 2,
                           'ik': {'fN': (1.0, 0), 'fF': (-1.0, 0), 'hN': (0, 0), 'hF': (0, 0)},
                           'fx': mb.dust_puff(41.0, 0.0, 1, n=3) + mb.dust_puff(35.0, 0.0, -1, n=2)})
    coil = merge(stand, {'root': (-3.0, 3.6), 'body': 6, 'chest': 4, 'hips': 6, 'neck': 14, 'head': 4, 'jaw': 6,
                         'tail0': 30, 'ik': {'fN': (3.0, 0), 'fF': (1.0, 0), 'hN': (4.0, 0), 'hF': (3.0, 0)}})
    launch = {'root': (4.0, 1.4), 'body': -2, 'chest': -4, 'hips': 6, 'neck': 18, 'head': 6, 'jaw': 10, 'tail0': 50,
              'ik': {'fN': (11.0, -4.0, 30, 20), 'fF': (8.0, -2.0, 40, 20), 'hN': (-10.0, -1.0, 30, 10), 'hF': (-8.0, 0, 20, 0)}}
    stuck = {'root': (5.0, 5.6), 'body': 14, 'chest': 8, 'hips': -6, 'neck': 26, 'head': 22, 'jaw': 0, 'tail0': 50,
             'clip': 0.0,
             'ik': {'fN': (6.0, 0, -20, -10), 'fF': (4.0, 0, -20, -10), 'hN': (-8.0, 0, 40, 10), 'hF': (-6.0, 0, 40, 10)}}
    A['charge'] = dict(loop=False, hit=(7, 9), frames=[
        (10, tap_up), (8, tap_dn), (10, tap_up), (8, tap_dn), (14, coil), (16, merge(coil, {'root': (-3.6, 4.0)})),
        (0, None),
        (5, launch), (6, merge(launch, {'root': (5.0, 1.6)})),
        (14, {'root': (5.0, 3.6), 'body': 8, 'chest': 6, 'hips': -2, 'neck': 22, 'head': 14, 'tail0': 40,
              'ik': {'fN': (10.0, 0, -10, -10), 'fF': (8.0, 0, -10, -10), 'hN': (-4.0, 0, 20, 0), 'hF': (-2.0, 0, 10, 0)},
              'fx': mb.dust_puff(40.0, 0.0, 1, n=3)}),
        (16, merge(stuck, {'fx': dirt_mound(39.0, 4.0, 0, w=7.0)})),
        (12, merge(stuck, {'root': (5.0, 5.2), 'hips': -8, 'ik': {'hN': (-10.0, -1.6, 50, 20), 'hF': (-6.0, 0, 40, 10)},
                           'fx': dirt_mound(39.0, 4.0, 1, w=7.0) + mb.dust_puff(-20.0, 0.0, -1, n=2)})),
        (14, merge(stuck, {'fx': dirt_mound(39.0, 4.0, 2, w=7.0)})),
        (12, merge(stuck, {'root': (5.0, 5.2), 'hips': -8, 'ik': {'hN': (-6.0, 0, 40, 10), 'hF': (-10.0, -1.6, 50, 20)},
                           'fx': dirt_mound(39.0, 4.0, 3, w=7.0) + mb.dust_puff(-16.0, 0.0, -1, n=2)})),
        (16, merge(stand, {'root': (2.0, 1.2), 'body': 2, 'neck': -4, 'head': -14, 'jaw': 8, 'tail0': 10,
                           'fx': mb.dust_puff(38.0, 0.0, 1, n=3)})),
    ])
    del A['charge']['frames'][6]
    A['charge']['hit'] = (6, 8)
    A['charge']['parts'] = ['head', 'snout', 'tusk', 'jaw', 'neck', 'mane', 'chest']
    # stuck as its own loop too (the sim can hold it)
    A['stuck'] = dict(loop=True, frames=A['charge']['frames'][9:13])
    # dig (before the burrow): forelegs scrape, snout down, the body sinks into a heap of dirt (~42 ticks)
    dig = []
    for i in range(6):
        k = i / 5
        dig.append((7, merge(stuck, {'root': (2.0 + k * 3, 6.0 + k * 34), 'body': 10 + k * 10, 'neck': 26, 'head': 22,
                                     'ik': {'fN': (6.0 + (i % 2) * 3, -(i % 2) * 2.0, -20, -10), 'fF': (4.0, 0, -20, -10),
                                            'hN': (-6.0, 0, 30, 10), 'hF': (-4.0, 0, 30, 10)},
                                     'clip': 0.0, 'fx': dirt_mound(18.0, 3.0 + 6.0 * k, i, w=14 + 8 * k)})))
    A['dig'] = dict(loop=False, frames=dig)
    # 굴바닥 솟기 erupt (W 1.3 / A 0.18 / R 1.5): underground the boar is only a travelling, rumbling heap
    # (the sim moves it and marks the spot), then bursts straight up out of the floor and crashes down
    hidden = {'hideall': True}
    er = []
    for i in range(6):
        er.append((13, merge(hidden, {'fx': dirt_mound(0.0, 5.0 + (i % 2) * 1.2, i, w=12.0)})))
    burst = {'root': (-26.0, -6.0), 'body': -62, 'neck': 10, 'head': -18, 'jaw': 16, 'tail0': 40,
             'ik': {'fN': (2.0, -18.0, 40, 30), 'fF': (0.0, -16.0, 40, 30), 'hN': (10.0, 0, 30, 0), 'hF': (8.0, 0, 30, 0)}}
    er.append((5, merge(burst, {'clip': 0.0, 'fx': dirt_spray(0.0, 0)})))
    er.append((6, merge(burst, {'root': (-26.0, -14.0), 'clip': 0.0, 'fx': dirt_spray(0.0, 1)})))
    er.append((14, merge(burst, {'root': (-20.0, -12.0), 'body': -40, 'fx': dirt_spray(0.0, 2)[:6]})))
    er.append((16, merge(stand, {'root': (0.0, 3.0), 'body': 4, 'neck': 12, 'head': 8, 'jaw': 8,
                                 'fx': mb.dust_puff(-18.0, 0.0, -1, n=3) + mb.dust_puff(26.0, 0.0, 1, n=3)})))
    er.append((24, merge(stand, {'root': (0.0, 1.2), 'neck': -2, 'head': -8, 'jaw': 10, 'body': -2})))
    er.append((18, merge(stand, {'root': (0.0, 0.6), 'neck': 6, 'head': 12, 'jaw': 2})))
    er.append((18, merge(low, {'root': (0, 0.3)})))
    A['erupt'] = dict(loop=False, hit=(6, 8), frames=er, box=[-24, -58, 48, 58])
    A['under'] = dict(loop=True, frames=[(8, merge(hidden, {'fx': dirt_mound(0.0, 5.0 + (i % 2) * 1.2, i, w=12.0)}))
                                         for i in range(4)])
    A['hurt'] = dict(loop=False, frames=[
        (4, merge(stand, {'root': (-1.6, 0.6), 'body': -4, 'neck': -10, 'head': -12, 'jaw': 12, 'tail0': 20})),
        (10, merge(stand, {'root': (-0.6, 0.4), 'neck': 0, 'head': 0, 'jaw': 4})),
    ])
    sit = {'root': (-1.0, 6.0), 'body': -8, 'chest': 2, 'hips': -6, 'neck': 30, 'head': 24, 'jaw': 10, 'tail0': 40,
           'ik': {'fN': (2.0, 0), 'fF': (1.0, 0), 'hN': (1.0, 0, 60, -30), 'hF': (2.0, 0, 60, -30)}}
    A['stagger'] = dict(loop=True, frames=[(30, sit), (20, merge(sit, {'root': (-1.0, 6.6), 'head': 28, 'jaw': 14})),
                                           (26, merge(sit, {'head': 18})), (20, merge(sit, {'root': (-1.0, 5.6)}))])
    sk = build_ironboar().skel

    def dead(k):
        p = {'root': (0.0, 15.0 + 0.6 * k), 'body': -4, 'chest': 2, 'neck!': 30 + 6 * k, 'head!': 40 + 4 * k, 'jaw': 10,
             'tail0': 30}
        p.update(mb.leg_dirs(sk, 'fN', (20, 10, 4, 40)))
        p.update(mb.leg_dirs(sk, 'fF', (34, 20, 14, 50)))
        p.update(mb.leg_dirs(sk, 'hN', (168 - 6 * k, 176, 178, 190)))
        p.update(mb.leg_dirs(sk, 'hF', (154, 164, 170, 180)))
        return p
    A['death'] = dict(loop=False, frames=[
        (8, merge(stand, {'root': (-1.4, 0.0), 'body': -8, 'neck': -16, 'head': -18, 'jaw': 16})),
        (10, merge(stand, {'root': (0.0, 6.0), 'body': 6, 'chest': 8, 'neck': 26, 'head': 18, 'jaw': 10,
                           'ik': {'fN': (5.0, 0, -40, -20), 'fF': (3.0, 0, -40, -20), 'hN': (-3.0, 0, 50, -20), 'hF': (-1.0, 0, 50, -20)}})),
        (12, dead(0.0)),
        (60, merge(dead(1.0), {'hide': ('eyeglint',)})),
    ])
    for a in A.values():
        a['chains'] = [(['tail0', 'tail1'], 0.35, 0.05, 0.4)]
    return A


def _ironboar():
    return build_ironboar(), ironboar_anims(), dict(range={'charge': 5.0, 'erupt': 4.0})


# ================================================================== K-FOR-B01 Hagen, the Red Furnace hoist-master (3.1 m)
# A stout bare-chested foreman in an exoskeleton: exo struts on the legs, a hoist arch on his back (rope drum
# at the top, a hook on a chain hanging in front), deep visored helm, a huge winch clamp on the near arm (it
# can be fired out on its cable), a compact hammer in the far hand.  Three sheets share the figure:
#   boss_hagen   armoured            (plates on)
#   boss_hagen_s plates stripped     (the vented steam blew the plate clamps open: plates hang loose)
#   boss_hagen3  broken frame        (front of the arch snapped off, half of the visor gone: a frightened eye)
# No red/orange: the visor slit and the lamps glow a pale, dirty white.
def mats_hagen():
    m = mats_forge()
    m.update({
        'skin': M(['#2e1f1a', '#563a2f', '#7c5845', '#9e7660', '#b8927a'], cut=[0.22, 0.42, 0.66, 0.9], amb=0.36, rim=0.15),
        'skind': M(['#24180f', '#3f2b21', '#5a4033', '#73554a'], cut=[0.3, 0.55, 0.8], amb=0.3),
        'glow': M(['#77745f', '#a9a58c', '#d6d2b8', '#eeead6'], cut=[0.3, 0.55, 0.8], amb=0.75),
        'cable': M(['#141316', '#2a282d', '#46434a'], cut=[0.4, 0.75], spec=0.3, shine=8, amb=0.2),
        'eyew': M(['#8e8980', '#b9b4aa', '#d6d1c6'], cut=[0.4, 0.75], amb=0.55),
        'ledgerc': M(['#1d1510', '#3a2a1e', '#56402c', '#6e5439'], cut=[0.3, 0.55, 0.8], amb=0.3),
        'dust': M(['#5a5450', '#7d766c', '#9f978a'], cut=[0.45, 0.75], amb=0.5),
    })
    return m


def build_hagen():
    F = Fig(mats_hagen(), sx=1.72, sy=1.36)
    A = F.cap; E = F.ell; Pl = F.poly
    W = F.W; Wb = F.Wb
    sx, sy = F.sx, F.sy
    # ---------------- hoist arch on the back: rear half (archB) up to the drum, front half (archF) over the head
    F.bone('archB', 'back', (-6.0, -30.0))
    F.bone('archF', 'archB', (-2.0, -59.5))
    F.bone('hook', 'archF', (6.4, -53.4))

    def bez(p0, p1, p2, n):
        out = []
        for i in range(n + 1):
            t = i / n
            out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                        (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
        return out
    rear = bez((-6.2, -29.0), (-10.0, -50.0), (-2.0, -59.5), 6)
    front = bez((-2.0, -59.5), (5.0, -61.0), (6.4, -54.0), 4)
    for (bone, pts, g) in (('archB', rear, 'archB_s'), ('archF', front, 'archF_s')):
        for k in range(len(pts) - 1):
            A(bone, 'iron', 2.0, pts[k], pts[k + 1], 1.1, 1.0, group=g)
        for k in range(1, len(pts) - 1, 2):
            x, y = pts[k]
            A(bone, 'brass', 2.2, (x - 0.9, y - 0.4), (x + 0.9, y + 0.4), 0.55, group=g, line=False)
    # strut from the arch to the shoulder blade
    A('archB', 'iron', 1.8, (-7.6, -44.0), (-3.0, -36.0), 0.7, group='archB_s')
    # rope drum at the apex (rope coils, iron hub)
    E('archB', 'rope', 3.0, (-2.0, -59.5), 3.0, 2.9, group='drum')
    for k in range(4):
        A('archB', 'rope', 3.1, (-4.3 + k * 1.5, -62.0), (-3.9 + k * 1.5, -57.0), 0.28, group='drum', line=False,
          flat_shade=1)
    E('archB', 'iron', 3.3, (-2.0, -59.5), 1.0, 1.0, group='drum')
    # pulley at the front end, the hook on its chain (slack, swinging in front of the face)
    E('archF', 'iron', 2.6, (6.4, -53.8), 1.4, 1.4, group='archF_s')
    E('archF', 'brass', 2.7, (6.4, -53.8), 0.5, 0.5, group='archF_s', line=False)
    for k in range(3):
        E('hook', 'iron', 36.0, (6.6, -52.2 + k * 1.1), 0.5, 0.7, group='hookchain', line=(k % 2 == 0))
    Pl('hook', 'iron', 36.2, [(6.0, -49.0), (7.6, -49.0), (8.4, -47.2), (8.0, -45.2), (6.6, -44.6), (5.4, -45.4),
                              (6.0, -45.8), (6.9, -46.0), (7.0, -47.4), (6.0, -47.8)], bevel=0.5, group='hookchain')
    # the coolant lever (cutoff): a chain with a T-handle hanging from the drum, in front of the arch
    for k in range(5):
        E('archF', 'iron', 36.4, (1.4, -58.0 + k * 1.3), 0.5, 0.7, group='lever', line=(k % 2 == 0))
    A('archF', 'brass', 36.5, (0.0, -51.6), (2.8, -51.6), 0.55, group='lever')
    # the direction lamp on the rear strut (A06): dark glass / lit
    Pl('archB', 'brass', 2.4, [(-9.8, -48.6), (-7.6, -48.6), (-7.4, -45.0), (-9.8, -45.0)], bevel=0.5, group='archB_s')
    E('archB', 'glass', 2.5, (-8.6, -46.8), 0.75, 1.1, group='archB_s', line=False)
    E('archB', 'glow', 2.6, (-8.6, -46.8), 0.9, 1.3, group='lamp_on', line=False)
    # broken stub (phase 3): splintered end at the drum, a bent piece hanging on a chain behind
    Pl('archB', 'iron', 2.1, [(-1.8, -61.8), (1.6, -62.6), (2.8, -60.4), (1.2, -60.8), (1.8, -59.0), (-0.6, -59.4)],
       bevel=0.5, group='arch_stub')
    for k in range(3):
        E('archB', 'iron', 2.15, (-10.8, -48.0 + k * 1.4), 0.45, 0.65, group='arch_stub', line=(k % 2 == 0))
    A('archB', 'iron', 2.2, (-11.0, -44.4), (-13.6, -37.0), 1.0, 0.9, group='arch_stub')
    # taut chains from the drum down to the belt (leap)
    A('archB', 'cable', 2.9, (-1.6, -58.0), (-4.6, -26.0), 0.35, group='chain_taut', line=False)
    A('archB', 'cable', 2.9, (0.0, -58.0), (3.6, -27.0), 0.35, group='chain_taut', line=False)
    # wine cloth strips hanging from the arch (behind)
    for (x, y, L, w) in ((-9.4, -52.0, 13.0, 1.6), (-8.4, -40.0, 9.0, 1.3)):
        Pl('archB', 'wine', 1.2, [(x - w, y), (x + w, y), (x + w * 0.8, y + L), (x + 0.2, y + L - 1.6), (x - w * 0.6, y + L + 0.4)],
           bevel=0.7, group='strips')
    # ---------------- legs: soot trousers, exo struts with brass knee joints, blocky exo boots
    legs(F, 'cloth', 'cloth', 'iron', rth=(3.1, 2.7), rsh=(2.7, 2.4), big_boot=1.3)
    for side, z, dim in (('B', 10.8, mh.FAR), ('F', 24.8, 0.0)):
        hx = 0.9 if side == 'F' else -1.4
        kx = 1.2 if side == 'F' else -1.3
        ax = 0.9 if side == 'F' else -1.6
        A('leg' + side, 'iron', z, (hx - 2.8, -22.0), (kx - 2.4, -13.0), 0.75, dim=dim)
        A('shin' + side, 'iron', z, (kx - 2.4, -12.0), (ax - 2.6, -3.6), 0.75, dim=dim)
        E('shin' + side, 'brass', z + 0.2, (kx - 2.2, -12.4), 1.4, 1.3, dim=dim)
        E('shin' + side, 'iron', z + 0.3, (kx - 2.2, -12.4), 0.5, 0.5, dim=dim, line=False)
        Pl('shin' + side, 'blued', z + 0.25, [(kx - 0.8, -11.0), (kx + 2.8, -11.4), (ax + 2.8, -5.6), (ax + 2.2, -3.6),
                                               (ax - 1.4, -3.8), (kx - 1.2, -7.4)], bevel=1.2, dim=dim)
        Pl('foot' + side, 'iron', z + 0.5, [(ax - 3.0, -4.2), (ax + 1.8, -4.6), (ax + 5.6, -2.4), (ax + 6.0, 0.0),
                                             (ax - 3.0, 0.0)], bevel=1.0, dim=dim)
        A('foot' + side, 'blued', z + 0.6, (ax - 2.6, -0.9), (ax + 5.4, -0.9), 0.55, dim=dim, line=False)
    # strippable thigh plate (near) + its loose variant
    Pl('legF', 'blued', 25.4, [(-1.6, -22.6), (4.4, -22.0), (4.6, -15.8), (3.4, -14.0), (-0.6, -14.6)], bevel=1.4,
       group='plates')
    for (x, y) in ((0.2, -21.4), (3.4, -21.0), (3.6, -15.6)):
        E('legF', 'brass', 25.6, (x, y), 0.3, 0.3, group='plates', line=False)
    Pl('legF', 'blued', 25.4, [(1.6, -18.4), (6.4, -16.2), (5.4, -10.0), (3.4, -9.0), (0.8, -11.8)], bevel=1.4,
       group='loose')
    A('legF', 'leatherd', 25.5, (0.6, -21.6), (2.4, -17.8), 0.4, group='loose', line=False)
    # ---------------- far arm (hammer): bare upper arm, leather bracer
    arms(F, 'skin', 'skin', 'leather', bracer='leather', near=False, rup=(2.8, 2.5), rfo=(2.5, 2.2))
    # compact hammer on the far hand ('pole', raw px along +x)
    A('pole', 'wood', 9.0, Wb(-3.0, 0), Wb(15.0, 0), 1.25, raw=True, group='pole')
    E('pole', 'iron', 9.1, Wb(-3.6, 0), 1.4, 1.4, raw=True, group='pole')
    A('pole', 'leatherd', 9.15, Wb(-1.0, 0), Wb(3.4, 0), 1.4, raw=True, group='pole', line=False)
    Pl('pole', 'iron', 9.3, [Wb(13.0, -7.0), Wb(22.4, -7.2), Wb(22.8, 7.0), Wb(13.0, 7.2)], raw=True, bevel=1.8,
       group='pole')
    Pl('pole', 'blued', 9.35, [Wb(13.4, -6.6), Wb(16.4, -6.7), Wb(16.4, 6.6), Wb(13.4, 6.7)], raw=True, bevel=0.8,
       group='pole', normal=(-0.4, -0.3, 0.86))
    A('pole', 'brass', 9.4, Wb(18.2, -6.8), Wb(18.2, 6.8), 0.6, raw=True, group='pole', line=False)
    A('pole', 'brass', 9.4, Wb(21.0, -6.8), Wb(21.0, 6.8), 0.45, raw=True, group='pole', line=False)
    # ---------------- torso: stout, bare; harness straps, brass ring, gauge, debt tags
    Pl('torso', 'skin', 19, [(-6.2, -38.4), (2.0, -38.8), (5.6, -36.2), (7.6, -31.6), (8.2, -27.0), (6.6, -23.2),
                             (-5.0, -23.0), (-6.4, -28.6), (-6.8, -34.6)], bevel=3.4)
    A('torso', 'skind', 19.3, (4.0, -31.4), (6.6, -26.0), 0.5, line=False, flat_shade=1)            # belly fold
    A('torso', 'skind', 19.3, (0.6, -35.4), (5.0, -34.8), 0.45, line=False, flat_shade=1)           # chest line
    A('torso', 'leather', 20.0, (2.6, -38.6), (-5.6, -25.0), 0.85)
    A('torso', 'leather', 20.0, (-5.2, -38.0), (6.4, -25.6), 0.85)
    E('torso', 'brass', 20.4, (0.2, -31.0), 1.3, 1.3)
    E('torso', 'dark', 20.5, (0.2, -31.0), 0.5, 0.5, line=False)
    A('torso', 'leather', 20.1, (-6.6, -38.2), (2.0, -39.6), 0.8)
    # pressure gauge on the harness (needle low / one notch up)
    E('torso', 'brass', 20.6, (4.4, -35.8), 1.6, 1.6)
    E('torso', 'glass', 20.7, (4.5, -35.8), 1.05, 1.05, line=False)
    A('torso', 'dark', 20.8, (4.5, -35.8), (3.7, -35.2), 0.22, group='needle0', line=False)
    A('torso', 'dark', 20.8, (4.5, -35.8), (5.0, -36.7), 0.22, group='needle1', line=False)
    wage_tag(F, 'torso', 20.9, 2.0, -27.6, w=1.4, h=1.9, rot=6)
    wage_tag(F, 'torso', 20.9, -3.0, -29.4, w=1.3, h=1.8, rot=-8)
    # pelvis: belt, buckle, hanging wine + linen strips, lantern
    Pl('pelvis', 'cloth', 18.5, [(-5.8, -25.0), (5.6, -25.0), (6.2, -16.6), (-6.0, -16.6)], bevel=1.6)
    Pl('pelvis', 'leather', 21, [(-6.0, -25.8), (6.6, -25.8), (6.8, -23.0), (-6.1, -23.0)], bevel=1.0)
    Pl('pelvis', 'brass', 21.4, [(2.4, -25.6), (5.2, -25.6), (5.2, -23.2), (2.4, -23.2)], bevel=0.6)
    E('pelvis', 'dark', 21.5, (3.8, -24.4), 0.5, 0.5, line=False)
    Pl('tabard', 'wine', 27, [(-0.6, -23.4), (3.6, -23.4), (4.2, -14.0), (3.2, -11.6), (2.2, -13.6), (1.2, -10.4),
                              (0.0, -13.4), (-0.8, -15.0)], bevel=1.4)
    Pl('tabard', 'linen', 26.9, [(3.6, -23.2), (6.0, -23.2), (6.8, -16.0), (5.8, -14.6), (5.0, -16.4), (4.0, -15.0)],
       bevel=1.0)
    wage_tag(F, 'tabard', 27.2, 5.2, -22.6, w=1.3, h=1.8, rot=4)
    A('pelvis', 'iron', 21.6, (6.4, -23.4), (6.6, -21.8), 0.3, line=False, group='lantern')
    Pl('pelvis', 'brass', 21.7, [(5.4, -21.8), (7.8, -21.8), (7.8, -17.6), (5.4, -17.6)], bevel=0.5, group='lantern')
    E('pelvis', 'lamp', 21.8, (6.6, -19.7), 0.8, 1.4, group='lantern', line=False)
    # ---------------- head: stubbled face under a deep visored helm
    A('head', 'skin', 29, (0.2, -38.8), (0.6, -36.0), 3.0)
    Pl('head', 'skin', 32.5, [(0.4, -46.6), (4.4, -46.0), (4.9, -42.0), (4.4, -39.2), (1.0, -38.6)], bevel=1.4, group='face')
    A('head', 'hair', 32.6, (2.0, -40.0), (4.6, -40.6), 0.7, group='face', line=False, flat_shade=1)    # stubble
    E('head', 'dark', 32.7, (3.5, -44.0), 0.5, 0.46, group='face', line=False)
    E('head', 'eye', 32.75, (3.6, -44.2), 0.2, 0.2, group='face', line=False)
    # frightened eye (phase 3): wide white, tiny pupil, brow raised, a bead of sweat
    E('head', 'eyew', 32.8, (3.5, -43.6), 0.85, 0.8, group='fear', line=False)
    E('head', 'dark', 32.85, (3.9, -43.6), 0.28, 0.28, group='fear', line=False)
    E('head', 'glass', 32.9, (2.4, -41.8), 0.32, 0.5, group='fear', line=False)
    Pl('head', 'iron', 33, [(-3.8, -50.2), (2.8, -50.8), (4.2, -49.0), (4.2, -46.6), (1.0, -46.4), (-0.4, -41.0),
                            (-1.0, -38.4), (-4.0, -38.4), (-4.4, -45.6)], bevel=2.0)
    A('head', 'brass', 33.2, (-4.0, -48.0), (4.0, -48.4), 0.4, line=False)
    # visor (closed): deep plate with a glowing slit
    Pl('head', 'blued', 34, [(0.4, -47.6), (4.4, -47.8), (5.4, -44.8), (5.0, -40.0), (1.0, -38.8), (-0.2, -43.0)],
       bevel=1.5, group='visor')
    A('head', 'dark', 34.2, (1.8, -44.4), (5.2, -44.4), 0.55, group='visor', line=False)
    A('head', 'glow', 34.3, (2.8, -44.4), (5.0, -44.4), 0.3, group='visor', line=False)
    for x in (2.0, 3.2, 4.4):
        E('head', 'brass', 34.25, (x, -40.6), 0.26, 0.26, group='visor', line=False)
    # visor raised (intro): folded up over the brow
    Pl('head', 'blued', 34, [(-0.4, -51.8), (4.0, -51.4), (5.2, -49.6), (4.8, -47.6), (0.2, -48.0)], bevel=1.2,
       group='visor_up')
    # half visor (phase 3): only the upper part, broken edge
    Pl('head', 'blued', 34, [(0.4, -47.6), (4.4, -47.8), (5.2, -45.4), (4.2, -45.8), (3.2, -45.0), (2.2, -46.0),
                             (1.2, -44.8), (-0.2, -45.4)], bevel=1.0, group='visor_half')
    # ---------------- near arm: heavy bare upper arm with an exo strut, iron winch sleeve, the clamp
    arms(F, 'skin', 'blued', 'iron', far=False, rup=(3.0, 2.7), rfo=(2.9, 2.6))
    A('armF', 'iron', 40.8, (-0.6, -33.0), (-0.2, -27.0), 0.6, line=False)
    A('foreF', 'iron', 41.0, (1.6, -26.2), (2.0, -21.6), 3.1, 2.9)
    for yy in (-25.2, -23.0):
        A('foreF', 'brass', 41.2, (-0.6, yy), (4.0, yy - 0.2), 0.35, line=False)
    # pauldron (strippable) + its loose variant hanging off the arm by a strap
    E('armF', 'blued', 41.6, (0.6, -35.6), 3.3, 2.5, group='plates')
    E('armF', 'blued', 41.7, (0.9, -33.6), 2.8, 1.4, group='plates')
    for x in (-1.6, 0.6, 2.8):
        E('armF', 'brass', 41.8, (x, -37.0 + abs(x) * 0.2), 0.3, 0.3, group='plates', line=False)
    E('armF', 'blued', 41.6, (2.4, -29.6), 3.8, 2.6, rot=50, group='loose')
    A('armF', 'leatherd', 41.7, (0.4, -34.6), (2.0, -31.2), 0.45, group='loose', line=False)
    E('foreF', 'blued', 41.4, (1.0, -24.0), 3.4, 3.0, group='plates')
    # stripped: steam leaking from the unclamped plate seats, scorched skin
    for (b, x, y, r) in (('armF', -1.6, -37.6, 1.0), ('armF', 2.8, -38.6, 0.8), ('armF', 0.4, -39.6, 0.7),
                         ('legF', 4.6, -23.0, 0.9), ('legF', 5.6, -24.4, 0.7), ('torso', 6.6, -37.4, 0.8)):
        E(b, 'steam', 44.0, (x, y), r * 1.3, r, group='vent', line=False)
    E('armF', 'skind', 40.9, (0.8, -35.0), 2.4, 1.6, group='vent', line=False)
    # winch clamp on the near hand ('weapon' bone, raw px along +x); jaws ride on 'ext' (scaled to fire them out)
    F.bone('ext', 'weapon', W(1.0, 0), raw=True)
    F.bone('jawU', 'ext', W(6.0, 0), raw=True)
    F.bone('jawL', 'ext', W(6.0, 0), raw=True)
    A('weapon', 'iron', 41.5, W(-3.4, 0), W(6.0, 0), 3.4, 3.0, raw=True, group='clampbase')
    A('weapon', 'brass', 41.6, W(-1.0, -3.2), W(-1.0, 3.2), 0.5, raw=True, group='clampbase', line=False)
    A('ext', 'cable', 41.3, W(1.0, 0), W(6.0, 0), 0.75, raw=True, group='cable', line=False)
    E('jawU', 'brass', 42.0, W(6.0, 0), 2.6, 2.6, raw=True, group='jaws')
    E('jawU', 'iron', 42.05, W(6.0, 0), 0.9, 0.9, raw=True, group='jaws', line=False)
    up = [(5.0, -2.4), (9.0, -6.6), (15.0, -8.6), (21.6, -7.6), (26.0, -4.0), (27.6, 0.4), (24.6, -1.4), (20.0, -3.6),
          (14.0, -4.0), (8.6, -2.0)]
    for bone, sg in (('jawU', 1), ('jawL', -1)):
        Pl(bone, 'iron', 41.9 + (0.05 if sg > 0 else 0), [W(x, y * sg) for x, y in up], raw=True, bevel=1.4, group='jaws')
        Pl(bone, 'blued', 41.95 + (0.05 if sg > 0 else 0), [W(x, y * sg) for x, y in ((8.0, -5.6), (15.0, -7.6),
                                                                                       (21.0, -6.8), (15.0, -6.0),
                                                                                       (9.0, -4.0))],
           raw=True, bevel=0.6, group='jaws', line=False, normal=(-0.3, -0.5, 0.8))
        for tx in (12.0, 17.0, 22.0):
            Pl(bone, 'iron', 41.92, [W(tx - 1.0, -3.0 * sg - (0.4 if tx > 20 else 0) * sg), W(tx + 1.0, -3.4 * sg),
                                     W(tx + 0.2, -1.6 * sg)], raw=True, bevel=0.3, group='jaws', line=False)
    # the ledger (intro / first cue), held in the clamp
    Pl('jawL', 'ledgerc', 42.5, [W(10.0, -4.6), W(17.0, -5.6), W(18.0, 3.4), W(11.0, 4.4)], raw=True, bevel=0.8,
       group='ledger')
    Pl('jawL', 'paper', 42.4, [W(10.6, -3.6), W(16.6, -4.6), W(17.4, 2.8), W(11.4, 3.6)], raw=True, bevel=0.4,
       group='ledger', line=False)
    F.tip = ('pole', Wb(20.4, 0), Wb(8.0, 0))
    return F


HAGEN_COMMON = ('ledger', 'visor_up', 'lamp_on', 'chain_taut', 'needle1', 'lever', 'cable')
HAGEN_VAR = {
    'a': ('loose', 'visor_half', 'fear', 'arch_stub', 'vent'),
    's': ('plates', 'visor_half', 'fear', 'arch_stub'),
    'b': ('loose', 'visor', 'archF_s', 'hookchain', 'vent'),
}
HAGEN_TIP = None


def steam_puffs(x, y, k, n=4, spread=6.0, rise=8.0, r=2.4):
    """pale steam puffs rising from (x, y) (world px), phase k"""
    out = []
    for i in range(n):
        a = (i * 2.4 + k * 0.9) % 6.28
        out.append(fxshape('ellipse', 'steam', 46, c=(x + math.cos(a) * spread * 0.5, y - (i * rise / n + k * 1.5) % rise),
                           rx=r * (0.7 + 0.3 * ((i + k) % 3) / 2), ry=r * 0.75, line=False))
    return out


def steam_blast(k, x0=18.0, x1=110.0, y0=-56.0, y1=-6.0):
    """the pressure burst: a cone of steam shoved forward (world px)"""
    out = []
    n = 18
    for i in range(n):
        u = i / (n - 1)
        x = x0 + (x1 - x0) * ((u + k * 0.13) % 1.0)
        spread = (y1 - y0) * (0.35 + 0.65 * (x - x0) / (x1 - x0)) / 2
        cy = (y0 + y1) / 2 + math.sin(i * 2.7) * spread
        r = 2.6 + 3.0 * (x - x0) / (x1 - x0)
        out.append(fxshape('ellipse', 'steam', 46 + (i % 3) * 0.1, c=(x, cy), rx=r, ry=r * 0.75, line=False))
    return out


def anims_hagen(F, var):
    Wb = F.Wb
    base = HAGEN_COMMON + HAGEN_VAR[var]

    def H(*extra, show=()):
        return tuple(x for x in base + tuple(extra) if x not in show)
    tip = ('pole', Wb(20.4, 0), Wb(8.0, 0))
    wz = {'armB': 32, 'foreB': 32, 'handB': 32, 'pole': 32}
    g = stance(9.5, -9.5, 2.6, torso=4, head=-2, hF=(15.0, -30.0), weapon_=-4, hB=(-7.0, -32.0), pole_=80,
               jawU=-12, jawL=12, hide=H())
    A = {}
    A['idle'] = breathe(g, amp=1.1, ticks=(16, 12, 16, 12), extra=lambda s_: {'jawU': -12 - 6 * s_, 'jawL': 12 + 6 * s_})
    wb = Q(g, fF=None, fB=None, torso=6)
    A['walk'] = walk_cycle(wb, step=16, ticks=6, lift=2.6, bob=1.0, arm=lambda i, ph: dict(
        hF=(15.0 + 1.0 * math.cos(math.pi * i / 4), -30.0 + 0.6 * abs(math.sin(math.pi * i / 4)))))
    h = hurt_pair(g, hand=(-2, 1))
    for _, p_ in h['frames']:
        p_['torso'] = g['torso'] + (p_['torso'] - g['torso']) * 0.5
        p_['head'] = g['head'] + (p_['head'] - g['head']) * 0.5
    A['hurt'] = h
    # posture break: drops to a knee, clamp on the floor (1.3 s)
    kn = Q(g, fF=(9.0, 0), fB=(-9.0, 0.5, 72), root=(0, 13.0), torso=20, head=16, hF=(15.0, -13.0), weapon_=40,
           jawU=-4, jawL=4, hB=(-3.0, -18.0), pole_=96)
    A['stagger'] = dict(loop=False, frames=[
        (6, Q(g, torso=-12, head=-12, root=(-3.0, 1.0), hF=(9.0, -38.0), weapon_=-30)),
        (10, Q(g, torso=16, head=8, root=(1.0, 8.0), fF=(9.0, 0), fB=(-9.0, 0.6, 40), hF=(14.0, -20.0), weapon_=20)),
        (34, kn), (28, Q(kn, head=20, torso=22, root=(0, 13.4)))])
    # ---- phase cues ----------------------------------------------------------------------------------------
    if var == 'a':
        rd = Q(g, hide=H('visor', show=('visor_up', 'ledger')), hF=(11.0, -42.0), weapon_=-34, jawU=-5, jawL=5, head=16,
               torso=6)
        A['intro'] = breathe(rd, amp=0.8, ticks=(18, 14, 18, 14))
        A['ledger'] = dict(loop=False, frames=[
            (16, rd),
            (12, Q(rd, hF=(-2.0, -58.0), weapon_=-128, head=-8, torso=-8, root=(-1.0, 2.0))),
            (6, Q(rd, hide=H('visor', show=('visor_up',)), hF=(13.0, -58.0), weapon_=-46, jawU=-34, jawL=34, head=-12,
                  torso=6)),
            (14, Q(rd, hide=H('visor', show=('visor_up',)), hF=(7.0, -60.0), weapon_=-112, jawU=-10, jawL=10, head=4,
                   torso=0)),
            (6, Q(g, hF=(9.0, -54.0), weapon_=-64, head=10, torso=4)),
            (12, Q(g, head=-6, torso=2, fx=steam_puffs(-1.5, -82.0, 0))),
            (30, Q(g, fx=steam_puffs(-1.5, -84.0, 1, n=3))),
        ])
    if var in ('a', 's'):
        A['gauge'] = dict(loop=False, frames=[
            (16, Q(g, head=24, torso=8)),
            (12, Q(g, head=26, torso=9, root=(0, 3.4), hide=H('needle0', show=('needle1',)))),
            (30, Q(g, head=-24, torso=-10, hF=(16.0, -50.0), weapon_=-50, jawU=-32, jawL=32, hB=(-14.0, -46.0), pole_=-60,
                   hide=H('needle0', show=('needle1',)), fx=steam_puffs(-1.5, -82.0, 0, n=5) + steam_puffs(-12.0, -60.0, 1))),
            (26, Q(g, hide=H('needle0', show=('needle1',)), fx=steam_puffs(-1.5, -86.0, 2, n=3))),
        ])
    # visor half breaks + the front of the arch snaps (every sheet: frame 0 intact, then broken)
    hb = HAGEN_COMMON + HAGEN_VAR['b']
    ha = HAGEN_COMMON + HAGEN_VAR['a']
    vis = [fxshape('poly', 'blued', 44, pts=[(9.0, -60.0), (14.4, -59.0), (15.0, -55.6), (10.4, -56.2)], bevel=0.6)]
    arc = [fxshape('capsule', 'iron', 43, p0=(2.0, -84.0), p1=(12.0, -80.0), r0=1.8, r1=1.6),
           fxshape('capsule', 'iron', 43, p0=(12.0, -80.0), p1=(14.0, -70.0), r0=1.6, r1=1.6)]
    mv = lambda shp, dx, dy: [fxshape(x.kind, x.mat, x.z, **{**x.geo, **({'pts': [(a + dx, b + dy) for a, b in x.geo['pts']]} if x.kind == 'poly' else {}), **({'p0': (x.geo['p0'][0] + dx, x.geo['p0'][1] + dy), 'p1': (x.geo['p1'][0] + dx, x.geo['p1'][1] + dy)} if x.kind == 'capsule' else {})}) for x in shp]
    A['visor_break'] = dict(loop=False, frames=[
        (8, Q(g, hide=ha, torso=-16, head=-20, root=(-3.0, 1.0))),
        (10, Q(g, hide=hb, torso=-12, head=-16, root=(-3.0, 1.0), fx=vis + arc)),
        (10, Q(g, hide=hb, torso=-4, head=-4, root=(-2.0, 1.4), fx=mv(vis, 5, 22) + mv(arc, 6, 26))),
        (8, Q(g, hide=hb, torso=4, head=8, root=(-1.0, 2.0), fx=mv(vis, 8, 56) + mv(arc, 9, 62))),
        (30, Q(g, hide=hb, torso=8, head=12, hB=(7.0, -54.0), pole_=-30, z=wz, root=(-1.0, 2.6))),
        (30, Q(g, hide=hb, torso=2, head=-6)),
        (14, Q(g, hide=hb)),
    ])
    # ---- attacks ---------------------------------------------------------------------------------------------
    # A01 권양 망치 (W 1.2 / A 0.18 / R 1.4): the back frame extends, the hammer goes up vertical, one slam
    if var in ('a', 's', 'b'):
        h0 = Q(g, hB=(4.0, -50.0), pole_=-120, torso=-4, head=-6, archF=-10, z=wz)
        h1 = Q(g, hB=(9.0, -62.0), pole_=-84, torso=-8, head=-8, root=(-1.0, 1.6), archF=-24, fF=(11.0, 0),
               fB=(-11.0, 0), z=wz)
        h2 = Q(h1, hB=(9.0, -62.6), archF=-26)
        ha_ = Q(g, hB=(14.0, -52.0), pole_=-14, torso=12, head=-4, z=wz, archF=-8, fF=(13.0, 0), fB=(-10.0, 0.4, 16))
        hb_ = Q(g, hB=(23.0, -28.0), pole_=82, torso=26, head=0, root=(4.0, 6.0), z=wz, fF=(15.0, 0), fB=(-10.0, 0.4, 24))
        hr0 = Q(hb_, hB=(22.0, -22.0), pole_=90, torso=28, root=(4.0, 7.0),
                fx=mb.dust_puff(44.0, 0.0, 1, n=3) + mb.dust_puff(30.0, 0.0, -1, n=2))
        hr1 = Q(g, hB=(14.0, -36.0), pole_=40, torso=14, z=wz, root=(2.0, 3.0))
        A['hammer'] = attack(T(1.2), T(0.18), T(1.4), [(18, h0), (20, h1), (34, h2)], [(5, ha_), (6, hb_)],
                             [(40, hr0), (24, hr1), (20, Q(g, torso=6))], parts=['pole'], tipdef=tip)
    # A02 집게 견인 (W 1.0 / A 0.18 / R 1.3): the clamp clicks three times at chest height, then fires out on its
    # cable along a fixed line and drags back whatever it bites
    c = Q(g, hF=(17.0, -31.0), weapon_=0, torso=8, head=-4, fF=(10.0, 0), fB=(-10.0, 0), root=(0, 3.0))
    op = dict(jawU=-26, jawL=26)
    sh = dict(jawU=0, jawL=0)
    cab = H(show=('cable',))
    A['clamp'] = attack(T(1.0), T(0.18), T(1.3),
                        [(10, Q(c, **op)), (6, Q(c, **sh)), (10, Q(c, **op)), (6, Q(c, **sh)), (10, Q(c, **op)),
                         (6, Q(c, **sh)), (12, Q(c, jawU=-34, jawL=34, torso=10))],
                        [(5, Q(c, hide=cab, scale={'ext': (14.0, 1.0)}, jawU=-30, jawL=30, torso=12, root=(1.0, 3.2))),
                         (6, Q(c, hide=cab, scale={'ext': (26.0, 1.0)}, jawU=2, jawL=-2, torso=12, root=(1.0, 3.2)))],
                        [(12, Q(c, hide=cab, scale={'ext': (25.0, 1.0)}, **sh, torso=10)),
                         (12, Q(c, hide=cab, scale={'ext': (17.0, 1.0)}, **sh, torso=4, root=(-1.0, 3.0))),
                         (12, Q(c, hide=cab, scale={'ext': (8.0, 1.0)}, **sh, torso=0, root=(-1.5, 3.0))),
                         (12, Q(c, **sh, torso=2)), (30, Q(g, torso=4))],
                        box=[12, -40, 134, 16])
    # A03 냉각수 차단 (W 1.7 / A 0.18 / R 1.4): the clamp grabs the hook chain under the arch and hauls it down
    # twice (the valve's pressure plate rises), then yanks: one side of the floor vents
    if var in ('a', 's'):
        up_ = Q(g, hF=(12.0, -52.0), weapon_=-96, head=-12, torso=0, jawU=-22, jawL=22)
        grip = Q(up_, jawU=0, jawL=0)
        pull = Q(grip, hF=(12.0, -46.0), scale={'hook': (1.0, 1.28)}, torso=6, head=-6, root=(0, 3.0))
        yank = Q(grip, hF=(12.0, -41.0), scale={'hook': (1.0, 1.55)}, torso=12, head=0, root=(0, 4.6),
                 fx=steam_puffs(-1.5, -82.0, 0, n=5))
        A['cutoff'] = attack(T(1.7), T(0.18), T(1.4),
                             [(20, up_), (14, grip), (16, pull), (14, grip), (16, pull), (22, Q(pull, root=(0, 3.6), head=-2))],
                             [(11, yank)],
                             [(40, Q(yank, fx=steam_puffs(-1.5, -86.0, 1, n=4))), (24, Q(up_, jawU=-14, jawL=14)),
                              (20, Q(g, torso=4))], box=False)
    # A04 권양 상승 타격 (W 1.25 / A 0.18 / R 1.6): crouch, the arch chains go taut, he hauls himself up into a
    # leap (the sim flies him) and comes down hammer-first; 1.6 s stuck in the crater afterwards
    tz = H(show=('chain_taut',))
    cr = Q(g, root=(0, 10.0), torso=16, head=4, fF=(11.0, 0), fB=(-11.0, 0), hF=(8.0, -28.0), weapon_=40,
           hB=(-12.0, -38.0), pole_=-150, hide=tz)
    air = Q(g, fF=(8.0, 9.0, -20), fB=(-6.0, 11.0, 30), root=(0, -1.0), torso=-6, head=-6, hB=(2.0, -74.0), pole_=-90,
            hF=(15.0, -46.0), weapon_=-30, jawU=-30, jawL=30, hide=tz)
    land = Q(g, root=(2.0, 11.0), torso=30, head=6, fF=(13.0, 0), fB=(-12.0, 0), hB=(19.0, -22.0), pole_=88, z=wz,
             hF=(19.0, -20.0), weapon_=62, jawU=-6, jawL=6)
    A['leap'] = attack(T(1.25), T(0.18), T(1.6), [(18, cr), (17, Q(cr, root=(0, 12.0), torso=20)), (40, air)],
                       [(5, Q(land, fx=mb.dust_puff(30.0, 0.0, 1, n=3) + mb.dust_puff(-24.0, 0.0, -1, n=3))),
                        (6, Q(land, root=(2.0, 11.6), fx=mb.dust_puff(36.0, 0.0, 1, n=3) + mb.dust_puff(-30.0, 0.0, -1, n=3)))],
                       [(44, Q(land, root=(2.0, 11.4))), (30, Q(g, root=(1.0, 6.0), torso=14, head=4)), (22, Q(g, torso=6))],
                       box=[-40, -44, 80, 44])
    # A05 양팔 교대 난타 (W 1.0 / A 1.0 / R 1.7): three alternating arcs (clamp, hammer, clamp); the broken frame
    # then jams and he is stuck straining (the forced stop)
    if var == 'b':
        w0 = Q(g, hF=(-3.0, -54.0), weapon_=-140, hB=(-12.0, -42.0), pole_=-160, torso=-8, head=-6, root=(-1.0, 2.0))
        c1 = Q(g, hF=(19.0, -36.0), weapon_=8, jawU=-30, jawL=30, torso=16, head=-4, fF=(12.0, 0), fB=(-10.0, 0.4, 16),
               root=(2.0, 3.0), hB=(-12.0, -40.0), pole_=-150)
        c1b = Q(c1, hF=(15.0, -25.0), weapon_=60, jawU=0, jawL=0, torso=20)
        c2 = Q(g, hB=(20.0, -34.0), pole_=70, z=wz, torso=24, head=0, fF=(13.0, 0), fB=(-10.0, 0.4, 20), root=(3.0, 5.0),
               hF=(6.0, -30.0), weapon_=40)
        c2b = Q(c2, hB=(21.0, -24.0), pole_=88)
        c3 = Q(g, hF=(17.0, -50.0), weapon_=-40, jawU=-28, jawL=28, torso=6, head=-8, fF=(14.0, 0), fB=(-9.0, 0.4, 16),
               root=(3.0, 2.0), hB=(-6.0, -36.0), pole_=120)
        c3b = Q(c3, hF=(14.0, -56.0), weapon_=-70, jawU=0, jawL=0)
        jam = Q(g, torso=12, head=14, root=(1.0, 5.0), hF=(14.0, -26.0), weapon_=50, hB=(4.0, -26.0), pole_=100)
        cb = attack(T(1.0), T(1.0), T(1.7), [(30, w0), (30, Q(w0, root=(-1.4, 2.4), hF=(-3.4, -54.6)))],
                    [(8, c1), (12, c1b), (8, c2), (12, c2b), (8, c3), (12, c3b)],
                    [(14, Q(jam, fx=steam_puffs(-6.0, -58.0, 0, n=5))), (30, Q(jam, root=(0.6, 5.4), fx=steam_puffs(-6.0, -60.0, 1))),
                     (30, Q(jam, root=(1.4, 5.0), head=18, fx=steam_puffs(-6.0, -62.0, 2, n=3))), (28, Q(g, torso=6))])
        cb['hits'] = [(2, 3), (4, 5), (6, 7)]
        cb['hit'] = (2, 3)
        cb['box'] = [6, -62, 50, 62]
        cb['boxes'] = [[8, -52, 48, 40], [10, -62, 40, 62], [6, -66, 46, 44]]
        A['combo'] = cb
        # A06 골격 파열 밀기 (W 1.5 / A 0.18 / R 1.8): the back brace bends forward, the direction lamp lights,
        # then the frame's pressure bursts out forward (unblockable push); right under him or behind is safe
        lamp = H(show=('lamp_on',))
        b0 = Q(g, torso=-10, head=-6, root=(-2.0, 3.0), fF=(11.0, 0), fB=(-11.0, 0), hF=(10.0, -27.0), weapon_=40,
               hB=(-10.0, -28.0), pole_=100, archB=10, hide=lamp)
        b1 = Q(b0, archB=18, fx=steam_puffs(-6.0, -60.0, 0, n=3))
        b2 = Q(b0, torso=10, head=10, archB=24, root=(-1.0, 4.0), fx=steam_puffs(-6.0, -62.0, 1, n=4))
        ba = Q(g, torso=-18, head=-14, root=(-3.0, 2.0), hF=(4.0, -40.0), weapon_=-90, hB=(-14.0, -40.0), pole_=-130,
               archB=30, hide=lamp, fx=steam_blast(0))
        A['burst'] = attack(T(1.5), T(0.18), T(1.8), [(30, b0), (30, b1), (30, b2)],
                            [(5, ba), (6, Q(ba, fx=steam_blast(1)))],
                            [(30, Q(g, torso=-6, head=4, root=(-2.0, 3.0), archB=10, fx=steam_blast(2)[::3])),
                             (40, Q(g, torso=18, head=20, root=(0, 5.0), hF=(14.0, -20.0), weapon_=60)),
                             (38, Q(g, torso=6))], box=[22, -64, 130, 64])
    if var in ('a', 'b'):
        dz = Q(kn, head=26, torso=26, root=(0, 14.0), hB=(2.0, -12.0), pole_=100, hide=hb + ('pole',))
        A['defeat'] = dict(loop=False, frames=[
            (8, Q(g, hide=hb, torso=-14, head=-16, root=(-3.0, 1.0))),
            (12, Q(g, hide=hb, torso=16, head=10, root=(1.0, 8.0), fF=(9.0, 0), fB=(-9.0, 0.6, 40), hF=(14.0, -20.0),
                   weapon_=20)),
            (16, Q(kn, hide=hb, head=20)),
            (60, dz)])
    return A


def _hagen(var):
    F = build_hagen()
    return F, anims_hagen(F, var), dict(range={'hammer': 2.2, 'clamp': 5.5, 'leap': 3.0, 'combo': 2.0, 'burst': 6.0})


# ================================================================== fx_c3: valve, steam, the ledger
# valve_idle / valve_press (white pressure plate up, hissing) / valve_vent (struck: vents early) /
# valve_dead (spent) ; steam (a floor vent erupting, one column) ; hiss (floor grate hissing: warning) ;
# ashfall (the ash moth's ash landing: dark flakes and a floor puff) ;
# ledger (the thrown wage ledger, spinning) ; ledger_floor (lying open).  Anchor = floor point.
def build_fxc3():
    s = QuadSkel()
    s.bone('v', None, (0, 0), (0, -10))
    s.bone('plate', 'v', (0, -26), (0, -30))
    s.bone('wheel', 'v', (-7.0, -20.0), (-7.0, -24.0))
    s.bone('book', None, (0, -6), (4, -6))
    m = mats_forge()
    m['dust'] = M(['#5a5450', '#7d766c', '#9f978a'], cut=[0.45, 0.75], amb=0.5)
    m['ledgerc'] = M(['#1d1510', '#3a2a1e', '#56402c', '#6e5439'], cut=[0.3, 0.55, 0.8], amb=0.3)
    m['ash'] = M(['#1b191d', '#2b282d', '#3e3a40', '#58535a'], cut=C4, amb=0.5)          # the moth's ash (fx only)
    ch = Beast(s, m, mb.OUTLINE)
    A = ch.add
    g = 'valve'
    # pipe out of the floor, flanges, valve body, side wheel, gauge
    A('v', 'capsule', 'iron', 10, p0=(0, 2), p1=(0, -18), r0=3.4, r1=3.2, group=g, normal='tube')
    for y in (-3.0, -15.0):
        A('v', 'capsule', 'brass', 10.5, p0=(-4.4, y), p1=(4.4, y), r0=1.0, group=g)
    A('v', 'poly', 'iron', 11, pts=[(-5.6, -26.0), (5.6, -26.0), (6.4, -18.0), (-6.4, -18.0)], bevel=1.4, group=g)
    A('v', 'capsule', 'brass', 11.2, p0=(-5.2, -24.6), p1=(5.2, -24.6), r0=0.5, group=g, line=False)
    A('v', 'ellipse', 'brass', 11.4, c=(5.0, -12.0), rx=2.0, ry=2.0, group=g)
    A('v', 'ellipse', 'glass', 11.5, c=(5.1, -12.0), rx=1.3, ry=1.3, group=g, line=False)
    A('v', 'capsule', 'dark', 11.6, p0=(5.1, -12.0), p1=(4.2, -11.0), r0=0.25, group='needle', line=False)
    A('v', 'capsule', 'dark', 11.6, p0=(5.1, -12.0), p1=(5.9, -13.0), r0=0.25, group='needle_hi', line=False)
    A('wheel', 'ellipse', 'brass', 12, c=(-7.0, -20.0), rx=4.2, ry=4.2, group='wheel')
    A('wheel', 'ellipse', 'iron', 12.1, c=(-7.0, -20.0), rx=2.9, ry=2.9, group='wheel', line=False)
    for a in (0, 60, 120):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        A('wheel', 'capsule', 'brass', 12.2, p0=(-7.0 - ca * 3.6, -20.0 - sa * 3.6), p1=(-7.0 + ca * 3.6, -20.0 + sa * 3.6),
          r0=0.55, group='wheel', line=False)
    A('wheel', 'ellipse', 'brass', 12.3, c=(-7.0, -20.0), rx=1.0, ry=1.0, group='wheel')
    # pressure plate on its rod (rises when the coolant is cut)
    for gp, dy in (('plate_lo', 0.0), ('plate_hi', -10.0)):
        A('plate', 'capsule', 'iron', 10.8, p0=(0, -24.0), p1=(0, -31.0 + dy), r0=0.8, group=gp)
        A('plate', 'poly', 'white', 11.8, pts=[(-5.0, -33.4 + dy), (5.0, -33.4 + dy), (5.4, -30.4 + dy), (-5.4, -30.4 + dy)],
          bevel=0.8, group=gp)
        A('plate', 'capsule', 'dark', 11.9, p0=(-3.6, -31.9 + dy), p1=(3.6, -31.9 + dy), r0=0.3, group=gp, line=False)
    # broken / spent valve: bent plate, a crack
    A('v', 'capsule', 'dark', 11.7, p0=(-2.0, -25.0), p1=(1.6, -19.0), r0=0.35, group='crack', line=False)
    # the ledger (closed, spinning) and lying open on the floor
    A('book', 'poly', 'ledgerc', 30, pts=[(-4.0, -9.0), (4.0, -9.4), (4.4, -3.0), (-3.6, -2.6)], bevel=0.8, group='ledger')
    A('book', 'poly', 'paper', 30.1, pts=[(-3.2, -8.4), (3.8, -8.6), (4.0, -3.6), (-3.0, -3.4)], bevel=0.4, group='ledger',
      line=False)
    A('book', 'capsule', 'ledgerc', 30.2, p0=(-4.0, -9.0), p1=(-3.6, -2.6), r0=0.8, group='ledger')
    A('book', 'poly', 'paper', 30, pts=[(-6.0, -1.6), (0.0, -2.4), (6.0, -1.6), (6.2, 0.0), (-6.2, 0.0)], bevel=0.4,
      group='ledgerf')
    A('book', 'capsule', 'ledgerc', 29.9, p0=(-6.4, -0.4), p1=(6.4, -0.4), r0=0.7, group='ledgerf')
    for x in (-4.0, -2.4, 2.4, 4.0):
        A('book', 'capsule', 'dark', 30.1, p0=(x - 0.8, -1.2), p1=(x + 0.8, -1.3), r0=0.18, group='ledgerf', line=False)
    return ch


def steam_col(k, h=56.0, w=7.0, x=0.0, n=9, base=0.0):
    out = []
    for i in range(n):
        u = (i + (k % 3) * 0.33) / n
        y = base - u * h
        r = w * (0.55 + 0.6 * u)
        dx = math.sin(i * 1.9 + k * 1.3) * w * 0.35
        out.append(fxshape('ellipse', 'steam', 40 + u, c=(x + dx, y), rx=r, ry=r * 0.8, line=False))
    return out


def ash_fall(k, h=54.0, w=8.0, n=18):
    """the ash moth's ash: dark flakes falling through a column h px tall, a puff spreading on the floor (phase k)"""
    out = []
    for i in range(n):
        u = (i * 0.618 + k * 0.19) % 1.0                  # 0 top .. 1 floor
        x = math.sin(i * 2.3 + k * 0.7) * w * (0.45 + 0.55 * u)
        r = 0.8 + 0.45 * ((i + k) % 3)
        out.append(fxshape('ellipse', 'ash', 44 + i * 0.01, c=(x, -h + u * h), rx=r * 1.25, ry=r, line=False))
    s = min(1.0, k / 4.0)
    for j in range(5):                                     # the floor puff
        out.append(fxshape('ellipse', 'ash', 45 + j * 0.01, c=((j - 2) * 3.6 * (0.6 + s), -2.0 - (j % 2) * 2.0 * s),
                           rx=2.2 + 2.0 * s, ry=1.5 + 1.2 * s, line=False))
    return out


def fxc3_anims():
    VAL = ('ledger', 'ledgerf', 'plate_hi')
    BOOK = ('valve', 'wheel', 'plate', 'needle', 'needle_hi', 'crack', 'ledgerf')
    HI = ('ledger', 'ledgerf', 'plate_lo')
    A = {}
    A['valve_idle'] = dict(loop=True, frames=[(30, {'hide': VAL + ('needle_hi', 'crack'), 'plate': 0}),
                                              (30, {'hide': VAL + ('needle_hi', 'crack'), 'plate': 0, 'wheel': 10})])
    A['valve_press'] = dict(loop=True, frames=[
        (5, {'hide': HI + ('needle', 'crack'), 'fx': steam_puffs(0.0, -46.0, 0, n=2, r=1.6)}),
        (5, {'hide': HI + ('needle', 'crack'), 'wheel': 25, 'root': (0, -0.6), 'fx': steam_puffs(0.0, -48.0, 1, n=3, r=1.8)}),
        (5, {'hide': HI + ('needle', 'crack'), 'wheel': 50, 'fx': steam_puffs(0.0, -47.0, 2, n=2, r=1.6)}),
    ])
    A['valve_vent'] = dict(loop=False, frames=[
        (4, {'hide': HI + ('needle', 'crack'), 'fx': steam_col(0, h=50, w=6, base=-30)}),
        (6, {'hide': VAL + ('needle_hi',), 'plate': 30, 'fx': steam_col(1, h=70, w=8, base=-30)}),
        (8, {'hide': VAL + ('needle_hi',), 'plate': 34, 'fx': steam_col(2, h=74, w=9, base=-30)}),
        (10, {'hide': VAL + ('needle_hi',), 'plate': 34, 'fx': steam_col(3, h=60, w=8, base=-40, n=6)}),
        (12, {'hide': VAL + ('needle_hi',), 'plate': 34, 'fx': steam_col(4, h=40, w=6, base=-56, n=4)}),
    ])
    A['valve_dead'] = dict(loop=True, frames=[(40, {'hide': VAL + ('needle_hi',), 'plate': 34}),
                                              (30, {'hide': VAL + ('needle_hi',), 'plate': 34,
                                                    'fx': steam_puffs(0.0, -36.0, 3, n=2, r=1.2)})])
    A['steam'] = dict(loop=False, frames=[
        (3, {'hide': VAL + BOOK, 'fx': steam_col(0, h=20, w=6)}),
        (4, {'hide': VAL + BOOK, 'fx': steam_col(1, h=46, w=8)}),
        (5, {'hide': VAL + BOOK, 'fx': steam_col(2, h=64, w=9)}),
        (6, {'hide': VAL + BOOK, 'fx': steam_col(3, h=70, w=10, base=-4)}),
        (6, {'hide': VAL + BOOK, 'fx': steam_col(4, h=60, w=9, base=-14, n=7)}),
        (8, {'hide': VAL + BOOK, 'fx': steam_col(5, h=40, w=7, base=-30, n=5)}),
    ])
    A['hiss'] = dict(loop=True, frames=[(5, {'hide': VAL + BOOK, 'fx': steam_puffs(0.0, -2.0, k, n=3, spread=14, rise=11,
                                                                                   r=2.3)}) for k in range(4)])
    A['ashfall'] = dict(loop=False, frames=[(3, {'hide': VAL + BOOK, 'fx': ash_fall(k)}) for k in range(6)])
    A['ledger'] = dict(loop=True, frames=[(4, {'hide': BOOK[:-1] + ('ledgerf',), 'book!': a}) for a in (0, 90, 180, 270)])
    A['ledger_floor'] = dict(loop=True, frames=[(60, {'hide': BOOK[:-1] + ('ledger',)})])
    return A


def _fxc3():
    return build_fxc3(), fxc3_anims(), dict(range={})


# ================================================================== registry
def _enforcer():
    F = build_enforcer()
    return F, anims_enforcer(F), dict(range={'slash': 2.7, 'kick': 2.0})


def _slagshield():
    F = build_slagshield()
    return F, anims_slagshield(F), dict(range={'bash': 3.0, 'hammer': 3.1})


def _chainhauler():
    F = build_chainhauler()
    return F, anims_chainhauler(F), dict(range={'hook': 5.6, 'haul': 5.6})


def _ventbow():
    F = build_ventbow()
    return F, anims_ventbow(F), dict(range={'aim': 7.0, 'ram': 2.1})


SHEETS = {
    'mob_enforcer': ('fig', _enforcer, (-70, -70, 150, 80)),
    'mob_slagshield': ('fig', _slagshield, (-80, -90, 170, 96)),
    'mob_chainhauler': ('fig', _chainhauler, (-70, -76, 260, 84)),
    'mob_ventbow': ('fig', _ventbow, (-70, -70, 150, 80)),
    'mob_ashwing': ('beast', _ashwing, (-40, -50, 80, 100)),
    'mob_ironboar': ('beast', _ironboar, (-70, -90, 140, 100)),
    'boss_hagen': ('fig', lambda: _hagen('a'), (-80, -110, 250, 120)),
    'boss_hagen_s': ('fig', lambda: _hagen('s'), (-80, -110, 250, 120)),
    'boss_hagen3': ('fig', lambda: _hagen('b'), (-80, -110, 250, 120)),
    'fx_c3': ('beast', _fxc3, (-40, -120, 80, 126)),
}
