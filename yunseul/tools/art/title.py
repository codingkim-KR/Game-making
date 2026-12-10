# Title / ending backdrops: the island, its lighthouse and the sea (night and dawn), 320x180.
import math, os, sys
from PIL import Image
from pal import *

W, H = 320, 180
HORIZON = 112


def lerp_ramp(ramp, t, x, y):
    """pick between ramp colours with ordered dithering at band edges"""
    t = min(max(t, 0), 0.9999) * (len(ramp) - 1)
    i = int(t)
    f = t - i
    return ramp[i + 1] if dither(f, x, y) and i + 1 < len(ramp) else ramp[i]


def island_mask(x):
    """height of the island silhouette above the horizon at column x (0 = none)"""
    h = 0
    # main hill (left)
    if x < 150:
        h = max(h, 34 * math.exp(-((x - 55) / 48) ** 2) + 6 * math.exp(-((x - 110) / 18) ** 2))
    # cliff with lighthouse
    if 40 < x < 92:
        h = max(h, 44 - abs(x - 66) * 0.25)
    return h


def render(mode):
    img = Image.new('RGBA', (W, H), INK)
    cv = Canvas(img)
    night = mode == 'night'
    sky = [INK, NAVY, INDIGO, PURPLE, MAUVE] if night else [SKY, PALE, ICE, PINKMIST, PEACH, HONEY]
    sun = (232, HORIZON - 2)
    moon = (232, 38)
    for y in range(HORIZON):
        for x in range(W):
            t = (y / HORIZON) ** (1.3 if night else 0.9)
            cv.put(x, y, lerp_ramp(sky, t, x, y))
    if night:
        for i in range(140):
            x = int(hash2(i, 1, 7) * W); y = int(hash2(i, 2, 7) ** 1.4 * (HORIZON - 14))
            b = hash2(i, 3, 7)
            cv.put(x, y, WHITE if b > 0.85 else MIST if b > 0.5 else FOG)
            if b > 0.96:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    cv.put(x + dx, y + dy, FOG)
        # moon with soft halo
        for y in range(moon[1] - 26, moon[1] + 27):
            for x in range(moon[0] - 26, moon[0] + 27):
                d = math.hypot(x - moon[0], y - moon[1])
                if d < 11:
                    c = WHITE if d < 9 else MIST
                    if hash2(x, y, 3) > 0.8 and d < 9 and fbm(x, y, 4, 5) > 0.55:
                        c = FOG
                    cv.put(x, y, c)
                elif d < 26 and dither((1 - (d - 11) / 15) * 0.35, x, y):
                    cv.put(x, y, LILAC if d < 18 else PURPLE)
    else:
        # rising sun
        for y in range(sun[1] - 40, HORIZON):
            for x in range(sun[0] - 50, sun[0] + 51):
                d = math.hypot(x - sun[0], (y - sun[1]) * 1.1)
                if d < 13:
                    cv.put(x, y, WHITE if d < 9 else LEMON)
                elif d < 48 and dither((1 - (d - 13) / 35) * 0.6, x, y):
                    cv.put(x, y, LEMON if d < 22 else GOLD if d < 34 else HONEY)
        # thin clouds
        for i in range(7):
            cx, cy, w = hash2(i, 1, 9) * W, 18 + hash2(i, 2, 9) * 60, 20 + hash2(i, 3, 9) * 50
            for x in range(int(cx - w), int(cx + w)):
                yy = int(cy + math.sin(x * 0.07 + i) * 1.5)
                cv.put(x, yy, WHITE if night is False and i % 2 else PINKMIST)
                if abs(x - cx) < w * 0.6:
                    cv.put(x, yy + 1, PINKMIST if i % 2 else SALMON)
    # sea
    sea = [INDIGO, NAVY, NAVY, INK] if night else [SKY, BLUE, INDIGO, NAVY]
    for y in range(HORIZON, H):
        for x in range(W):
            t = (y - HORIZON) / (H - HORIZON)
            c = lerp_ramp(sea, t ** 0.8, x, y)
            # wave streaks
            band = y + int(math.sin(x * 0.05 + y * 0.9) * 1.5)
            if hash2(band // 2, x // (6 + int(t * 10)), 4) > 0.86 and band % 2 == 0:
                c = (BLUE if night else PALE) if t < 0.5 else (INDIGO if night else SKY)
            cv.put(x, y, c)
    # light path on the water (moon or sun)
    cx = moon[0] if night else sun[0]
    for y in range(HORIZON + 1, H):
        t = (y - HORIZON) / (H - HORIZON)
        spread = 4 + t * 46
        for x in range(int(cx - spread), int(cx + spread) + 1):
            k = 1 - abs(x - cx) / spread
            row = y + int(math.sin(x * 0.4 + y) * 1)
            if row % 2 == 0 and hash2(x // 3, row, 11) < k * 0.9:
                c = (MIST if k > 0.6 else FOG) if night else (WHITE if k > 0.6 else LEMON)
                cv.put(x, y, c)
    # island silhouette
    for x in range(W):
        h = island_mask(x)
        if h <= 0:
            continue
        top = HORIZON - int(h)
        for y in range(top, HORIZON + 4):
            if night:
                c = INK if y > top + 2 else INK2
            else:
                c = PLUM if y > top + 3 else (TAN if x < 100 else ROSEGREY)
                if y > top + 10:
                    c = WINE if hash2(x, y, 2) > 0.5 else PLUM
            cv.put(x, y, c)
        # reflection
        for y in range(HORIZON + 4, min(H, HORIZON + 4 + int(h * 0.5))):
            if (y + x) % 3 and hash2(x, y, 3) > 0.3:
                cv.put(x, y, INK if night else PURPLE)
    # village houses on the hill (tiny lit windows)
    for i, hx in enumerate([96, 104, 112, 121, 129, 138, 30, 22]):
        base = HORIZON - int(island_mask(hx)) + 2
        hw = 6 + (i % 3)
        for y in range(base - 6, base + 1):
            for x in range(hx - hw // 2, hx + hw // 2):
                cv.put(x, y, INK2 if night else MAUVE)
        for k in range(hw // 2 + 1):
            cv.hline(hx - hw // 2 - 1 + k, hx + hw // 2 - k, base - 7 - k, INK if night else WINE)
        if night and hash2(i, 5, 5) > 0.3:
            cv.put(hx - 1, base - 3, GOLD); cv.put(hx, base - 3, AMBER)
    # lighthouse on the cliff
    lx = 66
    ltop = HORIZON - int(island_mask(lx)) - 40
    for y in range(ltop + 10, HORIZON - int(island_mask(lx)) + 2):
        w = 4 + (y - ltop) * 0.06
        for x in range(int(lx - w), int(lx + w) + 1):
            stripe = ((y - ltop) // 6) % 2
            if night:
                c = INK2 if stripe else GREY
                if x > lx + w * 0.4:
                    c = INK
            else:
                c = MIST if stripe else SCARLET
                if x > lx + w * 0.4:
                    c = FOG if stripe else CRIMSON
            cv.put(x, y, c)
    # lantern room
    for y in range(ltop + 3, ltop + 10):
        for x in range(lx - 4, lx + 5):
            c = (INDIGO if night else LEMON) if 3 < y - ltop < 9 and abs(x - lx) < 4 else INK2
            if (x - lx) % 3 == 0 and 3 < y - ltop < 9:
                c = INK if night else GOLD
            cv.put(x, y, c)
    cv.hline(lx - 6, lx + 6, ltop + 10, INK)
    for k in range(4):
        cv.hline(lx - 4 + k, lx + 4 - k, ltop + 2 - k, INK if night else WINE)
    cv.put(lx, ltop - 3, INK if night else GOLD)
    if not night:
        # warm beams from the lit lamp
        for side in (-1, 1):
            for d in range(8, 150):
                y0 = ltop + 6 + d * 0.06 * side * 0.3
                for w in range(-int(d * 0.07), int(d * 0.07) + 1):
                    x = int(lx + side * d)
                    y = int(y0 + w)
                    if 0 <= x < W and 0 <= y < H and dither(max(0, 0.5 - d / 300), x, y):
                        cv.put(x, y, LEMON)
    # foreground grass tufts (bottom-left)
    for x in range(0, 70):
        hh = int(6 + fbm(x, 1, 6, 3) * 10 - x * 0.08)
        for y in range(H - hh, H):
            cv.put(x, y, INK if night else MUD)
        if x % 3 == 0:
            cv.vline(x, H - hh - 3, H - hh, INK if night else OLIVE)
    return img


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'img')
    os.makedirs(out, exist_ok=True)
    for m in ('night', 'dawn'):
        render(m).save(os.path.join(out, f'title_{m}.png'))
    print('ok')
