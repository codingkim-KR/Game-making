# 2D skeletal rig -> pixel-art sprite renderer.
#
# Characters are authored as shapes drawn on a standing "rest" figure (art pixels, y down,
# feet at y=0, facing right) and bound rigidly to bones.  Poses rotate bones; every frame is
# rasterised with 4x4 supersampled coverage (clean aliased silhouettes, no antialiasing),
# shaded with per-shape normals against a fixed key light + rim light, quantised to hand-picked
# hue-shifted material ramps, then outlined (outer silhouette + inner depth lines) and cleaned
# of orphan pixels.  Output frames are packed by build_atlas into Phaser atlases.
import math
import numpy as np
from PIL import Image

SS = 4                      # supersampling per axis
LIGHT = np.array([0.32, -0.74, 0.58])    # from upper-front (character faces right)
LIGHT = LIGHT / np.linalg.norm(LIGHT)
RIM = np.array([-0.85, -0.25, 0.12]); RIM = RIM / np.linalg.norm(RIM)


def hexrgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Material:
    """ramp: dark -> light hex colours. cut: thresholds on light value (len = len(ramp)-1)."""
    def __init__(self, ramp, cut=None, spec=0.0, shine=12, rim=0.25, amb=0.28, outline=None, dither=False):
        self.ramp = [hexrgb(c) for c in ramp]
        n = len(self.ramp)
        self.cut = cut or [ (i + 1) / n for i in range(n - 1) ]
        self.spec = spec; self.shine = shine; self.rim = rim; self.amb = amb
        self.outline = hexrgb(outline) if outline else None
        self.dither = dither

    def index(self, v, x, y):
        k = 0
        for c in self.cut:
            if v >= c:
                k += 1
        if self.dither and 0 < k < len(self.ramp):
            # soften band edges with a 2x2 checker inside a thin margin below each cut
            c = self.cut[k - 1]
            if v - c < 0.035 and (x + y) & 1:
                k -= 1
        return k


# ---------------------------------------------------------------- bones
class Bone:
    __slots__ = ('name', 'parent', 'pivot', 'angle', 'length')

    def __init__(self, name, parent, pivot, angle, length=0):
        self.name = name; self.parent = parent
        self.pivot = pivot          # rest-pose world position of the joint
        self.angle = angle          # rest-pose world angle (degrees)
        self.length = length


class Skeleton:
    def __init__(self):
        self.bones = {}
        self.order = []

    def add(self, name, parent, pivot, angle, length=0):
        b = Bone(name, parent, pivot, angle, length)
        self.bones[name] = b
        self.order.append(name)
        return b

    def solve(self, pose):
        """pose: {bone: degrees delta} plus optional 'root': (dx, dy), 'scale': {bone:(sx,sy)}.
        Returns {bone: (M 2x3 affine mapping rest-world -> posed-world)}"""
        out = {}
        root_off = pose.get('root', (0, 0))
        for name in self.order:
            b = self.bones[name]
            d = math.radians(pose.get(name, 0.0))
            absd = pose.get(name + '!')
            if b.parent is None:
                px, py = b.pivot[0] + root_off[0], b.pivot[1] + root_off[1]
                pang = 0.0
                Mp = None
            else:
                Mp, pang = out[b.parent]
                px, py = apply(Mp, b.pivot)
            ang = pang + d if absd is None else math.radians(absd)
            c, s = math.cos(ang), math.sin(ang)
            # rest point p -> rotate about rest pivot by ang (accumulated), translate to posed pivot
            bx, by = b.pivot
            M = np.array([[c, -s, px - (c * bx - s * by)],
                          [s, c, py - (s * bx + c * by)]])
            sc = pose.get('scale', {}).get(name)
            if sc:
                # scale along rest axes about the pivot (squash & stretch), applied before rotation
                S = np.array([[sc[0], 0, bx - sc[0] * bx], [0, sc[1], by - sc[1] * by], [0, 0, 1]])
                M = np.vstack([M, [0, 0, 1]]) @ S
                M = M[:2]
            out[name] = (M, ang)
        return out


def apply(M, p):
    return (M[0, 0] * p[0] + M[0, 1] * p[1] + M[0, 2], M[1, 0] * p[0] + M[1, 1] * p[1] + M[1, 2])


def inv(M):
    A = np.vstack([M, [0, 0, 1]])
    return np.linalg.inv(A)[:2]


# ---------------------------------------------------------------- shapes
class Shape:
    """kind: capsule(p0,p1,r0,r1) ellipse(c,rx,ry,rot) poly(pts) ; all in rest-world coords.
    normal: 'auto' (shape-native), 'flat', 'bevel', 'cylx'/'cyly' (cylinder across rest x / y),
    or a fixed (nx,ny,nz)."""
    def __init__(self, bone, kind, mat, z, normal='auto', bevel=2.0, tilt=(0, 0), group=None,
                 line=True, flat_shade=None, dim=0.0, **geo):
        self.bone = bone; self.kind = kind; self.mat = mat; self.z = z
        self.normal = normal; self.bevel = bevel; self.tilt = tilt
        self.group = group or bone
        self.line = line              # draw inner depth line where this shape overlaps lower groups
        self.flat_shade = flat_shade  # force a ramp index
        self.dim = dim                # light reduction (far limbs, occluded parts)
        self.geo = geo


def _sample_grid(x0, y0, w, h):
    # subpixel centres for pixels [x0, x0+w) x [y0, y0+h)
    xs = x0 + (np.arange(w * SS) + 0.5) / SS
    ys = y0 + (np.arange(h * SS) + 0.5) / SS
    return np.meshgrid(xs, ys)


def shape_eval(sh, M, X, Y):
    """returns inside mask and normal components (nx, ny, nz) on grid X,Y (posed world coords)."""
    Mi = inv(M)
    # map posed-world samples back into rest-world coords of the shape
    RX = Mi[0, 0] * X + Mi[0, 1] * Y + Mi[0, 2]
    RY = Mi[1, 0] * X + Mi[1, 1] * Y + Mi[1, 2]
    g = sh.geo
    # rotation part of M (for transforming normals to posed world)
    a, b, c, d = M[0, 0], M[0, 1], M[1, 0], M[1, 1]
    det = abs(a * d - b * c) or 1.0
    if sh.kind == 'capsule':
        (x0, y0), (x1, y1) = g['p0'], g['p1']
        r0, r1 = g['r0'], g.get('r1', g['r0'])
        vx, vy = x1 - x0, y1 - y0
        L2 = vx * vx + vy * vy or 1e-6
        t = ((RX - x0) * vx + (RY - y0) * vy) / L2
        tc = np.clip(t, 0, 1)
        cx, cy = x0 + tc * vx, y0 + tc * vy
        dx, dy = RX - cx, RY - cy
        dist = np.sqrt(dx * dx + dy * dy)
        r = r0 + (r1 - r0) * tc
        inside = dist <= r
        q = np.clip(dist / np.maximum(r, 1e-3), 0, 1)
        nz = np.sqrt(1 - q * q)
        with np.errstate(invalid='ignore', divide='ignore'):
            ux = np.where(dist > 1e-6, dx / dist, 0); uy = np.where(dist > 1e-6, dy / dist, 0)
        nx, ny = ux * q, uy * q
    elif sh.kind == 'ellipse':
        cx, cy = g['c']; rx, ry = g['rx'], g['ry']; rot = math.radians(g.get('rot', 0))
        cr, sr = math.cos(rot), math.sin(rot)
        lx = (RX - cx) * cr + (RY - cy) * sr
        ly = -(RX - cx) * sr + (RY - cy) * cr
        ex, ey = lx / rx, ly / ry
        q2 = ex * ex + ey * ey
        inside = q2 <= 1
        q2c = np.clip(q2, 0, 1)
        nz = np.sqrt(1 - q2c)
        sq = np.sqrt(q2c)
        with np.errstate(invalid='ignore', divide='ignore'):
            k = np.where(q2 > 1e-9, sq / np.sqrt(np.maximum(q2, 1e-9)), 0)
        nlx, nly = ex * k, ey * k
        nx = nlx * cr - nly * sr; ny = nlx * sr + nly * cr
    elif sh.kind == 'poly':
        pts = g['pts']
        inside = poly_inside(RX, RY, pts)
        if sh.normal in ('bevel', 'auto'):
            dist, gx, gy = poly_edge(RX, RY, pts)
            w = sh.bevel
            q = np.clip(1 - dist / w, 0, 1) * 0.85
            nz = np.sqrt(1 - q * q)
            nx, ny = gx * q, gy * q
        else:
            nx = np.zeros_like(RX); ny = np.zeros_like(RX); nz = np.ones_like(RX)
    else:
        raise ValueError(sh.kind)
    if sh.normal == 'cylx' or sh.normal == 'cyly':
        # cylinder whose axis runs along rest y (cylx: curvature across x) or along rest x
        (bx0, by0), (bx1, by1) = g.get('span', ((0, 0), (1, 1)))
        if sh.normal == 'cylx':
            u = np.clip((RX - bx0) / max(bx1 - bx0, 1e-3) * 2 - 1, -1, 1)
            nx, ny = u * 0.9, np.zeros_like(u)
        else:
            u = np.clip((RY - by0) / max(by1 - by0, 1e-3) * 2 - 1, -1, 1)
            nx, ny = np.zeros_like(u), u * 0.9
        nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    elif isinstance(sh.normal, tuple):
        nx = np.full_like(RX, sh.normal[0]); ny = np.full_like(RX, sh.normal[1]); nz = np.full_like(RX, sh.normal[2])
    elif sh.normal == 'flat':
        nx = np.zeros_like(RX); ny = np.zeros_like(RX); nz = np.ones_like(RX)
    if sh.tilt != (0, 0):
        nx = nx + sh.tilt[0]; ny = ny + sh.tilt[1]
        n = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
        nx, ny, nz = nx / n, ny / n, nz / n
    # rest normals -> posed world (rotate in-plane by the bone transform)
    sa = 1 / math.sqrt(det)
    wx = (a * nx + b * ny) * sa
    wy = (c * nx + d * ny) * sa
    if a * d - b * c < 0:   # mirrored part
        pass
    return inside, wx, wy, nz


def shape_bbox(s):
    g = s.geo
    if s.kind == 'capsule':
        r = max(g['r0'], g.get('r1', g['r0']))
        xs = [g['p0'][0], g['p1'][0]]; ys = [g['p0'][1], g['p1'][1]]
        return min(xs) - r, min(ys) - r, max(xs) + r, max(ys) + r
    if s.kind == 'ellipse':
        r = max(g['rx'], g['ry'])
        return g['c'][0] - r, g['c'][1] - r, g['c'][0] + r, g['c'][1] + r
    xs = [p[0] for p in g['pts']]; ys = [p[1] for p in g['pts']]
    return min(xs), min(ys), max(xs), max(ys)


def poly_inside(X, Y, pts):
    inside = np.zeros(X.shape, bool)
    n = len(pts)
    j = n - 1
    for i in range(n):
        xi, yi = pts[i]; xj, yj = pts[j]
        cond = ((yi > Y) != (yj > Y))
        with np.errstate(divide='ignore', invalid='ignore'):
            xint = (xj - xi) * (Y - yi) / ((yj - yi) if yj != yi else 1e-9) + xi
        inside ^= cond & (X < xint)
        j = i
    return inside


def poly_edge(X, Y, pts):
    """distance to nearest edge and outward unit direction toward it"""
    best = np.full(X.shape, 1e9)
    gx = np.zeros(X.shape); gy = np.zeros(X.shape)
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
        vx, vy = x1 - x0, y1 - y0
        L2 = vx * vx + vy * vy or 1e-6
        t = np.clip(((X - x0) * vx + (Y - y0) * vy) / L2, 0, 1)
        cx, cy = x0 + t * vx, y0 + t * vy
        dx, dy = cx - X, cy - Y
        d = np.sqrt(dx * dx + dy * dy)
        m = d < best
        best = np.where(m, d, best)
        with np.errstate(invalid='ignore', divide='ignore'):
            gx = np.where(m, np.where(d > 1e-6, dx / d, 0), gx)
            gy = np.where(m, np.where(d > 1e-6, dy / d, 0), gy)
    return best, gx, gy


# ---------------------------------------------------------------- character
class Character:
    def __init__(self, skel, mats, outline='#140f17'):
        self.skel = skel
        self.mats = mats
        self.shapes = []
        self.outline = hexrgb(outline)
        self.lines = []        # decals drawn after shading: (bone, [(x,y)...], color, z)

    def add(self, bone, kind, mat, z, **kw):
        s = Shape(bone, kind, mat, z, **kw)
        self.shapes.append(s)
        return s

    def render(self, pose, box, extra=(), hide=(), light=None, outline=True, tint=None):
        """box: (x0, y0, w, h) art-pixel window in posed world coords. extra: extra shapes for this frame
        (already in posed world: bone None). Returns RGBA Image."""
        x0, y0, W, H = box
        bones = self.skel.solve(pose)
        X, Y = _sample_grid(x0, y0, W, H)
        zbuf = np.full(X.shape, -1e9)
        sid = np.full(X.shape, -1, np.int32)
        NX = np.zeros(X.shape); NY = np.zeros(X.shape); NZ = np.zeros(X.shape)
        shapes = [s for s in self.shapes if s.bone not in hide and s.group not in hide] + list(extra)
        zof = pose.get('z', {})
        GH, GW = X.shape
        for i, s in enumerate(shapes):
            M = bones[s.bone][0] if s.bone in bones else np.array([[1, 0, 0], [0, 1, 0]], float)
            z = s.z + zof.get(s.group, zof.get(s.bone, 0))
            bx0, by0, bx1, by1 = shape_bbox(s)
            cs = [apply(M, (bx0, by0)), apply(M, (bx1, by0)), apply(M, (bx0, by1)), apply(M, (bx1, by1))]
            px0 = min(c[0] for c in cs); px1 = max(c[0] for c in cs)
            py0 = min(c[1] for c in cs); py1 = max(c[1] for c in cs)
            i0 = max(0, int((px0 - x0) * SS) - 1); i1 = min(GW, int((px1 - x0) * SS) + 2)
            j0 = max(0, int((py0 - y0) * SS) - 1); j1 = min(GH, int((py1 - y0) * SS) + 2)
            if i1 <= i0 or j1 <= j0:
                continue
            Xs = X[j0:j1, i0:i1]; Ys = Y[j0:j1, i0:i1]
            inside, nx, ny, nz = shape_eval(s, M, Xs, Ys)
            zb = zbuf[j0:j1, i0:i1]
            m = inside & (z >= zb)
            zb[m] = z
            sid[j0:j1, i0:i1][m] = i
            NX[j0:j1, i0:i1][m] = nx[m]; NY[j0:j1, i0:i1][m] = ny[m]; NZ[j0:j1, i0:i1][m] = nz[m]
        # resolve per output pixel: majority coverage (top-most shape wins with >= 30% coverage)
        n = len(shapes)
        sidp = sid.reshape(H, SS, W, SS).transpose(0, 2, 1, 3).reshape(H, W, SS * SS)
        nxp = NX.reshape(H, SS, W, SS).transpose(0, 2, 1, 3).reshape(H, W, SS * SS)
        nyp = NY.reshape(H, SS, W, SS).transpose(0, 2, 1, 3).reshape(H, W, SS * SS)
        nzp = NZ.reshape(H, SS, W, SS).transpose(0, 2, 1, 3).reshape(H, W, SS * SS)
        counts = np.zeros((H, W, n + 1), np.int16)
        idx = np.where(sidp >= 0, sidp, n)
        for k in range(SS * SS):
            np.add.at(counts, (np.arange(H)[:, None], np.arange(W)[None, :], idx[..., k]), 1)
        counts = counts[..., :n]
        filled = counts.sum(-1)
        valid = filled >= SS * SS // 2
        best = counts.argmax(-1)
        zs = np.array([s.z + zof.get(s.group, zof.get(s.bone, 0)) for s in shapes]) if n else np.zeros(0)
        zm = np.where(counts > 0, zs[None, None, :], -1e9)
        top = zm.argmax(-1)
        topc = np.take_along_axis(counts, top[..., None], -1)[..., 0]
        win = np.where(topc >= SS * SS * 0.30, top, best)
        sel = sidp == win[..., None]
        cnt = np.maximum(sel.sum(-1), 1)
        nx = (nxp * sel).sum(-1) / cnt; ny = (nyp * sel).sum(-1) / cnt; nz = (nzp * sel).sum(-1) / cnt
        nn = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
        nx, ny, nz = nx / nn, ny / nn, nz / nn
        L = light if light is not None else LIGHT
        dif = np.maximum(0, nx * L[0] + ny * L[1] + nz * L[2])
        rimv = np.maximum(0, nx * RIM[0] + ny * RIM[1] + nz * RIM[2]) * (1 - nz)
        refl_z = 2 * (nx * L[0] + ny * L[1] + nz * L[2]) * nz - L[2]
        out = np.zeros((H, W, 4), np.uint8)
        pid = np.where(valid, win, -1)
        yy, xx = np.mgrid[0:H, 0:W]
        for i, s in enumerate(shapes):
            m = pid == i
            if not m.any():
                continue
            mat = self.mats[s.mat]
            if s.flat_shade is not None:
                k = np.full(m.sum(), s.flat_shade)
            else:
                v = mat.amb + (1 - mat.amb) * dif[m] - s.dim + rimv[m] * mat.rim * 2.2
                if mat.spec > 0:
                    v = v + mat.spec * np.maximum(0, refl_z[m]) ** mat.shine
                v = np.minimum(v, 1.2)
                k = np.searchsorted(np.array(mat.cut), v, side='right')
                if mat.dither:
                    cuts = np.array([-9] + list(mat.cut))
                    near = (k > 0) & (v - cuts[k] < 0.035) & (((xx[m] + yy[m]) & 1) == 1)
                    k = k - near
            ramp = np.array(mat.ramp, np.uint8)
            cols = ramp[np.clip(k, 0, len(ramp) - 1)]
            if tint is not None and s.group in tint:
                cols[:] = tint[s.group]
            out[m, :3] = cols
            out[m, 3] = 255
        self._post(out, pid, shapes, outline, zs)
        return Image.fromarray(out, 'RGBA')

    def _post(self, out, pid, shapes, outline, zs):
        H, W = pid.shape
        # orphan cleanup: a pixel whose 4 neighbours (same shape) agree on another colour
        col = out[..., :3].astype(np.int32)
        key = col[..., 0] * 65536 + col[..., 1] * 256 + col[..., 2]
        P = np.pad(pid, 1, constant_values=-1)
        K = np.pad(key, 1, constant_values=-1)
        up, dn, lf, rt = (slice(0, -2), slice(1, -1)), (slice(2, None), slice(1, -1)), (slice(1, -1), slice(0, -2)), (slice(1, -1), slice(2, None))
        same = (pid >= 0)
        for s_ in (up, dn, lf, rt):
            same &= P[s_] == pid
        agree = (K[up] == K[dn]) & (K[dn] == K[lf]) & (K[lf] == K[rt]) & (K[up] != key)
        fix = same & agree
        if fix.any():
            src = np.pad(out[..., :3], ((1, 1), (1, 1), (0, 0)))[0:-2, 1:-1]
            out[fix, :3] = src[fix]
        # inner depth lines: pixel of a lower group touching a higher, line-casting group
        groups = {}
        gid = np.array([groups.setdefault(s.group, len(groups)) for s in shapes]) if shapes else np.zeros(0, int)
        lines = np.array([s.line for s in shapes]) if shapes else np.zeros(0, bool)
        G = np.where(pid >= 0, gid[np.maximum(pid, 0)], -1)
        Z = np.where(pid >= 0, zs[np.maximum(pid, 0)], -1e9)
        LN = np.where(pid >= 0, lines[np.maximum(pid, 0)], False)
        Gp = np.pad(G, 1, constant_values=-1); Zp = np.pad(Z, 1, constant_values=-1e9); Lp = np.pad(LN, 1, constant_values=False)
        mark = np.zeros((H, W), bool)
        for s_ in (up, dn, lf, rt):
            mark |= (pid >= 0) & (Gp[s_] >= 0) & (Gp[s_] != G) & (Zp[s_] > Z + 0.5) & Lp[s_]
        if mark.any():
            for i, s in enumerate(shapes):
                m = mark & (pid == i)
                if m.any():
                    mt = self.mats[s.mat]
                    out[m, :3] = mt.outline or mt.ramp[0]
        if outline:
            a = out[..., 3] > 0
            pad = np.pad(a, 1)
            nbr = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
            edge = nbr & ~a
            out[edge, :3] = self.outline
            out[edge, 3] = 255


def trim_box(imgs):
    """common bounding box of a list of RGBA images"""
    bb = None
    for im in imgs:
        b = im.getbbox()
        if not b:
            continue
        bb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
    return bb


# ---------------------------------------------------------------- animation
def lerp(a, b, t):
    return a + (b - a) * t


def ease(t, kind='io'):
    if kind == 'lin':
        return t
    if kind == 'in':
        return t * t
    if kind == 'out':
        return 1 - (1 - t) * (1 - t)
    return t * t * (3 - 2 * t)


def blend(p0, p1, t):
    out = {}
    keys = set(p0) | set(p1)
    for k in keys:
        if k in ('z', 'scale', 'fx'):
            src = p1 if t >= 0.5 else p0
            if k in src:
                out[k] = src[k]
            continue
        a = p0.get(k, (0, 0) if k == 'root' else 0.0)
        b = p1.get(k, (0, 0) if k == 'root' else 0.0)
        if k == 'root':
            out[k] = (lerp(a[0], b[0], t), lerp(a[1], b[1], t))
        else:
            out[k] = lerp(a, b, t)
    if 'scale' in p0 or 'scale' in p1:
        s0 = p0.get('scale', {}); s1 = p1.get('scale', {})
        sc = {}
        for k in set(s0) | set(s1):
            a = s0.get(k, (1, 1)); b = s1.get(k, (1, 1))
            sc[k] = (lerp(a[0], b[0], t), lerp(a[1], b[1], t))
        out['scale'] = sc
    return out


def sample(keys, t, loop=False, total=None):
    """keys: list of (time, pose, ease). t in seconds."""
    if loop and total:
        t = t % total
    if t <= keys[0][0]:
        return dict(keys[0][1])
    for i in range(len(keys) - 1):
        t0, p0 = keys[i][0], keys[i][1]
        t1, p1 = keys[i + 1][0], keys[i + 1][1]
        if t0 <= t <= t1:
            e = keys[i + 1][2] if len(keys[i + 1]) > 2 else 'io'
            u = (t - t0) / max(t1 - t0, 1e-6)
            return blend(p0, p1, ease(u, e))
    if loop and total:
        t0, p0 = keys[-1][0], keys[-1][1]
        p1 = keys[0][1]
        u = (t - t0) / max(total - t0, 1e-6)
        return blend(p0, p1, ease(u, 'io'))
    return dict(keys[-1][1])
