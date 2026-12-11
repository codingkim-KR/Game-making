# Trimmed sprite atlas packer -> Phaser JSON-hash atlas.  Every frame of one sheet shares a
# source canvas (W x H) and anchor, so trimmed frames still line up on the character's feet.
import json, os
from PIL import Image


def pack(frames, max_w=2048, pad=1):
    """frames: list of (name, RGBA image of the full source canvas). Returns atlas image and dict."""
    items = []
    for name, im in frames:
        bb = im.getbbox()
        if bb is None:
            bb = (0, 0, 1, 1)
        crop = im.crop(bb)
        items.append((name, crop, bb, im.size))
    # dedupe identical crops (held frames)
    seen = {}
    order = sorted(range(len(items)), key=lambda i: (-items[i][1].size[1], -items[i][1].size[0]))
    x = y = pad
    shelf = 0
    pos = {}
    for i in order:
        name, crop, bb, src = items[i]
        key = (crop.tobytes(), crop.size)
        if key in seen:
            pos[i] = seen[key]
            continue
        w, h = crop.size
        if x + w + pad > max_w:
            x = pad; y += shelf + pad; shelf = 0
        pos[i] = (x, y)
        seen[key] = (x, y)
        x += w + pad
        shelf = max(shelf, h)
    H = y + shelf + pad
    W = max_w if y > pad else max(x + pad, 1)
    atlas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    out = {}
    done = set()
    for i, (name, crop, bb, src) in enumerate(items):
        px, py = pos[i]
        if (px, py) not in done:
            atlas.paste(crop, (px, py))
            done.add((px, py))
        out[name] = {
            'frame': {'x': px, 'y': py, 'w': crop.size[0], 'h': crop.size[1]},
            'rotated': False, 'trimmed': True,
            'spriteSourceSize': {'x': bb[0], 'y': bb[1], 'w': crop.size[0], 'h': crop.size[1]},
            'sourceSize': {'w': src[0], 'h': src[1]},
        }
    return atlas, out


def save(path_png, frames, meta=None, max_w=2048):
    atlas, fr = pack(frames, max_w=max_w)
    os.makedirs(os.path.dirname(path_png), exist_ok=True)
    atlas.save(path_png, optimize=True)
    js = {'frames': fr, 'meta': dict(image=os.path.basename(path_png), size={'w': atlas.size[0], 'h': atlas.size[1]}, scale='1')}
    if meta:
        js['meta'].update(meta)
    with open(path_png[:-4] + '.json', 'w') as f:
        json.dump(js, f, separators=(',', ':'))
    return atlas.size
