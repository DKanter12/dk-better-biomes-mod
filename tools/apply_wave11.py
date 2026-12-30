"""Применение финалов волны 11 (ТЗ «Minecraft 2.0», пункты 3-8).

Номера вариантов (SEL) выставляются после визуальной проверки сравнительных
листов агентов; по умолчанию v1. Текстуру коровы v4 агент-мобист пишет в src сам.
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

SEL = {
    "apple_oak_leaves": ("w11_ground", 1, "block/apple_oak_leaves.png"),
    "trampled_dirt_top": ("w11_ground", 1, "block/trampled_dirt_top.png"),
    "trampled_dirt_side": ("w11_ground", 1, "block/trampled_dirt_side.png"),
    "flowering_dirt_top": ("w11_ground", 1, "block/flowering_dirt_top.png"),
    "flowering_dirt_side": ("w11_ground", 1, "block/flowering_dirt_side.png"),
    "buttercup": ("w11_plants", 1, "block/buttercup.png"),
    "plains_berry_bush_stage0": ("w11_plants", 1, "block/plains_berry_bush_stage0.png"),
    "plains_berry_bush_stage1": ("w11_plants", 1, "block/plains_berry_bush_stage1.png"),
    "plains_berry_bush_stage2": ("w11_plants", 1, "block/plains_berry_bush_stage2.png"),
    "plains_berry_bush_stage3": ("w11_plants", 1, "block/plains_berry_bush_stage3.png"),
    "plains_bush": ("w11_plants", 1, "block/plains_bush.png"),
    "plains_berries": ("w11_plants", 1, "item/plains_berries.png"),
    "oak_leaf_litter": ("w11_plants", 1, "block/oak_leaf_litter.png"),
}


def main():
    for slot, (folder, num, rel) in SEL.items():
        path = os.path.join(HERE, folder, "out", f"{slot}_v{num}.png")
        if not os.path.exists(path):
            print("MISSING", path)
            continue
        w, h, px = read_png(path)
        dst = os.path.join(TEX, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        write_png(dst, w, h, px)
        print(f"{slot} v{num} -> {rel}")
    # иконка лютика для предмета: верхние 10 строк головки + стебель? предмет-иконка =
    # весь спрайт (cross-модель item/generated layer0): оставляем полный 16x16 как есть.
    print("APPLY W11 DONE")


if __name__ == "__main__":
    main()
