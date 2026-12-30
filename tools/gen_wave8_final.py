#!/usr/bin/env python3
"""Волна 8 ФИНАЛ: текстуры, нарисованные руками в ванильных конвенциях 16x16.

Корова: структура ванильной cow.png (карта рисунка) + перекрас коричневой гаммы
в медово-жёлтую по яркости; лютики сажаются в регионы грибов mooshroom.png
(diff-центриды) — отличия ровно как на концепте.
"""
import os
import random
import struct
import zipfile
import zlib

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTB = os.path.join(BASE, "src", "main", "resources", "assets", "betterbiomes", "textures", "block")
OUTI = os.path.join(BASE, "src", "main", "resources", "assets", "betterbiomes", "textures", "item")
OUTE = os.path.join(BASE, "src", "main", "resources", "assets", "betterbiomes", "textures", "entity", "cow")
CLIENT_JAR = os.path.join(
    BASE, ".gradle", "loom-cache", "minecraftMaven", "net", "minecraft",
    "minecraft-clientOnly-b7a764897f",
    "1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2",
    "minecraft-clientOnly-b7a764897f-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar")


# ------------------------------------------------------------ png io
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
        prev = line
    return w, h, px


def mask_to_px(rows, pal):
    h = len(rows)
    w = len(rows[0])
    px = []
    for r in rows:
        row = []
        for cch in r:
            if cch == ".":
                row.append((0, 0, 0, 0))
            else:
                row.append(pal[cch] + (255,))
        px.append(row)
    return w, h, px


def sprinkle(px, seed, spots):
    """spots: list of (x, y, charlist) deterministic replacements"""
    rnd = random.Random(seed)
    return px, rnd


# ------------------------------------------------------------ палитры
DIRT = {"D": (134, 96, 67), "d": (121, 85, 58), "k": (107, 75, 51), "L": (148, 112, 77), "K": (94, 66, 44)}
GRAY = {"s": (127, 127, 127), "S": (154, 154, 154), "t": (102, 102, 102), "T": (181, 181, 181)}
GRN = {"g": (110, 143, 74), "G": (92, 122, 62), "m": (122, 154, 82), "M": (76, 102, 52)}

# ------------------------------------------------------------ 01 trampled_dirt_top
TT_TOP = [
    "DDdDLdDkDdLDDdDk",
    "dDLdDkDsdDLdDkDL",
    "DdDkDLdDsSDkDLdD",
    "dLdDkDdDLtdDkDdD",
    "DkDLdDdDkDLdDkDd",
    "gGLdDkDdDLdDkDLd",
    "gGdDkDLdDsdDkDdD",
    "DgGDLdDdDSDkDLdD",
    "dDgGkDdDLdDkDdDL",
    "DkDLgGDdDkDLdDkD",
    "dDLdDkDdDLdDkDdD",
    "DsdDkDLdDdDkDLdD",
    "dSDdDkDdDLtdDkDd",
    "DdDkDLdDsSDkDLdD",
    "dDLdDkDdDLdDkDLd",
    "DDdDLdDkDdLDDdDk",
]

# ------------------------------------------------------------ 02 trampled_dirt_side
TT_SIDE = [
    "kkkkKkkkkKkkkkKk",
    "kKKkkKkkKKkkKkkK",
    "gGgGgGGgGgGGgGgG",
    "DDdDLdDkDdLDDdDk",
    "dDLdDkDdDLdDkDDL",
    "DdDkDLdDdDkDLdDd",
    "dLdDkDdDLdDkDdDL",
    "DkDLdDdDkDLdDkDd",
    "DLdDkDdDLdDkDdDL",
    "DdDkDLdDdDkDLdDd",
    "dLdDkDdDLsdDkDdD",
    "DkDLdDdDSkDLdDkD",
    "DLdDkDdDLdDkDdDL",
    "DdDkDLdDdDkDLdDd",
    "dLdDkDdDLdDkDdDL",
    "DkDLdDdDkDLdDkDd",
]

# ------------------------------------------------------------ 03/04 flowering dirt (процедурно + штампы цветов)
FT_GREENS = ["g", "G", "m", "M"]


def green_noise(seed):
    rnd = random.Random(seed)
    grid = [[rnd.choice(FT_GREENS) for _ in range(8)] for _ in range(8)]
    rows = []
    for y in range(16):
        row = ""
        for x in range(16):
            cch = grid[y // 2][x // 2]
            if rnd.random() < 0.25:
                cch = rnd.choice(FT_GREENS)
            row += cch
        rows.append(row)
    return rows


def stamp_flower(rows, fx, fy, petal, center):
    rows[fy] = rows[fy][:fx] + center + rows[fy][fx + 1:]
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        x, y = fx + dx, fy + dy
        if 0 <= x < 16 and 0 <= y < 16:
            rows[y] = rows[y][:x] + petal + rows[y][x + 1:]
    return rows


def make_flowering_top(seed):
    rows = green_noise(seed)
    rows = stamp_flower(rows, 3, 4, "y", "Y")
    rows = stamp_flower(rows, 10, 7, "w", "y")
    rows = stamp_flower(rows, 6, 12, "p", "P")
    rows = stamp_flower(rows, 13, 13, "y", "Y")
    return rows


FT_PAL = dict(**GRN, **{"y": (244, 208, 60), "Y": (200, 150, 40), "w": (240, 240, 240),
                       "p": (216, 160, 192), "P": (176, 116, 152)})

# ------------------------------------------------------------ 04 flowering_dirt_side (процедурно)
DIRT_ROWS = [
    "DDdDLdDkDdLDDdDk",
    "dDLdDkDdDLdDkDDL",
    "DdDkDLdDdDkDLdDd",
    "dLdDkDdDLdDkDdDL",
    "DkDLdDdDkDLdDkDd",
    "DLdDkDdDLdDkDdDL",
    "DdDkDLdDdDkDLdDd",
    "dLdDkDdDLdDkDdDL",
    "DkDLdDdDkDLdDkDd",
    "DLdDkDdDLdDkDdDL",
    "DdDkDLdDdDkDLdDd",
    "dLdDkDdDLdDkDdDL",
    "DkDLdDdDkDLdDkDd",
]


def make_flowering_side(seed):
    top = green_noise(seed)
    rows = top[:3]
    rows[2] = rows[2][:3] + "y" + rows[2][4:11] + "w" + rows[2][12:]
    rows += DIRT_ROWS
    return rows

# ------------------------------------------------------------ 05 buttercup
BUTTER = [
    "................",
    "................",
    "......yyy.......",
    ".....yYYYy......",
    "....yYYCCYYy....",
    "....yYCCCCYy....",
    "....yYCCCCYy....",
    "....yYYCCYYy....",
    ".....yYYYy......",
    "......yyy.......",
    ".......ss.......",
    "....s..ss.......",
    "....ss.ss.s.....",
    ".....ssss.s.....",
    ".......ss.......",
    ".......ss.......",
]
BUT_PAL = {"y": (251, 228, 122), "Y": (244, 208, 60), "C": (200, 138, 28),
           "s": (87, 160, 44), "S": (62, 122, 30)}

# ------------------------------------------------------------ 06-08 berry bush stages
BUSH0 = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    ".......B........",
    "......BAB.......",
    ".....BAAB.......",
    "....BA.sAB......",
    "......ss........",
    ".......s........",
    "................",
]
BUSH0_PAL = {"B": (110, 172, 51), "A": (87, 160, 44), "s": (62, 122, 30)}

BUSH1 = [
    "................",
    "................",
    "................",
    "................",
    "......BBB.......",
    ".....BAAAB......",
    "....BAAsAAB.....",
    "...BAAsssAAB....",
    "...BAssssssAB...",
    "..BAassssssaAB..",
    "..BAssBBssAAsB..",
    "..BAsBBBBssAsB..",
    "...AsBBsBBsA....",
    "....AssssA......",
    "......ss........",
    "................",
]
BUSH1_PAL = {"B": (110, 172, 51), "A": (87, 160, 44), "s": (62, 122, 30), "a": (47, 92, 22)}

BUSH2 = [
    "................",
    "................",
    "................",
    "................",
    "......BBB.......",
    ".....BAAAB......",
    "....BAAsAAB.....",
    "...BAasHHAAB....",
    "...BAsHHhHsAB...",
    "..BAassHHssaAB..",
    "..BAssBBssHHsB..",
    "..BHsBBBBsHHsB..",
    "...HsBBsBBsH....",
    "....AssssA......",
    "......ss........",
    "................",
]
BUSH2_PAL = dict(BUSH1_PAL, **{"H": (244, 192, 90), "h": (232, 163, 60)})

# ------------------------------------------------------------ 09 plains_berries item
BERRIES = [
    "................",
    "................",
    "................",
    ".......s........",
    "......s.........",
    ".....s...Hh.....",
    "....s...HHhh....",
    "...s....Hhhh....",
    "..Hh.....hh.....",
    ".HHhh....s......",
    ".Hhhh...s.......",
    ".hhhh..s........",
    "..hh..s.........",
    "......Hh........",
    ".....HHhh.......",
    ".....Hhhh.......",
]
BERRIES_PAL = {"H": (244, 192, 90), "h": (232, 163, 60), "s": (87, 160, 44)}

# ------------------------------------------------------------ 10 oak_leaf_litter
LITTER = [
    "................",
    "..oo....bb......",
    ".oOo...bBb......",
    "..oo....bb...yy.",
    "..........yY....",
    "...bb......y....",
    "..bBb....oo.....",
    "...bb...oOo.....",
    "........oo...bb.",
    ".yy..........bBb",
    "yYy...........bb",
    ".yy....oo.......",
    "......oOo...yy..",
    "......oo...yYy..",
    "...........yy...",
    "................",
]
LITTER_PAL = {"o": (122, 143, 60), "O": (87, 112, 44), "b": (138, 107, 60), "B": (104, 78, 42),
              "y": (160, 128, 72), "Y": (128, 100, 54)}

# ------------------------------------------------------------ 11 pebbles
PEBBLES = [
    "................",
    "................",
    "...TSs..........",
    "...Sst....TS....",
    "...ttt...Sst....",
    "..........tt....",
    "................",
    "......TSs.......",
    ".....Ssst.......",
    ".....ttt........",
    "................",
    "..TSs......TSs..",
    ".Ssst.....Ssst..",
    ".ttt......ttt...",
    "................",
    "................",
]
PEB_PAL = {"T": (181, 181, 181), "S": (154, 154, 154), "s": (127, 127, 127), "t": (102, 102, 102)}

# ------------------------------------------------------------ 12 trampled_grass
TGRASS = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "............y...",
    "..g.......gg.y..",
    ".ggg.....gggg...",
    "ggGgg...ggGggy..",
    ".gGGgggggGGgg...",
    "..gGGGGGGGg.....",
    "...gGGGGg.......",
    "................",
]
TGRASS_PAL = {"g": (110, 143, 74), "G": (92, 122, 62), "y": (168, 147, 74)}

# ------------------------------------------------------------ 14 spawn egg (silhouette + speckles)
EGG_SHAPE = [
    "................",
    "......oooo......",
    "....oooooooo....",
    "...oooooooooo...",
    "...oooooooooo...",
    "..oooooooooooo..",
    "..oooooooooooo..",
    "..oooooooooooo..",
    "..oooooooooooo..",
    "..oooooooooooo..",
    "...oooooooooo...",
    "...oooooooooo...",
    "....oooooooo....",
    "......oooo......",
    "................",
    "................",
]


def make_egg(seed):
    rnd = random.Random(seed)
    rows = [list(r) for r in EGG_SHAPE]
    inside = [(x, y) for y in range(16) for x in range(16) if rows[y][x] == "o"]
    for _ in range(9):
        x, y = rnd.choice(inside)
        rows[y][x] = "O"
        if rnd.random() < 0.5 and (x + 1, y) in inside:
            rows[y][x + 1] = "O"
    rows[3][6] = "H"
    rows[2][7] = "H"
    return ["".join(r) for r in rows]


EGG_PAL = {"o": (244, 208, 60), "O": (110, 143, 74), "H": (251, 228, 122)}


def build_simple():
    w, h, px = mask_to_px(TT_TOP, {**DIRT, **GRAY, **GRN})
    write_png(os.path.join(OUTB, "trampled_dirt_top.png"), w, h, px)
    w, h, px = mask_to_px(TT_SIDE, {**DIRT, **GRAY, **GRN})
    write_png(os.path.join(OUTB, "trampled_dirt_side.png"), w, h, px)
    w, h, px = mask_to_px(make_flowering_top(7), FT_PAL)
    write_png(os.path.join(OUTB, "flowering_dirt_top.png"), w, h, px)
    w, h, px = mask_to_px(make_flowering_side(11), {**DIRT, **FT_PAL})
    write_png(os.path.join(OUTB, "flowering_dirt_side.png"), w, h, px)
    w, h, px = mask_to_px(BUTTER, BUT_PAL)
    write_png(os.path.join(OUTB, "buttercup.png"), w, h, px)
    w, h, px = mask_to_px(BUSH0, BUSH0_PAL)
    write_png(os.path.join(OUTB, "plains_berry_bush_stage0.png"), w, h, px)
    w, h, px = mask_to_px(BUSH1, BUSH1_PAL)
    write_png(os.path.join(OUTB, "plains_berry_bush_stage1.png"), w, h, px)
    w, h, px = mask_to_px(BUSH2, BUSH2_PAL)
    write_png(os.path.join(OUTB, "plains_berry_bush_stage2.png"), w, h, px)
    w, h, px = mask_to_px(BERRIES, BERRIES_PAL)
    write_png(os.path.join(OUTI, "plains_berries.png"), w, h, px)
    w, h, px = mask_to_px(LITTER, LITTER_PAL)
    write_png(os.path.join(OUTB, "oak_leaf_litter.png"), w, h, px)
    w, h, px = mask_to_px(PEBBLES, PEB_PAL)
    write_png(os.path.join(OUTB, "pebbles.png"), w, h, px)
    w, h, px = mask_to_px(TGRASS, TGRASS_PAL)
    write_png(os.path.join(OUTB, "trampled_grass.png"), w, h, px)
    w, h, px = mask_to_px(make_egg(23), EGG_PAL)
    write_png(os.path.join(OUTI, "buttercup_cow_spawn_egg.png"), w, h, px)
    print("simple sprites done")


# ------------------------------------------------------------ 13 cow
import colorsys


def recolor_cow_pixel(c):
    """Коричневая гамма ванильной коровы -> медово-жёлтая РАМПОЙ ПО ЯРКОСТИ:
    рисунок пятен (разницы яркости) сохраняется полностью."""
    r, g, b = c[0], c[1], c[2]
    # розовое вымя: r значительно выше g и b, g примерно равно b
    if r > 165 and (r - g) > 45 and abs(g - b) < 30:
        L = (r * 299 + g * 587 + b * 114) // 1000
        return (226, 158, 148, 255) if L > 150 else (198, 128, 120, 255)
    L = (r * 299 + g * 587 + b * 114) // 1000
    if L < 45:
        return (74, 58, 34, 255)       # копыта, глаза, ноздри
    if L < 75:
        return (146, 116, 44, 255)     # глубокие тени пятен
    if L < 105:
        return (196, 158, 58, 255)     # тени
    if L < 140:
        return (232, 200, 74, 255)     # базовая шерсть
    if L < 190:
        return (242, 216, 102, 255)    # светлая шерсть
    return (248, 232, 150, 255)        # кремовые пятна


def recow():
    with zipfile.ZipFile(CLIENT_JAR) as z:
        cow = read_png_bytes(z.read("assets/minecraft/textures/entity/cow/cow.png"))
        moo = read_png_bytes(z.read("assets/minecraft/textures/entity/cow/red_mooshroom.png"))
    w, h = 64, 32
    out = [[(0, 0, 0, 0)] * w for _ in range(h)]
    caps = []
    for y in range(h):
        for x in range(w):
            c = cow[y][x]
            if c[3] == 0:
                continue
            out[y][x] = recolor_cow_pixel(c)
            m = moo[y][x]
            if m[3] > 0 and m[0] > 110 and m[1] < 95 and m[2] < 95:
                caps.append((x, y))
    clusters = clusterize(caps, 5)
    spots = [g for g in clusters if len(g) >= 3][:6]
    centroids = [(sum(p[0] for p in g) // len(g), sum(p[1] for p in g) // len(g)) for g in spots]
    for dx, dy in ((24, 8), (31, 10), (27, 13), (38, 9)):
        if len(centroids) >= 5:
            break
        if all((cx - dx) ** 2 + (cy - dy) ** 2 > 16 for cx, cy in centroids):
            centroids.append((dx, dy))
    for (cx, cy) in centroids:
        draw_buttercup(out, cx, cy)
    write_png(os.path.join(OUTE, "buttercup_cow.png"), w, h, out)
    print("cow done, caps:", len(caps), "clusters:", len(clusters), "flowers:", len(centroids))


def draw_buttercup(px, cx, cy):
    head = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2)]
    for dx, dy in head:
        x, y = cx + dx - 1, cy + dy - 1
        if 0 <= x < 64 and 0 <= y < 32:
            px[y][x] = (244, 208, 60, 255)
    if 0 <= cx < 64 and 0 <= cy < 32:
        px[cy][cx] = (251, 228, 122, 255)   # блик головки
    if 0 <= cx + 1 < 64 and 0 <= cy + 1 < 32:
        px[cy + 1][cx + 1] = (200, 138, 28, 255)  # центр
    for sy in (3, 4):
        if 0 <= cx < 64 and 0 <= cy + sy < 32:
            px[cy + sy][cx] = (87, 160, 44, 255)  # стебелёк


def clusterize(points, rad):
    clusters = []
    used = set()
    pts = list(points)
    for i, (x, y) in enumerate(pts):
        if i in used:
            continue
        group = [(x, y)]
        used.add(i)
        changed = True
        while changed:
            changed = False
            for j, (px_, py_) in enumerate(pts):
                if j in used:
                    continue
                if any(abs(px_ - gx) <= rad and abs(py_ - gy) <= rad for gx, gy in group):
                    group.append((px_, py_))
                    used.add(j)
                    changed = True
        if len(group) >= 4:
            clusters.append(group)
    return clusters


def read_png_bytes(data):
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
        prev = line
    return px


if __name__ == "__main__":
    build_simple()
    recow()
    print("WAVE8 FINAL TEXTURES DONE")
