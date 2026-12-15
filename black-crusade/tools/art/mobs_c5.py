# Chapter 5 "밀수로" enemies and the boss (B-MKT, the smugglers' market road under the bridge city).
#
#   mob_tagblade  B-MKT-N01 짐표 칼잡이     slate tag mask, stiff leather tally apron, short inward-curved blade
#   mob_sackhound B-MKT-N02 포대 들개       lean blindfolded hound in a rope harness hung with sacks
#   mob_netter    B-MKT-N03 밧줄 투망꾼     wiry, hunched river man: topknot, round weighted net, hook knife
#   mob_sealbow   B-MKT-N04 인장 쇠뇌수     one-eye stamped visor, purple-grey cloak, low angular crossbow
#   boss_warden   B-MKT-B01 밀매 감시관     2.15 m: barred visor, iron cargo-tag breastplate, cleaver on a chain
#   fx_c5         the thrown net (flying / on the floor / wrapped round the knight / cut), the side barrier,
#                 the seal bolt, the dropped ledger, scrape sparks, the aim line
#
# Humans are built on mobs_human.Fig (scaled humanoid rig, IK keys fF/fB/hF/hB/gB - see mobs_human.py);
# the hound on mobs_beast.QuadSkel/Beast.  Nothing in those modules is modified.
# Colours: patched indigo canopy cloth, pale cargo tags, rope, brown leather, dull brass, lead seals,
# muted wine.  No bright red/orange anywhere in the characters (reserved for attack warnings); the
# barrier's warning triangles are an attack warning and use the warning red on purpose.
import math
import mobs_human as mh
from mobs_human import (Fig, Q, stance, breathe, walk_cycle, hurt_pair, std_stagger, std_death, attack, T,
                        legs, arms, head_bare, M, C4, C5, _m)
import mobs_beast as mb
from mobs_beast import QuadSkel, Beast, tube, gait, merge, fxshape, leg_dirs, dust_puff
from rig import Character, Skeleton

PX_PER_M = 25.5


# ------------------------------------------------------------------ materials
def mats_smuggler():
    """the market road's smugglers: patched indigo canopy cloth, pale tags, rope, leather, brass, lead"""
    return {
        'indigo': M(['#131322', '#22233d', '#333759', '#484e75', '#646b90'], cut=C5),
        'indigod': M(['#0f0f1a', '#1b1c2f', '#292b45', '#3a3e5c'], cut=C4),
        'patch': M(['#1f1a16', '#3a3128', '#574a3a', '#76664f', '#958566'], cut=C5),
        'slate': M(['#15161b', '#292c34', '#40444e', '#5b6069', '#7a7f87', '#9a9ea3'],
                   cut=[0.22, 0.40, 0.58, 0.78, 0.96], spec=0.15, shine=6, amb=0.2),
        'tag': M(['#3b3327', '#675a43', '#938261', '#bbaa84', '#d2c39c'], cut=C5, amb=0.32),
        'leather': M(['#1a110c', '#331f16', '#4f3222', '#6c4730', '#885e40'], cut=C5),
        'leatherd': M(['#120c09', '#241711', '#38251a', '#4e3526'], cut=C4),
        'rope': M(['#2a2016', '#4b3b27', '#6d5b3d', '#8b7752', '#a8946a'], cut=C5),
        'brass': M(['#241a12', '#47351f', '#6f5531', '#987a47', '#b99c62'], cut=C5, spec=0.4, shine=8),
        'lead': M(['#17191f', '#2b2f38', '#444a55', '#626976', '#868c96'], cut=C5, spec=0.25, shine=7, amb=0.22),
        'iron': M(['#131216', '#26242a', '#3b383d', '#56514f', '#776f68', '#978d82'],
                  cut=[0.22, 0.40, 0.58, 0.78, 0.97], spec=0.3, shine=8, rim=0.3, amb=0.16),
        'blade': M(['#25262c', '#45474e', '#6b6d72', '#95979a', '#bcbcb8'], cut=[0.25, 0.45, 0.66, 0.9],
                   spec=0.5, shine=14, rim=0.3, amb=0.22),
        'skin': M(['#2e211c', '#523b31', '#7a5b4b', '#9b7864', '#b8957f'], cut=[0.22, 0.42, 0.66, 0.9],
                  amb=0.36, rim=0.15),
        'hair': M(['#0f0c0d', '#1d1718', '#2e2522', '#41352e'], cut=C4),
        'wine': M(['#1a0d12', '#30151f', '#46202a', '#5a2c33', '#6c3a3e'], cut=C5, amb=0.26),
        'river': M(['#141a20', '#25303a', '#384654', '#516170', '#6d7d8b'], cut=C5),
        'purple': M(['#15121a', '#28222e', '#3c3445', '#544a5e', '#6e6278', '#867a8e'],
                    cut=[0.22, 0.40, 0.58, 0.78, 0.95]),
        'linen': M(['#2a251f', '#4b443a', '#706757', '#958b78', '#b3aa95'], cut=C5, amb=0.26),
        'wood': M(['#1c140e', '#34271b', '#504029', '#6d573a', '#88704d'], cut=C5),
        'canvas': M(['#2b2820', '#4a463a', '#6d6855', '#8f8a72', '#aaa48a'], cut=C5, amb=0.28),
        'lamp': M(['#38342a', '#5f5a46', '#8a8466', '#aaa384'], cut=C4, amb=0.5),
        'paper': M(['#4a4436', '#7a705a', '#a89c80', '#cfc4a6'], cut=C4, amb=0.3),
        'spark': M(['#d8d2b0', '#f4f0d8'], cut=[0.5], amb=0.9),
        'smoke': M(['#3c3a44', '#5a5762', '#7a7782'], cut=[0.45, 0.75], amb=0.6),
        'dark': M(['#0b0910', '#0b0910'], cut=[2]),
        'eye': M(['#a9b9b6', '#a9b9b6'], cut=[2]),
        'white': M(['#8c8880', '#bab5aa', '#dedad0', '#f2efe6'], cut=C4, amb=0.45),
        'warn': M(['#7a1d14', '#b8321e', '#e0482a', '#f07050'], cut=C4, amb=0.7),
    }


# ------------------------------------------------------------------ small shared pieces
def cargo_tag(F, bone, z, x, y, w=1.8, h=2.4, rot=0.0, string=True, mat='tag', group=None, dim=0.0):
    """pale cargo tag (cut corners, punched hole) hanging on a string"""
    Pl = F.poly; A = F.cap
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    kw = dict(group=group) if group else {}

    def r(px, py):
        return (x + px * c - py * s, y + px * s + py * c)
    if string:
        A(bone, 'rope', z - 0.05, r(0, -1.4), r(0, 0.2), 0.22, line=False, flat_shade=1, dim=dim, **kw)
    k = min(w, h) * 0.28
    Pl(bone, mat, z, [r(-w / 2 + k, 0), r(w / 2 - k, 0), r(w / 2, k), r(w / 2, h), r(-w / 2, h), r(-w / 2, k)],
       bevel=0.5, dim=dim, **kw)
    F.ell(bone, 'dark', z + 0.05, r(0, k * 0.9), 0.22, 0.22, line=False, dim=dim, **kw)
    A(bone, 'leatherd', z + 0.06, r(-w * 0.28, h * 0.62), r(w * 0.22, h * 0.62), 0.16, line=False, flat_shade=1,
      dim=dim, **kw)


def rope_coil(F, bone, z, cx, cy, rx, ry, turns=3, dim=0.0, group=None):
    kw = dict(group=group) if group else {}
    F.ell(bone, 'rope', z, (cx, cy), rx, ry, dim=dim, **kw)
    for k in range(turns):
        f = 0.75 - 0.22 * k
        F.ell(bone, 'rope', z + 0.1 + 0.05 * k, (cx, cy), rx * f, ry * f, dim=dim, line=True, **kw)
    F.ell(bone, 'dark', z + 0.3, (cx, cy), rx * 0.18, ry * 0.18, line=False, dim=dim, **kw)


# ================================================================== B-MKT-N01 짐표 칼잡이 (tag blade)
def build_tagblade():
    F = Fig(mats_smuggler(), sx=1.0, sy=0.965,
            cape=[(-1.2, -37.4), (-4.2, -35.4), (-6.8, -33.0), (-8.8, -30.6)])
    A = F.cap; E = F.ell; Pl = F.poly
    W = F.W
    F.bone('ledger', 'handB', (-0.9, -19.8))
    # ---- muted wine scarf tails (cape chain), far layer
    for k, (w0, w1) in enumerate(((1.5, 1.3), (1.3, 1.0), (1.0, 0.7))):
        c = 'cape%d' % k
        p0 = [(-1.2, -37.4), (-4.2, -35.4), (-6.8, -33.0)][k]
        p1 = [(-4.2, -35.4), (-6.8, -33.0), (-8.8, -30.6)][k]
        A(c, 'wine', 0.8, p0, p1, w0, w1, group='cape', dim=0.1)
    Pl('cape2', 'wine', 0.85, [(-7.2, -33.6), (-9.8, -31.4), (-9.2, -29.0), (-8.4, -30.6), (-7.6, -29.4), (-6.4, -32.4)],
       bevel=0.8, group='cape', dim=0.1)
    # ---- legs: dark indigo trousers, rope-wrapped shins, boots; far arm
    legs(F, 'indigod', 'indigod', 'leather', wrap='rope', rth=(2.7, 2.2), rsh=(2.2, 1.85), big_boot=1.05)
    arms(F, 'indigo', 'indigo', 'leather', bracer='leather', near=False, rup=(2.0, 1.8), rfo=(1.8, 1.6))
    # ---- torso: patched indigo jacket, leather cross strap
    Pl('torso', 'indigo', 19, [(-5.0, -37.2), (2.0, -37.6), (4.6, -34.6), (5.0, -29.6), (4.2, -23.6),
                               (-4.4, -23.6), (-5.6, -29.0), (-5.8, -34.0)], bevel=2.8)
    Pl('torso', 'patch', 19.3, [(-4.6, -31.0), (-1.4, -31.4), (-1.2, -27.6), (-4.4, -27.4)], bevel=0.8)
    A('torso', 'linen', 19.4, (-4.4, -31.2), (-1.6, -31.4), 0.18, line=False, flat_shade=3)
    A('torso', 'leather', 20.2, (-3.4, -37.4), (3.8, -24.6), 0.75, line=False)
    E('torso', 'brass', 20.4, (1.0, -31.0), 0.55, 0.55, line=False)
    # belt with the big waist tag (he taps it with the blade before the double cut)
    Pl('pelvis', 'indigod', 18.5, [(-4.4, -25.0), (3.8, -25.0), (4.4, -17.6), (-4.6, -17.6)], bevel=1.6)
    Pl('pelvis', 'leather', 21, [(-4.6, -25.4), (4.6, -25.4), (4.8, -23.2), (-4.7, -23.2)], bevel=1.0)
    E('pelvis', 'brass', 21.4, (3.2, -24.3), 0.9, 0.85, line=False)
    # ---- stiff leather tally apron (front panel), hung with tags
    Pl('tabard', 'leatherd', 27, [(-1.0, -23.6), (5.0, -23.6), (5.8, -12.8), (-0.4, -12.6)], bevel=1.4)
    A('tabard', 'leather', 27.2, (-0.6, -21.4), (5.4, -21.2), 0.3, line=False, flat_shade=3)
    for k, (x, y, rot) in enumerate(((0.6, -18.8, -6), (2.6, -18.4, 4), (4.4, -18.9, -3))):
        cargo_tag(F, 'tabard', 27.6 + 0.05 * k, x, y, w=1.6, h=2.1, rot=rot, string=False)
    for x in (0.4, 2.2, 4.0, 5.4):
        A('tabard', 'tag', 27.5, (x, -13.0), (x + 0.3, -11.2), 0.45, line=False)
    cargo_tag(F, 'pelvis', 28.5, 4.7, -22.9, w=2.2, h=2.8, rot=-10, group='waisttag')
    # ---- head: bare, headband, slate tag mask hanging before the face
    head_bare(F, hair='hair', z=33)
    Pl('head', 'indigod', 33.8, [(-4.2, -45.6), (1.0, -46.9), (3.8, -45.9), (4.0, -44.1), (0.4, -44.6), (-3.8, -43.5)],
       bevel=1.0)
    Pl('head', 'indigod', 33.7, [(-4.4, -44.4), (-6.6, -42.8), (-6.2, -41.4), (-4.0, -42.6)], bevel=0.8)   # knot tails
    A('head', 'rope', 34.6, (2.6, -45.0), (3.4, -43.6), 0.2, line=False, flat_shade=1)
    Pl('head', 'slate', 35, [(2.0, -44.0), (5.3, -43.4), (5.5, -38.2), (2.2, -37.8)], bevel=0.8)        # tag mask
    E('head', 'dark', 35.2, (3.8, -43.0), 0.3, 0.3, line=False)
    A('head', 'tag', 35.3, (2.8, -40.0), (4.8, -40.2), 0.25, line=False, flat_shade=2)                   # tally mark
    A('head', 'tag', 35.3, (3.0, -39.0), (4.2, -39.1), 0.2, line=False, flat_shade=2)
    E('head', 'eye', 35.4, (4.4, -42.0), 0.42, 0.36, line=False)
    # scarf wrap round the neck (front)
    Pl('torso', 'wine', 36, [(-3.0, -38.6), (2.2, -38.8), (3.0, -36.8), (1.4, -35.6), (-2.8, -36.0)], bevel=1.0)
    A('torso', 'wine', 36.2, (-2.6, -37.4), (2.4, -37.4), 0.3, line=False, flat_shade=0)
    # ---- near arm
    arms(F, 'indigo', 'indigo', 'leather', bracer='leather', far=False, rup=(2.0, 1.8), rfo=(1.8, 1.6))
    E('armF', 'patch', 40.6, (0.9, -33.8), 2.6, 2.2)
    # ---- short inward-curved cutting sword (edge on the inside of the curve, facing up when held forward)
    A('weapon', 'leather', 41.5, W(-2.2, 0), W(2.2, 0), 0.8, raw=True, group='weapon', line=False)
    E('weapon', 'brass', 41.6, W(-2.8, 0), 0.95, 0.95, raw=True, group='weapon')
    A('weapon', 'iron', 42.4, W(2.6, -2.2), W(2.6, 2.4), 0.6, raw=True, group='weapon')
    Pl('weapon', 'blade', 42.2, [W(3.0, -0.9), W(8.0, -1.4), W(12.6, -2.4), W(16.4, -4.2), W(18.6, -5.6),
                                 W(17.6, -3.2), W(14.6, -0.6), W(10.0, 1.4), W(5.0, 1.6), W(3.0, 1.2)],
       raw=True, bevel=1.1, group='weapon')
    A('weapon', 'iron', 42.3, W(4.4, 0.4), W(13.6, -1.0), 0.25, raw=True, group='weapon', line=False, flat_shade=1)
    F.tip = ('weapon', W(18.6, -5.6), W(3.0, 0))
    # ---- the pocket ledger (far hand; shown only in the 'ledger' opening)
    Pl('ledger', 'leatherd', 9.6, [(-2.6, -22.2), (1.4, -22.4), (1.6, -18.0), (-2.4, -17.8)], bevel=0.7, group='book')
    Pl('ledger', 'paper', 9.7, [(-2.2, -21.8), (1.0, -21.9), (1.1, -18.5), (-2.0, -18.4)], bevel=0.4, group='book')
    for yy in (-21.0, -20.1, -19.2):
        A('ledger', 'leatherd', 9.8, (-1.6, yy), (0.6, yy), 0.15, line=False, flat_shade=1, group='book')
    return F


def anims_tagblade(F):
    nb = ('book',)
    g = stance(6.5, -5.5, 1.4, torso=6, head=-4, hF=(9.0, -22.5), weapon_=-28, armB=14, foreB=-30, hide=nb)
    A = {}
    A['idle'] = breathe(g)
    wb = Q(g, hF=(8.0, -22.0), weapon_=-6, torso=7, fF=None, fB=None)
    A['walk'] = walk_cycle(wb, step=12, ticks=6, arm=lambda i, ph: dict(
        armB=4 - 18 * math.cos(math.pi * i / 4), foreB=-24,
        hF=(8.0 + 1.0 * math.cos(math.pi * i / 4), -22.0 + 0.4 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-3, -1))
    A['stagger'] = std_stagger(g, kneel_hand=(10.0, -12.0), kneel_w=74, reel_w=-70, drop_w=50, extra=dict(hide=nb))
    A['death'] = std_death(g, w_fall=20, w_lie=4, w_knee=95, w_reel=-80, extra=dict(hide=nb))
    # 짐표 두 획 (W 0.65 / two cuts 0.28 s apart / R 0.65): the blade tip taps the waist tag twice, the arm
    # draws back flat, then two waist-high horizontal cuts with a quick re-chamber between them
    tap0 = Q(g, hF=(6.0, -21.0), weapon_=104, torso=2, head=8, root=(0, 1.6))
    tap1 = Q(tap0, hF=(6.4, -22.6), weapon_=96, head=6)
    w3 = Q(g, fF=(8.0, 0), fB=(-7.0, 0), root=(-1, 2.2), torso=-8, head=-2, hF=(-6.0, -24.0), weapon_=178,
           armB=40, foreB=-60)
    a0 = Q(g, fF=(10.5, 0), fB=(-6.0, 0.4, 20), root=(2, 2.2), torso=12, head=-8, hF=(13.0, -24.5), weapon_=-6,
           armB=-30, foreB=-20)
    a1 = Q(a0, root=(2.5, 2.5), torso=15, hF=(11.5, -23.5), weapon_=14, scale={'weapon': (0.7, 1.0)}, armB=-40)
    mid = Q(g, fF=(10.5, 0), fB=(-6.0, 0.4, 20), root=(2.5, 2.0), torso=-2, head=-4, hF=(1.0, -31.0),
            weapon_=-168, armB=-20, foreB=-30)
    b0 = Q(g, fF=(12.5, 0), fB=(-5.0, 0.4, 24), root=(4, 2.0), torso=14, head=-8, hF=(15.0, -26.0), weapon_=-10,
           armB=-30, foreB=-20)
    b1 = Q(b0, root=(4.5, 2.4), torso=18, hF=(13.0, -24.0), weapon_=16, scale={'weapon': (0.7, 1.0)}, armB=-44)
    r0 = Q(b1, scale=None, torso=20, head=4, hF=(12.0, -18.0), weapon_=56, armB=-44, foreB=-10, root=(4, 3.2))
    r1 = Q(g, torso=12, root=(2, 2.0), hF=(10.5, -20.0), weapon_=20)
    tg = attack(T(0.65), 26, T(0.65), [(8, tap0), (6, tap1), (8, tap0), (6, tap1), (11, w3)],
                [(5, a0), (4, a1), (8, mid), (5, b0), (4, b1)], [(22, r0), (17, r1)], vel=(0.3, 0))
    tg['hits'] = [(5, 7), (8, 10)]
    tg['hit'] = (5, 7)
    A['tags'] = tg
    # 절단 찌르기 (W 0.8 / A 0.15 / R 0.9): the curved blade turned over (spine down), point fixed, long
    # stepping thrust
    t0 = Q(g, fF=(12.0, 0), fB=(-9.0, 0), root=(0, 4.0), torso=4, head=-6, hF=(-1.5, -24.0), weapon_=-2,
           armB=-60, foreB=-10, scale={'weapon': (1.0, -1.0)})
    t1 = Q(t0, root=(-0.5, 4.5), torso=3, hF=(-3.4, -24.4))
    ta = Q(t0, fF=(13.5, 0), fB=(-10.0, 0.3, 25), root=(3, 4.2), torso=14, head=-10, hF=(12.5, -26.0), weapon_=-4,
           armB=35, foreB=-20)
    tb = Q(ta, root=(4.5, 4.6), torso=18, hF=(16.0, -26.0), weapon_=-3, armB=45)
    tr0 = Q(tb, torso=22, head=0, hF=(14.5, -23.5), weapon_=24, root=(4, 4.4), armB=50, foreB=-5, scale=None)
    tr1 = Q(g, fF=(10.5, 0), fB=(-7.0, 0), torso=14, root=(2, 3.0), hF=(9.5, -22.0), weapon_=4)
    A['thrust'] = attack(T(0.8), T(0.15), T(0.9), [(16, t0), (32, t1)], [(4, ta), (5, tb)],
                         [(30, tr0), (24, tr1)], vel=(0.6, 0))
    # ledger: both cuts missed -> lowers the blade and checks his pocket ledger (0.8 s opening)
    lg = Q(g, hide=(), hF=(7.0, -15.0), weapon_=78, hB=(5.0, -27.0), armB=None, foreB=None, torso=10, head=18,
           root=(0, 1.8), z={'book': 32, 'armB': 30, 'foreB': 30, 'handB': 30})
    A['ledger'] = dict(loop=False, frames=[
        (8, Q(lg, head=10, hB=(1.0, -23.0))),
        (20, lg),
        (14, Q(lg, head=22, root=(0, 2.0))),
        (6, Q(g, torso=8, hF=(8.5, -21.0), weapon_=0)),
    ])
    A['backstep'] = dict(loop=False, frames=[
        (4, Q(g, root=(0, 3.4), torso=10, fF=(6, 0), fB=(-6, 0))),
        (8, Q(g, root=(-1, -2.5), torso=0, fF=(4.0, 3.5, -10), fB=(-8.0, 4.5, 10), weapon_=-50)),
        (6, Q(g, root=(0, 3.0), torso=9, fF=(6, 0), fB=(-7, 0))),
    ], vel=(-1.6, 0))
    return A


# ================================================================== B-MKT-N03 밧줄 투망꾼 (netter)
NET_HIDE = ('neto', 'netb', 'ropeout', 'knifebelt')


def net_disc(F, bone, z, cx, cy, rx, ry, group, rot=0.0, weights=10, dim=0.0, segs=16):
    """open round net seen at an angle (see-through): rope rim of short segments, mesh cords, lead
    weights on the rim (raw px)"""
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def P(u, v):
        return (cx + u * cr - v * sr, cy + u * sr + v * cr)
    rim = [P(rx * math.cos(2 * math.pi * k / segs), ry * math.sin(2 * math.pi * k / segs)) for k in range(segs)]
    for k in range(segs):
        F.cap(bone, 'rope', z, rim[k], rim[(k + 1) % segs], 0.34, raw=True, group=group, line=False, dim=dim)
    # cords: across the short axis and along the long axis
    for k in range(-2, 3):
        u = rx * 0.34 * k
        h = ry * math.sqrt(max(0.0, 1 - (u / rx) ** 2))
        F.cap(bone, 'rope', z - 0.1, P(u, -h), P(u, h), 0.2, raw=True, group=group, line=False, flat_shade=1, dim=dim)
    for k in range(-3, 4):
        v = ry * 0.27 * k
        w = rx * math.sqrt(max(0.0, 1 - (v / ry) ** 2))
        F.cap(bone, 'rope', z - 0.1, P(-w, v), P(w, v), 0.2, raw=True, group=group, line=False, flat_shade=1, dim=dim)
    for k in range(weights):
        a = 2 * math.pi * (k + 0.5) / weights
        F.ell(bone, 'lead', z + 0.2, P(rx * math.cos(a), ry * math.sin(a)), 0.8, 0.8, raw=True, group=group, dim=dim)


def build_netter():
    F = Fig(mats_smuggler(), sx=0.95, sy=0.94)
    A = F.cap; E = F.ell; Pl = F.poly
    W = F.W
    # ---- net bundle slung on the back (behind the far arm)
    E('back', 'rope', 4.0, (-6.0, -31.0), 3.6, 4.6, rot=-14, group='netback')
    for k in range(4):
        A('back', 'rope', 4.2, (-8.6 + 1.4 * k, -34.6 + 0.4 * k), (-6.6 + 1.2 * k, -27.0), 0.22, line=False,
          flat_shade=1, group='netback')
    for (x, y) in ((-8.4, -27.6), (-6.4, -26.4), (-4.4, -27.2), (-9.4, -30.8)):
        E('back', 'lead', 4.4, (x, y), 0.8, 0.8, group='netback')
    # ---- legs: rolled river trousers, bare shins, sandals; far arm (wiry, bare forearm)
    for side, z, dim in (('B', 10, mh.FAR), ('F', 24, 0.0)):
        hx = 0.9 if side == 'F' else -1.4
        kx = 1.2 if side == 'F' else -1.3
        ax = 0.9 if side == 'F' else -1.6
        A('leg' + side, 'river', z, (hx, -21.5), (kx, -12.4), 2.6, 2.2, dim=dim)
        A('shin' + side, 'river', z + 0.2, (kx - 0.2, -12.6), (kx + 0.2, -10.2), 2.4, 2.2, dim=dim)     # rolled cuff
        A('shin' + side, 'skin', z, (kx, -11.0), (ax, -3.0), 1.7, 1.4, dim=dim)
        A('shin' + side, 'rope', z + 0.3, (kx - 1.4, -6.4), (kx + 1.6, -5.8), 0.4, dim=dim, line=False, flat_shade=1)
        Pl('foot' + side, 'skin', z + 0.3, [(ax - 2.0, -2.8), (ax + 1.2, -3.0), (ax + 3.8, -1.2), (ax + 4.0, 0),
                                            (ax - 2.2, 0)], bevel=1.0, dim=dim)
        Pl('foot' + side, 'leather', z + 0.4, [(ax - 2.4, -0.9), (ax + 4.2, -0.9), (ax + 4.2, 0.0), (ax - 2.4, 0.0)],
           bevel=0.4, dim=dim)
        A('foot' + side, 'leather', z + 0.5, (ax - 0.6, -2.6), (ax + 1.8, -0.8), 0.32, dim=dim, line=False)
    arms(F, 'river', 'skin', 'skin', near=False, rup=(1.8, 1.5), rfo=(1.5, 1.3))
    A('foreB', 'rope', 8.4, (-1.4, -24.6), (-1.0, -21.8), 1.7, dim=mh.FAR, line=False)     # rope-wrapped wrist
    # ---- torso: patched blue-grey river jacket, hunched
    Pl('torso', 'river', 19, [(-5.4, -36.6), (1.6, -37.0), (4.2, -34.2), (4.6, -29.6), (3.8, -23.8),
                              (-4.2, -23.8), (-5.4, -29.0), (-6.0, -33.4)], bevel=2.6)
    Pl('torso', 'patch', 19.3, [(0.6, -33.6), (3.6, -33.2), (3.8, -29.8), (0.8, -30.0)], bevel=0.7)
    Pl('torso', 'indigo', 19.3, [(-5.0, -29.0), (-2.2, -29.4), (-2.0, -25.8), (-4.8, -25.6)], bevel=0.7)
    A('torso', 'linen', 19.4, (0.8, -33.4), (3.4, -33.0), 0.16, line=False, flat_shade=3)
    A('torso', 'rope', 20.2, (-4.6, -36.6), (3.6, -26.0), 0.6, line=False)         # net sling across the chest
    Pl('pelvis', 'river', 18.5, [(-4.2, -25.0), (3.6, -25.0), (4.2, -18.0), (-4.4, -18.0)], bevel=1.6)
    # belt: rope wraps, spool of line at the back hip, knife sheath at the front
    for k in range(3):
        A('pelvis', 'rope', 21 + 0.05 * k, (-4.6, -25.2 + 0.8 * k), (4.6, -25.0 + 0.8 * k), 0.42, line=False)
    Pl('pelvis', 'wood', 21.3, [(-6.4, -26.4), (-3.4, -26.4), (-3.4, -18.6), (-6.4, -18.6)], bevel=0.6)
    rope_coil(F, 'pelvis', 21.5, -4.9, -22.5, 1.3, 3.3, turns=2)
    Pl('pelvis', 'leather', 21.4, [(1.8, -24.2), (4.0, -24.4), (4.6, -18.6), (2.6, -18.4)], bevel=0.6)        # sheath
    A('pelvis', 'wood', 21.6, (2.8, -24.0), (3.0, -27.4), 0.55, group='knifebelt')
    # front cloth flap
    Pl('tabard', 'river', 27, [(-1.4, -23.2), (4.0, -23.2), (4.4, -16.8), (2.6, -15.2), (1.0, -16.6), (-1.6, -16.2)],
       bevel=1.6)
    # ---- head: weathered, topknot, cloth headband
    head_bare(F, hair='hair', beard='hair', z=33)
    E('head', 'hair', 33.9, (-1.6, -47.4), 1.6, 1.4)                    # topknot
    A('head', 'rope', 34.0, (-1.4, -46.4), (-0.6, -45.8), 0.3, line=False)
    Pl('head', 'river', 34.2, [(-4.0, -45.2), (1.2, -46.4), (4.0, -45.4), (4.1, -44.0), (0.6, -44.4), (-3.8, -43.4)],
       bevel=1.0)
    Pl('head', 'river', 34.1, [(-4.2, -44.4), (-6.2, -42.4), (-5.6, -41.2), (-3.8, -42.8)], bevel=0.7)
    # ---- near arm (wiry, rope-wrapped forearm)
    arms(F, 'river', 'skin', 'skin', far=False, rup=(1.8, 1.5), rfo=(1.5, 1.3))
    A('foreF', 'rope', 40.6, (1.7, -24.8), (2.0, -21.8), 1.75, line=False)
    E('armF', 'patch', 40.6, (0.9, -33.6), 2.3, 2.0)
    # ---- hook knife (near hand)
    A('weapon', 'wood', 41.5, W(-2.0, 0), W(2.0, 0), 0.75, raw=True, group='knife', line=False)
    A('weapon', 'rope', 41.6, W(-1.2, 0), W(1.0, 0), 0.82, raw=True, group='knife', line=False, flat_shade=1)
    Pl('weapon', 'blade', 42.2, [W(2.2, -0.9), W(7.0, -1.2), W(9.4, -0.4), W(10.6, 1.4), W(9.6, 2.8), W(9.0, 1.4),
                                 W(7.6, 0.6), W(2.2, 0.9)], raw=True, bevel=0.8, group='knife')
    F.tip = ('weapon', W(10.6, 1.4), W(2.2, 0))
    # ---- the net in the throwing hand: bundled (gathered) and opened (spinning over the head)
    E('weapon', 'rope', 41.0, W(1.0, 3.0), 2.6, 3.8, raw=True, group='netb')
    for k in range(3):
        A('weapon', 'rope', 41.1, W(-0.6 + 1.2 * k, 0.4), W(-0.8 + 1.4 * k, 6.4), 0.22, raw=True, group='netb',
          line=False, flat_shade=1)
    for (x, y) in ((-1.0, 6.6), (1.4, 7.0), (3.0, 6.0)):
        E('weapon', 'lead', 41.2, W(x, y), 0.8, 0.8, raw=True, group='netb')
    # (authored across the bone: with the arm raised straight up the disc lies flat over the head)
    net_disc(F, 'weapon', 46.0, F.W(6.5, 0)[0], F.W(6.5, 0)[1], 3.2, 13.0, 'neto', weights=10)
    A('weapon', 'rope', 45.9, W(0.5, 0), W(6.0, 0), 0.3, raw=True, group='neto', line=False)
    # thrown: the line runs from the hand out toward the net
    A('weapon', 'rope', 41.2, W(0.5, 0), W(24.0, 0), 0.28, raw=True, group='ropeout', line=False)
    return F


def anims_netter(F, net=True):
    base_hide = NET_HIDE if net else NET_HIDE + ('netback',)
    g = stance(5.6, -6.0, 2.2, torso=16, head=-14, hF=(8.0, -20.0), weapon_=-14, armB=10, foreB=-40,
               hide=base_hide)
    A = {}
    A['idle'] = breathe(g, amp=0.7)
    wb = Q(g, fF=None, fB=None, hF=(7.5, -20.0), weapon_=4, torso=18)
    A['walk'] = walk_cycle(wb, step=11, ticks=6, arm=lambda i, ph: dict(
        armB=6 - 18 * math.cos(math.pi * i / 4), foreB=-40,
        hF=(7.5 + 1.0 * math.cos(math.pi * i / 4), -20.0 + 0.4 * abs(math.sin(math.pi * i / 4)))))
    if not net:
        return {'idle2': A['idle'], 'walk2': A['walk']}
    A['hurt'] = hurt_pair(g, hand=(-3, -1))
    A['stagger'] = std_stagger(g, kneel_hand=(9.0, -12.0), kneel_w=74, reel_w=-60, drop_w=50,
                               extra=dict(hide=base_hide))
    A['death'] = std_death(g, w_fall=20, w_lie=4, w_knee=95, w_reel=-80, extra=dict(hide=base_hide))
    # 투망 덮기 (W 1.0 / A 0.15 / R 1.3): reaches back for the net, swings it round over his head once
    # (the landing ring shows meanwhile), casts it flat and far; keeps the line in hand
    th = ('neto', 'ropeout', 'knife', 'netback')
    grab = Q(g, hide=('neto', 'netb', 'ropeout'), hF=(-3.0, -36.0), weapon_=-120, torso=4, head=-6,
             fF=(6.5, 0), fB=(-6.5, 0), root=(0, 1.4), z={'armF': -30, 'foreF': -30, 'handF': -30})
    hold = Q(g, hide=('neto', 'ropeout', 'knife', 'netback'), hF=(4.0, -30.0), weapon_=-70, torso=6, head=-4,
             fF=(6.5, 0), fB=(-6.5, 0), root=(0, 1.4))
    spin = []
    for k in range(4):
        a = math.radians(90 * k)
        spin.append(Q(g, hide=('netb', 'ropeout', 'knife', 'netback'), hF=(1.0 + 3.2 * math.cos(a), -45.0 + 1.2 * math.sin(a)),
                      weapon_=-90 + 8 * math.sin(a), torso=2 - 2 * math.cos(a), head=-10, hB=(-1.0, -26.0),
                      fF=(7.0, 0), fB=(-7.0, 0), root=(0, 1.2), armB=None, foreB=None,
                      scale={'weapon': (1.0, 1.0 + 0.2 * math.cos(a))}))
    rel0 = Q(g, hide=('netb', 'neto', 'knife', 'netback'), hF=(13.0, -32.0), weapon_=-28, torso=18, head=-10,
             fF=(10.0, 0), fB=(-6.0, 0.4, 22), root=(2.0, 2.2), hB=(-2.0, -24.0), armB=None, foreB=None)
    rel1 = Q(rel0, hide=('netb', 'neto', 'knife', 'netback'), hF=(14.0, -27.0), weapon_=-6, torso=20)
    keep = Q(g, hide=('netb', 'neto', 'knife', 'netback'), hF=(10.0, -24.0), weapon_=10, torso=14, head=-8,
             fF=(8.0, 0), fB=(-6.0, 0), root=(1.0, 2.4), hB=(3.0, -23.0), armB=None, foreB=None)
    A['throw'] = attack(T(1.0), T(0.15), T(1.3), [(10, grab), (10, hold), (10, spin[0]), (10, spin[1]), (10, spin[2]), (10, spin[3])],
                        [(4, rel0), (5, rel1)], [(40, keep), (38, Q(keep, hF=(9.0, -23.0), root=(0.5, 2.2)))],
                        box=False, tips=False)
    # 회수 haul (loop): the net lies on the floor; hand over hand on the line, hands tied up
    hl = []
    for k in range(4):
        u = k / 4.0
        hl.append((8, Q(g, hide=('netb', 'neto', 'knife', 'netback'), torso=22, head=-12, root=(-0.5, 3.0),
                        fF=(8.0, 0), fB=(-7.0, 0), hF=(9.0 - 6.0 * u, -24.0 + 2.0 * u), weapon_=8,
                        hB=(3.0 + 6.0 * ((u + 0.5) % 1.0), -23.0), armB=None, foreB=None)))
    A['haul'] = dict(loop=True, frames=hl)
    # 매듭칼 (W 0.65 / A 0.15 / R 0.65): the empty hand yanks the line, the body twists half round,
    # a short diagonal cut with the hook knife
    k0 = Q(g, hide=base_hide, hB=(-6.0, -24.0), armB=None, foreB=None, hF=(-2.0, -34.0), weapon_=-140,
           torso=-6, head=-6, fF=(7.0, 0), fB=(-6.5, 0), root=(-1.0, 1.8))
    k1 = Q(k0, hB=(-8.0, -23.0), hF=(-4.0, -35.0), weapon_=-150, torso=-10, root=(-1.6, 2.2))
    ka = Q(g, hide=base_hide, hB=(-4.0, -24.0), armB=None, foreB=None, hF=(12.0, -24.0), weapon_=30, torso=18,
           head=-10, fF=(10.0, 0), fB=(-6.0, 0.4, 20), root=(2.0, 2.6))
    kb = Q(ka, hF=(11.0, -17.0), weapon_=62, torso=22, root=(2.5, 3.2))
    kr = Q(kb, hF=(9.0, -16.0), weapon_=60, torso=20, head=-4, root=(2.0, 3.4))
    A['knife'] = attack(T(0.65), T(0.15), T(0.65), [(16, k0), (23, k1)], [(4, ka), (5, kb)],
                        [(22, kr), (17, Q(g, torso=16, root=(1.0, 2.4)))], vel=(0.3, 0))
    A['backstep'] = dict(loop=False, frames=[
        (4, Q(g, root=(0, 4.0), torso=18, fF=(6, 0), fB=(-6, 0))),
        (8, Q(g, root=(-1, -1.5), torso=10, fF=(4.0, 3.5, -10), fB=(-8.0, 4.5, 10), weapon_=-40)),
        (6, Q(g, root=(0, 3.6), torso=18, fF=(6, 0), fB=(-7, 0))),
    ], vel=(-1.6, 0))
    A.update(anims_netter(F, net=False))
    return A


# ================================================================== B-MKT-N04 인장 쇠뇌수 (seal crossbow)
def build_sealbow():
    F = Fig(mats_smuggler(), sx=1.0, sy=0.95,
            cape=[(-2.2, -37.0), (-4.2, -28.6), (-5.6, -19.8), (-6.4, -11.4)])
    A = F.cap; E = F.ell; Pl = F.poly
    W = F.W
    cd = 0.12
    # ---- purple-grey cloak: far layer (behind) + near layer over the back half
    for z, dim in ((0.6, cd), (22.0, 0.0)):
        Pl('cape0', 'purple', z, [(-6.0, -38.2), (0.6, -38.6), (0.2, -28.2), (-7.0, -28.2)], bevel=2.0, group='cape', dim=dim)
        Pl('cape1', 'purple', z, [(-7.4, -29.0), (0.2, -29.0), (-0.2, -19.4), (-8.4, -19.4)], bevel=2.0, group='cape', dim=dim)
        pts = [(-8.8, -20.2), (-0.4, -20.2)]
        for k in range(8):
            x = -0.4 - 8.8 * k / 7
            pts.append((x, (-11.8 if k % 2 == 0 else -14.0) + (0.5 if dim else 0)))
        Pl('cape2', 'purple', z, pts, bevel=2.0, group='cape', dim=dim)
        A('cape1', 'wine', z + 0.2, (-7.6, -20.4), (-0.6, -20.6), 0.45, group='cape', dim=dim, line=False)
    # ---- legs, far arm
    legs(F, 'indigod', 'leather', 'leather', cuff='rope', rth=(2.7, 2.2), rsh=(2.2, 1.9))
    arms(F, 'purple', 'leather', 'leather', bracer='leather', near=False, rup=(2.0, 1.8), rfo=(1.8, 1.6))
    # ---- torso: dark padded jerkin, bolt bandolier with lead seals
    Pl('torso', 'indigod', 19, [(-5.0, -37.0), (2.0, -37.4), (4.6, -34.4), (5.0, -29.6), (4.2, -23.6),
                                (-4.4, -23.6), (-5.6, -29.0), (-5.8, -33.8)], bevel=2.8)
    A('torso', 'leather', 20.2, (-4.0, -36.8), (4.2, -25.0), 0.8, line=False)
    for k in range(3):
        x0, y0 = -2.4 + 2.2 * k, -34.2 + 2.6 * k
        A('torso', 'wood', 20.4, (x0, y0), (x0 + 0.6, y0 - 3.2), 0.3, line=False)
        E('torso', 'lead', 20.6, (x0 + 0.7, y0 + 1.2), 0.9, 0.9)
    Pl('pelvis', 'indigod', 18.5, [(-4.4, -25.0), (3.8, -25.0), (4.4, -17.6), (-4.6, -17.6)], bevel=1.6)
    Pl('pelvis', 'leather', 21, [(-4.6, -25.4), (4.6, -25.4), (4.8, -23.2), (-4.7, -23.2)], bevel=1.0)
    E('pelvis', 'brass', 21.4, (3.2, -24.3), 0.9, 0.85, line=False)
    # bolt case at the back hip, oversized lead seals hanging from the bolts
    Pl('pelvis', 'leather', 21.2, [(-6.0, -26.2), (-3.0, -26.0), (-3.4, -16.4), (-6.2, -16.6)], bevel=0.8)
    for k, x in enumerate((-5.4, -4.6, -3.8)):
        A('pelvis', 'wood', 21.1, (x, -26.0), (x - 0.4, -29.4), 0.3, line=False)
        A('pelvis', 'rope', 21.3, (x - 0.2, -25.6), (x - 0.4 + 0.3 * k, -23.0), 0.16, line=False, flat_shade=1)
        E('pelvis', 'lead', 21.5, (x - 0.4 + 0.3 * k, -22.2 - 0.4 * k), 1.0, 1.0)
    Pl('tabard', 'indigod', 27, [(-1.4, -23.4), (4.4, -23.4), (5.0, -16.0), (3.6, -14.6), (2.2, -15.8), (0.8, -14.4),
                                 (-0.6, -15.6), (-1.8, -16.2)], bevel=2.0)
    # ---- head: topknot, one-eye stamped visor
    A('head', 'leather', 29, (0.3, -38.8), (0.5, -36.0), 2.3)
    E('head', 'skin', 33, (0.6, -42.4), 3.6, 4.1)
    Pl('head', 'hair', 33.5, [(-4.0, -46.2), (1.4, -47.4), (3.6, -46.0), (2.0, -45.0), (0.0, -44.4),
                              (-1.4, -41.4), (-2.8, -39.0), (-4.2, -39.8), (-4.6, -42.6)], bevel=1.5)
    E('head', 'hair', 33.6, (-1.8, -47.6), 1.7, 1.5)                    # topknot
    A('head', 'brass', 33.7, (-1.8, -46.6), (-1.0, -46.2), 0.32, line=False)
    Pl('head', 'lead', 34.2, [(0.6, -45.4), (4.8, -45.0), (5.2, -41.0), (4.4, -38.6), (0.8, -38.8)], bevel=1.2)
    E('head', 'dark', 34.4, (3.4, -42.4), 0.75, 0.65, line=False)       # the one eye hole
    E('head', 'eye', 34.5, (3.7, -42.4), 0.4, 0.38, line=False)
    E('head', 'iron', 34.4, (2.0, -40.0), 0.9, 0.9, line=True)          # stamped seal ring
    E('head', 'lead', 34.5, (2.0, -40.0), 0.45, 0.45, line=False)
    A('head', 'leather', 34.3, (0.4, -44.6), (-3.8, -42.2), 0.35, line=False)    # visor strap
    # mantle over the shoulders (front layer of the cloak)
    Pl('torso', 'purple', 36, [(-6.0, -38.6), (2.4, -38.8), (3.6, -36.4), (2.0, -33.4), (0.2, -34.6), (-1.6, -32.6),
                               (-3.6, -34.0), (-5.4, -32.4), (-6.6, -34.0)], bevel=1.8)
    # ---- near arm
    arms(F, 'purple', 'leather', 'leather', bracer='leather', far=False, rup=(2.0, 1.8), rfo=(1.8, 1.6))
    # ---- low angular crossbow (raw px from the near hand; stock along +x), lever and stirrup
    Pl('weapon', 'wood', 41.4, [W(-8.0, -0.8), W(10.0, -1.4), W(11.4, 0.4), W(-2.6, 1.2), W(-4.0, 3.2), W(-8.6, 2.6)],
       raw=True, bevel=1.0, group='weapon')
    A('weapon', 'iron', 41.6, W(-1.2, 1.0), W(0.4, 2.6), 0.4, raw=True, group='weapon', line=False)         # trigger
    Pl('weapon', 'iron', 41.8, [W(10.0, -0.8), W(12.0, -6.0), W(13.2, -5.6), W(11.8, -0.2), W(13.2, 5.0),
                                W(12.0, 5.4), W(10.0, 0.6)], raw=True, bevel=0.8, group='weapon')     # angular prod
    A('weapon', 'iron', 41.9, W(11.6, -1.4), W(14.0, -1.4), 0.7, raw=True, group='weapon')              # stirrup
    A('weapon', 'rope', 41.2, W(12.6, -5.8), W(3.0, -1.0), 0.26, raw=True, group='str_on', line=False, flat_shade=3)
    A('weapon', 'rope', 41.2, W(12.6, 5.2), W(3.0, -1.0), 0.26, raw=True, group='str_on', line=False, flat_shade=3)
    A('weapon', 'rope', 41.2, W(12.6, -5.8), W(12.6, 5.2), 0.26, raw=True, group='str_off', line=False, flat_shade=3)
    # bolt with its oversized lead seal
    A('weapon', 'wood', 42.2, W(3.0, -1.8), W(14.6, -1.8), 0.38, raw=True, group='bolt', line=False)
    Pl('weapon', 'iron', 42.3, [W(14.2, -2.6), W(16.4, -1.8), W(14.2, -1.0)], raw=True, group='bolt', bevel=0.6)
    A('weapon', 'rope', 42.25, W(9.0, -1.6), W(9.2, 1.4), 0.16, raw=True, group='bolt', line=False, flat_shade=1)
    E('weapon', 'lead', 42.4, W(9.2, 2.4), 1.3, 1.3, raw=True, group='seal')
    E('weapon', 'iron', 42.5, W(9.2, 2.4), 0.5, 0.5, raw=True, group='seal', line=False)
    F.muzzle = ('weapon', W(16.4, -1.8))
    F.tip = None
    return F


def anims_sealbow(F):
    g = stance(5.5, -5.5, 1.2, torso=5, head=-3, hF=(5.0, -20.0), weapon_=8, gB=6.5, hide=('str_off',))
    A = {}
    A['idle'] = breathe(g, amp=0.7)
    wb = Q(g, fF=None, fB=None, torso=6)
    A['walk'] = walk_cycle(wb, step=10, ticks=7, arm=lambda i, ph: dict(
        hF=(5.0 + 0.6 * math.cos(math.pi * i / 4), -20.0 + 0.5 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(9.0, -12.0), kneel_w=60, reel_w=-40, drop_w=50,
                               extra=dict(hide=('str_off',)))
    A['death'] = std_death(g, w_fall=30, w_lie=6, w_knee=60, w_reel=-40, extra=dict(hide=('str_off',)))
    # 인장 볼트 (W 0.95 / A 0.15 / R 0.65): crossbow levelled at the hip, 1.1 m high; the lead seal
    # rattles, the aim line locks, release
    up = Q(g, hF=(4.0, -26.0), weapon_=-4, gB=7.0, torso=4, head=2, root=(0, 1.6), fF=(7.0, 0), fB=(-6.5, 0))
    aim = Q(up, hF=(3.5, -27.0), weapon_=0, head=6, root=(0, 2.2), fF=(8.0, 0), fB=(-7.0, 0))
    rat = [Q(aim, scale={'seal': (1.0, 1.0)}, head=6), Q(aim, head=7, root=(0, 2.4)),
           Q(aim, head=6, root=(0, 2.2)), Q(aim, head=7, root=(0, 2.3))]
    rat[1]['seal!'] = 0
    rel = Q(aim, hide=('bolt', 'seal', 'str_on'), weapon_=-6, hF=(2.4, -27.6), torso=0, head=4, root=(-1.0, 2.0))
    rel2 = Q(rel, weapon_=-2, hF=(2.8, -27.2), torso=2, head=5)
    down = Q(g, hide=('bolt', 'seal', 'str_on'), hF=(5.0, -21.0), weapon_=14, torso=7, root=(0, 1.6))
    shot = attack(T(0.95), T(0.15), T(0.65), [(12, up), (14, rat[0]), (8, rat[1]), (12, rat[2]), (11, rat[3])],
                  [(4, rel), (5, rel2)], [(22, Q(rel2, weapon_=6, hF=(3.5, -24.0))), (17, down)],
                  shoot=5, box=False)
    for _, p in shot['frames'][:5]:
        p['hide'] = ('str_off',)
    A['aim'] = shot
    # 물러선 발차기 (W 0.7 / A 0.15 / R 1.0): crossbow folded to the chest, heel raised, a push kick while
    # stepping back
    fold = dict(hF=(3.0, -30.0), weapon_=-80, gB=4.0)
    k0 = Q(g, **fold, fF=(5.0, 0), fB=(-2.5, 0), root=(-0.5, 1.6), torso=-6, head=-2)
    k1 = Q(k0, fF=(3.5, 9.0, -30), fB=(-3.0, 0), root=(-1.5, 0.8), torso=-14, head=0)
    k2 = Q(k1, fF=(4.0, 11.5, -36), root=(-2.0, 0.6), torso=-16)
    ka = Q(k2, fF=(16.0, 10.0, 4), fB=(-4.0, 0), root=(-3.0, 1.0), torso=-20, head=4)
    kb = Q(ka, fF=(17.0, 8.5, 8), root=(-3.4, 1.2), torso=-22)
    kr0 = Q(g, **fold, fF=(13.0, 1.2, 10), fB=(-5.0, 0), root=(0.0, 3.0), torso=2, head=-2)
    kr1 = Q(g, fF=(9.0, 0), fB=(-6.0, 0), root=(0.0, 2.2), torso=6)
    A['kick'] = attack(T(0.7), T(0.15), T(1.0), [(14, k0), (16, k1), (12, k2)], [(4, ka), (5, kb)],
                       [(34, kr0), (26, kr1)], parts=['legF', 'shinF', 'footF'], tips=False, vel=(-0.4, 0))
    # forced reload (1 s): nose down, foot in the stirrup, both hands haul the string back
    rl = Q(g, hide=('bolt', 'seal', 'str_on'), hF=(6.0, -14.0), weapon_=96, gB=None, hB=(2.0, -28.0),
           armB=None, foreB=None, torso=16, head=14, root=(0, 4.0), fF=(8.0, 3.0, -20), fB=(-6.0, 0))
    rl2 = Q(rl, hide=('bolt', 'seal', 'str_off'), hB=(1.0, -22.0), root=(0, 4.6), torso=18)
    rl3 = Q(g, hide=('str_off',), hF=(5.0, -20.0), weapon_=40, gB=None, hB=(2.0, -20.0), armB=None, foreB=None,
            torso=10, head=6, root=(0, 2.2))
    A['reload'] = dict(loop=False, frames=[(12, rl), (16, rl2), (8, Q(rl2, hB=(0.0, -21.0))), (12, rl3),
                                           (12, Q(g, torso=6))])
    return A


# ================================================================== B-MKT-N02 포대 들개 (sack hound)
# A leaner, smaller cousin of mobs_beast's hound (same bone names, joints scaled by SH), blindfolded with
# a strip of canvas, a rope harness hung with two sacks, loose sack straps.
SH = 0.8
SACK_LEGS = {k: [(x * SH, y * SH) for (x, y) in v] for k, v in mb.HOUND_LEGS.items()}
SACK_TAIL = [(x * SH, y * SH) for (x, y) in mb.HOUND_TAIL]


def mats_sackhound():
    m = mb.mats_remnant()
    m['fur'] = mb.M(['#151314', '#262224', '#3a3434', '#504846', '#685e58', '#80746a'],
                    cut=[0.24, 0.42, 0.58, 0.75, 0.93], rim=0.22, amb=0.26)
    m['furd'] = mb.M(['#100e10', '#1e1a1c', '#2d2829', '#3f3837', '#544b48'], cut=[0.26, 0.45, 0.64, 0.86], rim=0.18, amb=0.24)
    m['sack'] = mb.M(['#3a362c', '#5f5a48', '#8a846a', '#b0aa8c', '#cbc6a8'], cut=[0.25, 0.45, 0.66, 0.88], rim=0.2, amb=0.3)
    sm = mats_smuggler()
    for k in ('canvas', 'rope', 'tag', 'leatherd', 'lead', 'indigo', 'spark'):
        m[k] = sm[k]
    return m


def build_sackhound():
    s = QuadSkel()
    P = lambda x, y: (x * SH, y * SH)
    s.bone('body', None, P(0, -17), P(6, -17))
    s.bone('chest', 'body', P(1, -17), P(10, -17))
    s.bone('hips', 'body', P(-1, -17), P(-12, -17))
    s.bone('neck', 'chest', P(9.5, -19.5), P(15.5, -27.0))
    s.bone('head', 'neck', P(15.5, -27.0), P(27, -25.5))
    s.bone('jaw', 'head', P(18.0, -25.6), P(26, -24.6))
    s.bone('sackN', 'body', P(-4.0, -22.0), P(-4.0, -12.0))
    s.bone('sackF', 'body', P(-1.0, -22.0), P(-1.0, -12.0))
    s.bone('band', 'head', P(17.0, -29.0), P(12.0, -31.0))
    s.chain('tail', 'hips', SACK_TAIL)
    for k, j in SACK_LEGS.items():
        s.leg(k, 'chest' if k[0] == 'f' else 'hips', j, +1 if k[0] == 'f' else -1)
    ch = Beast(s, mats_sackhound(), mb.OUTLINE)
    A = ch.add
    far = 0.26

    def leg_shapes(k, z, dim):
        j = SACK_LEGS[k]
        g = k
        if k[0] == 'f':
            A(k + '_up', 'ellipse', 'fur', z + 0.2, c=(j[0][0] - 0.3, j[0][1] + 1.2), rx=1.8, ry=2.6, rot=-12, group=g, dim=dim)
            A(k + '_up', 'capsule', 'fur', z, p0=j[0], p1=j[1], r0=1.45, r1=1.0, group=g, dim=dim)
            A(k + '_lo', 'capsule', 'fur', z, p0=j[1], p1=j[2], r0=0.95, r1=0.75, group=g, dim=dim)
        else:
            A(k + '_up', 'ellipse', 'fur', z + 0.2, c=(j[0][0] + 0.8, j[0][1] + 2.2), rx=2.4, ry=3.4, rot=24, group=g, dim=dim)
            A(k + '_up', 'capsule', 'fur', z, p0=j[0], p1=j[1], r0=1.6, r1=1.1, group=g, dim=dim)
            A(k + '_lo', 'capsule', 'fur', z, p0=j[1], p1=j[2], r0=1.0, r1=0.75, group=g, dim=dim)
        A(k + '_met', 'capsule', 'furd', z, p0=j[2], p1=j[3], r0=0.72, r1=0.72, group=g, dim=dim)
        A(k + '_ft', 'ellipse', 'furd', z + 0.1, c=(j[3][0] + 1.0, j[3][1] + 0.4), rx=1.5, ry=0.85, group=g, dim=dim)

    def sack(bone, z, dim, dx=0.0):
        x0, y0 = P(-4.0 + dx, -22.0)
        A(bone, 'poly', 'sack', z, pts=[(x0 - 1.6, y0 + 1.0), (x0 + 1.8, y0 + 0.8), (x0 + 3.4, y0 + 4.6),
                                          (x0 + 3.0, y0 + 8.2), (x0 - 0.2, y0 + 9.0), (x0 - 3.2, y0 + 7.6),
                                          (x0 - 3.0, y0 + 3.6)], bevel=1.4, group=bone, dim=dim)
        A(bone, 'capsule', 'rope', z + 0.1, p0=(x0 - 1.8, y0 + 1.6), p1=(x0 + 2.0, y0 + 1.4), r0=0.45, group=bone,
          dim=dim, line=False)
        A(bone, 'capsule', 'canvas', z + 0.15, p0=(x0 - 2.0, y0 + 5.0), p1=(x0 + 2.6, y0 + 4.6), r0=0.2, group=bone,
          dim=dim, line=False, flat_shade=1)
        # a loose strap end hanging out of the sack
        A(bone, 'capsule', 'leatherd', z + 0.2, p0=(x0 + 2.4, y0 + 2.0), p1=(x0 + 3.8, y0 + 6.4), r0=0.35, group=bone,
          dim=dim, line=False)
    # far legs, far sack
    leg_shapes('fF', 6, far)
    leg_shapes('hF', 5, far)
    sack('sackF', 7, 0.2, dx=3.0)
    # tail: thin, ragged
    t = s.chains['tail']
    tube(A, t[:4], SACK_TAIL, [1.1, 0.95, 0.8, 0.65, 0.5], 'fur', 9, group='tail')
    A(t[3], 'poly', 'furd', 9.3, pts=[(SACK_TAIL[3][0] + 0.6, SACK_TAIL[3][1] - 0.6), (SACK_TAIL[4][0] - 1.0, SACK_TAIL[4][1] + 1.6),
                                    (SACK_TAIL[3][0] - 0.8, SACK_TAIL[3][1] + 0.4)], bevel=0.6, group='tail')
    # torso: lean, tucked belly, ribs
    A('hips', 'ellipse', 'fur', 20, c=P(-12.4, -20.6), rx=4.0, ry=3.2, group='torso')
    A('body', 'capsule', 'fur', 19.8, p0=P(-9.0, -21.0), p1=P(2.0, -20.2), r0=2.3, r1=3.0, group='torso')
    A('chest', 'ellipse', 'fur', 20.2, c=P(5.0, -19.4), rx=4.6, ry=4.0, group='torso')
    for p0, p1 in [((-5.0, -22.2), (-3.4, -18.8)), ((-2.6, -22.6), (-1.0, -18.9)), ((-0.2, -22.8), (1.4, -19.2))]:
        A('body', 'capsule', 'furd', 20.5, p0=P(*p0), p1=P(*p1), r0=0.3, flat_shade=1, group='torso', line=False)
    A('body', 'poly', 'furd', 20.6, pts=[P(-10.0, -24.4), P(6.0, -24.6), P(8.0, -23.4), P(-9.0, -23.0)], bevel=0.6,
      group='torso', line=False)                                    # dark back ridge
    # rope harness: girth + back line + chest strap
    A('chest', 'capsule', 'rope', 22, p0=P(2.6, -24.0), p1=P(3.4, -15.0), r0=0.55, group='harness')
    A('body', 'capsule', 'rope', 21.8, p0=P(2.6, -24.2), p1=P(-11.0, -23.6), r0=0.45, group='harness')
    A('chest', 'capsule', 'rope', 22.1, p0=P(9.6, -20.0), p1=P(3.2, -16.4), r0=0.45, group='harness')
    A('body', 'ellipse', 'lead', 22.4, c=P(-3.8, -23.8), rx=0.7, ry=0.7, group='harness', line=False)
    # near legs, near sack
    leg_shapes('hN', 30, 0)
    sack('sackN', 30.5, 0.0)
    leg_shapes('fN', 31, 0)
    # neck: thin, scruffy
    A('neck', 'capsule', 'fur', 24, p0=P(10.0, -19.5), p1=P(15.5, -26.8), r0=2.4, r1=2.0, group='neck')
    A('neck', 'poly', 'furd', 24.2, pts=[P(9.6, -24.2), P(12.4, -29.6), P(13.6, -27.2), P(11.6, -22.6)], bevel=0.8,
      group='neck', line=False)
    # head: long narrow skull, ears up, canvas blindfold over the eyes
    A('jaw', 'capsule', 'fur', 33, p0=P(18.0, -25.4), p1=P(25.6, -24.6), r0=0.95, r1=0.7, group='head')
    A('jaw', 'capsule', 'mane', 33.2, p0=P(24.4, -25.4), p1=P(25.2, -25.2), r0=0.3, group='head', line=False)
    A('head', 'ellipse', 'fur', 34, c=P(17.6, -28.0), rx=2.6, ry=2.4, group='head')
    A('head', 'capsule', 'fur', 34, p0=P(18.8, -27.4), p1=P(26.6, -26.0), r0=1.5, r1=1.0, group='head')
    A('head', 'ellipse', 'dark', 34.3, c=P(26.6, -26.2), rx=0.75, ry=0.6, group='head', line=False)   # nose
    A('head', 'poly', 'fur', 33.5, pts=[P(14.6, -30.0), P(15.2, -35.4), P(17.2, -31.0)], bevel=0.8, group='head')
    A('head', 'poly', 'furd', 33.4, pts=[P(16.2, -30.6), P(17.4, -34.6), P(18.4, -30.6)], bevel=0.8, group='head', dim=0.15)
    A('head', 'poly', 'sack', 36, pts=[P(16.4, -31.2), P(19.4, -31.6), P(21.4, -29.8), P(21.2, -27.0),
                                      P(18.6, -26.8), P(16.2, -27.8)], bevel=0.9, group='band')
    A('head', 'capsule', 'canvas', 36.1, p0=P(16.8, -29.4), p1=P(21.0, -28.6), r0=0.2, group='band', line=False, flat_shade=1)
    A('band', 'poly', 'sack', 35.8, pts=[P(16.2, -29.6), P(12.4, -31.6), P(11.4, -30.4), P(13.0, -29.2),
                                          P(11.6, -27.6), P(13.2, -27.4), P(16.0, -28.0)], bevel=0.8, group='bandtail')
    return ch


def sack_gallop(n, dur, v, neck=22, head=-4, stride_cap=24.0, crouch=0.0):
    T_ = n * dur
    fr = []
    for i in range(n):
        u = i / n
        ik = mb.hound_gait(u, v, T_, 0.36, {'hN': 0.0, 'hF': 0.9, 'fN': 0.5, 'fF': 0.4}, 3.4, 2.9, 80, 40, stride_cap)
        flex = math.cos(2 * math.pi * (u - 0.95))
        fl = math.exp(-((((u - 0.85) + 0.5) % 1 - 0.5) / 0.12) ** 2)
        fr.append((dur, {'ik': ik, 'root': (0, 0.6 + crouch - 1.6 * fl), 'body': 4 * math.cos(2 * math.pi * (u - 0.65)),
                         'chest': 6 * flex, 'hips': -6 * flex, 'neck': neck - 5 * math.cos(2 * math.pi * (u - 0.65)),
                         'head': head, 'jaw': 6, 'tail0': 26 + 8 * flex, 'tail1': 6,
                         'sackN': -18 - 10 * flex, 'sackF': -14 - 8 * flex, 'band': 20 + 10 * flex}))
    return fr


def sackhound_anims():
    A = {}
    stand = {'ik': {k: (0, 0) for k in ('fN', 'fF', 'hN', 'hF')}}
    low = merge(stand, {'neck': 46, 'head': 18, 'tail0': -4, 'tail1': 6})
    # ---- idle: nose near the floor, sniffing (jaw / head twitch), sacks swing a little
    A['idle'] = dict(loop=True, frames=[
        (12, merge(low, {'root': (0, 0.3)})),
        (8, merge(low, {'root': (0, 0.6), 'neck': 48, 'head': 22, 'jaw': 3, 'sackN': 3})),
        (6, merge(low, {'root': (0, 0.7), 'neck': 49, 'head': 20, 'jaw': 0, 'sackN': 4})),
        (12, merge(low, {'root': (0, 0.5), 'neck': 47, 'head': 16, 'jaw': 2, 'sackN': 1, 'band': 6})),
    ])
    # ---- walk: nose-down prowl
    T_, v = 20, 0.9
    fr = []
    for i in range(8):
        u = i / 8
        ik = mb.hound_gait(u, v, T_, 0.62, {'hN': 0.0, 'fN': 0.75, 'hF': 0.5, 'fF': 0.25}, 2.0, 1.7, 62, 26)
        bob = 0.4 * math.cos(4 * math.pi * u)
        fr.append((2 if i % 2 else 3,
                   {'ik': ik, 'root': (0, 0.3 + bob), 'neck': 40 + 3 * math.sin(4 * math.pi * u), 'head': 16,
                    'body': 1.2 * math.sin(2 * math.pi * u), 'tail0': -4 + 6 * math.sin(2 * math.pi * u), 'tail1': 4,
                    'sackN': 5 * math.sin(2 * math.pi * u), 'sackF': -4 * math.sin(2 * math.pi * u), 'band': 4 * math.sin(4 * math.pi * u)}))
    A['walk'] = dict(loop=True, vel=(v, 0), frames=fr)
    A['run'] = dict(loop=True, vel=(2.6, 0), frames=sack_gallop(6, 3, 2.6, neck=24, head=-2))
    # ---- 밧줄선 질주 dash (W 0.8 / A 0.15 / R 0.65): nose pressed to the floor along the scent line, the
    # sack straps pull taut, then a flat straight sprint; brakes skidding
    sniff = merge(stand, {'root': (-0.5, 2.2), 'body': 5, 'chest': 4, 'neck': 44, 'head': 18, 'jaw': 2, 'tail0': 16,
                          'tail1': 8, 'sackN': -30, 'sackF': -26, 'band': 30,
                          'ik': {'fN': (1.5, 0), 'fF': (-1.0, 0), 'hN': (1.0, 0), 'hF': (0, 0)}})
    tense = merge(sniff, {'root': (-1.5, 3.0), 'body': 7, 'neck': 46, 'head': 16, 'sackN': -40, 'sackF': -36, 'band': 40,
                          'ik': {'fN': (2.5, 0), 'fF': (0.5, 0), 'hN': (3.0, 0), 'hF': (2.0, 0)}})
    run0 = {'root': (2.5, 0.8), 'body': -2, 'chest': -6, 'hips': 6, 'neck': 34, 'head': -2, 'jaw': 10, 'tail0': 34,
            'tail1': 8, 'sackN': -50, 'sackF': -44, 'band': 50,
            'ik': {'fN': (9.0, -3.2, 40, 30), 'fF': (6.4, -2.0, 60, 30), 'hN': (-7.0, -0.8, 30, 10), 'hF': (-5.6, 0, 20, 0)}}
    run1 = merge(run0, {'root': (4.0, 1.2), 'chest': -4, 'hips': 4, 'ik': {'fN': (10.4, -0.8, 10, 10), 'fF': (8.0, -1.6, 30, 20),
                                                                          'hN': (-5.6, -1.6, 40, 20), 'hF': (-4.0, -0.8, 30, 10)}})
    brake0 = {'root': (3.0, 3.4), 'body': 9, 'chest': 6, 'hips': -2, 'neck': 40, 'head': 4, 'jaw': 4, 'tail0': 24,
              'sackN': 26, 'sackF': 20, 'band': -20,
              'ik': {'fN': (8.0, 0, -10, -10), 'fF': (6.4, 0, -10, -10), 'hN': (-2.4, 0, 20, 0), 'hF': (-0.8, 0, 10, 0)}}
    A['dash'] = dict(loop=False, vel=(0, 0), hit=(5, 7), hitparts=['head', 'jaw', 'neck', 'chest', 'fN', 'fF'],
                     box_ground=True, frames=[
        (10, merge(sniff, {'neck': 38, 'head': 14})),
        (12, sniff),
        (8, merge(sniff, {'head': 22, 'jaw': 4, 'fx': dust_puff(13.0, 0.0, 1, n=2)})),
        (10, tense),
        (8, merge(tense, {'root': (-2.0, 3.4), 'neck': 48})),
        (4, run0),
        (5, run1),
        (14, brake0),
        (13, merge(brake0, {'root': (2.0, 2.4), 'neck': 34, 'head': 10, 'sackN': 10, 'sackF': 8, 'band': -6,
                            'ik': {'fN': (5.0, 0), 'fF': (3.6, 0), 'hN': (-1.6, 0), 'hF': (0, 0)}})),
        (12, merge(low, {'root': (1.0, 0.8), 'ik': {'fN': (2.0, 0), 'fF': (1.0, 0), 'hN': (0, 0), 'hF': (0, 0)}})),
    ])
    # ---- 되문 물기 bite (W 0.55 / A 0.15 / R 0.65): forepaws spread, neck folded back, a low snap in a
    # half circle in front
    coil = merge(stand, {'root': (-1.0, 2.6), 'body': -4, 'chest': -6, 'neck': -10, 'head': 20, 'jaw': 16, 'tail0': 20,
                         'sackN': 6, 'band': -10,
                         'ik': {'fN': (4.0, 0, -20, -10), 'fF': (-3.0, 0, 20, 10), 'hN': (-1.0, 0), 'hF': (1.0, 0)}})
    snap0 = merge(stand, {'root': (2.0, 2.6), 'body': 6, 'chest': 8, 'neck': 54, 'head': -10, 'jaw': 24, 'tail0': 30,
                          'sackN': -12, 'band': 24, 'ik': {'fN': (5.0, 0), 'fF': (3.0, 0), 'hN': (-1.0, 0), 'hF': (0.5, 0)}})
    snap1 = merge(snap0, {'root': (2.6, 3.0), 'neck': 62, 'head': -2, 'jaw': 2})
    A['bite'] = dict(loop=False, vel=(0, 0), hit=(2, 4), hitparts=['head', 'jaw', 'neck'], box_ground=True, frames=[
        (14, merge(coil, {'neck': 0, 'head': 14, 'jaw': 8})),
        (19, coil),
        (4, snap0),
        (5, snap1),
        (22, merge(snap1, {'root': (2.0, 2.0), 'neck': 44, 'head': 6, 'jaw': 6})),
        (17, merge(low, {'root': (1.0, 0.8)})),
    ])
    # ---- sniff (after a dodged dash): stops dead, casts about for the scent, flank open (loop)
    A['sniff'] = dict(loop=True, vel=(0, 0), frames=[
        (10, merge(low, {'neck': 40, 'head': 20, 'root': (0, 1.2), 'band': 10})),
        (8, merge(low, {'neck': 44, 'head': 26, 'root': (0, 1.4), 'jaw': 4, 'body': 2})),
        (10, merge(low, {'neck': 38, 'head': 12, 'root': (0, 1.0), 'body': -2, 'tail0': 6})),
        (8, merge(low, {'neck': 42, 'head': 22, 'root': (0, 1.3), 'jaw': 3})),
    ])
    A['hurt'] = dict(loop=False, vel=(-1.0, 0), frames=[
        (4, {'root': (-1.3, 0.5), 'body': -6, 'chest': -4, 'neck': -10, 'head': -8, 'jaw': 14, 'tail0': 14, 'sackN': 14,
             'ik': {'fN': (-0.8, -1.0, 30, 10), 'fF': (0, 0), 'hN': (-0.8, 0), 'hF': (0, 0)}}),
        (10, {'root': (-0.6, 0.6), 'body': -2, 'neck': 8, 'head': 2, 'jaw': 6, 'tail0': 6, 'sackN': 6,
              'ik': {'fN': (0.4, 0), 'fF': (0, 0), 'hN': (-0.4, 0), 'hF': (0, 0)}}),
    ])
    sit = {'root': (-0.8, 3.6), 'body': -10, 'chest': 2, 'hips': -8, 'neck': 40, 'head': 20, 'jaw': 10, 'sackN': 16,
           'tail0': 44, 'tail1': 16, 'tail2': 10, 'ik': {'fN': (1.2, 0), 'fF': (0.4, 0), 'hN': (0.8, 0, 50, -30), 'hF': (1.6, 0, 50, -30)}}
    A['stagger'] = dict(loop=True, vel=(0, 0), frames=[
        (30, sit),
        (18, merge(sit, {'root': (-0.8, 3.9), 'neck': 46, 'head': 26, 'jaw': 14})),
        (26, merge(sit, {'root': (-0.8, 3.7), 'neck': 36, 'head': 12, 'jaw': 6})),
        (22, merge(sit, {'root': (-0.8, 3.4), 'neck': 34, 'head': 22, 'jaw': 10})),
    ])
    sk = build_sackhound().skel

    def dead(k):
        p = {'root': (0.8, 10.0 + 0.5 * k), 'body': -5, 'chest': 2, 'hips': 0, 'neck!': 54 + 8 * k, 'head!': 8 + 6 * k,
             'jaw': 10, 'tail0': 34, 'tail1': 8, 'tail2': 6, 'sackN': 60, 'sackF': 50}
        p.update(leg_dirs(sk, 'fN', (18, 6, 2, 40)))
        p.update(leg_dirs(sk, 'fF', (30, 18, 12, 50)))
        p.update(leg_dirs(sk, 'hN', (168 - 6 * k, 176, 178, 190)))
        p.update(leg_dirs(sk, 'hF', (156, 166, 170, 180)))
        return p
    A['death'] = dict(loop=False, vel=(0, 0), frames=[
        (8, {'root': (-1.1, 0.0), 'body': -10, 'chest': -6, 'neck': -16, 'head': -10, 'jaw': 18, 'tail0': 10,
             'ik': {'fN': (0.8, -2.0, 40, 20), 'fF': (-0.8, -0.8, 30, 10), 'hN': (-0.8, 0), 'hF': (0.4, 0)}}),
        (10, {'root': (0.0, 4.8), 'body': 6, 'chest': 8, 'neck': 34, 'head': 10, 'jaw': 10, 'tail0': 6, 'sackN': 30,
              'ik': {'fN': (4.0, 0, -40, -20), 'fF': (2.4, 0, -40, -20), 'hN': (-2.4, 0, 50, -20), 'hF': (-0.8, 0, 50, -20)}}),
        (12, merge(dead(0.0), {'root': (0.8, 10.6)})),
        (60, dead(1.0)),
    ])
    for a in A.values():
        a['chains'] = [(['tail0', 'tail1', 'tail2', 'tail3'], 0.32, 0.05, 0.4)]
    return A


# ================================================================== B-MKT-B01 밀매 감시관 (the warden)
def chain_line(F, bone, z, p0, p1, link=2.2, r=0.55, group=None, mat='iron', dim=0.0):
    """iron chain of alternating flat / edge-on links between two raw points"""
    kw = dict(group=group) if group else {}
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    n = max(1, int(L / link))
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    for k in range(n):
        a = (p0[0] + ux * link * k, p0[1] + uy * link * k)
        b = (p0[0] + ux * link * (k + 1.15), p0[1] + uy * link * (k + 1.15))
        if k % 2 == 0:
            F.ell(bone, mat, z, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), link * 0.62, r * 1.5,
                  rot=math.degrees(math.atan2(uy, ux)), raw=True, dim=dim, **kw)
            F.ell(bone, 'dark', z + 0.05, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), link * 0.3, r * 0.5,
                  rot=math.degrees(math.atan2(uy, ux)), raw=True, line=False, dim=dim, **kw)
        else:
            F.cap(bone, mat, z + 0.1, a, b, r * 0.8, raw=True, dim=dim, **kw)


def cleaver(F, bone, z, at, group, scale=1.0):
    """the warden's heavy cleaver: broad blade along +x from point `at` (raw), edge on the +y side"""
    x, y = at
    S = scale

    def Pt(dx, dy):
        return (x + dx * S, y + dy * S)
    F.cap(bone, 'wood', z - 0.2, Pt(-4.0, 0), Pt(3.6, 0), 1.0 * S, raw=True, group=group, line=False)
    for k in range(3):
        F.cap(bone, 'leatherd', z - 0.1, Pt(-3.0 + 2.2 * k, -1.1), Pt(-2.2 + 2.2 * k, 1.1), 0.35 * S, raw=True, group=group,
              line=False)
    F.ell(bone, 'iron', z, Pt(-5.0, 0), 1.5 * S, 1.5 * S, raw=True, group=group)              # pommel ring
    F.ell(bone, 'dark', z + 0.05, Pt(-5.0, 0), 0.6 * S, 0.6 * S, raw=True, group=group, line=False)
    F.poly(bone, 'iron', z + 0.2, [Pt(3.4, -3.0), Pt(5.0, -3.6), Pt(5.0, 3.6), Pt(3.4, 3.0)], raw=True, bevel=0.6,
           group=group)
    F.poly(bone, 'cleave', z + 0.1, [Pt(4.6, -3.4), Pt(22.0, -4.2), Pt(25.0, -2.0), Pt(25.4, 4.6), Pt(23.6, 6.8),
                                     Pt(4.6, 4.2)], raw=True, bevel=1.4, group=group)
    F.cap(bone, 'blade', z + 0.12, Pt(5.0, 4.0), Pt(23.4, 6.4), 0.45 * S, raw=True, group=group, line=False)
    F.poly(bone, 'iron', z + 0.15, [Pt(4.8, -3.4), Pt(22.0, -4.2), Pt(23.6, -2.8), Pt(4.8, -1.8)], raw=True,
           bevel=0.6, group=group, line=False)                                                  # thick spine
    F.ell(bone, 'dark', z + 0.2, Pt(20.0, -0.6), 1.0 * S, 1.0 * S, raw=True, group=group, line=False)   # hang hole


def mats_warden():
    m = mats_smuggler()
    m['cleave'] = M(['#1c1d21', '#33353b', '#4d4f55', '#6b6d70', '#8a8a87'], cut=[0.25, 0.45, 0.66, 0.88], spec=0.35,
                    shine=10, rim=0.25, amb=0.2)
    m['linen'] = M(['#201c18', '#38322a', '#544b3e', '#706553', '#877b66'], cut=C5, amb=0.24)
    m['tagiron'] = M(['#17171a', '#2b2b2f', '#45444a', '#625f62', '#827d7b', '#a29b94'],
                     cut=[0.22, 0.40, 0.58, 0.78, 0.97], spec=0.35, shine=9, rim=0.3, amb=0.2)
    return m


def build_warden():
    F = Fig(mats_warden(), sx=1.2, sy=1.16,
            cape=[(-2.6, -37.6), (-4.6, -28.8), (-5.8, -20.0), (-6.6, -11.4), (-7.0, -4.6)],
            skirt=[(-2.6, -23.4), (-4.0, -15.6), (-5.0, -8.0)])
    A = F.cap; E = F.ell; Pl = F.poly
    W = F.W
    cd = 0.12
    # ---- tattered muted wine cloak: far layer (behind) + near layer over the back half
    def cloak(z, dim, flare):
        Pl('cape0', 'wine', z, [(-6.8 - flare, -38.6), (1.0, -39.0), (0.4, -28.4), (-7.6 - flare, -28.4)], bevel=2.0,
           group='cape', dim=dim)
        Pl('cape1', 'wine', z, [(-8.2 - flare, -29.2), (0.4, -29.2), (0.0, -19.6), (-9.0 - flare, -19.6)], bevel=2.0,
           group='cape', dim=dim)
        Pl('cape2', 'wine', z, [(-9.2 - flare, -20.4), (-0.2, -20.4), (-0.4, -11.0), (-9.8 - flare, -11.0)], bevel=2.0,
           group='cape', dim=dim)
        pts = [(-10.2 - flare, -11.8), (-0.6, -11.8)]
        for k in range(9):
            x = -0.6 - (9.6 + flare) * k / 8
            pts.append((x, (-3.0 if k % 2 == 0 else -6.4) - (1.2 if k % 3 == 0 else 0.0)))
        Pl('cape3', 'wine', z, pts, bevel=2.0, group='cape', dim=dim)
        A('cape1', 'leatherd', z + 0.2, (-8.0 - flare, -24.0), (-0.4, -24.4), 0.3, group='cape', dim=dim, line=False,
          flat_shade=1)
    cloak(0.6, cd, 1.0)
    # ---- back skirt panel (tattered linen)
    Pl('skirt0', 'linen', 9, [(-6.0, -24.0), (0.2, -24.0), (-0.2, -15.0), (-7.2, -15.0)], bevel=1.8, group='skirt', dim=0.08)
    Pl('skirt1', 'linen', 9, [(-7.4, -15.8), (-0.2, -15.8), (0.0, -8.6), (-1.4, -6.8), (-2.8, -8.6), (-4.2, -6.4),
                              (-5.6, -8.4), (-7.0, -6.8), (-8.2, -9.6)], bevel=1.8, group='skirt', dim=0.08)
    # ---- legs: dark trousers, iron knee plates, thick boots; far arm
    legs(F, 'indigod', 'indigod', 'leather', knee='iron', cuff='rope', rth=(3.0, 2.5), rsh=(2.5, 2.1), big_boot=1.25)
    arms(F, 'indigod', 'leather', 'leather', near=False, rup=(2.4, 2.1), rfo=(2.2, 2.0))
    E('handB', 'leather', 8.6, (-0.9, -19.8), 2.5, 2.6, dim=mh.FAR)                 # thick work glove
    A('foreB', 'leatherd', 8.5, (-1.3, -24.6), (-1.0, -21.4), 2.6, dim=mh.FAR, line=False)
    # ---- torso: dark gambeson under an iron breastplate of riveted cargo tags
    Pl('torso', 'indigod', 19, [(-6.0, -38.0), (2.4, -38.4), (5.4, -35.0), (6.0, -29.6), (5.0, -23.2),
                                (-5.0, -23.2), (-6.4, -29.0), (-6.6, -34.4)], bevel=3.0)
    rows = [(-37.4, 4), (-33.2, 4), (-29.0, 4)]
    for r, (y, n) in enumerate(rows):
        for k in range(n):
            x0 = -5.2 + 2.9 * k + (0.7 if r % 2 else 0.0)
            yy = y + (0.3 if k % 2 else 0)
            Pl('torso', 'tagiron', 20 + 0.1 * r + 0.02 * k, [(x0 + 0.5, yy), (x0 + 2.3, yy - 0.2), (x0 + 2.8, yy + 0.5),
                                                            (x0 + 2.9, yy + 3.8), (x0 + 0.1, yy + 4.0), (x0, yy + 0.5)],
               bevel=0.7)
            E('torso', 'brass', 20.35 + 0.1 * r, (x0 + 1.45, yy + 0.8), 0.32, 0.32, line=False)
            A('torso', 'dark', 20.36 + 0.1 * r, (x0 + 0.7, yy + 2.6), (x0 + 2.1, yy + 2.6), 0.15, line=False)
    A('torso', 'leather', 20.6, (-4.6, -37.8), (-4.6, -24.4), 0.8, line=False)          # side strap
    # belt, shackles, rope coil, the dim belt lantern
    Pl('pelvis', 'indigod', 18.5, [(-5.0, -25.0), (4.4, -25.0), (5.0, -17.6), (-5.2, -17.6)], bevel=1.6)
    Pl('pelvis', 'leather', 21, [(-5.4, -26.0), (5.4, -26.0), (5.6, -22.6), (-5.5, -22.6)], bevel=1.0)
    E('pelvis', 'brass', 21.4, (3.4, -24.3), 1.1, 1.0, line=False)
    rope_coil(F, 'pelvis', 21.2, -4.2, -21.0, 2.6, 3.0, turns=3)
    E('pelvis', 'iron', 21.6, (-1.0, -20.2), 1.2, 1.2)                                  # shackles
    E('pelvis', 'dark', 21.65, (-1.0, -20.2), 0.55, 0.55, line=False)
    E('pelvis', 'iron', 21.6, (0.4, -18.4), 1.2, 1.2)
    E('pelvis', 'dark', 21.65, (0.4, -18.4), 0.55, 0.55, line=False)
    A('pelvis', 'iron', 21.7, (-0.6, -19.6), (0.2, -18.9), 0.3, line=False)
    # front panel: tattered linen skirt + the lantern on the near hip
    Pl('tabard', 'linen', 27, [(-1.6, -23.4), (5.2, -23.4), (6.4, -13.6), (6.6, -7.6), (5.2, -8.8), (4.0, -6.8),
                               (2.6, -8.6), (1.2, -6.8), (0.0, -8.8), (-1.6, -9.4), (-2.4, -14.0)], bevel=2.0)
    A('tabard', 'patch', 27.2, (-1.2, -13.4), (5.8, -13.0), 0.4, line=False)
    Pl('pelvis', 'iron', 28.2, [(4.0, -22.6), (6.6, -22.6), (6.8, -17.6), (3.8, -17.6)], bevel=0.6, group='lantern')
    Pl('pelvis', 'lamp', 28.3, [(4.6, -21.8), (6.0, -21.8), (6.1, -18.4), (4.5, -18.4)], bevel=0.5, group='lantern')
    A('pelvis', 'iron', 28.4, (5.3, -21.8), (5.3, -18.4), 0.22, line=False, group='lantern')
    A('pelvis', 'iron', 28.4, (4.6, -23.6), (6.2, -23.6), 0.35, group='lantern')
    # ---- head: closed barred visor helm
    A('head', 'iron', 29, (0.2, -38.6), (0.4, -36.0), 2.8)
    Pl('head', 'iron', 33, [(-4.8, -48.4), (2.0, -49.4), (4.8, -47.6), (5.6, -43.6), (5.4, -38.6), (-4.8, -38.4),
                            (-5.4, -43.6)], bevel=3.0)
    Pl('head', 'dark', 33.4, [(1.2, -46.0), (5.4, -45.6), (5.4, -40.2), (1.4, -40.4)], bevel=0.4)        # face opening
    for x in (2.0, 3.2, 4.4):
        A('head', 'iron', 33.6, (x, -46.0), (x + 0.1, -40.2), 0.38, line=False)                       # bars
    A('head', 'iron', 33.6, (1.2, -43.4), (5.4, -43.2), 0.32, line=False)
    E('head', 'eye', 33.7, (3.8, -44.4), 0.45, 0.4, line=False)
    A('head', 'brass', 33.5, (-4.8, -39.4), (5.2, -39.6), 0.45, line=False)
    cargo_tag(F, 'head', 33.8, -3.6, -46.6, w=2.0, h=2.6, rot=8, mat='iron', string=True)                # tag riveted to the helm
    # ---- shoulder mantle of the cloak
    Pl('torso', 'wine', 36, [(-6.6, -39.2), (2.6, -39.6), (3.6, -37.0), (2.0, -34.2), (0.2, -35.6), (-1.8, -33.6),
                             (-3.8, -35.2), (-5.8, -33.2), (-7.2, -35.0)], bevel=1.8)
    # ---- near arm: big tag pauldron, thick glove, chain wound round the forearm
    arms(F, 'indigod', 'leather', 'leather', far=False, rup=(2.4, 2.1), rfo=(2.2, 2.0))
    A('foreF', 'leatherd', 40.4, (1.7, -25.0), (2.0, -21.4), 2.6)
    E('handF', 'leather', 42.5, (2.1, -19.6), 2.5, 2.6)
    Pl('armF', 'iron', 41, [(-2.4, -37.4), (3.6, -37.0), (4.0, -31.4), (-2.2, -31.8)], bevel=1.2)
    E('armF', 'brass', 41.2, (0.8, -36.4), 0.4, 0.4, line=False)
    A('armF', 'dark', 41.2, (-0.6, -33.4), (2.4, -33.2), 0.16, line=False)
    for k in range(3):
        y = -26.4 + 1.6 * k
        A('foreF', 'iron', 40.8, (-0.4, y), (4.2, y + 0.6), 0.5, line=False)
    # ---- cleaver gripped (weapon), cleaver flung out on its chain (whip), chain thrown up (upchain)
    cleaver(F, 'weapon', 42.0, W(1.0, 0), 'cleaver')
    chain_line(F, 'weapon', 41.0, W(-3.4, 0.4), W(-1.0, 3.4), link=2.0, r=0.5, group='cleaver')
    chain_line(F, 'weapon', 41.6, W(1.0, 0), W(92.0, 0), link=2.6, r=0.55, group='whip')
    cleaver(F, 'weapon', 42.0, W(97.0, 0), 'whip')
    chain_line(F, 'weapon', 41.6, W(1.0, 0), W(80.0, 0), link=2.6, r=0.55, group='upchain')
    F.tip = ('weapon', W(26.0, 3.0), W(5.0, 0))
    # ---- the ledger (far hand) for the phase-2 cue
    F.bone('ledger', 'handB', (-0.9, -19.8))
    Pl('ledger', 'leatherd', 9.6, [(-3.4, -23.4), (2.0, -23.6), (2.2, -17.4), (-3.2, -17.2)], bevel=0.8, group='book')
    Pl('ledger', 'paper', 9.7, [(-2.8, -22.8), (1.4, -23.0), (1.6, -17.9), (-2.6, -17.8)], bevel=0.5, group='book')
    for yy in (-21.8, -20.6, -19.4):
        A('ledger', 'leatherd', 9.8, (-2.0, yy), (0.8, yy), 0.16, line=False, flat_shade=1, group='book')
    return F


def spark(x, y, k=0):
    """a pale scrape spark (world space) - not a warning colour"""
    out = [fxshape('poly', 'spark', 60, pts=[(x - 2.6, y), (x, y - 0.8 - 0.4 * k), (x + 2.6, y), (x, y + 0.8)], bevel=0.4,
                   group='fx', line=False),
           fxshape('poly', 'spark', 60, pts=[(x, y - 2.4), (x + 0.7, y), (x, y + 2.4), (x - 0.7, y)], bevel=0.4,
                   group='fx', line=False)]
    for a in (-40, 30, 150):
        r = math.radians(a)
        out.append(fxshape('capsule', 'spark', 60, p0=(x + 1.2 * math.cos(r), y + 1.2 * math.sin(r)),
                           p1=(x + (3.6 + k) * math.cos(r), y + (3.6 + k) * math.sin(r)), r0=0.3, r1=0.3, group='fx',
                           line=False))
    return out


def anims_warden(F):
    hd = ('whip', 'upchain', 'book')
    g = stance(7.0, -7.0, 1.0, torso=4, head=-2, hF=(9.0, -21.0), weapon_=34, armB=10, foreB=-30, hide=hd)
    A = {}
    A['idle'] = breathe(g, amp=0.7, ticks=(14, 12, 14, 12))
    wb = Q(g, fF=None, fB=None, hF=(8.5, -21.0), weapon_=40, torso=5)
    A['walk'] = walk_cycle(wb, step=12, ticks=8, lift=2.4, arm=lambda i, ph: dict(
        armB=4 - 14 * math.cos(math.pi * i / 4), foreB=-26,
        hF=(8.5 + 0.6 * math.cos(math.pi * i / 4), -21.0 + 0.4 * abs(math.sin(math.pi * i / 4)))))
    h = hurt_pair(g, hand=(-2, 1))
    for _, p in h['frames']:
        p['torso'] = g['torso'] + (p['torso'] - g['torso']) * 0.6
        p['head'] = g['head'] + (p['head'] - g['head']) * 0.6
    A['hurt'] = h
    st = std_stagger(g, kneel_hand=(10.0, -14.0), kneel_w=60, reel_w=-40, drop_w=50, extra=dict(hide=hd))
    st['frames'][2] = (40, st['frames'][2][1])
    st['frames'][3] = (40, st['frames'][3][1])
    A['stagger'] = st
    # intro: cleaver resting on the shoulder, lets it drop on its chain, catches it, plants his feet
    sh0 = Q(g, hF=(4.0, -32.0), weapon_=-150, torso=0, head=4, root=(0, 0.6))
    sh1 = Q(sh0, head=-2, root=(0, 0.9))
    dr0 = Q(g, hF=(10.0, -24.0), weapon_=80, torso=10, head=4, root=(0, 2.0))
    A['intro'] = dict(loop=False, frames=[(30, sh0), (20, sh1), (8, dr0), (10, Q(dr0, weapon_=70, root=(0, 2.6))),
                                          (12, Q(g, torso=8, root=(0, 1.8))), (20, g)])
    # defeat: drops to one knee, cleaver planted, head bowed (held); death continues to the floor
    kn = dict(fF=(8.0, 0.0), fB=(-8.0, 0.4, 72), root=(0, 10.0), torso=10)
    d0 = Q(g, torso=-14, head=-16, root=(-2, 0.6), hF=(8, -26), weapon_=-30)
    d1 = Q(g, **kn, head=16, hF=(11.0, -16.0), weapon_=88, hB=(5.0, -19.0), armB=None, foreB=None)
    d2 = Q(d1, head=26, torso=14, root=(0, 10.6))
    A['defeat'] = dict(loop=False, frames=[(10, d0), (14, d1), (70, d2)])
    A['death'] = dict(loop=False, frames=[
        (10, d0), (12, d1), (12, Q(d2, torso=34, head=24, hF=(15.0, -8.0), weapon_=20)),
        (60, Q(g, pelvis=84, torso=6, head=12, fF=None, fB=None, legF=-4, shinF=8, footF=40, legB=4, shinB=10,
               footB=50, hF=None, armF=-96, foreF=-14, weapon_=4, armB=-110, foreB=-10, root=(6, 20), ground=True,
               drape=[-4, 6, 4, 10, 12])),
    ])
    # 두 짐표 (W 0.8 / two cuts / R 0.65): drags the cleaver across the iron tags of his breastplate (two
    # sparks), two horizontal cuts back to back
    sc0 = Q(g, hF=(-2.0, -32.0), weapon_=-30, torso=-4, head=4, fF=(7.5, 0), fB=(-7.0, 0), root=(-0.5, 1.4))
    sc1 = Q(sc0, hF=(3.0, -26.0), weapon_=-20, fx=spark(F.P(4.0, -33.0)[0], F.P(4.0, -33.0)[1], 0))
    sc2 = Q(sc0, hF=(-1.0, -31.0), weapon_=-26)
    sc3 = Q(sc0, hF=(4.0, -25.0), weapon_=-16, fx=spark(F.P(5.0, -29.0)[0], F.P(5.0, -29.0)[1], 1))
    wb_ = Q(g, fF=(9.0, 0), fB=(-8.0, 0), root=(-1, 2.4), torso=-8, head=-2, hF=(-7.0, -25.0), weapon_=178, armB=40, foreB=-60)
    c1a = Q(g, fF=(12.0, 0), fB=(-7.0, 0.4, 20), root=(2, 2.6), torso=12, head=-6, hF=(15.0, -25.0), weapon_=-4, armB=-30)
    c1b = Q(c1a, root=(2.6, 2.8), torso=15, hF=(13.0, -24.0), weapon_=14, scale={'weapon': (0.7, 1.0)})
    mid = Q(g, fF=(12.0, 0), fB=(-7.0, 0.4, 20), root=(2.4, 2.4), torso=-4, head=-4, hF=(-2.0, -27.0), weapon_=176,
            armB=20, foreB=-40)
    c2a = Q(g, fF=(14.0, 0), fB=(-6.0, 0.4, 24), root=(4, 2.6), torso=14, head=-8, hF=(17.0, -27.0), weapon_=-8, armB=-30)
    c2b = Q(c2a, root=(4.6, 3.0), torso=18, hF=(15.0, -25.0), weapon_=16, scale={'weapon': (0.7, 1.0)})
    rr0 = Q(c2b, scale=None, torso=20, head=4, hF=(13.0, -18.0), weapon_=60, root=(4, 3.6))
    tg = attack(T(0.8), 26, T(0.65), [(10, sc0), (8, sc1), (8, sc2), (8, sc3), (14, wb_)],
                [(5, c1a), (4, c1b), (8, mid), (5, c2a), (4, c2b)], [(22, rr0), (17, Q(g, torso=10, root=(2, 2.0)))],
                vel=(0.3, 0))
    tg['hits'] = [(5, 7), (8, 10)]
    tg['hit'] = (5, 7)
    A['tags'] = tg
    # 사슬 송장 (W 1.2 / A 0.15 / R 1.2): lets the cleaver drop on its chain, strikes the floor once with it,
    # swings it round behind, a low wide sweep out to 5 m, reels it back in
    wh = ('cleaver', 'upchain', 'book')
    ch0 = Q(g, hF=(10.0, -22.0), weapon_=88, torso=8, head=6, root=(0, 1.8))
    ch1 = Q(g, hide=('whip', 'upchain', 'book'), hF=(8.0, -30.0), weapon_=-70, torso=0, head=-2, root=(0, 1.2))
    ch2 = Q(g, hide=('whip', 'upchain', 'book'), hF=(11.0, -18.0), weapon_=70, torso=14, head=8, root=(1, 3.0),
            fx=spark(F.P(20.0, -1.0)[0], -1.0, 1))
    spin0 = Q(g, hide=wh, hF=(-6.0, -30.0), weapon_=-170, scale={'weapon': (0.35, 1.0)}, torso=-8, head=-4,
              fF=(9.0, 0), fB=(-8.0, 0), root=(-1.5, 2.6), armB=30, foreB=-40)
    spin1 = Q(spin0, hF=(-7.0, -27.0), weapon_=160, scale={'weapon': (0.3, 1.0)}, torso=-10)
    sw0 = Q(g, hide=wh, hF=(13.0, -20.0), weapon_=12, scale={'weapon': (0.9, 1.0)}, torso=14, head=-6,
            fF=(12.0, 0), fB=(-7.0, 0.4, 20), root=(2.0, 4.0), armB=-30)
    sw1 = Q(sw0, weapon_=6, scale={'weapon': (1.0, 1.0)}, hF=(14.0, -19.0), torso=16, root=(2.4, 4.4))
    rc0 = Q(sw1, weapon_=10, scale={'weapon': (0.55, 1.0)}, hF=(10.0, -21.0), torso=12, root=(2.0, 3.6))
    rc1 = Q(sw1, weapon_=20, scale={'weapon': (0.28, 1.0)}, hF=(8.0, -22.0), torso=8, root=(1.0, 2.6))
    A['chain'] = attack(T(1.2), T(0.15), T(1.2), [(14, ch0), (12, ch1), (10, ch2), (18, spin0), (18, spin1)],
                        [(4, sw0), (5, sw1)], [(30, rc0), (26, rc1), (16, Q(g, torso=6, root=(0.5, 1.6)))],
                        parts=['whip'], tips=False)
    # 장부 폐쇄 (W 1.5 / A 0.15 / R 1.1): whirls the chain up to the hoist, hooks it, hauls it down (a side
    # barrier slams), lets go - both hands empty while the cleaver hangs up there (1.2 s), then catches it
    up = ('cleaver', 'whip', 'book')
    p0 = Q(g, hide=('whip', 'upchain', 'book'), hF=(6.0, -34.0), weapon_=-120, torso=-2, head=-8, root=(0, 1.2))
    p1 = Q(g, hide=up, hF=(3.0, -44.0), weapon_=-92, torso=-6, head=-14, root=(0, 0.6), hB=(-1.0, -30.0),
           armB=None, foreB=None)
    p2 = Q(p1, hF=(2.0, -46.0), weapon_=-90, hB=(1.0, -40.0), head=-16)
    p3 = Q(p2, hF=(3.0, -36.0), hB=(2.0, -34.0), weapon_=-90, torso=8, head=-6, root=(0, 4.0), fF=(9.0, 0),
           fB=(-8.0, 0))
    pa = Q(p3, hF=(3.5, -30.0), hB=(2.5, -28.0), torso=16, head=2, root=(0, 6.0), scale={'weapon': (0.85, 1.0)})
    em = Q(g, hide=('cleaver', 'whip', 'upchain', 'book'), hF=(12.0, -24.0), hB=(5.0, -22.0), armB=None, foreB=None,
           weapon_=0, torso=6, head=-8, root=(0, 2.0), fF=(8.0, 0), fB=(-8.0, 0))
    A['pull'] = attack(T(1.5), T(0.15), T(1.1), [(16, p0), (22, p1), (20, p2), (32, p3)], [(9, pa)],
                       [(22, em), (22, Q(em, root=(0, 2.4), head=-4)), (22, Q(em, root=(0, 2.1), head=-10))],
                       box=False, tips=False)
    A['empty'] = dict(loop=True, frames=[(12, em), (12, Q(em, root=(0, 2.5), head=-4, hF=(12.0, -23.0)))])
    A['catch'] = dict(loop=False, frames=[(6, Q(g, hF=(6.0, -34.0), weapon_=-100, torso=0, head=-10)),
                                          (8, Q(g, hF=(10.0, -22.0), weapon_=60, torso=8, root=(0, 2.2))),
                                          (6, g)])
    # 회계 없는 처분 (W 1.1 / A 0.15 / R 1.4): both hands raise the cleaver high, one step and a dead stop,
    # forward chop into the floor; wrenches it free
    ra = Q(g, hF=(2.0, -44.0), weapon_=-112, gB=3.0, torso=-6, head=-6, fF=(8.0, 0), fB=(-7.0, 0), root=(0, 0.8))
    rb = Q(ra, hF=(0.0, -45.0), weapon_=-130, torso=-9, root=(-0.5, 0.6))
    rc = Q(rb, fF=(13.0, 0), fB=(-6.0, 0), root=(2.5, 1.6), torso=-6)
    da = Q(g, hF=(16.0, -24.0), weapon_=40, gB=3.0, torso=24, head=4, fF=(14.0, 0), fB=(-7.0, 0.4, 24), root=(3.0, 4.6))
    db = Q(da, hF=(17.0, -14.0), weapon_=70, torso=30, root=(3.4, 6.0))
    stk = Q(db, torso=32, head=10, root=(3.4, 6.4))
    A['chop'] = attack(T(1.1), T(0.15), T(1.4), [(20, ra), (22, rb), (24, rc)], [(4, da), (5, db)],
                       [(34, stk), (26, Q(stk, hF=(15.0, -18.0), weapon_=50, torso=22, root=(3.0, 4.8))),
                        (24, Q(g, torso=10, root=(1.5, 2.2)))], vel=(0.5, 0))
    # ledger (phase-2 cue): pulls the ledger, holds it to the belt lantern to burn it, it slips and drops
    lz = {'book': 34, 'armB': 31, 'foreB': 31, 'handB': 31}
    l0 = Q(g, hide=('whip', 'upchain'), hB=(2.0, -24.0), armB=None, foreB=None, torso=8, head=10, z=lz)
    l1 = Q(l0, hB=(6.0, -27.0), head=16, torso=10)
    l2 = Q(l1, hB=(6.5, -22.0), head=22, torso=14, root=(0, 2.0))
    l3 = Q(l2, hB=(7.0, -21.6), head=24)
    l4 = Q(g, hide=hd, hB=(4.0, -18.0), armB=None, foreB=None, torso=12, head=26, root=(0, 2.4))
    A['ledger'] = dict(loop=False, frames=[(14, l0), (18, l1), (22, l2), (22, l3), (16, l4), (28, Q(l4, head=8, torso=6))])
    return A


# ================================================================== fx_c5
# One sheet, anchor at the bottom centre (world (0, 0)); every anim is drawn relative to it:
#   net_fly / net_land / net_floor / net_wrap / net_cut   the netter's net
#   bar / bar_warn / bar_slam                             the warden's side barrier (plank wall, 74 px)
#   sealbolt                                              the seal crossbow's bolt (centre at y = -4)
#   ledger_drop / ledger                                  the warden's dropped ledger
#   aim40 ... aim200                                      the seal crossbow's aim line (from the muzzle)
class FxSheet:
    def __init__(self):
        sk = Skeleton()
        sk.add('root', None, (0, 0), 0)
        self.ch = Character(sk, mats_smuggler())
        self.skel = sk
        self.tip = None
        self.muzzle = None

    def render(self, pose, box, hide=(), extra=()):
        if 'img' in pose:
            return pose['img']
        return self.ch.render({}, box, extra=tuple(extra))


def fx_cap(mat, z, p0, p1, r, **kw):
    kw.setdefault('line', False)
    return fxshape('capsule', mat, z, p0=p0, p1=p1, r0=r, r1=kw.pop('r1', r), **kw)


def fx_ell(mat, z, c, rx, ry, rot=0, **kw):
    return fxshape('ellipse', mat, z, c=c, rx=rx, ry=ry, rot=rot, **kw)


def fx_poly(mat, z, pts, **kw):
    kw.setdefault('bevel', 0.8)
    return fxshape('poly', mat, z, pts=pts, **kw)


def fx_net(cx, cy, rx, ry, rot=0.0, phase=0.0, segs=18, weights=12, droop=0.0):
    """see-through round net (world space): rim, cords, lead weights; droop sags the lower rim"""
    out = []
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def P(u, v):
        return (cx + u * cr - v * sr, cy + u * sr + v * cr)
    rim = []
    for k in range(segs):
        a = 2 * math.pi * k / segs + phase
        v = ry * math.sin(a)
        if droop and v > 0:
            v += droop * math.sin(a) ** 2
        rim.append(P(rx * math.cos(a), v))
    for k in range(segs):
        out.append(fx_cap('rope', 40, rim[k], rim[(k + 1) % segs], 0.42, line=True))
    for k in range(-3, 4):
        u = rx * 0.27 * k
        h = ry * math.sqrt(max(0.0, 1 - (u / rx) ** 2))
        out.append(fx_cap('rope', 39, P(u, -h), P(u, h + (droop * 0.6 if droop else 0)), 0.24, flat_shade=1))
    for k in range(-2, 3):
        v = ry * 0.36 * k
        w = rx * math.sqrt(max(0.0, 1 - (v / ry) ** 2))
        out.append(fx_cap('rope', 39, P(-w, v), P(w, v), 0.24, flat_shade=1))
    for k in range(weights):
        out.append(fx_ell('lead', 41, rim[int(k * segs / weights) % segs], 1.0, 1.0, line=True))
    return out


def fx_wrap(k):
    """the net thrown over a standing knight (40 px): a bell of cords pinned by the weights"""
    out = []
    top = (0.0 + 0.4 * k, -45.0)
    n = 7
    base = []
    for i in range(n):
        x = -11.0 + 22.0 * i / (n - 1)
        base.append((x + (0.6 if (i + k) % 2 else -0.3), -1.0 - (0.8 if i % 3 == 1 else 0.0)))
    for (bx, by) in base:
        out.append(fx_cap('rope', 40, top, (bx, by), 0.3, line=True))
    for t in (0.3, 0.55, 0.8):
        pts = [(top[0] + (bx - top[0]) * t, top[1] + (by - top[1]) * t) for (bx, by) in base]
        for a, b in zip(pts, pts[1:]):
            out.append(fx_cap('rope', 40.5, a, b, 0.28, line=True))
    for a, b in zip(base, base[1:]):
        out.append(fx_cap('rope', 40.5, a, b, 0.4, line=True))
    for (bx, by) in base[::2]:
        out.append(fx_ell('lead', 41, (bx, by), 1.1, 1.1, line=True))
    out.append(fx_ell('rope', 41, top, 1.4, 1.1, line=True))
    return out


def fx_barrier(lit, slam=0):
    """the side barrier: a plank wall in iron bands, tags nailed on, two warning triangles at the top"""
    out = []
    H, w = 74.0, 11.0
    out.append(fx_poly('wood', 20, [(-w, -H), (w, -H), (w, 0), (-w, 0)], bevel=1.6, line=True))
    for x in (-5.5, 0.0, 5.5):
        out.append(fx_cap('dark', 20.5, (x, -H + 1.5), (x, -1.0), 0.22, flat_shade=0))
    for y in (-H + 6, -H * 0.5, -6.0):
        out.append(fx_poly('iron', 21, [(-w - 0.6, y - 2.2), (w + 0.6, y - 2.2), (w + 0.6, y + 2.2), (-w - 0.6, y + 2.2)],
                           bevel=0.6, line=True))
        for x in (-8.0, -2.5, 2.5, 8.0):
            out.append(fx_ell('brass', 21.5, (x, y), 0.55, 0.55))
    for (x, y, r) in ((-5.0, -48.0, -6), (4.5, -40.0, 8), (-3.0, -26.0, 4), (5.0, -18.0, -5)):
        c, s_ = math.cos(math.radians(r)), math.sin(math.radians(r))
        R = lambda px, py: (x + px * c - py * s_, y + px * s_ + py * c)
        out.append(fx_poly('tag', 22, [R(-2.0, -0.6), R(1.4, -0.6), R(2.0, 0.0), R(2.0, 3.4), R(-2.0, 3.4)], bevel=0.5,
                           line=True))
        out.append(fx_cap('leatherd', 22.2, R(-1.2, 1.8), R(1.2, 1.8), 0.2, flat_shade=1))
    # chain along the top
    for i in range(9):
        x = -w + 2.6 * i
        if i % 2 == 0:
            out.append(fx_ell('iron', 23, (x, -H - 0.5), 1.5, 0.8, line=True))
        else:
            out.append(fx_cap('iron', 23.1, (x - 1.0, -H - 0.5), (x + 1.0, -H - 0.5), 0.45, line=True))
    # warning triangles (attack warning colour only when lit)
    for x in (-5.0, 5.0):
        y = -H + 14.0
        out.append(fx_poly('iron', 24, [(x, y - 5.0), (x + 4.4, y + 2.6), (x - 4.4, y + 2.6)], bevel=0.6, line=True))
        out.append(fx_poly('warn' if lit else 'wine', 24.5, [(x, y - 3.2), (x + 2.8, y + 1.6), (x - 2.8, y + 1.6)], bevel=0.4))
        out.append(fx_cap('dark' if lit else 'iron', 24.8, (x, y - 1.6), (x, y - 0.2), 0.3, flat_shade=0))
    if slam:
        for i in range(5):
            d = -1 if i % 2 else 1
            out.append(fx_ell('smoke', 30, (d * (w + 3.0 + 3.2 * (i // 2) + 2.0 * slam), -2.0 - 1.2 * (i // 2)),
                              2.6 - 0.3 * i, 1.8 - 0.2 * i))
    return out


def fx_bolt(k):
    out = [fx_cap('wood', 30, (-7.0, -4.0), (5.0, -4.0), 0.45, line=True),
           fx_poly('iron', 31, [(4.6, -5.2), (8.0, -4.0), (4.6, -2.8)], bevel=0.5, line=True),
           fx_poly('tag', 30.5, [(-7.6, -5.6), (-5.0, -4.2), (-7.6, -2.4)], bevel=0.4, line=True),
           fx_cap('rope', 30.2, (-1.0, -3.8), (-1.6 + 0.8 * k, -1.0), 0.2, flat_shade=1),
           fx_ell('lead', 31, (-1.6 + 0.8 * k, 0.2), 1.6, 1.6, line=True),
           fx_ell('iron', 31.5, (-1.6 + 0.8 * k, 0.2), 0.6, 0.6)]
    return out


def fx_ledger(y, rot, open_=False):
    c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    R = lambda px, py: (px * c - py * s_, y + px * s_ + py * c)
    out = [fx_poly('leatherd', 30, [R(-4.0, -2.6), R(4.0, -2.6), R(4.0, 2.6), R(-4.0, 2.6)], bevel=0.7, line=True),
           fx_poly('paper', 30.5, [R(-3.4, -2.0), R(3.6, -2.0), R(3.6, 2.0), R(-3.4, 2.0)], bevel=0.4)]
    if open_:
        out.append(fx_poly('paper', 31, [R(0.0, -2.2), R(5.6, -3.2), R(6.0, 1.6), R(0.0, 2.2)], bevel=0.4, line=True))
    for yy in (-1.0, 0.2, 1.2):
        out.append(fx_cap('leatherd', 31.2, R(-2.6, yy), R(2.6, yy), 0.16, flat_shade=1))
    return out


def fx_aim(L, box):
    """dotted pale aim line from the muzzle (world x 0..L at y = 0) with a small lock mark"""
    from PIL import Image as _I
    x0, y0, W_, H_ = box
    im = _I.new('RGBA', (W_, H_), (0, 0, 0, 0))
    px = im.load()
    oy = -y0
    for x in range(2, L):
        if (x // 3) % 2 == 0:
            px[x - x0, oy - 1] = (236, 232, 220, 190)
    for d in (-2, -1, 1, 2):
        px[L - x0, oy - 1 + d] = (236, 232, 220, 220)
        px[L - x0 + d, oy - 1] = (236, 232, 220, 220)
    return im


def fx_anims():
    A = {}
    A['net_fly'] = dict(loop=True, frames=[(4, {'fx': fx_net(0, -12, 22 - 2 * k, 6 + 2 * (k % 2), rot=(-8 + 5 * k),
                                                              phase=0.4 * k)}) for k in range(4)])
    A['net_land'] = dict(loop=False, frames=[(4, {'fx': fx_net(0, -6, 25, 5, phase=0.2)}),
                                             (4, {'fx': fx_net(0, -3, 27, 3, phase=0.3, droop=1.0)}),
                                             (6, {'fx': fx_net(0, -2.4, 26, 2.4, phase=0.35)})])
    A['net_floor'] = dict(loop=True, frames=[(30, {'fx': fx_net(0, -2.4, 26, 2.4, phase=0.35)}),
                                             (30, {'fx': fx_net(0, -2.2, 26, 2.2, phase=0.37)})])
    A['net_wrap'] = dict(loop=True, frames=[(10, {'fx': fx_wrap(0)}), (10, {'fx': fx_wrap(1)})])
    cut = []
    for k in range(3):
        pieces = []
        for i, (dx, dy) in enumerate(((-12, -14), (10, -10), (-4, -26), (8, -30))):
            cx, cy = dx * (1 + 0.35 * k), dy + 6.0 * k * k
            pieces += [fx_cap('rope', 40, (cx - 4, cy - 2), (cx + 4, cy + 1), 0.4, line=True),
                       fx_cap('rope', 40, (cx - 2, cy + 3), (cx + 3, cy - 3), 0.35, line=True),
                       fx_ell('lead', 41, (cx + 3, cy + 1), 1.0, 1.0, line=True)]
        cut.append((6, {'fx': pieces}))
    A['net_cut'] = dict(loop=False, frames=cut)
    A['bar'] = dict(loop=True, frames=[(60, {'fx': fx_barrier(False)})])
    A['bar_warn'] = dict(loop=True, frames=[(8, {'fx': fx_barrier(True)}), (8, {'fx': fx_barrier(False)})])
    A['bar_slam'] = dict(loop=False, frames=[(5, {'fx': fx_barrier(True, 1)}), (8, {'fx': fx_barrier(True, 2)}),
                                             (8, {'fx': fx_barrier(False)})])
    A['sealbolt'] = dict(loop=True, frames=[(4, {'fx': fx_bolt(0)}), (4, {'fx': fx_bolt(1)})])
    A['ledger_drop'] = dict(loop=False, frames=[(5, {'fx': fx_ledger(-14, -30)}), (5, {'fx': fx_ledger(-7, 40)}),
                                                (8, {'fx': fx_ledger(-2.6, 8, True)})])
    smoke = lambda k: [fx_ell('smoke', 35, (2.0 + 1.0 * k, -7.0 - 3.0 * k), 1.6 + 0.4 * k, 1.4 + 0.3 * k),
                       fx_ell('smoke', 35, (3.6 - 0.6 * k, -12.0 - 2.0 * k), 1.2, 1.0)]
    A['ledger'] = dict(loop=True, frames=[(20, {'fx': fx_ledger(-2.6, 8, True) + smoke(0)}),
                                          (20, {'fx': fx_ledger(-2.6, 8, True) + smoke(1)})])
    box = FX_BOX
    for L in range(40, 201, 20):
        A['aim%d' % L] = dict(loop=True, frames=[(60, {'img': fx_aim(L, box)})])
    return A


FX_BOX = (-110, -100, 330, 110)


def _fx():
    return FxSheet(), fx_anims(), {}


# ================================================================== registry
def _tagblade():
    F = build_tagblade()
    return F, anims_tagblade(F), dict(range={'tags': 2.3, 'thrust': 3.0})


def _netter():
    F = build_netter()
    return F, anims_netter(F), dict(range={'knife': 1.8})


def _sealbow():
    F = build_sealbow()
    return F, anims_sealbow(F), dict(range={'kick': 1.5})


def _sackhound():
    return build_sackhound(), sackhound_anims(), dict(range={'dash': 5.0, 'bite': 1.5})


def _warden():
    F = build_warden()
    return F, anims_warden(F), dict(range={'tags': 3.5, 'chain': 5.0, 'chop': 4.0})


SHEETS = {
    'fx_c5': ('fx', _fx, FX_BOX),
    'boss_warden': ('fig', _warden, (-90, -150, 260, 160)),
    'mob_sackhound': ('beast', _sackhound, (-36, -40, 76, 44)),
    'mob_tagblade': ('fig', _tagblade, (-70, -70, 150, 80)),
    'mob_netter': ('fig', _netter, (-70, -80, 150, 90)),
    'mob_sealbow': ('fig', _sealbow, (-70, -70, 150, 80)),
}
