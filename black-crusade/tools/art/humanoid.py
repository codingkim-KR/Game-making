# Humanoid skeleton shared by heroes, NPCs and human enemies (feet at y=0, facing right).
# Art scale: ~25.5 px per metre; a 1.88 m knight is ~48 px tall including the helm.
from rig import Skeleton, Character, Material

# rest-pose joint positions (x forward, y down)
J = dict(
    hip=(0, -22), waist=(0, -23), neck=(0.4, -37.2),
    shF=(1.0, -34.0), elF=(1.6, -26.6), wrF=(2.0, -20.4),
    shB=(-1.6, -34.2), elB=(-1.4, -26.8), wrB=(-1.0, -20.6),
    hipF=(0.9, -21.5), knF=(1.2, -12.0), anF=(0.9, -2.6),
    hipB=(-1.4, -21.5), knB=(-1.3, -12.0), anB=(-1.6, -2.6),
    cape0=(-3.0, -35.6), cape1=(-4.0, -28.2), cape2=(-4.7, -20.4), cape3=(-5.1, -12.6),
)


def skeleton(j=J):
    s = Skeleton()
    s.add('pelvis', None, j['hip'], -90)
    s.add('torso', 'pelvis', j['waist'], -90)
    s.add('head', 'torso', j['neck'], -90)
    s.add('armF', 'torso', j['shF'], 90); s.add('foreF', 'armF', j['elF'], 90); s.add('handF', 'foreF', j['wrF'], 90)
    s.add('armB', 'torso', j['shB'], 90); s.add('foreB', 'armB', j['elB'], 90); s.add('handB', 'foreB', j['wrB'], 90)
    s.add('weapon', 'handF', j['wrF'], 0)
    s.add('legF', 'pelvis', j['hipF'], 90); s.add('shinF', 'legF', j['knF'], 90); s.add('footF', 'shinF', j['anF'], 0)
    s.add('legB', 'pelvis', j['hipB'], 90); s.add('shinB', 'legB', j['knB'], 90); s.add('footB', 'shinB', j['anB'], 0)
    s.add('tabard', 'pelvis', (1.0, -23.0), 90)
    s.add('cape0', 'torso', j['cape0'], 90); s.add('cape1', 'cape0', j['cape1'], 90)
    s.add('cape2', 'cape1', j['cape2'], 90); s.add('cape3', 'cape2', j['cape3'], 90)
    return s


# ------------------------------------------------------------------ materials
def mats_erne(dark=False):
    if not dark:
        steel = Material(['#1b1a26', '#3b3c4f', '#676b7e', '#9ca2b0', '#cdd2d8', '#f6f7f2'],
                         cut=[0.20, 0.35, 0.49, 0.63, 0.93], spec=0.55, shine=10, rim=0.35, amb=0.18)
        cloth = Material(['#3e3434', '#7e705f', '#b9a888', '#e0d4b4', '#f7f0da'],
                         cut=[0.25, 0.45, 0.66, 0.86], rim=0.2, amb=0.25)
        scarf = Material(['#1f2331', '#3c4658', '#66748b', '#97a6ba'], cut=[0.3, 0.5, 0.75], amb=0.25)
    else:
        steel = Material(['#16121a', '#2e2830', '#4d4548', '#726a66', '#9b9288', '#c4baa8'],
                         cut=[0.22, 0.42, 0.62, 0.82, 0.98], spec=0.35, shine=8, rim=0.3, amb=0.16)
        cloth = Material(['#1a1214', '#33231f', '#4f3a2e', '#6e5640', '#8b7356'],
                         cut=[0.25, 0.45, 0.66, 0.88], rim=0.15, amb=0.22)
        scarf = Material(['#120f16', '#221d27', '#3a3240', '#544a58'], cut=[0.3, 0.5, 0.75], amb=0.22)
    return {
        'steel': steel,
        'gold': Material(['#3d2a1c', '#7a5427', '#b8873a', '#e6c065', '#fff2b5'],
                         cut=[0.25, 0.45, 0.68, 0.92], spec=0.5, shine=8, rim=0.2, amb=0.25),
        'cloth': cloth,
        'scarf': scarf,
        'red': Material(['#3a0f16', '#7c1d24', '#b8302f', '#e2584a'], cut=[0.3, 0.5, 0.78], amb=0.3),
        'leather': Material(['#22160f', '#40291b', '#654330', '#8c6446'], cut=[0.3, 0.5, 0.75], amb=0.3),
        'dark': Material(['#0b0910', '#0b0910'], cut=[2]),
        'blade': Material(['#3a3a4c', '#6f7486', '#a9b0bd', '#dfe5ea', '#ffffff'],
                          cut=[0.25, 0.45, 0.66, 0.90], spec=0.7, shine=16, rim=0.4, amb=0.25),
    }


def mats_sein():
    """Sein (cycle 2): darker blue-grey steel and cloth, muted brass trim, dark teal scarf/lining."""
    m = mats_erne()
    m['steel'] = Material(['#11131c', '#252a39', '#434b5f', '#6b7589', '#9aa5b7', '#d3dbe4'],
                          cut=[0.20, 0.35, 0.49, 0.63, 0.93], spec=0.5, shine=10, rim=0.35, amb=0.18)
    m['cloth'] = Material(['#151922', '#283041', '#414e66', '#61708b', '#8796ae'],
                          cut=[0.25, 0.45, 0.66, 0.86], rim=0.2, amb=0.25)
    m['scarf'] = Material(['#0b1719', '#133234', '#1f4f50', '#336f6a'], cut=[0.3, 0.5, 0.75], amb=0.25)
    m['red'] = m['scarf']
    m['gold'] = Material(['#2c2116', '#5a4227', '#8b6a38', '#b99752', '#e0c88c'],
                         cut=[0.25, 0.45, 0.68, 0.92], spec=0.45, shine=8, rim=0.2, amb=0.25)
    m['leather'] = Material(['#18120f', '#2d2119', '#473427', '#664c38'], cut=[0.3, 0.5, 0.75], amb=0.3)
    return m


# ------------------------------------------------------------------ shapes
def build_knight(kind='erne', weapon='long'):
    """kind: 'erne' | 'dark' (demon Erne) | 'sein'"""
    sk = skeleton()
    ch = Character(sk, mats_sein() if kind == 'sein' else mats_erne(dark=(kind == 'dark')))
    A = ch.add
    far = 0.24
    cd = 0.10   # cape sits in the body's shadow
    # ---- cape (behind everything): narrow at rest, flows out when the chain bends
    A('cape0', 'poly', 'scarf', 0.5, pts=[(-5.6, -36.6), (-1.2, -36.8), (-1.6, -27.6), (-6.2, -27.6)], bevel=1.5, group='cape', dim=cd)
    A('cape0', 'poly', 'cloth', 1.0, pts=[(-5.0, -36.0), (-1.4, -36.2), (-1.8, -27.6), (-5.7, -27.6)], bevel=2.0, group='cape', dim=cd)
    A('cape1', 'poly', 'scarf', 0.5, pts=[(-6.3, -28.4), (-1.6, -28.4), (-2.0, -19.7), (-6.9, -19.7)], bevel=1.5, group='cape', dim=cd)
    A('cape1', 'poly', 'cloth', 1.0, pts=[(-5.8, -28.4), (-1.8, -28.4), (-2.2, -19.7), (-6.4, -19.7)], bevel=2.0, group='cape', dim=cd)
    A('cape2', 'poly', 'cloth', 1.0, pts=[(-6.6, -20.5), (-2.2, -20.5), (-2.0, -11.9), (-7.6, -11.9)], bevel=2.0, group='cape', dim=cd)
    A('cape2', 'capsule', 'cloth', 1.1, p0=(-5.4, -19.5), p1=(-5.8, -12.5), r0=0.5, flat_shade=1, group='cape', line=False)
    A('cape3', 'poly', 'cloth', 1.0, pts=[(-7.8, -12.6), (-2.0, -12.6), (-1.8, -8.6), (-3.2, -9.8), (-4.4, -7.8),
                                          (-5.8, -9.6), (-7.0, -8.0), (-8.2, -9.2)], bevel=2.0, group='cape', dim=cd)
    A('cape3', 'capsule', 'gold', 1.2, p0=(-7.6, -10.4), p1=(-2.2, -10.4), r0=0.5, flat_shade=1, group='cape', line=False)
    if kind == 'sein':   # dark teal scarf tail flowing behind the neck, over the cape
        A('cape0', 'poly', 'scarf', 1.6, pts=[(-5.0, -37.0), (-2.6, -37.2), (-3.6, -28.2), (-7.0, -28.4)], bevel=1.2, group='cape', dim=0.04)
        A('cape1', 'poly', 'scarf', 1.6, pts=[(-7.0, -28.6), (-3.6, -28.4), (-5.0, -22.8), (-6.4, -20.6), (-7.6, -23.2)], bevel=1.2, group='cape', dim=0.04)
    # ---- far leg
    A('legB', 'capsule', 'steel', 10, p0=(-1.4, -21.5), p1=(-1.3, -12.2), r0=2.6, r1=2.1, dim=far)
    A('shinB', 'capsule', 'steel', 10, p0=(-1.3, -12.0), p1=(-1.6, -3.0), r0=2.1, r1=1.8, dim=far)
    A('shinB', 'ellipse', 'steel', 10.5, c=(-0.7, -12.0), rx=2.0, ry=1.9, dim=far)
    A('footB', 'poly', 'steel', 10.4, pts=[(-3.5, -3.6), (-0.1, -3.6), (2.6, -1.5), (2.8, 0), (-3.5, 0)], bevel=1.6, dim=far)
    # ---- far arm (behind torso)
    A('armB', 'ellipse', 'steel', 8.5, c=(-2.4, -34.6), rx=3.4, ry=3.0, dim=far)
    A('armB', 'capsule', 'steel', 8, p0=(-1.6, -33.4), p1=(-1.4, -26.8), r0=2.0, r1=1.8, dim=far)
    A('foreB', 'capsule', 'steel', 8, p0=(-1.4, -26.8), p1=(-1.0, -21.0), r0=1.8, r1=1.6, dim=far)
    A('handB', 'ellipse', 'steel', 8.2, c=(-0.9, -19.8), rx=1.8, ry=1.9, dim=far)
    # ---- torso
    A('pelvis', 'poly', 'steel', 19, pts=[(-4.0, -25.0), (3.6, -25.0), (4.2, -19.8), (-4.2, -19.8)], bevel=1.8)
    A('torso', 'poly', 'steel', 20, pts=[(-4.8, -36.8), (2.2, -37.2), (4.8, -34.4), (5.3, -29.8), (4.0, -24.6),
                                       (-4.0, -24.6), (-5.2, -29.0), (-5.5, -33.8)], bevel=3.0)
    A('torso', 'capsule', 'gold', 20.4, p0=(2.3, -34.8), p1=(2.4, -27.8), r0=0.5, flat_shade=3, line=False)
    A('torso', 'capsule', 'gold', 20.4, p0=(0.6, -32.2), p1=(4.1, -32.2), r0=0.5, flat_shade=3, line=False)
    A('pelvis', 'poly', 'leather', 21, pts=[(-4.3, -24.8), (4.3, -24.8), (4.5, -22.8), (-4.4, -22.8)], bevel=1.0)
    A('pelvis', 'ellipse', 'gold', 21.5, c=(3.2, -23.8), rx=1.1, ry=1.0, line=False)
    A('pelvis', 'poly', 'leather', 21.2, pts=[(-4.0, -23.2), (-2.0, -23.2), (-2.1, -19.6), (-4.1, -19.6)], bevel=1.0)  # pouch
    # ---- near leg
    A('legF', 'capsule', 'steel', 24, p0=(0.9, -21.5), p1=(1.2, -12.2), r0=2.7, r1=2.2)
    A('shinF', 'capsule', 'steel', 24, p0=(1.2, -12.0), p1=(0.9, -3.0), r0=2.2, r1=1.85)
    A('shinF', 'ellipse', 'steel', 24.6, c=(2.0, -12.0), rx=2.1, ry=2.0)
    A('shinF', 'ellipse', 'gold', 24.8, c=(2.8, -12.1), rx=0.8, ry=0.8, line=False)
    A('footF', 'poly', 'steel', 24.5, pts=[(-1.1, -3.6), (2.3, -3.6), (5.1, -1.5), (5.3, 0), (-1.3, 0)], bevel=1.6)
    A('footF', 'poly', 'gold', 24.7, pts=[(3.3, -2.7), (5.1, -1.5), (5.3, 0), (3.5, 0)], bevel=1.0, line=False)
    # ---- tabard (front cloth) over the thighs
    tab = [(-1.6, -23.2), (4.2, -23.2), (4.9, -16.0), (4.6, -10.8), (3.5, -12.2), (2.4, -9.8), (1.3, -11.8),
           (0.2, -10.1), (-0.9, -12.6), (-2.0, -16.0)]
    A('tabard', 'poly', 'cloth', 27, pts=tab, bevel=2.4)
    A('tabard', 'capsule', 'gold', 27.3, p0=(1.6, -21.6), p1=(1.7, -14.6), r0=0.5, flat_shade=2, line=False)
    A('tabard', 'capsule', 'gold', 27.3, p0=(0.0, -18.4), p1=(3.4, -18.4), r0=0.5, flat_shade=2, line=False)
    # ---- neck, scarf, head
    A('head', 'capsule', 'steel', 29, p0=(0.2, -38.4), p1=(0.4, -36.0), r0=2.6)
    A('torso', 'poly', 'scarf', 31, pts=[(-5.4, -37.6), (2.6, -38.0), (3.9, -35.4), (1.2, -33.2), (-2.8, -32.8), (-5.6, -33.8)], bevel=1.8)
    if kind == 'sein':
        armet_shapes(ch)
    else:
        helm = [(-3.0, -47.6), (2.4, -47.9), (3.6, -46.4), (3.9, -41.8), (5.6, -38.7), (5.3, -37.9), (-5.0, -37.9),
                (-5.3, -38.7), (-3.8, -41.8), (-3.8, -46.4)]
        A('head', 'poly', 'steel', 33, pts=helm, bevel=3.2)
        A('head', 'capsule', 'gold', 33.4, p0=(-4.8, -38.5), p1=(5.0, -38.5), r0=0.55, flat_shade=2, line=False)
        A('head', 'capsule', 'dark', 33.6, p0=(1.0, -43.4), p1=(4.4, -43.4), r0=0.6, line=False)
        A('head', 'capsule', 'dark', 33.6, p0=(2.8, -43.2), p1=(2.8, -39.8), r0=0.55, line=False)
    # ---- near arm
    A('armF', 'capsule', 'steel', 40, p0=(1.2, -33.0), p1=(1.6, -26.6), r0=2.0, r1=1.8)
    if kind != 'sein':
        A('armF', 'capsule', 'red', 40.4, p0=(1.25, -31.0), p1=(1.35, -29.4), r0=2.25, line=False)
    A('foreF', 'ellipse', 'steel', 40.6, c=(1.8, -26.6), rx=1.9, ry=1.8)
    A('foreF', 'capsule', 'steel', 40, p0=(1.6, -26.6), p1=(2.0, -21.0), r0=1.8, r1=1.6)
    A('foreF', 'capsule', 'gold', 40.3, p0=(1.95, -22.2), p1=(2.05, -21.4), r0=1.85, flat_shade=2, line=False)
    A('handF', 'ellipse', 'steel', 42, c=(2.1, -19.6), rx=1.8, ry=2.0)
    # pauldron over the arm
    A('armF', 'ellipse', 'steel', 41, c=(1.0, -34.4), rx=4.2, ry=3.3, bevel=2)
    A('armF', 'ellipse', 'steel', 40.8, c=(1.4, -31.6), rx=3.3, ry=1.9)
    A('armF', 'ellipse', 'gold', 41.3, c=(0.4, -35.6), rx=0.9, ry=0.9, line=False)
    weapon_shapes(ch, weapon)
    return ch


def armet_shapes(ch):
    """Sein's round armet: rounded skull with a low comb, beaked visor with an eye slit, visor pivot,
    rondel at the nape, flared bevor."""
    A = ch.add
    A('head', 'ellipse', 'steel', 33, c=(0.0, -43.4), rx=4.4, ry=4.5, bevel=3)
    A('head', 'poly', 'steel', 33.1, pts=[(-4.4, -42.0), (4.2, -41.6), (5.0, -38.6), (4.6, -37.7), (-4.8, -37.8),
                                         (-5.0, -39.0)], bevel=2.0)
    A('head', 'poly', 'steel', 33.3, pts=[(-2.8, -47.6), (1.6, -48.2), (2.6, -47.6), (0.8, -47.0), (-2.8, -47.0)], bevel=0.8)
    A('head', 'poly', 'steel', 33.5, pts=[(1.0, -45.9), (4.0, -45.7), (5.9, -43.9), (6.9, -41.8), (6.0, -39.8),
                                         (3.9, -38.8), (1.2, -39.2)], bevel=1.6)
    A('head', 'capsule', 'dark', 33.7, p0=(1.7, -43.9), p1=(6.1, -43.4), r0=0.62, line=False)
    A('head', 'capsule', 'dark', 33.7, p0=(4.6, -41.0), p1=(5.6, -40.8), r0=0.4, line=False)
    A('head', 'ellipse', 'gold', 33.7, c=(0.9, -42.5), rx=0.75, ry=0.75, line=False)
    A('head', 'ellipse', 'steel', 32.8, c=(-4.6, -40.0), rx=1.2, ry=1.6, bevel=1)
    A('head', 'capsule', 'gold', 33.6, p0=(-4.6, -38.5), p1=(4.8, -38.3), r0=0.5, flat_shade=2, line=False)


def weapon_shapes(ch, weapon):
    A = ch.add
    hx, hy = 2.1, -19.6   # hand centre; blades are authored pointing forward (+x)
    if weapon == 'long':
        A('weapon', 'capsule', 'leather', 41.5, p0=(hx - 2.0, hy), p1=(hx + 2.6, hy), r0=0.8, group='weapon', line=False)
        A('weapon', 'ellipse', 'gold', 41.6, c=(hx - 2.6, hy), rx=1.0, ry=1.0, group='weapon')
        A('weapon', 'capsule', 'gold', 42.4, p0=(hx + 3.0, hy - 3.4), p1=(hx + 3.0, hy + 3.4), r0=0.75, group='weapon')
        A('weapon', 'poly', 'blade', 42.2, pts=[(hx + 3.4, hy - 1.3), (hx + 22.0, hy - 1.1), (hx + 25.4, hy),
                                                (hx + 22.0, hy + 1.1), (hx + 3.4, hy + 1.3)], bevel=1.3, group='weapon')
    elif weapon == 'great':
        A('weapon', 'capsule', 'leather', 41.5, p0=(hx - 4.6, hy), p1=(hx + 2.6, hy), r0=0.85, group='weapon', line=False)
        A('weapon', 'ellipse', 'gold', 41.6, c=(hx - 5.2, hy), rx=1.2, ry=1.2, group='weapon')
        A('weapon', 'poly', 'gold', 42.4, pts=[(hx + 2.6, hy - 4.6), (hx + 4.0, hy - 4.2), (hx + 4.0, hy + 4.2), (hx + 2.6, hy + 4.6)], bevel=1, group='weapon')
        A('weapon', 'poly', 'blade', 42.2, pts=[(hx + 4.0, hy - 2.1), (hx + 30.0, hy - 1.9), (hx + 33.5, hy),
                                                (hx + 30.0, hy + 1.9), (hx + 4.0, hy + 2.1)], bevel=1.8, group='weapon')
    elif weapon == 'rapier':
        A('weapon', 'capsule', 'leather', 41.5, p0=(hx - 1.8, hy), p1=(hx + 2.0, hy), r0=0.7, group='weapon', line=False)
        A('weapon', 'ellipse', 'gold', 41.6, c=(hx - 2.3, hy), rx=0.9, ry=0.9, group='weapon')
        A('weapon', 'ellipse', 'gold', 42.5, c=(hx + 2.4, hy + 0.8), rx=1.6, ry=2.4, group='weapon')
        A('weapon', 'ellipse', 'dark', 42.6, c=(hx + 2.4, hy + 0.8), rx=0.7, ry=1.4, group='weapon', line=False)
        A('weapon', 'poly', 'blade', 42.2, pts=[(hx + 3.0, hy - 0.8), (hx + 25.0, hy - 0.5), (hx + 27.6, hy),
                                                (hx + 25.0, hy + 0.5), (hx + 3.0, hy + 0.8)], bevel=0.8, group='weapon')
