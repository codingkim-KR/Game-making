# Chapter 6 "소금바람의 잔세" enemies and the optional boss Rota with her attendant 단추 (E-SALT: the salt
# wind remnant - lime-white salt crust, broken irrigation, bleached wheat; a sunless slate-blue harbour, so
# the figures carry warm bleached wheat / bone values and lime-white salt against it).
#
#   mob_saltrat    E-SALT-N01 소금턱 쥐      tiny rat (0.42 m): a wedge jaw of salt crystal, translucent
#                                            whiskers, crystals along the back that glint when it curls up
#   mob_porter     E-SALT-N02 짐틀 멜꾼      2.6 m porter: a tall empty wooden carrying frame on the back, a
#                                            massive near arm, short bent legs, a tumpline over the brow and the
#                                            salt-crusted strap down the spine (his weak spot)
#   mob_mourner    E-SALT-N03 뒤집힌 망부    1.95 m fisher: long webbed fingers, a salt-stiff net mantle with
#                                            three glass floats, a barbed harpoon
#   mob_sandpiper  E-SALT-N04 유리부리 도요  1.25 m shorebird: long thin legs, a straight transparent glass
#                                            beak, ragged low wings
#   mob_saltbow    E-SALT-N05 염창 석궁잔류  1.9 m warehouse guard: the near forearm grown into a boxy mineral
#                                            crossbow, a half helmet, a salt-encrusted quilted uniform
#   mob_button     단추                      1.25 m attendant: an oversized coat with one big button, a flat
#                                            steward cap, a tray with empty plates
#   boss_rota      로타 (E-SALT-B02 adapted) 2.3 m monster-knight, the galley's last captain: a low captain's
#                                            cap, the folded lace tablecloth for a mantle, a bone-white anchor on
#                                            its chain, a pale teal lantern at the belt
#   fx_c6          the net (flight / landing / floor), the salt bolt + burst, the flipped table, the anchor
#                  (flying / landed), the landing mark, the tide ripple, the crack, aim lines
#
# Humans are built on mobs_human.Fig, the rat and the bird on mobs_beast.QuadSkel/Beast; nothing in those
# modules is modified.  No bright red / orange anywhere (reserved for attack warnings).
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
def mats_salt():
    """salt-wind remnant: lime-white salt crust, bleached wheat and bone, dull rusted irrigation iron, pale
    teal water / glass, sun-greyed cloth and lace, a faded sea-green coat"""
    return {
        'salt': M(['#3d4236', '#6a725d', '#9ba68a', '#c9d2b2', '#e9efd6'], cut=C5, amb=0.42, spec=0.25, shine=10),
        'saltd': M(['#23271f', '#3b4135', '#5a624f', '#7b846b'], cut=C4, amb=0.3),
        'wheat': M(['#2f281b', '#544833', '#7d6f50', '#a59772', '#c9bc95'], cut=C5, amb=0.3),
        'bone': M(['#3a372e', '#696453', '#9c967f', '#c8c2a8', '#e2dcc4'], cut=C5, amb=0.34),
        'rust': M(['#191411', '#2e241d', '#45372b', '#5d4b3a', '#74604b'], cut=C5, amb=0.2),
        'iron': M(['#131417', '#24262a', '#383b40', '#53575b', '#73777a', '#979a99'],
                  cut=[0.22, 0.40, 0.58, 0.78, 0.97], spec=0.32, shine=8, rim=0.3, amb=0.16),
        'irond': M(['#0e0f12', '#1b1d21', '#2a2c31', '#3c3f44'], cut=C4, spec=0.2, shine=7, amb=0.16),
        'teal': M(['#16292b', '#24403f', '#38605c', '#538581', '#7aa9a2'], cut=C5, amb=0.3),
        'glass': M(['#4a6463', '#7a9b97', '#aecdc6', '#dcefe9'], cut=C4, spec=0.6, shine=16, rim=0.35, amb=0.5),
        'glow': M(['#6b938c', '#9cc4bb', '#cbe8df', '#eef9f4'], cut=[0.3, 0.55, 0.8], amb=0.85),
        'cloth': M(['#1b1b1a', '#30302d', '#4a4944', '#67655d', '#86837a'], cut=C5),
        'clothd': M(['#121211', '#1f1f1d', '#2f2e2b', '#43413c'], cut=C4),
        'lace': M(['#46443e', '#76736a', '#a6a296', '#cfccc0', '#ebe9e0'], cut=C5, amb=0.36),
        'sea': M(['#101817', '#1b2827', '#2a3b39', '#3d5250', '#546a66'], cut=C5, amb=0.24),
        'leather': M(['#161210', '#2a221c', '#413429', '#594837', '#715d47'], cut=C5),
        'wood': M(['#1c1916', '#332e28', '#4e463b', '#6a6050', '#867b66'], cut=C5),
        'woodd': M(['#121110', '#211f1c', '#332f2a', '#47423a'], cut=C4),
        'rope': M(['#2a261d', '#4a4434', '#6c654e', '#8d8569'], cut=C4),
        'net': M(['#3c3a31', '#5f5b4b', '#878169', '#aaa489'], cut=C4, amb=0.36),
        'fur': M(['#191715', '#2d2925', '#443f38', '#5f5850', '#7b7369'], cut=C5, rim=0.25, amb=0.28),
        'furl': M(['#3b3630', '#5e574d', '#857c6e', '#a89f8e'], cut=C4, amb=0.34),
        'skin': M(['#202325', '#383d3e', '#535958', '#717773', '#91958e'], cut=C5, amb=0.32, rim=0.15),
        'skind': M(['#16191a', '#272b2c', '#3a3f3f', '#4f5554'], cut=C4, amb=0.28),
        'feather': M(['#272724', '#43423d', '#66645b', '#8d8a7d', '#b4b09f', '#d3cfbd'],
                     cut=[0.2, 0.38, 0.56, 0.74, 0.92], amb=0.34, rim=0.25),
        'featherd': M(['#191917', '#2c2b28', '#413f3a', '#58554e', '#6f6b62'], cut=C5, amb=0.3),
        'legs': M(['#1b1e1c', '#2f3431', '#454b46', '#5d645d'], cut=C4, amb=0.26),
        'brass': M(['#211d14', '#3d3524', '#5c5238', '#7a6f4e', '#958a66'], cut=C5, spec=0.35, shine=8),
        'dust': M(['#59604f', '#7f8870', '#a8b294', '#ced6bb'], cut=C4, amb=0.6),
        'dark': M(['#0b0c0f', '#0b0c0f'], cut=[2]),
        'eye': M(['#c9d6cc', '#c9d6cc'], cut=[2]),
        'white': M(['#8c8f84', '#b9bcae', '#dfe2d4', '#f3f5ea'], cut=C4, amb=0.45),
    }


def ragged(x0, x1, y_top, y_lo, n, amp, seed=0):
    """polygon of a cloth panel with a torn hem (reference px): top edge x0->x1, then the hem back"""
    pts = [(x0, y_top), (x1, y_top)]
    for k in range(n + 1):
        u = k / n
        x = x1 - (x1 - x0) * u
        a = ((k * 7 + seed * 3) % 5) / 4.0
        pts.append((x, y_lo - (amp * a if k % 2 else amp * 0.15 * a)))
    return pts


def salt_crust(F, bone, z, cx, cy, w, h, seed=0, n=5, mat='salt', dim=0.0, group=None, raw=False):
    """a lime-white salt crust patch: a few angular flakes (reference px unless raw)"""
    kw = dict(dim=dim)
    if group:
        kw['group'] = group
    for k in range(n):
        a = (k * 2.4 + seed * 1.3)
        x = cx + math.cos(a) * w * (0.2 + 0.6 * ((k * 3 + seed) % 5) / 4)
        y = cy + math.sin(a * 1.3) * h * 0.6
        s = 0.55 + 0.35 * ((k + seed) % 3) / 2
        pts = [(x - 1.2 * s, y + 0.5 * s), (x - 0.2 * s, y - 1.1 * s), (x + 1.1 * s, y - 0.3 * s), (x + 0.5 * s, y + 0.9 * s)]
        F.poly(bone, mat, z + 0.01 * k, pts, bevel=0.3, line=False, raw=raw, **kw)


def glints(x, y, k, mat='white', z=48, n=3, r=2.6):
    """tiny pale crystal glints (world px), phase k"""
    out = []
    for i in range(n):
        a = i * 2.1 + k * 0.8
        rr = r * (0.6 + 0.4 * ((i + k) % 2))
        cx, cy = x + math.cos(a) * rr, y + math.sin(a) * rr * 0.7
        out.append(fxshape('capsule', mat, z, p0=(cx - 0.7, cy), p1=(cx + 0.7, cy), r0=0.3, r1=0.3, line=False))
        out.append(fxshape('capsule', mat, z, p0=(cx, cy - 0.7), p1=(cx, cy + 0.7), r0=0.3, r1=0.3, line=False))
    return out


def salt_puff(x, y, k, r=3.0, n=5, z=46, mat='dust'):
    """falling white salt powder (world px), phase k"""
    out = []
    for i in range(n):
        a = i * 2.4 + k * 0.7
        rr = r * (0.55 + 0.3 * ((i + k) % 3) / 2)
        out.append(fxshape('ellipse', mat, z + 0.01 * i, c=(x + math.cos(a) * r, y + abs(math.sin(a)) * r * 0.6 + k * 1.6),
                           rx=rr * 0.5, ry=rr * 0.42, line=False))
    return out


# ================================================================== E-SALT-N01 소금턱 쥐 (salt-jaw rat)
RAT_LEGS = (('lfF', (2.6, -3.2), (3.4, -0.6)), ('lhF', (-4.6, -3.6), (-5.4, -0.6)),
            ('lfN', (3.6, -3.0), (4.4, -0.6)), ('lhN', (-3.6, -3.4), (-4.4, -0.6)))
RAT_TAIL = [(-7.4, -4.4), (-11.6, -3.2), (-15.6, -2.8), (-19.6, -3.6)]


def build_saltrat():
    s = QuadSkel()
    s.bone('body', None, (-6.0, -5.0), (4.0, -5.0))
    s.bone('head', 'body', (4.0, -5.6), (10.0, -5.0))
    s.bone('jaw', 'head', (6.2, -4.4), (11.6, -3.2))
    s.bone('whisk', 'head', (9.4, -5.6), (14.0, -6.4))
    s.chain('tail', 'body', RAT_TAIL)
    for name, p0, p1 in RAT_LEGS:
        s.bone(name, 'body', p0, p1)
    ch = Beast(s, mats_salt(), mb.OUTLINE)
    A = ch.add

    def leg(name, z, dim):
        p0, p1 = [l for l in RAT_LEGS if l[0] == name][0][1:]
        A(name, 'capsule', 'fur', z, p0=p0, p1=p1, r0=1.15, r1=0.6, group='legs', dim=dim)
        A(name, 'ellipse', 'furl', z + 0.1, c=(p1[0] + 0.7, p1[1] + 0.1), rx=1.2, ry=0.55, group='legs', dim=dim)
    leg('lfF', 4, 0.28)
    leg('lhF', 4, 0.28)
    t = s.chains['tail']
    tube(A, t, RAT_TAIL, [1.0, 0.8, 0.55, 0.35], 'furl', 3, group='tail')
    # body: grey-brown bleached fur, pale belly, salt crystals along the back
    A('body', 'ellipse', 'fur', 10, c=(-2.0, -5.4), rx=6.6, ry=4.0, group='body')
    A('body', 'ellipse', 'fur', 10.1, c=(-5.6, -5.0), rx=3.8, ry=3.8, group='body')
    A('body', 'ellipse', 'furl', 10.2, c=(-1.0, -2.6), rx=5.0, ry=1.3, group='body', line=False)
    for k, (x, y, h) in enumerate(((-7.0, -7.6, 2.2), (-4.6, -8.8, 3.0), (-2.0, -9.2, 3.2), (0.6, -8.8, 2.6), (2.8, -7.8, 1.8))):
        A('body', 'poly', 'salt', 10.6 + 0.01 * k, pts=[(x - 1.3, y + 1.4), (x - 0.4, y + 1.6 - h), (x + 0.4, y + 1.2 - h * 0.7),
                                                        (x + 1.2, y + 1.4)], bevel=0.3, group='crystal')
    # head: snout, ear, eye; the salt-crystal wedge jaw; translucent whiskers
    A('head', 'ellipse', 'furl', 11.8, c=(4.4, -8.4), rx=1.6, ry=1.9, rot=-20, group='head')
    A('head', 'ellipse', 'skind', 11.9, c=(4.6, -8.2), rx=0.8, ry=1.1, rot=-20, group='head', line=False)
    A('head', 'ellipse', 'fur', 12, c=(6.0, -6.0), rx=3.2, ry=2.7, group='head')
    A('head', 'capsule', 'fur', 12.1, p0=(7.4, -5.9), p1=(10.0, -5.2), r0=1.9, r1=1.1, group='head')
    A('head', 'ellipse', 'dark', 12.3, c=(10.8, -5.2), rx=0.6, ry=0.5, group='head', line=False)
    A('head', 'ellipse', 'dark', 12.3, c=(7.3, -6.9), rx=0.75, ry=0.65, group='head', line=False)
    A('head', 'ellipse', 'eye', 12.4, c=(7.5, -7.1), rx=0.32, ry=0.32, group='eyeglint', line=False)
    A('jaw', 'poly', 'salt', 12.6, pts=[(6.2, -4.9), (12.8, -4.1), (12.0, -3.0), (7.0, -2.3)], bevel=0.5, group='jaw')
    A('jaw', 'capsule', 'saltd', 12.7, p0=(7.6, -3.6), p1=(11.6, -3.6), r0=0.25, group='jaw', line=False)
    for (x1, y1) in ((14.0, -7.0), (14.4, -5.4), (13.4, -3.8)):
        A('whisk', 'capsule', 'glass', 12.8, p0=(9.6, -5.6), p1=(x1, y1), r0=0.3, r1=0.25, group='whisk', line=False)
    leg('lfN', 14, 0.0)
    leg('lhN', 14, 0.0)
    return ch


def rat_ball(ang, cx=0.0, cy=-5.2, r=5.0, z=20, glint=0):
    """the rat curled into a ball (world px): fur sphere, back crystals at angle ang (deg), tucked jaw"""
    out = [fxshape('ellipse', 'fur', z, c=(cx, cy), rx=r, ry=r * 0.96)]
    out.append(fxshape('ellipse', 'furl', z + 0.1, c=(cx + 0.8, cy + 1.2), rx=r * 0.55, ry=r * 0.45, line=False))
    for k in range(5):
        a = math.radians(ang + k * 38 - 76)
        bx, by = cx + math.cos(a) * r * 0.9, cy + math.sin(a) * r * 0.9
        tx, ty = cx + math.cos(a) * (r + 2.6), cy + math.sin(a) * (r + 2.6)
        px, py = -math.sin(a) * 1.1, math.cos(a) * 1.1
        out.append(fxshape('poly', 'salt', z + 0.2 + 0.01 * k, pts=[(bx + px, by + py), (tx, ty), (bx - px, by - py)], bevel=0.3))
    a = math.radians(ang + 150)
    jx, jy = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55
    out.append(fxshape('poly', 'salt', z + 0.3, pts=[(jx - 1.4, jy - 0.8), (jx + 1.6, jy - 0.4), (jx + 0.4, jy + 1.2)], bevel=0.3))
    if glint:
        out += glints(cx + 1.0, cy - r - 1.0, glint, n=2, r=2.0)
    return out


def saltrat_anims():
    A = {}
    LEG = ('lfN', 'lfF', 'lhN', 'lhF')

    def legs_at(fa, ha, sp=0.0):
        """front / hind leg swing (deg, + = back); sp: near/far offset"""
        return {'lfN': fa, 'lfF': -fa * 0.8 + sp, 'lhN': ha, 'lhF': -ha * 0.8 - sp}
    base = {'tail0': 4, 'tail1': -6, 'tail2': -8}
    A['idle'] = dict(loop=True, frames=[
        (12, merge(base, {'root': (0, 0)})),
        (8, merge(base, {'head': -4, 'whisk': -10, 'jaw': 2, 'scale': {'body': (1, 1.03)}})),
        (12, merge(base, {'head': -1, 'whisk': 6, 'tail1': -2})),
        (8, merge(base, {'head': 2, 'whisk': -6, 'jaw': 4, 'tail2': -2})),
    ])
    fr = []
    for i in range(6):
        u = i / 6.0
        c = math.cos(2 * math.pi * u)
        fr.append((4, merge(legs_at(34 * c, -38 * c), {'root': (0, -0.7 * abs(math.sin(2 * math.pi * u))),
                                                        'body': 3 * math.sin(2 * math.pi * u), 'head': -2 * c,
                                                        'tail0': 6 + 6 * c, 'tail1': -8 * c, 'tail2': 6 * c})))
    A['walk'] = dict(loop=True, vel=(0.9, 0), frames=fr)
    A['run'] = dict(loop=True, vel=(2.4, 0), frames=[(2, p) for _, p in fr])
    # A01 결정 물기 (W 0.55 / A 0.15 / R 0.65): a crouch, head up, the crystal jaw opens (a glint), a low snap
    cr = merge(legs_at(-16, 20), {'root': (-1.6, 0.6), 'body': -6, 'head': -14, 'jaw': 26, 'whisk': -14,
                                  'tail0': 14, 'tail1': 10})
    sn = merge(legs_at(28, -30), {'root': (3.0, 0.4), 'body': 6, 'head': 12, 'jaw': -4, 'whisk': 8, 'tail0': -6})
    A['bite'] = attack(T(0.55), T(0.15), T(0.65),
                       [(12, merge(base, {'head': -6, 'jaw': 8})), (12, cr), (9, merge(cr, {'fx': glints(12.0, -6.0, 1, n=2, r=1.6)}))],
                       [(4, sn), (5, merge(sn, {'root': (3.6, 0.5), 'jaw': 2}))],
                       [(22, merge(sn, {'root': (3.0, 0.3), 'head': 6})), (17, merge(base, {'root': (1.6, 0)}))],
                       hitparts=['head', 'jaw'], box_pad=(1, 2, 2, 1), box_ground=True)
    # A02 소금 굴림 (W 0.85 / A 0.15 / R 0.65): curls up (the back crystals glint), a low straight roll
    HIDE = ('body', 'head', 'jaw', 'whisk', 'tail', 'legs', 'crystal', 'eyeglint')
    curl = merge(legs_at(-30, 30), {'root': (-0.8, 0.8), 'body': -18, 'head': 30, 'jaw': -10, 'tail0': 26,
                                    'tail1': 30, 'fx': glints(-2.0, -11.0, 0)})
    ball = lambda ang, gl=0: {'hide': HIDE, 'fx': rat_ball(ang, glint=gl)}
    A['roll'] = dict(loop=False, frames=[
        (14, curl), (12, merge(curl, {'fx': glints(-1.0, -11.5, 1)})), (12, ball(0, 2)), (13, ball(-20, 1)),
        (4, ball(-80)), (5, ball(-160)),
        (5, ball(-240)), (5, ball(-320)), (6, ball(-380)), (10, ball(-400)), (13, merge(base, {'root': (0, 0.4), 'head': 8})),
    ], hit=(4, 6), box=[-6, -12, 14, 12])
    # after two bites: sits up and wipes the crystal jaw with both paws (open)
    sit = merge(base, {'body': -34, 'root': (-1.0, -0.6), 'head': 30, 'jaw': 8, 'lfN': -70, 'lfF': -60, 'lhN': 30, 'lhF': 26,
                       'tail0': 30, 'tail1': -10})
    A['wipe'] = dict(loop=True, frames=[(8, sit), (8, merge(sit, {'lfN': -96, 'lfF': -50, 'jaw': 14, 'head': 26})),
                                        (8, merge(sit, {'lfN': -60, 'lfF': -84, 'jaw': 4, 'head': 34,
                                                        'fx': salt_puff(9.0, -6.0, 0, r=1.6, n=3)}))])
    # at its food pile, back turned: nibbling
    eat = merge(base, {'root': (0, 0.6), 'body': 8, 'head': 26, 'jaw': 10})
    A['eat'] = dict(loop=True, frames=[(10, eat), (8, merge(eat, {'head': 32, 'jaw': 2})), (10, merge(eat, {'head': 24, 'jaw': 14}))])
    # out of a crack: a crouch and a hop with a crystal chime
    A['emerge'] = dict(loop=False, frames=[
        (10, merge(base, {'root': (0, 1.4), 'body': -20, 'head': -10, 'fx': glints(6.0, -8.0, 0, n=2)})),
        (10, merge(legs_at(30, -34), {'root': (2.0, -6.0), 'body': -10, 'head': -6, 'tail0': 20})),
        (8, merge(legs_at(-20, 24), {'root': (4.0, -1.0), 'body': 8})),
        (8, merge(base, {'root': (4.0, 0.4)})),
    ])
    A['hurt'] = dict(loop=False, vel=(-1.0, 0), frames=[
        (4, merge(legs_at(-20, 30), {'root': (-1.4, -0.6), 'body': -14, 'head': -20, 'jaw': 22, 'tail0': 20})),
        (10, merge(base, {'root': (-0.6, 0), 'body': -4, 'head': -6, 'jaw': 8}))])
    flip = merge(base, {'root': (0, 0.6), 'body': 8, 'head': 20, 'jaw': 24, 'lfN': -80, 'lfF': -64, 'lhN': 70, 'lhF': 60,
                        'tail0': 20})
    A['stagger'] = dict(loop=True, frames=[(10, flip), (8, merge(flip, {'lfN': -50, 'lhN': 40, 'jaw': 10})),
                                           (10, merge(flip, {'lfF': -40, 'lhF': 80, 'head': 26})),
                                           (8, merge(flip, {'jaw': 30}))])
    dead = merge(base, {'root': (0, 1.4), 'body': 4, 'head': 24, 'jaw': 30, 'lfN': -100, 'lfF': -86, 'lhN': 90, 'lhF': 76,
                        'tail0': 10, 'tail1': 4, 'tail2': 0, 'hide': ('eyeglint',)})
    A['death'] = dict(loop=False, frames=[
        (6, merge(legs_at(-30, 40), {'root': (-1.4, -1.0), 'body': -18, 'head': -20, 'jaw': 30})),
        (8, merge(flip, {'root': (0, 0.4)})),
        (10, merge(dead, {'root': (0, 1.0)})),
        (60, dead),
    ])
    return A


def _saltrat():
    return build_saltrat(), saltrat_anims(), dict(range={'bite': 1.2, 'roll': 3.0})


# ================================================================== E-SALT-N04 유리부리 도요 (glass-beak sandpiper)
PIPER_LEGS = {
    'lF': [(-1.0, -16.6), (1.4, -13.6), (-2.0, -8.4), (-0.8, -0.9), (3.6, -0.3)],
    'lN': [(0.6, -16.6), (3.0, -13.6), (-0.4, -8.4), (0.8, -0.9), (5.2, -0.3)],
}
PIPER_WING = [(3.5, -22.4), (-2.0, -23.6), (-9.0, -22.0), (-16.6, -18.4), (-14.0, -17.4), (-15.6, -16.0),
              (-11.6, -16.4), (-12.6, -14.8), (-7.6, -16.2), (-2.4, -16.8), (2.4, -18.8)]


def build_sandpiper():
    s = QuadSkel()
    s.bone('body', None, (-5.0, -19.0), (5.0, -19.0))
    s.bone('tail', 'body', (-6.5, -18.6), (-12.0, -17.2))
    s.bone('neck0', 'body', (3.6, -21.5), (5.8, -25.8))
    s.bone('neck1', 'neck0', (5.8, -25.8), (7.0, -29.0))
    s.bone('head', 'neck1', (7.0, -29.0), (9.6, -29.6))
    s.bone('beak', 'head', (9.4, -29.6), (20.5, -28.8))
    s.bone('wF', 'body', (3.6, -22.0), (-14.0, -18.6))
    s.bone('wN', 'body', (3.0, -21.5), (-14.6, -18.0))
    for k, j in PIPER_LEGS.items():
        s.leg(k, 'body', j, -1)
    ch = Beast(s, mats_salt(), mb.OUTLINE)
    A = ch.add

    def leg(k, z, dim):
        j = PIPER_LEGS[k]
        g = 'legs'
        kx, ky = j[1]; ax, ay = j[2]
        mx, my = kx + (ax - kx) * 0.45, ky + (ay - ky) * 0.45
        A(k + '_lo', 'capsule', 'feather', z + 0.1, p0=(kx, ky), p1=(mx, my), r0=1.5, r1=0.9, group=g, dim=dim)
        A(k + '_lo', 'capsule', 'legs', z, p0=(mx, my), p1=(ax, ay), r0=0.55, r1=0.5, group=g, dim=dim)
        A(k + '_met', 'ellipse', 'legs', z + 0.05, c=(ax, ay), rx=0.7, ry=0.7, group=g, dim=dim)
        A(k + '_met', 'capsule', 'legs', z, p0=(ax, ay), p1=j[3], r0=0.5, r1=0.45, group=g, dim=dim)
        A(k + '_ft', 'capsule', 'legs', z, p0=j[3], p1=j[4], r0=0.42, r1=0.35, group=g, dim=dim, line=False)
        A(k + '_ft', 'capsule', 'legs', z, p0=j[3], p1=(j[3][0] - 2.2, j[3][1] + 0.5), r0=0.38, r1=0.3, group=g, dim=dim, line=False)

    def wing(bone, z, dim, ox, oy):
        P = [(x + ox, y + oy) for x, y in PIPER_WING]
        A(bone, 'poly', 'feather', z, pts=P, bevel=0.9, group='wings', dim=dim)
        for k, (a, b) in enumerate((((-4.0, -21.8), (-15.4, -18.0)), ((-3.0, -19.6), (-13.8, -16.0)),
                                    ((-2.0, -17.6), (-11.0, -15.6)))):
            A(bone, 'capsule', 'featherd', z + 0.1 + 0.01 * k, p0=(a[0] + ox, a[1] + oy), p1=(b[0] + ox, b[1] + oy),
              r0=0.8, r1=0.4, group='wings', dim=dim, line=False)
        A(bone, 'capsule', 'salt', z + 0.2, p0=(-12.0 + ox, -17.8 + oy), p1=(-15.6 + ox, -17.6 + oy), r0=0.35,
          group='wings', dim=dim * 0.5, line=False)
    wing('wF', 2, 0.32, 0.8, -0.8)
    leg('lF', 3, 0.3)
    A('tail', 'poly', 'featherd', 8, pts=[(-5.6, -21.0), (-13.4, -18.6), (-12.6, -17.4), (-13.2, -16.6), (-5.8, -16.8)],
      bevel=0.6, group='body')
    A('body', 'ellipse', 'feather', 10, c=(-1.0, -19.4), rx=6.8, ry=4.4, rot=-8, group='body')
    A('body', 'ellipse', 'feather', 10.1, c=(2.8, -18.6), rx=3.8, ry=3.4, group='body')
    A('body', 'ellipse', 'white', 10.2, c=(2.0, -17.0), rx=3.6, ry=1.6, group='body', line=False)
    for (x, y) in ((-4.0, -22.2), (-1.2, -22.8), (-6.4, -20.8)):
        A('body', 'ellipse', 'featherd', 10.3, c=(x, y), rx=1.1, ry=0.6, group='body', line=False)
    A('neck0', 'capsule', 'feather', 11, p0=(3.6, -21.5), p1=(5.8, -25.8), r0=2.1, r1=1.5, group='neck')
    A('neck1', 'capsule', 'feather', 11.1, p0=(5.8, -25.8), p1=(7.0, -29.0), r0=1.5, r1=1.4, group='neck')
    A('neck0', 'capsule', 'white', 11.2, p0=(5.0, -22.0), p1=(6.4, -25.4), r0=0.8, group='neck', line=False)
    A('beak', 'poly', 'glass', 11.9, pts=[(9.2, -30.4), (20.8, -29.1), (20.8, -28.7), (9.2, -28.6)], bevel=0.4, group='beak')
    A('beak', 'capsule', 'white', 12.0, p0=(10.0, -29.9), p1=(17.0, -29.2), r0=0.22, group='beak', line=False)
    A('head', 'ellipse', 'feather', 12, c=(7.8, -29.8), rx=2.6, ry=2.3, group='head')
    A('head', 'ellipse', 'featherd', 12.1, c=(7.2, -31.0), rx=2.0, ry=1.0, group='head', line=False)
    A('head', 'ellipse', 'dark', 12.2, c=(8.6, -30.1), rx=0.62, ry=0.62, group='head', line=False)
    A('head', 'ellipse', 'eye', 12.3, c=(8.8, -30.3), rx=0.28, ry=0.28, group='eyeglint', line=False)
    leg('lN', 14, 0.0)
    wing('wN', 16, 0.0, 0.0, 0.0)
    return ch


def piper_wings(up, spread=1.0, lag=0.15):
    """wing angles (deg) for a flap phase: up 1 = raised high, -1 = swept down; spread scales the wing"""
    a = 88 * up
    b = 88 * (up - lag)
    sc = {'wN': (1.0, max(0.5, spread)), 'wF': (0.95, max(0.45, spread * 0.92))}
    return {'wN': a, 'wF': b, 'scale': sc}


def sandpiper_anims():
    A = {}
    stand = {'ik': {'lN': (0, 0), 'lF': (0, 0)}}
    A['idle'] = dict(loop=True, frames=[
        (14, merge(stand, {'neck0': 0, 'head': 0})),
        (10, merge(stand, {'neck0': 4, 'neck1': 2, 'head': 4, 'tail': 6, 'root': (0, 0.3)})),
        (14, merge(stand, {'neck0': -2, 'head': -4, 'tail': -4})),
        (10, merge(stand, {'neck0': 2, 'head': 8, 'tail': 2, 'root': (0, 0.2)})),
    ])
    # long-legged walk (feet planted through IK), the head pumping with each step
    fr = []
    step, n, tk = 10.0, 8, 6
    for i in range(n):
        u = i / n
        ik = {}
        for k, ph in (('lN', u), ('lF', (u + 0.5) % 1.0)):
            if ph < 0.5:
                x, lf, met = step / 2 - step * ph / 0.5, 0.0, 0.0
            else:
                q = (ph - 0.5) / 0.5
                x, lf, met = -step / 2 + step * q, 3.4 * math.sin(math.pi * q), 30 * math.sin(math.pi * q)
            ik[k] = (x, -lf, met, met * 0.6)
        pump = math.cos(4 * math.pi * u)
        fr.append((tk, {'ik': ik, 'root': (0, 0.3 + 0.4 * pump), 'neck0': 6 * pump, 'neck1': 2 * pump, 'head': -3 * pump,
                        'tail': 3 * math.sin(2 * math.pi * u)}))
    A['walk'] = dict(loop=True, vel=(step / (4.0 * tk), 0), frames=fr)
    A['run'] = dict(loop=True, vel=(step / (2.0 * tk), 0), frames=[(3, p) for _, p in fr])
    trail = {'ik': {'lN': (-7.0, -4.0, 70, 40), 'lF': (-8.0, -4.4, 74, 40)}}
    beat = [1.0, 0.35, -0.55, 0.1]
    A['fly'] = dict(loop=True, frames=[(4, merge(trail, piper_wings(beat[k]), {'root': (0, -1.2 + 0.8 * beat[k]), 'body': -6,
                                                                                'neck0': -10, 'head': 8}))
                                       for k in range(4)])
    # A02 낮은 활강 (W 1.0 / A 0.15 / R 1.0): wings spread wide, the beak pointed at the floor, then a level glide
    # one metre over the floor (the sim carries it); braking with the legs thrown forward
    hov = lambda k: merge(trail, piper_wings(beat[k] * 0.8), {'root': (0, -1.0), 'body': -4, 'neck0': -8, 'head': 6})
    aim = merge(trail, piper_wings(0.75, spread=1.15, lag=0.05), {'root': (0, -1.4), 'body': 14, 'neck0': 18, 'neck1': 10,
                                                                  'head': 30})
    gl = merge(trail, piper_wings(0.42, spread=1.2, lag=0.04), {'body': 2, 'neck0': -20, 'neck1': -6, 'head': 6,
                                                                'ik': {'lN': (-9.0, -6.0, 84, 40), 'lF': (-10.0, -6.4, 88, 40)}})
    brake = merge(piper_wings(0.9, spread=1.0), {'root': (0, -0.6), 'body': -16, 'neck0': -18, 'head': -4,
                                                 'ik': {'lN': (5.0, -1.0, -30, -10), 'lF': (4.0, -1.4, -30, -10)}})
    A['glide'] = dict(loop=False, frames=[
        (12, hov(0)), (10, hov(1)), (12, hov(2)), (10, aim), (16, merge(aim, {'fx': glints(20.0, -27.0, 0, n=2, r=1.6)})),
        (4, gl), (5, merge(gl, {'root': (0, 0.4)})),
        (20, merge(gl, {'root': (0, 0.2), 'body': -2})), (22, brake), (18, merge(brake, {'root': (0, 0.6)})),
    ], hit=(5, 7), hitparts=['beak', 'head', 'neck', 'body', 'wings'], box_pad=(0, 2, 2, 2))
    # after the glide: 1 s of folding and unfolding the legs (open)
    crouch = merge(stand, {'root': (0, 5.0), 'body': 10, 'neck0': 16, 'head': 10, 'tail': -6,
                           'ik': {'lN': (1.0, 0, 26, 10), 'lF': (-1.0, 0, 30, 10)}}, piper_wings(-0.3))
    half = merge(stand, {'root': (0, 2.4), 'body': 4, 'neck0': 6, 'head': 4, 'ik': {'lN': (0.5, 0, 12, 4), 'lF': (-0.5, 0, 16, 4)}},
                 piper_wings(-0.15))
    A['fold'] = dict(loop=True, frames=[(14, crouch), (10, half), (14, merge(crouch, {'root': (0, 4.4), 'neck0': 10})), (10, half)])
    # A01 물자국 쪼기 (W 0.7 / A 0.15 x 3 / R 0.65): the neck folds three times, then three point pecks low in front
    fold = merge(stand, {'neck0': -26, 'neck1': -34, 'head': 22, 'root': (-0.6, 0.4)})
    unf = merge(stand, {'neck0': -8, 'neck1': -10, 'head': 8})
    pk = merge(stand, {'root': (2.0, 1.4), 'body': 16, 'neck0': 52, 'neck1': 30, 'head': 24, 'tail': -12,
                       'ik': {'lN': (-1.0, 0), 'lF': (-2.0, 0)}})
    rc = merge(stand, {'root': (1.0, 0.8), 'body': 8, 'neck0': 14, 'neck1': 4, 'head': 10, 'ik': {'lN': (-0.5, 0), 'lF': (-1.0, 0)}})
    A['peck'] = dict(loop=False, frames=[
        (7, fold), (7, unf), (7, fold), (7, unf), (7, fold), (7, merge(fold, {'neck0': -30, 'neck1': -38})),
        (4, pk), (5, rc), (4, merge(pk, {'root': (2.6, 1.4)})), (5, merge(rc, {'root': (1.6, 0.8)})),
        (4, merge(pk, {'root': (3.2, 1.6), 'neck0': 56})), (20, merge(pk, {'root': (3.0, 1.2), 'neck0': 40, 'head': 10})),
        (19, merge(stand, {'root': (1.4, 0.2)})),
    ], hit=(6, 7), hits=[(6, 7), (8, 9), (10, 11)], hitparts=['beak', 'head'], box_pad=(1, 2, 2, 1))
    A['takeoff'] = dict(loop=False, frames=[
        (6, merge(crouch, {'root': (0, 4.0)})),
        (6, merge(piper_wings(1.0), {'root': (0, -3.0), 'body': -10, 'neck0': -10, 'ik': {'lN': (-2.0, -3.0, 40, 20), 'lF': (-3.0, -3.0, 44, 20)}})),
        (6, merge(trail, piper_wings(-0.6), {'root': (0, -2.0), 'body': -6})),
    ])
    A['hurt'] = dict(loop=False, frames=[
        (4, merge(stand, piper_wings(0.6, spread=0.9), {'root': (-1.4, 0.4), 'body': -14, 'neck0': -24, 'head': -16})),
        (10, merge(stand, piper_wings(0.1), {'root': (-0.6, 0.2), 'body': -4, 'neck0': -6})),
    ])
    A['hurt_air'] = dict(loop=False, frames=[
        (4, merge(trail, piper_wings(0.9, spread=0.9), {'root': (-1.4, -1.0), 'body': -16, 'neck0': -24, 'head': -16})),
        (10, merge(trail, piper_wings(-0.2), {'root': (-0.6, -0.6), 'body': -6, 'neck0': -8})),
    ])
    down = merge(stand, {'root': (0, 6.0), 'body': 18, 'neck0': 40, 'neck1': 20, 'head': 20, 'tail': -10,
                         'ik': {'lN': (2.0, 0, 40, 20), 'lF': (-2.0, 0, 44, 20)}}, piper_wings(-0.8, spread=1.1))
    A['stagger'] = dict(loop=True, frames=[(14, down), (8, merge(down, piper_wings(-0.4, spread=1.1), {'neck0': 34})),
                                           (14, merge(down, {'head': 28})), (8, merge(down, piper_wings(-0.6, spread=1.1)))])
    dead = merge({'root': (0, 13.4), 'body': 6, 'neck0': 64, 'neck1': 30, 'head': 24, 'tail': -6,
                  'ik': {'lN': (-5.0, -9.0, 130, 60), 'lF': (-6.0, -10.0, 140, 60)}, 'hide': ('eyeglint',)},
                 piper_wings(-0.9, spread=1.2))
    A['death'] = dict(loop=False, frames=[
        (6, merge(stand, piper_wings(0.8), {'root': (-1.4, -1.0), 'body': -18, 'neck0': -26, 'head': -20})),
        (8, merge(down, {'root': (0, 7.0)})),
        (10, merge(dead, {'root': (0, 11.0), 'neck0': 50})),
        (60, dead),
    ])
    return A


def _sandpiper():
    return build_sandpiper(), sandpiper_anims(), dict(range={'peck': 2.5, 'glide': 5.0})



# ================================================================== shared human pieces
def hood_face(F, z, eye=(3.6, -40.4), glint2=None):
    """a face sunk in shadow with one (or two) pale glints"""
    F.poly('head', 'clothd', z, [(0.4, -42.0), (4.2, -41.6), (4.8, -38.6), (3.6, -37.0), (0.6, -37.4)], bevel=1.4)
    F.ell('head', 'eye', z + 0.3, eye, 0.45, 0.42, line=False, group='eyeglint')
    if glint2:
        F.ell('head', 'eye', z + 0.3, glint2, 0.4, 0.38, line=False, group='eyeglint')


# ================================================================== E-SALT-N02 짐틀 멜꾼 (frame porter)
def porter_frame(F, bone, z, P, g):
    """the empty carrying frame seen three-quarter: two rails with rungs between them, two back prongs with
    turned-up tips, a top bar, rope lashings, salt crust; P maps the frame's own coordinates (x back = -,
    y up = -) to the bone's space"""
    A = F.cap
    for (dx, dy, dz, dim) in ((-3.2, -1.0, -0.3, 0.32), (0.0, 0.0, 0.0, 0.0)):
        A(bone, 'wood', z + dz, P(-1.0 + dx, 0.0 + dy), P(1.4 + dx, -42.0 + dy), 1.0, 0.85, raw=True, dim=dim, group=g)
    for y in (-5.0, -15.0, -25.0, -35.0):
        x = -1.0 + 2.4 * (-y / 42.0)
        A(bone, 'wood', z - 0.2, P(x - 3.2, y - 1.0), P(x, y), 0.55, raw=True, dim=0.15, group=g)
    for y in (-12.0, -26.0):
        A(bone, 'wood', z - 0.1, P(-0.4, y), P(-7.6, y - 2.6), 0.8, 0.65, raw=True, group=g)
        A(bone, 'wood', z - 0.1, P(-7.6, y - 2.6), P(-8.0, y - 6.0), 0.65, 0.5, raw=True, group=g)
    A(bone, 'wood', z + 0.1, P(2.8, -40.8), P(-3.4, -42.4), 0.75, raw=True, group=g)
    for y in (-7.0, -20.0, -36.0):
        A(bone, 'rope', z + 0.2, P(-1.0 + 2.4 * (-y / 42.0) - 0.6, y + 1.0), P(-1.0 + 2.4 * (-y / 42.0) + 0.8, y - 0.8), 0.5,
          raw=True, line=False, group=g)
    A(bone, 'rope', z + 0.15, P(-7.6, -14.6), P(-6.0, -6.0), 0.3, raw=True, line=False, group=g)
    for k, y in enumerate((-30.0, -17.0)):
        salt_crust(F, bone, z + 0.3, P(0.4, y)[0], P(0.4, y)[1], 1.4, 3.0, seed=2 + k, n=3, group=g, raw=True)


def build_porter():
    F = Fig(mats_salt(), sx=1.36, sy=1.12)
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W
    F.bone('frameB', 'back', (-6.0, -34.0))
    # ---- the frame on his back (behind everything; group 'frameB'): rails from the small of the back up past
    # the head, raw px relative to its foot at reference (-7.6, -17.0)
    fx0, fy0 = F.P(-7.4, -17.0)
    porter_frame(F, 'frameB', 0.5, lambda x, y: (fx0 + x + 0.44 * y, fy0 + y * 1.1), 'frameB')
    E('frameB', 'wheat', 0.9, (-5.8, -31.0), 1.9, 5.6, rot=8, group='frameB')            # straw back pad
    # ---- the same frame in the near hand for the set-down (group 'frameH', weapon bone: along +x from the hand)
    hx, hy = F.hcF
    porter_frame(F, 'weapon', 44.0, lambda x, y: (hx - 2.0 - y, hy + x), 'frameH')
    legs(F, 'cloth', 'skin', 'leather', wrap='rope', rth=(3.2, 2.7), rsh=(2.8, 2.3), big_boot=1.25)
    arms(F, 'cloth', 'skin', 'skin', near=False, rup=(2.2, 2.0), rfo=(2.0, 1.8))
    # ---- torso: sun-greyed wraps, a strap across the chest, salt crust; the spine strap with its crusted buckle
    Pl('torso', 'cloth', 19, [(-6.4, -37.8), (2.4, -38.4), (5.8, -35.0), (6.4, -29.4), (5.4, -23.4), (-5.6, -23.4),
                              (-7.0, -29.0), (-7.2, -34.4)], bevel=2.8)
    for yy in (-33.6, -30.2, -26.8):
        A('torso', 'clothd', 19.2, (-6.2, yy + 0.8), (5.0, yy - 0.4), 0.3, line=False, flat_shade=1)
    salt_crust(F, 'torso', 19.5, 1.6, -36.0, 3.2, 1.6, seed=1)
    salt_crust(F, 'torso', 19.5, -4.0, -27.0, 2.0, 1.4, seed=4, n=3)
    A('torso', 'leather', 20, (2.6, -37.8), (-5.6, -24.6), 0.85, line=False)
    A('torso', 'leather', 19.8, (-7.0, -37.0), (-6.8, -24.4), 0.95, group='strap')
    E('torso', 'salt', 20.1, (-7.2, -30.8), 1.3, 1.5, group='strap')
    E('torso', 'saltd', 20.2, (-7.2, -30.8), 0.5, 0.7, group='strap', line=False)
    Pl('pelvis', 'cloth', 18.5, [(-5.2, -25.0), (4.6, -25.0), (5.2, -17.0), (-5.6, -17.0)], bevel=1.6)
    Pl('tabard', 'clothd', 27, ragged(-2.0, 4.6, -23.4, -13.4, 4, 1.6, 2), bevel=1.4)
    A('pelvis', 'rope', 21, (-5.4, -24.4), (5.0, -24.6), 0.7, line=False)
    # ---- head: small, under a cloth hood, the tumpline over the brow
    A('head', 'skin', 29, (0.4, -38.6), (0.8, -36.0), 2.6)
    E('head', 'skin', 31, (1.4, -40.6), 3.0, 3.1)
    hood_face(F, 31.4, eye=(3.6, -40.0))
    Pl('head', 'cloth', 32, [(-2.6, -37.6), (-3.0, -42.6), (-0.8, -45.0), (2.6, -44.8), (4.6, -42.6), (1.6, -42.4),
                             (-0.4, -40.0), (-0.8, -37.2)], bevel=1.2)
    A('head', 'leather', 32.4, (-1.8, -43.4), (4.4, -42.8), 0.7, line=False)
    # ---- the massive near arm and hand
    A('armF', 'skin', 40, (1.2, -33.4), (1.8, -26.2), 3.6, 3.2)
    E('armF', 'cloth', 40.4, (0.8, -33.2), 3.9, 3.0)
    salt_crust(F, 'armF', 40.5, 0.6, -34.6, 2.4, 1.0, seed=3, n=3)
    E('foreF', 'skin', 40.7, (2.0, -26.2), 3.5, 3.3)
    A('foreF', 'skin', 40.6, (1.8, -26.4), (2.2, -21.0), 3.4, 3.0)
    A('foreF', 'rope', 41, (-0.6, -22.6), (4.8, -22.0), 0.55, line=False)
    E('handF', 'skin', 42, (2.4, -19.0), 3.5, 3.0)
    for k, (dx, ln) in enumerate(((-1.6, 3.2), (0.4, 3.8), (2.4, 3.6))):
        A('handF', 'skin', 42.2 + 0.01 * k, (2.0 + dx, -17.6), (2.6 + dx * 0.8, -17.6 + ln), 1.0, 0.8)
    A('handF', 'skind', 42.4, (4.4, -20.6), (6.0, -18.0), 0.9, 0.8)
    return F


def anims_porter(F):
    nh = ('frameH',)
    g = stance(7.0, -7.0, 3.0, torso=24, head=-18, hF=(10.0, -16.0), hB=(2.0, -20.0), hide=nh)
    A = {}
    A['idle'] = breathe(g, amp=1.0, arm_keys=())
    wb = Q(g, fF=None, fB=None)
    A['walk'] = walk_cycle(wb, step=12, ticks=8, lift=2.4, bob=1.0, arm=lambda i, ph: dict(
        hF=(10.0 + 1.6 * math.cos(math.pi * i / 4), -16.0 + 0.8 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(14.0, -12.0), extra=dict(hide=nh, torso=30))
    A['death'] = std_death(g, extra=dict(hide=nh))
    # A01 짐 잡기 (W 1.0 / A 0.15 / R 1.2): the arms thrown wide open (the frame still on the back), then both
    # hands clamp shut in front as if lifting a load (unblockable)
    o0 = Q(g, hF=(16.0, -34.0), hB=(10.0, -36.0), torso=14, head=-22, root=(-1.0, 3.0))
    o1 = Q(g, hF=(13.0, -46.0), hB=(5.0, -44.0), torso=4, head=-26, root=(-2.6, 2.4), fF=(8.0, 0), fB=(-8.0, 0))
    ga = Q(g, hF=(28.0, -26.0), hB=(25.0, -28.0), torso=34, head=-10, root=(4.0, 4.6), fF=(15.0, 0), fB=(-6.0, 0.4, 20))
    gb = Q(ga, hF=(29.0, -23.0), hB=(26.5, -25.0), root=(4.6, 4.8))
    A['grab'] = attack(T(1.0), T(0.15), T(1.2), [(14, o0), (20, o1), (14, Q(o1, root=(-2.8, 2.2), hF=(13.4, -46.6))),
                                                  (12, Q(o1, root=(-2.4, 2.6)))],
                       [(4, ga), (5, gb)],
                       [(30, Q(gb, hF=(27.0, -24.0), hB=(24.0, -26.0), head=-14)), (22, Q(gb, torso=26, root=(3.0, 4.0))),
                        (20, Q(g, root=(1.0, 3.2)))],
                       parts=['handF', 'handB', 'foreF', 'foreB'], tips=False)
    # A02 틀 내려놓기 (W 1.05 / A 0.15 / R 1.05): the huge hand reaches over the shoulder, swings the empty frame
    # up overhead and sets it down hard in front (a long rectangle on the floor) - the arm stays caught under it
    hide_b = ('frameB',)
    r0 = Q(g, hF=(-3.0, -52.0), hB=(4.0, -24.0), torso=6, head=-10, root=(-0.6, 2.4))
    up0 = Q(g, hide=hide_b, hF=(1.0, -56.0), weapon_=-104, hB=(6.0, -30.0), torso=0, head=-18, root=(-1.6, 2.0))
    up1 = Q(up0, hF=(-1.0, -58.0), weapon_=-122, torso=-6, root=(-2.4, 1.6))
    s0 = Q(g, hide=hide_b, hF=(14.0, -46.0), weapon_=-36, hB=(10.0, -34.0), torso=18, head=-14, root=(2.0, 3.0),
           fF=(12.0, 0), fB=(-7.0, 0.3, 16))
    s1 = Q(g, hide=hide_b, hF=(20.0, -18.0), weapon_=8, hB=(14.0, -22.0), torso=44, head=-6, root=(4.0, 6.0),
           fF=(13.0, 0), fB=(-7.0, 0.4, 24), noclamp=True)
    stuck = Q(s1, hF=(21.0, -12.0), weapon_=10, hB=(12.0, -18.0), torso=48, head=-2, root=(4.0, 6.4))
    A['slam'] = attack(T(1.05), T(0.15), T(1.05), [(16, r0), (14, up0), (18, up1), (15, Q(up1, root=(-2.6, 1.4)))],
                       [(4, s0), (5, s1)],
                       [(30, Q(stuck, fx=dust_puff(40.0, 0.0, 1, n=3) + dust_puff(26.0, 0.0, -1, n=2))), (33, stuck)],
                       parts=['weapon'], tips=False)
    # stuck: the arm caught under the frame, bent double, tugging - the spine strap bared (open)
    A['stuck'] = dict(loop=True, frames=[(14, stuck), (10, Q(stuck, torso=40, head=-12, root=(3.0, 5.6), hB=(8.0, -24.0))),
                                         (14, Q(stuck, torso=46, root=(3.6, 6.2))), (10, Q(stuck, torso=42, head=-8, hB=(10.0, -22.0)))])
    # back on the shoulders: the frame swung up behind and settled
    A['shoulder'] = dict(loop=False, frames=[
        (10, Q(g, hide=hide_b, hF=(6.0, -50.0), weapon_=-96, hB=(4.0, -30.0), torso=10, head=-14, root=(0, 2.4))),
        (10, Q(g, hide=hide_b, hF=(-3.0, -54.0), weapon_=-112, hB=(2.0, -26.0), torso=14, root=(0, 2.6))),
        (8, Q(g, hF=(-2.0, -48.0), torso=20, root=(0, 2.8))),
    ])
    return A


# ================================================================== E-SALT-N03 뒤집힌 망부 (upturned net-mourner)
FLOATS = ('floats',)
MANTLE = ('mantle', 'cape', 'floats')


def glass_float(F, bone, z, x, y, cord=2.0, dim=0.0, group='floats'):
    """a pale teal glass float on a short cord (reference px)"""
    F.cap(bone, 'rope', z, (x, y), (x, y + cord), 0.25, line=False, dim=dim, group=group)
    F.ell(bone, 'glass', z + 0.05, (x, y + cord + 1.3), 1.4, 1.4, dim=dim, group=group)
    F.ell(bone, 'white', z + 0.1, (x + 0.4, y + cord + 0.9), 0.4, 0.4, line=False, dim=dim, group=group)


def net_lines(F, bone, z, x0, y0, x1, y1, n=3, dim=0.0, group='mantle'):
    """diagonal cords suggesting the mesh over a panel (reference px box)"""
    for k in range(n + 1):
        u = k / n
        F.cap(bone, 'rope', z, (x0 + (x1 - x0) * u, y0), (x0, y0 + (y1 - y0) * u), 0.22, line=False, dim=dim, group=group,
              flat_shade=1)
        F.cap(bone, 'rope', z, (x0 + (x1 - x0) * u, y1), (x1, y0 + (y1 - y0) * u), 0.22, line=False, dim=dim, group=group,
              flat_shade=1)


def build_mourner():
    F = Fig(mats_salt(), sx=1.0, sy=1.04,
            cape=[(-2.6, -37.2), (-4.4, -29.8), (-5.8, -22.4), (-6.8, -15.0), (-7.4, -8.4)])
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W
    cd = 0.1
    # ---- the salt-stiff net mantle down the back, two floats on its hem
    for k, (b, y0, y1, w0, w1) in enumerate((('cape0', -37.8, -29.4, 3.2, 4.0), ('cape1', -30.2, -21.8, 4.0, 4.6),
                                              ('cape2', -22.6, -14.4, 4.6, 5.0), ('cape3', -15.2, -7.8, 5.0, 5.2))):
        x = -2.6 - 1.4 * k
        Pl(b, 'net', 0.6, [(x - w0 * 1.1, y0), (x + w0 * 0.3, y0), (x + w1 * 0.3 - 0.6, y1), (x - w1 * 1.1 - 0.6, y1)],
           bevel=0.9, group='mantle', dim=cd)
        net_lines(F, b, 0.65, x - w0 * 1.0, y0 + 0.6, x + w0 * 0.2, y1 - 0.6, n=2, dim=cd)
    Pl('cape3', 'net', 0.62, ragged(-10.8, -4.2, -8.4, -6.2, 4, 1.6, 3), bevel=0.6, group='mantle', dim=cd)
    glass_float(F, 'cape1', 0.7, -8.4, -23.6, cord=1.6, dim=cd)
    glass_float(F, 'cape3', 0.7, -9.6, -8.0, cord=1.4, dim=cd)
    legs(F, 'cloth', 'skin', 'cloth', wrap='rope', rth=(2.2, 1.8), rsh=(1.8, 1.5))
    arms(F, 'cloth', 'skin', 'skin', near=False, rup=(1.8, 1.6), rfo=(1.6, 1.4))
    A('handB', 'skin', 8.4, (-0.9, -19.0), (-1.4, -15.0), 0.6, dim=mh.FAR)
    A('handB', 'skin', 8.4, (-0.2, -19.0), (0.2, -15.2), 0.6, dim=mh.FAR)
    # ---- the mantle bunched over the shoulders and back (stiff with salt)
    Pl('torso', 'net', 18.7, [(-1.4, -39.2), (-6.4, -38.0), (-8.2, -33.0), (-7.8, -27.4), (-5.0, -26.0), (-3.4, -33.0)],
       bevel=1.2, group='mantle')
    net_lines(F, 'torso', 18.75, -7.4, -37.4, -3.8, -27.6, n=2)
    salt_crust(F, 'torso', 18.8, -6.0, -35.0, 1.6, 1.6, seed=8, n=3, group='mantle')
    # ---- thin body in salt-crusted wraps
    Pl('torso', 'cloth', 19, [(-4.4, -37.4), (1.8, -37.8), (3.8, -34.6), (4.0, -29.6), (3.4, -23.6), (-3.8, -23.6),
                              (-4.6, -29.0), (-4.8, -34.2)], bevel=2.4)
    for yy in (-34.0, -30.6, -27.2):
        A('torso', 'clothd', 19.2, (-4.2, yy + 1.0), (3.6, yy - 0.6), 0.32, line=False, flat_shade=1)
    salt_crust(F, 'torso', 19.4, -1.0, -31.0, 2.6, 2.0, seed=5, n=4)
    Pl('pelvis', 'cloth', 18.5, [(-3.8, -25.0), (3.4, -25.0), (3.8, -17.6), (-4.0, -17.6)], bevel=1.4)
    Pl('tabard', 'clothd', 27, ragged(-1.4, 4.0, -23.4, -10.6, 5, 2.0, 1), bevel=1.4)
    A('pelvis', 'rope', 21, (-4.0, -24.4), (3.8, -24.6), 0.55, line=False)
    # ---- the deep hood: no face, two low pale glints
    A('head', 'skin', 29, (0.2, -38.6), (0.4, -36.0), 2.0)
    Pl('head', 'cloth', 31, [(-3.8, -36.4), (-4.2, -42.0), (-2.0, -45.6), (1.6, -46.4), (4.6, -44.0), (5.4, -40.0),
                             (4.6, -36.6), (1.0, -35.8)], bevel=1.6)
    Pl('head', 'dark', 31.3, [(1.2, -43.2), (4.4, -42.4), (4.8, -38.6), (3.6, -37.0), (1.2, -37.6)], bevel=1.0, line=False)
    E('head', 'eye', 31.5, (3.4, -38.6), 0.42, 0.4, line=False, group='eyeglint')
    E('head', 'eye', 31.5, (2.0, -38.4), 0.36, 0.34, line=False, group='eyeglint')
    salt_crust(F, 'head', 31.6, 0.0, -45.0, 2.0, 0.8, seed=2, n=3)
    # ---- front of the mantle over the near shoulder, the third float at its corner
    Pl('torso', 'net', 36, [(-1.4, -38.6), (3.0, -38.2), (4.4, -33.0), (3.6, -28.0), (0.6, -29.6), (-1.6, -33.0)], bevel=1.0,
       group='mantle')
    net_lines(F, 'torso', 36.1, -0.8, -37.6, 3.4, -30.0, n=2)
    glass_float(F, 'torso', 36.2, 3.4, -28.4, cord=1.6)
    # ---- the near arm: long webbed fingers round the harpoon
    arms(F, 'cloth', 'skin', 'skin', far=False, rup=(1.8, 1.6), rfo=(1.6, 1.4))
    for k, dx in enumerate((-0.8, 0.6, 2.0)):
        A('handF', 'skin', 42.3 + 0.01 * k, (2.0 + dx * 0.5, -18.6), (2.6 + dx, -14.8), 0.55, 0.45)
    Pl('handF', 'skind', 42.2, [(1.4, -18.6), (4.6, -15.0), (2.0, -15.4)], bevel=0.3, line=False)
    # ---- barbed harpoon (raw px from the near hand), a coil of line at its butt
    A('weapon', 'wood', 41.4, W(-14.0, 0), W(40.0, 0), 0.62, raw=True, group='weapon', line=False)
    E('weapon', 'rope', 41.5, W(-11.0, 0.6), 1.5, 1.1, raw=True, group='weapon')
    Pl('weapon', 'iron', 42.0, [W(39.0, -1.0), W(42.0, -1.7), W(48.6, 0), W(42.0, 1.7), W(39.0, 1.0)], raw=True, bevel=0.8,
       group='weapon')
    for sg in (-1, 1):
        Pl('weapon', 'iron', 41.9, [W(42.4, 1.2 * sg), W(39.0, 3.8 * sg), W(41.0, 1.0 * sg)], raw=True, bevel=0.4,
           group='weapon', line=False)
    F.tip = ('weapon', W(48.6, 0), W(20.0, 0))
    return F


def planted_harpoon(x):
    """the harpoon stuck upright in the floor beside him (world px)"""
    return [fxshape('capsule', 'wood', 6, p0=(x, 2.0), p1=(x + 3.0, -48.0), r0=0.62, r1=0.62, line=False),
            fxshape('ellipse', 'rope', 6.1, c=(x + 2.6, -42.0), rx=1.1, ry=1.5),
            fxshape('poly', 'iron', 6.2, pts=[(x + 2.0, -47.0), (x + 3.6, -55.6), (x + 4.4, -47.2)], bevel=0.6)]


def net_bundle(x, y, k=0, droop=1.0):
    """the gathered net held up for the cast (world px): a lumpy bundle, three floats hanging off it"""
    out = [fxshape('ellipse', 'net', 30, c=(x, y), rx=6.2, ry=4.0, rot=-10 + 6 * k)]
    for i in range(4):
        a = i * 1.6 + k
        out.append(fxshape('capsule', 'rope', 30.2, p0=(x - 4.0 + i * 2.4, y - 3.0), p1=(x - 3.0 + i * 2.0, y + 3.0), r0=0.24,
                           r1=0.24, line=False, flat_shade=1))
    for i, (dx, cord) in enumerate(((-5.0, 4.0), (0.6, 6.0), (5.4, 3.4))):
        L = cord * droop
        sw = math.sin(k * 1.7 + i) * 1.2
        out.append(fxshape('capsule', 'rope', 30.3, p0=(x + dx, y + 2.6), p1=(x + dx + sw, y + 2.6 + L), r0=0.25, r1=0.25, line=False))
        out.append(fxshape('ellipse', 'glass', 30.4, c=(x + dx + sw, y + 4.0 + L), rx=1.5, ry=1.5))
    return out


def anims_mourner(F):
    g = stance(5.0, -5.0, 1.4, torso=10, head=4, hF=(3.0, -25.0), weapon_=6, gB=-12.0)
    A = {}
    A['idle'] = breathe(g, amp=0.7)
    wb = Q(g, fF=None, fB=None)
    A['walk'] = walk_cycle(wb, step=10, ticks=7, arm=lambda i, ph: dict(
        hF=(3.0 + 0.8 * math.cos(math.pi * i / 4), -25.0 + 0.4 * abs(math.sin(math.pi * i / 4)))))
    A['idle2'] = breathe(Q(g, hide=MANTLE), amp=0.7)
    A['walk2'] = walk_cycle(Q(wb, hide=MANTLE), step=10, ticks=7, arm=lambda i, ph: dict(
        hF=(3.0 + 0.8 * math.cos(math.pi * i / 4), -25.0 + 0.4 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['hurt2'] = hurt_pair(Q(g, hide=MANTLE), hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(9.0, -16.0), kneel_w=-60, reel_w=-50, drop_w=-30)
    A['death'] = std_death(g, w_fall=6, w_lie=2, w_knee=-50, w_reel=-50)
    # A02 작살 짚기 (W 0.7 / A 0.15 / R 0.65): the harpoon hand drawn up beside the ear, a long straight thrust
    e0 = Q(g, hF=(-3.0, -38.0), weapon_=2, gB=None, hB=(9.0, -31.0), torso=4, head=0, root=(-1.4, 1.6),
           fF=(6.0, 0), fB=(-6.5, 0))
    e1 = Q(e0, root=(-2.0, 1.9), hF=(-4.0, -38.6))
    ta = Q(g, hF=(14.0, -32.0), weapon_=2, gB=None, hB=(4.0, -28.0), torso=18, head=-6, root=(3.0, 3.0),
           fF=(12.0, 0), fB=(-8.0, 0.3, 20))
    tb = Q(ta, hF=(17.0, -31.4), root=(3.8, 3.2), torso=21)
    A['thrust'] = attack(T(0.7), T(0.15), T(0.65), [(10, Q(g, torso=6, root=(-0.6, 1.4))), (18, e0), (14, e1)],
                         [(4, ta), (5, tb)], [(22, Q(tb, torso=20, weapon_=10, hF=(15.0, -30.0))), (17, Q(g, root=(1.2, 1.8)))],
                         boxclip=8)
    # A01 역류 투망 (W 0.95 / A 0.15 / R 1.0): the mantle pulled off over the head and gathered, the three floats
    # drooping off the bundle, a swing back, the cast (the game throws the net on the frame after the release)
    hp = planted_harpoon(12.0)
    pull = Q(g, hide=('weapon',), hF=(0.0, -40.0), hB=(-4.0, -41.0), torso=2, head=10, root=(0, 1.6), fx=hp)
    nb = lambda x, y, k, d=1.0: net_bundle(x, y, k, d)
    held = Q(g, hide=MANTLE + ('weapon',), hF=(2.0, -46.0), hB=(-1.0, -46.0), gB=None, torso=-2, head=-6, root=(0, 1.4))
    back = Q(held, hF=(-7.0, -44.0), hB=(-9.0, -43.0), torso=-12, head=-10, root=(-1.6, 1.6), fF=(7.0, 0), fB=(-6.0, 0))
    ca = Q(g, hide=MANTLE + ('weapon',), hF=(13.0, -38.0), hB=(10.0, -40.0), gB=None, torso=16, head=-6, root=(2.6, 2.4),
           fF=(11.0, 0), fB=(-7.0, 0.3, 18))
    cb = Q(ca, hF=(15.0, -34.0), hB=(12.0, -35.0), root=(3.0, 2.6))
    line = lambda x0, y0, x1, y1: [fxshape('capsule', 'rope', 44, p0=(x0, y0), p1=(x1, y1), r0=0.28, r1=0.28, line=False)] + hp
    A['cast'] = attack(T(0.95), T(0.15), T(1.0),
                       [(12, pull), (12, Q(held, fx=nb(1.0, -51.0, 0, 0.6))), (12, Q(held, fx=nb(1.0, -51.0, 1, 1.0))),
                        (10, Q(back, fx=nb(-8.0, -49.0, 2, 1.2))), (11, Q(back, root=(-1.8, 1.8), fx=nb(-8.6, -48.6, 3, 1.3)))],
                       [(4, Q(ca, fx=nb(20.0, -44.0, 4, 0.7) + hp)), (5, Q(cb, fx=line(15.0, -34.0, 30.0, -40.0)))],
                       [(30, Q(cb, fx=line(15.0, -34.0, 34.0, -20.0))), (30, Q(g, hide=MANTLE + ('weapon',), root=(1.0, 1.8),
                                                                                gB=None, hB=(1.0, -24.0),
                                                                                fx=line(3.0, -25.0, 30.0, -2.0)))],
                       box=False)
    for k in (1, 2, 3, 4):
        A['cast']['frames'][k][1]['fx'] = list(A['cast']['frames'][k][1].get('fx', ())) + hp
    # hauling the net back on its line: hand over hand (hands busy)
    h0 = Q(g, hide=MANTLE + ('weapon',), hF=(8.0, -30.0), hB=(4.0, -26.0), gB=None, torso=14, root=(-1.0, 2.0),
           fx=line(8.0, -30.0, 40.0, -2.0))
    h1 = Q(h0, hF=(3.0, -27.0), hB=(9.0, -31.0), torso=8, root=(-1.6, 2.0), fx=line(9.0, -31.0, 40.0, -2.0))
    A['haul'] = dict(loop=True, frames=[(12, h0), (12, h1)])
    return A


# ================================================================== E-SALT-N05 염창 석궁잔류 (salt-store crossbow remnant)
def build_saltbow():
    F = Fig(mats_salt(), sx=1.0, sy=1.0)
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W
    legs(F, 'cloth', 'cloth', 'leather', cuff='leather', knee='iron', rth=(2.5, 2.1), rsh=(2.1, 1.8))
    arms(F, 'cloth', 'cloth', 'leather', near=False, rup=(2.0, 1.8), rfo=(1.8, 1.6))
    # ---- bolt case on the back
    Pl('back', 'leather', 0.9, [(-7.0, -40.0), (-4.6, -40.6), (-2.0, -27.0), (-4.4, -26.6)], bevel=0.9)
    for k, (x, y) in enumerate(((-6.4, -40.6), (-5.4, -41.4))):
        Pl('back', 'salt', 0.85, [(x - 0.6, y + 1.0), (x, y - 1.8), (x + 0.6, y + 1.0)], bevel=0.3)
    # ---- quilted, salt-encrusted uniform
    Pl('torso', 'cloth', 19, [(-5.0, -37.4), (1.8, -37.8), (4.2, -34.8), (4.6, -29.6), (3.8, -23.6), (-4.2, -23.6),
                              (-5.2, -29.0), (-5.4, -34.2)], bevel=2.6)
    for yy in (-35.0, -32.0, -29.0, -26.2):
        A('torso', 'clothd', 19.2, (-5.0, yy), (4.0, yy - 0.3), 0.28, line=False, flat_shade=1)
    for xx in (-2.6, 0.6, 3.0):
        A('torso', 'clothd', 19.25, (xx, -37.0), (xx - 0.4, -24.2), 0.24, line=False, flat_shade=1)
    salt_crust(F, 'torso', 19.5, 1.6, -34.6, 2.8, 2.0, seed=6, n=5)
    salt_crust(F, 'torso', 19.5, -3.4, -26.4, 2.0, 1.4, seed=2, n=3)
    Pl('pelvis', 'cloth', 18.5, [(-4.4, -25.0), (3.8, -25.0), (4.4, -17.6), (-4.6, -17.6)], bevel=1.6)
    Pl('tabard', 'clothd', 27, ragged(-1.2, 4.4, -23.4, -14.6, 4, 1.4, 6), bevel=1.4)
    Pl('pelvis', 'leather', 21, [(-4.6, -25.4), (4.6, -25.4), (4.8, -23.3), (-4.7, -23.3)], bevel=1.0)
    E('pelvis', 'brass', 21.2, (3.2, -24.4), 0.8, 0.8, line=False)
    # ---- head: a half helmet over a salt-scabbed grey face
    A('head', 'skin', 29, (0.2, -38.6), (0.4, -36.0), 2.2)
    E('head', 'skin', 30.5, (1.6, -40.6), 3.0, 3.2)
    Pl('head', 'skind', 30.8, [(2.6, -41.6), (4.8, -40.8), (4.8, -38.4), (3.8, -37.0), (2.4, -37.6)], bevel=0.8, line=False)
    E('head', 'dark', 31.0, (3.6, -40.6), 0.7, 0.55, line=False)
    E('head', 'eye', 31.1, (3.8, -40.6), 0.36, 0.34, line=False, group='eyeglint')
    salt_crust(F, 'head', 31.2, 3.0, -38.4, 1.4, 0.8, seed=1, n=3)
    Pl('head', 'iron', 33, [(-3.6, -39.2), (-3.2, -43.2), (-0.8, -45.6), (2.2, -45.8), (4.4, -44.0), (5.4, -42.8),
                            (2.6, -42.4), (0.2, -42.0), (-1.2, -39.0)], bevel=1.6)
    A('head', 'irond', 33.3, (-2.8, -42.0), (3.8, -43.6), 0.28, line=False)
    salt_crust(F, 'head', 33.4, -0.6, -44.6, 1.6, 0.6, seed=3, n=3)
    # ---- the near arm grown into the crossbow: no hand, mineral growth over the wrist into the stock
    arms(F, 'cloth', 'cloth', 'leather', far=False, near=True, rup=(2.0, 1.8), rfo=(1.8, 1.6))
    E('armF', 'iron', 40.6, (0.8, -34.2), 2.5, 2.0)
    salt_crust(F, 'armF', 40.8, 0.6, -35.0, 1.6, 0.6, seed=7, n=3)
    Pl('weapon', 'wood', 41.4, [W(-7.0, -1.8), W(13.0, -1.6), W(14.0, 1.2), W(-6.0, 2.8), W(-8.4, 1.2)], raw=True, bevel=0.8,
       group='weapon')
    Pl('weapon', 'saltd', 41.6, [W(-7.6, -2.8), W(-1.0, -3.6), W(4.0, -2.0), W(3.0, 2.6), W(-5.0, 3.6), W(-8.8, 1.4)], raw=True,
       bevel=0.8, group='weapon')
    for k, (x, y, h) in enumerate(((-5.0, -3.0, 2.6), (-1.4, -3.4, 3.2), (2.0, -2.4, 2.2), (-3.0, 3.0, -2.0))):
        Pl('weapon', 'salt', 41.7 + 0.01 * k, [W(x - 1.2, y), W(x - 0.2, y - h), W(x + 1.0, y)], raw=True, bevel=0.3,
           group='weapon')
    A('weapon', 'iron', 41.55, W(11.2, -7.6), W(12.8, 0.0), 0.75, raw=True, group='weapon')
    A('weapon', 'iron', 41.55, W(12.8, 0.0), W(11.2, 7.6), 0.75, raw=True, group='weapon')
    A('weapon', 'white', 41.3, W(11.2, -7.6), W(4.0, 0.0), 0.22, raw=True, group='weapon', line=False, flat_shade=1)
    A('weapon', 'white', 41.3, W(11.2, 7.6), W(4.0, 0.0), 0.22, raw=True, group='weapon', line=False, flat_shade=1)
    Pl('weapon', 'salt', 41.9, [W(3.0, -1.4), W(15.0, -1.4), W(18.0, -0.9), W(15.0, -0.4), W(3.0, -0.6)], raw=True, bevel=0.4,
       group='bolt')
    F.muzzle = ('weapon', W(18.0, -0.9))
    F.tip = None
    return F


def anims_saltbow(F):
    g = stance(5.5, -5.5, 1.0, torso=4, head=-2, hF=(7.0, -24.0), weapon_=14, hB=(2.0, -23.0))
    A = {}
    A['idle'] = breathe(g, amp=0.7)
    wb = Q(g, fF=None, fB=None, torso=6)
    A['walk'] = walk_cycle(wb, step=10, ticks=7, arm=lambda i, ph: dict(
        hF=(7.0 + 0.6 * math.cos(math.pi * i / 4), -24.0 + 0.4 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(9.0, -14.0), kneel_w=40, reel_w=-30, drop_w=40)
    A['death'] = std_death(g, w_fall=30, w_lie=4, w_knee=60, w_reel=-40)
    # A01 굳은 쇠뇌 (W 1.05 / A 0.15 / R 0.65): the wrist crystal twisted (white powder falls), the bow raised level
    # with the chest, one straight bolt
    tw = Q(g, hF=(8.0, -26.0), weapon_=34, torso=2, head=4, fx=salt_puff(12.0, -24.0, 0, r=2.0, n=4))
    tw2 = Q(tw, weapon_=24, fx=salt_puff(12.0, -22.0, 1, r=2.2, n=4))
    aim = Q(g, hF=(12.0, -33.0), weapon_=0, hB=(9.0, -32.0), torso=0, head=2, fF=(6.0, 0), fB=(-6.5, 0), root=(0, 1.2))
    rel = Q(aim, hF=(10.4, -33.6), weapon_=-6, hide=('bolt',), torso=-3, root=(-0.8, 1.2))
    A['shoot'] = attack(T(1.05), T(0.15), T(0.65), [(12, tw), (12, tw2), (14, Q(aim, hF=(11.0, -31.0), weapon_=6)), (25, aim)],
                        [(4, rel), (5, Q(rel, weapon_=-3, hide=('bolt',)))],
                        [(20, Q(aim, hide=('bolt',), weapon_=4)), (19, Q(g, hide=('bolt',), torso=6))], shoot=4, box=False)
    # after a shot: 1.2 s shaking the crystal powder off, the shoulder locked (cannot turn)
    sh = Q(g, hide=('bolt',), hF=(9.0, -27.0), weapon_=30, torso=8, head=12, root=(0, 1.4))
    A['shake'] = dict(loop=True, frames=[(8, Q(sh, fx=salt_puff(9.0, -24.0, 0, r=2.6))),
                                         (8, Q(sh, hF=(8.0, -25.0), weapon_=40, head=16, fx=salt_puff(8.0, -22.0, 1, r=2.8))),
                                         (8, Q(sh, hF=(9.6, -28.0), weapon_=22, fx=salt_puff(9.0, -20.0, 2, r=3.0)))])
    A['reload'] = dict(loop=False, frames=[(16, Q(g, hide=('bolt',), hB=(6.0, -30.0), torso=6, head=8)),
                                           (16, Q(g, hB=(7.0, -29.0), torso=4, head=6))])
    # A02 쇠뇌 머리치기 (W 0.8 / A 0.15 / R 1.0): the crossbow lifted overhead and brought down on the head
    u0 = Q(g, hF=(3.0, -48.0), weapon_=-104, hB=(4.0, -36.0), torso=-6, head=-8, root=(-1.0, 1.0))
    sa = Q(g, hF=(14.0, -30.0), weapon_=44, hB=(6.0, -26.0), torso=20, head=-4, root=(2.4, 2.6), fF=(10.0, 0),
           fB=(-7.0, 0.3, 20))
    sb = Q(sa, hF=(15.0, -24.0), weapon_=64, torso=24, root=(3.0, 3.0))
    A['smash'] = attack(T(0.8), T(0.15), T(1.0), [(14, Q(g, hF=(6.0, -36.0), weapon_=-60, torso=0)), (20, u0), (14, Q(u0, root=(-1.4, 0.8)))],
                        [(4, sa), (5, sb)], [(34, Q(sb, torso=26, head=0)), (26, Q(g, torso=8, root=(1.0, 1.6)))],
                        parts=['weapon'], tips=False)
    # the unit signal: the crossbow arm straight up, the other hand at the mouth (a call)
    s0 = Q(g, hF=(4.0, -50.0), weapon_=-92, hB=(4.0, -40.0), torso=-6, head=-14, root=(0, 1.0))
    A['signal'] = dict(loop=False, frames=[(8, Q(g, hF=(5.0, -38.0), weapon_=-50, torso=-2)), (16, s0),
                                           (14, Q(s0, head=-18, hB=(4.6, -40.6))), (14, s0), (8, Q(g, torso=2))])
    return A


def _porter():
    F = build_porter()
    return F, anims_porter(F), dict(range={'grab': 2.4, 'slam': 3.0})


def _mourner():
    F = build_mourner()
    return F, anims_mourner(F), dict(range={'thrust': 3.3, 'cast': 5.0})


def _saltbow():
    F = build_saltbow()
    return F, anims_saltbow(F), dict(range={'shoot': 6.5, 'smash': 1.9})


# ================================================================== 단추 (Rota's attendant)
def build_button():
    F = Fig(mats_salt(), sx=0.82, sy=0.66)
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W
    rr = F.sx / F.sy          # makes F.ell circles round in world px
    # ---- the long coat's back panel
    Pl('skirtB', 'wheat', 9, [(-7.2, -23.8), (0.0, -23.8), (-0.8, -5.4), (-8.4, -6.4)], bevel=1.6, dim=0.12)
    legs(F, 'clothd', 'clothd', 'leather', rth=(2.8, 2.4), rsh=(2.4, 2.2))
    arms(F, 'wheat', 'wheat', 'skin', near=False, rup=(2.7, 2.5), rfo=(2.7, 3.0))
    # ---- the oversized coat, one big bone button
    Pl('torso', 'wheat', 19, [(-6.2, -38.6), (3.0, -39.0), (6.6, -35.0), (7.2, -28.0), (6.6, -23.4), (-6.6, -23.4),
                              (-7.6, -29.0), (-7.6, -35.0)], bevel=2.8)
    A('torso', 'woodd', 19.2, (5.6, -36.0), (6.4, -24.0), 0.35, line=False, flat_shade=1)
    salt_crust(F, 'torso', 19.3, -3.0, -27.0, 2.4, 1.6, seed=3, n=3)
    E('torso', 'bone', 21, (3.6, -31.4), 2.1, 2.1 * rr)
    E('torso', 'dark', 21.1, (3.1, -31.6), 0.35, 0.35 * rr, line=False)
    E('torso', 'dark', 21.1, (4.1, -31.2), 0.35, 0.35 * rr, line=False)
    Pl('torso', 'wheat', 20, [(-3.4, -39.4), (2.8, -39.6), (3.6, -36.6), (-2.6, -36.2)], bevel=1.0)       # high collar
    Pl('pelvis', 'wheat', 18.5, [(-6.4, -25.0), (6.4, -25.0), (7.0, -17.0), (-7.0, -17.0)], bevel=1.6)
    Pl('tabard', 'wheat', 27, [(-1.2, -23.8), (6.8, -23.8), (7.8, -5.8), (0.4, -5.2)], bevel=1.6)
    A('tabard', 'woodd', 27.2, (6.6, -22.8), (7.2, -7.0), 0.3, line=False, flat_shade=1)
    # ---- the head (raw px: big round head, flat steward cap, two big pale eyes, no mouth)
    hx, hy = 1.0, -28.6
    A('head', 'skin', 29, F.P(0.2, -38.0), F.P(0.4, -36.0), 2.0)
    E('head', 'skin', 31, (hx, hy), 4.4, 4.2, raw=True)
    E('head', 'skind', 31.1, (hx - 1.6, hy + 1.4), 2.2, 2.0, raw=True, line=False)
    E('head', 'dark', 31.4, (hx + 2.6, hy - 0.2), 1.3, 1.45, raw=True, line=False)
    E('head', 'eye', 31.5, (hx + 2.8, hy - 0.4), 0.8, 0.9, raw=True, line=False, group='eyeglint')
    E('head', 'dark', 31.3, (hx + 4.1, hy + 0.1), 0.7, 1.2, raw=True, line=False)
    E('head', 'eye', 31.35, (hx + 4.2, hy - 0.1), 0.4, 0.7, raw=True, line=False, group='eyeglint')
    E('head', 'clothd', 32, (hx - 0.6, hy - 3.6), 4.9, 1.4, raw=True)
    E('head', 'clothd', 32.1, (hx - 0.8, hy - 4.6), 3.4, 1.6, raw=True)
    A('head', 'brass', 32.2, (hx - 4.0, hy - 3.7), (hx + 2.6, hy - 3.7), 0.35, raw=True, line=False)
    # ---- near arm (long sleeve) and the tray with two empty plates and a cup
    arms(F, 'wheat', 'wheat', 'skin', far=False, rup=(2.7, 2.5), rfo=(2.7, 3.0))
    Pl('weapon', 'iron', 43, [W(-5.0, -0.6), W(8.4, -0.6), W(8.4, 0.6), W(-5.0, 0.6)], raw=True, bevel=0.4, group='tray')
    E('weapon', 'white', 43.2, W(-0.4, -1.4), 2.8, 0.8, raw=True, group='tray')
    E('weapon', 'white', 43.3, W(4.6, -1.6), 2.4, 0.9, raw=True, group='tray')
    Pl('weapon', 'iron', 43.4, [W(6.4, -4.2), W(8.0, -4.2), W(7.8, -1.0), W(6.6, -1.0)], raw=True, bevel=0.3, group='tray')
    mh.floor_weapon(F, x0=9.0, groups=('tray',))
    return F


def anims_button(F):
    nt = ('tray',)
    g = stance(3.0, -3.0, 0.3, torso=2, head=0, hF=(6.0, -15.6), weapon_=0, hB=(2.4, -14.6))
    A = {}
    A['idle'] = breathe(g, amp=0.4, arm_keys=())
    wb = Q(g, fF=None, fB=None)
    A['walk'] = walk_cycle(wb, step=7, ticks=6, lift=1.8, bob=0.5)
    A['run'] = walk_cycle(Q(wb, torso=14, head=-8), step=12, ticks=3, lift=2.6, bob=0.8)
    # throws himself in front of her: arms spread wide, trembling (the tray tucked away)
    bl = Q(g, hide=nt, hF=(5.0, -24.0), hB=(-4.0, -23.0), torso=-4, head=-6, fF=(4.0, 0), fB=(-4.0, 0), root=(0, 0.4))
    A['block'] = dict(loop=True, frames=[(4, bl), (4, Q(bl, root=(0.4, 0.5), head=-4)), (4, Q(bl, root=(-0.3, 0.4), hF=(5.4, -24.6))),
                                         (4, Q(bl, root=(0.2, 0.6)))])
    A['rush'] = walk_cycle(Q(wb, hide=nt, torso=18, head=-10, hF=(6.0, -20.0), hB=(3.0, -19.0)), step=13, ticks=3, lift=2.6, bob=0.8)
    # curled up under her mantle
    cw = Q(g, hide=nt, fF=(4.0, 0), fB=(-4.0, 0.4, 60), root=(0, 6.4), torso=36, head=24, hF=(4.0, -16.0), hB=(2.0, -17.0))
    A['cower'] = dict(loop=True, frames=[(14, cw), (12, Q(cw, root=(0, 6.8), head=28))])
    A['hurt'] = hurt_pair(Q(g, hide=nt), hand=(-2, 1))
    A['hurt_tray'] = hurt_pair(g, hand=(-2, 1))
    d = std_death(Q(g, hide=nt), w_fall=0, w_lie=0, w_knee=0, w_reel=0)
    for k, (dur, pose) in enumerate(d['frames']):
        if k >= 1:
            pose['floorw'] = True
    A['death'] = d
    # kneeling by her at the end, head bowed, hands together
    kn = Q(g, hide=nt, fF=(4.0, 0), fB=(-4.0, 0.3, 72), root=(0, 5.0), torso=10, head=22, hF=(4.4, -14.0), hB=(3.6, -14.4),
           floorw=True)
    A['kneel'] = dict(loop=True, frames=[(30, kn), (20, Q(kn, head=26, root=(0, 5.2)))])
    # holding the tray out: an empty plate offered
    sv = Q(g, hF=(9.0, -17.0), hB=(4.0, -16.0), torso=12, head=14, root=(0.4, 0.6))
    A['serve'] = dict(loop=True, frames=[(30, sv), (20, Q(sv, head=16, root=(0.4, 0.7)))])
    return A


# ================================================================== 로타 (Rota, the galley's last captain)
RSX, RSY = 1.2, 1.22
MANTLE_R = ('cape', 'mantle')
BERSERK_HIDE = ('cape', 'mantle', 'lantern')


def anchor_fx(x, y, ang, z=30.0, dim=0.0, smear=False):
    """the anchor as world shapes: ring at (x, y), the shank along ang (deg), crown + two flukes at the far end"""
    c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def P(u, v):
        return (x + u * c - v * sn, y + u * sn + v * c)
    out = [fxshape('ellipse', 'iron', z, c=P(0, 0), rx=2.0, ry=2.0),
           fxshape('ellipse', 'irond', z + 0.01, c=P(0, 0), rx=1.0, ry=1.0, line=False),
           fxshape('capsule', 'bone', z + 0.1, p0=P(2.0, 0), p1=P(36.0, 0), r0=1.3, r1=1.1),
           fxshape('capsule', 'iron', z + 0.3, p0=P(5.0, -6.0), p1=P(5.0, 6.0), r0=0.9, r1=0.9)]
    for u in (12.0, 24.0, 33.0):
        out.append(fxshape('capsule', 'iron', z + 0.2, p0=P(u, -1.4), p1=P(u, 1.4), r0=0.5, r1=0.5, line=False))
    for sg in (-1, 1):
        out.append(fxshape('capsule', 'bone', z + 0.15, p0=P(36.0, 0), p1=P(33.4, 6.4 * sg), r0=1.2, r1=1.0))
        out.append(fxshape('capsule', 'bone', z + 0.15, p0=P(33.4, 6.4 * sg), p1=P(28.4, 9.6 * sg), r0=1.0, r1=0.8))
        out.append(fxshape('poly', 'rust', z + 0.4, pts=[P(27.0, 8.2 * sg), P(31.6, 8.4 * sg), P(28.6, 12.4 * sg), P(25.6, 11.2 * sg)],
                           bevel=0.6))
    out.append(fxshape('ellipse', 'bone', z + 0.2, c=P(36.6, 0), rx=1.6, ry=1.6))
    if smear:
        for k, v in enumerate((-7.0, 0.0, 7.0)):
            out.append(fxshape('capsule', 'white', z - 1.0, p0=P(14.0, v), p1=P(-10.0, v * 1.4), r0=0.35, r1=0.2, line=False,
                               flat_shade=1))
    return out


def chain_fx(p0, p1, sag=4.0, z=29.0, step=2.4):
    """a chain of iron links from p0 to p1 (world px) hanging in a shallow curve"""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(2, int(L / step))
    out = []
    for k in range(n + 1):
        u = k / n
        x = x0 + (x1 - x0) * u
        y = y0 + (y1 - y0) * u + sag * 4 * u * (1 - u)
        if k % 2:
            out.append(fxshape('ellipse', 'iron', z, c=(x, y), rx=1.2, ry=0.75, rot=math.degrees(math.atan2(y1 - y0, x1 - x0)),
                               line=True))
        else:
            out.append(fxshape('ellipse', 'irond', z + 0.01, c=(x, y), rx=0.55, ry=0.55, line=False))
    return out


def floor_line(x0, x1, y=-0.6, z=2.0):
    """a pale dotted line on the floor (the anchor's lane)"""
    out = []
    x = x0
    while x < x1:
        out.append(fxshape('capsule', 'white', z, p0=(x, y), p1=(min(x + 3.0, x1), y), r0=0.4, r1=0.4, line=False, flat_shade=1))
        x += 7.0
    return out


def build_rota():
    F = Fig(mats_salt(), sx=RSX, sy=RSY,
            cape=[(-2.4, -37.6), (-4.8, -30.0), (-6.2, -22.4), (-7.0, -14.6), (-7.4, -7.6)],
            skirt=[(-3.0, -23.6), (-4.2, -15.6), (-5.0, -8.6)])
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W
    F.bone('lant', 'pelvis', (-3.6, -22.8))
    cd = 0.08
    # ---- the mantle: a folded lace tablecloth down the back
    for k, (b, y0, y1, w0, w1) in enumerate((('cape0', -38.4, -29.4, 3.6, 4.6), ('cape1', -30.2, -21.6, 4.6, 5.2),
                                              ('cape2', -22.4, -13.8, 5.2, 5.6), ('cape3', -14.6, -6.8, 5.6, 5.8))):
        x = -2.4 - 1.3 * k
        Pl(b, 'lace', 0.6, [(x - w0 * 0.9, y0), (x + w0 * 0.4, y0), (x + w1 * 0.4 - 0.5, y1), (x - w1 * 0.9 - 0.5, y1)],
           bevel=1.0, group='cape', dim=cd)
        A(b, 'bone', 0.62, (x - w0 * 0.3, y0 + 0.4), (x - w1 * 0.4 - 0.4, y1 - 0.4), 0.3, line=False, group='cape', dim=cd,
          flat_shade=1)
    for k in range(6):
        x = -12.6 + k * 1.3
        E('cape3', 'white', 0.64, (x, -6.6 - 0.2 * (k % 2)), 0.75, 0.7, group='cape', dim=cd)
    # ---- coat tails (faded sea green)
    Pl('skirt0', 'sea', 9, [(-5.6, -24.0), (-0.4, -24.0), (-1.6, -15.2), (-6.8, -15.0)], bevel=1.4, dim=0.1)
    Pl('skirt1', 'sea', 9, ragged(-7.4, -1.6, -15.8, -8.0, 4, 1.4, 2), bevel=1.4, dim=0.1)
    # ---- the lantern at the belt (pale teal light)
    A('lant', 'iron', 7.6, (-3.6, -22.8), (-3.8, -20.4), 0.3, line=False, group='lantern', dim=0.05)
    Pl('lant', 'iron', 7.7, [(-5.2, -20.6), (-2.4, -20.6), (-2.8, -19.6), (-4.8, -19.6)], bevel=0.3, group='lantern', dim=0.05)
    E('lant', 'glow', 7.8, (-3.8, -17.8), 1.7, 2.0, group='lantern')
    A('lant', 'iron', 7.9, (-3.8, -19.8), (-3.8, -15.8), 0.25, line=False, group='lantern')
    Pl('lant', 'iron', 7.95, [(-5.0, -15.8), (-2.6, -15.8), (-3.2, -15.0), (-4.4, -15.0)], bevel=0.3, group='lantern')
    legs(F, 'sea', 'leather', 'leather', knee='iron', greave='leather', rth=(2.6, 2.2), rsh=(2.2, 1.9))
    arms(F, 'sea', 'sea', 'iron', bracer='iron', near=False, rup=(2.1, 1.9), rfo=(1.9, 1.7))
    for k, yy in enumerate((-25.6, -24.0, -22.4)):
        E('foreB', 'iron' if k % 2 else 'irond', 8.5 + 0.01 * k, (-1.2, yy), 2.2, 0.7, dim=mh.FAR)
    # ---- coat + breastplate, the mantle's fold over the shoulders, belt
    Pl('torso', 'mantle' if False else 'lace', 18.6, [(-2.0, -39.4), (-7.2, -37.6), (-8.4, -32.0), (-6.4, -28.4), (-4.4, -34.0)],
       bevel=1.0, group='mantle')
    Pl('torso', 'sea', 19, [(-4.8, -37.6), (2.0, -38.0), (4.4, -34.8), (4.8, -29.6), (4.0, -23.6), (-4.2, -23.6),
                            (-5.0, -29.0), (-5.2, -34.2)], bevel=2.6)
    Pl('torso', 'iron', 19.4, [(-1.0, -37.4), (2.2, -37.6), (4.6, -34.6), (5.0, -29.4), (4.2, -25.2), (0.2, -25.0),
                               (-0.6, -30.0)], bevel=2.2)
    A('torso', 'irond', 19.6, (2.0, -36.6), (3.4, -26.4), 0.3, line=False)
    salt_crust(F, 'torso', 19.7, 2.6, -33.0, 2.0, 2.2, seed=4, n=4)
    for yy in (-36.0, -33.4):
        E('torso', 'brass', 19.8, (-2.6, yy), 0.5, 0.5, line=False)
    Pl('pelvis', 'sea', 18.5, [(-4.4, -25.0), (3.8, -25.0), (4.4, -17.6), (-4.6, -17.6)], bevel=1.6)
    Pl('tabard', 'sea', 27, ragged(-1.2, 4.6, -23.4, -12.6, 4, 1.4, 5), bevel=1.4)
    Pl('pelvis', 'leather', 21, [(-4.7, -25.4), (4.7, -25.4), (4.9, -23.3), (-4.8, -23.3)], bevel=1.0)
    Pl('pelvis', 'brass', 21.2, [(2.2, -25.6), (4.0, -25.6), (4.0, -23.1), (2.2, -23.1)], bevel=0.4)
    # ---- head: gaunt grey face, a salt scab on the cheek, white hair in a long braid, a low captain's cap
    A('head', 'skin', 29, (0.2, -38.6), (0.4, -36.0), 2.2)
    for k in range(5):
        E('head', 'bone', 29.5 - 0.01 * k, (-3.0 - 0.35 * k, -40.4 + 2.0 * k), 1.25 - 0.08 * k, 1.1, line=k == 0)
    E('head', 'bone', 30.2, (-1.0, -41.6), 2.8, 2.6)
    E('head', 'skin', 31, (1.4, -40.6), 2.9, 3.3)
    Pl('head', 'skin', 31.1, [(2.0, -39.0), (4.6, -39.4), (5.0, -38.0), (4.0, -36.8), (2.2, -36.8)], bevel=0.8)
    Pl('head', 'skin', 31.2, [(3.8, -41.2), (5.2, -39.6), (4.0, -39.4)], bevel=0.3)
    E('head', 'dark', 31.4, (3.4, -41.0), 0.75, 0.6, line=False)
    E('head', 'eye', 31.5, (3.6, -41.0), 0.36, 0.34, line=False, group='eyeglint')
    salt_crust(F, 'head', 31.6, 2.4, -38.6, 1.2, 0.8, seed=5, n=3)
    Pl('head', 'sea', 33, [(-3.6, -42.6), (-3.0, -46.0), (1.4, -47.2), (4.2, -46.0), (4.4, -43.2)], bevel=1.2)
    Pl('head', 'clothd', 33.2, [(2.4, -43.6), (6.8, -43.0), (6.2, -42.0), (2.2, -42.4)], bevel=0.4)
    A('head', 'brass', 33.3, (-3.4, -43.4), (4.4, -43.6), 0.5, line=False)
    E('head', 'bone', 33.4, (1.6, -45.2), 0.7, 0.7, line=False)
    # ---- near arm: sleeve, vambrace, salt-crusted pauldron; the folded front corner of the tablecloth
    arms(F, 'sea', 'sea', 'iron', bracer='iron', far=False, rup=(2.1, 1.9), rfo=(1.9, 1.7))
    E('armF', 'iron', 40.6, (0.8, -34.4), 2.8, 2.2)
    salt_crust(F, 'armF', 40.7, 0.6, -35.6, 1.8, 0.6, seed=2, n=3)
    Pl('torso', 'lace', 36, [(-1.8, -39.0), (3.2, -38.6), (4.2, -35.6), (1.6, -31.4), (-0.6, -34.6)], bevel=0.8, group='mantle')
    for k in range(3):
        E('torso', 'white', 36.1, (3.6 - 0.9 * k, -35.0 + 1.2 * k), 0.5, 0.5, line=False, group='mantle')
    # ---- the anchor (raw px from the near hand, crown + flukes along +x)
    for sh in anchor_fx(F.hcF[0] - 6.0, F.hcF[1], 0.0, z=41.2):
        sh.bone = 'weapon'
        sh.group = 'weapon'
        F.ch.shapes.append(sh)
    F.tip = ('weapon', W(31.0, 0), W(8.0, 0))
    return F


def retime(anim, wscale=1.0, rscale=1.0, hide=(), first=None, last=None):
    """copy of an attack anim with the windup / recovery frames scaled and extra groups hidden"""
    import copy
    a = copy.deepcopy(anim)
    hits = a.get('hits') or ([a['hit']] if 'hit' in a else [])
    i0 = hits[0][0] if hits else len(a['frames'])
    i1 = hits[-1][1] if hits else len(a['frames'])
    fr = []
    for k, (d, p) in enumerate(a['frames']):
        if k < i0:
            d = max(2, int(round(d * wscale)))
        elif k >= i1:
            d = max(2, int(round(d * rscale)))
        if hide:
            p['hide'] = tuple(p.get('hide', ())) + tuple(hide)
        fr.append((d, p))
    a['frames'] = fr
    return a


def anims_rota(F):
    nw = ('weapon',)
    g = stance(6.5, -7.0, 1.6, torso=6, head=-2, hF=(10.0, -28.0), weapon_=62, hB=(-9.0, -31.0))
    A = {}
    A['idle'] = breathe(g, amp=0.8, arm_keys=())
    wb = Q(g, fF=None, fB=None)
    A['walk'] = walk_cycle(wb, step=13, ticks=8, lift=3.0, bob=0.8, arm=lambda i, ph: dict(
        hF=(10.0 + 1.0 * math.cos(math.pi * i / 4), -28.0 + 0.6 * abs(math.sin(math.pi * i / 4)))))
    A['hurt'] = hurt_pair(g, hand=(-2, 1))
    A['stagger'] = std_stagger(g, kneel_hand=(11.0, -20.0), kneel_w=80, reel_w=-40, drop_w=60)
    dk = Q(g, fF=(8.0, 0.0), fB=(-8.0, 0.4, 70), root=(0, 11.0), torso=18, head=26, hF=(11.0, -34.0), weapon_=90, hB=(4.0, -30.0))
    A['death'] = dict(loop=False, frames=[
        (10, Q(g, torso=-14, head=-18, root=(-2.4, 0.6), hF=(8.0, -34.0), weapon_=40, hB=(-10.0, -36.0))),
        (14, Q(dk, root=(0, 6.0), torso=8, head=10)),
        (16, Q(dk, head=18)),
        (90, dk),
    ])
    # ---- A01 정박 닻 (W 1.05 / A 0.15 / R 0.65): the anchor drawn back low, a pale line on the floor, then thrown
    # straight down the lane on its chain; it lies there until she hauls it in (the 'reel', open)
    lane = floor_line(22.0, 104.0)
    b0 = Q(g, hF=(-4.0, -32.0), weapon_=160, hB=(6.0, -34.0), torso=-8, head=-4, root=(-2.0, 2.0), fF=(9.0, 0), fB=(-8.0, 0))
    b1 = Q(b0, hF=(-9.0, -27.0), weapon_=176, torso=-12, root=(-3.0, 2.6))
    t0 = Q(g, hide=nw, hF=(16.0, -30.0), hB=(10.0, -32.0), torso=14, head=-6, root=(3.0, 2.8), fF=(13.0, 0), fB=(-7.0, 0.3, 20))
    t1 = Q(t0, hF=(17.0, -30.0), root=(3.6, 3.0))
    land = Q(t1, hF=(13.0, -30.0), hB=(6.0, -30.0), torso=6, head=0, root=(2.6, 2.4))
    A['anchor'] = dict(loop=False, frames=[
        (16, b0), (16, b1), (16, Q(b1, fx=lane)), (15, Q(b1, root=(-3.2, 2.7), fx=lane)),
        (4, Q(t0, fx=anchor_fx(40.0, -27.0, 0.0, smear=True) + chain_fx((16.0, -30.0), (40.0, -27.0), sag=0.5))),
        (5, Q(t1, fx=anchor_fx(64.0, -22.0, 2.0, smear=True) + chain_fx((17.0, -30.0), (64.0, -22.0), sag=1.0))),
        (20, Q(land, fx=anchor_fx(68.0, -6.0, 10.0) + chain_fx((13.0, -30.0), (68.0, -6.0), sag=8.0))),
        (19, Q(land, hF=(10.0, -30.0), fx=anchor_fx(68.0, -6.0, 10.0) + chain_fx((10.0, -30.0), (68.0, -6.0), sag=3.0))),
    ], hit=(4, 6), box=[14, -36, 94, 32])
    rf = []
    for k, x in enumerate((58.0, 47.0, 36.0, 26.0, 17.0)):
        hand = (12.0, -30.0) if k % 2 == 0 else (6.0, -28.0)
        far = (4.0, -28.0) if k % 2 == 0 else (12.0, -31.0)
        rf.append((12, Q(g, hide=nw, hF=hand, hB=far, torso=-4, head=4, root=(-0.6, 2.0),
                         fx=anchor_fx(x, -6.0 - (0 if k < 3 else 3.0 * (k - 2)), 10.0 - 4 * k) + chain_fx(hand, (x, -6.0), sag=2.0))))
    A['reel'] = dict(loop=False, frames=rf + [(12, Q(g, root=(0, 1.8)))])
    # ---- A03 빈 배의 선회 (W 1.15 / A 0.15 x 2 / R 1.4): the anchor whirled round her on its chain - one sweep
    # in front, a full turn round both sides; it crashes down in front and she is bent over it (heavy x 2)
    hc = (4.0, -34.0)

    def whirl(th, extra=None, smear=False, r=12.0):
        rx, ry = hc[0] + r * math.cos(math.radians(th)), hc[1] + r * math.sin(math.radians(th))
        p = Q(g, hide=nw, hF=(6.0, -34.0), hB=(4.0, -33.0), fx=chain_fx((6.0, -34.0), (rx, ry), sag=0.3) +
              anchor_fx(rx, ry, th, smear=smear))
        if extra:
            p.update(extra)
        return p
    crouch = dict(root=(-1.0, 4.0), torso=10, head=-6, fF=(9.0, 0), fB=(-9.0, 0))
    lean = dict(root=(2.0, 4.6), torso=22, head=-8, fF=(11.0, 0), fB=(-8.0, 0.3, 20))
    A['spin'] = dict(loop=False, frames=[
        (12, whirl(160, dict(root=(-1.0, 2.0), torso=-6))), (14, whirl(205, crouch)), (14, whirl(250, crouch)),
        (14, whirl(290, crouch)), (15, whirl(320, dict(crouch, root=(-1.4, 4.4)))),
        (4, whirl(0, lean, smear=True)), (5, whirl(35, lean, smear=True)),
        (6, whirl(110, crouch)), (6, whirl(185, crouch)),
        (4, whirl(0, lean, smear=True)), (5, whirl(40, lean, smear=True)),
        (24, Q(g, hide=nw, hF=(16.0, -24.0), hB=(12.0, -26.0), torso=30, head=-4, root=(3.0, 6.0), fF=(12.0, 0),
               fB=(-8.0, 0.4, 30), fx=anchor_fx(22.0, -10.0, 70.0) + chain_fx((16.0, -24.0), (22.0, -10.0), sag=0.5))),
        (30, Q(g, hide=nw, hF=(18.0, -16.0), hB=(14.0, -18.0), torso=40, head=0, root=(3.4, 7.0), fF=(12.0, 0),
               fB=(-8.0, 0.4, 30), fx=anchor_fx(20.0, -4.0, 12.0) + chain_fx((18.0, -16.0), (20.0, -4.0), sag=1.0) +
               dust_puff(40.0, 0.0, 1, n=2))),
        (30, Q(g, root=(1.0, 3.0), torso=14)),
    ], hit=(5, 7), hits=[(5, 7), (9, 11)], boxes=[[-6, -64, 66, 62], [-54, -64, 114, 62]], box=[-54, -64, 114, 62])
    # ---- A02 식탁 전도 (W 1.2 / A 0.15 / R 1.2): the anchor hooked under the boards in front, three heaves (the
    # table shudders three times), then the table flips over onto the knight (unblockable; the game's table)
    hook = (40.0, -20.0)
    hk = lambda hand, extra: Q(g, hide=nw, hF=hand, hB=(hand[0] - 6.0, hand[1] + 1.0), fx=anchor_fx(hook[0], hook[1], 52.0) +
                               chain_fx(hand, hook, sag=0.6), **extra)
    heave = dict(torso=-14, head=-8, root=(-2.6, 2.6), fF=(10.0, 0), fB=(-8.0, 0))
    relax = dict(torso=0, head=-4, root=(-0.6, 2.0), fF=(10.0, 0), fB=(-8.0, 0))
    A['flip'] = dict(loop=False, frames=[
        (14, Q(g, hide=nw, hF=(16.0, -28.0), hB=(10.0, -30.0), torso=16, head=-6, root=(2.0, 2.4),
               fx=anchor_fx(hook[0], hook[1], 52.0) + chain_fx((16.0, -28.0), hook, sag=1.0))),
        (16, hk((6.0, -30.0), heave)), (10, hk((10.0, -29.0), relax)), (16, hk((5.0, -30.0), heave)), (8, hk((10.0, -29.0), relax)),
        (8, hk((4.0, -31.0), heave)),
        (4, Q(g, hide=nw, hF=(-2.0, -36.0), hB=(-6.0, -34.0), torso=-20, head=-10, root=(-3.4, 2.6), fF=(10.0, 0), fB=(-9.0, 0),
              fx=anchor_fx(26.0, -44.0, -120.0) + chain_fx((-2.0, -36.0), (26.0, -44.0), sag=1.0))),
        (5, Q(g, hide=nw, hF=(0.0, -38.0), hB=(-4.0, -36.0), torso=-18, head=-12, root=(-3.0, 2.4),
              fx=anchor_fx(10.0, -60.0, -150.0) + chain_fx((0.0, -38.0), (10.0, -60.0), sag=0.5))),
        (30, Q(g, hF=(6.0, -32.0), torso=-4, root=(-1.0, 2.0))),
        (42, Q(g, root=(0, 1.8))),
    ], hit=(6, 8), box=False)
    # ---- A04 반사 항로 (phase 2; W 1.5 / A 0.15 / R 1.5): the anchor whirled overhead, flung high; it comes down
    # on three marked points in turn (the game's anchor + marks)
    oc = (2.0, -64.0)

    def over(th):
        rx, ry = oc[0] + 9.0 * math.cos(math.radians(th)), oc[1] + 4.0 * math.sin(math.radians(th))
        return Q(g, hide=nw, hF=(4.0, -56.0), hB=(2.0, -54.0), torso=-6, head=-14, root=(0, 1.6),
                 fx=chain_fx((4.0, -56.0), (rx, ry), sag=0.2) + anchor_fx(rx, ry, th, z=30.0 if math.sin(math.radians(th)) > 0 else 6.0))
    A['cast'] = dict(loop=False, frames=[
        (18, over(0)), (18, over(90)), (18, over(180)), (18, over(270)), (18, over(350)),
        (4, Q(g, hide=nw, hF=(10.0, -58.0), hB=(6.0, -54.0), torso=-10, head=-22, root=(0.6, 1.4),
              fx=chain_fx((10.0, -58.0), (30.0, -100.0), sag=0.2) + anchor_fx(30.0, -100.0, -70.0, smear=True))),
        (5, Q(g, hide=nw, hF=(10.0, -58.0), hB=(6.0, -54.0), torso=-10, head=-24, root=(0.6, 1.4),
              fx=chain_fx((10.0, -58.0), (36.0, -122.0), sag=0.2))),
        (40, Q(g, hide=nw, hF=(9.0, -50.0), hB=(5.0, -46.0), torso=-6, head=-20, root=(0, 1.6),
               fx=chain_fx((9.0, -50.0), (34.0, -124.0), sag=1.0))),
        (30, Q(g, hide=nw, hF=(10.0, -36.0), hB=(4.0, -34.0), torso=2, head=-4, root=(0, 1.8),
               fx=chain_fx((10.0, -36.0), (60.0, -2.0), sag=4.0))),
        (20, Q(g, root=(0, 1.8))),
    ], hit=(5, 7), box=False)
    # ---- 돌아오지 않는 식사 (phase 2 / berserk): flung far past the knight, the anchor is dragged back low along
    # the floor (jump it), then wrenched straight up in front of her (two beats, unblockable)
    dg = lambda hand, ax, ay, ang, extra, sag=2.0: Q(g, hide=nw, hF=hand, hB=(hand[0] - 5.0, hand[1] + 1.0),
                                                     fx=anchor_fx(ax, ay, ang) + chain_fx(hand, (ax, ay), sag=sag), **extra)
    pull = dict(torso=-12, head=-6, root=(-2.4, 2.8), fF=(10.0, 0), fB=(-9.0, 0))
    A['drag'] = dict(loop=False, frames=[
        (20, b1),
        (14, Q(t0, fx=anchor_fx(70.0, -34.0, -4.0, smear=True) + chain_fx((16.0, -30.0), (70.0, -34.0), sag=0.5))),
        (24, dg((13.0, -30.0), 124.0, -5.0, 8.0, dict(torso=6, root=(2.0, 2.4)), sag=10.0)),
        (26, dg((8.0, -30.0), 124.0, -5.0, 8.0, pull, sag=4.0)),
        (4, dg((2.0, -31.0), 100.0, -5.0, 4.0, pull, sag=1.0)), (5, dg((8.0, -29.0), 76.0, -5.0, 2.0, pull, sag=1.0)),
        (4, dg((1.0, -31.0), 52.0, -5.0, 0.0, pull, sag=1.0)), (5, dg((7.0, -29.0), 30.0, -5.0, 0.0, pull, sag=1.0)),
        (24, dg((10.0, -30.0), 24.0, -5.0, 0.0, dict(torso=4, head=-2, root=(0, 3.0), fF=(10.0, 0), fB=(-9.0, 0)), sag=0.5)),
        (4, Q(g, hide=nw, hF=(12.0, -44.0), hB=(8.0, -42.0), torso=-10, head=-10, root=(-1.0, 1.4),
              fx=anchor_fx(26.0, -34.0, -80.0, smear=True) + chain_fx((12.0, -44.0), (26.0, -34.0), sag=0.3))),
        (5, Q(g, hide=nw, hF=(12.0, -48.0), hB=(8.0, -46.0), torso=-12, head=-14, root=(-1.0, 1.2),
              fx=anchor_fx(24.0, -46.0, -86.0, smear=True) + chain_fx((12.0, -48.0), (24.0, -46.0), sag=0.3))),
        (40, Q(g, hF=(8.0, -38.0), weapon_=-60, torso=-6, root=(0, 1.6))),
        (40, Q(g, root=(0, 2.0), torso=10)),
        (34, Q(g, root=(0, 1.8))),
    ], hit=(4, 8), hits=[(4, 8), (9, 11)], boxes=[[12, -18, 136, 18], [8, -74, 40, 74]], box=[8, -74, 140, 74])
    # ---- protecting him: she turns her back on the knight and spreads the tablecloth over him (open)
    tent = [fxshape('poly', 'lace', 44, pts=[(0.0, -46.0), (10.0, -44.0), (22.0, -30.0), (28.0, -4.0), (20.0, -2.0),
                                             (10.0, -16.0), (2.0, -30.0)], bevel=1.4)]
    for k in range(6):
        tent.append(fxshape('ellipse', 'white', 44.1, c=(20.0 + k * 1.4, -2.0 - k * 0.4), rx=0.75, ry=0.7, line=False))
    tent.append(fxshape('capsule', 'bone', 44.05, p0=(6.0, -42.0), p1=(22.0, -8.0), r0=0.3, r1=0.3, line=False, flat_shade=1))
    cv = Q(g, hide=nw + MANTLE_R, hF=(16.0, -26.0), hB=(10.0, -28.0), torso=34, head=10, root=(2.0, 7.0),
           fF=(10.0, 0), fB=(-8.0, 0.4, 60), fx=tent + anchor_fx(-40.0, -3.0, 4.0))
    A['cover'] = dict(loop=True, frames=[(16, cv), (14, Q(cv, root=(2.0, 7.4), head=14))])
    A['cover_in'] = dict(loop=False, frames=[(8, Q(g, torso=20, root=(1.0, 3.0), hF=(14.0, -30.0))), (8, Q(cv, root=(2.0, 5.0)))])
    # ---- a look back at him (open)
    gl = Q(g, torso=-10, head=-24, root=(-1.0, 1.8), hB=(-12.0, -34.0))
    A['glance'] = dict(loop=False, frames=[(10, Q(gl, head=-14)), (16, gl), (10, Q(gl, head=-16, torso=-6))])
    # ---- phase cue: the anchor planted, the cap set straight, a salute to the empty seats
    pl = anchor_fx(14.0, -40.0, 90.0)
    A['cue'] = dict(loop=False, frames=[
        (20, Q(g, hide=nw, hF=(4.0, -58.0), hB=(-6.0, -30.0), torso=-2, head=-6, fx=pl)),
        (24, Q(g, hide=nw, hF=(6.0, -52.0), hB=(-6.0, -30.0), torso=-4, head=0, fF=(4.0, 0), fB=(-4.0, 0), fx=pl)),
        (46, Q(g, hide=nw, hF=(6.2, -52.4), hB=(-6.0, -30.0), torso=-4, head=0, fF=(4.0, 0), fB=(-4.0, 0), fx=pl)),
        (30, Q(g, root=(0, 1.8))),
    ])
    # ---- 단추 struck down: she kneels, lifts the tablecloth off her shoulders (it goes over him), rises with the
    # anchor in both hands (berserk)
    kn = Q(g, fF=(8.0, 0.0), fB=(-8.0, 0.4, 70), root=(0, 10.0), torso=20, head=28, hF=(12.0, -22.0), weapon_=80, hB=(4.0, -26.0))
    A['fury'] = dict(loop=False, frames=[
        (24, Q(g, torso=-4, head=-10, root=(0, 1.4))),
        (26, kn),
        (20, Q(kn, hB=(-2.0, -44.0), head=10)),
        (24, Q(kn, hide=BERSERK_HIDE, hB=(10.0, -30.0), head=30)),
        (16, Q(g, hide=BERSERK_HIDE, root=(0, 4.0), torso=18, head=-14, hF=(4.0, -42.0), weapon_=-150, gB=10.0)),
        (16, Q(g, hide=BERSERK_HIDE, root=(0, 3.6), torso=10, head=-22, hF=(4.0, -42.0), weapon_=-150, gB=10.0)),
    ])
    # ---- berserk: the tablecloth gone, the lantern dropped, crouched, the anchor on her shoulder in both hands
    gb = Q(g, hide=BERSERK_HIDE, root=(0, 4.0), torso=18, head=-12, hF=(4.0, -42.0), weapon_=-150, gB=10.0, hB=None,
           fF=(8.0, 0), fB=(-9.0, 0))
    A['idle_b'] = breathe(gb, amp=1.0, arm_keys=())
    A['run_b'] = walk_cycle(Q(gb, fF=None, fB=None, torso=24), step=18, ticks=4, lift=3.6, bob=1.2)
    A['hurt_b'] = hurt_pair(gb)
    A['stagger_b'] = retime(A['stagger'], hide=BERSERK_HIDE)
    A['death_b'] = retime(A['death'], hide=BERSERK_HIDE)
    A['anchor_b'] = retime(A['anchor'], 0.68, 0.8, hide=BERSERK_HIDE)
    A['reel_b'] = retime(A['reel'], 0.5, 0.5, hide=BERSERK_HIDE)
    for d, p in A['reel_b']['frames']:
        pass
    A['spin_b'] = retime(A['spin'], 0.72, 0.72, hide=BERSERK_HIDE)
    A['drag_b'] = retime(A['drag'], 0.8, 0.75, hide=BERSERK_HIDE)
    # ---- berserk leap (W 0.9 / A 0.15 / R 1.0): the anchor raised in both hands, a leap, the anchor down where
    # she lands (unblockable)
    ly = Q(gb, root=(0, 5.0), torso=10, head=-16, hF=(2.0, -52.0), weapon_=-104, gB=12.0)
    air = Q(ly, root=(0, -2.0), fF=(6.0, 7.0, 20), fB=(-6.0, 9.0, 40), torso=4, hF=(0.0, -56.0), weapon_=-118)
    sm = Q(gb, root=(3.0, 6.0), torso=32, head=-6, hF=(16.0, -24.0), weapon_=72, gB=10.0, fF=(12.0, 0), fB=(-8.0, 0.4, 30))
    A['leap'] = dict(loop=False, frames=[
        (18, ly), (18, air), (18, Q(air, hF=(-2.0, -58.0), weapon_=-126)),
        (4, Q(sm, hF=(14.0, -40.0), weapon_=20, torso=20)), (5, sm),
        (30, Q(sm, fx=dust_puff(30.0, 0.0, 1, n=3) + dust_puff(20.0, 0.0, -1, n=2))), (30, Q(gb, root=(1.0, 4.6))),
    ], hit=(3, 5), parts=['weapon'], tips=False)
    return A


def _button():
    F = build_button()
    return F, anims_button(F), {}


def _rota():
    F = build_rota()
    return F, anims_rota(F), dict(range={'anchor': 4.0, 'spin': 2.4, 'leap': 2.0})


# ================================================================== fx_c6
FX_BOX = (-70, -76, 270, 96)


class FxSheet6:
    def __init__(self):
        sk = Skeleton()
        sk.add('root', None, (0, 0), 0)
        self.ch = Character(sk, mats_salt())
        self.skel = sk
        self.tip = None
        self.muzzle = None

    def render(self, pose, box, hide=(), extra=()):
        if 'img' in pose:
            return pose['img']
        return self.ch.render({}, box, extra=tuple(extra))


def fx_net(cx, cy, w, h, k=0, droop=1.0, floor=False):
    """the net: an oval of mesh w x h centred at (cx, cy), three glass floats on its rim (world px)"""
    out = [fxshape('ellipse', 'net', 20, c=(cx, cy), rx=w / 2, ry=h / 2)]
    n = 6
    for j in range(1, n):
        u = j / n
        x = cx - w / 2 + w * u
        hh = h / 2 * math.sqrt(max(0.0, 1 - (2 * u - 1) ** 2))
        out.append(fxshape('capsule', 'rope', 20.2, p0=(x, cy - hh), p1=(x + w * 0.08, cy + hh), r0=0.28, r1=0.28, line=False,
                           flat_shade=1))
    for j in range(1, 3):
        y = cy - h / 2 + h * j / 3
        out.append(fxshape('capsule', 'rope', 20.25, p0=(cx - w / 2 + 1.0, y), p1=(cx + w / 2 - 1.0, y), r0=0.28, r1=0.28,
                           line=False, flat_shade=1))
    for j, u in enumerate((-0.42, 0.06, 0.44)):
        fx_ = cx + w * u
        fy = cy + (h / 2 if floor else h / 2 + 2.0 * droop) - (0.6 if floor else 0)
        out.append(fxshape('ellipse', 'glass', 20.5 + 0.01 * j, c=(fx_ + math.sin(k + j) * 0.8, fy), rx=1.6, ry=1.5))
        out.append(fxshape('ellipse', 'white', 20.6, c=(fx_ + 0.5, fy - 0.5), rx=0.45, ry=0.45, line=False))
    return out


def fx_bolt(k):
    out = [fxshape('poly', 'salt', 30, pts=[(-9.0, -0.8), (5.0, -0.9), (9.0, 0.0), (5.0, 0.9), (-9.0, 0.7)], bevel=0.4)]
    out.append(fxshape('capsule', 'white', 30.2, p0=(-6.0, -0.2), p1=(5.0, -0.3), r0=0.25, r1=0.25, line=False))
    for j in range(3):
        out.append(fxshape('ellipse', 'dust', 29, c=(-11.0 - 3.0 * j - k, 0.4 * ((j + k) % 2)), rx=1.2 - 0.25 * j, ry=0.8 - 0.15 * j,
                           line=False))
    return out


def fx_burst(k):
    r = [4.0, 7.0, 9.0][k]
    out = []
    for j in range(9):
        a = math.pi * 2 * j / 9 + k * 0.3
        x, y = math.cos(a) * r, math.sin(a) * r * 0.8
        out.append(fxshape('poly', 'salt' if j % 2 else 'white', 30, pts=[(x - 1.0, y), (x, y - 1.6 + 0.3 * k), (x + 1.0, y),
                                                                            (x, y + 1.0)], bevel=0.3, line=k < 2))
    return out


def fx_table(ang=0.0, cx=0.0, cy=0.0, dust=0, crack=False):
    """the galley's long mess table (side view, 52 px): rotated ang deg about (cx, cy) = its middle; at ang 0 it
    stands on the floor with its top at y = -16"""
    c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def R(x, y):
        y2 = y + 9.0
        return (cx + x * c - y2 * sn, cy + x * sn + y2 * c - 9.0)
    out = [fxshape('poly', 'wood', 20, pts=[R(-26, -17.5), R(26, -17.5), R(26, -14.0), R(-26, -14.0)], bevel=0.8)]
    out.append(fxshape('poly', 'woodd', 20.1, pts=[R(-24, -14.0), R(24, -14.0), R(24, -12.4), R(-24, -12.4)], bevel=0.4, line=False))
    for x in (-21.0, 19.0):
        out.append(fxshape('poly', 'wood', 19.8, pts=[R(x, -13.0), R(x + 3.0, -13.0), R(x + 2.6, 0.0), R(x + 0.4, 0.0)], bevel=0.5))
    out.append(fxshape('capsule', 'woodd', 19.7, p0=R(-19.0, -6.0), p1=R(20.0, -6.0), r0=0.7, r1=0.7))
    for x in (-14.0, -2.0, 10.0):
        out.append(fxshape('ellipse', 'white', 20.3, c=R(x, -18.6), rx=2.6, ry=0.8))
    if crack:
        out.append(fxshape('capsule', 'dark', 20.4, p0=R(-4.0, -17.0), p1=R(2.0, -14.2), r0=0.35, r1=0.35, line=False))
    for x in (-23.0, 8.0):
        out += [fxshape('poly', 'salt', 20.35, pts=[R(x, -17.6), R(x + 3.0, -18.8), R(x + 5.0, -17.6)], bevel=0.3, line=False)]
    if dust:
        out += dust_puff(-20.0, 0.0, -1, n=3) + dust_puff(20.0, 0.0, 1, n=3)
    return out


def fx_anchor_drop(k):
    """the flung anchor coming down flukes first (the ring up), with a fall smear"""
    out = anchor_fx(0.0, -48.0 + 4.0 * k, 90.0, z=30.0)
    for v in (-7.0, 0.0, 7.0):
        out.append(fxshape('capsule', 'white', 29, p0=(v, -56.0 + 4 * k), p1=(v * 1.2, -72.0 + 4 * k), r0=0.35, r1=0.2, line=False,
                           flat_shade=1))
    return out


def fx_anchor_hit(k):
    out = anchor_fx(0.0, -38.0 - 1.0 * k, 90.0, z=30.0)
    out += dust_puff(-6.0, 0.0, -1, n=3 - k) + dust_puff(6.0, 0.0, 1, n=3 - k)
    return out


def fx_mark(k):
    """the sandpiper's mark on the floor where the knight will land: a salt-white scratch cross"""
    r = 4.0 + 0.6 * k
    return [fxshape('capsule', 'white', 3, p0=(-r, -1.0), p1=(r, 0.4), r0=0.45, r1=0.45, line=False),
            fxshape('capsule', 'white', 3, p0=(-r * 0.7, 0.6), p1=(r * 0.7, -1.4), r0=0.45, r1=0.45, line=False),
            fxshape('ellipse', 'salt', 3.1, c=(0.0, -0.4), rx=1.0, ry=0.6, line=False)]


def fx_ripple(k):
    r = 7.0 + 4.0 * k
    out = []
    for j in range(14):
        a0 = math.pi * 2 * j / 14
        a1 = a0 + math.pi / 14
        out.append(fxshape('capsule', 'glass', 2, p0=(math.cos(a0) * r, math.sin(a0) * r * 0.22 - 0.6),
                           p1=(math.cos(a1) * r, math.sin(a1) * r * 0.22 - 0.6), r0=0.35, r1=0.35, line=False))
    return out


def fx_crack():
    pts = [(-11, 0), (-7, -1.2), (-4, -0.4), (-1, -1.6), (2, -0.6), (5, -1.4), (9, -0.2), (11, 0)]
    out = [fxshape('poly', 'dark', 2, pts=pts + [(9, 0.8), (3, 0.6), (-3, 1.0), (-9, 0.8)], bevel=0.2, line=False)]
    for (x, y, h) in ((-6.0, -1.0, 2.2), (0.0, -1.4, 3.0), (6.0, -1.2, 2.0)):
        out.append(fxshape('poly', 'salt', 2.1, pts=[(x - 1.2, y + 0.6), (x - 0.2, y - h), (x + 1.0, y + 0.6)], bevel=0.3))
    return out


def fx_pile():
    out = [fxshape('ellipse', 'wheat', 2, c=(0.0, -2.0), rx=7.0, ry=2.6)]
    for (x, y) in ((-4.0, -3.4), (-1.0, -4.6), (2.6, -3.8), (5.0, -2.4), (0.6, -2.6)):
        out.append(fxshape('poly', 'salt', 2.2, pts=[(x - 1.1, y + 0.8), (x, y - 1.6), (x + 1.1, y + 0.8)], bevel=0.3))
    out.append(fxshape('ellipse', 'woodd', 2.1, c=(-5.0, -1.4), rx=1.4, ry=0.8, line=False))
    return out


def fx_mantle():
    """her tablecloth laid over him on the floor"""
    out = [fxshape('poly', 'lace', 20, pts=[(-16.0, 0.0), (-13.0, -6.0), (-6.0, -9.0), (4.0, -9.4), (12.0, -6.4), (17.0, 0.0)],
                   bevel=1.4)]
    for j in range(9):
        out.append(fxshape('ellipse', 'white', 20.1, c=(-15.0 + j * 4.0, -0.4), rx=1.0, ry=0.8, line=False))
    out.append(fxshape('capsule', 'bone', 20.05, p0=(-8.0, -7.0), p1=(-4.0, -1.0), r0=0.3, r1=0.3, line=False, flat_shade=1))
    out.append(fxshape('capsule', 'bone', 20.05, p0=(6.0, -8.0), p1=(9.0, -1.0), r0=0.3, r1=0.3, line=False, flat_shade=1))
    return out


def fx_lantern(k):
    out = [fxshape('poly', 'iron', 20, pts=[(-2.4, -6.0), (2.4, -6.0), (1.8, -5.0), (-1.8, -5.0)], bevel=0.3),
           fxshape('ellipse', 'glow', 20.1, c=(0.0, -3.0), rx=2.0, ry=2.3)]
    out = [fxshape('poly', 'iron', 20, pts=[(-3.0, -4.0), (3.4, -4.6), (3.6, -3.4), (-3.0, -2.8)], bevel=0.3),
           fxshape('ellipse', 'glow' if k == 0 else 'teal', 20.1, c=(0.4, -2.0), rx=2.6, ry=1.9),
           fxshape('poly', 'iron', 20.2, pts=[(-3.4, -1.0), (3.8, -1.2), (3.6, 0.0), (-3.2, 0.0)], bevel=0.3)]
    return out


def fx_anims():
    from mobs_c5 import fx_aim
    A = {}
    A['net_fly'] = dict(loop=True, frames=[(4, {'fx': net_bundle(0.0, -12.0, k, 0.9)}) for k in range(4)])
    A['net_land'] = dict(loop=False, frames=[(4, {'fx': fx_net(0.0, -6.0, 40.0, 8.0, 0)}), (4, {'fx': fx_net(0.0, -3.0, 50.0, 5.0, 1)}),
                                             (6, {'fx': fx_net(0.0, -2.0, 52.0, 3.6, 2, floor=True)})])
    A['net_floor'] = dict(loop=True, frames=[(30, {'fx': fx_net(0.0, -2.0, 52.0, 3.6, 2, floor=True)}),
                                             (30, {'fx': fx_net(0.0, -2.0, 52.0, 3.4, 3, floor=True)})])
    A['saltbolt'] = dict(loop=True, frames=[(3, {'fx': fx_bolt(k)}) for k in range(2)])
    A['saltburst'] = dict(loop=False, frames=[(3, {'fx': fx_burst(0)}), (4, {'fx': fx_burst(1)}), (6, {'fx': fx_burst(2)})])
    A['table'] = dict(loop=True, frames=[(60, {'fx': fx_table()})])
    A['table_shake'] = dict(loop=False, frames=[(4, {'fx': fx_table(-4.0, -1.0, -1.0)}), (4, {'fx': fx_table(3.0, 1.0, -0.5)}),
                                                (6, {'fx': fx_table()})])
    A['table_flip'] = dict(loop=False, frames=[(4, {'fx': fx_table(-40.0, 0.0, -14.0)}), (4, {'fx': fx_table(-90.0, 0.0, -24.0)}),
                                               (4, {'fx': fx_table(-140.0, 0.0, -18.0)}), (60, {'fx': fx_table(-180.0, 0.0, -4.4)})])
    A['table_down'] = dict(loop=False, frames=[(6, {'fx': fx_table(-180.0, 0.0, -4.4, dust=1, crack=True)}),
                                               (60, {'fx': fx_table(-180.0, 0.0, -4.4, crack=True)})])
    A['anchor_drop'] = dict(loop=True, frames=[(3, {'fx': fx_anchor_drop(k)}) for k in range(2)])
    A['anchor_hit'] = dict(loop=False, frames=[(4, {'fx': fx_anchor_hit(0)}), (6, {'fx': fx_anchor_hit(1)}), (30, {'fx': fx_anchor_hit(2)})])
    A['mark'] = dict(loop=True, frames=[(8, {'fx': fx_mark(0)}), (8, {'fx': fx_mark(1)})])
    A['ripple'] = dict(loop=True, frames=[(10, {'fx': fx_ripple(k)}) for k in range(3)])
    A['crack'] = dict(loop=True, frames=[(60, {'fx': fx_crack()})])
    A['pile'] = dict(loop=True, frames=[(60, {'fx': fx_pile()})])
    A['mantle'] = dict(loop=True, frames=[(60, {'fx': fx_mantle()})])
    A['lantern'] = dict(loop=True, frames=[(40, {'fx': fx_lantern(0)}), (20, {'fx': fx_lantern(1)})])
    for L in range(40, 181, 20):
        A['aim%d' % L] = dict(loop=True, frames=[(60, {'img': fx_aim(L, FX_BOX)})])
    return A


def _fx():
    return FxSheet6(), fx_anims(), {}

SHEETS = {
    'fx_c6': ('fx', _fx, FX_BOX),
    'mob_saltrat': ('beast', _saltrat, (-30, -24, 56, 30)),
    'mob_sandpiper': ('beast', _sandpiper, (-60, -70, 120, 76)),
    'mob_porter': ('fig', _porter, (-70, -100, 170, 110)),
    'mob_mourner': ('fig', _mourner, (-70, -80, 170, 90)),
    'mob_saltbow': ('fig', _saltbow, (-70, -80, 150, 90)),
    'mob_button': ('fig', _button, (-40, -50, 80, 56)),
    'boss_rota': ('fig', _rota, (-120, -140, 300, 150)),
}
