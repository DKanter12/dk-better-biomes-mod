#!/usr/bin/env python3
"""Дамп окрестностей «лысых» стволов: колонка брёвен + любые лиственные блоки вокруг."""
import os
import sys
import collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world_scan as ws  # noqa: E402

BASE = ws.BASE
WORLD = os.path.join(BASE, "run", "world")

TARGETS = [
    (84, -121, 72), (84, -117, 75), (84, -112, 71),
    (179, -224, 75), (179, -218, 75), (183, -224, 75), (183, -218, 75),
]

# load all region chunks
chunks = {}
reg_dir = os.path.join(WORLD, "region")
for rf in os.listdir(reg_dir):
    if not rf.endswith(".mca"):
        continue
    rx, rz = map(int, rf[2:-4].split("."))
    for (lx, lz), nbt in ws.load_region(os.path.join(reg_dir, rf)).items():
        chunks[(rx * 32 + lx, rz * 32 + lz)] = nbt


def block_at(x, y, z):
    nbt = chunks.get((x >> 4, z >> 4))
    if not nbt:
        return None
    for sec in nbt.get("sections") or []:
        if sec.get("Y", 0) == (y >> 4):
            return ws.palette_entry(sec, x & 15, y & 15, z & 15)
    return None


def biome_at(x, z):
    nbt = chunks.get((x >> 4, z >> 4))
    if not nbt:
        return None
    for sec in reversed(nbt.get("sections") or []):
        if 1 <= sec.get("Y", 0) <= 12:
            b = ws.biome_for(sec, x & 15, 4, z & 15)
            if b:
                return b
    return None


for (tx, tz, top) in TARGETS:
    print("=== trunk col", (tx, tz), "best top ~", top, "biome", biome_at(tx, tz),
          "chunk", (tx >> 4, tz >> 4))
    # vertical profile of the trunk column itself
    run = []
    for y in range(top - 9, top + 5):
        e = block_at(tx, y, tz)
        if e and e[0] != "minecraft:air":
            run.append((y, e[0], (e[1] or {}).get("axis", "")))
    for r in run:
        print("   col", r)
    # leaves anywhere in a wide window
    hits = collections.Counter()
    sample = []
    for dx in range(-6, 7):
        for dz in range(-6, 7):
            for dy in range(-4, 7):
                e = block_at(tx + dx, top + dy, tz + dz)
                if e and ("leaves" in e[0] or "log" in e[0]):
                    hits[e[0]] += 1
                    if len(sample) < 14:
                        sample.append(((tx + dx, top + dy, tz + dz), e[0],
                                       dict(e[1] or {})))
    print("   window 13x11x13 counts:", dict(hits))
    for s in sample:
        print("     ", s)
