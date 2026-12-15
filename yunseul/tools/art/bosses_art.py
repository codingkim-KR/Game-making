# Boss sprites: the frozen wave (ch1), the wind-keeper owl (ch2), the midnight shadow (ch3).
import math
from PIL import Image
from pal import *


def _img(w, h):
    return Image.new('RGBA', (w, h), CLEAR)


# ------------------------------------------------------------------ 1장: 멈춘 파도
def wave_body(seed=7):
    W, H = 96, 176
    im = _img(W, H)
    cv = Canvas(im)
    edge = []
    for y in range(H):
        e = 30 + 5 * math.sin(y * 0.085 + 0.6) + 2.5 * math.sin(y * 0.21 + 2.0) + 1.5 * math.sin(y * 0.47)
        # the crest bulges toward the pier between the deck rows (where the spray comes out)
        d = abs(y - 96)
        if d < 30:
            e -= (30 - d) * 0.32
        edge.append(e)
    for y in range(H):
        e = edge[y]
        for x in range(W):
            if x < e - 0.5:
                continue
            dx = x - e
            n = fbm(x, y * 1.7, 14, seed, 3)
            # depth bands: bright face near the lip, darkening into the body
            if dx < 3:
                c = WHITE if hash2(x, y, seed) > 0.25 else MIST
            elif dx < 6:
                c = MIST if n > 0.45 else PALE
            elif dx < 11:
                c = PALE if n > 0.6 else SKY
            elif dx < 20:
                c = SKY if n > 0.62 else BLUE
            elif dx < 34:
                c = BLUE if n > 0.55 else INDIGO
            else:
                c = INDIGO if n > 0.5 else NAVY
            # flow streaks (frozen mid-motion): diagonal lines running up-right
            s = (x * 0.55 + y * 0.9 + 9 * fbm(x, y, 20, seed + 3)) % 13
            if dx > 6 and s < 1.0:
                c = {NAVY: INDIGO, INDIGO: BLUE, BLUE: SKY, SKY: PALE, PALE: MIST}.get(c, c)
            # time-shadow veins (violet) deep in the body
            v = fbm(x * 1.3, y * 0.8, 9, seed + 11, 2)
            if dx > 14 and 0.49 < v < 0.52:
                c = PURPLE if dx > 24 else VIOLET
            cv.put(x, y, c)
    # foam scallops along the lip
    for y in range(0, H, 1):
        e = edge[y]
        k = hash2(y // 5, 1, seed + 5)
        r = 2 + int(k * 3)
        if y % 5 == 2:
            cx = int(e) - 1
            for yy in range(-r, r + 1):
                for xx in range(-r, r + 1):
                    if xx * xx + yy * yy <= r * r and 0 <= y + yy < H:
                        cv.put(cx + xx, y + yy, WHITE if (xx + yy) < r // 2 else MIST)
    # frozen droplets in mid-air
    for i in range(70):
        y = int(hash2(i, 2, seed) * H)
        dist = 3 + hash2(i, 3, seed) ** 1.6 * 26
        x = int(edge[y] - dist)
        if 0 <= x < W:
            big = hash2(i, 4, seed) > 0.75
            cv.put(x, y, WHITE)
            if big:
                cv.put(x + 1, y, PALE); cv.put(x, y + 1, SKY)
    # foam skirt where the wave meets the sea at the bottom and the deck rows
    for y in range(H):
        e = edge[y]
        if 80 <= y <= 112:
            for x in range(int(e) - 8, int(e)):
                if 0 <= x < W and fbm(x, y, 5, seed + 8) > 0.5 - (x - (e - 8)) * 0.04:
                    cv.put(x, y, WHITE if hash2(x, y, 9) > 0.5 else MIST)
    outline(im, INK)
    return im


def wave_eye(frame):
    im = _img(18, 18)
    cv = Canvas(im)
    cx, cy = 8.5, 8.5
    if frame == 'closed':
        for x in range(3, 15):
            cv.put(x, 9, LAVENDER)
            cv.put(x, 10, PURPLE)
        for x in (4, 13):
            cv.put(x, 8, LAVENDER)
        return im
    rr = 7.5 if frame == 'open' else 4.5
    for y in range(18):
        for x in range(18):
            d = math.hypot((x - cx) * 1.0, (y - cy) * (7.5 / rr))
            if d <= 7.6:
                c = INK if d < 6.0 else EGGPLANT if d < 6.8 else LAVENDER
                cv.put(x, y, c)
    if frame == 'open':
        for i in range(12):
            a = i * math.pi / 6
            x = int(round(cx + math.cos(a) * 5.0)); y = int(round(cy + math.sin(a) * 5.0))
            cv.put(x, y, PINKMIST if i % 3 else WHITE)
        # hands frozen at 11:59
        for r in range(1, 5):
            cv.put(int(round(cx + math.cos(-1.62) * r)), int(round(cy + math.sin(-1.62) * r)), WHITE)
        for r in range(1, 4):
            cv.put(int(round(cx + math.cos(-1.75) * r)), int(round(cy + math.sin(-1.75) * r)), LAVENDER)
        cv.put(8, 8, MAGENTA); cv.put(9, 9, MAGENTA)
    else:
        for x in range(5, 13):
            cv.put(x, 9, MAGENTA if x in (8, 9) else LAVENDER)
    return im


def spray(frame):
    im = _img(22, 18)
    cv = Canvas(im)
    sd = 31 + frame * 17
    for y in range(18):
        for x in range(22):
            # foam head: rounder at the front (left), streaming to the right
            d = math.hypot((x - 7) / 7.0, (y - 9) / 7.5)
            tail = x > 7 and abs(y - 9) < 7 - (x - 7) * 0.25
            n = fbm(x, y, 4, sd)
            if d < 1.0 or (tail and n > 0.35):
                c = WHITE if n > 0.55 else MIST if n > 0.4 else PALE
                if d > 0.85 and not tail:
                    c = PALE
                cv.put(x, y, c)
    for i in range(8):
        x = int(hash2(i, frame, 5) * 6); y = int(hash2(i, frame, 6) * 18)
        cv.put(x, y, WHITE)
    outline(im, NAVY)
    return im


# ------------------------------------------------------------------ 2장: 바람지기 부엉이
def owl(frame):
    W, H = 48, 44
    im = _img(W, H)
    cv = Canvas(im)
    cx = 24
    wing = 1 if frame == 'flap' else 0
    for y in range(H):
        for x in range(W):
            dx = x - cx
            # body: egg shape
            by = (y - 26) / 16.0
            bx = dx / (13.0 + (2 if y > 28 else 0))
            body = bx * bx + by * by <= 1.0
            # head: wide disk with ear tufts
            hy = (y - 14) / 10.5
            hx = dx / 14.0
            head = hx * hx + hy * hy <= 1.0
            tuft = (y >= 1 and y < 8 and (abs(dx + 10 - (y - 1) * 0.6) < 2.6 or abs(dx - 10 + (y - 1) * 0.6) < 2.6))
            # wings: folded at the sides, spread outward when flapping
            if wing:
                wcx, wcy, wrx, wry = 17, 25, 9.5, 11.0
            else:
                wcx, wcy, wrx, wry = 12, 29, 5.5, 11.5
            def inw(sx):
                ex = (dx - sx * wcx) / wrx
                ey = (y - wcy) / wry
                # feathered trailing edge: scalloped bottom
                sc = 0.12 * math.sin((x) * 1.3) if y > wcy else 0
                return ex * ex + ey * ey <= 1.0 + sc
            wingL = inw(-1)
            wingR = inw(1)
            if not (body or head or tuft or wingL or wingR):
                continue
            n = fbm(x, y, 4, 77)
            c = PLUM
            if wingL or wingR:
                # long flight feathers with light edges
                band = (y + abs(dx) // 2) % 5
                c = EGGPLANT if band == 0 else PLUM if n > 0.4 else WINE
            if body:
                # chest: speckled lighter breast
                if abs(dx) < 8 and y > 22:
                    c = TAN if n > 0.5 else ROSEGREY
                    if (x * 3 + y * 5) % 7 == 0:
                        c = PLUM
                else:
                    c = ROSEGREY if n > 0.55 else PLUM
            if head or tuft:
                c = PLUM if n > 0.5 else WINE
                if head and abs(dx) < 12 and 8 <= y <= 21:
                    # facial disc
                    fd = ((abs(dx) - 6) / 6.0) ** 2 + ((y - 14.5) / 6.0) ** 2
                    if fd < 1.0:
                        c = HAY if fd < 0.55 else TAN
            cv.put(x, y, c)
    # eyes
    for side in (-1, 1):
        ex, ey = cx + side * 6, 14
        if frame in ('sleep', 'blink'):
            for x in range(ex - 3, ex + 4):
                cv.put(x, ey + (1 if abs(x - ex) < 2 else 0), INK)
        else:
            for y in range(ey - 3, ey + 4):
                for x in range(ex - 3, ex + 4):
                    d = math.hypot(x - ex, y - ey)
                    if d <= 3.4:
                        cv.put(x, y, AMBER if d > 2.2 else GOLD if d > 1.2 else INK)
            cv.put(ex - 1, ey - 1, WHITE)
    # beak
    for y in range(17, 21):
        for x in range(cx - (20 - y) // 2, cx + (20 - y) // 2 + 1):
            cv.put(x, y, HONEY if y < 19 else AMBER)
    # talons on the perch
    for side in (-1, 1):
        for k in range(3):
            cv.put(cx + side * 5 + k - 1, 41, HONEY)
            cv.put(cx + side * 5 + k - 1, 42, AMBER)
    outline(im, INK)
    return im


# ------------------------------------------------------------------ 3장: 자정의 그림자
def shadow(frame):
    W, H = 56, 72
    im = _img(W, H)
    cv = Canvas(im)
    cx = 28
    sway = [0, 1, -1][frame % 3]
    for y in range(H):
        t = y / H
        half = 7 + t * 22 + 2.5 * math.sin(y * 0.35 + frame * 1.3)
        if y < 22:
            # hood
            half = 11 * math.sqrt(max(0.0, 1 - ((y - 14) / 13.0) ** 2)) + (1 if y > 14 else 0)
        for x in range(W):
            dx = x - cx - sway * t * 3
            if abs(dx) > half:
                continue
            # ragged hem
            if y > H - 12:
                if hash2(int(x / 3), frame, 21) * 12 < (y - (H - 12)):
                    continue
            n = fbm(x, y, 6, 40 + frame)
            c = INK if n > 0.45 else EGGPLANT
            if abs(dx) > half - 1.5:
                c = PURPLE
            cv.put(x, y, c)
    # clock face in the hood
    fx, fy = cx, 15
    for y in range(fy - 8, fy + 9):
        for x in range(fx - 8, fx + 9):
            d = math.hypot(x - fx, y - fy)
            if d <= 7.5:
                cv.put(x, y, PINKMIST if d > 6.5 else MAUVE if d > 5.8 else INK2)
    for i in range(12):
        a = i * math.pi / 6
        cv.put(int(round(fx + math.cos(a) * 5)), int(round(fy + math.sin(a) * 5)), WHITE if i % 3 == 0 else LAVENDER)
    for r in range(1, 6):
        cv.put(int(round(fx + math.cos(-math.pi / 2) * r)), int(round(fy + math.sin(-math.pi / 2) * r)), WHITE)
    for r in range(1, 4):
        cv.put(int(round(fx + math.cos(-math.pi / 2 - 0.08) * r)), int(round(fy + math.sin(-math.pi / 2 - 0.08) * r)), PINK)
    cv.put(fx, fy, MAGENTA)
    # glowing eyes either side of the face
    for side in (-1, 1):
        cv.put(fx + side * 3, fy + 3, CERISE)
    # arms reaching
    for side in (-1, 1):
        for k in range(14):
            x = cx + side * (14 + k)
            y = 34 + int(k * 0.6 + math.sin(k * 0.6 + frame) * 1.5)
            for yy in range(-1, 2):
                cv.put(x, y + yy, INK if yy else EGGPLANT)
        # claw
        x = cx + side * 28
        for k in range(3):
            cv.put(x + side * 1, 40 + k * 2 - 2, PURPLE)
    outline(im, PURPLE)
    return im


def build():
    out = {}
    anch = {}
    out['wave_body'] = wave_body()
    anch['wave_body'] = (0, 0)
    for f in ('open', 'half', 'closed'):
        out['wave_eye_' + f] = wave_eye(f)
    for i in range(2):
        out['spray%d' % i] = spray(i)
    for f in ('idle', 'flap', 'blink', 'sleep'):
        out['owl_' + f] = owl(f)
        anch['owl_' + f] = (24, 42)
    for i in range(3):
        out['shadow%d' % i] = shadow(i)
        anch['shadow%d' % i] = (28, 70)
    return out, anch


if __name__ == '__main__':
    o, a = build()
    sheet = Image.new('RGBA', (420, 200), (40, 40, 60, 255))
    x = 2
    for k, v in o.items():
        sheet.alpha_composite(v, (x, 2))
        x += v.width + 2
        if x > 380:
            break
    sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save('/tmp/boss_preview.png')
