#!/usr/bin/env python3
"""Stage the files the game needs for the published artifact (or any static host).

    python3 tools/stage.py OUT [--prev DIR] [--pack]

Copies into OUT only what the game loads: index.html, lib/, fonts/, every script in js/manifest.json, all
sprite sheets and sfx, and only the region folders and music tracks that some room, story or cinema names.
With --prev (the previous staging dir, i.e. what is already published) it also prints which files are new or
changed and which are gone, in upload batches of at most 250 files / 60 MB. --pack bundles the scripts and
the sprite / region JSON into js/bundle.js (an artifact holds at most 512 files).
"""
import hashlib, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def files_under(rel):
    base = os.path.join(ROOT, rel)
    out = []
    for d, _, fs in os.walk(base):
        for f in fs:
            out.append(os.path.relpath(os.path.join(d, f), ROOT))
    return out


def used_ids(kind_ids):
    """ids from kind_ids that are named in quotes anywhere in js/ (rooms, stories, cinema, view)."""
    text = ''
    for d, _, fs in os.walk(os.path.join(ROOT, 'js')):
        for f in fs:
            if f.endswith('.js'):
                text += open(os.path.join(d, f), encoding='utf-8').read()
    return sorted(i for i in kind_ids if re.search(r"['\"]" + re.escape(i) + r"['\"]", text))


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__); sys.exit(1)
    out = os.path.abspath(args[0])
    prev = os.path.abspath(args[args.index('--prev') + 1]) if '--prev' in args else None

    man = json.load(open(os.path.join(ROOT, 'js', 'manifest.json'), encoding='utf-8'))
    scripts = [s for k in man for s in man[k] if isinstance(man[k], list)]
    want = ['index.html'] + files_under('lib') + files_under('fonts')
    want += [s for s in scripts if os.path.exists(os.path.join(ROOT, s))]
    want += ['js/manifest.json']
    want += files_under('assets/sprites') + files_under('assets/sfx')
    regions = sorted(os.listdir(os.path.join(ROOT, 'assets', 'regions')))
    for r in used_ids(regions):
        want += files_under('assets/regions/' + r)
    tracks = sorted(f[:-4] for f in os.listdir(os.path.join(ROOT, 'assets', 'music')) if f.endswith('.mp3'))
    used_tracks = used_ids(tracks)
    for t in used_tracks:
        want += [p for p in files_under('assets/music') if os.path.basename(p).startswith(t + '.')]
    # boot scripts index.html loads directly
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    for src in re.findall(r'src="([^"]+\.js)"', html):
        if os.path.exists(os.path.join(ROOT, src)):
            want.append(src)
    want = sorted(set(want))

    if os.path.exists(out):
        shutil.rmtree(out)
    gen = {}
    if '--pack' in args:
        # fewer files (an artifact holds at most 512): one script bundle in manifest order (every file is an
        # IIFE, strict-mode clean, with no top-level declarations, so plain concatenation is safe) that also
        # carries the sprite atlas JSON and the regions' region.json / kit.json as BC.PACKED
        js = [s for s in scripts if os.path.exists(os.path.join(ROOT, s))]
        packed = {'sprites': {}, 'regions': {}}
        for p in want:
            if p.startswith('assets/sprites/') and p.endswith('.json'):
                packed['sprites'][os.path.basename(p)[:-5]] = json.load(open(os.path.join(ROOT, p), encoding='utf-8'))
            elif p.startswith('assets/regions/') and os.path.basename(p) in ('region.json', 'kit.json'):
                rid = p.split('/')[2]
                packed['regions'].setdefault(rid, {})['region' if p.endswith('region.json') else 'kit'] = json.load(open(os.path.join(ROOT, p), encoding='utf-8'))
        body = '\n;\n'.join(open(os.path.join(ROOT, s), encoding='utf-8').read() for s in js)
        body += '\n;\nBC.PACKED = ' + json.dumps(packed, ensure_ascii=False, separators=(',', ':')) + ';\n'
        gen['js/bundle.js'] = body
        gen['js/manifest.json'] = json.dumps({'sim': ['js/bundle.js'], 'view': []})
        drop = set(js) | {'js/manifest.json'}
        want = [p for p in want if p not in drop and not (p.startswith('assets/sprites/') and p.endswith('.json'))
                and not (p.startswith('assets/regions/') and os.path.basename(p) in ('region.json', 'kit.json'))]
    for p in want:
        dst = os.path.join(out, p)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(ROOT, p), dst)
    for p, text in gen.items():
        dst = os.path.join(out, p)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'w', encoding='utf-8').write(text)
    want = sorted(set(want) | set(gen))
    size = sum(os.path.getsize(os.path.join(out, p)) for p in want)
    print(f'staged {len(want)} files, {size / 1e6:.1f} MB in {out}')
    print('regions:', ' '.join(r for r in used_ids(regions)))
    print('music:', ' '.join(used_tracks))

    if prev:
        def h(p):
            return hashlib.sha1(open(p, 'rb').read()).hexdigest()
        prev_files = set()
        for d, _, fs in os.walk(prev):
            for f in fs:
                prev_files.add(os.path.relpath(os.path.join(d, f), prev))
        changed = [p for p in want if p not in prev_files or h(os.path.join(out, p)) != h(os.path.join(prev, p))]
        gone = sorted(prev_files - set(want))
        batches, cur, cur_size = [], [], 0
        for p in changed:
            s = os.path.getsize(os.path.join(out, p))
            if cur and (len(cur) >= 250 or cur_size + s > 60e6):
                batches.append(cur); cur, cur_size = [], 0
            cur.append(p); cur_size += s
        if cur:
            batches.append(cur)
        json.dump({'batches': batches, 'gone': gone}, open(out + '.changes.json', 'w'), indent=1)
        print(f'changed/new {len(changed)} in {len(batches)} batch(es); gone {len(gone)} -> {out}.changes.json')


if __name__ == '__main__':
    main()
