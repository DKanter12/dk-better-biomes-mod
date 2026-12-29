#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Diff двух дампов бомб с классификацией исчезнувших позиций по состоянию в мире B.

Использование: python bomb_diff.py A.json B.json
"""
import json
import os
import sys
import collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world_scan as ws

pa, pb = sys.argv[1], sys.argv[2]
A = {tuple(p) for p in json.load(open(pa))}
B = {tuple(p) for p in json.load(open(pb))}
gone = sorted(A - B)
new = sorted(B - A)
print("A bombs: %d, B bombs: %d" % (len(A), len(B)))
print("исчезли между A и B: %d (упали или distance починен randomTick-ремонтом)" % len(gone))
print("появились (новые сохранённые чанки): %d" % len(new))

# классификация gone по состоянию мира B: air = опала; leaves d<=6 = починена
def block_at(p):
    x, y, z = p
    rx, rz = x >> 9, z >> 9
    f = os.path.join(ws.WORLD, "region", "r.%d.%d.mca" % (rx, rz))
    if not os.path.exists(f):
        return "?nofile"
    key = ((x >> 4) & 31, (z >> 4) & 31)
    chunks = load_cache.get((rx, rz))
    if chunks is None:
        chunks = ws.load_region(f)
        load_cache[(rx, rz)] = chunks
    nbt = chunks.get(key)
    if not nbt:
        return "?nochunk"
    for sec in (nbt.get("sections") or []):
        if sec.get("Y", 0) != (y >> 4):
            continue
        ent = ws.palette_entry(sec, x & 15, y & 15, z & 15)
        if not ent:
            return "?nosec"
        n, props = ent
        d = str((props or {}).get("distance", "?"))
        return "%s:d%s" % (n.split(":")[-1], d)
    return "?air/below"


load_cache = {}
stats = collections.Counter()
for p in gone:
    stats[block_at(p)] += 1
print("судьба исчезнувших:", dict(stats.most_common(8)))
for p in gone[:6]:
    print("  gone", p, "->", block_at(p))
