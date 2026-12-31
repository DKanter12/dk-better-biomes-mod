#!/usr/bin/env python3
"""TIE-аудит climate-листа: ищет ВАНИЛЬНЫЕ точки с offset=0, у которых бокс
(temperature,humidity,continentalness,erosion,weirdness при совпадающем depth)
пересекается с коробкой НАШЕЙ точки по ВНУТРЕННОСТИ (не только по границе).

Внутреннее пересечение при равных offset (0) = ничья fitness -> порядок RTree
решает исход = недетерминированное вытеснение. Такие пары недопустимы.

Запуск: python tools/w13_tie_audit.py [dimension.json]
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    BASE, "src", "main", "resources", "data", "minecraft", "dimension", "overworld.json")

AXES = ("temperature", "humidity", "continentalness", "erosion", "weirdness")


def sp(v):
    return (v, v) if not isinstance(v, list) else (v[0], v[1])


def interior_overlap(a, b, tol=1e-9):
    lo = max(a[0], b[0])
    hi = min(a[1], b[1])
    return hi - lo > tol


doc = json.load(open(P, encoding="utf-8"))
entries = doc["generator"]["biome_source"]["biomes"]
ours = [e for e in entries if e["biome"].startswith("betterbiomes:")]
van0 = [e for e in entries
        if not e["biome"].startswith("betterbiomes:") and e["parameters"]["offset"] == 0.0]
print("ours:", len(ours), " vanilla offset=0:", len(van0))

bad = 0
for o in ours:
    op = o["parameters"]
    od = sp(op["depth"])
    for v in van0:
        vp = v["parameters"]
        if sp(vp["depth"]) != od:
            continue
        if all(interior_overlap(sp(op[a]), sp(vp[a])) for a in AXES):
            bad += 1
            if bad <= 30:
                print("TIE:", o["biome"], "<->", v["biome"])
                for a in AXES:
                    print("   %-16s our=%-24s van=%s" % (a, sp(op[a]), sp(vp[a])))
print("tie-hazards:", bad)
