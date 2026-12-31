#!/usr/bin/env python3
"""Волна 13: доп. извлечение — dimension/overworld.json + декомпиляция MultiNoiseBiomeSource, Climate."""
import os
import subprocess
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JAR = os.path.join(BASE, ".gradle", "loom-cache", "minecraftMaven", "net", "minecraft",
                   "minecraft-common-8884e5eff4",
                   "1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2",
                   "minecraft-common-8884e5eff4-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar")
OUT = os.path.join(BASE, "tools", "w13_vanilla", "jar")
CLS_DIR = os.path.join(BASE, "tools", "w13_vanilla", "classes")
OUT_DIR = os.path.join(BASE, "tools", "w13_vanilla", "decomp")
VF = os.path.join(BASE, "tools", "vineflower.jar")

WANT_JSON = [
    "data/minecraft/worldgen/dimension/overworld.json",
    "data/minecraft/worldgen/dimension_type/overworld.json",
    "data/minecraft/worldgen/noise_router/overworld.json",
]
WANT_CLS = [
    "net/minecraft/world/level/biome/MultiNoiseBiomeSource",
    "net/minecraft/world/level/levelgen/NoiseBasedChunkGenerator",
    "net/minecraft/world/level/levelgen/NoiseGeneratorSettings",
]

os.makedirs(CLS_DIR, exist_ok=True)
with zipfile.ZipFile(JAR) as z:
    names = z.namelist()
    for name in WANT_JSON:
        if name in names:
            dst = os.path.join(OUT, *name.split("/"))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, "wb") as f:
                f.write(z.read(name))
            print("json ok", name)
        else:
            print("json MISSING", name)
    for prefix in WANT_CLS:
        for n in names:
            if n.startswith(prefix) and n.endswith(".class"):
                z.extract(n, CLS_DIR)
                print("cls ok", n)

r = subprocess.run(["java", "-jar", VF, "--decompile-generics=1", CLS_DIR, OUT_DIR],
                   capture_output=True, text=True)
print("vineflower rc", r.returncode)
