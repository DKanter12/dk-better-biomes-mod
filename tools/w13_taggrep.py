#!/usr/bin/env python3
"""Греп data-секции jar на упоминание тегов is_mountain/is_overworld и структуры dimension."""
import zipfile

JAR = r"C:\Users\1\IdeaProjects\dk-better-biomes-mod\.gradle\loom-cache\minecraftMaven\net\minecraft\minecraft-common-8884e5eff4\1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2\minecraft-common-8884e5eff4-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar"
NEEDLES = ["is_mountain", "is_overworld", "is_hill", "is_taiga"]
with zipfile.ZipFile(JAR) as z:
    for n in z.namelist():
        if not n.startswith("data/") or not n.endswith(".json"):
            continue
        txt = z.read(n).decode("utf-8", "replace")
        for nd in NEEDLES:
            if nd in txt and "tags/worldgen/biome/" + nd not in n:
                print(n, "->", nd)
