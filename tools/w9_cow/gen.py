#!/usr/bin/env python3
"""АГЕНТ №4 (w9_cow): buttercup_cow.png 64x32, v1 и v2.

Метод (без случайности, без процедурного шума):
 1. Каждый непрозрачный пиксель ванильной cow.png классифицируется по исходному тону
    (nearest tone к таблице палитры из PALETTES.md — таблица полная, поэтому совпадение точное)
    и заменяется тоном приглушённой песочно-жёлтой схемы. Рисунок пятен/морды/копыт/вымени
    сохраняется 1:1 по позициям.
 2. В регионах размещения грибов муушрума (спина/макушка/бока, см. PALETTES.md §5) рисуются
    мини-лютики из палитры нашего block/buttercup.png: головка 3x3 «плюс» + стебель 2 px.
 3. v2 отличается от v1 только раскладкой цветов и 2 px кремового пятна.
Проверки: 64x32, альфа бинарна, тона ⊆ палитре, chroma ≤ 0.45 для тонов тела,
diff(v1,v2) ⊆ {пиксели цветов} ∪ {2 px крема}.
"""
import os
from collections import Counter
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "ref")
OUT = os.path.join(HERE, "out")
CMP = os.path.join(HERE, "compare")

# ---- палитра ванили -> класс -> новый тон (PALETTES.md §3) ----
MAP = {
    (0x44, 0x36, 0x26): (0xD9, 0xBE, 0x6A),  # шерсть база
    (0x3F, 0x30, 0x24): (0xB9, 0x9B, 0x4F),  # шерсть тень
    (0x35, 0x2A, 0x1F): (0x8F, 0x76, 0x39),  # шерсть глубокая тень
    (0xB3, 0xB3, 0xB3): (0xEB, 0xDC, 0xA6),  # пятно светлое / крем
    (0xA1, 0xA1, 0xA1): (0xD9, 0xC6, 0x8E),  # пятно среднее
    (0x81, 0x81, 0x81): (0xB9, 0xA8, 0x71),  # пятно теневое
    (0xDC, 0xDC, 0xDC): (0xC9, 0xA9, 0x7E),  # морда
    (0xC4, 0xC4, 0xC4): (0xA9, 0x8A, 0x63),  # морда тень
    (0x60, 0x60, 0x60): (0x8A, 0x71, 0x50),  # рот тень
    (0x49, 0x49, 0x49): (0x6B, 0x51, 0x37),  # рот тёмный
    (0xC9, 0xC9, 0xC9): (0xEB, 0xDC, 0xA6),  # глаз светлый
    (0x00, 0x00, 0x00): (0x6B, 0x51, 0x37),  # зрачок / ноздря
    (0xFF, 0xFF, 0xFF): (0xFF, 0xFF, 0xFF),  # блик глаза
    (0x70, 0x70, 0x70): (0xCD, 0xC9, 0xBE),  # рог светлый
    (0x56, 0x56, 0x56): (0xCD, 0xC9, 0xBE),
    (0x54, 0x54, 0x54): (0xCD, 0xC9, 0xBE),
    (0x44, 0x44, 0x44): (0xB0, 0xAA, 0x9C),  # рог тень
    (0x33, 0x33, 0x33): (0x91, 0x8A, 0x7B),  # рог глубокая тень
    (0x66, 0x66, 0x66): (0x6E, 0x5A, 0x40),  # копыто светлое
    (0x17, 0x14, 0x14): (0x5A, 0x4A, 0x33),  # копыто
    (0xF7, 0xAF, 0xAF): (0xD9, 0xA0, 0xA0),  # вымя/уши база
    (0xFD, 0xB3, 0xB3): (0xD9, 0xA0, 0xA0),
    (0xCE, 0x91, 0x91): (0xBE, 0x86, 0x86),  # вымя/уши тень
    (0xD4, 0x97, 0x97): (0xBE, 0x86, 0x86),
    (0xD3, 0x96, 0x96): (0xBE, 0x86, 0x86),
    (0xB7, 0x86, 0x86): (0xA6, 0x7C, 0x72),  # ухо глубокое
    (0x94, 0x68, 0x68): (0x8F, 0x64, 0x55),  # соски / ухо тёмное
    (0x96, 0x6A, 0x6A): (0x8F, 0x64, 0x55),
}
KEYS = list(MAP.keys())

# ---- тона лютика из нашего block/buttercup.png ----
PETAL_L = (0xFB, 0xE4, 0x7A)
PETAL = (0xF4, 0xD0, 0x3C)
CENTER = (0xC8, 0x8A, 0x1C)
STEM = (0x57, 0xA0, 0x2C)
FLOWER_TONES = {PETAL_L, PETAL, CENTER, STEM}

FACES = {  # границы граней для контроля размещения цветов
    "back_top": (50, 14, 61, 31),
    "head_top": (6, 0, 13, 5),
    "chest": (28, 4, 39, 13),
    "flank_w": (18, 14, 27, 31),
    "flank_e": (40, 14, 49, 31),
}

# раскладки: (ориентация стебля, u0, v0) — головка 3x3 «плюс», стебель 2 px
V1_FLOWERS = [("v+", 54, 16), ("v+", 54, 22), ("v+", 54, 27),
              ("u+", 20, 19), ("u-", 44, 24)]
V2_FLOWERS = [("v+", 51, 20), ("v+", 54, 20), ("v+", 58, 20),
              ("v+", 9, 0), ("v+", 32, 5), ("u+", 20, 15)]
V2_CREAM = [((22, 15), (0xD9, 0xC6, 0x8E)),   # крем светлый -> средний
            ((25, 16), (0xEB, 0xDC, 0xA6))]   # крем средний -> светлый


def nearest(rgb):
    best, bd = None, None
    for k in KEYS:
        d = (rgb[0] - k[0]) ** 2 + (rgb[1] - k[1]) ** 2 + (rgb[2] - k[2]) ** 2
        if bd is None or d < bd:
            best, bd = k, d
    return best


def remap(cow):
    img = Image.new("RGBA", cow.size, (0, 0, 0, 0))
    px, src = img.load(), cow.load()
    used = Counter()
    for y in range(cow.height):
        for x in range(cow.width):
            r, g, b, a = src[x, y]
            if a == 0:
                px[x, y] = (r, g, b, 0)
                continue
            k = nearest((r, g, b))
            used[k] += 1
            px[x, y] = MAP[k] + (255,)
    return img, used


def flower_pixels(orient, u0, v0):
    """Пиксели головки-«плюса» 3x3 и стебля 2 px; возврат [(pos, tone)]."""
    p = []
    if orient == "v+":  # спина/грудь/макушка: стебель по +v (к хвосту/низу грани)
        p += [((u0 + 1, v0), PETAL_L), ((u0, v0 + 1), PETAL), ((u0 + 2, v0 + 1), PETAL),
              ((u0 + 1, v0 + 1), CENTER), ((u0 + 1, v0 + 2), PETAL),
              ((u0 + 1, v0 + 3), STEM), ((u0 + 1, v0 + 4), STEM)]
    elif orient == "u+":  # flank_w: верх коровы = малый u, стебель по +u (вниз)
        p += [((u0, v0 + 1), PETAL_L), ((u0 + 1, v0), PETAL), ((u0 + 1, v0 + 2), PETAL),
              ((u0 + 1, v0 + 1), CENTER), ((u0 + 2, v0 + 1), PETAL),
              ((u0 + 3, v0 + 1), STEM), ((u0 + 4, v0 + 1), STEM)]
    else:  # "u-": flank_e: верх коровы = большой u, стебель по -u (вниз)
        p += [((u0 + 2, v0 + 1), PETAL_L), ((u0 + 1, v0), PETAL), ((u0 + 1, v0 + 2), PETAL),
              ((u0 + 1, v0 + 1), CENTER), ((u0, v0 + 1), PETAL),
              ((u0 - 1, v0 + 1), STEM), ((u0 - 2, v0 + 1), STEM)]
    return p


def face_of(pos):
    for name, (x0, y0, x1, y1) in FACES.items():
        if x0 <= pos[0] <= x1 and y0 <= pos[1] <= y1:
            return name
    return None


def draw_flowers(img, flowers, cow):
    px = img.load()
    placed = []
    for orient, u0, v0 in flowers:
        for pos, tone in flower_pixels(orient, u0, v0):
            face = face_of(pos)
            assert face is not None, "цветок вылез за грани: %s" % (pos,)
            assert cow.getpixel(pos)[3] == 255, "цветок на прозрачном пикселе: %s" % (pos,)
            px[pos[0], pos[1]] = tone + (255,)
            placed.append(pos)
    return placed


def chroma(rgb):
    return (max(rgb) - min(rgb)) / 255.0


def validate(img, name, cow, flower_pos, log):
    ok = True
    assert img.size == (64, 32), "%s: размер %s" % (name, img.size)
    px = img.load()
    colors = Counter()
    for y in range(32):
        for x in range(64):
            r, g, b, a = px[x, y]
            assert a in (0, 255), "%s: альфа не бинарна в (%d,%d)" % (name, x, y)
            if a == 255:
                colors[(r, g, b)] += 1
                assert (cow.getpixel((x, y))[3] == 255), "%s: альфа-маска разошлась с cow в (%d,%d)" % (name, x, y)
    allowed = set(MAP.values()) | FLOWER_TONES
    extra = set(colors) - allowed
    assert not extra, "%s: тона вне палитры: %s" % (name, sorted(extra))
    wool = [(0xD9, 0xBE, 0x6A), (0xB9, 0x9B, 0x4F), (0x8F, 0x76, 0x39),
            (0xEB, 0xDC, 0xA6), (0xD9, 0xC6, 0x8E), (0xB9, 0xA8, 0x71)]
    body = set(MAP.values())  # все тона тела
    for c in sorted(set(colors) & body):
        s = chroma(c)
        flag = "WOOL" if c in wool else "body"
        if s > 0.45:
            ok = False
        log.append("  %s tone #%02X%02X%02X chroma=%.3f %s" % (flag, c[0], c[1], c[2], s, "OK" if s <= 0.45 else "FAIL"))
    log.append("  %s: size 64x32 OK, alpha binary OK, palette-subset OK (%d tones), flowers=%d px"
               % (name, len(colors), len(flower_pos)))
    return ok


def main():
    log = []
    cow = Image.open(os.path.join(REF, "cow.png")).convert("RGBA")
    moo = Image.open(os.path.join(REF, "red_mooshroom.png")).convert("RGBA")

    base, used = remap(cow)
    log.append("=== использование классов (px) ===")
    for k, n in used.most_common():
        log.append("  #%02X%02X%02X -> #%02X%02X%02X : %d" % (k[0], k[1], k[2],
                                                              MAP[k][0], MAP[k][1], MAP[k][2], n))

    v1 = base.copy()
    f1 = draw_flowers(v1, V1_FLOWERS, cow)
    v2 = base.copy()
    for (x, y), tone in V2_CREAM:
        assert cow.getpixel((x, y))[:3] in ((0xB3, 0xB3, 0xB3), (0xA1, 0xA1, 0xA1)), "крем-вариация не по пятну"
        v2.load()[x, y] = tone + (255,)
    f2 = draw_flowers(v2, V2_FLOWERS, cow)

    v1.save(os.path.join(OUT, "buttercup_cow_v1.png"))
    v2.save(os.path.join(OUT, "buttercup_cow_v2.png"))

    log.append("=== валидация v1 ===")
    validate(v1, "v1", cow, f1, log)
    log.append("=== валидация v2 ===")
    validate(v2, "v2", cow, f2, log)

    # diff v1/v2: только цветы + 2 px крема
    d = [(x, y) for y in range(32) for x in range(64) if v1.getpixel((x, y)) != v2.getpixel((x, y))]
    allowed_diff = set(f1) | set(f2) | {p for p, _ in V2_CREAM}
    bad = [p for p in d if p not in allowed_diff]
    assert not bad, "diff v1/v2 шире разрешённого: %s" % bad[:10]
    log.append("=== diff v1 vs v2: %d px (цветы v1/v2 + 2 px крема), вне множеств: 0 ===" % len(d))

    # сравнительный лист: 4 строки, зум x4 nearest
    sheet = Image.new("RGBA", (256, 512), (0x20, 0x20, 0x20, 255))
    for i, im in enumerate((cow, moo, v1, v2)):
        big = im.resize((256, 128), Image.NEAREST)
        sheet.paste(big, (0, i * 128))
    sheet.save(os.path.join(CMP, "cow.png"))
    log.append("=== compare/cow.png: строки cow | red_mooshroom | v1 | v2, зум x4 nearest ===")

    with open(os.path.join(HERE, "build.log"), "w", encoding="utf-8") as f:
        f.write("\n".join(log))
    print("\n".join(log[-14:]))
    print("OK: out/buttercup_cow_v1.png, out/buttercup_cow_v2.png, compare/cow.png")


if __name__ == "__main__":
    main()
