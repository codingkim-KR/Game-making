# Dialogue portraits (32x32), built from simple shapes plus hand-placed eye/mouth grids, then outlined.
import math
from PIL import Image
from pal import *

W = 32


def new():
    return Image.new('RGBA', (W, W), CLEAR)


def ell(cv, cx, cy, rx, ry, col, pred=None):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1 and (pred is None or pred(x, y)):
                cv.put(x, y, col)


def stamp(cv, ox, oy, rows, cmap, mirror=False):
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            c = cmap.get(ch)
            if c:
                xx = (len(r) - 1 - x) if mirror else x
                cv.put(ox + xx, oy + y, c)


# eye grids (left eye; right eye is mirrored). 4 wide x 5 tall
EYES = {
    'normal': ["kkkk", "kEEk", "kwEk", "kEEk", ".kk."],
    'smile': ["....", ".kk.", "k..k", "....", "...."],
    'sad': ["...k", "kkk.", "kwEk", "kEEk", ".kk."],
    'surprise': [".kk.", "kwEk", "kEEk", "kEEk", ".kk."],
    'determined': ["kk..", ".kkk", "kwEk", "kEEk", ".kk."],
    'closed': ["....", "....", "kkkk", ".kk.", "...."],
    'cry': ["...k", "kkk.", "kwEk", "kEEk", "tkkt"],
}
MOUTH = {
    'normal': ["....", ".mm.", "...."],
    'smile': ["m..m", ".mm.", "...."],
    'sad': ["....", ".mm.", "m..m"],
    'surprise': [".mm.", "mMMm", ".mm."],
    'determined': ["....", "mmmm", "...."],
    'closed': ["....", ".mm.", "...."],
    'cry': [".mm.", "mMMm", "...."],
}


def hanui(expr):
    img = new()
    cv = Canvas(img)
    HAIR, HAIRH, HAIRD = NAVY, INDIGO, INK2
    # back hair (bob)
    ell(cv, 16, 14, 11.5, 12.5, HAIR)
    for y in range(14, 27):
        for x in range(4, 28):
            if x < 8 or x > 23:
                cv.put(x, y, HAIR)
    # coat + scarf
    for y in range(26, 32):
        for x in range(3, 29):
            if abs(x + 0.5 - 16) < 9 + (y - 26) * 1.4:
                cv.put(x, y, BLUE if x < 20 else INDIGO)
    ell(cv, 16, 27, 8, 3, SCARLET)
    for (x, y) in ((12, 26), (13, 27), (19, 26), (20, 27)):
        cv.put(x, y, CRIMSON)
    stamp(cv, 14, 27, ["rRRr", ".rr.", ".RR.", "..R."], {'r': SCARLET, 'R': CRIMSON})
    cv.hline(10, 12, 26, ORANGE)
    # neck
    cv.rect(14, 23, 4, 3, SKIN2)
    # face
    ell(cv, 16, 16.5, 8, 8.5, SKIN)
    for y in range(9, 26):
        for x in range(7, 26):
            if cv.get(x, y) == SKIN and (x > 21 and y > 17):
                cv.put(x, y, SKIN2)
    # bangs: per-column bottom edge
    bottoms = [12, 12, 12, 13, 12, 11, 12, 13, 12, 11, 10, 11, 12, 11, 10, 11, 12, 13, 12, 12]
    for i, b in enumerate(bottoms):
        x = 6 + i
        for y in range(3, b):
            if cv.get(x, y)[3] or y > 5:
                cv.put(x, y, HAIR)
    # side locks
    for y in range(11, 26):
        cv.put(7, y, HAIR); cv.put(8, y, HAIR if y < 23 else CLEAR)
        cv.put(24, y, HAIR); cv.put(23, y, HAIR if y < 23 else CLEAR)
    # hair shine
    for (x, y) in ((10, 5), (11, 5), (12, 4), (13, 4), (14, 4), (9, 6), (10, 6), (15, 4), (11, 8), (12, 8)):
        cv.put(x, y, HAIRH)
    for x in range(8, 24):
        if hash2(x, 9, 3) > 0.6:
            cv.put(x, 9, HAIRD)
    # hairpin (little gold moon)
    stamp(cv, 20, 5, [".yy", "yy.", "yy.", ".yy"], {'y': GOLD})
    # eyes
    cmap = {'k': INK, 'E': INDIGO, 'w': WHITE, 't': SKY}
    stamp(cv, 10, 14, EYES[expr], cmap)
    stamp(cv, 18, 14, EYES[expr], cmap, mirror=True)
    # blush + mouth
    if expr != 'sad':
        for x in (9, 10, 21, 22):
            cv.put(x, 19 + (1 if expr in ('normal', 'smile') else 0), CORAL)
    stamp(cv, 14, 21, MOUTH[expr], {'m': WINE, 'M': BLOOD})
    if expr == 'cry':
        for y in range(19, 23):
            cv.put(10, y, SKY); cv.put(21, y, SKY)
    outline(img, INK)
    return img


def grandpa(expr):
    img = new()
    cv = Canvas(img)
    # coat
    for y in range(24, 32):
        for x in range(2, 30):
            if abs(x + 0.5 - 16) < 10 + (y - 24) * 1.2:
                cv.put(x, y, TEALD if x < 19 else INK2)
    cv.rect(15, 26, 2, 6, INK2)
    cv.put(13, 28, GOLD); cv.put(13, 30, GOLD); cv.put(18, 28, GOLD); cv.put(18, 30, GOLD)
    # face
    ell(cv, 16, 15, 7.5, 8, SKIN)
    for y in range(8, 24):
        for x in range(8, 25):
            if cv.get(x, y) == SKIN and x > 20:
                cv.put(x, y, SKIN2)
    # side hair & beard
    for y in range(10, 20):
        for x in (7, 8, 23, 24):
            cv.put(x, y, MIST if x in (7, 24) else FOG)
    ell(cv, 16, 22, 7.5, 5.5, MIST, lambda x, y: y >= 18)
    for (x, y) in ((12, 19), (13, 19), (18, 19), (19, 19), (14, 18), (15, 18), (16, 18), (17, 18)):
        cv.put(x, y, WHITE)
    for (x, y) in ((11, 22), (14, 24), (17, 23), (20, 22), (16, 26)):
        cv.put(x, y, FOG)
    # cap
    for y in range(3, 9):
        for x in range(6, 26):
            if abs(x + 0.5 - 16) < 9 - (8 - y) * 0.2:
                cv.put(x, y, NAVY)
    cv.hline(6, 25, 9, INK2); cv.hline(5, 26, 10, INK2)
    cv.hline(8, 23, 4, INDIGO)
    stamp(cv, 14, 5, [".yy.", "yyyy", ".yy."], {'y': GOLD})
    # brows + eyes
    cmap = {'k': INK, 'E': INK2, 'w': WHITE, 't': SKY}
    e = {'smile': 'smile', 'sad': 'sad', 'closed': 'closed', 'normal': 'normal', 'surprise': 'surprise'}[expr]
    stamp(cv, 10, 12, EYES[e], cmap)
    stamp(cv, 18, 12, EYES[e], cmap, mirror=True)
    cv.hline(10, 13, 11, MIST); cv.hline(18, 21, 11, MIST)
    # nose
    cv.put(16, 16, SKIN2); cv.put(15, 17, SKIN2)
    if expr == 'smile':
        cv.hline(14, 17, 20, ROSE)
    outline(img, INK)
    return img


def bandi(expr):
    img = new()
    cv = Canvas(img)
    # flame-shaped spirit
    for y in range(32):
        for x in range(32):
            t = (y - 4) / 24
            if t < 0 or t > 1:
                continue
            w = math.sin(t * math.pi * 0.85 + 0.25) * 10 * (0.4 + 0.6 * t)
            cx = 16 + math.sin(t * 5) * (1 - t) * 2
            d = abs(x + 0.5 - cx)
            if d < w:
                k = d / w
                col = WHITE if k < 0.35 and t > 0.4 else LEMON if k < 0.6 else GOLD if k < 0.85 else AMBER
                cv.put(x, y, col)
    # face
    cmap = {'k': INK2, 'E': INK2, 'w': WHITE, 't': SKY}
    rows = {'normal': [".k.", "kkk", ".k."], 'happy': ["...", "k.k", ".k."], 'worry': ["k..", ".kk", ".k."]}[expr]
    stamp(cv, 11, 18, rows, cmap)
    stamp(cv, 18, 18, rows, cmap, mirror=True)
    if expr == 'happy':
        stamp(cv, 15, 22, ["k.k", ".k."], cmap)
    elif expr == 'worry':
        stamp(cv, 15, 22, [".k.", "k.k"], cmap)
    else:
        cv.put(16, 22, INK2)
    cv.put(10, 21, CORAL); cv.put(21, 21, CORAL)
    outline(img, (123, 48, 69, 255))
    return img


def shadow():
    img = new()
    cv = Canvas(img)
    for y in range(32):
        for x in range(32):
            d = math.hypot(x + 0.5 - 16, (y + 0.5 - 17) * 0.9)
            n = fbm(x, y, 5, 9, 2)
            if d < 13 + (n - 0.5) * 6:
                cv.put(x, y, INK if d > 9 else EGGPLANT if n > 0.5 else INK2)
    ell(cv, 16, 15, 6, 6, MIST)
    ell(cv, 16, 15, 5, 5, WHITE)
    for t in range(5):
        cv.put(16, 15 - t, INK)
    for t in range(4):
        cv.put(16 + t, 15, INK)
    for a in range(12):
        ang = a / 12 * math.tau
        cv.put(round(16 + math.cos(ang) * 4.2), round(15 + math.sin(ang) * 4.2), GREY)
    cv.put(16, 15, SCARLET)
    outline(img, (24, 12, 30, 255))
    return img


def build():
    out = {}
    for e in ('normal', 'smile', 'sad', 'surprise', 'determined', 'cry'):
        out[f'pt_hanui_{e}'] = hanui(e)
    for e in ('normal', 'smile', 'sad', 'closed'):
        out[f'pt_grand_{e}'] = grandpa(e)
    for e in ('normal', 'happy', 'worry'):
        out[f'pt_bandi_{e}'] = bandi(e)
    out['pt_shadow'] = shadow()
    return out


if __name__ == '__main__':
    pts = build()
    sheet = Image.new('RGBA', (len(pts) * 34, 34), (40, 44, 70, 255))
    for i, (k, im) in enumerate(pts.items()):
        sheet.alpha_composite(im, (i * 34 + 1, 1))
    sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save('/tmp/portraits.png')
    print(list(pts))
