#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Дамп палитр и пиксель-карт ванильных референсов волны 10 (анализ для PALETTES.md).
Python здесь = только чтение PNG, печать и детерминированные пересчёты тонов
(запекание tint × #77AB2F, hue-сдвиг allium→фиолетовый). Никакого рисования."""
import colorsys
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gen_texture_pass2 import read_png  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "ref")

NAMES = [
    "grass.png",
    "fern.png",
    "tall_grass_bottom.png",
    "allium.png",
    "lilac_top.png",
    "lilac_bottom.png",
    "pink_petals.png",
    "wheat_stage7.png",
    "azalea_plant.png",
    "oak_leaves.png",
    "oak_log.png",
    "oxeye_daisy.png",
]

SYM = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()_+-="
FOLIAGE = (0x77, 0xAB, 0x2F)   # plains foliage tint (MC 1.20.1)


def hx(c):
    return f"#{c[0]:02X}{c[1]:02X}{c[2]:02X}"


def bake(tex, tint):
    return tuple((t * c) // 255 for t, c in zip(tex, tint))


def dump(name):
    w, h, px = read_png(os.path.join(REF, name))
    print("=" * 70)
    print(f"{name}  {w}x{h}")
    colors = {}
    for y in range(h):
        for x in range(w):
            c = px[y][x]
            if c[3] > 0:
                colors[c] = colors.get(c, 0) + 1
    order = sorted(colors.items(), key=lambda kv: -kv[1])
    sym = {}
    print("палитра (цвет -> символ, кол-во px, RGBA):")
    for i, (c, n) in enumerate(order):
        sym[c] = SYM[i]
        print(f"  {SYM[i]} = {hx(c)} a={c[3]}  x{n}")
    alphas = sorted({c[3] for c in colors})
    print("альфа-значения:", alphas)
    transp = sum(1 for y in range(h) for x in range(w) if px[y][x][3] == 0)
    print(f"прозрачных px: {transp}")
    print("карта пикселей (строки сверху вниз, x=0 слева):")
    print("    " + "".join(str(x % 10) for x in range(w)))
    for y in range(h):
        row = "".join(sym.get(px[y][x], "." if px[y][x][3] == 0 else "?")
                      for x in range(w))
        print(f"{y:3d} {row}")
    print()
    return order


def main():
    pals = {}
    for n in NAMES:
        pals[n] = dump(n)

    print("=" * 70)
    print("РАСЧЁТЫ ТОНОВ (детерминированные)")

    print("\n-- запекание oak_leaves × #77AB2F (plains foliage):")
    for c, n in pals["oak_leaves.png"]:
        print(f"  {hx(c)} x{n}  ->  {hx(bake(c[:3], FOLIAGE))}")

    print("\n-- запекание fern × #77AB2F (для shrub_wild):")
    for c, n in pals["fern.png"]:
        print(f"  {hx(c)} x{n}  ->  {hx(bake(c[:3], FOLIAGE))}")

    print("\n-- запекание grass × #91BD59 (plains grass) — справка:")
    for c, n in pals["grass.png"]:
        print(f"  {hx(c)} x{n}  ->  {hx(bake(c[:3], (0x91, 0xBD, 0x59)))}")

    print("\n-- hue-сдвиг allium-розовых к фиолетовому (H:=0.78, S,V сохранены):")
    for c, n in pals["allium.png"]:
        r, g, b = c[0] / 255, c[1] / 255, c[2] / 255
        h_, s, v = colorsys.rgb_to_hsv(r, g, b)
        r2, g2, b2 = colorsys.hsv_to_rgb(0.78, s, v)
        out = (int(r2 * 255), int(g2 * 255), int(b2 * 255))
        print(f"  {hx(c)} (H={h_:.3f}) x{n}  ->  {hx(out)}")

    print("\n-- тёмные тона oak_log.png (кандидаты на перевязь снопа):")
    for c, n in pals["oak_log.png"]:
        if sum(c[:3]) / 3 < 110:
            print(f"  {hx(c)} x{n}")

    print("\n-- зелень azalea_plant.png (все тона по яркости):")
    for c, n in sorted(pals["azalea_plant.png"],
                       key=lambda kv: -sum(kv[0][:3])):
        print(f"  {hx(c)} x{n}")

    print("\n-- желтые/бурые wheat_stage7.png:")
    for c, n in pals["wheat_stage7.png"]:
        print(f"  {hx(c)} x{n}")

    print("\n-- oxeye_daisy.png тона:")
    for c, n in pals["oxeye_daisy.png"]:
        print(f"  {hx(c)} x{n}")


if __name__ == "__main__":
    main()
