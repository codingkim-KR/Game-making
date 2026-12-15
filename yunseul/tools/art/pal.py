# Resurrect 64 palette (Lospec, by Kerrie Lake) + small pixel helpers shared by the art tools.
import math

HEX = ['#2e222f', '#3e3546', '#625565', '#966c6c', '#ab947a', '#694f62', '#7f708a', '#9babb2', '#c7dcd0', '#ffffff',
       '#6e2727', '#b33831', '#ea4f36', '#f57d4a', '#ae2334', '#e83b3b', '#fb6b1d', '#f79617', '#f9c22b', '#7a3045',
       '#9e4539', '#cd683d', '#e6904e', '#fbb954', '#4c3e24', '#676633', '#a2a947', '#d5e04b', '#fbff86', '#165a4c',
       '#239063', '#1ebc73', '#91db69', '#cddf6c', '#313638', '#374e4a', '#547e64', '#92a984', '#b2ba90', '#0b5e65',
       '#0b8a8f', '#0eaf9b', '#30e1b9', '#8ff8e2', '#323353', '#484a77', '#4d65b4', '#4d9be6', '#8fd3ff', '#45293f',
       '#6b3e75', '#905ea9', '#a884f3', '#eaaded', '#753c54', '#a24b6f', '#cf657f', '#ed8099', '#831c5d', '#c32454',
       '#f04f78', '#f68181', '#fca790', '#fdcbb0']


def rgba(h, a=255):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), a)


P = [rgba(h) for h in HEX]
CLEAR = (0, 0, 0, 0)

# named colours
INK = P[0]; INK2 = P[1]; GREY = P[2]; ROSEGREY = P[3]; TAN = P[4]; PLUM = P[5]; LILAC = P[6]; FOG = P[7]; MIST = P[8]; WHITE = P[9]
BLOOD = P[10]; RED = P[11]; VERMIL = P[12]; ORANGE = P[13]; CRIMSON = P[14]; SCARLET = P[15]; FIRE = P[16]; AMBER = P[17]; GOLD = P[18]
WINE = P[19]; RUST = P[20]; TERRA = P[21]; PEACH = P[22]; HONEY = P[23]; MUD = P[24]; OLIVE = P[25]; MOSS = P[26]; LIME = P[27]; LEMON = P[28]
PINE = P[29]; GREEN = P[30]; JADE = P[31]; LEAF = P[32]; SPRING = P[33]; COAL = P[34]; SLATEGREEN = P[35]; SAGE = P[36]; LICHEN = P[37]; HAY = P[38]
TEALD = P[39]; TEAL = P[40]; SEA = P[41]; AQUA = P[42]; ICE = P[43]; NAVY = P[44]; INDIGO = P[45]; BLUE = P[46]; SKY = P[47]; PALE = P[48]
EGGPLANT = P[49]; PURPLE = P[50]; VIOLET = P[51]; LAVENDER = P[52]; PINKMIST = P[53]; MAUVE = P[54]; ROSE = P[55]; PINK = P[56]; SALMON = P[57]
MAGENTA = P[58]; CERISE = P[59]; HOTPINK = P[60]; CORAL = P[61]; SKIN2 = P[62]; SKIN = P[63]


def hash2(x, y, s=0):
    n = (x * 374761393 + y * 668265263 + s * 982451653 + 0x9E3779B9) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    n = (n ^ (n >> 16)) & 0xffffffff
    return (n & 0xffffff) / 0x1000000


def smooth(t):
    return t * t * (3 - 2 * t)


def vnoise(x, y, scale, seed=0):
    fx, fy = x / scale, y / scale
    ix, iy = math.floor(fx), math.floor(fy)
    tx, ty = smooth(fx - ix), smooth(fy - iy)
    a = hash2(ix, iy, seed); b = hash2(ix + 1, iy, seed); c = hash2(ix, iy + 1, seed); d = hash2(ix + 1, iy + 1, seed)
    return (a + (b - a) * tx) + ((c + (d - c) * tx) - (a + (b - a) * tx)) * ty


def fbm(x, y, scale, seed=0, octaves=3):
    v, amp, tot = 0.0, 1.0, 0.0
    for o in range(octaves):
        v += vnoise(x, y, scale / (2 ** o), seed + o * 17) * amp
        tot += amp
        amp *= 0.5
    return v / tot


BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def dither(v, x, y):
    """v in [0,1] -> True/False using 4x4 ordered dithering"""
    return v * 16 > BAYER[y & 3][x & 3] + 0.5


def mix(c1, c2, t):
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * t)) for i in range(4))


class Canvas:
    def __init__(self, img):
        self.img = img
        self.px = img.load()
        self.w, self.h = img.size

    def put(self, x, y, c):
        if c is None:
            return
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            if len(c) == 4 and c[3] < 255:
                if c[3] == 0:
                    return
                o = self.px[x, y]
                a = c[3] / 255
                self.px[x, y] = (int(o[0] * (1 - a) + c[0] * a), int(o[1] * (1 - a) + c[1] * a), int(o[2] * (1 - a) + c[2] * a), max(o[3], c[3]))
            else:
                self.px[x, y] = c

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def rect(self, x, y, w, h, c):
        for j in range(h):
            for i in range(w):
                self.put(x + i, y + j, c)

    def hline(self, x0, x1, y, c):
        for x in range(x0, x1 + 1):
            self.put(x, y, c)

    def vline(self, x, y0, y1, c):
        for y in range(y0, y1 + 1):
            self.put(x, y, c)

    def disc(self, cx, cy, r, c):
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.put(x, y, c)


def draw_grid(cv, ox, oy, rows, cmap, flip=False):
    """paint an ASCII grid; cmap maps char -> colour (None/'.' = skip)"""
    for y, row in enumerate(rows):
        w = len(row)
        for x, ch in enumerate(row):
            col = cmap.get(ch)
            if col is None:
                continue
            xx = (w - 1 - x) if flip else x
            cv.put(ox + xx, oy + y, col)


def outline(img, color=INK, diag=False):
    """add a 1px outline around opaque pixels (in place)"""
    w, h = img.size
    src = img.load()
    alpha = [[src[x, y][3] > 0 for x in range(w)] for y in range(h)]
    pts = []
    for y in range(h):
        for x in range(w):
            if alpha[y][x]:
                continue
            nb = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, -1), (1, -1), (-1, 1)] if diag else [])
            for dx, dy in nb:
                xx, yy = x + dx, y + dy
                if 0 <= xx < w and 0 <= yy < h and alpha[yy][xx]:
                    pts.append((x, y))
                    break
    for x, y in pts:
        src[x, y] = color
