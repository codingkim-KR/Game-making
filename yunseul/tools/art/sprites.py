# Hand-placed pixel sprites (ASCII grids) + small procedural helpers -> one texture atlas for Phaser.
import json, os, sys
from PIL import Image
from pal import *

SPR = {}          # name -> Image
ANCH = {}         # name -> (ax, ay) anchor in pixels (feet / centre)


def grid(rows, cmap, w=None, h=None):
    h = h or len(rows)
    w = w or max(len(r) for r in rows)
    img = Image.new('RGBA', (w, h), CLEAR)
    cv = Canvas(img)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            c = cmap.get(ch)
            if c:
                cv.put(x, y, c)
    return img


def add(name, img, anchor=None, out=True):
    if out:
        img = img.copy()
        outline(img, INK)
    SPR[name] = img
    ANCH[name] = anchor or (img.width / 2, img.height - 2)
    return img


def flip(img):
    return img.transpose(Image.FLIP_LEFT_RIGHT)


def shift(img, dx, dy):
    out = Image.new('RGBA', img.size, CLEAR)
    out.paste(img, (dx, dy), img)
    return out


def paste(base, top, dx=0, dy=0):
    out = base.copy()
    out.alpha_composite(top, (max(0, dx), max(0, dy)))
    return out


# ------------------------------------------------------------------ 하늬 (player)
HANUI = {
    'h': NAVY, 'H': INDIGO, 'x': INK, 's': SKIN, 'S': SKIN2, 'e': INK, 'b': CORAL, 'w': WHITE,
    'r': SCARLET, 'R': CRIMSON, 'c': BLUE, 'C': INDIGO, 'k': SKY, 'l': INK2, 'f': RUST, 'F': WINE,
    'L': GOLD, 'A': AMBER, 'g': LEMON, 'G': WHITE, 'm': SALMON, 'Y': GOLD,
}
# body (rows 0..16) without legs; legs drawn per frame
H_DOWN = [
    "................",
    "................",
    ".....hhhhhh.....",
    "....hhHHhhhh....",
    "...hhHhhhhhYh...",
    "...hhhhhhhhhh...",
    "...hhsssssshh...",
    "...hsessssesh...",
    "...hsessssesh...",
    "...hbssmmssbh...",
    "....hSssssSh....",
    ".....rrrrrr.....",
    "....crrRRrrc....",
    "...CccrRRrccC...",
    "...CckcRrcckC...",
    "...sccccccccs...",
    "....CCCCCCCC....",
]
H_UP = [
    "................",
    "................",
    ".....hhhhhh.....",
    "....hhhhhhhh....",
    "...hhhhHHhhhh...",
    "...hhhHhhhhhh...",
    "...hhhhhhhhhh...",
    "...hhhhhhhhhh...",
    "...hhhhhhhhhh...",
    "...hhhhhhhhhh...",
    "....hhhhhhhh....",
    ".....rrrrrr.....",
    "....crrrrrrc....",
    "...CcccrRcccC...",
    "...CcccrRcccC...",
    "...scccccccCs...",
    "....CCCCCCCC....",
]
H_SIDE = [
    "................",
    "................",
    "......hhhhh.....",
    ".....hhhHHhh....",
    "....hYhhhhHhh...",
    "....hhhhhhhhhh..",
    "....hhhhhhssss..",
    "....hhhhhsssess.",
    "....hhhhhsssess.",
    "....hhhhhsbsss..",
    ".....hhhhSsss...",
    "......rrrrr.....",
    ".....RrrrRcc....",
    "....rRcccccc....",
    "....r.cckccc....",
    "......ccccsc....",
    "......CCCCC.....",
]
LEGS = {
    'down0': ["....llll.lll....", "....ff...ff....."],
    'downA': ["....ll....ll....", "....ff....ff...."],   # legs apart (contact)
    'downB': [".....l....ll....", ".....f....ff...."],
    'side0': [".......ll.......", ".......ff......."],
    'sideA': ["......l..l......", ".....ff..ff....."],
    'sideB': [".......ll.......", ".......fF......."],
}
LANTERN = {'L': GOLD, 'A': AMBER, 'g': LEMON, 'G': WHITE, 'x': INK2}
LANT = [".x.", "LAL", "LgL", "LGL", "LLL"]


def hanui_frame(body, legs, lantern_at=None, bob=0, mirror=False):
    img = Image.new('RGBA', (16, 21), CLEAR)
    b = grid(body, HANUI, 16, 17)
    l = grid(legs, HANUI, 16, 2)
    img.alpha_composite(l, (0, 17))
    img.alpha_composite(b, (0, bob))
    if lantern_at:
        lx, ly = lantern_at
        img.alpha_composite(grid(LANT, LANTERN, 3, 5), (lx, ly + bob))
    if mirror:
        img = flip(img)
    return img


def build_hanui():
    # down: lantern hangs from the right hand (viewer left)
    for i, (legs, bob) in enumerate([('downA', 0), ('down0', -1), ('downB', 0), ('down0', -1)]):
        lg = LEGS[legs] if legs != 'downB' else [r[::-1] for r in LEGS['downB']]
        add(f'hanui_d{i}', hanui_frame(H_DOWN, lg, (1, 14), bob))
        add(f'hanui_u{i}', hanui_frame(H_UP, lg, (12, 13), bob))
        sl = LEGS['sideA'] if i % 2 == 0 else LEGS['sideB']
        add(f'hanui_r{i}', hanui_frame(H_SIDE, sl, (12, 13), bob))
        add(f'hanui_l{i}', flip(SPR[f'hanui_r{i}']), out=False)
        ANCH[f'hanui_l{i}'] = ANCH[f'hanui_r{i}']
    for d in 'dulr':
        # idle = standing frame; idle breath = bob
        SPR[f'hanui_{d}idle'] = SPR[f'hanui_{d}0'] if d in 'lr' else None
    add('hanui_didle', hanui_frame(H_DOWN, LEGS['down0'], (1, 14), 0))
    add('hanui_uidle', hanui_frame(H_UP, LEGS['down0'], (12, 13), 0))
    add('hanui_ridle', hanui_frame(H_SIDE, LEGS['side0'], (12, 13), 0))
    add('hanui_lidle', flip(SPR['hanui_ridle']), out=False); ANCH['hanui_lidle'] = ANCH['hanui_ridle']
    # raise lantern (flash)
    raised = hanui_frame(H_DOWN, LEGS['down0'], None, 0)
    raised.alpha_composite(grid(LANT, LANTERN, 3, 5), (6, 0))
    add('hanui_flash', raised)



# ------------------------------------------------------------------ 할아버지 (grandfather, lighthouse keeper)
GRAND = {'n': NAVY, 'N': INK2, 'Y': GOLD, 'w': MIST, 'W': FOG, 's': SKIN, 'S': SKIN2, 'e': INK, 'c': TEALD, 'C': INK2,
         'k': TEAL, 'p': GREY, 'f': MUD, 'm': ROSE, 'b': CORAL}
G_DOWN = [
    "................",
    ".....nnnnnn.....",
    "....nnnnYnnn....",
    "...NNNNNNNNNN...",
    "...wssssssssw...",
    "...wsessssesw...",
    "...wSssssssSw...",
    "...wSswwwwsSw...",
    "....wwwwwwww....",
    "....wwWwwWww....",
    ".....wwWWww.....",
    "....ccwwwwcc....",
    "...ccccwwcccc...",
    "...cCcYccYcCc...",
    "...cCcckkccCc...",
    "...sCcYccYcCs...",
    "....cccccccc....",
    "....CCCCCCCC....",
]
G_UP = [
    "................",
    ".....nnnnnn.....",
    "....nnnnnnnn....",
    "...NNNNNNNNNN...",
    "...wwwwwwwwww...",
    "...wwwWWWwwww...",
    "...wwwwwwwwww...",
    "...Swwwwwwwws...",
    "....wwwwwwww....",
    ".....wwwwww.....",
    ".....cccccc.....",
    "....cccccccc....",
    "...cccccccccc...",
    "...cCcccccccCc..",
    "...cCcccccccCc..",
    "...sCccccccCs...",
    "....cccccccc....",
    "....CCCCCCCC....",
]
G_SIDE = [
    "................",
    "......nnnnnn....",
    ".....nnnnnnYn...",
    ".....NNNNNNNNNN.",
    ".....wwwssssss..",
    ".....wwwsssses..",
    ".....wwwssssss..",
    ".....wwwSswwwws.",
    "......wwwwwwww..",
    "......wwWwwWw...",
    ".......wwwww....",
    "......cccwwc....",
    ".....cccccccc...",
    ".....cCccccYc...",
    ".....cCcckkcc...",
    ".....cCcccsYc...",
    "......ccccccc...",
    "......CCCCCCC...",
]
G_LEGS = {
    'down0': ["....pppp.ppp....", "....ff...ff....."],
    'downA': ["....pp....pp....", "....ff....ff...."],
    'side0': ["........pp......", "........ff......"],
    'sideA': ["......pp..pp....", ".....ff...ff...."],
}


def person_frame(body, legs, cmap, h_body, extra=None, bob=0):
    img = Image.new('RGBA', (16, h_body + 4), CLEAR)
    img.alpha_composite(grid(legs, cmap, 16, 2), (0, h_body))
    img.alpha_composite(grid(body, cmap, 16, h_body), (0, bob))
    return img


def build_grandpa():
    for i in range(4):
        lg = G_LEGS['downA'] if i % 2 == 0 else G_LEGS['down0']
        bob = 0 if i % 2 == 0 else -1
        add(f'grand_d{i}', person_frame(G_DOWN, lg, GRAND, 18, bob=bob))
        add(f'grand_u{i}', person_frame(G_UP, lg, GRAND, 18, bob=bob))
        add(f'grand_r{i}', person_frame(G_SIDE, G_LEGS['sideA'] if i % 2 == 0 else G_LEGS['side0'], GRAND, 18, bob=bob))
        SPR[f'grand_l{i}'] = flip(SPR[f'grand_r{i}']); ANCH[f'grand_l{i}'] = ANCH[f'grand_r{i}']
    add('grand_didle', person_frame(G_DOWN, G_LEGS['down0'], GRAND, 18))
    add('grand_uidle', person_frame(G_UP, G_LEGS['down0'], GRAND, 18))
    add('grand_ridle', person_frame(G_SIDE, G_LEGS['side0'], GRAND, 18))
    SPR['grand_lidle'] = flip(SPR['grand_ridle']); ANCH['grand_lidle'] = ANCH['grand_ridle']
    # sick in bed (32x24): quilt, pillow, white hair
    bed = grid([
        "................................",
        "..RRRRRRRRRRRRRRRRRRRRRRRRRRRR..",
        "..RrrrrrrrrrrrrrrrrrrrrrrrrrrR..",
        "..RrMMMMMMMMMr..............rR..",
        "..RrMwwwwwwwMr..............rR..",
        "..RrMwwwWwwwMr..............rR..",
        "..RMMwSsssswMMMMMMMMMMMMMMMMMR..",
        "..RMwSsessswbQqQqQqQqQqQqQqQqR..",
        "..RMwwSsssswbqQqQqQqQqQqQqQqQR..",
        "..RMwwwWWwwbQqQqQqQqQqQqQqQqQR..",
        "..RMMwwwwwbbqQqQqQqQqQqQqQqQqR..",
        "..RMMMMbbbbQqQqQqQqQqQqQqQqQqR..",
        "..RMMMbQqQqQqQqQqQqQqQqQqQqQqR..",
        "..RMMbqQqQqQqQqQqQqQqQqQqQqQqR..",
        "..RMMbQqQqQqQqQqQqQqQqQqQqQqQR..",
        "..RMMbqQqQqQqQqQqQqQqQqQqQqQqR..",
        "..RRRbbbbbbbbbbbbbbbbbbbbbbbbR..",
        "..RrrrrrrrrrrrrrrrrrrrrrrrrrrR..",
        "..RRRRRRRRRRRRRRRRRRRRRRRRRRRR..",
        "..RR........................RR..",
        "..RR........................RR..",
    ], {'R': RUST, 'r': TERRA, 'M': MIST, 'w': MIST, 'W': FOG, 's': SKIN, 'S': SKIN2, 'e': INK, 'b': INDIGO,
        'Q': BLUE, 'q': SKY})
    add('bed_grand', bed, (16, 20))


# ------------------------------------------------------------------ frozen villagers (single poses)
VIL = {'t': WHITE, 'T': FOG, 's': SKIN, 'S': SKIN2, 'e': INK, 'a': MIST, 'A': FOG, 'c': TERRA, 'C': RUST, 'p': GREY, 'f': MUD,
       'b': HONEY, 'B': PEACH, 'y': RUST, 'h': MUD, 'H': OLIVE, 'g': LILAC, 'G': GREY, 'v': PURPLE, 'V': EGGPLANT, 'k': VIOLET,
       'r': SCARLET, 'R': CRIMSON, 'o': ORANGE, 'O': FIRE, 'w': WHITE, 'n': NAVY, 'N': INK2, 'i': BLUE, 'I': INDIGO, 'l': TAN, 'L': ROSEGREY,
       'm': SALMON, 'q': SEA, 'Q': TEAL, 'z': GOLD}
BAKER = [   # 덕배 아저씨: chef hat, apron, tray of bread
    "................",
    ".....tttttt.....",
    "....ttTtttTt....",
    "....tttttttt....",
    "....TTTTTTTT....",
    "...hsssssssh....",
    "...hsessssesh...",
    "...hsSssssSsh...",
    "....shhhhhhs....",
    ".....shhhhs.....",
    "..bBbBbBbBbBb...",
    "..yyyyyyyyyyy...",
    "...sccaaaacs....",
    "..ccccaaaacccc..",
    "..ccccaAaaccccc.",
    "..ccccaaaacccc..",
    "...cccaaaaccc...",
    "....CCaaAaCC....",
    "....pp....pp....",
    "....ff....ff....",
]
GRANNY = [  # 순자 할머니: bun, shawl, sweeping
    "..........z.....",
    ".......ggg......",
    "......gGggg.....",
    ".....gggggggg...",
    ".....gsssssg....",
    ".....gseesesg...",
    ".....gsSsSssg...",
    "......ssmsss....",
    ".....vvvvvvvv...",
    "....vkvvvvkvvv..",
    "....vvvvvvvvvv..",
    "...svVvvvvvVvs..",
    "....VVVVVVVVVl..",
    ".....iiiiiiiil..",
    ".....iiiiiiil...",
    ".....IIIIIIl....",
    "......ff..fl....",
    "..........lLL...",
    ".........lLlLl..",
    "........LlLlLl..",
]
BOY = [     # 도윤: mid-jump, arms up
    "..s..........s..",
    "..s..rrrrrr..s..",
    "..s.rrrrrrRr.s..",
    "...sRRRRRRRRs...",
    "...shssssssh.s..",
    "....hseSSesh....",
    "....hsssssss....",
    ".....ssmmss.....",
    "....iiiiiiii....",
    "...iiwwwwwwii...",
    "...iiiiiiiiii...",
    "....iiwwwwii....",
    "....IIIIIIII....",
    ".....pp..pp.....",
    "....pp....pp....",
    "....ff....ff....",
]
GIRL = [    # 서아: pigtails, holding kite string
    "...........l....",
    "..hh.....hh.l...",
    ".hhhhhhhhhhh.l..",
    "..hhhhhhhhhh..l.",
    "..hhssssssh...l.",
    "..hseSsSesh...l.",
    "...hssssssh..sl.",
    "....ssmmss...s..",
    "....mmmmmmmmmm..",
    "...mmwmmmmwmm...",
    "...smmmmmmmm....",
    "....mmmmmmmm....",
    "...mmmmmmmmmm...",
    "...MMMMMMMMMM...",
    ".....ss..ss.....",
    ".....ff..ff.....",
]
SAILOR = [  # 미루: ferry sailor, striped shirt, rope coil
    "................",
    ".....nnnnnn.....",
    "....nnnnnnnn....",
    "....wwwwwwww....",
    "....hsssssh.....",
    "...hhseseeshh...",
    "...hhssSsSshh...",
    "....hssmmssh....",
    ".....hssssh.....",
    "....wnwnwnwn....",
    "...wwnwnwnwnw...",
    "...nwnwnwnwnw...",
    "..s.wnwnwnwn.s..",
    "..lLlwnwnwnwlLl.",
    "..LlLnnnnnnnLlL.",
    "...lL.IIIIII.Ll.",
    "......II..II....",
    "......ff..ff....",
]
CAT = [     # 누룽지: orange tabby, mid-pounce
    "................",
    "...o.o..........",
    "...oooo.........",
    "..oeoeo.........",
    "..oommoooooo..o.",
    "...oOoOoOoOoo.o.",
    "....ooooooooooo.",
    "...oo.oooo.oo...",
    "..oo...........",
]


def build_villagers():
    add('npc_baker', grid(BAKER, VIL, 16, 21))
    add('npc_granny', grid(GRANNY, VIL, 16, 21))
    add('npc_boy', grid(BOY, VIL, 16, 17))
    add('npc_girl', grid(GIRL, VIL, 16, 17))
    add('npc_sailor', grid(SAILOR, VIL, 16, 19))
    add('npc_cat', grid(CAT, VIL, 16, 10))
    kite = grid([
        "....r....",
        "...rRr...",
        "..rRwRr..",
        ".rRwwwRr.",
        "rrrrRrrrr",
        ".zRwwwRz.",
        "..zRwRz..",
        "...zRz...",
        "....z....",
        "....l....",
        "...l.....",
    ], VIL)
    add('kite', kite, (4, 10))


# ------------------------------------------------------------------ 멈춤이 (time sentinel)
SENT_BODY = [
    "................",
    ".....dddddd.....",
    "....dDDDDDDd....",
    "...dDkkkkkkDd...",
    "...dkkkkkkkkd...",
    "...dkkkkkkkkd...",
    "...dkkkkkkkkd...",
    "...dkkkkkkkkd...",
    "...ddkkkkkkdd...",
    "..dddkkkkkkddd..",
    "..dDdddddddddd..",
    "..dDddddddddDd..",
    "..ddddddddddDd..",
    "...dddddddddd...",
]
TAILS = [
    ["...dd.dddd.dd...", "....d..dd..d....", "........d......."],
    ["...dd.dddd.dd...", "...d...dd...d...", ".......d........"],
]
SENT_C = {'d': EGGPLANT, 'D': PURPLE, 'k': INK}


def clock_face(img, ox, oy, face, hand, rim, ang, ang2=None):
    cv = Canvas(img)
    # 6x5 face centred at (ox+3, oy+2)
    rows = [".ffff.", "ffffff", "ffffff", "ffffff", ".ffff."]
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch == 'f':
                cv.put(ox + x, oy + y, face)
    import math as m
    cx, cy = ox + 2.5, oy + 2
    for a, ln in ((ang, 2.6), (ang2 if ang2 is not None else ang + 2.3, 1.6)):
        for t in range(0, 4):
            d = t * ln / 3
            cv.put(round(cx + m.cos(a) * d), round(cy + m.sin(a) * d), hand)
    cv.put(round(cx), round(cy), rim)


def build_sentinel():
    import math as m
    dirs = {'d': m.pi / 2, 'u': -m.pi / 2, 'l': m.pi, 'r': 0.0}
    for d, a in dirs.items():
        for f in range(2):
            img = Image.new('RGBA', (16, 18), CLEAR)
            img.alpha_composite(grid(SENT_BODY + TAILS[f], SENT_C, 16, 17), (0, 0))
            clock_face(img, 5, 4, MIST, INK, WINE, a)
            add(f'sent_{d}{f}', img, (8, 15))
            img2 = Image.new('RGBA', (16, 18), CLEAR)
            img2.alpha_composite(grid(SENT_BODY + TAILS[f], SENT_C, 16, 17), (0, 0))
            clock_face(img2, 5, 4, SCARLET, WHITE, GOLD, a)
            add(f'sent_alert_{d}{f}', img2, (8, 15))
    for f in range(4):
        img = Image.new('RGBA', (16, 18), CLEAR)
        img.alpha_composite(grid(SENT_BODY + TAILS[f % 2], SENT_C, 16, 17), (0, 0))
        clock_face(img, 5, 4, LILAC, GREY, INK2, f * m.pi / 2 + 0.3, -f * m.pi / 2)
        add(f'sent_stun{f}', img, (8, 15))


# ------------------------------------------------------------------ 반디 (spark) and small fx
def build_fx():
    for f in range(4):
        img = Image.new('RGBA', (11, 11), CLEAR)
        cv = Canvas(img)
        r = [2.2, 2.6, 2.4, 2.0][f]
        for y in range(11):
            for x in range(11):
                d = ((x - 5) ** 2 + (y - 5) ** 2) ** 0.5
                if d < r * 0.5:
                    cv.put(x, y, WHITE)
                elif d < r:
                    cv.put(x, y, LEMON)
                elif d < r + 1.2:
                    cv.put(x, y, (249, 194, 43, 200))
        ray = [(5, 0), (5, 1), (5, 9), (5, 10), (0, 5), (1, 5), (9, 5), (10, 5)] if f % 2 == 0 else [(2, 2), (8, 8), (2, 8), (8, 2), (1, 1), (9, 9), (1, 9), (9, 1)]
        for x, y in ray:
            cv.put(x, y, (251, 255, 134, 220))
        add(f'bandi{f}', img, (5, 5), out=False)
    # generic particles
    for name, size, col in (('p_dot', 2, WHITE), ('p_dot3', 3, WHITE)):
        add(name, Image.new('RGBA', (size, size), col), (size / 2, size / 2), out=False)
    sp = grid([".w.", "www", ".w."], {'w': WHITE})
    add('p_spark', sp, (1, 1), out=False)
    st = grid(["...w...", "...w...", "..www..", "wwwWwww", "..www..", "...w...", "...w..."], {'w': WHITE, 'W': WHITE})
    add('p_star', st, (3, 3), out=False)
    shard = grid(["ww.", "www", ".w."], {'w': WHITE})
    add('p_shard', shard, (1, 1), out=False)
    # soft light / glow blobs (used by the lighting layer)
    for name, R in (('light64', 32), ('light32', 16), ('light16', 8)):
        img = Image.new('RGBA', (R * 2, R * 2), CLEAR)
        px = img.load()
        for y in range(R * 2):
            for x in range(R * 2):
                d = (((x + 0.5 - R) ** 2 + (y + 0.5 - R) ** 2) ** 0.5) / R
                if d < 1:
                    v = (1 - d) ** 1.6
                    # posterize into soft bands for a pixel-art feel
                    v = round(v * 14) / 14
                    px[x, y] = (255, 255, 255, int(255 * v))
        add(name, img, (R, R), out=False)
    shadow = Image.new('RGBA', (12, 5), CLEAR)
    cv = Canvas(shadow)
    for y in range(5):
        for x in range(12):
            if ((x - 5.5) / 6) ** 2 + ((y - 2) / 2.5) ** 2 < 1:
                cv.put(x, y, (20, 12, 28, 110))
    add('shadow', shadow, (6, 2.5), out=False)



# ------------------------------------------------------------------ puzzle objects
OBJ = {'p': GREY, 'P': LILAC, 'Q': FOG, 'q': INK2, 'r': TEALD, 'R': AQUA, 'I': ICE, 'w': WHITE, 'k': INK, 'g': GOLD, 'G': AMBER,
       'y': LEMON, 'b': RUST, 'B': TERRA, 'n': WINE, 'm': MUD, 'h': HONEY, 'z': PEACH, 'v': EGGPLANT, 'V': PURPLE, 's': MIST,
       'S': FOG, 'i': INDIGO, 'u': NAVY, 'e': SKY, 'o': ORANGE, 'f': FIRE, 'c': SCARLET, 'C': CRIMSON, 'x': GREY, 'l': SAGE, 'L': SLATEGREEN}


def build_objects():
    up = [
        "................",
        "................",
        "................",
        "....pppppppp....",
        "...pQQQQQQQQp...",
        "..pQPPPPPPPPQp..",
        "..pPPPPrrPPPPp..",
        "..pPPPrPPrPPPp..",
        "..pPPrPPPPrPPp..",
        "..pPPPrPPrPPPp..",
        "..pPPPPrrPPPPp..",
        "..qpPPPPPPPPpq..",
        "..qqppppppppqq..",
        "...qqqqqqqqqq...",
        "................",
        "................",
    ]
    add('plate0', grid(up, OBJ), (8, 8), out=False)
    down = [r.replace('r', 'R') for r in up]
    down = ["................"] + down[:11] + ["..qqppppppppqq..", "...qqqqqqqqqq...", "................", "................"]
    down = [r.replace('Q', 'P') for r in down]
    img = grid(down, OBJ)
    cv = Canvas(img)
    for (x, y) in ((7, 6), (8, 6), (6, 7), (9, 7), (5, 8), (10, 8), (6, 9), (9, 9), (7, 10), (8, 10)):
        cv.put(x, y + 1, ICE)
    add('plate1', img, (8, 8), out=False)

    # wooden gate in a fence line: 0 closed .. 3 open (horizontal fence) and a vertical version
    for f in range(4):
        img = Image.new('RGBA', (16, 20), CLEAR)
        cv = Canvas(img)
        L = [8, 6, 3, 0][f]
        for side in (0, 1):
            px = 1 if side == 0 else 14
            cv.rect(px - 1, 4, 3, 13, RUST); cv.vline(px - 1, 4, 16, TERRA); cv.hline(px - 1, px + 1, 3, PEACH)
            cv.put(px, 2, GOLD)
            for i in range(L):
                x = px + 2 + i if side == 0 else px - 2 - i
                for y in (7, 8, 12, 13):
                    cv.put(x, y, TERRA if y in (7, 12) else RUST)
                if i % 3 == 1:
                    cv.vline(x, 6, 14, TERRA)
                    cv.put(x, 14, RUST)
        if f == 0:
            # glowing time-lock in the middle
            cv.rect(7, 8, 2, 4, TEALD); cv.put(7, 9, AQUA); cv.put(8, 10, AQUA)
        add(f'gate{f}', img, (8, 16))
    for f in range(4):
        img = Image.new('RGBA', (16, 24), CLEAR)
        cv = Canvas(img)
        L = [12, 9, 5, 0][f]
        cv.rect(6, 0, 4, 4, RUST); cv.hline(6, 9, 0, PEACH)          # top post
        cv.rect(6, 20, 4, 4, RUST); cv.hline(6, 9, 20, PEACH)        # bottom post
        for i in range(L // 2):
            for x in (6, 7, 8, 9):
                cv.put(x, 4 + i, TERRA if x in (6, 7) else RUST)
                cv.put(x, 19 - i, TERRA if x in (6, 7) else RUST)
        if f == 0:
            cv.rect(7, 10, 2, 4, TEALD); cv.put(7, 11, AQUA); cv.put(8, 12, AQUA)
        add(f'gatev{f}', img, (8, 20))

    # portcullis (iron bars) that sink into the floor: 0 closed .. 3 open
    for f in range(4):
        img = Image.new('RGBA', (16, 24), CLEAR)
        cv = Canvas(img)
        hgt = [20, 13, 6, 0][f]
        top = 22 - hgt
        for x in (2, 5, 8, 11, 14):
            if hgt > 0:
                cv.vline(x - 1, top, 21, INK2); cv.vline(x, top, 21, LILAC); cv.put(x, top, FOG)
                cv.put(x, top - 1, GREY)
        if hgt > 3:
            for y in (top + 3, min(21, top + 11)):
                cv.hline(1, 14, y, GREY); cv.hline(1, 14, y + 1, INK2)
            if hgt > 12:
                cv.rect(6, top + 5, 4, 4, GOLD); cv.rect(7, top + 6, 2, 2, LEMON)
        cv.hline(0, 15, 22, INK2); cv.hline(0, 15, 23, GREY)
        add(f'bars{f}', img, (8, 20))

    # lever: off (left) / on (right)
    for f, lean in ((0, -1), (1, 1)):
        img = Image.new('RGBA', (16, 16), CLEAR)
        cv = Canvas(img)
        cv.rect(4, 10, 8, 4, GREY); cv.hline(4, 11, 10, FOG); cv.hline(4, 11, 13, INK2); cv.rect(6, 9, 4, 2, LILAC)
        for i in range(7):
            x = 8 + lean * (i // 2)
            cv.put(x, 9 - i, TERRA); cv.put(x - lean * 0 + (1 if lean < 0 else -1) * 0, 9 - i, TERRA)
        kx = 8 + lean * 3
        cv.disc(kx, 2, 1.6, SCARLET if f == 0 else JADE)
        cv.put(kx - 1, 1, WHITE)
        add(f'lever{f}', img, (8, 12))

    # street lamp 16x32: 0 unlit, 1-2 lit (flicker)
    for f in range(3):
        img = Image.new('RGBA', (16, 34), CLEAR)
        cv = Canvas(img)
        cv.rect(7, 10, 2, 21, INK2); cv.vline(7, 10, 30, GREY)
        cv.rect(5, 29, 6, 3, INK2); cv.hline(5, 10, 29, GREY)
        cv.hline(4, 11, 2, INK2); cv.hline(5, 10, 1, GREY); cv.put(7, 0, GREY); cv.put(8, 0, GREY)
        glass = [(INDIGO, NAVY), (LEMON, GOLD), (WHITE, LEMON)][f]
        for y in range(3, 9):
            cv.put(4, y, INK2); cv.put(11, y, INK2)
            for x in range(5, 11):
                cv.put(x, y, glass[0] if (x + y) % 4 else glass[1])
        if f:
            cv.rect(7, 5, 2, 3, AMBER); cv.put(7, 4, GOLD)
        cv.hline(4, 11, 9, INK2); cv.hline(5, 10, 10, GREY)
        add(f'lamp{f}', img, (8, 30))

    # stone brazier (bowl) and flame frames
    img = Image.new('RGBA', (16, 16), CLEAR)
    cv = Canvas(img)
    cv.rect(5, 11, 6, 3, GREY); cv.hline(5, 10, 11, LILAC)
    for y in range(5, 11):
        w = 6 - (y - 5) // 2
        for x in range(8 - w, 8 + w):
            cv.put(x, y, LILAC if y == 5 else GREY if x < 8 + w - 2 else INK2)
    cv.hline(2, 13, 5, FOG); cv.hline(3, 12, 6, INK2)
    add('brazier', img, (8, 12))
    for f in range(4):
        img = Image.new('RGBA', (12, 14), CLEAR)
        cv = Canvas(img)
        import math as m
        for y in range(14):
            for x in range(12):
                t = y / 13
                cx = 6 + m.sin(y * 0.8 + f * 1.6) * (1.2 * (1 - t))
                w = (1 - t) ** 0.7 * 4.6 * (0.85 + 0.15 * m.sin(f * 2 + y))
                d = abs(x + 0.5 - cx)
                if d < w:
                    k = d / max(w, 0.01)
                    col = WHITE if (k < 0.3 and t > 0.55) else LEMON if k < 0.55 and t > 0.3 else GOLD if k < 0.8 else FIRE
                    cv.put(x, 13 - y, col)
        add(f'flame{f}', img, (6, 13), out=False)

    # bell on a frame 16x24: 0 still, 1 left, 2 right
    for f, sw in ((0, 0), (1, -2), (2, 2)):
        img = Image.new('RGBA', (16, 26), CLEAR)
        cv = Canvas(img)
        cv.rect(1, 2, 2, 22, RUST); cv.rect(13, 2, 2, 22, RUST); cv.vline(1, 2, 23, TERRA); cv.vline(13, 2, 23, TERRA)
        cv.rect(0, 1, 16, 2, WINE); cv.hline(0, 15, 1, TERRA)
        bx = 8 + sw
        cv.vline(8, 3, 5, INK2)
        for y in range(6, 15):
            w = 2 + (y - 6) * 0.5
            for x in range(int(bx - w), int(bx + w) + 1):
                cv.put(x, y, GOLD if x < bx - w / 3 else AMBER if x < bx + w / 2 else HONEY if y < 10 else RUST)
        cv.hline(int(bx - 6), int(bx + 6), 15, RUST)
        cv.rect(bx - 1, 16, 2, 2, INK2)
        cv.hline(0, 15, 24, MUD)
        add(f'bell{f}', img, (8, 22))

    # crystal (light receiver) 0 dark 1 lit
    for f in range(2):
        a, b, c = (LILAC, GREY, INK2) if f == 0 else (ICE, AQUA, SEA)
        img = grid([
            "......kk........",
            ".....kaab.......",
            "....kaaabb......",
            "....kaawbb......",
            "...kaaawbbb.....",
            "...kaaaabbbc....",
            "...kaaaabbbc....",
            "....kaaabbc.....",
            "....kaaabbc.....",
            ".....kaabc......",
            "...pppppppppp...",
            "..pQQQQQQQQQQp..",
            "..pPPPPPPPPPPp..",
            "...qqqqqqqqqq...",
        ], dict(OBJ, a=a, b=b, c=c, k=c, w=WHITE if f else FOG))
        add(f'crystal{f}', img, (8, 12))

    # mirror on a stand: '/' and '\'
    for name, flipit in (('mirror_s', False), ('mirror_b', True)):
        img = grid([
            "..........kk....",
            ".........kesk...",
            "........keswk...",
            ".......keswk....",
            "......kesek.....",
            ".....keswk......",
            "....kesek.......",
            "...keswk........",
            "..keswk.........",
            "..kssk..........",
            "...kk...........",
            "......pp........",
            ".....pQQp.......",
            "....pPPPPp......",
            ".....qqqq.......",
        ], dict(OBJ, e=SKY, s=MIST, w=WHITE, k=INK2))
        if flipit:
            img = flip(img)
        add(name, img, (8, 12) if not flipit else (8, 12))

    # beam emitter (lighthouse lens) facing 4 directions
    base = [
        "................",
        "....pppppppp....",
        "...pQQQQQQQQp...",
        "..pQPPPPPPPPQp..",
        "..pPPgggggPPPp..",
        "..pPgGyyyGgPPp..",
        "..pPgyywyygPPp..",
        "..pPgGyyyGgPPp..",
        "..pPPgggggPPPp..",
        "..pPPPPPPPPPPp..",
        "..qpPPPPPPPPpq..",
        "..qqppppppppqq..",
        "...qqqqqqqqqq...",
    ]
    for d, (dx, dy) in (('r', (1, 0)), ('l', (-1, 0)), ('d', (0, 1)), ('u', (0, -1))):
        img = grid(base, OBJ, 16, 16)
        cv = Canvas(img)
        cx, cy = 7.5 + dx * 5, 6 + dy * 4
        for t in range(3):
            cv.put(round(cx + dy * (t - 1)), round(cy + dx * (t - 1)), WHITE)
        add(f'emitter_{d}', img, (8, 10))

    # cracked floor: 0 cracked, 1 crumbling, 2 broken hole
    for f in range(3):
        img = Image.new('RGBA', (16, 16), CLEAR)
        cv = Canvas(img)
        if f < 2:
            cracks = [(3, 4), (4, 5), (5, 5), (6, 6), (7, 6), (8, 7), (8, 8), (9, 9), (10, 9), (11, 10), (6, 7), (5, 8), (5, 9), (4, 10),
                      (9, 6), (10, 5), (11, 4), (12, 4)]
            if f == 1:
                cracks += [(2, 9), (3, 9), (12, 11), (13, 12), (7, 11), (7, 12), (8, 13), (10, 2), (10, 3), (4, 12), (3, 13)]
            for x, y in cracks:
                cv.put(x, y, INK2)
                cv.put(x, y + 1, (255, 255, 255, 50))
        else:
            for y in range(16):
                for x in range(16):
                    e = min(x, y, 15 - x, 15 - y)
                    j = hash2(x, y, 5) * 2.2
                    if e > j:
                        cv.put(x, y, INK if y > 4 or e > 3 else EGGPLANT)
            for x in range(2, 14):
                if hash2(x, 1, 6) > 0.4:
                    cv.put(x, 3, GREY)
        add(f'crumble{f}', img, (8, 8), out=False)

    # wind vent (stone grate)
    img = grid([
        "................",
        "..pppppppppppp..",
        ".pQQQQQQQQQQQQp.",
        ".pQkkQkkQkkQkQp.",
        ".pQkkQkkQkkQkQp.",
        ".pPkkPkkPkkPkPp.",
        ".pPkkPkkPkkPkPp.",
        ".pPkkPkkPkkPkPp.",
        ".pPkkPkkPkkPkPp.",
        ".pPPPPPPPPPPPPp.",
        ".qpppppppppppPq.",
        "..qqqqqqqqqqqq..",
    ], OBJ, 16, 16)
    add('vent', img, (8, 8), out=False)

    # signpost
    img = grid([
        "................",
        "..nnnnnnnnnnnn..",
        "..nzzzzzzzzzzn..",
        "..nzbbzbzbbzzn..",
        "..nzzzzzzzzzzn..",
        "..nzbzbbzbzzzn..",
        "..nnnnnnnnnnnn..",
        ".......nb.......",
        ".......nb.......",
        ".......nb.......",
        "......mnbm......",
    ], OBJ, 16, 14)
    add('sign', img, (8, 12))

    # plank bridge (horizontal) 0 hidden .. 3 complete
    for f in range(4):
        img = Image.new('RGBA', (16, 16), CLEAR)
        cv = Canvas(img)
        n = [0, 2, 3, 4][f]
        for i in range(n):
            y0 = 1 + i * 4 if f == 3 else 1 + i * 4
            cv.hline(0, 15, y0, TERRA); cv.hline(0, 15, y0 + 1, RUST); cv.hline(0, 15, y0 + 2, RUST); cv.hline(0, 15, y0 + 3, WINE)
            cv.put(3, y0 + 1, MUD); cv.put(12, y0 + 2, MUD)
        add(f'bridge{f}', img, (8, 8), out=False)

    # grandfather clock (pendulum frames)
    for f, px in ((0, -2), (1, 0), (2, 2)):
        img = Image.new('RGBA', (16, 34), CLEAR)
        cv = Canvas(img)
        cv.rect(2, 2, 12, 31, RUST); cv.rect(3, 3, 10, 29, WINE)
        cv.hline(1, 14, 1, TERRA); cv.hline(2, 13, 0, PEACH); cv.rect(1, 31, 14, 3, RUST)
        cv.disc(7.5, 8, 4.2, GOLD); cv.disc(7.5, 8, 3.4, MIST)
        cv.vline(8, 5, 8, INK); cv.vline(7, 5, 8, INK)
        for a in range(12):
            import math as m
            cv.put(round(7.5 + m.cos(a / 12 * 6.283) * 3), round(8 + m.sin(a / 12 * 6.283) * 3), FOG)
        cv.rect(5, 14, 6, 14, INK2)
        cv.vline(8 + px // 2, 14, 23, GOLD)
        cv.disc(8 + px, 24, 1.8, GOLD); cv.put(7 + px, 23, LEMON)
        add(f'clock{f}', img, (8, 32))

    # little time-crystal shards that cling to frozen villagers
    img = grid(["..e..", ".eIe.", "eIwIe", ".eIe.", "..e.."], dict(OBJ, e=SKY, I=ICE, w=WHITE))
    add('frost', img, (2, 2), out=False)


# ------------------------------------------------------------------ UI pieces
def build_ui():
    # nine-slice dialogue panel (24x24, borders 8)
    img = Image.new('RGBA', (24, 24), CLEAR)
    cv = Canvas(img)
    for y in range(24):
        for x in range(24):
            e = min(x, y, 23 - x, 23 - y)
            if e == 0:
                continue
            if e == 1:
                cv.put(x, y, INK)
            elif e == 2:
                cv.put(x, y, MIST if y < 12 else FOG)
            elif e == 3:
                cv.put(x, y, INDIGO)
            else:
                cv.put(x, y, (35, 36, 64, 240))
    for (x, y) in ((1, 1), (22, 1), (1, 22), (22, 22)):
        cv.put(x, y, CLEAR)
    for (x, y) in ((2, 2), (21, 2), (2, 21), (21, 21)):
        cv.put(x, y, GOLD)
    add('panel', img, (12, 12), out=False)
    # name tag
    img = Image.new('RGBA', (16, 12), CLEAR)
    cv = Canvas(img)
    for y in range(12):
        for x in range(16):
            e = min(x, y, 15 - x, 11 - y)
            cv.put(x, y, INK if e == 0 else GOLD if e == 1 else (110, 39, 39, 255) if y > 5 else (158, 69, 57, 255))
    add('nametag', img, (8, 6), out=False)
    # echo slot icons: lantern flame (full, empty, broken)
    for name, (a, b, c) in (('echo_full', (ICE, AQUA, SEA)), ('echo_empty', (GREY, INK2, INK2)), ('echo_used', (LAVENDER, VIOLET, PURPLE))):
        img = grid([
            "...a...",
            "..aa...",
            "..aab..",
            ".abbab.",
            ".abwbb.",
            "abbwwbc",
            "abwwwbc",
            ".bwwwc.",
            "..ccc..",
        ], {'a': a, 'b': b, 'c': c, 'w': WHITE if name == 'echo_full' else b})
        add(name, img, (3, 4))
    # advance arrow
    add('arrow', grid(["wwwww", ".www.", "..w.."], {'w': WHITE}), (2, 1))
    # emote bubbles
    bub = ["..kkkkkkk..", ".kwwwwwwwk.", "kwwwwwwwwwk", "kwwwwwwwwwk", "kwwwwwwwwwk", "kwwwwwwwwwk", "kwwwwwwwwwk", ".kwwwwwwwk.", "..kkkwkkk..", "....kwk....", ".....k....."]
    sym = {
        'emo_excl': [(5, 2), (5, 3), (5, 4), (5, 6)],
        'emo_q': [(4, 2), (5, 2), (6, 2), (6, 3), (5, 4), (5, 6)],
        'emo_dots': [(3, 5), (5, 5), (7, 5)],
        'emo_note': [(5, 2), (6, 2), (7, 3), (5, 3), (5, 4), (5, 5), (4, 5), (3, 6), (4, 6)],
        'emo_heart': [(3, 3), (4, 3), (6, 3), (7, 3), (3, 4), (4, 4), (5, 4), (6, 4), (7, 4), (4, 5), (5, 5), (6, 5), (5, 6)],
    }
    for name, pts in sym.items():
        img = grid(bub, {'k': INK, 'w': WHITE})
        cv = Canvas(img)
        for x, y in pts:
            cv.put(x, y, SCARLET if name in ('emo_excl', 'emo_heart') else INK2)
        add(name, img, (5, 10), out=False)
    # key prompt
    add('key_z', grid(["kkkkkkk", "kwwwwwk", "kwkkkwk", "kwwkwwk", "kwkwwwk", "kwkkkwk", "kwwwwwk", "kSSSSSk", ".kkkkk."], {'k': INK, 'w': WHITE, 'S': FOG}), (3, 8), out=False)
    # cursor heart (menu)
    add('cursor', grid([".gg.gg.", "gyyggGg", "gyggggg", ".ggggg.", "..ggg..", "...g..."], {'g': GOLD, 'y': LEMON, 'G': AMBER}), (3, 3))


def sheet(names, scale=6, cols=8):
    w = max(SPR[n].width for n in names) + 2
    h = max(SPR[n].height for n in names) + 2
    rows = (len(names) + cols - 1) // cols
    img = Image.new('RGBA', (cols * w, rows * h), (70, 90, 80, 255))
    for i, n in enumerate(names):
        img.alpha_composite(SPR[n], ((i % cols) * w + 1, (i // cols) * h + 1))
    return img.resize((img.width * scale, img.height * scale), Image.NEAREST)


if __name__ == '__main__':
    build_hanui()
    build_grandpa()
    build_villagers()
    build_sentinel()
    build_fx()
    build_objects()
    build_ui()
    names = [n for n in SPR if SPR[n] is not None]
    sheet(names).save('/tmp/sprites_preview.png')
    print(len(names))
