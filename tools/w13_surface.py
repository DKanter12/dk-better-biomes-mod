#!/usr/bin/env python3
"""Волна 13: surface rules для 4 новых биомов в оверрайде noise_settings/overworld.json.

Правки (в той же последовательности above_preliminary_surface, где лежат правила
волны 12, first-match-wins):
  * S1a (steep-обрывы, y68..140)   += rocky_mountains, green_mountains
  * S2  (снежная линия y>120)      += rocky_mountains, green_mountains
  * НОВЫЕ правила после S2 (позиции 6..9):
      W13-G green_mountains:  трава + пятна coarse_dirt (подлесок) по noise surface
      W13-R rocky_mountains:  камень/гравий-осыпи (noise gravel +-0.22, как волна 12)
      W13-S snowy_mountains:  снег везде; steep -> packed_ice (ледяные обрывы);
                              ледники noise packed_ice [0.0,0.3] пятнами; под снегом stone
      W13-V volcanic_mountains: basalt-поверхность, magma_block вкраплениями
                              (noise gravel +-0.1), blackstone пятнами (noise surface),
                              подповерхность smooth_basalt/blackstone

Скрипт ИДЕМПОТЕНТЕН: сначала удаляет свои предыдущие вставки/ключи, потом применяет.
Запуск: python tools/w13_surface.py
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(BASE, "src", "main", "resources", "data", "minecraft",
                      "worldgen", "noise_settings", "overworld.json")

OUR_KEYS = ["betterbiomes:green_mountains", "betterbiomes:rocky_mountains",
            "betterbiomes:snowy_mountains", "betterbiomes:volcanic_mountains"]

S1A_SET = {"minecraft:windswept_hills", "minecraft:windswept_gravelly_hills",
           "minecraft:windswept_forest", "minecraft:meadow", "minecraft:grove",
           "minecraft:snowy_slopes", "minecraft:jagged_peaks", "minecraft:stony_peaks"}
S2_SET = {"minecraft:windswept_hills", "minecraft:windswept_gravelly_hills",
          "minecraft:windswept_forest", "minecraft:meadow", "minecraft:stony_peaks"}
ADD_TO_S1A = ["betterbiomes:rocky_mountains", "betterbiomes:green_mountains"]
ADD_TO_S2 = ["betterbiomes:rocky_mountains", "betterbiomes:green_mountains"]


# ---------------------------------------------------------------------------
def cond(if_true, then_run):
    return {"type": "minecraft:condition", "if_true": if_true, "then_run": then_run}


def biome_cond(names):
    return {"type": "minecraft:biome", "biome_is": list(names)}


def water_gate():
    return {"type": "minecraft:water", "offset": -1,
            "surface_depth_multiplier": 0, "add_stone_depth": False}


def stone_depth_floor(add_surface):
    return {"type": "minecraft:stone_depth", "offset": 0,
            "add_surface_depth": add_surface, "secondary_depth_range": 0,
            "surface_type": "floor"}


def noise_cond(noise, lo, hi):
    return {"type": "minecraft:noise_threshold", "noise": noise,
            "min_threshold": lo, "max_threshold": hi}


def block(name, props=None):
    st = {"Name": name}
    if props:
        st["Properties"] = props
    return {"type": "minecraft:block", "result_state": st}


def seq(*items):
    return {"type": "minecraft:sequence", "sequence": list(items)}


def steep():
    return {"type": "minecraft:steep"}


def rule_green():
    # трава + пятна coarse_dirt («подлесок») по surface-noise; под травой dirt
    return cond(biome_cond(["betterbiomes:green_mountains"]),
                cond(water_gate(),
                     seq(
                         cond(stone_depth_floor(False),
                              seq(cond(noise_cond("minecraft:surface", 0.55, 0.9),
                                       block("minecraft:coarse_dirt")),
                                   block("minecraft:grass_block", {"snowy": "false"}))),
                         cond(stone_depth_floor(True),
                              block("minecraft:dirt")))))


def rule_rocky():
    # камень + гравий-осыпи (тот же gravel-noise, что S1a/S1b волны 12)
    return cond(biome_cond(["betterbiomes:rocky_mountains"]),
                cond(water_gate(),
                     seq(
                         cond(stone_depth_floor(False),
                              seq(cond(noise_cond("minecraft:gravel", -0.22, 0.22),
                                       block("minecraft:gravel")),
                                   block("minecraft:stone"))),
                         cond(stone_depth_floor(True),
                              block("minecraft:stone")))))


def rule_snowy():
    # снег везде; steep -> packed_ice (ледяные обрывы, как vanilla frozen_peaks);
    # ледники packed_ice пятнами (noise [0.0,0.3] — шире, чем S3 у grove/slopes)
    return cond(biome_cond(["betterbiomes:snowy_mountains"]),
                cond(water_gate(),
                     seq(
                         cond(stone_depth_floor(False),
                              seq(cond(steep(), block("minecraft:packed_ice")),
                                   cond(noise_cond("minecraft:packed_ice", 0.0, 0.3),
                                        block("minecraft:packed_ice")),
                                   block("minecraft:snow_block"))),
                         cond(stone_depth_floor(True),
                              block("minecraft:stone")))))


def rule_volcanic():
    # basalt-поверхность; magma_block вкраплениями (gravel-noise +-0.1);
    # blackstone пятнами (surface-noise); второй слой smooth_basalt/blackstone
    return cond(biome_cond(["betterbiomes:volcanic_mountains"]),
                cond(water_gate(),
                     seq(
                         cond(stone_depth_floor(False),
                              seq(cond(noise_cond("minecraft:gravel", -0.1, 0.1),
                                       block("minecraft:magma_block")),
                                   cond(noise_cond("minecraft:surface", -0.9, -0.5),
                                        block("minecraft:blackstone")),
                                   block("minecraft:basalt"))),
                         cond(stone_depth_floor(True),
                              seq(cond(noise_cond("minecraft:surface", -0.9, -0.5),
                                       block("minecraft:blackstone")),
                                   block("minecraft:smooth_basalt"))))))


W13_RULES = [rule_green(), rule_rocky(), rule_snowy(), rule_volcanic()]


# ---------------------------------------------------------------------------
def strip_previous(sequence):
    """Удалить W13-правила (biome_is только из наших ключей) и наши ключи из S1a/S2."""
    kept = []
    for el in sequence:
        if_ = el.get("if_true") if el.get("type") == "minecraft:condition" else None
        names = if_.get("biome_is") if if_ and if_.get("type") == "minecraft:biome" else None
        if names and all(n.startswith("betterbiomes:") for n in names):
            continue  # чисто наше правило прошлой итерации — удалить целиком
        if names:
            new_names = [n for n in names if not n.startswith("betterbiomes:")]
            if new_names != names:
                if_["biome_is"] = new_names
        kept.append(el)
    return kept


def main():
    with open(TARGET, encoding="utf-8") as f:
        doc = json.load(f)
    top = doc["surface_rule"]["sequence"]
    # элемент above_preliminary_surface
    aps = None
    for el in top:
        if el.get("type") == "minecraft:condition" and \
           el.get("if_true", {}).get("type") == "minecraft:above_preliminary_surface":
            aps = el
            break
    if aps is None:
        print("above_preliminary_surface не найден!")
        return 1
    sequence = strip_previous(aps["then_run"]["sequence"])

    # найти S1a и S2 по ванильным наборам биомов, добавить наши ключи
    n_s1a = n_s2 = 0
    idx_s2 = None
    for i, el in enumerate(sequence):
        if_ = el.get("if_true", {})
        if if_.get("type") != "minecraft:biome":
            continue
        names = if_.get("biome_is", [])
        s = set(names)
        if s == S1A_SET:
            if_["biome_is"] = names + ADD_TO_S1A
            n_s1a += 1
        elif s == S2_SET:
            if_["biome_is"] = names + ADD_TO_S2
            n_s2 += 1
            idx_s2 = i
    if n_s1a != 1 or n_s2 != 1:
        print("ОШИБКА: S1a найдено %d, S2 найдено %d (ожидалось по 1)" % (n_s1a, n_s2))
        return 1
    # вставка W13-правил сразу после S2
    for k, rule in enumerate(W13_RULES):
        sequence.insert(idx_s2 + 1 + k, rule)

    aps["then_run"]["sequence"] = sequence
    with open(TARGET, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=2)
        f.write("\n")
    print("ok: S1a += %d, S2 += %d, W13-правил вставлено: %d (после S2, idx %d)"
          % (len(ADD_TO_S1A), len(ADD_TO_S2), len(W13_RULES), idx_s2 + 1))
    print("элементов в above_preliminary_surface:", len(sequence))
    return 0


if __name__ == "__main__":
    sys.exit(main())
