#!/usr/bin/env python3
"""Быстрая проверка поверхностных блоков по снапшоту мира: гравий/камень/снегу
в горных биомах (до/после). Запуск: python tools/terrain_build/surface_census.py <world_dir>
"""
import collections
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(BASE, "tools"))
sys.path.insert(0, os.path.join(BASE, "tools", "terrain_build"))
import world_scan as ws  # noqa: E402
from terrain_profile import scan_world, MOUNTAIN_BIOMES  # noqa: E402

OPEN = ("minecraft:windswept_hills", "minecraft:windswept_gravelly_hills",
        "minecraft:stony_peaks", "minecraft:jagged_peaks")

world = sys.argv[1]
top, bio, chunks = scan_world(world)
c = collections.Counter()
for (wx, wz), (nm, ty) in top.items():
    if not (-512 <= wx <= 511 and -512 <= wz <= 511):
        continue
    b = bio.get((wx, wz))
    if b in MOUNTAIN_BIOMES:
        c[(b.split(":")[-1], nm.split(":")[-1], 68 <= ty <= 120 or ty > 120)] += 1
tot = collections.Counter()
for (b, nm, hi), n in c.items():
    tot[(b, nm)] += n
print("top-block census in mountain biomes (world=%s):" % os.path.basename(world))
for (b, nm), n in tot.most_common(24):
    print("   %-26s %-16s %6d" % (b, nm, n))
gr_open = sum(n for (b, nm), n in tot.items() if b in [o.split(":")[-1] for o in OPEN] and nm == "gravel")
st_open = sum(n for (b, nm), n in tot.items() if b in [o.split(":")[-1] for o in OPEN] and nm == "stone")
sn_all = sum(n for (b, nm), n in tot.items() if nm in ("snow_block", "powder_snow"))
pi_all = sum(n for (b, nm), n in tot.items() if nm == "packed_ice")
print("gravel tops (open-scree biomes): %d   stone tops (open biomes): %d" % (gr_open, st_open))
print("snow_block/powder tops (all mountain): %d   packed_ice tops: %d" % (sn_all, pi_all))
