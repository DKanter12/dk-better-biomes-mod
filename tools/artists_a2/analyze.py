# -*- coding: utf-8 -*-
"""Analysis of vanilla base textures for artists_a2 (read-only on jar)."""
import io, zipfile, sys
from PIL import Image

JAR = r"C:\Users\1\IdeaProjects\dk-better-biomes-mod\.gradle\loom-cache\minecraftMaven\net\minecraft\minecraft-clientOnly-b7a764897f\1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2\minecraft-clientOnly-b7a764897f-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar"

BASES = ["rooted_dirt", "hanging_roots", "moss_block", "azalea_plant", "oak_leaves", "fern", "tall_grass_bottom"]

def load(name):
    with zipfile.ZipFile(JAR) as z:
        data = z.read("assets/minecraft/textures/block/%s.png" % name)
    return Image.open(io.BytesIO(data)).convert("RGBA")

for name in BASES:
    img = load(name)
    px = list(img.getdata())
    opaque = [p for p in px if p[3] > 0]
    colors = {}
    for p in opaque:
        colors[p] = colors.get(p, 0) + 1
    grey = all(abs(p[0]-p[1]) <= 1 and abs(p[1]-p[2]) <= 1 for p in opaque)
    print("== %s: %dx%d, opaque=%d, grey=%s, distinct=%d" % (name, img.width, img.height, len(opaque), grey, len(colors)))
    top = sorted(colors.items(), key=lambda kv: -kv[1])[:12]
    for c, n in top:
        print("   %s x%d" % (c, n))
    if name in ("fern", "tall_grass_bottom", "oak_leaves"):
        # alpha distribution
        alphas = sorted(set(p[3] for p in px))
        print("   alphas:", alphas)
