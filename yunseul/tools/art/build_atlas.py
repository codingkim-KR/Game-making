# Packs every generated sprite + portrait into assets/img/atlas.png (+ Phaser JSON-hash atlas.json)
import json, os, sys
from PIL import Image
import sprites as S
import portraits as PT
import bosses_art as BA

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')


def build():
    S.build_hanui(); S.build_grandpa(); S.build_villagers(); S.build_sentinel(); S.build_fx(); S.build_objects(); S.build_ui()
    items = {k: v for k, v in S.SPR.items() if v is not None}
    anch = dict(S.ANCH)
    for k, v in PT.build().items():
        items[k] = v
        anch[k] = (v.width / 2, v.height / 2)
    bo, ba = BA.build()
    items.update(bo)
    for k, v in bo.items():
        anch[k] = ba.get(k, (v.width / 2, v.height / 2))
    names = sorted(items, key=lambda n: (-items[n].height, -items[n].width, n))
    W, pad = 512, 2
    x = y = pad
    shelf = 0
    pos = {}
    for n in names:
        im = items[n]
        if x + im.width + pad > W:
            x = pad; y += shelf + pad; shelf = 0
        pos[n] = (x, y)
        x += im.width + pad
        shelf = max(shelf, im.height)
    H = y + shelf + pad
    H = 1 << (H - 1).bit_length()
    atlas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    frames = {}
    for n in names:
        im = items[n]; px, py = pos[n]
        atlas.alpha_composite(im, (px, py))
        ax, ay = anch.get(n, (im.width / 2, im.height / 2))
        frames[n] = {'frame': {'x': px, 'y': py, 'w': im.width, 'h': im.height}, 'rotated': False, 'trimmed': False,
                     'spriteSourceSize': {'x': 0, 'y': 0, 'w': im.width, 'h': im.height},
                     'sourceSize': {'w': im.width, 'h': im.height},
                     'pivot': {'x': round(ax / im.width, 4), 'y': round(ay / im.height, 4)}}
        if n == 'panel':
            frames[n]['scale9Borders'] = {'x': 8, 'y': 8, 'w': 8, 'h': 8}
    out = os.path.join(ROOT, 'assets', 'img')
    os.makedirs(out, exist_ok=True)
    atlas.save(os.path.join(out, 'atlas.png'), optimize=True)
    json.dump({'frames': frames, 'meta': {'image': 'atlas.png', 'size': {'w': W, 'h': H}, 'scale': '1'}},
              open(os.path.join(out, 'atlas.json'), 'w'), separators=(',', ':'))
    return len(frames), (W, H)


if __name__ == '__main__':
    print(build())
