#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Художник А — 20 слотов x 3 варианта = 60 спрайтов для betterbiomes.

Территория: только tools/artists_a/ (этот скрипт + out/).
Стиль: максимально ванильный. Все пиксели — либо точные пиксели ванильных
референсов tools/vanilla_ref/*.png, либо их целочисленное умножение
(r*c//255, как попиксельный тинт ванильного рендера) на био-цвета
(FOLIAGE = 0x77AB2F). Никаких новых цветов.
Чистый Python без PIL: read_png/write_png скопированы из tools/gen_textures_v3.py.

Варианты различаются РАСПОЛОЖЕНИЕМ пикселей (перестановки, сдвиги, кластеры),
а не цветами. Травы остаются серыми (как ваниль, красятся биомом).
Прозрачный пиксель: alpha=0 и RGB обнулён. Детерминированные seed'ы.

Валидация после записи каждого файла: перечитать, проверить размер, что
палитра попиксельно ⊆ разрешённого набора (для слотов с умножением — база
пересчитывается), что прозрачные обнулены; для слотов-перестановок — что
набор тонов совпадает с базой; различимость вариантов в слоте.
"""
import os
import sys
import zlib
import struct
import random
import colorsys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # tools/
REF = os.path.join(BASE, "vanilla_ref")
OUT = os.path.join(os.path.abspath(os.path.dirname(__file__)), "out")

FOLIAGE = (0x77, 0xAB, 0x2F)


# ---------------------------------------------------------------- png io
# (скопиано из tools/gen_textures_v3.py)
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
def norm_px(p):
    """Прозрачный пиксель: alpha=0 и RGB обнулён (жёсткое правило)."""
    return (0, 0, 0, 0) if p[3] == 0 else p


def norm_img(px):
    return [[norm_px(p) for p in row] for row in px]


def clone(px):
    return [row[:] for row in px]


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


def flip_h(px):
    return [row[::-1] for row in px]


def flip_v(px):
    return [row[:] for row in reversed(px)]


def rotate90(px):
    h = len(px)
    w = len(px[0])
    out = canvas(w, h)
    for y in range(h):
        for x in range(w):
            out[x][h - 1 - y] = px[y][x]
    return out


def mult_img(px, color):
    out = clone(px)
    for y, row in enumerate(out):
        for x, (r, g, b, a) in enumerate(row):
            if a:
                row[x] = (r * color[0] // 255, g * color[1] // 255, b * color[2] // 255, a)
    return out


def lum(c):
    return (c[0] + c[1] + c[2]) / 3.0


def op_set(px):
    return {p for row in px for p in row if p[3] > 0}


def opaque_pixels(px):
    return [p for row in px for p in row if p[3] > 0]


def jit_matrix(w, h, seed, scale=1.0):
    rnd = random.Random(seed)
    return [[rnd.random() * scale for _ in range(w)] for __ in range(h)]


def row_shear(px, off_fn):
    """Циклический сдвиг каждой строки: перестановка пикселей, мультимножество тонов сохраняется."""
    h = len(px)
    w = len(px[0])
    out = canvas(w, h)
    for y in range(h):
        k = off_fn(y) % w
        for x in range(w):
            out[y][x] = px[y][(x - k) % w]
    return out


def col_cyclic_shift(px, off_fn):
    """Циклический сдвиг содержимого колонок (тоже перестановка)."""
    h = len(px)
    w = len(px[0])
    out = canvas(w, h)
    for x in range(w):
        s = off_fn(x) % h
        for y in range(h):
            out[y][x] = px[(y - s) % h][x]
    return out


def perm_columns(px, perm):
    h = len(px)
    w = len(px[0])
    out = canvas(w, h)
    for j, src in enumerate(perm):
        for y in range(h):
            out[y][j] = px[y][src]
    return out


def pair_rearrange(base, field):
    """Перестановка ВСЕХ пикселей базы по полю field(x,y): клетка с наименьшим
    field получает самый тёмный пиксель базы и т.д. Набор/мультимножество тонов
    совпадает с базой по построению; рисунок задаётся полем."""
    h = len(base)
    w = len(base[0])
    cells = [(field(x, y), x, y) for y in range(h) for x in range(w)]
    cells.sort(key=lambda t: (round(t[0], 9), t[2], t[1]))
    pix = sorted([base[y][x] for y in range(h) for x in range(w) if base[y][x][3]],
                 key=lambda c: (lum(c), c[0], c[1], c[2]))
    assert len(cells) == len(pix), (len(cells), len(pix))
    out = canvas(w, h)
    for k, (_f, x, y) in enumerate(cells):
        out[y][x] = pix[k]
    return out


def blob_field(w, h, seed, n):
    """Поле «пятен»: клетка получает уровень ближайшего сида (тор-расстояние)."""
    rnd = random.Random(seed)
    seeds = [(rnd.randrange(w), rnd.randrange(h), rnd.random()) for _ in range(n)]

    def nearest(x, y):
        best = None
        bd = 10 ** 9
        for sx, sy, lv in seeds:
            dx = min(abs(x - sx), w - abs(x - sx))
            dy = min(abs(y - sy), h - abs(y - sy))
            d = dx * dx + dy * dy
            if d < bd:
                bd = d
                best = lv
        return best
    return nearest


def fit_heights(pattern, target, seed, lo, hi):
    """Скорректировать высоты бахромы так, чтобы сумма точно равнялась target."""
    hs = list(pattern)
    rnd = random.Random(seed)
    guard = 0
    while sum(hs) < target:
        guard += 1
        assert guard < 10000
        cand = [i for i, v in enumerate(hs) if v < hi]
        hs[rnd.choice(cand)] += 1
    while sum(hs) > target:
        cand = [i for i, v in enumerate(hs) if v > max(lo, 1)]
        i = max(cand, key=lambda j: (hs[j], -j))
        hs[i] -= 1
    return hs


def components_of(px):
    """Связные компоненты (4-связность) непрозрачных пикселей."""
    h = len(px)
    w = len(px[0])
    seen = [[False] * w for _ in range(h)]
    comps = []
    for y in range(h):
        for x in range(w):
            if px[y][x][3] and not seen[y][x]:
                stack = [(x, y)]
                cells = []
                seen[y][x] = True
                while stack:
                    cx, cy = stack.pop()
                    cells.append((cx, cy))
                    for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                        if 0 <= nx < w and 0 <= ny < h and px[ny][nx][3] and not seen[ny][nx]:
                            seen[ny][nx] = True
                            stack.append((nx, ny))
                comps.append(sorted(cells))
    return comps


def move_components(px, kind, seed):
    """Перестановка «цветков»-компонент без наложений.
    kind 1 — как есть; 2 — мелкие случайные сдвиги; 3 — раздвиг от центра."""
    h = len(px)
    w = len(px[0])
    comps = components_of(px)
    out = canvas(w, h)
    if kind == 1:
        for comp in comps:
            for x, y in comp:
                out[y][x] = px[y][x]
        return out
    rnd = random.Random(seed)
    tot = sum(len(c) for c in comps)
    gx = sum(x for c in comps for x, _ in c) / max(1, tot)
    gy = sum(y for c in comps for _, y in c) / max(1, tot)
    occ = set()
    reserved = set()
    for comp in comps:
        reserved.update(comp)
    for comp in sorted(comps, key=lambda c: -len(c)):
        mine = set(comp)
        others = reserved - mine            # клетки, зарезервированные под чужие оригиналы
        cx = sum(x for x, _ in comp) / len(comp)
        cy = sum(y for _, y in comp) / len(comp)
        if kind == 2:
            cands = [(rnd.randint(-2, 2), rnd.randint(-2, 2)) for _ in range(16)]
        else:
            sx = 0 if abs(cx - gx) < 1.5 else (1 if cx > gx else -1)
            sy = 0 if abs(cy - gy) < 1.5 else (1 if cy > gy else -1)
            m = rnd.choice((1, 2))
            cands = [(sx * m, sy * m), (sx, sy), (sx * 2, 0), (0, sy * 2),
                     (rnd.randint(-1, 1), 0), (0, rnd.randint(-1, 1)),
                     (rnd.randint(-2, 2), rnd.randint(-2, 2))]
        cands.append((0, 0))
        chosen = [(x, y, x, y) for x, y in comp]   # (dst, src)
        for ox, oy in cands:
            if ox == 0 and oy == 0:
                continue
            moved = {(x + ox, y + oy) for x, y in comp}
            # весь компонент целиком в кадре и не наступает на чужое размещённое/зарезервированное
            if all(0 <= x < w and 0 <= y < h for x, y in moved) and not (moved & (occ | others)):
                chosen = [(x + ox, y + oy, x, y) for x, y in comp]
                break
        for x, y, sx, sy in chosen:
            out[y][x] = px[sy][sx]                 # цвет берём ИЗ ИСХОДНОЙ позиции
        occ |= {(x, y) for x, y, _s, _t in chosen}
        reserved -= mine
    return out


def violet_px(c):
    """Детерминированный hue-shift -40° только розово-пурпурных пикселей
    (hue 260..345, s>0.12). Стебель/листья не трогает."""
    r, g, b, a = c
    if a == 0:
        return c
    hh, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    deg = hh * 360.0
    if s > 0.12 and 260.0 <= deg <= 345.0:
        nr, ng, nb = colorsys.hsv_to_rgb((hh - 40.0 / 360.0) % 1.0, s, v)
        return (round(nr * 255), round(ng * 255), round(nb * 255), a)
    return c


def recolor(px, fn):
    return [[fn(p) for p in row] for row in px]


def stamp_blob(px, cx, cy, shape, colors, rnd):
    for dx, dy in shape:
        x, y = cx + dx, cy + dy
        if 0 <= x < len(px[0]) and 0 <= y < len(px):
            px[y][x] = rnd.choice(colors)


# ---------------------------------------------------------------- контекст
HARD_TONE_SLOTS = ("grass_top_", "grass_overlay_", "tall_grass_lush_",
                   "tall_grass_wild_", "log_end_", "carpet_pink_")


class Art:
    def __init__(self):
        self.files = []   # (name, w, h, ncolors, allowed_n, tone_eq, px2)
        self.errors = []

    def ref(self, name):
        path = os.path.join(REF, name)
        w, h, px = read_png(path)
        assert (w, h) == (16, 16), (name, w, h)
        return norm_img(px)

    def emit(self, name, px, allowed, expect_w, expect_h, tone_base=None, tone_superset=False):
        """Записать, затем валидировать перечитыванием."""
        px = [[norm_px(p) for p in row] for row in px]
        os.makedirs(OUT, exist_ok=True)
        path = os.path.join(OUT, name + ".png")
        write_png(path, expect_w, expect_h, px)
        w2, h2, px2 = read_png(path)
        if (w2, h2) != (expect_w, expect_h):
            self.errors.append("%s: размер %dx%d != %dx%d" % (name, w2, h2, expect_w, expect_h))
        bad = []
        transp_bad = 0
        used = set()
        for row in px2:
            for p in row:
                if p[3] == 0:
                    if p != (0, 0, 0, 0):
                        transp_bad += 1
                else:
                    used.add(p)
                    if p not in allowed:
                        bad.append(p)
        if bad:
            uniq = sorted(set(bad))
            self.errors.append("%s: %d пикселей вне палитры: %s" % (name, len(bad), uniq[:4]))
        if transp_bad:
            self.errors.append("%s: %d прозрачных пикселей с ненулевым RGB" % (name, transp_bad))
        tone_eq = None
        if tone_base is not None:
            bt = op_set(tone_base)
            tone_eq = bt.issubset(used) if tone_superset else (used == bt)
            if name.startswith(HARD_TONE_SLOTS) and not tone_eq:
                self.errors.append("%s: набор тонов не совпадает с базой" % name)
        self.files.append((name, w2, h2, len(used), len(allowed), tone_eq, px2))

    def slot(self, name, allowed, gen, expect_w=16, expect_h=16, tone_base=None, tone_superset=False):
        for vi in (1, 2, 3):
            self.emit("%s_v%d" % (name, vi), gen(vi), allowed, expect_w, expect_h, tone_base, tone_superset)


def diff_px(a, b):
    return sum(1 for ra, rb in zip(a, b) for p, q in zip(ra, rb) if p != q)


# ---------------------------------------------------------------- main
def main():
    art = Art()
    gtop = art.ref("grass_block_top.png")
    gover = art.ref("grass_block_side_overlay.png")
    grass = art.ref("grass.png")
    fern = art.ref("fern.png")
    tgb = art.ref("tall_grass_bottom.png")
    allium = art.ref("allium.png")
    lilac = art.ref("lilac_bottom.png")
    petals = art.ref("pink_petals.png")
    daisy = art.ref("oxeye_daisy.png")
    wheat = art.ref("wheat_stage7.png")
    oaklog = art.ref("oak_log.png")
    oaklog_top = art.ref("oak_log_top.png")
    leaves = art.ref("oak_leaves.png")
    moss = art.ref("moss_block.png")
    apple = art.ref("apple.png")
    hroots = art.ref("hanging_roots.png")

    # ---- 1-3 grass_top_A/B/C: серая база grass_block_top; А=пятна, Б=штрихи, В=точки+сдвиг.
    def grass_top(kind, vi):
        if kind == "A":  # пятнистая: кластеры ~2-4 px (разное число «масен» и зерно)
            n = (12, 16, 21)[vi - 1]
            nb = blob_field(16, 16, 1000 + vi, n)
            jm = jit_matrix(16, 16, 1100 + vi, 0.05)
            return pair_rearrange(gtop, lambda x, y: nb(x, y) + jm[y][x])
        if kind == "B":  # диагональные штрихи (разные период/уклон)
            per, slope = ((8, 2), (7, 1), (9, 3))[vi - 1]
            jm = jit_matrix(16, 16, 1200 + vi, 0.28)
            return pair_rearrange(gtop, lambda x, y: ((x + slope * y + (x * 5) % 3) % per) / float(per) + jm[y][x])
        # В: одиночные точки + сдвиг тайлинга
        shx, shy = ((5, 7), (3, 11), (9, 2))[vi - 1]
        jm = jit_matrix(16, 16, 1300 + vi, 0.04)
        rnd = random.Random(1400 + vi)
        spikes = {}
        for _ in range((20, 26, 16)[vi - 1]):
            spikes[(rnd.randrange(16), rnd.randrange(16))] = rnd.choice((2.0, -2.0))

        def f(x, y):
            v = lum(gtop[(y + shy) % 16][(x + shx) % 16]) / 255.0 + jm[y][x]
            return v + spikes.get((x, y), 0.0)
        return pair_rearrange(gtop, f)

    art.slot("grass_top_A", op_set(gtop), lambda vi: grass_top("A", vi), tone_base=gtop)
    art.slot("grass_top_B", op_set(gtop), lambda vi: grass_top("B", vi), tone_base=gtop)
    art.slot("grass_top_C", op_set(gtop), lambda vi: grass_top("C", vi), tone_base=gtop)

    # ---- 4-6 grass_overlay_A/B/C: А=частые мелкие зубцы, Б=крупные сосульки, В=неровная линия с пропусками.
    N_OPAQUE_GOV = len(opaque_pixels(gover))
    TEETH = ([3, 2] * 8, [4, 2] * 8, [2, 3, 3] * 5 + [2])
    ICICLE = ([4, 2, 3, 5] * 4, [5, 3, 2, 4, 4] * 3 + [2], [4, 4, 2, 3, 5] * 3 + [3])
    IRREG = ([4, 1, 0, 3, 5, 4, 2, 0, 1, 3, 4, 0, 2, 5, 3, 1],
             [0, 3, 4, 1, 5, 0, 2, 3, 4, 1, 0, 3, 5, 2, 1, 4],
             [3, 0, 2, 4, 1, 3, 0, 5, 2, 1, 4, 0, 3, 1, 5, 2])

    def overlay(heights, seed):
        tones = sorted(opaque_pixels(gover), key=lambda c: (lum(c), c[0], c[1], c[2]))
        assert len(heights) == 16 and sum(heights) == len(tones), (len(heights), sum(heights), len(tones))
        jm = jit_matrix(16, 16, seed, 0.55)
        cells = []
        for x, hh in enumerate(heights):
            for y in range(hh):
                cells.append((y * 0.6 + ((x * 7) % 5) / 5.0 + jm[y][x], x, y))
        cells.sort(key=lambda t: (round(t[0], 9), t[2], t[1]))
        out = canvas(16, 16)
        for k, (_f, x, y) in enumerate(cells):
            out[y][x] = tones[k]
        return out

    def overlay_slot(kind, vi):
        pats = {"A": TEETH, "B": ICICLE, "C": IRREG}[kind]
        lo = 0 if kind == "C" else (2 if kind == "A" else 1)
        hs = fit_heights(pats[vi - 1], N_OPAQUE_GOV, 1500 + {"A": 0, "B": 10, "C": 20}[kind] + vi, lo, 6)
        return overlay(hs, 1600 + vi)

    art.slot("grass_overlay_A", op_set(gover), lambda vi: overlay_slot("A", vi), tone_base=gover)
    art.slot("grass_overlay_B", op_set(gover), lambda vi: overlay_slot("B", vi), tone_base=gover)
    art.slot("grass_overlay_C", op_set(gover), lambda vi: overlay_slot("C", vi), tone_base=gover)

    # ---- 7 tall_grass_lush: база grass.png, перестановки (плотность/наклон).
    def lush(vi):
        if vi == 1:
            return row_shear(grass, lambda y: y // 5)
        if vi == 2:
            return row_shear(grass, lambda y: -(15 - y) // 6)
        return flip_h(row_shear(grass, lambda y: 1 + y // 8))
    art.slot("tall_grass_lush", op_set(grass), lush, tone_base=grass)

    # ---- 8 tall_grass_bushy: композиция пикселей fern (серая).
    twig = [[fern[y][x] for x in range(2, 6)] for y in range(4, 16)]  # «копеечная ветка»

    def bushy(vi):
        if vi == 1:
            return clone(fern)
        if vi == 2:  # сжатие по горизонтали + вторая ветка слева
            out = canvas(16, 16)
            for y in range(16):
                for x in range(2, 14):
                    src = min(15, 2 + (x - 2) * 12 // 11)
                    out[y][x] = fern[y][src]
            paste(out, flip_h(twig), 0, 3)
            return out
        out = flip_h(fern)  # зеркало + ветка справа + сдвиги отдельных колонок
        paste(out, twig, 12, 4)
        return col_cyclic_shift(out, lambda x: 0 if x % 4 == 3 else (1 if x % 4 < 2 else -1))
    art.slot("tall_grass_bushy", op_set(fern), bushy, tone_base=fern, tone_superset=True)

    # ---- 9 tall_grass_wild: база tall_grass_bottom, наклон + сдвиг травинок на 1-2 px.
    def wild(vi):
        if vi == 1:
            return clone(tgb)
        if vi == 2:
            return row_shear(tgb, lambda y: 2 if y < 6 else (1 if y < 11 else 0))
        moved = {3: 1, 8: -1, 12: 2, 5: -2}
        return col_cyclic_shift(tgb, lambda x: moved.get(x, 0))
    art.slot("tall_grass_wild", op_set(tgb), wild, tone_base=tgb)

    # ---- 10 lupine_pink (16x32): allium сверху + lilac_bottom снизу;
    # сдвиг соцветия 0/±1, длина стебля-стыка 0/1/2, зеркалка головы.
    P_ALLIUM_LILAC = op_set(allium) | op_set(lilac)

    def lupine_pink(vi):
        dx, dup, mirror = ((0, 0, False), (1, 1, True), (-1, 2, False))[vi - 1]
        top = flip_h(allium) if mirror else clone(allium)
        top_ext = top + [top[15][:] for _ in range(dup)]
        c = canvas(16, 32)
        paste(c, top_ext, dx, 0)
        paste(c, lilac, 0, 16)
        return c
    art.slot("lupine_pink", P_ALLIUM_LILAC, lupine_pink, expect_w=16, expect_h=32)

    # ---- 11 lupine_violet: hue-shift -40° розово-пурпурных пикселей (стебель не трогать).
    P_VIOLET = {violet_px(c) for c in P_ALLIUM_LILAC}
    art.slot("lupine_violet", P_VIOLET, lambda vi: recolor(lupine_pink(vi), violet_px),
             expect_w=16, expect_h=32)

    # ---- 12 carpet_pink: pink_petals, варианты расположения «цветков» и разреженность.
    def carpet_pink(vi):
        return move_components(petals, vi, 1200 + vi)
    art.slot("carpet_pink", op_set(petals), carpet_pink, tone_base=petals)

    # ---- 13 carpet_white: тона pink_petals -> белые/серые тона oxeye_daisy по яркости
    # (маппинг по рангу), жёлтые точки из серединки; варианты — расположение.
    tones_p = sorted(op_set(petals), key=lum)
    whites = sorted([c for c in op_set(daisy) if max(c[:3]) - min(c[:3]) <= 40], key=lum)
    yellows = [c for c in op_set(daisy) if c[0] > 200 and 150 < c[1] < 240 and c[2] < 120]
    assert whites and yellows
    wmap = {c[:3]: whites[min(len(whites) - 1, i * len(whites) // len(tones_p))]
            for i, c in enumerate(tones_p)}

    def whiten(px, seed, n_yellow):
        out = canvas(16, 16)
        for y, row in enumerate(px):
            for x, p in enumerate(row):
                if p[3] == 0:
                    continue
                if p[:3] in wmap:
                    out[y][x] = wmap[p[:3]]
                else:
                    out[y][x] = p
        rnd = random.Random(seed)
        comps = sorted(components_of(out), key=lambda c: -len(c))[:n_yellow]
        for comp in comps:
            if not comp:
                continue
            cx = sum(x for x, _ in comp) // len(comp)
            cy = sum(y for _, y in comp) // len(comp)
            out[cy][cx] = rnd.choice(yellows)
        return out
    art.slot("carpet_white", op_set(daisy), lambda vi: whiten(carpet_pink(vi), 1300 + vi, vi))

    # ---- 14 wheat_sheaf: перестановка вертикальных прядей + перевязь (тёмные дубовые строки).
    log_sorted = sorted(op_set(oaklog), key=lum)
    BAND, BAND2 = log_sorted[0], log_sorted[1]
    P_WHEAT = op_set(wheat) | op_set(oaklog)

    def sheaf(vi):
        perm, rows, alt = {
            1: ([(j ^ 1) if j < 8 else j for j in range(16)], (9, 10), False),
            2: ([15 - j for j in range(16)], (10, 11), False),
            3: ([(j + 3) % 16 for j in range(16)], (9, 10), True),
        }[vi]
        out = perm_columns(wheat, perm)
        for x in range(16):
            for y in rows:
                if out[y][x][3]:
                    out[y][x] = BAND if (not alt or x % 2 == 0) else BAND2
        return out
    art.slot("wheat_sheaf", P_WHEAT, sheaf, tone_base=wheat, tone_superset=True)

    # ---- 15 log_side: сдвиг волокон по X (0/4/8) + трещины тёмными пикселями той же текстуры.
    CRACKS = {1: [(4, 3), (5, 4), (5, 5), (4, 6), (4, 7)],
              2: [(2, 8), (2, 9), (3, 10), (3, 11), (11, 2), (12, 3), (12, 4)],
              3: [(8, 10), (8, 11), (9, 12), (9, 13), (10, 14), (13, 6)]}

    def log_side(vi):
        dx = (0, 4, 8)[vi - 1]
        out = canvas(16, 16)
        for y in range(16):
            for x in range(16):
                out[y][x] = oaklog[y][(x - dx) % 16]
        for i, (x, y) in enumerate(CRACKS[vi]):
            out[y][x] = BAND if i % 3 else BAND2
        return out
    art.slot("log_side", op_set(oaklog), log_side, tone_base=oaklog, tone_superset=True)

    # ---- 16 log_top: oak_log, повёрнутая на 90°, + моховые пятна 3-8 px.
    rot = rotate90(oaklog)
    moss_px = opaque_pixels(moss)
    P_LOGMOSS = op_set(oaklog) | op_set(moss)
    blob4 = [(0, 0), (1, 0), (0, 1), (1, 1)]
    blob5 = blob4 + [(2, 1)]
    blob6 = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)]

    def log_top(vi):
        out = clone(rot)
        rnd = random.Random(1600 + vi)
        spots = {1: [((3, 4), blob5)],
                 2: [((11, 9), blob4), ((2, 11), blob5)],
                 3: [((6, 3), blob6), ((12, 13), blob4), ((1, 2), [(0, 0), (0, 1), (1, 0)])]}[vi]
        for (cx, cy), shape in spots:
            stamp_blob(out, cx, cy, shape, moss_px, rnd)
        return out
    art.slot("log_top", P_LOGMOSS, log_top, tone_base=rot, tone_superset=True)

    # ---- 17 log_leafy_top: log_top + кластеры листвы (oak_leaves × FOLIAGE).
    leafT = mult_img(leaves, FOLIAGE)
    leaf_px = opaque_pixels(leafT)
    P_LEAFY = P_LOGMOSS | op_set(leafT)
    leafA = [(0, 0), (1, 0), (2, 0), (2, 1), (3, 1), (1, 1)]
    leafB = [(0, 0), (1, 0), (1, 1), (2, 1)]
    leafC = [(0, 0), (1, 0), (2, 0), (3, 0), (0, 1), (1, 1), (2, 1), (3, 1)]

    def leafy(vi):
        out = clone(rot)
        rnd = random.Random(1700 + vi)
        stamp_blob(out, 14 if vi % 2 else 1, 14, [(0, 0), (0, 1)], moss_px, rnd)
        clusters = {1: [((2, 2), leafA), ((10, 3), leafB)],
                    2: [((1, 4), leafB), ((6, 2), leafA), ((12, 4), [(0, 0), (1, 0), (0, 1)])],
                    3: [((3, 1), leafC), ((11, 2), leafA), ((7, 5), [(0, 0), (1, 0), (2, 0)])]}[vi]
        for (cx, cy), shape in clusters:
            stamp_blob(out, cx, cy, shape, leaf_px, rnd)
        return out
    art.slot("log_leafy_top", P_LEAFY, leafy)

    # ---- 18 log_end: oak_log_top, смещение центра колец ±1 px / лёгкий сдвиг тайла.
    def tile_shift(px, sx, sy):
        h = len(px)
        w = len(px[0])
        out = canvas(w, h)
        for y in range(h):
            for x in range(w):
                out[y][x] = px[(y - sy) % h][(x - sx) % w]
        return out

    def log_end(vi):
        sx, sy = ((0, 0), (1, 1), (-1, 0))[vi - 1]
        return tile_shift(oaklog_top, sx, sy)
    art.slot("log_end", op_set(oaklog_top), log_end, tone_base=oaklog_top)

    # ---- 19 apple_leaves: oak_leaves × FOLIAGE + кластеры 2x2 из пикселей apple.png.
    apple_main, apple_light, apple_dark = (180, 19, 30, 255), (255, 94, 105, 255), (84, 9, 14, 255)
    P_APPLE_LEAF = op_set(apple)
    assert apple_main in P_APPLE_LEAF and apple_light in P_APPLE_LEAF and apple_dark in P_APPLE_LEAF
    P_APPLE = op_set(leafT) | P_APPLE_LEAF
    APPLE2X2 = {(0, 0): apple_light, (1, 0): apple_main, (0, 1): apple_main, (1, 1): apple_dark}

    def apples(vi):
        out = clone(leafT)
        spots = {1: [(3, 3), (10, 2), (6, 9)],
                 2: [(2, 2), (9, 3), (12, 9), (4, 10)],
                 3: [(5, 1), (11, 5), (2, 8), (8, 11)]}[vi]
        for cx, cy in spots:
            for dy in range(2):
                for dx in range(2):
                    x, y = cx + dx, cy + dy
                    if out[y][x][3]:  # яблоки только внутри силуэта листвы
                        out[y][x] = APPLE2X2[(dx, dy)]
        return out
    art.slot("apple_leaves", P_APPLE, apples)

    # ---- 20 roots: hanging_roots, вертикальное зеркало; длина корешков ±1-2 px.
    roots_base = flip_v(hroots)

    def roots(vi):
        src = flip_h(roots_base) if vi == 3 else roots_base
        offs = {1: lambda x: 0, 2: lambda x: (-2, 0, 1)[x % 3], 3: lambda x: (1, -1, 0, 2)[x % 4]}[vi]
        out = canvas(16, 16)
        for x in range(16):
            s = offs(x)
            for y in range(16):
                if src[y][x][3]:
                    ny = y + s
                    if 0 <= ny < 16:
                        out[ny][x] = src[y][x]
        return out
    art.slot("roots", op_set(hroots), roots, tone_base=roots_base, tone_superset=True)

    # ---------------------------------------------------------------- отчёт
    slots = {}
    for name, w, h, nu, na, teq, px2 in art.files:
        slots.setdefault(name.rsplit("_v", 1)[0], []).append((name, px2))

    print("=" * 78)
    print("Художник А — отчёт: %d файлов в %s" % (len(art.files), OUT))
    print("=" * 78)
    for name, w, h, nu, na, teq, px2 in art.files:
        extra = ""
        if teq is not None:
            extra = "  тоны ⊆/= база: %s" % ("да" if teq else "НЕТ")
        print("%-26s %2dx%-2d  цветов %2d (разреш. %2d)%s" % (name + ".png", w, h, nu, na, extra))
    print("-" * 78)
    thin = []
    for slot in sorted(slots):
        vs = slots[slot]
        d12 = diff_px(vs[0][1], vs[1][1])
        d13 = diff_px(vs[0][1], vs[2][1])
        d23 = diff_px(vs[1][1], vs[2][1])
        ok = min(d12, d13, d23) >= 8
        if not ok:
            thin.append(slot)
        print("%-20s различия px: v1-v2=%3d v1-v3=%3d v2-v3=%3d  [%s]"
              % (slot, d12, d13, d23, "OK" if ok else "МАЛО ОТЛИЧИЙ"))
    print("-" * 78)
    if art.errors:
        print("ОШИБКИ ВАЛИДАЦИИ (%d):" % len(art.errors))
        for e in art.errors:
            print("  !", e)
        sys.exit(1)
    assert len(art.files) == 60, len(art.files)
    print("ИТОГ: 60/60 файлов OK — размер, палитра ⊆ разрешённой, alpha=0 и RGB=0 у прозрачных.")
    if thin:
        print("ВНИМАНИЕ, малые различия в слотах:", ", ".join(thin))


if __name__ == "__main__":
    main()
