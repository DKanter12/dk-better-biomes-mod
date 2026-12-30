# -*- coding: utf-8 -*-
"""АГЕНТ №6 (художественный контроль): независимый анализ + обзорные листы.
Только чтение чужих папок; всё пишется в tools/w9_control/.
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\1\IdeaProjects\dk-better-biomes-mod"
CTRL = os.path.join(ROOT, "tools", "w9_control")
BLK = os.path.join(ROOT, "tools", "w9_blocks")
PLT = os.path.join(ROOT, "tools", "w9_plants")
COW = os.path.join(ROOT, "tools", "w9_cow")
SRC = os.path.join(ROOT, "src", "main", "resources", "assets", "betterbiomes", "textures")

os.makedirs(CTRL, exist_ok=True)
FONT = ImageFont.load_default()
BG = (245, 245, 245, 255)
CHK_A = (150, 150, 150)
CHK_B = (104, 104, 104)


def load(path):
    return Image.open(path).convert("RGBA")


def cell(img, x, y, zoom, caption=""):
    """Клетка-шахматка под прозрачность, возвращает (w,h) клетки."""
    return (16 * zoom, 16 * zoom)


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
    """rows: list of (label, [(caption, img)]); img — исходник, зумится в листе."""
    lab_w = 150
    cap_h = 16
    gap = 10
    row_hs = []
    for label, cells_ in rows:
        row_hs.append(max(im.height for _, im in cells_) * zoom + 2 + cap_h)
    col_ws = []
    ncol = max(len(r[1]) for r in rows)
    for ci in range(ncol):
        mw = 16
        for _, cells_ in rows:
            if ci < len(cells_):
                mw = max(mw, cells_[ci][1].width)
        col_ws.append(mw * zoom + 2)
    w = lab_w + sum(col_ws) + gap * (ncol + 1)
    h = sum(row_hs) + gap * (len(rows) + 1) + (20 if title else 0)
    canvas = Image.new("RGBA", (w, h), BG)
    d = ImageDraw.Draw(canvas)
    y0 = gap
    if title:
        d.text((gap, 4), title, font=FONT, fill=(0, 0, 0, 255))
        y0 += 20
    ry = y0
    for ri, (label, cells_) in enumerate(rows):
        d.text((6, ry + row_hs[ri] // 2), label, font=FONT, fill=(0, 0, 0, 255))
        cx = lab_w + gap
        for ci, (cap, img) in enumerate(cells_):
            paste_zoomed(canvas, img, cx, ry, zoom)
            d.text((cx, ry + img.height * zoom + 4), cap, font=FONT, fill=(60, 60, 60, 255))
            cx += col_ws[ci] + gap
        ry += row_hs[ri] + gap
    canvas.convert("RGB").save(path)
    print("sheet:", path, canvas.size)


def tile3(img):
    big = Image.new("RGBA", (img.width * 3, img.height * 3))
    for ty in range(3):
        for tx in range(3):
            big.paste(img, (tx * img.width, ty * img.height), img)
    return big


# ------------------------------------------------------------------ анализ
def analyze(path, allowed=None, name=""):
    img = load(path)
    w, h = img.size
    px = img.load()
    tones = {}
    alphas = set()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            alphas.add(a)
            if a:
                tones[(r, g, b)] = tones.get((r, g, b), 0) + 1
    lines = ["%s: %dx%d alpha=%s тонов=%d" % (name, w, h, sorted(alphas), len(tones))]
    items = sorted(tones.items(), key=lambda kv: -kv[1])
    hexes = " ".join("#%02X%02X%02X x%d" % (k[0], k[1], k[2], v) for k, v in items)
    lines.append("   " + hexes)
    if allowed is not None:
        bad = [k for k in tones if "#%02X%02X%02X" % k not in allowed]
        if bad:
            lines.append("   !! ВНЕ ПАЛИТРЫ: " + " ".join("#%02X%02X%02X" % k for k in bad))
    if alphas - {0, 255}:
        lines.append("   !! полупрозрачность!")
    # симметрия (только для 16x16)
    if (w, h) == (16, 16):
        mirror_x = all(px[x, y] == px[w - 1 - x, y] for y in range(h) for x in range(w))
        mirror_y = all(px[x, y] == px[x, h - 1 - y] for y in range(h) for x in range(w))
        if mirror_x or mirror_y:
            lines.append("   !! ЗЕРКАЛЬНА: X=%s Y=%s" % (mirror_x, mirror_y))
    return lines, tones


def chroma(rgb):
    return (max(rgb) - min(rgb)) / 255.0


PAL_BLOCKS = {
    "trampled_dirt_top": {"#79553A", "#966C4A", "#B9855C", "#593D29", "#878787", "#647233", "#6C6C6C"},
    "trampled_dirt_side": {"#79553A", "#966C4A", "#B9855C", "#593D29", "#647233", "#878787", "#6C6C6C"},
    "flowering_dirt_top": {"#79553A", "#966C4A", "#593D29", "#FED639", "#D6E8E8", "#F7B9DC", "#BD6A22"},
    "flowering_dirt_side": {"#79553A", "#966C4A", "#B9855C", "#593D29", "#FED639", "#BD6A22", "#F7B9DC"},
    "pebbles": {"#7F7F7F", "#8F8F8F", "#686868", "#747474", "#645B5B"},
    "oak_leaf_litter": {"#567E22", "#47671C", "#384E16", "#314313"},
    "plains_bush": {"#567E22", "#47671C", "#3C6E42", "#295230", "#487F4F", "#1D3822", "#286240"},
}
PAL_PLANTS = {
    "buttercup": {"#177C04", "#FFEC4F", "#FED639", "#4A8F28", "#F19D25", "#BD6A22"},
    "plains_berry_bush_stage0": {"#1D3822", "#286240", "#567E22"},
    "plains_berry_bush_stage1": {"#1D3822", "#286240", "#567E22"},
    "plains_berry_bush_stage2": {"#1D3822", "#286240", "#567E22", "#F0C56A", "#D9A33C"},
    "plains_berry_bush_stage3": {"#1D3822", "#286240", "#567E22", "#F0C56A", "#D9A33C", "#96651F"},
    "plains_bush": {"#286240", "#1D3822", "#567E22", "#487F4F"},
    "plains_berries": {"#D9A33C", "#1D3822", "#F0C56A", "#286240", "#96651F", "#567E22"},
}
PAL_COW_BODY = {"#D9BE6A", "#B99B4F", "#8F7639", "#EBDCA6", "#D9C68E", "#B9A871",
                "#C9A97E", "#A98A63", "#8A7150", "#6B5137", "#FFFFFF", "#CDC9BE",
                "#B0AA9C", "#918A7B", "#6E5A40", "#5A4A33", "#D9A0A0", "#BE8686",
                "#A67C72", "#8F6455"}
PAL_COW_FLOWER = {"#FBE47A", "#F4D03C", "#C88A1C", "#57A02C"}


def main():
    log = []
    # ---- анализ блоков
    for name in PAL_BLOCKS:
        for v in ("v1", "v2"):
            p = os.path.join(BLK, "out", "%s_%s.png" % (name, v))
            l, _ = analyze(p, PAL_BLOCKS[name], "blocks/%s_%s" % (name, v))
            log += l
    # ---- анализ растений
    for name in PAL_PLANTS:
        for v in ("v1", "v2"):
            p = os.path.join(PLT, "out", "%s_%s.png" % (name, v))
            l, _ = analyze(p, PAL_PLANTS[name], "plants/%s_%s" % (name, v))
            log += l
    # ---- корова
    for v in ("v1", "v2"):
        p = os.path.join(COW, "out", "buttercup_cow_%s.png" % v)
        l, tones = analyze(p, PAL_COW_BODY | PAL_COW_FLOWER, "cow/buttercup_cow_%s" % v)
        log += l
        hi = [(k, chroma(k)) for k in tones if chroma(k) > 0.45 and "#%02X%02X%02X" % k not in PAL_COW_FLOWER]
        log.append("   chroma>0.45 (тело): %s" % (hi if hi else "нет"))
    # ---- текущие src (контекст)
    for rel in [r"block\trampled_dirt_top.png", r"block\trampled_dirt_side.png",
                r"block\flowering_dirt_top.png", r"block\flowering_dirt_side.png",
                r"block\pebbles.png", r"block\oak_leaf_litter.png", r"block\plains_bush.png",
                r"block\buttercup.png", r"block\plains_berry_bush_stage0.png",
                r"block\plains_berry_bush_stage1.png", r"block\plains_berry_bush_stage2.png",
                r"block\plains_berry_bush_stage3.png", r"item\plains_berries.png"]:
        l, _ = analyze(os.path.join(SRC, rel), None, "src/" + rel.replace("\\", "/"))
        log += l
    l, tones = analyze(os.path.join(SRC, r"entity\cow\buttercup_cow.png"), None, "src/entity/cow/buttercup_cow.png")
    log += l

    with open(os.path.join(CTRL, "analysis.log"), "w", encoding="utf-8") as f:
        f.write("\n".join(log))
    print("analysis.log written:", len(log), "lines")

    Z = 10
    # ---- лист 1: dirt-семейство
    rows = []
    for name, refs in [("trampled_dirt_top", ["dirt.png", "dirt_path_top.png", "coarse_dirt.png"]),
                       ("trampled_dirt_side", ["dirt.png", "dirt_path_top.png"]),
                       ("flowering_dirt_top", ["dirt.png", "pink_petals.png"]),
                       ("flowering_dirt_side", ["dirt.png", "pink_petals.png"])]:
        srcmap = {"trampled_dirt_top": r"block\trampled_dirt_top.png",
                  "trampled_dirt_side": r"block\trampled_dirt_side.png",
                  "flowering_dirt_top": r"block\flowering_dirt_top.png",
                  "flowering_dirt_side": r"block\flowering_dirt_side.png"}
        cells = [(r.replace(".png", ""), load(os.path.join(BLK, "ref", r))) for r in refs]
        cells.append(("v1", load(os.path.join(BLK, "out", name + "_v1.png"))))
        cells.append(("v2", load(os.path.join(BLK, "out", name + "_v2.png"))))
        cells.append(("SRC-old", load(os.path.join(SRC, srcmap[name]))))
        rows.append((name, cells))
    make_sheet(os.path.join(CTRL, "review_blocks_dirt.png"), rows, Z)

    # ---- лист 2: pebbles / litter / bush
    rows = []
    for name, refs, srcp in [("pebbles", ["gravel.png", "stone.png"], r"block\pebbles.png"),
                             ("oak_leaf_litter", ["pink_petals.png", "oak_leaves.png", "moss_block.png"], r"block\oak_leaf_litter.png"),
                             ("plains_bush", ["sweet_berry_bush_stage2.png", "sweet_berry_bush_stage3.png"], r"block\plains_bush.png")]:
        cells = [(r.replace(".png", ""), load(os.path.join(BLK, "ref", r))) for r in refs]
        cells.append(("v1(blocks)", load(os.path.join(BLK, "out", name + "_v1.png"))))
        cells.append(("v2(blocks)", load(os.path.join(BLK, "out", name + "_v2.png"))))
        if name == "plains_bush":
            cells.append(("v1(plants)", load(os.path.join(PLT, "out", name + "_v1.png"))))
            cells.append(("v2(plants)", load(os.path.join(PLT, "out", name + "_v2.png"))))
        cells.append(("SRC-old", load(os.path.join(SRC, srcp))))
        rows.append((name, cells))
    make_sheet(os.path.join(CTRL, "review_blocks_stone.png"), rows, Z)

    # ---- лист 3: растения A
    rows = []
    for name, refs, srcp in [("buttercup", ["dandelion.png", "sunflower_front.png"], r"block\buttercup.png"),
                             ("plains_berry_bush_stage0", ["sweet_berry_bush_stage0.png"], r"block\plains_berry_bush_stage0.png"),
                             ("plains_berry_bush_stage1", ["sweet_berry_bush_stage1.png"], r"block\plains_berry_bush_stage1.png")]:
        cells = [(r.replace(".png", ""), load(os.path.join(PLT, "ref", r))) for r in refs]
        cells.append(("v1", load(os.path.join(PLT, "out", name + "_v1.png"))))
        cells.append(("v2", load(os.path.join(PLT, "out", name + "_v2.png"))))
        cells.append(("SRC-old", load(os.path.join(SRC, srcp))))
        rows.append((name, cells))
    make_sheet(os.path.join(CTRL, "review_plants_a.png"), rows, Z)

    # ---- лист 4: растения B
    rows = []
    for name, refs, srcp in [("plains_berry_bush_stage2", ["sweet_berry_bush_stage2.png"], r"block\plains_berry_bush_stage2.png"),
                             ("plains_berry_bush_stage3", ["sweet_berry_bush_stage3.png"], r"block\plains_berry_bush_stage3.png"),
                             ("plains_berries", ["sweet_berries.png"], r"item\plains_berries.png")]:
        cells = [(r.replace(".png", ""), load(os.path.join(PLT, "ref", r))) for r in refs]
        cells.append(("v1", load(os.path.join(PLT, "out", name + "_v1.png"))))
        cells.append(("v2", load(os.path.join(PLT, "out", name + "_v2.png"))))
        cells.append(("SRC-old", load(os.path.join(SRC, srcp))))
        rows.append((name, cells))
    make_sheet(os.path.join(CTRL, "review_plants_b.png"), rows, Z)

    # ---- лист 5: тайлинг 3x3 (зум 4) для 4 тайлящихся
    rows = []
    for name, srcp in [("trampled_dirt_top", r"block\trampled_dirt_top.png"),
                       ("flowering_dirt_top", r"block\flowering_dirt_top.png"),
                       ("oak_leaf_litter", r"block\oak_leaf_litter.png"),
                       ("pebbles", r"block\pebbles.png")]:
        cells = [("v1 3x3", tile3(load(os.path.join(BLK, "out", name + "_v1.png")))),
                 ("v2 3x3", tile3(load(os.path.join(BLK, "out", name + "_v2.png")))),
                 ("SRC-old 3x3", tile3(load(os.path.join(SRC, srcp)))),
                 ("dirt 3x3", tile3(load(os.path.join(BLK, "ref", "dirt.png")))) if name.endswith("dirt_top") else
                 ("pink_petals 3x3", tile3(load(os.path.join(BLK, "ref", "pink_petals.png")))) if name == "oak_leaf_litter" else
                 ("gravel 3x3", tile3(load(os.path.join(BLK, "ref", "gravel.png"))))]
        rows.append((name, cells))
    make_sheet(os.path.join(CTRL, "review_tiling.png"), rows, 4)

    # ---- лист 6: корова, стек 5 строк x6
    cow_imgs = [("vanilla cow", load(os.path.join(COW, "ref", "cow.png"))),
                ("red_mooshroom", load(os.path.join(COW, "ref", "red_mooshroom.png"))),
                ("buttercup_cow v1", load(os.path.join(COW, "out", "buttercup_cow_v1.png"))),
                ("buttercup_cow v2", load(os.path.join(COW, "out", "buttercup_cow_v2.png"))),
                ("SRC-old cow", load(os.path.join(SRC, r"entity\cow\buttercup_cow.png")))]
    canvas = Image.new("RGBA", (64 * 6 + 200, 5 * (32 * 6 + 26) + 10), BG)
    d = ImageDraw.Draw(canvas)
    for i, (cap, im) in enumerate(cow_imgs):
        y = 6 + i * (32 * 6 + 26)
        paste_zoomed(canvas, im, 170, y, 6, checker=True)
        d.text((6, y + 90), cap, font=FONT, fill=(0, 0, 0, 255))
    canvas.convert("RGB").save(os.path.join(CTRL, "review_cow.png"))
    print("sheet: review_cow.png")

    # ---- лист 7: корова — кропы морды/спины/ног x16 + палитры лютика
    crops = []
    def crop(img, box):
        return img.crop(box)
    face_box = (6, 6, 14, 14)
    back_box = (50, 14, 62, 32)
    leg_box = (0, 20, 16, 32)
    rows = []
    for cap, im in [("cow", load(os.path.join(COW, "ref", "cow.png"))),
                    ("v1", load(os.path.join(COW, "out", "buttercup_cow_v1.png"))),
                    ("v2", load(os.path.join(COW, "out", "buttercup_cow_v2.png"))),
                    ("src-old", load(os.path.join(SRC, r"entity\cow\buttercup_cow.png")))]:
        rows.append((cap + " face/back/legs",
                     [("face x16", crop(im, face_box)), ("back x16", crop(im, back_box)), ("legs x16", crop(im, leg_box))]))
    make_sheet(os.path.join(CTRL, "review_cow_crops.png"), rows, 16)

    # ---- лист 8: лютики: мировой старый vs w9 v1/v2 vs цветок коровы (кроп спины x16)
    rows = [("buttercups",
             [("SRC-old buttercup", load(os.path.join(SRC, r"block\buttercup.png"))),
              ("plants v1", load(os.path.join(PLT, "out", "buttercup_v1.png"))),
              ("plants v2", load(os.path.join(PLT, "out", "buttercup_v2.png"))),
              ("cow ref buttercup", load(os.path.join(COW, "ref", "buttercup.png")))])]
    make_sheet(os.path.join(CTRL, "review_buttercup_palette.png"), rows, 12)


if __name__ == "__main__":
    main()
