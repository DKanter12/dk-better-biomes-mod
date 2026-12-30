#!/usr/bin/env python3
"""АГЕНТ-ПЕРЕДЕЛКА волны 9 (tools/w9_redo): pebbles_v3 + buttercup_cow_v3.

Основание: tools/w9_control/CONTROL.md — вердикты REDO по слотам pebbles (№5)
и buttercup_cow (№15), рецепты правок («REDO pebbles (рецепт)», «REDO buttercup_cow»).
ТЗ: docs/TEXTURE_SPEC.md. Чужие папки (src, w9_blocks, w9_cow, w9_plants, w9_control)
только читаются; запись — только tools/w9_redo/**.

ЗАДАЧА 1 — pebbles_v3.png (16x16, прозрачный фон), ПОЛНЫЙ redraw:
  - анатомия камешка по block/gravel.png (закон из w9_blocks/PALETTES.md §5):
    кластер 2–4 px = тело P/M + блик L 1px СВЕРХУ (внутри) + тень S/K 1px СНИЗУ/сбоку;
    без контуров; 2-px камешки — пара «блик+тело» как «GD»/«AH» у gravel;
  - 8 кластеров разных форм (2x2 округлый, 2x2 зеркальный, плоские 1x3/1x4,
    вертикальный 1x3, Г-образный 4px, ступенька 4px, вертикаль 2x1) + 3 одиночных px;
  - плотность 31 px (рецепт контроля: ~28–34; дефект v1/v2 был 18 px);
  - кромка slab-модели: ряды 14–15 содержат px (2 камешка с нижними px в y14–15);
  - тайлинг 3x3 без полосового ритма: циклический пробег пустых рядов/столбцов = 1
    (у v1/v2 было 6 пустых рядов через шов);
  - НИКАКОЙ процедурной случайности: маска ниже нарисована вручную (§7.1).

ЗАДАЧА 2 — buttercup_cow_v3.png (64x32), база out/buttercup_cow_v2.png (раскладка
  цветов одобрена контролем, НЕ меняется), две механические правки по CONTROL.md:
  А) цветы (42 px): тона СТАРОГО src-лютика → палитра НОВОГО мирового buttercup_v2
     (w9_plants): #FBE47A→#FFEC4F, #F4D03C→#FED639, #C88A1C→#BD6A22, #57A02C→#177C04;
  Б) возврат ванильных тонов cow.png ПО ПОЗИЦИЯМ (v2 = 1:1 remap cow.png, маска та же):
     обязательные 54 px (морда #DCDCDC/#C4C4C4/#606060/#494949, глаза #C9C9C9/#000000,
     копыта #666666/#171414) + рекомендация контроля №3 (не блокирует, но задача требует
     «розовое вымя как в ванили» и прецедент red_mooshroom «перекрашивается ТОЛЬКО шерсть»):
     рога (14 px) и вымя/уши (101 px). Итого restore = 169 px.
     Шерсть/пятна остаются приглушённо-жёлтыми (тона v2), блик #FFFFFF уже ванильный.

Выход: out/pebbles_v3.png, out/buttercup_cow_v3.png;
compare/pebbles.png, compare/pebbles_tile.png, compare/pebbles_on_dirt.png,
compare/cow_v3.png, compare/cow_v3_crops.png; build.log.
"""
import os
from collections import Counter
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
CMP = os.path.join(HERE, "compare")

W9_BLOCKS = os.path.join(TOOLS, "w9_blocks")
W9_COW = os.path.join(TOOLS, "w9_cow")
W9_PLANTS = os.path.join(TOOLS, "w9_plants")

LOG = []


def log(s=""):
    LOG.append(s)
    print(s)


def hx(rgb):
    return "#%02X%02X%02X" % (rgb[0], rgb[1], rgb[2])


# ==========================================================================
# ЗАДАЧА 1: pebbles_v3 — рукописная маска 16x16
# ==========================================================================
# Палитра = объявленная pebbles-палитра w9_blocks/PALETTES.md (stone+gravel),
# та же, что у рецепта CONTROL.md «REDO pebbles»:
PEBB = {
    "P": (0x7F, 0x7F, 0x7F),  # #7F7F7F stone A — тело камешка
    "L": (0x8F, 0x8F, 0x8F),  # #8F8F8F stone C — блик 1px сверху
    "M": (0x74, 0x74, 0x74),  # #747474 stone B — тело 2 / одиночные мелкие
    "S": (0x68, 0x68, 0x68),  # #686868 stone D — тень 1px снизу/сбоку
    "K": (0x64, 0x5B, 0x5B),  # #645B5B gravel E — глубокая тень (акцент)
}

# Камешки (8 кластеров 2–4 px + 3 одиночных px), несимметричная группа:
#   A (3,0)  2x2 округлый      L P / P S
#   B (10,1) вертикальный 1x3  L / P / S
#   C (13,2) плоский 1x3 у правого края (L P S) — шов тайлинга без ленты
#   s1 (7,4) одиночный M
#   D (1,5)  2x2 зеркальный    P L / S P
#   E (7,7)  плоский 1x4       L P M S
#   s2 (0,8) одиночный M у левого края
#   F (12,9) ступенька 4px     L . / P M / . S
#   s3 (5,11) одиночный K (тень в прогале)
#   H (2,13) Г-образный 4px    L P / P . / S .   -> нижний px в y15 (кромка slab)
#   I (11,14) вертикаль 2x1    L / P             -> нижний px в y15 (кромка slab)
PEB_V3 = [
    "...LP...........",  # y0  A
    "...PS.....L.....",  # y1  A S / B L
    "..........P..LPS",  # y2  B P / C
    "..........S.....",  # y3  B S
    ".......M........",  # y4  s1
    ".PL.............",  # y5  D
    ".SP.............",  # y6  D
    ".......LPMS.....",  # y7  E
    "M...............",  # y8  s2
    "............L...",  # y9  F
    "............PM..",  # y10 F
    ".....K.......S..",  # y11 s3 / F S
    "................",  # y12 (единственный пустой ряд)
    "..LP............",  # y13 H
    "..P........L....",  # y14 H нижний ряд + I блик   (кромка slab: 2px)
    "..S........P....",  # y15 H тень + I тело          (кромка slab: 2px)
]


def mask_check(name, rows, pal):
    assert len(rows) == 16, "%s: строк %d != 16" % (name, len(rows))
    for i, r in enumerate(rows):
        assert len(r) == 16, "%s: строка %d длины %d != 16" % (name, i, len(r))
        for c in r:
            assert c == "." or c in pal, "%s: символ %r вне палитры (y%d)" % (name, c, i)


def components(rows):
    """8-связные компоненты непрозрачных px: [[(x,y),...]]."""
    seen = [[False] * 16 for _ in range(16)]
    comps = []
    for y in range(16):
        for x in range(16):
            if rows[y][x] != "." and not seen[y][x]:
                seen[y][x] = True
                stack, cells = [(x, y)], []
                while stack:
                    cx, cy = stack.pop()
                    cells.append((cx, cy))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            nx, ny = cx + dx, cy + dy
                            if 0 <= nx < 16 and 0 <= ny < 16 and not seen[ny][nx] and rows[ny][nx] != ".":
                                seen[ny][nx] = True
                                stack.append((nx, ny))
                comps.append(sorted(cells))
    return comps


def max_empty_run_circular(occupied):
    """Макс. пробег пустых линий по циклу (шов тайлинга y15->y0 учитывается)."""
    n = len(occupied)
    if all(occupied):
        return 0
    i0 = occupied.index(True)  # старт с занятой линии — пробег через шов считается
    best = cur = 0
    for i in range(n):
        if not occupied[(i0 + i) % n]:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best


def max_empty_run_linear(occupied):
    best = cur = 0
    for f in occupied:
        if not f:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best


def build_pebbles():
    log("=" * 78)
    log("ЗАДАЧА 1: pebbles_v3.png (redraw по рецепту CONTROL.md «REDO pebbles»)")
    log("=" * 78)
    mask_check("pebbles_v3", PEB_V3, PEBB)
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    tones = Counter()
    for y in range(16):
        for x in range(16):
            c = PEB_V3[y][x]
            if c != ".":
                px[x, y] = PEBB[c] + (255,)
                tones[PEBB[c]] += 1
    total = sum(tones.values())
    os.makedirs(OUT, exist_ok=True)
    img.save(os.path.join(OUT, "pebbles_v3.png"))

    # ---- структурные проверки (закон gravel + рецепт контроля) ----
    comps = components(PEB_V3)
    clusters = [c for c in comps if len(c) > 1]
    singles = [c for c in comps if len(c) == 1]
    log("всего px: %d (рецепт контроля ~28–34; дефект v1/v2 = 18) — %s"
        % (total, "OK" if 28 <= total <= 34 else "FAIL"))
    assert 28 <= total <= 34
    log("кластеров 2–4 px: %d (рецепт 6–8), одиночных px: %d" % (len(clusters), len(singles)))
    assert 6 <= len(clusters) <= 8

    log("")
    log("таблица камешков (анатомия gravel: тело + блик 1px сверху + тень 1px снизу/сбоку):")
    log("  id  px  bbox            форма                        тона")
    for i, cells in enumerate(sorted(clusters, key=lambda c: (c[0][1], c[0][0]))):
        xs = [c[0] for c in cells]
        ys = [c[1] for c in cells]
        bbox = "(%d,%d)-(%d,%d)" % (min(xs), min(ys), max(xs), max(ys))
        shape = "".join(PEB_V3[c[1]][c[0]] for c in sorted(cells, key=lambda c: (c[1], c[0])))
        # закон: размер 2–4; ровно 1 блик L в ВЕРХНЕМ ряду; для >=3 px ровно 1 тень S в НИЖНЕМ ряду
        assert 2 <= len(cells) <= 4, "кластер %d px > 4 (мегакластер!)" % len(cells)
        top, bot = min(ys), max(ys)
        ls = [c for c in cells if PEB_V3[c[1]][c[0]] == "L"]
        ss = [c for c in cells if PEB_V3[c[1]][c[0]] in "SK"]
        assert len(ls) == 1 and ls[0][1] == top, "блик не 1px сверху: %s" % (cells,)
        if len(cells) >= 3:
            assert len(ss) == 1 and ss[0][1] == bot, "тень не 1px снизу: %s" % (cells,)
        else:  # 2-px камешек = пара «блик+тело» как «GD»/«AH» у gravel
            assert len(ss) == 0 and {PEB_V3[c[1]][c[0]] for c in cells} == {"L", "P"}
        log("  %-3d %-3d %-15s %-28s %s" % (i + 1, len(cells), bbox, shape,
                                            " ".join(hx(PEBB[PEB_V3[c[1]][c[0]]]) for c in cells)))
    for cells in singles:
        x, y = cells[0]
        log("  1px %s (%d,%d)" % (hx(PEBB[PEB_V3[y][x]]), x, y))

    # кромка slab-модели: ряды 14–15 (UV сайда 2px-платформы берёт низ)
    bottom = [(x, y) for y in (14, 15) for x in range(16) if PEB_V3[y][x] != "."]
    log("")
    log("кромка slab: px в рядах 14–15 = %d (%s) — дефект v1/v2: 0 px"
        % (len(bottom), " ".join("(%d,%d)%s" % (x, y, PEB_V3[y][x]) for x, y in bottom)))
    assert len(bottom) >= 2
    # 2 разных камешка с нижними px в y14–15: H (низ y15) и I (низ y15), у H также y14
    hb = [c for c in clusters if max(y for _, y in c) >= 14]
    assert len(hb) >= 2, "меньше 2 камешков с нижними px в y14–15"
    log("камешков с нижними px в y14–15: %d (H y13–15, I y14–15)" % len(hb))

    # занятость рядов/столбцов, полосовой ритм
    rows_occ = [any(PEB_V3[y][x] != "." for x in range(16)) for y in range(16)]
    cols_occ = [any(PEB_V3[y][x] != "." for y in range(16)) for x in range(16)]
    er = max_empty_run_circular(rows_occ)
    ec = max_empty_run_circular(cols_occ)
    log("пустые ряды: %s; циклич. пробег пустых рядов = %d (дефект v1/v2: 6 через шов)"
        % ([y for y in range(16) if not rows_occ[y]], er))
    log("пустые столбцы: %s; циклич. пробег пустых столбцов = %d"
        % ([x for x in range(16) if not cols_occ[x]], ec))
    assert er <= 2 and ec <= 2

    # асимметрия (§2.4)
    mirror_x = [r[::-1] for r in PEB_V3]
    mirror_y = PEB_V3[::-1]
    assert PEB_V3 != mirror_x and PEB_V3 != mirror_y, "симметрична!"
    log("зеркальность по X/Y: нет (асимметрична) OK")

    # тона ⊆ палитре stone+gravel (PALETTES.md w9_blocks: pebbles P/L/S/M/K)
    allowed = set(PEBB.values())
    assert set(tones) <= allowed
    log("тона (%d): %s" % (len(tones), " ".join("%s x%d" % (hx(t), n) for t, n in tones.most_common())))

    # ---- тайлинг 3x3 (проверка на сетке 48x48) ----
    t3 = [[PEB_V3[y % 16][x % 16] for x in range(48)] for y in range(48)]
    t3_rows = [any(c != "." for c in row) for row in t3]
    t3_cols = [any(t3[y][x] != "." for y in range(48)) for x in range(48)]
    tr, tc = max_empty_run_linear(t3_rows), max_empty_run_linear(t3_cols)
    log("тайлинг 3x3: макс пробег пустых рядов = %d, столбцов = %d (полосового ритма нет)" % (tr, tc))
    assert tr <= 2 and tc <= 2
    return img, t3


# ==========================================================================
# сравнительные листы pebbles (конвенция w9_blocks: зум nearest, шахматка)
# ==========================================================================
def blit_zoom(img, src, ox, oy, zoom, checker=True):
    W, H = img.size
    ipx, spx = img.load(), src.load()
    sw, sh = src.size
    for y in range(sh):
        for x in range(sw):
            p = spx[x, y]
            for sy in range(zoom):
                for sx in range(zoom):
                    tx, ty = ox + x * zoom + sx, oy + y * zoom + sy
                    if tx < W and ty < H:
                        if p[3] >= 128:
                            ipx[tx, ty] = (p[0], p[1], p[2], 255)
                        elif checker:
                            par = ((tx // (zoom * 2)) + (ty // (zoom * 2))) % 2
                            ipx[tx, ty] = (200, 200, 200, 255) if par == 0 else (170, 170, 170, 255)


def over(base_rgb, layer):
    """layer (RGBA) поверх непрозрачной base_rgb (RGB) -> RGB-изображение."""
    out = base_rgb.copy()
    bpx, lpx = out.load(), layer.load()
    for y in range(layer.height):
        for x in range(layer.width):
            if lpx[x, y][3] >= 128:
                bpx[x, y] = lpx[x, y][:3]
    return out


def build_pebbles_sheets(v3, t3):
    os.makedirs(CMP, exist_ok=True)
    gravel = Image.open(os.path.join(W9_BLOCKS, "ref", "gravel.png")).convert("RGBA")
    dirt = Image.open(os.path.join(W9_BLOCKS, "ref", "dirt.png")).convert("RGB")
    v1 = Image.open(os.path.join(W9_BLOCKS, "out", "pebbles_v1.png")).convert("RGBA")
    v2 = Image.open(os.path.join(W9_BLOCKS, "out", "pebbles_v2.png")).convert("RGBA")

    # 1) compare/pebbles.png: [gravel | v1 | v2 | v3] x8 nearest, шахматка
    Z, gap, m = 8, 8, 8
    w = m * 2 + 4 * 16 * Z + 3 * gap
    sheet = Image.new("RGBA", (w, m * 2 + 16 * Z), (245, 245, 245, 255))
    for i, im in enumerate((gravel, v1, v2, v3)):
        blit_zoom(sheet, im, m + i * (16 * Z + gap), m, Z)
    sheet.save(os.path.join(CMP, "pebbles.png"))
    log("compare/pebbles.png: [gravel | v1 | v2 | v3] x8 nearest")

    # 2) compare/pebbles_tile.png: 3x3 из v3, x4 nearest (задание)
    t3img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    t3px = t3img.load()
    for y in range(48):
        for x in range(48):
            c = t3[y][x]
            t3px[x, y] = PEBB[c] + (255,) if c != "." else (0, 0, 0, 0)
    Z4 = 4
    tile = Image.new("RGBA", (m * 2 + 48 * Z4, m * 2 + 48 * Z4), (245, 245, 245, 255))
    blit_zoom(tile, t3img, m, m, Z4)
    tile.save(os.path.join(CMP, "pebbles_tile.png"))
    log("compare/pebbles_tile.png: v3 3x3, x4 nearest, шахматка")

    # 3) compare/pebbles_on_dirt.png: v3 поверх dirt (слой по земле):
    #    слева 1x1 x8, справа 3x3 x4 — как это увидит игрок
    d1 = over(dirt, v3)
    dirt_tiled = Image.new("RGB", (48, 48))
    for ty in range(3):
        for tx in range(3):
            dirt_tiled.paste(dirt, (tx * 16, ty * 16))
    d3 = over(dirt_tiled, t3img)
    w = m * 2 + 16 * 8 + gap + 48 * 4
    h = m * 2 + max(16 * 8, 48 * 4)
    sd = Image.new("RGBA", (w, h), (245, 245, 245, 255))
    blit_zoom(sd, d1.convert("RGBA"), m, m, 8, checker=False)
    blit_zoom(sd, d3.convert("RGBA"), m + 16 * 8 + gap, m, 4, checker=False)
    sd.save(os.path.join(CMP, "pebbles_on_dirt.png"))
    log("compare/pebbles_on_dirt.png: [v3 на dirt x8 | тайлинг 3x3 на dirt x4]")


# ==========================================================================
# ЗАДАЧА 2: buttercup_cow_v3
# ==========================================================================
# А) ремap цветов: СТАРЫЙ src-лютик -> НОВЫЙ мировой buttercup_v2 (w9_plants).
#    Таблица CONTROL.md «REDO buttercup_cow» п.1 (42 px у v2):
FLOWER_REMAP = {
    (0xFB, 0xE4, 0x7A): (0xFF, 0xEC, 0x4F),  # лепесток светлый -> buttercup y
    (0xF4, 0xD0, 0x3C): (0xFE, 0xD6, 0x39),  # лепестки        -> buttercup Y
    (0xC8, 0x8A, 0x1C): (0xBD, 0x6A, 0x22),  # серединка       -> buttercup o (тёмный центр)
    (0x57, 0xA0, 0x2C): (0x17, 0x7C, 0x04),  # стебель         -> buttercup s
}
# Б) ванильные классы, которые у муушрума/по §5.1 НЕ перекрашиваются (шерсть+пятна+
#    блик глаза остаются в приглушённой схеме v2); ВСЕ прочие непрозрачные тона
#    cow.png возвращаются как есть (морда/глаза/копыта — обязательные 54 px;
#    рога/вымя/уши — рекомендация контроля №3, 115 px):
WOOL_KEEP = {
    (0x44, 0x36, 0x26), (0x3F, 0x30, 0x24), (0x35, 0x2A, 0x1F),   # шерсть
    (0xB3, 0xB3, 0xB3), (0xA1, 0xA1, 0xA1), (0x81, 0x81, 0x81),   # пятна
    (0xFF, 0xFF, 0xFF),                                            # блик глаза (уже ваниль)
}
MANDATORY = {  # контроль: «вернуть ванильные тона (54 px)»
    (0xDC, 0xDC, 0xDC), (0xC4, 0xC4, 0xC4), (0x60, 0x60, 0x60), (0x49, 0x49, 0x49),
    (0xC9, 0xC9, 0xC9), (0x00, 0x00, 0x00), (0x66, 0x66, 0x66), (0x17, 0x14, 0x14),
}
CLASS_NAME = {
    (0xDC, 0xDC, 0xDC): "морда", (0xC4, 0xC4, 0xC4): "морда тень",
    (0x60, 0x60, 0x60): "рот тень", (0x49, 0x49, 0x49): "рот тёмный",
    (0xC9, 0xC9, 0xC9): "глаз верх", (0x00, 0x00, 0x00): "зрачки+ноздри",
    (0x66, 0x66, 0x66): "копыто светлое", (0x17, 0x14, 0x14): "копыто",
    (0x70, 0x70, 0x70): "рог светлый", (0x56, 0x56, 0x56): "рог светлый",
    (0x54, 0x54, 0x54): "рог светлый", (0x44, 0x44, 0x44): "рог тень",
    (0x33, 0x33, 0x33): "рог глубокая тень",
    (0xF7, 0xAF, 0xAF): "вымя/уши база", (0xFD, 0xB3, 0xB3): "вымя/уши база",
    (0xCE, 0x91, 0x91): "вымя/уши тень", (0xD4, 0x97, 0x97): "вымя/уши тень",
    (0xD3, 0x96, 0x96): "вымя/уши тень", (0xB7, 0x86, 0x86): "ухо глубокое",
    (0x94, 0x68, 0x68): "соски/ухо тёмное", (0x96, 0x6A, 0x6A): "соски/ухо тёмное",
}


def chroma(rgb):
    return (max(rgb) - min(rgb)) / 255.0


def build_cow():
    log("")
    log("=" * 78)
    log("ЗАДАЧА 2: buttercup_cow_v3.png (база v2 + remap цветов + ванильные регионы)")
    log("=" * 78)
    cow = Image.open(os.path.join(W9_COW, "ref", "cow.png")).convert("RGBA")
    moo = Image.open(os.path.join(W9_COW, "ref", "red_mooshroom.png")).convert("RGBA")
    v2 = Image.open(os.path.join(W9_COW, "out", "buttercup_cow_v2.png")).convert("RGBA")
    buttercup = Image.open(os.path.join(W9_PLANTS, "out", "buttercup_v2.png")).convert("RGBA")
    assert cow.size == (64, 32) and v2.size == (64, 32)

    # палитра нового мирового лютика — фактические тона buttercup_v2.png
    bcpx = buttercup.load()
    bc_tones = {bcpx[x, y][:3] for y in range(buttercup.height) for x in range(buttercup.width)
                if bcpx[x, y][3] == 255}
    log("палитра мирового buttercup_v2 (прочитана из png): %s"
        % " ".join(hx(t) for t in sorted(bc_tones)))
    assert set(FLOWER_REMAP.values()) <= bc_tones, "remap цветов вне палитры нового лютика!"

    cpx, v2px = cow.load(), v2.load()
    # маска v2 == маске cow (база одобрена контролем, перепроверяем)
    for y in range(32):
        for x in range(64):
            assert (v2px[x, y][3] == 255) == (cpx[x, y][3] == 255), "маска v2 != cow в (%d,%d)" % (x, y)

    v3 = v2.copy()
    v3px = v3.load()
    flower_cnt, restore_cnt = Counter(), Counter()
    flower_pos, restore_pos = [], []
    for y in range(32):
        for x in range(64):
            r, g, b, a = v2px[x, y]
            if a == 0:
                continue  # прозрачные px: RGB ванили сохранён v2 как есть
            t = (r, g, b)
            van = cpx[x, y]
            vt = van[:3]
            if t in FLOWER_REMAP:
                # А) цветок: позиция обязана быть шерстью/пятном ванили (иначе конфликт)
                assert van[3] == 255 and vt in WOOL_KEEP, \
                    "цветок (%d,%d) на не-шерстяном ванильном тоне %s" % (x, y, hx(vt))
                v3px[x, y] = FLOWER_REMAP[t] + (255,)
                flower_cnt[(t, FLOWER_REMAP[t])] += 1
                flower_pos.append((x, y))
            elif van[3] == 255 and vt not in WOOL_KEEP:
                # Б) ванильный регион: возврат ТОЧНОГО тона cow.png по позиции
                v3px[x, y] = van
                restore_cnt[(t, vt)] += 1
                restore_pos.append((x, y))

    log("")
    log("ПРАВКА А — remap цветов (мини-лютик = мировой buttercup v2), всего %d px:" % len(flower_pos))
    log("  старый тон  -> новый тон   px  (роль)")
    role = {(0xFB, 0xE4, 0x7A): "лепесток светлый -> y #FFEC4F",
            (0xF4, 0xD0, 0x3C): "лепестки -> Y #FED639",
            (0xC8, 0x8A, 0x1C): "серединка -> o #BD6A22 (тёмный центр)",
            (0x57, 0xA0, 0x2C): "стебель -> s #177C04"}
    for (old, new), n in sorted(flower_cnt.items(), key=lambda kv: -kv[1]):
        log("  %s -> %s  %2d  (%s)" % (hx(old), hx(new), n, role[old]))
    assert len(flower_pos) == 42, "цветов %d px != 42 (таблица контроля)" % len(flower_pos)

    mand = sum(n for (old, vt), n in restore_cnt.items() if vt in MANDATORY)
    rec = sum(n for (old, vt), n in restore_cnt.items() if vt not in MANDATORY)
    log("")
    log("ПРАВКА Б — возврат ванильных тонов cow.png по позициям: %d px "
        "(обязательные %d = таблица контроля 54; рекомендация №3 %d)" % (mand + rec, mand, rec))
    log("  тон v2      -> тон ванили   px  класс                 статус")
    for (old, vt), n in sorted(restore_cnt.items(), key=lambda kv: (kv[0][1] not in MANDATORY, -kv[1])):
        log("  %s -> %s  %3d  %-21s %s"
            % (hx(old), hx(vt), n, CLASS_NAME.get(vt, "?"),
               "обяз." if vt in MANDATORY else "рек."))
    assert mand == 54, "обязательный restore %d px != 54 (таблица контроля)" % mand

    os.makedirs(OUT, exist_ok=True)
    v3.save(os.path.join(OUT, "buttercup_cow_v3.png"))

    # ---------------- валидация v3 ----------------
    log("")
    log("валидация buttercup_cow_v3:")
    assert v3.size == (64, 32)
    v3px = v3.load()
    tones = Counter()
    for y in range(32):
        for x in range(64):
            r, g, b, a = v3px[x, y]
            assert a in (0, 255), "альфа не бинарна в (%d,%d)" % (x, y)
            assert (a == 255) == (cpx[x, y][3] == 255), "альфа-маска != cow.png в (%d,%d)" % (x, y)
            if a == 255:
                tones[(r, g, b)] += 1
    log("  размер 64x32 OK; альфа бинарна OK; альфа-маска == cow.png OK")

    wool = {(0xD9, 0xBE, 0x6A), (0xB9, 0x9B, 0x4F), (0x8F, 0x76, 0x39),
            (0xEB, 0xDC, 0xA6), (0xD9, 0xC6, 0x8E), (0xB9, 0xA8, 0x71)}
    vanilla_restored = {vt for (_, vt) in restore_cnt} | {(0xFF, 0xFF, 0xFF)}
    new_flowers = set(FLOWER_REMAP.values())
    allowed = wool | vanilla_restored | new_flowers
    extra = set(tones) - allowed
    assert not extra, "тона вне разрешённых: %s" % sorted(map(hx, extra))
    log("  тона (%d) = шерсть/пятна v2 (%d) + ваниль restore (%d) + новый лютик (%d); "
        "посторонних нет"
        % (len(tones), len(set(tones) & wool), len(set(tones) & vanilla_restored),
           len(set(tones) & new_flowers)))

    # тона цветов ⊆ палитре нового мирового лютика
    fl = {t for t in tones if t in new_flowers}
    assert fl <= bc_tones and fl == new_flowers
    log("  тона цветов %s ⊆ палитре buttercup_v2 OK" % " ".join(hx(t) for t in sorted(fl)))
    for t, n in sorted(((t, n) for t, n in tones.items() if t in new_flowers), key=lambda kv: -kv[1]):
        log("    %s x%d" % (hx(t), n))

    # тона морды/копыт/глаз/рогов/вымени == ванильным ПО ПОЗИЦИЯМ (сильнее множества)
    bad = [(x, y) for (x, y) in restore_pos if v3px[x, y][:3] != cpx[x, y][:3]]
    assert not bad, "restore не совпал с ванилью: %s" % bad[:8]
    # блик глаза #FFFFFF тоже == ванили
    wb = [(x, y) for y in range(32) for x in range(64)
          if cpx[x, y][3] == 255 and cpx[x, y][:3] == (0xFF, 0xFF, 0xFF)
          and v3px[x, y][:3] != (0xFF, 0xFF, 0xFF)]
    assert not wb
    log("  морда/глаза/копыта (54+2 px) + рога/вымя/уши (115 px): тон-в-тон == cow.png OK")

    # региональные множества (UV-таблица w9_cow/PALETTES.md §1)
    regions = {"head_face (морда+глаза)": (6, 6, 14, 14),
               "horns": (22, 0, 26, 4),
               "legs (копыта)": (0, 16, 16, 32),
               "udder": (52, 0, 62, 7)}
    for name, (x0, y0, x1, y1) in regions.items():
        sv = {cpx[x, y][:3] for y in range(y0, y1) for x in range(x0, x1) if cpx[x, y][3] == 255}
        s3 = {v3px[x, y][:3] for y in range(y0, y1) for x in range(x0, x1) if v3px[x, y][3] == 255}
        # в регионе допускаются также тона шерсти/пятен (голова/ноги частично шерстяные)
        assert s3 - sv - wool == set(), "%s: тона вне ванили+шерсти: %s" % (name, sorted(map(hx, s3 - sv - wool)))
        log("  регион %-24s: тона ванили %s — совпадают" % (name, " ".join(hx(t) for t in sorted(sv & s3))))

    # шерсть/пятна остались приглушёнными: chroma <= 0.45 (кроме исключений-лютиков)
    worst = max((chroma(t), t) for t in tones if t not in new_flowers)
    log("  chroma тонов тела (без цветов): max %.3f (%s) <= 0.45 %s"
        % (worst[0], hx(worst[1]), "OK" if worst[0] <= 0.45 else "FAIL"))
    assert worst[0] <= 0.45

    # diff v2->v3 = ровно цветы + restore, ничего сверх
    d = [(x, y) for y in range(32) for x in range(64) if v2px[x, y] != v3px[x, y]]
    assert set(d) == set(flower_pos) | set(restore_pos), "diff шире цветов+restore!"
    log("  diff v2->v3: %d px = 42 (цветы) + %d (ваниль restore), ничего сверх OK" % (len(d), mand + rec))

    # ---------------- compare/cow_v3.png ----------------
    sheet = Image.new("RGBA", (256, 512), (0x20, 0x20, 0x20, 255))
    for i, im in enumerate((cow, moo, v2, v3)):
        big = im.resize((256, 128), Image.NEAREST)
        sheet.paste(big, (0, i * 128), big)
    sheet.save(os.path.join(CMP, "cow_v3.png"))
    log("compare/cow_v3.png: строки [cow ваниль | red_mooshroom | w9_cow v2 | v3] x4 nearest")

    # ---------------- compare/cow_v3_crops.png (самопроверка регионов) ----------------
    crops = [("head/horns/ears", (0, 0, 26, 14)), ("face+eyes", (6, 6, 14, 14)),
             ("legs/hooves", (0, 16, 16, 32)), ("udder", (50, 0, 64, 8))]
    Z = 8
    gap = 6
    cw = [ (b[2]-b[0])*Z for _, b in crops ]
    chh = [ (b[3]-b[1])*Z for _, b in crops ]
    W = sum(cw) + gap * (len(crops) - 1) + 16
    H = 3 * (max(chh) + gap + 14) + 8
    cs = Image.new("RGBA", (W, H), (0x20, 0x20, 0x20, 255))
    for ri, im in enumerate((cow, v2, v3)):
        ox = 8
        oy = 8 + ri * (max(chh) + gap + 14)
        for (name, (x0, y0, x1, y1)), wpx in zip(crops, cw):
            c = im.crop((x0, y0, x1, y1)).resize((wpx, (y1 - y0) * Z), Image.NEAREST)
            cs.paste(c, (ox, oy), c)
            ox += wpx + gap
    cs.save(os.path.join(CMP, "cow_v3_crops.png"))
    log("compare/cow_v3_crops.png: кропы [head | face | legs | udder], строки cow|v2|v3, x8")
    return v3


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(CMP, exist_ok=True)
    v3p, t3 = build_pebbles()
    build_pebbles_sheets(v3p, t3)
    build_cow()
    with open(os.path.join(HERE, "build.log"), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")
    print("\nOK: out/pebbles_v3.png, out/buttercup_cow_v3.png, compare/*")


if __name__ == "__main__":
    main()
