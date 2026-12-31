#!/usr/bin/env python3
"""Волна 13: оверрайды тегов биомов (is_mountain + is_overworld) = ваниль + наши 4.

is_mountain используют: mineshaft, pillager_outpost, ruined_portal_mountain.
is_overworld использует: stronghold (и spawn-логика оверворлда).

Запуск: python tools/w13_tags.py
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAN = os.path.join(BASE, "tools", "w13_vanilla", "jar", "data", "minecraft",
                   "tags", "worldgen", "biome")
OUT = os.path.join(BASE, "src", "main", "resources", "data", "minecraft",
                   "tags", "worldgen", "biome")
OURS = ["betterbiomes:green_mountains", "betterbiomes:rocky_mountains",
        "betterbiomes:snowy_mountains", "betterbiomes:volcanic_mountains"]

for tag in ("is_mountain", "is_overworld"):
    src = os.path.join(VAN, tag + ".json")
    with open(src, encoding="utf-8") as f:
        doc = json.load(f)
    values = list(doc["values"])
    for k in OURS:
        if k not in values:
            values.append(k)
    out = {"replace": False, "values": values}
    dst = os.path.join(OUT, tag + ".json")
    os.makedirs(OUT, exist_ok=True)
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    print(tag, "->", len(values), "values ->", dst)
