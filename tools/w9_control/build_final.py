# -*- coding: utf-8 -*-
"""АГЕНТ №6: финальные листы контроля + точечный FIX trampled_dirt_side (3 px)."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\1\IdeaProjects\dk-better-biomes-mod"
CTRL = os.path.join(ROOT, "tools", "w9_control")
BLK = os.path.join(ROOT, "tools", "w9_blocks")
PLT = os.path.join(ROOT, "tools", "w9_plants")
COW = os.path.join(ROOT, "tools", "w9_cow")
FIXD = os.path.join(CTRL, "fixed")
os.makedirs(FIXD, exist_ok=True)
FONT = ImageFont.load_default()
BG = (245, 245, 245, 255)
CHK_A = (150, 150, 150)
CHK_B = (104, 104, 104)


def load(p):
    return Image.open(p).convert("RGBA")


def paste(canvas, img, x, y, zoom, checker=True):
    w, h = img.size
    if checker:
        d = ImageDraw.Draw(canvas)
        for py in range(0, h * zoom, zoom):
            for px in range(0, w * zoom, zoom):
                c = CHK_A if ((px // zoom + py // zoom) % 2 == 0) else CHK_B
                d.rectangle([x + px, y + py, x + px + zoom - 1, y + py + zoom - 1], fill=c + (255,))
    canvas.alpha_composite(img.resize((w * zoom, h * zoom), Image.NEAREST), (x, y))
    ImageDraw.Draw(canvas).rectangle([x - 1, y - 1, x + w * zoom, y + h * zoom], outline=(30, 30, 30, 255))


def tile3(img):
    big = Image.new("RGBA", (img.width * 3, img.height * 3))
    for ty in range(3):
        for tx in range(3):
            big.paste(img, (tx * img.width, ty * img.height), img)
    return big


# ---------------- FIX trampled_dirt_side v1: разбить сплошную тёмную полосу row0 (3 px)
side = load(os.path.join(BLK, "out", "trampled_dirt_side_v1.png"))
px = side.load()
FIXES = [(3, 0, (0x96, 0x6C, 0x4A, 255)),   # B светлый
         (8, 0, (0xB9, 0x85, 0x5C, 255)),   # C самый светлый
         (13, 0, (0x96, 0x6C, 0x4A, 255))]  # B
for x, y, c in FIXES:
    px[x, y] = c
side.save(os.path.join(FIXD, "trampled_dirt_side_v1_FIX.png"))
print("fixed saved")

# ---------------- final_sheet.png
ROWS = [
    # (label, neighbor_path, chosen_path, caption, tile?)
    ("trampled_dirt_top  PICK v1", os.path.join(BLK, "ref", "dirt.png"), os.path.join(BLK, "out", "trampled_dirt_top_v1.png"), "v1", True),
    ("trampled_dirt_side FIX v1+3px", os.path.join(BLK, "ref", "dirt.png"), os.path.join(FIXD, "trampled_dirt_side_v1_FIX.png"), "v1+FIX", False),
    ("flowering_dirt_top PICK v2", os.path.join(BLK, "ref", "dirt.png"), os.path.join(BLK, "out", "flowering_dirt_top_v2.png"), "v2", True),
    ("flowering_dirt_side PICK v1", os.path.join(BLK, "ref", "dirt.png"), os.path.join(BLK, "out", "flowering_dirt_side_v1.png"), "v1", False),
    ("pebbles REDO (base v2)", os.path.join(BLK, "ref", "gravel.png"), os.path.join(BLK, "out", "pebbles_v2.png"), "v2 base", True),
    ("oak_leaf_litter PICK v1", os.path.join(BLK, "ref", "pink_petals.png"), os.path.join(BLK, "out", "oak_leaf_litter_v1.png"), "v1", True),
    ("plains_bush PICK v2 (plants)", os.path.join(PLT, "ref", "sweet_berry_bush_stage3.png"), os.path.join(PLT, "out", "plains_bush_v2.png"), "v2", False),
    ("buttercup PICK v2", os.path.join(PLT, "ref", "dandelion.png"), os.path.join(PLT, "out", "buttercup_v2.png"), "v2", False),
    ("berry_bush_st0 PICK v2", os.path.join(PLT, "ref", "sweet_berry_bush_stage0.png"), os.path.join(PLT, "out", "plains_berry_bush_stage0_v2.png"), "v2", False),
    ("berry_bush_st1 PICK v2", os.path.join(PLT, "ref", "sweet_berry_bush_stage1.png"), os.path.join(PLT, "out", "plains_berry_bush_stage1_v2.png"), "v2", False),
    ("berry_bush_st2 PICK v2", os.path.join(PLT, "ref", "sweet_berry_bush_stage2.png"), os.path.join(PLT, "out", "plains_berry_bush_stage2_v2.png"), "v2", False),
    ("berry_bush_st3 PICK v2", os.path.join(PLT, "ref", "sweet_berry_bush_stage3.png"), os.path.join(PLT, "out", "plains_berry_bush_stage3_v2.png"), "v2", False),
    ("plains_berries PICK v1", os.path.join(PLT, "ref", "sweet_berries.png"), os.path.join(PLT, "out", "plains_berries_v1.png"), "v1", False),
]
Z, ZT = 12, 4
lab_w, gap, cap_h = 190, 12, 16
cell_h = 16 * Z
tile_w = 48 * ZT
w = lab_w + gap * 4 + 16 * Z * 2 + tile_w
h = gap + len(ROWS) * (cell_h + cap_h + gap) + 24
canvas = Image.new("RGBA", (w, h), BG)
d = ImageDraw.Draw(canvas)
d.text((gap, 6), "final_sheet: vanilla neighbor | chosen | 3x3 tile (x4)", font=FONT, fill=(0, 0, 0, 255))
y = 24
for label, nb, ch, cap, do_tile in ROWS:
    d.text((6, y + cell_h // 2), label, font=FONT, fill=(0, 0, 0, 255))
    x = lab_w + gap
    paste(canvas, load(nb), x, y, Z)
    d.text((x, y + cell_h + 3), "vanilla", font=FONT, fill=(60, 60, 60, 255))
    x += 16 * Z + gap
    paste(canvas, load(ch), x, y, Z)
    d.text((x, y + cell_h + 3), "chosen: " + cap, font=FONT, fill=(60, 60, 60, 255))
    x += 16 * Z + gap
    if do_tile:
        paste(canvas, tile3(load(ch)), x, y, ZT)
        d.text((x, y + cell_h + 3), "tile 3x3 x4", font=FONT, fill=(60, 60, 60, 255))
    y += cell_h + cap_h + gap
canvas.convert("RGB").save(os.path.join(CTRL, "final_sheet.png"))
print("final_sheet.png", canvas.size)

# ---------------- проверка FIX-сайда в тайлинге 3x3 (стена)
wall = Image.new("RGBA", (16 * 3 * 8 + 40, 16 * 3 * 8 + 40), BG)
paste(wall, tile3(load(os.path.join(FIXD, "trampled_dirt_side_v1_FIX.png"))), 20, 20, 8)
wall.convert("RGB").save(os.path.join(CTRL, "check_side_fix_tile.png"))
print("check_side_fix_tile.png")

# ---------------- cow_sheet.png
Z = 4
imgs = [("vanilla cow", os.path.join(COW, "ref", "cow.png")),
        ("red_mooshroom", os.path.join(COW, "ref", "red_mooshroom.png")),
        ("chosen: buttercup_cow v2 (REDO base)", os.path.join(COW, "out", "buttercup_cow_v2.png"))]
w = 20 + len(imgs) * (64 * Z + 20)
h = 20 + 32 * Z + 40
canvas = Image.new("RGBA", (w, h), BG)
d = ImageDraw.Draw(canvas)
d.text((8, 4), "cow_sheet: vanilla | mooshroom | chosen (zoom x4)", font=FONT, fill=(0, 0, 0, 255))
x = 10
for cap, p in imgs:
    paste(canvas, load(p), x, 20, Z, checker=True)
    d.text((x, 20 + 32 * Z + 4), cap, font=FONT, fill=(60, 60, 60, 255))
    x += 64 * Z + 20
canvas.convert("RGB").save(os.path.join(CTRL, "cow_sheet.png"))
print("cow_sheet.png", canvas.size)
