#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Волна 10 — РАСТЕНИЯ (АГЕНТ №3). Территория: tools/w10_plants/**.

ТЗ: docs/TEXTURE_SPEC.md (§2 сетка/запрет HD, §2.4 асимметрия и «не копипасть
ванильные спрайты», §7.1 рукописные маски — procedural-шум/random ЗАПРЕЩЕНЫ,
§7.2 сравнение с ванильным соседом zoom x8).

11 слотов × 2 варианта (v1/v2); слот 11 (side ковров) НЕ рисуется — оркестратор
выводит его из tops. Палитры выписаны в PALETTES.md (рефы извлечены в ref/).
Python здесь — ТОЛЬКО: запись/чтение PNG, сборка сравнительных листов,
валидация перечитыванием. Каждый пиксель задан вручную в MASKS.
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
# Все — пиксель-в-пиксель из ref/ (см. PALETTES.md §1–§3).

# grass.png — gray-набор tint-маски (tall_grass_lush; в игре красится биомом)
GR_H = (0xB8, 0xB7, 0xB8)   # светлые острия
GR_A = (0xA0, 0xA0, 0xA0)   # основной средний
GR_C = (0x91, 0x91, 0x91)   # средний
GR_B = (0x83, 0x81, 0x83)   # средне-тёмный
GR_D = (0x76, 0x77, 0x76)   # тёмный
GR_F = (0x6C, 0x6C, 0x6C)   # темнейший (низ)

# fern.png — gray-набор (tall_grass_bushy)
FE_L = (0xA5, 0xA2, 0xA5)   # светлые кончики перьев
FE_S = (0x94, 0x91, 0x94)   # светлый средний
FE_E = (0x8C, 0x8A, 0x8C)   # средний
FE_P = (0x7C, 0x7E, 0x7C)   # средне-тёмный
FE_N = (0x6B, 0x6E, 0x6B)   # тёмный
FE_K = (0x58, 0x59, 0x58)   # темнейший

# tall_grass_bottom.png — gray-набор (tall_grass_wild)
TG_H = (0xAC, 0xAA, 0xAC)   # светлые острия
TG_S = (0x94, 0x91, 0x94)   # средний светлый
TG_M = (0x83, 0x81, 0x83)   # средний
TG_N = (0x73, 0x75, 0x73)   # тёмный
TG_K = (0x67, 0x69, 0x67)   # темнейший

# allium.png — розовая палитра (lupine_pink) + зелень стебля
AL_P = (0xD2, 0xA6, 0xF6)   # светлый
AL_M = (0xB8, 0x78, 0xED)   # база
AL_D = (0x7B, 0x4E, 0xA0)   # тень
ST_S = (0x4A, 0x8F, 0x28)   # стебель/лист (тон стебля allium)
ST_L = (0x55, 0xAB, 0x2D)   # светлый зубец листа
ST_K = (0x17, 0x7C, 0x04)   # корень

# Фиолетовый сдвиг allium (PALETTES.md §3): ОДИН детерминированный пересчёт
# H := 5/6 (hue лилового lilac_top #D380D3), S/V сохранены → (r,g,b)=(max,min,max)
VI_P = (0xF6, 0xA6, 0xF6)   # из #D2A6F6
VI_M = (0xED, 0x78, 0xED)   # из #B878ED
VI_D = (0xA0, 0x4E, 0xA0)   # из #7B4EA0

# pink_petals.png — розовый ковёр (rim/ядра/лепестки)
PP_L = (0xFC, 0xCB, 0xE7)   # rim светлый (основной)
PP_M = (0xF7, 0xB9, 0xDC)   # rim средний
PP_B = (0xF6, 0xA1, 0xD4)   # база
PP_K = (0xE5, 0x63, 0xA3)   # ядро
PP_P = (0xF5, 0xDA, 0xEF)   # бледный одиночный лепесток

# oxeye_daisy.png — белый ковёр
OX_W = (0xF7, 0xF7, 0xF7)   # белый лепесток
OX_G = (0xD6, 0xE8, 0xE8)   # бледный
OX_S = (0x9B, 0xBD, 0xBD)   # серая тень
OX_Y = (0xFE, 0xD6, 0x39)   # жёлтый центр

# wheat_stage7.png — 3 жёлтых тона снопа
WH_D = (0xDC, 0xBB, 0x65)   # светлое зерно/остяги
WH_B = (0xCD, 0xB1, 0x59)   # зерно база
WH_A = (0xA6, 0x95, 0x53)   # тень зерна/стебель (он же «сухая травинка»)
# oak_log.png тёмные — перевязь снопа
LG_T = (0x4C, 0x3D, 0x26)   # перевязь
LG_K = (0x38, 0x2B, 0x18)   # узел перевязи

# oak_leaves × #77AB2F (запечённые, PALETTES.md §2) — shrub_leafy
OK_O = (0x56, 0x7E, 0x22)   # светлый
OK_M = (0x46, 0x66, 0x1C)   # средний
OK_K = (0x30, 0x43, 0x13)   # тёмный
# azalea_plant.png зелень + ствол
AZ_Z = (0x70, 0x92, 0x2D)   # яркая зелень
AZ_Y = (0x50, 0x69, 0x2C)   # основная зелень
AZ_T = (0x44, 0x30, 0x0F)   # ствол (тёмный низ)

# fern × #77AB2F (запечённые) — shrub_wild
BF_L = (0x4D, 0x6C, 0x1E)   # светлый
BF_M = (0x41, 0x5C, 0x19)   # средний
BF_N = (0x31, 0x49, 0x13)   # тёмный средний
BF_K = (0x29, 0x3B, 0x10)   # темнейший

# --------------------------------------------------------------- палитры
PAL_LUSH = {"h": GR_H, "a": GR_A, "c": GR_C, "b": GR_B, "d": GR_D, "f": GR_F}
PAL_BUSHY = {"l": FE_L, "s": FE_S, "e": FE_E, "p": FE_P, "n": FE_N, "k": FE_K}
PAL_WILD = {"h": TG_H, "s": TG_S, "m": TG_M, "n": TG_N, "k": TG_K}
PAL_LUP_P = {"p": AL_P, "m": AL_M, "d": AL_D, "s": ST_S, "l": ST_L, "k": ST_K}
PAL_LUP_V = {"P": VI_P, "M": VI_M, "D": VI_D, "s": ST_S, "l": ST_L, "k": ST_K}
PAL_CPINK = {"l": PP_L, "m": PP_M, "b": PP_B, "k": PP_K, "p": PP_P}
PAL_CWHITE = {"w": OX_W, "g": OX_G, "s": OX_S, "y": OX_Y}
PAL_SHEAF = {"d": WH_D, "b": WH_B, "a": WH_A, "t": LG_T, "k": LG_K}
PAL_LEAFY = {"o": OK_O, "m": OK_M, "k": OK_K, "z": AZ_Z, "y": AZ_Y, "t": AZ_T}
PAL_SHWILD = {"l": BF_L, "m": BF_M, "n": BF_N, "k": BF_K, "w": WH_A}

# ------------------------------------------------- рукописные маски (§7.1)
# '.' = альфа 0 (RGB=0). Никакого procedural-носа: каждая строка вручную.

MASKS = {}   # name -> (palette, rows)
SIZES = {}   # name -> (w, h); по умолчанию 16x16

# 1) tall_grass_lush — пучок 7 травинок высотой 10–14 (своя раскладка:
#    веер из общего основания x3–12, кончики r1–r5, плотный низ r9–15).
#    Тоны ТОЛЬКО gray-набор grass.png. Кончики светлее (h/a), низ темнее (d/f).
MASKS["tall_grass_lush_v1"] = (PAL_LUSH, [
    "................",
    ".......h...h....",
    "...a...c...a....",
    "...a...c.b.a....",
    ".d..a...ca..b...",
    ".d..ac..ca..b.a.",
    "..d..ac.b.b.bc..",
    "...d.acb..bc.c..",
    "....dddcbd..d...",
    "...cdbdfdcdbd...",
    "...cdbdfdbdfd...",
    "..dfdbdfdfdbdf..",
    "..fdbdfdbdfdfd..",
    ".dfdbdfdfbdfdf..",
    ".fdfdbdfdfdbdfd.",
    "dfdfdfbdfdfdfdf.",
])

# lush v2 — другая особь: веер смещён (высокие x4/x8, правая сторона ниже),
#    основание уходит вправо до x15, левый край r15 свободен.
MASKS["tall_grass_lush_v2"] = (PAL_LUSH, [
    "................",
    "....h...h.......",
    ".a..a..c...a....",
    ".a..a.c.c.a.....",
    "..c.aa.c.c..b.c.",
    "..c.c.a.a..bba..",
    "...d.c.b.b..bbc.",
    "....d.bb.b.cd.c.",
    "....dbbcdd.bdd..",
    "...bdbdfdbdfbbc.",
    "...cdbdfdbdfdbd.",
    "..dfdbdfdbdfdbf.",
    "..fdfbdfdbdfdfd.",
    "..dfdfbdfdfbdfd.",
    ".dfdfdfbdfdfdfd.",
    ".fdfdfdfdfdfdfdf",
])

# 2) tall_grass_bushy — густой широкий пучок, fern-язык: 3 верхушки-пера
#    (x8 r1, x3 r2, x13 r2), зубчатые гребёнки-перья, ажурные зубцы по краям,
#    тёмная середина (n/k). Тоны ТОЛЬКО gray-набор fern.png.
MASKS["tall_grass_bushy_v1"] = (PAL_BUSHY, [
    "................",
    "........l.......",
    "...l....s....l..",
    "..ls...ss..sls..",
    ".esls.espe.esle.",
    "selesenppneeslse",
    ".elsennppnnesle.",
    "penennpkpnenes..",
    ".enenknkknknene.",
    ".nenknkknkknkne.",
    "..nknknkknknkn..",
    "..knkknknkknkk..",
    "...knkknkknkk...",
    "....knkkknkk....",
    ".....kknkkn.....",
    "....nkknkkkn....",
])

# bushy v2 — ниже и шире: две верхушки (x4/x11), мост-срастание r5, крайние
#    зубцы x0 r6 и x15 нет (асимметрия), основание смещено вправо (r15 x6–10).
MASKS["tall_grass_bushy_v2"] = (PAL_BUSHY, [
    "................",
    "................",
    "....l......l....",
    "...lsl....lsl...",
    "..lesel..lesel..",
    ".esnennpnennse..",
    "pnepknpknpnenep.",
    "nenknkknkknknen.",
    ".nenkknknkknken.",
    ".knknkknknkknk..",
    ".nknknkknknknkn.",
    "..knkknkknkknk..",
    "..nkknknkknkkn..",
    "...knkknknkk....",
    "...nkknkknk.....",
    "..kknkknkkn.....",
])

# 3) tall_grass_wild — 7 тонких травинок 13–15 px, у 3 из них колосок-точка
#    (тёмный k px на кончике + светлый h под ним): x2 r1, x8 r1, x13 r2.
#    Тоны ТОЛЬКО gray-набор tall_grass_bottom; редкое основание (не плотное).
MASKS["tall_grass_wild_v1"] = (PAL_WILD, [
    "................",
    "...k....k.......",
    "...h..s.h..s.k..",
    ".s.s..s.s..m.h.s",
    ".s.s..s.s..m.s.s",
    ".m.m..m.s..m.s.m",
    ".m.m..m.m..n.m.m",
    ".n.n..m.m..n.m.n",
    "..nn..n.n..n.nn.",
    "..kk..n.n..k.nn.",
    "....k.k.k.k.kk..",
    ".....kk.kk.kk...",
    ".....knknkkn....",
    "....knkknkkn....",
    "....nkknkknk....",
    ".....knkknk.....",
])

# wild v2 — 6 травинок, 2 колоска (x5 r1, x12 r2), основание смещено влево
#    (пучок r11–15 x2–11), правая травинка x14 короче.
MASKS["tall_grass_wild_v2"] = (PAL_WILD, [
    "................",
    ".....k..........",
    ".....h...s...k..",
    "..s..s.m.s...h..",
    "..s..s.m.m..s.m.",
    "..s..m.m.m..s.m.",
    "..m..m.n.m..m.m.",
    "..m..n.n.n..m.n.",
    "..n..n.k.n..k.n.",
    "..n..n.k.k..n.n.",
    "...k.k..kk.k..k.",
    "...k.k.kk.k.k...",
    "...nkknkknkk....",
    "..kknkknkknk....",
    "..nkknkknkk.....",
    "...knkknkn......",
])

# 4) lupine_pink — 16x32. Вертикальный колос: стебель 2px (x7–8, тон стебля
#    allium #4A8F28), снизу 2 листа-зубца (левый r22–26 x2–6, правый r27–30
#    x9–13, зубцы 1px), корень 1px #177C04. Соцветие r1–15 (15 px): гроздья
#    цветков 2–3 px (p светлый / m база / d тень), плотнее кверху, АСИММЕТРИЧНО:
#    верхушка склонена вправо (r1–2 x8–9), левый выступ r8 x3, правый r10 x12,
#    к низу реже (пробелы r10 x11, r14 x9).
MASKS["lupine_pink_v1"] = (PAL_LUP_P, [
    "................",
    "........d.......",
    ".......dpm......",
    "......dmmpm.....",
    "......pmdmp.....",
    ".....dmpmdd.....",
    ".....mpmdpdm....",
    "....dmpdpdpm....",
    "...dmpdmdpm.....",
    "....mpdmdpmd....",
    ".....dmpdmd.d...",
    ".....mpdpmd.....",
    "......dmpmd.....",
    ".......mpd......",
    ".......dm.d.....",
    ".......m........",
    ".......ss.......",
    ".......ss.......",
    ".......ss.......",
    ".......ss.......",
    ".......ss.......",
    ".......ss.......",
    "......lss.......",
    "....lssss.......",
    "..lssssss.......",
    "...sllsss.......",
    ".....l.ss.......",
    ".......ssll.....",
    ".......ssssssl..",
    ".......sslls....",
    ".......ss.l.....",
    "......kkk.......",
])

# lupine_pink v2 — та же семья, другая особь: верхушка склонена ВЛЕВО (r1 x7),
#    правый выступ r7 x12, левый r11 x3, листья переставлены (правый выше),
#    r30 — зачаток третьего листа слева (x2).
MASKS["lupine_pink_v2"] = (PAL_LUP_P, [
    "................",
    ".......d........",
    "......mpd.......",
    ".....mpmmd......",
    ".....pmdmp......",
    ".....ddmpmd.....",
    "....dmpdmpm.....",
    "....mpdmpdpmd...",
    ".....mpdmdpm....",
    "....dmpdpmd.....",
    ".....mpdmdp.....",
    "...d.dmpdmd.....",
    "......dmpm......",
    ".......dmd......",
    ".......m.d......",
    "......d.........",
    ".......ss.......",
    ".......ss.......",
    ".......ss.......",
    ".......ss.......",
    ".......ss.......",
    ".......ss.......",
    ".......ssl......",
    ".......sslll....",
    ".......ssssssl..",
    ".......sssll....",
    ".......ss.l.....",
    "......lss.......",
    "....llsss.......",
    "...sllsss.......",
    "..l..l.ss.......",
    ".......kkk......",
])

# 5) lupine_violet — ТОТ ЖЕ силуэт (ТЗ), фиолетовая палитра (§3 PALETTES.md):
#    p→P, m→M, d→D детерминированной трансляцией; зелень та же (s/l/k).
_TRANS_V = str.maketrans({"p": "P", "m": "M", "d": "D"})
MASKS["lupine_violet_v1"] = (PAL_LUP_V, [
    r.translate(_TRANS_V) for r in MASKS["lupine_pink_v1"][1]])
MASKS["lupine_violet_v2"] = (PAL_LUP_V, [
    r.translate(_TRANS_V) for r in MASKS["lupine_pink_v2"][1]])

# 6) carpet_pink_top — коврик цветов на ПРОЗРАЧНОМ фоне (травы нет):
#    8 цветков 2–3 px (rim l/m + ядро k, у двух 2px-«бутонов» ядра нет),
#    3 одиночных лепестка 1px (p, один m). Кластеры неравномерные: верх-лево
#    (3), верх-право (2), низ-лево (1), низ-центр (1), право r8 (1). Тайлится.
MASKS["carpet_pink_top_v1"] = (PAL_CPINK, [
    "............m...",
    "................",
    "...l..l......m..",
    "...mkmb....l.l..",
    "...........mk...",
    "....lm..........",
    ".....k........p.",
    ".p..............",
    ".............lm.",
    "................",
    "...lm...........",
    "....k....l......",
    ".........mb.....",
    "................",
    "................",
    ".........p......",
])

# carpet_pink v2 — другие кластеры: верх-центр (3), лево-середина (2),
#    низ-право (2); лепестки-одиночки в других местах.
MASKS["carpet_pink_top_v2"] = (PAL_CPINK, [
    "................",
    ".......l........",
    "...p..mk.l......",
    ".....m...bm.....",
    ".....l..p.......",
    "................",
    "..............p.",
    ".l..............",
    ".mkl............",
    "...mb...........",
    "............lm..",
    "..........m..k..",
    "..........l.....",
    "................",
    "................",
    ".p..............",
])

# 7) carpet_white_top — белая палитра oxeye (w белый / g бледный / s серая
#    тень) + жёлтые центры 1px (y) ровно у 2 цветков (r3 x9, r11 x11).
MASKS["carpet_white_top_v1"] = (PAL_CWHITE, [
    "................",
    "............g...",
    "....w....w......",
    "....gs...ys.....",
    "............wg..",
    "................",
    "..wg............",
    "...s............",
    "g...............",
    ".......w........",
    ".......gs..w....",
    "...........ys...",
    "....w...........",
    "....gs..........",
    "................",
    ".........g......",
])

# carpet_white v2 — 8 цветков, жёлтые центры у r3 x13 и r10 x2; раскладка
#    диагональная (верх-лево → центр → низ-право), лепестки 1px по краям.
MASKS["carpet_white_top_v2"] = (PAL_CWHITE, [
    ".......g........",
    "...w............",
    "...gs........w..",
    "........wg..ys..",
    ".........s......",
    ".....w..........",
    ".....g..........",
    "...........w....",
    "...........gs...",
    "..w.............",
    "..ys............",
    "................",
    ".......wg.......",
    "........s....w..",
    ".............g..",
    "....g...........",
])

# 8) wheat_sheaf — сноп: 6 колосьев веером (зубчатые вершинки-остяги d/b на
#    разной высоте r0–r4), зёрна 2px цепочками (d светлое / b база / a тень),
#    перевязь 1px-полосы t #4C3D26 на строках 9–10 с узлом k #382B18 (r9 x8,
#    r10 x7 — асимметрично), низ слегка расширен (r11 x4–11 → r15 x2–13).
MASKS["wheat_sheaf_v1"] = (PAL_SHEAF, [
    "......d.........",
    "......bd.d......",
    "....b.bbdb.b....",
    "....b.abbb.b..d.",
    ".d.d.abba.bdbb..",
    ".bbba..aba...ba.",
    ".aba...aa...aaa.",
    "..a.a..aa...a.a.",
    "...a.a.aa.a.a...",
    "...tttttkttt....",
    "...ttttkttttt...",
    "....ab.aa.ba....",
    "....aababaaa....",
    "...abaa.aabaa...",
    "..abaaba.ababa..",
    "..aab.aa.aa.ba..",
])

# wheat_sheaf v2 — 7 колосьев (веер шире, крайние x0/x15), узел перевязи
#    с другой стороны (r9 x7, r10 x9), низ расширен до x1–14.
MASKS["wheat_sheaf_v2"] = (PAL_SHEAF, [
    "..........d.....",
    ".....d....b.....",
    ".....bdd.db..b..",
    "...b.bbbbbb..bd.",
    "..db.abbd.aa..bb",
    ".bba.a.aba....bb",
    "bba...aaaa...aba",
    "aa.a..aaaa..a..a",
    "..a.a..aaa.a.a..",
    "..tttttktttttt..",
    "..tttttttktttt..",
    "...ab.aaa.baa...",
    "..aaabaa.aabaa..",
    "..baaabaabaaba..",
    ".aabaa.aba.aaba.",
    ".ba.aaa.aab.aaa.",
])

# 9) shrub_leafy — зелёный кустик-крест: округлый рваный силуэт 13 px (r3–15),
#    запечённые oak×#77AB2F (o светлый верх / m средний / k тёмный низ) +
#    зелень azalea (z яркая / y основная), дырки 1px (r6 x4,x8; r8 x7; r9 x8;
#    r10 x4), тёмный низ-стебель t #44300F (r12–15) с k-корнями.
MASKS["shrub_leafy_v1"] = (PAL_LEAFY, [
    "................",
    "................",
    "................",
    "......zz........",
    "....zoozmy......",
    "...zooym.mz.....",
    "..zo.ymy.oz.....",
    "..oymoymmyom....",
    ".mymykm.ymykm...",
    ".ymkymkm.kmyk...",
    "..mk.mkykmkm....",
    "....kykmkyk.....",
    "......ytty......",
    "......ktt.......",
    "......kttk......",
    ".....kkttk......",
])

# shrub_leafy v2 — крона ниже (12 px, r4–15), вершина смещена вправо (x8–9),
#    widest r8 x1–13, дырки r7 x4 / r9 x6, стебель левее центра (x6–7),
#    корень шире влево (r15 x4–9).
MASKS["shrub_leafy_v2"] = (PAL_LEAFY, [
    "................",
    "................",
    "................",
    "................",
    "........zz......",
    ".....mzoozy.....",
    "...zoyomoyomz...",
    "..oy.mymoykmy...",
    ".ymkmykmkymkmy..",
    ".mkykm.kykmkym..",
    "..kmkykmkykmk...",
    "....kykmkmk.....",
    ".....ytty.......",
    ".....ktt........",
    ".....kttk.......",
    "....kkttkk......",
])

# 10) shrub_wild — высокий тонкий кустик: запечённый fern-силуэт (перо в
#    центре r1–13, зубчатые перья l/m/n, тёмный k низ) + 2 длинные травинки
#    по краям (левая x2→x5, правая x13→x10) + 1 сухая травинка w #A69553
#    справа (x15→x13). Тоны fern ×#77AB2F.
MASKS["shrub_wild_v1"] = (PAL_SHWILD, [
    "................",
    ".......l........",
    "..l....ml.......",
    "..l...lm.l...l..",
    "...m.lmmnml..m..",
    "...m.lmmnnm..m.w",
    "...m.mmnnml.m..w",
    "....nmnnknm.n.w.",
    "....n.nnkn.n.w..",
    "....n.nkk...n.w.",
    ".....k.kk..k.w..",
    ".....k.k...k.w..",
    ".....k.kkk.k.w..",
    ".....kkkk.k..w..",
    "......kkk.k..w..",
    ".....nkkk.k..w..",
])

# shrub_wild v2 — перо наклонено вправо (верхушка x8), правая травинка выше
#    (r1–15, 15 px), левая короче; сухая травинка СЛЕВА-внутри (x5→x6);
#    крона рванее (r7 зубец k x9).
MASKS["shrub_wild_v2"] = (PAL_SHWILD, [
    "................",
    ".............l..",
    "........l....l..",
    ".l....lm.....m..",
    ".m....lmml....m.",
    ".m...mlmnmml..m.",
    "..m...mmnnm...m.",
    "..n..wnnnkn..n..",
    "..n..w.nkk...n..",
    "...n.w.kk...n...",
    "...k.w.kk..k....",
    "...k.w.k...k....",
    "...k.wkkk..k....",
    "....k.wkk..k....",
    ".....kwkk..k....",
    ".....kwkk..kk...",
])

for _n, (_p, _rows) in MASKS.items():
    SIZES[_n] = (16, 32) if _n.startswith("lupine") else (16, 16)

# слоты -> (сосед §7.2, высота панели)
SPRITES = [
    ("tall_grass_lush", "grass.png", 16),
    ("tall_grass_bushy", "fern.png", 16),
    ("tall_grass_wild", "tall_grass_bottom.png", 16),
    ("lupine_pink", "allium.png", 32),
    ("lupine_violet", "lilac_top.png", 32),
    ("carpet_pink_top", "pink_petals.png", 16),
    ("carpet_white_top", "pink_petals.png", 16),
    ("wheat_sheaf", "wheat_stage7.png", 16),
    ("shrub_leafy", "azalea_plant.png", 16),
    ("shrub_wild", "fern.png", 16),
]

# ------------------------------------------------------------- сравнения
ZOOM = 8
CELL = 8
BORDER = 4
SEP = 4
CHK_A = (150, 150, 150, 255)
CHK_B = (104, 104, 104, 255)
LINE = (24, 24, 24, 255)


def _panel(canvas, ppx, ph, ox, oy):
    """Рисует 16xph спрайт на канвасе (zoom x8, прозрачное = шахматка).
    Ванильный сосед 16x16 в панели 16x32 выравнивается ВВЕРХ."""
    pw = 16 * ZOOM
    for y in range(pw // 16 * ph):
        for x in range(pw):
            canvas[oy + y][ox + x] = (
                CHK_A if ((x // CELL + y // CELL) % 2 == 0) else CHK_B)
    for y in range(ph):
        for x in range(16):
            c = ppx[y][x]
            if c[3] == 255:
                for dy in range(ZOOM):
                    for dx in range(ZOOM):
                        canvas[oy + y * ZOOM + dy][ox + x * ZOOM + dx] = c


def make_compare(base, ref_file, ph):
    """§7.2: [ванильный сосед | v1 | v2], zoom x8 nearest."""
    w, h, rpx = read_png(os.path.join(REF, ref_file))
    assert (w, h) == (16, 16), ref_file
    if ph == 32:  # сосед 16x16 — дополняем прозрачностью снизу, верх-выравнивание
        rpx = rpx + [[(0, 0, 0, 0)] * 16 for _ in range(16)]
    panels = [rpx]
    for v in ("v1", "v2"):
        w, h, px = read_png(os.path.join(OUT, f"{base}_{v}.png"))
        assert (w, h) == (16, ph), f"{base}_{v}"
        panels.append(px)
    width = BORDER * 2 + 16 * ZOOM * 3 + SEP * 2
    height = BORDER * 2 + ph * ZOOM
    canvas = [[LINE] * width for _ in range(height)]
    for i, ppx in enumerate(panels):
        _panel(canvas, ppx, ph, BORDER + i * (16 * ZOOM + SEP), BORDER)
    write_png(os.path.join(CMP, f"{base}.png"), width, height, canvas)


def make_carpet_tile():
    """Ковры ТАЙЛЯТСЯ: 3x3 тайла z4 для pink v1/v2 (верх) и white v1/v2 (низ)."""
    ZT = 4
    tile_px = 16 * 3 * ZT          # 192
    width = BORDER * 2 + tile_px * 2 + SEP
    height = BORDER * 2 + tile_px * 2 + SEP
    canvas = [[LINE] * width for _ in range(height)]
    jobs = [("carpet_pink_top_v1", 0, 0), ("carpet_pink_top_v2", 1, 0),
            ("carpet_white_top_v1", 0, 1), ("carpet_white_top_v2", 1, 1)]
    for name, gx, gy in jobs:
        w, h, px = read_png(os.path.join(OUT, f"{name}.png"))
        assert (w, h) == (16, 16), name
        ox = BORDER + gx * (tile_px + SEP)
        oy = BORDER + gy * (tile_px + SEP)
        for y in range(tile_px):
            for x in range(tile_px):
                canvas[oy + y][ox + x] = (
                    CHK_A if ((x // CELL + y // CELL) % 2 == 0) else CHK_B)
        for ty in range(3):
            for tx in range(3):
                for y in range(16):
                    for x in range(16):
                        c = px[y][x]
                        if c[3] == 255:
                            for dy in range(ZT):
                                for dx in range(ZT):
                                    canvas[oy + (ty * 16 + y) * ZT + dy][
                                        ox + (tx * 16 + x) * ZT + dx] = c
    write_png(os.path.join(CMP, "carpet_tile.png"), width, height, canvas)


# ------------------------------------------------------------- валидация
def validate(name, pal):
    """Перечитывание out/: размеры, бинарная альфа, RGB=0 у прозрачных,
    тона ⊆ палитре PALETTES.md, ≤6 тонов."""
    w_exp, h_exp = SIZES[name]
    path = os.path.join(OUT, f"{name}.png")
    w, h, px = read_png(path)
    assert (w, h) == (w_exp, h_exp), f"{name}: размер {w}x{h} != {w_exp}x{h_exp}"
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
    assert len(tones) <= 6, f"{name}: тонов {len(tones)} > 6"
    hexes = " ".join(f"#{r:02X}{g:02X}{b:02X}x{n}"
                     for (r, g, b), n in sorted(tones.items(),
                                                key=lambda kv: -kv[1]))
    return len(tones), hexes


def check_masks():
    """Статические проверки рукописных масок: длина строк, v1 != v2,
    асимметрия (не зеркальна), НЕ копипаста ванильных спрайтов (§2.4),
    силуэт lupine_violet == lupine_pink (ТЗ «тот же силуэт»)."""
    # длины строк
    for name, (pal, rows) in MASKS.items():
        w, h = SIZES[name]
        assert len(rows) == h, f"{name}: строк {len(rows)} != {h}"
        for i, r in enumerate(rows):
            assert len(r) == w, f"{name}: строка {i} длина {len(r)} != {w}"
            assert all(ch in pal or ch == "." for ch in r), \
                f"{name}: строка {i} — символ вне палитры"

    def sil(rows):
        return ["".join("." if c == "." else "#" for c in r) for r in rows]

    # v1 != v2 (и по силуэту, и по тонам)
    for base, _ref, _h in SPRITES:
        r1 = MASKS[f"{base}_v1"][1]
        r2 = MASKS[f"{base}_v2"][1]
        assert r1 != r2, f"{base}: v1 == v2"
        assert sil(r1) != sil(r2) or MASKS[f"{base}_v1"][0] != \
            MASKS[f"{base}_v2"][0], f"{base}: v1 и v2 идентичны"

    # асимметрия: маска не равна своему зеркалу
    for name, (_pal, rows) in MASKS.items():
        mir = [r[::-1] for r in rows]
        assert rows != mir, f"{name}: зеркально-симметрична"

    # «не копипасть ванильные спрайты»: ни один спрайт не равен ref-текстуре
    refs = {}
    for f in sorted(os.listdir(REF)):
        if f.endswith(".png"):
            w, h, px = read_png(os.path.join(REF, f))
            refs[f] = (w, h, px)
    for name, (pal, rows) in MASKS.items():
        w, h = SIZES[name]
        ours = m2px(rows, pal)
        for f, (rw, rh, rpx) in refs.items():
            if (rw, rh) != (w, h):
                continue
            assert ours != rpx, f"{name}: КОПИЯ ванильного {f}"
    # печать силуэтных расстояний до ближайшего рефа (для отчёта)
    print("Силуэтное отличие от ближайшего ванильного рефа (меньше = подозр.):")
    for base, _ref, _h in SPRITES:
        for v in ("v1", "v2"):
            name = f"{base}_{v}"
            rows = MASKS[name][1]
            w, h = SIZES[name]
            ours = sil(rows)
            best, bestf = 10 ** 9, ""
            for f, (rw, rh, rpx) in refs.items():
                if (rw, rh) != (w, h):
                    continue
                rs = sil(["O" if c[3] else "." for c in row] for row in rpx)
                diff = sum(1 for a, b in zip(ours, rs)
                           for ca, cb in zip(a, b) if (ca == ".") != (cb == "."))
                if diff < best:
                    best, bestf = diff, f
            if bestf:
                print(f"  {name:26s} min-diff {best:4d} px  ({bestf})")
                assert best >= 20, f"{name}: силуэт слишком близок к {bestf}"

    # lupine: силуэт violet == pink (ТЗ «тот же силуэт»)
    for v in ("v1", "v2"):
        assert sil(MASKS[f"lupine_pink_{v}"][1]) == \
            sil(MASKS[f"lupine_violet_{v}"][1]), f"lupine {v}: силуэт разошёлся"
        assert MASKS[f"lupine_pink_{v}"][1] != MASKS[f"lupine_violet_{v}"][1], \
            f"lupine {v}: pink и violet идентичны по пикселям"


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(CMP, exist_ok=True)

    check_masks()

    print(f"Генерирую {len(MASKS)} спрайтов в {OUT}")
    for name, (pal, rows) in MASKS.items():
        w, h = SIZES[name]
        write_png(os.path.join(OUT, f"{name}.png"), w, h, m2px(rows, pal))

    print("Сравнительные листы (§7.2):")
    for base, ref, ph in SPRITES:
        make_compare(base, ref, ph)
        print(f"  compare/{base}.png  (сосед: {ref})")
    make_carpet_tile()
    print("  compare/carpet_tile.png  (3x3 тайлы z4: pink v1/v2, white v1/v2)")

    print("Валидация перечитыванием (размеры/альфа/RGB=0/тона/<=6):")
    for name, (pal, _rows) in MASKS.items():
        n, hexes = validate(name, pal)
        w, h = SIZES[name]
        print(f"  {name:24s} {w}x{h} a in {{0,255}} тонов={n}: {hexes}")
    for base, _ref, ph in SPRITES:
        w, h, _ = read_png(os.path.join(CMP, f"{base}.png"))
        print(f"  compare/{base}.png: {w}x{h}")
    w, h, _ = read_png(os.path.join(CMP, "carpet_tile.png"))
    print(f"  compare/carpet_tile.png: {w}x{h}")
    print("OK")


if __name__ == "__main__":
    main()
