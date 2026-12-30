#!/usr/bin/env python3
"""Контактный лист волны 7: 4 слота x 6 вариантов (A1-3, B1-3)."""
import os
import types

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OUT = os.path.join(HERE, "sheets7")

SLOTS = [
    ("roots_side", "oak_roots_side", 16, "Корневой блок — бок"),
    ("roots_top", "oak_roots_top", 16, "Корневой блок — верх"),
    ("leafy_shrub", "leafy_shrub", 16, "Лиственный кустик"),
    ("wild_shrub", "wild_shrub", 16, "Дикий кустик"),
]

ZOOM = 6
PAD = 10
BG = (168, 168, 168, 255)
CHECK = (150, 150, 150, 255)

src = open(os.path.join(HERE, "gen_textures_v3.py"), encoding="utf-8").read()
g = types.ModuleType("g")
g.__dict__["__file__"] = os.path.join(HERE, "gen_textures_v3.py")
exec(compile(src[:src.index("if __name__")], "g", "exec"), g.__dict__)
read_png, write_png, canvas = g.read_png, g.write_png, g.canvas

FONT = {
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"],
    "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"],
    "7": ["111", "001", "001", "001", "001"],
    "8": ["111", "101", "111", "101", "111"],
    "9": ["111", "101", "111", "001", "111"],
}


def draw_text(img, x0, y0, text, scale=2, color=(15, 15, 15, 255)):
    x = x0
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is None:
            x += 4 * scale
            continue
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    for sy in range(scale):
                        for sx in range(scale):
                            py, px = y0 + gy * scale + sy, x + gx * scale + sx
                            if 0 <= py < len(img) and 0 <= px < len(img[0]):
                                img[py][px] = color
        x += 4 * scale


def blit(img, px, ox, oy):
    for y, row in enumerate(px):
        for x, p in enumerate(row):
            for sy in range(ZOOM):
                for sx in range(ZOOM):
                    ty, tx = oy + y * ZOOM + sy, ox + x * ZOOM + sx
                    if p[3] >= 128:
                        img[ty][tx] = (p[0], p[1], p[2], 255)
                    else:
                        par = ((tx // 12) + (ty // 12)) % 2
                        img[ty][tx] = BG if par == 0 else CHECK


def main():
    os.makedirs(OUT, exist_ok=True)
    tile = 16 * ZOOM
    width = 46 + 6 * (tile + PAD) + PAD
    height = 30 + sum(sp[2] * ZOOM + 70 for sp in SLOTS)
    img = canvas(width, height)
    for row in img:
        for x in range(width):
            row[x] = (245, 245, 245, 255)
    yy = 12
    for gi, (slot, final, hpx, desc) in enumerate(SLOTS, 1):
        draw_text(img, 10, yy + 6, f"{gi:02d}", scale=3)
        yy += 26
        for vi in range(1, 7):
            root = "artists_a2" if vi <= 3 else "artists_b2"
            local = vi if vi <= 3 else vi - 3
            path = os.path.join(BASE, "tools", root, "out", f"{slot}_v{local}.png")
            ox = 46 + (vi - 1) * (tile + PAD)
            draw_text(img, ox + tile // 2 - 6, yy, str(vi), scale=2)
            if os.path.exists(path):
                blit(img, read_png(path)[2], ox, yy + 16)
            else:
                miss = canvas(16, 16)
                for r in miss:
                    for k in range(16):
                        r[k] = (255, 0, 255, 255)
                blit(img, miss, ox, yy + 16)
        yy += hpx * ZOOM + 40
    write_png(os.path.join(OUT, "sheet7.png"), width, height, img)
    print("sheet7.png", width, "x", height)
    for gi, (slot, final, hpx, desc) in enumerate(SLOTS, 1):
        print(f"  {gi:02d} {slot} -> {final} | {desc}")


if __name__ == "__main__":
    main()
