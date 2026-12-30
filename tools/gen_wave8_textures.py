#!/usr/bin/env python3
"""Волна 8: ВРЕМЕННЫЕ текстуры-заглушки, нарисованные процедурно (свой шум/пиксели
в ванильных цветовых диапазонах; ванильные спрайты НЕ копируются). Финальные
заменят художники (tools/artists_a3|b3).

block/trampled_dirt_top.png       — серо-буро-зелёный смешанный шум (трава→каменистая земля)
block/trampled_dirt_side.png      — dirt-подобный шум с придавленной травной кромкой
block/flowering_dirt_top.png      — приглушённый травно-земляной шум + ≤10 цветных точек
block/flowering_dirt_side.png     — земля с редкими точками-черенками у верха
block/buttercup.png               — жёлтый крест-цветок, тёмно-жёлтый центр, зелёный стебель
block/plains_berry_bush_stage0/1/2.png — куст по возрастам (age3=stage2), янтарные ягоды
block/oak_leaf_litter.png         — разбросанные зелёно-бурые листовые ромбики на прозрачном
block/pebbles.png                 — 3-4 серых камешка разных тонов на прозрачном
block/trampled_grass.png          — примятые лежащие травинки (#6E8F4A диапазон, запечённый)
item/plains_berries.png           — янтарно-жёлтая ягодка 4x4 с бликом
"""
import os
import random

from PIL import Image

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX_BLOCK = os.path.join(BASE, "src", "main", "resources", "assets",
                         "betterbiomes", "textures", "block")
TEX_ITEM = os.path.join(BASE, "src", "main", "resources", "assets",
                        "betterbiomes", "textures", "item")

SEED = 20261230


def save(img, folder, name):
    os.makedirs(folder, exist_ok=True)
    out = os.path.join(folder, name)
    img.save(out)
    print(out, img.size)


def new_rgb():
    return Image.new("RGBA", (16, 16), (0, 0, 0, 0))


def jitter(rng, rgb, amp=8):
    return tuple(max(0, min(255, c + rng.randint(-amp, amp))) for c in rgb)


def px(img, x, y, rgb, a=255):
    if 0 <= x < 16 and 0 <= y < 16:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], a))


def coarse_noise(rng, cells=4):
    """Низкочастотный шум 0..1 по сетке cells x cells с билинейной интерполяцией."""
    grid = [[rng.random() for _ in range(cells + 1)] for _ in range(cells + 1)]
    out = [[0.0] * 16 for _ in range(16)]
    step = 16.0 / cells
    for y in range(16):
        for x in range(16):
            fx, fy = x / step, y / step
            x0, y0 = int(fx), int(fy)
            tx, ty = fx - x0, fy - y0
            x1, y1 = min(x0 + 1, cells), min(y0 + 1, cells)
            top = grid[y0][x0] * (1 - tx) + grid[y0][x1] * tx
            bot = grid[y1][x0] * (1 - tx) + grid[y1][x1] * tx
            out[y][x] = top * (1 - ty) + bot * ty
    return out


def mix(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


# ------------------------------------------------------------------ dirt-блоки
GRASS_A = (95, 138, 58)
GRASS_B = (118, 160, 72)
DIRT_A = (122, 88, 60)
DIRT_B = (140, 102, 72)
DIRT_DARK = (100, 70, 48)
STONE_A = (108, 104, 96)
STONE_B = (128, 124, 116)


def trampled_dirt_top(rng):
    img = new_rgb()
    grass_n = coarse_noise(rng, 4)
    stone_n = coarse_noise(rng, 4)
    fine_n = coarse_noise(rng, 8)
    for y in range(16):
        for x in range(16):
            g, s, f = grass_n[y][x], stone_n[y][x], fine_n[y][x]
            # g>0.5 — травянисто, s>0.62 — каменисто, иначе бурая земля
            if s > 0.62:
                c = mix(STONE_A, STONE_B, (s - 0.62) / 0.38)
            elif g > 0.5:
                c = mix(GRASS_A, GRASS_B, (g - 0.5) / 0.5)
                c = mix(c, mix(DIRT_A, DIRT_B, f), 0.35)  # притоптано — зелень тусклее
            else:
                c = mix(DIRT_A, DIRT_B, f)
                c = mix(c, mix(GRASS_A, GRASS_B, 0.4), g * 0.5)
            px(img, x, y, jitter(rng, c, 7))
    # редкие тёмные вкрапления
    for _ in range(10):
        px(img, rng.randrange(16), rng.randrange(16), jitter(rng, DIRT_DARK, 6))
    return img


def dirt_base(rng, green_bias=0.0):
    """Dirt-подобный шум (основа для side-текстур)."""
    img = new_rgb()
    fine_n = coarse_noise(rng, 8)
    for y in range(16):
        for x in range(16):
            f = fine_n[y][x]
            c = mix(DIRT_A, DIRT_B, f)
            if green_bias > 0 and rng.random() < green_bias:
                c = mix(c, mix(GRASS_A, GRASS_B, 0.5), 0.4)
            px(img, x, y, jitter(rng, c, 7))
    for _ in range(12):
        px(img, rng.randrange(16), rng.randrange(16), jitter(rng, DIRT_DARK, 6))
    return img


def trampled_dirt_side(rng):
    img = dirt_base(rng)
    # придавленная травная кромка: тусклая зелень у верха, короткие «прижатые» язычки
    pressed = mix(GRASS_A, DIRT_A, 0.35)
    for x in range(16):
        if rng.random() < 0.85:
            px(img, x, 0, jitter(rng, pressed, 6))
        if rng.random() < 0.55:
            px(img, x, 1, jitter(rng, mix(pressed, DIRT_A, 0.4), 6))
        if rng.random() < 0.18:  # редкий придавленный язычок на 2-3 px вниз
            px(img, x, 2, jitter(rng, mix(pressed, DIRT_B, 0.5), 5))
    return img


def flowering_dirt_top(rng):
    img = new_rgb()
    grass_n = coarse_noise(rng, 4)
    fine_n = coarse_noise(rng, 8)
    for y in range(16):
        for x in range(16):
            g, f = grass_n[y][x], fine_n[y][x]
            c = mix(mix(DIRT_A, DIRT_B, f), mix(GRASS_A, GRASS_B, 0.55), 0.35 + 0.35 * g)
            px(img, x, y, jitter(rng, c, 7))  # приглушённый травно-земляной
    # редкие мелкие цветные точки (жёлтые/белые/розовые 1px, суммарно <= 10)
    flower_colors = [(232, 212, 74), (235, 235, 225), (224, 160, 184)]
    used = set()
    n = 0
    while n < 9:
        p = (rng.randrange(16), rng.randrange(16))
        if p in used:
            continue
        used.add(p)
        px(img, p[0], p[1], flower_colors[n % 3])
        n += 1
    return img


def flowering_dirt_side(rng):
    img = dirt_base(rng, green_bias=0.10)
    stem = (110, 143, 74)
    spots = rng.sample(range(16), 5)
    for i, x in enumerate(spots):
        y = 0 if i % 2 == 0 else 1
        px(img, x, y, jitter(rng, stem, 8))  # черенок у верха
        if i % 3 == 0:
            px(img, x, 0, (232, 212, 74))   # редкая цветная точка поверх
    return img


# ------------------------------------------------------------------ растения
def buttercup(rng):
    img = new_rgb()
    stem_c = (94, 140, 58)
    stem_d = (74, 112, 46)
    # стебель
    for y in range(6, 16):
        px(img, 7, y, jitter(rng, stem_c, 5))
        if y % 3 == 0:
            px(img, 8, y, jitter(rng, stem_d, 4))
    # листики на стебле
    for (lx, ly) in ((5, 11), (6, 11), (9, 13), (10, 13)):
        px(img, lx, ly, jitter(rng, (84, 128, 52), 6))
    # головка: жёлтые лепестки (строки 1..6), центр тёмно-жёлтый
    petal = (242, 217, 59)
    petal_d = (226, 195, 42)
    head = [
        "  XXXX  ",
        " XXXXXX ",
        "XXXX XXX",
        "XXXCCXXX",
        " XXXXXX ",
        "  XXXX  ",
    ]
    center = (200, 160, 32)
    for j, row in enumerate(head):
        for i, ch in enumerate(row):
            x, y = 4 + i, 1 + j
            if ch == "X":
                px(img, x, y, jitter(rng, petal if (x + y) % 2 == 0 else petal_d, 6))
            elif ch == "C":
                px(img, x, y, jitter(rng, center, 6))
    px(img, 7, 0, jitter(rng, petal, 6))
    px(img, 8, 0, jitter(rng, petal_d, 6))
    return img


def berry_blob(rng, img, x0, y0, x1, y1, dark, light, density=0.82):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            # скруглённые углы
            if (x in (x0, x1)) and (y in (y0, y1)):
                continue
            if rng.random() < density:
                edge = (x in (x0, x1)) or (y in (y0, y1))
                c = dark if edge and rng.random() < 0.6 else mix(dark, light, rng.random())
                px(img, x, y, jitter(rng, c, 6))


def plains_berry_bush_stage0(rng):
    img = new_rgb()
    stem = (94, 140, 58)
    leaf = (110, 150, 66)
    leaf_d = (86, 124, 52)
    for y in range(12, 16):
        px(img, 7, y, jitter(rng, stem, 5))
    for (lx, ly, c) in ((6, 11, leaf), (8, 11, leaf_d), (7, 10, leaf),
                        (5, 12, leaf_d), (9, 12, leaf)):
        px(img, lx, ly, jitter(rng, c, 6))
    return img


def plains_berry_bush_stage1(rng):
    img = new_rgb()
    dark = (78, 116, 46)
    light = (112, 152, 68)
    berry_blob(rng, img, 4, 8, 11, 15, dark, light, 0.9)
    for y in range(14, 16):
        px(img, 7, y, jitter(rng, (94, 140, 58), 4))
    return img


def plains_berry_bush_stage2(rng):
    img = new_rgb()
    dark = (70, 108, 42)
    light = (116, 156, 70)
    berry_blob(rng, img, 3, 5, 12, 15, dark, light, 0.88)
    berry_blob(rng, img, 5, 3, 10, 4, dark, light, 0.7)
    # янтарные ягоды
    berry = (224, 168, 40)
    hi = (240, 200, 80)
    berries = [(5, 8), (10, 7), (7, 11), (11, 12), (4, 13)]
    for (bx, by) in berries:
        px(img, bx, by, berry)
        px(img, bx + 1, by, jitter(rng, berry, 8))
        px(img, bx, by + 1, jitter(rng, berry, 10))
        px(img, bx + 1, by + 1, (184, 132, 28))
        px(img, bx, by, hi)
    return img


def trampled_grass(rng):
    img = new_rgb()
    tones = [(110, 143, 74), (98, 130, 66), (122, 156, 84), (86, 114, 58)]
    # примятые лежащие травинки: горизонтальные/слегка наклонные штрихи внизу
    for _ in range(14):
        x = rng.randrange(1, 12)
        y = rng.randrange(9, 16)
        ln = rng.randrange(3, 7)
        dy = rng.choice((0, 0, 0, 1, -1))
        c = rng.choice(tones)
        for i in range(ln):
            yy = min(15, y + dy * (1 if i > ln // 2 else 0))
            px(img, x + i, yy, jitter(rng, c, 7))
    # пара коротких приподнятых кончиков
    for _ in range(4):
        x = rng.randrange(2, 14)
        px(img, x, 8, jitter(rng, rng.choice(tones), 7))
        px(img, x, 7, jitter(rng, rng.choice(tones), 7))
    return img


# ------------------------------------------------------------------ литтер/камешки
def oak_leaf_litter(rng):
    img = new_rgb()
    tones = [(110, 122, 58), (138, 122, 64), (92, 110, 48), (122, 106, 56), (128, 116, 70)]
    # разбросанные листовые ромбики 2x2/3x2
    for _ in range(13):
        cx, cy = rng.randrange(1, 14), rng.randrange(1, 14)
        c = rng.choice(tones)
        w = rng.choice((2, 2, 3))
        h = rng.choice((2, 2, 3))
        for dy in range(h):
            for dx in range(w):
                # ромб: срезаем углы у 3x3
                if w == 3 and h == 3 and (dx + dy) % 3 == 2 and dx != 1 and dy != 1:
                    continue
                px(img, cx + dx, cy + dy, jitter(rng, c, 9))
        # прожилка
        px(img, cx, cy, jitter(rng, mix(c, (70, 60, 34), 0.4), 6))
    return img


def pebbles(rng):
    img = new_rgb()
    stones = [
        (2, 3, [(138, 138, 136), (122, 122, 120), (170, 170, 168)]),
        (9, 2, [(126, 126, 124), (110, 110, 108), (154, 154, 152)]),
        (4, 10, [(146, 146, 144), (130, 130, 128), (178, 178, 176)]),
        (11, 9, [(118, 118, 116), (102, 102, 100), (146, 146, 144)]),
    ]
    for (sx, sy, (base, dark, hi)) in stones:
        shape = [(0, 0), (1, 0), (0, 1), (1, 1)]
        if rng.random() < 0.6:
            shape.append((2, 1) if rng.random() < 0.5 else (1, 2))
        for (dx, dy) in shape:
            c = base if (dx + dy) % 2 == 0 else dark
            px(img, sx + dx, sy + dy, jitter(rng, c, 7))
        px(img, sx, sy, hi)  # блик
    return img


# ------------------------------------------------------------------ предмет
def plains_berries(rng):
    img = new_rgb()
    base = (224, 168, 48)
    dark = (176, 124, 24)
    hi = (244, 204, 96)
    x0, y0 = 6, 7
    for dy in range(4):
        for dx in range(4):
            c = base
            if dx == 3 or dy == 3:
                c = dark
            px(img, x0 + dx, y0 + dy, jitter(rng, c, 5))
    px(img, x0, y0, hi)
    px(img, x0 + 1, y0, jitter(rng, hi, 8))
    px(img, x0, y0 + 1, jitter(rng, hi, 8))
    # черенок
    px(img, x0 + 1, y0 - 1, (110, 140, 60))
    px(img, x0 + 2, y0 - 2, (96, 124, 52))
    return img


def main():
    rng = random.Random(SEED)
    save(trampled_dirt_top(rng), TEX_BLOCK, "trampled_dirt_top.png")
    save(trampled_dirt_side(rng), TEX_BLOCK, "trampled_dirt_side.png")
    save(flowering_dirt_top(rng), TEX_BLOCK, "flowering_dirt_top.png")
    save(flowering_dirt_side(rng), TEX_BLOCK, "flowering_dirt_side.png")
    save(buttercup(rng), TEX_BLOCK, "buttercup.png")
    save(plains_berry_bush_stage0(rng), TEX_BLOCK, "plains_berry_bush_stage0.png")
    save(plains_berry_bush_stage1(rng), TEX_BLOCK, "plains_berry_bush_stage1.png")
    save(plains_berry_bush_stage2(rng), TEX_BLOCK, "plains_berry_bush_stage2.png")
    save(oak_leaf_litter(rng), TEX_BLOCK, "oak_leaf_litter.png")
    save(pebbles(rng), TEX_BLOCK, "pebbles.png")
    save(trampled_grass(rng), TEX_BLOCK, "trampled_grass.png")
    save(plains_berries(rng), TEX_ITEM, "plains_berries.png")


if __name__ == "__main__":
    main()
