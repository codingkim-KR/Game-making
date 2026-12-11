# Chapter 7 "잿빛 성채" enemies and the key boss Garrick (E-ASH, the Ashen Citadel: a sunless old military
# fortress of the fallen kingdom - ash grey, soot, iron, faded grey heraldry; the house's muted wine cloth).
#
#   mob_ashhound     E-ASH-N01 탄가루 사역견   grey war hound: leather harness, dark soot mane, cropped ears, a
#                                             metal token on the collar, broad pale ash-padded forepaws
#   mob_heelspear    E-ASH-N02 뒤꿈치 창병     thin pikeman: sallet, scale shoulders, tattered wine / grey tabard,
#                                             hooked heel spurs (for the wall hook), a long barbed spear
#   mob_rationshield E-ASH-N03 급양 방패병     stout ration bearer: kettle helm, huge provisions sack on the back,
#                                             round wagon-lid shield (iron rim + spokes), ladle-cleaver, wine
#                                             tabard with the castle
#   mob_wallarcher   E-ASH-N04 성벽 시위수     wall archer: split back armour over ribbed back muscles, short
#                                             longbow, quiver, a narrow signal pennant on a back pole with a
#                                             small iron bell plate at its tip
#   mob_ashrunner    E-ASH-N06 재 속 전령      slender messenger: rib-like split armour, thin kettle helm, a
#                                             message cylinder (brass caps) on the far forearm, a long wine sash
#   boss_garrick     E-ASH-B01 가릭            3.2 m (~82 px) old-kingdom knight, Raul's father: the same castle
#                                             crest, a rounded closed helm with a small comb (cousin of Raul's
#                                             barred helm), wide breastplate, long grooved fortress shield with a
#                                             crenellated top, greatsword held in one hand; muted wine cape
#   boss_garrick3    phase 3: the shield set down on the debris, the greatsword in both hands, the near
#                    pauldron torn off, a bent knee plate - broken joints moving anyway (Raul's quick combos)
#   fx_c7            the rising debris slab, the planted shield, the 역상 군령 sword wave + its guide line,
#                    the messenger's seal dust (ball / burst), the archer's line of fire
#
# Humans are built on mobs_human.Fig (scaled humanoid rig, IK keys fF/fB/hF/hB/gB - see mobs_human.py; pose
# targets are world px of the scaled figure); the hound on mobs_beast.QuadSkel/Beast.  Nothing in those
# modules is modified.  No bright red / orange anywhere in the characters (reserved for attack warnings).
import math
import os
import mobs_human as mh
from mobs_human import (Fig, Q, stance, breathe, walk_cycle, hurt_pair, std_stagger, std_death, attack, T,
                        legs, arms, M, C4, C5, _m)
import mobs_beast as mb
from mobs_beast import QuadSkel, Beast, tube, merge, fxshape, leg_dirs, dust_puff
from rig import Character, Skeleton

PX_PER_M = 25.5


# ------------------------------------------------------------------ materials
def mats_ash():
    """the citadel's garrison: ash-grey cloth, soot, cold iron, faded slate heraldry, tarnished brass, the
    house's dark wine, pale bone for heraldic charges"""
    return {
        'iron': M(['#111016', '#232129', '#37343c', '#504c53', '#6f696d', '#938b8a'],
                  cut=[0.22, 0.40, 0.58, 0.78, 0.97], spec=0.32, shine=8, rim=0.3, amb=0.16),
        'irond': M(['#0d0c11', '#1b1a20', '#2a282f', '#3c3940', '#524e54'], cut=C5, spec=0.25, shine=7, amb=0.16),
        'ash': M(['#17161a', '#2a292d', '#413f43', '#5b5859', '#787474'], cut=C5),
        'soot': M(['#0e0d11', '#1a191e', '#28262c', '#38353b', '#4a464c'], cut=C5, amb=0.2),
        'leather': M(['#17110e', '#2b211b', '#413227', '#594636', '#715b48'], cut=C5),
        'leatherd': M(['#100b09', '#1f1612', '#30231c', '#433227'], cut=C4),
        'wine': M(['#170a0e', '#2b1118', '#401a21', '#55262a', '#683436'], cut=C5, amb=0.26),
        'heral': M(['#15171d', '#252832', '#383c48', '#505562', '#6b707c'], cut=C5, amb=0.22),
        'emblem': M(['#47433c', '#6f6a5c', '#948d78', '#b3aa94'], cut=C4, amb=0.3),
        'brass': M(['#1e1812', '#3a2f21', '#5a4b33', '#786848', '#94845f'], cut=C5, spec=0.35, shine=8),
        'blade': M(['#24252b', '#44464d', '#6a6c71', '#949699', '#bbbbb7'], cut=[0.25, 0.45, 0.66, 0.9],
                   spec=0.5, shine=14, rim=0.3, amb=0.22),
        'skin': M(['#272022', '#453b3c', '#655958', '#857873', '#a1938b'], cut=[0.22, 0.42, 0.66, 0.9],
                  amb=0.34, rim=0.15),
        'skind': M(['#1d1719', '#342b2d', '#4c4142', '#625556'], cut=C4, amb=0.28),
        'wood': M(['#1b140f', '#31261c', '#4a3b2b', '#64533d', '#7c6a50'], cut=C5),
        'rope': M(['#28201a', '#463a2c', '#665741', '#837357'], cut=C4),
        'sack': M(['#211f1d', '#36332f', '#4e4a44', '#69645b', '#837d72'], cut=C5, amb=0.24),
        'paper': M(['#47423a', '#736b5b', '#9d937c', '#c2b89e'], cut=C4, amb=0.3),
        'fur': M(['#141317', '#28252b', '#3e3a40', '#57525a', '#726c73', '#8e878c'],
                 cut=[0.24, 0.42, 0.58, 0.75, 0.93], rim=0.22, amb=0.26),
        'furd': M(['#100f13', '#1e1c21', '#2d2a30', '#3e3a41', '#524d54'], cut=[0.26, 0.45, 0.64, 0.86], rim=0.18, amb=0.24),
        'mane': M(['#0c0b0e', '#17161a', '#242226', '#343136', '#47434a'], cut=[0.26, 0.45, 0.64, 0.86], rim=0.22, amb=0.22),
        'pad': M(['#45413f', '#67625d', '#8a847c', '#aaa398', '#c3bcb0'], cut=C5, amb=0.34),
        'bone': M(['#3a342c', '#6f6757', '#a59b84', '#cdc4ac'], cut=[0.3, 0.52, 0.8], amb=0.3),
        'stone': M(['#1f1c24', '#332f39', '#47424e', '#5a5361', '#6b6270', '#7f7583', '#928794'],
                   cut=[0.16, 0.30, 0.44, 0.58, 0.72, 0.88], amb=0.24, rim=0.2),
        'stoned': M(['#141218', '#221f27', '#2f2b35', '#3d3844'], cut=C4, amb=0.22),
        'glow': M(['#6d7b80', '#9fb3b7', '#cfe2e2', '#eef8f6'], cut=[0.3, 0.55, 0.8], amb=0.8),
        'dust': M(['#57534f', '#7a7570', '#9d978e', '#bdb6aa'], cut=C4, amb=0.55),
        'ashd': M(['#3e3b3d', '#58545a', '#767177', '#948f94'], cut=C4, amb=0.5),
        'dark': M(['#0b0910', '#0b0910'], cut=[2]),
        'eye': M(['#b8c4c2', '#b8c4c2'], cut=[2]),
        'white': M(['#8c8880', '#bab5aa', '#dedad0', '#f2efe6'], cut=C4, amb=0.45),
    }


def castle(F, bone, z, x, y, s=1.0, mat='emblem', gate='dark', raw=False, **kw):
    """the house's crest: a crenellated tower with a dark gate (Raul's emblem); (x, y) = bottom-left, s = scale
    (4.4 x 4.4 at s = 1, reference px unless raw)"""
    def p(a, b):
        return (x + a * s, y - b * s)
    pts = [p(0, 0), p(3.6, 0), p(3.6, 3.6), p(3.0, 3.6), p(3.0, 4.4), p(2.2, 4.4), p(2.2, 3.6), p(1.4, 3.6),
           p(1.4, 4.4), p(0.6, 4.4), p(0.6, 3.6), p(0, 3.6)]
    F.poly(bone, mat, z, pts, bevel=0.5 * s, line=False, raw=raw, **kw)
    F.cap(bone, gate, z + 0.05, p(1.8, 0.2), p(1.8, 1.6), 0.5 * s, line=False, raw=raw, **kw)


# ================================================================== E-ASH-N01 탄가루 사역견 (ash hound)
SH = 0.86
HLEGS = {k: [(x * SH, y * SH) for (x, y) in v] for k, v in mb.HOUND_LEGS.items()}
HTAIL = [(x * SH, y * SH) for (x, y) in mb.HOUND_TAIL]


def build_ashhound():
    s = QuadSkel()
    P = lambda x, y: (x * SH, y * SH)
    s.bone('body', None, P(0, -17), P(6, -17))
    s.bone('chest', 'body', P(1, -17), P(10, -17))
    s.bone('hips', 'body', P(-1, -17), P(-12, -17))
    s.bone('neck', 'chest', P(9.5, -19.5), P(15.5, -27.0))
    s.bone('head', 'neck', P(15.5, -27.0), P(27, -25.5))
    s.bone('jaw', 'head', P(18.0, -25.6), P(26, -24.6))
    s.bone('maneN', 'neck', P(13.0, -28.5), P(10, -19))
    s.bone('tok', 'neck', P(13.6, -22.0), P(13.6, -18.0))
    s.chain('tail', 'hips', HTAIL)
    for k, j in HLEGS.items():
        s.leg(k, 'chest' if k[0] == 'f' else 'hips', j, +1 if k[0] == 'f' else -1)
    ch = Beast(s, mats_ash(), mb.OUTLINE)
    A = ch.add
    far = 0.26
    r = SH

    def leg_shapes(k, z, dim):
        j = HLEGS[k]
        g = k
        if k[0] == 'f':
            A(k + '_up', 'ellipse', 'fur', z + 0.2, c=(j[0][0] - 0.4 * r, j[0][1] + 1.6 * r), rx=2.3 * r, ry=3.2 * r, rot=-12, group=g, dim=dim)
            A(k + '_up', 'capsule', 'fur', z, p0=j[0], p1=j[1], r0=1.9 * r, r1=1.3 * r, group=g, dim=dim)
            A(k + '_lo', 'capsule', 'fur', z, p0=j[1], p1=j[2], r0=1.25 * r, r1=1.0 * r, group=g, dim=dim)
            # broad pale ash-padded forepaw: wrapped wrist + big pad
            A(k + '_met', 'capsule', 'pad', z, p0=j[2], p1=j[3], r0=1.35 * r, r1=1.45 * r, group=g, dim=dim)
            A(k + '_ft', 'ellipse', 'pad', z + 0.1, c=(j[3][0] + 1.5 * r, j[3][1] + 0.4 * r), rx=2.6 * r, ry=1.3 * r, group=g, dim=dim)
            A(k + '_met', 'capsule', 'leatherd', z + 0.15, p0=(j[2][0] - 1.2 * r, j[2][1] + 0.9 * r), p1=(j[2][0] + 1.4 * r, j[2][1] + 0.7 * r),
              r0=0.35 * r, group=g, dim=dim, line=False)
        else:
            A(k + '_up', 'ellipse', 'fur', z + 0.2, c=(j[0][0] + 1.0 * r, j[0][1] + 3.0 * r), rx=3.0 * r, ry=4.2 * r, rot=24, group=g, dim=dim)
            A(k + '_up', 'capsule', 'fur', z, p0=j[0], p1=j[1], r0=2.1 * r, r1=1.4 * r, group=g, dim=dim)
            A(k + '_lo', 'capsule', 'fur', z, p0=j[1], p1=j[2], r0=1.3 * r, r1=0.9 * r, group=g, dim=dim)
            A(k + '_met', 'capsule', 'furd', z, p0=j[2], p1=j[3], r0=0.9 * r, r1=0.9 * r, group=g, dim=dim)
            A(k + '_ft', 'ellipse', 'furd', z + 0.1, c=(j[3][0] + 1.2 * r, j[3][1] + 0.5 * r), rx=1.8 * r, ry=1.0 * r, group=g, dim=dim)

    leg_shapes('fF', 6, far)
    leg_shapes('hF', 5, far)
    # tail: short, docked, soot-tipped
    t = s.chains['tail']
    tube(A, t[:2], HTAIL[:3], [1.6 * r, 1.35 * r, 1.1 * r], 'fur', 9, group='tail')
    A(t[1], 'ellipse', 'mane', 9.2, c=(HTAIL[2][0] + 0.2, HTAIL[2][1] - 0.4), rx=1.3 * r, ry=1.6 * r, group='tail')
    # torso
    A('hips', 'ellipse', 'fur', 20, c=P(-12.6, -19.9), rx=5.2 * r, ry=4.1 * r, group='torso')
    A('body', 'capsule', 'fur', 19.8, p0=P(-9.0, -20.3), p1=P(2.0, -19.4), r0=3.3 * r, r1=4.0 * r, group='torso')
    A('chest', 'ellipse', 'fur', 20.2, c=P(5.0, -18.8), rx=6.4 * r, ry=5.1 * r, group='torso')
    for p0, p1 in [((-6.4, -21.6), (-4.4, -18.2)), ((-3.6, -22.0), (-1.6, -18.4))]:
        A('body', 'capsule', 'furd', 20.5, p0=P(*p0), p1=P(*p1), r0=0.32, flat_shade=1, group='torso', line=False)
    A('body', 'poly', 'mane', 20.6, pts=[P(-11.0, -24.0), P(4.0, -24.8), P(6.0, -23.8), P(-10.0, -22.8)], bevel=0.6,
      group='torso', line=False)                                   # dark soot back line
    # harness: girth strap, back strap, a ring; collar with the metal token
    A('chest', 'capsule', 'leather', 22, p0=P(2.6, -24.0), p1=P(3.4, -14.0), r0=0.75 * r, group='harness')
    A('body', 'capsule', 'leather', 21.8, p0=P(2.6, -24.2), p1=P(-12.0, -24.0), r0=0.55 * r, group='harness')
    A('chest', 'ellipse', 'iron', 22.4, c=P(3.0, -19.0), rx=0.9 * r, ry=1.0 * r, group='harness', line=False)
    A('chest', 'capsule', 'leather', 22.1, p0=P(9.8, -20.4), p1=P(3.4, -16.4), r0=0.5 * r, group='harness')
    # near legs
    leg_shapes('hN', 30, 0)
    leg_shapes('fN', 31, 0)
    # neck + dark soot mane (short, shaggy, over the nape and shoulders)
    A('neck', 'capsule', 'fur', 24, p0=P(10.0, -19.5), p1=P(15.5, -26.8), r0=3.2 * r, r1=2.6 * r, group='neck')
    A('maneN', 'poly', 'mane', 27, pts=[P(15.0, -32.2), P(12.0, -31.4), P(9.0, -29.6), P(6.2, -27.8), P(2.8, -26.6),
                                       P(0.4, -25.8), P(2.6, -24.6), P(1.4, -23.0), P(4.6, -23.0), P(5.0, -20.6),
                                       P(7.4, -21.6), P(8.2, -18.4), P(10.0, -20.6), P(11.2, -17.6), P(12.4, -20.8),
                                       P(14.2, -19.6), P(14.6, -22.6), P(16.6, -23.4), P(16.2, -26.0), P(17.6, -28.0),
                                       P(16.2, -29.6)],
      bevel=1.5, group='mane')
    for p0, p1 in [((13.4, -30.0), (10.0, -25.4)), ((15.0, -27.4), (13.2, -22.2)), ((9.4, -28.0), (6.0, -24.6)),
                   ((5.4, -26.6), (3.0, -24.4)), ((11.4, -25.0), (10.4, -20.0))]:
        A('maneN', 'capsule', 'soot', 27.3, p0=P(*p0), p1=P(*p1), r0=0.32, flat_shade=1, group='mane', line=False)
    # collar + token (swings on its own bone)
    A('neck', 'capsule', 'leather', 28, p0=P(12.0, -27.4), p1=P(14.8, -21.4), r0=0.75 * r, group='collar')
    E_ = lambda *a, **k: A(*a, **k)
    A('tok', 'capsule', 'iron', 28.3, p0=P(13.6, -22.0), p1=P(13.6, -20.4), r0=0.25, group='collar', line=False)
    A('tok', 'poly', 'brass', 28.4, pts=[P(12.7, -20.6), P(14.5, -20.6), P(14.7, -18.2), P(13.6, -17.4), P(12.5, -18.2)],
      bevel=0.5, group='collar')
    # head: long grey skull, cropped stubby ears, pale muzzle
    A('jaw', 'capsule', 'fur', 33, p0=P(18.0, -25.0), p1=P(23.8, -24.2), r0=1.45 * r, r1=1.05 * r, group='head')
    A('jaw', 'capsule', 'bone', 33.2, p0=P(22.6, -25.0), p1=P(23.4, -24.9), r0=0.42, group='head', line=False)
    A('head', 'ellipse', 'fur', 34, c=P(17.6, -28.2), rx=3.9 * r, ry=3.4 * r, group='head')
    A('head', 'capsule', 'fur', 34, p0=P(19.0, -27.4), p1=P(24.4, -26.0), r0=2.3 * r, r1=1.75 * r, group='head')
    A('head', 'capsule', 'ashd', 34.2, p0=P(21.0, -26.2), p1=P(24.2, -25.4), r0=0.8 * r, group='head', line=False, flat_shade=1)
    A('head', 'ellipse', 'dark', 34.3, c=P(25.2, -26.3), rx=0.85 * r, ry=0.7 * r, group='head', line=False)   # nose
    A('head', 'capsule', 'furd', 34.25, p0=P(16.4, -30.6), p1=P(20.6, -29.4), r0=0.55 * r, group='head', line=False, flat_shade=1)  # brow
    A('head', 'poly', 'furd', 33.5, pts=[P(14.4, -30.6), P(14.6, -33.4), P(16.6, -31.4)], bevel=0.7, group='head')   # cropped ear
    A('head', 'poly', 'fur', 33.6, pts=[P(15.4, -30.8), P(16.2, -33.6), P(17.8, -31.0)], bevel=0.7, group='head')
    A('head', 'ellipse', 'dark', 34.5, c=P(19.6, -28.6), rx=0.9 * r, ry=0.62 * r, group='head', line=False)
    A('head', 'ellipse', 'eye', 34.6, c=P(19.9, -28.7), rx=0.35, ry=0.35, group='eyeglint', line=False)
    A('head', 'capsule', 'leather', 35, p0=P(21.8, -28.4), p1=P(22.2, -24.0), r0=0.45, group='strap')   # muzzle strap
    return ch


def hh_gallop(n, dur, v, neck=22, head=-4, stride_cap=24.0, crouch=0.0):
    T_ = n * dur
    fr = []
    for i in range(n):
        u = i / n
        ik = mb.hound_gait(u, v, T_, 0.36, {'hN': 0.0, 'hF': 0.9, 'fN': 0.5, 'fF': 0.4}, 3.6, 3.0, 80, 40, stride_cap)
        flex = math.cos(2 * math.pi * (u - 0.95))
        fl = math.exp(-((((u - 0.85) + 0.5) % 1 - 0.5) / 0.12) ** 2)
        fr.append((dur, {'ik': ik, 'root': (0, 0.6 + crouch - 1.7 * fl), 'body': 4 * math.cos(2 * math.pi * (u - 0.65)),
                         'chest': 6 * flex, 'hips': -6 * flex, 'neck': neck - 5 * math.cos(2 * math.pi * (u - 0.65)),
                         'head': head, 'jaw': 6, 'tail0': 26 + 8 * flex, 'tail1': 6, 'tok': -20 - 10 * flex}))
    return fr


def ashhound_anims():
    A = {}
    stand = {'ik': {k: (0, 0) for k in ('fN', 'fF', 'hN', 'hF')}}
    low = merge(stand, {'neck': 18, 'head': 6, 'tail0': -4, 'tail1': 4})
    up = merge(stand, {'neck': -4, 'head': -6, 'tail0': -10, 'tail1': 2})
    # ---- idle: head held level, flank breathing, token sways
    A['idle'] = dict(loop=True, frames=[
        (12, merge(low, {'root': (0, 0.3)})),
        (10, merge(low, {'root': (0, 0.6), 'neck': 19, 'head': 7, 'tok': 6, 'scale': {'chest': (1, 1.03), 'body': (1, 1.03)}})),
        (12, merge(low, {'root': (0, 0.9), 'neck': 20, 'head': 8, 'jaw': 5, 'tok': 3, 'scale': {'chest': (1, 1.05), 'body': (1, 1.05)}})),
        (10, merge(low, {'root': (0, 0.5), 'neck': 19, 'head': 7, 'jaw': 2, 'tok': -3})),
    ])
    T_, v = 24, 1.0
    fr = []
    for i in range(8):
        u = i / 8
        ik = mb.hound_gait(u, v, T_, 0.62, {'hN': 0.0, 'fN': 0.75, 'hF': 0.5, 'fF': 0.25}, 2.4, 2.0, 62, 26)
        bob = 0.45 * math.cos(4 * math.pi * u)
        fr.append((3, {'ik': ik, 'root': (0, 0.4 + bob), 'neck': 14 + 2 * math.sin(4 * math.pi * u), 'head': 4,
                       'body': 1.2 * math.sin(2 * math.pi * u), 'tail0': -4 + 6 * math.sin(2 * math.pi * u), 'tail1': 4,
                       'tok': 8 * math.sin(2 * math.pi * u)}))
    A['walk'] = dict(loop=True, vel=(v, 0), frames=fr)
    A['run'] = dict(loop=True, vel=(2.6, 0), frames=hh_gallop(6, 3, 2.6, neck=22, head=-4))

    # two barks: head thrown up, jaw wide; shared by the rush windup and the standalone call
    def bark(k):
        return [
            (6, merge(up, {'root': (-0.4, 0.2), 'neck': -12, 'head': -14, 'jaw': 26, 'tail0': -14, 'tok': 10,
                           'ik': {'fN': (0.5, -0.6, 10, 6), 'fF': (0, 0), 'hN': (0, 0), 'hF': (0, 0)}})),
            (8, merge(up, {'root': (0, 0.8), 'neck': -2, 'head': -4, 'jaw': 6, 'tok': -6})),
        ]
    scrape = lambda d: {'fN': (-2.4, -2.6, 70, 30), 'fF': (-0.5, 0), 'hN': (1.0, 0), 'hF': (0, 0)} if d else \
        {'fN': (3.4, 0, -10, -8), 'fF': (-0.5, 0), 'hN': (1.0, 0), 'hF': (0, 0)}
    coil = {'root': (-1.0, 2.8), 'body': 6, 'chest': 4, 'hips': 4, 'neck': 30, 'head': -14, 'jaw': 4, 'tail0': 16,
            'tail1': 10, 'tok': 14}
    A['bark'] = dict(loop=False, vel=(0, 0), frames=bark(0) + bark(1) + [(14, merge(up, {'root': (0, 0.6)}))])
    # ---- 군견 돌입 rush (W 0.9 / A 0.15 / R 0.65): two barks, the forepaws push the ash, a low straight run
    run0 = {'root': (2.4, 0.8), 'body': -2, 'chest': -6, 'hips': 6, 'neck': 34, 'head': -4, 'jaw': 12, 'tail0': 34,
            'tail1': 8, 'tok': -50, 'ik': {'fN': (8.4, -3.0, 40, 30), 'fF': (6.0, -1.8, 60, 30), 'hN': (-6.6, -0.8, 30, 10),
                                         'hF': (-5.2, 0, 20, 0)}}
    run1 = merge(run0, {'root': (3.6, 1.1), 'chest': -4, 'hips': 4, 'jaw': 16,
                        'ik': {'fN': (9.6, -0.8, 10, 10), 'fF': (7.4, -1.4, 30, 20), 'hN': (-5.2, -1.6, 40, 20),
                               'hF': (-3.8, -0.8, 30, 10)}})
    brake = {'root': (2.8, 3.0), 'body': 9, 'chest': 6, 'hips': -2, 'neck': 38, 'head': 4, 'jaw': 4, 'tail0': 22,
             'tok': 30, 'ik': {'fN': (7.4, 0, -10, -10), 'fF': (6.0, 0, -10, -10), 'hN': (-2.2, 0, 20, 0), 'hF': (-0.8, 0, 10, 0)}}
    A['rush'] = dict(loop=False, vel=(0, 0), hit=(8, 10), hitparts=['head', 'jaw', 'neck', 'chest', 'fN', 'fF', 'maneN'],
                     box_ground=True, frames=bark(0) + bark(1) + [
        (8, merge(coil, {'ik': scrape(1), 'fx': dust_puff(10.0, 0.0, -1, n=2)})),
        (6, merge(coil, {'jaw': 8, 'ik': scrape(0), 'fx': dust_puff(12.0, 0.0, -1)})),
        (10, merge(coil, {'root': (-1.6, 3.6), 'neck': 34, 'head': -18, 'ik': {'fN': (3.4, 0), 'fF': (-1.4, 0), 'hN': (4.2, 0), 'hF': (3.0, 0)},
                          'fx': dust_puff(11.0, 0.0, -1, n=2)})),
        (2, merge(coil, {'root': (-1.8, 3.8), 'neck': 36, 'head': -20, 'ik': {'fN': (3.4, 0), 'fF': (-1.4, 0), 'hN': (4.6, 0), 'hF': (3.4, 0)}})),
        (4, run0),
        (5, run1),
        (14, brake),
        (12, merge(brake, {'root': (2.0, 2.2), 'neck': 30, 'head': 8, 'tok': 10,
                           'ik': {'fN': (4.6, 0), 'fF': (3.2, 0), 'hN': (-1.4, 0), 'hF': (0, 0)}})),
        (13, merge(low, {'root': (1.0, 0.8), 'ik': {'fN': (2.0, 0), 'fF': (1.0, 0), 'hN': (0, 0), 'hF': (0, 0)}})),
    ])
    # ---- 발목 꺾기 snap (W 0.65 / A 0.15 / R 0.65): head tilted aside, shoulder dropped, a low snap at the ankle
    tilt = merge(stand, {'root': (-0.8, 2.8), 'body': 4, 'chest': 6, 'neck': 44, 'head': 34, 'jaw': 10, 'tail0': 14,
                         'tok': 16, 'scale': {'head': (0.9, 1.0)},
                         'ik': {'fN': (2.6, 0, -16, -8), 'fF': (-2.0, 0), 'hN': (-0.6, 0), 'hF': (0.6, 0)}})
    sn0 = merge(stand, {'root': (2.0, 3.4), 'body': 8, 'chest': 10, 'neck': 62, 'head': -6, 'jaw': 26, 'tail0': 28,
                        'tok': -20, 'ik': {'fN': (5.0, 0), 'fF': (3.2, 0), 'hN': (-0.8, 0), 'hF': (0.4, 0)}})
    sn1 = merge(sn0, {'root': (2.6, 3.6), 'neck': 68, 'head': 2, 'jaw': 2})
    A['snap'] = dict(loop=False, vel=(0, 0), hit=(3, 5), hitparts=['head', 'jaw', 'neck'], box_ground=True, frames=[
        (12, merge(low, {'neck': 24, 'head': 14, 'root': (-0.4, 1.2)})),
        (14, tilt),
        (13, merge(tilt, {'root': (-1.2, 3.2), 'head': 40, 'jaw': 14})),
        (4, sn0),
        (5, sn1),
        (22, merge(sn1, {'root': (2.0, 2.2), 'neck': 46, 'head': 8, 'jaw': 6})),
        (17, merge(low, {'root': (1.0, 0.8)})),
    ])
    # ---- wait: after a rush it stops dead, ears up, looking back for the call sign (0.8 s, flank open)
    A['wait'] = dict(loop=True, vel=(0, 0), frames=[
        (12, merge(up, {'root': (0, 0.4), 'neck': -14, 'head': -22, 'jaw': 2, 'tail0': -16})),
        (10, merge(up, {'root': (0, 0.6), 'neck': -16, 'head': -26, 'jaw': 0, 'tail0': -14, 'tok': 4})),
        (14, merge(up, {'root': (0, 0.5), 'neck': -12, 'head': -18, 'jaw': 3, 'tail0': -18, 'tok': -4})),
    ])
    A['hurt'] = dict(loop=False, vel=(-1.0, 0), frames=[
        (4, {'root': (-1.4, 0.5), 'body': -6, 'chest': -4, 'neck': -12, 'head': -10, 'jaw': 16, 'tail0': 14, 'tok': 20,
             'ik': {'fN': (-0.9, -1.0, 30, 10), 'fF': (0, 0), 'hN': (-0.9, 0), 'hF': (0, 0)}}),
        (10, {'root': (-0.7, 0.7), 'body': -2, 'neck': 6, 'head': 0, 'jaw': 6, 'tail0': 6, 'tok': 6,
              'ik': {'fN': (0.4, 0), 'fF': (0, 0), 'hN': (-0.4, 0), 'hF': (0, 0)}}),
    ])
    sit = {'root': (-0.9, 3.9), 'body': -10, 'chest': 2, 'hips': -8, 'neck': 40, 'head': 20, 'jaw': 10, 'tok': 20,
           'tail0': 44, 'tail1': 16, 'ik': {'fN': (1.3, 0), 'fF': (0.4, 0), 'hN': (0.9, 0, 50, -30), 'hF': (1.8, 0, 50, -30)}}
    A['stagger'] = dict(loop=True, vel=(0, 0), frames=[
        (30, sit),
        (18, merge(sit, {'root': (-0.9, 4.2), 'neck': 46, 'head': 26, 'jaw': 14})),
        (26, merge(sit, {'root': (-0.9, 4.0), 'neck': 36, 'head': 12, 'jaw': 6})),
        (22, merge(sit, {'root': (-0.9, 3.7), 'neck': 34, 'head': 22, 'jaw': 10})),
    ])
    sk = build_ashhound().skel

    def dead(k):
        p = {'root': (0.9, 10.8 + 0.5 * k), 'body': -5, 'chest': 2, 'hips': 0, 'neck!': 54 + 8 * k, 'head!': 8 + 6 * k,
             'jaw': 10, 'tail0': 34, 'tail1': 8, 'tok': 60}
        p.update(leg_dirs(sk, 'fN', (18, 6, 2, 40)))
        p.update(leg_dirs(sk, 'fF', (30, 18, 12, 50)))
        p.update(leg_dirs(sk, 'hN', (168 - 6 * k, 176, 178, 190)))
        p.update(leg_dirs(sk, 'hF', (156, 166, 170, 180)))
        return p
    A['death'] = dict(loop=False, vel=(0, 0), frames=[
        (8, {'root': (-1.2, 0.0), 'body': -10, 'chest': -6, 'neck': -16, 'head': -10, 'jaw': 18, 'tail0': 10,
             'ik': {'fN': (0.9, -2.2, 40, 20), 'fF': (-0.9, -0.9, 30, 10), 'hN': (-0.9, 0), 'hF': (0.4, 0)}}),
        (10, {'root': (0.0, 5.2), 'body': 6, 'chest': 8, 'neck': 34, 'head': 10, 'jaw': 10, 'tail0': 6, 'tok': 30,
              'ik': {'fN': (4.4, 0, -40, -20), 'fF': (2.6, 0, -40, -20), 'hN': (-2.6, 0, 50, -20), 'hF': (-0.9, 0, 50, -20)}}),
        (12, merge(dead(0.0), {'root': (0.9, 11.4)})),
        (60, dead(1.0)),
    ])
    A['death']['frames'][-1][1]['hide'] = ('eyeglint',)
    for a in A.values():
        a['chains'] = [(['tail0', 'tail1'], 0.55, 0.04, 0.4)]
    return A


# ================================================================== shared human pieces
def kettle(F, z, brim=6.4, crown=(0.2, -44.2, 3.9, 3.3), mat='iron', rust=True, y=-42.6):
    """kettle hat: round crown + a wide flat brim (reference px)"""
    cx, cy, rx, ry = crown
    F.ell('head', mat, z, (cx, cy), rx, ry)
    F.poly('head', mat, z + 0.4, [(-brim, y - 0.2), (brim + 0.2, y - 0.4), (brim - 0.6, y + 1.2), (-brim + 0.6, y + 1.4)], bevel=1.0)
    F.cap('head', 'brass', z + 0.5, (cx - rx + 0.4, y - 0.6), (cx + rx - 0.4, y - 0.8), 0.32, line=False)
    if rust:
        F.cap('head', 'irond', z + 0.6, (cx - 2.2, cy - 1.6), (cx + 0.4, cy - 2.6), 0.35, line=False)


def face_shadow(F, z, eye=(3.6, -40.6)):
    """dark face under a brim with one pale glint"""
    F.poly('head', 'soot', z, [(0.2, -42.0), (4.2, -41.8), (4.8, -38.8), (3.8, -37.2), (0.6, -37.4)], bevel=1.4)
    F.cap('head', 'dark', z + 0.3, (1.6, -40.6), (4.4, -40.5), 0.55, line=False)
    F.ell('head', 'eye', z + 0.5, eye, 0.45, 0.42, line=False)


def ragged(x0, x1, y_top, y_lo, n, amp, seed=0):
    """polygon of a cloth panel with a torn hem (reference px): top edge x0->x1, then the hem back"""
    pts = [(x0, y_top), (x1, y_top)]
    for k in range(n + 1):
        u = k / n
        x = x1 - (x1 - x0) * u
        a = ((k * 7 + seed * 3) % 5) / 4.0
        pts.append((x, y_lo - (amp * a if k % 2 else amp * 0.15 * a)))
    return pts


# ================================================================== E-ASH-N02 뒤꿈치 창병 (heel spearman)
def build_heelspear():
    F = Fig(mats_ash(), sx=0.98, sy=1.1, skirt=[(-2.6, -23.4), (-3.8, -15.6), (-4.6, -8.6)])
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W
    # ---- back tabard panel (wine, tattered)
    Pl('skirt0', 'wine', 9, [(-5.0, -24.0), (0.0, -24.0), (-0.4, -15.4), (-6.0, -15.4)], bevel=1.6, group='skirt', dim=0.08)
    Pl('skirt1', 'wine', 9, ragged(-6.2, -0.2, -16.0, -8.6, 5, 2.2, 1), bevel=1.6, group='skirt', dim=0.08)
    # ---- legs: grey hose, iron greaves, heel hooks
    legs(F, 'ash', 'iron', 'iron', greave='iron', knee='iron', rth=(2.3, 1.9), rsh=(1.9, 1.6))
    for side, z, dim in (('B', 10.9, mh.FAR), ('F', 24.9, 0.0)):
        ax = 0.9 if side == 'F' else -1.6
        Pl('foot' + side, 'iron', z, [(ax - 2.0, -2.6), (ax - 4.8, -4.4), (ax - 5.8, -3.2), (ax - 4.6, -2.6), (ax - 3.0, -0.8)],
           bevel=0.5, dim=dim, group='heels')
    arms(F, 'ash', 'ash', 'leather', bracer='leather', near=False, rup=(1.9, 1.7), rfo=(1.7, 1.5))
    # ---- thin padded body, scale shoulders, tattered wine / grey tabard
    Pl('torso', 'ash', 19, [(-4.8, -37.4), (2.0, -37.8), (4.2, -34.8), (4.6, -29.6), (3.8, -23.6),
                            (-4.0, -23.6), (-5.0, -29.0), (-5.2, -34.2)], bevel=2.6)
    for yy in (-34.6, -31.6, -28.6, -25.8):
        A('torso', 'soot', 19.3, (-4.6, yy), (4.0, yy + 0.4), 0.28, line=False, flat_shade=1)
    Pl('pelvis', 'ash', 18.5, [(-4.0, -25.0), (3.6, -25.0), (4.0, -17.8), (-4.2, -17.8)], bevel=1.4)
    Pl('pelvis', 'leather', 21, [(-4.2, -25.4), (4.2, -25.4), (4.4, -23.4), (-4.3, -23.4)], bevel=1.0)
    Pl('tabard', 'ash', 27, ragged(-1.2, 4.6, -23.6, -9.4, 5, 2.4, 2), bevel=1.8)
    Pl('tabard', 'wine', 27.2, [(0.4, -23.4), (2.8, -23.4), (2.6, -11.0), (1.6, -9.6), (0.6, -11.4)], bevel=0.8, line=False)
    Pl('torso', 'wine', 20.0, [(-1.0, -37.6), (2.4, -37.8), (2.8, -23.8), (-0.6, -23.8)], bevel=1.0, line=False)
    # ---- head: sallet with a long tail, visor slit, bevor
    A('head', 'ash', 29, (0.2, -38.6), (0.4, -36.0), 2.3)
    Pl('head', 'iron', 33, [(-6.6, -39.0), (-4.4, -44.8), (-0.4, -47.6), (3.2, -46.6), (4.8, -43.4), (4.6, -40.4),
                            (2.0, -40.2), (-1.4, -40.6), (-4.6, -38.6)], bevel=2.0)
    A('head', 'dark', 33.4, (0.8, -43.2), (4.6, -43.0), 0.5, line=False)
    E('head', 'eye', 33.6, (3.6, -43.1), 0.45, 0.42, line=False)
    Pl('head', 'iron', 33.2, [(0.6, -41.0), (4.8, -41.0), (4.4, -37.8), (1.8, -36.8), (0.2, -38.4)], bevel=1.2)
    A('head', 'irond', 33.3, (-5.4, -39.6), (-1.0, -41.2), 0.3, line=False)
    # ---- near arm + scale pauldron
    arms(F, 'ash', 'ash', 'leather', bracer='leather', far=False, rup=(1.9, 1.7), rfo=(1.7, 1.5))
    E('armF', 'iron', 40.6, (0.8, -34.2), 2.9, 2.3)
    for k, yy in enumerate((-35.6, -34.0, -32.4)):
        for x in (-1.2, 0.6, 2.4):
            E('armF', 'irond' if (k + int(x)) % 2 else 'iron', 40.8 + k * 0.05, (x + (0.8 if k % 2 else 0), yy), 0.8, 0.6, line=False)
    # ---- long barbed spear (raw px from the near hand; head along +x)
    A('weapon', 'wood', 41.4, W(-16.0, 0), W(50.0, 0), 0.6, raw=True, group='weapon', line=False)
    E('weapon', 'iron', 41.6, W(-16.4, 0), 0.85, 0.85, raw=True, group='weapon')
    A('weapon', 'leather', 41.7, W(44.0, 0), W(47.4, 0), 0.85, raw=True, group='weapon', line=False)
    Pl('weapon', 'blade', 42.0, [W(47.0, -1.0), W(50.4, -1.9), W(57.0, 0), W(50.4, 1.9), W(47.0, 1.0)], raw=True,
       bevel=0.9, group='weapon')
    for sg in (-1, 1):       # back-swept barbs
        Pl('weapon', 'blade', 41.9, [W(49.6, 1.2 * sg), W(46.8, 3.6 * sg), W(48.6, 1.0 * sg)], raw=True, bevel=0.4,
           group='weapon', line=False)
    F.tip = ('weapon', W(57.0, 0), W(30.0, 0))
    return F


def anims_heelspear(F):
    g = stance(5.5, -5.5, 1.2, torso=5, head=-4, hF=(-0.5, -26.0), weapon_=-14, gB=10.0)
    A = {}
    A['idle'] = breathe(g, amp=0.7)
    wb = Q(g, fF=None, fB=None, hF=(0.0, -25.5), weapon_=-8, gB=9.5, torso=7)
    A['walk'] = walk_cycle(wb, step=11, ticks=7, arm=lambda i, ph: dict(
        hF=(0.0 + 0.8 * math.cos(math.pi * i / 4), -25.5 + 0.5 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(8.0, -17.0), kneel_w=-72, reel_w=-60, drop_w=-40)
    A['death'] = std_death(g, w_fall=6, w_lie=2, w_knee=-62, w_reel=-58)
    # heels together before a turn: feet close with a click, spear upright at his side, 0.6 s
    att = Q(g, fF=(1.6, 0), fB=(-1.6, 0), root=(0, 0.2), torso=0, head=-1, hF=(4.0, -26.0), weapon_=-92, gB=None,
            hB=(-2.0, -24.0))
    A['heels'] = dict(loop=False, frames=[
        (6, Q(g, fF=(3.0, 1.2, -6), fB=(-3.6, 0), torso=2, hF=(2.0, -26.0), weapon_=-60, gB=None, hB=(-1.0, -25.0))),
        (6, Q(att, root=(0, 0.6))),
        (24, att),
    ])
    # A01 열병 찌르기 (W 0.75 / A 0.15 / R 0.65): spear tip lifted level with the shoulder, heels click,
    # then a long level thrust
    t0 = Q(g, fF=(1.8, 0), fB=(-1.8, 0), root=(0, 0.4), torso=0, head=-2, hF=(-6.0, -36.0), weapon_=0, gB=9.0)
    t1 = Q(t0, root=(0, 0.9))
    t2 = Q(g, fF=(7.0, 0), fB=(-7.5, 0), root=(-1.8, 2.0), torso=-2, head=-3, hF=(-8.0, -35.0), weapon_=-1, gB=7.0)
    ta = Q(g, fF=(12.0, 0), fB=(-9.0, 0.3, 22), root=(2.5, 3.2), torso=14, head=-10, hF=(6.0, -34.0), weapon_=-1, gB=6.0)
    tb = Q(ta, root=(3.4, 3.6), torso=18, head=-12, hF=(10.0, -33.6), weapon_=0, gB=6.0)
    tr = Q(tb, torso=20, head=-6, weapon_=8, hF=(9.0, -31.0), root=(3.4, 4.0))
    A['thrust'] = attack(T(0.75), T(0.15), T(0.65), [(10, t0), (8, t1), (8, t0), (19, t2)], [(4, ta), (5, tb)],
                         [(20, tr), (19, Q(g, torso=10, root=(1.4, 2.4)))], boxclip=6)
    # A02 벽걸이 내림창 (W 1.0 / A 0.15 / R 1.15): two heel kicks against the wall, spear upright, a leap and a
    # downward diagonal stab into a fixed point; the spear sticks in the floor and is wrenched out
    k1 = Q(g, fF=(-9.0, 8.0, 80), fB=(-3.0, 0), torso=-8, head=-2, hF=(3.0, -28.0), weapon_=-88, gB=None,
           hB=(0.0, -32.0), root=(0.5, 1.0))
    k0 = Q(k1, fF=(1.0, 0.0), fB=(-4.0, 0), torso=-3)
    cr = Q(g, fF=(5.0, 0), fB=(-6.0, 0.4, 30), root=(0, 6.0), torso=16, head=-4, hF=(5.0, -24.0), weapon_=-92, gB=None,
           hB=(2.0, -30.0))
    air = Q(g, fF=(4.0, 6.0, 30), fB=(-6.0, 9.0, 60), root=(0, -2.0), torso=10, head=8, hF=(3.0, -36.0), weapon_=52,
            gB=14.0)
    da = Q(g, fF=(9.0, 0), fB=(-7.0, 0.4, 40), root=(2.0, 5.0), torso=24, head=4, hF=(12.0, -28.0), weapon_=48, gB=12.0)
    db = Q(da, root=(2.6, 6.0), torso=28, hF=(14.0, -26.0), weapon_=50)
    stuck = Q(db, root=(2.0, 7.0), torso=30, head=10, hF=(13.0, -25.0), weapon_=50, gB=10.0)
    pull = Q(g, fF=(8.0, 0), fB=(-8.0, 0), root=(0.5, 3.0), torso=-6, head=-6, hF=(10.0, -30.0), weapon_=40, gB=8.0)
    A['drop'] = attack(T(1.0), T(0.15), T(1.15),
                       [(10, k1), (6, k0), (10, k1), (8, k0), (14, cr), (12, air)], [(4, da), (5, db)],
                       [(30, stuck), (14, Q(stuck, torso=32, root=(2.0, 7.4))), (14, pull), (11, Q(g, torso=6))], boxclip=4)
    return A


# ================================================================== E-ASH-N03 급양 방패병 (ration shieldman)
def build_rationshield():
    F = Fig(mats_ash(), sx=1.32, sy=1.25)
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W; Wb = F.Wb
    # ---- the provisions sack on the back (behind everything), tied with rope; a ladle and a loaf stick out
    F.bone('sack', 'back', (-6.0, -36.0))
    Pl('sack', 'wood', 0.6, [(-4.2, -52.0), (-3.4, -52.6), (-1.4, -40.0), (-2.2, -39.6)], bevel=0.5, group='sack')
    E('sack', 'iron', 0.7, (-4.0, -52.8), 1.2, 0.8, group='sack')
    Pl('sack', 'sack', 1.0, [(-8.4, -46.2), (-4.6, -48.8), (-0.4, -47.6), (1.2, -42.0), (1.0, -31.0), (-1.4, -26.0),
                             (-6.6, -25.4), (-10.2, -29.0), (-11.0, -36.6), (-10.4, -42.6)], bevel=3.0, group='sack')
    for (p0, p1) in (((-10.6, -36.0), (0.8, -37.0)), ((-9.6, -29.6), (0.6, -30.6)), ((-4.8, -48.4), (-5.6, -25.8))):
        A('sack', 'rope', 1.2, p0, p1, 0.45, line=False, group='sack')
    E('sack', 'sack', 1.1, (-3.2, -50.0), 2.6, 1.6, group='sack')                  # tied neck
    A('sack', 'rope', 1.3, (-5.4, -48.8), (-1.2, -49.2), 0.5, line=False, group='sack')
    E('sack', 'leather', 0.8, (-9.6, -45.8), 2.2, 1.6, rot=-30, group='sack')       # loaf / bundle
    A('sack', 'soot', 1.15, (-8.4, -40.0), (-6.4, -33.0), 0.35, line=False, flat_shade=1, group='sack')
    # ---- legs + far arm
    legs(F, 'ash', 'leather', 'leather', greave='iron', knee='iron', rth=(3.0, 2.6), rsh=(2.5, 2.2), big_boot=1.12)
    arms(F, 'ash', 'ash', 'leather', bracer='leather', near=False, rup=(2.3, 2.1), rfo=(2.1, 1.9))
    # ---- stout body: quilted gambeson, shoulder straps, wine tabard with the castle, leather apron
    Pl('torso', 'ash', 19, [(-5.6, -37.4), (2.2, -37.8), (5.0, -34.8), (5.8, -29.6), (5.2, -23.6),
                            (-5.0, -23.6), (-6.0, -29.0), (-6.2, -34.0)], bevel=3.2)
    for yy in (-34.0, -30.8, -27.6):
        A('torso', 'soot', 19.5, (-5.4, yy), (5.2, yy + 0.3), 0.3, line=False, flat_shade=1)
    A('torso', 'rope', 20.3, (-5.4, -37.2), (0.6, -24.4), 0.6, line=False)
    Pl('pelvis', 'ash', 18.5, [(-5.0, -25.0), (4.4, -25.0), (5.2, -16.8), (-5.2, -16.8)], bevel=1.6)
    Pl('tabard', 'wine', 27, ragged(-1.2, 5.2, -23.6, -10.4, 4, 1.6, 3), bevel=1.6)
    castle(F, 'tabard', 27.2, 0.4, -14.0, s=0.95)
    Pl('pelvis', 'leather', 21, [(-5.2, -25.6), (5.2, -25.6), (5.4, -23.2), (-5.3, -23.2)], bevel=1.0)
    E('pelvis', 'iron', 21.4, (3.8, -24.4), 1.0, 0.9, line=False)
    # ---- head: kettle helm over a padded coif, dark face
    A('head', 'ash', 29, (0.2, -38.6), (0.4, -36.0), 2.7)
    E('head', 'ash', 30, (-1.2, -40.2), 3.4, 2.8)
    face_shadow(F, 31)
    kettle(F, 33, brim=6.8, crown=(0.2, -44.6, 4.1, 3.4), y=-42.8)
    # ---- near arm
    arms(F, 'ash', 'ash', 'leather', bracer='leather', far=False, rup=(2.3, 2.1), rfo=(2.1, 1.9))
    E('armF', 'leather', 40.7, (0.8, -34.4), 3.0, 2.5)
    # ---- round wagon-lid shield on the far hand: boards, iron rim, six spokes, hub
    rx, ry = 8.6, 13.4
    c = Wb(3.4, 3.6)
    E('shield', 'wood', 35, c, rx, ry, raw=True, group='shield')
    for k in (-1, 1):
        A('shield', 'soot', 35.2, (c[0] + 3.0 * k, c[1] - ry * 0.92), (c[0] + 3.0 * k, c[1] + ry * 0.92), 0.25, raw=True,
          group='shield', line=False, flat_shade=1)
    nrim = 20
    for k in range(nrim):
        a0 = 2 * math.pi * k / nrim; a1 = 2 * math.pi * (k + 1) / nrim
        A('shield', 'iron', 35.4, (c[0] + rx * math.cos(a0), c[1] + ry * math.sin(a0)),
          (c[0] + rx * math.cos(a1), c[1] + ry * math.sin(a1)), 0.75, raw=True, group='shield', line=False)
    for k in range(6):
        a = math.pi / 6 + k * math.pi / 3
        A('shield', 'iron', 35.5, c, (c[0] + rx * 0.88 * math.cos(a), c[1] + ry * 0.88 * math.sin(a)), 0.5, raw=True,
          group='shield', line=False)
    E('shield', 'iron', 35.7, c, 2.2, 2.6, raw=True, group='shield')
    E('shield', 'brass', 35.8, c, 0.8, 0.9, raw=True, group='shield', line=False)
    # ---- ladle-cleaver: a long iron serving spatula with a sharpened edge
    A('weapon', 'wood', 41.5, W(-3.0, 0), W(9.0, 0), 0.8, raw=True, group='weapon', line=False)
    E('weapon', 'iron', 41.6, W(-3.4, 0), 0.9, 0.9, raw=True, group='weapon')
    Pl('weapon', 'iron', 42.0, [W(8.4, -1.2), W(11.0, -3.6), W(19.4, -4.6), W(21.0, -2.6), W(20.6, 3.4), W(11.0, 2.6),
                                W(8.4, 1.2)], raw=True, bevel=1.2, group='weapon')
    A('weapon', 'blade', 42.2, W(11.2, 2.4), W(20.6, 3.2), 0.5, raw=True, group='weapon', line=False)
    E('weapon', 'dark', 42.3, W(17.6, -1.6), 0.7, 0.7, raw=True, group='weapon', line=False)     # hanging hole
    F.tip = ('weapon', W(21.0, 0.4), W(9.0, 0))
    return F


def anims_rationshield(F):
    g = stance(9.5, -9.0, 2.0, torso=6, head=-2, hB=(13.0, -40.0), shield_=0, hF=(6.0, -40.0), weapon_=-74)
    A = {}
    A['idle'] = breathe(g, amp=0.9, extra=lambda s_: {'sack': 1.5 * s_})
    wb = Q(g, fF=None, fB=None, torso=8)
    A['walk'] = walk_cycle(wb, step=10, ticks=8, lift=2.6, arm=lambda i, ph: dict(
        hB=(13.0, -40.0 + 0.6 * abs(math.sin(math.pi * i / 4))), hF=(6.0 + 0.8 * math.cos(math.pi * i / 4), -40.0),
        sack=3 * math.sin(math.pi * i / 4)))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['block'] = dict(loop=False, frames=[(4, Q(g, hB=(10.5, -40.5), shield_=-6, torso=0, root=(-1.6, 2.2), sack=-6)),
                                          (8, Q(g, hB=(12.0, -40.2), shield_=-2, torso=3, root=(-0.8, 2.1), sack=-3))])
    A['stagger'] = std_stagger(g, kneel_hand=(12.0, -18.0), kneel_w=-30, reel_w=-110, drop_w=-20,
                               extra=dict(hB=(-4.0, -28.0), shield_=-24, armB=None, foreB=None, sack=10))
    A['death'] = std_death(g, w_fall=10, w_lie=0, w_knee=-30, w_reel=-120,
                           extra=dict(shield_=-30, sack=12), lie_extra=dict(shield_=86, sack=40))
    # A01 배식 밀어내기 (W 0.95 / A 0.15 / R 1.0): the lid's rim set on the floor, shoulder folded behind it, shove
    s0 = Q(g, hB=(15.0, -21.0), shield_=0, torso=24, head=4, fF=(11.0, 0), fB=(-10.0, 0.3, 20), root=(1.0, 8.0),
           hF=(8.0, -30.0), weapon_=-60, sack=10)
    s1 = Q(s0, root=(0.6, 8.6), torso=26, hB=(14.6, -20.4), sack=12)
    sa = Q(g, hB=(26.0, -31.0), shield_=0, torso=26, head=-4, fF=(15.0, 0), fB=(-10.0, 0.5, 26), root=(5.0, 6.0),
           hF=(12.0, -32.0), weapon_=-50, sack=4)
    sb = Q(sa, hB=(29.0, -32.0), torso=28, root=(6.0, 6.2), sack=0)
    sr = Q(sb, hB=(26.0, -29.0), torso=24, head=2, root=(6.0, 5.4), sack=-4)
    A['shove'] = attack(T(0.95), T(0.15), T(1.0), [(14, s0), (14, s1), (14, s0), (15, s1)], [(4, sa), (5, sb)],
                        [(30, sr), (30, Q(g, torso=10, root=(2.0, 2.6)))], parts=['shield'], tips=False)
    # A02 주걱 가르기 (W 0.8 / A 0.15 / R 0.65): offers the feeding hand, then reverses the cleaver - a high
    # diagonal cut
    o0 = Q(g, hF=(17.0, -36.0), weapon_=170, torso=8, head=-6, hB=(9.0, -38.0), shield_=6, root=(1.0, 2.0))
    o1 = Q(o0, hF=(17.5, -35.6), head=-4)
    o2 = Q(g, hF=(2.0, -54.0), weapon_=-140, torso=-6, head=-6, root=(-1.0, 1.6), hB=(9.0, -40.0), fF=(9.5, 0), fB=(-9.5, 0))
    ca = Q(g, hF=(19.0, -48.0), weapon_=-22, torso=14, head=-6, fF=(13.0, 0), fB=(-10.0, 0.4, 20), root=(3.0, 3.0),
           hB=(10.0, -36.0))
    cb = Q(ca, hF=(20.0, -32.0), weapon_=40, torso=22, root=(3.6, 4.0))
    cr = Q(cb, hF=(17.0, -24.0), weapon_=56, torso=24, head=0, root=(3.6, 4.6))
    A['cleave'] = attack(T(0.8), T(0.15), T(0.65), [(12, o0), (10, o1), (14, o2), (12, Q(o2, root=(-1.4, 2.0)))],
                         [(4, ca), (5, cb)], [(22, cr), (17, Q(g, torso=8, root=(1.0, 2.2)))])
    # tidying the ration sack (the knight went behind him): shield tilted aside, hand over the shoulder
    t0 = Q(g, hB=(6.0, -30.0), shield_=38, torso=-4, head=-30, hF=(-3.0, -52.0), weapon_=-140, sack=-12, root=(0, 2.4))
    t1 = Q(t0, hF=(-6.0, -50.0), sack=10, head=-34, root=(0, 2.8))
    A['tidy'] = dict(loop=False, frames=[(10, Q(g, hB=(9.0, -34.0), shield_=20, head=-18, sack=-6)), (14, t0), (12, t1),
                                         (12, t0), (12, t1), (10, Q(g, hB=(10.0, -36.0), shield_=14, head=-10))])
    return A


# ================================================================== E-ASH-N04 성벽 시위수 (wall archer)
def build_wallarcher():
    F = Fig(mats_ash(), sx=1.0, sy=1.02, pennant=[(-9.6, -55.6), (-9.6, -48.8)])
    A = F.cap; E = F.ell; Pl = F.poly; Wb = F.Wb
    F.bone('bell', 'back', (-6.2, -60.0))
    cd = 0.1
    # ---- signal pole on the back with its narrow wine pennant and the little iron bell plate at the tip
    A('back', 'wood', 0.4, (-2.6, -26.0), (-6.4, -60.0), 0.5, group='poleback', dim=cd)
    A('back', 'wood', 0.5, (-6.2, -55.8), (-10.6, -55.4), 0.35, group='poleback', dim=cd)
    Pl('pen0', 'wine', 0.55, [(-6.6, -55.8), (-10.4, -55.4), (-10.0, -47.4), (-8.6, -49.4), (-7.0, -46.0)], bevel=1.0,
       group='poleback', dim=cd)
    castle(F, 'pen0', 0.6, -9.6, -50.4, s=0.6)
    A('bell', 'iron', 0.7, (-6.2, -60.0), (-6.2, -61.6), 0.25, group='poleback', line=False)
    E('bell', 'iron', 0.75, (-6.2, -62.6), 1.6, 1.0, group='poleback')
    E('bell', 'irond', 0.8, (-6.2, -62.2), 0.7, 0.35, group='poleback', line=False)
    # ---- quiver
    Pl('back', 'leather', 0.9, [(-7.4, -42.0), (-4.6, -42.6), (-1.6, -27.4), (-4.4, -26.8)], bevel=1.0)
    for k, (x, y) in enumerate(((-6.6, -42.6), (-5.6, -43.6), (-4.6, -43.0))):
        A('back', 'wood', 0.85, (x + 0.6, y + 1.6), (x, y - 1.0), 0.25, line=False)
        Pl('back', 'ash', 0.86, [(x - 0.7, y - 0.6), (x + 0.7, y - 0.6), (x, y - 2.6)], bevel=0.4, line=False)
    legs(F, 'ash', 'leather', 'leather', cuff='leather', rth=(2.5, 2.1), rsh=(2.1, 1.8))
    arms(F, 'skin', 'skin', 'leather', bracer='leather', near=False, rup=(2.0, 1.8), rfo=(1.8, 1.6))
    # ---- torso: bare ribbed back muscles showing through split armour
    Pl('torso', 'skin', 18.8, [(-5.6, -37.0), (0.0, -37.4), (0.4, -24.0), (-4.8, -23.8), (-6.0, -29.0)], bevel=2.4)
    for yy in (-34.6, -32.2, -29.8, -27.4):
        A('torso', 'skind', 19.0, (-5.6, yy + 0.6), (-1.0, yy - 0.2), 0.45, line=False, flat_shade=1)
    A('torso', 'skind', 19.05, (-3.0, -36.6), (-3.4, -25.0), 0.3, line=False, flat_shade=0)      # spine groove
    Pl('torso', 'iron', 19.2, [(-1.2, -37.6), (2.2, -37.8), (4.6, -34.8), (5.0, -29.6), (4.2, -23.8), (-0.2, -23.8),
                               (0.4, -29.0), (-0.6, -33.0)], bevel=2.4)
    A('torso', 'irond', 19.4, (1.6, -36.2), (2.6, -25.2), 0.3, line=False)
    A('torso', 'leather', 20.2, (-5.0, -36.6), (4.0, -25.2), 0.6, line=False)       # quiver strap
    Pl('pelvis', 'ash', 18.5, [(-4.6, -25.0), (4.0, -25.0), (4.6, -17.6), (-4.8, -17.6)], bevel=1.6)
    Pl('tabard', 'wine', 27, ragged(-1.4, 4.4, -23.4, -14.0, 4, 1.6, 4), bevel=1.6)
    Pl('pelvis', 'leather', 21, [(-4.7, -25.4), (4.7, -25.4), (4.9, -23.3), (-4.8, -23.3)], bevel=1.0)
    # ---- head: kettle helm, dark face
    A('head', 'ash', 29, (0.2, -38.6), (0.4, -36.0), 2.4)
    face_shadow(F, 31)
    kettle(F, 33, brim=6.0, crown=(0.2, -44.0, 3.8, 3.2), y=-42.4)
    # ---- near arm (draws the string)
    arms(F, 'skin', 'skin', 'leather', bracer='leather', far=False, rup=(2.0, 1.8), rfo=(1.8, 1.6))
    E('armF', 'iron', 40.6, (0.8, -34.2), 2.6, 2.1)
    # ---- short longbow on the far hand ('pole' bone, raw px; upright at pole! = 0): the stave curves back to
    # the tips, the string rests at x = -3 or is drawn back 15 px with the arrow on it
    sy = F.sy
    arc = [(-2.6, -15.0), (-0.8, -11.0), (0.4, -5.0), (0.6, 0.0), (0.4, 5.0), (-0.8, 11.0), (-2.6, 15.0)]
    for k in range(len(arc) - 1):
        A('pole', 'wood', 34.0, Wb(*arc[k]), Wb(*arc[k + 1]), 0.75 if 1 <= k <= 4 else 0.55, raw=True, group='bow')
    A('pole', 'leather', 34.2, Wb(0.6, -1.8), Wb(0.6, 1.8), 0.9, raw=True, group='bow', line=False)
    A('pole', 'white', 33.8, Wb(-2.6, -15.0), Wb(-2.6, 15.0), 0.22, raw=True, group='str_rest', line=False, flat_shade=1)
    for sg in (-1, 1):
        A('pole', 'white', 33.8, Wb(-2.6, 15.0 * sg), Wb(-15.0, 0.0), 0.22, raw=True, group='str_drawn', line=False, flat_shade=1)
    A('pole', 'wood', 34.4, Wb(-15.0, 0.0), Wb(3.6, 0.0), 0.3, raw=True, group='arrow', line=False)
    Pl('pole', 'iron', 34.5, [Wb(3.2, -0.9), Wb(5.4, 0.0), Wb(3.2, 0.9)], raw=True, bevel=0.4, group='arrow')
    Pl('pole', 'ash', 34.45, [Wb(-15.0, 0.0), Wb(-12.6, -1.2), Wb(-11.0, 0.0), Wb(-12.6, 1.2)], raw=True, bevel=0.4,
       group='arrow', line=False)
    F.muzzle = ('pole', Wb(5.4, 0.0))
    F.tip = None
    return F


def ring_arcs(x, y, k, r0=3.0):
    """two small pale arcs round the ringing bell plate (world px)"""
    out = []
    for i in range(2):
        r = r0 + 2.2 * i + 1.2 * k
        for sg in (-1, 1):
            a0 = math.radians(-90 + sg * 40); a1 = math.radians(-90 + sg * 75)
            out.append(fxshape('capsule', 'white', 46, p0=(x + r * math.cos(a0) * sg * sg, y + r * math.sin(a0)),
                               p1=(x + r * math.cos(a1), y + r * math.sin(a1)), r0=0.35, r1=0.35, line=False))
    return out


def anims_wallarcher(F):
    nb = ('str_drawn', 'arrow')
    g = stance(5.5, -5.5, 1.0, torso=4, head=-2, hB=(9.0, -25.0), pole_=34, hF=(3.0, -24.0), hide=nb)
    A = {}
    A['idle'] = breathe(g, amp=0.7)
    wb = Q(g, fF=None, fB=None, torso=6)
    A['walk'] = walk_cycle(wb, step=10, ticks=7, arm=lambda i, ph: dict(
        hB=(9.0 + 0.6 * math.cos(math.pi * i / 4), -25.0 + 0.4 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(8.0, -14.0), kneel_w=40, reel_w=-50, drop_w=40,
                               extra=dict(hB=(4.0, -16.0), pole_=60, armB=None, foreB=None, hide=nb))
    A['death'] = std_death(g, w_fall=20, w_lie=4, extra=dict(hB=(4.0, -20.0), pole_=70, hide=nb),
                           lie_extra=dict(pole_=86, hide=nb + ('bow', 'str_rest')))
    bx = sx_ = F.sx
    bp = Q(g, hB=(13.0, -34.0), pole_=0, torso=2, head=2, fF=(6.0, 0), fB=(-6.5, 0), root=(0, 1.4))
    # bow-hand position in world px is (13, -34) -> the drawn nock 15 px behind it
    nock = (13.0 - 15.0 * bx, -34.0)
    s0 = Q(bp, hF=(9.0, -33.0), hide=('str_drawn',))
    s1 = Q(bp, hF=(nock[0] + 0.6, nock[1] - 0.6), hide=('str_rest',), torso=0, head=3)
    bellx, belly = -6.2 * F.sx, -62.6 * F.sy
    s2 = Q(s1, bell=18, fx=ring_arcs(bellx - 2.0, belly, 0))
    s3 = Q(s1, bell=-14, fx=ring_arcs(bellx + 2.0, belly, 1))
    s4 = Q(s1, bell=4)
    rel = Q(bp, hF=(nock[0] - 3.0, nock[1] - 1.4), hide=('str_drawn', 'arrow'), torso=-1, head=2, root=(-0.6, 1.4))
    rel2 = Q(rel, hF=(nock[0] - 3.6, nock[1] - 0.4), hide=('str_drawn', 'arrow'))
    down = Q(g, hide=nb, torso=5, root=(0, 1.2))
    # A01 종박 화살 (W 0.95 / A 0.15 / R 0.65): the string drawn tight, the bell plate on the pole rings once, the
    # straight shot goes on the beat
    A['shoot'] = attack(T(0.95), T(0.15), T(0.65), [(12, s0), (14, s1), (8, s2), (8, s3), (15, s4)],
                        [(4, rel), (5, rel2)], [(20, Q(rel2, hB=(12.0, -30.0), pole_=12, hide=('str_drawn', 'arrow'))), (19, down)],
                        shoot=5, box=False)
    # A02 활등 밀기 (W 0.75 / A 0.15 / R 0.65): bow turned flat in both hands, shoulder drawn back, a shove with it
    f0 = Q(g, hB=(4.0, -32.0), pole_=-90, hF=(2.0, -31.0), torso=-8, head=-2, root=(-1.4, 1.8), fF=(6.5, 0), fB=(-6.5, 0))
    f1 = Q(f0, torso=-11, root=(-1.8, 2.2))
    fa = Q(g, hB=(15.0, -31.0), pole_=-90, hF=(12.0, -30.0), torso=16, head=-6, fF=(10.0, 0), fB=(-7.0, 0.4, 20), root=(2.4, 2.6))
    fb = Q(fa, hB=(17.0, -31.0), hF=(14.0, -30.4), torso=19, root=(3.0, 2.8))
    A['shove'] = attack(T(0.75), T(0.15), T(0.65), [(16, f0), (29, f1)], [(4, fa), (5, fb)],
                        [(22, Q(fb, torso=20, head=0, root=(3.0, 3.0))), (17, Q(g, torso=6, root=(1.0, 1.6)))],
                        parts=['pole'], tips=False)
    # reload: an arrow from the quiver, nocked; the bell plate still swinging (1.1 s)
    q0 = Q(g, hF=(-6.0, -44.0), torso=-2, head=-6, bell=8)
    q1 = Q(q0, hF=(-5.0, -46.0), bell=-6)
    q2 = Q(g, hF=(6.0, -31.0), hB=(10.0, -30.0), pole_=10, torso=3, head=4, hide=('str_drawn',), bell=4)
    A['reload'] = dict(loop=False, frames=[(14, q0), (12, q1), (16, q2), (12, Q(q2, bell=-3)), (12, Q(g, bell=0))])
    return A


# ================================================================== E-ASH-N06 재 속 전령 (ash messenger)
def build_ashrunner():
    F = Fig(mats_ash(), sx=0.9, sy=0.9, cape=[(-2.0, -36.4), (-3.4, -30.0), (-4.6, -23.4), (-5.6, -16.8), (-6.4, -10.4)])
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W; Wb = F.Wb
    cd = 0.08
    # ---- the long wine dispatch sash streaming behind
    for k, (b, y0, y1) in enumerate((('cape0', -36.6, -29.6), ('cape1', -30.4, -23.2), ('cape2', -24.0, -16.6),
                                     ('cape3', -17.4, -10.0))):
        w0 = 1.3 - 0.15 * k
        x = -2.0 - 1.2 * k
        Pl(b, 'wine', 0.6, [(x - w0, y0), (x + w0, y0), (x + w0 - 0.4, y1), (x - w0 - 0.4, y1)], bevel=0.8, group='cape', dim=cd)
    Pl('cape3', 'wine', 0.62, [(-7.4, -10.6), (-5.4, -10.6), (-5.8, -7.4), (-6.4, -8.8), (-7.2, -7.0)], bevel=0.6, group='cape', dim=cd)
    legs(F, 'ash', 'ash', 'leather', cuff='leather', rth=(2.2, 1.8), rsh=(1.8, 1.5))
    arms(F, 'ash', 'ash', 'leather', near=False, rup=(1.8, 1.6), rfo=(1.6, 1.4))
    # message cylinder strapped to the far forearm (brass caps; the front cap comes off)
    A('foreB', 'leather', 8.6, (-1.3, -26.0), (-1.0, -21.0), 2.3, raw=False, dim=0.05, group='cyl')
    A('foreB', 'brass', 8.7, (-3.6, -26.2), (1.2, -26.2), 0.9, dim=0.05, group='cyl')
    A('foreB', 'brass', 8.7, (-3.4, -20.8), (1.4, -20.8), 0.9, dim=0.05, group='capon')
    # ---- torso: rib-like split armour plates over dark cloth, sash across the chest
    Pl('torso', 'soot', 19, [(-4.6, -37.0), (1.8, -37.4), (3.8, -34.6), (4.2, -29.6), (3.4, -23.8),
                             (-3.8, -23.8), (-4.8, -29.0), (-5.0, -34.0)], bevel=2.4)
    for k, yy in enumerate((-35.4, -33.0, -30.6, -28.2)):
        Pl('torso', 'iron', 19.3 + 0.01 * k, [(-3.6 + 0.2 * k, yy - 0.9), (3.4 - 0.2 * k, yy - 1.3), (3.8 - 0.2 * k, yy + 0.3),
                                              (-3.2 + 0.2 * k, yy + 0.6)], bevel=0.6)
    A('torso', 'wine', 20.2, (-4.4, -36.4), (3.6, -25.0), 0.9, line=False)
    Pl('pelvis', 'soot', 18.5, [(-3.8, -25.0), (3.4, -25.0), (3.8, -18.2), (-4.0, -18.2)], bevel=1.4)
    Pl('tabard', 'ash', 27, ragged(-1.0, 4.0, -23.4, -13.0, 4, 1.4, 5), bevel=1.4)
    Pl('pelvis', 'leather', 21, [(-4.0, -25.4), (4.0, -25.4), (4.2, -23.4), (-4.1, -23.4)], bevel=1.0)
    Pl('pelvis', 'paper', 21.3, [(2.0, -23.4), (3.6, -23.6), (3.8, -20.6), (2.2, -20.4)], bevel=0.4, line=False)   # tokens
    A('pelvis', 'rope', 21.4, (2.8, -23.6), (2.8, -22.0), 0.2, line=False)
    # ---- head: thin kettle helm, cloth over the face
    A('head', 'ash', 29, (0.2, -38.6), (0.4, -36.0), 2.1)
    face_shadow(F, 31)
    A('head', 'ash', 31.4, (0.6, -38.6), (4.4, -38.8), 0.9, line=False)
    kettle(F, 33, brim=5.4, crown=(0.2, -43.6, 3.5, 2.8), y=-42.0, rust=False)
    arms(F, 'ash', 'ash', 'leather', far=False, rup=(1.8, 1.6), rfo=(1.6, 1.4))
    # ---- dispatch knife (near hand)
    A('weapon', 'leather', 41.5, W(-2.4, 0), W(2.4, 0), 0.7, raw=True, group='weapon', line=False)
    A('weapon', 'brass', 41.6, W(2.6, -1.8), W(2.6, 1.8), 0.5, raw=True, group='weapon')
    Pl('weapon', 'blade', 42.0, [W(3.0, -0.9), W(13.0, -0.6), W(15.4, 0), W(13.0, 0.6), W(3.0, 0.9)], raw=True, bevel=0.8,
       group='weapon')
    F.tip = ('weapon', W(15.4, 0), W(3.0, 0))
    # the dispatch token he checks (held in the far hand)
    Pl('handB', 'paper', 9.2, [(-2.2, -21.8), (0.6, -21.8), (0.6, -18.6), (-2.2, -18.6)], bevel=0.4, group='token', dim=0.0)
    castle(F, 'handB', 9.3, -1.6, -19.4, s=0.45, mat='wine', gate='paper', group='token')
    return F


def ash_cloud(x, y, k, r=3.0, n=5):
    """pale ash puffs (world px), phase k"""
    out = []
    for i in range(n):
        a = i * 2.4 + k * 0.7
        rr = r * (0.7 + 0.3 * ((i + k) % 3) / 2)
        out.append(fxshape('ellipse', 'dust', 46 + 0.01 * i, c=(x + math.cos(a) * r * 0.9, y - abs(math.sin(a)) * r * 0.8 - k),
                           rx=rr, ry=rr * 0.8, line=False))
    return out


def anims_ashrunner(F):
    nt = ('token',)
    g = stance(5.0, -5.0, 1.2, torso=8, head=-6, hF=(7.0, -19.0), weapon_=24, hB=(4.0, -25.0), hide=nt)
    A = {}
    A['idle'] = breathe(g, amp=0.6)
    wb = Q(g, fF=None, fB=None, torso=10)
    A['walk'] = walk_cycle(wb, step=10, ticks=6, arm=lambda i, ph: dict(
        hF=(7.0 + 0.6 * math.cos(math.pi * i / 4), -19.0)))
    rb = Q(g, fF=None, fB=None, torso=22, head=-14, hF=(9.0, -20.0), weapon_=30, hB=(-2.0, -22.0))
    A['run'] = walk_cycle(rb, step=18, ticks=3, lift=4.0, bob=1.2, arm=lambda i, ph: dict(
        hF=(9.0 + 2.4 * ph, -20.0), hB=(-2.0 - 2.4 * ph, -22.0)))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(8.0, -12.0), kneel_w=60, reel_w=-50, drop_w=50,
                               extra=dict(hide=nt))
    A['death'] = std_death(g, w_fall=20, w_lie=4, extra=dict(hide=nt))
    # short leap (lands beside the knight): crouch / airborne / landing
    A['leap'] = dict(loop=False, frames=[
        (6, Q(g, root=(0, 5.0), torso=24, head=-10, fF=(6.0, 0), fB=(-6.0, 0.4, 30))),
        (18, Q(g, fF=(5.0, 5.0, 20), fB=(-5.0, 7.0, 50), root=(0, -1.0), torso=14, head=-8, hF=(9.0, -24.0), weapon_=10,
               hB=(-4.0, -30.0))),
        (10, Q(g, root=(0, 5.4), torso=26, head=-6, fF=(7.0, 0), fB=(-6.0, 0.4, 30), fx=ash_cloud(2.0, -1.0, 0, r=2.4, n=3))),
    ])
    # A01 전령표 찌르기 (W 0.6 / A 0.15 / R 0.65): cylinder pressed to the chest, blade tip lowered, a low thrust
    c0 = Q(g, hB=(3.0, -28.0), hF=(2.0, -24.0), weapon_=34, torso=14, head=-4, root=(-1.0, 3.0), fF=(6.5, 0), fB=(-6.0, 0))
    c1 = Q(c0, root=(-1.6, 3.6), hF=(0.5, -23.5))
    ca = Q(g, hB=(4.0, -27.0), hF=(14.0, -19.0), weapon_=8, torso=24, head=-10, fF=(11.0, 0), fB=(-8.0, 0.4, 24),
           root=(2.6, 4.4))
    cb = Q(ca, hF=(16.0, -18.4), root=(3.2, 4.8), torso=26)
    A['thrust'] = attack(T(0.6), T(0.15), T(0.65), [(14, c0), (22, c1)], [(4, ca), (5, cb)],
                         [(22, Q(cb, torso=26, head=-2, root=(3.0, 5.0))), (17, Q(g, torso=10, root=(1.0, 2.0)))])
    # A02 봉인 분진 (W 0.95 / A 0.15 / R 0.65): the cylinder's cap twisted off, an ash mark at his feet, the seal
    # dust flung in an arc (the game spawns the arcing cloud on the release frame)
    d0 = Q(g, hB=(4.0, -28.0), hF=(3.5, -27.0), weapon_=60, torso=10, head=10, root=(0, 2.0))
    d1 = Q(d0, hide=nt + ('capon',), hF=(2.0, -30.0), fx=ash_cloud(5.0, -26.0, 0, r=1.6, n=3))
    d2 = Q(g, hide=nt + ('capon',), hB=(-6.0, -34.0), hF=(4.0, -22.0), weapon_=30, torso=-6, head=-4, root=(-1.2, 1.8),
           fF=(7.0, 0), fB=(-6.5, 0), fx=ash_cloud(0.0, -1.0, 0, r=2.6, n=4))
    d3 = Q(d2, hB=(-8.0, -38.0), root=(-1.6, 2.0), fx=ash_cloud(0.0, -1.0, 1, r=2.8, n=4))
    da = Q(g, hide=nt + ('capon',), hB=(14.0, -36.0), hF=(4.0, -22.0), weapon_=30, torso=16, head=-8, fF=(10.0, 0),
           fB=(-7.0, 0.4, 20), root=(2.0, 2.6), fx=ash_cloud(17.0, -38.0, 0, r=2.4, n=4))
    db = Q(da, hB=(15.0, -30.0), torso=19, fx=ash_cloud(20.0, -40.0, 1, r=2.0, n=3))
    A['dust'] = attack(T(0.95), T(0.15), T(0.65), [(12, d0), (14, d1), (14, d2), (17, d3)], [(4, da), (5, db)],
                       [(22, Q(db, hide=nt + ('capon',), torso=18, fx=())), (17, Q(g, torso=8))], shoot=[4, 22, -40], box=False)
    # checking the dispatch token after two attacks: 1 s standing still
    k0 = Q(g, hide=(), hB=(7.0, -30.0), hF=(5.0, -22.0), weapon_=50, torso=12, head=22, root=(0, 1.6))
    A['check'] = dict(loop=True, frames=[(16, k0), (14, Q(k0, head=26, hB=(7.5, -29.4))), (16, Q(k0, head=20)),
                                         (14, Q(k0, head=24, hB=(6.6, -30.4)))])
    # raising the others: the token held high, a shout
    r0 = Q(g, hide=(), hB=(4.0, -48.0), hF=(6.0, -22.0), weapon_=40, torso=-4, head=-14, root=(0, 1.0))
    A['raise'] = dict(loop=False, frames=[(8, Q(r0, hB=(3.0, -40.0))), (14, r0), (10, Q(r0, hB=(4.5, -49.0), head=-18)),
                                          (12, r0)])
    return A


# ================================================================== E-ASH-B01 가릭 (Garrick)
GSX, GSY = 1.75, 1.58          # 3.2 m: the 48 px reference figure scaled to ~82 px (helm comb ~ -79 px)
SH_DROP = 6.0                  # the shield hangs this far below the far hand's centre (raw px)


def shield_outline():
    """the fortress shield (raw px relative to the far hand centre, upright): crenellated top, straight sides,
    pointed foot; 15 x 41 px"""
    return [(-5.0, -20.4), (-5.0, -23.6), (-2.4, -23.6), (-2.4, -21.6), (0.6, -21.6), (0.6, -23.6), (3.6, -23.6),
            (3.6, -21.6), (6.6, -21.6), (6.6, -23.6), (9.4, -23.6), (9.4, -20.4), (9.4, 12.0), (2.2, 17.8), (-5.0, 12.0)]


def shield_shapes(add, z, glow=True):
    """the shield's shapes through add(kind, mat, z, **geo) in shield-local raw px (x across, y down)"""
    out = shield_outline()
    add('poly', 'heral', z, pts=out, bevel=2.0)
    # two faded pale bands down the edges (the old field's stripes), a pale bar under the castle
    add('poly', 'ash', z + 0.15, pts=[(-4.2, -20.2), (-2.6, -20.2), (-2.6, 11.0), (-4.2, 10.0)], bevel=0.3, line=False)
    add('poly', 'ash', z + 0.15, pts=[(7.0, -20.2), (8.6, -20.2), (8.6, 10.0), (7.0, 11.0)], bevel=0.3, line=False)
    add('poly', 'ash', z + 0.15, pts=[(-2.6, 1.0), (7.0, 1.0), (7.0, 2.8), (-2.6, 2.8)], bevel=0.3, line=False)
    add('capsule', 'irond', z + 0.2, p0=(2.2, 4.6), p1=(2.2, 13.6), r0=0.45, r1=0.45, line=False, flat_shade=0)
    for k in range(len(out)):                                    # iron rim
        a, b = out[k], out[(k + 1) % len(out)]
        add('capsule', 'iron', z + 0.3, p0=a, p1=b, r0=0.6, r1=0.6, line=False)
    for (x, y) in ((-4.2, -19.4), (8.6, -19.4), (-4.2, 10.6), (8.6, 10.6), (2.2, 15.6)):
        add('ellipse', 'brass', z + 0.4, c=(x, y), rx=0.6, ry=0.6, line=False)
    # the house's castle (bone), large on the upper field
    s_ = 2.2
    x0, y0 = -1.8, -4.0

    def p(a, b):
        return (x0 + a * s_, y0 - b * s_)
    cast = [p(0, 0), p(3.6, 0), p(3.6, 3.6), p(3.0, 3.6), p(3.0, 4.4), p(2.2, 4.4), p(2.2, 3.6), p(1.4, 3.6),
            p(1.4, 4.4), p(0.6, 4.4), p(0.6, 3.6), p(0, 3.6)]
    add('poly', 'emblem', z + 0.5, pts=cast, bevel=0.8, line=False)
    add('capsule', 'dark', z + 0.55, p0=p(1.8, 0.2), p1=p(1.8, 1.7), r0=0.55 * s_, r1=0.55 * s_, line=False)
    if glow:
        add('poly', 'glow', z + 0.6, pts=cast, bevel=0.8, line=False, group='crest_glow')
        add('capsule', 'glow', z + 0.62, p0=p(1.8, 0.2), p1=p(1.8, 1.7), r0=0.35 * s_, r1=0.35 * s_, line=False,
            group='crest_glow')


def build_garrick():
    F = Fig(mats_ash(), sx=GSX, sy=GSY,
            cape=[(-3.0, -37.6), (-4.6, -28.6), (-5.6, -19.8), (-6.2, -11.0), (-6.6, -3.4)],
            skirt=[(-2.6, -23.6), (-3.8, -15.2), (-4.6, -7.6)])
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W; Wb = F.Wb
    cd = 0.10
    # ---- the house's cape (muted wine), torn hem
    for k, (b, y0, y1) in enumerate((('cape0', -38.4, -28.0), ('cape1', -29.0, -19.2), ('cape2', -20.2, -10.6))):
        x = -3.0 - 1.4 * k
        Pl(b, 'wine', 0.5, [(x - 3.6, y0), (x + 2.4, y0 - 0.4), (x + 2.0, y1), (x - 4.2, y1)], bevel=2.0, group='cape', dim=cd)
    Pl('cape3', 'wine', 0.5, ragged(-11.0, -3.6, -11.6, -3.2, 6, 2.6, 2), bevel=1.6, group='cape', dim=cd)
    A('cape0', 'soot', 0.55, (-5.6, -37.0), (-6.4, -29.0), 0.3, line=False, flat_shade=0, group='cape', dim=cd)
    # back panel of the surcoat (slate)
    Pl('skirt0', 'heral', 9, [(-5.6, -24.2), (0.0, -24.2), (-0.4, -15.2), (-6.6, -15.2)], bevel=1.8, group='skirt', dim=0.08)
    Pl('skirt1', 'heral', 9, ragged(-6.8, -0.2, -16.0, -7.6, 5, 2.2, 3), bevel=1.8, group='skirt', dim=0.08)
    # ---- plate legs
    legs(F, 'iron', 'iron', 'iron', greave='iron', knee=None, rth=(2.9, 2.5), rsh=(2.4, 2.0), big_boot=1.1)
    for side, z, dim in (('B', 10.7, mh.FAR), ('F', 24.7, 0.0)):
        kx = 1.2 if side == 'F' else -1.3
        Pl('leg' + side, 'iron', z, [(-1.6, -21.8), (3.8, -21.4), (3.6, -14.4), (-1.2, -14.8)], bevel=1.2, dim=dim)
        A('leg' + side, 'irond', z + 0.1, (-1.2, -18.0), (3.6, -17.8), 0.3, line=False, dim=dim)
        E('shin' + side, 'iron', z + 0.6, (kx + 0.9, -12.1), 2.4, 2.1, dim=dim, group='kneeplate' if side == 'F' else None)
        A('shin' + side, 'brass', z + 0.7, (kx - 0.6, -12.2), (kx + 2.6, -12.0), 0.28, line=False, dim=dim)
    # phase 3: the near knee plate bent outward, a loose strap
    Pl('shinF', 'iron', 25.4, [(0.6, -14.4), (4.6, -13.2), (5.2, -10.6), (2.6, -9.8), (0.8, -11.4)], bevel=0.8, group='kneebent')
    A('shinF', 'leatherd', 25.5, (0.4, -10.6), (-0.6, -7.4), 0.3, line=False, group='kneebent')
    # ---- far arm (holds the shield)
    arms(F, 'iron', 'iron', 'iron', near=False, rup=(2.4, 2.1), rfo=(2.2, 1.9))
    E('armB', 'iron', 8.6, (-1.2, -34.6), 3.4, 2.6, dim=mh.FAR)
    # ---- wide old-kingdom breastplate, slate surcoat with the castle, plate faulds
    Pl('torso', 'iron', 19, [(-6.0, -38.6), (2.6, -39.2), (6.0, -36.2), (6.9, -30.6), (5.9, -23.8), (-5.2, -23.6),
                             (-6.7, -29.0), (-7.1, -34.8)], bevel=3.4)
    A('torso', 'irond', 19.2, (2.6, -38.6), (4.2, -31.0), 0.32, line=False)                # keel
    Pl('torso', 'heral', 19.4, [(-5.6, -31.6), (6.2, -32.4), (6.6, -29.6), (5.6, -23.8), (-5.0, -23.6), (-6.1, -28.6)], bevel=1.6)
    A('torso', 'brass', 19.6, (-5.4, -31.8), (6.4, -32.6), 0.32, line=False)
    Pl('torso', 'iron', 20.4, [(-3.8, -40.2), (2.0, -40.4), (3.4, -38.0), (-4.2, -37.6)], bevel=1.2)   # collar
    A('torso', 'brass', 20.6, (-4.0, -37.8), (3.2, -38.2), 0.36, line=False)
    Pl('pelvis', 'iron', 18.5, [(-5.2, -25.0), (4.8, -25.0), (5.4, -17.4), (-5.4, -17.4)], bevel=1.6)
    for yy in (-21.6, -19.0):
        A('pelvis', 'irond', 18.7, (-5.0, yy), (5.0, yy), 0.28, line=False)
    Pl('pelvis', 'leather', 21, [(-5.4, -25.8), (5.4, -25.8), (5.6, -23.4), (-5.5, -23.4)], bevel=1.0)
    Pl('pelvis', 'brass', 21.3, [(2.4, -25.6), (4.8, -25.6), (4.8, -23.6), (2.4, -23.6)], bevel=0.5)
    # front surcoat panel: faded slate, a pale band, the castle; torn hem
    Pl('tabard', 'heral', 27, ragged(-1.8, 6.2, -23.6, -8.6, 6, 2.4, 1), bevel=2.0)
    A('tabard', 'ash', 27.2, (-1.6, -22.2), (6.2, -22.4), 0.45, line=False)
    castle(F, 'tabard', 27.4, 0.6, -15.6, s=1.05)
    castle(F, 'tabard', 27.5, 0.6, -15.6, s=1.05, mat='glow', gate='glow', group='crest_glow3')
    # ---- head: rounded closed helm with a low comb, visor slit, breaths, brass rim (cousin of Raul's)
    A('head', 'iron', 29, (0.2, -38.8), (0.4, -36.0), 2.9)
    E('head', 'iron', 33, (0.2, -43.8), 4.6, 5.1)
    Pl('head', 'iron', 33.4, [(0.6, -46.8), (4.4, -46.6), (5.6, -44.0), (5.4, -40.6), (3.2, -38.6), (0.8, -39.4)], bevel=1.4)
    A('head', 'dark', 33.7, (1.6, -44.4), (5.4, -44.2), 0.45, line=False)
    E('head', 'eye', 33.9, (4.3, -44.3), 0.45, 0.4, line=False)
    for (x, y) in ((3.4, -41.4), (4.4, -41.6), (3.9, -40.4)):
        E('head', 'dark', 33.8, (x, y), 0.26, 0.26, line=False)
    Pl('head', 'iron', 32.6, [(-3.8, -48.2), (-0.6, -49.8), (2.0, -49.2), (2.4, -47.8), (-3.6, -47.0)], bevel=0.8)
    A('head', 'brass', 33.95, (-4.2, -39.8), (5.2, -40.0), 0.4, line=False)
    A('head', 'irond', 33.6, (-3.2, -47.4), (-4.2, -41.0), 0.3, line=False)
    # phase 3: a crack across the visor
    A('head', 'dark', 34.0, (2.2, -47.0), (3.8, -42.4), 0.28, line=False, group='vcrack')
    A('head', 'dark', 34.0, (3.8, -42.4), (3.0, -39.6), 0.24, line=False, group='vcrack')
    # ---- near arm: plate, big layered pauldron (torn off in phase 3: mail + a strap)
    arms(F, 'iron', 'iron', 'iron', far=False, rup=(2.4, 2.1), rfo=(2.2, 1.9))
    E('armF', 'iron', 41, (0.6, -35.0), 3.9, 3.1, group='pauldF')
    E('armF', 'iron', 41.2, (1.0, -32.6), 3.3, 1.6, group='pauldF')
    A('armF', 'brass', 41.4, (-2.6, -36.8), (3.8, -36.4), 0.5, line=False, group='pauldF')
    A('armF', 'irond', 41.3, (-2.0, -33.8), (3.6, -33.4), 0.3, line=False, group='pauldF')
    E('armF', 'ash', 40.8, (0.8, -34.6), 2.9, 2.4, group='torn')
    for yy in (-35.6, -34.2):
        A('armF', 'irond', 40.9, (-1.6, yy), (3.0, yy - 0.2), 0.25, line=False, flat_shade=1, group='torn')
    A('armF', 'leatherd', 41.0, (-1.4, -36.6), (2.6, -31.8), 0.32, line=False, group='torn')
    E('foreF', 'iron', 41.4, (1.8, -26.6), 2.3, 1.9)               # couter
    # ---- greatsword (raw px from the near hand; long grip so the far hand can join it)
    A('weapon', 'leather', 41.5, W(-6.6, 0), W(3.0, 0), 1.0, raw=True, group='weapon', line=False)
    E('weapon', 'iron', 41.6, W(-7.8, 0), 1.5, 1.5, raw=True, group='weapon')
    A('weapon', 'iron', 42.4, W(3.6, 0), W(4.6, -7.4), 0.95, raw=True, group='weapon')
    A('weapon', 'iron', 42.4, W(3.6, 0), W(4.6, 7.4), 0.95, raw=True, group='weapon')
    E('weapon', 'brass', 42.5, W(3.6, 0), 1.1, 1.1, raw=True, group='weapon')
    Pl('weapon', 'blade', 42.2, [W(4.4, -2.2), W(44.0, -1.6), W(50.0, 0), W(44.0, 1.6), W(4.4, 2.2)], raw=True,
       bevel=1.5, group='weapon')
    A('weapon', 'irond', 42.3, W(6.0, 0), W(36.0, 0), 0.35, raw=True, group='weapon', line=False, flat_shade=1)
    F.tip = ('weapon', W(50.0, 0), W(4.4, 0))
    # ---- the fortress shield on the far hand (between the body and the near arm)
    hx, hy = F.hcB[0], F.hcB[1] + SH_DROP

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
    shield_shapes(add, 35)
    return F


GAR_VAR = {
    'a': ('torn', 'kneebent', 'vcrack', 'crest_glow', 'crest_glow3'),           # phases 1-2: shield, intact
    'b': ('shield', 'pauldF', 'kneeplate', 'crest_glow', 'crest_glow3'),        # phase 3: shield set down, broken
}


def spark(x, y, k=0):
    """a small pale clang spark (world px)"""
    out = []
    for i in range(5):
        a = math.radians(i * 72 + k * 20)
        out.append(fxshape('capsule', 'white', 47, p0=(x + 1.2 * math.cos(a), y + 1.2 * math.sin(a)),
                           p1=(x + 4.0 * math.cos(a), y + 4.0 * math.sin(a)), r0=0.45, r1=0.3, line=False))
    return out


def planted_sword(tip, ang, z=8.1):
    """the greatsword standing on its point: tip (world px) in the floor, the blade rising at ang degrees from
    the floor toward the hilt (< 90 leans back toward the kneeling man); drawn just above the far arm"""
    tx, ty = tip
    ux, uy = -math.cos(math.radians(ang)), -math.sin(math.radians(ang))

    def P(d, o=0.0):
        return (tx + ux * d - uy * o, ty + uy * d + ux * o)
    out = [fxshape('poly', 'blade', z, pts=[P(45.6, -2.2), P(6.0, -1.6), P(0.0), P(6.0, 1.6), P(45.6, 2.2)], bevel=1.5),
           fxshape('capsule', 'irond', z + 0.05, p0=P(14.0), p1=P(44.0), r0=0.35, r1=0.35, line=False, flat_shade=1),
           fxshape('capsule', 'iron', z + 0.1, p0=P(46.4), p1=P(47.4, -7.4), r0=0.95, r1=0.95),
           fxshape('capsule', 'iron', z + 0.1, p0=P(46.4), p1=P(47.4, 7.4), r0=0.95, r1=0.95),
           fxshape('ellipse', 'brass', z + 0.12, c=P(46.4), rx=1.1, ry=1.1),
           fxshape('capsule', 'leather', z + 0.08, p0=P(47.0), p1=P(56.6), r0=1.0, r1=1.0, line=False),
           fxshape('ellipse', 'iron', z + 0.1, c=P(57.8), rx=1.5, ry=1.5)]
    return out


def drape_low(A, skip=()):
    """keep the cape's and back skirt's hems above the floor in crouching / kneeling frames: the cloth follows the
    body rigidly there, swung back"""
    for name, a in A.items():
        if name in skip:
            continue
        for _, p_ in a['frames']:
            if 'drape' in p_:
                continue
            ry = (p_.get('root') or (0, 0))[1]
            if ry >= 12.0:
                p_['drape'] = {'cape': [0, 4, 18, 48], 'skirt': [8, 40]}
            elif ry >= 6.5:
                p_['drape'] = {'cape': [0, 2, 8, 24], 'skirt': [4, 20]}
    return A


def anims_garrick(F, var):
    base = GAR_VAR[var]

    def H(*extra, show=()):
        return tuple(x for x in base + tuple(extra) if x not in show)
    A = {}
    if var == 'a':
        # ---------------- phases 1-2: shield in front, the greatsword forward under it
        g = stance(10.0, -10.0, 1.8, torso=4, head=-2, hB=(14.0, -52.0), shield_=0, hF=(16.0, -40.0), weapon_=-4, hide=H())
        A['idle'] = breathe(g, amp=1.0, ticks=(16, 14, 16, 14))
        wb = Q(g, fF=None, fB=None, torso=6)
        A['walk'] = walk_cycle(wb, step=18, ticks=8, lift=3.2, bob=1.0, arm=lambda i, ph: dict(
            hF=(16.0 + 1.0 * math.cos(math.pi * i / 4), -40.0 + 0.6 * abs(math.sin(math.pi * i / 4))),
            hB=(14.0, -52.0 + 0.6 * abs(math.sin(math.pi * i / 4)))))
        h = hurt_pair(g, hand=(-2, 1))
        for _, p_ in h['frames']:
            p_['torso'] = g['torso'] + (p_['torso'] - g['torso']) * 0.4
            p_['head'] = g['head'] + (p_['head'] - g['head']) * 0.5
        A['hurt'] = h
        A['block'] = dict(loop=False, frames=[(4, Q(g, hB=(12.0, -52.6), shield_=-4, torso=1, root=(-2.0, 2.2), fx=spark(30.0, -60.0))),
                                              (8, Q(g, hB=(13.0, -52.2), shield_=-2, torso=3, root=(-1.0, 2.0)))])
        # posture broken: the shield arm drops, the sword point hits the floor, down on one knee (1.6 s)
        kn = Q(g, fF=(12.0, 0), fB=(-12.0, 0.6, 72), root=(0, 14.5), torso=16, head=16, hF=(18.0, -36.0), weapon_=66,
               hB=(6.0, -32.0), shield_=-16)
        A['stagger'] = dict(loop=False, frames=[
            (6, Q(g, torso=-14, head=-14, root=(-3.0, 1.0), hF=(10.0, -50.0), weapon_=-40, hB=(6.0, -54.0), shield_=-20)),
            (10, Q(g, torso=12, head=8, root=(1.0, 8.0), fF=(12.0, 0), fB=(-12.0, 0.6, 40), hF=(17.0, -34.0), weapon_=40,
                   hB=(8.0, -40.0), shield_=-10)),
            (40, kn), (40, Q(kn, head=20, torso=18, root=(0, 15.0)))])
        # the intro: standing guard at the door, hands on the pommel of the planted sword
        sen = Q(g, fF=(6.0, 0), fB=(-6.0, 0), root=(0, 0.5), torso=0, head=2, hF=(14.0, -51.0), weapon_=88, hB=(9.0, -44.0),
                shield_=3)
        A['sentinel'] = breathe(sen, amp=0.6, ticks=(20, 16, 20, 16), arm_keys=())
        # recognise: he sees Raul's crest / sword knot - stillness, then the stance changes
        A['recognise'] = dict(loop=False, frames=[
            (24, Q(sen, head=10, torso=2)),
            (20, Q(sen, head=14, torso=4, hF=(14.0, -54.0), weapon_=88, hB=(8.0, -42.0), shield_=6)),
            (44, Q(sen, head=16, torso=5, hF=(14.0, -54.4), weapon_=89, hB=(7.0, -40.0), shield_=8, root=(0, 1.2))),
            (14, Q(sen, head=-6, torso=-2, hF=(12.0, -58.0), weapon_=60, root=(0, 0.8))),
            (18, Q(g, fF=(11.0, 0), fB=(-11.0, 0), root=(-1.0, 2.6), torso=2, head=-4, hF=(14.0, -46.0), weapon_=-30)),
            (40, g),
        ])
        # A01 성채 두 번 (W 0.85 / A 0.15 x2 / R 0.65): the back of the blade struck twice on the shield's edge,
        # then the shield and a horizontal cut
        top = (14.0 + 6.0, -52.0 - 23.0)
        c0 = Q(g, hF=(8.0, -62.0), weapon_=-14, torso=2, head=-4)
        c1 = Q(g, hF=(4.0, -66.0), weapon_=-40, torso=0, head=-4)
        c3 = Q(g, hF=(-6.0, -46.0), weapon_=172, hB=(10.0, -52.0), torso=-6, head=-2, root=(-1.6, 2.4), fF=(11.0, 0), fB=(-11.0, 0))
        ca = Q(g, hB=(27.0, -50.0), shield_=4, torso=16, head=-6, fF=(15.0, 0), fB=(-11.0, 0.4, 20), root=(4.0, 3.2),
               hF=(-2.0, -46.0), weapon_=176)
        cb = Q(ca, hB=(30.0, -49.0), root=(5.0, 3.4), torso=18)
        cg = Q(ca, hB=(18.0, -50.0), hF=(6.0, -50.0), weapon_=-140, torso=10, root=(4.0, 3.0))
        cc = Q(g, hB=(12.0, -50.0), shield_=-6, hF=(24.0, -46.0), weapon_=-6, torso=16, head=-6, fF=(15.0, 0),
               fB=(-11.0, 0.4, 20), root=(5.0, 3.4))
        cd_ = Q(cc, hF=(22.0, -44.0), weapon_=12, torso=18, root=(5.4, 3.6))
        cr = Q(cd_, hF=(18.0, -36.0), weapon_=30, torso=20, head=0, root=(5.0, 4.2))
        # the two beats 0.3 s apart: the shield blow, then (a readable beat later) the level cut
        # (one 11-tick window like every other boss blow: a dodge's i-frames or one parry answer it)
        a01 = attack(T(0.85), 11, T(0.65),
                     [(8, c0), (6, Q(c1, fx=spark(top[0] - 2.0, top[1]))), (8, c1), (6, Q(c1, fx=spark(top[0] - 2.0, top[1], 1))),
                      (8, c0), (15, c3)],
                     [(3, ca), (2, cb), (2, cg), (2, cc), (2, cd_)],
                     [(22, cr), (17, Q(g, torso=8, root=(2.0, 2.4)))])
        a01['hit'] = (6, 11)                # one window: the shield blow and the cut are one motion (one answer)
        a01['hitparts_list'] = [['shield'], ['weapon']]
        a01['boxclip'] = 10
        a01['tips'] = True
        A['castle'] = a01
        # A02 문턱 지키기: the shield's foot set on the floor, one foot forward (the 1.2 s windup) ...
        th0 = Q(g, fF=(16.0, 0), fB=(-12.0, 0), root=(1.0, 10.0), torso=22, head=4, hB=(18.0, -26.0), shield_=0,
                hF=(2.0, -54.0), weapon_=-150)
        th1 = Q(th0, root=(1.2, 10.6), torso=23)
        th2 = Q(th0, root=(2.0, 10.2), torso=25, head=2, fB=(-13.0, 0.4, 16))
        A['threshold'] = dict(loop=False, frames=[(12, Q(g, hB=(17.0, -40.0), torso=12, root=(0.5, 5.0), hF=(8.0, -50.0), weapon_=-100)),
                                                  (20, th0), (20, th1), (20, th2)])
        # ... the shield charge (loop while he runs) ...
        rb = Q(th0, fF=None, fB=None, root=(2.0, 6.0), torso=22, hB=(22.0, -32.0))
        ch = walk_cycle(rb, step=26, ticks=3, lift=5.0, bob=1.2, arm=lambda i, ph: dict(hB=(22.0, -32.0 + 0.8 * ph)))
        A['charge'] = ch
        # ... and the chop over the shield at its end (heavy)
        k0 = Q(g, fF=(14.0, 0), fB=(-11.0, 0), root=(2.0, 5.0), torso=10, head=-2, hB=(20.0, -36.0), shield_=0,
               hF=(6.0, -68.0), weapon_=-100)
        ka = Q(k0, hF=(24.0, -52.0), weapon_=20, torso=18, root=(3.0, 6.0))
        kb = Q(k0, hF=(26.0, -36.0), weapon_=62, torso=24, root=(3.4, 7.0), head=4)
        kr = Q(kb, hF=(25.0, -32.0), weapon_=68, torso=26, head=8, root=(3.4, 7.4), hB=(16.0, -32.0))
        A['chop'] = attack(14, T(0.15), T(1.3), [(14, k0)], [(4, ka), (5, kb)],
                           [(48, kr), (30, Q(g, torso=10, root=(2.0, 3.0)))])
        # A03 역상 군령 (W 1.5 / A 0.15 / R 1.3): the shield raised, its crest flaring; the sword drawn low behind,
        # then the reversed rising cut that sends the wave along its diagonal
        o0 = Q(g, hB=(15.0, -58.0), shield_=0, hF=(-4.0, -38.0), weapon_=160, torso=-4, head=-4, root=(-1.0, 3.0),
               fF=(12.0, 0), fB=(-12.0, 0), hide=H(show=('crest_glow',)))
        o1 = Q(o0, hide=H())
        o2 = Q(o0, root=(-1.4, 4.4), torso=-6, hF=(-6.0, -34.0), weapon_=166)
        o3 = Q(o2, hide=H())
        oa = Q(g, hB=(10.0, -54.0), shield_=-8, hF=(22.0, -46.0), weapon_=-28, torso=12, head=-10, fF=(15.0, 0),
               fB=(-11.0, 0.4, 20), root=(3.0, 2.4))
        ob = Q(oa, hF=(18.0, -64.0), weapon_=-62, torso=6, root=(3.4, 1.6))
        orr = Q(ob, hB=(4.0, -40.0), shield_=20, hF=(14.0, -68.0), weapon_=-80, torso=2, head=-4, root=(3.4, 1.8))
        A['order'] = attack(T(1.5), T(0.15), T(1.3), [(16, o0), (14, o1), (14, o0), (14, o3), (16, o2), (16, o3)],
                            [(4, oa), (5, ob)], [(44, orr), (34, Q(g, torso=6, root=(1.0, 2.4)))], box=False)
        # A04 지킨 자의 반격 (W 1.05 / A 0.15 x2 / R 1.4): the shield lowered, the hilt to the chest, two quick cuts,
        # then a long stop
        q0 = Q(g, hB=(4.0, -38.0), shield_=26, hF=(10.0, -56.0), weapon_=-90, torso=2, head=4, root=(0, 2.0),
               fF=(9.0, 0), fB=(-10.0, 0))
        q1 = Q(q0, root=(0, 2.6), head=6)
        q2 = Q(q0, hF=(6.0, -60.0), weapon_=-104, torso=-2, root=(-0.8, 2.4))
        qa = Q(g, hB=(4.0, -40.0), shield_=26, hF=(24.0, -50.0), weapon_=26, torso=14, head=-6, fF=(14.0, 0),
               fB=(-10.0, 0.4, 20), root=(3.4, 3.0))
        qb = Q(qa, hF=(22.0, -40.0), weapon_=48, torso=16, root=(3.8, 3.4))
        qg = Q(qa, hF=(16.0, -58.0), weapon_=-64, torso=8, root=(3.4, 2.6))
        qc = Q(qa, hF=(26.0, -46.0), weapon_=-4, torso=16, root=(5.0, 3.2))
        qd = Q(qc, hF=(24.0, -44.0), weapon_=14, torso=18, root=(5.4, 3.4))
        qr = Q(qd, hF=(20.0, -30.0), weapon_=62, torso=22, head=8, root=(5.0, 5.0), hB=(2.0, -36.0))
        a04 = attack(T(1.05), 11, T(1.4), [(14, q0), (24, q1), (25, q2)],
                     [(2, qa), (2, qb), (3, qg), (2, qc), (2, qd)],
                     [(50, qr), (34, Q(g, torso=8, root=(2.0, 2.4)))])
        a04['hit'] = (3, 8)                 # the two quick cuts: one window (one answer), then the long stop
        A['counter'] = a04
        # phase-2 cue: the sword point set on the floor, the shield raised, its crest glowing, a low command
        m0 = Q(g, hF=(18.0, -51.0), weapon_=88, hB=(12.0, -60.0), shield_=0, torso=0, head=-2, root=(0, 1.0),
               fF=(9.0, 0), fB=(-9.0, 0))
        mg = Q(m0, hide=H(show=('crest_glow',)), head=-4)
        A['command'] = dict(loop=False, frames=[(14, m0), (14, mg), (12, m0), (14, mg), (12, m0), (14, mg), (16, mg),
                                                (14, Q(g, torso=2, root=(0, 1.6))), (14, g)])
    else:
        # ---------------- phase 3: the shield set down on the debris, the greatsword in both hands; the near
        # pauldron gone, the visor cracked, a bent knee - the joints move anyway, in jerks
        g = stance(11.0, -11.0, 2.6, torso=8, head=0, hF=(12.0, -50.0), weapon_=-58, gB=-7.0, hide=H())
        hitch = Q(g, torso=14, head=-8, hF=(12.0, -47.0), weapon_=-50, root=(0, 3.4))
        A['idle'] = dict(loop=True, frames=[(16, g), (12, Q(g, root=(0, 3.2), torso=9)), (5, hitch), (14, Q(g, root=(0, 3.0))),
                                            (12, Q(g, torso=9, head=2))])
        wb = Q(g, fF=None, fB=None, torso=10)
        wk = walk_cycle(wb, step=18, ticks=8, lift=2.6, bob=1.0)
        for i, (_, p_) in enumerate(wk['frames']):        # limp: the bent near knee will not take the weight
            if i in (1, 2):
                r = p_['root']; p_['root'] = (r[0], r[1] + 2.2); p_['torso'] = 16; p_['head'] = -6
        A['walk'] = wk
        h = hurt_pair(g, hand=(-2, 1))
        for _, p_ in h['frames']:
            p_['torso'] = g['torso'] + (p_['torso'] - g['torso']) * 0.5
        A['hurt'] = h
        kn = Q(g, fF=(12.0, 0), fB=(-12.0, 0.6, 72), root=(0, 14.5), torso=18, head=18, hF=(18.0, -34.0), weapon_=66, gB=None,
               hB=(6.0, -28.0))
        A['stagger'] = dict(loop=False, frames=[
            (6, Q(g, torso=-14, head=-14, root=(-3.0, 1.0), hF=(8.0, -58.0), weapon_=-80, gB=None, hB=(-4.0, -50.0))),
            (10, Q(g, torso=12, head=8, root=(1.0, 8.0), fF=(12.0, 0), fB=(-12.0, 0.6, 40), hF=(17.0, -34.0), weapon_=40,
                   gB=None, hB=(4.0, -36.0))),
            (40, kn), (40, Q(kn, head=22, torso=20, root=(0, 15.0)))])
        # phase-3 cue (starts with the shield): the shield lowered and set down, the short kingdom salute (blade
        # upright before the face, fist on the chest), then both hands on the hilt
        ga = stance(10.0, -10.0, 1.8, torso=4, head=-2, hB=(14.0, -52.0), shield_=0, hF=(16.0, -40.0), weapon_=-4)
        sh = H(show=('shield',))
        u0 = Q(ga, hide=sh, hB=(10.0, -36.0), shield_=6, torso=10, head=6, root=(0, 4.0))
        u1 = Q(ga, hide=sh, hB=(14.0, -30.0), shield_=4, torso=14, head=10, root=(0, 6.0), hF=(14.0, -42.0), weapon_=30)
        u2 = Q(ga, hide=H(), hB=(6.0, -48.0), hF=(9.0, -56.0), weapon_=-90, torso=2, head=4, root=(0, 1.6),
               fF=(7.0, 0), fB=(-7.0, 0))
        u3 = Q(u2, head=12, torso=4)
        A['salute'] = dict(loop=False, frames=[(16, u0), (16, u1), (16, u2), (34, u3), (10, Q(g, hF=(10.0, -52.0), weapon_=-70)),
                                               (14, g)])
        # A05 마지막 성문 (W 1.4 / A 0.15 x3 / R 1.6): both hands, three long cuts - across, back across, and the
        # last one straight down - then the blade stays in the floor for 1.6 s
        w0 = Q(g, hF=(2.0, -66.0), weapon_=-150, gB=-7.0, torso=-4, head=-2, root=(-1.0, 3.0), fF=(12.0, 0), fB=(-12.0, 0))
        w1 = Q(w0, torso=4, head=-10, root=(-1.0, 4.6), hF=(3.0, -63.0))                 # a joint gives, forced back
        w2 = Q(w0, root=(-1.4, 3.6), torso=-6, hF=(1.0, -67.0))
        x1 = Q(g, hF=(26.0, -50.0), weapon_=-4, gB=-7.0, torso=16, head=-6, fF=(16.0, 0), fB=(-11.0, 0.4, 20), root=(5.0, 3.6))
        x1b = Q(x1, hF=(24.0, -48.0), weapon_=14, root=(5.6, 3.8))
        y0 = Q(x1, hF=(6.0, -54.0), weapon_=172, torso=6, root=(5.0, 3.0))
        y1 = Q(x1, hF=(24.0, -46.0), weapon_=2, torso=14, root=(7.0, 3.4))
        y1b = Q(y1, hF=(22.0, -44.0), weapon_=-14, root=(7.4, 3.4))
        z0 = Q(g, hF=(10.0, -72.0), weapon_=-100, gB=-7.0, torso=-2, head=-6, fF=(16.0, 0), fB=(-11.0, 0), root=(7.0, 1.6))
        z1 = Q(z0, hF=(26.0, -48.0), weapon_=30, torso=18, root=(9.0, 4.4))
        z1b = Q(z0, hF=(27.0, -34.0), weapon_=74, torso=26, head=6, root=(9.4, 6.0))
        zr = Q(z1b, hF=(26.0, -31.0), weapon_=78, torso=28, head=12, root=(9.4, 6.6))
        a05 = attack(T(1.4), T(0.15) * 3 + 10 + 12, T(1.6), [(20, w0), (30, w1), (34, w2)],
                     [(4, x1), (5, x1b), (10, y0), (4, y1), (5, y1b), (12, z0), (4, z1), (5, z1b)],
                     [(60, zr), (36, Q(g, torso=12, root=(3.0, 3.0)))])
        a05['hits'] = [(3, 5), (6, 8), (9, 11)]
        a05['hit'] = (3, 5)
        A['gate'] = a05
        # Raul's three-beat pursuit, in both hands and forced
        t0 = Q(g, hF=(8.0, -60.0), weapon_=-92, gB=-7.0, torso=2, head=-2, fF=(11.0, 0), fB=(-10.0, 0), root=(0, 2.4))
        t1 = Q(t0, root=(0, 3.0), torso=6, head=-8)                                         # a shoulder hitch
        c1 = Q(g, hF=(24.0, -52.0), weapon_=-6, gB=-7.0, torso=12, head=-6, fF=(15.0, 0), fB=(-11.0, 0.4, 16), root=(3.0, 3.0))
        k1 = Q(g, hF=(10.0, -62.0), weapon_=-118, gB=-7.0, torso=2, fF=(10.0, 0), fB=(-14.0, 0), root=(1.0, 2.6))
        c2 = Q(g, hF=(24.0, -42.0), weapon_=22, gB=-7.0, torso=16, head=-6, fF=(16.0, 0), fB=(-11.0, 0.4, 16), root=(3.0, 3.6))
        k2 = Q(g, hF=(11.0, -64.0), weapon_=-104, gB=-7.0, torso=0, fF=(10.0, 0), fB=(-14.0, 0), root=(1.0, 2.6))
        c3 = Q(g, hF=(26.0, -48.0), weapon_=6, gB=-7.0, torso=20, head=-8, fF=(18.0, 0), fB=(-12.0, 0.4, 22), root=(4.6, 4.0))
        f3 = Q(c3, hF=(24.0, -36.0), weapon_=34, torso=24, root=(4.6, 4.6))
        tr = Q(f3, hF=(20.0, -30.0), weapon_=40, torso=26, head=4, root=(4.6, 5.2))
        tri = attack(T(0.85), T(0.9), T(1.5), [(20, t0), (8, t1), (23, t0)],
                     [(7, c1), (11, k1), (7, c2), (11, k2), (7, c3), (11, f3)],
                     [(50, tr), (40, Q(g, torso=10, root=(1.0, 3.0)))])
        tri['hits'] = [(3, 4), (5, 6), (7, 8)]
        tri['hit'] = (3, 4)
        A['triple'] = tri
        # Raul's knee-low reverse cut: tip near the floor, the far knee folded, a rising diagonal
        r0 = Q(g, hF=(14.0, -26.0), weapon_=20, gB=-7.0, torso=18, head=-4, fF=(13.0, 0), fB=(-11.0, 0.4, 66), root=(0, 11.0))
        r1 = Q(r0, root=(0, 11.6), torso=20, head=-10)
        ra = Q(g, hF=(24.0, -54.0), weapon_=-48, gB=-7.0, torso=4, head=-6, fF=(15.0, 0), fB=(-11.0, 0.4, 20), root=(3.0, 2.4))
        rb = Q(ra, hF=(18.0, -66.0), weapon_=-80, torso=-2, root=(3.0, 1.4))
        rr = Q(rb, hF=(12.0, -68.0), weapon_=-112, torso=-6, head=-8, root=(3.0, 1.2))
        A['rising'] = attack(T(1.0), T(0.18), T(1.3), [(20, r0), (40, r1)], [(5, ra), (6, rb)],
                             [(44, rr), (34, Q(g, torso=6, root=(1.0, 2.6)))])
        # A03 in both hands (the crest on his surcoat flares)
        o0 = Q(g, hF=(-2.0, -40.0), weapon_=164, gB=-7.0, torso=-4, head=-4, root=(-1.0, 3.6), fF=(12.0, 0), fB=(-12.0, 0),
               hide=H(show=('crest_glow3',)))
        o1 = Q(o0, hide=H())
        oa = Q(g, hF=(24.0, -50.0), weapon_=-28, gB=-7.0, torso=12, head=-10, fF=(15.0, 0), fB=(-11.0, 0.4, 20), root=(3.0, 2.6))
        ob = Q(oa, hF=(18.0, -66.0), weapon_=-62, torso=6, root=(3.4, 1.8))
        A['order'] = attack(T(1.5), T(0.15), T(1.3), [(16, o0), (14, o1), (14, o0), (14, o1), (16, o0), (16, o1)],
                            [(4, oa), (5, ob)], [(44, Q(ob, hF=(14.0, -70.0), weapon_=-82)), (34, Q(g, torso=8, root=(1.0, 3.0)))],
                            box=False)
        # death: the old kingdom's salute - down on one knee, the sword's point set on the floor before him, the
        # fist on the chest, the head bowed (the first hero's statue).  The last frame is held.
        kd = dict(fF=(12.0, 0), fB=(-12.0, 0.6, 72), root=(0, 14.5))
        s0 = Q(g, torso=-10, head=-12, root=(-2.0, 2.0), hF=(14.0, -54.0), weapon_=-70)
        s1 = Q(g, **kd, torso=8, head=8, hF=(20.0, -44.0), weapon_=80, gB=None, hB=(8.0, -38.0))
        sw = planted_sword((27.0, 1.5), 76.0)
        s2 = Q(s1, torso=6, head=12, hide=H('weapon'), fx=sw, hB=(13.0, -48.0), hF=(13.0, -38.0))
        s3 = Q(s2, torso=8, head=24, hF=(12.0, -37.0))
        A['salute_death'] = dict(loop=False, frames=[(10, s0), (16, s1), (18, s2), (24, s3), (60, Q(s3, head=27))])
    return drape_low(A)


def _garrick(var):
    F = build_garrick()
    return F, anims_garrick(F, var), dict(range={'castle': 3.4, 'chop': 2.6, 'counter': 4.5, 'gate': 5.4,
                                                  'triple': 4.4, 'rising': 4.3})



def _heelspear():
    F = build_heelspear()
    return F, anims_heelspear(F), dict(range={'thrust': 3.8, 'drop': 4.0})


def _rationshield():
    F = build_rationshield()
    return F, anims_rationshield(F), dict(range={'shove': 2.8, 'cleave': 2.5})


def _wallarcher():
    F = build_wallarcher()
    return F, anims_wallarcher(F), dict(range={'shove': 2.1})


def _ashrunner():
    F = build_ashrunner()
    return F, anims_ashrunner(F), dict(range={'thrust': 2.6})



def _ashhound():
    return build_ashhound(), ashhound_anims(), dict(range={'rush': 5.0, 'snap': 1.7})


# ================================================================== fx_c7: Garrick's hall and the garrison's fx
SLAB_W = 112                     # 7 tiles: one outer debris zone
FX_BOX = (-122, -114, 316, 154)
_REG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'regions', 'E-ASH')
OUTL = (20, 15, 23, 255)


class FxSheet7:
    def __init__(self):
        sk = Skeleton()
        sk.add('root', None, (0, 0), 0)
        self.ch = Character(sk, mats_ash())
        self.skel = sk
        self.tip = None
        self.muzzle = None

    def render(self, pose, box, hide=(), extra=()):
        if 'img' in pose:
            return pose['img']
        return self.ch.render({}, box, extra=tuple(extra))


def _canvas():
    from PIL import Image as _I
    return _I.new('RGBA', (FX_BOX[2], FX_BOX[3]), (0, 0, 0, 0))


def _outline(im):
    """1 px dark outline around the opaque pixels"""
    from PIL import Image as _I
    W_, H_ = im.size
    src = im.load()
    out = im.copy()
    o = out.load()
    for y in range(H_):
        for x in range(W_):
            if src[x, y][3] > 0:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if 0 <= xx < W_ and 0 <= yy < H_ and src[xx, yy][3] > 200:
                    o[x, y] = OUTL
                    break
    return out


def fx_slab(dust=0, seed=3):
    """a slab of the hall's floor (the E-ASH cap + face tiles), broken edges and a jagged underside; the top
    surface is at y = 0, centred on x = 0"""
    from PIL import Image as _I
    import random
    rnd = random.Random(seed)
    cap = _I.open(os.path.join(_REG, 'cap.png')).convert('RGBA')
    face = _I.open(os.path.join(_REG, 'face.png')).convert('RGBA')
    W_, D = SLAB_W, 22
    blk = _I.new('RGBA', (W_, D + 8), (0, 0, 0, 0))
    for x in range(0, W_, face.size[0]):
        blk.alpha_composite(face, (x, cap.size[1] - 2))
    for x in range(0, W_, cap.size[0]):
        blk.alpha_composite(cap, (x, 0))
    px = blk.load()
    # jagged underside and broken ends
    bottom = []
    for x in range(W_):
        e = min(x, W_ - 1 - x)
        d = D - 4 + int(3 * math.sin(x * 0.37 + seed) + 2 * math.sin(x * 0.11)) + (rnd.random() < 0.15)
        if e < 6:
            d = min(d, 8 + e * 2 + rnd.randint(0, 2))
        bottom.append(d)
    for x in range(W_):
        for y in range(blk.size[1]):
            if y > bottom[x]:
                px[x, y] = (0, 0, 0, 0)
            elif y > bottom[x] - 5:          # the broken underside in shadow
                r, g, b, a = px[x, y]
                k = 0.55 + 0.09 * (bottom[x] - y)
                px[x, y] = (int(r * k), int(g * k), int(b * k), a)
    # end bevels: the corners are chipped
    for x in range(3):
        for y in range(3 - x):
            px[x, y] = (0, 0, 0, 0)
            px[W_ - 1 - x, y] = (0, 0, 0, 0)
    # cracks (dark) across the surface and the face
    for cx in (rnd.randint(14, 30), rnd.randint(52, 64), rnd.randint(80, 98)):
        x, y = cx, 1
        while y < bottom[min(W_ - 1, max(0, x))] - 2:
            if 0 <= x < W_:
                px[x, y] = (34, 30, 40, 255)
            y += 1
            x += rnd.choice((-1, 0, 0, 1))
    im = _canvas()
    ox, oy = -FX_BOX[0] - W_ // 2, -FX_BOX[1]
    im.alpha_composite(blk, (ox, oy))
    if dust:
        p2 = im.load()
        for i in range(14):
            x = ox + rnd.randint(2, W_ - 3)
            y = oy + bottom[x - ox] + 2 + ((i * 5 + dust * 3) % 9)
            if 0 <= y < im.size[1]:
                p2[x, y] = (150, 143, 150, 230)
                if y + 1 < im.size[1]:
                    p2[x, y + 1] = (110, 104, 112, 180)
    return _outline(im)


def fx_socket():
    """the bare bed left in the floor while the slab is up: dark, with a pale broken rim"""
    im = _canvas()
    p2 = im.load()
    ox, oy = -FX_BOX[0] - SLAB_W // 2, -FX_BOX[1]
    for x in range(SLAB_W):
        for y in range(0, 7):
            e = min(x, SLAB_W - 1 - x)
            if e < 2 and y < 2:
                continue
            c = (29, 26, 34, 255) if y < 5 else (45, 41, 52, 255)
            if y == 0 and (x * 7) % 11 < 6:
                c = (77, 70, 85, 255)
            p2[ox + x, oy + y] = c
    return im


def fx_wave(k, L=156, ang=28.0):
    """역상 군령: the sword wave, a pale band rising from his front (0, 0) along ang degrees; k = 0..2 grows,
    3..4 fade"""
    from PIL import Image as _I, ImageDraw as _D
    im = _canvas()
    ox, oy = -FX_BOX[0], -FX_BOX[1]
    grow = [0.36, 0.7, 1.0, 1.0, 1.0][k]
    fade = [1.0, 1.0, 1.0, 0.62, 0.3][k]
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    ux, uy = ca, -sa                    # along the band (screen y down)
    nx, ny = -uy, ux                    # its normal
    lay = _I.new('RGBA', im.size, (0, 0, 0, 0))
    d = _D.Draw(lay)
    n = 36
    span = grow * L

    def edge(th_fn):
        up, lo = [], []
        for i in range(n + 1):
            sp = span * i / n
            x, y = ox + 6 + sp * ux, oy - 4 + sp * uy
            th = th_fn(i / n)
            up.append((x + nx * th, y + ny * th))
            lo.append((x - nx * th, y - ny * th))
        return up + lo[::-1]
    # thick near the front (the crest of the wave), thin tail toward his blade
    prof = lambda u: 1.2 + 5.2 * (u ** 1.6) * (1.0 if u < 0.92 else (1.0 - (u - 0.92) / 0.08 * 0.7))
    for (dt, col) in ((2.0, (20, 15, 23, int(210 * fade))), (1.0, (109, 123, 128, int(235 * fade))),
                      (0.0, (159, 179, 183, int(245 * fade))), (-1.6, (207, 226, 226, int(250 * fade))),
                      (-3.0, (238, 248, 246, int(255 * fade)))):
        d.polygon(edge(lambda u, dt=dt: max(0.4, prof(u) + dt)), fill=col)
    # a few streaks peeling off the back edge
    for j in range(4):
        u = 0.35 + 0.15 * j
        sp = span * u
        x, y = ox + 6 + sp * ux - nx * (prof(u) + 2.5), oy - 4 + sp * uy - ny * (prof(u) + 2.5)
        d.line([x - 9 * ux, y - 9 * uy, x, y], fill=(207, 226, 226, int(140 * fade)), width=1)
    im.alpha_composite(lay)
    return im


def fx_wave_tele(k, L=156, ang=28.0):
    """the guide: a dotted pale line along the wave's fixed diagonal (blinks)"""
    im = _canvas()
    p2 = im.load()
    ox, oy = -FX_BOX[0], -FX_BOX[1]
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    for i in range(int(L)):
        if (i // 4) % 2 != k % 2:
            continue
        x, y = int(round(ox + 6 + i * ca)), int(round(oy - 4 - i * sa))
        p2[x, y] = (207, 226, 226, 200)
    for d in (-2, -1, 1, 2):            # the far end tick
        x, y = int(round(ox + 6 + L * ca)), int(round(oy - 4 - L * sa))
        p2[x + d, y] = (238, 248, 246, 220)
        p2[x, y + d] = (238, 248, 246, 220)
    return im


def fx_rubble(k):
    """a few loose stones on the floor that shake (the wave's three marks)"""
    out = []
    for i, (x, r) in enumerate(((-5.0, 2.4), (0.6, 3.2), (5.6, 2.0), (2.4, 1.6))):
        y = -r * 0.7 - (1.0 if (i + k) % 2 else 0.0)
        out.append(fxshape('ellipse', 'stone', 30 + 0.1 * i, c=(x + (0.5 if k % 2 else -0.5), y), rx=r, ry=r * 0.72))
    for i in range(3):
        out.append(fxshape('ellipse', 'dust', 31, c=(-6.0 + 6.0 * i, -6.0 - 2.0 * ((i + k) % 2)), rx=0.8, ry=0.8, line=False))
    return out


def fx_shield_stand(tilt=-6.0):
    """the fortress shield set down on its point, wedged upright (its foot at (0, 0))"""
    out = []
    c, s_ = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))

    def R(x, y):
        y2 = y - 17.8
        return (x - 2.2) * c - y2 * s_, (x - 2.2) * s_ + y2 * c

    def add(kind, mat, z, group=None, **geo):
        g = dict(geo)
        if kind == 'poly':
            g['pts'] = [R(x, y) for x, y in g['pts']]
        elif kind == 'capsule':
            g['p0'] = R(*g['p0']); g['p1'] = R(*g['p1'])
        else:
            g['c'] = R(*g['c'])
        out.append(fxshape(kind, mat, z, **g))
    shield_shapes(add, 20, glow=False)
    out += dust_puff(-6.0, 0.0, -1, 3, z=40) + dust_puff(6.0, 0.0, 1, 2, z=40)
    return out


def fx_ashball(k):
    out = [fxshape('ellipse', 'ashd', 30, c=(0, -4.0), rx=4.6, ry=4.0),
           fxshape('ellipse', 'dust', 30.5, c=(-1.0 + 0.4 * k, -5.0), rx=2.6, ry=2.0, line=False)]
    for i in range(3):
        a = i * 2.1 + k * 0.9
        out.append(fxshape('ellipse', 'dust', 31, c=(-3.0 - 2.2 * i + math.cos(a), -4.0 + math.sin(a) * 1.4),
                           rx=1.4 - 0.3 * i, ry=1.1 - 0.2 * i, line=False))
    return out


def fx_ashburst(k):
    r = [6.0, 10.0, 12.5, 13.0][k]
    out = []
    for i in range(13):
        a = math.pi * (i / 12.0)
        x = math.cos(a) * r * (0.6 + 0.4 * ((i * 3) % 5) / 4)
        y = -abs(math.sin(a)) * r * 0.9 - 2.0
        rr = (3.4 - 0.5 * k) * (0.8 + 0.2 * (i % 3))
        out.append(fxshape('ellipse', 'dust' if (i + k) % 2 else 'ashd', 30 + 0.05 * i, c=(x, y), rx=rr, ry=rr * 0.8,
                           line=k < 2))
    return out


def fx_anims():
    from mobs_c5 import fx_aim
    A = {}
    A['slab'] = dict(loop=True, frames=[(60, {'img': fx_slab()})])
    A['slab_warn'] = dict(loop=True, frames=[(6, {'img': fx_slab(1)}), (6, {'img': fx_slab(2)})])
    A['slab2'] = dict(loop=True, frames=[(60, {'img': fx_slab(seed=8)})])
    A['slab2_warn'] = dict(loop=True, frames=[(6, {'img': fx_slab(1, seed=8)}), (6, {'img': fx_slab(2, seed=8)})])
    A['socket'] = dict(loop=True, frames=[(60, {'img': fx_socket()})])
    A['wave'] = dict(loop=False, frames=[(3, {'img': fx_wave(0)}), (3, {'img': fx_wave(1)}), (4, {'img': fx_wave(2)}),
                                         (5, {'img': fx_wave(3)}), (6, {'img': fx_wave(4)})])
    A['wave_tele'] = dict(loop=True, frames=[(6, {'img': fx_wave_tele(0)}), (6, {'img': fx_wave_tele(1)})])
    A['rubble'] = dict(loop=True, frames=[(3, {'fx': fx_rubble(0)}), (3, {'fx': fx_rubble(1)})])
    A['shield_stand'] = dict(loop=True, frames=[(60, {'fx': fx_shield_stand()})])
    A['shield_land'] = dict(loop=False, frames=[(4, {'fx': fx_shield_stand(-14.0)}), (6, {'fx': fx_shield_stand(-4.0)})])
    A['ashball'] = dict(loop=True, frames=[(4, {'fx': fx_ashball(k)}) for k in range(3)])
    A['ashburst'] = dict(loop=False, frames=[(3, {'fx': fx_ashburst(0)}), (4, {'fx': fx_ashburst(1)}),
                                             (6, {'fx': fx_ashburst(2)}), (8, {'fx': fx_ashburst(3)})])
    for L in range(40, 181, 20):
        A['aim%d' % L] = dict(loop=True, frames=[(60, {'img': fx_aim(L, FX_BOX)})])
    return A


def _fx():
    return FxSheet7(), fx_anims(), {}



SHEETS = {
    'fx_c7': ('fx', _fx, FX_BOX),
    'mob_ashhound': ('beast', _ashhound, (-40, -44, 84, 48)),
    'mob_heelspear': ('fig', _heelspear, (-70, -80, 160, 90)),
    'mob_rationshield': ('fig', _rationshield, (-70, -90, 150, 100)),
    'mob_wallarcher': ('fig', _wallarcher, (-70, -90, 150, 100)),
    'mob_ashrunner': ('fig', _ashrunner, (-70, -70, 150, 80)),
    'boss_garrick': ('fig', lambda: _garrick('a'), (-100, -150, 270, 160)),
    'boss_garrick3': ('fig', lambda: _garrick('b'), (-100, -150, 270, 160)),
}
