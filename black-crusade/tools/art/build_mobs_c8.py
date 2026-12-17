# Render the chapter-8 enemy / fx sheets (mobs_c8.py) into atlases and write js/data/anim_mobs_c8.js (frame
# timing shared with the simulation, hit windows, hit boxes, blade tips, projectile muzzles).
#   usage: python3 build_mobs_c8.py [key,key,...] [--sheets DIR]   (default: every sheet)
#   --sheets DIR also writes x3 contact sheets (one row per anim, hit frames marked) to DIR.
# Per-hit boxes: an attack with hits=[...] gets boxes=[...] (one per hit); 'hitparts' = [[groups], ...] picks
# the groups of each hit's box (e.g. the shield for a bash, the blade for the cut that follows).
# Fig8 figures (mobs_c8) also get obj.post(pose) per frame: dresses drawn from the posed legs (pose['rfx']),
# optional groups shown by pose['show'], upright candle flames.
import json, math, os, sys, time
from PIL import Image, ImageDraw
import atlas
from rig import apply
import mobs_human as mh
import mobs_beast as mb
import mobs_c8 as c8

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
OUT_JS = os.path.join(ROOT, 'js', 'data', 'anim_mobs_c8.js')
PX_PER_M = 25.5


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


def beast_box(ch, a, idx, parts, BOX):
    bb = None
    for i in idx:
        b = ch.part_bbox(a['frames'][i][1], BOX, set(parts))
        if b is None:
            continue
        bb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
    if bb is None:
        return [0, 0, 0, 0]
    pad = a.get('box_pad', (0, 0, 0, 0))
    x0, y0, x1, y1 = bb[0] - pad[0], bb[1] - pad[1], bb[2] + pad[2], bb[3] + pad[3]
    if a.get('box_ground'):
        y1 = max(y1, 0)
    return [int(x0), int(y0), int(x1 - x0), int(y1 - y0)]


def tip_of(F, pose, tip):
    bone, tp, bp = tip
    bones = F.skel.solve(pose)
    M = bones[bone][0]
    tx, ty = apply(M, tp); bx, by = apply(M, bp)
    return [int(round(tx)), int(round(ty)), int(round(bx)), int(round(by))]


def render_sheet(key):
    t0 = time.time()
    kind, factory, BOX = c8.SHEETS[key]
    obj, A, info = factory()
    frames, meta = [], {}
    for name, a in A.items():
        if kind == 'fig':
            for dur, pose in a['frames']:
                mh.resolve(obj, pose)
            mh.simulate(obj, a)
            if hasattr(obj, 'post'):
                for dur, pose in a['frames']:
                    obj.post(pose)
        elif kind == 'beast':
            if a.get('chains'):
                mb.sim_chains(obj.skel, a, a['chains'])
            for dur, pose in a['frames']:
                mb.settle(obj, pose, BOX)
        fl = []
        for i, (dur, pose) in enumerate(a['frames']):
            if kind == 'fig':
                hide = tuple(pose.get('hide', ())) + (() if pose.get('floorw') else ('floorw',))
                im = obj.ch.render(pose, BOX, hide=hide, extra=tuple(pose.get('fx', ())) + tuple(pose.get('rfx', ())))
            elif kind == 'beast':
                im = obj.render(pose, BOX)
            else:          # 'fx': plain Character, world-space shapes per frame (or a PIL image: pose['img'])
                im = obj.render(pose, BOX, hide=tuple(pose.get('hide', ())), extra=tuple(pose.get('fx', ())))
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
            hp = a.get('hitparts_list')
            if isinstance(a.get('box'), (list, tuple)):
                ent['box'] = list(a['box'])
            elif a.get('box', True) is not False:
                if kind == 'fig':
                    if hp:
                        allp = sorted({g for grp in hp for g in grp})
                        ent['box'] = union_box(obj, a, act, allp)
                    else:
                        ent['box'] = union_box(obj, a, act, parts)
                elif kind == 'beast':
                    ent['box'] = beast_box(obj, a, act, a.get('hitparts', parts), BOX)
            if a.get('boxclip') is not None and 'box' in ent:     # drop the part of the sweep behind x = boxclip
                bx, by, bw, bh = ent['box']
                c = a['boxclip']
                if bx < c:
                    ent['box'] = [c, by, max(1, bx + bw - c), bh]
            if isinstance(a.get('boxes'), list):
                ent['boxes'] = [list(b) for b in a['boxes']]
            elif 'hits' in a and a.get('boxes', True) is not False and kind == 'fig':
                ent['boxes'] = [union_box(obj, a, range(i0, i1), hp[k] if hp else parts)
                                for k, (i0, i1) in enumerate(a['hits'])]
            tipdef = a.get('tipdef') or (obj.tip if kind == 'fig' else None)
            if kind == 'fig' and tipdef and (a.get('tipdef') or a.get('tips', parts == ['weapon'])):
                ent['tips'] = [tip_of(obj, pose, tipdef) for _, pose in a['frames']]
        if 'shoot' in a:
            fi = a['shoot']
            if kind == 'fig' and obj.muzzle and not isinstance(fi, (list, tuple)):
                bones = obj.skel.solve(a['frames'][fi][1])
                mx, my = apply(bones[obj.muzzle[0]][0], obj.muzzle[1])
                ent['shoot'] = [fi, int(round(mx)), int(round(my))]
            elif isinstance(fi, (list, tuple)):
                ent['shoot'] = list(fi)
        for k in ('note', 'mark', 'travel', 'marks'):
            if k in a:
                ent[k] = a[k]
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
    anchor = [-BOX[0] - x0, -BOX[1] - y0]
    size = [x1 - x0, y1 - y0]
    asz = atlas.save(os.path.join(ROOT, 'assets', 'sprites', key + '.png'), frames)
    print('%-16s %3d frames  canvas %s anchor %s  atlas %s  %.1fs' % (key, len(frames), size, anchor, asz, time.time() - t0))
    entry = {'anchor': anchor, 'size': size, 'anims': meta}
    return entry, frames, info


# ------------------------------------------------------------------ checking aids
def contact(key, entry, frames, d, scale=3, only=None):
    """one row per animation, frames side by side (x3, mid grey), hit frames underlined, box outlined"""
    fmap = dict(frames)
    anims = entry['anims']
    w, h = entry['size']
    ax, ay = entry['anchor']
    rows = []
    for name, an in anims.items():
        if only and name not in only:
            continue
        n = len(an['frames'])
        row = Image.new('RGBA', ((w * scale + 6) * n + 6, h * scale + 28), (96, 96, 100, 255))
        dr = ImageDraw.Draw(row)
        tot = sum(f[1] for f in an['frames'])
        dr.text((4, 2), '%s  (%d ticks%s)  %s' % (name, tot, ' loop' if an['loop'] else '',
                                                  ('hit=%s box=%s' % (an.get('hits') or an.get('hit'), an.get('box'))) if 'hit' in an else ''),
                fill=(255, 255, 255, 255))
        hits = an.get('hits') or ([an['hit']] if 'hit' in an else [])
        for i, (fn, tk) in enumerate(an['frames']):
            im = fmap[fn].resize((w * scale, h * scale), Image.NEAREST)
            x = 6 + i * (w * scale + 6)
            dr.line([(x, 14 + ay * scale), (x + w * scale, 14 + ay * scale)], fill=(70, 70, 74, 255))
            row.alpha_composite(im, (x, 14))
            dr.line([(x + ax * scale, 14 + ay * scale - 2), (x + ax * scale, 14 + ay * scale + 2)], fill=(255, 255, 0, 255))
            col = (255, 255, 255, 255)
            for k, (i0, i1) in enumerate(hits):
                if i0 <= i < i1:
                    col = (255, 90, 90, 255)
                    dr.rectangle([x, h * scale + 16, x + w * scale, h * scale + 18], fill=col)
                    bx_ = an['boxes'][k] if 'boxes' in an else an.get('box')
                    if bx_:
                        bx, by, bw, bh = bx_
                        dr.rectangle([x + (ax + bx) * scale, 14 + (ay + by) * scale, x + (ax + bx + bw) * scale,
                                      14 + (ay + by + bh) * scale], outline=(255, 120, 40, 255))
            if 'shoot' in an and an['shoot'][0] == i:
                mx, my = an['shoot'][1], an['shoot'][2]
                dr.ellipse([x + (ax + mx) * scale - 3, 14 + (ay + my) * scale - 3, x + (ax + mx) * scale + 3,
                            14 + (ay + my) * scale + 3], outline=(80, 255, 255, 255))
            dr.text((x + 2, h * scale + 18), '%d:%d' % (i, tk), fill=col)
        rows.append(row)
    W = max(r.size[0] for r in rows)
    out = Image.new('RGBA', (W, sum(r.size[1] for r in rows)), (96, 96, 100, 255))
    y = 0
    for r in rows:
        out.alpha_composite(r, (0, y)); y += r.size[1]
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, 'contact_%s.png' % key)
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
    allv = {k: v for k, v in allv.items() if k in c8.SHEETS}
    order = [k for k in c8.SHEETS if k in allv]
    body = ',\n'.join('  %s: %s' % (json.dumps(k), json.dumps(allv[k], separators=(',', ':'))) for k in order)
    os.makedirs(os.path.dirname(OUT_JS), exist_ok=True)
    with open(OUT_JS, 'w') as f:
        f.write('// generated by tools/art/build_mobs_c8.py (chapter 8: E-PAL enemies, fx)\n')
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
    argv = sys.argv[1:]
    sheets_dir = None
    if '--sheets' in argv:
        i = argv.index('--sheets')
        sheets_dir = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    keys = argv[0].split(',') if argv else list(c8.SHEETS)
    entries = {}
    for k in keys:
        entry, frames, info = render_sheet(k)
        entries[k] = entry
        print(report(k, entry, info))
        if sheets_dir:
            print('   contact:', contact(k, entry, frames, sheets_dir))
    write_js(entries)
    print('wrote', OUT_JS)
