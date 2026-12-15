# Cycle 2 chapter 4 (B-MKT, thirty years after): the adult Neb and the props of his "shelter".
#
#   boss_neb  B-MKT-B02 성인 네브   1.88 m, 40: the messy black hair of the boy he was (kept, but combed back from one side),
#                                  a neat black coat with a high collar pulled over the jaw, a short straight sword, a hook-ring
#                                  knife in the off hand, a ledger hung from the belt, and on the near wrist a faded cargo tag
#                                  on a cord (the child's tag, worn as a bracelet).
#   fx_s4     the returning hook-ring blade, the debt post (chain + lock; the hostage's side), the entry lamps of the
#             side lanes, the cargo sled, the tether cord, a puff of dust.
#
# Built on mobs_human.Fig like the other cycle-2 bosses; nothing in the shared modules is modified. Palette: coat black-blue,
# tag pale, brass buttons; no bright red / orange on the character (the lamps' warning red is an attack warning on purpose).
import math
import mobs_human as mh
from mobs_human import (Fig, Q, stance, breathe, walk_cycle, hurt_pair, std_stagger, T, legs, arms, attack, M, C4, C5)
from mobs_beast import fxshape
from rig import Character, Skeleton
import mobs_c5 as c5

PX_PER_M = 25.5


def mats_neb():
    m = c5.mats_smuggler()
    m['coat'] = M(['#090a0e', '#12141b', '#1d2029', '#2a2e3a', '#3b4150'], cut=C5, amb=0.24)
    m['coatd'] = M(['#07080b', '#0e1015', '#171a21', '#22252f'], cut=C4, amb=0.22)
    m['lining'] = M(['#0f1226', '#1a2040', '#2a3262', '#3d4888'], cut=C4, amb=0.3)
    m['scarf'] = M(['#14161c', '#232733', '#363c4c', '#4d5568'], cut=C4, amb=0.26)
    m['hairb'] = M(['#07070a', '#121216', '#1e1e24', '#2c2b33'], cut=C4)
    m['tagold'] = M(['#2e2a22', '#544d3c', '#7e745b', '#a39878', '#c2b896'], cut=C5, amb=0.34)
    m['brassd'] = M(['#1d160e', '#3b2c18', '#5e4826', '#87693a', '#ad8d52'], cut=C5, spec=0.35, shine=8)
    m['sheet'] = M(['#4a4638', '#7a735e', '#a89f84', '#cfc6a8'], cut=C4, amb=0.4)
    return m


# ================================================================== the adult Neb
def build_neb():
    F = Fig(mats_neb(), sx=1.0, sy=1.04, skirt=[(-3.0, -23.6), (-4.4, -15.2), (-5.4, -6.8)])
    A = F.cap; E = F.ell; Pl = F.poly
    W = F.W; Wb = F.Wb
    F.bone('ledgerb', 'pelvis', (-3.6, -23.0))
    # ---- back coat panel (tidy, hem straight)
    Pl('skirt0', 'coat', 9, [(-6.4, -24.2), (0.2, -24.2), (-0.2, -14.8), (-7.6, -14.8)], bevel=2.0, group='skirt', dim=0.08)
    Pl('skirt1', 'coat', 9, [(-7.8, -15.6), (-0.2, -15.6), (0.0, -6.8), (-8.4, -6.8)], bevel=2.0, group='skirt', dim=0.08)
    A('skirt1', 'lining', 9.2, (-8.2, -7.4), (-0.2, -7.2), 0.5, group='skirt', line=False, dim=0.08, flat_shade=1)
    # ---- legs: dark trousers, polished plain boots
    legs(F, 'coatd', 'coatd', 'leather', cuff='leatherd', rth=(2.5, 2.1), rsh=(2.1, 1.8))
    arms(F, 'coat', 'coatd', 'leather', near=False, rup=(2.1, 1.9), rfo=(1.9, 1.7))
    # ---- torso: buttoned coat, stiff high collar, belt, small brass buttons
    Pl('torso', 'coat', 19, [(-5.6, -38.2), (2.4, -38.6), (5.2, -35.0), (5.6, -29.6), (4.8, -23.2), (-4.8, -23.2), (-6.0, -29.0), (-6.2, -34.6)],
       bevel=3.0)
    Pl('torso', 'coatd', 19.4, [(-5.4, -38.0), (-2.4, -38.4), (-2.0, -23.6), (-4.6, -23.6), (-6.0, -29.0)], bevel=1.0, line=False)
    Pl('pelvis', 'coat', 18.5, [(-4.8, -25.0), (4.4, -25.0), (5.0, -17.6), (-5.0, -17.6)], bevel=1.6)
    Pl('pelvis', 'leather', 21, [(-5.0, -26.0), (5.0, -26.0), (5.2, -23.0), (-5.1, -23.0)], bevel=1.0)
    E('pelvis', 'brassd', 21.4, (3.2, -24.4), 0.9, 0.85, line=False)
    # front coat panel (open at the knee), lining shows at the hem
    Pl('tabard', 'coat', 27, [(-1.8, -23.6), (5.0, -23.6), (6.2, -14.0), (6.6, -7.0), (-1.2, -7.8), (-2.4, -14.0)], bevel=2.2)
    A('tabard', 'lining', 27.3, (-1.2, -8.2), (6.4, -7.4), 0.5, line=False, flat_shade=1)
    A('tabard', 'coatd', 27.2, (2.4, -22.8), (2.8, -8.6), 0.35, line=False, flat_shade=1)
    for yy in (-33.6, -30.2, -26.8):
        E('torso', 'brassd', 20.6, (3.4, yy), 0.4, 0.4, line=False)
    # the ledger: a narrow book on a ring at the belt (left hip, far side), pages edge visible
    Pl('ledgerb', 'leatherd', 17.8, [(-5.8, -23.4), (-2.6, -23.4), (-2.4, -15.8), (-6.0, -15.6)], bevel=0.8, group='ledger')
    A('ledgerb', 'sheet', 17.9, (-2.8, -22.6), (-2.7, -16.4), 0.35, line=False, flat_shade=1, group='ledger')
    E('ledgerb', 'brassd', 18.0, (-4.2, -23.8), 0.7, 0.7, group='ledger')
    # ---- head: messy black hair (the boy's), brow in shadow, scarf / high collar over the jaw and nose
    A('head', 'skin', 29, (0.3, -38.8), (0.5, -36.0), 2.1)
    E('head', 'skin', 33, (0.7, -42.4), 3.5, 4.1)
    Pl('head', 'scarf', 33.6, [(-4.4, -41.4), (-1.0, -42.0), (2.6, -41.8), (4.6, -40.8), (4.4, -37.4), (1.4, -36.2), (-4.4, -36.8)], bevel=1.4)
    A('head', 'coatd', 33.7, (-3.6, -39.6), (4.0, -39.2), 0.3, line=False, flat_shade=1)
    E('head', 'eye', 33.9, (2.9, -43.0), 0.45, 0.4, line=False)
    # hair: swept to the back on the far side, a heavy fringe over the near brow, two stray locks
    Pl('head', 'hairb', 34, [(-4.4, -42.6), (-3.6, -46.6), (0.0, -48.2), (3.8, -46.8), (4.4, -45.0), (2.6, -45.2), (0.6, -44.6), (-0.8, -43.6),
                              (-1.6, -40.8), (-3.2, -38.8), (-4.8, -40.0)], bevel=1.4)
    Pl('head', 'hairb', 34.2, [(2.6, -45.6), (4.6, -45.0), (4.2, -43.8), (3.2, -44.2)], bevel=0.6)
    A('head', 'hairb', 34.3, (3.4, -44.4), (4.8, -42.8), 0.35, line=False, flat_shade=1)        # a lock hanging over the eye
    A('head', 'hairb', 34.3, (-3.0, -47.2), (-5.4, -45.4), 0.4, line=False, flat_shade=1)       # a stray tuft at the back
    A('head', 'hairb', 34.3, (-0.6, -48.0), (-1.2, -50.2), 0.3, line=False, flat_shade=1)       # the cowlick
    # ---- near arm: coat sleeve, the faded cargo tag on a cord at the wrist (the child's bracelet)
    arms(F, 'coat', 'coatd', 'leather', far=False, rup=(2.2, 1.95), rfo=(1.95, 1.75))
    A('foreF', 'rope', 40.9, (1.6, -22.9), (2.0, -22.7), 1.15, line=False)                       # the cord ring
    c5.cargo_tag(F, 'foreF', 41.0, 2.3, -22.2, w=1.5, h=2.1, rot=-12, mat='tagold', string=False)
    # ---- the sword: short, straight, plain grip (along +x from the near hand)
    A('weapon', 'leatherd', 41.5, W(-3.0, 0), W(2.0, 0), 0.8, raw=True, group='weapon', line=False)
    E('weapon', 'brassd', 41.6, W(-3.6, 0), 0.9, 0.9, raw=True, group='weapon')
    A('weapon', 'iron', 42.4, W(2.4, -3.0), W(2.4, 3.0), 0.65, raw=True, group='weapon')
    Pl('weapon', 'blade', 42.2, [W(2.8, -1.5), W(20.0, -1.3), W(23.4, 0), W(20.0, 1.3), W(2.8, 1.5)], raw=True, bevel=1.3, group='weapon')
    A('weapon', 'blade', 42.3, W(4.0, 0), W(18.0, 0), 0.28, raw=True, group='weapon', line=False, flat_shade=2)
    F.tip = ('weapon', W(23.4, 0), W(2.8, 0))
    # ---- the hook-ring knife in the far hand (bone 'shield', group 'hook'): ring pommel, grip, straight blade, hooked tip
    E('shield', 'iron', 36, Wb(-4.6, 0), 2.0, 2.0, raw=True, group='hook')
    E('shield', 'dark', 36.1, Wb(-4.6, 0), 1.0, 1.0, raw=True, group='hook', line=False)
    A('shield', 'leatherd', 36.2, Wb(-3.0, 0), Wb(1.2, 0), 0.8, raw=True, group='hook', line=False)
    A('shield', 'iron', 36.4, Wb(1.6, -2.4), Wb(1.6, 2.4), 0.6, raw=True, group='hook')
    Pl('shield', 'blade', 36.3, [Wb(2.0, -1.2), Wb(15.0, -1.1), Wb(17.6, 0.6), Wb(17.8, 3.6), Wb(16.2, 3.6), Wb(15.2, 1.3), Wb(2.0, 1.2)],
       raw=True, bevel=1.0, group='hook')
    A('shield', 'blade', 36.5, Wb(3.4, 0), Wb(13.0, 0), 0.24, raw=True, group='hook', line=False, flat_shade=2)
    # ---- the tether cord (shown when he holds a hostage): from the far fist forward, pale tag on the end
    A('shield', 'rope', 36.6, Wb(0.0, 0.4), Wb(15.0, 3.0), 0.5, raw=True, group='cord')
    c5.cargo_tag(F, 'shield', 36.8, Wb(15.2, 2.6)[0], Wb(15.2, 2.6)[1] - 0.4, w=2.0, h=2.8, rot=-6, mat='tagold', string=False, group='cord')
    # ---- a page of the ledger torn in two (phase 3 cue), far hand
    Pl('shield', 'sheet', 37.0, [Wb(2.0, -6.6), Wb(9.0, -7.4), Wb(9.6, -1.0), Wb(2.4, -0.4)], raw=True, bevel=0.5, group='page')
    Pl('shield', 'sheet', 37.1, [Wb(9.8, -8.0), Wb(15.0, -9.2), Wb(15.6, -2.4), Wb(10.2, -1.6)], raw=True, bevel=0.5, group='page')
    return F


def anims_neb(F):
    HID = ('cord', 'page')
    # guard: sword up-forward in the near hand, hook knife low in the far hand, weight on the back foot
    g = stance(6.5, -6.5, 1.0, torso=4, head=-2, hF=(9.0, -24.0), weapon_=-32, hB=(5.5, -21.5), shield_=-4, hide=HID)
    A = {}
    A['idle'] = breathe(g, amp=0.7, ticks=(14, 12, 14, 12))
    wb = Q(g, hF=(8.0, -23.0), weapon_=-40, torso=6)
    A['walk'] = walk_cycle(wb, step=12, ticks=7, lift=2.2, bob=0.5)
    h = hurt_pair(g, hand=(-2, 1))
    A['hurt'] = h
    A['stagger'] = std_stagger(g, kneel_hand=(10.0, -13.0), kneel_w=64, reel_w=-30, drop_w=52, extra=dict(hide=HID, shield_=20))
    # intro: standing easy; the near wrist turns so the tag shows; the sword comes up
    i0 = Q(g, hF=(3.0, -19.0), weapon_=70, hB=(0.0, -20.0), shield_=80, torso=-2, head=0, root=(0, 0.4))
    i1 = Q(i0, hF=(5.0, -24.0), weapon_=40, head=8, torso=2)
    A['intro'] = dict(loop=False, frames=[(40, i0), (30, i1), (20, Q(g, torso=-2, head=2, root=(0, 0.6))), (24, g)])
    # defeat: drops to a knee, the sword on the floor, the tagged wrist held
    kn = dict(fF=(8.0, 0.0), fB=(-8.0, 0.4, 72), root=(0, 10.0), torso=12, gB=None, hB=(2.0, -16.0), shield_=60, hF=(6.0, -14.0), weapon_=76)
    d0 = Q(g, torso=-14, head=-14, root=(-2, 0.6), weapon_=-10, hF=(8, -26))
    d1 = Q(g, **kn, head=14)
    d2 = Q(d1, head=24, torso=16, root=(0, 10.6), hF=(5.0, -12.0))
    A['defeat'] = dict(loop=False, frames=[(10, d0), (14, d1), (70, d2)])
    A['death'] = dict(loop=False, frames=[(10, d0), (12, d1), (12, Q(d2, torso=36, head=24, hF=(14.0, -8.0), weapon_=20)),
        (60, Q(g, pelvis=84, torso=6, head=12, fF=None, fB=None, legF=-4, shinF=8, footF=40, legB=4, shinB=10, footB=50, hF=None, hB=None,
               armF=-96, foreF=-14, weapon_=4, armB=-110, foreB=-10, shield_=10, root=(6, 19), ground=True, drape=[-4, 6, 4, 10, 12]))])

    # 빚진 두 걸음 (W 0.75 / A 0.15 / R 0.65): the bracelet swings, the tip stops twice, a short dash and a cut
    t0 = Q(g, hF=(7.0, -29.0), weapon_=-70, torso=-2, head=0, root=(0, 1.4), fF=(7.0, 0), fB=(-7.0, 0))
    t1 = Q(g, hF=(10.0, -21.0), weapon_=22, torso=6, head=2, root=(0.6, 1.8), fF=(9.0, 0), fB=(-7.0, 0))      # first stop: tip low
    t2 = Q(g, hF=(12.0, -22.0), weapon_=14, torso=10, head=4, root=(1.2, 2.2), fF=(10.5, 0), fB=(-6.0, 0.3, 10))   # second stop
    c0 = Q(g, hF=(19.0, -26.0), weapon_=-4, torso=20, head=6, root=(2.0, 3.0), fF=(14.0, 0.5, -8), fB=(-5.0, 1.0, 20))
    c1 = Q(g, hF=(16.0, -17.0), weapon_=38, torso=24, head=8, root=(2.4, 3.6), fF=(14.5, 0), fB=(-4.0, 0.6, 20))
    A['two'] = attack(T(0.95), T(0.15), T(0.7), [(16, t0), (14, t1), (15, t2)], [(5, c0), (4, c1)],
                      [(20, Q(c1, torso=18, hF=(14.0, -18.0), weapon_=30)), (19, Q(g, torso=8, root=(1.0, 2.0)))], vel=(0.4, 0))
    # 돌아온 고리 (W 0.95 / A 0.15 / R long): the ring knife held flat at his side, thrown level, hand open while it flies, caught
    r0 = Q(g, hB=(8.0, -23.0), shield_=0, hF=(7.0, -24.0), weapon_=-50, torso=0, head=0, root=(0, 1.4))
    r1 = Q(g, hB=(6.5, -23.5), shield_=0, hF=(7.0, -24.0), weapon_=-50, torso=-6, head=2, root=(-0.6, 1.8))
    r2 = Q(g, hB=(5.0, -24.0), shield_=0, hF=(7.0, -24.0), weapon_=-50, torso=-10, head=3, root=(-1.0, 2.0))
    th = Q(g, hB=(17.0, -24.5), shield_=-2, hF=(7.0, -24.0), weapon_=-50, torso=10, head=0, hide=HID + ('hook',), root=(1.4, 2.6), fF=(9.0, 0), fB=(-7.5, 0))
    th2 = Q(th, torso=12, hB=(19.0, -24.5), root=(1.6, 2.8))
    A['ring'] = attack(T(0.95), T(0.15), T(1.35), [(20, r0), (20, r1), (17, r2)], [(5, th), (4, th2)],
                       [(22, th2), (24, Q(th2, hB=(17.0, -24.0), torso=8)), (14, Q(g, hB=(10.0, -23.0), shield_=0, hide=HID, torso=8)), (21, Q(g, root=(0, 1.4)))],
                       box=False, tips=False)
    # 닫힌 거래 (W 1.5 / A 0.15 / R 1.1): points to one side lamp three times, stamps the ledger shut
    p0 = Q(g, hF=(14.0, -30.0), weapon_=-80, torso=-2, head=-2, root=(0, 1.2))
    p1 = Q(g, hF=(15.0, -33.0), weapon_=-92, torso=-5, head=-4, root=(-0.4, 1.0))
    A['close'] = attack(T(1.5), T(0.15), T(1.1), [(24, p0), (12, p1), (12, p0), (12, p1), (12, p0), (18, p1)],
                        [(9, Q(g, hF=(12.0, -18.0), weapon_=60, torso=14, head=8, root=(1.0, 2.6)))],
                        [(16, Q(g, hF=(9.0, -16.0), weapon_=40, hB=(-2.0, -19.0), shield_=80, torso=16, head=18, root=(0.6, 2.4), hide=HID)),
                         (30, Q(g, hF=(9.0, -16.0), weapon_=40, hB=(-2.0, -19.0), shield_=80, torso=18, head=22, root=(0.6, 2.4), hide=HID)),
                         (20, Q(g, torso=8, root=(0.6, 1.8)))], box=False, tips=False)
    # 구조자의 빈자리 (W 1.05 / A 0.15 / R 1.3): turns away as if leaving (back to the knight), then the wrist twists and he thrusts back
    v0 = Q(g, torso=-14, head=-12, root=(-1.2, 1.2), hF=(0.0, -24.0), weapon_=-120, hB=(-5.0, -22.0), shield_=-30, fF=(2.0, 0, -10), fB=(-9.0, 0))
    v1 = Q(v0, torso=-20, head=-18, root=(-2.2, 1.0), hF=(-8.0, -26.0), weapon_=170, fF=(0.0, 0), fB=(-11.0, 0))
    v2 = Q(v1, hF=(-10.0, -27.0), weapon_=-150, root=(-2.4, 1.0))          # the wrist turns forward
    vt = Q(g, torso=30, head=10, hF=(26.0, -24.0), weapon_=0, root=(3.0, 3.4), fF=(16.0, 0.5, -10), fB=(-4.0, 1.0, 22))
    vt2 = Q(vt, torso=34, hF=(28.0, -23.0), root=(3.4, 3.8))
    A['void'] = attack(T(1.05), T(0.15), T(1.3), [(18, v0), (20, v1), (14, v2), (11, Q(v2, torso=-6, head=0, root=(0, 2.0)))],
                       [(5, vt), (4, vt2)],
                       [(30, Q(vt2, torso=30)), (28, Q(vt2, torso=22, hF=(20.0, -20.0), weapon_=14)), (20, Q(g, torso=10, root=(1.4, 2.4)))])
    # 남은 장부 (W 1.3 / A 0.15 / R 1.2): the hook knife on the ledger ring, he kneels and pulls two chains along the floor
    l0 = Q(g, hB=(-3.0, -22.0), shield_=40, hF=(6.0, -22.0), weapon_=-40, torso=4, head=2, root=(0, 1.4))
    l1 = Q(g, hB=(-4.0, -20.0), shield_=60, hF=(7.0, -20.0), weapon_=-10, torso=14, head=8, root=(0, 4.0), fF=(8.0, 0), fB=(-6.0, 0))
    l2 = Q(g, hB=(10.0, -7.0), shield_=30, hF=(11.0, -9.0), weapon_=40, torso=26, head=14, root=(1.0, 8.0), fF=(9.0, 0), fB=(-6.0, 0.6, 50))
    l3 = Q(l2, hB=(13.0, -5.0), hF=(14.0, -6.0), torso=30, root=(1.6, 8.6))
    A['ledger'] = attack(T(1.3), T(0.15), T(1.2), [(16, l0), (24, l1), (20, l2), (18, l3)], [(9, Q(l3, hB=(-9.0, -6.0), hF=(-6.0, -7.0), torso=24))],
                         [(24, Q(l3, hB=(14.0, -5.0), hF=(-7.0, -6.0), torso=26)), (28, Q(l2, torso=20)), (20, Q(g, torso=10, root=(0.6, 2.0)))],
                         box=False, tips=False)
    # 인질 방패 (the hostage device): hauls the tether, holds the hostage in front of him, sword over the shoulder
    h0 = Q(g, hB=(6.0, -24.0), shield_=-10, hF=(3.0, -22.0), weapon_=-25, torso=4, hide=('page',), root=(0, 1.4))
    h1 = Q(g, hB=(2.0, -25.0), shield_=-6, hF=(3.0, -22.0), weapon_=-25, torso=-8, head=-2, hide=('page',), root=(-0.6, 1.8), fF=(6.0, 0), fB=(-8.0, 0))
    h2 = Q(g, hB=(11.0, -24.0), shield_=-4, hF=(2.0, -21.0), weapon_=-28, torso=2, head=0, hide=('page',), root=(0, 1.8), fF=(6.0, 0), fB=(-8.0, 0))
    A['haul'] = dict(loop=False, frames=[(14, h0), (16, h1), (14, Q(h1, hB=(0.0, -25.0), torso=-12)), (10, h2)])
    A['hold'] = dict(loop=True, frames=[(16, h2), (16, Q(h2, root=(0, 2.4), head=-2, hB=(11.0, -23.5))), (16, h2), (16, Q(h2, root=(0, 1.2), hB=(11.5, -24.5)))])
    # the cord cut: the tether snaps back, he reels
    A['snap'] = dict(loop=False, frames=[(5, Q(h2, hB=(2.0, -28.0), torso=-18, head=-14, root=(-2.5, 0.8), fF=(8.0, 1.5, -10))),
                                         (12, Q(g, hB=(-2.0, -22.0), torso=-14, head=-10, weapon_=-60, hide=HID, root=(-2.0, 0.6))),
                                         (24, Q(g, torso=-8, head=-6, hide=HID, root=(-1.0, 1.0)))])
    # phase 2 cue: the tagged wrist touches the sword's hilt
    A['phase2'] = dict(loop=False, frames=[(14, Q(g, hF=(6.0, -22.0), weapon_=-70, hB=(4.0, -20.0), torso=2, head=6)),
                                           (30, Q(g, hF=(4.0, -20.0), weapon_=-62, hB=(3.0, -19.0), torso=6, head=14, root=(0, 1.8))),
                                           (16, Q(g, hF=(7.0, -23.0), weapon_=-40, torso=6, head=2)), (8, g)])
    # phase 3 cue: tears a page out of the ledger and pulls the sleeve over the tag
    pg = dict(hB=(6.0, -24.0), shield_=-15, hF=(5.0, -22.0), weapon_=-60)
    A['phase3'] = dict(loop=False, frames=[(14, Q(g, hB=(-2.0, -22.0), shield_=40, torso=6, head=6, root=(0, 1.6), hF=(5.0, -22.0), weapon_=-60)),
                                           (16, Q(g, **pg, hide=('cord',), torso=8, head=10, root=(0, 2.0))),
                                           (22, Q(Q(g, **pg), hide=('cord',), hB=(8.0, -26.0), torso=-4, head=-6, root=(-0.6, 1.2))),
                                           (18, Q(g, hB=(8.0, -20.0), shield_=-5, hF=(2.0, -21.0), weapon_=-60, hide=HID, torso=6, head=2, root=(0, 1.4))),
                                           (10, g)])
    return A


# ================================================================== fx_s4: the hook blade, the debt posts, lamps, sled, tether
class FxSheet(c5.FxSheet):
    def __init__(self):
        sk = Skeleton()
        sk.add('root', None, (0, 0), 0)
        self.ch = Character(sk, mats_neb())
        self.skel = sk
        self.tip = None
        self.muzzle = None


fx_cap, fx_ell, fx_poly = c5.fx_cap, c5.fx_ell, c5.fx_poly


def fx_hook(k):
    """the thrown hook-ring knife, flat, pointing +x; centre at the origin (y -6)"""
    y = -6.0
    out = [fx_ell('iron', 30, (-13, y), 2.4, 2.4, line=True), fx_ell('dark', 30.2, (-13, y), 1.2, 1.2),
           fx_cap('leatherd', 30.4, (-11, y), (-6, y), 0.9, line=False),
           fx_cap('iron', 30.6, (-5.6, y - 2.6), (-5.6, y + 2.6), 0.7, line=True),
           fx_poly('blade', 30.5, [(-5.0, y - 1.3), (8.0, y - 1.2), (11.0, y + 0.6), (11.2, y + 3.8), (9.6, y + 3.8), (8.4, y + 1.4), (-5.0, y + 1.3)],
                   bevel=1.0, line=True),
           fx_cap('blade', 30.7, (-3.0, y), (6.0, y), 0.25, flat_shade=2)]
    if k % 2:
        out.append(fx_cap('white', 31, (0.0, y - 0.2), (5.0, y - 0.2), 0.3))
    return out


def fx_post(mode, k=0):
    """a debt post facing the arena (feet at y = 0): iron-banded timber, a chain ring, a hanging lock plate with a tag.
    modes: idle (locked), lit (the hostage is on the cord: the lock pulses pale), cut (lock broken, chain slack), empty (no prisoner)"""
    out = []
    out.append(fx_poly('wood', 20, [(-4.5, 0), (4.5, 0), (3.6, -46), (-3.6, -46)], bevel=1.2, line=True))
    out.append(fx_poly('iron', 20.5, [(-4.8, -10), (4.8, -10), (4.6, -8), (-4.8, -8)], bevel=0.4, line=True))
    out.append(fx_poly('iron', 20.5, [(-4.2, -34), (4.2, -34), (4.0, -32), (-4.2, -32)], bevel=0.4, line=True))
    out.append(fx_ell('iron', 21, (0.0, -46.0), 4.6, 1.8, line=True))
    out.append(fx_cap('rope', 21.5, (-3.0, -44.0), (3.0, -44.0), 0.5, line=False))
    # the chain ring on the front
    cut = mode == 'cut'
    ly = -22.0
    if mode in ('idle', 'lit', 'cut'):
        # chain hanging towards the arena (+x) to the hostage's collar
        pts = [(4.0, -30.0), (9.0, -28.0), (13.0, -25.0), (16.0, -20.0)] if not cut else [(4.0, -30.0), (6.0, -22.0), (6.0, -14.0), (8.0, -6.0)]
        for a, b in zip(pts, pts[1:]):
            out.append(fx_cap('iron', 22, a, b, 0.7, line=True))
        for p in pts[1:-1]:
            out.append(fx_ell('lead', 22.5, p, 1.1, 1.1, line=False))
    else:
        for a, b in (((4.0, -30.0), (6.0, -22.0)), ((6.0, -22.0), (5.0, -14.0))):
            out.append(fx_cap('iron', 22, a, b, 0.7, line=True))
    # the lock plate with its tag
    lit = mode == 'lit'
    flick = (k % 2 == 0)
    if mode != 'cut':
        out.append(fx_poly('brass', 23, [(-2.8, ly - 5.0), (2.8, ly - 5.0), (3.0, ly + 2.0), (0.0, ly + 4.0), (-3.0, ly + 2.0)], bevel=1.0, line=True))
        out.append(fx_ell('dark', 23.5, (0.0, ly - 1.0), 0.8, 1.0, line=False))
        if lit:
            out.append(fx_ell('white' if flick else 'lamp', 23.8, (0.0, ly - 1.0), 1.5, 1.7, line=False))
            for (x, y) in ((-4.2, ly - 4.0), (4.0, ly - 5.0), (4.6, ly + 1.0)):
                out.append(fx_cap('spark', 24, (x, y), (x * 1.2, y - 1.4), 0.3))
    else:
        out.append(fx_poly('brass', 23, [(-2.8, ly - 5.0), (-0.2, ly - 5.0), (-0.6, ly + 0.5), (-3.0, ly + 2.0)], bevel=0.8, line=True))
        out.append(fx_poly('brass', 23, [(1.6, ly + 5.0), (4.6, ly + 4.0), (4.8, ly + 7.0), (2.0, ly + 8.0)], bevel=0.8, line=True))
        out.append(fx_cap('spark', 24, (0.5, ly - 1.0), (2.5, ly - 4.0), 0.3))
    c5.cargo_tag  # (tag is drawn as a plain poly: fx shapes have no bone)
    out.append(fx_poly('tagold', 22.8, [(-1.6, ly + 4.0 if mode != 'cut' else ly + 9.0), (1.6, ly + 4.0 if mode != 'cut' else ly + 9.0),
                                       (1.6, ly + 8.6 if mode != 'cut' else ly + 13.6), (-1.6, ly + 8.6 if mode != 'cut' else ly + 13.6)], bevel=0.5, line=True))
    return out


def fx_lamp(on, k=0):
    """an entry marker board on a short pole (a side lane): off / warning (it flashes)"""
    out = [fx_cap('iron', 20, (0, 0), (0, -26), 0.9, line=True),
           fx_poly('iron', 21, [(-7, -34), (7, -34), (7, -24), (-7, -24)], bevel=1.0, line=True),
           fx_poly('canvas', 21.5, [(-5.6, -32.6), (5.6, -32.6), (5.6, -25.4), (-5.6, -25.4)], bevel=0.6, line=False)]
    if on and k % 2 == 0:
        out.append(fx_poly('warn', 22, [(-5.6, -32.6), (5.6, -32.6), (5.6, -25.4), (-5.6, -25.4)], bevel=0.6, line=False))
        out.append(fx_cap('white', 22.5, (-3.0, -29.0), (3.0, -29.0), 0.7))
    else:
        out.append(fx_cap('lamp_off', 22, (-3.0, -29.0), (3.0, -29.0), 0.9, line=False) if False else fx_cap('slate', 22, (-3.0, -29.0), (3.0, -29.0), 0.9))
        out.append(fx_cap('dark', 22.3, (-4.4, -27.0), (4.4, -27.0), 0.3))
    return out


def fx_sled(k):
    """a cargo sled sliding along the floor, +x is the way it travels: 40 x 24 px crate on runners, a tag, hooped"""
    out = [fx_poly('iron', 20, [(-22, -2), (22, -2), (26, -4), (22, 0), (-22, 0)], bevel=0.5, line=True),
           fx_poly('wood', 21, [(-20, -22), (20, -22), (20, -3), (-20, -3)], bevel=1.4, line=True)]
    for x in (-9.0, 9.0):
        out.append(fx_poly('iron', 22, [(x - 1.2, -22), (x + 1.2, -22), (x + 1.2, -3), (x - 1.2, -3)], bevel=0.4, line=True))
    out.append(fx_cap('wood', 22.5, (-20, -12), (20, -12), 0.5, line=False))
    out.append(fx_poly('tagold', 23, [(14, -17), (18, -17), (18, -11), (14, -11)], bevel=0.5, line=True))
    out.append(fx_ell('smoke', 19, (-26 - 3 * (k % 2), -3), 3.4, 2.0))
    return out


def fx_dust(k):
    out = []
    for i in range(5):
        out.append(fx_ell('smoke', 33, (-12 + 6 * i, -3 - 2 * k - (i % 2)), 2.4 + 0.8 * k, 1.6 + 0.6 * k))
    return out


def fx_tether():
    """a short cord with a pale tag on the end, reaching +x from a fist at (0, -23)"""
    return [fx_cap('rope', 30, (0, -23), (16, -21), 0.6, line=True),
            fx_poly('tagold', 30.5, [(15, -21.5), (19.6, -21.8), (19.8, -16.4), (15.2, -16.0)], bevel=0.5, line=True),
            fx_ell('dark', 30.8, (17.4, -20.2), 0.4, 0.4)]


def fx_cert():
    """the protection certificate in a plain wood frame, hung on the wall (feet at y = 0, 38 px up): lines of writing, a dark seal, a tag"""
    out = [fx_poly('wood', 20, [(-13, -46), (13, -46), (13, -10), (-13, -10)], bevel=1.4, line=True),
           fx_poly('paper', 21, [(-10.5, -43.5), (10.5, -43.5), (10.0, -12.5), (-10.5, -12.5)], bevel=0.8, line=True),
           fx_cap('slate', 21.5, (-8, -40), (6, -40), 0.7, line=False), fx_cap('slate', 21.5, (-8, -36), (8, -36), 0.5, line=False)]
    for k, y in enumerate((-31, -28, -25, -22)):
        out.append(fx_cap('lead', 21.5, (-8, y), (8 - 2.5 * (k % 2), y), 0.4, line=False))
    out.append(fx_ell('lining', 21.8, (5.5, -17.5), 3.0, 3.0, line=True))
    out.append(fx_ell('dark', 21.9, (5.5, -17.5), 1.2, 1.2, line=False))
    out.append(fx_cap('rope', 20.5, (-3, -46), (0, -52), 0.4, line=False)); out.append(fx_cap('rope', 20.5, (3, -46), (0, -52), 0.4, line=False))
    out.append(fx_poly('tagold', 22, [(-8.6, -16.4), (-5.0, -16.4), (-5.0, -12.0), (-8.6, -12.0)], bevel=0.4, line=True))
    return out


def fx_anims():
    A = {}
    A['cert'] = dict(loop=True, frames=[(60, {'fx': fx_cert()})])
    A['hook'] = dict(loop=True, frames=[(4, {'fx': fx_hook(0)}), (4, {'fx': fx_hook(1)})])
    A['post'] = dict(loop=True, frames=[(60, {'fx': fx_post('idle')})])
    A['post_lit'] = dict(loop=True, frames=[(8, {'fx': fx_post('lit', 0)}), (8, {'fx': fx_post('lit', 1)})])
    A['post_cut'] = dict(loop=True, frames=[(60, {'fx': fx_post('cut')})])
    A['post_empty'] = dict(loop=True, frames=[(60, {'fx': fx_post('empty')})])
    A['lamp_off'] = dict(loop=True, frames=[(60, {'fx': fx_lamp(False)})])
    A['lamp_warn'] = dict(loop=True, frames=[(6, {'fx': fx_lamp(True, 0)}), (6, {'fx': fx_lamp(True, 1)})])
    A['sled'] = dict(loop=True, frames=[(4, {'fx': fx_sled(0)}), (4, {'fx': fx_sled(1)})])
    A['dust'] = dict(loop=False, frames=[(5, {'fx': fx_dust(k)}) for k in range(3)])
    A['tether'] = dict(loop=True, frames=[(60, {'fx': fx_tether()})])
    return A


FX_BOX = (-40, -70, 100, 80)


def _fx():
    return FxSheet(), fx_anims(), {}


# ================================================================== registry
def _neb():
    F = build_neb()
    return F, anims_neb(F), dict(range={'two': 3.6, 'ring': 5.5, 'void': 4.5})


SHEETS = {
    'fx_s4': ('fx', _fx, FX_BOX),
    'boss_neb': ('fig', _neb, (-80, -90, 200, 100)),
}
