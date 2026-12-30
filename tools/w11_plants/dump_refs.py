#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Волна 11 — РАСТЕНИЯ. Дамп палитр референсов (ref/) и текущих текстур слотов
из src/ (что перерисовываем) + детерминированные пересчёты (запекание
oak_leaves/grass × foliage-tint #77AB2F). Лог: dump.log."""
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from gen_texture_pass2 import read_png  # noqa: E402

BASE = os.path.dirname(os.path.dirname(HERE))
REF = os.path.join(HERE, "ref")
SRC_TEX = os.path.join(BASE, "src", "main", "resources", "assets",
                       "betterbiomes", "textures")

FOLIAGE = (0x77, 0xAB, 0x2F)   # plains foliage tint (MC 1.20.1)


def bake(rgb, tint=FOLIAGE):
    return tuple((t * c) // 255 for t, c in zip(rgb, tint))


def dump(path, title):
    w, h, px = read_png(path)
    cnt = Counter()
    for row in px:
        for r, g, b, a in row:
            if a:
                cnt[(r, g, b)] += 1
    print("== %s (%dx%d) ==" % (title, w, h))
    for (r, g, b), n in cnt.most_common():
        line = "#%02X%02X%02X x%d" % (r, g, b, n)
        extra = ""
        if max(r, g, b) - min(r, g, b) < 12:      # серый tint-маски
            extra = "  baked→#%02X%02X%02X" % bake((r, g, b))
        print("   " + line + extra)
    print()


print("########## РЕФЕРЕНСЫ (ваниль) ##########\n")
for f in ["dandelion.png", "sunflower_front.png",
          "sweet_berry_bush_stage0.png", "sweet_berry_bush_stage1.png",
          "sweet_berry_bush_stage2.png", "sweet_berry_bush_stage3.png",
          "sweet_berries.png", "apple.png", "oak_leaves.png", "grass.png",
          "sunflower_back.png", "dead_bush.png", "oak_log.png"]:
    dump(os.path.join(REF, f), "ref/" + f)

print("########## ТЕКУЩИЕ ТЕКСТУРЫ СЛОТОВ (src, до перерисовки) ##########\n")
cur = ["block/buttercup.png",
       "block/plains_berry_bush_stage0.png", "block/plains_berry_bush_stage1.png",
       "block/plains_berry_bush_stage2.png", "block/plains_berry_bush_stage3.png",
       "block/plains_bush.png", "item/plains_berries.png",
       "block/oak_leaf_litter.png"]
for f in cur:
    p = os.path.join(SRC_TEX, *f.split("/"))
    if os.path.exists(p):
        dump(p, "src/" + f)
    else:
        print("== src/%s — НЕТ ФАЙЛА ==\n" % f)

print("########## ПРОВЕРКА ЗАПЕКАНИЯ oak_leaves ##########")
w, h, px = read_png(os.path.join(REF, "oak_leaves.png"))
tones = sorted({(r, g, b) for row in px for r, g, b, a in row if a},
               key=lambda t: -sum(t))
for t in tones:
    print("   oak #%02X%02X%02X  ×#77AB2F →  #%02X%02X%02X" % (t + bake(t)))

print()
print("########## ПИКСЕЛЬ-КАРТЫ КЛЮЧЕВЫХ РЕФОВ ##########")


def pixmap(path, title):
    w, h, px = read_png(path)
    order = []
    for row in px:
        for r, g, b, a in row:
            if a and (r, g, b) not in order:
                order.append((r, g, b))
    ch = {}
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
    for i, t in enumerate(order):
        ch[t] = letters[i % len(letters)]
    print("== %s ==" % title)
    print("   легенда: " + "  ".join(
        "%s=#%02X%02X%02X" % ((ch[t],) + t) for t in order))
    print("      " + "".join(str(x % 10) for x in range(w)))
    for y in range(h):
        line = ""
        for x in range(w):
            r, g, b, a = px[y][x]
            line += ch.get((r, g, b), ".") if a else "."
        print("   %2d %s" % (y, line))
    print()


for f in ["dandelion.png", "sunflower_front.png", "sweet_berries.png",
          "apple.png", "sweet_berry_bush_stage0.png", "sweet_berry_bush_stage1.png",
          "sweet_berry_bush_stage2.png", "sweet_berry_bush_stage3.png",
          "dead_bush.png"]:
    pixmap(os.path.join(REF, f), "ref/" + f)

for f in ["block/buttercup.png", "block/oak_leaf_litter.png",
          "item/plains_berries.png", "block/plains_berry_bush_stage3.png"]:
    p = os.path.join(SRC_TEX, *f.split("/"))
    if os.path.exists(p):
        pixmap(p, "src/" + f)
