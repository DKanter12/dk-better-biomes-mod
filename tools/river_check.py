#!/usr/bin/env python3
"""Проверка пробы рек: сколько тростника/кувшинок реально стоит в RIVER/BEACH.

Считает по region-файлам run/world колонки целевых биомов и number of blocks
minecraft:sugar_cane / minecraft:lily_pad над водой/на берегу.

Использование: python tools/river_check.py [world_dir]
"""
import os
import sys
import collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world_scan as ws

WANT_BIOMES = ("minecraft:river", "minecraft:beach")
WATCH = ("minecraft:sugar_cane", "minecraft:lily_pad")


def main():
    world = sys.argv[1] if len(sys.argv) > 1 else ws.WORLD
    reg_dir = os.path.join(world, "region")
    files = [f for f in os.listdir(reg_dir) if f.endswith(".mca")]
    stats = collections.Counter()          # (biome, block) -> count
    cols = collections.Counter()           # biome -> columns
    cols_with = collections.Counter()      # biome -> columns containing WATCH block
    for rf in files:
        try:
            rx, rz = map(int, rf.replace('r.', '').replace('.mca', '').split('.'))
        except ValueError:
            continue
        if os.path.getsize(os.path.join(reg_dir, rf)) < 8192:
            continue
        minx, minz = rx * 512, rz * 512
        chunks = ws.load_region(os.path.join(reg_dir, rf))
        for (lx, lz), nbt in chunks.items():
            if nbt.get('Status') != 'minecraft:full':
                continue
            ax, az = minx + lx * 16, minz + lz * 16
            sections = [s for s in (nbt.get("sections") or []) if 1 <= s.get("Y", 0) <= 12]
            for bx in range(16):
                for bz in range(16):
                    bi = None
                    for sec in reversed(sections):
                        bi = ws.biome_for(sec, bx, 4, bz)
                        if bi:
                            break
                    if not bi or not bi.endswith(WANT_BIOMES):
                        continue
                    cols[bi] += 1
                    hit = False
                    for sec in sections:
                        for by in range(16):
                            names = ws.palette_indices(sec, bx, by, bz)
                            n = names[0] if names else None
                            if n in WATCH:
                                stats[(bi, n)] += 1
                                hit = True
                    if hit:
                        cols_with[bi] += 1
    print("river_check world:", world)
    for bi in sorted(cols):
        print("  %s: columns=%d" % (bi, cols[bi]))
        for w in WATCH:
            print("    %-22s blocks=%-7d columns_with=%d" % (w, stats[(bi, w)], cols_with[bi]))
    # бонус: всего по миру (включая берега равнин/лесов вне river-биомов)
    tot = collections.Counter()
    for (b, w), n in stats.items():
        tot[w] += n
    print("  TOTAL sugar_cane+lily_pad in river/beach columns:", dict(tot))


if __name__ == "__main__":
    main()
