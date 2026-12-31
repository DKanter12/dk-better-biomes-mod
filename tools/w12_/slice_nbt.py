#!/usr/bin/env python3
"""Проверка volcano.nbt: ASCII-срезы по Y (вид сверху). Символы палитры."""
import gzip
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dump_nbt import Reader  # noqa: E402

SYM = {0: "B", 1: "b", 2: "M", 3: "L", 4: "G", 5: "R"}  # basalt blackstone magma lava gold redstone


def main(path, ys):
    with gzip.open(path, "rb") as f:
        data = f.read()
    r = Reader(data)
    r.u8()
    r.string()
    root = r.compound()
    size_items = root["size"][0][1]          # [(int,4) x3]
    sx, sy, sz = [v[0] for v in size_items]
    blocks = root["blocks"][0][1]            # [(compound_dict,0), ...]
    grid = {}
    for b, _ in blocks:
        x, y, z = [v[0] for v in b["pos"][0][1]]
        grid[(x, y, z)] = b["state"][0]
    print(f"size=({sx},{sy},{sz}) blocks={len(blocks)}")
    for y in ys:
        print(f"--- y={y}")
        for z in range(sz):
            row = "".join(SYM.get(grid.get((x, y, z)), ".") for x in range(sx))
            print(row)


if __name__ == "__main__":
    p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "src", "main", "resources", "data", "betterbiomes", "structures", "volcano.nbt")
    main(p, [int(v) for v in sys.argv[2:]] or [1, 15, 22, 26, 30])
