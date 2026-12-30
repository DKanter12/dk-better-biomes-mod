#!/usr/bin/env python3
"""Волна 9 (§6): проверка 1:1 Java-holder'ы <-> JSON (CF/PF).

Сверяет значения в data/betterbiomes/worldgen/*.json с ожидаемой таблицей (которая
обязана совпадать с holder'ами ModConfiguredFeatures/ModPlacedFeatures) и дополнительно
ищет соответствующие литералы в исходниках Java. Выход: список OK/FAIL, код возврата 1
при любом провале.
"""
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CF_DIR = os.path.join(BASE, "src", "main", "resources", "data", "betterbiomes",
                      "worldgen", "configured_feature")
PF_DIR = os.path.join(BASE, "src", "main", "resources", "data", "betterbiomes",
                      "worldgen", "placed_feature")
JAVA = os.path.join(BASE, "src", "main", "java", "com", "dk", "betterbiomes", "worldgen")

fails = []


def load(dirpath, name):
    with open(os.path.join(dirpath, name + ".json"), encoding="utf-8") as f:
        return json.load(f)


def check(label, cond, detail=""):
    if cond:
        print("  [OK]   %s %s" % (label, detail))
    else:
        print("  [FAIL] %s %s" % (label, detail))
        fails.append(label)


# ------------------------------------------------------------------ CF
# name -> (tries, xz, y, state Name | None для grass_block_patch)
CF_RANDOM_PATCH = {
    "patch_tall_grass_variants": (40, 7, 1, None),
    "patch_berry_bush_zones": (8, 3, 1, "betterbiomes:plains_berry_bush"),
    "patch_buttercup": (6, 8, 1, "betterbiomes:buttercup"),
    "patch_pebbles": (8, 6, 1, "betterbiomes:pebbles"),
    "patch_trampled_grass": (12, 5, 1, "betterbiomes:trampled_grass"),
    "patch_poppy": (3, 2, 1, "minecraft:poppy"),
    "patch_cornflower": (3, 2, 1, "minecraft:cornflower"),
    "patch_dandelion": (3, 2, 1, "minecraft:dandelion"),
    "patch_oxeye": (3, 2, 1, "minecraft:oxeye_daisy"),
    "patch_allium": (3, 2, 1, "minecraft:allium"),
    "patch_plains_bush": (6, 3, 1, "betterbiomes:plains_bush"),
}
# name -> (radius, chance)
CF_GRASS_PATCH = {
    "patch_trampled_dirt": (2, 0.6),
    "patch_flowering_dirt": (2, 0.5),
}

print("== CF JSON ==")
for name, (tries, xz, y, state) in CF_RANDOM_PATCH.items():
    j = load(CF_DIR, name)
    c = j.get("config", {})
    ok = j.get("type") == "minecraft:random_patch" and c.get("tries") == tries \
        and c.get("xz_spread") == xz and c.get("y_spread") == y
    if state:
        st = c.get("feature", {}).get("feature", {}).get("config", {}) \
              .get("to_place", {}).get("state", {})
        ok = ok and st.get("Name") == state
    check("CF " + name, ok, "tries=%s xz=%s y=%s state=%s" % (tries, xz, y, state))
for name, (radius, chance) in CF_GRASS_PATCH.items():
    j = load(CF_DIR, name)
    c = j.get("config", {})
    ok = j.get("type") == "betterbiomes:grass_block_patch" \
        and c.get("radius") == radius and abs(c.get("chance", -1) - chance) < 1e-9
    check("CF " + name, ok, "radius=%s chance=%s" % (radius, chance))

# ------------------------------------------------------------------ PF
# name -> список шагов placement: (rarity|None, count|None, heightmap)
PF = {
    "patch_berry_bush_zones_plains": (5, 2, "WORLD_SURFACE_WG"),
    "patch_berry_bush_zones_forest": (6, 3, "WORLD_SURFACE_WG"),
    "patch_improved_tall_grass_plains": (3, 1, "WORLD_SURFACE_WG"),
    "patch_improved_tall_grass_forest": (None, 6, "WORLD_SURFACE_WG"),
    "patch_trampled_dirt_plains": (None, 2, "MOTION_BLOCKING"),
    "patch_trampled_dirt_forest": (None, 1, "MOTION_BLOCKING"),
    "patch_flowering_dirt_plains": (None, 1, "MOTION_BLOCKING"),
    "patch_flowering_dirt_forest": (2, 1, "MOTION_BLOCKING"),
    "patch_oak_leaf_litter_plains": (None, 4, "MOTION_BLOCKING_NO_LEAVES"),
    "patch_oak_leaf_litter_forest": (None, 8, "MOTION_BLOCKING_NO_LEAVES"),
    "patch_pebbles_plains": (2, 1, "WORLD_SURFACE_WG"),
    "patch_pebbles_forest": (2, 1, "WORLD_SURFACE_WG"),
    "patch_poppy_plains": (2, 1, "WORLD_SURFACE_WG"),
    "patch_cornflower_plains": (2, 1, "WORLD_SURFACE_WG"),
    "patch_dandelion_plains": (2, 1, "WORLD_SURFACE_WG"),
    "patch_oxeye_plains": (2, 1, "WORLD_SURFACE_WG"),
    "patch_poppy_forest": (2, 1, "WORLD_SURFACE_WG"),
    "patch_cornflower_forest": (2, 1, "WORLD_SURFACE_WG"),
    "patch_dandelion_forest": (2, 1, "WORLD_SURFACE_WG"),
    "patch_oxeye_forest": (2, 1, "WORLD_SURFACE_WG"),
    "patch_allium_forest": (None, 1, "WORLD_SURFACE_WG"),
    "patch_plains_bush_plains": (4, 2, "WORLD_SURFACE_WG"),
    "patch_plains_bush_forest": (5, 2, "WORLD_SURFACE_WG"),
}

print("== PF JSON ==")
for name, (rarity, cnt, hm) in PF.items():
    j = load(PF_DIR, name)
    steps = j.get("placement", [])
    types = [s.get("type") for s in steps]
    got_rarity = next((s["chance"] for s in steps
                       if s.get("type") == "minecraft:rarity_filter"), None)
    got_count = next((s["count"] for s in steps
                      if s.get("type") == "minecraft:count"), None)
    got_hm = next((s["heightmap"] for s in steps
                   if s.get("type") == "minecraft:heightmap"), None)
    ok = got_rarity == rarity and got_count == cnt and got_hm == hm \
        and "minecraft:in_square" in types and "minecraft:biome" in types
    check("PF " + name, ok, "rarity=%s count=%s heightmap=%s" % (rarity, cnt, hm))

# тюльпаны/равнинный allium — отсутствуют совсем (PF + CF ключи не создавались)
print("== absence checks ==")
for name in ("patch_tulips_plains", "patch_allium_plains"):
    check("нет PF " + name, not os.path.exists(os.path.join(PF_DIR, name + ".json")))
check("нет CF patch_tulips", not os.path.exists(os.path.join(CF_DIR, "patch_tulips.json")))

# ------------------------------------------------------------------ Java
print("== Java literals ==")
cf_src = open(os.path.join(JAVA, "ModConfiguredFeatures.java"), encoding="utf-8").read()
pf_src = open(os.path.join(JAVA, "ModPlacedFeatures.java"), encoding="utf-8").read()
bm_src = open(os.path.join(JAVA, "ModBiomeModifications.java"), encoding="utf-8").read()

JAVA_CF = [
    r"RandomPatchConfiguration\(40, 7, 1",                      # tall grass tries 40
    r"grassPatch\(ModBlocks\.TRAMPLED_DIRT, 2, 0\.6F\)",
    r"grassPatch\(ModBlocks\.FLOWERING_DIRT, 2, 0\.5F\)",
    r"PLAINS_BERRY_BUSH\.defaultBlockState\(\), 8, 3, 1\)",
    r"Blocks\.POPPY\.defaultBlockState\(\), 3, 2, 1\)",
    r"Blocks\.CORNFLOWER\.defaultBlockState\(\), 3, 2, 1\)",
    r"Blocks\.DANDELION\.defaultBlockState\(\), 3, 2, 1\)",
    r"Blocks\.OXEYE_DAISY\.defaultBlockState\(\), 3, 2, 1\)",
    r"Blocks\.ALLIUM\.defaultBlockState\(\), 3, 2, 1\)",
    r"PLAINS_BUSH\.defaultBlockState\(\), 6, 3, 1\)",
    r'configuredKey\("patch_poppy"\)', r'configuredKey\("patch_cornflower"\)',
    r'configuredKey\("patch_dandelion"\)', r'configuredKey\("patch_oxeye"\)',
    r'configuredKey\("patch_allium"\)', r'configuredKey\("patch_plains_bush"\)',
]
JAVA_PF = [
    r"PATCH_TRAMPLED_DIRT, groundPatchPlacement\(2\)",
    r"PATCH_TRAMPLED_DIRT, groundPatchPlacement\(1\)",
    r"PATCH_FLOWERING_DIRT, groundPatchPlacement\(1\)",
    r"PATCH_FLOWERING_DIRT, rareGroundPatchPlacement\(2, 1\)",
    r"PATCH_BERRY_BUSH_ZONES, rarePatchPlacement\(5, 2\)",
    r"PATCH_BERRY_BUSH_ZONES, rarePatchPlacement\(6, 3\)",
    r"leafLitterPlacement\(4\)", r"leafLitterPlacement\(8\)",
    r"PATCH_PEBBLES, rarePatchPlacement\(2, 1\)",
    r"PATCH_TALL_GRASS_VARIANTS,\s*\n\s*VegetationPlacements\.worldSurfaceSquaredWithCount\(6\)",
    r"PATCH_POPPY, rarePatchPlacement\(2, 1\)",
    r"PATCH_CORNFLOWER, rarePatchPlacement\(2, 1\)",
    r"PATCH_DANDELION, rarePatchPlacement\(2, 1\)",
    r"PATCH_OXEYE, rarePatchPlacement\(2, 1\)",
    r"PATCH_ALLIUM,\s*\n\s*VegetationPlacements\.worldSurfaceSquaredWithCount\(1\)",
    r"PATCH_PLAINS_BUSH, rarePatchPlacement\(4, 2\)",
    r"PATCH_PLAINS_BUSH, rarePatchPlacement\(5, 2\)",
]
for pat in JAVA_CF:
    check("Java CF ~ /%s/" % pat[:52], re.search(pat, cf_src, re.S) is not None)
for pat in JAVA_PF:
    check("Java PF ~ /%s/" % pat[:52], re.search(pat, pf_src, re.S) is not None)

# каждая flower PF-ключ добавлена в нужный биом
BIOME_WIRING = [
    ("Biomes.PLAINS", ["PATCH_POPPY_PLAINS_KEY", "PATCH_CORNFLOWER_PLAINS_KEY",
                       "PATCH_DANDELION_PLAINS_KEY", "PATCH_OXEYE_PLAINS_KEY",
                       "PATCH_PLAINS_BUSH_PLAINS_KEY"]),
    ("Biomes.FOREST", ["PATCH_POPPY_FOREST_KEY", "PATCH_CORNFLOWER_FOREST_KEY",
                       "PATCH_DANDELION_FOREST_KEY", "PATCH_OXEYE_FOREST_KEY",
                       "PATCH_ALLIUM_FOREST_KEY", "PATCH_PLAINS_BUSH_FOREST_KEY"]),
]
for biome, keys in BIOME_WIRING:
    for k in keys:
        check("wiring %s -> %s" % (biome, k),
              re.search(r"add\(%s, ModPlacedFeatures\.%s\)" % (biome, k), bm_src) is not None)
for k in ("PATCH_TULIPS", "PATCH_ALLIUM_PLAINS"):
    check("wiring отсутствует " + k, k not in bm_src)

print()
if fails:
    print("ИТОГ: %d провалов: %s" % (len(fails), fails))
    sys.exit(1)
print("ИТОГ: ALL OK — Java и JSON 1:1")
