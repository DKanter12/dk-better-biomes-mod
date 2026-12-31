#!/usr/bin/env python3
"""Волна 13: извлечение ванильных worldgen-JSON из minecraft-common jar
в tools/w13_vanilla/jar/ (multi_noise parameter list, biomes-базы, теги).
Запуск: python tools/w13_extract.py
"""
import os
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JAR = os.path.join(BASE, ".gradle", "loom-cache", "minecraftMaven", "net", "minecraft",
                   "minecraft-common-8884e5eff4",
                   "1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2",
                   "minecraft-common-8884e5eff4-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar")
OUT = os.path.join(BASE, "tools", "w13_vanilla", "jar")

WANT = {
    "data/minecraft/worldgen/multi_noise_biome_source_parameter_list/overworld.json",
    "data/minecraft/worldgen/biome/meadow.json",
    "data/minecraft/worldgen/biome/stony_peaks.json",
    "data/minecraft/worldgen/biome/jagged_peaks.json",
    "data/minecraft/worldgen/biome/snowy_slopes.json",
    "data/minecraft/worldgen/biome/frozen_peaks.json",
    "data/minecraft/worldgen/biome/windswept_hills.json",
    "data/minecraft/worldgen/biome/badlands.json",
    "data/minecraft/worldgen/biome/grove.json",
    "data/minecraft/worldgen/biome/plains.json",
    "data/minecraft/tags/worldgen/biome/is_mountain.json",
    "data/minecraft/tags/worldgen/biome/is_overworld.json",
    "data/minecraft/tags/worldgen/biome/has_structure/mineshaft.json",
}

n = 0
with zipfile.ZipFile(JAR) as z:
    names = set(z.namelist())
    for name in WANT:
        if name not in names:
            print("MISSING:", name)
            continue
        dst = os.path.join(OUT, *name.split("/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as f:
            f.write(z.read(name))
        n += 1
        print("ok", name)
print("extracted", n)
