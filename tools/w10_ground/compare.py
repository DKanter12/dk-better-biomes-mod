# -*- coding: utf-8 -*-
"""
w10_ground — сравнительные листы (§7.2):
compare/<slot>.png       = [ванильный сосед | v1 | v2], зум x8 nearest,
                           шахматный фон под прозрачными px.
compare/<slot>_tile.png  = [v1 тайлинг 3x3 | v2 тайлинг 3x3], зум x4 —
                           проверка швов и ритма.
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
REF = os.path.join(HERE, "ref")
CMP = os.path.join(HERE, "compare")
os.makedirs(CMP, exist_ok=True)

# слот -> ванильный сосед
NEIGHBOR = {
    "grass_top_a": "grass_block_top.png",
    "grass_top_b": "grass_block_top.png",
    "grass_top_c": "grass_block_top.png",
    "grass_overlay_a": "grass_block_side_overlay.png",
    "grass_overlay_b": "grass_block_side_overlay.png",
    "grass_overlay_c": "grass_block_side_overlay.png",
    "fallen_oak_log_side": "oak_log.png",
    "fallen_oak_log_top": "oak_log.png",
    "fallen_oak_log_leafy_top": "oak_leaves.png",
    "fallen_oak_log_end": "oak_log_top.png",
    "oak_roots_side": "rooted_dirt.png",
    "oak_roots_top": "rooted_dirt.png",
    "apple_oak_leaves": "oak_leaves.png",
}
# слоты с тайл-листом
TILED = ["grass_top_a", "grass_top_b", "grass_top_c",
         "fallen_oak_log_side", "fallen_oak_log_top",
         "fallen_oak_log_leafy_top", "apple_oak_leaves"]

BG_LIGHT = (200, 200, 200, 255)
BG_DARK = (150, 150, 150, 255)

def checker(w, h, cell=8):
    bg = Image.new("RGBA", (w, h))
    px = bg.load()
    for y in range(h):
        for x in range(w):
            px[x, y] = BG_LIGHT if ((x // cell) + (y // cell)) % 2 == 0 else BG_DARK
    return bg

def zoom(img, k):
    return img.resize((img.width * k, img.height * k), Image.NEAREST)

def panel(img, k):
    z = zoom(img.convert("RGBA"), k)
    bg = checker(z.width, z.height, 8 * k if k >= 4 else 8)
    bg.alpha_composite(z)
    return bg

def hstack(panels, gap=8, gapcolor=(60, 60, 60, 255)):
    w = sum(p.width for p in panels) + gap * (len(panels) - 1)
    h = max(p.height for p in panels)
    sheet = Image.new("RGBA", (w, h), gapcolor)
    x = 0
    for p in panels:
        sheet.paste(p, (x, 0))
        x += p.width + gap
    return sheet

def main():
    for slot, nb in NEIGHBOR.items():
        ref = Image.open(os.path.join(REF, nb))
        v1 = Image.open(os.path.join(OUT, slot + "_v1.png"))
        v2 = Image.open(os.path.join(OUT, slot + "_v2.png"))
        sheet = hstack([panel(ref, 8), panel(v1, 8), panel(v2, 8)])
        p = os.path.join(CMP, slot + ".png")
        sheet.save(p)
        print("saved", p, sheet.size)
    for slot in TILED:
        v1 = Image.open(os.path.join(OUT, slot + "_v1.png"))
        v2 = Image.open(os.path.join(OUT, slot + "_v2.png"))
        t1 = Image.new("RGBA", (48, 48))
        t2 = Image.new("RGBA", (48, 48))
        for ty in range(3):
            for tx in range(3):
                t1.paste(v1, (tx * 16, ty * 16))
                t2.paste(v2, (tx * 16, ty * 16))
        sheet = hstack([panel(t1, 4), panel(t2, 4)])
        p = os.path.join(CMP, slot + "_tile.png")
        sheet.save(p)
        print("saved", p, sheet.size)

if __name__ == "__main__":
    main()
