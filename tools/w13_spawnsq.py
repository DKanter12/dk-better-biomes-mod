#!/usr/bin/env python3
"""Сравнение биом-счётчиков СПАВН-КВАДРАТА (regions r.-1.-1..r.0.0) между снапшотами.
Запуск: python tools/w13_spawnsq.py <snap1> <snap2>
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w12_check as W


def count_spawn_square(snap):
    reg = os.path.join(snap, "region")
    bc = collections.Counter()
    want = {"r.-1.-1.mca", "r.0.-1.mca", "r.-1.0.mca", "r.0.0.mca"}
    for fn in want:
        p = os.path.join(reg, fn)
        if not os.path.isfile(p):
            continue
        import struct
        import gzip
        import zlib
        data = open(p, "rb").read()
        if len(data) < 8192:
            continue
        rx, rz = int(fn.split(".")[1]), int(fn.split(".")[2])
        for ci in range(1024):
            off = struct.unpack_from(">I", data, ci * 4)[0] >> 8
            if off == 0:
                continue
            start = off * 4096
            ln = struct.unpack_from(">i", data, start)[0]
            comp = data[start + 4]
            raw = data[start + 5:start + 4 + ln]
            if comp == 2:
                raw = zlib.decompress(raw)
            elif comp == 3:
                raw = gzip.decompress(raw)
            elif comp == 1:
                continue
            nbt = W.read_nbt(raw)
            for s in nbt.get("sections", []):
                if "biomes" not in s:
                    continue
                bio = W.unpack_states(s, "biomes", 1)
                if bio is None:
                    continue
                # считаем только верхнюю секцию поверхности? берём y=64-79 квант
                # проще: все 4x4x4 ячейки секции — но для доли поверхности нужна
                # одна секция. Берём среднюю секцию (Y=0..15) биома на y≈8..11:
            # один квант на колонку: секция Y=8 (y128..143) — горные биомы видны,
            # равнинные тянутся вверх, подземные не мешают
            for s in nbt.get("sections", []):
                if s.get("Y") != 8 or "biomes" not in s:
                    continue
                bio = W.unpack_states(s, "biomes", 1)
                if bio is None:
                    continue
                for lx in range(0, 16, 4):
                    for lz in range(0, 16, 4):
                        bc[bio(lx, 0, lz)] += 16  # квант 4x4x4 -> 16 колонок
    return bc


a = count_spawn_square(sys.argv[1])
b = count_spawn_square(sys.argv[2])
keys = sorted(set(a) | set(b), key=lambda k: -(a.get(k, 0) + b.get(k, 0)))
ta, tb = sum(a.values()), sum(b.values())
print("%-42s %10s %10s" % ("biome (y=64..79 кванты)", "snap1", "snap2"))
for k in keys:
    print("%-42s %6d %4.1f%% %6d %4.1f%%" % (k, a.get(k, 0), 100.0 * a.get(k, 0) / max(ta, 1),
                                              b.get(k, 0), 100.0 * b.get(k, 0) / max(tb, 1)))
print("total:", ta, tb)
