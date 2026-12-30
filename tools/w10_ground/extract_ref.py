# -*- coding: utf-8 -*-
"""w10_ground: извлечение ванильных референсов из clientOnly jar + статистика палитр."""
import zipfile, os, sys
from collections import Counter
from PIL import Image

JAR = r"C:\Users\1\IdeaProjects\dk-better-biomes-mod\.gradle\loom-cache\minecraftMaven\net\minecraft\minecraft-clientOnly-b7a764897f\1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2\minecraft-clientOnly-b7a764897f-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar"
HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "ref")

ASSETS = [
    "assets/minecraft/textures/block/grass_block_top.png",
    "assets/minecraft/textures/block/grass_block_side_overlay.png",
    "assets/minecraft/textures/block/oak_log.png",
    "assets/minecraft/textures/block/oak_log_top.png",
    "assets/minecraft/textures/block/oak_leaves.png",
    "assets/minecraft/textures/block/rooted_dirt.png",
    "assets/minecraft/textures/block/moss_block.png",
    "assets/minecraft/textures/item/apple.png",
]

os.makedirs(REF, exist_ok=True)
with zipfile.ZipFile(JAR) as z:
    names = set(z.namelist())
    for a in ASSETS:
        if a not in names:
            print("MISSING:", a)
            continue
        out = os.path.join(REF, os.path.basename(a))
        with z.open(a) as f, open(out, "wb") as g:
            g.write(f.read())
        img = Image.open(out).convert("RGBA")
        px = list(img.getdata())
        opaque = [p for p in px if p[3] > 0]
        trans = len(px) - len(opaque)
        c = Counter(p for p in opaque)
        print("=" * 70)
        print(os.path.basename(a), img.size, "| opaque:", len(opaque), "| transparent:", trans,
              "| alpha values:", sorted(set(p[3] for p in px)))
        print("unique opaque colors:", len(c))
        for col, n in c.most_common():
            print("   #%02X%02X%02X a=%3d  %4d px (%4.1f%%)" % (col[0], col[1], col[2], col[3], n, 100.0 * n / len(px)))
print("done")
