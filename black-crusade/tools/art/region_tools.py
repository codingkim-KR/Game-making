# Helpers for tools/art/regions.py: palette PNG output, tiling-crop search, review / kit contact
# sheets and a mock 480x270 scene that bakes terrain the way js/view/terrain.js does.
import json, os
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
WORK = os.environ.get('BC_WORK', '/tmp/regions_work')
LUMA = np.array([0.30, 0.59, 0.11], np.float32)


# ---------------------------------------------------------------- palette PNG
def save_png(img, path):
    """Save an RGBA image as an 8-bit palette PNG (binary alpha -> tRNS) when it has <= 256
    distinct colours, else as RGBA. The images here are already quantised, so this is lossless."""
    a = np.array(img.convert('RGBA'))
    tr = a[..., 3] < 128
    a[..., 3] = 255
    a[tr] = 0
    h, w, _ = a.shape
    flat = np.ascontiguousarray(a).view(np.uint32).reshape(-1)
    cols, inv = np.unique(flat, return_inverse=True)
    if len(cols) > 256:
        Image.fromarray(a, 'RGBA').save(path, optimize=True)
        return 'RGBA'
    pal = cols.view(np.uint8).reshape(-1, 4)
    # transparent entry (if any) first, so the tRNS chunk is one byte long
    order = np.argsort(pal[:, 3], kind='stable')
    rank = np.empty_like(order); rank[order] = np.arange(len(order))
    pal = pal[order]
    idx = rank[inv].reshape(h, w).astype(np.uint8)
    p = Image.fromarray(idx, 'P')
    p.putpalette(pal[:, :3].reshape(-1).tolist())
    kw = {}
    if (pal[:, 3] < 255).any():
        kw['transparency'] = bytes(pal[:, 3].tolist())
    p.save(path, optimize=True, **kw)
    return 'P%d' % len(pal)


# ---------------------------------------------------------------- tiling crop search
def _f(rgba):
    a = np.asarray(rgba).astype(np.float32)
    return a[..., :3], a[..., 3] > 127


def _integral(m):
    s = np.zeros((m.shape[0] + 1, m.shape[1] + 1), np.int32)
    s[1:, 1:] = np.cumsum(np.cumsum(m.astype(np.int32), 0), 1)
    return s


def search_face(rgba, widths=range(48, 129, 4), heights=range(32, 97, 4), top=6, region=None):
    """Crops (x, y, w, h) that tile in both directions: the column w to the right of the crop's
    left edge (and the row h below its top edge) should repeat the edge, so the pattern seams
    fall on matching mortar lines. Returns best non-overlapping candidates [(cost, rect)]."""
    A, M = _f(rgba)
    H, W = M.shape
    if region:
        rx, ry, rw, rh = region
        Mr = np.zeros_like(M); Mr[ry:ry + rh, rx:rx + rw] = M[ry:ry + rh, rx:rx + rw]; M = Mr
    holes = _integral(~M)
    lum = A @ LUMA
    res = []
    for w in widths:
        if w + 2 >= W:
            continue
        dx = np.abs(A[:, :W - w - 1] - A[:, w:W - 1]).sum(-1)
        dx = dx[:, :-1] + dx[:, 1:]  # 2-px band
        cx = np.vstack([np.zeros((1, dx.shape[1]), np.float32), np.cumsum(dx, 0)])
        for h in heights:
            if h + 2 >= H:
                continue
            dy = np.abs(A[:H - h - 1] - A[h:H - 1]).sum(-1)
            dy = dy[:-1] + dy[1:]
            cy = np.hstack([np.zeros((dy.shape[0], 1), np.float32), np.cumsum(dy, 1)])
            ny, nx = H - h - 2, W - w - 2
            ex = (cx[h:h + ny, :nx] - cx[:ny, :nx]) / (2 * h)
            ey = (cy[:ny, w:w + nx] - cy[:ny, :nx]) / (2 * w)
            hole = holes[h + 2:h + 2 + ny, w + 2:w + 2 + nx] - holes[:ny, w + 2:w + 2 + nx] - holes[h + 2:h + 2 + ny, :nx] + holes[:ny, :nx]
            cost = (ex + ey) / 2 - 0.04 * np.sqrt(w * h)
            cost[hole > 0] = 1e9
            cost = cost[::2, ::2]
            k = np.argsort(cost, axis=None)[:40]
            for i in k:
                yy, xx = np.unravel_index(i, cost.shape)
                c = cost[yy, xx]
                if c < 1e8:
                    res.append((float(c), (int(xx * 2), int(yy * 2), w, h)))
    res.sort()
    out = []
    for c, r in res:
        if all(_overlap(r, o) < 0.3 for _, o in out):
            # texture check: reject near-flat areas
            x, y, w, h = r
            if lum[y:y + h, x:x + w].std() < 6:
                continue
            out.append((c, r))
        if len(out) >= top:
            break
    return out


def search_strip(rgba, hs=(8,), periods=range(48, 161, 2), extra=0, top=6, need_edge=True, region=None):
    """Horizontal strips (x, y, P+extra, h) that wrap with period P (column x+P repeats column x).
    need_edge: prefer strips whose top sits on an open edge or a strong light->dark step."""
    A, M = _f(rgba)
    H, W = M.shape
    if region:
        rx, ry, rw, rh = region
        Mr = np.zeros_like(M); Mr[ry:ry + rh, rx:rx + rw] = M[ry:ry + rh, rx:rx + rw]; M = Mr
    holes = _integral(~M)
    lum = A @ LUMA
    res = []
    for h in hs:
        for P in periods:
            wtot = P + extra
            if wtot + 2 >= W:
                continue
            dx = np.abs(A[:, :W - P - 1] - A[:, P:W - 1]).sum(-1)
            dx = dx[:, :-1] + dx[:, 1:]
            cx = np.vstack([np.zeros((1, dx.shape[1]), np.float32), np.cumsum(dx, 0)])
            ny = H - h - 1
            nx = min(dx.shape[1], W - wtot - 1)
            if nx <= 0 or ny <= 2:
                continue
            ex = (cx[h:h + ny, :nx] - cx[:ny, :nx]) / (2 * h)
            hole = holes[h:h + ny, wtot:wtot + nx] - holes[:ny, wtot:wtot + nx] - holes[h:h + ny, :nx] + holes[:ny, :nx]
            cost = ex.copy()
            cost[hole > 0] = 1e9
            if need_edge:
                # light top rows over a darker base row reads as a coping/beam edge
                lt = np.vstack([lum[1:], lum[-1:]])
                rowm = np.cumsum(np.hstack([np.zeros((H, 1), np.float32), lum]), 1)
                rowmean = (rowm[:, wtot:wtot + nx] - rowm[:, :nx]) / wtot
                top_l = rowmean[:ny]
                above = np.vstack([np.full((1, nx), 255, np.float32), rowmean[:ny - 1]])
                op_above = np.vstack([np.zeros((1, W)), M[:-1]]).astype(np.float32)
                oc = np.cumsum(np.hstack([np.zeros((H, 1), np.float32), op_above]), 1)
                open_above = 1 - (oc[:ny, wtot:wtot + nx] - oc[:ny, :nx]) / wtot
                bot_l = rowmean[h - 1:h - 1 + ny]
                cost = cost - 0.25 * np.clip(top_l - bot_l, 0, 60) - 20 * open_above - 0.1 * np.clip(top_l - above, 0, 80)
            k = np.argsort(cost, axis=None)[:30]
            for i in k:
                yy, xx = np.unravel_index(i, cost.shape)
                if cost[yy, xx] < 1e8:
                    res.append((float(cost[yy, xx]), (int(xx), int(yy), wtot, h)))
    res.sort()
    out = []
    for c, r in res:
        if all(_overlap(r, o) < 0.2 and abs(r[1] - o[1]) > 3 for _, o in out):
            out.append((c, r))
        if len(out) >= top:
            break
    return out


def _overlap(a, b):
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[0] + a[2], b[0] + b[2]), min(a[1] + a[3], b[1] + b[3])
    if x1 <= x0 or y1 <= y0:
        return 0.0
    return (x1 - x0) * (y1 - y0) / min(a[2] * a[3], b[2] * b[3])


def mid_seam(rgba, minfrac=0.6):
    """Best horizontal sub-range [x0, x1) of the mid layer whose wrap seam (col x1 vs col x0)
    matches in alpha and colour, with a small bias toward wide ranges. Returns (x0, x1, cost)."""
    A, M = _f(rgba)
    H, W = M.shape
    best = (0, W, 1e9)
    for x0 in range(0, int(W * (1 - minfrac)) + 1):
        for x1 in range(x0 + int(W * minfrac), W):
            # the strip [x0, x1) wraps: column x0 follows column x1-1, so it should match column x1
            ma, mb = M[:, x0], M[:, x1]
            al = (ma != mb).mean()
            both = ma & mb
            col = (np.abs(A[both, x0] - A[both, x1]).sum(-1).sum() / max(1, H)) / 100.0 if both.any() else 0
            c = al * 3 + col + 0.6 * (1 - (x1 - x0) / W)
            if c < best[2]:
                best = (x0, x1, c)
    return best


# ---------------------------------------------------------------- review images
def font():
    from PIL import ImageFont
    try:
        return ImageFont.load_default(size=11)
    except TypeError:
        return ImageFont.load_default()


def grid_view(rgba, zoom=2, step=16, label=32, rects=(), title=None, bg=(255, 0, 255), box=None):
    ox = oy0 = 0
    if box:
        rgba = rgba.crop(box); ox, oy0 = box[0], box[1]
        rects = [(n, (r[0] - ox, r[1] - oy0, r[2], r[3])) for n, r in rects]
    im = rgba.convert('RGBA')
    W, H = im.size
    base = Image.new('RGBA', im.size, bg + (255,))
    base.alpha_composite(im)
    big = base.resize((W * zoom, H * zoom), Image.NEAREST)
    pad = 18
    out = Image.new('RGB', (W * zoom + pad, H * zoom + pad + (14 if title else 0)), (20, 20, 20))
    oy = pad + (14 if title else 0)
    out.paste(big.convert('RGB'), (pad, oy))
    d = ImageDraw.Draw(out, 'RGBA')
    f = font()
    if title:
        d.text((2, 0), title, fill=(255, 255, 255), font=f)
    for x in range(0, W + 1):
        X = x + ox
        if X % step:
            continue
        c = (255, 255, 0, 110) if X % label == 0 else (0, 255, 255, 45)
        d.line([(pad + x * zoom, oy), (pad + x * zoom, oy + H * zoom)], fill=c)
        if X % label == 0:
            d.text((pad + x * zoom + 1, oy - 12), str(X), fill=(255, 255, 0), font=f)
    for y in range(0, H + 1):
        Y = y + oy0
        if Y % step:
            continue
        c = (255, 255, 0, 110) if Y % label == 0 else (0, 255, 255, 45)
        d.line([(pad, oy + y * zoom), (pad + W * zoom, oy + y * zoom)], fill=c)
        if Y % label == 0:
            d.text((0, oy + y * zoom + 1), str(Y), fill=(255, 255, 0), font=f)
    cols = [(255, 60, 60), (60, 255, 60), (80, 160, 255), (255, 160, 0), (255, 255, 255), (200, 80, 255)]
    for i, (name, r) in enumerate(rects):
        x, y, w, h = r
        c = cols[i % len(cols)]
        d.rectangle([pad + x * zoom, oy + y * zoom, pad + (x + w) * zoom - 1, oy + (y + h) * zoom - 1], outline=c + (255,), width=2)
        d.text((pad + x * zoom + 3, oy + y * zoom + 2), name, fill=c + (255,), font=f)
    return out


def hstack(ims, gap=6, bg=(20, 20, 20)):
    W = sum(i.size[0] for i in ims) + gap * (len(ims) - 1)
    H = max(i.size[1] for i in ims)
    out = Image.new('RGB', (W, H), bg)
    x = 0
    for i in ims:
        out.paste(i.convert('RGB'), (x, 0)); x += i.size[0] + gap
    return out


def vstack(ims, gap=6, bg=(20, 20, 20)):
    W = max(i.size[0] for i in ims)
    H = sum(i.size[1] for i in ims) + gap * (len(ims) - 1)
    out = Image.new('RGB', (W, H), bg)
    y = 0
    for i in ims:
        out.paste(i.convert('RGB'), (0, y)); y += i.size[1] + gap
    return out


def kit_sheet(pieces, title, width=900, zoom=2):
    """labelled contact sheet of (name, RGBA) pieces on a neutral checker, zoomed."""
    f = font()
    x = y = 6
    rowh = 0
    pos = []
    for n, im in pieces:
        w, h = im.size[0] * zoom, im.size[1] * zoom
        tw = max(w, 7 * len(n) + 4)
        if x + tw + 6 > width:
            x = 6; y += rowh + 20; rowh = 0
        pos.append((x, y, n, im))
        x += tw + 10; rowh = max(rowh, h)
    H = y + rowh + 26 + 14
    out = Image.new('RGB', (width, H), (40, 40, 46))
    d = ImageDraw.Draw(out)
    d.text((4, H - 14), title, fill=(255, 255, 255), font=f)
    for x, y, n, im in pos:
        w, h = im.size[0] * zoom, im.size[1] * zoom
        chk = Image.new('RGB', (w, h), (92, 92, 100))
        cd = ImageDraw.Draw(chk)
        for yy in range(0, h, 8):
            for xx in range(0, w, 8):
                if (xx // 8 + yy // 8) % 2:
                    cd.rectangle([xx, yy, xx + 7, yy + 7], fill=(120, 120, 128))
        chk.paste(im.resize((w, h), Image.NEAREST), (0, 0), im.resize((w, h), Image.NEAREST))
        out.paste(chk, (x, y + 14))
        d.text((x, y), '%s %dx%d' % (n, im.size[0], im.size[1]), fill=(255, 230, 120), font=f)
    return out


# ---------------------------------------------------------------- mock scene (terrain.js port)
T = 16
BAYER = np.array([0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5], np.float32).reshape(4, 4)


def mock_room():
    w, h = 30, 17
    t = np.zeros((h, w), np.uint8)  # 0 empty 1 solid 2 plat
    t[13:, :] = 1
    t[10:13, 0:6] = 1
    t[5:13, 26:30] = 1
    t[7:9, 10:14] = 1
    t[9, 17:22] = 2
    return t


def bake_terrain(t, face, cap, plat, deep):
    h, w = t.shape
    W, H = w * T, h * T
    out = np.zeros((H, W, 4), np.float32)
    solid = (t == 1)
    S = lambda x, y: (0 <= x < w and 0 <= y < h and solid[y, x])
    F = np.asarray(face.convert('RGBA')).astype(np.float32)
    fh, fw = F.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    pat = F[yy % fh, xx % fw]
    sm = np.kron(solid, np.ones((T, T), bool))
    out[sm] = pat[sm]
    out[sm, 3] = 255
    # darkness by distance from open space
    dist = np.full((h, w), 99, np.int32)
    q = []
    for y in range(h):
        for x in range(w):
            if not solid[y, x]:
                dist[y, x] = 0; q.append((x, y))
    i = 0
    while i < len(q):
        x, y = q[i]; i += 1
        for ax, ay in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + ax, y + ay
            if 0 <= nx < w and 0 <= ny < h and dist[ny, nx] > dist[y, x] + 1:
                dist[ny, nx] = dist[y, x] + 1; q.append((nx, ny))
    av = np.select([dist <= 1, dist == 2, dist == 3], [0.0, 0.45, 0.78], 0.94).astype(np.float32)
    big = np.asarray(Image.fromarray((av * 255).astype(np.uint8), 'L').resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    th = (BAYER[yy & 3, xx & 3] + 0.5) / 16
    lv = big * 3
    base = np.floor(lv)
    L = np.minimum(3, base + ((lv - base) > th)).astype(np.int32)
    da = np.array([0, 120, 205, 245], np.float32)[L] / 255
    dc = np.array(deep, np.float32)
    m = sm
    out[m, :3] = out[m, :3] * (1 - da[m, None]) + dc * da[m, None]
    ol = np.array([max(0, c - 10) for c in deep] + [255], np.float32)
    for y in range(h):
        for x in range(w):
            if not solid[y, x]:
                continue
            X, Y = x * T, y * T
            if not S(x, y - 1): out[Y, X:X + T] = ol
            if not S(x, y + 1): out[Y + T - 1, X:X + T] = ol
            if not S(x - 1, y): out[Y:Y + T, X] = ol
            if not S(x + 1, y): out[Y:Y + T, X + T - 1] = ol
    for y in range(1, h):
        for x in range(w):
            if not solid[y, x] and solid[y - 1, x]:
                blend(out, x * T, y * T, T, 3, dc, 0.35)
    if cap is not None:
        C = np.asarray(cap.convert('RGBA')).astype(np.float32)
        ch, cw = C.shape[:2]
        for y in range(h):
            x = 0
            while x < w:
                if solid[y, x] and not S(x, y - 1):
                    x1 = x
                    while x1 < w and solid[y, x1] and not S(x1, y - 1):
                        x1 += 1
                    X0, X1 = x * T, x1 * T
                    off = (x * 37 + y * 11) % cw
                    X = X0
                    while X < X1:
                        sw = min(cw - off, X1 - X)
                        paste_rgba(out, C[:, off:off + sw], X, y * T - 2)
                        X += sw; off = 0
                    fill(out, X0 - 1, y * T - 2, 1, ch, ol)
                    fill(out, X1, y * T - 2, 1, ch, ol)
                    fill(out, X0, y * T - 3, X1 - X0, 1, ol)
                    x = x1
                else:
                    x += 1
    P = np.asarray(plat.convert('RGBA')).astype(np.float32)
    ph, pw = P.shape[:2]
    for y in range(h):
        for x in range(w):
            if t[y, x] != 2:
                continue
            X, Y = x * T, y * T
            sx = (x * 16) % max(1, pw - T)
            paste_rgba(out, P[:, sx:sx + T], X, Y)
            fill(out, X, Y - 1, T, 1, ol); fill(out, X, Y + ph, T, 1, ol)
            if x == 0 or t[y, x - 1] != 2: fill(out, X - 1, Y - 1, 1, ph + 2, ol)
            if x == w - 1 or t[y, x + 1] != 2: fill(out, X + T, Y - 1, 1, ph + 2, ol)
    return out


def fill(out, x, y, w, h, c):
    H, W = out.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 > x0 and y1 > y0:
        out[y0:y1, x0:x1] = c


def blend(out, x, y, w, h, c, a):
    H, W = out.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 > x0 and y1 > y0:
        r = out[y0:y1, x0:x1]
        r[..., :3] = r[..., :3] * (1 - a) + np.array(c) * a
        r[..., 3] = 255 - (255 - r[..., 3]) * (1 - a)


def paste_rgba(out, src, x, y):
    H, W = out.shape[:2]
    sh, sw = src.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + sw), min(H, y + sh)
    if x1 <= x0 or y1 <= y0:
        return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]
    d = out[y0:y1, x0:x1]
    a = s[..., 3:4] / 255
    d[..., :3] = s[..., :3] * a + d[..., :3] * (1 - a)
    d[..., 3:4] = s[..., 3:4] + d[..., 3:4] * (1 - a)


def hero_image():
    d = json.load(open(os.path.join(ROOT, 'assets', 'sprites', 'erne_long.json')))
    fr = d['frames']['idle/0']
    sheet = Image.open(os.path.join(ROOT, 'assets', 'sprites', 'erne_long.png')).convert('RGBA')
    f = fr['frame']; ss = fr['spriteSourceSize']; src = fr['sourceSize']
    can = Image.new('RGBA', (src['w'], src['h']))
    can.paste(sheet.crop((f['x'], f['y'], f['x'] + f['w'], f['y'] + f['h'])), (ss['x'], ss['y']))
    return can, (48, 80)


def mock_scene(regdir, kit_show=()):
    """compose a 480x270 scene from an exported region folder"""
    meta = json.load(open(os.path.join(regdir, 'region.json')))
    VW, VH = 480, 270
    sky = tuple(meta['sky'])
    can = Image.new('RGBA', (VW, VH), sky + (255,))
    far = Image.open(os.path.join(regdir, 'far.png')).convert('RGBA')
    can.alpha_composite(far, (0, -max(0, (far.size[1] - VH)) // 2)) if far.size[1] >= VH else can.alpha_composite(far, (0, 0))
    mid = Image.open(os.path.join(regdir, 'mid.png')).convert('RGBA')
    if meta.get('mid', True) and mid.size[0] > 1:
        y = VH - 18 - mid.size[1]
        x = 0
        while x < VW:
            tmp = Image.new('RGBA', (VW, VH))
            tmp.paste(mid, (x, y))
            can.alpha_composite(tmp)
            x += mid.size[0]
    t = mock_room()
    face = Image.open(os.path.join(regdir, 'face.png'))
    cap = Image.open(os.path.join(regdir, 'cap.png'))
    plat = Image.open(os.path.join(regdir, 'plat.png'))
    ter = bake_terrain(t, face, cap, plat, meta['deep'])
    # kit props standing on the floor, behind the hero
    kit = os.path.join(regdir, 'kit.png')
    if kit_show and os.path.exists(kit):
        katlas = Image.open(kit).convert('RGBA')
        kj = json.load(open(os.path.join(regdir, 'kit.json')))['frames']
        xs = 300
        for n in kit_show:
            if n not in kj:
                continue
            f = kj[n]['frame']
            p = katlas.crop((f['x'], f['y'], f['x'] + f['w'], f['y'] + f['h']))
            paste_rgba(ter, np.asarray(p).astype(np.float32), xs, 208 - f['h'])
            xs += f['w'] + 8
    terr = Image.fromarray(ter.clip(0, 255).astype(np.uint8), 'RGBA').crop((0, 0, VW, VH))
    can.alpha_composite(terr)
    hero, anc = hero_image()
    can.alpha_composite(hero, (240 - anc[0], 208 - anc[1]))
    can.alpha_composite(hero.transpose(Image.FLIP_LEFT_RIGHT), (300 - (108 - anc[0]), 144 - anc[1]))
    return can.convert('RGB')


def tile_preview(mat, rects, n=3, zoom=2):
    """each candidate face rect tiled n x n (zoomed), labelled - for judging repetition"""
    tiles = []
    for r in rects:
        c = mat.crop((r[0], r[1], r[0] + r[2], r[1] + r[3])).convert('RGBA')
        t = Image.new('RGBA', (r[2] * n, r[3] * n))
        for i in range(n):
            for j in range(n):
                t.paste(c, (i * r[2], j * r[3]))
        t = t.resize((t.size[0] * zoom, t.size[1] * zoom), Image.NEAREST)
        lab = Image.new('RGB', (t.size[0], t.size[1] + 14), (20, 20, 20))
        lab.paste(t.convert('RGB'), (0, 14))
        ImageDraw.Draw(lab).text((2, 0), str(r), fill=(255, 255, 0), font=font())
        tiles.append(lab)
    return hstack(tiles)
