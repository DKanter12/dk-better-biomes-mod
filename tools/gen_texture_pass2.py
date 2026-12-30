#!/usr/bin/env python3
"""Pass 2 по ТЗ docs/TEXTURE_SPEC.md: перерисовка спрайтов волны 8 в ванильном языке
+ сравнительный лист «наше рядом с ванильными соседями» (tools/compare_pass2.png)."""
import os
import random
import struct
import zipfile
import zlib

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(BASE, "src", "main", "resources", "assets", "betterbiomes", "textures")
REF = os.path.join(BASE, "tools", "vanilla_ref")
CLIENT_JAR = os.path.join(
    BASE, ".gradle", "loom-cache", "minecraftMaven", "net", "minecraft",
    "minecraft-clientOnly-b7a764897f",
    "1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2",
    "minecraft-clientOnly-b7a764897f-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar")

EXTRA_REFS = [
    "assets/minecraft/textures/block/sweet_berry_bush_stage1.png",
    "assets/minecraft/textures/block/sweet_berry_bush_stage2.png",
    "assets/minecraft/textures/item/sweet_berries.png",
    "assets/minecraft/textures/block/gravel.png",
    "assets/minecraft/textures/block/dirt_path_top.png",
    "assets/minecraft/textures/entity/cow/red_mooshroom.png",
    "assets/minecraft/textures/entity/cow/cow.png",
]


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
    return [[pal[c] + (255,) if c != "." else (0, 0, 0, 0) for c in r] for r in rows]


def ensure_refs():
    with zipfile.ZipFile(CLIENT_JAR) as z:
        names = {os.path.basename(e) for e in z.namelist()}
        for f in EXTRA_REFS:
            bn = os.path.basename(f)
            if not os.path.exists(os.path.join(REF, bn)):
                with z.open(f) as src, open(os.path.join(REF, bn), "wb") as dst:
                    dst.write(src.read())


# ---------------------------------------------------------------- палитры
YEL = {"y": (251, 228, 122), "Y": (244, 208, 60), "C": (200, 138, 28),
       "s": (87, 160, 44), "S": (62, 122, 30)}
BSH = {"B": (110, 172, 51), "A": (87, 160, 44), "s": (62, 122, 30), "a": (47, 92, 22),
       "H": (244, 192, 90), "h": (232, 163, 60), "L": (251, 228, 122), "d": (184, 122, 36)}
PEB = {"S": (142, 134, 124), "s": (120, 112, 102), "t": (98, 90, 82)}
LIT = {"o": (122, 143, 60), "O": (87, 112, 44), "k": (104, 78, 42)}
TGR = {"g": (110, 143, 74), "G": (92, 122, 62), "y": (168, 147, 74)}
GRN = {"g": (110, 143, 74), "G": (92, 122, 62), "m": (122, 154, 82), "M": (76, 102, 52)}
DIR = {"D": (134, 96, 67), "d": (121, 85, 58), "k": (107, 75, 51), "L": (148, 112, 77), "K": (94, 66, 44)}
FLW = {"y": (244, 208, 60), "Y": (200, 150, 40), "w": (240, 240, 240), "p": (216, 160, 192), "P": (176, 116, 152)}

BUTTERCUP = [
    "................",
    "................",
    "......y.y.......",
    ".....yYyYy......",
    ".....yYCCYy.....",
    ".....yYCCYy.....",
    ".....yYyYy......",
    "......y.y.......",
    ".......ss.......",
    ".......ss.......",
    "....s..ss.......",
    "....ss.ss.......",
    ".....s.ss.......",
    ".......ss.......",
    ".......ss.......",
    "................",
]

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
    "................",
    "........A.......",
    "........A...A...",
    "...A....s...A...",
    "...A...As..As...",
    "..As...As..As...",
    "..As....s...s...",
]

BUSH1 = [
    "................",
    "................",
    "................",
    ".......B........",
    "......BAB..B....",
    ".....BAsAB.A....",
    "....BAssAAsAB...",
    "...BAsAassAAB...",
    "...BAss.AasB.B..",
    "..BAsAaasAsAB.A.",
    "..BAs.As.AsAB...",
    "...BAsAassAB....",
    "....BAassAB.....",
    ".....BAsA.......",
    "......s.........",
    "................",
]

BUSH2 = [
    "................",
    "................",
    "................",
    ".......B........",
    "......BAB..B....",
    ".....BAsAB.A....",
    "....BHHsAAsAB...",
    "...BAhHassAAB...",
    "...BAss.AaHH.B..",
    "..BAsAaasAhHB.A.",
    "..BAHHAs.AsAB...",
    "...BhHAassAB....",
    "....BAassAB.....",
    ".....BAsA.......",
    "......s.........",
    "................",
]

BERRIES = [
    "................",
    "................",
    "................",
    "................",
    ".......s........",
    "......s.........",
    ".....HH.s.......",
    "....LHhHs.......",
    "....HhhhHs......",
    ".....dhd.s......",
    "......h..LH.....",
    ".........HHh....",
    ".........dhd....",
    "..........h.....",
    "................",
    "................",
]

PEBBLES = [
    "................",
    "................",
    "..Ss......Ss....",
    "..st......st....",
    "................",
    "................",
    ".....Ss....s....",
    ".....st...St....",
    "................",
    "................",
    "..s.....Ss......",
    ".St.....st...s..",
    ".st.........St..",
    "............st..",
    "................",
    "................",
]

LITTER = [
    "................",
    ".oo.............",
    ".oOo....oo......",
    "k.......oOk..oo.",
    ".........k..oOo.",
    "............k...",
    "...oo...........",
    "..oOk....oo.....",
    "..k.....oOo..oo.",
    "........k...oOk.",
    "............k...",
    ".....oo.........",
    "....oOk....oo...",
    "....k.....oOo...",
    "..........k.....",
    "................",
]

TGRASS = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    ".............y..",
    "..g........gg.y.",
    ".gg..g....ggg...",
    "ggG.ggg..ggGg...",
    ".gGGggg.gGGgg...",
    "..gGGGGGgGg.....",
    "...gGGGgg.......",
    ".....gG.........",
    "................",
]

TT_TOP = [
    "DDdDLdDkDdLDDdDk",
    "dDLdDkDsdDLdDkDL",
    "DdDkDLdDsSDkDLdD",
    "dLdDkDdDLtdDkDdD",
    "DkDLdDdDkDLdDkDd",
    "GGLdDkDdDLdDkDLd",
    "GGdDkDLdDsdDkDdD",
    "DGGDLdDdDSkDLdDd",
    "dDGKkDdDLdDkDdDL",
    "DkDLGGDdDkDLdDkD",
    "dDLdDkDdDLdDkDdD",
    "DsdDkDLdDdDkDLdD",
    "dSDdDkDdDLtdDkDd",
    "DdDkDLdDsSDkDLdD",
    "dDLdDkDdDLdDkDLd",
    "DDdDLdDkDdLDDdDk",
]


def green_noise(seed):
    rnd = random.Random(seed)
    grid = [[rnd.choice(["g", "G", "m", "M"]) for _ in range(8)] for _ in range(8)]
    rows = []
    for y in range(16):
        row = ""
        for x in range(16):
            c = grid[y // 2][x // 2]
            if rnd.random() < 0.25:
                c = rnd.choice(["g", "G", "m", "M"])
            row += c
        rows.append(row)
    return [list(r) for r in rows]


def stamp_small(rows, x, y, petal, center):
    rows[y][x] = petal
    if x + 1 < 16 and y + 1 < 16:
        rows[y + 1][x + 1] = center


def stamp_plus(rows, x, y, petal, center):
    rows[y][x] = center
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < 16 and 0 <= ny < 16:
            rows[ny][nx] = petal


def flowering_top():
    rows = green_noise(7)
    stamp_small(rows, 3, 3, "y", "Y")
    stamp_small(rows, 10, 5, "w", "y")
    stamp_small(rows, 6, 9, "p", "P")
    stamp_small(rows, 13, 11, "y", "Y")
    stamp_small(rows, 2, 13, "w", "y")
    stamp_small(rows, 8, 14, "p", "P")
    stamp_plus(rows, 12, 2, "y", "Y")
    return ["".join(r) for r in rows]


def flowering_side():
    top = green_noise(11)
    top[2][4] = "y"
    top[1][11] = "w"
    rows = ["".join(r) for r in top[:3]]
    rows += [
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
    return rows


def main():
    ensure_refs()
    put = lambda rel, rows, pal: write_png(os.path.join(TEX, rel), 16, 16, m2px(rows, pal))
    put("block/buttercup.png", BUTTERCUP, YEL)
    put("block/plains_berry_bush_stage0.png", BUSH0, BSH)
    put("block/plains_berry_bush_stage1.png", BUSH1, BSH)
    put("block/plains_berry_bush_stage2.png", BUSH2, BSH)
    put("item/plains_berries.png", BERRIES, BSH)
    put("block/pebbles.png", PEBBLES, PEB)
    put("block/oak_leaf_litter.png", LITTER, LIT)
    put("block/trampled_grass.png", TGRASS, TGR)
    put("block/trampled_dirt_top.png", TT_TOP, {**DIR, **PEB, **GRN})
    put("block/flowering_dirt_top.png", flowering_top(), {**GRN, **FLW})
    put("block/flowering_dirt_side.png", flowering_side(), {**DIR, **GRN, **FLW})
    print("pass2 textures written")
    build_compare()


FONT = {c: p for c, p in {
    "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"], "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"], "7": ["111", "001", "001", "001", "001"],
    "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "111"],
}.items()}


def draw_text(img, x0, y0, text, scale=2, color=(15, 15, 15, 255)):
    x = x0
    for ch in text:
        gl = FONT.get(ch)
        if not gl:
            x += 4 * scale
            continue
        for gy, row in enumerate(gl):
            for gx, bit in enumerate(row):
                if bit == "1":
                    for sy in range(scale):
                        for sx in range(scale):
                            py, pxx = y0 + gy * scale + sy, x + gx * scale + sx
                            if 0 <= py < len(img) and 0 <= pxx < len(img[0]):
                                img[py][pxx] = color
        x += 4 * scale


def blit(img, px, ox, oy, zoom):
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
                            img[ty][tx] = (168, 168, 168, 255) if par == 0 else (150, 150, 150, 255)


def build_compare():
    Z = 8
    rows_def = [
        ("01", "block/buttercup.png", ["dandelion.png", "poppy.png"], Z),
        ("02", "block/plains_berry_bush_stage1.png", ["sweet_berry_bush_stage1.png"], Z),
        ("03", "block/plains_berry_bush_stage2.png", ["sweet_berry_bush_stage2.png"], Z),
        ("04", "item/plains_berries.png", ["sweet_berries.png"], Z),
        ("05", "block/pebbles.png", ["gravel.png"], Z),
        ("06", "block/oak_leaf_litter.png", ["oak_leaves.png"], Z),
        ("07", "block/trampled_grass.png", ["grass.png"], Z),
        ("08", "block/trampled_dirt_top.png", ["dirt_path_top.png", "dirt.png"], Z),
        ("09", "block/flowering_dirt_top.png", ["dirt.png"], Z),
                ("11", "entity/cow/buttercup_cow.png", ["cow.png", "red_mooshroom.png"], 3),
    ]
    tile = 16 * Z
    width = 40 + 3 * (tile + 12) + 12
    cowtile = 64 * 3
    width = max(width, 40 + 3 * (cowtile + 12))
    height = 20 + sum(r[3] * 16 + 46 if r[0] != "11" else r[3] * 32 + 46 for r in rows_def)
    img = [[(245, 245, 245, 255)] * width for _ in range(height)]
    yy = 10
    for idx, ours, vans, z in rows_def:
        draw_text(img, 8, yy + 8, idx, scale=3)
        yy += 24
        w0, h0, px0 = read_png(os.path.join(TEX, ours))
        blit(img, px0, 40, yy, z)
        for i, v in enumerate(vans):
            vw, vh, vpx = read_png(os.path.join(REF, v))
            blit(img, vpx, 40 + (i + 1) * (max(tile, cowtile if z == 3 else tile) + 12), yy, z)
        yy += (h0 * z) + 22
    write_png(os.path.join(BASE, "tools", "compare_pass2.png"), width, height, img)
    print("compare sheet:", os.path.join(BASE, "tools", "compare_pass2.png"))


if __name__ == "__main__":
    main()
