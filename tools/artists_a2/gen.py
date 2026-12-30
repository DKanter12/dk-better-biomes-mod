# -*- coding: utf-8 -*-
"""
Художник А2 — gen.py
Генерирует 12 текстур (4 слота x 3 варианта) в tools/artists_a2/out/:
  roots_side_v{1,2,3}.png   — бок куба «корневая земля» (база rooted_dirt + hanging_roots [+ moss_block])
  roots_top_v{1,2,3}.png    — верх куба «корневая земля» (база rooted_dirt + hanging_roots)
  leafy_shrub_v{1,2,3}.png  — зелёный кустик, cross (база azalea_plant [= ванильный куст азалии] [+ oak_leaves, запечённый в #77AB2F])
  wild_shrub_v{1,2,3}.png   — высокий тонкий кустик, cross (fern запечённый в #77AB2F + tall_grass_bottom запечённый в #91BD59)

Правила:
  * Никаких новых цветов: только палитры баз + запечённые умножением серых баз цвета
    (bake(c, tint) = (c*tint + 127)//255 покоординатно).
  * Прозрачные пиксели всегда (0,0,0,0); альфа только 0/255.
  * Детерминированные seed на каждый вариант.
  * После записи каждый файл перечитывается и валидируется (размер, режим, альфа, палитра).
"""
import io
import math
import os
import random
import sys
import zipfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
JAR = (r"C:\Users\1\IdeaProjects\dk-better-biomes-mod\.gradle\loom-cache\minecraftMaven"
       r"\net\minecraft\minecraft-clientOnly-b7a764897f"
       r"\1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2"
       r"\minecraft-clientOnly-b7a764897f-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar")
BASE_DIR = "assets/minecraft/textures/block/"

TINT_LEAF = (0x77, 0xAB, 0x2F)    # #77AB2F
TINT_GRASS = (0x91, 0xBD, 0x59)   # #91BD59

TRANSPARENT = (0, 0, 0, 0)

# ---------------------------------------------------------------- базовые текстуры

def load_base(name):
    with zipfile.ZipFile(JAR) as z:
        data = z.read(BASE_DIR + name + ".png")
    img = Image.open(io.BytesIO(data)).convert("RGBA")
    assert img.size == (16, 16), name
    return img

BASE_NAMES = ["rooted_dirt", "hanging_roots", "moss_block", "azalea_plant",
              "oak_leaves", "fern", "tall_grass_bottom"]
B = {n: load_base(n) for n in BASE_NAMES}


def pal(img):
    """Множество непрозрачных RGB-цветов (3-кортежи)."""
    s = set()
    for y in range(16):
        for x in range(16):
            r, g, b, a = img.getpixel((x, y))
            if a:
                s.add((r, g, b))
    return s


P = {n: pal(B[n]) for n in BASE_NAMES}


def bake_rgb(c, tint):
    return tuple((c[i] * tint[i] + 127) // 255 for i in range(3))


def bake_img(img, tint):
    out = Image.new("RGBA", (16, 16), TRANSPARENT)
    for y in range(16):
        for x in range(16):
            r, g, b, a = img.getpixel((x, y))
            if a:
                out.putpixel((x, y), bake_rgb((r, g, b), tint) + (255,))
    return out


BAKED_FERN = {bake_rgb(c, TINT_LEAF) for c in P["fern"]}                 # fern -> #77AB2F
BAKED_OAK = {bake_rgb(c, TINT_LEAF) for c in P["oak_leaves"]}            # oak_leaves -> #77AB2F
BAKED_TGB = {bake_rgb(c, TINT_GRASS) for c in P["tall_grass_bottom"]}    # tall_grass_bottom -> #91BD59

# цвета корней (все из палитры hanging_roots == подмножество rooted_dirt)
ROOT_DARK = (121, 85, 58)
ROOT_MID = (144, 87, 64)
ROOT_LIGHT = (173, 125, 101)
ROOT_HI = (187, 151, 137)
ROOT_DEEPEST = (89, 61, 41)   # самый тёмный коричневый rooted_dirt (центры/норы)

AZALEA_GREENS = {(80, 105, 44), (112, 146, 45), (73, 94, 39), (100, 114, 51),
                 (108, 128, 49), (66, 85, 45)}
# «блик»: каждое зелёное azalea отображается в более светлое ИЗ ТОЙ ЖЕ палитры
AZ_BRIGHTER = {
    (66, 85, 45): (100, 114, 51),
    (73, 94, 39): (100, 114, 51),
    (80, 105, 44): (108, 128, 49),
    (100, 114, 51): (108, 128, 49),
    (108, 128, 49): (112, 146, 45),
    (112, 146, 45): (112, 146, 45),
}


def put(img, x, y, rgb):
    if 0 <= x < 16 and 0 <= y < 16:
        img.putpixel((x, y), rgb + (255,))


def opaque(img, x, y):
    return img.getpixel((x, y))[3] != 0


def is_green(img, x, y):
    r, g, b, a = img.getpixel((x, y))
    return a != 0 and (r, g, b) in AZALEA_GREENS


# ---------------------------------------------------------------- слот 1: roots_side

def draw_strand(img, x0, width, rng):
    """Вертикальная нить корня сверху (y=0) до низа (y=15), цвет — палитра hanging_roots."""
    x = x0
    for y in range(16):
        for w in range(width):
            if width == 1:
                c = rng.choices([ROOT_LIGHT, ROOT_MID, ROOT_HI, ROOT_DARK],
                                weights=[50, 20, 20, 10])[0]
            elif w == 0:
                c = rng.choices([ROOT_LIGHT, ROOT_HI], weights=[75, 25])[0]
            else:  # правый пиксель широкого корня — теневой
                c = rng.choices([ROOT_MID, ROOT_DARK], weights=[75, 25])[0]
            put(img, x + w, y, c)
        if rng.random() < 0.30:
            x = max(0, min(16 - width, x + rng.choice([-1, 1])))


def make_roots_side(v):
    img = B["rooted_dirt"].copy()
    rng = random.Random(1100 + v)
    if v == 1:      # 3 удлинённых корня сверху вниз
        for x0 in (3, 8, 12):
            draw_strand(img, x0, 1, rng)
    elif v == 2:    # толще/чаще: 5 нитей до низа, часть шириной 2 px
        for x0, w in ((1, 1), (4, 2), (7, 1), (10, 2), (13, 1)):
            draw_strand(img, x0, w, rng)
    else:           # v3: корни как v1 + мох-вкрапления у верха
        for x0 in (2, 7, 12):
            draw_strand(img, x0, 1, rng)
        moss = [(73, 94, 39), (100, 114, 51), (66, 85, 45), (80, 105, 44)]
        for bx in (1, 6, 11):          # 3 пятна по 2-3 px у верха (строки 0..3)
            px, py = bx + rng.randint(0, 2), rng.randint(0, 2)
            n = rng.randint(2, 3)
            for i in range(n):
                put(img, px + (1 if i and rng.random() < 0.5 else 0),
                    min(3, py + (1 if i else 0)), rng.choice(moss))
    return img


# ---------------------------------------------------------------- слот 2: roots_top

def make_roots_top(v):
    img = B["rooted_dirt"].copy()
    rng = random.Random(1200 + v)
    if v == 1:      # спираль-розетка: тёмные нити радиально из центра с закруткой
        put(img, 8, 8, ROOT_DEEPEST)
        put(img, 7, 8, ROOT_DEEPEST)
        for k in range(5):
            th0 = rng.uniform(0, 2 * math.pi)
            sign = rng.choice([-1, 1])
            curl = rng.uniform(1.0, 1.8)
            R = rng.uniform(5.5, 7.0)
            steps = 22
            for i in range(steps + 1):
                t = i / steps
                th = th0 + sign * curl * t
                x = int(round(7.5 + R * t * math.cos(th)))
                y = int(round(7.5 + R * t * math.sin(th)))
                if t < 0.25:
                    c = ROOT_DEEPEST if rng.random() < 0.5 else ROOT_DARK
                else:
                    c = rng.choices([ROOT_LIGHT, ROOT_MID, ROOT_HI, ROOT_DARK],
                                    weights=[48, 22, 20, 10])[0]
                put(img, x, y, c)
    elif v == 2:    # пучок-«звезда»: стержневой корень в центре, 8 лучей
        put(img, 8, 8, ROOT_DEEPEST)
        put(img, 7, 7, ROOT_DARK)
        put(img, 8, 7, ROOT_DARK)
        for dx, dy in ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)):
            L = rng.randint(4, 6)
            bent = False
            px, py = 8, 8
            for i in range(1, L + 1):
                px, py = px + dx, py + dy
                if not bent and i >= L // 2 and rng.random() < 0.4:
                    bent = True
                    sx, sy = -dy, dx           # перпендикуляр
                    if rng.random() < 0.5:
                        sx, sy = -sx, -sy
                    px += sx
                    py += sy
                c = ROOT_LIGHT if i == L else rng.choices(
                    [ROOT_HI, ROOT_MID, ROOT_DARK], weights=[60, 25, 15])[0]
                put(img, px, py, c)
    else:           # v3: разбросанные короткие корешки 6-8 px по площади
        drawn = set()
        count = 0
        tries = 0
        while count < 5 and tries < 300:
            tries += 1
            x, y = rng.randint(0, 15), rng.randint(0, 15)
            d = rng.choice([(1, 0), (0, 1), (1, 1), (1, -1), (-1, 1)])
            L = rng.randint(6, 8)
            pts = []
            cx, cy = x, y
            ok = True
            for i in range(L):
                if not (0 <= cx < 16 and 0 <= cy < 16) or (cx, cy) in drawn:
                    ok = False
                    break
                pts.append((cx, cy))
                cx += d[0]
                cy += d[1]
                if rng.random() < 0.2:          # лёгкий излом нити
                    sx, sy = -d[1], d[0]
                    if rng.random() < 0.5:
                        sx, sy = -sx, -sy
                    cx += sx
                    cy += sy
            if ok and len(pts) >= 6:
                for i, (px, py) in enumerate(pts):
                    drawn.add((px, py))
                    c = ROOT_LIGHT if i == len(pts) - 1 else rng.choices(
                        [ROOT_HI, ROOT_MID, ROOT_DARK], weights=[55, 30, 15])[0]
                    put(img, px, py, c)
                count += 1
    return img


# ---------------------------------------------------------------- слот 3: leafy_shrub

def make_leafy_shrub(v):
    img = B["azalea_plant"].copy()
    rng = random.Random(1300 + v)
    if v == 1:      # как есть + блик: верхние 2 зелёных px каждого столбца светлее
        for x in range(16):
            n = 0
            for y in range(16):
                if is_green(img, x, y):
                    c = img.getpixel((x, y))[:3]
                    put(img, x, y, AZ_BRIGHTER[c])
                    n += 1
                    if n >= 2:
                        break
    elif v == 2:    # плотнее/ниже: срезать 3-4 верхних зелёных px столбца + расширить бока на 1 px
        for x in range(16):
            cut = rng.choice([3, 4])
            n = 0
            for y in range(16):
                if is_green(img, x, y):
                    img.putpixel((x, y), TRANSPARENT)
                    n += 1
                    if n >= cut:
                        break
        snap = img.copy()
        for y in range(16):
            xs = [x for x in range(16) if is_green(snap, x, y)]
            if not xs:
                continue
            xl, xr = xs[0], xs[-1]
            if xl - 1 >= 0 and not opaque(snap, xl - 1, y):
                img.putpixel((xl - 1, y), snap.getpixel((xl, y)))
            if xr + 1 <= 15 and not opaque(snap, xr + 1, y):
                img.putpixel((xr + 1, y), snap.getpixel((xr, y)))
    else:           # v3: лохматее — 6 px по контуру из oak_leaves, запечённых в #77AB2F
        baked = sorted(BAKED_OAK)
        cands = []
        for y in range(16):
            for x in range(16):
                if opaque(img, x, y):
                    continue
                n8 = sum(1 for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                         if (dx or dy) and 0 <= x + dx < 16 and 0 <= y + dy < 16
                         and opaque(img, x + dx, y + dy))
                n4 = sum(1 for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))
                         if 0 <= x + dx < 16 and 0 <= y + dy < 16 and opaque(img, x + dx, y + dy))
                if n8 >= 3 and n4 >= 1:
                    cands.append((x, y))
        for (x, y) in rng.sample(cands, 6):
            put(img, x, y, rng.choice(baked))
    return img


# ---------------------------------------------------------------- слот 4: wild_shrub

def make_wild_shrub(v):
    fern = bake_img(B["fern"], TINT_LEAF)            # fern -> #77AB2F
    tgb = bake_img(B["tall_grass_bottom"], TINT_GRASS)  # tall_grass_bottom -> #91BD59
    if v == 1:      # fern как есть запечённый
        return fern
    if v == 2:      # fern + 2 длинные травинки tall_grass_bottom по краям (краевые окна, верхние 10 строк)
        img = fern.copy()
        for y in range(0, 10):
            for x in list(range(0, 3)) + list(range(13, 16)):
                r, g, b, a = tgb.getpixel((x, y))
                if a:
                    img.putpixel((x, y), (r, g, b, 255))
        return img
    # v3: низ из fern (строки 5..15), верхние 5 строк из tall_grass_bottom (тонкие метёлки)
    img = Image.new("RGBA", (16, 16), TRANSPARENT)
    for y in range(16):
        src = tgb if y < 5 else fern
        for x in range(16):
            r, g, b, a = src.getpixel((x, y))
            if a:
                img.putpixel((x, y), (r, g, b, 255))
    return img


# ---------------------------------------------------------------- сборка, запись, валидация

RECIPES = {
    "roots_side":  (make_roots_side,  {1: P["rooted_dirt"] | P["hanging_roots"],
                                       2: P["rooted_dirt"] | P["hanging_roots"],
                                       3: P["rooted_dirt"] | P["hanging_roots"] | P["moss_block"]}),
    "roots_top":   (make_roots_top,   {1: P["rooted_dirt"] | P["hanging_roots"],
                                       2: P["rooted_dirt"] | P["hanging_roots"],
                                       3: P["rooted_dirt"] | P["hanging_roots"]}),
    "leafy_shrub": (make_leafy_shrub, {1: P["azalea_plant"],
                                       2: P["azalea_plant"],
                                       3: P["azalea_plant"] | BAKED_OAK}),
    "wild_shrub":  (make_wild_shrub,  {1: BAKED_FERN,
                                       2: BAKED_FERN | BAKED_TGB,
                                       3: BAKED_FERN | BAKED_TGB}),
}


def ascii_delta(img, base):
    """Карта отличий от базы: '#' — изменённый пиксель, '.' — как в базе, ' ' — оба прозрачны."""
    lines = []
    for y in range(16):
        row = ""
        for x in range(16):
            a = img.getpixel((x, y))
            b = base.getpixel((x, y))
            row += "." if a == b else ("#" if a[3] else "o")
        lines.append(row)
    return lines


def validate(name, img, allowed):
    errs = []
    if img.size != (16, 16):
        errs.append("size %s" % (img.size,))
    if img.mode != "RGBA":
        errs.append("mode %s" % img.mode)
    n_opaque = 0
    used = set()
    for y in range(16):
        for x in range(16):
            r, g, b, a = img.getpixel((x, y))
            if a == 0:
                if (r, g, b) != (0, 0, 0):
                    errs.append("transparent px (%d,%d) rgb=%s" % (x, y, (r, g, b)))
            elif a != 255:
                errs.append("alpha %d at (%d,%d)" % (a, x, y))
            else:
                n_opaque += 1
                used.add((r, g, b))
    bad = used - allowed
    if bad:
        errs.append("palette outside allowed: %s" % sorted(bad))
    return errs, n_opaque, used


def main():
    os.makedirs(OUT, exist_ok=True)
    fail = False
    for slot, (maker, allowed_by_v) in RECIPES.items():
        base = B["rooted_dirt"] if slot.startswith("roots") else (
            B["azalea_plant"] if slot == "leafy_shrub" else B["fern"])
        for v in (1, 2, 3):
            img = maker(v)
            fname = "%s_v%d.png" % (slot, v)
            path = os.path.join(OUT, fname)
            img.save(path)
            # валидация: перечитать с диска
            re_img = Image.open(path)
            re_img.load()
            errs, n_opaque, used = validate(fname, re_img.convert("RGBA"), allowed_by_v[v])
            status = "OK " if not errs else "FAIL"
            print("[%s] %-22s opaque=%3d colors=%d" % (status, fname, n_opaque, len(used)))
            for e in errs:
                print("       !! %s" % e)
                fail = True
            if "-v" in sys.argv:
                for line in ascii_delta(re_img.convert("RGBA"), base):
                    print("       |%s|" % line)
    if fail:
        sys.exit(1)
    print("All 12 files validated. Output: %s" % OUT)


if __name__ == "__main__":
    main()
