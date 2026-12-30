# -*- coding: utf-8 -*-
"""Монтаж-превью: 4 строки (слоты) x 3 колонки (варианты), масштаб x8, шахматный фон под прозрачностью."""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SLOTS = ["roots_side", "roots_top", "leafy_shrub", "wild_shrub"]
S = 8           # масштаб
CELL = 16 * S
PAD = 4

def checker(w, h):
    img = Image.new("RGBA", (w, h))
    q = 8
    for y in range(0, h, q):
        for x in range(0, w, q):
            c = (60, 60, 60, 255) if ((x // q) + (y // q)) % 2 == 0 else (90, 90, 90, 255)
            for dy in range(min(q, h - y)):
                for dx in range(min(q, w - x)):
                    img.putpixel((x + dx, y + dy), c)
    return img

W = 3 * CELL + 4 * PAD
H = 4 * CELL + 5 * PAD
sheet = checker(W, H)
for row, slot in enumerate(SLOTS):
    for col in (1, 2, 3):
        p = os.path.join(OUT, "%s_v%d.png" % (slot, col))
        t = Image.open(p).convert("RGBA")
        t = t.resize((CELL, CELL), Image.NEAREST)
        sheet.alpha_composite(t, (PAD + (col - 1) * (CELL + PAD), PAD + row * (CELL + PAD)))
dst = os.path.join(HERE, "preview_a2.png")
sheet.convert("RGB").save(dst)
print(dst)
