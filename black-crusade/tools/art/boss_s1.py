# Cycle 2 chapter 1 (K-GAT, thirty years after): the new commander of the grey gate and his two fixed loaders.
#
#   boss_loader  K-GAT-B03 탄약 장전 감독관   2.3 m: slotted visor, thick fire-proof apron, huge bronze-tipped ram-rod,
#                                              ammo-barrel back pack (lid, pale straps, a folding shoulder crossbow)
#   fx_s1        the two fixed loaders (idle / lit warning / firing / jammed / low cover), the bolt, the rolling keg,
#                the aim line, the dust of a broken keg
#
# Humans are built on mobs_human.Fig (scaled humanoid rig); nothing in the shared modules is modified. The
# palette is sooty grey, scorched leather, dull bronze, pale straps - no bright red / orange in the characters
# (warning lamps and the aim line are attack warnings and use the warning red on purpose).
import math
import mobs_human as mh
from mobs_human import (Fig, Q, stance, breathe, walk_cycle, hurt_pair, std_stagger, T, legs, arms, attack, M, C4, C5)
from mobs_beast import fxshape
from rig import Character, Skeleton
import mobs_c5 as c5

PX_PER_M = 25.5


def mats_loader():
    m = c5.mats_smuggler()
    m['apron'] = M(['#14110f', '#26211c', '#3b342b', '#524839', '#6b5f4b'], cut=C5, amb=0.26)
    m['aprond'] = M(['#0f0d0b', '#1d1916', '#2c261f', '#3d352a'], cut=C4, amb=0.22)
    m['scorch'] = M(['#0b0a09', '#171412', '#241f1b'], cut=[0.4, 0.8])
    m['soot'] = M(['#111216', '#1f2127', '#31343d', '#454955', '#5b6070'], cut=C5, amb=0.22)
    m['bronze'] = M(['#2a1d10', '#52391a', '#7c5a2b', '#a47e41', '#c8a35f', '#e0c27f'], cut=[0.2, 0.4, 0.58, 0.78, 0.95],
                    spec=0.45, shine=9, rim=0.3, amb=0.24)
    m['barrel'] = M(['#1a120c', '#32231a', '#4d3825', '#6a4f35', '#876947'], cut=C5)
    m['strap'] = M(['#4a463d', '#7a7466', '#a8a28f', '#cdc8b4', '#e4e0cf'], cut=C5, amb=0.34)
    m['lamp_off'] = M(['#2b2a24', '#3d3b32', '#55524a'], cut=[0.5, 0.8], amb=0.4)
    return m


# ================================================================== the commander
def band(F, bone, z, p0, p1, w, mat='strap', **kw):
    """a flat strap between two reference points"""
    return F.cap(bone, mat, z, p0, p1, w, flat_shade=1, **kw)


def build_commander():
    F = Fig(mats_loader(), sx=1.5, sy=1.24)
    A = F.cap; E = F.ell; Pl = F.poly
    W = F.W
    # extra bones: pack lid (hinged at the pack's top back edge), folding crossbow arm
    F.bone('lid', 'back', (-15.0, -43.5))
    F.bone('xb', 'back', (-9.0, -33.0))
    # ---- back pack: two tall barrels, hoops, a seal tag, the lid; contents show when the lid is up
    for k, (x0, x1) in enumerate(((-15.0, -10.6), (-10.6, -6.2))):
        Pl('back', 'barrel', 8 + 0.1 * k, [(x0, -43.0), (x1, -43.0), (x1, -23.0), (x0, -23.0)], bevel=0.9, group='pack', dim=0.1 * (1 - k))
        for y in (-40.0, -33.0, -26.0):
            Pl('back', 'iron', 8.3 + 0.1 * k, [(x0 - 0.2, y - 0.7), (x1 + 0.2, y - 0.7), (x1 + 0.2, y + 0.7), (x0 - 0.2, y + 0.7)],
               bevel=0.3, group='pack', dim=0.1 * (1 - k), line=False)
        for yy in (-37.0, -30.0):
            A('back', 'dark', 8.2 + 0.1 * k, (x0 + 0.6, yy), (x1 - 0.5, yy), 0.12, line=False, group='pack', flat_shade=1)
    Pl('back', 'iron', 8.6, [(-15.6, -44.0), (-5.6, -44.0), (-5.6, -42.0), (-15.6, -42.0)], bevel=0.5, group='pack')
    Pl('back', 'iron', 8.6, [(-15.6, -24.0), (-5.6, -24.0), (-5.6, -22.0), (-15.6, -22.0)], bevel=0.5, group='pack')
    # open barrel tops (shown when the lid is up): shell nose caps in a dark slot
    for k, x in enumerate((-12.8, -8.4)):
        E('back', 'dark', 8.7, (x, -43.2), 2.0, 0.8, group='contents', line=False)
        E('back', 'bronze', 8.8, (x, -44.4), 1.5, 1.4, group='contents')
        E('back', 'bronze', 8.8, (x + 0.1, -46.6), 1.1, 1.5, group='contents')
        A('back', 'iron', 8.9, (x, -46.0), (x, -42.8), 0.22, group='contents', line=False)
    # lid (bone 'lid'): a thick plate, drawn closed along the top
    Pl('lid', 'apron', 9.0, [(-15.6, -44.0), (-5.4, -44.0), (-5.4, -46.2), (-15.6, -46.2)], bevel=0.8, group='lidg')
    Pl('lid', 'iron', 9.1, [(-15.6, -45.6), (-5.4, -45.6), (-5.4, -46.4), (-15.6, -46.4)], bevel=0.3, group='lidg', line=False)
    E('lid', 'brass', 9.3, (-6.4, -45.1), 0.5, 0.5, line=False, group='lidg')
    # pale straps over the shoulder, always on
    band(F, 'torso', 20.9, (-5.6, -43.4), (3.8, -36.2), 0.9, group='sling')
    band(F, 'torso', 20.9, (3.8, -36.2), (-3.0, -23.6), 0.9, group='sling')
    # unfurled straps (aim pose): long pale ribbons from the pack top out over the shoulder
    for k, dy in enumerate((0.0, 1.6)):
        Pl('back', 'strap', 9.4 + 0.02 * k, [(-9.0, -43.6 + dy), (-4.0, -45.4 + dy), (3.0, -42.0 + dy), (10.0, -40.2 + dy),
                                             (10.0, -38.9 + dy), (3.0, -40.6 + dy), (-4.0, -44.0 + dy), (-9.0, -42.3 + dy)],
           bevel=0.4, group='unfurl')
    # shoulder crossbow on a folding arm (shown in aim poses): arm up from the pack, stock forward over the near shoulder
    A('xb', 'iron', 41.4, (-9.0, -18.0), (-9.0, -26.6), 1.2, group='xbow')
    A('xb', 'iron', 41.5, (-9.0, -26.6), (-2.0, -25.4), 0.9, group='xbow')
    Pl('xb', 'wood', 41.6, [(-2.4, -27.4), (13.0, -27.0), (13.8, -23.6), (-2.4, -22.8)], bevel=0.6, group='xbow')
    Pl('xb', 'iron', 41.7, [(12.4, -26.6), (17.4, -25.4), (17.6, -24.4), (12.4, -24.2)], bevel=0.3, group='xbow')
    A('xb', 'iron', 41.7, (10.8, -34.4), (10.8, -16.0), 0.9, group='xbow')       # the bow limbs, edge on
    A('xb', 'strap', 41.8, (10.8, -32.6), (13.2, -25.6), 0.12, group='xbow', line=False, flat_shade=1)
    A('xb', 'strap', 41.8, (10.8, -17.6), (13.2, -24.6), 0.12, group='xbow', line=False, flat_shade=1)
    E('xb', 'dark', 41.9, (3.0, -25.1), 1.2, 0.5, group='xbow', line=False)
    E('xb', 'lamp_off', 41.9, (6.6, -27.0), 0.7, 0.7, group='xbow')
    # ---- the keg he holds for the roll (hidden unless a pose shows it)
    # (drawn on the near hand: world-relative to the hand via W())
    # ---- far leg + arm, legs: sooty trousers, iron knee plates, thick boots
    legs(F, 'soot', 'soot', 'leather', knee='iron', cuff='leatherd', rth=(3.1, 2.7), rsh=(2.7, 2.3), big_boot=1.3)
    arms(F, 'soot', 'leatherd', 'leather', near=False, rup=(2.5, 2.2), rfo=(2.3, 2.1))
    E('handB', 'leather', 8.6, (-0.9, -19.8), 2.6, 2.7, dim=mh.FAR)
    A('foreB', 'leatherd', 8.5, (-1.3, -24.6), (-1.0, -21.4), 2.7, dim=mh.FAR, line=False)
    # ---- torso: soot gambeson under the apron; collar
    Pl('torso', 'soot', 19, [(-6.2, -38.4), (2.6, -38.8), (5.8, -35.0), (6.4, -29.6), (5.4, -23.2), (-5.2, -23.2), (-6.8, -29.0),
                             (-7.0, -34.6)], bevel=3.0)
    Pl('torso', 'aprond', 19.4, [(-6.0, -38.2), (-2.6, -38.6), (-2.2, -23.6), (-5.0, -23.6), (-6.6, -29.0)], bevel=1.0, line=False)
    # belt, tool loops, shackle, the lit lantern is off (an unlit lamp of the monopoly)
    Pl('pelvis', 'soot', 18.5, [(-5.2, -25.0), (4.6, -25.0), (5.2, -17.6), (-5.4, -17.6)], bevel=1.6)
    Pl('pelvis', 'leather', 21, [(-5.6, -26.2), (5.6, -26.2), (5.8, -22.6), (-5.7, -22.6)], bevel=1.0)
    E('pelvis', 'bronze', 21.4, (3.4, -24.4), 1.2, 1.1, line=False)
    # ---- the apron: a big bib on the chest (torso) and a long skirt over the thighs (tabard), scorched edges, rivets
    Pl('torso', 'apron', 26, [(-4.4, -38.0), (4.6, -37.6), (6.6, -35.0), (6.8, -29.0), (6.2, -23.0), (-4.6, -23.0), (-5.4, -29.0)],
       bevel=2.2)
    Pl('torso', 'aprond', 26.2, [(-4.0, -37.6), (-3.4, -37.4), (-3.4, -24.0), (-4.2, -24.0)], bevel=0.5, line=False)
    for (x, y) in ((-3.0, -35.8), (3.8, -35.2), (-3.4, -26.6), (5.2, -26.2)):
        E('torso', 'bronze', 26.5, (x, y), 0.45, 0.45, line=False)
    A('torso', 'scorch', 26.6, (-4.6, -23.4), (6.0, -23.4), 0.5, line=False, flat_shade=1)
    A('torso', 'leatherd', 26.4, (4.8, -37.4), (-3.0, -28.4), 0.6, line=False, flat_shade=1)     # chest strap
    Pl('tabard', 'apron', 27, [(-2.0, -23.6), (6.0, -23.6), (7.4, -13.0), (7.6, -5.4), (5.6, -5.0), (3.6, -6.0), (1.4, -5.2),
                               (-0.6, -6.0), (-2.4, -8.0), (-3.0, -14.0)], bevel=2.4)
    A('tabard', 'scorch', 27.2, (-2.2, -7.6), (7.2, -5.6), 0.7, line=False, flat_shade=1)
    A('tabard', 'aprond', 27.3, (-2.4, -14.0), (7.4, -13.4), 0.4, line=False, flat_shade=1)
    for (x, y) in ((-1.0, -21.4), (5.2, -21.0), (5.6, -9.0), (0.0, -9.6)):
        E('tabard', 'bronze', 27.5, (x, y), 0.4, 0.4, line=False)
    # a patched, worn seal tag hung on the apron (the seizure mark)
    c5.cargo_tag(F, 'tabard', 27.8, 3.0, -18.6, w=2.2, h=3.0, rot=-6, mat='tag', string=True)
    # ---- head: squat helm with a slotted visor, no neck to speak of
    A('head', 'soot', 29, (0.2, -38.6), (0.4, -36.0), 3.0)
    Pl('head', 'iron', 33, [(-5.2, -48.8), (2.2, -49.8), (5.2, -47.8), (6.0, -43.6), (5.8, -38.6), (-5.2, -38.4), (-5.8, -43.6)], bevel=3.0)
    Pl('head', 'dark', 33.4, [(1.0, -46.6), (5.8, -46.2), (5.8, -41.4), (1.2, -41.6)], bevel=0.3)
    for y in (-45.4, -44.0, -42.6):
        A('head', 'iron', 33.6, (1.2, y), (5.8, y + 0.1), 0.34, line=False)                         # the visor slots
    A('head', 'bronze', 33.5, (-5.2, -39.6), (5.6, -39.8), 0.5, line=False)
    A('head', 'iron', 33.5, (-5.0, -47.6), (5.0, -48.2), 0.4, line=False)
    Pl('head', 'leatherd', 33.2, [(-6.2, -47.0), (-3.4, -47.6), (-3.4, -38.6), (-6.4, -39.6)], bevel=0.8)   # neck flap
    # ---- near arm: heavy glove, bronze-banded forearm
    arms(F, 'soot', 'leatherd', 'leather', far=False, rup=(2.6, 2.3), rfo=(2.4, 2.2), bracer='bronze')
    A('foreF', 'leatherd', 40.4, (1.7, -25.0), (2.0, -21.4), 2.8)
    E('handF', 'leather', 42.5, (2.1, -19.6), 2.7, 2.8)
    Pl('armF', 'iron', 41, [(-2.6, -37.6), (3.8, -37.2), (4.2, -31.2), (-2.4, -31.6)], bevel=1.2)
    E('armF', 'bronze', 41.2, (0.8, -36.4), 0.45, 0.45, line=False)
    # ---- the ram-rod (bone weapon, along +x from the hand): leather grip wraps, iron collar, long shaft, bronze tip
    def rod(group):
        A('weapon', 'wood', 42.0, W(-14.0, 0), W(62.0, 0), 1.45, raw=True, group=group)
        for k in range(5):
            A('weapon', 'leatherd', 42.2, W(-10.0 + 2.4 * k, -1.2), W(-9.0 + 2.4 * k, 1.2), 0.5, raw=True, group=group, line=False)
        for x in (12.0, 30.0, 48.0):
            A('weapon', 'iron', 42.3, W(x, -1.8), W(x, 1.8), 0.55, raw=True, group=group, line=False)
        A('weapon', 'bronze', 42.4, W(60.0, 0), W(76.0, 0), 2.3, raw=True, group=group)
        E('weapon', 'bronze', 42.5, W(77.0, 0), 2.2, 2.3, raw=True, group=group)
        E('weapon', 'iron', 42.6, W(78.5, 0), 0.9, 1.2, raw=True, group=group, line=False)
        A('weapon', 'bronze', 42.45, W(58.0, -2.4), W(58.0, 2.4), 0.7, raw=True, group=group, line=False)
    rod('rod')
    F.tip = ('weapon', W(80.0, 0.0), W(30.0, 0))
    F.muzzle = ('xb', F.P(17.8, -24.8))
    # ---- a keg held in the hand for the roll
    for yy in (-4.6, 0.0, 4.6):
        pass
    kb = W(8.0, 2.0)
    Pl('weapon', 'barrel', 42.8, [(kb[0] - 5.0, kb[1] - 7.0), (kb[0] + 5.0, kb[1] - 7.0), (kb[0] + 5.0, kb[1] + 7.0), (kb[0] - 5.0, kb[1] + 7.0)],
       raw=True, bevel=1.4, group='keg')
    for y in (-4.5, 4.5):
        Pl('weapon', 'iron', 42.9, [(kb[0] - 5.4, kb[1] + y - 0.9), (kb[0] + 5.4, kb[1] + y - 0.9), (kb[0] + 5.4, kb[1] + y + 0.9),
                                   (kb[0] - 5.4, kb[1] + y + 0.9)], raw=True, bevel=0.3, group='keg', line=False)
    return F


def anims_commander(F):
    hide0 = ('xbow', 'unfurl', 'contents', 'keg')
    # the rod carried slantwise across the body, tip up and forward; far hand on the shaft
    g = stance(7.5, -7.5, 1.2, torso=5, head=-1, hF=(10.0, -21.0), weapon_=-58, gB=16.0, lid=0, hide=hide0)
    A = {}
    A['idle'] = breathe(g, amp=0.7, ticks=(14, 12, 14, 12))
    wb = Q(g, fF=None, fB=None, hF=(10.0, -22.0), weapon_=-62, torso=6)
    A['walk'] = walk_cycle(wb, step=11, ticks=9, lift=2.0, bob=0.5)
    h = hurt_pair(g, hand=(-2, 1))
    for _, p in h['frames']:
        p['torso'] = g['torso'] + (p['torso'] - g['torso']) * 0.5
        p['head'] = g['head'] + (p['head'] - g['head']) * 0.5
    A['hurt'] = h
    st = std_stagger(g, kneel_hand=(11.0, -14.0), kneel_w=70, reel_w=-30, drop_w=60, extra=dict(hide=hide0, gB=None))
    A['stagger'] = st

    # intro: stands the rod on its tip, locks the seizure tag on the apron, takes the rod up
    i0 = Q(g, weapon_=-90, hF=(12.0, -28.0), gB=14.0, torso=2, head=6, root=(0, 1.0))
    A['intro'] = dict(loop=False, frames=[(30, i0), (24, Q(i0, head=14, torso=8, hF=(8.0, -24.0), gB=None, hB=(4.0, -26.0), root=(0, 1.8))),
                                          (12, Q(i0, head=-2, torso=-4, root=(0, 0.6))), (24, Q(g, torso=8, root=(0, 1.8))), (20, g)])
    # defeat / death
    kn = dict(fF=(8.0, 0.0), fB=(-8.0, 0.4, 72), root=(0, 10.0), torso=10, gB=None, hB=None)
    d0 = Q(g, torso=-14, head=-16, root=(-2, 0.6), hF=(8, -26), weapon_=-30, gB=None)
    d1 = Q(g, **kn, head=16, hF=(12.0, -16.0), weapon_=88)
    d2 = Q(d1, head=26, torso=14, root=(0, 10.6))
    A['defeat'] = dict(loop=False, frames=[(10, d0), (14, d1), (70, d2)])
    A['death'] = dict(loop=False, frames=[(10, d0), (12, d1), (12, Q(d2, torso=34, head=24, hF=(15.0, -8.0), weapon_=20)),
        (60, Q(g, pelvis=84, torso=6, head=12, fF=None, fB=None, legF=-4, shinF=8, footF=40, legB=4, shinB=10, footB=50, hF=None,
               armF=-96, foreF=-14, weapon_=4, armB=-110, foreB=-10, gB=None, root=(6, 20), ground=True, drape=[-4, 6, 4, 10, 12]))])
    # 장전봉 찍기 (W 1.1 / A 0.18 / R 1.3): plants his heels, raises the bronze tip high over the back, slams it down in front
    sa = Q(g, hF=(4.0, -36.0), weapon_=-100, gB=18.0, torso=-4, head=-4, fF=(8.5, 0), fB=(-7.0, 0), root=(-0.5, 1.4))
    sb = Q(sa, hF=(0.0, -44.0), weapon_=-125, torso=-10, head=-8, root=(-1.0, 0.8))
    sc = Q(sb, hF=(-1.0, -46.0), weapon_=-132, torso=-12, root=(-1.0, 0.6))
    s_d0 = Q(g, hF=(16.0, -34.0), weapon_=28, gB=18.0, torso=20, head=2, fF=(13.0, 0), fB=(-6.0, 0.4, 20), root=(3.0, 3.0))
    s_d1 = Q(s_d0, hF=(18.0, -24.0), weapon_=48, torso=26, root=(3.4, 4.0))
    stk = Q(s_d1, torso=28, head=8, root=(3.4, 4.4))
    A['slam'] = attack(T(1.1), T(0.18), T(1.3), [(22, sa), (22, sb), (22, sc)], [(5, s_d0), (6, s_d1)],
                       [(40, stk), (22, Q(stk, hF=(16.0, -26.0), weapon_=40, torso=22, root=(3.0, 3.6))), (16, Q(g, torso=10, root=(1.5, 2.2)))],
                       vel=(0.4, 0))
    # 단발 쇠뇌대 (W 1.5 / A 0.18 / R 0.7): the pale straps unfurl, the shoulder crossbow swings out, a lamp lights, one bolt
    ax = dict(weapon_=-70, hF=(8.0, -26.0), gB=None)
    a0 = Q(g, **ax, hide=('xbow', 'contents', 'keg'), torso=2, head=2)
    a1 = Q(g, **ax, hide=('contents', 'keg', 'xbow', 'unfurl'), torso=0, head=-6, root=(0, 1.0))
    a2 = Q(g, **ax, hide=('contents', 'keg'), head=0, torso=-2, fF=(8.5, 0), fB=(-7.5, 0))
    a3 = Q(a2, head=2, torso=-3, root=(0, 1.6))
    a4 = Q(a2, head=1, torso=-6, root=(-1.0, 1.4))
    r0 = Q(a2, torso=0, root=(0, 1.2))
    A['aim'] = attack(T(1.5), T(0.18), T(0.7), [(24, a0), (20, a1), (24, a2), (22, a3)], [(5, a4), (6, a4)],
                      [(20, r0), (22, Q(a1, hide=('xbow', 'contents', 'keg')))], box=False, tips=False, shoot=4)
    # 비상 장전 연사 (W 1.3 / A 0.7 / R 1.4): hammers the rod butt on the floor twice (left, right) - the loaders answer
    b0 = Q(g, weapon_=-90, hF=(12.0, -34.0), gB=14.0, torso=-4, head=-4, root=(0, 1.0))
    b1 = Q(g, weapon_=-70, hF=(12.0, -26.0), gB=14.0, torso=6, head=2, root=(0, 2.4))
    b2 = Q(b0, hF=(12.0, -36.0), root=(0, 0.6))
    A['barrage'] = attack(T(1.3), T(0.7), T(1.4), [(18, b0), (14, b1), (16, b2), (14, b1), (16, b0)], [(14, b1), (14, b2), (14, b1)],
                          [(40, b0), (44, Q(g, torso=4, root=(0, 1.5)))], box=False, tips=False)
    # 화약 없는 탄통 굴리기 (W 1.2 / A 0.18 / R 1.4): lays a keg on its side, points with his foot, kicks it away; the pack hangs empty
    k0 = Q(g, hide=('xbow', 'unfurl', 'contents', 'rod'), hF=(12.0, -18.0), weapon_=88, gB=None, torso=14, head=8, root=(0, 2.4), fF=(9.0, 0), fB=(-7.0, 0))
    k1 = Q(k0, hF=(14.0, -12.0), torso=20, head=10, root=(0, 3.4))
    k2 = Q(k1, fF=(12.0, 5.0, -20), hF=(14.0, -10.0))
    k3 = Q(k0, fF=(15.0, 0, 0), torso=24, hF=(16.0, -8.0), root=(2.0, 4.0))
    A['roll'] = attack(T(1.2), T(0.18), T(1.4), [(22, k0), (24, k1), (26, k2)], [(5, k3), (6, k3)],
                       [(30, Q(k3, hide=('xbow', 'unfurl', 'contents', 'keg', 'rod'), torso=16)), (54, Q(g, torso=10, root=(1.5, 2.2)))], box=False, tips=False)
    # reload (the opening): turns the pack to the front, the lid flips up, spent shells out, new ones in, lid shut
    ld = lambda **kw: Q(g, hide=('xbow', 'unfurl', 'keg'), weapon_=-30, hF=(10.0, -22.0), gB=None, **kw)
    rl0 = ld(torso=12, head=8, root=(0, 2.0), fF=(8.0, 0), fB=(-7.0, 0))
    rl1 = ld(torso=20, head=14, root=(0, 3.0), lid=-100, fF=(8.0, 0), fB=(-7.0, 0))
    rl2 = Q(rl1, torso=24, head=18, root=(0, 3.6), hB=(-14.0, -38.0), armB=None, foreB=None)
    rl3 = Q(rl2, hB=(-12.0, -44.0), root=(0, 3.2))
    rl4 = Q(rl1, torso=14, head=8, lid=-60)
    A['reload'] = dict(loop=False, frames=[(16, rl0), (24, rl1), (28, rl2), (28, rl3), (28, rl2), (14, rl4), (12, Q(rl0, lid=0, hide=('xbow', 'unfurl', 'contents', 'keg')))])
    # phase 2 cue: lid pops, the remaining shells show, tag locked again, rod up
    A['phase2'] = dict(loop=False, frames=[(14, Q(g, lid=-80, torso=-8, head=-10, weapon_=-100, hF=(8.0, -34.0), gB=16.0)),
                                           (40, Q(g, lid=-90, torso=-4, head=-6, weapon_=-100, hF=(8.0, -34.0), gB=16.0)),
                                           (16, Q(g, lid=0, torso=6, weapon_=-70)), (10, g)])
    for nm in ('reload', 'phase2'):
        pass
    return A


# ================================================================== fx_s1: the two fixed loaders and what they shoot
class FxSheet(c5.FxSheet):
    def __init__(self):
        sk = Skeleton()
        sk.add('root', None, (0, 0), 0)
        self.ch = Character(sk, mats_loader())
        self.skel = sk
        self.tip = None
        self.muzzle = None


fx_cap, fx_ell, fx_poly = c5.fx_cap, c5.fx_ell, c5.fx_poly


def fx_loader(mode, k=0):
    """a fixed loader facing right (muzzle +x), feet at y = 0, 40 px tall. mode: idle / warn / fire / jam / cover"""
    out = []
    low = mode == 'cover'
    H = 22.0 if low else 40.0
    out.append(fx_poly('iron', 20, [(-15, -4), (9, -4), (10, 0), (-16, 0)], bevel=0.8, line=True))                    # base plate
    out.append(fx_poly('tagiron' if False else 'soot', 21, [(-13, -H), (4, -H), (6, -4), (-14, -4)], bevel=1.6, line=True))   # body
    for y in ([-9.0] if low else [-12.0, -24.0, -35.0]):
        out.append(fx_poly('iron', 22, [(-14, y - 1.2), (5, y - 1.2), (5, y + 1.2), (-14, y + 1.2)], bevel=0.4, line=True))
        for x in (-11.0, -3.0):
            out.append(fx_ell('bronze', 22.5, (x, y), 0.6, 0.6))
    if not low:
        # hopper on top with shells, feed chute
        out.append(fx_poly('apron', 23, [(-15, -H - 7), (-2, -H - 7), (-3, -H + 1), (-14, -H + 1)], bevel=1.2, line=True))
        for x in (-12.0, -8.0, -4.5):
            out.append(fx_cap('bronze', 23.5, (x, -H - 6), (x, -H - 1), 1.1, line=True))
        # the barrel rail along +x at 30 px (bolt line)
        out.append(fx_poly('iron', 24, [(4, -32), (17, -31.4), (18, -29.0), (4, -28.0)], bevel=0.6, line=True))
        out.append(fx_cap('dark', 24.5, (13, -30.4), (18, -30.2), 0.7, line=False))
        # warning lamp on the front face
        lit = mode in ('warn', 'fire')
        flick = (k % 2 == 0)
        out.append(fx_ell('iron', 25, (1.0, -22.0), 2.2, 2.2, line=True))
        out.append(fx_ell('warn' if (lit and (flick or mode == 'fire')) else 'lamp_off', 25.5, (1.0, -22.0), 1.4, 1.4))
        # the handle: a crank arm on the front, a grip knob (struck to jam it)
        hx = 0.0 if mode == 'jam' else (2.0 * (k % 2) - 1.0 if mode == 'warn' else 0.0)
        out.append(fx_cap('iron', 26, (5, -14), (9 + hx, -9 + (3 if mode == 'jam' else 0)), 0.9, line=True))
        out.append(fx_ell('leather', 26.5, (9.6 + hx, -8.4 + (3 if mode == 'jam' else 0)), 2.0, 2.0, line=True))
        out.append(fx_ell('bronze', 26.2, (5, -14), 1.3, 1.3, line=True))
        if mode == 'fire':
            out.append(fx_poly('spark', 30, [(18, -30.2), (24, -32.4), (22, -30.2), (24, -28.0)], bevel=0.3))
            out.append(fx_ell('smoke', 31, (23.0, -31.0), 2.4, 1.8))
        if mode == 'jam':
            for (x, y, dx, dy) in ((10, -13, 2.6, -3), (12, -11, 3.6, -1), (9, -16, 1.0, -3.6)):
                out.append(fx_cap('spark', 31, (x, y), (x + dx, y + dy), 0.4))
            out.append(fx_poly('white', 27, [(2.5, -40), (4, -36), (1, -33)], bevel=0.3)) if False else None
    else:
        out.append(fx_poly('iron', 24, [(-14, -H - 1), (6, -H - 1), (6, -H + 2), (-14, -H + 2)], bevel=0.6, line=True))
    return [o for o in out if o is not None]


def fx_keg(k):
    """a keg rolling on its side (4 frames): circle with staves, hoops, a spin mark"""
    out = [fx_ell('barrel', 30, (0, -8), 8.0, 8.0, line=True), fx_ell('iron', 30.5, (0, -8), 8.0, 8.0, line=False, flat_shade=1),
           fx_ell('barrel', 31, (0, -8), 7.0, 7.0, line=True)]
    for q in range(3):
        a = math.radians(k * 22.5 + q * 60)
        out.append(fx_cap('dark', 31.4, (-6.5 * math.cos(a), -8 - 6.5 * math.sin(a)), (6.5 * math.cos(a), -8 + 6.5 * math.sin(a)),
                          0.3, flat_shade=1))
    out.append(fx_ell('bronze', 31.8, (3.4 * math.cos(math.radians(k * 22.5)), -8 + 3.4 * math.sin(math.radians(k * 22.5))), 1.1, 1.1))
    return out


def fx_keg_break(k):
    out = []
    for i, (dx, dy, r) in enumerate(((-6, -8, -30), (5, -10, 40), (-2, -14, 10), (8, -4, 80), (-9, -3, -70))):
        c, s_ = math.cos(math.radians(r + 25 * k)), math.sin(math.radians(r + 25 * k))
        cx, cy = dx * (1 + 0.5 * k), dy - 4.0 * k + (1.5 * k * k if dy > -6 else 0)
        out.append(fx_cap('barrel', 30, (cx - 4 * c, cy - 4 * s_), (cx + 4 * c, cy + 4 * s_), 1.0, line=True))
    out.append(fx_cap('iron', 31, (-7 - 2 * k, -6), (7 + 2 * k, -6), 0.6, line=True)) if k < 2 else None
    for i in range(4):
        out.append(fx_ell('smoke', 33, (-8 + 5 * i, -3 - 2 * k), 2.2 + 0.6 * k, 1.5 + 0.4 * k))
    return [o for o in out if o is not None]


def fx_anims():
    A = {}
    A['idle'] = dict(loop=True, frames=[(60, {'fx': fx_loader('idle')})])
    A['warn'] = dict(loop=True, frames=[(6, {'fx': fx_loader('warn', 0)}), (6, {'fx': fx_loader('warn', 1)})])
    A['fire'] = dict(loop=False, frames=[(4, {'fx': fx_loader('fire')}), (10, {'fx': fx_loader('idle')})])
    A['jam'] = dict(loop=True, frames=[(10, {'fx': fx_loader('jam')}), (10, {'fx': fx_loader('jam')})])
    A['cover'] = dict(loop=True, frames=[(60, {'fx': fx_loader('cover')})])
    A['bolt'] = dict(loop=True, frames=[(4, {'fx': c5.fx_bolt(0)}), (4, {'fx': c5.fx_bolt(1)})])
    A['keg'] = dict(loop=True, frames=[(4, {'fx': fx_keg(k)}) for k in range(4)])
    A['keg_break'] = dict(loop=False, frames=[(5, {'fx': fx_keg_break(k)}) for k in range(3)])
    A['aim190'] = dict(loop=True, frames=[(60, {'img': c5.fx_aim(190, FX_BOX)})])
    return A


FX_BOX = (-40, -70, 260, 80)


def _fx():
    return FxSheet(), fx_anims(), {}


# ================================================================== registry
def _commander():
    F = build_commander()
    return F, anims_commander(F), dict(range={'slam': 3.4, 'aim': 7.5, 'roll': 6.0})


SHEETS = {
    'fx_s1': ('fx', _fx, FX_BOX),
    'boss_loader': ('fig', _commander, (-110, -160, 280, 180)),
}
