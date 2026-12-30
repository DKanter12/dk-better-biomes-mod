"""Применение финалов волны 10 + производные (бока ковров, иконки люпинов).

Номера вариантов проставляются ПОСЛЕ вердикта арт-контроля (dict SEL).
Проверка: tinted-спрайты (grass_top_*, overlay_*, tall_*) обязаны быть серыми
(размах каналов <= 8), иначе в игре криво тонируются.
"""
import os
import types

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
TEX = os.path.join(BASE, "src", "main", "resources", "assets", "betterbiomes", "textures")

src = open(os.path.join(HERE, "gen_textures_v3.py"), encoding="utf-8").read()
g = types.ModuleType("g")
g.__dict__["__file__"] = os.path.join(HERE, "gen_textures_v3.py")
exec(compile(src[:src.index("if __name__")], "g", "exec"), g.__dict__)
read_png, write_png = g.read_png, g.write_png

# slot -> (папка агента, вариант, цель от textures/)
SEL = {
    "grass_top_a": ("w10_ground", 2, "block/lush_grass_top.png"),
    "grass_top_b": ("w10_ground", 2, "block/dry_grass_top.png"),
    "grass_top_c": ("w10_ground", 2, "block/mossy_grass_top.png"),
    "grass_overlay_a": ("w10_ground", 2, "block/lush_grass_side_overlay.png"),
    "grass_overlay_b": ("w10_ground", 2, "block/dry_grass_side_overlay.png"),
    "grass_overlay_c": ("w10_ground", 1, "block/mossy_grass_side_overlay.png"),
    "fallen_oak_log_side": ("w10_ground", 2, "block/fallen_oak_log_side.png"),
    "fallen_oak_log_top": ("w10_ground", 1, "block/fallen_oak_log_top.png"),
    "fallen_oak_log_leafy_top": ("w10_ground", 1, "block/fallen_oak_log_leafy_top.png"),
    "fallen_oak_log_end": ("w10_ground", 1, "block/fallen_oak_log_end.png"),
    "oak_roots_side": ("w10_ground", 2, "block/oak_roots_side.png"),
    "oak_roots_top": ("w10_ground", 2, "block/oak_roots_top.png"),
    "apple_oak_leaves": ("w10_redo", 3, "block/apple_oak_leaves.png"),
    "tall_grass_lush": ("w10_plants", 1, "block/lush_tall_grass.png"),
    "tall_grass_bushy": ("w10_plants", 1, "block/bushy_tall_grass.png"),
    "tall_grass_wild": ("w10_plants", 1, "block/wild_tall_grass.png"),
    "lupine_pink": ("w10_plants", 1, "block/pink_lupine.png"),
    "lupine_violet": ("w10_plants", 1, "block/violet_lupine.png"),
    "carpet_pink_top": ("w10_plants", 1, "block/pink_flower_carpet_top.png"),
    "carpet_white_top": ("w10_plants", 2, "block/white_flower_carpet_top.png"),
    "wheat_sheaf": ("w10_plants", 1, "block/wheat_sheaf.png"),
    "shrub_leafy": ("w10_plants", 1, "block/leafy_shrub.png"),
    "shrub_wild": ("w10_plants", 1, "block/wild_shrub.png"),
}

TINTED = ("grass_top_", "grass_overlay_", "tall_grass_")


def check_gray(px, name):
    bad = 0
    for row in px:
        for (r, gg, b, a) in row:
            if a and (max(r, gg, b) - min(r, gg, b)) > 8:
                bad += 1
    if bad:
        print(f"  !! {name}: НЕ серый ({bad} px) — tint сломается")
        return False
    return True


def main():
    ok = True
    for slot, (folder, num, rel) in SEL.items():
        path = os.path.join(HERE, folder, "out", f"{slot}_v{num}.png")
        if not os.path.exists(path):
            print("MISSING", path)
            ok = False
            continue
        w, h, px = read_png(path)
        if slot.startswith(TINTED) and not check_gray(px, slot):
            ok = False
        dst = os.path.join(TEX, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        write_png(dst, w, h, px)
        print(f"{slot} v{num} -> {rel}")
    # производные: бока ковров (строки 13-15 топа)
    for top_rel, side_rel in (("block/pink_flower_carpet_top.png", "block/pink_flower_carpet_side.png"),
                              ("block/white_flower_carpet_top.png", "block/white_flower_carpet_side.png")):
        w, h, top = read_png(os.path.join(TEX, top_rel))
        side = g.canvas(16, 16)
        for i, sy in enumerate((13, 14, 15)):
            side[13 + i] = top[sy][:]
        write_png(os.path.join(TEX, side_rel), 16, 16, side)
        print("derived", side_rel)
    # производные: иконки люпинов (верхние 16 строк)
    for src_rel, dst_rel in (("block/pink_lupine.png", "block/pink_lupine_top.png"),
                             ("block/violet_lupine.png", "block/violet_lupine_top.png")):
        w, h, px = read_png(os.path.join(TEX, src_rel))
        write_png(os.path.join(TEX, dst_rel), w, 16, [row[:] for row in px[:16]])
        print("derived", dst_rel)
    print("APPLY W10", "OK" if ok else "WITH WARNINGS")


if __name__ == "__main__":
    main()
