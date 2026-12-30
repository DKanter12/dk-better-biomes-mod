#!/usr/bin/env python3
"""Волна 7: правки существующих CF/PF JSON (tries/counts вдвое) — синхронно с Java."""
import io
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CF = os.path.join(BASE, "src", "main", "resources", "data", "betterbiomes", "worldgen", "configured_feature")
PF = os.path.join(BASE, "src", "main", "resources", "data", "betterbiomes", "worldgen", "placed_feature")

EDITS = [
    # CF: tries цветочных куртин вдвое
    (CF, "patch_poppy.json", '"tries": 3', '"tries": 2'),
    (CF, "patch_cornflower.json", '"tries": 3', '"tries": 2'),
    (CF, "patch_dandelion.json", '"tries": 3', '"tries": 2'),
    (CF, "patch_oxeye.json", '"tries": 3', '"tries": 2'),
    (CF, "patch_allium.json", '"tries": 3', '"tries": 2'),
    (CF, "patch_tulips.json", '"tries": 3', '"tries": 2'),
    (CF, "patch_shrubs_flowers.json", '"tries": 4', '"tries": 2'),
    (CF, "patch_lupines.json", '"tries": 10', '"tries": 5'),
    (CF, "patch_flower_carpets.json", '"tries": 8', '"tries": 4'),
    (CF, "patch_wheat_sheaves.json", '"tries": 7', '"tries": 4'),
    # PF: counts люпинов и ковров
    (PF, "patch_lupines.json", '"count": 5', '"count": 3'),
    (PF, "patch_flower_carpets.json", '"count": 2', '"count": 1'),
    (PF, "patch_flower_carpets_forest.json", '"count": 3', '"count": 2'),
]

for d, f, old, new in EDITS:
    p = os.path.join(d, f)
    s = io.open(p, encoding="utf-8").read()
    assert s.count(old) == 1, (f, old, s.count(old))
    io.open(p, "w", encoding="utf-8", newline="").write(s.replace(old, new))
    print("ok", f, old, "->", new)
print("done")
