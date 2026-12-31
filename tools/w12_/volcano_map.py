#!/usr/bin/env python3
"""Top-down карта volcanic-колонок вокруг вулкана A'' (locate -1008,-3616)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import w12_check as w  # noqa: E402

RD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "run", "world", "region")
MARK = {"minecraft:basalt": "B", "minecraft:blackstone": "b",
        "minecraft:polished_basalt": "P", "minecraft:smooth_basalt": "S",
        "minecraft:lava": "L", "minecraft:magma_block": "M"}


def main():
    x0, x1 = -1072, -944
    z0, z1 = -3680, -3536
    grid = {}
    for cx, cz, nbt in w.iter_chunks(RD):
        bx, bz = cx * 16, cz * 16
        if bx + 15 < x0 or bx > x1 or bz + 15 < z0 or bz > z1:
            continue
        for s in nbt.get("sections", []):
            get = w.unpack_states(s, "block_states", 4)
            if get is None:
                continue
            for lx in range(16):
                for lz in range(16):
                    top = None
                    topy = -999
                    for ly in range(15, -1, -1):
                        nm = get(lx, ly, lz)
                        if nm in MARK and s["Y"] * 16 + ly >= 50:
                            top = MARK[nm]
                            topy = s["Y"] * 16 + ly
                            break
                    if top:
                        grid[(bx + lx, bz + lz)] = (top, topy)
    print(f"locate A'' = (-1008,-3616); карта x {x0}..{x1}, z {z0}..{z1} (z сверху вниз)")
    hdr = "      " + "".join(str((x // 10) % 10) if x % 10 == 0 else " " for x in range(x0, x1 + 1))
    print(hdr)
    for z in range(z0, z1 + 1):
        row = ""
        for x in range(x0, x1 + 1):
            g = grid.get((x, z))
            row += g[0] if g else "."
        mark_x = "*" if z == -3616 else " "
        print(f"{z:6d}{mark_x}" + row.replace(" " + "", ""))
    # высоты в центре
    print("--- topy вдоль z=-3616 (строка locate):")
    for x in range(x0, x1 + 1, 4):
        g = grid.get((x, -3616))
        print(f"  x={x}: {g if g else '-'}")


if __name__ == "__main__":
    main()
