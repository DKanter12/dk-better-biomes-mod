#!/usr/bin/env python3
"""Волна 9 (§6): генерация новых CF/PF JSON — цветы маленькими редкими куртинами
(poppy/cornflower/dandelion/oxeye + лесной allium) и куст без ягод patch_plains_bush.

Формат байт-в-байт как у существующих файлов репозитория (json.dump indent=2, LF):
CF random_patch — по образцу configured_feature/patch_berry_bush_zones.json,
PF — по образцу placed_feature/patch_berry_bush_zones_plains.json.
Java-holder'ы (ModConfiguredFeatures/ModPlacedFeatures) обязаны быть 1:1 с этими JSON.
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CF_DIR = os.path.join(BASE, "src", "main", "resources", "data", "betterbiomes",
                      "worldgen", "configured_feature")
PF_DIR = os.path.join(BASE, "src", "main", "resources", "data", "betterbiomes",
                      "worldgen", "placed_feature")

# inline-фильтр «воздух + не на листве/бревне» — как ONLY_IN_AIR_ON_GROUND в Java
PREDICATE = {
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


def simple_patch_cf(block_name, tries, xz, y):
    return {
        "type": "minecraft:random_patch",
        "config": {
            "tries": tries,
            "xz_spread": xz,
            "y_spread": y,
            "feature": {
                "feature": {
                    "type": "minecraft:simple_block",
                    "config": {
                        "to_place": {
                            "type": "minecraft:simple_state_provider",
                            "state": {"Name": block_name},
                        }
                    },
                },
                "placement": [PREDICATE],
            },
        },
    }


def rarity(chance):
    return {"type": "minecraft:rarity_filter", "chance": chance}


def count(n):
    return {"type": "minecraft:count", "count": n}


TAIL = [
    {"type": "minecraft:in_square"},
    {"type": "minecraft:heightmap", "heightmap": "WORLD_SURFACE_WG"},
    {"type": "minecraft:biome"},
]


def pf(cf_id, placement):
    return {"feature": "betterbiomes:" + cf_id, "placement": placement}


def write(dirpath, name, obj):
    path = os.path.join(dirpath, name + ".json")
    # существующие worldgen-JSON в репозитории: CRLF + финальный перевод строки
    with open(path, "w", encoding="utf-8", newline="\r\n") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote", os.path.relpath(path, BASE))


def main():
    # --- CF: цветы (tries 5, xz 2, y 1) и куст без ягод (tries 6, xz 3, y 1) ---
    flowers = {
        "patch_poppy": "minecraft:poppy",
        "patch_cornflower": "minecraft:cornflower",
        "patch_dandelion": "minecraft:dandelion",
        "patch_oxeye": "minecraft:oxeye_daisy",
        "patch_allium": "minecraft:allium",
    }
    for cf_id, block in flowers.items():
        write(CF_DIR, cf_id, simple_patch_cf(block, 5, 2, 1))
    write(CF_DIR, "patch_plains_bush",
          simple_patch_cf("betterbiomes:plains_bush", 6, 3, 1))

    # --- PF: plains — rarity 2 + count 1 на ВСЕ flower-PF; tulips/allium — НЕТ ---
    for cf_id in ("patch_poppy", "patch_cornflower", "patch_dandelion", "patch_oxeye"):
        write(PF_DIR, cf_id + "_plains", pf(cf_id, [rarity(2), count(1)] + TAIL))
    # --- PF: forest — rarity 2 + count 1; allium count 1 БЕЗ rarity ---
    for cf_id in ("patch_poppy", "patch_cornflower", "patch_dandelion", "patch_oxeye"):
        write(PF_DIR, cf_id + "_forest", pf(cf_id, [rarity(2), count(1)] + TAIL))
    write(PF_DIR, "patch_allium_forest", pf("patch_allium", [count(1)] + TAIL))
    # --- PF: куст без ягод — plains rarity 4 + count 2, forest rarity 5 + count 2 ---
    write(PF_DIR, "patch_plains_bush_plains",
          pf("patch_plains_bush", [rarity(4), count(2)] + TAIL))
    write(PF_DIR, "patch_plains_bush_forest",
          pf("patch_plains_bush", [rarity(5), count(2)] + TAIL))


if __name__ == "__main__":
    main()
