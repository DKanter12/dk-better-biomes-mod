#!/usr/bin/env python3
"""АГЕНТ №2 (w9_blocks): текстуры блоков волны 9 — рукописные пиксель-маски 16×16.

ТЗ: docs/TEXTURE_SPEC.md + задание волны 9.
- НИКАКОЙ процедурной случайной заливки (random/noise запрещены для дизайна):
  каждая маска ниже нарисована вручную, строка = 16 символов, '.' = прозрачность.
- Python здесь — только запись PNG, проверки и сравнительные листы
  (шаблон read_png/write_png взят из tools/gen_texture_pass2.py).
- Палитры: tools/w9_blocks/PALETTES.md (точные тона ванильных оригиналов из ref/
  + запечённые oak_leaves × #77AB2F). Каждый символ маски — тон из PALETTES.md.

Выход: out/<name>_v1.png, out/<name>_v2.png; compare/<name>.png
(слева ванильный сосед, далее v1 и v2, зум ×8 nearest, прозрачность — шахматка).
"""
import os
import struct
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
CMP = os.path.join(HERE, "compare")
REF = os.path.join(HERE, "ref")


# ---------------------------------------------------------------- PNG I/O (шаблон)
def read_png(path):
    with open(path, "rb") as f:
        data = f.read()
    pos = 8
    idat = b""
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        if ctype == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", chunk[:10])
        elif ctype == b"IDAT":
            idat += chunk
        pos += 12 + length
    raw = zlib.decompress(idat)
    ch = 4 if ct == 6 else 3
    stride = w * ch
    px = [[(0, 0, 0, 0)] * w for _ in range(h)]
    prev = bytearray(stride)
    i = 0
    for y in range(h):
        filt = raw[i]
        i += 1
        line = bytearray(raw[i:i + stride])
        i += stride
        if filt == 1:
            for x in range(ch, stride):
                line[x] = (line[x] + line[x - ch]) & 255
        elif filt == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif filt == 3:
            for x in range(stride):
                a = line[x - ch] if x >= ch else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif filt == 4:
            for x in range(stride):
                a = line[x - ch] if x >= ch else 0
                b = prev[x]
                c = prev[x - ch] if x >= ch else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        for x in range(w):
            a = line[x * ch + 3] if ch == 4 else 255
            px[y][x] = (line[x * ch], line[x * ch + 1], line[x * ch + 2], a)
    return w, h, px


def write_png(path, w, h, px):
    fmt = "%dB" % (1 + 4 * w)
    chunks = []
    for y in range(h):
        flat = [0]
        for p in px[y]:
            flat.extend(p)
        chunks.append(struct.pack(fmt, *flat))
    raw = b"".join(chunks)
    comp = zlib.compress(raw, 9)

    def chunk(tag, payload):
        c = struct.pack(">I", len(payload)) + tag + payload
        return c + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def m2px(rows, pal):
    """маска -> пиксели; '.' прозрачный (RGB=0), альфа бинарна 255."""
    return [[pal[c] + (255,) if c != "." else (0, 0, 0, 0) for c in r] for r in rows]


def blit(img, px, ox, oy, zoom):
    """зум nearest; прозрачные пиксели — шахматка (конвенция gen_texture_pass2.py)."""
    H, W = len(img), len(img[0])
    for y, row in enumerate(px):
        for x, p in enumerate(row):
            for sy in range(zoom):
                for sx in range(zoom):
                    ty, tx = oy + y * zoom + sy, ox + x * zoom + sx
                    if ty < H and tx < W:
                        if p[3] >= 128:
                            img[ty][tx] = (p[0], p[1], p[2], 255)
                        else:
                            par = ((tx // (zoom * 2)) + (ty // (zoom * 2))) % 2
                            img[ty][tx] = (200, 200, 200, 255) if par == 0 else (170, 170, 170, 255)


# ---------------------------------------------------------------- палитры (PALETTES.md)
# dirt: A/B/C/D коричневые комки, E/F одиночные каменные px (как в ванильном dirt)
DIRT = {"A": (121, 85, 58),    # #79553A dirt базовый
        "B": (150, 108, 74),   # #966C4A dirt светлый
        "C": (185, 133, 92),   # #B9855C dirt самый светлый
        "D": (89, 61, 41),     # #593D29 dirt тёмный
        "E": (135, 135, 135),  # #878787 камень (dirt-E)
        "F": (108, 108, 108),  # #6C6C6C камень тёмный (dirt-F)
        "m": (100, 114, 51)}   # #647233 приглушённый зелёный (moss_block A)

# flowering_dirt: земля A/B/D + цветочки dandelion/oxeye/pink_petals, o — общий центр
FLOW = {"A": (121, 85, 58),    # #79553A dirt
        "B": (150, 108, 74),   # #966C4A dirt
        "C": (185, 133, 92),   # #B9855C dirt (только side)
        "D": (89, 61, 41),     # #593D29 dirt
        "y": (254, 214, 57),   # #FED639 жёлтый лепесток (dandelion D — приглушённый)
        "w": (214, 232, 232),  # #D6E8E8 белый приглушённый (oxeye B)
        "p": (247, 185, 220),  # #F7B9DC розовый приглушённый (pink_petals C)
        "o": (189, 106, 34)}   # #BD6A22 тёмный центр (dandelion G) — акцент

# pebbles: холодные серые stone, K — глубокая тень gravel
PEBB = {"P": (127, 127, 127),  # #7F7F7F stone A тело
        "L": (143, 143, 143),  # #8F8F8F stone C светлый верх 1px
        "M": (116, 116, 116),  # #747474 stone B средний
        "S": (104, 104, 104),  # #686868 stone D тень снизу-справа 1px
        "K": (100, 91, 91)}    # #645B5B gravel E — акцент (тень в прогале)

# oak_leaf_litter: запечённые oak_leaves × #77AB2F (plains foliage), см. PALETTES.md
LITT = {"F": (86, 126, 34),    # #567E22 свежий  (oak B #B9BCB9 × tint)
        "O": (71, 103, 28),    # #47671C олива   (oak A #989998 × tint)
        "C": (56, 78, 22),     # #384E16 тёмная олива (oak C #777577 × tint) — акцент
        "R": (49, 67, 19)}     # #314313 прелый  (oak D #686468 × tint)

# plains_bush: запечённые oak + зелень sweet_berry_bush_stage2/3
BUSH = {"1": (86, 126, 34),    # #567E22 свежий (запечённый oak B)
        "2": (71, 103, 28),    # #47671C олива (запечённый oak A)
        "G": (60, 110, 66),    # #3C6E42 bush A средний
        "g": (41, 82, 48),     # #295230 bush B тёмный
        "H": (72, 127, 79),    # #487F4F bush D светлый
        "E": (29, 56, 34),     # #1D3822 bush E самый тёмный (низ куста)
        "C": (40, 98, 64)}     # #286240 bush C холодный — акцент

# ---------------------------------------------------------------- рукописные маски
# 1. trampled_dirt_top — ВАНИЛЬНАЯ ЗЕМЛЯ (комки dirt A/B/C/D), по которой ходили:
#    зелёные остатки травы m — 3 группы по 2-4 px ПО КРАЯМ; камешки E/F 1-2px (4 шт);
#    уплотнённые тёмные пятна D 2x2 (2 шт). Не тропинка, не гравий, не coarse.
TR_TOP_V1 = [
    "mmAC" "BBAA" "CBAA" "DBBA",
    "mABB" "AADA" "ACBB" "AACB",
    "AADA" "ABBA" "CCAB" "ADAA",
    "BAAB" "CAAB" "AADB" "BAAB",
    "ABBA" "ABEA" "BBAA" "DABA",
    "AACB" "AABA" "DDAC" "BBAA",
    "ABAA" "EDDA" "DDBB" "AACm",
    "BAAC" "FAAB" "BAAD" "ABmm",
    "ADAA" "BCCB" "AADA" "BAAC",
    "ABAD" "DAAC" "BAAE" "BADA",
    "BBAD" "AACB" "AABB" "DAAB",
    "AACA" "BBAD" "ACAD" "DBAA",
    "ADBA" "ACBA" "DACD" "DABB",
    "ABAA" "CADC" "ADAB" "AFAA",
    "BADC" "ADAm" "BAAC" "BBAD",
    "ABAA" "CBmm" "AADB" "AABB",
]
# v2: другой рисунок — зелень справа-сверху/слева/слева-снизу, камень E+F парой,
#     уплотнения D 2x2 в других местах.
TR_TOP_V2 = [
    "ABBA" "CAAD" "BAAC" "BmmA",
    "BAAD" "ABCC" "ABDA" "ABmm",
    "ACBB" "AADA" "BAAC" "DDAB",
    "AACE" "ADAB" "BACB" "DDAA",
    "DABB" "ACAA" "DABB" "ACBA",
    "ABAA" "DDBC" "AABA" "DAAC",
    "BCAB" "BADA" "ACBB" "ADBA",
    "AADA" "CBAD" "BAEF" "ABAA",
    "mBAA" "CCBA" "DDAB" "AACB",
    "mABD" "ADDA" "BCAA" "DABB",
    "AACB" "ADDB" "BADA" "CBAD",
    "BDAA" "CBAD" "AACB" "BADA",
    "AABC" "CADF" "BAAD" "BBAC",
    "AmAD" "AACB" "ADAB" "AADB",
    "mmmA" "BCBA" "ADAC" "ABAA",
    "ABBA" "DAAC" "BAAD" "BACB",
]

# 2. trampled_dirt_side — dirt-бок с придавленной верхней кромкой:
#    y0 = 1px тёмной земли D; зелёный ворс m 1px (3 зубца) на y1; без каменной полосы.
TR_SIDE_V1 = [
    "DDDD" "DDDD" "DDDD" "DDDD",
    "ABmB" "AACm" "ABAD" "mABB",
    "AADA" "BCBA" "ADAB" "CBAA",
    "BAAC" "ABBD" "AABC" "AADB",
    "ABDA" "ACBA" "DAAB" "BACA",
    "AABB" "DAAC" "BBAD" "AABB",
    "CADA" "BBAA" "CABB" "DAAC",
    "BBAD" "ACCB" "AADB" "ABBA",
    "ADAA" "BCBA" "BDDA" "CBAA",
    "ABBD" "AACB" "ADAA" "BBDA",
    "DAAB" "CBBA" "ABAD" "ACBB",
    "ACBA" "ADCB" "DAAB" "BADA",
    "BAAD" "BCAA" "BBDA" "CBAA",
    "AACB" "ABDB" "ACBB" "AADB",
    "DBAA" "CBBA" "DAAC" "BDAA",
    "ABBD" "AACA" "BBDA" "ABCB",
]
# v2: зубцы в других местах (x4, x11, x14), одиночный камень E (1px, не полоса).
TR_SIDE_V2 = [
    "DDDD" "DDDD" "DDDD" "DDDD",
    "ABCA" "mAAD" "BACm" "BAmA",
    "BAAD" "ABCB" "AADA" "BBCA",
    "ACBB" "AADA" "CBAD" "AABB",
    "DAAC" "BDAB" "BACB" "ADAA",
    "ABDA" "ABBC" "ADAA" "BBAC",
    "BAAC" "DBAA" "BBDC" "AABB",
    "ADBB" "AACB" "EABA" "DBAC",
    "BBAD" "CBBA" "ADAB" "BACA",
    "AACB" "ADAC" "BBAD" "ABBD",
    "DBAA" "BBDA" "ACBA" "BCAB",
    "AADC" "BABB" "DAAC" "BADA",
    "BCAB" "ADDA" "BCBA" "ADBB",
    "ABBA" "CBAD" "ABAD" "CBAA",
    "CADB" "BACB" "BDAB" "AADC",
    "BAAC" "DBBA" "CBBA" "DBAB",
]

# 3. flowering_dirt_top — ОСНОВА ванильная земля (A/B/D, почти вся поверхность),
#    6-7 маленьких цветочков 2px (лепесток+центр по диагонали):
#    жёлтый y / белый w / розовый p, центр o; распределены естественно неравномерно.
FL_TOP_V1 = [
    "ABBA" "ADAB" "BAAB" "AADA",
    "BAAD" "BBAA" "BADA" "ABBA",
    "ABDy" "ABBA" "ADAB" "BADA",
    "BAAB" "oADA" "BBAw" "ADBB",
    "ADyB" "AABD" "AABA" "oABD",
    "BAAo" "DABB" "ADAA" "BBAD",
    "AADB" "BAAB" "DABA" "ABDB",
    "BDAA" "BBDA" "ABBD" "BADA",
    "ABBD" "ADAB" "BADA" "ABBA",
    "AADA" "BBpA" "BADB" "BAAD",
    "DABB" "ADAo" "BBAD" "ABAA",
    "ABDA" "AABB" "pADA" "ABBD",
    "BAAB" "DAAo" "BAAD" "BBAA",
    "ADBA" "ADBB" "AADA" "BwAB",
    "ABAA" "DBBA" "DABA" "oADA",
    "BAAD" "ABAA" "DBBA" "DAAB",
]
# v2: 7 цветочков, другие позиции (пара жёлтых рядом по диагонали и т.д.)
FL_TOP_V2 = [
    "BAAD" "BBAB" "ADAA" "BBAB",
    "ABDA" "AByA" "BBDA" "BAAB",
    "AABB" "DADo" "BBAD" "BABB",
    "DBwA" "BBDA" "ABDB" "AADB",
    "AoDB" "AABD" "BBAA" "DBAD",
    "BDAA" "BBDA" "ABAB" "pBAD",
    "ABBD" "ADBB" "DAAD" "AoBA",
    "AADB" "BAAB" "BDAB" "BADB",
    "DBAA" "ByDA" "BBAD" "ABBA",
    "AADB" "oABB" "DABA" "ADwD",
    "BAAD" "BBDA" "ABDB" "BoAB",
    "ADBB" "AABD" "pBAD" "ABBA",
    "BAAD" "BDAo" "BBAD" "BAAD",
    "AyDA" "ABBA" "DBAB" "BADB",
    "BAoD" "BBAD" "AADB" "ABBA",
    "ADBB" "ADAB" "BDAA" "BDAB",
]

# 4. flowering_dirt_side — dirt-бок + 1-2 цветочных пикселя на верхней кромке.
FL_SIDE_V1 = [  # цветочек 2px: y(6,0) + o(7,1)
    "ABCB" "AAyA" "BBDA" "CBAB",
    "AADA" "BCBo" "ADAB" "CBAA",
    "BCAB" "BADA" "ABCB" "AADB",
    "AADB" "ACBB" "DAAB" "BDAA",
    "CBAA" "DABA" "CBDA" "DBBA",
    "AABD" "BBCA" "ADAA" "BBCD",
    "BDAA" "CBBD" "BAAD" "CBAB",
    "ABBD" "AADC" "ABBA" "ADBA",
    "DACB" "BDAB" "BADA" "CBBA",
    "ABAA" "DCBA" "DBBA" "DABC",
    "BBDC" "ABBD" "AACB" "BDAA",
    "ADBB" "CADB" "BDAB" "BADA",
    "CAAD" "BBDA" "BABB" "CADB",
    "BBDA" "CBAD" "BADA" "ACBA",
    "ACBB" "ADBB" "CBAD" "BBAC",
    "DAAC" "BBAD" "BACB" "ADBB",
]
FL_SIDE_V2 = [  # два одиночных цветочных px на кромке: y(2,0), p(9,0)
    "AByA" "CBBA" "DpAB" "CAAD",
    "BAAD" "BCAA" "BBDA" "CBBA",
    "ACBB" "AADB" "CABB" "ADAC",
    "DAAC" "BDBA" "ACBD" "BAAB",
    "ABDA" "CBBD" "ABAA" "CBDA",
    "CBAD" "BADC" "BBAD" "AABB",
    "AACB" "BDAB" "ACDB" "BDAA",
    "BDAA" "CBCA" "DBBA" "DCBD",
    "ABBD" "ADDB" "AACB" "ABDA",
    "CADB" "BADC" "BDAB" "BACB",
    "BBAC" "DBBA" "ACBD" "ABDA",
    "AADC" "BABB" "DACB" "BBAD",
    "BAAD" "CDAA" "BBDA" "CABB",
    "ACBB" "ABDC" "ABBD" "ADCA",
    "DBAC" "BBAA" "DBAD" "BBAC",
    "AADC" "CABD" "BACB" "ACBB",
]

# 5. pebbles — 4-5 камешков РАЗНЫХ форм (2x2 округлый, 3x2 плоский, 2x1, 1px),
#    холодные серые stone: P тело, L светлый верх 1px, S тень снизу-справа 1px,
#    M средний; K — тень в прогале (акцент). Группа несимметрична, без контуров.
PEB_V1 = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "........LPP.....",  # 3x2 плоский (8,5)
    ".....LPK" "PMS.....",  # 2x2 (5,6) + K прогал + 3x2 низ
    ".....PS.........",  # 2x2 низ
    "...........LP...",  # 2x2 (11,8) верх
    ".......P...PS...",  # 1px (7,9) + 2x2 низ
    ".........LP.....",  # 2x1 (9,10)
    "................",
    "................",
    "................",
    "................",
    "................",
]
PEB_V2 = [
    "................",
    "................",
    "................",
    "...LPP..........",  # 3x2 (3,3)
    "...PMS....LP....",  # 3x2 низ + 2x2 (8,4) верх
    "........PS......",  # 2x2 низ
    ".........K......",  # K под 2x2
    "......M.........",  # 1px (6,7)
    "..........PS....",  # 2x1 (10,8)
    "................",
    "....LP..........",  # 2x2 (4,10) верх
    "....PS..........",  # 2x2 низ
    "................",
    "................",
    "................",
    "................",
]

# 6. oak_leaf_litter — ОЧЕНЬ тонкий слой (как pink_petals): 10 мелких фрагментов
#    2x1/1x2/2x2/3x2 с вырезом, запечённая палитра oak_leaves (F/O/C/R),
#    повёрнуты по-разному; без стеблей-палок и крупных листьев.
LIT_V1 = [
    "................",
    "........FO......",  # 2x1 (8,1)
    "...FO...........",  # 3x2 с вырезом (2,2): (3,2)F (4,2)O
    "..OOC........O..",  # ...низ (2,3)O (3,3)O (4,3)C; 1x2 (13,3)O
    ".............R..",  # 1x2 низ (13,4)R
    "......FO........",  # 2x2 (6,5)
    "......OR........",  # 2x2 низ
    "...........OOF..",  # 3x2 с вырезом (11,7)
    "...........RO...",  # ...низ (11,8)R (12,8)O
    ".RO.....R.......",  # 2x1 (1,9) + 1px (7,9)R
    "................",
    "....OF........OR",  # 2x2 (4,11) + 2x1 (14,11)
    "....RO...FOO....",  # 2x2 низ (4,12)R (5,12)O + 3x2 (9,12)
    ".........ORR....",  # 3x2 низ
    "................",
    "................",
]
LIT_V2 = [
    "................",
    ".FO.........R...",  # 2x2 (1,1) верх + 1x2 (12,1)R
    ".OO...OFO...O...",  # 2x2 низ + 3x2 с вырезом (6,2) + 1x2 низ (12,2)O
    "......OR........",  # 3x2 низ (6,3)O (7,3)R
    "................",
    "...OF...........",  # 2x1 (3,5)
    ".........OR.....",  # 2x2 (9,6)
    ".O.......OC.....",  # 1px (1,7) + 2x2 низ (9,7)O (10,7)C
    ".............FOO",  # 3x2 (13,8)
    ".....RO......ORO",  # 2x1 (5,9) + 3x2 низ
    "................",
    "................",
    ".......OF.......",  # 2x2 (7,12)
    ".......RC.......",  # 2x2 низ
    "...........OR...",  # 2x1 (11,14)
    "................",
]

# 7. plains_bush — взрослый куст БЕЗ ягод: силуэт sweet_berry_bush_stage2/3,
#    чуть уже (13 px), рваные края (одиночные выступы), внутренние дырки 1px,
#    несимметричный; низ темнее (g/E). Тоны: запечённый oak (1/2) + bush (G/g/H/E),
#    акцент C.
BUSH_V1 = [
    "......1.........",
    ".....11.H.......",
    "....G1G1GG......",
    "..HG1G2G1GG.G...",
    ".GG1G2G1G.GgG...",
    ".GGG2G1GGGGg....",
    "1GGG1GGGG2GGG...",
    ".gGGCGG.HGGG.HH.",
    "..GG2G1GGGGg....",
    ".GGG1.GGGG2GG...",
    "..gGGGGGGGGGg...",
    "....gGGGGGCGg...",
    "...gg.GGGGGg....",
    "...g.gGggEg.E...",
    "....ggE.Eg......",
    "......g.E.......",
]
BUSH_V2 = [
    ".........1......",
    "........1G......",
    ".....G1GGGG.....",
    "....GG2G1GGGH...",
    ".H.GG1G2GGGg....",
    ".GGGGG2G1GGg....",
    "..GGGGGGG2GGGG..",
    ".HH.GGCGGGGG....",
    "..gGGGGGGGGGg...",
    "...GGG2GG.GGg...",
    "..gGGGGGGGGg....",
    "..ggGGGGGGGgg...",
    "...gGGGG.GGg....",
    "...EgGGg.ggg....",
    "....Egg.gg......",
    "......E.g.......",
]

MASKS = {
    ("trampled_dirt_top", "v1"): (TR_TOP_V1, DIRT),
    ("trampled_dirt_top", "v2"): (TR_TOP_V2, DIRT),
    ("trampled_dirt_side", "v1"): (TR_SIDE_V1, DIRT),
    ("trampled_dirt_side", "v2"): (TR_SIDE_V2, DIRT),
    ("flowering_dirt_top", "v1"): (FL_TOP_V1, FLOW),
    ("flowering_dirt_top", "v2"): (FL_TOP_V2, FLOW),
    ("flowering_dirt_side", "v1"): (FL_SIDE_V1, FLOW),
    ("flowering_dirt_side", "v2"): (FL_SIDE_V2, FLOW),
    ("pebbles", "v1"): (PEB_V1, PEBB),
    ("pebbles", "v2"): (PEB_V2, PEBB),
    ("oak_leaf_litter", "v1"): (LIT_V1, LITT),
    ("oak_leaf_litter", "v2"): (LIT_V2, LITT),
    ("plains_bush", "v1"): (BUSH_V1, BUSH),
    ("plains_bush", "v2"): (BUSH_V2, BUSH),
}

# ванильный сосед для сравнительного листа (§7.2)
NEIGHBORS = {
    "trampled_dirt_top": "dirt.png",
    "trampled_dirt_side": "dirt.png",
    "flowering_dirt_top": "dirt.png",
    "flowering_dirt_side": "dirt.png",
    "pebbles": "gravel.png",
    "oak_leaf_litter": "pink_petals.png",
    "plains_bush": "sweet_berry_bush_stage2.png",
}

NAMES = ["trampled_dirt_top", "trampled_dirt_side", "flowering_dirt_top",
         "flowering_dirt_side", "pebbles", "oak_leaf_litter", "plains_bush"]


def check(name, ver, rows, pal):
    assert len(rows) == 16, "%s %s: строк %d != 16" % (name, ver, len(rows))
    for i, r in enumerate(rows):
        assert len(r) == 16, "%s %s: строка %d длины %d != 16: %r" % (name, ver, i, len(r), r)
        for c in r:
            assert c == "." or c in pal, "%s %s: символ %r вне палитры (строка %d)" % (name, ver, c, i)
    # тона ⊆ палитры и ≤ 6+1 акцент
    used = sorted({c for r in rows for c in r if c != "."})
    assert len(used) <= 7, "%s %s: %d тонов > 6+1" % (name, ver, len(used))
    # асимметрия обязательна: не зеркальна по X и не равна себе при повороте масок
    mirror = [r[::-1] for r in rows]
    assert rows != mirror, "%s %s: симметрична по X!" % (name, ver)
    return used


def build_compare(name):
    Z = 8
    tile, gap, margin = 16 * Z, 8, 8
    w = margin * 2 + tile * 3 + gap * 2
    h = margin * 2 + tile
    img = [[(245, 245, 245, 255)] * w for _ in range(h)]
    nw, nh, npx = read_png(os.path.join(REF, NEIGHBORS[name]))
    blit(img, npx, margin, margin, Z)
    for i, ver in enumerate(("v1", "v2")):
        rows, pal = MASKS[(name, ver)]
        blit(img, m2px(rows, pal), margin + (i + 1) * (tile + gap), margin, Z)
    path = os.path.join(CMP, name + ".png")
    write_png(path, w, h, img)
    return path


def build_all_sheet():
    """Сводный контактный лист: по строке на спрайт — сосед | v1 | v2 (зум ×8)."""
    Z = 8
    tile, gap, margin, rowlab = 16 * Z, 8, 8, 14
    w = margin * 2 + tile * 3 + gap * 2
    h = margin * 2 + len(NAMES) * (tile + rowlab)
    img = [[(245, 245, 245, 255)] * w for _ in range(h)]
    yy = margin
    for name in NAMES:
        nw, nh, npx = read_png(os.path.join(REF, NEIGHBORS[name]))
        blit(img, npx, margin, yy, Z)
        for i, ver in enumerate(("v1", "v2")):
            rows, pal = MASKS[(name, ver)]
            blit(img, m2px(rows, pal), margin + (i + 1) * (tile + gap), yy, Z)
        yy += tile + rowlab
    path = os.path.join(CMP, "_all.png")
    write_png(path, w, h, img)
    return path


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(CMP, exist_ok=True)
    for name in NAMES:
        for ver in ("v1", "v2"):
            rows, pal = MASKS[(name, ver)]
            used = check(name, ver, rows, pal)
            px = m2px(rows, pal)
            path = os.path.join(OUT, "%s_%s.png" % (name, ver))
            write_png(path, 16, 16, px)
            tones = " ".join("%s=#%02X%02X%02X" % (c, pal[c][0], pal[c][1], pal[c][2]) for c in used)
            print("out/%s_%s.png  тонов=%d: %s" % (name, ver, len(used), tones))
        cp = build_compare(name)
        print("compare: %s (сосед слева: %s)" % (cp, NEIGHBORS[name]))
    print("compare: %s (сводный лист)" % build_all_sheet())


if __name__ == "__main__":
    main()
