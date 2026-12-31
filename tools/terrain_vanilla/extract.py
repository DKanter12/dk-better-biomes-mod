#!/usr/bin/env python3
"""Извлечение ванильных worldgen-JSON из minecraft-common jar в tools/terrain_vanilla/jar/.
Запуск: python tools/terrain_vanilla/extract.py
"""
import os
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
JAR = os.path.join(BASE, ".gradle", "loom-cache", "minecraftMaven", "net", "minecraft",
                   "minecraft-common-8884e5eff4",
                   "1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2",
                   "minecraft-common-8884e5eff4-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jar")

WANT_PREFIXES = (
    "data/minecraft/worldgen/noise_settings/",
    "data/minecraft/worldgen/density_function/overworld/",
    "data/minecraft/worldgen/configured_carver/",
    "data/minecraft/worldgen/world_preset/",
    "data/minecraft/worldgen/dimension/",
)
WANT_BIOMES = {
    "windswept_hills", "windswept_gravelly_hills", "windswept_forest",
    "meadow", "grove", "snowy_slopes", "jagged_peaks", "frozen_peaks",
    "stony_peaks", "snowy_plains", "ice_spikes", "frozen_river",
    "windswept_savanna", "stony_shore", "cherry_grove", "snowy_taiga", "taiga",
}

n = 0
with zipfile.ZipFile(JAR) as z:
    for name in z.namelist():
        if not name.startswith("data/minecraft/worldgen/") or name.endswith("/"):
            continue
        take = any(name.startswith(p) for p in WANT_PREFIXES)
        if name.startswith("data/minecraft/worldgen/biome/"):
            stem = os.path.basename(name)[:-5]
            take = stem in WANT_BIOMES
        if not take:
            continue
        dst = os.path.join(OUT, *name.split("/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with z.open(name) as src, open(dst, "wb") as f:
            f.write(src.read())
        n += 1
print("extracted", n, "files to", OUT)
