#!/usr/bin/env python3
"""REDO волны 9 по вердикту арт-контроля (агент-редо упал на провайдерской ошибке):
pebbles_v3 (закон gravel + камешки на рядах 14-15) и buttercup_cow_v3
(база w9_cow v2 + ремэпп цветов на палитру нового лютика + ванильные морда/копыта/глаза).
Выход: tools/w9_redo/out/ — откуда их забирает apply_wave9.py."""
import os
import struct
import types
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OUT = os.path.join(HERE, "w9_redo", "out")

src = open(os.path.join(HERE, "gen_textures_v3.py"), encoding="utf-8").read()
g = types.ModuleType("g")
g.__dict__["__file__"] = os.path.join(HERE, "gen_textures_v3.py")
exec(compile(src[:src.index("if __name__")], "g", "exec"), g.__dict__)
read_png, write_png = g.read_png, g.write_png

PEB = {"H": (176, 174, 174), "B": (137, 129, 126), "b": (129, 127, 127),
       "S": (100, 91, 91), "s": (114, 107, 105)}

PEBBLES = [
    "................",
    "................",
    ".............H..",
    "..HBb........b..",
    "..bbs........s..",
    "...Ss...........",
    ".........HB.....",
    ".........bs.....",
    "..........S.....",
    ".....Hb.........",
    "......S.........",
    "..........HBb...",
    "..........bbs...",
    "....HB.....Ss...",
    "....bb..........",
    "....Ss..........",
]

# ремэпп тонов коровы: цветы -> палитра нового лютика; морда/копыта/глаза -> ваниль
COW_REMAP = {
    # цветы (старые тона агента №4) -> тона buttercup_v2 (светлый/база/центр/стебель)
    (251, 228, 122): (255, 236, 79),    # FBE47A -> FFEC4F лепесток светлый
    (244, 208, 60): (254, 214, 57),     # F4D03C -> FED639 лепесток база
    (200, 138, 28): (189, 106, 34),     # C88A1C -> BD6A22 центр тёмный
    (87, 160, 44): (23, 124, 4),        # 57A02C -> 177C04 стебель
    # морда / ноздри / копыта / глаза -> точные ванильные тона cow.png
    (201, 169, 126): (220, 220, 220),   # C9A97E -> DCDCDC морда
    (169, 138, 99): (196, 196, 196),    # A98A63 -> C4C4C4 тень морды
    (107, 81, 55): (0, 0, 0),           # 6B5137 -> 000000 зрачки/ноздри
    (110, 90, 64): (102, 102, 102),     # 6E5A40 -> 666666 копыта светлые
    (90, 74, 51): (23, 20, 20),         # 5A4A33 -> 171414 копыта
}


def main():
    os.makedirs(OUT, exist_ok=True)
    # 1) pebbles
    px = [[PEB[c] + (255,) if c != "." else (0, 0, 0, 0) for c in row] for row in PEBBLES]
    write_png(os.path.join(OUT, "pebbles_v3.png"), 16, 16, px)
    print("pebbles_v3 written")

    # 2) cow
    path = os.path.join(HERE, "w9_cow", "out", "buttercup_cow_v2.png")
    w, h, cow = read_png(path)
    changed = 0
    for y in range(h):
        for x in range(w):
            p = cow[y][x]
            if p[3] == 0:
                continue
            key = (p[0], p[1], p[2])
            if key in COW_REMAP:
                cow[y][x] = COW_REMAP[key] + (255,)
                changed += 1
    write_png(os.path.join(OUT, "buttercup_cow_v3.png"), w, h, cow)
    print("cow_v3 written, remapped px:", changed)

    # compare sheet: cow vanilla | mooshroom | v2 | v3
    refs = os.path.join(HERE, "w9_cow", "ref")
    rows = []
    for p in ["cow.png", "red_mooshroom.png"]:
        rows.append(read_png(os.path.join(refs, p))[2])
    rows.append(read_png(path)[2])
    rows.append(read_png(os.path.join(OUT, "buttercup_cow_v3.png"))[2])
    Z = 4
    W = 4 * (64 * Z + 12)
    H = 32 * Z + 20
    img = g.canvas(W, H)
    for r in img:
        for x in range(W):
            r[x] = (245, 245, 245, 255)
    for i, r in enumerate(rows):
        ox = 8 + i * (64 * Z + 12)
        for y in range(32):
            for x in range(64):
                p = r[y][x]
                for sy in range(Z):
                    for sx in range(Z):
                        ty, tx = 10 + y * Z + sy, ox + x * Z + sx
                        if p[3] > 0:
                            img[ty][tx] = (p[0], p[1], p[2], 255)
                        else:
                            img[ty][tx] = (168, 168, 168, 255) if ((tx // 8) + (ty // 8)) % 2 == 0 else (150, 150, 150, 255)
    write_png(os.path.join(HERE, "w9_redo", "cow_v3_compare.png"), W, H, img)
    print("compare written")


if __name__ == "__main__":
    main()
