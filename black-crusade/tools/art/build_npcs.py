# Render the story NPC sheets -> assets/sprites/npc_<id>.png/.json + js/data/anim_npcs.js
# (BC.ANIM_MOBS entries, same format as the enemy builders) and contact sheets in /tmp/npcs/.
# usage: python3 build_npcs.py [npc_alder,npc_elian,...] [--no-sheets] [--lineup]
import json, os, sys, time
from PIL import Image, ImageDraw
import atlas
import npcs

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT_JS = os.path.join(ROOT, 'js', 'data', 'anim_npcs.js')
TMP = '/tmp/npcs'
BOX = (-40, -72, 80, 76)          # default source canvas in body space; anchor = feet


def build_sheet(key, write=True):
    t = time.time()
    spec = npcs.SHEETS[key]
    ch = spec['build']()
    box = spec.get('box', BOX)
    anims = spec['anims'](ch)
    frames, info, rendered = [], {}, {}
    warn = []
    for name, a in anims.items():
        imgs = npcs.bake(ch, a, box)
        fl = []
        rendered[name] = []
        for i, (dur, im) in enumerate(imgs):
            fn = '%s/%d' % (name, i)
            frames.append((fn, im))
            fl.append([fn, int(dur)])
            rendered[name].append(im)
            bb = im.getbbox()
            if bb and (bb[0] == 0 or bb[1] == 0 or bb[2] == im.size[0] or bb[3] == im.size[1]):
                warn.append(fn)
        info[name] = {'loop': bool(a.get('loop')), 'frames': fl}
    if write:
        atlas.save(os.path.join(ROOT, 'assets', 'sprites', key + '.png'), frames)
    ent = {'anchor': [-box[0], -box[1]], 'size': [box[2], box[3]], 'anims': info}
    if warn:
        print('  WARNING frames touch the canvas edge:', ', '.join(warn[:8]))
    print('%-18s %3d frames  %.1fs' % (key, len(frames), time.time() - t))
    return ent, rendered, box


def contact(key, rendered, box, scale=3):
    """all frames of each anim side by side (rows = anims), x3 on mid-grey, labelled"""
    os.makedirs(TMP, exist_ok=True)
    bb = None
    for ims in rendered.values():
        for im in ims:
            b = im.getbbox()
            if b:
                bb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
    x0, y0, x1, y1 = bb[0] - 2, bb[1] - 2, bb[2] + 2, max(bb[3] + 2, -box[1] + 2)
    cw, chh = x1 - x0, y1 - y0
    ncol = max(len(v) for v in rendered.values())
    lab = 44
    W = lab + ncol * (cw + 2)
    H = len(rendered) * (chh + 2)
    sheet = Image.new('RGBA', (W, H), (112, 112, 118, 255))
    d = ImageDraw.Draw(sheet)
    ay = -box[1]
    for r, (name, ims) in enumerate(rendered.items()):
        y = r * (chh + 2)
        d.text((2, y + chh // 2 - 4), name[:8], fill=(235, 235, 235, 255))
        for c, im in enumerate(ims):
            x = lab + c * (cw + 2)
            # ground line at the anchor
            d.line([(x, y + ay - y0), (x + cw - 1, y + ay - y0)], fill=(92, 92, 98, 255))
            sheet.alpha_composite(im.crop((x0, y0, x1, y1)), (x, y))
    sheet = sheet.resize((W * scale, H * scale), Image.NEAREST)
    p = os.path.join(TMP, key + '.png')
    sheet.save(p)
    return p


def hero_frame(name='idle/0'):
    d = json.load(open(os.path.join(ROOT, 'assets', 'sprites', 'erne_long.json')))
    A = Image.open(os.path.join(ROOT, 'assets', 'sprites', 'erne_long.png'))
    f = d['frames'][name]; fr = f['frame']; ss = f['spriteSourceSize']; src = f['sourceSize']
    im = Image.new('RGBA', (src['w'], src['h']), (0, 0, 0, 0))
    im.paste(A.crop((fr['x'], fr['y'], fr['x'] + fr['w'], fr['y'] + fr['h'])), (ss['x'], ss['y']))
    return im, (48, 80)


def lineup(items, path, region='K-CIT', anim='idle', scale=2):
    """items: list of (key, rendered dict, box). Hero first, NPCs at 1x on the region background."""
    far = Image.open(os.path.join(ROOT, 'assets', 'regions', region, 'far.png')).convert('RGBA')
    face = Image.open(os.path.join(ROOT, 'assets', 'regions', region, 'face.png')).convert('RGBA')
    cap = Image.open(os.path.join(ROOT, 'assets', 'regions', region, 'cap.png')).convert('RGBA')
    sprites = [hero_frame('idle/0')]
    for key, rendered, box in items:
        ims = rendered.get(anim) or rendered['idle']
        sprites.append((ims[0], (-box[0], -box[1])))
    gap = 6
    widths = []
    for im, (ax, ay) in sprites:
        b = im.getbbox()
        widths.append((b[0] - ax, b[2] - ax))
    total = sum(w[1] - w[0] + gap for w in widths) + 16
    W = max(480, total)
    H = 150
    bg = Image.new('RGBA', (W, H), (213, 217, 218, 255))
    fx = 0
    while fx < W:
        bg.alpha_composite(far.crop((0, 230, min(far.width, W - fx), 230 + H)), (fx, 0))
        fx += far.width
    ground = H - 30
    gx = 0
    while gx < W:
        bg.alpha_composite(face, (gx, ground))
        bg.alpha_composite(cap.crop((0, 0, min(cap.width, W - gx), cap.height)), (gx, ground - 2))
        gx += face.width
    x = 8
    for (im, (ax, ay)), (l, r) in zip(sprites, widths):
        px = x - l
        bg.alpha_composite(im, (px - ax, ground - ay))
        x += (r - l) + gap
    bg = bg.resize((W * scale, H * scale), Image.NEAREST)
    bg.save(path)
    return path


def read_js():
    if not os.path.exists(OUT_JS):
        return {}
    txt = open(OUT_JS).read()
    tag = 'Object.assign(BC.ANIM_MOBS || {}, '
    a = txt.index(tag) + len(tag)
    b = txt.rindex(');')
    return json.loads(txt[a:b])


def write_js(data):
    os.makedirs(os.path.dirname(OUT_JS), exist_ok=True)
    body = json.dumps(data, separators=(',', ':'))
    with open(OUT_JS, 'w') as f:
        f.write('// generated by tools/art/build_npcs.py\n'
                'BC.ANIM_MOBS = Object.assign(BC.ANIM_MOBS || {}, ' + body + ');\n')


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    flags = [a for a in sys.argv[1:] if a.startswith('--')]
    keys = args[0].split(',') if args else list(npcs.SHEETS.keys())
    data = read_js()
    items = []
    for k in keys:
        ent, rendered, box = build_sheet(k)
        data[k] = ent
        if '--no-sheets' not in flags:
            contact(k, rendered, box)
        items.append((k, rendered, box))
    # keep the file ordered like SHEETS
    ordered = {k: data[k] for k in npcs.SHEETS if k in data}
    for k in data:
        if k not in ordered and k in npcs.SHEETS:
            ordered[k] = data[k]
    write_js(ordered)
    if '--lineup' in flags or not args:
        lineup(items, os.path.join(TMP, 'lineup.png'))
