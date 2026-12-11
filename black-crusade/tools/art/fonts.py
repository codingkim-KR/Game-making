# BDF (Galmuri, OFL) -> BMFont XML + PNG pages for Phaser BitmapText.
# Charset: ASCII + KS X 1001 Hangul (2,350 common syllables) + punctuation + any extra char used in js/**/*.js
# Re-run after adding story/UI text: python3 tools/art/fonts.py
import os, re, sys, glob
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')


def parse_bdf(path):
    glyphs = {}
    ascent = descent = None
    cur = None
    bitmap = None
    with open(path, encoding='latin-1') as f:
        for line in f:
            line = line.rstrip('\n')
            if line.startswith('FONT_ASCENT'):
                ascent = int(line.split()[1])
            elif line.startswith('FONT_DESCENT'):
                descent = int(line.split()[1])
            elif line.startswith('STARTCHAR'):
                cur = {}
            elif line.startswith('ENCODING') and cur is not None:
                cur['enc'] = int(line.split()[1])
            elif line.startswith('DWIDTH') and cur is not None:
                cur['adv'] = int(line.split()[1])
            elif line.startswith('BBX') and cur is not None:
                w, h, xo, yo = map(int, line.split()[1:5])
                cur['bbx'] = (w, h, xo, yo)
            elif line == 'BITMAP':
                bitmap = []
            elif line == 'ENDCHAR':
                if cur is not None and 'enc' in cur:
                    cur['bits'] = bitmap or []
                    glyphs[cur['enc']] = cur
                cur = None
                bitmap = None
            elif bitmap is not None:
                bitmap.append(line.strip())
    return glyphs, ascent, descent


def charset():
    cs = set(range(32, 127))
    for hi in range(0xB0, 0xC9):
        for lo in range(0xA1, 0xFF):
            try:
                cs.add(ord(bytes([hi, lo]).decode('euc-kr')))
            except Exception:
                pass
    for ch in '…·—–「」『』♪★☆♥♡→←↑↓○●◆◇※~“”‘’《》〈〉！？、。・ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎㅏㅓㅗㅜㅡㅣㅠㅜㅋㅎ':
        cs.add(ord(ch))
    for path in glob.glob(os.path.join(ROOT, 'js', '**', '*.js'), recursive=True) + glob.glob(os.path.join(ROOT, 'index.html')):
        txt = open(path, encoding='utf-8').read()
        for ch in txt:
            if ord(ch) > 126:
                cs.add(ord(ch))
    return cs


def embolden(g):
    # one-pixel smear to the right: used for glyphs the bold face lacks
    w, h, xo, yo = g['bbx']
    bits = []
    for row in g['bits'][:h]:
        v = int(row, 16) if row else 0
        v = v | (v >> 1)
        bits.append(format(v, '0%dx' % (len(row) or 2)))
    return {'bbx': (w + 1 if (w + 1) <= len(g['bits'][0]) * 4 else w, h, xo, yo), 'bits': bits, 'adv': g['adv'] + 1}


def build(bdf, name, cs, W=1024, fallback=None):
    glyphs, ascent, descent = parse_bdf(os.path.join(HERE, bdf))
    if fallback:
        fb, _, _ = parse_bdf(os.path.join(HERE, fallback))
        for c in cs:
            if c not in glyphs and c in fb and c > 32:
                glyphs[c] = embolden(fb[c])
    missing = [c for c in cs if c not in glyphs and c > 32]
    codes = sorted(c for c in cs if c in glyphs)
    pad = 1
    x = y = pad
    rowh = 0
    place = {}
    for c in codes:
        w, h, xo, yo = glyphs[c]['bbx']
        w = max(w, 1); h = max(h, 1)
        if x + w + pad > W:
            x = pad; y += rowh + pad; rowh = 0
        place[c] = (x, y)
        x += w + pad
        rowh = max(rowh, h)
    H = y + rowh + pad
    H = 1 << (H - 1).bit_length()
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    px = img.load()
    out = []
    for c in codes:
        g = glyphs[c]
        w, h, xo, yo = g['bbx']
        gx, gy = place[c]
        for j, row in enumerate(g['bits'][:h]):
            v = int(row, 16) if row else 0
            nb = len(row) * 4
            for i in range(w):
                if v >> (nb - 1 - i) & 1:
                    px[gx + i, gy + j] = (255, 255, 255, 255)
        yoff = ascent - (yo + h)
        out.append(f'<char id="{c}" x="{gx}" y="{gy}" width="{max(w,1) if w else 0}" height="{h}" xoffset="{xo}" yoffset="{yoff}" xadvance="{g["adv"]}"/>')
    os.makedirs(os.path.join(ROOT, 'fonts'), exist_ok=True)
    img.save(os.path.join(ROOT, 'fonts', f'{name}.png'), optimize=True)
    line_h = ascent + descent
    xml = ('<?xml version="1.0"?>\n<font>\n'
           f'<info face="{name}" size="{line_h}" bold="0" italic="0" charset="" unicode="1" stretchH="100" smooth="0" aa="0" padding="0,0,0,0" spacing="1,1"/>\n'
           f'<common lineHeight="{line_h}" base="{ascent}" scaleW="{W}" scaleH="{H}" pages="1" packed="0"/>\n'
           f'<pages><page id="0" file="{name}.png"/></pages>\n'
           f'<chars count="{len(out)}">\n' + '\n'.join(out) + '\n</chars>\n</font>\n')
    open(os.path.join(ROOT, 'fonts', f'{name}.xml'), 'w').write(xml)
    return len(out), (W, H), [chr(c) for c in missing]


if __name__ == '__main__':
    cs = charset()
    for bdf, name, fb in (('Galmuri11.bdf', 'galmuri11', None), ('Galmuri9.bdf', 'galmuri9', None), ('Galmuri11-Bold.bdf', 'galmuri11b', 'Galmuri11.bdf')):
        n, size, miss = build(bdf, name, cs, fallback=fb)
        print(name, n, size, 'missing:', ''.join(miss)[:80])
