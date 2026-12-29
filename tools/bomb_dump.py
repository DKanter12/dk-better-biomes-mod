#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Дамп позиций decay-бомб текущего run/world в JSON (для diff до/после тикинга).

Использование: python bomb_dump.py out.json
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world_scan as ws

out_path = sys.argv[1] if len(sys.argv) > 1 else "bombs.json"
reg = os.path.join(ws.WORLD, "region")
bombs = []
apples = 0
oak_ground = 0

for rf in sorted(os.listdir(reg)):
    if not rf.endswith(".mca"):
        continue
    rx, rz = map(int, rf.replace("r.", "").replace(".mca", "").split("."))
    for (lx, lz), nbt in ws.load_region(os.path.join(reg, rf)).items():
        if nbt.get("Status") != "minecraft:full":
            continue
        ax, az = rx * 512 + lx * 16, rz * 512 + lz * 16
        for sec in (nbt.get("sections") or []):
            bs = sec.get("block_states")
            if not bs:
                continue
            pal = bs.get("palette")
            if not isinstance(pal, list):
                continue
            bad = set()
            for i, e in enumerate(pal):
                if isinstance(e, dict) and e.get("Name") == "betterbiomes:apple_oak_leaves":
                    p = e.get("Properties") or {}
                    if (str(p.get("persistent", "false")) != "true"
                            and str(p.get("distance", "")) == "7"):
                        bad.add(i)
            if not bad:
                continue
            data = bs.get("data")
            sy = sec.get("Y", 0)
            if data is None:
                continue
            bits = max(4, (len(pal) - 1).bit_length())
            per = 64 // bits
            for idx in range(4096):
                w = data[idx // per] & (2 ** 64 - 1)
                v = (w >> ((idx % per) * bits)) & ((1 << bits) - 1)
                if v in bad:
                    bx = idx & 15
                    bz = (idx >> 4) & 15
                    by = (idx >> 8) & 15
                    bombs.append([ax + bx, sy * 16 + by, az + bz])

json.dump(sorted(map(tuple, bombs)), open(out_path, "w"))
print("bombs dumped:", len(bombs), "->", out_path)
