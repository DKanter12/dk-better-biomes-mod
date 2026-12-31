#!/usr/bin/env python3
"""Волна 13: агрегаты по снапшоту мира — водопады ПО БИОМАМ (в т.ч. наши),
вулканические колонки по биомам, доля наших биомов в колонках поверхности.

Использует reader-функции tools/w12_check.py (импорт).
Запуск: python tools/w13_falls.py [world_dir]
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w12_check as W

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    world = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "run", "world")
    region_dir = os.path.join(world, "region")
    if not os.path.isdir(region_dir):
        print("нет", region_dir)
        return

    falls_by_biome = collections.Counter()
    falls_best = {}          # biome -> (run, x, y, z)
    volc_cols_by_biome = collections.Counter()
    volc_chunks = []
    surface_biomes = collections.Counter()   # биом колонки по верхнему блоку

    for cx, cz, nbt in W.iter_chunks(region_dir):
        sections = {s["Y"]: s for s in nbt.get("sections", []) if "block_states" in s or "biomes" in s}
        volc_count = 0
        cols = {}
        tops = {}
        for sy, s in sections.items():
            get = W.unpack_states(s, "block_states", 4)
            bio = W.unpack_states(s, "biomes", 1)
            if get is None:
                continue
            base_y = sy * 16
            for lx in range(16):
                for lz in range(16):
                    # верх колонки (для доли биомов)
                    for ly in range(15, -1, -1):
                        nm = get(lx, ly, lz)
                        if nm not in ("minecraft:air", "minecraft:cave_air"):
                            key = (lx, lz)
                            if key not in tops or base_y + ly > tops[key][0]:
                                b = bio(lx, ly, lz) if bio else "?"
                                tops[key] = (base_y + ly, nm, b)
                            break
                    col = None
                    for ly in range(16):
                        name = get(lx, ly, lz)
                        if name == "minecraft:water" or name in W.VOLCANIC:
                            if col is None:
                                col = cols.setdefault((lx, lz), [])
                            col.append((base_y + ly, name, bio, s, lx, lz))
                            if name in W.VOLCANIC:
                                volc_count += 1
        for b in (t[2] for t in tops.values()):
            surface_biomes[b] += 1
        # вулканические колонки >= 8 подряд + их биом
        for (lx, lz), entries in cols.items():
            entries.sort()
            run = 1
            best_run = 1
            best_i = 0
            for i in range(1, len(entries)):
                if entries[i][0] == entries[i - 1][0] + 1 and entries[i][1] in W.VOLCANIC and entries[i - 1][1] in W.VOLCANIC:
                    run += 1
                    if run > best_run:
                        best_run, best_i = run, i
                else:
                    run = 1
            if best_run >= 8:
                y, name, bio, s, bx, bz = entries[best_i]
                bn = bio(bx, y % 16, bz) if bio else "?"
                volc_cols_by_biome[bn] += 1
            # водопады (как w12_check)
            i = 0
            while i < len(entries):
                if entries[i][1] != "minecraft:water":
                    i += 1
                    continue
                j = i
                while (j + 1 < len(entries) and entries[j + 1][1] == "minecraft:water"
                       and entries[j + 1][0] == entries[j][0] + 1):
                    j += 1
                top_y = entries[j][0]
                run_len = top_y - entries[i][0] + 1
                if run_len >= 4 and top_y >= 70:
                    y, name, bio, s, bx, bz = entries[j]
                    ny = y + 1
                    ns = sections.get(ny // 16)
                    above = W.unpack_states(ns, "block_states", 4)(bx, ny % 16, bz) if ns else "?"
                    bn = bio(bx, y % 16, bz) if bio else "?"
                    if above in ("minecraft:air", "minecraft:cave_air") and bn in W.MOUNTAIN_BIOMES:
                        falls_by_biome[bn] += 1
                        cur = falls_best.get(bn)
                        if cur is None or run_len > cur[0]:
                            falls_best[bn] = (run_len, cx * 16 + lx, y, cz * 16 + lz)
                i = j + 1
        if volc_count >= 200:
            volc_chunks.append((cx, cz, volc_count))

    total = sum(surface_biomes.values())
    print("== Доли биомов (колонки поверхности, всего %d) ==" % total)
    our = 0
    for b, n in surface_biomes.most_common():
        mark = ""
        if b.startswith("betterbiomes:"):
            mark = "   <-- НАШ"
            our += n
        print("  %-42s %8d  %5.2f%%%s" % (b, n, 100.0 * n / total, mark))
    print("  НАШИ ВМЕСТЕ: %d колонок = %.2f%%" % (our, 100.0 * our / total))

    print()
    print("== Водопады по биомам (water-run>=4, верх>=70, открытое небо) ==")
    for b, n in falls_by_biome.most_common():
        r, x, y, z = falls_best[b]
        print("  %-42s %5d   лучший: run=%d у (%d, %d, %d)" % (b, n, r, x, y, z))

    print()
    print("== Вулканические колонки (>=8 basalt/blackstone подряд) по биомам ==")
    for b, n in volc_cols_by_biome.most_common():
        print("  %-42s %5d" % (b, n))
    print("чанков с volcanic-блоками >= 200:", len(volc_chunks))


if __name__ == "__main__":
    main()
