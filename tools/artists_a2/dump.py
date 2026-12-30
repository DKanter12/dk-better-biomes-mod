# -*- coding: utf-8 -*-
"""ASCII dump of base textures for composition design."""
import io, zipfile, sys
from PIL import Image

JAR = r"C:\Users\1\IdeaProjects\dk-better-biomes-mod\.gradle\loom-cache\minecraftMaven\net\minecraft\minecraft-clientOnly-b7a764897f\1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2\minecraft-clientOnly-b7a764897f-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar"

def load(name):
    with zipfile.ZipFile(JAR) as z:
        return Image.open(io.BytesIO(z.read("assets/minecraft/textures/block/%s.png" % name))).convert("RGBA")

def dump(name, mode="alpha"):
    img = load(name)
    print("== %s (%s)" % (name, mode))
    for y in range(img.height):
        row = ""
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a == 0:
                row += "."
            elif mode == "alpha":
                row += "#"
            else:
                lum = (r + g + b) // 3
                row += " .:-=+*#%@"[min(9, lum * 10 // 256)]
        print("%2d %s" % (y, row))

for n in sys.argv[1:]:
    if ":" in n:
        nm, md = n.split(":")
        dump(nm, md)
    else:
        dump(n)
