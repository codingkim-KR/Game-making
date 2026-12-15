# Render the beast / machine enemy sheets into atlases + js/data/anim_mobs_beast.js.
#   python3 build_mobs_beast.py [key,key,...] [--sheets DIR]
# keys: mob_hound boss_morg mob_crawler mob_target mob_weasel fx_debris (default: all)
# --sheets DIR also writes x3 contact sheets (one row per anim, hit frames marked) to DIR.
import json, os, sys, time, copy
from PIL import Image, ImageDraw
import mobs_beast as mb
import atlas

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT_JS = os.path.join(ROOT, 'js', 'data', 'anim_mobs_beast.js')

# key: (builder, anims, source canvas box in body space (x0, y0, w, h); anchor = (-x0, -y0))
SHEETS = {
    'mob_hound': ('build_hound', 'hound_anims', (-40, -46, 84, 50)),
    'boss_morg': ('build_morg', 'morg_anims', (-176, -186, 352, 192)),
    'fx_debris': ('build_debris', 'debris_anims', (-12, -14, 24, 24)),
    'mob_crawler': ('build_crawler', 'crawler_anims', (-72, -44, 120, 48)),
    'mob_target': ('build_target', 'target_anims', (-84, -40, 168, 44)),
}
for k, v in getattr(mb, 'EXTRA_SHEETS', {}).items():
    SHEETS[k] = v


def build_sheet(key, sheets_dir=None):
    t0 = time.time()
    bname, aname, BOX = SHEETS[key]
    ch = getattr(mb, bname)()
    A = getattr(mb, aname)()
    frames = []
    info = {}
    rendered = {}
    for name, a in A.items():
        if 'alias' in a:
            continue
        if a.get('chains'):
            mb.sim_chains(ch.skel, a, a['chains'])
        for dur, pose in a['frames']:
            mb.settle(ch, pose, BOX)
        fl = []
        imgs = []
        for i, (dur, pose) in enumerate(a['frames']):
            fn = '%s/%d' % (name, i)
            im = a['post'](ch.render(pose, BOX), i) if 'post' in a else ch.render(pose, BOX)
            frames.append((fn, im))
            imgs.append(im)
            fl.append([fn, int(dur)])
        rendered[name] = imgs
        ent = {'loop': bool(a.get('loop')), 'frames': fl}
        if 'hit' in a:
            h0, h1 = a['hit']
            ent['hit'] = [h0, h1]
            if 'box' in a:
                ent['box'] = list(a['box'])
            elif 'hitparts' in a:
                bb = None
                for i in range(h0, h1):
                    b = ch.part_bbox(a['frames'][i][1], BOX, set(a['hitparts']))
                    if b is None:
                        continue
                    bb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
                pad = a.get('box_pad', (0, 0, 0, 0))
                x0, y0, x1, y1 = bb[0] - pad[0], bb[1] - pad[1], bb[2] + pad[2], bb[3] + pad[3]
                if a.get('box_ground'):
                    y1 = max(y1, 0)
                ent['box'] = [int(x0), int(y0), int(x1 - x0), int(y1 - y0)]
        for k in ('shoot', 'shoots', 'tips', 'travel', 'note'):
            if k in a:
                ent[k] = a[k](ch) if callable(a[k]) else a[k]
        info[name] = ent
    for name, a in A.items():
        if 'alias' in a:
            src = info[a['alias']]
            ent = copy.deepcopy(src)
            ent['loop'] = a.get('loop', src['loop'])
            info[name] = ent
    size = atlas.save(os.path.join(ROOT, 'assets', 'sprites', key + '.png'), frames)
    data = {'anchor': [-BOX[0], -BOX[1]], 'size': [BOX[2], BOX[3]], 'anims': info}
    print('%-12s %3d frames  atlas %s  %.1fs' % (key, len(frames), size, time.time() - t0))
    if sheets_dir:
        contact(key, BOX, A, info, rendered, sheets_dir)
    return data


def contact(key, BOX, A, info, rendered, d, scale=3):
    os.makedirs(d, exist_ok=True)
    W, H = BOX[2], BOX[3]
    names = [n for n in A if n in rendered]
    cols = max(len(rendered[n]) for n in names)
    lab = 12
    sheet = Image.new('RGBA', (cols * W * scale, len(names) * (H * scale + lab)), (104, 104, 110, 255))
    dr = ImageDraw.Draw(sheet)
    ax, ay = -BOX[0], -BOX[1]
    for r, n in enumerate(names):
        y = r * (H * scale + lab)
        ent = info[n]
        dr.text((2, y), '%s  %s ticks=%d %s' % (n, 'loop' if ent['loop'] else '', sum(f[1] for f in ent['frames']),
                                                 ('hit=%s box=%s' % (ent.get('hit'), ent.get('box'))) if 'hit' in ent else ''),
                fill=(255, 255, 255, 255))
        for c, im in enumerate(rendered[n]):
            x = c * W * scale
            big = im.resize((W * scale, H * scale), Image.NEAREST)
            cell = Image.new('RGBA', big.size, (104, 104, 110, 255))
            hit = 'hit' in ent and ent['hit'][0] <= c < ent['hit'][1]
            if hit:
                cell = Image.new('RGBA', big.size, (130, 104, 104, 255))
            cd = ImageDraw.Draw(cell)
            cd.line([(0, ay * scale), (W * scale, ay * scale)], fill=(80, 80, 86, 255))
            cd.line([(ax * scale, 0), (ax * scale, H * scale)], fill=(92, 92, 98, 255))
            cell.alpha_composite(big)
            cd = ImageDraw.Draw(cell)
            if hit and 'box' in ent:
                bx, by, bw, bh = ent['box']
                cd.rectangle([(ax + bx) * scale, (ay + by) * scale, (ax + bx + bw) * scale - 1, (ay + by + bh) * scale - 1],
                             outline=(255, 90, 60, 255))
            for sh in ent.get('shoots', [ent['shoot']] if 'shoot' in ent else []):
                if sh[0] == c:
                    mx, my = sh[1], sh[2]
                    cd.ellipse([(ax + mx) * scale - 4, (ay + my) * scale - 4, (ax + mx) * scale + 4, (ay + my) * scale + 4],
                               outline=(80, 255, 120, 255))
            cd.text((3, 3), '%d:%d' % (c, ent['frames'][c][1]), fill=(230, 230, 230, 255))
            sheet.paste(cell, (x, y + lab))
    sheet.save(os.path.join(d, key + '_sheet.png'))


def main(argv):
    sheets_dir = None
    if '--sheets' in argv:
        i = argv.index('--sheets')
        sheets_dir = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    keys = argv[0].split(',') if argv else list(SHEETS)
    allv = {}
    if os.path.exists(OUT_JS):
        txt = open(OUT_JS).read()
        mark = 'BC.ANIM_MOBS || {}, '
        allv = json.loads(txt[txt.index(mark) + len(mark):txt.rindex(');')])
    for k in keys:
        allv[k] = build_sheet(k, sheets_dir)
    allv = {k: allv[k] for k in SHEETS if k in allv}
    os.makedirs(os.path.dirname(OUT_JS), exist_ok=True)
    with open(OUT_JS, 'w') as f:
        f.write('// generated by tools/art/build_mobs_beast.py\n'
                'BC.ANIM_MOBS = Object.assign(BC.ANIM_MOBS || {}, ' + json.dumps(allv, separators=(',', ':')) + ');\n')


if __name__ == '__main__':
    main(sys.argv[1:])
