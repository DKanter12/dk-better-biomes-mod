#!/usr/bin/env python3
"""Волна 7: механические текстуры-ЗАГЛУШКИ (художники заменят их вариантами позже).

- block/oak_roots_side.png  = ванильный rooted_dirt.png как есть (из clientOnly jar)
- block/oak_roots_top.png   = ванильный rooted_dirt.png как есть
- block/leafy_shrub.png     = ванильный azalea_plant.png как есть (cross азалии, уже зелёный)
- block/wild_shrub.png      = ванильный fern.png (серый, tinted) × запечённый зелёный #77AB2F
- block/pink_lupine_top.png / violet_lupine_top.png = верхние 16 строк 16x32 люпина
  (иконка предмета, как у ванильных двойных растений)
"""
import io
import os
import zipfile

from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(BASE, "src", "main", "resources", "assets", "betterbiomes", "textures", "block")
VANILLA_REF = os.path.join(BASE, "tools", "vanilla_ref")
JAR = os.path.join(BASE, ".gradle", "loom-cache", "minecraftMaven", "net", "minecraft",
                   "minecraft-clientOnly-8884e5eff4",
                   "1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2",
                   "minecraft-clientOnly-8884e5eff4-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar")


def from_jar(entry, out_name):
    with zipfile.ZipFile(JAR) as z:
        data = z.read(entry)
    im = Image.open(io.BytesIO(data)).convert("RGBA")
    out = os.path.join(TEX, out_name)
    im.save(out)
    print(out, im.size)


def multiply(img, rgb):
    r, g, b = rgb
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            pr, pg, pb, pa = px[x, y]
            px[x, y] = (pr * r // 255, pg * g // 255, pb * b // 255, pa)
    return img


def main():
    os.makedirs(TEX, exist_ok=True)

    # 1) Корни-куб: ванильный rooted_dirt как есть (side и top).
    from_jar("assets/minecraft/textures/block/rooted_dirt.png", "oak_roots_side.png")
    from_jar("assets/minecraft/textures/block/rooted_dirt.png", "oak_roots_top.png")

    # 2) Лиственный кустик: cross азалии (уже запечённо-зелёный, не tinted).
    from_jar("assets/minecraft/textures/block/azalea_plant.png", "leafy_shrub.png")

    # 3) Дикий кустик: серый ванильный fern × #77AB2F.
    fern = Image.open(os.path.join(VANILLA_REF, "fern.png")).convert("RGBA")
    # Проверка: fern действительно серый (R≈G≈B)?
    opaque = [p for p in list(fern.getdata()) if p[3] > 0]
    gray = all(max(p[0], p[1], p[2]) - min(p[0], p[1], p[2]) <= 8 for p in opaque)
    print("fern is gray:", gray, "(opaque px: %d)" % len(opaque))
    wild = multiply(fern.copy(), (0x77, 0xAB, 0x2F))
    out = os.path.join(TEX, "wild_shrub.png")
    wild.save(out)
    print(out, wild.size)

    # 4) Иконки люпинов: верхние 16 строк 16x32 (как item у ванильных double plants).
    for name in ("pink_lupine", "violet_lupine"):
        im = Image.open(os.path.join(TEX, name + ".png")).convert("RGBA")
        assert im.size == (16, 32), (name, im.size)
        top = im.crop((0, 0, 16, 16))
        out = os.path.join(TEX, name + "_top.png")
        top.save(out)
        print(out, top.size)


if __name__ == "__main__":
    main()
