#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Художник Б2: 4 слота x 3 варианта = 12 png (16x16) для Better Biomes (MC 1.20.1).

Подход: КОМПОЗИЦИЯ/ПЕРЕСТАНОВКА реальных ванильных пикселей. Никаких новых
цветов: зеркала, повороты, перестановки плиток, wrap-сдвиги, штучные вставки
пикселей из ванильных баз. Единственные исключения по ТЗ — запекание тинта
серых баз и шапки/кустов умножением на цвет листвы #77AB2F.

Базы извлекаются напрямую из clientOnly jar (1.20.1):
  .gradle/loom-cache/minecraftMaven/net/minecraft/minecraft-clientOnly-b7a764897f/
    1.20.1-*/minecraft-clientOnly-b7a764897f-1.20.1-*.jar
  assets/minecraft/textures/block/{rooted_dirt,hanging_roots,fern,
    tall_grass_bottom,oak_leaves,moss_block,dirt}.png

Примечание про азалию: единого azalea.png в 1.20.1 НЕТ — куст разбит на
azalea_top / azalea_side / azalea_plant / azalea_leaves. Базой leafy_shrub
(cross-спрайт) взят azalea_plant.png: это и есть ванильный «крест» куста
(leafy крона + стебель до самой земли), а его зелёная палитра совпадает с
moss_block — мох у основания ложится родными цветами. dirt.png по ТЗ
извлекается, но в вариантах не участвует (базы хватает без него).

Выход: tools/artists_b2/out/<slot>_v1..v3.png
Детерминизм: все случайности из фиксированного SEED; генерация выполняется
дважды и сравнивается в памяти до записи.
Валидация: каждый PNG перечитывается с диска — размер 16x16, альфа бинарная
(прозрачное = (0,0,0,0)), палитра ⊆ разрешённой (базы + заявленные тинты),
варианты слота попарно различны.
"""
import os
import glob
import zlib
import struct
import random
import zipfile
import itertools

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "out")
SEED = 0xB0B2
FOLIAGE = (0x77, 0xAB, 0x2F)  # #77AB2F — точный цвет рендереной листвы из ТЗ
JAR_GLOB = (".gradle", "loom-cache", "minecraftMaven", "net", "minecraft",
            "minecraft-clientOnly-b7a764897f", "1.20.1-*",
            "minecraft-clientOnly-b7a764897f-1.20.1-*.jar")
TEX_PREFIX = "assets/minecraft/textures/block/"

# ---------------------------------------------------------------- png io
def read_png_bytes(data, tag=""):
    assert data[:8] == b"\x89PNG\r\n\x1a\n", tag
    pos = 8
    idat = b""
    w = h = bitdepth = colortype = None
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        if ctype == b"IHDR":
            w, h, bitdepth, colortype = struct.unpack(">IIBB", chunk[:10])
            assert bitdepth == 8, (tag, bitdepth)
            assert colortype in (2, 6), (tag, colortype)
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


def read_png_file(path):
    with open(path, "rb") as f:
        return read_png_bytes(f.read(), path)


def write_png(path, w, h, px):
    raw = b""
    for y in range(h):
        raw += b"\x00"
        for x in range(w):
            r, g, b, a = px[y][x]
            raw += struct.pack("BBBB", r, g, b, a)
    comp = zlib.compress(raw, 9)

    def chunk(tag, payload):
        c = struct.pack(">I", len(payload)) + tag + payload
        return c + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- helpers
def norm(px):
    """Прозрачные пиксели обязаны быть (0,0,0,0)."""
    for row in px:
        for x, p in enumerate(row):
            if p[3] == 0:
                row[x] = (0, 0, 0, 0)
    return px


def clone(px):
    return [row[:] for row in px]


def canvas(w, h):
    return [[(0, 0, 0, 0)] * w for _ in range(h)]


def paste(dst, src, dx=0, dy=0):
    """Накладывает непрозрачные пиксели src поверх dst."""
    for y, row in enumerate(src):
        for x, p in enumerate(row):
            if p[3] > 0:
                ty, tx = y + dy, x + dx
                if 0 <= ty < len(dst) and 0 <= tx < len(dst[0]):
                    dst[ty][tx] = p
    return dst


def roll_x(src, n):
    """Wrap-сдвиг содержимого вправо на n px."""
    w = len(src[0])
    return [[src[y][(x - n) % w] for x in range(w)] for y in range(len(src))]


def flip_v(src):
    return [row[:] for row in reversed(src)]


def rot90_cw(src):
    h = len(src)
    w = len(src[0])
    out = canvas(h, w)
    for y in range(h):
        for x in range(w):
            out[x][h - 1 - y] = src[y][x]
    return out


def lum(p):
    return (p[0] + p[1] + p[2]) // 3


def block_get(src, x0, y0, n):
    return [[src[y0 + dy][x0 + dx] for dx in range(n)] for dy in range(n)]


def block_put(dst, x0, y0, blk):
    for dy, row in enumerate(blk):
        for dx, p in enumerate(row):
            dst[y0 + dy][x0 + dx] = p


def cols(px):
    return {p[:3] for row in px for p in row if p[3]}


def is_grayish(px, tol=10):
    """Серая ли база (тинтуемая трава/листва): разброс каналов <= tol."""
    for row in px:
        for (r, g, b, a) in row:
            if a and max(r, g, b) - min(r, g, b) > tol:
                return False
    return True


def tint(px, col=FOLIAGE):
    """Запекание биомного тинта умножением на col (//255, как рендер MC)."""
    return [[(p[0] * col[0] // 255, p[1] * col[1] // 255, p[2] * col[2] // 255, p[3])
             if p[3] else p for p in row] for row in px]


def bake(px):
    """×#77AB2F, если база серая (условие ТЗ); иначе копия как есть."""
    return tint(px) if is_grayish(px) else clone(px)


# ---------------------------------------------------------------- слот 1: roots_side
def roots_side(rd, hr, rnd):
    # v1: вертикальное зеркало верхней половины вниз — корни симметричны
    top = [row[:] for row in rd[:8]]
    v1 = top + flip_v(top)

    # v2: rooted_dirt + колонки корней hanging_roots, wrap-сдвиг +5 px вправо
    v2 = clone(rd)
    paste(v2, roll_x(hr, 5))

    # v3: тайлинг-перестановка плиток 4x4 (seeded shuffle, «квадранты swap»)
    tiles = [block_get(rd, sx * 4, sy * 4, 4) for sy in range(4) for sx in range(4)]
    perm = list(range(16))
    rnd.shuffle(perm)
    v3 = canvas(16, 16)
    for i in range(16):
        sy, sx = divmod(i, 4)
        block_put(v3, sx * 4, sy * 4, tiles[perm[i]])
    # 3 нити hanging_roots сверху: колонки с длинным вертикальным run (строки
    # 0..10); run вырезается и подвешивается от верхнего края (y=0).
    strands = {}
    for x in range(16):
        best = (0, 0)                            # (длина, старт)
        y = 0
        while y <= 10:
            if hr[y][x][3]:
                y0 = y
                while y <= 10 and hr[y][x][3]:
                    y += 1
                if y - y0 > best[0]:
                    best = (y - y0, y0)
            else:
                y += 1
        if best[0] >= 3:
            strands[x] = best
    cand = sorted(strands)
    combos = []
    for gap in (3, 2, 1):
        combos = [c for c in itertools.combinations(cand, 3)
                  if all(b - a >= gap for a, b in zip(c, c[1:]))]
        if combos:
            break
    assert combos, f"нет кандидата на нити: {cand}"
    combo = rnd.choice(sorted(combos))
    for x in combo:
        n, y0 = strands[x]
        for y in range(n):
            v3[y][x] = hr[y0 + y][x]

    descs = [
        "rooted_dirt: верхняя половина (строки 0-7) зеркалом вниз (8-15 = переворот 7-0)",
        "rooted_dirt + весь hanging_roots, wrap-сдвинутый на +5 px вправо, поверх",
        (f"16 плиток 4x4 rooted_dirt перемешаны seeded-shuffle (perm={perm}); "
         f"+ 3 нити hanging_roots сверху: колонки {list(combo)}, "
         f"run'ы {[strands[x][0] for x in combo]} px подвешены от y=0"),
    ]
    return [v1, v2, v3], descs


# ---------------------------------------------------------------- слот 2: roots_top
def roots_top(rd, hr):
    dark = sorted(cols(hr), key=lum)[:2]        # 2 самых тёмных цвета корней
    d0 = dark[0] + (255,)                        # темнее
    d1 = dark[1] + (255,)

    # v1: поворот 90° + центральный «узел» 2x2 из тёмных px hanging_roots
    v1 = rot90_cw(rd)
    v1[7][7], v1[7][8] = d0, d1
    v1[8][7], v1[8][8] = d1, d0

    # v2: каждый квадрант 8x8 повёрнут 90° на месте + 8 радиальных нитей
    # по 2 px из тёмных hanging_roots от центра (180°-симметрично)
    v2 = canvas(16, 16)
    for qy in range(2):
        for qx in range(2):
            block_put(v2, qx * 8, qy * 8, rot90_cw(block_get(rd, qx * 8, qy * 8, 8)))
    rays = (((7, 6), (7, 5)), ((8, 9), (8, 10)), ((9, 8), (10, 8)), ((6, 7), (5, 7)),
            ((9, 6), (10, 5)), ((6, 6), (5, 5)), ((9, 9), (10, 10)), ((6, 9), (5, 10)))
    for (ix, iy), (ox, oy) in rays:              # inner/outer
        v2[iy][ix] = d0
        v2[oy][ox] = d1

    # v3: как есть + кольцевая борозда: рамка 1 px на расстоянии 3 от края
    v3 = clone(rd)
    for i in range(3, 13):
        for x, y in ((i, 3), (i, 12), (3, i), (12, i)):
            v3[y][x] = d1 if (x + y) % 2 == 0 else d0

    h0 = "#{:02X}{:02X}{:02X}".format(*dark[0])
    h1 = "#{:02X}{:02X}{:02X}".format(*dark[1])
    descs = [
        f"rooted_dirt rot90°cw + узел 2x2 в центре (x7-8,y7-8) из двух самых "
        f"тёмных hanging_roots {h0}/{h1} шахматкой",
        "квадранты 8x8 rooted_dirt повёрнуты 90°cw на месте + 8 радиальных нитей "
        f"по 2 px (N/NE/E/SE/S/SW/W/NW) тёмными hanging_roots {h0}(внутр.)/{h1}(внешн.) от центра",
        "rooted_dirt как есть + кольцевая борозда: рамка 1 px на расстоянии 3 от края "
        f"(индексы 3..12), шахматка {h1}/{h0}",
    ]
    return [v1, v2, v3], descs


# ---------------------------------------------------------------- слот 3: leafy_shrub
def leafy_shrub(az, oak_t, moss):
    # v1: правая половина (cols 8-15) отражена по горизонтали в левую — симметрия
    v1 = canvas(16, 16)
    for y in range(16):
        for x in range(8, 16):
            p = az[y][x]
            v1[y][x] = p
            v1[y][15 - x] = p

    # v2: куст на 2 px короче сверху (строки 0-1 срезаны, низ остаётся на земле)
    # + шапка: ряд y=1 из px oak_leaves×#77AB2F поверх кроны
    v2 = canvas(16, 16)
    for y in range(2, 16):
        v2[y] = az[y][:]
    cap = sorted({p for row in oak_t for p in row if p[3]}, key=lum)
    ncap = 0
    for x in range(16):
        if v2[2][x][3]:
            v2[1][x] = cap[x % len(cap)]
            ncap += 1

    # v3: азалия как есть + 4 px moss_block у основания силуэта (мох у стебля)
    v3 = clone(az)
    moss_px = sorted({p for row in moss for p in row if p[3]}, key=lum)
    spots = [(5, 15), (6, 15), (9, 15), (10, 15)]
    for i, (x, y) in enumerate(spots):
        assert v3[y][x][3] == 0, f"место {x},{y} занято — база изменилась?"
        v3[y][x] = moss_px[(i * 2 + 1) % len(moss_px)]

    descs = [
        "azalea_plant: правая половина (cols 8-15) зеркально в левую — симметричный куст",
        f"azalea_plant со срезанными верхними 2 px (низ на земле) + шапка: ряд y=1, "
        f"{ncap} px из oak_leaves×#77AB2F (цикл {len(cap)} тон-цветов по x)",
        f"azalea_plant как есть + 4 px moss_block у основания: {spots} (мох у стебля)",
    ]
    return [v1, v2, v3], descs


# ---------------------------------------------------------------- слот 4: wild_shrub
def wild_shrub(fern_b, tgb_b):
    # v1: tall_grass_bottom + верхние 4 строки fern (пушистая голова)
    v1 = clone(tgb_b)
    n1 = 0
    for y in range(4):
        for x in range(16):
            if fern_b[y][x][3]:
                v1[y][x] = fern_b[y][x]
                n1 += 1

    # v2: наклон — ярусы по 4 строки сдвинуты лесенкой вправо на 1 px за ярус
    v2 = canvas(16, 16)
    lost = 0
    for y in range(16):
        dx = (15 - y) // 4                       # низ 0 .. верх 3
        for x in range(16):
            p = fern_b[y][x]
            if p[3]:
                if x + dx < 16:
                    v2[y][x + dx] = p
                else:
                    lost += 1

    # v3: левая половина fern + её зеркало справа, сверху 3 строки метёлок tall_grass
    v3 = canvas(16, 16)
    for y in range(16):
        for x in range(8):
            p = fern_b[y][x]
            v3[y][x] = p
            v3[y][15 - x] = p
    n3 = 0
    for y in range(3):
        for x in range(16):
            if tgb_b[y][x][3]:
                v3[y][x] = tgb_b[y][x]
                n3 += 1

    descs = [
        f"tinted tall_grass_bottom + верхние 4 строки tinted fern поверх ({n1} px) — пушистая голова",
        f"tinted fern с наклоном: ярусы (4 строки) сдвинуты вправо лесенкой 0/+1/+2/+3 px "
        f"(обрезано справа: {lost} px)",
        f"tinted fern: левая половина + зеркало справа; сверху строки 0-2 tinted "
        f"tall_grass_bottom ({n3} px метёлок)",
    ]
    return [v1, v2, v3], descs


# ---------------------------------------------------------------- сборка
def find_jar():
    pat = os.path.join(BASE, *JAR_GLOB)
    jars = sorted(glob.glob(pat))
    assert jars, f"clientOnly jar не найден: {pat}"
    return jars[0]


def generate(seed):
    rnd = random.Random(seed)
    jarpath = find_jar()
    with zipfile.ZipFile(jarpath) as jar:
        def base(name):
            w, h, px = read_png_bytes(jar.read(TEX_PREFIX + name + ".png"), name)
            assert (w, h) == (16, 16), (name, w, h)
            return norm(px)

        rd = base("rooted_dirt")
        hr = base("hanging_roots")
        fern = base("fern")
        tgb = base("tall_grass_bottom")
        oak = base("oak_leaves")
        moss = base("moss_block")
        dirt = base("dirt")               # по ТЗ извлекается; в вариантах не нужна
        az = base("azalea_plant")         # замена несуществующего azalea.png

    assert all(p[3] in (0, 255) for row in rd + hr + fern + tgb + oak + moss + dirt + az
               for p in row), "небинарная альфа в базе"

    fern_b = bake(fern)                   # ×#77AB2F, т.к. серая
    tgb_b = bake(tgb)                     # ×#77AB2F, т.к. серая
    oak_t = tint(oak)                     # шапка: умножение по ТЗ безусловно

    rs, rs_d = roots_side(rd, hr, rnd)
    rt, rt_d = roots_top(rd, hr)
    ls, ls_d = leafy_shrub(az, oak_t, moss)
    ws, ws_d = wild_shrub(fern_b, tgb_b)

    slots = [
        ("roots_side", rs, cols(rd) | cols(hr), rs_d),
        ("roots_top", rt, cols(rd) | cols(hr), rt_d),
        ("leafy_shrub", ls, cols(az) | cols(oak_t) | cols(moss), ls_d),
        ("wild_shrub", ws, cols(fern_b) | cols(tgb_b), ws_d),
    ]
    info = {
        "jar": jarpath,
        "baked": {n: is_grayish(p) for n, p in
                  (("fern", fern), ("tall_grass_bottom", tgb), ("oak_leaves", oak))},
        "dirt_used": False,
    }
    return slots, info


def main():
    slots_a, info = generate(SEED)
    slots_b, _ = generate(SEED)
    for (n1, vs1, _, _), (n2, vs2, _, _) in zip(slots_a, slots_b):
        assert n1 == n2 and vs1 == vs2, f"детерминизм сломан: {n1}"

    os.makedirs(OUT, exist_ok=True)
    print(f"JAR: {info['jar']}")
    print(f"baked ×#77AB2F (серые): {info['baked']}")
    total = 0
    for name, variants, allowed, descs in slots_a:
        assert len(variants) == 3 and len(descs) == 3, name
        assert variants[0] != variants[1] and variants[1] != variants[2] \
            and variants[0] != variants[2], f"варианты совпали: {name}"
        print(f"\n== {name} (палитра: {len(allowed)} допустимых цветов)")
        for vi, (px, desc) in enumerate(zip(variants, descs), 1):
            fn = f"{name}_v{vi}.png"
            path = os.path.join(OUT, fn)
            write_png(path, 16, 16, px)
            # ---- валидация перечитыванием
            rw, rh, rpx = read_png_file(path)
            assert (rw, rh) == (16, 16), (fn, rw, rh)
            pal = set()
            for row in rpx:
                for p in row:
                    if p[3] == 0:
                        assert p[:3] == (0, 0, 0), (fn, p)
                    else:
                        assert p[3] == 255, (fn, "небинарная альфа:", p)
                        pal.add(p[:3])
            extra = pal - allowed
            assert not extra, (fn, "НОВЫЕ ЦВЕТА:", extra)
            assert rpx == px, (fn, "перечитанное != сгенерированное")
            total += 1
            print(f"  {fn:20s} 16x16 pal={len(pal):2d} opaque={sum(1 for row in rpx for p in row if p[3]):3d} "
                  f"{os.path.getsize(path)}B")
            print(f"      {desc}")
    print(f"\nTOTAL FILES: {total}")
    print("VALIDATION OK")


if __name__ == "__main__":
    main()
