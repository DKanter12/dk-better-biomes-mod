#!/usr/bin/env python3
"""Волна 7: новые CF/PF JSON — зеркала in-code holders из ModConfiguredFeatures/ModPlacedFeatures.

Формат идентичен существующим файлам (json indent=2, LF): random_patch + simple_block
с inline-фильтром «воздух + не на листве/бревне», PF = count/in_square/WORLD_SURFACE_WG/biome.
"""
import io
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CF = os.path.join(BASE, "src", "main", "resources", "data", "betterbiomes", "worldgen", "configured_feature")
PF = os.path.join(BASE, "src", "main", "resources", "data", "betterbiomes", "worldgen", "placed_feature")

FILTER = {
    "type": "minecraft:block_predicate_filter",
    "predicate": {
        "type": "minecraft:all_of",
        "predicates": [
            {"type": "minecraft:matching_blocks", "blocks": "minecraft:air"},
            {"type": "minecraft:not", "predicate": {
                "type": "minecraft:matching_block_tag",
                "tag": "minecraft:leaves", "offset": [0, -1, 0]}},
            {"type": "minecraft:not", "predicate": {
                "type": "minecraft:matching_block_tag",
                "tag": "minecraft:logs", "offset": [0, -1, 0]}},
        ],
    },
}


def cf_simple_patch(name, block, tries, xz):
    doc = {
        "type": "minecraft:random_patch",
        "config": {
            "feature": {
                "feature": {
                    "type": "minecraft:simple_block",
                    "config": {
                        "to_place": {
                            "type": "minecraft:simple_state_provider",
                            "state": {"Name": block},
                        }
                    },
                },
                "placement": [FILTER],
            },
            "tries": tries,
            "xz_spread": xz,
            "y_spread": 1,
        },
    }
    write(os.path.join(CF, name + ".json"), doc)


def pf_count(name, cf, count):
    doc = {
        "feature": "betterbiomes:" + cf,
        "placement": [
            {"type": "minecraft:count", "count": count},
            {"type": "minecraft:in_square"},
            {"type": "minecraft:heightmap", "heightmap": "WORLD_SURFACE_WG"},
            {"type": "minecraft:biome"},
        ],
    }
    write(os.path.join(PF, name + ".json"), doc)


def write(path, doc):
    assert not os.path.exists(path), path
    io.open(path, "w", encoding="utf-8", newline="\n").write(
        json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    print("created", os.path.relpath(path, BASE))


# --- CF (зеркала ModConfiguredFeatures) ---
cf_simple_patch("patch_leafy_shrub", "betterbiomes:leafy_shrub", 8, 4)
cf_simple_patch("patch_wild_shrub", "betterbiomes:wild_shrub", 8, 4)
cf_simple_patch("patch_fern", "minecraft:fern", 16, 6)
cf_simple_patch("patch_azalea", "minecraft:azalea", 6, 4)

# --- PF (зеркала ModPlacedFeatures) ---
pf_count("patch_leafy_shrub_plains", "patch_leafy_shrub", 2)
pf_count("patch_leafy_shrub_forest", "patch_leafy_shrub", 4)
pf_count("patch_wild_shrub_plains", "patch_wild_shrub", 1)
pf_count("patch_wild_shrub_forest", "patch_wild_shrub", 3)
pf_count("patch_fern_forest", "patch_fern", 3)
pf_count("patch_azalea_forest", "patch_azalea", 1)
# Кувшинки на «озёрах» (внутренние водоёмы равнин/леса): placement — копия
# существующего patch_lily_pads (count/in_square/WORLD_SURFACE_WG/biome), count 1.
pf_count("patch_lily_pads_plains", "patch_lily_pads", 1)
pf_count("patch_lily_pads_forest", "patch_lily_pads", 1)
print("done")
