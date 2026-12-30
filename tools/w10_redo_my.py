#!/usr/bin/env python3
"""REDO волны 10 по вердикту контроля: apple_oak_leaves v3.
Рецепт CONTROL.md: плетение тонов как у oak_leaves (база <=35%, тёмный 15-20%),
кластеры 2-4 px по диагонали, дырки на стыках кластеров, яблоки без диагональной решётки.
Выход: tools/w10_redo/out/apple_oak_leaves_v3.png"""
import os
import types

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "w10_redo", "out")

src = open(os.path.join(HERE, "gen_textures_v3.py"), encoding="utf-8").read()
g = types.ModuleType("g")
g.__dict__["__file__"] = os.path.join(HERE, "gen_textures_v3.py")
exec(compile(src[:src.index("if __name__")], "g", "exec"), g.__dict__)
write_png = g.write_png

LEAF = {"1": (86, 126, 34), "2": (71, 103, 28), "3": (56, 78, 22), "4": (49, 67, 19)}
APPLE = {"L": (224, 90, 84), "B": (176, 46, 38), "D": (122, 26, 20)}

ROWS = [
    "2211332244332211",
    "2113322443322112",
    "1133234433221122",
    "1332244332212221",
    "3322443321112211",
    "3214433221122113",
    "2243332211221133",
    "2443422112211332",
    "4433221222113322",
    "4332211221133224",
    "3322112211332344",
    "3221123113322443",
    "2211221133224433",
    "2112211332244332",
    "1122113322443322",
    "1221133224433221",
]

HOLES = [(3, 2), (7, 5), (11, 8), (4, 10), (9, 13), (14, 3), (1, 7), (12, 11)]
APPLES = [(2, 3), (9, 2), (5, 8), (12, 9), (7, 13)]


def main():
    os.makedirs(OUT, exist_ok=True)
    px = []
    for r in ROWS:
        px.append([LEAF[c] + (255,) for c in r])
    for (x, y) in HOLES:
        px[y][x] = (0, 0, 0, 0)
    for (x, y) in APPLES:
        px[y][x] = APPLE["L"] + (255,)
        px[y][x + 1] = APPLE["B"] + (255,)
        px[y + 1][x] = APPLE["B"] + (255,)
        px[y + 1][x + 1] = APPLE["D"] + (255,)
    # статистика тонов
    from collections import Counter
    cnt = Counter(p[:3] for row in px for p in row if p[3])
    tot = sum(cnt.values())
    for tone, n in cnt.most_common():
        print(f"  tone {tone}: {100 * n // tot}%")
    write_png(os.path.join(OUT, "apple_oak_leaves_v3.png"), 16, 16, px)
    print("apple_oak_leaves_v3 written")


if __name__ == "__main__":
    main()
