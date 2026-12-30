# -*- coding: utf-8 -*-
"""
w11_ground — валидация по ТЗ:
  A) trampled/flowering tops: база совпадает с dirt.png минимум на 85% px (diff%).
  B) apple_oak_leaves: 100% = bake(oak_leaves) вне яблок; дырки (alpha=0) сохранены
     как есть; яблоки не стоят на дырках.
  C) flowering_dirt_side: ТОЧНАЯ копия dirt.png (0 diff px).
  D) все выходы: 16x16 RGBA; dirt-базы — альфа 255 везде; leaf-база — альфа-паттерн
     oak_leaves без изменений.
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
REF = os.path.join(HERE, "ref")
TINT = (119, 171, 47)

APPLES = {
    "v1": [(5, 0), (12, 4), (0, 7), (6, 9), (8, 14)],
    "v2": [(9, 0), (1, 3), (4, 8), (12, 13)],
}
APPLE_TONES = {(255, 28, 43, 255), (180, 19, 30, 255), (84, 9, 14, 255)}
BUDGET = {
    "trampled_dirt_top": 22,
    "trampled_dirt_side": 10,
    "flowering_dirt_top": None,   # бюджет не задан, только >=85% совпадения
    "flowering_dirt_side": 0,
}

fails = []


def bake(c):
    return tuple(c[i] * TINT[i] // 255 for i in range(3))


def check(cond, msg):
    print(("  OK  " if cond else " FAIL ") + msg)
    if not cond:
        fails.append(msg)


dirt = Image.open(os.path.join(REF, "dirt.png")).convert("RGBA")
leaves = Image.open(os.path.join(REF, "oak_leaves.png")).convert("RGBA")

print("== A/C) dirt-слоты: diff vs dirt.png ==")
for slot, budget in BUDGET.items():
    for v in ("v1", "v2"):
        img = Image.open(os.path.join(OUT, "%s_%s.png" % (slot, v))).convert("RGBA")
        d = img.load()
        b = dirt.load()
        diff = sum(1 for y in range(16) for x in range(16) if d[x, y] != b[x, y])
        match = 100.0 * (256 - diff) / 256
        check(diff == 0 if budget == 0 else match >= 85.0,
              "%s_%s: diff=%d px, совпадение %.2f%% (>=85%%)%s" % (
                  slot, v, diff, match,
                  "" if budget is None else ", бюджет %s px" % budget))
        if budget:
            check(diff <= budget, "%s_%s: diff %d <= бюджет %d" % (slot, v, diff, budget))

print("== B) apple_oak_leaves: bake(oak_leaves) вне яблок, дырки как есть ==")
lb = leaves.load()
for v, spots in APPLES.items():
    img = Image.open(os.path.join(OUT, "apple_oak_leaves_%s.png" % v)).convert("RGBA")
    d = img.load()
    apple_cells = set()
    for (ax, ay) in spots:
        for dy in (0, 1):
            for dx in (0, 1):
                apple_cells.add((ax + dx, ay + dy))
        check(all(lb[ax + dx, ay + dy][3] == 255 for dy in (0, 1) for dx in (0, 1)),
              "apple %s cluster (%d,%d): не на дырках" % (v, ax, ay))
    bad_base, bad_hole, bad_apple = [], [], []
    for y in range(16):
        for x in range(16):
            c, o = lb[x, y], d[x, y]
            if (x, y) in apple_cells:
                if o not in APPLE_TONES:
                    bad_apple.append((x, y, o))
            elif c[3] == 0:
                if o != c:
                    bad_hole.append((x, y))
            else:
                if o != bake(c[:3]) + (255,):
                    bad_base.append((x, y, o))
    check(not bad_base, "%s: 100%% bake(oak_leaves) вне яблок/дырок (bad=%d)" % (v, len(bad_base)))
    check(not bad_hole, "%s: альфа-дырки сохранены как есть (bad=%d)" % (v, len(bad_hole)))
    check(not bad_apple, "%s: яблоки только тонами item/apple.png (bad=%d)" % (v, len(bad_apple)))
    n = len(apple_cells)
    check(4 <= len(spots) <= 5, "%s: %d яблока (4-5)" % (v, len(spots)))
    print("       %s: яблок=%d, изменено px=%d (%.2f%% от полотна)" % (v, len(spots), n, 100.0 * n / 256))

print("== D) размеры/альфа ==")
for f in sorted(os.listdir(OUT)):
    if not f.endswith(".png"):
        continue
    img = Image.open(os.path.join(OUT, f))
    ok_size = img.size == (16, 16)
    img = img.convert("RGBA")
    p = img.load()
    alphas = set(p[x, y][3] for y in range(16) for x in range(16))
    if f.startswith("apple_oak_leaves"):
        ok_alpha = alphas <= {0, 255}
    else:
        ok_alpha = alphas == {255}
    check(ok_size and ok_alpha, "%s: 16x16 RGBA, alpha=%s" % (f, sorted(alphas)))

print()
if fails:
    print("VALIDATION FAILED: %d" % len(fails))
    raise SystemExit(1)
print("VALIDATION PASSED")
