#!/usr/bin/env python3
"""АГЕНТ №2 (w9_blocks): независимая валидация спрайтов из out/.

Перечитывает записанные PNG и проверяет (ТЗ §2.4/§7.1 + задание волны 9):
  1. размер 16×16;
  2. альфа бинарна (0 или 255);
  3. прозрачные пиксели имеют RGB=(0,0,0);
  4. каждый тон спрайта ⊆ допустимого набора: все тона ванильных оригиналов
     из ref/ + 4 запечённых тона oak_leaves×#77AB2F (PALETTES.md);
  5. палитра ≤ 6 тонов + 1 акцент;
  6. асимметрия (не зеркальна по X);
  7. v1 != v2;
  8. спец-проверки дизайна по каждому спрайту (зелень по краям, кромка side,
     число цветочков, камешки без сплошных полос, тонкий слой litter, куст без ягод).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen import read_png, NAMES  # noqa: E402

REF = os.path.join(HERE, "ref")
OUT = os.path.join(HERE, "out")
TINT = (119, 171, 47)  # #77AB2F — foliage plains

fails = []


def hx(c):
    return "#%02X%02X%02X" % (c[0], c[1], c[2])


def allowed_tones():
    tones = set()
    for f in sorted(os.listdir(REF)):
        if not f.endswith(".png"):
            continue
        w, h, px = read_png(os.path.join(REF, f))
        for row in px:
            for p in row:
                if p[3] > 0:
                    tones.add((p[0], p[1], p[2]))
    # запечённые oak_leaves × tint (PALETTES.md, раздел 7)
    w, h, px = read_png(os.path.join(REF, "oak_leaves.png"))
    baked = set()
    for row in px:
        for p in row:
            if p[3] > 0:
                baked.add(tuple(round(c * t / 255) for c, t in zip(p[:3], TINT)))
    return tones, baked


def load(name, ver):
    path = os.path.join(OUT, "%s_%s.png" % (name, ver))
    w, h, px = read_png(path)
    return w, h, px


def colors_of(px):
    cs = {}
    for row in px:
        for p in row:
            if p[3] > 0:
                cs[(p[0], p[1], p[2])] = cs.get((p[0], p[1], p[2]), 0) + 1
    return cs


def opaque_mask(px):
    return [[p[3] > 0 for p in row] for row in px]


def validate(name, ver, allowed, baked):
    errs = []
    w, h, px = load(name, ver)
    # 1 размер
    if (w, h) != (16, 16):
        errs.append("размер %dx%d != 16x16" % (w, h))
    # 2/3 альфа бинарна, прозрачные RGB=0
    for y, row in enumerate(px):
        for x, p in enumerate(row):
            if p[3] not in (0, 255):
                errs.append("альфа %d в (%d,%d) не бинарна" % (p[3], x, y))
            if p[3] == 0 and p[:3] != (0, 0, 0):
                errs.append("прозрачный RGB=%s в (%d,%d) != 0" % (p[:3], x, y))
    cs = colors_of(px)
    # 4 палитра ⊆ ваниль+запечённые
    for c in cs:
        if c not in allowed and c not in baked:
            errs.append("тон %s не из PALETTES.md (ваниль/запечённые)" % hx(c))
    # 5 ≤ 6 + 1 акцент
    if len(cs) > 7:
        errs.append("%d тонов > 6+1" % len(cs))
    # 6 асимметрия
    mir = [[row[15 - x] for x in range(16)] for row in px]
    if mir == px:
        errs.append("симметрична по X")
    return px, cs, errs


def special_checks(name, px1, px2):
    """Проверки дизайна по заданию (для v1; для v2 — те же правила)."""
    errs = []
    for ver, px in (("v1", px1), ("v2", px2)):
        cs = colors_of(px)
        m = opaque_mask(px)
        green = (100, 114, 51)      # #647233 moss
        stone = {(135, 135, 135), (108, 108, 108)}
        dark = (89, 61, 41)         # #593D29
        petals = {(254, 214, 57), (214, 232, 232), (247, 185, 220), (189, 106, 34)}
        if name == "trampled_dirt_top":
            # зелень только по краям: в центральном 8×8 её нет
            for y in range(4, 12):
                for x in range(4, 12):
                    if px[y][x][:3] == green and px[y][x][3] > 0:
                        errs.append("%s: зелёный в центре (%d,%d)" % (ver, x, y))
            gpx = sum(n for c, n in cs.items() if c == green)
            if not (4 <= gpx <= 12):
                errs.append("%s: зелени %d px (ждем 2-3 группы по 2-4)" % (ver, gpx))
            # не тропинка/гравий/coarse: база — коричневая dirt-семья, ≥85% px
            dirtish = sum(n for c, n in cs.items()
                          if c[0] > c[2] and (60, 30, 20) < c < (200, 150, 110))
            if dirtish < 0.85 * 256:
                errs.append("%s: земляных тонов %d/256 < 85%%" % (ver, dirtish))
            # каменных ≤ 6 px
            spx = sum(n for c, n in cs.items() if c in stone)
            if spx > 6:
                errs.append("%s: камня %d px > 6" % (ver, spx))
            # тёмные уплотнения 2x2: существует хотя бы один квадрат 2x2 из dark
            found2x2 = any(all(px[y + dy][x + dx][:3] == dark
                               for dy in (0, 1) for dx in (0, 1))
                           for y in range(15) for x in range(15))
            if not found2x2:
                errs.append("%s: нет уплотнённого пятна 2x2 из #593D29" % ver)
        elif name == "trampled_dirt_side":
            # y0 — тёмная кромка (≥14 из 16 dark)
            top = [px[0][x][:3] for x in range(16)]
            if sum(1 for c in top if c == dark) < 14:
                errs.append("%s: верхний ряд не тёмная кромка" % ver)
            # зелёный ворс 1px: только в y1, 2-4 px
            gm = [(x, y) for y in range(16) for x in range(16)
                  if px[y][x][3] > 0 and px[y][x][:3] == green]
            if not all(y == 1 for _, y in gm) or not (2 <= len(gm) <= 4):
                errs.append("%s: ворс %s (ждем 2-3 зубца в y1)" % (ver, gm))
            # без каменной полосы: серых ≤1 px и не в y0/y1
            sp = [(x, y) for y in range(16) for x in range(16)
                  if px[y][x][3] > 0 and px[y][x][:3] in stone]
            if len(sp) > 1 or any(y < 2 for _, y in sp):
                errs.append("%s: камень %s (полоса запрещена)" % (ver, sp))
        elif name == "flowering_dirt_top":
            # цветочки: лепестки+центры, всего 5-7 пар = 10-14 px
            fpx = sum(n for c, n in cs.items() if c in petals)
            if not (10 <= fpx <= 14):
                errs.append("%s: цветочных px %d (ждем 5-7 цветочков по 2px)" % (ver, fpx))
            # каждый лепесток имеет центр по диагонали
            pet = {(254, 214, 57), (214, 232, 232), (247, 185, 220)}
            cen = (189, 106, 34)
            for y in range(16):
                for x in range(16):
                    if px[y][x][3] > 0 and px[y][x][:3] in pet:
                        diag = [(x + dx, y + dy) for dx in (-1, 1) for dy in (-1, 1)]
                        if not any(0 <= xx < 16 and 0 <= yy < 16
                                   and px[yy][xx][3] > 0 and px[yy][xx][:3] == cen
                                   for xx, yy in diag):
                            errs.append("%s: лепесток (%d,%d) без центра по диагонали" % (ver, x, y))
            # основа — земля ≥ 90%
            dirtish = sum(n for c, n in cs.items()
                          if c[0] > c[2] and (60, 30, 20) < c < (200, 150, 110))
            if dirtish < 0.90 * 256:
                errs.append("%s: земли %d/256 < 90%%" % (ver, dirtish))
        elif name == "flowering_dirt_side":
            fpx = [(x, y) for y in range(16) for x in range(16)
                   if px[y][x][3] > 0 and px[y][x][:3] in petals]
            # 1-2 цветочных пикселя на верхней кромке (y0/y1), больше нигде
            if not (1 <= len(fpx) <= 3) or not all(y <= 1 for _, y in fpx):
                errs.append("%s: цветочные px %s (ждем 1-2 на кромке)" % (ver, fpx))
        elif name == "pebbles":
            opx = sum(sum(1 for v in r if v) for r in m)
            if not (12 <= opx <= 30):
                errs.append("%s: непрозрачных %d (4-5 камешков = ~14-24 px)" % (ver, opx))
            # без чёрных контуров: нет тонов темнее #645B5B
            for c in cs:
                if sum(c) / 3 < 85:
                    errs.append("%s: слишком тёмный тон %s (контур?)" % (ver, hx(c)))
            # низ (y14-15) прозрачный — боковые грани платформы 2px
            if any(m[14]) or any(m[15]):
                errs.append("%s: y14-15 не прозрачны (бока модели)" % ver)
        elif name == "oak_leaf_litter":
            opx = sum(sum(1 for v in r if v) for r in m)
            if not (25 <= opx <= 55):
                errs.append("%s: непрозрачных %d (тонкий слой 8-10 фрагментов)" % (ver, opx))
            # только запечённая палитра (без посторонних)
            for c in cs:
                if c not in {(86, 126, 34), (71, 103, 28), (56, 78, 22), (49, 67, 19)}:
                    errs.append("%s: тон %s вне запечённой палитры oak" % (ver, hx(c)))
            # y15 прозрачный (бок платформы 1px)
            if any(m[15]):
                errs.append("%s: y15 не прозрачен (бок модели)" % ver)
        elif name == "plains_bush":
            # без ягод: никаких красных/розовых/тёмно-бордовых тонов
            for c in cs:
                if c[0] > c[1] + 20:
                    errs.append("%s: тон %s похож на ягоды (краснее зелёного)" % (ver, hx(c)))
            # ширина ≤ 14 (чуть уже stage2), есть внутренние дырки 1px
            width = max(x2 - x1 + 1 for x1, x2 in
                        [(min(x for x in range(16) if m[y][x]),
                          max(x for x in range(16) if m[y][x]))
                         for y in range(16) if any(m[y])])
            if width > 14:
                errs.append("%s: ширина %d > 14 (чуть уже stage2)" % (ver, width))
            holes = sum(1 for y in range(2, 14) for x in range(2, 14)
                        if not m[y][x] and m[y - 1][x] and m[y + 1][x] and m[y][x - 1] and m[y][x + 1])
            if holes < 1:
                errs.append("%s: нет внутренних дырок" % ver)
    return errs


def main():
    allowed, baked = allowed_tones()
    print("допустимых тонов: ваниль ref/ = %d, запечённые oak×tint = %s"
          % (len(allowed), sorted(hx(c) for c in baked)))
    total = 0
    for name in NAMES:
        px1, cs1, e1 = validate(name, "v1", allowed, baked)
        px2, cs2, e2 = validate(name, "v2", allowed, baked)
        if px1 == px2:
            e1.append("v1 == v2 (варианты должны различаться)")
        errs = e1 + e2 + special_checks(name, px1, px2)
        total += len(errs)
        tones1 = " ".join("%s×%d" % (hx(c), n) for c, n in sorted(cs1.items(), key=lambda kv: -kv[1]))
        tones2 = " ".join("%s×%d" % (hx(c), n) for c, n in sorted(cs2.items(), key=lambda kv: -kv[1]))
        print("\n%s: %s" % (name, "OK" if not errs else "ОШИБКИ: " + "; ".join(errs)))
        print("  v1 тоны: %s" % tones1)
        print("  v2 тоны: %s" % tones2)
    print("\n==== итог: %d ошибок ====" % total)
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
