# Renders each room's static background (bg) and over-layer (fg: canopies/roofs that hide characters) as pixel art.
import json, math, os, sys
from PIL import Image
from pal import *

T = 16
RW, RH = 20, 11

THEMES = {
    'village': dict(grass=(SLATEGREEN, SAGE, LICHEN, HAY), path=(PLUM, ROSEGREY, TAN, MIST), tree=(COAL, PINE, GREEN, LEAF), trunk=(INK2, MUD),
                    wall=(INK2, GREY, LILAC, FOG), seed=1),
    'house': dict(grass=(SLATEGREEN, SAGE, LICHEN, HAY), path=(PLUM, ROSEGREY, TAN, MIST), tree=(COAL, PINE, GREEN, LEAF), trunk=(INK2, MUD),
                  wall=(INK2, GREY, LILAC, FOG), seed=2),
    'forest': dict(grass=(COAL, SLATEGREEN, SAGE, LICHEN), path=(EGGPLANT, PLUM, ROSEGREY, TAN), tree=(COAL, PINE, SLATEGREEN, SAGE), trunk=(INK, MUD),
                   wall=(INK2, GREY, LILAC, FOG), seed=3),
    'tower': dict(grass=(INK2, GREY, LILAC, FOG), path=(INK2, PLUM, ROSEGREY, TAN), tree=(COAL, PINE, GREEN, LEAF), trunk=(INK2, MUD),
                  wall=(INK2, PLUM, ROSEGREY, TAN), seed=4),
}

GROUNDISH = set('."BRTFxo')   # chars whose base is the theme floor


class RoomArt:
    def __init__(self, room):
        self.room = room
        self.map = room['map']
        self.leg = room.get('legend', {})
        self.theme = THEMES.get(room.get('theme', 'village'), THEMES['village'])
        self.seed = sum(ord(c) * (i + 1) for i, c in enumerate(room['id'])) % 9973 + self.theme['seed'] * 101
        self.bg = Image.new('RGBA', (RW * T, RH * T), INK)
        self.fg = Image.new('RGBA', (RW * T, RH * T), CLEAR)
        self.B = Canvas(self.bg)
        self.F = Canvas(self.fg)
        self.lights = []

    # ---- map queries
    def raw(self, x, y):
        x = min(max(x, 0), RW - 1); y = min(max(y, 0), RH - 1)
        return self.map[y][x]

    def ch(self, x, y):
        """effective terrain char for rendering"""
        c = self.raw(x, y)
        lg = self.leg.get(c)
        if lg:
            t = lg.get('type')
            if lg.get('under'):
                return lg['under']
            if t == 'warp' and lg.get('style', 'housedoor') == 'housedoor':
                return 'H'
            if t == 'deco' and lg.get('sprite') in ('house', 'awning'):
                return 'H'
            return lg.get('floor', self.room.get('floor', '.'))
        return c

    def obj(self, x, y):
        c = self.raw(x, y)
        return self.leg.get(c)

    def is_(self, x, y, chars):
        if x < 0 or y < 0 or x >= RW or y >= RH:
            return self.ch(x, y) in chars
        return self.ch(x, y) in chars

    # ---- ground painters (global pixel coordinates => seamless)
    def grass_px(self, px, py):
        d0, b, l, h = self.theme['grass']
        n = fbm(px, py, 26, self.seed, 3) + (vnoise(px, py, 2.2, self.seed + 3) - 0.5) * 0.07
        if n > 0.64:
            return l
        if n < 0.36:
            return d0
        return b

    def path_px(self, px, py):
        mortar, dark, base, light = self.theme['path']
        cell = 6
        cx, cy = px // cell, py // cell
        best = second = 1e9
        bp = (0, 0)
        for j in (-1, 0, 1):
            for i in (-1, 0, 1):
                gx, gy = cx + i, cy + j
                fx = gx * cell + 1 + hash2(gx, gy, self.seed) * (cell - 2)
                fy = gy * cell + 1 + hash2(gx, gy, self.seed + 7) * (cell - 2)
                d = (px - fx) ** 2 + (py - fy) ** 2
                if d < best:
                    second = best; best = d; bp = (fx, fy)
                elif d < second:
                    second = d
        edge = math.sqrt(second) - math.sqrt(best)
        if edge < 1.0:
            return mortar
        s = (px - bp[0]) + (py - bp[1])
        if s < -2.2:
            return light if hash2(px, py, 5) > 0.35 else base
        if s > 2.0 or edge < 1.6:
            return dark
        return base

    def plank_px(self, px, py):
        if self.room.get('theme') == 'house':
            row = py // 5
            off = int(hash2(row, 3, self.seed) * 24)
            lx = (px + off) % 24
            r = py % 5
            if r == 4:
                return WINE
            if lx == 0:
                return RUST
            g = hash2((px + off) // 24, row, self.seed + 2)
            base = TERRA if g > 0.3 else RUST
            if r == 0 and base == TERRA:
                return PEACH if hash2(px, row, 4) > 0.6 else TERRA
            if hash2(px // 5, row, 9) > 0.93:
                return RUST if base == TERRA else WINE
            return base
        row = py // 4
        off = int(hash2(row, 3, self.seed) * 16)
        lx = (px + off) % 16
        r = py % 4
        if r == 3:
            return EGGPLANT
        if lx == 0:
            return WINE
        if r == 0:
            return TERRA if hash2(px, row, 9) > 0.25 else RUST
        if (lx == 3 or lx == 12) and r == 1:
            return MUD
        g = hash2(px // 3, row, self.seed + 2)
        return RUST if g > 0.18 else WINE

    def sand_px(self, px, py):
        n = fbm(px, py, 10, self.seed + 4)
        if hash2(px, py, 77) > 0.96:
            return MIST
        return HAY if n > 0.55 else TAN if n > 0.35 else ROSEGREY

    def water_px(self, px, py):
        n = fbm(px, py * 2.2, 22, self.seed + 9, 2)
        c = INDIGO if n > 0.42 else NAVY
        # frozen crest streaks
        band = (py // 3)
        k = hash2(band, px // 9, self.seed + 13)
        if k > 0.82 and (py % 3 == 0):
            seg = (px + int(k * 50)) % 9
            if seg < 5:
                c = BLUE if seg not in (0, 4) else INDIGO
                if seg == 2 and k > 0.93:
                    c = PALE
        return c

    def stone_floor_px(self, px, py):
        # big flagstones (tower)
        mortar, dark, base, light = self.theme['grass']
        tx, ty = px // 8, py // 8
        lx, ly = px % 8, py % 8
        if lx == 0 or ly == 0:
            return mortar
        v = hash2(tx, ty, self.seed)
        c = base if v > 0.3 else dark
        if lx == 1 or ly == 1:
            c = light if v > 0.5 else base
        if hash2(px, py, 3) > 0.97:
            c = dark
        return c

    # ---- passes
    def ground(self):
        for ty in range(RH):
            for tx in range(RW):
                c = self.ch(tx, ty)
                for y in range(T):
                    for x in range(T):
                        px, py = tx * T + x, ty * T + y
                        col = self.ground_at(c, tx, ty, x, y, px, py)
                        if col:
                            self.B.put(px, py, col)

    def floor_kind(self, c):
        theme = self.room.get('theme', 'village')
        if c == ',':
            return 'path'
        if c == ':' or c == 'Y':
            return 'plank'
        if c == '_':
            return 'sand'
        if c == '~':
            return 'water'
        if c == 'o':
            return 'pit'
        if c in 'HWK#':
            return 'solid'
        if c in 'RB':
            return 'rock'
        return 'stone' if theme == 'tower' else 'grass'

    def ground_at(self, c, tx, ty, x, y, px, py):
        k = self.floor_kind(c)
        if c in 'RB':
            nb = [self.ch(tx + dx, ty + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            if '_' in nb:
                return self.sand_px(px, py)
            if nb.count(',') >= 2:
                return self.path_px(px, py)
            if self.room.get('theme') == 'tower':
                return self.stone_floor_px(px, py)
        if k == 'path':
            # ragged edge into grass neighbours
            for dx, dy, dist in ((-1, 0, x), (1, 0, T - 1 - x), (0, -1, y), (0, 1, T - 1 - y)):
                nk = self.floor_kind(self.ch(tx + dx, ty + dy))
                if nk == 'grass' and dist < 3 and fbm(px, py, 4, self.seed + 21) * 3.2 > dist + 0.6:
                    return self.grass_px(px, py)
            return self.path_px(px, py)
        if k == 'plank':
            return self.plank_px(px, py)
        if k == 'sand':
            return self.sand_px(px, py)
        if k == 'water':
            # foam on shore
            for dx, dy, dist in ((-1, 0, x), (1, 0, T - 1 - x), (0, -1, y), (0, 1, T - 1 - y)):
                nk = self.floor_kind(self.ch(tx + dx, ty + dy))
                if nk not in ('water', 'solid') or (nk == 'solid' and self.ch(tx + dx, ty + dy) not in 'HWK#'):
                    if dist == 0:
                        return MIST if hash2(px, py, 31) > 0.3 else PALE
                    if dist == 1 and hash2(px, py, 32) > 0.45:
                        return PALE
                    if dist == 2 and hash2(px, py, 33) > 0.8:
                        return SKY
            return self.water_px(px, py)
        if k == 'pit':
            above = self.floor_kind(self.ch(tx, ty - 1))
            if above != 'pit':
                # far wall face of the chasm
                if y < 5:
                    return [LILAC, GREY, GREY, PLUM, EGGPLANT][y] if hash2(px, y, 4) > 0.15 else PLUM
            n = fbm(px, py, 9, self.seed + 40)
            return INK if n < 0.55 else EGGPLANT if hash2(px, py, 41) > 0.9 else INK
        if k == 'stone':
            return self.stone_floor_px(px, py)
        if k == 'solid':
            return INK2
        # grass family
        col = self.grass_px(px, py)
        return col

    def details(self):
        """tufts, pebbles, flowers"""
        d0, b, l, h = self.theme['grass']
        for ty in range(RH):
            for tx in range(RW):
                c = self.ch(tx, ty)
                k = self.floor_kind(c)
                if k == 'grass':
                    n = 3 + int(hash2(tx, ty, self.seed + 50) * 4)
                    for i in range(n):
                        x = tx * T + 1 + int(hash2(tx, ty, self.seed + 60 + i) * 14)
                        y = ty * T + 2 + int(hash2(tx, ty, self.seed + 80 + i) * 13)
                        kind = hash2(tx, ty, self.seed + 100 + i)
                        if kind < 0.7:   # tuft
                            self.B.put(x, y, d0); self.B.put(x - 1, y - 1, d0); self.B.put(x + 1, y - 1, d0)
                            self.B.put(x, y - 1, b); self.B.put(x - 1, y - 2, l); self.B.put(x + 1, y - 2, l)
                        elif kind < 0.85:
                            self.B.put(x, y, h)
                        else:  # pebble
                            self.B.put(x, y, FOG); self.B.put(x + 1, y, LILAC); self.B.put(x, y + 1, GREY)
                    if c == '"':
                        cols = [(SCARLET, GOLD), (GOLD, AMBER), (PINKMIST, PINK), (WHITE, MIST), (LAVENDER, VIOLET)]
                        for i in range(5):
                            x = tx * T + 2 + int(hash2(tx, ty, self.seed + 140 + i) * 12)
                            y = ty * T + 3 + int(hash2(tx, ty, self.seed + 160 + i) * 11)
                            p1, p2 = cols[int(hash2(tx, ty, self.seed + 180 + i) * len(cols))]
                            self.B.put(x, y + 1, d0)
                            self.B.put(x - 1, y, p1); self.B.put(x + 1, y, p1); self.B.put(x, y - 1, p1); self.B.put(x, y + 1, p2)
                            self.B.put(x, y, GOLD if p1 != GOLD else WHITE)

    def pier(self):
        """wooden decks over water: raised edges, shadow on the water, posts, bollards"""
        isp = lambda x, y: self.floor_kind(self.ch(x, y)) == 'plank'
        isw = lambda x, y: self.floor_kind(self.ch(x, y)) == 'water'
        for ty in range(RH):
            for tx in range(RW):
                ox, oy = tx * T, ty * T
                if isp(tx, ty):
                    if isw(tx - 1, ty):
                        self.B.vline(ox, oy, oy + T - 1, EGGPLANT)
                    if isw(tx + 1, ty):
                        self.B.vline(ox + T - 1, oy, oy + T - 1, EGGPLANT)
                    if isw(tx, ty - 1):
                        self.B.hline(ox, ox + T - 1, oy, PEACH)
                    if isw(tx, ty + 1):
                        self.B.hline(ox, ox + T - 1, oy + T - 1, EGGPLANT)
                        self.B.hline(ox, ox + T - 1, oy + T - 2, WINE)
                if isw(tx, ty) and isp(tx, ty - 1):
                    # deck shadow + fascia board and posts going into the water
                    for y in range(4):
                        for x in range(T):
                            self.B.put(ox + x, oy + y, WINE if y == 0 else (24, 16, 32, 150 - y * 35))
                    for px in (2, 12):
                        if (tx + px) % 3 == 2 and px == 12:
                            continue
                        for y in range(0, 7):
                            self.B.put(ox + px, oy + y, RUST if y < 5 else NAVY)
                            self.B.put(ox + px + 1, oy + y, WINE if y < 5 else NAVY)
                        self.B.put(ox + px - 1, oy + 6, PALE); self.B.put(ox + px + 2, oy + 6, PALE)
                        self.B.put(ox + px, oy + 7, SKY); self.B.put(ox + px + 1, oy + 7, PALE)
        # bollards at the corners of jetty platforms (where a deck tile has water on two sides)
        for ty in range(RH):
            for tx in range(RW):
                if not isp(tx, ty) or self.obj(tx, ty):
                    continue
                if isw(tx, ty - 1) and (isw(tx - 1, ty) or isw(tx + 1, ty)) and hash2(tx, ty, 5) > 0.3:
                    bx = tx * T + (2 if isw(tx - 1, ty) else 11)
                    by = ty * T + 2
                    self.B.rect(bx, by + 1, 3, 4, INK2); self.B.rect(bx, by, 3, 2, GREY); self.B.put(bx + 1, by, LILAC)
                    self.B.hline(bx - 1, bx + 3, by + 5, (24, 16, 32, 120))

    # ---- solids
    def shade_below(self):
        """ambient occlusion on floor tiles under solid things"""
        for ty in range(RH):
            for tx in range(RW):
                k = self.floor_kind(self.ch(tx, ty))
                if k in ('solid', 'water', 'pit'):
                    continue
                if self.ch(tx, ty) in 'TBRF':
                    continue
                up = self.ch(tx, ty - 1)
                if up in 'HWK#TF' and ty > 0:
                    depth = 4 if up in 'HWK#' else 3
                    for y in range(depth):
                        a = int((depth - y) / depth * 90)
                        for x in range(T):
                            self.B.put(tx * T + x, ty * T + y, (24, 16, 32, a))

    def fence(self):
        for ty in range(RH):
            for tx in range(RW):
                if self.ch(tx, ty) != 'F':
                    continue
                ox, oy = tx * T, ty * T
                L = self.ch(tx - 1, ty) == 'F' or (tx == 0)
                R = self.ch(tx + 1, ty) == 'F' or (tx == RW - 1)
                U = self.ch(tx, ty - 1) == 'F'
                D = self.ch(tx, ty + 1) == 'F'
                horiz = L or R or not (U or D)
                # shadow
                for x in range(T):
                    self.B.put(ox + x, oy + 14, (24, 16, 32, 70))
                if horiz:
                    x0 = 0 if L else 6
                    x1 = 15 if R else 9
                    for yy in (6, 10):
                        self.B.hline(ox + x0, ox + x1, oy + yy, TERRA)
                        self.B.hline(ox + x0, ox + x1, oy + yy + 1, RUST)
                        self.B.hline(ox + x0, ox + x1, oy + yy + 2, EGGPLANT)
                if U or D:
                    y0 = 0 if U else 5
                    y1 = 15 if D else 12
                    self.B.vline(ox + 7, oy + y0, oy + y1, TERRA)
                    self.B.vline(ox + 8, oy + y0, oy + y1, RUST)
                    self.B.vline(ox + 9, oy + y0, oy + y1, EGGPLANT)
                # post
                for y in range(4, 14):
                    self.B.put(ox + 6, oy + y, PEACH if y < 6 else TERRA)
                    self.B.put(ox + 7, oy + y, TERRA)
                    self.B.put(ox + 8, oy + y, RUST)
                    self.B.put(ox + 9, oy + y, EGGPLANT)
                self.B.hline(ox + 6, ox + 9, oy + 3, PEACH)
                self.B.hline(ox + 6, ox + 9, oy + 14, INK)

    def interior(self):
        """house interior: wallpaper walls with crown + wainscot, dark void, plank floor edges"""
        for ty in range(RH):
            for tx in range(RW):
                c = self.ch(tx, ty)
                ox, oy = tx * T, ty * T
                if c == '#':
                    self.B.rect(ox, oy, T, T, INK)
                    continue
                if c == 'W':
                    upper = self.ch(tx, ty - 1) == '#'
                    lower = self.ch(tx, ty + 1) not in 'W#'
                    for y in range(T):
                        for x in range(T):
                            px, py = ox + x, oy + y
                            col = PEACH if (px // 4) % 2 else TAN
                            if (px % 8 == 2 and py % 6 == 3):
                                col = HONEY
                            if upper and y < 4:
                                col = [WINE, RUST, TERRA, RUST][y]
                            if lower and y >= 6:
                                col = TERRA if (px % 8) else RUST
                                if y == 6:
                                    col = PEACH
                                if (px % 8) in (1, 7) and 7 < y < 13:
                                    col = RUST
                                if y >= 14:
                                    col = WINE
                            self.B.put(px, py, col)
                    continue
                # floor: shadows next to walls/void
                if self.ch(tx, ty - 1) == 'W':
                    for y in range(5):
                        for x in range(T):
                            self.B.put(ox + x, oy + y, (24, 16, 32, int(110 * (5 - y) / 5)))
                if self.ch(tx - 1, ty) == '#':
                    self.B.rect(ox, oy, 2, T, WINE); self.B.rect(ox + 2, oy, 2, T, (24, 16, 32, 80))
                if self.ch(tx + 1, ty) == '#':
                    self.B.rect(ox + 14, oy, 2, T, WINE); self.B.rect(ox + 12, oy, 2, T, (24, 16, 32, 80))
                if self.ch(tx, ty + 1) == '#' and not (self.obj(tx, ty + 1) or {}).get('type') == 'warp':
                    self.B.rect(ox, oy + 14, T, 2, WINE)

    def walls(self):
        if self.room.get('theme') == 'house':
            return self.interior()
        mortar, dark, base, light = self.theme['wall']
        for ty in range(RH):
            for tx in range(RW):
                c = self.ch(tx, ty)
                if c not in 'W#K':
                    continue
                ox, oy = tx * T, ty * T
                below_wall = ty + 1 >= RH or self.is_(tx, ty + 1, 'W#K')
                above_wall = ty > 0 and self.is_(tx, ty - 1, 'W#K')
                left_wall = tx == 0 or self.is_(tx - 1, ty, 'W#K')
                right_wall = tx == RW - 1 or self.is_(tx + 1, ty, 'W#K')
                if c == 'K':
                    self.cliff_tile(tx, ty, below_wall)
                    continue
                if below_wall:
                    # flat top of the wall: big cap slabs
                    for y in range(T):
                        for x in range(T):
                            px, py = ox + x, oy + y
                            sx, sy = (px + (4 if (py // 8) % 2 else 0)) % 8, py % 8
                            v = hash2((px + (4 if (py // 8) % 2 else 0)) // 8, py // 8, self.seed + 33)
                            col = light if v > 0.5 else base
                            if sx == 0 or sy == 0:
                                col = dark
                            elif sx == 1 or sy == 1:
                                col = FOG if col == light else light
                            if hash2(px, py, 34) > 0.97:
                                col = dark
                            self.B.put(px, py, col)
                    if not left_wall:
                        self.B.vline(ox, oy, oy + 15, mortar)
                    if not right_wall:
                        self.B.vline(ox + 15, oy, oy + 15, mortar)
                    if not above_wall:
                        self.B.hline(ox, ox + 15, oy, FOG)
                    continue
                cap = 0 if above_wall else 4
                for y in range(T):
                    for x in range(T):
                        px, py = ox + x, oy + y
                        if y < cap:
                            col = FOG if y == 0 else light if y < cap - 1 else mortar
                        else:
                            row = (py - cap) // 4
                            off = 0 if row % 2 == 0 else 4
                            bx = (px + off) % 8
                            by = (py - cap) % 4
                            if by == 3 or bx == 0:
                                col = mortar
                            else:
                                v = hash2((px + off) // 8, row + ty * 7, self.seed + 3)
                                col = base if v > 0.3 else dark
                                if by == 0 and v > 0.55:
                                    col = light
                            if y > 12:
                                col = mortar if col == dark else dark
                        self.B.put(px, py, col)
                # moss and cracks
                for i in range(3):
                    if hash2(tx, ty, 400 + i) > 0.6:
                        mx = ox + int(hash2(tx, ty, 410 + i) * 14); my = oy + cap + int(hash2(tx, ty, 420 + i) * 6)
                        self.B.put(mx, my, SLATEGREEN); self.B.put(mx + 1, my, SAGE); self.B.put(mx, my + 1, SLATEGREEN)

    def cliff_tile(self, tx, ty, below_wall):
        ox, oy = tx * T, ty * T
        mortar, dark, base, light = self.theme.get('cliff', (INK2, GREY, LILAC, FOG))
        for y in range(T):
            for x in range(T):
                px, py = ox + x, oy + y
                if below_wall:
                    # grassy cliff top
                    col = self.grass_px(px, py)
                else:
                    n = fbm(px * 1.6, py * 0.7, 7, self.seed + 71, 2)
                    col = [mortar, dark, base, light][min(3, int(n * 4.2))]
                    if (px + int(n * 6)) % 7 == 0:
                        col = mortar
                self.B.put(px, py, col)
        if not below_wall and not (ty > 0 and self.is_(tx, ty - 1, 'K')):
            self.B.hline(ox, ox + 15, oy, LICHEN)
            for x in range(T):
                if hash2(ox + x, oy, 72) > 0.5:
                    self.B.put(ox + x, oy + 1, SAGE)

    def rocks_bushes(self):
        for ty in range(RH):
            for tx in range(RW):
                c = self.ch(tx, ty)
                ox, oy = tx * T, ty * T
                if c == 'R':
                    for x in range(1, 15):
                        for y in range(12, 16):
                            if ((x - 7.5) / 7.5) ** 2 + ((y - 13.5) / 2.5) ** 2 < 1:
                                self.B.put(ox + x, oy + y, (24, 16, 32, 100))
                    for y in range(2, 15):
                        for x in range(1, 15):
                            nx, ny = (x - 7.5) / 7, (y - 9) / 6
                            if ny < 0:
                                ny *= 1.15
                            rr = nx * nx + ny * ny + (hash2(tx * 16 + x, ty * 16 + y, 77) - 0.5) * 0.12
                            if rr > 1:
                                continue
                            facet = y < 7 + nx * 1.5
                            col = FOG if facet else LILAC if nx < 0.2 else GREY
                            if rr > 0.8:
                                col = INK2 if not facet else GREY
                            if facet and nx < -0.2 and y < 5:
                                col = MIST
                            self.B.put(ox + x, oy + y, col)
                    k = hash2(tx, ty, 78)
                    if k > 0.4:
                        cx = ox + 5 + int(k * 6)
                        for i in range(4):
                            self.B.put(cx + (i % 2), oy + 8 + i, INK2)
                    if k < 0.5:
                        for x in range(3, 9):
                            if hash2(tx * 16 + x, ty, 79) > 0.35:
                                self.B.put(ox + x, oy + 4 + (x % 2), SAGE)
                elif c == 'B':
                    self.blob(ox + 8, oy + 9, 7.5, 6.5, [COAL, PINE, GREEN, LEAF, SPRING], self.B, 1)
                    for i in range(3):
                        if hash2(tx, ty, 300 + i) > 0.5:
                            bx = ox + 4 + int(hash2(tx, ty, 310 + i) * 8); by = oy + 6 + int(hash2(tx, ty, 320 + i) * 5)
                            self.B.put(bx, by, SCARLET); self.B.put(bx + 1, by, CRIMSON)

    def blob(self, cx, cy, rx, ry, ramp, cv, seed):
        dark, d2, mid, light, hi = ramp
        for y in range(int(cy - ry - 2), int(cy + ry + 2)):
            for x in range(int(cx - rx - 2), int(cx + rx + 2)):
                nx, ny = (x - cx) / rx, (y - cy) / ry
                rr = nx * nx + ny * ny
                wob = (hash2(x, y, seed + self.seed) - 0.5) * 0.25
                if rr > 1 + wob:
                    continue
                if rr > 0.78 + wob:
                    col = dark
                else:
                    s = -(nx * 0.7 + ny * 0.9)
                    col = d2 if s < -0.35 else mid if s < 0.25 else light if s < 0.7 else hi
                cv.put(x, y, col)

    def trees(self):
        dark, d2, mid, light = self.theme['tree']
        ramp = [dark, d2, mid, light]
        tiles = [(tx, ty) for ty in range(RH) for tx in range(RW) if self.ch(tx, ty) == 'T']
        # trunks + shadows for trees with open ground below
        for tx, ty in tiles:
            if not self.is_(tx, ty + 1, 'T') and ty + 1 < RH:
                ox, oy = tx * T, ty * T
                for x in range(2, 14):
                    for y in range(0, 4):
                        if ((x - 8) / 6.5) ** 2 + ((y - 1) / 2.6) ** 2 < 1:
                            self.B.put(ox + x, oy + T + y, (20, 14, 30, 110))
                for y in range(8, 16):
                    self.B.put(ox + 6, oy + y, self.theme['trunk'][1]); self.B.put(ox + 7, oy + y, self.theme['trunk'][1])
                    self.B.put(ox + 8, oy + y, self.theme['trunk'][0]); self.B.put(ox + 9, oy + y, self.theme['trunk'][0])
                self.B.put(ox + 5, oy + 15, self.theme['trunk'][0]); self.B.put(ox + 10, oy + 15, self.theme['trunk'][0])
        # canopies, back to front
        for tx, ty in sorted(tiles, key=lambda p: p[1]):
            jx = (hash2(tx, ty, self.seed + 5) - 0.5) * 5
            jy = (hash2(tx, ty, self.seed + 6) - 0.5) * 3
            cx, cy = tx * T + 8 + jx, ty * T + 3 + jy
            r = 10.5 + hash2(tx, ty, self.seed + 7) * 2
            for y in range(int(cy - r - 2), int(cy + r + 2)):
                for x in range(int(cx - r - 2), int(cx + r + 2)):
                    nx, ny = (x - cx) / r, (y - cy) / (r * 0.92)
                    rr = nx * nx + ny * ny
                    leafy = (fbm(x, y, 3, self.seed + 8, 2) - 0.5) * 0.55
                    if rr > 1 + leafy:
                        continue
                    s = -(nx * 0.75 + ny * 0.95) + (hash2(x, y, 9) - 0.5) * 0.35
                    if rr > 0.82 + leafy:
                        col = dark
                    else:
                        col = ramp[1] if s < -0.15 else ramp[2] if s < 0.55 else ramp[3]
                    # leaf clumps texture
                    if col != dark and fbm(x, y, 2.5, self.seed + 11, 1) < 0.3 and dither(0.5, x, y):
                        col = ramp[max(0, ramp.index(col) - 1)]
                    tgt = self.F if y < ty * T and not self.is_(tx, ty - 1, 'T') else self.B
                    if y < ty * T and self.is_(tx, ty - 1, 'T'):
                        tgt = self.B
                    tgt.put(x, y, col)
                    if tgt is self.F and y < ty * T:
                        pass

    def houses(self):
        """connected H blocks: roofs + front walls with windows; doors for warps"""
        seen = set()
        roofs = [(WINE, RUST, TERRA, PEACH), (TEALD, TEAL, SEA, AQUA), (NAVY, INDIGO, BLUE, SKY), (EGGPLANT, PURPLE, VIOLET, LAVENDER), (MUD, OLIVE, MOSS, SPRING)]
        for ty in range(RH):
            for tx in range(RW):
                if self.ch(tx, ty) != 'H' or (tx, ty) in seen:
                    continue
                # flood fill block
                stack = [(tx, ty)]; block = []
                while stack:
                    x, y = stack.pop()
                    if (x, y) in seen or x < 0 or y < 0 or x >= RW or y >= RH or self.ch(x, y) != 'H':
                        continue
                    seen.add((x, y)); block.append((x, y))
                    stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
                self.house_block(block, roofs)

    def house_block(self, block, roofs):
        cols = {}
        for x, y in block:
            cols.setdefault(x, []).append(y)
        xs = sorted(cols)
        # split into houses: a new house starts where the front line steps or the width runs out
        segs = []
        cur = []
        want = 4 + int(hash2(xs[0], 0, self.seed + 90) * 3)
        for i, x in enumerate(xs):
            front = max(cols[x])
            step = cur and (front != max(cols[cur[-1]]) or x != cur[-1] + 1)
            remaining = len(xs) - i
            if cur and (step or (len(cur) >= want and remaining >= 3 and max(cols[xs[min(i + 2, len(xs) - 1)]]) == front)):
                segs.append(cur)
                cur = []
                want = 4 + int(hash2(x, len(segs), self.seed + 90) * 3)
            cur.append(x)
        if cur:
            segs.append(cur)
        for si, seg in enumerate(segs):
            ramp = roofs[int(hash2(seg[0], si, self.seed + 91) * len(roofs))]
            x0, x1 = seg[0] * T, (seg[-1] + 1) * T - 1
            for x in seg:
                ys = sorted(cols[x])
                wall_rows = [y for y in ys if y + 1 < RH and self.ch(x, y + 1) != 'H']
                for y in ys:
                    ox, oy = x * T, y * T
                    if y in wall_rows:
                        self.house_wall(x, y, seg, ramp)
                    else:
                        self.roof_tile(x, y, x0, x1, ramp, ys, seg)

    def roof_tile(self, tx, ty, x0, x1, ramp, ys, seg):
        d, m, b, l = ramp
        ox, oy = tx * T, ty * T
        for y in range(T):
            for x in range(T):
                px, py = ox + x, oy + y
                row = py // 4
                off = 0 if row % 2 == 0 else 3
                sx = (px + off) % 6
                r = py % 4
                col = b if r < 2 else m
                if r == 3:
                    col = d
                if sx == 0 and r < 3:
                    col = m
                if r == 0 and sx in (2, 3) and hash2(px // 6, row, 5) > 0.5:
                    col = l
                # edges of a house
                if px == x0 or px == x1:
                    col = d
                elif px == x0 + 1:
                    col = m if col == b else col
                self.B.put(px, py, col)
        # chimney on some houses
        if tx == seg[len(seg) // 2] and ty == min(ys) and hash2(tx, ty, 777) > 0.45:
            for y in range(2, 9):
                for x in range(4, 9):
                    self.B.put(ox + x, oy + y, [MAUVE, RUST, TERRA][0 if x == 4 else 1 if x < 7 else 2] if y > 2 else INK2)
            self.B.hline(ox + 3, ox + 9, oy + 2, INK2)

    def house_wall(self, tx, ty, seg, ramp):
        ox, oy = tx * T, ty * T
        x0, x1 = seg[0] * T, (seg[-1] + 1) * T - 1
        plaster = [MIST, FOG] if hash2(seg[0], ty, self.seed + 95) > 0.35 else [PEACH, TAN]
        for y in range(T):
            for x in range(T):
                px = ox + x
                col = plaster[0] if y > 1 else plaster[1]
                if px in (x0, x1):
                    col = WINE
                elif px in (x0 + 1, x1 - 1):
                    col = RUST
                if y >= 13:
                    col = LILAC if y < 15 else GREY
                self.B.put(px, oy + y, col)
        self.B.hline(ox, ox + 15, oy, INK2)
        self.B.hline(ox, ox + 15, oy + 1, (24, 16, 32, 120))
        self.B.hline(ox, ox + 15, oy + 2, (24, 16, 32, 50))
        warp = self.obj(tx, ty)
        door_x = seg[int(hash2(seg[0], ty, self.seed + 96) * len(seg))]
        if warp and warp.get('type') == 'warp':
            self.house_door(ox, oy, True)
            self.lights.append([ox + 8, oy + 2, 18, 'warm'])
            return
        if warp and warp.get('type') == 'deco':
            return
        if tx == door_x and len(seg) > 2 and not any(self.obj(x, ty) and self.obj(x, ty).get('type') == 'warp' for x in seg):
            self.house_door(ox, oy, False)
            return
        k = hash2(tx, ty, self.seed + 93)
        if k > 0.3:
            wx, wy = ox + 4, oy + 4
            lit = hash2(tx, ty, self.seed + 97) > 0.25
            glass = (GOLD, LEMON) if lit else (INDIGO, BLUE)
            if k > 0.8:   # round window
                for y in range(-4, 4):
                    for x in range(-4, 4):
                        rr = (x + 0.5) ** 2 + (y + 0.5) ** 2
                        if rr < 16:
                            self.B.put(ox + 8 + x, oy + 8 + y, RUST if rr > 9 else glass[1] if y < -1 else glass[0])
                self.B.vline(ox + 8, oy + 5, oy + 10, RUST)
                self.B.hline(ox + 5, ox + 10, oy + 8, RUST)
            else:
                self.B.rect(wx - 1, wy - 1, 9, 8, RUST)
                self.B.rect(wx, wy, 7, 6, glass[0])
                self.B.rect(wx, wy, 7, 2, glass[1])
                self.B.vline(wx + 3, wy, wy + 5, RUST)
                self.B.hline(wx, wx + 6, wy + 3, RUST)
                self.B.hline(wx - 1, wx + 7, wy + 7, PEACH)
                if k < 0.5:    # shutters
                    for yy in range(wy - 1, wy + 7):
                        self.B.put(wx - 2, yy, TEAL if (yy % 2) else TEALD)
                        self.B.put(wx + 8, yy, TEAL if (yy % 2) else TEALD)
                if hash2(tx, ty, 94) > 0.5:  # flower box
                    self.B.hline(wx - 1, wx + 7, wy + 8, RUST)
                    for i in range(0, 9, 2):
                        self.B.put(wx - 1 + i, wy + 7, [SCARLET, GOLD, PINKMIST][i % 3])
            if lit:
                self.lights.append([ox + 8, oy + 8, 22, 'window'])
        elif k > 0.12:
            # barrel against the wall
            self.B.rect(ox + 5, oy + 8, 6, 7, RUST); self.B.hline(ox + 5, ox + 10, oy + 9, MUD); self.B.hline(ox + 5, ox + 10, oy + 13, MUD)
            self.B.hline(ox + 6, ox + 9, oy + 8, TERRA); self.B.vline(ox + 5, oy + 8, oy + 14, WINE)
        else:
            # hanging lantern (unlit, frozen)
            self.B.vline(ox + 8, oy + 3, oy + 5, INK2)
            self.B.rect(ox + 6, oy + 6, 5, 5, INK2)
            self.B.rect(ox + 7, oy + 7, 3, 3, AMBER)
            self.lights.append([ox + 8, oy + 8, 14, 'lamp'])

    def house_door(self, ox, oy, open_):
        for y in range(3, 16):
            for x in range(4, 12):
                col = RUST if (x - 4) % 3 else WINE
                if y == 3 or x in (4, 11):
                    col = EGGPLANT
                self.B.put(ox + x, oy + y, col)
        self.B.put(ox + 9, oy + 10, GOLD)
        self.B.hline(ox + 3, ox + 12, oy + 15, GREY)
        self.B.hline(ox + 3, ox + 12, oy + 2, TERRA)
        if open_:
            # warm light leaking below the door and a welcome mat
            self.B.hline(ox + 5, ox + 10, oy + 14, GOLD)

    def render(self):
        self.ground()
        for ty in range(RH):
            for tx in range(RW):
                o = self.obj(tx, ty)
                if o and o.get('sprite') == 'rug':
                    _rug(self, tx * T, ty * T, o)
        self.details()
        self.pier()
        self.shade_below()
        self.walls()
        self.fence()
        self.rocks_bushes()
        self.houses()
        self.trees()
        self.decos()
        return self.bg, self.fg

    def decos(self):
        done = set()
        for ty in range(RH):
            for tx in range(RW):
                o = self.obj(tx, ty)
                if not o or o.get('type') not in ('deco', 'sign') or (tx, ty) in done:
                    continue
                sp = o.get('bake') or o.get('sprite')
                if sp == 'rug':
                    continue
                if sp in INTERIOR:
                    INTERIOR[sp](self, tx * T, ty * T, o)
                    continue
                if sp == 'awning':
                    self.awning(tx, ty, o)
                    continue
                if sp == 'well':
                    # 2x2 stone well, anchored at its top-left tile
                    for dy in range(2):
                        for dx in range(2):
                            done.add((tx + dx, ty + dy))
                    ox, oy = tx * T, ty * T
                    cx, cy = ox + 16, oy + 18
                    for y in range(oy + 2, oy + 32):
                        for x in range(ox + 1, ox + 31):
                            nx, ny = (x - cx) / 14.5, (y - cy) / 12.5
                            rr = nx * nx + ny * ny
                            if rr > 1:
                                continue
                            if rr > 0.55:
                                brick = ((x // 4) + (y // 3)) % 2
                                col = LILAC if ny < 0 else GREY
                                if brick and rr < 0.9:
                                    col = FOG if ny < 0 else LILAC
                                if rr > 0.92:
                                    col = INK2
                            else:
                                col = NAVY if ny > -0.2 else INK
                                if hash2(x, y, 5) > 0.93:
                                    col = BLUE
                            self.B.put(x, y, col)
                    # roof posts + little roof
                    for y in range(oy - 6, oy + 14):
                        for x in (ox + 3, ox + 4, ox + 27, ox + 28):
                            self.B.put(x, y, RUST if x % 2 else WINE)
                    for y in range(oy - 10, oy - 3):
                        w = (y - (oy - 10)) * 2 + 16
                        for x in range(int(cx - w / 2), int(cx + w / 2)):
                            tgt = self.F
                            tgt.put(x, y, TERRA if (y % 2) else RUST)
                    self.F.hline(int(cx - 15), int(cx + 15), oy - 3, WINE)
                    # bucket rope
                    self.B.vline(int(cx), oy - 3, oy + 10, TAN)
                    self.B.rect(int(cx) - 2, oy + 10, 5, 4, RUST)


def _window(self, ox, oy, o):
    w = o.get('w', 2) * T
    x0, y0 = ox + 3, oy - 10
    self.B.rect(x0 - 2, y0 - 2, w - 2, 20, WINE)
    self.B.rect(x0 - 1, y0 - 1, w - 4, 18, RUST)
    for y in range(16):
        for x in range(w - 6):
            c = NAVY if y < 9 else INDIGO
            if (x + y * 3) % 23 == 0:
                c = WHITE
            self.B.put(x0 + x, y0 + y, c)
    self.B.disc(x0 + w - 12, y0 + 5, 2.5, MIST)
    self.B.vline(x0 + (w - 6) // 2, y0, y0 + 15, RUST)
    self.B.hline(x0, x0 + w - 7, y0 + 8, RUST)
    # curtains
    for y in range(-2, 18):
        for k in range(3):
            self.B.put(x0 - 3 + k, y0 + y, CRIMSON if k else BLOOD)
            self.B.put(x0 + w - 6 + k, y0 + y, CRIMSON if k < 2 else BLOOD)
    self.B.hline(x0 - 4, x0 + w - 2, y0 - 3, MUD)
    self.lights.append([x0 + (w - 6) // 2, y0 + 20, 30, 'moon'])


def _fireplace(self, ox, oy, o):
    # 2 tiles wide, stands in the lower wall row, chimney breast above
    x0, y0 = ox, oy - 14
    self.B.rect(x0, y0, 32, 30, GREY)
    for y in range(30):
        for x in range(32):
            if (x + (4 if (y // 4) % 2 else 0)) % 8 == 0 or y % 4 == 3:
                self.B.put(x0 + x, y0 + y, INK2)
            elif hash2(x // 8, y // 4, 3) > 0.6:
                self.B.put(x0 + x, y0 + y, LILAC)
    self.B.rect(x0 - 1, y0 + 12, 34, 3, RUST); self.B.hline(x0 - 1, x0 + 32, y0 + 12, TERRA)
    self.B.rect(x0 + 7, y0 + 17, 18, 13, INK)
    self.B.rect(x0 + 9, y0 + 26, 14, 2, MUD)
    # small things on the mantel
    self.B.rect(x0 + 4, y0 + 8, 3, 4, GOLD); self.B.rect(x0 + 24, y0 + 7, 4, 5, SEA); self.B.put(x0 + 25, y0 + 6, AQUA)
    self.lights.append([x0 + 16, y0 + 26, 46, 'fire'])


def _shelf(self, ox, oy, o):
    x0, y0 = ox + 1, oy - 14
    self.B.rect(x0, y0, 14, 30, RUST)
    self.B.rect(x0 + 1, y0 + 1, 12, 28, WINE)
    for sy in (9, 19):
        self.B.hline(x0 + 1, x0 + 12, y0 + sy, TERRA)
    cols = [SCARLET, TEAL, GOLD, INDIGO, SAGE, MAUVE]
    for i in range(10):
        bx = x0 + 2 + (i % 5) * 2
        by = y0 + (2 if i < 5 else 12)
        h = 6 + int(hash2(i, 2, 3) * 2)
        self.B.rect(bx, by + (7 - h), 2, h, cols[i % len(cols)])
    # tiny lighthouse model
    self.B.rect(x0 + 5, y0 + 21, 3, 7, MIST); self.B.hline(x0 + 5, x0 + 7, y0 + 23, SCARLET); self.B.hline(x0 + 5, x0 + 7, y0 + 26, SCARLET)
    self.B.put(x0 + 6, y0 + 20, GOLD)


def _table(self, ox, oy, o):
    w = o.get('w', 2) * T
    x0, y0 = ox + 1, oy + 2
    for x in range(w - 2):
        for y in range(10):
            self.B.put(x0 + x, y0 + y, TERRA if y < 7 else RUST)
    self.B.hline(x0, x0 + w - 3, y0, PEACH)
    self.B.rect(x0 + 1, y0 + 10, 2, 4, RUST); self.B.rect(x0 + w - 5, y0 + 10, 2, 4, RUST)
    self.B.hline(x0, x0 + w - 2, y0 + 14, (24, 16, 32, 90))
    # cloth + photo frame + teacup
    self.B.rect(x0 + 4, y0 + 1, w - 10, 6, MIST)
    self.B.rect(x0 + 6, y0 - 4, 7, 7, GOLD); self.B.rect(x0 + 7, y0 - 3, 5, 5, SKY); self.B.put(x0 + 9, y0 - 1, INK2); self.B.put(x0 + 10, y0 - 1, SCARLET)
    self.B.rect(x0 + w - 12, y0 + 1, 4, 3, WHITE); self.B.put(x0 + w - 8, y0 + 2, WHITE)


def _chair(self, ox, oy, o):
    x0, y0 = ox + 4, oy - 2
    self.B.rect(x0, y0, 8, 6, RUST); self.B.hline(x0, x0 + 7, y0, TERRA)
    self.B.rect(x0, y0 + 6, 8, 4, TERRA)
    self.B.vline(x0, y0 + 10, y0 + 15, WINE); self.B.vline(x0 + 7, y0 + 10, y0 + 15, WINE)


def _rug(self, ox, oy, o):
    w, h = o.get('w', 3) * T, o.get('h', 2) * T
    for y in range(4, h - 4):
        for x in range(4, w - 4):
            e = min(x - 4, y - 4, w - 5 - x, h - 5 - y)
            c = WINE if e < 2 else (GOLD if e == 3 else (CRIMSON if ((x // 4) + (y // 4)) % 2 else MAUVE))
            self.B.put(ox + x, oy + y, c)


def _plant(self, ox, oy, o):
    self.B.rect(ox + 5, oy + 8, 6, 6, TERRA); self.B.hline(ox + 4, ox + 11, oy + 8, PEACH)
    for i in range(9):
        a = i / 9 * math.pi
        for r in range(2, 7):
            self.B.put(ox + 8 + int(math.cos(a) * r), oy + 7 - int(math.sin(a) * r * 1.2), GREEN if r < 5 else LEAF)


def _nightstand(self, ox, oy, o):
    x0, y0 = ox + 3, oy + 2
    self.B.rect(x0, y0, 10, 9, RUST); self.B.hline(x0, x0 + 9, y0, TERRA); self.B.rect(x0 + 1, y0 + 9, 2, 4, WINE); self.B.rect(x0 + 7, y0 + 9, 2, 4, WINE)
    self.B.hline(x0 + 2, x0 + 7, y0 + 4, WINE); self.B.put(x0 + 5, y0 + 5, GOLD)
    # candle in a holder + medicine bottle
    self.B.rect(x0 + 2, y0 - 2, 3, 2, GOLD); self.B.rect(x0 + 3, y0 - 6, 1, 4, MIST); self.B.put(x0 + 3, y0 - 7, LEMON)
    self.B.rect(x0 + 6, y0 - 4, 2, 4, SEA); self.B.put(x0 + 6, y0 - 5, MIST)
    self.lights.append([x0 + 3, y0 - 7, 34, 'warm'])


INTERIOR = {'nightstand': _nightstand, 'window': _window, 'fireplace': _fireplace, 'shelf': _shelf, 'table': _table, 'chair': _chair, 'rug': _rug, 'plant': _plant}


def _awning(self, tx, ty, o):
    """striped shop awning on the wall row (tx,ty is its left tile), with an optional sign"""
    w = o.get('w', 3)
    ox, oy = tx * T, ty * T
    cols = o.get('colors', 'red')
    a, b = (SCARLET, WHITE) if cols == 'red' else (SEA, WHITE)
    for y in range(0, 6):
        for x in range(-2, w * T + 2):
            k = ((x + 2) // 4) % 2
            col = a if k == 0 else b
            if y == 5:
                col = (BLOOD if k == 0 else FOG) if (x // 2) % 2 == 0 else CLEAR
            if y == 4:
                col = BLOOD if k == 0 else MIST
            if col != CLEAR:
                self.B.put(ox + x, oy + 1 + y, col)
    sign = o.get('sign')
    if sign == 'bread':
        sx, sy = ox + w * T // 2 - 7, oy - 9
        self.F.rect(sx, sy, 14, 9, WINE); self.F.rect(sx + 1, sy + 1, 12, 7, PEACH)
        self.F.rect(sx + 3, sy + 3, 8, 3, TERRA); self.F.hline(sx + 4, sx + 9, sy + 2, HONEY)
        self.F.put(sx + 5, sy + 4, PEACH); self.F.put(sx + 8, sy + 4, PEACH)
        self.F.vline(sx + 2, sy - 2, sy, INK2); self.F.vline(sx + 11, sy - 2, sy, INK2)
    self.lights.append([ox + w * T // 2, oy + 9, 30, 'warm'])


RoomArt.awning = _awning


def render_all(levels_json, out_dir):
    rooms = json.load(open(levels_json))
    os.makedirs(out_dir, exist_ok=True)
    meta = {}
    for rid, room in rooms.items():
        art = RoomArt(room)
        bg, fg = art.render()
        bg.save(os.path.join(out_dir, f'{rid}_bg.png'))
        fgb = fg.getbbox()
        fg.save(os.path.join(out_dir, f'{rid}_fg.png'))
        meta[rid] = {'lights': art.lights, 'fg': bool(fgb)}
    json.dump(meta, open(os.path.join(out_dir, 'rooms_meta.json'), 'w'), separators=(',', ':'))
    return list(rooms)


if __name__ == '__main__':
    ids = render_all(sys.argv[1], sys.argv[2])
    print('rendered', ids)
