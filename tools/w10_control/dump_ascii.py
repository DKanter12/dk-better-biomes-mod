# -*- coding: utf-8 -*-
"""АГЕНТ №6: ASCII-дампы для точных решений (трещины, зубцы, цветки)."""
import os
from PIL import Image

ROOT = r"C:\Users\1\IdeaProjects\dk-better-biomes-mod"
GND = os.path.join(ROOT, "tools", "w10_ground")
PLT = os.path.join(ROOT, "tools", "w10_plants")
OUT = os.path.join(ROOT, "tools", "w10_control", "dumps.log")


def load(p):
    return Image.open(p).convert("RGBA")


def dump(img, legend, title, f):
    f.write("\n== %s ==\n" % title)
    f.write("    " + "".join("%-2d" % (x % 10) for x in range(img.width)) + "\n")
    px = img.load()
    for y in range(img.height):
        line = ""
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if not a:
                line += ". "
                continue
            key = "#%02X%02X%02X" % (r, g, b)
            line += legend.get(key, "?") + " "
        f.write("%3d %s\n" % (y, line))


def leg(pairs):
    return dict(pairs)


def main():
    with open(OUT, "w", encoding="utf-8") as f:
        # --- кора: ваниль и наши сайды
        L_LOG = leg({"#745A36": "A", "#917142": "B", "#5F4A2B": "C", "#4C3D26": "D",
                     "#382B18": "E", "#987849": "F"})
        dump(load(os.path.join(GND, "ref", "oak_log.png")), L_LOG, "REF oak_log (A база B свет C срD тём E трещ F потёр)", f)
        for v in ("v1", "v2"):
            dump(load(os.path.join(GND, "out", "fallen_oak_log_side_%s.png" % v)), L_LOG,
                 "fallen_oak_log_side_%s" % v, f)
        # --- оверлеи
        L_OVL = leg({"#848484": "d", "#909090": "c", "#969696": "m", "#A9A9A9": "M", "#B2B2B2": "L"})
        dump(load(os.path.join(GND, "ref", "grass_block_side_overlay.png")), L_OVL,
             "REF grass_block_side_overlay", f)
        for s in ("a", "b", "c"):
            for v in ("v1", "v2"):
                dump(load(os.path.join(GND, "out", "grass_overlay_%s_%s.png" % (s, v))), L_OVL,
                     "grass_overlay_%s_%s" % (s, v), f)
        # --- ковры
        L_PINK = leg({"#F5DAEF": "l", "#FCCBE7": "m", "#F7B9DC": "b", "#F6A1D4": "i", "#E563A3": "k"})
        for v in ("v1", "v2"):
            dump(load(os.path.join(PLT, "out", "carpet_pink_top_%s.png" % v)), L_PINK,
                 "carpet_pink_top_%s" % v, f)
        dump(load(os.path.join(PLT, "ref", "pink_petals.png")),
             leg({"#F5DAEF": "1", "#FCCBE7": "2", "#FCBBE1": "3", "#F7B9DC": "4", "#F6A1D4": "5",
                  "#F9A9D9": "6", "#F396CD": "7", "#F591CD": "8", "#EE68AA": "9", "#E563A3": "k",
                  "#EB5AA1": "q", "#DE4D8B": "w"}), "REF pink_petals", f)
        L_WHITE = leg({"#F7F7F7": "W", "#D6E8E8": "w", "#9BBDBD": "s", "#FED639": "Y"})
        for v in ("v1", "v2"):
            dump(load(os.path.join(PLT, "out", "carpet_white_top_%s.png" % v)), L_WHITE,
                 "carpet_white_top_%s" % v, f)
        # --- сноп: перевязь
        L_SHEAF = leg({"#DCBB65": "d", "#CDB159": "b", "#A69553": "a", "#4C3D26": "t", "#382B18": "k"})
        for v in ("v1", "v2"):
            dump(load(os.path.join(PLT, "out", "wheat_sheaf_%s.png" % v)), L_SHEAF,
                 "wheat_sheaf_%s" % v, f)
        # --- листва яблони
        L_LEAF = leg({"#567E22": "o", "#47671C": "m", "#384E16": "r", "#314313": "k",
                      "#DD1725": "R", "#B4131E": "R", "#FF5E69": "H", "#9C1017": "S"})
        for v in ("v1", "v2"):
            dump(load(os.path.join(GND, "out", "apple_oak_leaves_%s.png" % v)), L_LEAF,
                 "apple_oak_leaves_%s" % v, f)
        dump(load(os.path.join(GND, "ref", "oak_leaves.png")),
             leg({"#B9BCB9": "o", "#989998": "m", "#777577": "r", "#686468": "k"}),
             "REF oak_leaves (gray, o/m/r/k = те же роли)", f)
    print("dumps.log written")


if __name__ == "__main__":
    main()
