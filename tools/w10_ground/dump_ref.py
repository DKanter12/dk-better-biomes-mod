# -*- coding: utf-8 -*-
"""w10_ground: ASCII-дамп раскладок референсов — изучаем структуру/ритм, не копируем."""
import os
from collections import Counter
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "ref")

def dump(name, order=None):
    img = Image.open(os.path.join(REF, name)).convert("RGBA")
    px = img.load()
    cnt = Counter(p for y in range(16) for x in range(16) for p in [px[x, y]] if p[3] > 0)
    tones = [c for c, _ in cnt.most_common()]
    if order:
        tones = order
    sym = {}
    chars = "ABCDEFGHIJKLMNO"
    for i, t in enumerate(tones[:15]):
        sym[t] = chars[i]
    print("### " + name + "  (legend: char = #RRGGBB count)")
    leg = "  ".join("%s=#%02X%02X%02X(%d)" % (sym[t], t[0], t[1], t[2], cnt[t]) for t in tones[:15] if t in sym)
    print(leg)
    for y in range(16):
        row = ""
        for x in range(16):
            p = px[x, y]
            row += "." if p[3] == 0 else sym.get(p, "?")
        print("%2d %s" % (y, row))
    # построчная заполненность
    occ = [sum(1 for x in range(16) if px[x, y][3] > 0) for y in range(16)]
    print("row occupancy:", occ)
    print()

dump("grass_block_side_overlay.png")
dump("oak_log.png")
dump("oak_log_top.png")
dump("rooted_dirt.png")
dump("oak_leaves.png")
dump("apple.png")
dump("grass_block_top.png")
dump("moss_block.png")
