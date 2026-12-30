#!/usr/bin/env python3
"""АГЕНТ №4 (w9_cow): анализ референсов.
- палитра cow.png (тона и где они лежат на UV);
- diff cow vs red_mooshroom -> кластеры грибов (связные компоненты);
- ASCII-карты cow / red_mooshroom / buttercup для ручной разметки классов.
Всё детерминированно, без случайности. Вывод -> analysis.log
"""
import os
from collections import Counter
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "ref")
OUT_LINES = []


def log(s=""):
    OUT_LINES.append(str(s))


def load(name):
    return Image.open(os.path.join(REF, name)).convert("RGBA")


def palette(img, name):
    log("=== palette %s (%dx%d) ===" % (name, img.width, img.height))
    cnt = Counter()
    for y in range(img.height):
        for x in range(img.width):
            cnt[img.getpixel((x, y))] += 1
    for (r, g, b, a), n in cnt.most_common():
        log("  #%02X%02X%02X a=%3d  n=%4d" % (r, g, b, a, n))
    log()


def ascii_map(img, name):
    """Карта уникальных цветов: каждый цвет -> символ."""
    colors = []
    for y in range(img.height):
        for x in range(img.width):
            c = img.getpixel((x, y))
            if c not in colors:
                colors.append(c)
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz0123456789!@#$%^&*"
    cmap = {c: chars[i % len(chars)] for i, c in enumerate(colors)}
    log("=== ascii map %s ===" % name)
    log("legend:")
    for c, ch in cmap.items():
        log("  %s = #%02X%02X%02X a=%d" % (ch, c[0], c[1], c[2], c[3]))
    log("    x-coords: " + "".join(str((x // 10) % 10) for x in range(img.width)))
    log("              " + "".join(str(x % 10) for x in range(img.width)))
    for y in range(img.height):
        row = "".join(cmap[img.getpixel((x, y))] for x in range(img.width))
        log("  %2d %s" % (y, row))
    log()


def connected(clusters_pts):
    """Связные компоненты (4-связность) набора точек -> список (bbox, pixels)."""
    pts = set(clusters_pts)
    comps = []
    while pts:
        seed = min(pts)
        stack = [seed]
        comp = set()
        pts.discard(seed)
        while stack:
            x, y = stack.pop()
            comp.add((x, y))
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if (nx, ny) in pts:
                    pts.discard((nx, ny))
                    stack.append((nx, ny))
        xs = [p[0] for p in comp]
        ys = [p[1] for p in comp]
        comps.append(((min(xs), min(ys), max(xs), max(ys)), sorted(comp)))
    return comps


def diff_clusters(cow, moo):
    """Кластеры, где red_mooshroom отличается от cow, НО цвет moo не «красная шерсть».
    Красная шерсть муушрума = замена коричневой: {#A00F10,#A81012,#940E0F}.
    Всё остальное в diff = грибы/детали."""
    FUR_RED = {(0xA0, 0x0F, 0x10), (0xA8, 0x10, 0x12), (0x94, 0x0E, 0x0F)}
    pts = []
    for y in range(cow.height):
        for x in range(cow.width):
            c = cow.getpixel((x, y))
            m = moo.getpixel((x, y))
            if c != m and m[:3] not in FUR_RED and m[3] > 0:
                pts.append((x, y))
    log("=== diff cow vs red_mooshroom: не-шерстяные отличия (кандидаты в грибы) ===")
    for bbox, comp in sorted(connected(pts), key=lambda t: (t[0][1], t[0][0])):
        colors = Counter(moo.getpixel(p) for p in comp)
        colstr = ", ".join("#%02X%02X%02Xa%d x%d" % (c[0], c[1], c[2], c[3], n)
                           for c, n in colors.most_common())
        log("  cluster bbox=(%d,%d)-(%d,%d) n=%d: %s" % (bbox[0], bbox[1], bbox[2], bbox[3],
                                                         len(comp), colstr))
        log("    pixels: %s" % comp)
    log()
    # дополнительно: полная карта diff (включая шерсть) по регионам
    log("=== полный diff (все отличающиеся пиксели), bounding boxes компонентов ===")
    allpts = [(x, y) for y in range(cow.height) for x in range(cow.width)
              if cow.getpixel((x, y)) != moo.getpixel((x, y))]
    for bbox, comp in sorted(connected(allpts), key=lambda t: -len(t[1])):
        log("  bbox=(%d,%d)-(%d,%d) n=%d" % (bbox[0], bbox[1], bbox[2], bbox[3], len(comp)))
    log()


def color_locations(img, name, colors):
    """Где лежат конкретные цвета (bbox каждой связной компоненты)."""
    for col in colors:
        pts = [(x, y) for y in range(img.height) for x in range(img.width)
               if img.getpixel((x, y))[:3] == tuple(col)]
        if not pts:
            continue
        log("--- %s color #%02X%02X%02X ---" % (name, col[0], col[1], col[2]))
        for bbox, comp in sorted(connected(pts), key=lambda t: (t[0][1], t[0][0])):
            log("  bbox=(%d,%d)-(%d,%d) n=%d" % (bbox[0], bbox[1], bbox[2], bbox[3], len(comp)))
        log()


def main():
    cow = load("cow.png")
    moo = load("red_mooshroom.png")
    bc = load("buttercup.png")
    palette(cow, "cow.png")
    palette(moo, "red_mooshroom.png")
    palette(bc, "buttercup.png")
    ascii_map(cow, "cow.png")
    ascii_map(moo, "red_mooshroom.png")
    ascii_map(bc, "buttercup.png")
    diff_clusters(cow, moo)
    # где лежат серые/розовые/тёмные тона коровы
    color_locations(cow, "cow", [(0xB3, 0xB3, 0xB3), (0xA1, 0xA1, 0xA1), (0x81, 0x81, 0x81),
                                 (0xF7, 0xAF, 0xAF), (0xCE, 0x91, 0x91), (0x96, 0x6A, 0x6A),
                                 (0x17, 0x14, 0x14), (0xFF, 0xFF, 0xFF), (0xDC, 0xDC, 0xDC),
                                 (0x66, 0x66, 0x66), (0x33, 0x33, 0x33), (0x44, 0x44, 0x44)])
    with open(os.path.join(HERE, "analysis.log"), "w", encoding="utf-8") as f:
        f.write("\n".join(OUT_LINES))
    print("analysis.log written, %d lines" % len(OUT_LINES))


if __name__ == "__main__":
    main()
