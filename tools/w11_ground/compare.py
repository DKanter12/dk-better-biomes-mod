# -*- coding: utf-8 -*-
"""
w11_ground — сравнительные листы (ТЗ):
compare/<slot>.png = [база (dirt или oak_leaves ЗАПЕЧЁННЫЙ) | v1 | v2] зум x8
                     + ряд тайлингов 3x3 зум x4 (для trampled/flowering tops
                     и apple_oak_leaves). Шахматный фон под прозрачными px.
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
REF = os.path.join(HERE, "ref")
CMP = os.path.join(HERE, "compare")
os.makedirs(CMP, exist_ok=True)

TINT = (119, 171, 47)
SLOTS = ["apple_oak_leaves", "trampled_dirt_top", "trampled_dirt_side",
         "flowering_dirt_top", "flowering_dirt_side"]
TILED = ["apple_oak_leaves", "trampled_dirt_top", "flowering_dirt_top"]

BG_LIGHT = (200, 200, 200, 255)
BG_DARK = (150, 150, 150, 255)


def bake(c):
    return tuple(c[i] * TINT[i] // 255 for i in range(3))


def baked_leaves():
    src = Image.open(os.path.join(REF, "oak_leaves.png")).convert("RGBA")
    img = Image.new("RGBA", (16, 16))
    s, d = src.load(), img.load()
    for y in range(16):
        for x in range(16):
            c = s[x, y]
            d[x, y] = c if c[3] == 0 else bake(c[:3]) + (255,)
    return img


def base_for(slot):
    if slot == "apple_oak_leaves":
        return baked_leaves()
    return Image.open(os.path.join(REF, "dirt.png")).convert("RGBA")


def checker(w, h, cell=8):
    bg = Image.new("RGBA", (w, h))
    px = bg.load()
    for y in range(h):
        for x in range(w):
            px[x, y] = BG_LIGHT if ((x // cell) + (y // cell)) % 2 == 0 else BG_DARK
    return bg


def panel(img, k):
    z = img.convert("RGBA").resize((img.width * k, img.height * k), Image.NEAREST)
    bg = checker(z.width, z.height, 8 * k)
    bg.alpha_composite(z)
    return bg


def tile3(img):
    t = Image.new("RGBA", (48, 48))
    for ty in range(3):
        for tx in range(3):
            t.paste(img, (tx * 16, ty * 16))
    return t


GAP = 8
GAPC = (60, 60, 60, 255)
COLW = 192  # ширина колонки = панель тайлинга z4 (48*4)


def cell_in_col(panel_img):
    """Панель z8 (128px) — по центру колонки 192px."""
    c = Image.new("RGBA", (COLW, panel_img.height), GAPC)
    c.paste(panel_img, ((COLW - panel_img.width) // 2, 0))
    return c


def main():
    for slot in SLOTS:
        base = base_for(slot)
        v1 = Image.open(os.path.join(OUT, slot + "_v1.png"))
        v2 = Image.open(os.path.join(OUT, slot + "_v2.png"))
        row1 = [cell_in_col(panel(base, 8)), cell_in_col(panel(v1, 8)),
                cell_in_col(panel(v2, 8))]
        rows = [row1]
        if slot in TILED:
            rows.append([panel(tile3(base), 4), panel(tile3(v1), 4), panel(tile3(v2), 4)])
        widths = [COLW * 3 + GAP * 2]
        h = sum(r[0].height for r in rows) + GAP * (len(rows) - 1)
        sheet = Image.new("RGBA", (widths[0], h), GAPC)
        y = 0
        for r in rows:
            x = 0
            for cellp in r:
                sheet.paste(cellp, (x, y))
                x += COLW + GAP
            y += r[0].height + GAP
        p = os.path.join(CMP, slot + ".png")
        sheet.save(p)
        print("saved", p, sheet.size)


if __name__ == "__main__":
    main()
