#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Волна 9 — РАСТЕНИЯ (АГЕНТ №3). Территория: tools/w9_plants/**.

ТЗ: docs/TEXTURE_SPEC.md + §2.1 (изучить оригиналы), §2.4 (асимметрия),
§7.1 (ЗАПРЕЩЁН процедурный шум/random — только рукописные пиксель-маски
16 строк x 16 символов), §7.2 (сравнение с ванильным соседом, зум x8 nearest).

Python здесь — ТОЛЬКО: запись PNG (write_png), чтение для проверок (read_png),
сборка сравнительных листов. Каждый пиксель задан вручную в MASKS ниже.
Палитры и приёмы ванили выписаны в PALETTES.md (рефы извлечены в ref/).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from gen_texture_pass2 import read_png, write_png  # noqa: E402

OUT = os.path.join(HERE, "out")
CMP = os.path.join(HERE, "compare")
REF = os.path.join(HERE, "ref")

# ------------------------------------------------------------------ тона
# Ванильные (пиксель-в-пиксель из ref/, см. PALETTES.md):
DAN_Y1 = (0xFF, 0xEC, 0x4F)   # dandelion: светлый лепесток (контур головки)
DAN_Y2 = (0xFE, 0xD6, 0x39)   # dandelion/sunflower: средний жёлтый
SUN_O1 = (0xF1, 0x9D, 0x25)   # sunflower: оранжевое кольцо центра
SUN_O2 = (0xBD, 0x6A, 0x22)   # sunflower/dandelion: тёмный центр
DAN_S  = (0x17, 0x7C, 0x04)   # dandelion: стебель
DAN_L  = (0x4A, 0x8F, 0x28)   # dandelion: лист
SBB_M  = (0x28, 0x62, 0x40)   # sweet_berry_bush: тело куста
SBB_K  = (0x1D, 0x38, 0x22)   # sweet_berry_bush: дырки/веточка/тень
SBB_H  = (0x48, 0x7F, 0x4F)   # sweet_berry_bush: светлый лист (акцент)


def bake(tex, tint):
    """oak_leaves/grass — tint-маски: в игре пиксель умножается на цвет биома.
    Запечённый тон = floor(tex * tint / 255) по каналам (детерминированно)."""
    return tuple((t * c) // 255 for t, c in zip(tex, tint))


OAK_HI  = (0xB9, 0xBC, 0xB9)   # самый светлый тон oak_leaves
FOLIAGE = (0x77, 0xAB, 0x2F)   # plains foliage tint (MC 1.20.1)
OAK_L   = bake(OAK_HI, FOLIAGE)  # -> #567E22, олива (подсвет равнинного куста)

# Янтарно-медовые ягоды (свой цвет, семейство #D9A33C, 3 тона):
BER_HI = (0xF0, 0xC5, 0x6A)   # блик 1px
BER_BD = (0xD9, 0xA3, 0x3C)   # тело
BER_SH = (0x96, 0x65, 0x1F)   # тень 1px

# --------------------------------------------------------------- палитры
PAL_BUTTERCUP = {"y": DAN_Y1, "Y": DAN_Y2, "O": SUN_O1, "o": SUN_O2,
                 "s": DAN_S, "l": DAN_L}                        # 6 тонов
PAL_BUSH01 = {"L": OAK_L, "M": SBB_M, "K": SBB_K}               # 3 тона
PAL_BUSH2  = dict(PAL_BUSH01, h=BER_HI, b=BER_BD)               # 5 тонов
PAL_BUSH3  = dict(PAL_BUSH01, h=BER_HI, b=BER_BD, d=BER_SH)     # 6 тонов
PAL_PBUSH  = dict(PAL_BUSH01, H=SBB_H)                          # 4 тона
PAL_ITEM   = {"L": OAK_L, "M": SBB_M, "K": SBB_K,
              "h": BER_HI, "b": BER_BD, "d": BER_SH}            # 6 тонов

# ------------------------------------------------- рукописные маски 16x16
# Никакого procedural-носа: каждая строка — 16 символов, '.' = альфа 0.

MASKS = {}

# 1) buttercup — «одуванчик x подсолнух». Головка 5-6px, несимметричная:
#    остриё сверху x6, левый выступ x4@r6, правый x9@r6-7, вырез снизу-справа.
#    Лепестки: светлый y верх / насыщеннее Y низ. Серединка 2px O+o (тон
#    sunflower-центра). Стебель 2px (s, тон dandelion) высотой 6, шейка 1px.
#    Зубцы: 2 справа (r11 x9-10, r13 x9) + 1 слева (r12 x5-6) — другая высота.
MASKS["buttercup_v1"] = (PAL_BUTTERCUP, [
    "................",
    "................",
    "................",
    "................",
    "......y.........",
    ".....yyYy.......",
    "....yYOoYy......",
    ".....yYYYy......",
    "......YY........",
    ".......s........",
    ".......ss.......",
    ".......ssll.....",
    ".....llss.......",
    ".......ssl......",
    ".......ss.......",
    ".......ss.......",
])

# buttercup v2 — та же семья, другая особь: кончик x7-8, остриё слева x5@r6,
#    плечо справа x10@r6-7, центр вертикальный o/r6 + O/r7, стебель-зигзаг
#    (уходит влево), зубцы: 2 слева (r11 x4-5, r13 x5) + 1 справа (r12 x8-9).
MASKS["buttercup_v2"] = (PAL_BUTTERCUP, [
    "................",
    "................",
    "................",
    "................",
    ".......yy.......",
    "......yyYy......",
    ".....yYYoYy.....",
    "......yYOyy.....",
    ".......Yy.......",
    ".......s........",
    "......ss........",
    "....llss........",
    "......ssll......",
    ".....lss........",
    "......ss........",
    ".....ss.........",
])

# 2) plains_berry_bush_stage0 — саженец: тонкий стебель K-зигзаг, 4 иголки
#    (лево r10, право r11, лево r12 из 2px, право r13), кончик L, корень K.
MASKS["plains_berry_bush_stage0_v1"] = (PAL_BUSH01, [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    ".......L........",
    ".....LMK........",
    ".......KML......",
    "....LM.K........",
    "......MKML......",
    ".....KMK........",
    "......KKM.......",
])

# stage0 v2 — стебель x8, иголки: лево r10, право r11+r12, лево-низ r13;
#    основание смещено влево (r15 x6-7) — асимметрия.
MASKS["plains_berry_bush_stage0_v2"] = (PAL_BUSH01, [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "........L.......",
    "......LMK.......",
    "........KML.....",
    "...LM...K.......",
    ".....MMMKML.....",
    "......MKK.......",
    ".......KKM......",
])

# 3) stage1 — молодой куст: рваный купол 9-11px (масса r5-13 + остриё r4),
#    3 тона L/M/K, дырки 1-2px (r8 x6, r10 x9, r12 x4), веточка — тёмные K
#    (r12 x6-7 и вкрапления), рваные концы r14-15.
MASKS["plains_berry_bush_stage1_v1"] = (PAL_BUSH01, [
    "................",
    "................",
    "................",
    "................",
    "....M...M.......",
    ".....MLMM.......",
    "....MMLMMKM.....",
    "...MLMMMMLMMM...",
    "...MMM.LMMKM....",
    "..MLMKMMMMLMM...",
    "..MMMLMMK.MML...",
    "...MMKMMLMMKM...",
    "...M.MKKMLMMM...",
    "...MMMKMMKMM....",
    "....KM.KMK......",
    ".....MK..K......",
])

# stage1 v2 — остриё x6, отдельные рваные px (r5 x10, r7 x12), дырки
#    r8 x6 / r10 x7 / r12 x8, крона смещена, основание левее (r15 x5-6).
MASKS["plains_berry_bush_stage1_v2"] = (PAL_BUSH01, [
    "................",
    "................",
    "................",
    "................",
    "......M...M.....",
    ".....MMLM.M.....",
    "....MLMMKMM.....",
    "..MMMMLMMMM.M...",
    "..MLMM.MMKMMM...",
    ".MMMKMMLMMMLM...",
    ".MLMMMM.MMMKM...",
    "..MMKMMMLMKMM...",
    "....MMKM.MMK....",
    "....MKMMKMM.....",
    ".....KM.KM......",
    "....MK...K......",
])

# 4) stage2 — силуэт stage1_v1 чуть шире (r6 +x11, r7 +x2, r8 +x12, r10 +x12)
#    + 3 ягоды 2px [h|b] (свой янтарь, НЕ красный): r7 x7-8, r10 x1-2, r12 x9-10.
MASKS["plains_berry_bush_stage2_v1"] = (PAL_BUSH2, [
    "................",
    "................",
    "................",
    "................",
    "....M...M.......",
    ".....MLMM..M....",
    "....MMLMMKMM....",
    "..MLMMMhbMMM....",
    "...MMM.LMMKMM...",
    ".MMLMKMMMMLMM...",
    ".hbMLMMK.MMLM...",
    "..MMKMMLMMKM....",
    "...M.MKKMhbMM...",
    "...MMMKMMKM.M...",
    "....KM.KMK......",
    ".....MK..K......",
])

# stage2 v2 — силуэт stage1_v2 шире (r7 +x2/x11, r8 +x1, r11 +x13),
#    3 ягоды: r7 x5-6, r10 x9-10, r13 x7-8 (в тени K-ветки).
MASKS["plains_berry_bush_stage2_v2"] = (PAL_BUSH2, [
    "................",
    "................",
    "................",
    "................",
    "......M...M.....",
    ".....MMLM.M.....",
    "....MLMMKMM.....",
    "..MMMhbMMMLM....",
    ".MMLMM.MMKMMM..M",
    ".MMMKMMLMMMLM...",
    ".MLMMMM.MhbKMM..",
    "..MMKMMMLMKMM...",
    "....MMKM.MMK....",
    "....MKhbKMM.....",
    ".....KM.KM......",
    "....MK...KM.....",
])

# 5) stage3 — зрелый: силуэт полнее (r2-15, до x1..x13, дырок меньше: r8 x4,
#    r10 x9) + 5 ягод 2x2 [h b / b d] несимметрично по кроне:
#    (r4-5 x5-6), (r5-6 x11-12), (r7-8 x9-10), (r9-10 x2-3), (r11-12 x7-8).
MASKS["plains_berry_bush_stage3_v1"] = (PAL_BUSH3, [
    "................",
    "..........M.....",
    ".......M..M.....",
    "......MLMM...M..",
    "....MhbMMLMM....",
    "...MMbdMLMMhb...",
    "..MLMMMMLMMbdM..",
    ".MMMKMMMLhbMMM..",
    ".MMM.LMMMbdMKM..",
    ".MhbMLMMKMMMML..",
    "..bdMMMKM.MMMMM.",
    "..MMMKMhbLMKM...",
    "....MMMbdMMK.M..",
    "....KMMMMKMM....",
    "....KM.K.MK.....",
    ".....MKK.KM.....",
])

# stage3 v2 — полнее иначе: острия r2 x6/x9, 6 ягод 2x2:
#    (r3-4 x8-9), (r6-7 x4-5), (r7-8 x11-12), (r9-10 x2-3), (r10-11 x7-8),
#    (r12-13 x10-11) — слева-вверху пусто, справа-вверху пусто (асимметрия).
MASKS["plains_berry_bush_stage3_v2"] = (PAL_BUSH3, [
    "................",
    "................",
    "......M..M......",
    ".....MLMhb....M.",
    "....MMMMbdMLM...",
    "...MLMMMMLKMM...",
    "..MMhbMLMMMLM...",
    ".MMMbdKMMMLhbM..",
    ".MMMMLMKMMMbdK..",
    ".MhbMLMMKMMMLM..",
    "..bdMMMhbMMKMM.M",
    "...MMMMbdMKMML..",
    "....MMKMMLhbMK..",
    ".....MMMMMbdK.M.",
    "......KM.KM.....",
    "....MKK..KM.....",
])

# 6) plains_bush — взрослый БЕЗ ягод: тот же силуэт stage3_v1, ягодные px
#    заделаны M/L, добавлены 2 листовых акцента светлее H (r11 x7, r12 x8).
MASKS["plains_bush_v1"] = (PAL_PBUSH, [
    "................",
    "..........M.....",
    ".......M..M.....",
    "......MLMM...M..",
    "....MMMMMLMM....",
    "...MMMMMLMMML...",
    "..MLMMMMLMMMMM..",
    ".MMMKMMMLMMMMM..",
    ".MMM.LMMMMMMKM..",
    ".MMMMLMMKMMMML..",
    "..MMMMMKM.MMMMM.",
    "..MMMKMHMLMKM...",
    "....MMMMHMMK.M..",
    "....KMMMMKMM....",
    "....KM.K.MK.....",
    ".....MKK.KM.....",
])

# plains_bush v2 — силуэт stage3_v2 без ягод, акценты H: r10 x7, r12 x10.
MASKS["plains_bush_v2"] = (PAL_PBUSH, [
    "................",
    "................",
    "......M..M......",
    ".....MLMML....M.",
    "....MMMMMMMLM...",
    "...MLMMMMLKMM...",
    "..MMMMMLMMMLM...",
    ".MMMMMKMMMLLMM..",
    ".MMMMLMKMMMMMK..",
    ".MMMMLMMKMMMLM..",
    "..MMMMMHMMMKMM.M",
    "...MMMMMMMKMML..",
    "....MMKMMLHLMK..",
    ".....MMMMMMMK.M.",
    "......KM.KM.....",
    "....MKK..KM.....",
])

# 7) plains_berries (item) — гроздь как sweet_berries, но свои янтарные ягоды
#    3px (.hb / bbd / .b.): ягода A вверху-справа (r3-5 x8-10), B слева
#    (r7-9 x5-7), C внизу (r10-12 x7-9); лист L+M вверху-слева, черенок K.
MASKS["plains_berries_v1"] = (PAL_ITEM, [
    "................",
    "................",
    "................",
    "..L......hb.....",
    "..MM.KKKbbd.....",
    "...MK....b......",
    "....KK..........",
    "......hb........",
    ".....bbd........",
    "......b.........",
    ".......Khb......",
    "......bbd.......",
    ".......b........",
    "................",
    "................",
    "................",
])

# plains_berries v2 — черенок вверху-по центру, лист справа (L+M), ягоды:
#    A слева вверху (r4-6 x4-6), B внизу-справа (r9-11 x8-10),
#    C внизу-слева (r10-12 x4-6).
MASKS["plains_berries_v2"] = (PAL_ITEM, [
    "................",
    "................",
    "........K.......",
    "........KKL.....",
    ".....hbK.MM.....",
    "....bbdK........",
    ".....b.K........",
    ".......KK.......",
    ".......K.K......",
    "......K.hb......",
    ".....hb.bbd.....",
    "....bbd..b......",
    ".....b..........",
    "................",
    "................",
    "................",
])

# (out_name, ref-сосед для сравнения)
SPRITES = [
    ("buttercup", "dandelion.png"),
    ("plains_berry_bush_stage0", "sweet_berry_bush_stage0.png"),
    ("plains_berry_bush_stage1", "sweet_berry_bush_stage1.png"),
    ("plains_berry_bush_stage2", "sweet_berry_bush_stage2.png"),
    ("plains_berry_bush_stage3", "sweet_berry_bush_stage3.png"),
    ("plains_bush", "sweet_berry_bush_stage3.png"),
    ("plains_berries", "sweet_berries.png"),
]

# ------------------------------------------------------------- запись/сборка


def m2px(rows, pal):
    out = []
    for y, r in enumerate(rows):
        assert len(r) == 16, f"строка {y}: длина {len(r)} != 16"
        line = []
        for c in r:
            if c == ".":
                line.append((0, 0, 0, 0))
            else:
                assert c in pal, f"строка {y}: символ {c!r} не в палитре"
                line.append(tuple(pal[c]) + (255,))
        out.append(line)
    assert len(rows) == 16, f"строк {len(rows)} != 16"
    return out


ZOOM = 8
CELL = 8
BORDER = 4
SEP = 4
CHK_A = (150, 150, 150, 255)
CHK_B = (104, 104, 104, 255)
LINE = (24, 24, 24, 255)


def make_compare(base, ref_file):
    """§7.2: слева ванильный сосед, справа v1 и v2; зум x8 nearest."""
    panels = []
    w, h, px = read_png(os.path.join(REF, ref_file))
    assert (w, h) == (16, 16), ref_file
    panels.append(px)
    for v in ("v1", "v2"):
        w, h, px = read_png(os.path.join(OUT, f"{base}_{v}.png"))
        panels.append(px)
    pw = 16 * ZOOM
    width = BORDER * 2 + pw * 3 + SEP * 2
    height = BORDER * 2 + pw
    canvas = [[LINE] * width for _ in range(height)]
    for i, ppx in enumerate(panels):
        ox = BORDER + i * (pw + SEP)
        oy = BORDER
        for y in range(pw):
            for x in range(pw):
                canvas[oy + y][ox + x] = (
                    CHK_A if ((x // CELL + y // CELL) % 2 == 0) else CHK_B)
        for y in range(16):
            for x in range(16):
                c = ppx[y][x]
                if c[3] == 255:
                    for dy in range(ZOOM):
                        for dx in range(ZOOM):
                            canvas[oy + y * ZOOM + dy][ox + x * ZOOM + dx] = c
    write_png(os.path.join(CMP, f"{base}.png"), width, height, canvas)


def validate(name, pal):
    """Перечитать out/: размер 16x16, альфа бинарна, тона ⊆ палитра."""
    path = os.path.join(OUT, f"{name}.png")
    w, h, px = read_png(path)
    assert (w, h) == (16, 16), f"{name}: размер {w}x{h}"
    alphas, tones = set(), {}
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[y][x]
            alphas.add(a)
            if a == 255:
                tones[(r, g, b)] = tones.get((r, g, b), 0) + 1
    assert alphas <= {0, 255}, f"{name}: альфа не бинарна {sorted(alphas)}"
    declared = set(tuple(c) for c in pal.values())
    extra = set(tones) - declared
    assert not extra, f"{name}: тона вне палитры {sorted(extra)}"
    assert len(tones) <= 6, f"{name}: тонов {len(tones)} > 6"
    hexes = " ".join(f"#{r:02X}{g:02X}{b:02X}x{n}"
                     for (r, g, b), n in sorted(tones.items(),
                                                key=lambda kv: -kv[1]))
    return len(tones), hexes


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(CMP, exist_ok=True)

    def sil(rows):
        return ["".join("." if c == "." else "#" for c in r) for r in rows]

    # plains_bush = силуэт stage3 без ягод (проверка компоновки)
    for a, b in [("plains_berry_bush_stage3_v1", "plains_bush_v1"),
                 ("plains_berry_bush_stage3_v2", "plains_bush_v2")]:
        assert sil(MASKS[a][1]) == sil(MASKS[b][1]), f"силуэт {b} != {a}"

    print(f"запечённый oak-light (plains): #{OAK_L[0]:02X}{OAK_L[1]:02X}{OAK_L[2]:02X}")
    print(f"запись {len(MASKS)} спрайтов в {OUT}")
    for name, (pal, rows) in MASKS.items():
        write_png(os.path.join(OUT, f"{name}.png"), 16, 16, m2px(rows, pal))

    print("сравнительные листы (§7.2):")
    for base, ref in SPRITES:
        make_compare(base, ref)
        print(f"  compare/{base}.png  (ref: {ref})")

    print("валидация (перечитано с диска):")
    for name, (pal, _rows) in MASKS.items():
        n, hexes = validate(name, pal)
        print(f"  {name:34s} 16x16 альфа∈{{0,255}} тонов={n}: {hexes}")
    for base, _ref in SPRITES:
        w, h, _ = read_png(os.path.join(CMP, f"{base}.png"))
        print(f"  compare/{base}.png: {w}x{h}")
    print("OK")


if __name__ == "__main__":
    main()
