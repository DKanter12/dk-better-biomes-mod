# -*- coding: utf-8 -*-
"""w11_ground: извлечение ванильных референсов из clientOnly jar."""
import zipfile, os
from PIL import Image

JAR = r"C:\Users\1\IdeaProjects\dk-better-biomes-mod\.gradle\loom-cache\minecraftMaven\net\minecraft\minecraft-clientOnly-b7a764897f\1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2\minecraft-clientOnly-b7a764897f-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar"
HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "ref")

ASSETS = [
    "assets/minecraft/textures/block/dirt.png",
    "assets/minecraft/textures/block/oak_leaves.png",
    "assets/minecraft/textures/item/apple.png",
    "assets/minecraft/textures/block/grass_block_top.png",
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
        img = Image.open(out)
        print(os.path.basename(a), img.size, img.mode)
print("done")
