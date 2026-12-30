"""Применение финалов волны 9 по вердикту арт-контроля (tools/w9_control/CONTROL.md).

Источники: tools/w9_blocks/out, tools/w9_plants/out, tools/w9_cow/out,
tools/w9_control/fixed (FIX-файлы), tools/w9_redo/out (REDO-файлы).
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

# slot -> (путь источника ОТНОСИТЕЛЬНО tools/, целевой путь от textures/)
SEL = {
    "trampled_dirt_top": ("w9_blocks/out/trampled_dirt_top_v1.png", "block/trampled_dirt_top.png"),
    "trampled_dirt_side": ("w9_control/fixed/trampled_dirt_side_v1_FIX.png", "block/trampled_dirt_side.png"),
    "flowering_dirt_top": ("w9_blocks/out/flowering_dirt_top_v2.png", "block/flowering_dirt_top.png"),
    "flowering_dirt_side": ("w9_blocks/out/flowering_dirt_side_v1.png", "block/flowering_dirt_side.png"),
    "pebbles": ("w9_redo/out/pebbles_v3.png", "block/pebbles.png"),
    "oak_leaf_litter": ("w9_blocks/out/oak_leaf_litter_v1.png", "block/oak_leaf_litter.png"),
    "plains_bush": ("w9_plants/out/plains_bush_v2.png", "block/plains_bush.png"),
    "buttercup": ("w9_plants/out/buttercup_v2.png", "block/buttercup.png"),
    "stage0": ("w9_plants/out/plains_berry_bush_stage0_v2.png", "block/plains_berry_bush_stage0.png"),
    "stage1": ("w9_plants/out/plains_berry_bush_stage1_v2.png", "block/plains_berry_bush_stage1.png"),
    "stage2": ("w9_plants/out/plains_berry_bush_stage2_v2.png", "block/plains_berry_bush_stage2.png"),
    "stage3": ("w9_plants/out/plains_berry_bush_stage3_v2.png", "block/plains_berry_bush_stage3.png"),
    "plains_berries": ("w9_plants/out/plains_berries_v1.png", "item/plains_berries.png"),
    "buttercup_cow": ("w9_redo/out/buttercup_cow_v3.png", "entity/cow/buttercup_cow.png"),
}


def main():
    missing = []
    for slot, (rel, dst) in SEL.items():
        path = os.path.join(HERE, rel)
        if not os.path.exists(path):
            missing.append(path)
            continue
        w, h, px = read_png(path)
        target = os.path.join(TEX, dst)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        write_png(target, w, h, px)
        print(f"{slot} -> {dst} ({w}x{h})")
    if missing:
        print("MISSING (ждут REDO):")
        for m in missing:
            print("  ", m)
    else:
        print("APPLY W9 COMPLETE")


if __name__ == "__main__":
    main()
