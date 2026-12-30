#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Волна 10 — РАСТЕНИЯ (АГЕНТ №3). Извлечение ванильных референсов из clientOnly-jar
в tools/w10_plants/ref/ (только чтение jar, копирование байт-в-байт)."""
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(HERE))
REF = os.path.join(HERE, "ref")
CLIENT_JAR = os.path.join(
    BASE, ".gradle", "loom-cache", "minecraftMaven", "net", "minecraft",
    "minecraft-clientOnly-b7a764897f",
    "1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2",
    "minecraft-clientOnly-b7a764897f-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar")

WANTED = [
    "block/grass.png",
    "block/fern.png",
    "block/tall_grass_bottom.png",
    "block/allium.png",
    "block/lilac_top.png",
    "block/lilac_bottom.png",
    "block/pink_petals.png",
    "block/wheat_stage7.png",
    "block/azalea_plant.png",
    "block/oak_leaves.png",
    "block/oak_log.png",        # тёмно-бурые тона для перевязи снопа
    "block/oxeye_daisy.png",    # белая палитра carpet_white_top
]

os.makedirs(REF, exist_ok=True)
with zipfile.ZipFile(CLIENT_JAR) as z:
    for w in WANTED:
        entry = "assets/minecraft/textures/" + w
        out = os.path.join(REF, os.path.basename(w))
        with z.open(entry) as src, open(out, "wb") as dst:
            dst.write(src.read())
        print("ref/" + os.path.basename(w))
print("OK", len(WANTED), "файлов")
