#!/usr/bin/env python3
"""Диагностика: фактический отпечаток конуса вокруг locate-точки вулкана A''.

locate A'' = (-1008, -3616). Ищем basalt/blackstone/lava/magma с y>=50 в чанках
вокруг и печатаем bbox + столбец максимальной высоты (кратер).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import w12_check as w  # noqa: E402

RD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "run", "world", "region")
MARK = {"minecraft:basalt", "minecraft:blackstone", "minecraft:polished_basalt",
        "minecraft:smooth_basalt", "minecraft:lava", "minecraft:magma_block"}


def main():
    minx = minz = miny = 10**9
    maxx = maxz = maxy = -10**9
    total = 0
    best_col = None
    for cx, cz, nbt in w.iter_chunks(RD):
        # только чанки вокруг вулкана: блоки -1080..-930 x -3690..-3540
        if not (-1080 <= cx * 16 <= -930 and -3690 <= cz * 16 <= -3540):
            continue
        cols = {}
        for s in nbt.get("sections", []):
            get = w.unpack_states(s, "block_states", 4)
            if get is None:
                continue
            for lx in range(16):
                for lz in range(16):
                    for ly in range(16):
                        nm = get(lx, ly, lz)
                        if nm in MARK:
                            y = s["Y"] * 16 + ly
                            if y < 50:
                                continue
                            wx, wz = cx * 16 + lx, cz * 16 + lz
                            total += 1
                            minx, maxx = min(minx, wx), max(maxx, wx)
                            minz, maxz = min(minz, wz), max(maxz, wz)
                            miny, maxy = min(miny, y), max(maxy, y)
                            cols.setdefault((wx, wz), []).append((y, nm))
        for (wx, wz), lst in cols.items():
            if best_col is None or len(lst) > len(best_col[2]):
                best_col = (wx, wz, sorted(lst))
    print(f"volcanic-блоков y>=50: {total}")
    if total:
        print(f"bbox: x {minx}..{maxx}  z {minz}..{maxz}  y {miny}..{maxy}")
        print(f"locate A'' = (-1008, -3616); смещение bbox-центра: "
              f"dx={(minx+maxx)//2 - (-1008)}, dz={(minz+maxz)//2 - (-3616)}")
        wx, wz, lst = best_col
        print(f"самая высокая колонка ({wx},{wz}):")
        for y, nm in lst:
            print(f"  y={y} {nm.replace('minecraft:', '')}")


if __name__ == "__main__":
    main()
