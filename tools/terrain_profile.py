#!/usr/bin/env python3
"""Волна 12: ПРОФИЛЬ-РАЗРЕЗ горного рельефа из run/world (anvil region).

Переиспользует NBT/anvil-парсер из tools/world_scan.py (импорт).

Что делает:
1. Сканирует все загруженные чанки: topY + биом на колонку.
2. Выбирает центр профиля — самую высокую колонку горного биома (stony/jagged/
   frozen peaks, snowy_slopes, grove, meadow, windswept_*), так чтобы лента
   шириной W блоков целиком лежала в сгенерированной области.
3. Рисует PNG: разрез X-Y (цвет = блок; воздух выше поверхности = небо,
   замкнутые полости = чёрный, входы пещер помечаются рамкой), панель
   heightmap (max по 3 z), полоса биомов.
4. Метрики: max/min height, доля steep-колонок, снежные px выше y100,
   осыпь (gravel на крутых склонах), входы пещер, автокорреляция heightmap
   (длины хребтов).

Запуск: python tools/terrain_profile.py <out.png> [world_dir] [width] [zoom]
"""
import collections
import gzip
import math
import os
import sys
import types

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "tools"))
import world_scan as ws  # noqa: E402  (anvil/NBT парсер)

MOUNTAIN_BIOMES = (
    "minecraft:stony_peaks", "minecraft:jagged_peaks", "minecraft:frozen_peaks",
    "minecraft:snowy_slopes", "minecraft:grove", "minecraft:meadow",
    "minecraft:windswept_hills", "minecraft:windswept_gravelly_hills",
    "minecraft:windswept_forest",
)

# цвет блока в разрезе
C = {
    "minecraft:stone": (0x7F, 0x7F, 0x7F),
    "minecraft:deepslate": (0x4A, 0x4A, 0x50),
    "minecraft:dirt": (0x86, 0x60, 0x43),
    "minecraft:grass_block": (0x5E, 0x8C, 0x33),
    "minecraft:coarse_dirt": (0x7A, 0x5A, 0x3D),
    "minecraft:gravel": (0x5C, 0x58, 0x54),
    "minecraft:sand": (0xDB, 0xD3, 0xA1),
    "minecraft:snow_block": (0xF6, 0xF8, 0xFA),
    "minecraft:snow": (0xE8, 0xEE, 0xF2),
    "minecraft:packed_ice": (0x80, 0xAE, 0xEA),
    "minecraft:ice": (0xA6, 0xC6, 0xEA),
    "minecraft:blue_ice": (0x6C, 0x96, 0xE0),
    "minecraft:powder_snow": (0xE0, 0xE8, 0xF2),
    "minecraft:water": (0x2A, 0x5C, 0xA8),
    "minecraft:lava": (0xE0, 0x64, 0x10),
    "minecraft:calcite": (0xDC, 0xD8, 0xD0),
    "minecraft:tuff": (0x6C, 0x6F, 0x66),
    "minecraft:andesite": (0x88, 0x88, 0x86),
    "minecraft:granite": (0x9A, 0x70, 0x60),
    "minecraft:diorite": (0xB4, 0xB4, 0xB2),
    "minecraft:bedrock": (0x35, 0x35, 0x35),
    "minecraft:oak_leaves": (0x3F, 0x6E, 0x22),
    "minecraft:oak_log": (0x6B, 0x55, 0x33),
    "minecraft:spruce_leaves": (0x31, 0x52, 0x2A),
    "minecraft:spruce_log": (0x54, 0x40, 0x26),
    "minecraft:short_grass": (0x5E, 0x8C, 0x33),
    "minecraft:tall_grass": (0x56, 0x80, 0x30),
    "minecraft:fern": (0x4E, 0x7A, 0x2C),
    "minecraft:large_fern": (0x44, 0x70, 0x28),
}
# руды — как камень с лёгким оттенком
for ore in ("coal", "iron", "copper", "gold", "redstone", "lapis", "diamond", "emerald"):
    C["minecraft:%s_ore" % ore] = (0x74, 0x74, 0x6E)
    C["minecraft:deepslate_%s_ore" % ore] = (0x46, 0x46, 0x4A)
AIR = ("minecraft:air", "minecraft:cave_air", "minecraft:void_air")
SNOWY = ("minecraft:snow_block", "minecraft:snow", "minecraft:packed_ice",
         "minecraft:ice", "minecraft:blue_ice", "minecraft:powder_snow")

BIOME_COLORS = {
    "minecraft:stony_peaks": (0x90, 0x90, 0x90),
    "minecraft:jagged_peaks": (0xE8, 0xE8, 0xF0),
    "minecraft:frozen_peaks": (0x9C, 0xC8, 0xF0),
    "minecraft:snowy_slopes": (0xC8, 0xDC, 0xEC),
    "minecraft:grove": (0x50, 0x70, 0x50),
    "minecraft:meadow": (0x70, 0xA8, 0x48),
    "minecraft:windswept_hills": (0x78, 0x88, 0x70),
    "minecraft:windswept_gravelly_hills": (0x6A, 0x6A, 0x62),
    "minecraft:windswept_forest": (0x40, 0x5E, 0x38),
    "minecraft:plains": (0x9C, 0xC0, 0x58),
    "minecraft:forest": (0x4E, 0x7C, 0x2E),
    "minecraft:river": (0x30, 0x50, 0xA0),
    "minecraft:frozen_river": (0x70, 0x90, 0xC0),
    "minecraft:beach": (0xD8, 0xD0, 0xA0),
    "minecraft:stony_shore": (0x80, 0x80, 0x78),
    "minecraft:taiga": (0x44, 0x60, 0x44),
    "minecraft:snowy_taiga": (0x60, 0x78, 0x68),
    "minecraft:snowy_plains": (0xD8, 0xE0, 0xE8),
    "minecraft:ocean": (0x28, 0x48, 0x90),
    "minecraft:deep_ocean": (0x20, 0x38, 0x78),
    "minecraft:swamp": (0x50, 0x5C, 0x40),
}


def color_of(name):
    c = C.get(name)
    if c:
        return c
    h = hash(name) & 0x7FFFFF
    return ((h >> 16) % 160 + 40, (h >> 8) % 160 + 40, h % 160 + 40)


# ---------------------------------------------------------------- скан чанков
def scan_world(world_dir):
    """top[(wx,wz)] = (top_name, top_y); bio[(wx,wz)] = biome; sec_index[(cx,cz)] = chunk nbt."""
    reg_dir = os.path.join(world_dir, "region")
    if not os.path.isdir(reg_dir):
        raise SystemExit("no region dir: " + reg_dir)
    files = [f for f in os.listdir(reg_dir) if f.endswith(".mca")]
    top, bio, chunks_by_pos = {}, {}, {}
    for rf in files:
        try:
            rx, rz = map(int, rf.replace("r.", "").replace(".mca", "").split("."))
        except ValueError:
            continue
        path = os.path.join(reg_dir, rf)
        if os.path.getsize(path) < 8192:
            continue
        chunks = ws.load_region(path)
        minx, minz = rx * 512, rz * 512
        for (lx, lz), nbt in chunks.items():
            status = nbt.get("Status")
            if status and status != "minecraft:full":
                continue
            sections = [s for s in (nbt.get("sections") or []) if 0 <= s.get("Y", 0) <= 16]
            if not sections:
                continue
            ax, az = minx + lx * 16, minz + lz * 16
            chunks_by_pos[(ax >> 4, az >> 4)] = (nbt, {s.get("Y", 0): s for s in sections})
            # быстрый проход: top + biome на колонку
            for bx in range(16):
                for bz in range(16):
                    wx, wz = ax + bx, az + bz
                    found = None
                    for sec in sorted(sections, key=lambda s: -s.get("Y", 0)):
                        sy = sec.get("Y", 0)
                        bs = sec.get("block_states")
                        if not bs:
                            continue
                        pal = bs.get("palette")
                        if len(pal) == 1:
                            nm = ws.palette_name(pal[0])
                            if nm == "minecraft:air":
                                continue
                            if bs.get("data") is None:
                                found = (nm, sy * 16 + 15)  # целиком твёрдая секция
                                break
                        for by in range(15, -1, -1):
                            ent = ws.palette_indices(sec, bx, by, bz)
                            nm = ent[0] if ent else "minecraft:air"
                            if nm != "minecraft:air":
                                found = (nm, sy * 16 + by)
                                break
                        if found:
                            break
                    if found:
                        top[(wx, wz)] = found
                    b = None
                    for sec in sorted(sections, key=lambda s: -s.get("Y", 0)):
                        b = ws.biome_for(sec, bx, 4, bz)
                        if b:
                            break
                    if b:
                        bio[(wx, wz)] = b
    return top, bio, chunks_by_pos


def block_at(chunks_by_pos, wx, wy, wz):
    ent = chunks_by_pos.get((wx >> 4, wz >> 4))
    if not ent:
        return None
    _nbt, sec_map = ent
    sec = sec_map.get(wy >> 4)
    if sec is None:
        return "minecraft:air"
    e = ws.palette_entry(sec, wx, wy & 15, wz)
    return e[0] if e else "minecraft:air"


# ---------------------------------------------------------------- профиль
OCEAN_BIOMES = ("ocean", "river", "beach", "ice_spikes")
ICEBERG_TOPS = ("minecraft:packed_ice", "minecraft:blue_ice", "minecraft:ice",
                "minecraft:snow_block")


PEAKS_BIOMES = ("minecraft:stony_peaks", "minecraft:jagged_peaks",
                "minecraft:frozen_peaks", "minecraft:snowy_slopes")


def ridge_components(top, hmin=100):
    """Связные компоненты маски «высота >= hmin» в общем квадрате ±512.

    Длинные связанные хребты => мало компонент большой длины/вытянутости;
    изолированные пики => много мелких круглых. Возвращает список
    (area, length, elongation) для компонент >=32 колонок, по убыванию area.
    """
    pts = set()
    for (wx, wz), (nm, ty) in top.items():
        if -512 <= wx <= 511 and -512 <= wz <= 511 and ty >= hmin:
            pts.add((wx, wz))
    seen = set()
    comps = []
    for p in pts:
        if p in seen:
            continue
        stack = [p]
        seen.add(p)
        comp = []
        while stack:
            cx, cz = stack.pop()
            comp.append((cx, cz))
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    q = (cx + dx, cz + dz)
                    if q in pts and q not in seen:
                        seen.add(q)
                        stack.append(q)
        if len(comp) >= 32:
            xs = [c[0] for c in comp]
            zs = [c[1] for c in comp]
            w = max(xs) - min(xs) + 1
            h = max(zs) - min(zs) + 1
            comps.append((len(comp), max(w, h), max(w, h) / float(max(1, min(w, h)))))
    comps.sort(reverse=True)
    return comps


def pick_center(top, bio, width):
    """Центр профиля: высшая колонка ПИКОВОГО биома (скальные обрывы видны),
    иначе — высшая колонка любого горного биома с полной лентой width вдоль x.

    Фолбэк — высшая СУШНАЯ колонка (океаны/ледберги исключаем: их «горы» изо льда).
    """
    half = width // 2

    def best_of(pred, miny):
        cands = [(ty, wx, wz) for (wx, wz), (nm, ty) in top.items()
                 if -512 <= wx <= 511 and -512 <= wz <= 511
                 and pred(bio.get((wx, wz))) and ty >= miny]
        cands.sort(reverse=True)
        for ty, wx, wz in cands[:600]:
            if sum(1 for x in range(wx - half, wx + half) if (x, wz) in top) == width:
                return wx, wz, ty, len(cands)
        if cands:
            ty, wx, wz = cands[0]
            return wx, wz, ty, len(cands)
        return None

    for pred, miny, label in ((lambda b: b in PEAKS_BIOMES, 100, "peaks"),
                              (lambda b: b in MOUNTAIN_BIOMES, 88, "mountain")):
        r = best_of(pred, miny)
        if r:
            print("center pick (%s): %d candidates" % (label, r[3]))
            return r[0], r[1], r[2]
    # запасной: высшая сушная колонка (не океан/река/пляж/ледяные шипы, не лёд сверху)
    land = [(ty, wx, wz) for (wx, wz), (nm, ty) in top.items()
            if not any(o in (bio.get((wx, wz)) or "") for o in OCEAN_BIOMES)
            and nm not in ICEBERG_TOPS]
    if land:
        land.sort(reverse=True)
        return land[0][1], land[0][2], land[0][0]
    best = max(top.items(), key=lambda kv: kv[1][1])
    (wx, wz), (nm, ty) = best
    return wx, wz, ty


def acf(h):
    """Нормированная автокорреляция heightmap; возвращает список lag->acf."""
    n = len(h)
    m = sum(h) / n
    d = [x - m for x in h]
    s0 = sum(x * x for x in d) or 1.0
    out = []
    for k in range(0, n // 2):
        s = sum(d[i] * d[i + k] for i in range(n - k))
        out.append(s / s0)
    return out


def build_profile(world_dir, out_png, width=256, zoom=3, center=None):
    top, bio, chunks_by_pos = scan_world(world_dir)
    print("loaded columns:", len(top), " chunks:", len(chunks_by_pos))
    bc = collections.Counter(bio.values())
    mt = sum(bc.get(b, 0) for b in MOUNTAIN_BIOMES)
    print("mountain biome columns: %d" % mt)
    for b in MOUNTAIN_BIOMES:
        if bc.get(b):
            print("   %-40s %d" % (b, bc[b]))

    if center:
        cx, cz = center
        ent = top.get((cx, cz))
        if ent is None or ent[1] < 0:
            print("fixed center (%d,%d) not loaded -> auto pick" % (cx, cz))
            center = None
        else:
            cty = ent[1]
            print("profile center FIXED: (%d, %d) topY=%s" % (cx, cz, cty))
    if not center:
        cx, cz, cty = pick_center(top, bio, width)
    x0 = cx - width // 2
    print("profile center: (%d, %d) topY=%d  band x=[%d..%d] z=%d"
          % (cx, cz, cty, x0, x0 + width - 1, cz))

    # высотная карта: max topY по z-1..z+1
    hmax = []
    hmid = []
    for x in range(x0, x0 + width):
        ys = [top.get((x, zz), (None, -64))[1] for zz in (cz - 1, cz, cz + 1)]
        hmax.append(max(ys))
        hmid.append(top.get((x, cz), (None, -64))[1])

    ymin, ymax = 48, min(256, max(hmax) + 8)
    if max(hmax) < 10 or sum(1 for h in hmax if h > 0) < width // 2:
        raise SystemExit("profile band not loaded (max h=%s) — мир пуст/частичен" % max(hmax))

    # извлечение среза (x, z=cz) и (x, z=cz±1 для метрик снега/осыпи — только центр)
    slice_blocks = {}   # (x, y) -> name
    for i, x in enumerate(range(x0, x0 + width)):
        for y in range(ymin, ymax + 1):
            b = block_at(chunks_by_pos, x, y, cz)
            slice_blocks[(i, y)] = b if b is not None else "minecraft:air"

    # ---------------------------------------------------------- метрики
    topy_slice = []
    for i in range(width):
        t = -65
        for y in range(ymax, ymin - 1, -1):
            if slice_blocks[(i, y)] not in AIR:
                t = y
                break
        topy_slice.append(t)

    n = width
    steep = sum(1 for i in range(n - 1) if abs(hmax[i + 1] - hmax[i]) >= 2)
    steep4 = 0
    for i in range(n):
        d = 0
        for j in range(max(0, i - 1), min(n, i + 2)):
            d = max(d, abs(hmax[j] - hmax[i]))
        if d >= 4:
            steep4 += 1

    # глобальная метрика входов пещер: по ВСЕМ горным колонкам ОБЩЕГО квадрата
    # forceload (|x|,|z| <= 511) — до/после сравниваемо независимо от спавна.
    g_ent = 0
    g_mt = 0
    for (wx, wz), (tnm, ty) in top.items():
        if not (-512 <= wx <= 511 and -512 <= wz <= 511):
            continue
        if bio.get((wx, wz)) not in MOUNTAIN_BIOMES or not (70 <= ty <= 170):
            continue
        g_mt += 1
        y = ty - 2
        end = max(ty - 16, 40)
        while y >= end:
            if block_at(chunks_by_pos, wx, y, wz) in AIR:
                run = 0
                yy = y
                while yy >= end and block_at(chunks_by_pos, wx, yy, wz) in AIR:
                    run += 1
                    yy -= 1
                cave_top = y
                if run >= 3 and cave_top <= ty - 2:
                    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)):
                        nt = top.get((wx + dx, wz + dz))
                        if nt and nt[1] < cave_top - 1:
                            g_ent += 1
                            break
                y = yy - 1
            else:
                y -= 1

    snow_px = 0
    gravel_steep_px = 0
    cliff_stone_px = 0
    packed_px = 0
    for i in range(n):
        t = topy_slice[i]
        if t < ymin:
            continue
        nm = slice_blocks[(i, t)]
        if nm in SNOWY and t >= 100:
            snow_px += 1
        if nm == "minecraft:packed_ice":
            packed_px += 1
        b = bio.get((x0 + i, cz), "")
        if 68 <= t <= 155 and nm == "minecraft:gravel" and b in MOUNTAIN_BIOMES:
            gravel_steep_px += 1
        if t >= 68 and nm == "minecraft:stone":
            d = 0
            for j in (i - 1, i + 1):
                if 0 <= j < n:
                    d = max(d, abs(topy_slice[j] - t))
            if d >= 4:
                cliff_stone_px += 1

    # входы пещер: замкнутая воздушная полость (run>=3) под поверхностью, у которой
    # соседняя колонка (±1..4) ниже верха полости => полость открывается на склоне
    entrances = []
    for i in range(n):
        t = topy_slice[i]
        if t < ymin + 6:
            continue
        y = t - 2
        while y >= max(ymin, t - 20):
            if slice_blocks[(i, y)] in AIR:
                run = 0
                yy = y
                while yy >= ymin and slice_blocks[(i, yy)] in AIR:
                    run += 1
                    yy -= 1
                cave_top = y
                if run >= 3 and cave_top <= t - 2:
                    open_side = False
                    for dx in (-4, -3, -2, -1, 1, 2, 3, 4):
                        j = i + dx
                        if 0 <= j < n and ymin <= topy_slice[j] < cave_top - 1:
                            open_side = True
                            break
                    if open_side and cave_top >= 55:
                        entrances.append((x0 + i, cave_top - run + 1, run))
                y = yy - 1
            else:
                y -= 1

    a = acf(hmax)
    half_lag = next((k for k, v in enumerate(a) if v < 0.5), None)
    zero_lag = next((k for k, v in enumerate(a) if v < 0.0), None)

    comps = ridge_components(top)
    if comps:
        top5 = comps[:5]
        ridge_n = len(comps)
        ridge_len = max(c[1] for c in comps)
        ridge_elong = sum(c[2] for c in top5) / len(top5)
        ridge_area = sum(c[0] for c in comps)
    else:
        ridge_n, ridge_len, ridge_elong, ridge_area = 0, 0, 0.0, 0

    print("\n== METRICS (profile x=%d..%d z=%d) ==" % (x0, x0 + width - 1, cz))
    print("  max height: %d   min height: %d   (global top: %d)"
          % (max(hmax), min(h for h in hmax if h > -64) if any(h > -64 for h in hmax) else -64, cty))
    print("  steep columns (|dh|>=2): %d/%d = %.1f%%   game-steep (|dh|>=4): %d"
          % (steep, n - 1, 100.0 * steep / (n - 1), steep4))
    print("  snow px (top block snowy, y>=100): %d   packed_ice px: %d" % (snow_px, packed_px))
    print("  scree px (gravel top, y68..155, mountain biomes): %d" % gravel_steep_px)
    print("  cliff px (stone top on game-steep, y>=68): %d" % cliff_stone_px)
    print("  cave entrances in profile band: %d" % len(entrances))
    for e in entrances[:10]:
        print("     x=%d y=%d run=%d" % e)
    print("  GLOBAL cave entrances: %d per %d mountain cols = %.1f/1000"
          % (g_ent, g_mt, 1000.0 * g_ent / max(1, g_mt)))
    print("  heightmap autocorr: half-width lag=%s  zero lag=%s  acf(64)=%.2f acf(96)=%.2f acf(128)=%.2f"
          % (half_lag, zero_lag, a[64] if len(a) > 64 else 0, a[96] if len(a) > 96 else 0,
             a[128] if len(a) > 128 else 0))
    print("  RIDGES (mask h>=100, square +-512): components=%d  longest=%d blocks  "
          "mean elong(top5)=%.2f  total area=%d cols" % (ridge_n, ridge_len, ridge_elong, ridge_area))
    for c in comps[:5]:
        print("     comp area=%d len=%d elong=%.2f" % c)
    biome_run = []
    for i in range(width):
        b = bio.get((x0 + i, cz), "?")
        if not biome_run or biome_run[-1][0] != b:
            biome_run.append([b, 1])
        else:
            biome_run[-1][1] += 1
    print("  biomes along x:", ", ".join("%s x%d" % (b.split(":")[-1], c) for b, c in biome_run))

    # ---------------------------------------------------------- рендер
    gm = types.ModuleType("g")
    gpath = os.path.join(BASE, "tools", "gen_textures_v3.py")
    gm.__dict__["__file__"] = gpath
    gsrc = open(gpath, encoding="utf-8").read()
    exec(compile(gsrc[:gsrc.index("if __name__")], "g", "exec"), gm.__dict__)

    ent_px = set()
    for (ex, ey, erun) in entrances:
        i = ex - x0
        for yy in range(ey, ey + erun):
            ent_px.add((i, yy))

    rows = (ymax - ymin + 1) * zoom
    hm_h, bio_h = 84, 16
    W, H = width * zoom, rows + hm_h + bio_h
    px = [[(24, 24, 28, 255)] * W for _ in range(H)]

    sky_top = (0x9A, 0xC4, 0xE8)
    sky_bot = (0xD4, 0xE4, 0xF0)
    for i in range(width):
        t = topy_slice[i]
        for y in range(ymin, ymax + 1):
            nm = slice_blocks[(i, y)]
            ry = ymax - y  # экранная строка (y сверху вниз)
            if nm in AIR:
                if y > t:
                    f = (y - ymin) / float(max(1, ymax - ymin))
                    col = tuple(int(sky_top[c] + (sky_bot[c] - sky_top[c]) * (1 - f)) for c in range(3))
                else:
                    col = (10, 10, 14)
                if (i, y) in ent_px:
                    col = (230, 60, 200)  # подсветка входов пещер
            elif nm == "minecraft:water":
                col = (0x2A, 0x5C, 0xA8) if y > t - 3 else (0x1E, 0x44, 0x84)
            else:
                col = color_of(nm)
                if y == t:
                    col = tuple(min(255, c + 28) for c in col)  # подсветка поверхности
            for dy in range(zoom):
                for dx in range(zoom):
                    r, c2 = ry * zoom + dy, i * zoom + dx
                    px[r][c2] = (col[0], col[1], col[2], 255)

    # панель heightmap
    base = rows
    for c2 in range(W):
        for r in range(hm_h):
            px[base + r][c2] = (16, 18, 22, 255)
    h_lo, h_hi = min(min(h for h in hmax if h > -64) if any(h > -64 for h in hmax) else 0, ymin), ymax
    for i in range(width):
        hh = hmax[i]
        if hh <= -64:
            continue
        fy = int((hh - h_lo) / float(max(1, h_hi - h_lo)) * (hm_h - 6)) + 2
        for r in range(2, min(hm_h - 1, fy)):
            for dx in range(zoom):
                px[base + hm_h - 1 - r][i * zoom + dx] = (0xC8, 0xB0, 0x60, 255)
    # линии: снежная (y=120) красная, уровень моря (63) синяя
    for yref, col in ((120, (0xE0, 0x50, 0x40)), (63, (0x40, 0x70, 0xD0))):
        if h_lo <= yref <= h_hi:
            r = base + hm_h - 1 - int((yref - h_lo) / float(max(1, h_hi - h_lo)) * (hm_h - 6)) - 2
            for c2 in range(W):
                px[r][c2] = (col[0], col[1], col[2], 255)

    # полоса биомов
    base2 = rows + hm_h
    for i in range(width):
        b = bio.get((x0 + i, cz), "minecraft:unknown")
        col = BIOME_COLORS.get(b, (60, 40, 60))
        for r in range(bio_h):
            for dx in range(zoom):
                px[base2 + r][i * zoom + dx] = (col[0], col[1], col[2], 255)

    gm.write_png(out_png, W, H, px)
    print("\nprofile png:", out_png, "%dx%d" % (W, H))
    return {
        "center": (cx, cz), "max_h": max(hmax), "steep_pct": 100.0 * steep / (n - 1),
        "snow_px": snow_px, "scree_px": gravel_steep_px, "entrances": len(entrances),
        "g_ent": g_ent, "g_mt": g_mt,
        "acf_half": half_lag, "acf_zero": zero_lag,
    }


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    out_png = sys.argv[1]
    world_dir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE, "run", "world")
    width = int(sys.argv[3]) if len(sys.argv) > 3 else 256
    zoom = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    center = None
    if len(sys.argv) > 6:
        center = (int(sys.argv[5]), int(sys.argv[6]))
    build_profile(world_dir, out_png, width, zoom, center)
    return 0


if __name__ == "__main__":
    sys.exit(main())
