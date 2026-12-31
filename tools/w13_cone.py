#!/usr/bin/env python3
"""Конусы вулкана в окне volcanic-биома: чанки с volcanic>=200 и биом их колонок.
Запуск: python tools/w13_cone.py <snapshot> <cx_block> <cz_block> [half]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w12_check as W
import collections

snap = sys.argv[1]
bx, bz = int(sys.argv[2]), int(sys.argv[3])
half = int(sys.argv[4]) if len(sys.argv) > 4 else 400
region_dir = os.path.join(snap, "region")

cx0, cx1 = (bx - half) // 16, (bx + half) // 16
cz0, cz1 = (bz - half) // 16, (bz + half) // 16

hot = []
biome_of_volc = collections.Counter()
for cx, cz, nbt in W.iter_chunks(region_dir):
    if not (cx0 <= cx <= cx1 and cz0 <= cz <= cz1):
        continue
    sections = {s["Y"]: s for s in nbt.get("sections", []) if "block_states" in s or "biomes" in s}
    cnt = 0
    cols = collections.Counter()
    for sy, s in sections.items():
        get = W.unpack_states(s, "block_states", 4)
        bio = W.unpack_states(s, "biomes", 1)
        if get is None:
            continue
        for lx in range(16):
            for lz in range(16):
                run = 0
                for ly in range(16):
                    nm = get(lx, ly, lz)
                    if nm in W.VOLCANIC:
                        cnt += 1
                        run += 1
                        if run == 8:
                            b = bio(lx, ly, lz) if bio else "?"
                            cols[b] += 1
                    else:
                        run = 0
    if cnt >= 200:
        hot.append((cx, cz, cnt, dict(cols)))
    for b, n in cols.items():
        biome_of_volc[b] += n

print("window chunks x[%d..%d] z[%d..%d]" % (cx0, cx1, cz0, cz1))
print("чанков с volcanic>=200:", len(hot))
for cx, cz, cnt, cols in sorted(hot, key=lambda t: -t[2])[:15]:
    print("  chunk %4d,%4d (block %6d,%6d) volcanic=%5d  tall-cols=%s"
          % (cx, cz, cx * 16, cz * 16, cnt, cols))
print("tall volcanic-колонки (>=8) по биомам окна:", dict(biome_of_volc))
