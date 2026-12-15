# Render the human enemy / boss sheets (prologue + chapter 1) into atlases and write
# js/data/anim_mobs_human.js (frame timing shared with the simulation, hit windows, hit boxes,
# blade tips, projectile muzzles).
#   usage: python3 build_mobs_human.py [key,key,...]      (default: every sheet)
#          python3 build_mobs_human.py --sheets ...         (also write contact sheets to /tmp/humans/)
import json, math, os, sys, time
from PIL import Image, ImageDraw
import atlas
from rig import apply
import mobs_human as mh

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT_JS = os.path.join(ROOT, 'js', 'data', 'anim_mobs_human.js')
SCRATCH = '/tmp/humans'
RBOX = (-110, -116, 260, 124)      # render window in body space (feet at 0,0); cropped per sheet afterwards
PX_PER_M = 25.5


def render_sheet(key, verbose=True):
    t0 = time.time()
    F, A, info = mh.SHEETS[key]()
    frames = []          # (name, image)
    meta = {}
    for name, a in A.items():
        for dur, pose in a['frames']:
            mh.resolve(F, pose)
        mh.simulate(F, a)
        fl = []
        for i, (dur, pose) in enumerate(a['frames']):
            hide = tuple(pose.get('hide', ())) + (() if pose.get('floorw') else ('floorw',))
            im = F.ch.render(pose, RBOX, hide=hide)
            fn = '%s/%d' % (name, i)
            frames.append((fn, im))
            fl.append([fn, int(dur)])
        ent = {'loop': bool(a.get('loop')), 'frames': fl}
        if 'hit' in a:
            ent['hit'] = list(a['hit'])
            wins = a.get('hits') or [a['hit']]
            if 'hits' in a:
                ent['hits'] = [list(h) for h in a['hits']]
            parts = a.get('parts', ['weapon'])
            act = sorted({i for (i0, i1) in wins for i in range(i0, i1)})
            if a.get('box', True) is not False:
                ent['box'] = union_box(F, a, act, parts)
            if 'hits' in a:
                ent['boxes'] = [union_box(F, a, range(i0, i1), parts) for (i0, i1) in a['hits']]
            if a.get('tips', parts == ['weapon']) and F.tip:
                ent['tips'] = [tip_of(F, pose, F.tip) for _, pose in a['frames']]
        if 'shoot' in a and F.muzzle:
            fi = a['shoot']
            bones = F.skel.solve(a['frames'][fi][1])
            mx, my = apply(bones[F.muzzle[0]][0], F.muzzle[1])
            ent['shoot'] = [fi, int(round(mx)), int(round(my))]
        meta[name] = ent
    # crop every frame to the union bbox of the sheet (keeps the shared anchor)
    bb = None
    for _, im in frames:
        b = im.getbbox()
        if b:
            bb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
    x0, y0 = bb[0] - 1, bb[1] - 1
    x1, y1 = bb[2] + 1, bb[3] + 1
    frames = [(n, im.crop((x0, y0, x1, y1))) for n, im in frames]
    anchor = [-RBOX[0] - x0, -RBOX[1] - y0]
    size = [x1 - x0, y1 - y0]
    asz = atlas.save(os.path.join(ROOT, 'assets', 'sprites', key + '.png'), frames)
    if verbose:
        print('%-14s %3d frames  canvas %s anchor %s  atlas %s  %.1fs' % (key, len(frames), size, anchor, asz, time.time() - t0))
    entry = {'anchor': anchor, 'size': size, 'anims': meta}
    return entry, frames, info


def union_box(F, a, idx, parts):
    xs, ys = [], []
    for i in idx:
        pose = a['frames'][i][1]
        pts = mh.part_points(F, pose, groups=set(parts), hide=tuple(pose.get('hide', ())))
        xs += [p[0] for p in pts]; ys += [p[1] for p in pts]
    if not xs:
        return [0, 0, 0, 0]
    x0, y0, x1, y1 = math.floor(min(xs)), math.floor(min(ys)), math.ceil(max(xs)), math.ceil(max(ys))
    return [x0, y0, x1 - x0, y1 - y0]


def tip_of(F, pose, tip):
    bone, tp, bp = tip
    bones = F.skel.solve(pose)
    M = bones[bone][0]
    tx, ty = apply(M, tp); bx, by = apply(M, bp)
    return [int(round(tx)), int(round(ty)), int(round(bx)), int(round(by))]


# ------------------------------------------------------------------ checking aids
def contact(key, entry, frames, scale=3):
    """one row per animation, frames side by side (x3, mid grey), hit frames underlined"""
    fmap = dict(frames)
    anims = entry['anims']
    w, h = entry['size']
    ax, ay = entry['anchor']
    rows = []
    for name, an in anims.items():
        n = len(an['frames'])
        row = Image.new('RGBA', ((w * scale + 6) * n + 6, h * scale + 28), (96, 96, 100, 255))
        d = ImageDraw.Draw(row)
        tot = sum(f[1] for f in an['frames'])
        d.text((4, 2), '%s  (%d ticks%s)' % (name, tot, ' loop' if an['loop'] else ''), fill=(255, 255, 255, 255))
        hits = an.get('hits') or ([an['hit']] if 'hit' in an else [])
        for i, (fn, tk) in enumerate(an['frames']):
            im = fmap[fn].resize((w * scale, h * scale), Image.NEAREST)
            x = 6 + i * (w * scale + 6)
            # ground line + anchor
            d.line([(x, 14 + ay * scale), (x + w * scale, 14 + ay * scale)], fill=(70, 70, 74, 255))
            row.alpha_composite(im, (x, 14))
            d.line([(x + ax * scale, 14 + ay * scale - 2), (x + ax * scale, 14 + ay * scale + 2)], fill=(255, 255, 0, 255))
            col = (255, 255, 255, 255)
            for (i0, i1) in hits:
                if i0 <= i < i1:
                    col = (255, 90, 90, 255)
                    d.rectangle([x, h * scale + 16, x + w * scale, h * scale + 18], fill=col)
            if 'shoot' in an and an['shoot'][0] == i:
                mx, my = an['shoot'][1], an['shoot'][2]
                d.ellipse([x + (ax + mx) * scale - 3, 14 + (ay + my) * scale - 3, x + (ax + mx) * scale + 3,
                           14 + (ay + my) * scale + 3], outline=(80, 255, 255, 255))
            d.text((x + 2, h * scale + 18), '%d:%d' % (i, tk), fill=col)
        if 'box' in an:
            bx, by, bw, bh = an['box']
            for (i0, i1) in hits[:1]:
                x = 6 + i0 * (w * scale + 6)
                d.rectangle([x + (ax + bx) * scale, 14 + (ay + by) * scale, x + (ax + bx + bw) * scale,
                             14 + (ay + by + bh) * scale], outline=(255, 120, 40, 255))
        rows.append(row)
    W = max(r.size[0] for r in rows)
    out = Image.new('RGBA', (W, sum(r.size[1] for r in rows)), (96, 96, 100, 255))
    y = 0
    for r in rows:
        out.alpha_composite(r, (0, y)); y += r.size[1]
    os.makedirs(SCRATCH, exist_ok=True)
    p = os.path.join(SCRATCH, 'contact_%s.png' % key)
    out.save(p)
    return p


def write_js(entries):
    allv = {}
    if os.path.exists(OUT_JS):
        txt = open(OUT_JS).read()
        try:
            allv = json.loads(txt[txt.index('{}, ') + 4:txt.rindex(');')])
        except Exception:
            allv = {}
    allv.update(entries)
    order = [k for k in mh.SHEETS if k in allv] + [k for k in allv if k not in mh.SHEETS]
    body = ',\n'.join('  %s: %s' % (json.dumps(k), json.dumps(allv[k], separators=(',', ':'))) for k in order)
    os.makedirs(os.path.dirname(OUT_JS), exist_ok=True)
    with open(OUT_JS, 'w') as f:
        f.write('// generated by tools/art/build_mobs_human.py (human enemies / bosses: prologue + chapter 1)\n')
        f.write('BC.ANIM_MOBS = Object.assign(BC.ANIM_MOBS || {}, {\n' + body + '\n});\n')


def report(key, entry, info):
    """windup/active/recovery ticks, art reach, intended lunge so reach + lunge = MJ range"""
    lines = []
    for name, an in entry['anims'].items():
        if 'hit' not in an:
            continue
        d = [f[1] for f in an['frames']]
        wins = an.get('hits') or [an['hit']]
        W = sum(d[:wins[0][0]]); Aa = sum(d[wins[0][0]:wins[-1][1]]); R = sum(d[wins[-1][1]:])
        reach = an['box'][0] + an['box'][2] if 'box' in an else 0
        rng = info.get('range', {}).get(name)
        s = '  %-14s W/A/R %3d/%3d/%3d  hit %s box %s reach %3d px' % (name, W, Aa, R, wins, an.get('box'), reach)
        if rng:
            s += '  range %.1f m = %d px -> lunge %d px' % (rng, round(rng * PX_PER_M), round(rng * PX_PER_M) - reach)
        if 'shoot' in an:
            s += '  shoot %s' % an['shoot']
        lines.append(s)
    return '\n'.join(lines)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    keys = args[0].split(',') if args else list(mh.SHEETS)
    entries = {}
    for k in keys:
        entry, frames, info = render_sheet(k)
        entries[k] = entry
        print(report(k, entry, info))
        if '--sheets' in sys.argv:
            print('   contact:', contact(k, entry, frames))
    write_js(entries)
    print('wrote', OUT_JS)
