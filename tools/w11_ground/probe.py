# -*- coding: utf-8 -*-
"""w11_ground: карта тонов apple.png + валидные 2x2 окна в oak_leaves."""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "ref")

AMAP = {
    (180, 19, 30): "M",   # #B4131E основной
    (221, 23, 37): "b",   # #DD1725 средне-яркий
    (255, 28, 43): "H",   # #FF1C2B яркий
    (156, 16, 23): "d",   # #9C1017 тёмный
    (84, 9, 14): "S",     # #54090E самый тёмный
    (255, 150, 157): "g", # #FF969D глянец
    (255, 94, 105): "h",  # #FF5E69 полуглянец
    (117, 40, 2): "T",    # #752802 стебель
    (84, 36, 9): "t",     # #542409 стебель тёмный
    (126, 55, 14): "u",   # #7E370E стебель
}
img = Image.open(os.path.join(REF, "apple.png")).convert("RGBA")
px = img.load()
print("apple.png tone map:")
print("    " + "".join(str(x % 10) for x in range(16)))
for y in range(16):
    row = ""
    for x in range(16):
        c = px[x, y]
        row += "." if c[3] == 0 else AMAP.get(c[:3], "?")
    print("%3d %s" % (y, row))

leaf = Image.open(os.path.join(REF, "oak_leaves.png")).convert("RGBA")
lx = leaf.load()
print()
print("valid 2x2 windows in oak_leaves (all 4 px opaque):")
wins = []
for y in range(15):
    for x in range(15):
        if all(lx[x + dx, y + dy][3] == 255 for dx in (0, 1) for dy in (0, 1)):
            wins.append((x, y))
print(len(wins), wins)
