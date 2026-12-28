#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Художник Б: 20 спрайтов x 3 варианта = 60 png для Better Biomes (MC 1.20.1).

Подход Б: КОМПОЗИЦИЯ и РЕАРРАНЖИРОВКА реальных ванильных пикселей.
Никаких новых цветов: только перестановки строк/колонок/блоков, зеркала,
wrap-сдвиги, наложения со сдвигом, штучные вставки. Исключения, заданные
ТЗ явно: tint листвы умножением (0x77AB2F = точный цвет рендереной ванили),
hue-shift розового у люпинов, замена розового на белые тона oxeye_daisy,
перевязка снопа тёмными пикселями oak_log, мох/яблоки из их реальных палитр.

Вход:  tools/vanilla_ref/*.png (только чтение)
Выход: tools/artists_b/out/<slot>_v1..v3.png
PNG-кодек (read_png/write_png) — из tools/gen_textures_v3.py, чистый Python.
Детерминизм: все случайности из фиксированных seed'ов.
"""
import os
import zlib
import struct
import random
import colorsys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(os.path.dirname(HERE))
REF = os.path.join(BASE, "tools", "vanilla_ref")
OUT = os.path.join(HERE, "out")
SEED = 0xB0B5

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
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- helpers
def norm(px):
    """Прозрачные пиксели обязаны быть (0,0,0,0)."""
    for row in px:
        for x, p in enumerate(row):
            if p[3] == 0:
                row[x] = (0, 0, 0, 0)
    return px


def ref(name):
    w, h, px = read_png(os.path.join(REF, name))
    return norm(px)


def clone(px):
    return [row[:] for row in px]


def canvas(w, h):
    return [[(0, 0, 0, 0)] * w for _ in range(h)]


def paste(dst, src, dx=0, dy=0, only_empty=False):
    for y, row in enumerate(src):
        for x, p in enumerate(row):
            if p[3] > 0:
                ty, tx = y + dy, x + dx
                if 0 <= ty < len(dst) and 0 <= tx < len(dst[0]):
                    if only_empty and dst[ty][tx][3] > 0:
                        continue
                    dst[ty][tx] = p
    return dst


def roll_x(src, n):
    w = len(src[0])
    return [[src[y][(x - n) % w] for x in range(w)] for y in range(len(src))]


def roll_y(src, n):
    h = len(src)
    w = len(src[0])
    return [[src[(y - n) % h][x] for x in range(w)] for y in range(h)]


def roll_row(row, n):
    w = len(row)
    return [row[(x - n) % w] for x in range(w)]


def mirror_x(src):
    return [row[::-1] for row in src]


def flip_v(src):
    return [row[:] for row in reversed(src)]


def rot180(src):
    return [row[::-1] for row in src[::-1]]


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


def clusters4(src):
    """Связные компоненты непрозрачных пикселей (4-связность)."""
    h = len(src)
    w = len(src[0])
    seen = [[False] * w for _ in range(h)]
    out = []
    for y in range(h):
        for x in range(w):
            if src[y][x][3] and not seen[y][x]:
                stack = [(x, y)]
                seen[y][x] = True
                comp = []
                while stack:
                    cx, cy = stack.pop()
                    comp.append((cx, cy))
                    for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                        if 0 <= nx < w and 0 <= ny < h and src[ny][nx][3] and not seen[ny][nx]:
                            seen[ny][nx] = True
                            stack.append((nx, ny))
                out.append(comp)
    return out


def opaque_runs_x_col(src, x):
    """Вертикальные отрезки непрозрачных пикселей в колонке x."""
    h = len(src)
    runs = []
    y = 0
    while y < h:
        if src[y][x][3]:
            y0 = y
            while y < h and src[y][x][3]:
                y += 1
            runs.append((y0, y - 1))
        else:
            y += 1
    return runs


# ---------------------------------------------------------------- слот 1-3: grass_top
def grass_top_A(gtop):
    """«Кирпичная» перестановка: половина строк сдвинута на 8 px (wrap)."""
    h = len(gtop)
    w = len(gtop[0])
    out = []
    for y in range(h):
        n = 8 if y % 2 == 0 else 0
        out.append(roll_row(gtop[y], n))
    v1 = out
    v2 = [roll_row(gtop[y], 0 if y % 2 == 0 else 8) for y in range(h)]
    v3 = [roll_row(gtop[y], 8 if y % 2 == 0 else 4) for y in range(h)]
    return [v1, v2, v3]


def grass_top_B(gtop):
    """Перестановка блоков 8x8 (quadrants)."""
    q = {"tl": block_get(gtop, 0, 0, 8), "tr": block_get(gtop, 8, 0, 8),
         "bl": block_get(gtop, 0, 8, 8), "br": block_get(gtop, 8, 8, 8)}

    def build(assign):
        out = canvas(16, 16)
        block_put(out, 0, 0, assign[0])
        block_put(out, 8, 0, assign[1])
        block_put(out, 0, 8, assign[2])
        block_put(out, 8, 8, assign[3])
        return out

    v1 = build((rot90_cw(q["bl"]), rot90_cw(q["tl"]), rot90_cw(q["br"]), rot90_cw(q["tr"])))
    v2 = build((q["br"], q["bl"], q["tr"], q["tl"]))
    v3 = build((q["tr"], q["br"], q["tl"], q["bl"]))
    return [v1, v2, v3]


def grass_top_C(gtop):
    """Инверсия светлого/тёмного внутри непересекающихся кластеров 2x2.

    mode 0: меняем местами самый тёмный и самый светлый пиксели.
    mode 1: полная инверсия яркостей (сортировка наоборот).
    mode 2: циклический сдвиг значений по рангу яркости.
    """
    def inv(src, mode):
        h = len(src)
        w = len(src[0])
        out = clone(src)
        for y0 in range(0, h, 2):
            for x0 in range(0, w, 2):
                coords = [(x0 + dx, y0 + dy) for dy in (0, 1) for dx in (0, 1)]
                vals = [src[y][x] for x, y in coords]
                order = sorted(range(4), key=lambda i: lum(vals[i]))
                if mode == 0:
                    a, b = order[0], order[3]
                    vals[a], vals[b] = vals[b], vals[a]
                elif mode == 1:
                    vals = [vals[order[3]], vals[order[2]], vals[order[1]], vals[order[0]]]
                else:
                    vals = [vals[order[i]] for i in (3, 0, 1, 2)]
                for (x, y), v in zip(coords, vals):
                    out[y][x] = v
        return out

    return [inv(gtop, 0), inv(gtop, 1), inv(gtop, 2)]


# ---------------------------------------------------------------- слот 4-6: grass_overlay
def grass_overlay_A(gover):
    """Зеркало по горизонтали + перестановка редких капель бахромы."""
    m = mirror_x(gover)
    v1 = m
    v2 = clone(m)
    v2[2] = roll_row(m[2], 1)
    v3 = clone(m)
    v3[3] = roll_row(m[3], 1)
    v3[2] = roll_row(m[2], 1)
    return [v1, v2, v3]


def grass_overlay_B(gover):
    """Сдвиг узора на 5 px по X (wrap) с фазовыми вариациями строк бахромы."""
    v1 = roll_x(gover, 5)
    base = roll_x(gover, 5)
    v2 = clone(base)
    v2[1] = roll_row(base[1], 1)
    v2[3] = roll_row(base[3], 1)
    v3 = clone(base)
    v3[2] = roll_row(base[2], -1)
    v3[3] = roll_row(base[3], 2)
    return [v1, v2, v3]


def grass_overlay_C(gover):
    """Сжатие бахромы до 2-3 px высоты: берём верхние строки, сдвигая вниз."""
    def squeezed(height, merge):
        out = canvas(16, 16)
        for y in range(height - 1):
            out[y] = gover[y][:]
        out[height - 1] = roll_row(gover[height - 1], merge)
        # нижние капли поднимаем в пустые клетки последней строки бахромы
        for y in range(height, len(gover)):
            for x in range(16):
                p = gover[y][x]
                if p[3]:
                    tx = (x + merge) % 16
                    if out[height - 1][tx][3] == 0:
                        out[height - 1][tx] = p
        return out

    return [squeezed(3, 0), squeezed(2, 0), squeezed(3, 1)]


# ---------------------------------------------------------------- слот 7: tall_grass_lush (grass.png)
def tall_grass_lush(grass):
    v1 = roll_x(grass, 3)

    sh = roll_x(grass, 2)
    v2 = clone(grass)
    for y, row in enumerate(v2):
        for x, p in enumerate(row):
            if p[3] == 0 and sh[y][x][3]:
                v2[y][x] = sh[y][x]

    h = len(grass)
    w = len(grass[0])
    v3 = canvas(w, h)
    for x in range(w):
        for (y0, y1) in opaque_runs_x_col(grass, x):
            for y in range(y0 + 1, y1 + 1):  # срез верхушки на 1 px
                v3[y][x] = grass[y][x]
    return [v1, v2, v3]


# ---------------------------------------------------------------- слот 8: tall_grass_bushy (fern.png + grass.png)
def tall_grass_bushy(fern, grass):
    w = len(fern[0])
    h = len(fern)
    # А: зеркальное удвоение левой половины
    v1 = canvas(w, h)
    for y in range(h):
        for x in range(w // 2):
            p = fern[y][x]
            v1[y][x] = p
            v1[y][w - 1 - x] = p

    # Б: fern + вставка колонок из серого grass.png
    v2 = clone(fern)
    for x in (2, 7, 9, 14):
        for y in range(h):
            if grass[y][x][3]:
                v2[y][x] = grass[y][x]

    # В: сдвиг fronds на 1 px в шахматном порядке строк
    v3 = canvas(w, h)
    for y in range(h):
        for x in range(w):
            p = fern[y][x]
            if p[3]:
                v3[y][(x + (1 if y % 2 == 0 else 0)) % w] = p
    return [v1, v2, v3]


# ---------------------------------------------------------------- слот 9: tall_grass_wild (tall_grass_bottom.png)
def tall_grass_wild(tgb):
    w = len(tgb[0])
    h = len(tgb)

    # А: вытягивание травинок вверх дублированием верхних пикселей
    v1 = clone(tgb)
    for x in range(w):
        for (y0, y1) in opaque_runs_x_col(tgb, x):
            if y0 > 0:
                v1[y0 - 1][x] = tgb[y0][x]
            if y0 > 1 and x % 4 == 1:
                v1[y0 - 2][x] = tgb[y0][x]

    # Б: наклон вправо по ярусам
    v2 = canvas(w, h)
    for y in range(h):
        dx = (h - 1 - y) // 4
        for x in range(w):
            p = tgb[y][x]
            if p[3] and x + dx < w:
                v2[y][x + dx] = p

    # В: реже (убираем каждую 4-ю колонку) и длиннее (+2 px вверх)
    v3 = canvas(w, h)
    for x in range(w):
        if x % 4 == 2:
            continue
        for (y0, y1) in opaque_runs_x_col(tgb, x):
            for y in range(y0, y1 + 1):
                v3[y][x] = tgb[y][x]
            if y0 > 1:
                v3[y0 - 1][x] = tgb[y0][x]
                v3[y0 - 2][x] = tgb[y0][x]
    return [v1, v2, v3]


# ---------------------------------------------------------------- слоты 10-11: люпины 16x32
def lupine_compose(allium, lilac, mode):
    out = canvas(16, 32)
    if mode == 0:  # как есть
        paste(out, allium, 0, 0)
        paste(out, lilac, 0, 16)
    elif mode == 1:  # голова сдвинута на 1 px, нижняя половина отзеркалена
        a2 = clone(allium)
        for y in range(2, 8):
            a2[y] = roll_row(allium[y], 1)
        paste(out, a2, 0, 0)
        paste(out, mirror_x(lilac), 0, 16)
    else:  # вставка строки-двойника стебля, соцветие чуть выше
        for y in range(15):  # allium строки 1..15 -> 0..14
            out[y] = allium[y + 1][:]
        out[15] = lilac[0][:]  # дублированная строка-стебель
        paste(out, lilac, 0, 16)
    return out


def hue_shift_pink(px, shift=-40.0 / 360.0):
    out = clone(px)
    for y, row in enumerate(out):
        for x, (r, g, b, a) in enumerate(row):
            if not a:
                continue
            hh, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            deg = hh * 360
            if s > 0.12 and 260 <= deg <= 345:
                nr, ng, nb = colorsys.hsv_to_rgb((hh + shift) % 1.0, s, v)
                row[x] = (round(nr * 255), round(ng * 255), round(nb * 255), a)
    return out


# ---------------------------------------------------------------- слоты 12-13: цветочные ковры
def carpet_pink_variants(src):
    v1 = roll_x(src, 4)

    # ротация quadrants 4x4: плитки 4x4 ротируются и переставляются по кругу
    v2 = canvas(16, 16)
    for sy in range(4):
        for sx in range(4):
            t = block_get(src, sx * 4, sy * 4, 4)
            block_put(v2, sy * 4, (3 - sx) * 4, rot90_cw(t))

    # аффин: каждый «цветок» сдвигаем к диагонали x=y
    v3 = canvas(16, 16)
    for comp in clusters4(src):
        cx = sum(p[0] for p in comp) / len(comp)
        cy = sum(p[1] for p in comp) / len(comp)
        d = max(-3, min(3, round((cy - cx) / 2)))
        for (x, y) in comp:
            nx, ny = x + d, y - d
            if 0 <= nx < 16 and 0 <= ny < 16:
                v3[ny][nx] = src[y][x]
    return [v1, v2, v3]


def pink_to_white(petals, daisy):
    whites = []
    for row in daisy:
        for (r, g, b, a) in row:
            if a:
                _, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
                if s < 0.2 and v > 0.55 and (r, g, b) not in whites:
                    whites.append((r, g, b))
    out = clone(petals)
    for y, row in enumerate(out):
        for x, (r, g, b, a) in enumerate(row):
            if a and r > g + 40:  # розовый лепесток
                l = lum((r, g, b))
                best = min(whites, key=lambda c: (abs(lum(c) - l), lum(c)))
                row[x] = (best[0], best[1], best[2], a)
    return out


# ---------------------------------------------------------------- слот 14: wheat_sheaf
def wheat_sheaf(wheat, oaklog):
    w = len(wheat[0])
    h = len(wheat)

    # А: коллаж — левая половина + её зеркало в правой
    v1 = canvas(w, h)
    for y in range(h):
        for x in range(w // 2):
            p = wheat[y][x]
            v1[y][x] = p
            v1[y][w - 1 - x] = p

    # Б: три группы колонок со ступенчатым вертикальным сдвигом (staircase)
    off = [2, 0, -2]
    v2 = canvas(w, h)
    for x in range(w):
        g = 0 if x <= 5 else (1 if x <= 10 else 2)
        n = off[g]
        for y in range(h):
            v2[y][x] = wheat[(y - n) % h][x]

    # В: колосья сверху слегка сходятся к центру + полоса перевязи на строке 9
    v3 = clone(wheat)
    for y in range(4):
        row = [(0, 0, 0, 0)] * w
        occupied = set()
        # от центра наружу, чтобы ближние к центру заняли места первыми
        for x in sorted((x for x in range(w) if wheat[y][x][3]),
                        key=lambda a: abs(a - 7.5)):
            nx = (x + 1) if x < 8 else (x - 1)
            if 0 <= nx < w and nx not in occupied:
                row[nx] = wheat[y][x]
                occupied.add(nx)
            elif x not in occupied:
                row[x] = wheat[y][x]
                occupied.add(x)
        v3[y] = row
    darks = sorted({p[:3] for row in oaklog for p in row if p[3]}, key=lum)[:2]
    for x in range(w):
        if v3[9][x][3]:
            v3[9][x] = darks[x % 2] + (255,)
    return [v1, v2, v3]


# ---------------------------------------------------------------- слот 15: log_side
def log_side(oaklog):
    w = len(oaklog[0])
    h = len(oaklog)
    v1 = roll_x(oaklog, 6)
    v2 = canvas(w, h)
    for x in range(w):
        for y in range(h):
            v2[y][x] = oaklog[(y - 2) % h][x] if x % 2 else oaklog[y][x]
    v3 = rot180(oaklog)
    return [v1, v2, v3]


# ---------------------------------------------------------------- слоты 16-17: log_top / log_leafy_top
def log_top(logrot, moss_px, rnd):
    # А: угловое пятно мха (правый нижний угол, «обкусанный» квадрат)
    v1 = clone(logrot)
    patch = [(12, 12), (13, 12), (14, 12), (15, 12), (12, 13), (13, 13), (14, 13),
             (12, 14), (13, 14), (12, 15), (15, 13)]
    for i, (x, y) in enumerate(patch):
        v1[y][x] = moss_px[(i * 3) % len(moss_px)]

    # Б: центральная полоска мха
    v2 = clone(logrot)
    for x in range(2, 14):
        if x not in (5, 11):
            v2[7][x] = moss_px[x % len(moss_px)]
        if x % 3:
            v2[8][x] = moss_px[(x * 2) % len(moss_px)]

    # В: россыпь точек (детерминированный seed)
    v3 = clone(logrot)
    cells = rnd.sample([(x, y) for x in range(16) for y in range(16)], 16)
    for i, (x, y) in enumerate(sorted(cells)):
        v3[y][x] = moss_px[i % len(moss_px)]
    return [v1, v2, v3]


def log_leafy_top(base, leaf_px):
    leaf = leaf_px

    def blob(dst, ox, oy, wide=False, dot=None):
        pat = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2)]
        if wide:
            pat += [(3, 0), (4, 0), (3, 1), (4, 1), (3, 2), (2, 2), (1, 3), (3, 3)]
        for i, (dx, dy) in enumerate(pat):
            x, y = ox + dx, oy + dy
            if x < 16 and y < 16:
                dst[y][x] = leaf[i % len(leaf)]
        if dot:
            dst[dot[1]][dot[0]] = leaf[3 % len(leaf)]
        return dst

    vs = []
    for i in range(3):
        out = clone(base[i])
        if i == 0:
            blob(out, 2, 3)
        elif i == 1:
            blob(out, 11, 3, dot=(8, 7))
        else:
            blob(out, 5, 2, wide=True)
        vs.append(out)
    return vs


# ---------------------------------------------------------------- слот 18: log_end
def log_end(oak_top):
    v1 = clone(oak_top)

    q = {"tl": block_get(oak_top, 0, 0, 8), "tr": block_get(oak_top, 8, 0, 8),
         "bl": block_get(oak_top, 0, 8, 8), "br": block_get(oak_top, 8, 8, 8)}
    v2 = canvas(16, 16)
    block_put(v2, 0, 0, q["bl"])
    block_put(v2, 8, 0, q["tl"])
    block_put(v2, 0, 8, q["br"])
    block_put(v2, 8, 8, q["tr"])

    # затемнение внешнего кольца: каждый пиксель -> самый близкий по яркости
    # БОЛЕЕ ТЁМНЫЙ существующий пиксель палитры (домножение на тёмный пиксель)
    pal = sorted({p[:3] for row in oak_top for p in row if p[3]}, key=lum)
    dark = pal[0]
    v3 = clone(oak_top)
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15):
                r, g, b, a = v3[y][x]
                tr, tg, tb = r * dark[0] // 255, g * dark[1] // 255, b * dark[2] // 255
                tgt = lum((tr, tg, tb))
                cand = [c for c in pal if lum(c) <= lum((r, g, b))]
                best = min(cand, key=lambda c: (abs(lum(c) - tgt), abs(c[0] - tr) + abs(c[1] - tg) + abs(c[2] - tb)))
                v3[y][x] = (best[0], best[1], best[2], a)
    return [v1, v2, v3]


# ---------------------------------------------------------------- слот 19: apple_leaves
def apple_leaves(leaves_tinted, apple):
    reds = [p[:3] for row in apple for p in row if p[3] and p[0] > 120 and p[1] < 90]
    main = max({c for c in reds}, key=lambda c: sum(1 for r in reds if r == c))
    light = max(reds, key=lum)
    dark = min(reds, key=lum)

    layouts = (
        [(3, 3), (7, 7), (11, 11)],              # А: диагональ
        [(2, 2), (11, 2), (2, 11), (11, 11)],    # Б: углы
        [(7, 6), (2, 9), (12, 9)],               # В: центр + крылья
    )

    def anchor_ok(src, ax, ay):
        return src[ay][ax][3] or src[ay][ax + 1][3] or src[ay + 1][ax][3] or src[ay + 1][ax + 1][3]

    vs = []
    for lay in layouts:
        out = clone(leaves_tinted)
        for (ax, ay) in lay:
            for dy in range(0, 3):
                for dx in range(-2, 3):
                    cx, cy = ax + dx, ay + dy
                    if 0 <= cx < 15 and 0 <= cy < 15 and anchor_ok(leaves_tinted, cx, cy):
                        ax, ay = cx, cy
                        dy = 99
                        break
            out[ay][ax] = light + (255,)
            out[ay][ax + 1] = main + (255,)
            out[ay + 1][ax] = main + (255,)
            out[ay + 1][ax + 1] = dark + (255,)
        vs.append(out)
    return vs


# ---------------------------------------------------------------- слот 20: roots
def roots(hanging_roots):
    base = flip_v(hanging_roots)
    return [base, roll_x(base, 1), mirror_x(base)]


# ---------------------------------------------------------------- сборка
def main():
    gtop = ref("grass_block_top.png")
    gover = ref("grass_block_side_overlay.png")
    grass = ref("grass.png")
    fern = ref("fern.png")
    tgb = ref("tall_grass_bottom.png")
    allium = ref("allium.png")
    lilac = ref("lilac_bottom.png")
    petals = ref("pink_petals.png")
    daisy = ref("oxeye_daisy.png")
    wheat = ref("wheat_stage7.png")
    oaklog = ref("oak_log.png")
    oaktop = ref("oak_log_top.png")
    oakleaves = ref("oak_leaves.png")
    moss = ref("moss_block.png")
    apples = ref(os.path.join("item", "apple.png"))
    hroots = ref("hanging_roots.png")

    def cols(px):
        return sorted({p[:3] for row in px for p in row if p[3]})

    moss_px = sorted({(p[0], p[1], p[2], 255) for row in moss for p in row}, key=lum)
    FOLIAGE = (0x77, 0xAB, 0x2F)
    leaves_tinted = [[(p[0] * FOLIAGE[0] // 255, p[1] * FOLIAGE[1] // 255, p[2] * FOLIAGE[2] // 255, p[3]) if p[3] else p
                      for p in row] for row in oakleaves]
    leaf_px = sorted({(p[0], p[1], p[2], 255) for row in leaves_tinted for p in row if p[3]}, key=lum)

    rnd = random.Random(SEED)

    logrot = rot90_cw(oaklog)
    lt = log_top(logrot, moss_px, rnd)

    lup_pink = [lupine_compose(allium, lilac, m) for m in range(3)]
    pet_white = pink_to_white(petals, daisy)

    slots = []
    slots += [(f"grass_top_{k}", v, [set(cols(gtop))]) for k, v in
              zip("ABC", (grass_top_A(gtop), grass_top_B(gtop), grass_top_C(gtop)))]
    slots += [(f"grass_overlay_{k}", v, [set(cols(gover))]) for k, v in
              zip("ABC", (grass_overlay_A(gover), grass_overlay_B(gover), grass_overlay_C(gover)))]
    slots.append(("tall_grass_lush", tall_grass_lush(grass), [set(cols(grass))]))
    slots.append(("tall_grass_bushy", tall_grass_bushy(fern, grass),
                  [set(cols(fern)) | set(cols(grass))]))
    slots.append(("tall_grass_wild", tall_grass_wild(tgb), [set(cols(tgb))]))
    slots.append(("lupine_pink", lup_pink, [set(cols(allium)) | set(cols(lilac))]))
    slots.append(("lupine_violet", [hue_shift_pink(px) for px in lup_pink], None))  # hue-shift: палитра своя
    slots.append(("carpet_pink", carpet_pink_variants(petals), [set(cols(petals))]))
    slots.append(("carpet_white", carpet_pink_variants(pet_white), [set(cols(pet_white))]))
    slots.append(("wheat_sheaf", wheat_sheaf(wheat, oaklog),
                  [set(cols(wheat)) | set(cols(oaklog))]))
    slots.append(("log_side", log_side(oaklog), [set(cols(oaklog))]))
    slots.append(("log_top", lt, [set(cols(logrot)) | set(cols(moss))]))
    slots.append(("log_leafy_top", log_leafy_top(lt, leaf_px),
                  [set(cols(logrot)) | set(cols(moss)) | set(cols(leaves_tinted))]))
    slots.append(("log_end", log_end(oaktop), [set(cols(oaktop))]))
    slots.append(("apple_leaves", apple_leaves(leaves_tinted, apples),
                  [set(cols(leaves_tinted)) | set(cols(apples))]))
    slots.append(("roots", roots(hroots), [set(cols(hroots))]))

    expected_size = {"lupine_pink": (16, 32), "lupine_violet": (16, 32)}
    os.makedirs(OUT, exist_ok=True)

    report = []
    total = 0
    for name, variants, allowed in slots:
        assert len(variants) == 3, name
        assert variants[0] != variants[1] != variants[2] and variants[0] != variants[2], f"variants collide: {name}"
        lines = []
        for vi, px in enumerate(variants, 1):
            fn = f"{name}_v{vi}.png"
            path = os.path.join(OUT, fn)
            h = len(px)
            w = len(px[0])
            write_png(path, w, h, px)
            # ---- валидация после записи
            rw, rh, rpx = read_png(path)
            assert (rw, rh) == (w, h) == expected_size.get(name, (16, 16)), (fn, rw, rh)
            pal = set()
            for row in rpx:
                for p in row:
                    if p[3] == 0:
                        assert p[:3] == (0, 0, 0), (fn, p)
                    else:
                        assert p[3] == 255, (fn, p)
                        pal.add(p[:3])
            if allowed is not None:
                extra = pal - allowed[0]
                assert not extra, (fn, "NEW COLORS:", extra)
            total += 1
            lines.append((fn, f"{rw}x{rh}", len(pal), os.path.getsize(path)))
        report.append((name, lines))

    print(f"TOTAL FILES: {total}")
    for name, lines in report:
        for fn, size, npal, nbyte in lines:
            print(f"  {fn:28s} {size:6s} pal={npal:3d} {nbyte}B")
    print("VALIDATION OK")


if __name__ == "__main__":
    main()
