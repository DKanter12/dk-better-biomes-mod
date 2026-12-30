# -*- coding: utf-8 -*-
"""w11_ground: детальный дамп референсов для планирования точечных правок."""
import os
from collections import Counter
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "ref")

def dump(name, letter_map):
    img = Image.open(os.path.join(REF, name)).convert("RGBA")
    px = img.load()
    print("=" * 72)
    print(name, img.size)
    c = Counter(px[x, y] for y in range(16) for x in range(16))
    for col, n in c.most_common():
        if col[3] == 0:
            print("   ALPHA-0 %5d px" % n)
        else:
            print("   #%02X%02X%02X a=%3d %5d px  letter=%s" % (
                col[0], col[1], col[2], col[3], n, letter_map.get(col, "?")))
    print("ASCII map (y=0..15):")
    print("    " + "".join(str(x % 10) for x in range(16)))
    for y in range(16):
        row = ""
        for x in range(16):
            col = px[x, y]
            row += "." if col[3] == 0 else letter_map.get(col, "?")
        print("%3d %s" % (y, row))

DIRT_MAP = {
    (121, 85, 58, 255): "A",
    (150, 108, 74, 255): "B",
    (185, 133, 92, 255): "C",
    (89, 61, 41, 255): "D",
    (135, 135, 135, 255): "E",
    (108, 108, 108, 255): "F",
    (116, 88, 68, 255): "G",
}
dump("dirt.png", DIRT_MAP)

img = Image.open(os.path.join(REF, "oak_leaves.png")).convert("RGBA")
px = img.load()
print("=" * 72)
print("oak_leaves.png palette:")
c = Counter(px[x, y] for y in range(16) for x in range(16))
LEAF_MAP = {}
for col, n in c.most_common():
    if col[3] == 0:
        print("   ALPHA-0 %5d px" % n)
    else:
        letter = {
            (152, 153, 152, 255): "A",
            (185, 188, 185, 255): "B",
            (119, 117, 119, 255): "C",
            (104, 100, 104, 255): "D",
        }.get(col, "?")
        LEAF_MAP[col] = letter
        print("   #%02X%02X%02X a=%3d %5d px  letter=%s" % (
            col[0], col[1], col[2], col[3], n, letter))
print("alpha values:", sorted(set(px[x, y][3] for y in range(16) for x in range(16))))
print("ASCII map ('.' = hole):")
print("    " + "".join(str(x % 10) for x in range(16)))
for y in range(16):
    print("%3d %s" % (y, "".join("." if px[x, y][3] == 0 else LEAF_MAP.get(px[x, y], "?") for x in range(16))))
holes = [(x, y) for y in range(16) for x in range(16) if px[x, y][3] == 0]
print("holes:", len(holes), holes)

print("=" * 72)
print("apple.png palette (opaque only):")
img = Image.open(os.path.join(REF, "apple.png")).convert("RGBA")
px = img.load()
c = Counter(px[x, y] for y in range(16) for x in range(16) if px[x, y][3] > 0)
for col, n in c.most_common():
    print("   #%02X%02X%02X a=%3d %5d px" % (col[0], col[1], col[2], col[3], n))
print("ASCII map (top 8 rows only, apple body):")
for y in range(16):
    row = ""
    for x in range(16):
        col = px[x, y]
        row += "." if col[3] == 0 else "#"
    print("%3d %s" % (y, row))

print("=" * 72)
print("grass_block_top.png: range + sample tones")
img = Image.open(os.path.join(REF, "grass_block_top.png")).convert("RGBA")
px = img.load()
c = Counter(px[x, y][:3] for y in range(16) for x in range(16))
print("unique tones:", len(c), "alpha set:", sorted(set(px[x, y][3] for y in range(16) for x in range(16))))
gray = sorted(c)
print("min gray:", gray[0], "max gray:", gray[-1])
print("top tones:", c.most_common(6))
