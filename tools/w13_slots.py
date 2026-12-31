#!/usr/bin/env python3
"""Слот-аудит: какие climate-точки (w/e/c) остались у выбранных биомов в dimension-JSON.
Запуск: python tools/w13_slots.py [biome1 biome2 ...]
"""
import collections
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(BASE, "src", "main", "resources", "data", "minecraft",
                 "dimension", "overworld.json")


def sp(v):
    return (v, v) if not isinstance(v, list) else (v[0], v[1])


doc = json.load(open(P, encoding="utf-8"))
entries = doc["generator"]["biome_source"]["biomes"]
want = sys.argv[1:] or ["minecraft:frozen_peaks", "minecraft:jagged_peaks",
                        "betterbiomes:rocky_mountains", "betterbiomes:snowy_mountains",
                        "minecraft:snowy_slopes", "minecraft:meadow"]
agg = collections.Counter()
for e in entries:
    if e["biome"] not in want:
        continue
    pr = e["parameters"]
    if sp(pr["depth"]) != (0.0, 0.0):
        continue
    key = (e["biome"], "t=%s" % (sp(pr["temperature"]),), "h=%s" % (sp(pr["humidity"]),),
           "c=%s" % (sp(pr["continentalness"]),), "e=%s" % (sp(pr["erosion"]),),
           "w=%s" % (sp(pr["weirdness"]),), "off=%.2f" % e["parameters"]["offset"])
    agg[key] += 1
for k in sorted(agg):
    print(" ".join(k[1:]), "->", k[0], "x%d" % agg[k])
