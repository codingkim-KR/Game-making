# Karden, the black king of the remnant world (B-VER-B01 first encounter / E-PAL-B02 final fight).
# A former holy-sword knight reborn around a replica grail: the hero's own rig and fencing stances
# (humanoid.py / knight_anims.py), 2.45 m tall (~62 px), black / ashen plate in the old kingdom's cut
# (the hero's bell helm and tabard, its ivory and gold faded to grey), a darkened holy sword, pale cold
# cracks of light (never red / orange: those are attack warnings) and a mirror-like core in the chest.
#
# Sheets (build_boss_karden.py):
#   boss_karden   full armour: survival encounter + final phase 1
#   boss_karden2  armour partly broken (final phase 2), collapse / inert body / death (phase 3)
#   boss_karden_core  the exposed mirror core with its three rings (left / up / right)
#   boss_karden_fx    sword-beam floor waves, core pillars, rays, ground pulse (PIL-drawn)
#
# Built on mobs_human's scalable rig copy (Fig / resolve / simulate): pose keys are the same
# (fF / fB foot targets, hF / hB hand targets, weapon_ absolute blade angle, root, torso, head ...).
# Timings follow MJ's data (windup / active / recovery seconds x 60).
import math
from rig import Material, Character, Skeleton, apply
from mobs_human import (Fig, resolve, simulate, legs, arms, attack, T, Q, stance, breathe, walk_cycle,
                        part_points, M, C4, C5)
from mobs_human import floor_weapon as mh_floor_weapon

SX, SY = 1.22, 1.28          # 2.45 m: the hero's 48 px figure scaled to ~62 px


# ------------------------------------------------------------------ materials
def mats_karden():
    return {
        # black / ashen plate: near-black body, cool ash highlights
        'plate': M(['#0e0d12', '#1b1921', '#2a2731', '#3d3945', '#55505e', '#736d7c', '#9a95a3'],
                   cut=[0.14, 0.27, 0.40, 0.54, 0.70, 0.90], spec=0.42, shine=10, rim=0.4, amb=0.18),
        # the old kingdom's ivory / gold trim, faded to grey
        'trim': M(['#24211f', '#3d3934', '#5a554d', '#7c766a', '#9e9787'], cut=C5, spec=0.3, shine=8, amb=0.2),
        # long coat: the hero's ivory tabard gone ashen
        'coat': M(['#18171a', '#29272a', '#3f3c3e', '#5a5655', '#7a7470', '#99918a'],
                  cut=[0.2, 0.38, 0.56, 0.76, 0.95], amb=0.22, rim=0.2),
        'lining': M(['#110a0d', '#1d1015', '#2b161c', '#3a1d24'], cut=C4, amb=0.25),      # dark muted wine
        'cape': M(['#0e0c10', '#19161a', '#262126', '#352e33', '#463d41'], cut=C5, amb=0.2, rim=0.22),
        'leather': M(['#110d0c', '#1f1816', '#302622', '#42352e'], cut=C4),
        'blade': M(['#0f1015', '#1b1d24', '#2b2e38', '#41454f', '#626775', '#9aa1ae'],
                   cut=[0.2, 0.38, 0.55, 0.72, 0.92], spec=0.6, shine=16, rim=0.4, amb=0.2),
        'halo': M(['#2a251e', '#4a4234', '#6d634c', '#948a6c'], cut=C4, spec=0.3, shine=8, amb=0.3),
        'crack': M(['#bfe3f7', '#bfe3f7'], cut=[2]),            # pale cold light, flat
        'glow': M(['#5e8fb8', '#9cc9e8', '#dcf2ff'], cut=[0.35, 0.7], amb=0.5),
        'core': M(['#1a2230', '#33465c', '#5b7894', '#97b6ce', '#d4eaf6', '#ffffff'],
                  cut=[0.22, 0.4, 0.58, 0.76, 0.93], spec=0.9, shine=14, rim=0.5, amb=0.3),
        'cavity': M(['#06050a', '#0d0b12', '#16131c'], cut=[0.4, 0.7], amb=0.3),
        'dark': M(['#07060a', '#07060a'], cut=[2]),
        'eye': M(['#d8effc', '#d8effc'], cut=[2]),
    }


def tatter(x0, x1, y_top, y_lo, n, amp, seed=0, slant=0.0):
    """ragged hem polygon edge from x1 back to x0 (points ordered right -> left along the bottom)"""
    pts = []
    for k in range(n + 1):
        u = k / n
        x = x1 - (x1 - x0) * u
        a = ((k * 7 + seed * 3) % 5) / 4.0
        y = y_lo + slant * u - (amp * a if k % 2 else amp * 0.15 * a)
        pts.append((x, y))
    return pts


# ------------------------------------------------------------------ figure
def build_karden(broken=False):
    """broken=False: full armour (sheet boss_karden). broken=True: final phase 2+ (boss_karden2): the near
    pauldron and the helm's crown are gone, the coat is torn short, the chest crack has split open."""
    cape = [(-2.6, -37.2), (-4.4, -28.4), (-5.6, -19.6), (-6.4, -10.8), (-6.8, -3.0)]
    if broken:
        cape = [(-2.6, -37.2), (-4.2, -29.4), (-5.2, -21.6), (-5.8, -14.2)]
    F = Fig(mats_karden(), sx=SX, sy=SY, cape=cape,
            skirt=[(-2.4, -23.6), (-3.8, -15.4), (-4.6, -7.4), (-5.0, -1.6)])
    A = F.cap; E = F.ell; Pl = F.poly; W = F.W
    cd = 0.10
    # ---- mantle (behind everything): ragged dark cloth, wine lining showing at the edges
    if not broken:
        Pl('cape0', 'lining', 0.4, [(-6.2, -38.0), (-0.8, -38.4), (-1.2, -28.0), (-6.8, -28.0)], bevel=1.4, group='cape', dim=cd)
        Pl('cape0', 'cape', 0.6, [(-5.6, -37.6), (-1.0, -38.0), (-1.4, -28.0), (-6.2, -28.0)], bevel=2.0, group='cape', dim=cd)
        Pl('cape1', 'lining', 0.4, [(-7.4, -28.8), (-1.4, -28.8), (-1.8, -19.2), (-8.2, -19.2)], bevel=1.4, group='cape', dim=cd)
        Pl('cape1', 'cape', 0.6, [(-6.8, -28.8), (-1.6, -28.8), (-2.0, -19.2), (-7.6, -19.2)], bevel=2.0, group='cape', dim=cd)
        Pl('cape2', 'cape', 0.6, [(-8.0, -20.0), (-2.0, -20.0), (-2.2, -10.4), (-8.8, -10.4)], bevel=2.0, group='cape', dim=cd)
        A('cape2', 'lining', 0.7, (-8.4, -19.6), (-8.8, -11.0), 0.55, group='cape', dim=cd, line=False, flat_shade=2)
        hem = tatter(-9.4, -2.2, -11.2, -3.2, 10, 3.4, seed=1, slant=0.6)
        Pl('cape3', 'cape', 0.6, [(-9.2, -11.2), (-2.2, -11.2)] + hem, bevel=2.0, group='cape', dim=cd)
    else:
        Pl('cape0', 'lining', 0.4, [(-6.0, -38.0), (-0.8, -38.4), (-1.2, -29.4), (-6.6, -29.4)], bevel=1.4, group='cape', dim=cd)
        Pl('cape0', 'cape', 0.6, [(-5.4, -37.6), (-1.0, -38.0), (-1.4, -29.4), (-6.0, -29.4)], bevel=2.0, group='cape', dim=cd)
        Pl('cape1', 'cape', 0.6, [(-6.6, -30.0), (-1.6, -30.0), (-1.9, -21.6), (-7.4, -21.6)], bevel=2.0, group='cape', dim=cd)
        hem = tatter(-8.4, -2.0, -22.2, -13.6, 8, 3.6, seed=3, slant=1.2)
        Pl('cape2', 'cape', 0.6, [(-8.0, -22.2), (-2.0, -22.2)] + hem, bevel=2.0, group='cape', dim=cd)
    # ---- broken crown-halo behind the helm (the old holy knight's crown): ring arc with spikes, a gap
    hc, hr = (-2.8, -44.2), 7.0
    arcs = [(-200, -120), (-112, -36), (-28, 20)] if not broken else [(-200, -132), (-104, -58)]
    for a0, a1 in arcs:
        n = max(2, int((a1 - a0) / 26))
        for k in range(n):
            t0 = math.radians(a0 + (a1 - a0) * k / n); t1 = math.radians(a0 + (a1 - a0) * (k + 1) / n)
            A('head', 'halo', 31.5, (hc[0] + hr * math.cos(t0), hc[1] + hr * math.sin(t0)),
              (hc[0] + hr * math.cos(t1), hc[1] + hr * math.sin(t1)), 0.5, group='halo', line=False)
        for k in range(n + 1):
            t = math.radians(a0 + (a1 - a0) * k / n)
            L = 3.4 if k % 2 == 0 else 2.0
            bx, by = hc[0] + hr * math.cos(t), hc[1] + hr * math.sin(t)
            tx, ty = hc[0] + (hr + L) * math.cos(t), hc[1] + (hr + L) * math.sin(t)
            nx, ny = -math.sin(t) * 0.7, math.cos(t) * 0.7
            Pl('head', 'halo', 31.4, [(bx + nx, by + ny), (tx, ty), (bx - nx, by - ny)], bevel=0.4, group='halo', line=False)
    # ---- back coat panel (the long asymmetric skirt), lining showing at the hem
    Pl('skirt0', 'coat', 9, [(-6.0, -24.2), (0.4, -24.2), (0.0, -15.0), (-7.4, -15.0)], bevel=2.0, group='skirt', dim=0.08)
    Pl('skirt1', 'coat', 9, [(-7.6, -15.8), (0.0, -15.8), (-0.2, -7.0), (-8.4, -7.0)], bevel=2.0, group='skirt', dim=0.08)
    if not broken:
        Pl('skirt2', 'lining', 8.8, [(-8.8, -7.6), (-0.2, -7.6)] + tatter(-9.2, -0.2, -7.6, -0.6, 9, 2.6, seed=2),
           bevel=1.6, group='skirt', dim=0.08)
        Pl('skirt2', 'coat', 9, [(-8.6, -7.6), (-0.4, -7.6)] + tatter(-8.8, -0.4, -7.6, -1.4, 9, 2.8, seed=2),
           bevel=2.0, group='skirt', dim=0.08)
    else:
        Pl('skirt1', 'lining', 8.8, [(-8.6, -8.0), (-0.2, -8.0)] + tatter(-8.8, -0.2, -8.0, -4.4, 7, 2.6, seed=5),
           bevel=1.6, group='skirt', dim=0.08)
    # ---- legs (black plate), far arm
    legs(F, 'plate', 'plate', 'plate', greave='plate', knee='plate', rth=(2.8, 2.3), rsh=(2.3, 2.0), big_boot=1.05)
    for side, z, dim in (('B', 10.7, 0.24), ('F', 24.7, 0.0)):
        kx = 1.2 if side == 'F' else -1.3
        E('shin' + side, 'trim', z, (kx + 1.4, -12.2), 0.7, 0.7, dim=dim, line=False)
    arms(F, 'plate', 'plate', 'plate', near=False, rup=(2.2, 2.0), rfo=(2.0, 1.8))
    E('armB', 'plate', 8.6, (-2.4, -34.8), 3.8, 3.2, dim=0.24)
    # ---- torso: the old kingdom's breastplate (the hero's cut), central ridge, trim, the chest crack
    Pl('torso', 'plate', 19, [(-5.0, -37.6), (2.4, -38.0), (5.2, -35.0), (5.8, -30.0), (4.4, -24.6),
                              (-4.2, -24.6), (-5.4, -29.0), (-5.8, -34.0)], bevel=3.0, group='chestplate')
    A('torso', 'trim', 19.4, (2.6, -36.4), (3.2, -26.6), 0.42, line=False, flat_shade=2, group='chestplate')
    A('torso', 'trim', 19.4, (-4.4, -25.4), (4.2, -25.4), 0.45, line=False, flat_shade=1, group='chestplate')
    if not broken:
        for p0, p1 in (((3.6, -33.6), (2.6, -31.4)), ((2.6, -31.4), (3.8, -29.4)), ((3.8, -29.4), (3.0, -27.6))):
            A('torso', 'crack', 19.8, p0, p1, 0.32, line=False, group='chestplate')
    else:
        # the crack has split: a narrow dark seam with the mirror's light inside
        Pl('torso', 'cavity', 19.6, [(2.2, -34.2), (4.4, -33.8), (4.6, -30.6), (4.0, -27.4), (2.6, -27.6), (3.2, -30.8)],
           bevel=0.6, line=False, group='chestplate')
        E('torso', 'glow', 19.8, (3.7, -30.8), 0.9, 2.0, line=False, group='chestplate')
        for p0, p1 in (((2.4, -34.2), (0.6, -36.2)), ((4.2, -27.6), (5.0, -25.8)), ((2.8, -29.4), (0.8, -28.2))):
            A('torso', 'crack', 19.8, p0, p1, 0.3, line=False, group='chestplate')
    # the open chest (phase 3 body): breastplate halves pried apart around a dark cavity (core drawn apart)
    Pl('torso', 'plate', 19, [(-5.0, -37.6), (1.0, -38.0), (1.6, -33.0), (0.8, -27.0), (-4.2, -24.6),
                              (-5.4, -29.0), (-5.8, -34.0)], bevel=2.6, group='chestopen')
    Pl('torso', 'cavity', 18.8, [(0.0, -36.0), (5.0, -35.4), (5.4, -29.4), (4.2, -25.0), (0.0, -25.4)], bevel=1.0,
       group='chestopen', line=False)
    Pl('torso', 'plate', 19.2, [(4.6, -36.4), (6.6, -35.0), (7.2, -30.2), (6.2, -26.0), (4.8, -26.6), (5.6, -31.0)],
       bevel=1.4, group='chestopen')
    for p0, p1 in (((1.4, -33.4), (-0.6, -35.0)), ((1.0, -28.6), (-1.0, -27.0)), ((5.8, -31.0), (6.6, -28.0))):
        A('torso', 'crack', 19.6, p0, p1, 0.3, line=False, group='chestopen')
    # ---- pelvis: faulds and a sword belt
    Pl('pelvis', 'plate', 18.5, [(-4.8, -25.0), (4.6, -25.0), (5.4, -19.4), (-5.2, -19.4)], bevel=1.6)
    Pl('pelvis', 'leather', 21, [(-5.0, -25.6), (5.0, -25.6), (5.2, -23.4), (-5.1, -23.4)], bevel=1.0)
    E('pelvis', 'trim', 21.4, (3.6, -24.5), 1.1, 1.0, line=False)
    # ---- front coat panel (long tabard, the hero's cut gone ashen), ragged hem with the wine lining
    if not broken:
        Pl('tabard', 'lining', 26.8, [(-2.4, -23.4), (5.6, -23.4), (7.6, -12.0)] + tatter(-3.4, 7.8, -12.0, -5.6, 9, 2.6, seed=4, slant=-1.2),
           bevel=1.6)
        Pl('tabard', 'coat', 27, [(-2.2, -23.4), (5.2, -23.4), (7.2, -12.0)] + tatter(-3.2, 7.4, -12.0, -6.6, 9, 2.8, seed=4, slant=-1.0),
           bevel=2.4)
        A('tabard', 'trim', 27.3, (2.0, -22.0), (2.5, -10.8), 0.42, line=False, flat_shade=1)
        A('tabard', 'trim', 27.3, (0.0, -18.4), (4.6, -18.4), 0.42, line=False, flat_shade=1)
        A('tabard', 'trim', 27.2, (-2.6, -8.6), (7.0, -9.4), 0.3, line=False, flat_shade=0)
    else:
        Pl('tabard', 'lining', 26.8, [(-1.8, -23.4), (5.0, -23.4), (6.0, -17.0)] + tatter(-2.4, 6.2, -17.0, -12.4, 6, 3.0, seed=6, slant=-1.4),
           bevel=1.6)
        Pl('tabard', 'coat', 27, [(-1.6, -23.4), (4.6, -23.4), (5.6, -17.0)] + tatter(-2.2, 5.8, -17.0, -13.4, 6, 3.2, seed=6, slant=-1.0),
           bevel=2.2)
        A('tabard', 'trim', 27.3, (1.8, -22.0), (2.0, -16.0), 0.42, line=False, flat_shade=1)
    # ---- gorget, head: the old kingdom's bell helm (the hero's T slit), cracked, a cold glint inside
    A('head', 'plate', 29, (0.2, -38.6), (0.4, -36.0), 2.7)
    helm = [(-3.2, -48.2), (2.4, -48.5), (3.8, -46.8), (4.2, -42.0), (5.9, -38.8), (5.5, -37.8), (-5.2, -37.8),
            (-5.5, -38.8), (-4.0, -42.0), (-4.0, -46.8)]
    if broken:     # the crown of the helm split off at the back
        helm = [(-1.2, -47.2), (2.4, -48.5), (3.8, -46.8), (4.2, -42.0), (5.9, -38.8), (5.5, -37.8), (-5.2, -37.8),
                (-5.5, -38.8), (-4.0, -42.0), (-4.0, -44.6), (-2.6, -45.2)]
    Pl('head', 'plate', 33, helm, bevel=3.2)
    A('head', 'trim', 33.4, (-5.0, -38.5), (5.2, -38.5), 0.55, flat_shade=1, line=False)
    A('head', 'dark', 33.6, (1.0, -43.6), (4.6, -43.6), 0.62, line=False)
    A('head', 'dark', 33.6, (2.9, -43.4), (2.9, -39.8), 0.56, line=False)
    E('head', 'eye', 33.8, (3.8, -43.6), 0.5, 0.42, line=False)
    if not broken:
        for p0, p1 in (((-1.6, -48.0), (-0.4, -46.0)), ((-0.4, -46.0), (-1.2, -44.2))):
            A('head', 'crack', 33.7, p0, p1, 0.3, line=False)
    else:
        for p0, p1 in (((-2.6, -45.2), (-0.6, -45.6)), ((-0.6, -45.6), (0.4, -43.6)), ((0.4, -43.6), (-0.4, -41.6))):
            A('head', 'crack', 33.7, p0, p1, 0.32, line=False)
        E('head', 'glow', 33.5, (-1.6, -46.0), 0.9, 0.6, line=False)
    # ---- near arm: layered pauldron (lost in the broken phase), rerebrace, couter, gauntlet
    arms(F, 'plate', 'plate', 'plate', far=False, rup=(2.2, 2.0), rfo=(2.0, 1.8))
    A('foreF', 'trim', 40.4, (1.95, -22.4), (2.05, -21.6), 2.05, flat_shade=1, line=False)
    if not broken:
        E('armF', 'plate', 41, (0.8, -34.8), 4.6, 3.6, bevel=2)
        E('armF', 'plate', 40.8, (1.2, -31.6), 3.6, 2.2)
        A('armF', 'trim', 41.3, (-3.2, -36.6), (4.0, -35.8), 0.5, flat_shade=1, line=False)
        A('armF', 'trim', 40.9, (-1.6, -29.8), (4.2, -29.6), 0.36, flat_shade=1, line=False)
        A('armF', 'crack', 41.4, (1.6, -37.6), (2.6, -35.4), 0.28, line=False)
    else:
        E('armF', 'plate', 40.8, (1.2, -33.0), 3.0, 2.4)
        A('armF', 'leather', 40.9, (-0.4, -35.4), (2.6, -31.2), 0.4, line=False)
    # ---- the darkened holy sword: the hero's straight-sword proportions, a cold crack along the fuller
    A('weapon', 'leather', 41.5, W(-3.2, 0), W(3.0, 0), 0.95, raw=True, group='weapon', line=False)
    E('weapon', 'trim', 41.6, W(-3.9, 0), 1.25, 1.25, raw=True, group='weapon')
    A('weapon', 'trim', 42.4, W(3.6, -4.6), W(3.6, 4.6), 0.85, raw=True, group='weapon')
    E('weapon', 'trim', 42.5, W(3.6, 0), 1.1, 1.1, raw=True, group='weapon', line=False)
    Pl('weapon', 'blade', 42.2, [W(4.0, -1.6), W(28.6, -1.3), W(32.6, 0), W(28.6, 1.3), W(4.0, 1.6)], raw=True,
       bevel=1.4, group='weapon')
    A('weapon', 'blade', 42.3, W(5.6, 0), W(25.0, 0), 0.3, raw=True, group='weapon', line=False, flat_shade=0)
    for x0, x1, dy in ((9.0, 13.0, 0.3), (13.0, 15.6, -0.4), (18.0, 22.0, 0.2)):
        A('weapon', 'crack', 42.35, W(x0, dy), W(x1, -dy), 0.28, raw=True, group='weapon', line=False)
    F.tip = ('weapon', W(32.6, 0), W(4.0, 0))
    if broken:
        mh_floor_weapon(F, x0=12.0)          # the dropped sword before the kneeling body (phase 3)
    F.broken = broken
    F.default_hide = ('chestopen',)
    return F


# ================================================================== animations
# Pose space: raw px, feet at (0, 0), facing +x. Karden's near shoulder sits near (1.2, -43.5); arm reach
# ~17 px; the blade tip is ~33 px from the near hand.  Guard = the hero's long-sword guard, scaled.
def guard():
    return stance(8.0, -8.0, 1.4, torso=3, head=-2, hF=(14.0, -33.0), weapon_=-30, hB=(4.0, -28.0))


def kneel_pose(g, **kw):
    """down on the far knee (sword planted or held), pelvis ~12 px lower"""
    return Q(g, **dict(dict(fF=(9.0, 0.0), fB=(-10.5, 0.4, 72), root=(0, 10.2), torso=14, head=12, gB=None), **kw))


def common(F, g, A, broken=False):
    """idle / walk / hurt / stagger / death shared by both armour sheets"""
    A['idle'] = breathe(g, amp=0.7, ticks=(16, 14, 16, 14))
    wb = Q(g, fF=None, fB=None, hF=(13.0, -31.0), weapon_=-22, torso=5)
    A['walk'] = walk_cycle(wb, step=15, ticks=8, lift=2.6, bob=0.8, arm=lambda i, ph: dict(
        hF=(13.0 + 0.7 * math.cos(math.pi * i / 4), -31.0 + 0.5 * abs(math.sin(math.pi * i / 4)))))
    # hurt: heavy armour, a small shudder (14 ticks)
    r = g['root']
    A['hurt'] = dict(loop=False, frames=[
        (4, Q(g, torso=g['torso'] - 8, head=g['head'] - 8, root=(r[0] - 1.4, r[1] + 0.3), hF=(12.6, -32.0))),
        (10, Q(g, torso=g['torso'] - 4, head=g['head'] - 4, root=(r[0] - 0.7, r[1] + 0.5), hF=(13.2, -32.4)))],
        vel=(-0.6, 0))
    # stagger (posture broken): reels, drops to the far knee, the sword's point planted, held (~130 t)
    kn = kneel_pose(g, hF=(14.0, -22.0), weapon_=72, hB=(6.0, -18.0), torso=18, head=16)
    A['stagger'] = dict(loop=False, frames=[
        (7, Q(g, torso=-14, head=-14, root=(-3, 0.8), fF=(11, 2.5, -10), hF=(6.0, -36.0), weapon_=-80, hB=(-2.0, -30.0), gB=None)),
        (12, Q(g, torso=16, head=8, root=(1, 6.0), fF=(9, 0), fB=(-9, 0.8, 30), hF=(14.0, -24.0), weapon_=50, hB=(4.0, -22.0), gB=None)),
        (50, kn),
        (61, Q(kn, torso=20, head=20, root=(0, 10.6), hB=(6.0, -17.4)))])
    # death (sheet 1 only as a fallback): to the knee, then forward onto the sword
    A['death'] = dict(loop=False, frames=[
        (10, Q(g, torso=-16, head=-18, root=(-2, 0.8), hF=(8.0, -34.0), weapon_=-70, gB=None, hB=(0.0, -32.0))),
        (14, kn),
        (16, Q(kn, torso=40, head=26, root=(0, 11.0), hF=(18.0, -10.0), weapon_=12, hB=(10.0, -12.0))),
        (60, Q(kn, torso=46, head=30, root=(0, 11.4), hF=(19.0, -8.0), weapon_=8, hB=(11.0, -10.0)))])


def duel_attacks(g, A):
    """final A01 / A02 (both armour sheets; on sheet 2 the far hand stays on the grip)"""
    # ---- final A01 무너진 영웅의 첫 획 (W54, two cuts 12 apart, R39): the hero's basic high guard, one breath late
    f0 = Q(g, hF=(8.0, -45.0), weapon_=-62, torso=-2, head=-4, fF=(9.0, 0), fB=(-9.0, 0), root=(-0.5, 1.6))
    f1 = Q(f0, hF=(7.2, -46.0), weapon_=-66, root=(-0.8, 1.9))
    fa = Q(g, hF=(17.0, -35.0), weapon_=-8, torso=12, head=-6, fF=(13.0, 0), fB=(-9.0, 0.4, 18), root=(2.4, 2.6))
    fb = Q(fa, hF=(15.0, -28.0), weapon_=26, torso=16, root=(3.0, 3.0))
    fg = Q(fb, hF=(9.0, -29.0), weapon_=150, torso=8, head=-4, root=(3.0, 2.8))
    fc = Q(fa, hF=(17.5, -36.0), weapon_=-18, torso=14, root=(4.0, 2.8), fF=(15.0, 0))
    fd = Q(fc, hF=(14.0, -43.0), weapon_=-62, torso=6, root=(4.0, 2.2))
    fr = Q(fd, hF=(12.0, -41.0), weapon_=-70, torso=6, head=-2, root=(3.0, 2.0), fF=(13.0, 0), fB=(-10.0, 0))
    a = attack(54, 48, 39, [(24, f0), (30, f1)], [(4, fa), (5, fb), (30, fg), (4, fc), (5, fd)], [(20, fr), (19, g)])
    a['hits'] = [(2, 4), (5, 7)]
    A['first'] = a
    # ---- final A02 돌아갈 수 없는 전진 (W72, dash 8 + chop 9, R78): sword high back, a sprint, a vertical cut
    v0 = Q(g, hF=(2.0, -46.0), weapon_=-122, torso=10, head=-4, fF=(10.0, 0), fB=(-12.0, 0.4, 20), root=(-1.0, 3.6))
    v1 = Q(v0, root=(-1.5, 4.2), head=-6)
    va = Q(g, hF=(6.0, -50.0), weapon_=-112, torso=24, head=-10, fF=(16.0, 1.5, -10), fB=(-16.0, 2.0, 40), root=(3.0, 3.4))
    vb = Q(g, hF=(21.0, -24.0), weapon_=40, torso=30, head=6, fF=(17.0, 0), fB=(-14.0, 0.5, 30), root=(5.0, 6.0))
    vr = Q(vb, hF=(20.0, -20.0), weapon_=50, root=(5.0, 6.4), head=8)
    a = attack(72, 17, 78, [(24, v0), (48, v1)], [(8, va), (9, vb)], [(46, vr), (32, Q(g, torso=8, root=(2.0, 2.0)))])
    a['hits'] = [(2, 3), (3, 4)]
    A['advance'] = a


def anims_karden(F):
    """sheet boss_karden: survival encounter (A01-A04 + story anims) and final phase 1 (first / advance)"""
    g = guard()
    A = {}
    common(F, g, A)
    # ---- survival A01 낯익은 서약베기 (W60 A9 R60): the hero's own oath cut, a long horizontal arc
    o0 = Q(g, hF=(-1.0, -31.0), weapon_=164, torso=-8, head=-4, fF=(10.0, 0), fB=(-9.5, 0), root=(-1.0, 2.0), hB=(-3.0, -29.0))
    o1 = Q(o0, hF=(-3.5, -32.0), weapon_=172, torso=-12, root=(-2.0, 2.6))
    o2 = Q(o1, root=(-2.3, 2.9), head=-6)
    oa = Q(g, hF=(17.0, -35.0), weapon_=-6, torso=14, head=-6, fF=(14.0, 0), fB=(-9.0, 0.4, 20), root=(3.0, 3.0), hB=(2.0, -30.0))
    ob = Q(oa, hF=(15.0, -31.0), weapon_=16, torso=18, root=(3.5, 3.4))
    orr = Q(ob, hF=(11.0, -27.0), weapon_=58, torso=18, head=0, root=(3.5, 3.6))
    A['oath'] = attack(60, 9, 60, [(20, o0), (26, o1), (14, o2)], [(4, oa), (5, ob)],
                       [(34, orr), (26, Q(g, torso=8, root=(1.5, 2.0)))])
    # ---- survival A02 한걸음 단죄 (W72 A9 R72): the point drops to the floor, then one straight step-dash
    s0 = Q(g, hF=(12.0, -24.0), weapon_=34, torso=10, head=0, fF=(10.0, 0), fB=(-10.0, 0), root=(-1.0, 3.0))
    s1 = Q(s0, hF=(11.0, -22.0), weapon_=36, torso=14, root=(-2.0, 4.2), fF=(11.0, 0), fB=(-12.5, 0.3, 22))
    s2 = Q(s1, root=(-2.4, 4.6), head=2)
    sa = Q(g, hF=(21.0, -31.0), weapon_=-4, torso=24, head=-8, fF=(17.0, 0), fB=(-15.0, 0.6, 34), root=(4.0, 4.2), hB=(-4.0, -31.0))
    sb = Q(sa, hF=(18.0, -40.0), weapon_=-46, torso=12, root=(4.0, 2.8))
    sr = Q(sb, hF=(12.0, -44.0), weapon_=-80, torso=4, head=-2, root=(3.0, 2.0), fF=(13.0, 0), fB=(-11.0, 0))
    A['step'] = attack(72, 9, 72, [(20, s0), (30, s1), (22, s2)], [(4, sa), (5, sb)],
                       [(40, sr), (32, Q(g, torso=6, root=(1.0, 1.8)))], kind='thrust')
    # ---- survival A03 공명 꺾기 (W84, two strikes 39 apart, R66): salute, reverse grip, point into the floor twice
    k0 = Q(g, hF=(7.0, -40.0), weapon_=-90, torso=0, head=4, fF=(8.0, 0), fB=(-8.0, 0), root=(0, 1.0), hB=(2.0, -30.0))
    k1 = Q(g, hF=(9.0, -40.0), hB=(8.0, -41.5), weapon_=90, torso=2, head=6, fF=(9.0, 0), fB=(-9.0, 0), root=(0, 1.2))
    k2 = Q(k1, hF=(9.0, -46.0), hB=(8.0, -47.5), root=(0, 0.6), head=2, torso=-2)
    ka = Q(k1, hF=(12.0, -26.0), hB=(11.0, -27.5), weapon_=88, torso=20, head=14, root=(1.0, 5.6), fF=(11.0, 0), fB=(-10.0, 0.4, 30))
    kp = Q(ka, hF=(12.0, -37.0), hB=(11.0, -38.5), weapon_=90, torso=8, head=8, root=(1.0, 3.0))
    kr = Q(ka, head=16, root=(1.0, 6.0))
    A['break'] = attack(84, 48, 66, [(24, k0), (30, k1), (30, k2)], [(9, ka), (30, kp), (9, ka)],
                        [(36, kr), (30, Q(g, torso=6, root=(0.5, 1.8)))], tips=False)
    A['break']['hits'] = [(3, 4), (5, 6)]
    A['break']['box'] = False
    # ---- survival A04 멈춘 처형 (W108 A9 R90): two-handed, overhead, held; one wide chop into the floor
    e0 = Q(g, hF=(6.0, -48.0), hB=(4.0, -47.0), weapon_=-100, torso=-4, head=-6, fF=(10.0, 0), fB=(-10.0, 0), root=(-1.0, 1.6))
    e1 = Q(e0, hF=(2.0, -56.0), hB=(0.0, -55.0), weapon_=-128, torso=-10, head=-8, root=(-2.0, 1.2))
    e2 = Q(e1, root=(-2.2, 1.5), head=-10, hF=(2.2, -55.6), hB=(0.2, -54.6))
    ea = Q(g, hF=(19.0, -38.0), hB=(17.0, -39.0), weapon_=-10, torso=22, head=-2, fF=(16.0, 0), fB=(-12.0, 0.4, 30), root=(4.0, 4.0))
    eb = Q(ea, hF=(21.0, -18.0), hB=(19.0, -19.0), weapon_=28, torso=36, head=10, root=(5.0, 7.0))
    er = Q(eb, root=(5.0, 7.4), head=12)
    A['execute'] = attack(108, 9, 90, [(30, e0), (40, e1), (38, e2)], [(4, ea), (5, eb)],
                          [(50, er), (40, Q(g, torso=8, root=(2.0, 2.0)))])
    duel_attacks(g, A)
    # ---- story / cue animations
    # cue (15 s): the kingdom salute, sword upright before the face; the mirrors answer
    u0 = Q(g, hF=(6.0, -36.0), weapon_=-80, torso=2, head=4, hB=(1.0, -29.0))
    u1 = Q(u0, hF=(5.6, -41.0), weapon_=-90, head=8, root=(0, 1.0))
    A['salute'] = dict(loop=False, frames=[(12, u0), (16, u1), (40, Q(u1, head=10, root=(0, 1.2))), (12, u0), (10, g)])
    # cue (30 s) / armour reaction: the far hand goes to the chest crack, the head turns away
    c0 = Q(g, hB=(5.0, -36.0), torso=-6, head=-12, root=(-1.0, 1.6), hF=(12.0, -30.0), weapon_=10)
    c1 = Q(c0, hB=(5.4, -35.4), head=18, torso=4, root=(-1.4, 2.4))
    A['chest'] = dict(loop=False, frames=[(8, c0), (40, c1), (12, Q(c1, head=10)), (12, g)])
    # armour broken (survival end 'armor'): recoils, a plate falls, clutches the chest, still standing
    b0 = Q(g, torso=-18, head=-16, root=(-3.0, 1.0), fF=(11.0, 2.0, -10), hF=(6.0, -38.0), weapon_=-70, hB=(-1.0, -34.0))
    b1 = Q(g, torso=12, head=14, root=(-1.0, 5.0), fF=(9.0, 0), fB=(-10.0, 0.6, 30), hF=(14.0, -22.0), weapon_=62, hB=(5.0, -36.0))
    A['armor_break'] = dict(loop=False, frames=[(8, b0), (16, b1), (60, Q(b1, head=18, root=(-1.0, 5.4)))])
    # finisher: over the fallen hero, the sword raised for the last cut, held (loop)
    h0 = Q(e1, fF=(9.0, 0), fB=(-9.0, 0), root=(-1.0, 1.0), torso=-6, head=4)
    A['finisher_hold'] = dict(loop=True, frames=[(26, h0), (26, Q(h0, root=(-1.0, 1.3), hF=(2.2, -55.6), hB=(0.2, -54.6)))])
    # pause: the two holy swords resonate; he stops mid-cut, the blade trembling (non-loop, last frame held)
    p0 = Q(h0, hF=(4.0, -53.0), hB=(2.0, -52.0), weapon_=-116, head=10, torso=-2)
    p1 = Q(p0, hF=(4.3, -52.6), weapon_=-113, head=12)
    A['pause'] = dict(loop=False, frames=[(6, p0), (5, p1), (5, p0), (5, p1), (5, p0), (40, Q(p1, head=14))])
    # look_away: lowers the sword, turns the helm aside (non-loop, held)
    l0 = Q(g, hF=(10.0, -26.0), weapon_=60, torso=0, head=10, hB=(2.0, -28.0), root=(0, 1.0))
    l1 = Q(l0, head=-24, torso=-6, root=(-0.5, 0.8))
    A['look_away'] = dict(loop=False, frames=[(16, l0), (20, l1), (60, Q(l1, head=-26))])
    # leave: a crouch and a long leap away (the story / sim moves him; last frame = airborne, held)
    j0 = Q(g, hF=(10.0, -24.0), weapon_=60, torso=16, head=4, root=(0, 6.0), fF=(9.0, 0), fB=(-9.0, 0))
    j1 = Q(g, fF=None, fB=None, legF=-30, shinF=40, footF=10, legB=20, shinB=30, footB=30, hF=(8.0, -26.0), weapon_=70,
           torso=8, head=0, root=(0, -2.0), noclamp=True)
    A['leave'] = dict(loop=False, frames=[(10, j0), (8, j1), (60, Q(j1, legF=-40, shinF=60, legB=10, shinB=50))])
    return A


def anims_karden2(F):
    """sheet boss_karden2: final phase 2 (armour partly broken, the kingdom two-hand grip: A01 A02 A03 A04)
    and phase 3 (collapse, the inert kneeling body with the chest open, death)"""
    g = stance(8.5, -8.0, 1.6, torso=4, head=-2, hF=(13.5, -35.0), weapon_=-42, gB=-3.0)
    A = {}
    common(F, g, A)
    # phase-2 transition: recoil as the plates fall, the kingdom salute, then both hands close on the grip
    A['regrip'] = dict(loop=False, frames=[
        (14, Q(g, torso=-14, head=-12, gB=None, hB=(2.0, -34.0), hF=(8.0, -38.0), weapon_=-80, root=(-2.0, 1.2))),
        (34, Q(g, gB=None, hB=(1.0, -30.0), hF=(6.0, -40.0), weapon_=-90, torso=0, head=6, root=(0, 1.0))),
        (30, Q(g, root=(0, 2.0), head=4, hF=(12.0, -37.0), weapon_=-56)),
        (20, g)])
    duel_attacks(g, A)
    # A03 성핵의 네 박 (W90 = 4 beats of 22, A9, R78): the blade counts four beats, then one diagonal cut
    b0 = Q(g, hF=(7.0, -40.0), weapon_=-90, head=4, torso=0, root=(0, 1.0))
    b1 = Q(b0, hF=(9.0, -39.0), weapon_=-72, head=6)
    b2 = Q(b0, hF=(11.0, -38.0), weapon_=-54, head=8)
    b3 = Q(g, hF=(4.0, -50.0), weapon_=-132, torso=-6, head=-4, root=(-1.0, 1.4))
    ba = Q(g, hF=(19.0, -34.0), weapon_=24, torso=18, head=-2, fF=(14.0, 0), fB=(-10.0, 0.4, 24), root=(3.0, 3.4))
    bb = Q(ba, hF=(18.0, -25.0), weapon_=48, torso=24, root=(3.5, 4.4))
    A['beats'] = attack(90, 9, 78, [(22, b0), (22, b1), (22, b2), (24, b3)], [(4, ba), (5, bb)],
                        [(46, Q(bb, head=4, root=(3.5, 4.6))), (32, Q(g, torso=8, root=(1.5, 2.2)))], tips=False)
    A['beats']['box'] = False
    # A04 수복하지 못한 검례 (W66, three hits, the last one delayed, R96): sword to the chest, the helm drops
    q0 = Q(g, gB=None, hB=(2.0, -30.0), hF=(7.0, -38.0), weapon_=-90, head=10, torso=2)
    q1 = Q(q0, head=16, root=(0, 1.4))
    h1 = Q(g, hF=(21.0, -34.0), weapon_=-4, torso=18, head=-6, fF=(14.0, 0), fB=(-10.0, 0.4, 24), root=(3.4, 3.2))
    k1 = Q(g, hF=(11.0, -38.0), weapon_=-40, torso=6, root=(2.0, 2.0), fF=(12.0, 0))
    h2 = Q(g, hF=(18.0, -33.0), weapon_=8, torso=14, root=(3.5, 3.0), fF=(15.0, 0), fB=(-9.0, 0.4, 18))
    dl = Q(g, hF=(5.0, -52.0), weapon_=-112, torso=-6, head=-6, root=(2.5, 1.6), fF=(13.0, 0))
    h3 = Q(g, hF=(20.0, -22.0), weapon_=38, torso=30, head=8, root=(4.5, 6.0), fF=(16.0, 0), fB=(-12.0, 0.5, 30))
    a = attack(66, 74, 96, [(30, q0), (36, q1)], [(5, h1), (22, k1), (5, h2), (36, dl), (6, h3)],
               [(60, Q(h3, head=10, root=(4.5, 6.4))), (36, Q(g, torso=8, root=(2.0, 2.2)))])
    a['hits'] = [(2, 3), (4, 5), (6, 7)]
    A['salute3'] = a
    # phase 3: the body gives out. Both knees, the sword falls before him, the breastplate splits open
    kn = kneel_pose(g, hF=(14.0, -14.0), hB=(6.0, -16.0), torso=22, head=26, hide=('weapon', 'chestplate'),
                    show=('chestopen',), floorw=True)
    A['collapse'] = dict(loop=False, frames=[
        (8, Q(g, torso=-16, head=-18, root=(-2.0, 1.0), gB=None, hB=(0.0, -34.0), hF=(8.0, -36.0), weapon_=-70)),
        (12, kneel_pose(g, hF=(16.0, -18.0), weapon_=40, hB=(4.0, -20.0), torso=18, head=20)),
        (50, kn)])
    A['inert'] = dict(loop=True, frames=[(40, kn), (40, Q(kn, root=(0, 10.5), head=28, torso=23))])
    # death (core destroyed): the head lifts, the near hand reaches out to someone, then the old kingdom's
    # salute, a fist to the open chest; held. No words.
    d0 = Q(kn, head=4, torso=12)
    d1 = Q(d0, hF=(23.0, -30.0), armF=None, head=-6, torso=10)
    d2 = Q(d0, hF=(6.0, -27.0), head=4, torso=8)
    d3 = Q(d2, head=22, torso=26, hF=(7.0, -24.0), root=(0, 10.6))
    A['death'] = dict(loop=False, frames=[(18, d0), (30, d1), (14, Q(d1, hF=(20.0, -28.0))), (40, d2), (70, d3)])
    return A


# ================================================================== the exposed mirror core (PIL)
# Drawn pixel by pixel: a small round mirror (the replica grail's heart) with a horizon line like a
# mirror's reflection, pale cold cracks, and three ring arcs around it (left / up / right) that light up
# before each ring attack. Anchor = the core's centre.
def _hex(c, a=255):
    c = c.lstrip('#')
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), a)


CORE_HI = ['#2a3950', '#3f5672', '#5f7f9e', '#93b4cc', '#cfe6f4']    # upper half (reflected sky)
CORE_LO = ['#111722', '#1c2636', '#2b3a50', '#45607c', '#7898b2']    # lower half
COLD = ['#2b3f5a', '#5e8fb8', '#9cc9e8', '#dcf2ff', '#ffffff']


def _core_img(size=64, r=7.0, glow=0.0, ring_lit=None, ring_amt=0.0, spin=0.0, crack=1.0, spec=1.0, shards=0.0,
              gone=False):
    from PIL import Image
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    px = im.load()
    c = size / 2.0

    def put(x, y, col):
        if 0 <= x < size and 0 <= y < size:
            px[x, y] = col
    # glow halo (soft, cold)
    if glow > 0:
        for y in range(size):
            for x in range(size):
                d = math.hypot(x + 0.5 - c, y + 0.5 - c)
                if r < d < r + 6 * glow + 2:
                    a = int(150 * glow * (1 - (d - r) / (6 * glow + 2)))
                    if a > 10:
                        put(x, y, _hex(COLD[2], a))
    # rings: three arcs, radius 12..14
    for k, (ang0, name) in enumerate(((180, 'l'), (270, 'u'), (0, 'r'))):
        lit = ring_amt if ring_lit == name else 0.0
        for y in range(size):
            for x in range(size):
                dx, dy = x + 0.5 - c, y + 0.5 - c
                d = math.hypot(dx, dy)
                if not (11.6 <= d <= 14.2):
                    continue
                a = (math.degrees(math.atan2(dy, dx)) - ang0 - spin + 540) % 360 - 180
                if abs(a) > 34:
                    continue
                outer = d > 13.0
                if gone:
                    continue
                if lit > 0:
                    col = COLD[3] if (outer or lit > 0.6) else COLD[2]
                    if lit > 0.9 and abs(a) < 26:
                        col = COLD[4]
                else:
                    col = '#8a96a6' if outer else '#4a5462'
                    if abs(a) > 30:
                        col = '#3a424e'
                put(x, y, _hex(col))
        if lit > 0.5:      # a spike of light pointing out of the lit ring
            L = int(4 + 8 * lit)
            ux, uy = math.cos(math.radians(ang0)), math.sin(math.radians(ang0))
            for i in range(L):
                put(int(c + ux * (15 + i)), int(c + uy * (15 + i)), _hex(COLD[3] if i < L - 2 else COLD[2]))
    if gone:
        return im
    # the mirror orb
    for y in range(size):
        for x in range(size):
            dx, dy = x + 0.5 - c, y + 0.5 - c
            d = math.hypot(dx, dy)
            if d > r + 1.0:
                continue
            if d > r:
                put(x, y, _hex('#0b0f16'))
                continue
            l = 0.55 + 0.45 * (-dx * 0.55 - dy * 0.35) / r
            ramp = CORE_HI if dy < -0.6 + 0.8 * math.sin(dx * 0.5) * 0.3 else CORE_LO
            i = max(0, min(4, int(l * 5)))
            if d > r - 1.1:
                i = max(0, i - 2)
            put(x, y, _hex(ramp[i]))
    # specular glint
    if spec > 0:
        sx, sy = int(c - r * 0.45), int(c - r * 0.5)
        put(sx, sy, _hex('#ffffff')); put(sx + 1, sy, _hex('#e8f6ff'))
        if spec > 0.5:
            put(sx, sy + 1, _hex('#cfe6f4'))
    # cracks of pale light from the centre outward
    if crack > 0:
        for ang, L in ((-30, 0.9), (150, 0.8), (80, 0.6), (220, 0.5), (20, 0.4))[:max(2, int(2 + crack * 3))]:
            ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            n = int(r * min(1.0, L * crack + 0.2))
            for i in range(1, n + 1):
                jx = 1 if (i % 3 == 0 and ang % 2 == 0) else 0
                put(int(c + ux * i) + jx, int(c + uy * i), _hex('#dcf2ff'))
    # shards flying out (break)
    if shards > 0:
        for k in range(9):
            ang = k * 40 + 13
            dist = r + shards * (10 + (k * 7) % 9)
            x, y = int(c + math.cos(math.radians(ang)) * dist), int(c + math.sin(math.radians(ang)) * dist)
            put(x, y, _hex(CORE_HI[3])); put(x + 1, y, _hex(CORE_HI[2]))
            if k % 2 == 0:
                put(x, y + 1, _hex(COLD[3]))
    return im


def core_frames():
    """frames for sheet boss_karden_core: (name, image) list, anims meta, anchor"""
    S = 64
    frames, meta = [], {}

    def add(name, loop, seq):
        fl = []
        for i, (dur, im) in enumerate(seq):
            fn = '%s/%d' % (name, i)
            frames.append((fn, im)); fl.append([fn, dur])
        meta[name] = {'loop': loop, 'frames': fl}
    add('idle', True, [(10, _core_img(S, spin=0, spec=1.0, glow=0.15)), (10, _core_img(S, spin=3, spec=0.6, glow=0.25)),
                       (10, _core_img(S, spin=5, spec=0.2, glow=0.3)), (10, _core_img(S, spin=3, spec=0.6, glow=0.2))])
    for nm in ('l', 'u', 'r'):
        add('ring_' + nm, False, [(8, _core_img(S, ring_lit=nm, ring_amt=0.4, glow=0.3)),
                                  (8, _core_img(S, ring_lit=nm, ring_amt=0.75, glow=0.5)),
                                  (60, _core_img(S, ring_lit=nm, ring_amt=1.0, glow=0.7))])
    add('pulse', False, [(10, _core_img(S, r=6.4, glow=0.5)), (10, _core_img(S, r=5.8, glow=0.8)),
                         (80, _core_img(S, r=5.4, glow=1.0, spec=0.3))])
    add('hurt', False, [(4, _core_img(S, glow=1.0, crack=1.0)), (8, _core_img(S, glow=0.4))])
    add('break', False, [(8, _core_img(S, glow=1.0, crack=1.0)), (8, _core_img(S, r=7.4, glow=1.0, crack=1.0, shards=0.3)),
                         (8, _core_img(S, r=5.0, glow=0.6, shards=0.8, crack=0.6)),
                         (10, _core_img(S, r=2.0, glow=0.3, shards=1.3, crack=0, spec=0, gone=False)),
                         (40, _core_img(S, r=0.0, glow=0.0, shards=1.7, crack=0, spec=0, gone=True))])
    return frames, meta, (S // 2, S // 2)


# ================================================================== fx (PIL): beams, pillars, rays, pulse
FXW, FXH, FXA = 360, 200, (180, 180)       # canvas and anchor (the effect's origin)


def _layer():
    from PIL import Image
    return Image.new('RGBA', (FXW, FXH), (0, 0, 0, 0))


def _line(d, p0, p1, col, w):
    ax, ay = FXA
    d.line([(ax + p0[0], ay + p0[1]), (ax + p1[0], ay + p1[1])], fill=col, width=w)


def _wave(h, a, sparks=False):
    """a floor sword-beam segment, 48 px long, centred on the anchor, h px tall"""
    from PIL import ImageDraw
    im = _layer(); d = ImageDraw.Draw(im)
    ax, ay = FXA
    if sparks:
        for k in range(7):
            x = ax - 22 + k * 7 + (k * 5) % 3
            y = ay - 2 - (k * 11) % 9
            d.point((x, y), fill=_hex(COLD[3], int(220 * a)))
        return im
    for x in range(-24, 24):
        hh = h * (0.75 + 0.25 * math.sin(x * 0.55 + h))
        edge = 1.0 if abs(x) <= 20 else (24 - abs(x)) / 4.0
        for y in range(int(hh) + 1):
            f = y / max(1.0, hh)
            col = COLD[4] if f < 0.25 else COLD[3] if f < 0.55 else COLD[2] if f < 0.85 else COLD[1]
            al = a * (1.0 - 0.45 * f) * edge
            d.point((ax + x, ay - 1 - y), fill=_hex(col, int(255 * max(0, min(1, al)))))
        if hh >= 4:     # a dark rim on the crest so the wave reads on pale stone too
            d.point((ax + x, ay - 2 - int(hh)), fill=_hex(COLD[0], int(200 * a * edge)))
    d.line([(ax - 24, ay - 1), (ax + 23, ay - 1)], fill=_hex(COLD[4], int(255 * a)))
    d.line([(ax - 24, ay - 2), (ax + 23, ay - 2)], fill=_hex(COLD[3], int(230 * a)))
    return im


def _pillar(h, shimmer=0):
    """a column of mirror glass rising from the floor, 26 px wide, h px tall (anchor = bottom centre)"""
    from PIL import ImageDraw
    im = _layer(); d = ImageDraw.Draw(im)
    ax, ay = FXA
    if h <= 0:
        return im
    top = ay - h
    body = ['#151b26', '#202a3a', '#2f3f55', '#4a6380', '#7f9fbb']
    for x in range(-13, 13):
        edge = abs(x + 0.5) / 13.0
        i = 2 if edge < 0.3 else 3 if (x < 0 and edge < 0.75) else 1 if edge < 0.85 else 0
        if x in (-9 + shimmer, 5 - shimmer):
            i = 4
        jag = int(3 * abs(math.sin(x * 1.7 + 0.4))) if x % 3 else 5
        d.line([(ax + x, top + jag), (ax + x, ay - 1)], fill=_hex(body[i]))
    d.line([(ax - 13, top + 4), (ax - 13, ay - 1)], fill=_hex('#0b0f16'))
    d.line([(ax + 12, top + 4), (ax + 12, ay - 1)], fill=_hex('#0b0f16'))
    # cracks of cold light inside the glass
    for k in range(int(h / 22) + 1):
        y0 = ay - 8 - k * 22 - (k * 7) % 9
        if y0 < top + 6:
            break
        x0 = -6 + (k * 5) % 11
        d.line([(ax + x0, y0), (ax + x0 + 3, y0 - 5), (ax + x0 + 1, y0 - 10)], fill=_hex(COLD[3]), width=1)
    # base flare
    d.line([(ax - 16, ay - 1), (ax + 15, ay - 1)], fill=_hex(COLD[3], 200))
    return im


def _streak(p0, p1, a, core=2, halo=7):
    from PIL import ImageDraw
    im = _layer(); d = ImageDraw.Draw(im)
    _line(d, p0, p1, _hex(COLD[1], int(110 * a)), halo)
    _line(d, p0, p1, _hex(COLD[2], int(200 * a)), max(1, halo - 3))
    _line(d, p0, p1, _hex(COLD[4], int(255 * a)), core)
    return im


def _pulse(rx, a):
    from PIL import ImageDraw
    im = _layer(); d = ImageDraw.Draw(im)
    ax, ay = FXA
    ry = max(2, rx * 0.16)
    d.ellipse([ax - rx, ay - 1 - ry, ax + rx, ay - 1 + ry], outline=_hex(COLD[2], int(220 * a)), width=2)
    d.ellipse([ax - rx + 2, ay - 1 - ry + 1, ax + rx - 2, ay - 1 + ry - 1], outline=_hex(COLD[4], int(255 * a)), width=1)
    # a low wall of light along the wave front
    for sx in (-1, 1):
        x = ax + sx * rx
        d.line([(x, ay - 1), (x, ay - 1 - int(10 * a))], fill=_hex(COLD[3], int(230 * a)), width=2)
    return im


def fx_frames():
    frames, meta = [], {}

    def add(name, loop, seq):
        fl = []
        for i, (dur, im) in enumerate(seq):
            fn = '%s/%d' % (name, i)
            frames.append((fn, im)); fl.append([fn, dur])
        meta[name] = {'loop': loop, 'frames': fl}
    add('wave', False, [(3, _wave(7, 1.0)), (6, _wave(26, 1.0)), (8, _wave(16, 0.8)), (8, _wave(0, 0.8, sparks=True))])
    add('pillar_rise', False, [(8, _pillar(34)), (8, _pillar(74)), (6, _pillar(112))])
    add('pillar_up', True, [(10, _pillar(112, 0)), (10, _pillar(112, 2))])
    add('pillar_fall', False, [(16, _pillar(84)), (16, _pillar(52)), (16, _pillar(20)), (6, _pillar(0))])
    add('beam', False, [(4, _streak((14, -46), (150, -2), 0.7, core=1, halo=4)), (9, _streak((14, -46), (150, -2), 1.0)),
                        (10, _streak((14, -46), (150, -2), 0.5, core=1, halo=5))])
    add('ray', False, [(4, _streak((8, 0), (168, 0), 0.6, core=1, halo=4)), (12, _streak((8, 0), (168, 0), 1.0, core=3, halo=9)),
                       (10, _streak((8, 0), (168, 0), 0.45, core=1, halo=6))])
    add('ray_v', False, [(4, _streak((0, -8), (0, -172), 0.6, core=1, halo=4)), (12, _streak((0, -8), (0, -172), 1.0, core=3, halo=9)),
                         (10, _streak((0, -8), (0, -172), 0.45, core=1, halo=6))])
    add('pulse', False, [(4, _pulse(12, 1.0)), (4, _pulse(26, 1.0)), (4, _pulse(38, 0.9)), (5, _pulse(48, 0.7)), (6, _pulse(54, 0.4))])
    return frames, meta, FXA
