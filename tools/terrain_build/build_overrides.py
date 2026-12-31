#!/usr/bin/env python3
"""Волна 12 (терраин): генератор worldgen-оверрайдов из ванильных файлов jar.

Источник ванили: tools/terrain_vanilla/jar/data/minecraft/worldgen/** (см. extract.py).
Цель записи:    src/main/resources/data/**

Режимы:
  python tools/terrain_build/build_overrides.py           — записать оверрайды
  python tools/terrain_build/build_overrides.py --clean   — удалить оверрайды (откат к ванили)
  python tools/terrain_build/build_overrides.py --report  — напечатать диф-таблицу (ваниль -> мы)

Все числовые правки сосредоточены в PARAMS — итерации тест-цикла меняют только их.
"""
import json
import os
import shutil
import sys

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VAN = os.path.join(BASE, "tools", "terrain_vanilla", "jar", "data", "minecraft", "worldgen")
RES = os.path.join(BASE, "src", "main", "resources", "data")

# ------------------------------------------------------------------ параметры
PARAMS = {
    # 1. ДЛИННЫЕ ХРЕБТЫ: частота ridge-нойзы (ваниль 0.25). Меньше = длиннее цепи.
    "ridge_xz_scale": 0.15,

    # 2. ГОРНЫЕ СПЛАЙНЫ offset (continents 0.25/1.0, erosion -0.85/-0.7/-0.4,
    #    3-точечные ridges_folded: долина/склон/пик):
    "peak_value_mul": 1.14,     # выше вершины (+14%)
    "peak_deriv_mul": 1.30,     # круче у вершин -> скальные обрывы
    "mid_value_mul": 0.82,      # середина склона ниже -> глубже долины
    "mid_deriv_mul": 1.35,      # круче средний склон
    "valley_value_mul": 0.65,   # ниже/шире дно долин

    # 3. ПРЕДГОРЬЯ (continents -0.16/-0.15/-0.1, erosion -0.85/-0.7, 2-точечные):
    "foothill_value_mul": 0.85,  # ниже холмы у подножий
    "foothill_deriv_mul": 0.82,  # пологий пандус вместо резкого скачка

    # 4. ЗАЗУБРЕННОСТЬ (jaggedness, внутренние ridges-сплайны): -> скальные пики
    "jagged_mul": 1.45,

    # 5. ПОВЕРХНОСТЬ
    "scree_biomes": [           # биомы осыпей/обрывов (frozen_peaks исключён: там
        "minecraft:windswept_hills",  # ваниль даёт STEEP->packed_ice = ледяные обрывы)
        "minecraft:windswept_gravelly_hills",
        "minecraft:windswept_forest",
        "minecraft:meadow",
        "minecraft:grove",
        "minecraft:snowy_slopes",
        "minecraft:jagged_peaks",
        "minecraft:stony_peaks",
    ],
    "scree_y_min": 68,          # низ пояса осыпей
    "scree_y_max": 155,         # верх пятна гравия на обрыве
    "cliff_y_max": 140,         # выше — снег/камень ванильных правил (снежная шапка цела)
    "scree_gravel_noise": ("minecraft:gravel", -0.22, 0.22),  # пятна гравия
    "scree_open_y_max": 120,       # верх открытых осыпных полей = снежная линия
                                  # (выше неё снег-шапка должна остаться чистой)
    # «скалистые» разновидности гор: осыпные поля гравия на открытых склонах
    # (steep в 1.20.1 = перепад heightmap >=4 за блок, т.е. только отвесные
    #  обрывы; пологие скалистые склоны ловим отдельным правилом по биомам)
    "scree_open_biomes": [
        "minecraft:windswept_hills",
        "minecraft:windswept_gravelly_hills",
        "minecraft:stony_peaks",
        "minecraft:jagged_peaks",
    ],
    "scree_open_noise": ("minecraft:gravel", -0.22, 0.22),

    "snowline_biomes": [        # НЕснежные горные: снежная шапка по высоте
        "minecraft:windswept_hills",
        "minecraft:windswept_gravelly_hills",
        "minecraft:windswept_forest",
        "minecraft:meadow",
        "minecraft:stony_peaks",
    ],
    "snowline_y": 120,

    "glacier_biomes": ["minecraft:grove", "minecraft:snowy_slopes"],
    "glacier_y": 110,
    "glacier_noise": ("minecraft:packed_ice", 0.0, 0.2),  # пятна, не сплошняк

    # 6. ПЕЩЕРЫ-ВХОДЫ
    "carver_biomes": [
        "minecraft:windswept_hills",
        "minecraft:windswept_gravelly_hills",
        "minecraft:windswept_forest",
        "minecraft:meadow",
        "minecraft:grove",
        "minecraft:snowy_slopes",
        "minecraft:jagged_peaks",
        "minecraft:frozen_peaks",
        "minecraft:stony_peaks",
    ],
    "carver_probability": 0.32,      # ваниль cave: 0.15
    "carver_y": (40, 150),            # стволы тоннелей до высоты склонов
    "carver_y_scale": (0.25, 1.25),   # ваниль 0.1..0.9 — выше тоннели
    "carver_h_radius": (1.0, 2.0),    # ваниль 0.7..1.4 — шире пасти
    "carver_v_radius": (0.8, 1.5),    # ваниль 0.8..1.3
}

DBL_MAX = 1.7976931348623157e+308
MOUNTAIN_EROSIONS = (-0.85, -0.7, -0.4)
MOUNTAIN_CONTINENTS = (0.25, 1.0)
FOOTHILL_CONTINENTS = (-0.16, -0.15, -0.1)
FOOTHILL_EROSIONS = (-0.85, -0.7)

CHANGES = []   # (what, vanilla, ours) для диф-таблицы OVERRIDES.md


def note(what, van, ours):
    CHANGES.append((what, van, ours))


# ------------------------------------------------------------------ сплайны
def is_spline(n):
    return isinstance(n, dict) and "coordinate" in n and "points" in n


def unwrap_spline(n):
    """{'type':'minecraft:spline','spline':{...}} или сырой {coordinate,points} -> сырой."""
    if isinstance(n, dict) and n.get("type") == "minecraft:spline":
        return n["spline"]
    return n


def locs_of(sp):
    return [p["location"] for p in sp["points"]]


def point_at(sp, loc):
    for p in sp["points"]:
        if abs(p["location"] - loc) < 1e-9:
            return p
    return None


def transform_offset(node, cont=None, eros=None):
    """Рекурсивная правка offset-сплайна (peaks&valleys). cont/eros — контекст."""
    if isinstance(node, dict):
        sp = unwrap_spline(node)
        if is_spline(sp):
            coord = sp.get("coordinate", "")
            for p in sp["points"]:
                v = p.get("value")
                if isinstance(v, dict):
                    if coord.endswith("/continents"):
                        transform_offset(v, cont=p["location"], eros=eros)
                    elif coord.endswith("/erosion"):
                        transform_offset(v, cont=cont, eros=p["location"])
                    else:
                        transform_offset(v, cont=cont, eros=eros)
            if coord.endswith("/ridges_folded") and cont is not None and eros is not None:
                tune_ridges_folded(sp, cont, eros)
            return
        for v in node.values():
            transform_offset(v, cont, eros)
    elif isinstance(node, list):
        for v in node:
            transform_offset(v, cont, eros)


def tune_ridges_folded(sp, cont, eros):
    L = locs_of(sp)
    # ГОРНЫЕ ветки: 3 точки (-1, 0, 1) — долина / средний склон / пик
    if (cont in MOUNTAIN_CONTINENTS and eros in MOUNTAIN_EROSIONS
            and len(L) == 3 and L == [-1.0, 0.0, 1.0]):
        pv, pd = point_at(sp, -1.0), None
        mid, pk = point_at(sp, 0.0), point_at(sp, 1.0)
        tag = "offset[cont=%.2f,eros=%.2f]" % (cont, eros)
        note(tag + " долина @-1", pv["value"], round(pv["value"] * PARAMS["valley_value_mul"], 6))
        pv["value"] *= PARAMS["valley_value_mul"]
        note(tag + " склон @0 value", mid["value"], round(mid["value"] * PARAMS["mid_value_mul"], 6))
        note(tag + " склон @0 deriv", mid["derivative"], round(mid["derivative"] * PARAMS["mid_deriv_mul"], 6))
        mid["value"] *= PARAMS["mid_value_mul"]
        mid["derivative"] *= PARAMS["mid_deriv_mul"]
        note(tag + " пик @1 value", pk["value"], round(pk["value"] * PARAMS["peak_value_mul"], 6))
        note(tag + " пик @1 deriv", pk["derivative"], round(pk["derivative"] * PARAMS["peak_deriv_mul"], 6))
        pk["value"] *= PARAMS["peak_value_mul"]
        pk["derivative"] *= PARAMS["peak_deriv_mul"]
    # ПРЕДГОРЬЯ: 2 точки (-1, 1) — линейный пандус
    elif (cont in FOOTHILL_CONTINENTS and eros in FOOTHILL_EROSIONS and len(L) == 2):
        tag = "offset[cont=%.2f,eros=%.2f]" % (cont, eros)
        for loc in (-1.0, 1.0):
            p = point_at(sp, loc)
            if loc > 0:
                note(tag + " пик @1 value", p["value"], round(p["value"] * PARAMS["foothill_value_mul"], 6))
                p["value"] *= PARAMS["foothill_value_mul"]
            note(tag + " @%s deriv" % loc, p["derivative"], round(p["derivative"] * PARAMS["foothill_deriv_mul"], 6))
            p["derivative"] *= PARAMS["foothill_deriv_mul"]


def transform_jagged(node):
    """В jaggedness.json: внутренние ridges-сплайны (пики зазубренности) * jagged_mul."""
    if isinstance(node, dict):
        sp = unwrap_spline(node)
        if is_spline(sp):
            if sp.get("coordinate", "").endswith("/ridges"):
                for p in sp["points"]:
                    if isinstance(p["value"], (int, float)):
                        note("jaggedness @%s" % p["location"], p["value"],
                             round(p["value"] * PARAMS["jagged_mul"], 6))
                        p["value"] *= PARAMS["jagged_mul"]
                return
            for p in sp["points"]:
                if isinstance(p.get("value"), dict):
                    transform_jagged(p["value"])
            return
        for v in node.values():
            transform_jagged(v)
    elif isinstance(node, list):
        for v in node:
            transform_jagged(v)


# ------------------------------------------------------------------ surface rule
def cond(t, **kw):
    d = {"type": "minecraft:" + t}
    d.update(kw)
    return d


def stone_depth_floor(offset=0, add_surface=False):
    return cond("stone_depth", offset=offset, add_surface_depth=add_surface,
                secondary_depth_range=0, surface_type="floor")


def biome_cond(names):
    return cond("biome", biome_is=list(names))


def noise_cond(noise, mn, mx):
    return cond("noise_threshold", noise=noise, min_threshold=mn, max_threshold=mx)


def water_land():
    return cond("water", offset=-1, surface_depth_multiplier=0, add_stone_depth=False)


def y_above(y, add_stone=False):
    return cond("y_above", anchor={"absolute": y}, surface_depth_multiplier=0,
                add_stone_depth=add_stone)


def block(name):
    return cond("block", result_state={"Name": "minecraft:" + name})


def rule(if_true, then_run):
    return {"type": "minecraft:condition", "if_true": if_true, "then_run": then_run}


def seq(*items):
    return {"type": "minecraft:sequence", "sequence": list(items)}


def build_scree_rule():
    """S1: обрывы и осыпи горных биомов.

    A) STEEP (перепад heightmap >=4 — отвесные обрывы): камень вместо дёрна
       (dirt-слой убран, стена обрыва 2-3 блока камня), в поясе y68..155 —
       пятна гравия-осыпи сверху обрыва.
    B) Открытые скалистые склоны («скалистые» разновидности гор): пятна гравия
       по gravel-noise без steep — осыпные поля на windswept/stony/jagged.
    Порядок внутри sequence: A затем B (first-match-wins на блок).
    """
    noise, mn, mx = PARAMS["scree_gravel_noise"]
    onoise, omn, omx = PARAMS["scree_open_noise"]
    gravel_patches = rule(
        y_above_check_not(PARAMS["scree_y_max"]),
        rule(stone_depth_floor(), rule(noise_cond(noise, mn, mx), block("gravel"))))
    stone_top = rule(stone_depth_floor(), block("stone"))
    stone_wall = rule(stone_depth_floor(add_surface=True), block("stone"))
    cliff = rule(biome_cond(PARAMS["scree_biomes"]),
                 rule(cond("steep"),
                      rule(y_above(PARAMS["scree_y_min"]),
                           rule(y_above_check_not(PARAMS["cliff_y_max"]),
                                rule(water_land(),
                                     seq(gravel_patches, stone_top, stone_wall))))))
    # открытые осыпные поля — ниже снежной линии (выше неё правит снег)
    open_scree = rule(biome_cond(PARAMS["scree_open_biomes"]),
                      rule(y_above(PARAMS["scree_y_min"]),
                           rule(y_above_check_not(PARAMS["scree_open_y_max"]),
                                rule(water_land(),
                                     rule(stone_depth_floor(),
                                          rule(noise_cond(onoise, omn, omx),
                                               block("gravel")))))))
    return cliff, open_scree


def y_above_check_not(y):
    return cond("not", invert=y_above(y))


def build_snowline_rule():
    """S2: снежная шапка НЕснежных горных биомов выше snowline_y (резкая граница).

    snow_block сверху + камень под ним (add_surface) — снег лежит на скале,
    а не на dirt (в разрезе шапка читается cleanly).
    """
    return rule(biome_cond(PARAMS["snowline_biomes"]),
                rule(y_above(PARAMS["snowline_y"]),
                     rule(water_land(),
                          seq(rule(stone_depth_floor(), block("snow_block")),
                              rule(stone_depth_floor(add_surface=True), block("stone"))))))


def build_glacier_rule():
    """S3: ледники — пятна packed_ice в grove/snowy_slopes выше glacier_y (поверх снега)."""
    noise, mn, mx = PARAMS["glacier_noise"]
    return rule(biome_cond(PARAMS["glacier_biomes"]),
                rule(y_above(PARAMS["glacier_y"]),
                     rule(water_land(),
                          rule(stone_depth_floor(),
                               rule(noise_cond(noise, mn, mx), block("packed_ice"))))))


# ------------------------------------------------------------------ carver
def build_carver():
    p = PARAMS
    return {
        "type": "minecraft:cave",
        "config": {
            "debug_settings": {
                "air_state": {"Name": "minecraft:crimson_button",
                              "Properties": {"face": "wall", "facing": "north", "powered": "false"}},
                "barrier_state": {"Name": "minecraft:glass"},
                "lava_state": {"Name": "minecraft:orange_stained_glass"},
                "water_state": {"Name": "minecraft:candle",
                                "Properties": {"candles": "1", "lit": "false", "waterlogged": "false"}},
            },
            "floor_level": {"type": "minecraft:uniform",
                            "value": {"min_inclusive": -1.0, "max_exclusive": -0.4}},
            "horizontal_radius_multiplier": {"type": "minecraft:uniform",
                                             "value": {"min_inclusive": p["carver_h_radius"][0],
                                                       "max_exclusive": p["carver_h_radius"][1]}},
            "lava_level": {"above_bottom": 8},
            "probability": p["carver_probability"],
            "replaceable": "#minecraft:overworld_carver_replaceables",
            "vertical_radius_multiplier": {"type": "minecraft:uniform",
                                           "value": {"min_inclusive": p["carver_v_radius"][0],
                                                     "max_exclusive": p["carver_v_radius"][1]}},
            "y": {"type": "minecraft:uniform",
                  "min_inclusive": {"absolute": p["carver_y"][0]},
                  "max_inclusive": {"absolute": p["carver_y"][1]}},
            "yScale": {"type": "minecraft:uniform",
                       "value": {"min_inclusive": p["carver_y_scale"][0],
                                 "max_exclusive": p["carver_y_scale"][1]}},
        },
    }


# ------------------------------------------------------------------ запись
def load_van(*parts):
    with open(os.path.join(VAN, *parts), encoding="utf-8") as f:
        return json.load(f)


def save_res(rel, obj):
    dst = os.path.join(RES, *rel.split("/"))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")
    return dst


OUT_FILES = [
    "minecraft/worldgen/noise_settings/overworld.json",
    "minecraft/worldgen/density_function/overworld/ridges.json",
    "minecraft/worldgen/density_function/overworld/offset.json",
    "minecraft/worldgen/density_function/overworld/jaggedness.json",
    "betterbiomes/worldgen/configured_carver/mountain_cave.json",
] + ["minecraft/worldgen/biome/%s.json" % b.split(":")[-1] for b in [
    "minecraft:windswept_hills", "minecraft:windswept_gravelly_hills",
    "minecraft:windswept_forest", "minecraft:meadow", "minecraft:grove",
    "minecraft:snowy_slopes", "minecraft:jagged_peaks", "minecraft:frozen_peaks",
    "minecraft:stony_peaks"]]


def build_all():
    written = []

    # 1. ridges.json — длиннее хребты
    r = load_van("density_function", "overworld", "ridges.json")
    old = r["argument"]["xz_scale"]
    r["argument"]["xz_scale"] = PARAMS["ridge_xz_scale"]
    note("ridges xz_scale (частота ridge-нойзы)", old, PARAMS["ridge_xz_scale"])
    written.append(save_res("minecraft/worldgen/density_function/overworld/ridges.json", r))

    # 2. jaggedness.json — зазубренные скальные пики
    j = load_van("density_function", "overworld", "jaggedness.json")
    transform_jagged(j)
    written.append(save_res("minecraft/worldgen/density_function/overworld/jaggedness.json", j))

    # 3. offset.json — пики/долины/предгорья
    o = load_van("density_function", "overworld", "offset.json")
    transform_offset(o)
    written.append(save_res("minecraft/worldgen/density_function/overworld/offset.json", o))

    # 4. noise_settings/overworld.json — полный файл + вставка surface-правил
    ns = load_van("noise_settings", "overworld.json")
    main_seq = ns["surface_rule"]["sequence"][1]["then_run"]["sequence"]
    cliff, open_scree = build_scree_rule()
    ins = [cliff, open_scree, build_glacier_rule(), build_snowline_rule()]
    for i, e in enumerate(ins):
        main_seq.insert(2 + i, e)
    note("surface_rule: записей в главной последовательности", 5, 5 + len(ins))
    written.append(save_res("minecraft/worldgen/noise_settings/overworld.json", ns))

    # 5. configured_carver + биомы
    written.append(save_res("betterbiomes/worldgen/configured_carver/mountain_cave.json",
                            build_carver()))
    note("carver probability (вход пещер на склонах)", 0.15, PARAMS["carver_probability"])
    for b in PARAMS["carver_biomes"]:
        name = b.split(":")[-1]
        bj = load_van("biome", name + ".json")
        air = bj["carvers"]["air"]
        if "betterbiomes:mountain_cave" not in air:
            air.append("betterbiomes:mountain_cave")
        written.append(save_res("minecraft/worldgen/biome/%s.json" % name, bj))
    note("biome carvers.air", "cave,cave_extra_underground,canyon",
         "+betterbiomes:mountain_cave (9 горных биомов)")

    return written


def clean():
    removed = []
    for rel in OUT_FILES:
        p = os.path.join(RES, *rel.split("/"))
        if os.path.exists(p):
            os.remove(p)
            removed.append(rel)
    # подчистим пустые каталоги
    for d in ("minecraft/worldgen/biome", "minecraft/worldgen/density_function/overworld",
              "minecraft/worldgen/density_function", "minecraft/worldgen/noise_settings",
              "minecraft/worldgen", "betterbiomes/worldgen/configured_carver"):
        p = os.path.join(RES, *d.split("/"))
        if os.path.isdir(p) and not os.listdir(p):
            os.rmdir(p)
    print("removed", len(removed), "override files")


def report():
    print("| что | ваниль | мы |")
    print("|---|---|---|")
    for w, v, o in CHANGES:
        print("| %s | %s | %s |" % (w, v, o))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "--clean":
        clean()
        return
    written = build_all()
    print("written %d files:" % len(written))
    for w in written:
        print("  ", os.path.relpath(w, BASE))
    if mode == "--report":
        report()
    else:
        print("\nchanges: %d (см. --report для диф-таблицы)" % len(CHANGES))


if __name__ == "__main__":
    main()
