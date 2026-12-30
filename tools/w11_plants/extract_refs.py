#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Волна 11 — РАСТЕНИЯ (агент-текстурщик). Извлечение ванильных референсов из
clientOnly-jar в tools/w11_plants/ref/ (только чтение jar, копирование байт-в-байт)."""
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
    "block/dandelion.png",
    "block/sunflower_front.png",
    "block/sweet_berry_bush_stage0.png",
    "block/sweet_berry_bush_stage1.png",
    "block/sweet_berry_bush_stage2.png",
    "block/sweet_berry_bush_stage3.png",
    "item/sweet_berries.png",
    "item/apple.png",
    "block/oak_leaves.png",
    "block/grass.png",
    # дополнительные источники тонов (палитры ТЗ волны 11):
    "block/sunflower_back.png",   # тёмно-жёлтые/охристые тона rodziny подсолнуха
    "block/dead_bush.png",        # желтовато-зелёные/коричневатые тона leaf_litter
    "block/oak_log.png",          # коричневые тона leaf_litter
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
