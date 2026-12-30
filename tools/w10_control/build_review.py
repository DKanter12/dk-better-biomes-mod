# -*- coding: utf-8 -*-
"""АГЕНТ №6 (художественный контроль, волна 10): обзорные листы.
Чужие папки — только чтение; всё пишется в tools/w10_control/.
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\1\IdeaProjects\dk-better-biomes-mod"
CTRL = os.path.join(ROOT, "tools", "w10_control")
GND = os.path.join(ROOT, "tools", "w10_ground")
PLT = os.path.join(ROOT, "tools", "w10_plants")
os.makedirs(CTRL, exist_ok=True)

FONT = ImageFont.load_default()
BG = (245, 245, 245, 255)
CHK_A = (150, 150, 150)
CHK_B = (104, 104, 104)


def load(p):
    return Image.open(p).convert("RGBA")


def gref(n):
    return load(os.path.join(GND, "ref", n))


def pref(n):
    return load(os.path.join(PLT, "ref", n))


def gout(slot, v):
    return load(os.path.join(GND, "out", "%s_%s.png" % (slot, v)))


def pout(slot, v):
    return load(os.path.join(PLT, "out", "%s_%s.png" % (slot, v)))


def bake(img, tint=(0x77, 0xAB, 0x2F)):
    out = Image.new("RGBA", img.size)
    px, ox = img.load(), out.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a:
                ox[x, y] = (round(r * tint[0] / 255), round(g * tint[1] / 255),
                            round(b * tint[2] / 255), a)
            else:
                ox[x, y] = (0, 0, 0, 0)
    return out


def paste_zoomed(canvas, src_img, x, y, zoom, checker=True):
    w, h = src_img.size
    if checker:
        for py in range(h):
            for px in range(w):
                for sy in range(zoom):
                    for sx in range(zoom):
                        c = CHK_A if ((px + py) % 2 == 0) else CHK_B
                        canvas.putpixel((x + px * zoom + sx, y + py * zoom + sy), c + (255,))
    big = src_img.resize((w * zoom, h * zoom), Image.NEAREST)
    canvas.alpha_composite(big, (x, y))
    d = ImageDraw.Draw(canvas)
    d.rectangle([x - 1, y - 1, x + w * zoom, y + h * zoom], outline=(30, 30, 30, 255))
    return w * zoom, h * zoom


def make_sheet(path, rows, zoom, title=None):
    lab_w = 170
    cap_h = 14
    gap = 8
    row_hs = [max(im.height for _, im in cells) * zoom + 2 + cap_h for _, cells in rows]
    ncol = max(len(r[1]) for r in rows)
    col_ws = []
    for ci in range(ncol):
        mw = 16
        for _, cells in rows:
            if ci < len(cells):
                mw = max(mw, cells[ci][1].width)
        col_ws.append(mw * zoom + 2)
    w = lab_w + sum(col_ws) + gap * (ncol + 1)
    h = sum(row_hs) + gap * (len(rows) + 1) + (18 if title else 0)
    canvas = Image.new("RGBA", (w, h), BG)
    d = ImageDraw.Draw(canvas)
    y0 = gap
    if title:
        d.text((gap, 3), title, font=FONT, fill=(0, 0, 0, 255))
        y0 += 18
    ry = y0
    for ri, (label, cells) in enumerate(rows):
        d.text((6, ry + row_hs[ri] // 2), label, font=FONT, fill=(0, 0, 0, 255))
        cx = lab_w + gap
        for ci, (cap, img) in enumerate(cells):
            paste_zoomed(canvas, img, cx, ry, zoom)
            d.text((cx, ry + img.height * zoom + 3), cap, font=FONT, fill=(60, 60, 60, 255))
            cx += col_ws[ci] + gap
        ry += row_hs[ri] + gap
    canvas.convert("RGB").save(path)
    print("sheet:", os.path.basename(path), canvas.size)


def tile3(img):
    big = Image.new("RGBA", (img.width * 3, img.height * 3))
    for ty in range(3):
        for tx in range(3):
            big.paste(img, (tx * img.width, ty * img.height), img)
    return big


def strip3(img):
    big = Image.new("RGBA", (img.width * 3, img.height))
    for tx in range(3):
        big.paste(img, (tx * img.width, 0), img)
    return big


def align_top_32(img16):
    """16x16 сосед → панель 16x32, выровнен вверх (для люпинов)."""
    panel = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    panel.paste(img16, (0, 0), img16)
    return panel


def main():
    Z = 8
    oak_baked = bake(gref("oak_leaves.png"))
    fern_baked = bake(pref("fern.png"))

    # ---- 1. ground: травяные верха + оверлеи
    rows = []
    for s in ("grass_top_a", "grass_top_b", "grass_top_c"):
        rows.append((s, [("grass_block_top", gref("grass_block_top.png")),
                         ("v1", gout(s, "v1")), ("v2", gout(s, "v2"))]))
    for s in ("grass_overlay_a", "grass_overlay_b", "grass_overlay_c"):
        rows.append((s, [("grass_side_overlay", gref("grass_block_side_overlay.png")),
                         ("v1", gout(s, "v1")), ("v2", gout(s, "v2"))]))
    make_sheet(os.path.join(CTRL, "review_ground_grass.png"), rows, Z,
               "w10_ground: tinted-grass tops + side overlays (gray form)")

    # ---- 2. ground: брёвна
    rows = [("fallen_oak_log_side", [("oak_log", gref("oak_log.png")),
                                     ("v1", gout("fallen_oak_log_side", "v1")),
                                     ("v2", gout("fallen_oak_log_side", "v2"))]),
            ("fallen_oak_log_top", [("oak_log_top+moss", gref("oak_log_top.png")),
                                    ("v1", gout("fallen_oak_log_top", "v1")),
                                    ("v2", gout("fallen_oak_log_top", "v2"))]),
            ("fallen_oak_log_leafy_top", [("oak_log_top", gref("oak_log_top.png")),
                                          ("v1", gout("fallen_oak_log_leafy_top", "v1")),
                                          ("v2", gout("fallen_oak_log_leafy_top", "v2"))]),
            ("fallen_oak_log_end", [("oak_log_top", gref("oak_log_top.png")),
                                    ("v1", gout("fallen_oak_log_end", "v1")),
                                    ("v2", gout("fallen_oak_log_end", "v2"))])]
    make_sheet(os.path.join(CTRL, "review_ground_logs.png"), rows, Z,
               "w10_ground: fallen oak log family")

    # ---- 3. ground: корни + яблочные листья
    rows = [("oak_roots_side", [("rooted_dirt", gref("rooted_dirt.png")),
                                ("v1", gout("oak_roots_side", "v1")),
                                ("v2", gout("oak_roots_side", "v2"))]),
            ("oak_roots_top", [("rooted_dirt", gref("rooted_dirt.png")),
                               ("v1", gout("oak_roots_top", "v1")),
                               ("v2", gout("oak_roots_top", "v2"))]),
            ("apple_oak_leaves", [("oak_leaves BAKED x#77AB2F", oak_baked),
                                  ("v1", gout("apple_oak_leaves", "v1")),
                                  ("v2", gout("apple_oak_leaves", "v2"))])]
    make_sheet(os.path.join(CTRL, "review_ground_roots_leaves.png"), rows, Z,
               "w10_ground: roots + apple oak leaves (baked color)")

    # ---- 4. plants: tinted-травы
    rows = [("tall_grass_lush", [("grass", pref("grass.png")),
                                 ("v1", pout("tall_grass_lush", "v1")),
                                 ("v2", pout("tall_grass_lush", "v2"))]),
            ("tall_grass_bushy", [("fern", pref("fern.png")),
                                  ("v1", pout("tall_grass_bushy", "v1")),
                                  ("v2", pout("tall_grass_bushy", "v2"))]),
            ("tall_grass_wild", [("tall_grass_bottom", pref("tall_grass_bottom.png")),
                                 ("v1", pout("tall_grass_wild", "v1")),
                                 ("v2", pout("tall_grass_wild", "v2"))])]
    make_sheet(os.path.join(CTRL, "review_plants_grass.png"), rows, Z,
               "w10_plants: tinted tall grasses (gray form)")

    # ---- 5. plants: люпины (16x32)
    rows = [("lupine_pink", [("allium (top-aligned)", align_top_32(pref("allium.png"))),
                             ("v1", pout("lupine_pink", "v1")),
                             ("v2", pout("lupine_pink", "v2"))]),
            ("lupine_violet", [("lilac_top (top-aligned)", align_top_32(pref("lilac_top.png"))),
                               ("v1", pout("lupine_violet", "v1")),
                               ("v2", pout("lupine_violet", "v2"))])]
    make_sheet(os.path.join(CTRL, "review_plants_lupine.png"), rows, 6,
               "w10_plants: lupine 16x32 (z6)")

    # ---- 6. plants: ковры, сноп, кусты
    rows = [("carpet_pink_top", [("pink_petals", pref("pink_petals.png")),
                                 ("v1", pout("carpet_pink_top", "v1")),
                                 ("v2", pout("carpet_pink_top", "v2"))]),
            ("carpet_white_top", [("pink_petals", pref("pink_petals.png")),
                                  ("v1", pout("carpet_white_top", "v1")),
                                  ("v2", pout("carpet_white_top", "v2"))]),
            ("wheat_sheaf", [("wheat_stage7", pref("wheat_stage7.png")),
                             ("v1", pout("wheat_sheaf", "v1")),
                             ("v2", pout("wheat_sheaf", "v2"))]),
            ("shrub_leafy", [("azalea_plant", pref("azalea_plant.png")),
                             ("v1", pout("shrub_leafy", "v1")),
                             ("v2", pout("shrub_leafy", "v2"))]),
            ("shrub_wild", [("fern BAKED", fern_baked),
                            ("v1", pout("shrub_wild", "v1")),
                            ("v2", pout("shrub_wild", "v2"))])]
    make_sheet(os.path.join(CTRL, "review_plants_rest.png"), rows, Z,
               "w10_plants: carpets + sheaf + shrubs")

    # ---- 7. ТАЙЛИНГ 3x3 z4 (обязательные слоты + ванильные эталоны)
    rows = [("grass_top_a", [("grass_block_top 3x3", tile3(gref("grass_block_top.png"))),
                             ("v1 3x3", tile3(gout("grass_top_a", "v1"))),
                             ("v2 3x3", tile3(gout("grass_top_a", "v2")))]),
            ("grass_top_b", [("grass_block_top 3x3", tile3(gref("grass_block_top.png"))),
                             ("v1 3x3", tile3(gout("grass_top_b", "v1"))),
                             ("v2 3x3", tile3(gout("grass_top_b", "v2")))]),
            ("grass_top_c", [("grass_block_top 3x3", tile3(gref("grass_block_top.png"))),
                             ("v1 3x3", tile3(gout("grass_top_c", "v1"))),
                             ("v2 3x3", tile3(gout("grass_top_c", "v2")))]),
            ("fallen_oak_log_side", [("oak_log 3x3", tile3(gref("oak_log.png"))),
                                     ("v1 3x3", tile3(gout("fallen_oak_log_side", "v1"))),
                                     ("v2 3x3", tile3(gout("fallen_oak_log_side", "v2")))]),
            ("fallen_oak_log_top", [("oak_log_top 3x3", tile3(gref("oak_log_top.png"))),
                                    ("v1 3x3", tile3(gout("fallen_oak_log_top", "v1"))),
                                    ("v2 3x3", tile3(gout("fallen_oak_log_top", "v2")))]),
            ("apple_oak_leaves", [("oak_leaves baked 3x3", tile3(oak_baked)),
                                  ("v1 3x3", tile3(gout("apple_oak_leaves", "v1"))),
                                  ("v2 3x3", tile3(gout("apple_oak_leaves", "v2")))]),
            ("carpet_pink_top", [("pink_petals 3x3", tile3(pref("pink_petals.png"))),
                                 ("v1 3x3", tile3(pout("carpet_pink_top", "v1"))),
                                 ("v2 3x3", tile3(pout("carpet_pink_top", "v2")))]),
            ("carpet_white_top", [("pink_petals 3x3", tile3(pref("pink_petals.png"))),
                                  ("v1 3x3", tile3(pout("carpet_white_top", "v1"))),
                                  ("v2 3x3", tile3(pout("carpet_white_top", "v2")))])]
    make_sheet(os.path.join(CTRL, "review_tiling.png"), rows, 4,
               "TILING 3x3 z4: seam check (vanilla ref | v1 | v2)")

    # ---- 8. оверлеи: горизонтальная полоса 1x3 (ряд блоков)
    rows = []
    for s in ("grass_overlay_a", "grass_overlay_b", "grass_overlay_c"):
        rows.append((s, [("vanilla strip 1x3", strip3(gref("grass_block_side_overlay.png"))),
                         ("v1 strip 1x3", strip3(gout(s, "v1"))),
                         ("v2 strip 1x3", strip3(gout(s, "v2")))]))
    make_sheet(os.path.join(CTRL, "review_overlay_strip.png"), rows, 5,
               "overlays: 3 blocks in a row (z5)")


if __name__ == "__main__":
    main()
