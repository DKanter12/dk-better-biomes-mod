#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Классификация «лысых» oak_log-колонок run>=5: наши деревья vs ванильные.

Признаки «нашего»: 2x2 ствол (great) ИЛИ яблочная листва в радиусе 20 ИЛИ купол листвы.
Использование: python bald_check.py [мир]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world_scan as ws  # noqa: E402

world = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ws.BASE, "run", "world")
REG = os.path.join(world, "region")

chunks = {}
for rf in sorted(os.listdir(REG)):
    if not rf.endswith(".mca"):
        continue
    rx, rz = map(int, rf[2:-4].split("."))
    for (lx, lz), nbt in ws.load_region(os.path.join(REG, rf)).items():
        if nbt.get("Status") != "minecraft:full":
            continue
        chunks[(rx * 32 + lx, rz * 32 + lz)] = nbt


def block_at(x, y, z):
    nbt = chunks.get((x >> 4, z >> 4))
    if not nbt:
        return None
    for sec in nbt.get("sections") or []:
        if sec.get("Y", 0) == (y >> 4):
            e = ws.palette_entry(sec, x & 15, y & 15, z & 15)
            return e if e and e[0] != "minecraft:air" else None
    return None


# колонки oak_log
from collections import defaultdict
cols = defaultdict(list)
for (cx, cz), nbt in chunks.items():
    for sec in (nbt.get("sections") or []):
        bs = sec.get("block_states")
        if not bs:
            continue
        pal = bs.get("palette")
        if not isinstance(pal, list):
            continue
        idxs = [i for i, e in enumerate(pal)
                if isinstance(e, dict) and e.get("Name") == "minecraft:oak_log"]
        if not idxs:
            continue
        data = bs.get("data")
        sy = sec.get("Y", 0)
        bits = max(4, (len(pal) - 1).bit_length())
        per = 64 // bits
        if data is None:
            v0 = 0
            if v0 in idxs:
                for lx in range(16):
                    for lz in range(16):
                        cols[(cx * 16 + lx, cz * 16 + lz)].append(sy * 16)
            continue
        for idx in range(4096):
            w = data[idx // per] & (2 ** 64 - 1)
            v = (w >> ((idx % per) * bits)) & ((1 << bits) - 1)
            if v in idxs:
                x = cx * 16 + (idx & 15)
                z = cz * 16 + ((idx >> 4) & 15)
                y = sy * 16 + ((idx >> 8) & 15)
                cols[(x, z)].append(y)

bald = []
for (x, z), ys in cols.items():
    ys.sort()
    run = best = 1
    for i in range(1, len(ys)):
        run = run + 1 if ys[i] == ys[i - 1] + 1 else 1
        best = max(best, run)
    if best >= 5:
        top = max(ys)
        n = 0
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                for dy in range(-6, 9):
                    e = block_at(x + dx, top + dy, z + dz)
                    if e and "leaves" in e[0]:
                        n += 1
        if n == 0:
            bald.append((x, z, top, best))

print("bald columns:", len(bald))
ours = van = unk = 0
for (x, z, top, run) in bald[:400]:
    # 2x2 ствол?
    wide = block_at(x + 1, top, z) and block_at(x, top, z + 1)
    # яблоки в радиусе 20 (по XZ), любые Y
    apple = False
    for dx in range(-20, 21, 2):
        for dz in range(-20, 21, 2):
            for dy in range(-8, 12, 2):
                e = block_at(x + dx, top + dy, z + dz)
                if e and e[0] == "betterbiomes:apple_oak_leaves":
                    apple = True
                    break
            if apple:
                break
    if wide or apple:
        ours += 1
        if ours <= 12:
            print("  SUSPECT OURS:", (x, z, top, run), "wide2x2", bool(wide), "apple", apple)
    elif top > 60:
        van += 1
    else:
        unk += 1
print(f"classified: our-like={ours} vanilla-like={van} unclear={unk}")
