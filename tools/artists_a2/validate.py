# -*- coding: utf-8 -*-
"""Независимая валидация out/*.png: размер, режим, альфа, RGB прозрачных, палитра ⊆ разрешённой."""
import io, os, sys, zipfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
JAR = (r"C:\Users\1\IdeaProjects\dk-better-biomes-mod\.gradle\loom-cache\minecraftMaven"
       r"\net\minecraft\minecraft-clientOnly-b7a764897f"
       r"\1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2"
       r"\minecraft-clientOnly-b7a764897f-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar")

def load(name):
    with zipfile.ZipFile(JAR) as z:
        return Image.open(io.BytesIO(z.read("assets/minecraft/textures/block/%s.png" % name))).convert("RGBA")

def pal(img):
    return {img.getpixel((x, y))[:3] for y in range(16) for x in range(16) if img.getpixel((x, y))[3]}

def bake(c, t):
    return tuple((c[i] * t[i] + 127) // 255 for i in range(3))

RD, HR, MS, AZ = pal(load("rooted_dirt")), pal(load("hanging_roots")), pal(load("moss_block")), pal(load("azalea_plant"))
OAK, FERN, TGB = pal(load("oak_leaves")), pal(load("fern")), pal(load("tall_grass_bottom"))
LEAF, GRASS = (0x77, 0xAB, 0x2F), (0x91, 0xBD, 0x59)
BOAK = {bake(c, LEAF) for c in OAK}
BFERN = {bake(c, LEAF) for c in FERN}
BTGB = {bake(c, GRASS) for c in TGB}

ALLOWED = {
    "roots_side_v1": RD | HR,          "roots_side_v2": RD | HR,          "roots_side_v3": RD | HR | MS,
    "roots_top_v1": RD | HR,           "roots_top_v2": RD | HR,           "roots_top_v3": RD | HR,
    "leafy_shrub_v1": AZ,              "leafy_shrub_v2": AZ,              "leafy_shrub_v3": AZ | BOAK,
    "wild_shrub_v1": BFERN,            "wild_shrub_v2": BFERN | BTGB,     "wild_shrub_v3": BFERN | BTGB,
}
MIN_OPAQUE = {"roots_side": 256, "roots_top": 256, "leafy_shrub": 100, "wild_shrub": 80}

fail = False
for key, allowed in ALLOWED.items():
    path = os.path.join(OUT, key + ".png")
    if not os.path.exists(path):
        print("[MISS] %s" % path); fail = True; continue
    img = Image.open(path); img.load()
    errs = []
    if img.mode != "RGBA": errs.append("mode=%s" % img.mode)
    if img.size != (16, 16): errs.append("size=%s" % (img.size,))
    rgba = img.convert("RGBA")
    nopaque = 0; used = set()
    for y in range(16):
        for x in range(16):
            r, g, b, a = rgba.getpixel((x, y))
            if a == 0:
                if (r, g, b) != (0, 0, 0): errs.append("transparent rgb=(%d,%d,%d) @(%d,%d)" % (r, g, b, x, y))
            elif a != 255:
                errs.append("alpha=%d @(%d,%d)" % (a, x, y))
            else:
                nopaque += 1; used.add((r, g, b))
    extra = used - allowed
    if extra: errs.append("bad colors: %s" % sorted(extra))
    slot = key.rsplit("_v", 1)[0]
    if nopaque < MIN_OPAQUE[slot]: errs.append("too few opaque: %d" % nopaque)
    print("[%s] %-20s opaque=%3d used_colors=%2d/%2d" % ("FAIL" if errs else "OK", key + ".png", nopaque, len(used), len(allowed)))
    for e in errs: print("   !! %s" % e); fail = True
sys.exit(1 if fail else 0)
