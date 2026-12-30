#!/usr/bin/env python3
"""Волна 7, итерация 2: tries одновидовых цветов 2→1 (цветы ≈70/6400)."""
import io
import os

CF = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                  "src", "main", "resources", "data", "betterbiomes", "worldgen", "configured_feature")

for f in ("patch_poppy.json", "patch_cornflower.json", "patch_dandelion.json",
          "patch_oxeye.json", "patch_allium.json"):
    p = os.path.join(CF, f)
    s = io.open(p, encoding="utf-8").read()
    assert s.count('"tries": 2') == 1, (f, s.count('"tries": 2'))
    io.open(p, "w", encoding="utf-8", newline="").write(s.replace('"tries": 2', '"tries": 1'))
    print("ok", f, '"tries": 2 -> 1')
print("done")
