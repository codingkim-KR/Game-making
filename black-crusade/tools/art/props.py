# Small animated props drawn with the same rig renderer as the characters (lighting, ramps, outline).
#   prop_flagspear   Raul's command flag-spear: planted (pennant flutters), topples, lies on the floor
#
# Each builder returns (Character, anims) where anims = {name: dict(loop, frames=[(ticks, pose), ...])}
# and a pose may carry 'hide': (group, ...).  build_props.py renders them into atlases.
import math
import rig
from rig import Skeleton, Character
import mobs_human as mh

OUTLINE = '#140f17'


def _pennant(dx, sway):
    """wine pennant hanging from the crossbar, tail blown by `sway` (px) — points in pole space"""
    s = sway
    return [(-0.6, -44.6), (-11.6 - dx, -44.4), (-11.0 - dx + s * 0.4, -36.8), (-9.6 - dx + s * 0.6, -38.6),
            (-8.4 - dx + s * 0.9, -35.0 + abs(s) * 0.2), (-7.0 - dx + s * 0.8, -38.0), (-5.6 + s * 0.5, -35.8),
            (-4.0 + s * 0.3, -38.6), (-0.8, -36.4)]


def build_flagspear():
    s = Skeleton()
    s.add('pole', None, (0.0, 0.0), -90)
    ch = Character(s, mh.mats_remnant(), OUTLINE)
    A = ch.add
    # shaft (butt slightly sunk into the floor), iron shoe, spear head, crossbar
    A('pole', 'capsule', 'wood', 10, p0=(0.0, 2.0), p1=(0.0, -46.0), r0=0.75, r1=0.65)
    A('pole', 'capsule', 'iron', 10.5, p0=(0.0, 1.6), p1=(0.0, -2.6), r0=0.95, r1=0.85)
    A('pole', 'poly', 'iron', 11, pts=[(-0.9, -45.6), (-1.5, -49.0), (0.0, -54.6), (1.5, -49.0), (0.9, -45.6)], bevel=0.8)
    A('pole', 'capsule', 'brass', 11.2, p0=(-1.2, -45.6), p1=(1.2, -45.6), r0=0.5)
    A('pole', 'capsule', 'wood', 10.2, p0=(0.4, -44.8), p1=(-12.6, -44.4), r0=0.45, group='bar')
    A('pole', 'ellipse', 'iron', 10.4, c=(-12.8, -44.4), rx=0.7, ry=0.7, group='bar')
    # leather binding rings
    for y in (-20.0, -30.0):
        A('pole', 'capsule', 'leather', 10.6, p0=(-0.9, y), p1=(0.9, y), r0=0.55, line=False)
    # pennant: three flutter shapes, each with the grey castle of the old kingdom
    for i, (dx, sway) in enumerate(((0.0, 0.0), (0.8, 1.6), (-0.4, -1.4))):
        g = 'pen%d' % i
        A('pole', 'poly', 'wine', 9, pts=_pennant(dx, sway), bevel=1.2, group=g)
        A('pole', 'poly', 'emblem', 9.3, pts=[(-8.6, -43.0), (-8.0, -43.0), (-8.0, -42.4), (-7.2, -42.4), (-7.2, -43.0),
                                              (-6.4, -43.0), (-6.4, -42.4), (-5.6, -42.4), (-5.6, -43.0), (-5.0, -43.0),
                                              (-5.0, -39.4), (-8.6, -39.4)], bevel=0.5, group=g, line=False)
        A('pole', 'capsule', 'dark', 9.4, p0=(-6.8, -41.4), p1=(-6.8, -39.6), r0=0.4, group=g, line=False)
    # the pennant draped on the boards once the spear lies flat (pole space: world (x, y) = (-y, x) at 90 deg)
    A('pole', 'poly', 'wine', 9, pts=[(-0.2, -33.0), (-0.2, -44.6), (-2.6, -45.4), (-3.4, -42.0), (-2.4, -39.6),
                                      (-3.2, -36.4), (-1.6, -34.2)], bevel=1.0, group='drape')
    A('pole', 'poly', 'emblem', 9.3, pts=[(-0.9, -41.6), (-0.9, -38.4), (-2.3, -38.4), (-2.3, -41.6)], bevel=0.4,
      group='drape', line=False)
    PEN = ('pen0', 'pen1', 'pen2', 'drape')

    def P(angle=0.0, pen=0, root=(0, 0)):
        hide = tuple(p for j, p in enumerate(PEN) if j != pen) + (('bar',) if PEN[pen] == 'drape' else ())
        return {'pole': angle, 'root': root, 'hide': hide}

    anims = {
        'idle': dict(loop=True, frames=[(12, P(0, 0)), (10, P(0, 1)), (12, P(0, 0)), (10, P(0, 2))]),
        # topples toward +x: slow start, fast end, one small bounce on the boards
        'fall': dict(loop=False, frames=[(8, P(6, 1)), (6, P(18, 1)), (5, P(40, 2)), (4, P(68, 2)), (4, P(90, 3)),
                                        (4, P(84, 3, (0, -1))), (40, P(90, 3))]),
        'lie': dict(loop=True, frames=[(60, P(90, 3))]),
        # pulled out of the floor (phase-2 retrieval / story): a short shake
        'shake': dict(loop=False, frames=[(4, P(-3, 1)), (4, P(3, 2)), (4, P(-2, 1)), (4, P(1, 0)), (20, P(0, 0))]),
    }
    return ch, anims


SHEETS = {
    'prop_flagspear': (build_flagspear, (-64, -64, 128, 70)),
}
