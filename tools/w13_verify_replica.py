#!/usr/bin/env python3
"""Сан-чек реплики климат-листа: симметрия weirdness-срезов, ключевые точки,
состав биомов по срезам. Запуск: python tools/w13_verify_replica.py
"""
import collections
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(BASE, "tools", "w13_vanilla", "replica_dimension.json")
doc = json.load(open(p, encoding="utf-8"))
entries = doc["generator"]["biome_source"]["biomes"]
print("entries:", len(entries))


def as_span(v):
    return (v, v) if not isinstance(v, list) else (v[0], v[1])


# 1) симметрия: для каждой точки с w=(a,b) должна быть точка с w=(-b,-a) того же биома
byw = collections.Counter()
for e in entries:
    w = as_span(e["parameters"]["weirdness"])
    byw[(e["biome"], w)] += 1
asym = 0
for (b, w), n in byw.items():
    if w[0] == -1.0 and w[1] == 1.0:
        continue
    mirror = (-w[1], -w[0])
    if (b, mirror) not in byw and b not in (
            # асимметричные по построению: jagged/frozen peaks (знак w), варианты
            # middle/plateau биомов (w>0 → variant), windswept_savanna, реки
            "jagged_peaks", "frozen_peaks"):
        asym += 1
        if asym < 15:
            print("  asym:", b, w)
print("asym (кроме peaks/вариантов):", asym)

# 2) ключевые входы
def find(biome, **kw):
    out = []
    for e in entries:
        if e["biome"] != "minecraft:" + biome:
            continue
        ok = True
        for k, v in kw.items():
            if as_span(e["parameters"][k]) != v:
                ok = False
                break
        if ok:
            out.append(e)
    return out

print("mushroom c=(-1.2,-1.05):", len(find("mushroom_fields", continentalness=(-1.2, -1.05))))
print("deep_dark d=(1.1,1.1):", len(find("deep_dark", depth=(1.1, 1.1))))
print("dripstone d=(0.2,0.9):", len(find("dripstone_caves", depth=(0.2, 0.9))))
print("lush_caves h=(0.7,1.0):", len(find("lush_caves", humidity=(0.7, 1.0))))
# peaks+ срез frozen_peaks E0 c=(-0.19,1): 5 humidities × 2 depths × 3 temp-колонки? (T0..T2)
fp = [e for e in entries if e["biome"] == "minecraft:frozen_peaks"
      and as_span(e["parameters"]["weirdness"]) == (0.56666666, 0.7666667)
      and as_span(e["parameters"]["erosion"]) == (-1.0, -0.78)]
print("frozen_peaks peaks+ E0 (все c):", len(fp), "ожидалось 30 (3t×5h×2c? нет: 3t×5h×1c×2d=30)")
sp = [e for e in entries if e["biome"] == "minecraft:stony_peaks"
      and as_span(e["parameters"]["weirdness"]) == (0.56666666, 0.7666667)
      and as_span(e["parameters"]["erosion"]) == (-1.0, -0.78)]
print("stony_peaks peaks+ E0:", len(sp), "(ожидалось 10: 5h×2d)")
md = [e for e in entries if e["biome"] == "minecraft:meadow"
      and as_span(e["parameters"]["erosion"]) == (-0.375, -0.2225)]
print("meadow E2 всего:", len(md))
# 3) состав peaks+ E0 по температурам
comp = collections.Counter()
for e in entries:
    pr = e["parameters"]
    if as_span(pr["weirdness"]) == (0.56666666, 0.7666667) and as_span(pr["erosion"]) == (-1.0, -0.78) \
       and as_span(pr["depth"]) == (0.0, 0.0):
        comp[(e["biome"], tuple(as_span(pr["temperature"])))] += 1
for k in sorted(comp):
    print("  peaks+E0:", k, comp[k])
