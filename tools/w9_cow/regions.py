#!/usr/bin/env python3
"""АГЕНТ №4 (w9_cow): поразбивочная статистика cow.png по граням UV-развёртки CowModel.
Грани (из декомпиляции CowModel + ModelPart$Cube/Polygon, поворот body +PI/2 вокруг X):
  head_top   (6,0)-(13,5)    head_bottom (14,0)-(21,5)
  head_west  (0,6)-(5,13)    head_face   (6,6)-(13,13)   head_east (14,6)-(19,13)  head_back (20,6)-(25,13)
  horns      (22,0)-(25,3)
  chest      (28,4)-(39,13)  rear        (40,4)-(51,13)
  udder      (52,0)-(61,6)
  flank_w    (18,14)-(27,31) belly       (28,14)-(39,31) flank_e   (40,14)-(49,31) back_top  (50,14)-(61,31)
  leg_top    (4,16)-(7,19)   leg_bottom  (8,16)-(11,19)
  leg_s0 (0,20)-(3,31) leg_s1 (4,20)-(7,31) leg_s2 (8,20)-(11,31) leg_s3 (12,20)-(15,31)
Вывод -> regions.log
"""
import os
from collections import Counter
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
cow = Image.open(os.path.join(HERE, "ref", "cow.png")).convert("RGBA")

FACES = [
    ("head_top", 6, 0, 13, 5), ("head_bottom", 14, 0, 21, 5),
    ("head_west", 0, 6, 5, 13), ("head_face", 6, 6, 13, 13),
    ("head_east", 14, 6, 19, 13), ("head_back", 20, 6, 25, 13),
    ("horns", 22, 0, 25, 3),
    ("chest", 28, 4, 39, 13), ("rear", 40, 4, 51, 13),
    ("udder", 52, 0, 61, 6),
    ("flank_w", 18, 14, 27, 31), ("belly", 28, 14, 39, 31),
    ("flank_e", 40, 14, 49, 31), ("back_top", 50, 14, 61, 31),
    ("leg_top", 4, 16, 7, 19), ("leg_bottom", 8, 16, 11, 19),
    ("leg_s0", 0, 20, 3, 31), ("leg_s1", 4, 20, 7, 31),
    ("leg_s2", 8, 20, 11, 31), ("leg_s3", 12, 20, 15, 31),
]

lines = []
covered = set()
for name, x0, y0, x1, y1 in FACES:
    hist = Counter()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            hist[cow.getpixel((x, y))] += 1
            covered.add((x, y))
    lines.append("== %s (%d,%d)-(%d,%d) ==" % (name, x0, y0, x1, y1))
    for (r, g, b, a), n in hist.most_common():
        lines.append("   #%02X%02X%02X a=%3d n=%3d" % (r, g, b, a, n))
    lines.append("")

# пиксели вне граней (должны быть прозрачными)
lines.append("== pixels outside faces ==")
for y in range(cow.height):
    for x in range(cow.width):
        if (x, y) not in covered:
            r, g, b, a = cow.getpixel((x, y))
            if a != 0:
                lines.append("   OPAQUE outside faces: (%d,%d) #%02X%02X%02X" % (x, y, r, g, b))
lines.append("   (only lines above; empty means all outside-face pixels are transparent)")
lines.append("")

# точные позиции спорных цветов (с альфой)
lines.append("== exact positions of key opaque colors ==")
KEY = [(0x66, 0x66, 0x66), (0x49, 0x49, 0x49), (0x60, 0x60, 0x60), (0xC4, 0xC4, 0xC4),
       (0x56, 0x56, 0x56), (0x54, 0x54, 0x54), (0x70, 0x70, 0x70), (0x44, 0x44, 0x44),
       (0x33, 0x33, 0x33), (0x17, 0x14, 0x14), (0x00, 0x00, 0x00), (0xFF, 0xFF, 0xFF),
       (0xDC, 0xDC, 0xDC), (0xC9, 0xC9, 0xC9), (0x96, 0x6A, 0x6A), (0xB7, 0x86, 0x86),
       (0x94, 0x68, 0x68), (0xD3, 0x96, 0x96), (0xD4, 0x97, 0x97), (0xFD, 0xB3, 0xB3),
       (0xCE, 0x91, 0x91), (0xF7, 0xAF, 0xAF)]
for col in KEY:
    pos = [(x, y) for y in range(cow.height) for x in range(cow.width)
           if cow.getpixel((x, y))[:3] == col and cow.getpixel((x, y))[3] == 255]
    lines.append("   #%02X%02X%02X opaque n=%d: %s" % (col[0], col[1], col[2], len(pos), pos))

with open(os.path.join(HERE, "regions.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("regions.log written")
