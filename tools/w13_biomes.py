#!/usr/bin/env python3
"""Волна 13: генерация 4 JSON-биомов мода в data/betterbiomes/worldgen/biome/.

Базы (из jar, см. tools/w13_vanilla/jar/): meadow -> green, stony_peaks -> rocky,
snowy_slopes -> snowy, badlands -> volcanic (структура JSON), spawners копируются
с баз; rocky дополнительно получает goat из jagged_peaks (скалистые горы — козлы),
volcanic — magma_cube («монстры как в badlands + немного»).

Водопад (betterbiomes:waterfall) — шаг LOCAL_MODIFICATIONS (features[2]) в
green/rocky/snowy (как в ModBiomeModifications волны 12). В volcanic — НЕТ (ТЗ).
Carver betterbiomes:mountain_cave — в green/rocky (ТЗ) + snowy (горный биом,
осознанное расширение); volcanic — ванильные 3 (конус не размывать).

Запуск: python tools/w13_biomes.py
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "src", "main", "resources", "data", "betterbiomes",
                   "worldgen", "biome")

MOOD = {
    "block_search_extent": 8,
    "offset": 2.0,
    "sound": "minecraft:ambient.cave",
    "tick_delay": 6000,
}

ORE_LIST = [
    "minecraft:ore_dirt", "minecraft:ore_gravel",
    "minecraft:ore_granite_upper", "minecraft:ore_granite_lower",
    "minecraft:ore_diorite_upper", "minecraft:ore_diorite_lower",
    "minecraft:ore_andesite_upper", "minecraft:ore_andesite_lower",
    "minecraft:ore_tuff", "minecraft:ore_coal_upper", "minecraft:ore_coal_lower",
    "minecraft:ore_iron_upper", "minecraft:ore_iron_middle", "minecraft:ore_iron_small",
    "minecraft:ore_gold", "minecraft:ore_gold_lower",
    "minecraft:ore_redstone", "minecraft:ore_redstone_lower",
    "minecraft:ore_diamond", "minecraft:ore_diamond_large", "minecraft:ore_diamond_buried",
    "minecraft:ore_lapis", "minecraft:ore_lapis_buried",
    "minecraft:ore_copper", "minecraft:underwater_magma",
    "minecraft:disk_sand", "minecraft:disk_clay", "minecraft:disk_gravel",
    "minecraft:ore_emerald",
]
# badlands: + ore_gold_extra, без ore_emerald
ORE_LIST_BADLANDS = [
    "minecraft:ore_dirt", "minecraft:ore_gravel",
    "minecraft:ore_granite_upper", "minecraft:ore_granite_lower",
    "minecraft:ore_diorite_upper", "minecraft:ore_diorite_lower",
    "minecraft:ore_andesite_upper", "minecraft:ore_andesite_lower",
    "minecraft:ore_tuff", "minecraft:ore_coal_upper", "minecraft:ore_coal_lower",
    "minecraft:ore_iron_upper", "minecraft:ore_iron_middle", "minecraft:ore_iron_small",
    "minecraft:ore_gold", "minecraft:ore_gold_lower",
    "minecraft:ore_redstone", "minecraft:ore_redstone_lower",
    "minecraft:ore_diamond", "minecraft:ore_diamond_large", "minecraft:ore_diamond_buried",
    "minecraft:ore_lapis", "minecraft:ore_lapis_buried",
    "minecraft:ore_copper", "minecraft:underwater_magma",
    "minecraft:ore_gold_extra",
    "minecraft:disk_sand", "minecraft:disk_clay", "minecraft:disk_gravel",
]

MONSTERS_STD = [
    {"type": "minecraft:spider", "maxCount": 4, "minCount": 4, "weight": 100},
    {"type": "minecraft:zombie", "maxCount": 4, "minCount": 4, "weight": 95},
    {"type": "minecraft:zombie_villager", "maxCount": 1, "minCount": 1, "weight": 5},
    {"type": "minecraft:skeleton", "maxCount": 4, "minCount": 4, "weight": 100},
    {"type": "minecraft:creeper", "maxCount": 4, "minCount": 4, "weight": 100},
    {"type": "minecraft:slime", "maxCount": 4, "minCount": 4, "weight": 100},
    {"type": "minecraft:enderman", "maxCount": 4, "minCount": 1, "weight": 10},
    {"type": "minecraft:witch", "maxCount": 1, "minCount": 1, "weight": 5},
]
AMBIENT_BAT = [{"type": "minecraft:bat", "maxCount": 8, "minCount": 8, "weight": 10}]
GLOW_SQUID = [{"type": "minecraft:glow_squid", "maxCount": 6, "minCount": 4, "weight": 10}]
GOAT = [{"type": "minecraft:goat", "maxCount": 3, "minCount": 1, "weight": 5}]


def carvers(mountain_cave):
    air = ["minecraft:cave", "minecraft:cave_extra_underground", "minecraft:canyon"]
    if mountain_cave:
        air.append("betterbiomes:mountain_cave")
    return {"air": air}


def spawners(creature, monster):
    return {
        "ambient": list(AMBIENT_BAT),
        "axolotls": [],
        "creature": creature,
        "misc": [],
        "monster": monster,
        "underground_water_creature": list(GLOW_SQUID),
        "water_ambient": [],
        "water_creature": [],
    }


def music(name):
    return {
        "max_delay": 24000,
        "min_delay": 12000,
        "replace_current_music": False,
        "sound": "minecraft:music.overworld." + name,
    }


# ---------------------------------------------------------------------------
# green_mountains — зелёные предгорья (база meadow): пологие травяные склоны,
# разреженные дуб/берёза (trees_meadow), малые скалы (forest_rock), водопады.
green = {
    "carvers": carvers(True),
    "downfall": 0.8,
    "effects": {
        "fog_color": 12638463,
        "foliage_color": 6270781,      # #5FAF3D — насыщенный луговой
        "grass_color": 7979061,        # #79C035 — свежая зелень
        "mood_sound": MOOD,
        "music": music("meadow"),
        "sky_color": 7907327,          # #78A7FF — дефолтное небо оверворлда
        "water_color": 937679,         # бирюза горных рек (как meadow)
        "water_fog_color": 329011,
    },
    "features": [
        [],
        ["minecraft:lake_lava_underground", "minecraft:lake_lava_surface"],
        ["minecraft:amethyst_geode", "minecraft:forest_rock", "betterbiomes:waterfall"],
        ["minecraft:monster_room", "minecraft:monster_room_deep"],
        [],
        [],
        list(ORE_LIST),
        ["minecraft:ore_infested"],
        ["minecraft:spring_water", "minecraft:spring_lava"],
        ["minecraft:glow_lichen", "minecraft:patch_tall_grass_2",
         "minecraft:patch_grass_plain", "minecraft:flower_meadow",
         "minecraft:trees_meadow"],
        ["minecraft:freeze_top_layer"],
    ],
    "has_precipitation": True,
    "spawn_costs": {},
    # spawners с базы meadow (donkey/rabbit/sheep)
    "spawners": spawners([
        {"type": "minecraft:donkey", "maxCount": 2, "minCount": 1, "weight": 1},
        {"type": "minecraft:rabbit", "maxCount": 6, "minCount": 2, "weight": 2},
        {"type": "minecraft:sheep", "maxCount": 4, "minCount": 2, "weight": 2},
    ], list(MONSTERS_STD)),
    "temperature": 0.5,
}

# ---------------------------------------------------------------------------
# rocky_mountains — скалистые (база stony_peaks + goat из jagged_peaks):
# поверхность камень/гравий через surface rules волны 13, водопады, mountain_cave.
rocky = {
    "carvers": carvers(True),
    "downfall": 0.3,
    "effects": {
        "fog_color": 12638463,
        "mood_sound": MOOD,
        "music": music("stony_peaks"),
        "sky_color": 7776511,          # как stony_peaks
        "water_color": 4159204,
        "water_fog_color": 329011,
    },
    "features": [
        [],
        ["minecraft:lake_lava_underground", "minecraft:lake_lava_surface"],
        ["minecraft:amethyst_geode", "betterbiomes:waterfall"],
        ["minecraft:monster_room", "minecraft:monster_room_deep"],
        [],
        [],
        list(ORE_LIST),
        ["minecraft:ore_infested"],
        ["minecraft:spring_water", "minecraft:spring_lava"],
        ["minecraft:glow_lichen"],
        ["minecraft:freeze_top_layer"],
    ],
    "has_precipitation": True,
    "spawn_costs": {},
    "spawners": spawners(list(GOAT), list(MONSTERS_STD)),
    "temperature": 1.0,
}

# ---------------------------------------------------------------------------
# snowy_mountains — снежные (база snowy_slopes/frozen_peaks): снег вместо травы
# и ледники packed_ice пятнами через surface rules волны 13; замёрзшие озёра —
# freeze_top_layer при temperature < 0.15; водопады.
snowy = {
    "carvers": carvers(True),
    "downfall": 0.9,
    "effects": {
        "fog_color": 12638463,
        "mood_sound": MOOD,
        "music": music("snowy_slopes"),
        "sky_color": 8560639,           # как snowy_slopes
        "water_color": 4159204,
        "water_fog_color": 329011,
    },
    "features": [
        [],
        ["minecraft:lake_lava_underground", "minecraft:lake_lava_surface"],
        ["minecraft:amethyst_geode", "betterbiomes:waterfall"],
        ["minecraft:monster_room", "minecraft:monster_room_deep"],
        [],
        [],
        list(ORE_LIST),
        ["minecraft:ore_infested"],
        ["minecraft:spring_water", "minecraft:spring_lava", "minecraft:spring_lava_frozen"],
        ["minecraft:glow_lichen", "minecraft:patch_sugar_cane", "minecraft:patch_pumpkin"],
        ["minecraft:freeze_top_layer"],
    ],
    "has_precipitation": True,
    "spawn_costs": {},
    # spawners с базы snowy_slopes (rabbit/goat)
    "spawners": spawners([
        {"type": "minecraft:rabbit", "maxCount": 3, "minCount": 2, "weight": 4},
        {"type": "minecraft:goat", "maxCount": 3, "minCount": 1, "weight": 5},
    ], list(MONSTERS_STD)),
    "temperature": -0.45,
}

# ---------------------------------------------------------------------------
# volcanic_mountains — вулканические (структура JSON badlands, поверхности
# свои — basalt/blackstone/magma через surface rules волны 13). Водопад НЕ
# добавлен (ТЗ). Монстры badlands + magma_cube.
volcanic = {
    "carvers": carvers(False),
    "downfall": 0.0,
    "effects": {
        "fog_color": 5658198,           # #565656 — дымка пепла
        "foliage_color": 10387789,      # мёртвая зелень badlands
        "grass_color": 9470285,
        "mood_sound": MOOD,
        "music": music("badlands"),
        "sky_color": 4210752,           # #404040 — пепельное небо
        "water_color": 3421290,         # #34346A — тёмная вода
        "water_fog_color": 1710630,     # #1A1A26
    },
    "features": [
        [],
        ["minecraft:lake_lava_underground", "minecraft:lake_lava_surface"],
        ["minecraft:amethyst_geode"],
        ["minecraft:monster_room", "minecraft:monster_room_deep"],
        [],
        [],
        list(ORE_LIST_BADLANDS),
        [],
        ["minecraft:spring_water", "minecraft:spring_lava"],
        ["minecraft:glow_lichen", "minecraft:patch_grass_badlands",
         "minecraft:patch_dead_bush_badlands", "minecraft:brown_mushroom_normal",
         "minecraft:red_mushroom_normal", "minecraft:patch_sugar_cane_badlands",
         "minecraft:patch_pumpkin", "minecraft:patch_cactus_decorated"],
        ["minecraft:freeze_top_layer"],
    ],
    "has_precipitation": False,
    "spawn_costs": {},
    "spawners": spawners([], MONSTERS_STD + [
        {"type": "minecraft:magma_cube", "maxCount": 2, "minCount": 1, "weight": 40},
    ]),
    "temperature": 2.0,
}

BIOMES = {
    "green_mountains": green,
    "rocky_mountains": rocky,
    "snowy_mountains": snowy,
    "volcanic_mountains": volcanic,
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, doc in BIOMES.items():
        p = os.path.join(OUT, name + ".json")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f, indent=2, sort_keys=True, ensure_ascii=False)
            f.write("\n")
        print("wrote", p)


if __name__ == "__main__":
    main()
