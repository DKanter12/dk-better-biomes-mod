# -*- coding: utf-8 -*-
"""АГЕНТ №6: итоговые листы контроля волны 10.
final_sheet.png — 23 слота: [ванильный сосед | выбранный вариант | тайл 3x3 для тайлящихся], z6.
leaves_sheet.png — [oak_leaves запечённый | apple_oak_leaves (кандидат v2, REDO) | тайл 3x3], z8.
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\1\IdeaProjects\dk-better-biomes-mod"
CTRL = os.path.join(ROOT, "tools", "w10_control")
GND = os.path.join(ROOT, "tools", "w10_ground")
PLT = os.path.join(ROOT, "tools", "w10_plants")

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


def gout(s, v):
    return load(os.path.join(GND, "out", "%s_%s.png" % (s, v)))


def pout(s, v):
    return load(os.path.join(PLT, "out", "%s_%s.png" % (s, v)))


def bake(img, tint=(0x77, 0xAB, 0x2F)):
    out = Image.new("RGBA", img.size)
    px, ox = img.load(), out.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a:
                ox[x, y] = (round(r * tint[0] / 255), round(g * tint[1] / 255),
                            round(b * tint[2] / 255), a)
    return out


def paste_zoomed(canvas, src_img, x, y, zoom):
    w, h = src_img.size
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


def tile3(img):
    big = Image.new("RGBA", (img.width * 3, img.height * 3))
    for ty in range(3):
        for tx in range(3):
            big.paste(img, (tx * img.width, ty * img.height), img)
    return big


def align_top_32(img16):
    panel = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    panel.paste(img16, (0, 0), img16)
    return panel


# (слот, источник соседа, источник выбора, подпись выбора, тайлить?)
ROWS = [
    ("grass_top_a", lambda: gref("grass_block_top.png"), lambda: gout("grass_top_a", "v2"), "PICK v2", True),
    ("grass_top_b", lambda: gref("grass_block_top.png"), lambda: gout("grass_top_b", "v2"), "PICK v2", True),
    ("grass_top_c", lambda: gref("grass_block_top.png"), lambda: gout("grass_top_c", "v2"), "PICK v2", True),
    ("grass_overlay_a", lambda: gref("grass_block_side_overlay.png"), lambda: gout("grass_overlay_a", "v2"), "PICK v2", False),
    ("grass_overlay_b", lambda: gref("grass_block_side_overlay.png"), lambda: gout("grass_overlay_b", "v2"), "PICK v2", False),
    ("grass_overlay_c", lambda: gref("grass_block_side_overlay.png"), lambda: gout("grass_overlay_c", "v1"), "PICK v1", False),
    ("fallen_oak_log_side", lambda: gref("oak_log.png"), lambda: gout("fallen_oak_log_side", "v2"), "PICK v2", True),
    ("fallen_oak_log_top", lambda: gref("oak_log_top.png"), lambda: gout("fallen_oak_log_top", "v1"), "PICK v1", True),
    ("fallen_oak_log_leafy_top", lambda: gref("oak_log_top.png"), lambda: gout("fallen_oak_log_leafy_top", "v1"), "PICK v1", False),
    ("fallen_oak_log_end", lambda: gref("oak_log_top.png"), lambda: gout("fallen_oak_log_end", "v1"), "PICK v1", False),
    ("oak_roots_side", lambda: gref("rooted_dirt.png"), lambda: gout("oak_roots_side", "v2"), "PICK v2", False),
    ("oak_roots_top", lambda: gref("rooted_dirt.png"), lambda: gout("oak_roots_top", "v2"), "PICK v2", False),
    ("apple_oak_leaves", lambda: bake(gref("oak_leaves.png")), lambda: gout("apple_oak_leaves", "v2"), "REDO (показан v2)", True),
    ("tall_grass_lush", lambda: pref("grass.png"), lambda: pout("tall_grass_lush", "v1"), "PICK v1", False),
    ("tall_grass_bushy", lambda: pref("fern.png"), lambda: pout("tall_grass_bushy", "v1"), "PICK v1", False),
    ("tall_grass_wild", lambda: pref("tall_grass_bottom.png"), lambda: pout("tall_grass_wild", "v1"), "PICK v1", False),
    ("lupine_pink", lambda: align_top_32(pref("allium.png")), lambda: pout("lupine_pink", "v1"), "PICK v1", False),
    ("lupine_violet", lambda: align_top_32(pref("lilac_top.png")), lambda: pout("lupine_violet", "v1"), "PICK v1", False),
    ("carpet_pink_top", lambda: pref("pink_petals.png"), lambda: pout("carpet_pink_top", "v1"), "PICK v1", True),
    ("carpet_white_top", lambda: pref("pink_petals.png"), lambda: pout("carpet_white_top", "v2"), "PICK v2", True),
    ("wheat_sheaf", lambda: pref("wheat_stage7.png"), lambda: pout("wheat_sheaf", "v1"), "PICK v1", False),
    ("shrub_leafy", lambda: pref("azalea_plant.png"), lambda: pout("shrub_leafy", "v1"), "PICK v1", False),
    ("shrub_wild", lambda: bake(pref("fern.png")), lambda: pout("shrub_wild", "v1"), "PICK v1", False),
]


def main():
    Z = 6
    lab_w = 190
    gap = 8
    cap_h = 13
    rows_px = []
    for slot, fref, fpick, cap, tiled in ROWS:
        ref, pick = fref(), fpick()
        cells = [("vanilla ref", ref), (cap, pick)]
        if tiled:
            cells.append(("pick 3x3", tile3(pick)))
        rows_px.append((slot, cells))
    ncol = 3
    col_ws = []
    for ci in range(ncol):
        mw = 16
        for _, cells in rows_px:
            if ci < len(cells):
                mw = max(mw, cells[ci][1].width)
        col_ws.append(mw * Z + 2)
    row_hs = [max(c[1].height for c in cells) * Z + 2 + cap_h for _, cells in rows_px]
    w = lab_w + sum(col_ws) + gap * (ncol + 1)
    h = sum(row_hs) + gap * (len(rows_px) + 1) + 18
    canvas = Image.new("RGBA", (w, h), BG)
    d = ImageDraw.Draw(canvas)
    d.text((gap, 3), "W10 CONTROL final sheet z6: [vanilla ref | pick | 3x3 tile for tileables]",
           font=FONT, fill=(0, 0, 0, 255))
    ry = gap + 18
    for ri, (label, cells) in enumerate(rows_px):
        d.text((6, ry + row_hs[ri] // 2), label, font=FONT, fill=(0, 0, 0, 255))
        cx = lab_w + gap
        for ci, (cap, img) in enumerate(cells):
            paste_zoomed(canvas, img, cx, ry, Z)
            d.text((cx, ry + img.height * Z + 2), cap, font=FONT, fill=(60, 60, 60, 255))
            cx += col_ws[ci] + gap
        ry += row_hs[ri] + gap
    canvas.convert("RGB").save(os.path.join(CTRL, "final_sheet.png"))
    print("final_sheet.png", canvas.size)

    # leaves_sheet z8
    Z = 8
    oak_b = bake(gref("oak_leaves.png"))
    pick = gout("apple_oak_leaves", "v2")
    cells = [("oak_leaves BAKED x#77AB2F", oak_b),
             ("apple_oak_leaves v2 (REDO)", pick),
             ("v2 3x3", tile3(pick))]
    lab_w = 200
    col_ws = [c[1].width * Z + 2 for c in cells]
    row_h = max(c[1].height for c in cells) * Z + 2 + cap_h
    w = lab_w + sum(col_ws) + gap * 4
    h = row_h + gap * 2 + 18
    canvas = Image.new("RGBA", (w, h), BG)
    d = ImageDraw.Draw(canvas)
    d.text((gap, 3), "W10 CONTROL leaves sheet z8", font=FONT, fill=(0, 0, 0, 255))
    ry = gap + 18
    d.text((6, ry + row_h // 2), "apple_oak_leaves", font=FONT, fill=(0, 0, 0, 255))
    cx = lab_w + gap
    for cap, img in cells:
        paste_zoomed(canvas, img, cx, ry, Z)
        d.text((cx, ry + img.height * Z + 2), cap, font=FONT, fill=(60, 60, 60, 255))
        cx += col_ws[cells.index((cap, img))] + gap
    canvas.convert("RGB").save(os.path.join(CTRL, "leaves_sheet.png"))
    print("leaves_sheet.png", canvas.size)


if __name__ == "__main__":
    main()
