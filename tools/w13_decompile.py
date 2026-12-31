#!/usr/bin/env python3
"""Волна 13: извлечь классы climate-пресета из jar и декомпилировать vineflower.
Запуск: python tools/w13_decompile.py
"""
import os
import subprocess
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JAR = os.path.join(BASE, ".gradle", "loom-cache", "minecraftMaven", "net", "minecraft",
                   "minecraft-common-8884e5eff4",
                   "1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2",
                   "minecraft-common-8884e5eff4-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar")
CLS_DIR = os.path.join(BASE, "tools", "w13_vanilla", "classes")
OUT_DIR = os.path.join(BASE, "tools", "w13_vanilla", "decomp")
VF = os.path.join(BASE, "tools", "vineflower.jar")
JAVAP = r"C:\Program Files\Java\jdk-19\bin\javap.exe"

PREFIXES = ("net/minecraft/world/level/biome/OverworldBiomeBuilder",
            "net/minecraft/world/level/biome/MultiNoiseBiomeSourceParameterList",
            "net/minecraft/world/level/biome/Climate")

os.makedirs(CLS_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)
with zipfile.ZipFile(JAR) as z:
    names = [n for n in z.namelist() if any(n.startswith(p) for p in PREFIXES)]
    for n in names:
        z.extract(n, CLS_DIR)
        print("extracted", n)

r = subprocess.run(["java", "-jar", VF, "--decompile-generics=1", CLS_DIR, OUT_DIR],
                   capture_output=True, text=True)
print("vineflower rc", r.returncode)
print(r.stdout[-500:] if r.stdout else "")
print(r.stderr[-500:] if r.stderr else "")
for root, _, files in os.walk(OUT_DIR):
    for f in files:
        print(os.path.join(root, f))
