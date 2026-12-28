#!/usr/bin/env python3
"""Собирает контактные листы вариантов текстур.

Для каждого слота: 6 тайлов подряд = A1 A2 A3 B1 B2 B3 (художник А, художник Б).
Над каждым тайлом — номер варианта 1..6, слева от строки — номер слота 01..20.
"""
import os
import types
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OUT = os.path.join(HERE, "sheets")

# (slot, итоговое имя в текстурах, высота px, описание)
SLOTS = [
    ("grass_top_A", "lush_grass_top", 16, "Верх травяного блока №1 (сочный)"),
    ("grass_top_B", "dry_grass_top", 16, "Верх травяного блока №2 (сухой)"),
    ("grass_top_C", "mossy_grass_top", 16, "Верх травяного блока №3 (мшистый)"),
    ("grass_overlay_A", "lush_grass_side_overlay", 16, "Бахрома блока №1"),
    ("grass_overlay_B", "dry_grass_side_overlay", 16, "Бахрома блока №2"),
    ("grass_overlay_C", "mossy_grass_side_overlay", 16, "Бахрома блока №3"),
    ("tall_grass_lush", "lush_tall_grass", 16, "Высокая трава №1"),
    ("tall_grass_bushy", "bushy_tall_grass", 16, "Высокая трава №2 (кустистая)"),
    ("tall_grass_wild", "wild_tall_grass", 16, "Высокая трава №3 (дикая)"),
    ("lupine_pink", "pink_lupine", 32, "Розовый люпин"),
    ("lupine_violet", "violet_lupine", 32, "Фиолетовый люпин"),
    ("carpet_pink", "pink_flower_carpet_top", 16, "Розовый цветочный коврик"),
    ("carpet_white", "white_flower_carpet_top", 16, "Белый цветочный коврик"),
    ("wheat_sheaf", "wheat_sheaf", 16, "Сноп пшеницы"),
    ("log_side", "fallen_oak_log_side", 16, "Упавшее бревно — бок"),
    ("log_top", "fallen_oak_log_top", 16, "Упавшее бревно — верх (мох)"),
    ("log_leafy_top", "fallen_oak_log_leafy_top", 16, "Упавшее бревно — заросший верх"),
    ("log_end", "fallen_oak_log_end", 16, "Упавшее бревно — торец (кольца)"),
    ("apple_leaves", "apple_oak_leaves", 16, "Листва с яблоками"),
    ("roots", "oak_roots", 16, "Дубовые корни"),
]

ZOOM = 4
PAD = 8
BG = (168, 168, 168, 255)
CHECK = (150, 150, 150, 255)
# Как трава выглядит в игре на равнине (ванильный tint-цвет травы).
GRASS_TINT = (0x91, 0xBD, 0x59)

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

src = open(os.path.join(HERE, "gen_textures_v3.py"), encoding="utf-8").read()
cut = src.index("if __name__")
g = types.ModuleType("g")
g.__dict__["__file__"] = os.path.join(HERE, "gen_textures_v3.py")
exec(compile(src[:cut], "g", "exec"), g.__dict__)
read_png, write_png, canvas = g.read_png, g.write_png, g.canvas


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
                            py, pxx = y0 + gy * scale + sy, x + gx * scale + sx
                            if 0 <= py < len(img) and 0 <= pxx < len(img[0]):
                                img[py][pxx] = color
        x += 4 * scale


def blit_sprite(img, px, ox, oy, tint=None):
    for y, row in enumerate(px):
        for x, p in enumerate(row):
            if tint is not None and p[3] > 0:
                p = (p[0] * tint[0] // 255, p[1] * tint[1] // 255, p[2] * tint[2] // 255, p[3])
            for sy in range(ZOOM):
                for sx in range(ZOOM):
                    ty, tx = oy + y * ZOOM + sy, ox + x * ZOOM + sx
                    if p[3] >= 128:
                        img[ty][tx] = (p[0], p[1], p[2], 255)
                    else:
                        # шахматный фон под прозрачностью
                        par = ((tx // 8) + (ty // 8)) % 2
                        img[ty][tx] = BG if par == 0 else CHECK


def load_slot_variant(artists_root, slot, i):
    p = os.path.join(BASE, "tools", artists_root, "out", f"{slot}_v{i}.png")
    if not os.path.exists(p):
        return None
    return read_png(p)[2]


def main():
    os.makedirs(OUT, exist_ok=True)
    per_sheet = 4
    sheets = [SLOTS[i:i + per_sheet] for i in range(0, len(SLOTS), per_sheet)]
    produced = []
    for si, sheet in enumerate(sheets, 1):
        height = 40 + sum(sp[2] * ZOOM + 70 for sp in sheet) + 10
        width = 46 + 6 * (16 * ZOOM + PAD) + PAD
        img = canvas(width, height)
        for y in range(height):
            for x in range(width):
                img[y][x] = (245, 245, 245, 255)
        yy = 10
        for gi, (slot, final, hpx, desc) in enumerate(sheet):
            global_idx = (si - 1) * per_sheet + gi + 1
            draw_text(img, 10, yy + 4, f"{global_idx:02d}", scale=3)
            yy += 22
            for vi in range(1, 7):
                root = "artists_a" if vi <= 3 else "artists_b"
                local = vi if vi <= 3 else vi - 3
                px = load_slot_variant(root, slot, local)
                ox = 46 + (vi - 1) * (16 * ZOOM + PAD)
                draw_text(img, ox + 24, yy, str(vi), scale=2)
                if px is None:
                    tile = canvas(16, 16)
                    for row in tile:
                        for k in range(len(row)):
                            row[k] = (255, 0, 255, 255)
                    blit_sprite(img, tile, ox, yy + 12)
                else:
                    blit_sprite(img, px, ox, yy + 12, tint=GRASS_TINT if slot.startswith(("grass_top", "grass_overlay", "tall_grass")) else None)
            yy += hpx * ZOOM + 20
        name = f"sheet_{si}.png"
        write_png(os.path.join(OUT, name), width, height, img)
        produced.append((name, sheet))
    for name, sheet in produced:
        print(name)
        for slot, final, h, desc in sheet:
            print("   ", slot, "->", final, "|", desc)


if __name__ == "__main__":
    main()
