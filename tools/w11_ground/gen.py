# -*- coding: utf-8 -*-
"""
w11_ground — генерация 5 слотов (v1/v2, 16x16) по ТЗ игрока (п.5, п.6, §14:
«лучше взять хорошую ванильную текстуру за основу и аккуратно переработать»).

БАЗЫ (попиксельно из ref/, извлечены из clientOnly jar 1.20.1):
  1. apple_oak_leaves   — bake(oak_leaves.png × foliage #77AB2F, c*t//255),
                          альфа-дырки сохранены как есть; поверх 4-5 яблок 2x2
                          (тона item/apple.png: блик #FF1C2B сверху-слева,
                          основной #B4131E ×2, тень #54090E снизу-справа).
                          Раскладка асимметричная, не на дырках, не диагональной решёткой.
  2. trampled_dirt_top  — dirt.png; <=22 px: 2-3 тёмных комка 2x2 (#593D29 = dirt D),
                          2-3 каменных px 1px (dirt-серые #878787/#6C6C6C),
                          2-3 остатка травы по КРАЯМ 1-2 px (bake серого
                          grass_block_top × #77AB2F — приглушённый серо-зелёный).
  3. trampled_dirt_side — dirt.png; <=10 px: верхний ряд местами уплотнён тёмным
                          + 1-2 травяных зубца 1px сверху (y=0).
  4. flowering_dirt_top — dirt.png; 5-7 цветочков 2px «лепесток+центр по диагонали»
                          (PALETTES волны 9: жёлтый #FED639 + центр #BD6A22;
                          белый #D6E8E8 + центр #FED639; розовый #F7B9DC + центр #DE4D8B)
                          + 1px приглушённой зелени #647233 (moss_block A) рядом с 2-3 цветками.
  5. flowering_dirt_side — ТОЧНАЯ копия dirt.png (по ТЗ бока и низ = обычная земля).

Никакого случайного шума: все координаты и тона фиксированы, взяты из ванильных
оригиналов (см. ref_analysis.log, tools/w9_blocks/PALETTES.md).
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "ref")
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

TINT = (119, 171, 47)  # foliage plains #77AB2F


def bake(c, t=TINT):
    """Формула ТЗ: bake = c*t//255 по каналам."""
    return tuple(c[i] * t[i] // 255 for i in range(3))


dirt = Image.open(os.path.join(REF, "dirt.png")).convert("RGBA")
leaves = Image.open(os.path.join(REF, "oak_leaves.png")).convert("RGBA")
grass_top = Image.open(os.path.join(REF, "grass_block_top.png")).convert("RGBA")

# ---- палитры (все тона — из ванильных оригиналов / PALETTES w9) -------------
DIRT_D = (89, 61, 41, 255)        # #593D29 самый тёмный тон dirt.png (D)
DIRT_E = (135, 135, 135, 255)     # #878787 каменное включение dirt.png (E)
DIRT_F = (108, 108, 108, 255)     # #6C6C6C каменное включение dirt.png (F)
MOSS = (100, 114, 51, 255)        # #647233 moss_block A — приглушённая зелень

# травяные остатки: bake фиксированных серых px grass_block_top.png
gpx = grass_top.load()
GRASS_MID = bake(gpx[9, 0][:3]) + (255,)    # gray 150 -> (70,100,27) приглушённый
GRASS_DARK = bake(gpx[6, 0][:3]) + (255,)   # gray 127 -> (59,85,23) темнее

# цветы (dandelion / oxeye_daisy / pink_petals, PALETTES w9)
YEL = (254, 214, 57, 255)     # #FED639 dandelion D
YEL_C = (189, 106, 34, 255)   # #BD6A22 dandelion G
WHT = (214, 232, 232, 255)    # #D6E8E8 oxeye B
PNK = (247, 185, 220, 255)    # #F7B9DC pink_petals C
PNK_C = (222, 77, 139, 255)   # #DE4D8B pink_petals K

# яблоко (item/apple.png: блик сверху-слева #FF1C2B, тело #B4131E, тень снизу #54090E)
AP_H = (255, 28, 43, 255)     # #FF1C2B
AP_M = (180, 19, 30, 255)     # #B4131E
AP_S = (84, 9, 14, 255)       # #54090E


def bake_leaves():
    """База apple_oak_leaves: oak_leaves попиксельно × #77AB2F, дырки как есть."""
    img = Image.new("RGBA", (16, 16))
    src = leaves.load()
    dst = img.load()
    for y in range(16):
        for x in range(16):
            c = src[x, y]
            dst[x, y] = c if c[3] == 0 else bake(c[:3]) + (255,)
    return img


def put_apple(img, x, y):
    """Яблоко-точка 2x2: TL блик, TR/BL основной, BR тень (как в apple.png)."""
    p = img.load()
    p[x, y] = AP_H
    p[x + 1, y] = AP_M
    p[x, y + 1] = AP_M
    p[x + 1, y + 1] = AP_S


# ==== 1. apple_oak_leaves =====================================================
# Раскладки: только валидные 2x2 окна (все 4 px непрозрачны — см. probe.py),
# асимметрично, без диагональных пар |dx|=|dy| между кластерами.
APPLES_V1 = [(5, 0), (12, 4), (0, 7), (6, 9), (8, 14)]   # 5 яблок
APPLES_V2 = [(9, 0), (1, 3), (4, 8), (12, 13)]           # 4 яблока

base_leaf = bake_leaves()
for v, spots in (("v1", APPLES_V1), ("v2", APPLES_V2)):
    img = base_leaf.copy()
    for (x, y) in spots:
        put_apple(img, x, y)
    img.save(os.path.join(OUT, "apple_oak_leaves_%s.png" % v))
    print("apple_oak_leaves_%s: яблоки %s" % (v, spots))

# ==== 2. trampled_dirt_top ====================================================
# (координаты выбраны по ASCII-карте dirt.png: комки не на камнях E/F,
#  травяные остатки — строго по краям; всего 18 px <= 22)
TR_TOP_V1 = {
    "clumps": [(2, 2), (9, 5), (5, 12)],          # 3 комка 2x2 тёмного D
    "stones": [((12, 2), DIRT_E), ((0, 9), DIRT_F)],
    "grass": [((0, 2), GRASS_MID), ((0, 3), GRASS_DARK),      # левый край
              ((14, 15), GRASS_DARK), ((15, 15), GRASS_MID)],  # нижний край
}
TR_TOP_V2 = {
    "clumps": [(13, 1), (0, 8), (8, 13)],
    "stones": [((3, 7), DIRT_E), ((10, 11), DIRT_F)],
    "grass": [((15, 9), GRASS_MID), ((15, 10), GRASS_DARK),   # правый край
              ((5, 0), GRASS_MID),                            # верхний край
              ((2, 15), GRASS_DARK)],                         # нижний край
}

for v, spec in (("v1", TR_TOP_V1), ("v2", TR_TOP_V2)):
    img = dirt.copy()
    p = img.load()
    for (cx, cy) in spec["clumps"]:
        for dy in (0, 1):
            for dx in (0, 1):
                p[cx + dx, cy + dy] = DIRT_D
    for (sx, sy), col in spec["stones"]:
        p[sx, sy] = col
    for (gx, gy), col in spec["grass"]:
        p[gx, gy] = col
    img.save(os.path.join(OUT, "trampled_dirt_top_%s.png" % v))
    n = 4 * len(spec["clumps"]) + len(spec["stones"]) + len(spec["grass"])
    print("trampled_dirt_top_%s: %d px правок" % (v, n))

# ==== 3. trampled_dirt_side ===================================================
# <=10 px: уплотнение верхнего ряда тёмным D + травяные зубцы 1px (y=0)
TR_SIDE_V1 = {
    "dark": [(0, 0), (1, 0), (2, 0), (9, 0), (10, 0), (1, 1)],   # 6 px
    "fangs": [(5, 0), (12, 0)],                                   # 2 зубца
}
TR_SIDE_V2 = {
    "dark": [(4, 0), (5, 0), (13, 0), (14, 0), (15, 0), (14, 1)],
    "fangs": [(1, 0), (8, 0)],
}

for v, spec in (("v1", TR_SIDE_V1), ("v2", TR_SIDE_V2)):
    img = dirt.copy()
    p = img.load()
    for (x, y) in spec["dark"]:
        p[x, y] = DIRT_D
    for (x, y) in spec["fangs"]:
        p[x, y] = GRASS_MID
    img.save(os.path.join(OUT, "trampled_dirt_side_%s.png" % v))
    n = len(spec["dark"]) + len(spec["fangs"])
    print("trampled_dirt_side_%s: %d px правок" % (v, n))

# ==== 4. flowering_dirt_top ===================================================
# цветочек 2px: лепесток и центр — диагональные соседи (ориентация ↘ / ↙ чередуется)
FL_TOP_V1 = {
    "flowers": [
        ((3, 1), YEL, YEL_C, "se"),    # ↘ жёлтый
        ((10, 2), WHT, YEL, "sw"),     # ↙ белый
        ((13, 6), PNK, PNK_C, "se"),   # ↘ розовый
        ((1, 9), YEL, YEL_C, "se"),    # ↘ жёлтый
        ((5, 11), WHT, YEL, "se"),     # ↘ белый
        ((11, 14), PNK, PNK_C, "sw"),  # ↙ розовый
    ],
    "greens": [(4, 1), (1, 10), (11, 15)],   # рядом с цветками 1, 4, 6
}
FL_TOP_V2 = {
    "flowers": [
        ((6, 0), WHT, YEL, "se"),      # ↙... se = центр (x+1,y+1)
        ((12, 3), YEL, YEL_C, "se"),
        ((2, 6), PNK, PNK_C, "sw"),    # sw = центр (x-1? нет: (x, y+1))
        ((9, 9), YEL, YEL_C, "sw"),
        ((6, 13), WHT, YEL, "se"),
    ],
    "greens": [(9, 10), (2, 7), (6, 14)],
}


def flower_cells(petal_xy, orient):
    (x, y) = petal_xy
    if orient == "se":
        return (x, y), (x + 1, y + 1)
    return (x, y), (x - 1, y + 1)


for v, spec in (("v1", FL_TOP_V1), ("v2", FL_TOP_V2)):
    img = dirt.copy()
    p = img.load()
    for (xy, petal, center, orient) in spec["flowers"]:
        (px_, py_), (cx_, cy_) = flower_cells(xy, orient)
        p[px_, py_] = petal
        p[cx_, cy_] = center
    for (gx, gy) in spec["greens"]:
        p[gx, gy] = MOSS
    img.save(os.path.join(OUT, "flowering_dirt_top_%s.png" % v))
    n = 2 * len(spec["flowers"]) + len(spec["greens"])
    print("flowering_dirt_top_%s: %d px правок" % (v, n))

# ==== 5. flowering_dirt_side ==================================================
# ТОЧНАЯ копия dirt.png (ТЗ: бока и низ = обычная земля)
for v in ("v1", "v2"):
    dirt.copy().save(os.path.join(OUT, "flowering_dirt_side_%s.png" % v))
    print("flowering_dirt_side_%s: точная копия dirt.png" % v)

print("done ->", OUT)
