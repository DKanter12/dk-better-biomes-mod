#!/usr/bin/env python3
"""Дамп палитр и пиксель-карт ванильных референсов (анализ для PALETTES.md).
Python здесь = только чтение PNG и печать (проверки), никакого процедурного рисования."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gen_texture_pass2 import read_png  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "ref")

NAMES = [
    "dandelion.png",
    "sunflower_front.png",
    "sweet_berry_bush_stage0.png",
    "sweet_berry_bush_stage1.png",
    "sweet_berry_bush_stage2.png",
    "sweet_berry_bush_stage3.png",
    "oak_leaves.png",
    "grass.png",
    "sweet_berries.png",
]

SYM = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()_+-="


def dump(name):
    w, h, px = read_png(os.path.join(REF, name))
    print("=" * 70)
    print(f"{name}  {w}x{h}")
    colors = {}
    for y in range(h):
        for x in range(w):
            c = px[y][x]
            if c[3] > 0:
                colors.setdefault(c, 0)
                colors[c] += 1
    order = sorted(colors.items(), key=lambda kv: -kv[1])
    sym = {}
    print("палитра (цвет -> символ, кол-во px, RGBA):")
    for i, (c, n) in enumerate(order):
        s = SYM[i]
        sym[c] = s
        print(f"  {s} = #{c[0]:02X}{c[1]:02X}{c[2]:02X} a={c[3]}  x{n}")
    alphas = sorted({c[3] for c in colors})
    print("альфа-значения:", alphas)
    print("карта пикселей (строки сверху вниз, x=0 слева):")
    hdr = "    " + "".join(str(x % 10) for x in range(w))
    print(hdr)
    for y in range(h):
        row = ""
        for x in range(w):
            c = px[y][x]
            row += sym.get(c, "." if c[3] == 0 else "?")
        print(f"{y:3d} {row}")
    print()


for n in NAMES:
    dump(n)
