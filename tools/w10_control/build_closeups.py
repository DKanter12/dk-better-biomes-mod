# -*- coding: utf-8 -*-
"""АГЕНТ №6: крупные планы (z12) спорных слотов + поиск координат FIX."""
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


def sheet(path, rows, zoom, title):
    lab_w = 150
    gap = 8
    ncol = max(len(c) for _, c in rows)
    col_w = 16 * zoom + 2
    row_h = 16 * zoom + 2 + 14
    w = lab_w + ncol * (col_w + gap) + gap
    h = len(rows) * (row_h + gap) + gap + 18
    canvas = Image.new("RGBA", (w, h), BG)
    d = ImageDraw.Draw(canvas)
    d.text((gap, 3), title, font=FONT, fill=(0, 0, 0, 255))
    ry = gap + 18
    for label, cells in rows:
        d.text((6, ry + row_h // 2), label, font=FONT, fill=(0, 0, 0, 255))
        cx = lab_w + gap
        for cap, img in cells:
            paste_zoomed(canvas, img, cx, ry, zoom)
            d.text((cx, ry + img.height * zoom + 3), cap, font=FONT, fill=(60, 60, 60, 255))
            cx += col_w + gap
        ry += row_h + gap
    canvas.convert("RGB").save(path)
    print("sheet:", os.path.basename(path), canvas.size)


def main():
    Z = 12
    oak_baked = bake(gref("oak_leaves.png"))
    sheet(os.path.join(CTRL, "closeup_grass_tops.png"), [
        ("grass tops", [("grass_block_top", gref("grass_block_top.png")),
                        ("a_v1", gout("grass_top_a", "v1")), ("a_v2", gout("grass_top_a", "v2")),
                        ("b_v1", gout("grass_top_b", "v1"))]),
        ("grass tops 2", [("b_v2", gout("grass_top_b", "v2")),
                          ("c_v1", gout("grass_top_c", "v1")), ("c_v2", gout("grass_top_c", "v2")),
                          ("moss_block", gref("moss_block.png"))]),
    ], Z, "CLOSEUP z12: tinted grass tops vs vanilla grain")

    sheet(os.path.join(CTRL, "closeup_leaves_logs.png"), [
        ("apple leaves", [("oak baked", oak_baked), ("v1", gout("apple_oak_leaves", "v1")),
                          ("v2", gout("apple_oak_leaves", "v2")), ("apple item", gref("apple.png"))]),
        ("log end", [("oak_log_top", gref("oak_log_top.png")), ("v1", gout("fallen_oak_log_end", "v1")),
                     ("v2", gout("fallen_oak_log_end", "v2")), ("oak_log", gref("oak_log.png"))]),
        ("log side", [("oak_log", gref("oak_log.png")), ("v1", gout("fallen_oak_log_side", "v1")),
                      ("v2", gout("fallen_oak_log_side", "v2")), ("rooted_dirt", gref("rooted_dirt.png"))]),
    ], Z, "CLOSEUP z12: leaves / log end / log side")

    sheet(os.path.join(CTRL, "closeup_plants.png"), [
        ("sheaf", [("wheat_stage7", pref("wheat_stage7.png")), ("v1", pout("wheat_sheaf", "v1")),
                   ("v2", pout("wheat_sheaf", "v2")), ("", Image.new("RGBA", (16, 16)))]),
        ("carpet pink", [("pink_petals", pref("pink_petals.png")), ("v1", pout("carpet_pink_top", "v1")),
                         ("v2", pout("carpet_pink_top", "v2")), ("oxeye", pref("oxeye_daisy.png"))]),
        ("bushy", [("fern", pref("fern.png")), ("v1", pout("tall_grass_bushy", "v1")),
                   ("v2", pout("tall_grass_bushy", "v2")), ("grass", pref("grass.png"))]),
    ], Z, "CLOSEUP z12: sheaf / carpet / bushy")

    # ---- координаты потенциальных FIX
    img = gout("grass_overlay_c", "v2")
    px = img.load()
    gaps0 = [x for x in range(16) if not px[x, 0][3]]
    print("grass_overlay_c_v2: прозрачные px в row0:", gaps0)
    img = gout("grass_overlay_c", "v1")
    px = img.load()
    print("grass_overlay_c_v1 row0 gaps:", [x for x in range(16) if not px[x, 0][3]])
    for s, v in [("grass_overlay_a", "v1"), ("grass_overlay_a", "v2"), ("grass_overlay_b", "v1"),
                 ("grass_overlay_b", "v2")]:
        im = gout(s, v)
        p = im.load()
        print("%s_%s row0 gaps: %s" % (s, v, [x for x in range(16) if not p[x, 0][3]]))


if __name__ == "__main__":
    main()
