#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Замер листвы в bbox по region-файлам run/world: счётчики по (block, persistent, distance).

Использование: python tree_watch.py X1 Y1 Z1 X2 Y2 Z2 [мир]
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world_scan as ws  # noqa: E402

x1, y1, z1, x2, y2, z2 = map(int, sys.argv[1:7])
world = sys.argv[7] if len(sys.argv) > 7 else os.path.join(ws.BASE, "run", "world")
reg = os.path.join(world, "region")

rx1, rx2 = x1 >> 9, x2 >> 9
rz1, rz2 = z1 >> 9, z2 >> 9

stats = collections.Counter()
bombs = []
for rfx in range(rx1, rx2 + 1):
    for rfz in range(rz1, rz2 + 1):
        path = os.path.join(reg, f"r.{rfx}.{rfz}.mca")
        if not os.path.exists(path):
            continue
        for (lx, lz), nbt in ws.load_region(path).items():
            if nbt.get("Status") != "minecraft:full":
                continue
            ax, az = rfx * 512 + lx * 16, rfz * 512 + lz * 16
            for sec in (nbt.get("sections") or []):
                bs = sec.get("block_states")
                if not bs:
                    continue
                pal = bs.get("palette")
                if not isinstance(pal, list):
                    continue
                marks = []
                for e in pal:
                    nm = ws.palette_name(e)
                    marks.append("leaves" in nm)
                if not any(marks):
                    continue
                data = bs.get("data")
                sy = sec.get("Y", 0)
                bits = max(4, (len(pal) - 1).bit_length())
                per = 64 // bits
                for idx in range(4096):
                    if data is None:
                        v = 0
                    else:
                        w = data[idx // per] & (2 ** 64 - 1)
                        v = (w >> ((idx % per) * bits)) & ((1 << bits) - 1)
                        if v >= len(pal):
                            v = 0
                    if not marks[v]:
                        continue
                    x = ax + (idx & 15)
                    z = az + ((idx >> 4) & 15)
                    y = sy * 16 + ((idx >> 8) & 15)
                    if not (x1 <= x <= x2 and y1 <= y <= y2 and z1 <= z <= z2):
                        continue
                    e = pal[v]
                    nm = ws.palette_name(e)
                    pr = e.get("Properties") or {}
                    p = str(pr.get("persistent", "false"))
                    d = str(pr.get("distance", "?"))
                    stats[(nm, p, d)] += 1
                    if p != "true" and d == "7":
                        bombs.append((x, y, z, nm))

print(f"bbox ({x1},{y1},{z1})-({x2},{y2},{z2})")
tot = collections.Counter()
for (nm, p, d), c in sorted(stats.items()):
    print(f"  {nm:40s} persistent={p:5s} distance={d}: {c}")
    tot[nm] += c
for nm, c in tot.items():
    print(f"TOTAL {nm}: {c}")
print("BOMBS (d=7 & !persistent):", len(bombs))
for b in bombs[:40]:
    print("   ", b)
