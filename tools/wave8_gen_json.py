#!/usr/bin/env python3
"""Волна 8: генерация JSON-ресурсов (CF/PF/blockstates/models/loot/tags-правки не здесь).

- удаляет CF/PF JSON удалённых из генерации фич (старая декорация);
- пишет новые CF/PF JSON 1:1 с Java-holder'ами ModConfiguredFeatures/ModPlacedFeatures;
- пишет blockstates/models/loot_tables новых блоков.

Текстуры — в gen_wave8_textures.py. Теги/lang правятся вручную (edit).
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(BASE, "src", "main", "resources")
CF_DIR = os.path.join(RES, "data", "betterbiomes", "worldgen", "configured_feature")
PF_DIR = os.path.join(RES, "data", "betterbiomes", "worldgen", "placed_feature")
BS_DIR = os.path.join(RES, "assets", "betterbiomes", "blockstates")
MB_DIR = os.path.join(RES, "assets", "betterbiomes", "models", "block")
MI_DIR = os.path.join(RES, "assets", "betterbiomes", "models", "item")
LT_DIR = os.path.join(RES, "data", "betterbiomes", "loot_tables", "blocks")

# ------------------------------------------------------------------ удаление
CF_REMOVE = [
    "grass_patch_lush", "grass_patch_dry", "grass_patch_mossy",
    "fallen_oak_log", "log_debris", "stump_oak",
    "patch_lupines", "patch_flower_carpets", "patch_wheat_sheaves",
    "patch_oak_roots", "patch_poppy", "patch_cornflower", "patch_dandelion",
    "patch_oxeye", "patch_allium", "patch_tulips", "patch_shrubs_flowers",
    "patch_leafy_shrub", "patch_wild_shrub", "patch_fern", "patch_azalea",
    "bush_oak", "patch_river_reeds", "patch_lily_pads",
]
PF_REMOVE = [
    "bush_oak_forest", "bush_oak_plains",
    "fallen_logs_forest", "fallen_logs_plains",
    "grass_patch_dry", "grass_patch_lush", "grass_patch_mossy",
    "logs_debris_forest", "logs_debris_plains",
    "patch_allium_forest", "patch_allium_plains",
    "patch_azalea_forest",
    "patch_cornflower_forest", "patch_cornflower_plains",
    "patch_dandelion_forest", "patch_dandelion_plains",
    "patch_fern_forest",
    "patch_flower_carpets", "patch_flower_carpets_forest",
    "patch_leafy_shrub_forest", "patch_leafy_shrub_plains",
    "patch_lily_pads", "patch_lily_pads_forest", "patch_lily_pads_plains",
    "patch_lupines",
    "patch_oak_roots",
    "patch_oxeye_forest", "patch_oxeye_plains",
    "patch_poppy_forest", "patch_poppy_plains",
    "patch_river_reeds",
    "patch_shrubs_flowers_forest",
    "patch_tall_grass_forest", "patch_tall_grass_plains",
    "patch_tulips_plains",
    "patch_wheat_sheaves",
    "patch_wild_shrub_forest", "patch_wild_shrub_plains",
    "stump_forest", "stump_plains",
]


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("wrote", os.path.relpath(path, BASE))


# ------------------------------------------------------------------ helpers
def count(n):
    return {"type": "minecraft:count", "count": n}


def rarity(n):
    return {"type": "minecraft:rarity_filter", "chance": n}


IN_SQUARE = {"type": "minecraft:in_square"}
BIOME = {"type": "minecraft:biome"}


def heightmap(t):
    return {"type": "minecraft:heightmap", "heightmap": t}


def pf(feature, placement):
    return {"feature": "betterbiomes:" + feature, "placement": placement}


def ground_patch_pf(feature, n):
    """count, in_square, MOTION_BLOCKING, biome — как у старых grass_patch_*."""
    return pf(feature, [count(n), IN_SQUARE, heightmap("MOTION_BLOCKING"), BIOME])


def ws_pf(feature, n):
    """VegetationPlacements.worldSurfaceSquaredWithCount(n)."""
    return pf(feature, [count(n), IN_SQUARE, heightmap("WORLD_SURFACE_WG"), BIOME])


def rare_ws_pf(feature, r, n):
    """rarity_filter(r) + count(n) + in_square + WORLD_SURFACE_WG + biome."""
    return pf(feature, [rarity(r), count(n), IN_SQUARE, heightmap("WORLD_SURFACE_WG"), BIOME])


def litter_pf(n):
    return pf("patch_oak_leaf_litter",
              [count(n), IN_SQUARE, heightmap("MOTION_BLOCKING_NO_LEAVES"), BIOME])


# inline-фильтр «воздух + не на листве/бревне» — байт-в-байт как в patch_tall_grass_variants
AIR_NOT_ON_TREE = {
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


def simple_patch_cf(tries, xz, y, name, props=None):
    state = {"Name": "betterbiomes:" + name}
    if props:
        state["Properties"] = props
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
                            "state": state,
                        }
                    },
                },
                "placement": [AIR_NOT_ON_TREE],
            },
        },
    }


def grass_block_patch_cf(state_name, radius, chance):
    return {
        "type": "betterbiomes:grass_block_patch",
        "config": {
            "state": {"Name": "betterbiomes:" + state_name},
            "radius": radius,
            "chance": chance,
        },
    }


def drop_self_loot(name):
    return {
        "type": "minecraft:block",
        "pools": [{
            "rolls": 1.0,
            "bonus_rolls": 0.0,
            "entries": [{"type": "minecraft:item", "name": "betterbiomes:" + name}],
            "conditions": [{"condition": "minecraft:survives_explosion"}],
        }],
    }


def berry_pool(age, lo, hi):
    return {
        "bonus_rolls": 0.0,
        "conditions": [{
            "block": "betterbiomes:plains_berry_bush",
            "condition": "minecraft:block_state_property",
            "properties": {"age": str(age)},
        }],
        "entries": [{"type": "minecraft:item", "name": "betterbiomes:plains_berries"}],
        "functions": [
            {"add": False, "count": {"type": "minecraft:uniform", "max": float(hi), "min": float(lo)},
             "function": "minecraft:set_count"},
            {"enchantment": "minecraft:fortune", "formula": "minecraft:uniform_bonus_count",
             "function": "minecraft:apply_bonus", "parameters": {"bonusMultiplier": 1}},
        ],
        "rolls": 1.0,
    }


def flat_layer_model(tex, height):
    """Модель плоского слоя (как ванильный carpet 0..1, для pebbles 0..2)."""
    side_v = 16 - height
    return {
        "textures": {
            "all": "betterbiomes:block/" + tex,
            "particle": "betterbiomes:block/" + tex,
        },
        "elements": [{
            "from": [0, 0, 0],
            "to": [16, height, 16],
            "faces": {
                "north": {"uv": [0, side_v, 16, 16], "texture": "#all", "cullface": "north"},
                "south": {"uv": [0, side_v, 16, 16], "texture": "#all", "cullface": "south"},
                "east": {"uv": [0, side_v, 16, 16], "texture": "#all", "cullface": "east"},
                "west": {"uv": [0, side_v, 16, 16], "texture": "#all", "cullface": "west"},
                "up": {"uv": [0, 0, 16, 16], "texture": "#all"},
                "down": {"uv": [0, 0, 16, 16], "texture": "#all", "cullface": "down"},
            },
        }],
    }


def cross_model(tex):
    return {"parent": "minecraft:block/cross",
            "textures": {"cross": "betterbiomes:block/" + tex}}


def cube_bottom_top_model(top, side, bottom):
    return {"parent": "minecraft:block/cube_bottom_top",
            "textures": {"top": "betterbiomes:block/" + top,
                         "side": "betterbiomes:block/" + side,
                         "bottom": bottom}}


def single_variant(model):
    return {"variants": {"": {"model": "betterbiomes:block/" + model}}}


def main():
    # -------------------------------------------------------------- удаление
    removed = []
    for name in CF_REMOVE:
        p = os.path.join(CF_DIR, name + ".json")
        if os.path.exists(p):
            os.remove(p)
            removed.append(os.path.relpath(p, BASE))
    for name in PF_REMOVE:
        p = os.path.join(PF_DIR, name + ".json")
        if os.path.exists(p):
            os.remove(p)
            removed.append(os.path.relpath(p, BASE))
    print("removed %d old CF/PF json:" % len(removed))
    for r in removed:
        print("  ", r)

    # -------------------------------------------------------------- новые CF
    write_json(os.path.join(CF_DIR, "patch_trampled_dirt.json"),
               grass_block_patch_cf("trampled_dirt", 2, 0.8))
    write_json(os.path.join(CF_DIR, "patch_flowering_dirt.json"),
               grass_block_patch_cf("flowering_dirt", 2, 0.7))
    write_json(os.path.join(CF_DIR, "patch_buttercup.json"),
               simple_patch_cf(6, 8, 1, "buttercup"))
    write_json(os.path.join(CF_DIR, "patch_berry_bush_zones.json"),
               simple_patch_cf(10, 4, 1, "plains_berry_bush", {"age": "0"}))
    write_json(os.path.join(CF_DIR, "patch_oak_leaf_litter.json"),
               {"type": "betterbiomes:oak_leaf_litter", "config": {}})
    write_json(os.path.join(CF_DIR, "patch_pebbles.json"),
               simple_patch_cf(8, 6, 1, "pebbles"))
    write_json(os.path.join(CF_DIR, "patch_trampled_grass.json"),
               simple_patch_cf(12, 5, 1, "trampled_grass"))

    # -------------------------------------------------------------- новые PF
    write_json(os.path.join(PF_DIR, "patch_trampled_dirt_plains.json"),
               ground_patch_pf("patch_trampled_dirt", 3))
    write_json(os.path.join(PF_DIR, "patch_trampled_dirt_forest.json"),
               ground_patch_pf("patch_trampled_dirt", 2))
    write_json(os.path.join(PF_DIR, "patch_flowering_dirt_plains.json"),
               ground_patch_pf("patch_flowering_dirt", 2))
    write_json(os.path.join(PF_DIR, "patch_flowering_dirt_forest.json"),
               ground_patch_pf("patch_flowering_dirt", 1))
    write_json(os.path.join(PF_DIR, "patch_buttercup_plains.json"),
               ws_pf("patch_buttercup", 2))
    write_json(os.path.join(PF_DIR, "patch_buttercup_forest.json"),
               ws_pf("patch_buttercup", 1))
    write_json(os.path.join(PF_DIR, "patch_berry_bush_zones_plains.json"),
               rare_ws_pf("patch_berry_bush_zones", 3, 3))
    write_json(os.path.join(PF_DIR, "patch_berry_bush_zones_forest.json"),
               rare_ws_pf("patch_berry_bush_zones", 4, 2))
    write_json(os.path.join(PF_DIR, "patch_oak_leaf_litter_plains.json"), litter_pf(6))
    write_json(os.path.join(PF_DIR, "patch_oak_leaf_litter_forest.json"), litter_pf(10))
    write_json(os.path.join(PF_DIR, "patch_pebbles_plains.json"),
               ws_pf("patch_pebbles", 2))
    write_json(os.path.join(PF_DIR, "patch_pebbles_forest.json"),
               ws_pf("patch_pebbles", 1))
    write_json(os.path.join(PF_DIR, "patch_trampled_grass_plains.json"),
               ws_pf("patch_trampled_grass", 3))
    write_json(os.path.join(PF_DIR, "patch_trampled_grass_forest.json"),
               ws_pf("patch_trampled_grass", 1))
    write_json(os.path.join(PF_DIR, "patch_improved_tall_grass_plains.json"),
               rare_ws_pf("patch_tall_grass_variants", 3, 1))
    write_json(os.path.join(PF_DIR, "patch_improved_tall_grass_forest.json"),
               ws_pf("patch_tall_grass_variants", 8))

    # -------------------------------------------------------------- blockstates
    write_json(os.path.join(BS_DIR, "trampled_dirt.json"), single_variant("trampled_dirt"))
    write_json(os.path.join(BS_DIR, "flowering_dirt.json"), single_variant("flowering_dirt"))
    write_json(os.path.join(BS_DIR, "buttercup.json"), single_variant("buttercup"))
    write_json(os.path.join(BS_DIR, "plains_berry_bush.json"), {
        "variants": {
            "age=0": {"model": "betterbiomes:block/plains_berry_bush_stage0"},
            "age=1": {"model": "betterbiomes:block/plains_berry_bush_stage1"},
            "age=2": {"model": "betterbiomes:block/plains_berry_bush_stage2"},
            "age=3": {"model": "betterbiomes:block/plains_berry_bush_stage2"},
        }
    })
    write_json(os.path.join(BS_DIR, "oak_leaf_litter.json"), single_variant("oak_leaf_litter"))
    write_json(os.path.join(BS_DIR, "pebbles.json"), single_variant("pebbles"))
    write_json(os.path.join(BS_DIR, "trampled_grass.json"), single_variant("trampled_grass"))

    # -------------------------------------------------------------- block models
    write_json(os.path.join(MB_DIR, "trampled_dirt.json"),
               cube_bottom_top_model("trampled_dirt_top", "trampled_dirt_side",
                                     "minecraft:block/dirt"))
    write_json(os.path.join(MB_DIR, "flowering_dirt.json"),
               cube_bottom_top_model("flowering_dirt_top", "flowering_dirt_side",
                                     "minecraft:block/dirt"))
    write_json(os.path.join(MB_DIR, "buttercup.json"), cross_model("buttercup"))
    for st in (0, 1, 2):
        write_json(os.path.join(MB_DIR, "plains_berry_bush_stage%d.json" % st),
                   cross_model("plains_berry_bush_stage%d" % st))
    write_json(os.path.join(MB_DIR, "oak_leaf_litter.json"),
               flat_layer_model("oak_leaf_litter", 1))
    write_json(os.path.join(MB_DIR, "pebbles.json"),
               flat_layer_model("pebbles", 2))
    write_json(os.path.join(MB_DIR, "trampled_grass.json"), cross_model("trampled_grass"))

    # -------------------------------------------------------------- item models
    write_json(os.path.join(MI_DIR, "trampled_dirt.json"),
               {"parent": "betterbiomes:block/trampled_dirt"})
    write_json(os.path.join(MI_DIR, "flowering_dirt.json"),
               {"parent": "betterbiomes:block/flowering_dirt"})
    write_json(os.path.join(MI_DIR, "buttercup.json"),
               {"parent": "minecraft:item/generated",
                "textures": {"layer0": "betterbiomes:block/buttercup"}})
    write_json(os.path.join(MI_DIR, "plains_berry_bush.json"),
               {"parent": "minecraft:item/generated",
                "textures": {"layer0": "betterbiomes:block/plains_berry_bush_stage2"}})
    write_json(os.path.join(MI_DIR, "plains_berries.json"),
               {"parent": "minecraft:item/generated",
                "textures": {"layer0": "betterbiomes:item/plains_berries"}})
    write_json(os.path.join(MI_DIR, "oak_leaf_litter.json"),
               {"parent": "betterbiomes:block/oak_leaf_litter"})
    write_json(os.path.join(MI_DIR, "pebbles.json"),
               {"parent": "betterbiomes:block/pebbles"})
    write_json(os.path.join(MI_DIR, "trampled_grass.json"),
               {"parent": "minecraft:item/generated",
                "textures": {"layer0": "betterbiomes:block/trampled_grass"}})

    # -------------------------------------------------------------- loot tables
    for name in ("trampled_dirt", "flowering_dirt", "buttercup",
                 "oak_leaf_litter", "pebbles", "trampled_grass"):
        write_json(os.path.join(LT_DIR, name + ".json"), drop_self_loot(name))
    # куст: по образцу ванильного sweet_berry_bush — ягоды только через age-условие,
    # сам куст не дропает.
    write_json(os.path.join(LT_DIR, "plains_berry_bush.json"), {
        "type": "minecraft:block",
        "functions": [{"function": "minecraft:explosion_decay"}],
        "pools": [berry_pool(3, 2, 3), berry_pool(2, 1, 2)],
        "random_sequence": "betterbiomes:blocks/plains_berry_bush",
    })

    print("done")


if __name__ == "__main__":
    main()
