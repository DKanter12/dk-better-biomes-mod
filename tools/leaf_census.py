#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Перепись свойств листвы в run/world: (persistent, distance) по каждому лиственному блоку
всего мира + детальный разбор крон наших деревьев (oak_log-колонки run>=5 рядом с листвой).

Использование: python leaf_census.py [--trees N]
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world_scan as ws  # noqa: E402

WORLD = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") \
    else os.path.join(ws.BASE, "run", "world")
REG = os.path.join(WORLD, "region")

LEAFISH = ("leaves",)

# ---------- загрузка всех чанков (global) ----------
chunks = {}   # (cx,cz) -> nbt
blocks = {}   # (x,y,z) -> (name, props)  — толькоInteresting: logs/leaves/air-не надо air
for rf in sorted(os.listdir(REG)):
    if not rf.endswith(".mca"):
        continue
    rx, rz = map(int, rf[2:-4].split("."))
    for (lx, lz), nbt in ws.load_region(os.path.join(REG, rf)).items():
        if nbt.get("Status") != "minecraft:full":
            continue
        cx, cz = rx * 32 + lx, rz * 32 + lz
        chunks[(cx, cz)] = nbt
        for sec in (nbt.get("sections") or []):
            bs = sec.get("block_states")
            if not bs:
                continue
            pal = bs.get("palette")
            if not isinstance(pal, list):
                continue
            # индекс палитры ->interesting?
            interest = []
            for e in pal:
                name = ws.palette_name(e)
                interest.append(("leaves" in name) or ("log" in name and "minecraft:oak_log" in name)
                                or name in ("minecraft:oak_wood",))
            if not any(interest):
                continue
            data = bs.get("data")
            sy = sec.get("Y", 0)
            bits = max(4, (len(pal) - 1).bit_length())
            per = 64 // bits
            bx0, bz0 = cx * 16, cz * 16
            for idx in range(4096):
                if data is None:
                    v = 0
                else:
                    w = data[idx // per] & (2 ** 64 - 1)
                    v = (w >> ((idx % per) * bits)) & ((1 << bits) - 1)
                    if v >= len(pal):
                        v = 0
                if not interest[v]:
                    continue
                e = pal[v]
                name = ws.palette_name(e)
                props = e.get("Properties") if isinstance(e, dict) else None
                x = bx0 + (idx & 15)
                z = bz0 + ((idx >> 4) & 15)
                y = sy * 16 + ((idx >> 8) & 15)
                blocks[(x, y, z)] = (name, props or {})

print("chunks:", len(chunks), " interesting blocks:", len(blocks))


def get(x, y, z):
    return blocks.get((x, y, z))


def name_at(x, y, z):
    e = get(x, y, z)
    return e[0] if e else None


# ---------- глобальная перепись ----------
census = collections.defaultdict(collections.Counter)
for (x, y, z), (name, props) in blocks.items():
    if "leaves" in name:
        census[name][(str(props.get("persistent", "?")), str(props.get("distance", "?")))] += 1

print("\n=== GLOBAL LEAF CENSUS (persistent, distance) -> count ===")
for name in sorted(census):
    total = sum(census[name].values())
    bombs = sum(c for (p, d), c in census[name].items() if p != "true" and d == "7")
    print(f"\n{name}: total={total}  bombs(dist=7&!persistent)={bombs}  ({100.0*bombs/total:.1f}%)")
    for (p, d), c in sorted(census[name].items(), key=lambda kv: -kv[1])[:12]:
        print(f"   persistent={p:<5} distance={d:<2} : {c}")

# ---------- деревья: колонки oak_log run>=5 ----------
LOGS = {"minecraft:oak_log"}
cols = {}
for (x, y, z), (name, props) in blocks.items():
    if name in LOGS:
        cols.setdefault((x, z), []).append(y)

trees = []
for (x, z), ys in cols.items():
    ys.sort()
    run = 1
    best = 1
    for i in range(1, len(ys)):
        if ys[i] == ys[i - 1] + 1:
            run += 1
            best = max(best, run)
        else:
            run = 1
    if best >= 5:
        trees.append((x, z, max(ys), best))

print(f"\noak_log columns with run>=5: {len(trees)}")

# из них — «наши»: рядом (в bbox 9x9 над верхом) есть листва, и верх ствола не лысый
tree_stats = collections.Counter()
apple_tree_count = 0
samples = []
for (x, z, top, run) in trees:
    oak_p0 = oak_p1 = 0
    o7 = op7 = 0
    apple_p0 = apple_p1 = 0
    a7 = ap7 = 0
    leaf_total = 0
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            for dy in range(-6, 9):
                e = get(x + dx, top + dy, z + dz)
                if not e:
                    continue
                nm, pr = e
                if nm == "minecraft:oak_leaves":
                    leaf_total += 1
                    if str(pr.get("persistent", "false")) == "true":
                        oak_p1 += 1
                    else:
                        oak_p0 += 1
                        if str(pr.get("distance", "")) == "7":
                            o7 += 1
                elif nm == "betterbiomes:apple_oak_leaves":
                    leaf_total += 1
                    if str(pr.get("persistent", "false")) == "true":
                        apple_p1 += 1
                    else:
                        apple_p0 += 1
                        if str(pr.get("distance", "")) == "7":
                            ap7 += 1
    if leaf_total == 0:
        tree_stats["bald_trunk (no leaves nearby)"] += 1
    else:
        tree_stats["trees with leaves"] += 1
    if apple_p0 or apple_p1:
        apple_tree_count += 1
    tree_stats["oak_leaves persistent=true"] += oak_p1
    tree_stats["oak_leaves persistent=false"] += oak_p0
    tree_stats["oak_leaves bomb(7&!p)"] += o7
    tree_stats["apple_leaves persistent=true"] += apple_p1
    tree_stats["apple_leaves persistent=false"] += apple_p0
    tree_stats["apple_leaves bomb(7&!p)"] += ap7
    if (oak_p0 or apple_p0) and len(samples) < 10:
        samples.append((x, z, top, run, dict(oak_p0=oak_p0, oak_p1=oak_p1, apple_p0=apple_p0,
                                             apple_p1=apple_p1)))

print("\n=== TREE CROWN STATS (our+vanilla oak columns run>=5, window 9x15x9) ===")
for k, v in tree_stats.items():
    print(f"   {k}: {v}")
print("   trees having apple leaves:", apple_tree_count)
print("\nsample trees WITH non-persistent leaves:")
for s in samples:
    print("  ", s)

# ---------- координаты для живого эксперимента: живые колонки с кроной ----------
print("\n=== CANDIDATE TREES FOR LIVE TEST (leaves present) ===")
shown = 0
for (x, z, top, run) in trees:
    leaf_near = 0
    apple_near = 0
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            for dy in range(-4, 7):
                e = get(x + dx, top + dy, z + dz)
                if e:
                    if e[0] == "minecraft:oak_leaves":
                        leaf_near += 1
                    elif e[0] == "betterbiomes:apple_oak_leaves":
                        apple_near += 1
    if leaf_near >= 15:
        print(f"   tree at ({x},{top},{z}) trunk_run={run} oak_leaves_near={leaf_near} apple_near={apple_near}")
        shown += 1
        if shown >= 12:
            break
