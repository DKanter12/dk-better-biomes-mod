#!/usr/bin/env python3
"""Волна 9, итерация корректировки по коридорам world_scan (ОДНА итерация counts/tries):
- цветочные CF: tries 5 -> 3 (суммарно было ~114/6400 при коридоре 40-90);
- PF patch_berry_bush_zones_forest: count 2 -> 3 (было ~13.6/6400 при коридоре 15-35).
"""
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WG = os.path.join(BASE, "src", "main", "resources", "data", "betterbiomes", "worldgen")

for n in ("patch_poppy", "patch_cornflower", "patch_dandelion", "patch_oxeye", "patch_allium"):
    p = os.path.join(WG, "configured_feature", n + ".json")
    s = open(p, encoding="utf-8", newline="").read()
    assert '"tries": 5,' in s, n
    s = s.replace('"tries": 5,', '"tries": 3,', 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("tries 5->3:", n)

p = os.path.join(WG, "placed_feature", "patch_berry_bush_zones_forest.json")
s = open(p, encoding="utf-8", newline="").read()
assert '"count": 2' in s
s = s.replace('"count": 2', '"count": 3', 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("berry forest count 2->3")
