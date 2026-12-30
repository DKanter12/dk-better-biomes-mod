#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Волна 11 — РАСТЕНИЯ (агент-текстурщик). Территория: tools/w11_plants/**.

ТЗ: docs/TEXTURE_SPEC.md (vanilla authenticity; §3 сетка 16×16, §4 палитра,
§5 свет/блик ≤1px, §7 самопроверка) + ТЗ игрока (п. 3, 4, 7, 8) + уточнённое
ТЗ волны 11:
  1. buttercup — компактная жёлтая ГОЛОВКА С ФАСЕТКАМИ (светлый верх, базовый
     жёлтый фронт, тёмно-жёлтый бок), серединка 1–2px + 1px тёмная, стебель
     2px с 1–2 листочками-ступенями; НЕ эмодзи, НЕ идеально симметричный,
     НЕ голова подсолнуха.
  2–5. plains_berry_bush_stage0..3 — саженец → молодой куст (рваный купол
     9–11px) → взрослый с 3 ягодами → созревший с 5–6 ягодами. Ягода куста
     = 2×2: низ #691F21, тело #A50700, блик 1px #C4342A (НЕ розовый #DF467E).
  6. plains_bush — силуэт stage3 БЕЗ ягод + 1–2 светлых листовых акцента.
  7. plains_berries (item) — гроздь 3 красных ягод 3px + черенок + листья +
     пиксельная тень снизу-справа; форма грозди ОТЛИЧАЕТСЯ от sweet_berries.
  8. oak_leaf_litter — 8–10 листиков 2×1/2×2/3×2 с вырезом, 3 семейства тонов
     (зелёное / желтовато-зелёное / коричневатое), разные направления,
     промежутки, тонкий слой.

Python здесь — ТОЛЬКО: запись/чтение PNG, сборка сравнительных листов (§7.2:
[ванильный сосед | v1 | v2] zoom ×8 nearest), валидация перечитыванием.
Каждый пиксель задан вручную в MASKS; procedural-шум/random ЗАПРЕЩЕНЫ (§7.1).
Палитры объявлены в PALETTES.md.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from gen_texture_pass2 import read_png, write_png, m2px  # noqa: E402

OUT = os.path.join(HERE, "out")
CMP = os.path.join(HERE, "compare")
REF = os.path.join(HERE, "ref")

# ------------------------------------------------------------------ тона
# Источники — PALETTES.md §1–§2 (рефы извлечены в ref/, дампы в dump.log).

# buttercup: dandelion/sunflower_front (y,Y,O,o,s,l) + тон ТЗ волны 11 (D)
BC_Y = (0xFF, 0xEC, 0x4F)   # светлая верхняя грань (dandelion/sunflower)
BC_B = (0xFE, 0xD6, 0x39)   # базовый жёлтый фронт (dandelion/sunflower)
BC_D = (0xE8, 0xB8, 0x30)   # тёмно-жёлтая боковая грань (ТЗ в11)
BC_O = (0xF1, 0x9D, 0x25)   # центр (dandelion/sunflower)
BC_o = (0xBD, 0x6A, 0x22)   # центр тёмный 1px (dandelion/sunflower)
BC_S = (0x17, 0x7C, 0x04)   # стебель (dandelion)
BC_L = (0x4A, 0x8F, 0x28)   # лист (dandelion/sunflower_back)

# зелень кустов: запечённые oak_leaves × #77AB2F (3 тона) + #1D3822
BL_L = (0x56, 0x7E, 0x22)   # светлый (oak #B9BCB9)
BL_M = (0x46, 0x66, 0x1C)   # средний (oak #989998)
BL_K = (0x30, 0x43, 0x13)   # тёмный (oak #686468)
BL_T = (0x1D, 0x38, 0x22)   # темнейший: веточки/корни (sweet_berry_bush)

# ягоды (красные, НЕ розовые): ваниль + тон ТЗ волны 11
BR_B = (0xA5, 0x07, 0x00)   # тело (sweet_berry_bush/sweet_berries)
BR_D = (0x69, 0x1F, 0x21)   # низ тёмно-бордовый (sweet_berry_bush)
BR_H = (0xC4, 0x34, 0x2A)   # блик 1px, светлее тела (ТЗ в11, замена #DF467E)
BR_P = (0x38, 0x0E, 0x0F)   # пиксельная тень item (sweet_berries)

# oak_leaf_litter: 3 семейства (PALETTES.md §2.5)
LF_G1 = (0x56, 0x7E, 0x22)  # зелёный светлый (запечённый oak)
LF_G2 = (0x47, 0x67, 0x1C)  # зелёный тёмный (проектный тон src/litter)
LF_S1 = (0x8A, 0x9A, 0x4A)  # желтовато-зелёный светлый (ТЗ в11)
LF_S2 = (0x7A, 0x8A, 0x3C)  # желтовато-зелёный тёмный (ТЗ в11)
LF_B1 = (0x8A, 0x6B, 0x3C)  # коричневатый светлый (ТЗ в11)
LF_B2 = (0x6E, 0x52, 0x30)  # коричневатый тёмный (ТЗ в11)

# --------------------------------------------------------------- палитры
PAL_BUTCUP = {"y": BC_Y, "Y": BC_B, "D": BC_D, "O": BC_O, "o": BC_o,
              "s": BC_S, "l": BC_L}                                    # 7
PAL_BUSH = {"L": BL_L, "M": BL_M, "K": BL_K, "T": BL_T}                # 4
PAL_BUSHB = dict(PAL_BUSH, b=BR_B, d=BR_D, h=BR_H)                      # 7
PAL_ITEM = {"b": BR_B, "d": BR_D, "h": BR_H,
            "s": BL_T, "m": BL_M, "p": BR_P}                            # 6
PAL_LITTER = {"G": LF_G1, "g": LF_G2, "S": LF_S1,
              "s": LF_S2, "B": LF_B1, "b": LF_B2}                       # 6

MASKS = {}   # name -> (palette, rows); все 16×16
SIZES = {}

# ------------------------------------------------- рукописные маски 16×16
# '.' = альфа 0 (RGB=0). Каждая строка — 16 символов, задана вручную.

# 1) buttercup — компактная ФАСЕТНАЯ головка 5–6px: светлая верхняя грань y,
#    базовый жёлтый фронт Y, тёмно-жёлтый бок D (v1 — справа, v2 — слева),
#    серединка O+o 2px, 1px-выступ несимметрии, стебель s 2px, листья-ступени l.
#    v1: выступ слева (x5), бок справа, лист r11 справа / r13 слева.
MASKS["buttercup_v1"] = (PAL_BUTCUP, [
    "................",
    "................",
    "................",
    "................",
    ".....y..........",
    ".....yyy........",
    "....YYOoYD......",
    "....YYYYDD......",
    ".....YYDD.......",
    ".......ss.......",
    ".......ss.......",
    ".......ssll.....",
    ".......ss.......",
    ".....llss.......",
    ".......ss.......",
    ".......ss.......",
])
# buttercup v2 — другая особь: выступ справа (x9), бок СЛЕВА, центр x7–8,
#    листья на строку выше (r10/r12).
MASKS["buttercup_v2"] = (PAL_BUTCUP, [
    "................",
    "................",
    "................",
    "................",
    ".........y......",
    ".......yyy......",
    ".....DYOoYY.....",
    ".....DDYYY......",
    "......DDYY......",
    ".......ss.......",
    ".......ssll.....",
    ".......ss.......",
    ".....llss.......",
    ".......ss.......",
    ".......ss.......",
    ".......ss.......",
])

# 2) plains_berry_bush_stage0 — саженец: стебель-зигзаг (T) + 3–4 иголки-
#    листика (L/M), низ чуть темнее (K/T). v1: зигзаг вправо на r11–12.
MASKS["plains_berry_bush_stage0_v1"] = (PAL_BUSH, [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    ".......L........",
    "......ML........",
    ".......T........",
    "....LL.T........",
    ".......TT.......",
    "........TLL.....",
    "......MTM.......",
    "......KTK.......",
    ".....KTTK.......",
])
# stage0 v2 — зеркальная динамика: зигзаг влево на r11–12, иголки иначе.
MASKS["plains_berry_bush_stage0_v2"] = (PAL_BUSH, [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "........L.......",
    ".......LM.......",
    "........T.......",
    "........TTLL....",
    ".......T........",
    "....LLT.........",
    "......TTM.......",
    "......KTK.......",
    ".....KTTK.......",
])

# 3) stage1 — молодой куст: рваный купол 9–11px (3 пика, просветы 1–2px),
#    верха светлее (L), низ темнее (K/T), 1–2 веточки T. НЕ шар, НЕ дерево.
MASKS["plains_berry_bush_stage1_v1"] = (PAL_BUSH, [
    "................",
    "................",
    "................",
    ".......L........",
    "....L..LM..L....",
    "...ML.MMM.ML....",
    "...MMMMMMLMM....",
    "..LMMMLMMMKM....",
    "..MMKMMMMTMM....",
    "..MKMMMTKMMML...",
    "..KMKKMMKKM.....",
    "...KKKKKKKK.....",
    "....KKKKKK......",
    "...K..KK..K.....",
    "......K.K.......",
    ".......K........",
])
# stage1 v2 — иная рваность: пики x5–6/x9, просвет r8 x7, купол x2–12.
MASKS["plains_berry_bush_stage1_v2"] = (PAL_BUSH, [
    "................",
    "................",
    "................",
    ".........L......",
    ".....LL..ML.....",
    "....MLM.MMM.....",
    "...MLMMMMLMM....",
    "..MMMLMMMMLM....",
    "..MMMTK.MMMML...",
    "..MKMMMKMMM.....",
    "..KKM.KKKKM.....",
    "...KKKTKKK......",
    "....KKKKKK......",
    "..K..KK..K......",
    ".....K.K........",
    "......K.........",
])

# 4) stage2 — взрослый с НЕСКОЛЬКИМИ ягодами: силуэт stage1 шире (до 12px),
#    3 ягоды 2×2 ([h b / b d] или зеркальная [b h / d b]) выглядывают
#    асимметрично. Зелень доминирует.
MASKS["plains_berry_bush_stage2_v1"] = (PAL_BUSHB, [
    "................",
    "................",
    "................",
    ".......LM.......",
    "...L...LMM.L....",
    "..MLM.MMM.bh....",
    ".hbMMMMMLMdb....",
    ".bdMMKMMMMTM....",
    ".MMKMMMMTMMML...",
    "..MKMMMMMKMML...",
    "..KMMhbMKKKM....",
    "..KKKbdTKKK.....",
    "...KKKKKKK......",
    "..K..KKK..K.....",
    "......K.K.......",
    ".......K........",
])
# stage2 v2 — купол x1–12, ягоды: верх-центр (x6,r6 зеркальная), левый край
#    (x1,r8), низ-центр (x5,r11).
MASKS["plains_berry_bush_stage2_v2"] = (PAL_BUSHB, [
    "................",
    "................",
    "................",
    "........ML......",
    ".....L..LML.....",
    "...MMM.MMML.....",
    "..MLM.bhMMM.....",
    "..MMM.dbMMML....",
    ".hbKMMMMTMMMM...",
    ".bdKKMMMKMMMM...",
    "..KKMMMKKMMM....",
    "..KKKhbKKK......",
    "....Kbd.K.......",
    ".....K..K.......",
    "......KK........",
    ".......K........",
])

# 5) stage3 — созревший: силуэт полнее (до 13px), 5 (v1) / 6 (v2) ягод тех же
#    тонов, заметны, но зелень доминирует.
MASKS["plains_berry_bush_stage3_v1"] = (PAL_BUSHB, [
    "................",
    "................",
    ".......L........",
    "......LMM.L.....",
    "...L..MMMbh.....",
    "..hbMMMMLdb.....",
    "..bdMMKMMMMMM...",
    ".MMKMMMMTMMMM...",
    ".MMKMMMhbMMMMM..",
    ".MKMMMMbdKMbh...",
    ".MKMhbMMKMMdb...",
    "..KKbdMMKKK.....",
    "..KKKTTKKK......",
    "...KKKKKK.......",
    "....K..K........",
    ".....KK.........",
])
MASKS["plains_berry_bush_stage3_v2"] = (PAL_BUSHB, [
    "................",
    "................",
    "........M.......",
    ".....L..hb.L....",
    "....MMM.bdMM....",
    "...MLMMMMMML....",
    "..LhbMMMMM.ML...",
    "..MbdMMMMTMM....",
    ".MMMMMMMMKMbh...",
    ".MKMMMhbMKMdb...",
    ".MKMMMbdMKKK....",
    "..K" + "hbMMKKK" + "......",   # r11: x2=K, ягода (x3,r11) [h b], x5-9=K
    "..KbdKK.hb......",
    "....KTTKbd......",
    "......KK........",
    ".......K........",
])

# 6) plains_bush — силуэт stage3 БЕЗ ягод (berry-px заменены зеленью по месту:
#    верхние → M/L, нижние → K) + 2 светлых листовых акцента L
#    (v1: r5 x5, r9 x12; v2: r6 x4, r8 x12). Детерминированная ручная замена.
MASKS["plains_bush_v1"] = (PAL_BUSH, [
    "................",
    "................",
    ".......L........",
    "......LMM.L.....",
    "...L..MMMMM.....",
    "..MMMLMMLMK.....",
    "..MMMMKMMMMMM...",
    ".MMKMMMMTMMMM...",
    ".MMKMMMMMMMMMM..",
    ".MKMMMMKMKMML...",
    ".MKMMMMMKMMKK...",
    "..KKMKMKKKK.....",
    "..KKKTTKKK......",
    "...KKKKKK.......",
    "....K..K........",
    ".....KK.........",
])
MASKS["plains_bush_v2"] = (PAL_BUSH, [
    "................",
    "................",
    "........M.......",
    ".....L..MM.L....",
    "....MMM.MKMM....",
    "...MLMMMMMML....",
    "..LMLMMMMM.ML...",
    "..MMKMMMMTMM....",
    ".MMMMMMMMKMML...",
    ".MKMMMMMMKMKK...",
    ".MKMMMKMMKKK....",
    "..KMMMMKKK......",
    "..KKKKK.MM......",
    "....KTTKMM......",
    "......KK........",
    ".......K........",
])

# 7) plains_berries (item) — гроздь 3 ягод (v1: 1 сверху + 2 снизу;
#    v2: 2 сверху + 1 снизу — форма НЕ как куча sweet_berries), черенок s,
#    лист m (v1: 1 лист; v2: 2 листа), пиксельная тень p снизу-справа 1px.
MASKS["plains_berries_v1"] = (PAL_ITEM, [
    "................",
    "................",
    "................",
    "................",
    "........s.......",
    "........s.......",
    "......mms.......",
    ".......hbb......",
    ".......bbd......",
    ".......dd.......",
    ".....hbb.hbb....",
    ".....bbd.bbd....",
    "......dd..ddp...",
    "................",
    "................",
    "................",
])
MASKS["plains_berries_v2"] = (PAL_ITEM, [
    "................",
    "................",
    "................",
    "................",
    ".......s........",
    ".......s........",
    ".....mmsm.......",
    ".....hbbhbb.....",
    ".....bbdbbd.....",
    ".....dd.dd......",
    ".......hbb......",
    ".......bbd......",
    "........ddp.....",
    "................",
    "................",
    "................",
])

# 8) oak_leaf_litter — тонкий слой: 10 листиков 2×1/2×2/3×2 с вырезом-
#    notch (угловой px снят), 3 семейства тонов, разные направления
#    (гориз./вертик.), промежутки ≥1px. NOTCH-схемы: 3×2 = "XXx/xx.",
#    2×2 = "Xx/x.", 2×1 = "Xx".
MASKS["oak_leaf_litter_v1"] = (PAL_LITTER, [
    "................",
    "..GGg...Ss......",
    "...gg...s..Bb...",
    "............b...",
    "................",
    "..SSs...........",
    "..ss......Bb....",
    "...........b....",
    "....S.......Gg..",
    "....s.......g...",
    "......BBb.......",
    ".......bb.......",
    "..Gg............",
    "..........Ss....",
    "..........s.....",
    "................",
])
MASKS["oak_leaf_litter_v2"] = (PAL_LITTER, [
    "................",
    "...........Gg...",
    ".....BBb........",
    ".....bb.........",
    "..Ss............",
    "..s......GGg....",
    "..........gg....",
    ".....Bb.........",
    "............S...",
    "...Gg.......s...",
    "...g............",
    ".......BBb......",
    "........bb......",
    "....Ss..........",
    "...........gG...",
    "................",
])

for _n in MASKS:
    SIZES[_n] = (16, 16)

# compare: base -> список ванильных соседей (ref/)
SPRITES = [
    ("buttercup", ["dandelion.png", "sunflower_front.png"]),
    ("plains_berry_bush_stage0", ["sweet_berry_bush_stage0.png"]),
    ("plains_berry_bush_stage1", ["sweet_berry_bush_stage1.png"]),
    ("plains_berry_bush_stage2", ["sweet_berry_bush_stage2.png"]),
    ("plains_berry_bush_stage3", ["sweet_berry_bush_stage3.png"]),
    ("plains_bush", ["sweet_berry_bush_stage3.png"]),
    ("plains_berries", ["sweet_berries.png", "apple.png"]),
    ("oak_leaf_litter", ["oak_leaves.png"]),
]

# ---------------------------------------------------------------- сборка
ZOOM = 8
BORDER = 4
SEP = 4
LINE = (24, 24, 24, 255)
PINK_FORBIDDEN = (0xDF, 0x46, 0x7E)


def _panel(canvas, px, ph, ox, oy):
    for y in range(ph):
        for x in range(16):
            c = px[y][x]
            if c[3] == 255:
                for dy in range(ZOOM):
                    for dx in range(ZOOM):
                        canvas[oy + y * ZOOM + dy][ox + x * ZOOM + dx] = c


def make_compare(base, ref_files):
    """§7.2: [ванильные соседи | v1 | v2], zoom ×8 nearest."""
    panels = []
    for rf in ref_files:
        w, h, rpx = read_png(os.path.join(REF, rf))
        assert (w, h) == (16, 16), rf
        panels.append(rpx)
    for v in ("v1", "v2"):
        w, h, px = read_png(os.path.join(OUT, f"{base}_{v}.png"))
        assert (w, h) == (16, 16), f"{base}_{v}"
        panels.append(px)
    n = len(panels)
    width = BORDER * 2 + 16 * ZOOM * n + SEP * (n - 1)
    height = BORDER * 2 + 16 * ZOOM
    canvas = [[LINE] * width for _ in range(height)]
    for i, ppx in enumerate(panels):
        _panel(canvas, ppx, 16, BORDER + i * (16 * ZOOM + SEP), BORDER)
    write_png(os.path.join(CMP, f"{base}.png"), width, height, canvas)


# ------------------------------------------------------------- валидация
def is_candy_pink(rgb):
    """Розовые/конфетные блики (семейство #DF467E) — запрещены ТЗ в11."""
    r, g, b = rgb
    return r > 150 and b > 100 and b > g + 40


def validate(name, pal):
    """Перечитывание out/: размеры, бинарная альфа, RGB=0 у прозрачных,
    тона ⊆ объявленной палитре (PALETTES.md), запрет розового."""
    w_exp, h_exp = SIZES[name]
    w, h, px = read_png(os.path.join(OUT, f"{name}.png"))
    assert (w, h) == (w_exp, h_exp), f"{name}: размер {w}x{h}"
    alphas, tones = set(), {}
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[y][x]
            alphas.add(a)
            if a == 0:
                assert (r, g, b) == (0, 0, 0), f"{name}: прозрачный px RGB!=0"
            else:
                tones[(r, g, b)] = tones.get((r, g, b), 0) + 1
    assert alphas <= {0, 255}, f"{name}: альфа не бинарна {sorted(alphas)}"
    declared = set(tuple(c) for c in pal.values())
    extra = set(tones) - declared
    assert not extra, f"{name}: тона вне палитры {sorted(extra)}"
    assert PINK_FORBIDDEN not in tones, f"{name}: РОЗОВЫЙ #DF467E!"
    pink = [t for t in tones if is_candy_pink(t)]
    assert not pink, f"{name}: конфетно-розовый тон {pink}"
    hexes = " ".join(f"#{r:02X}{g:02X}{b:02X}x{n}"
                     for (r, g, b), n in sorted(tones.items(),
                                                key=lambda kv: -kv[1]))
    return len(tones), hexes


def berry_blocks(rows):
    """Координаты ягод 2×2 в маске куста: ищем 'h' (блик) и проверяем блок:
    обычный [h b / b d] (h слева) или зеркальный [b h / d b] (h справа).
    Возвращает список ((x, y), ориентация)."""
    out = []
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != "h":
                continue
            # обычный: h — левый-верхний
            if y + 1 < len(rows) and x + 1 < 16:
                if (rows[y][x + 1] == "b" and rows[y + 1][x] == "b"
                        and rows[y + 1][x + 1] == "d"):
                    out.append(((x, y), "std"))
                    continue
            # зеркальный: h — правый-верхний, низ [d b]
            if y + 1 < len(rows) and x - 1 >= 0:
                if (rows[y][x - 1] == "b" and rows[y + 1][x - 1] == "d"
                        and rows[y + 1][x] == "b"):
                    out.append(((x - 1, y), "mir"))
                    continue
            raise AssertionError(f"ягода 'h' в ({x},{y}) не образует блок 2x2")
    return out


def px_diff(rows_a, rows_b):
    """Пиксель-diff двух масок (позиции, где символы различаются)."""
    return sum(1 for ra, rb in zip(rows_a, rows_b)
               for ca, cb in zip(ra, rb) if ca != cb)


def sil(rows):
    return ["".join("." if c == "." else "#" for c in r) for r in rows]


def check_masks():
    # длины строк и алфавит
    for name, (pal, rows) in MASKS.items():
        w, h = SIZES[name]
        assert len(rows) == h, f"{name}: строк {len(rows)} != {h}"
        for i, r in enumerate(rows):
            assert len(r) == w, f"{name}: строка {i} длина {len(r)} != {w}"
            assert all(ch in pal or ch == "." for ch in r), \
                f"{name}: строка {i} — символ вне палитры"

    # v1 != v2 (по пикселям)
    for base, _refs in SPRITES:
        r1 = MASKS[f"{base}_v1"][1]
        r2 = MASKS[f"{base}_v2"][1]
        assert r1 != r2, f"{base}: v1 == v2"
        print(f"  {base:26s} v1 vs v2 diff = {px_diff(r1, r2):3d} px")

    # асимметрия: маска не равна своему зеркалу
    for name, (_pal, rows) in MASKS.items():
        assert rows != [r[::-1] for r in rows], f"{name}: зеркально-симметрична"

    # «не копипасть ваниль»: силуэт не совпадает с ref и min-diff >= 20
    refs = {}
    for f in sorted(os.listdir(REF)):
        if f.endswith(".png"):
            w, h, px = read_png(os.path.join(REF, f))
            if (w, h) == (16, 16):
                refs[f] = sil(["O" if c[3] else "." for c in row]
                              for row in px)
    print("  Силуэтное отличие от ближайшего ванильного рефа:")
    for base, _refs2 in SPRITES:
        for v in ("v1", "v2"):
            name = f"{base}_{v}"
            ours = sil(MASKS[name][1])
            best, bestf = 10 ** 9, ""
            for f, rs in refs.items():
                diff = sum(1 for a, b in zip(ours, rs)
                           for ca, cb in zip(a, b) if (ca == ".") != (cb == "."))
                if diff < best:
                    best, bestf = diff, f
            print(f"    {name:30s} min-diff {best:4d} px  ({bestf})")
            assert best >= 20, f"{name}: силуэт слишком близок к {bestf}"


def check_stages():
    """ТЗ в11: стадии различимы (diff > 15px), ягодность по стадиям,
    plains_bush = stage3 без ягод (diff > 15px)."""
    print("  Diff-таблица стадий (пиксель-diff масок, v1↔v1 и v2↔v2):")
    stages = ["plains_berry_bush_stage0", "plains_berry_bush_stage1",
              "plains_berry_bush_stage2", "plains_berry_bush_stage3"]
    for v in ("v1", "v2"):
        for i in range(len(stages)):
            for j in range(i + 1, len(stages)):
                a = MASKS[f"{stages[i]}_{v}"][1]
                b = MASKS[f"{stages[j]}_{v}"][1]
                d = px_diff(a, b)
                mark = "OK" if (i >= 1 and j >= 1 and d > 15) else "--"
                print(f"    {v}: {stages[i][-6:]} ↔ {stages[j][-6:]}: {d:3d} px {mark}")
                if i >= 1 and j >= 1:      # stage1/2/3 между собой
                    assert d > 15, f"{v}: {stages[i]}↔{stages[j]} diff {d} <= 15"
        # plains_bush vs stage3 — тот же силуэт, но без ягод: diff > 15px
        d = px_diff(MASKS[f"plains_bush_{v}"][1],
                    MASKS[f"plains_berry_bush_stage3_{v}"][1])
        print(f"    {v}: plains_bush ↔ stage3: {d:3d} px (>15, ягоды убраны)")
        assert d > 15, f"{v}: plains_bush слишком близок к stage3"

    # ягодность: stage2 = 3 ягоды, stage3 = 5–6, stage0/1 и plains_bush = 0
    print("  Координаты ягод 2×2 (x,y — левый-верхний px; std=[h b/b d], "
          "mir=[b h/d b]):")
    expect = {"plains_berry_bush_stage0": 0, "plains_berry_bush_stage1": 0,
              "plains_berry_bush_stage2": 3, "plains_bush": 0}
    for name, (pal, rows) in sorted(MASKS.items()):
        for ch in "bdh":
            if ch in pal and name.startswith(("plains_berry_bush", "plains_bush")):
                berries = berry_blocks(rows)
                base = name.rsplit("_v", 1)[0]
                if base in expect:
                    assert len(berries) == expect[base], \
                        f"{name}: ягод {len(berries)} != {expect[base]}"
                if base == "plains_berry_bush_stage3":
                    assert 5 <= len(berries) <= 6, \
                        f"{name}: ягод {len(berries)} вне 5..6"
                coords = " ".join(f"({x},{y}){o}" for (x, y), o in berries)
                print(f"    {name:30s} ягод={len(berries)}: {coords}")
                break

    # item: ровно 3 ягоды (ищем 'h' — по одному на ягоду 3px)
    for v in ("v1", "v2"):
        rows = MASKS[f"plains_berries_{v}"][1]
        nh = sum(r.count("h") for r in rows)
        assert nh == 3, f"plains_berries_{v}: 'h' {nh} != 3 ягод"
        print(f"    plains_berries_{v}: ягод(3px)={nh}")


def dump_pixmap(name):
    """Печать карты пикселей спрайта (перечитывание out/) — для самопроверки."""
    pal, rows = MASKS[name]
    inv = {}
    for ch, c in pal.items():
        inv[c] = ch
    w, h, px = read_png(os.path.join(OUT, f"{name}.png"))
    print(f"  == {name} ==")
    print("     " + "".join(str(x % 10) for x in range(w)))
    for y in range(h):
        line = ""
        for x in range(w):
            r, g, b, a = px[y][x]
            line += inv.get((r, g, b), "?") if a else "."
        assert "?" not in line, f"{name}: px вне палитры в строке {y}"
        assert line == rows[y], f"{name}: строка {y} не совпала с маской"
        print(f"   {y:2d} {line}")


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(CMP, exist_ok=True)

    print("Статические проверки масок:")
    check_masks()
    print("Проверки стадий/ягод:")
    check_stages()

    print(f"Генерирую {len(MASKS)} спрайтов в {OUT}")
    for name, (pal, rows) in MASKS.items():
        w, h = SIZES[name]
        write_png(os.path.join(OUT, f"{name}.png"), w, h, m2px(rows, pal))

    print("Сравнительные листы (§7.2):")
    for base, ref_files in SPRITES:
        make_compare(base, ref_files)
        print(f"  compare/{base}.png  (соседи: {', '.join(ref_files)})")

    print("Валидация перечитыванием (размер/альфа/RGB=0/тона/розовый):")
    for name, (pal, _rows) in sorted(MASKS.items()):
        n, hexes = validate(name, pal)
        print(f"  {name:30s} 16x16 a in {{0,255}} тонов={n}: {hexes}")

    print("Пиксель-карты (перечитывание out/ == MASKS):")
    for base, _refs in SPRITES:
        for v in ("v1", "v2"):
            dump_pixmap(f"{base}_{v}")

    for base, _refs in SPRITES:
        w, h, _ = read_png(os.path.join(CMP, f"{base}.png"))
        print(f"  compare/{base}.png: {w}x{h}")
    print("OK")


if __name__ == "__main__":
    main()
