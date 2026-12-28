#!/usr/bin/env python3
"""Генератор текстур Better Biomes v3: ванилизированные спрайты (финальный).

Все текстуры строятся НА ОСНОВЕ реальных ванильных спрайтов Minecraft 1.20.1
(извлекаются из client-jar в loom-кэше в tools/vanilla_ref/) с минимальными
трансформациями: recolor-multiply ванильными био-цветами, микровариации шума,
композиции и hue-shift. Никаких палитр «из головы».
"""
import os
import zlib
import struct
import random
import zipfile
import colorsys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(BASE, "tools", "vanilla_ref")
OUT = os.path.join(BASE, "src", "main", "resources", "assets", "betterbiomes", "textures", "block")
CLIENT_JAR = os.path.join(
    BASE, ".gradle", "loom-cache", "minecraftMaven", "net", "minecraft",
    "minecraft-clientOnly-b7a764897f",
    "1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2",
    "minecraft-clientOnly-b7a764897f-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar")

REF_FILES = [
    "assets/minecraft/textures/block/grass_block_top.png",
    "assets/minecraft/textures/block/grass_block_side.png",
    "assets/minecraft/textures/block/grass_block_side_overlay.png",
    "assets/minecraft/textures/block/dirt.png",
    "assets/minecraft/textures/block/grass.png",
    "assets/minecraft/textures/block/fern.png",
    "assets/minecraft/textures/block/tall_grass_bottom.png",
    "assets/minecraft/textures/block/poppy.png",
    "assets/minecraft/textures/block/dandelion.png",
    "assets/minecraft/textures/block/oxeye_daisy.png",
    "assets/minecraft/textures/block/allium.png",
    "assets/minecraft/textures/block/pink_petals.png",
    "assets/minecraft/textures/block/wheat_stage7.png",
    "assets/minecraft/textures/block/oak_log.png",
    "assets/minecraft/textures/block/oak_log_top.png",
    "assets/minecraft/textures/block/oak_leaves.png",
    "assets/minecraft/textures/block/hanging_roots.png",
    "assets/minecraft/textures/block/rose_bush_bottom.png",
    "assets/minecraft/textures/block/lilac_bottom.png",
    "assets/minecraft/textures/block/moss_block.png",
    "assets/minecraft/textures/item/apple.png",
]


# ---------------------------------------------------------------- png io
def read_png(path):
    with open(path, "rb") as f:
        data = f.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", path
    pos = 8
    idat = b""
    w = h = bitdepth = colortype = None
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        if ctype == b"IHDR":
            w, h, bitdepth, colortype = struct.unpack(">IIBB", chunk[:10])
            assert bitdepth == 8, (path, bitdepth)
            assert colortype in (2, 6), (path, colortype)
        elif ctype == b"IDAT":
            idat += chunk
        pos += 12 + length
    raw = zlib.decompress(idat)
    ch = 4 if colortype == 6 else 3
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
            r = line[x * ch]
            g = line[x * ch + 1]
            b2 = line[x * ch + 2]
            a = line[x * ch + 3] if ch == 4 else 255
            px[y][x] = (r, g, b2, a)
        prev = line
    return w, h, px


def write_png(path, w, h, px):
    fmt = "%dB" % (1 + 4 * w)
    chunks = []
    for y in range(h):
        flat = [0]
        for p in px[y]:
            flat.append(p[0])
            flat.append(p[1])
            flat.append(p[2])
            flat.append(p[3])
        chunks.append(struct.pack(fmt, *flat))
    raw = b"".join(chunks)
    comp = zlib.compress(raw, 9)

    def chunk(tag, payload):
        c = struct.pack(">I", len(payload)) + tag + payload
        return c + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- helpers
def clone(px):
    return [row[:] for row in px]


def hexc(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def mult_img(px, color):
    out = clone(px)
    for y, row in enumerate(out):
        for x, (r, g, b, a) in enumerate(row):
            if a:
                row[x] = (r * color[0] // 255, g * color[1] // 255, b * color[2] // 255, a)
    return out


def scale_img(px, factor):
    out = clone(px)
    for y, row in enumerate(out):
        for x, (r, g, b, a) in enumerate(row):
            if a:
                row[x] = (min(255, r * factor // 100), min(255, g * factor // 100), min(255, b * factor // 100), a)
    return out


def microvar(px, n, seed):
    rnd = random.Random(seed)
    h = len(px)
    w = len(px[0])
    opaque = [(x, y) for y in range(h) for x in range(w) if px[y][x][3] > 0]
    out = clone(px)
    for _ in range(n):
        x, y = rnd.choice(opaque)
        neigh = [(nx, ny) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                 for nx, ny in ((x + dx, y + dy),)
                 if 0 <= nx < w and 0 <= ny < h and px[ny][nx][3] > 0]
        if neigh:
            nx, ny = rnd.choice(neigh)
            out[y][x] = px[ny][nx]
    return out


def canvas(w, h):
    return [[(0, 0, 0, 0)] * w for _ in range(h)]


def paste(dst, src, dx=0, dy=0):
    for y, row in enumerate(src):
        for x, p in enumerate(row):
            if p[3] > 0:
                ty, tx = y + dy, x + dx
                if 0 <= ty < len(dst) and 0 <= tx < len(dst[0]):
                    dst[ty][tx] = p
    return dst


def rotate90(px):
    h = len(px)
    w = len(px[0])
    out = canvas(w, h)
    for y in range(h):
        for x in range(w):
            out[x][h - 1 - y] = px[y][x]
    return out


def flip_v(px):
    return [row[:] for row in reversed(px)]


def hue_shift_pink_to_violet(px, shift=-0.14):
    out = clone(px)
    for y, row in enumerate(out):
        for x, (r, g, b, a) in enumerate(row):
            if not a:
                continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            deg = h * 360
            if s > 0.12 and (260 <= deg <= 345):
                nh = (h + shift) % 1.0
                nr, ng, nb = colorsys.hsv_to_rgb(nh, s, v)
                row[x] = (round(nr * 255), round(ng * 255), round(nb * 255), a)
    return out


def avg_sat(px):
    tot = 0
    cnt = 0
    for row in px:
        for (r, g, b, a) in row:
            if a:
                _, s, _ = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
                tot += s
                cnt += 1
    return tot / max(1, cnt)


def dominant(px, pred):
    counts = {}
    for row in px:
        for p in row:
            if p[3] and pred(p):
                counts[p[:3]] = counts.get(p[:3], 0) + 1
    if counts:
        best = max(counts, key=counts.get)
        return (best[0], best[1], best[2], 255)
    return None


# ---------------------------------------------------------------- setup
def ensure_refs():
    os.makedirs(REF, exist_ok=True)
    with zipfile.ZipFile(CLIENT_JAR) as z:
        for f in REF_FILES:
            target = os.path.join(REF, os.path.basename(f))
            if not os.path.exists(target):
                with z.open(f) as src, open(target, "wb") as dst:
                    dst.write(src.read())
                print("extracted", os.path.basename(f))


def ref(name):
    return read_png(os.path.join(REF, name))[2]


def save(name, px):
    os.makedirs(OUT, exist_ok=True)
    write_png(os.path.join(OUT, name + ".png"), len(px[0]), len(px), px)
    print("wrote", name, len(px[0]), "x", len(px))


def main():
    ensure_refs()

    SAVANNA = hexc("BFB755")
    PLAINS = hexc("91BD59")
    MOSSY = hexc("55803A")
    FOLIAGE = hexc("77AB2F")

    gtop = ref("grass_block_top.png")
    gover = ref("grass_block_side_overlay.png")
    dirt = ref("dirt.png")
    moss = ref("moss_block.png")
    moss_pixels = [p for row in moss for p in row if p[3]]

    # 1-2: lush grass (tinted in model, grey like vanilla)
    save("lush_grass_top", microvar(gtop, 10, 11))
    save("lush_grass_side_overlay", microvar(gover, 8, 12))

    # 3-4: dry grass (baked savanna tint)
    dry_top = mult_img(gtop, SAVANNA)
    rnd = random.Random(21)
    for _ in range(8):
        x, y = rnd.randrange(16), rnd.randrange(16)
        r, g, b, a = dry_top[y][x]
        if a:
            dry_top[y][x] = (r * 88 // 100, g * 88 // 100, b * 88 // 100, a)
    save("dry_grass_top", dry_top)
    dry_side = clone(dirt)
    paste(dry_side, mult_img(gover, SAVANNA))
    save("dry_grass_side", dry_side)

    # 5-6: mossy grass (baked dark green + moss spots)
    mossy_top = mult_img(gtop, MOSSY)
    rnd = random.Random(31)
    for _ in range(4):
        cx, cy = rnd.randrange(2, 13), rnd.randrange(2, 13)
        size = rnd.choice((2, 3))
        for dy in range(size):
            for dx in range(size):
                if (dx, dy) == (size - 1, size - 1) and size == 3:
                    continue
                mossy_top[cy + dy][cx + dx] = rnd.choice(moss_pixels)
    save("mossy_grass_top", mossy_top)
    mossy_side = clone(dirt)
    paste(mossy_side, mult_img(gover, MOSSY))
    save("mossy_grass_side", mossy_side)

    # 7-10: tall grass variants
    grass = ref("grass.png")
    save("lush_tall_grass", microvar(grass, 6, 41))
    dry_grass = mult_img(grass, SAVANNA)
    for y in range(0, 4):
        for x in range(14, -1, -1):
            p = dry_grass[y][x]
            if p[3] and dry_grass[y][x + 1][3] == 0:
                dry_grass[y][x + 1] = p
                dry_grass[y][x] = (0, 0, 0, 0)
    save("dry_tall_grass", dry_grass)
    fern = ref("fern.png")
    bushy = scale_img(mult_img(fern, PLAINS), 135)
    grass_g = scale_img(mult_img(grass, PLAINS), 135)
    for sx in (0, 1, 14, 15):
        for y in range(16):
            if bushy[y][sx][3] == 0 and grass_g[y][sx][3]:
                bushy[y][sx] = grass_g[y][sx]
    save("bushy_tall_grass", bushy)
    tgb = ref("tall_grass_bottom.png")
    wild = scale_img(mult_img(tgb, PLAINS), 135)
    wheat = ref("wheat_stage7.png")
    ear = wheat[3][8] if wheat[3][8][3] else hexc("D9B13B") + (255,)
    tips = 0
    for x in range(16):
        for y in range(16):
            if wild[y][x][3] and tips < 3 and (y == 0 or wild[y - 1][x][3] == 0):
                wild[y][x] = ear
                tips += 1
                break
    save("wild_tall_grass", wild)

    # 11-13: wildflowers = vanilla flowers + microvariation
    save("red_wildflower", microvar(ref("poppy.png"), 2, 51))
    save("yellow_wildflower", microvar(ref("dandelion.png"), 2, 52))
    save("white_wildflower", microvar(ref("oxeye_daisy.png"), 2, 53))

    # 14-15: lupines = allium (top) + rose_bush_bottom (stem with leaves), vanilla double-flower structure
    allium = ref("allium.png")
    bush_bottom = ref("lilac_bottom.png")
    lup = canvas(16, 32)
    paste(lup, allium, 0, 0)
    paste(lup, bush_bottom, 0, 16)
    save("pink_lupine", lup)
    save("violet_lupine", hue_shift_pink_to_violet(lup))

    # 16-19: flower carpets from pink_petals
    petals = ref("pink_petals.png")
    pink_top = clone(petals)
    rnd = random.Random(61)
    petal_px = [(x, y) for y in range(16) for x in range(16) if petals[y][x][3]]
    for _ in range(3):
        x, y = rnd.choice(petal_px)
        for dx, dy in ((1, 0), (0, 1)):
            nx, ny = x + dx, y + dy
            if nx < 16 and ny < 16 and pink_top[ny][nx][3] == 0:
                pink_top[ny][nx] = petals[y][x]
                break
    save("pink_flower_carpet_top", pink_top)
    white_top = clone(petals)
    for y in range(16):
        for x in range(16):
            r, g, b, a = white_top[y][x]
            if a and r > g + 20 and r > b + 10:
                lum = (r + g + b) // 3
                v = 235 if lum > 140 else 200
                white_top[y][x] = (v, v, v, a)
    save("white_flower_carpet_top", white_top)
    for base, name in ((pink_top, "pink_flower_carpet_side"), (white_top, "white_flower_carpet_side")):
        side = canvas(16, 16)
        for i, sy in enumerate((13, 14, 15)):
            side[13 + i] = [base[sy][x] for x in range(16)]
        save(name, side)

    # 20: wheat sheaf = wheat_stage7 as-is + binding band + extra side ears
    wheatpx = ref("wheat_stage7.png")
    sheaf = clone(wheatpx)
    for sx in (0, 1, 14, 15):
        src_col = 3 if sx < 2 else 12
        for y in range(16):
            if sheaf[y][sx][3] == 0 and wheatpx[y][src_col][3]:
                sheaf[y][sx] = wheatpx[y][src_col]
    log = ref("oak_log.png")
    band = log[2][2]
    for x in range(2, 14):
        for y in (9, 10):
            if sheaf[y][x][3]:
                sheaf[y][x] = band
    save("wheat_sheaf", sheaf)

    # 21-24: fallen logs from vanilla oak log
    oaklog = ref("oak_log.png")
    side = microvar(oaklog, 3, 71)
    dark = min((p for row in oaklog for p in row if p[3]), key=lambda p: sum(p[:3]))
    side[6][4] = dark
    side[10][11] = dark
    save("fallen_oak_log_side", side)
    rot = rotate90(oaklog)
    rnd = random.Random(81)
    for _ in range(3):
        rot[0][rnd.randrange(16)] = rnd.choice(moss_pixels)
        rot[15][rnd.randrange(16)] = rnd.choice(moss_pixels)
    save("fallen_oak_log_top", rot)
    leaves = ref("oak_leaves.png")
    if avg_sat(leaves) < 0.25:
        leaves = mult_img(leaves, FOLIAGE)
    leafy = clone(rot)
    leaf_px = [p for row in leaves for p in row if p[3]]
    rnd = random.Random(91)
    for _ in range(3):
        cx, cy = rnd.randrange(2, 12), rnd.randrange(1, 7)
        for dy in range(2):
            for dx in range(3):
                leafy[cy + dy][cx + dx] = rnd.choice(leaf_px)
    save("fallen_oak_log_leafy_top", leafy)
    save("fallen_oak_log_end", microvar(ref("oak_log_top.png"), 3, 72))

    # 25: apple oak leaves
    appleleaves = clone(leaves)
    apple = ref("apple.png")
    reds = [p for row in apple for p in row if p[3] and p[0] > 120 and p[1] < 90]
    main = dominant(apple, lambda p: p[0] > 120 and p[1] < 90) or (176, 46, 38, 255)
    light = max(reds, key=lambda p: sum(p[:3])) if reds else (224, 90, 84, 255)
    darkr = min(reds, key=lambda p: sum(p[:3])) if reds else (122, 26, 20, 255)
    spots = [(3, 3), (10, 2), (6, 8), (12, 10), (2, 12)]
    for (cx, cy) in spots:
        appleleaves[cy][cx] = light
        appleleaves[cy][cx + 1] = main
        appleleaves[cy + 1][cx] = main
        appleleaves[cy + 1][cx + 1] = darkr
    save("apple_oak_leaves", appleleaves)

    # 26: oak roots from hanging_roots flipped
    roots = scale_img(flip_v(ref("hanging_roots.png")), 85)
    save("oak_roots", roots)

    print("ALL DONE")


if __name__ == "__main__":
    main()
