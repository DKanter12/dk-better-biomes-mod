#!/usr/bin/env python3
"""Смоук-тест генерации betterbiomes БЕЗ клиента.

1. Читает run/world (anvil region), находит спавн из level.dat.
2. Рендерит top-down PNG (цвет по верхнему непрозрачному блоку, имитация biome-tint).
3. Считает presence всех блоков мода.
4. Проверяет деревья: колонны дубовых брёвен >=4 не должны стоять ближе 3 блоков
   друг к другу (то есть деревья не спавнятся друг на друге).
5. Метрика «ЛЫСЫЕ СТВОЛЫ»: колонна oak_log run>=4, у которой в радиусе 2 (XZ) над
   верхушкой (top+0..2) нет ни oak_leaves, ни apple_oak_leaves — лысый ствол. Цель: 0.
   Скелеты построек (деревни/кораблекрушения: лестницы, доски, заборы, люки рядом с
   «верхушкой», горизонтальные брёвна в колонне, высота >9) из метрики исключаются.

Использование: python tools/world_scan.py [radius] [out.png]
"""
import os
import sys
import zlib
import gzip
import struct
import math
import collections

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORLD = os.path.join(BASE, "run", "world")

# ---------------------------------------------------------------- nbt
TAG_END, TAG_BYTE, TAG_SHORT, TAG_INT, TAG_LONG, TAG_FLOAT, TAG_DOUBLE, \
TAG_BYTEA, TAG_STRING, TAG_LIST, TAG_COMPOUND, TAG_INTA, TAG_LONGA = range(13)


def _read_payload(buf, p, t):
    if t == TAG_BYTE:
        return buf[p], p + 1
    if t == TAG_SHORT:
        return struct.unpack_from(">h", buf, p)[0], p + 2
    if t == TAG_INT:
        return struct.unpack_from(">i", buf, p)[0], p + 4
    if t == TAG_LONG:
        return struct.unpack_from(">q", buf, p)[0], p + 8
    if t == TAG_FLOAT:
        return struct.unpack_from(">f", buf, p)[0], p + 4
    if t == TAG_DOUBLE:
        return struct.unpack_from(">d", buf, p)[0], p + 8
    if t == TAG_BYTEA:
        n = struct.unpack_from(">i", buf, p)[0]
        return buf[p + 4:p + 4 + n], p + 4 + n
    if t == TAG_STRING:
        n = struct.unpack_from(">H", buf, p)[0]
        return buf[p + 2:p + 2 + n].decode("utf-8", "replace"), p + 2 + n
    if t == TAG_INTA:
        n = struct.unpack_from(">i", buf, p)[0]
        vals = list(struct.unpack_from(">%di" % n, buf, p + 4))
        return vals, p + 4 + 4 * n
    if t == TAG_LONGA:
        n = struct.unpack_from(">i", buf, p)[0]
        vals = list(struct.unpack_from(">%dq" % n, buf, p + 4))
        return vals, p + 4 + 8 * n
    if t == TAG_LIST:
        et = buf[p]
        n = struct.unpack_from(">i", buf, p + 1)[0]
        p += 5
        out = []
        for _ in range(n):
            v, p = _read_payload(buf, p, et)
            out.append(v)
        return out, p
    if t == TAG_COMPOUND:
        out = {}
        while True:
            et = buf[p]
            p += 1
            if et == TAG_END:
                break
            n = struct.unpack_from(">H", buf, p)[0]
            name = buf[p + 2:p + 2 + n].decode("utf-8", "replace")
            p += 2 + n
            v, p = _read_payload(buf, p, et)
            out[name] = v
        return out, p
    raise ValueError("bad tag %d at %d" % (t, p))


def parse_nbt(buf):
    t = buf[0]
    n = struct.unpack_from(">H", buf, 1)[0]
    p = 3 + n
    val, _ = _read_payload(buf, p, t)
    return val


def load_region(path):
    with open(path, "rb") as f:
        raw = f.read()
    chunks = {}
    if len(raw) < 8192:
        return chunks
    for i in range(1024):
        value = struct.unpack_from(">I", raw, i * 4)[0]
        sector = value >> 8
        if sector == 0:
            continue
        off = sector * 4096
        if off + 5 > len(raw):
            continue
        ln = struct.unpack_from(">I", raw, off)[0]
        ctype = raw[off + 4]
        data = raw[off + 5:off + 5 + ln]
        try:
            dec = zlib.decompress(data) if ctype == 2 else gzip.decompress(data)
            nbt = parse_nbt(dec)
        except Exception as e:
            print("chunk parse fail", path, i, e)
            continue
        chunks[(i % 32, i // 32)] = nbt
    return chunks


# ---------------------------------------------------------------- colors
BLOCK_COLORS = {
    "minecraft:air": None,
    "minecraft:grass_block": (0x6D, 0x9B, 0x3C),
    "minecraft:dirt": (0x86, 0x60, 0x43),
    "minecraft:coarse_dirt": (0x7A, 0x5A, 0x3D),
    "minecraft:podzol": (0x54, 0x36, 0x14),
    "minecraft:oak_leaves": (0x3F, 0x6E, 0x22),
    "minecraft:oak_log": (0x6B, 0x55, 0x33),
    "minecraft:oak_planks": (0x9C, 0x7F, 0x4E),
    "minecraft:birch_log": (0xD8, 0xCF, 0xB0),
    "minecraft:birch_leaves": (0x55, 0x7F, 0x35),
    "minecraft:stone": (0x7F, 0x7F, 0x7F),
    "minecraft:cobblestone": (0x77, 0x77, 0x77),
    "minecraft:deepslate": (0x4A, 0x4A, 0x50),
    "minecraft:sand": (0xDB, 0xD3, 0xA1),
    "minecraft:gravel": (0x83, 0x7E, 0x7A),
    "minecraft:water": (0x24, 0x54, 0x9C),
    "minecraft:snow_block": (0xF0, 0xF0, 0xF0),
    "minecraft:short_grass": (0x6D, 0x9B, 0x3C),
    "minecraft:grass": (0x6D, 0x9B, 0x3C),
    "minecraft:tall_grass": (0x66, 0x93, 0x38),
    "minecraft:large_fern": (0x4E, 0x7A, 0x2C),
    "minecraft:fern": (0x4E, 0x7A, 0x2C),
    "minecraft:poppy": (0xC8, 0x3A, 0x33),
    "minecraft:cornflower": (0x50, 0x64, 0xC8),
    "minecraft:dandelion": (0xD8, 0xC0, 0x3A),
    "minecraft:oxeye_daisy": (0xDD, 0xDD, 0xC8),
    "minecraft:azure_bluet": (0xC8, 0xB0, 0xA0),
    "minecraft:allium": (0xB0, 0x60, 0xD0),
    "minecraft:red_tulip": (0xB5, 0x2E, 0x2E),
    "minecraft:orange_tulip": (0xD0, 0x78, 0x28),
    "minecraft:white_tulip": (0xE0, 0xE0, 0xE0),
    "minecraft:pink_tulip": (0xD8, 0x78, 0xA8),
    "minecraft:lilac": (0xB0, 0x78, 0xB8),
    "minecraft:rose_bush": (0xC0, 0x40, 0x48),
    "minecraft:peony": (0xD8, 0x70, 0x78),
    "minecraft:azure": (0xC0, 0xC0, 0xC0),
    "minecraft:bedrock": (0x55, 0x55, 0x55),
    "minecraft:clay": (0xA4, 0xA9, 0xB6),
    "minecraft:sandstone": (0xD8, 0xCB, 0x9A),
    "betterbiomes:lush_grass_block": (0x74, 0xA4, 0x40),
    "betterbiomes:dry_grass_block": (0x86, 0x9A, 0x45),
    "betterbiomes:mossy_grass_block": (0x50, 0x7E, 0x33),
    "betterbiomes:lush_tall_grass": (0x66, 0x93, 0x38),
    "betterbiomes:bushy_tall_grass": (0x5C, 0x88, 0x33),
    "betterbiomes:wild_tall_grass": (0x71, 0x9E, 0x40),
    "betterbiomes:pink_lupine": (0xC8, 0x78, 0xD8),
    "betterbiomes:violet_lupine": (0x8C, 0x6C, 0xD8),
    "betterbiomes:pink_flower_carpet": (0xC8, 0x90, 0xB8),
    "betterbiomes:white_flower_carpet": (0xC8, 0xC8, 0xB8),
    "betterbiomes:wheat_sheaf": (0xC0, 0x9A, 0x30),
    "betterbiomes:fallen_oak_log": (0x6B, 0x55, 0x33),
    "betterbiomes:fallen_oak_log_leafy": (0x55, 0x6A, 0x35),
    "betterbiomes:oak_log_slab": (0x8B, 0x71, 0x45),
    "betterbiomes:apple_oak_leaves": (0x4A, 0x78, 0x2A),
    # корневая земля — коричневый КУБ (rooted dirt), не крест
    "betterbiomes:oak_roots": (0x77, 0x60, 0x40),
    "betterbiomes:leafy_shrub": (0x5E, 0x93, 0x2E),
    "betterbiomes:wild_shrub": (0x41, 0x6B, 0x24),
    # волна 8: «обжитая» равнина
    "betterbiomes:trampled_dirt": (0x86, 0x7E, 0x58),
    "betterbiomes:flowering_dirt": (0x7C, 0x8C, 0x4E),
    "betterbiomes:buttercup": (0xE8, 0xC8, 0x30),
    "betterbiomes:plains_berry_bush": (0x5A, 0x7C, 0x36),
    "betterbiomes:plains_bush": (0x4C, 0x74, 0x30),
    "betterbiomes:oak_leaf_litter": (0x78, 0x78, 0x40),
    "betterbiomes:pebbles": (0x8C, 0x8C, 0x8A),
    "betterbiomes:trampled_grass": (0x6E, 0x8F, 0x4A),
}

BB_BLOCKS = set(k for k in BLOCK_COLORS if k.startswith("betterbiomes:"))

# ванильные цветы/кустарники, которые считаем как "куртины"
FLOWERS = [
    "minecraft:poppy", "minecraft:cornflower", "minecraft:dandelion",
    "minecraft:oxeye_daisy", "minecraft:allium", "minecraft:azure_bluet",
    "minecraft:red_tulip", "minecraft:orange_tulip", "minecraft:white_tulip",
    "minecraft:pink_tulip", "minecraft:lilac", "minecraft:rose_bush",
    "minecraft:peony",
]
# блоки "земли" для привязки кустов к поверхности
GROUND = {
    "minecraft:grass_block", "minecraft:dirt", "minecraft:coarse_dirt",
    "minecraft:podzol", "minecraft:mycelium", "minecraft:moss_block",
    "minecraft:rooted_dirt", "minecraft:farmland", "minecraft:sand",
    "minecraft:red_sand", "minecraft:gravel", "minecraft:stone",
    "minecraft:deepslate", "minecraft:clay", "minecraft:snow_block",
    "minecraft:dirt_path",
    "betterbiomes:lush_grass_block", "betterbiomes:dry_grass_block",
    "betterbiomes:mossy_grass_block",
    # волна 8: притоптанная/цветущая земля — в теге minecraft:dirt, растения на ней коренятся
    "betterbiomes:trampled_dirt", "betterbiomes:flowering_dirt",
}
# наша высокая трава (3 вида)
OUR_TALL_GRASS = [
    "betterbiomes:lush_tall_grass", "betterbiomes:wild_tall_grass",
    "betterbiomes:bushy_tall_grass",
]
# наши зелёные кустики (волна 7; волна 8: из генерации убраны, presence должен стать 0)
OUR_SHRUBS = ["betterbiomes:leafy_shrub", "betterbiomes:wild_shrub"]
# волна 8: новые блоки декорации (presence в target-биомах обязан быть > 0)
WAVE8_NEW = [
    "betterbiomes:trampled_dirt", "betterbiomes:flowering_dirt",
    "betterbiomes:buttercup", "betterbiomes:plains_berry_bush",
    "betterbiomes:oak_leaf_litter", "betterbiomes:pebbles",
    "betterbiomes:trampled_grass",
    # волна 9 (§6): куст без ягод
    "betterbiomes:plains_bush",
]
# волна 8: старая декорация, убранная из генерации (на поверхности её быть не должно)
OLD_DECOR = [
    "betterbiomes:lush_grass_block", "betterbiomes:dry_grass_block",
    "betterbiomes:mossy_grass_block", "betterbiomes:pink_lupine",
    "betterbiomes:violet_lupine", "betterbiomes:pink_flower_carpet",
    "betterbiomes:white_flower_carpet", "betterbiomes:wheat_sheaf",
    "betterbiomes:fallen_oak_log", "betterbiomes:fallen_oak_log_leafy",
    "betterbiomes:oak_log_slab", "betterbiomes:oak_roots",
] + OUR_SHRUBS
# наши наземные растения — под каждым обязана быть почва (GROUND).
# oak_roots — полный куб «корневая земля»: canSurvive требует DIRT-тег снизу.
PLANTS = set(OUR_TALL_GRASS) | set(OUR_SHRUBS) | {
    "betterbiomes:pink_lupine", "betterbiomes:violet_lupine",
    "betterbiomes:pink_flower_carpet", "betterbiomes:white_flower_carpet",
    "betterbiomes:wheat_sheaf", "betterbiomes:oak_roots",
    # волна 8
    "betterbiomes:buttercup", "betterbiomes:plains_berry_bush",
    "betterbiomes:oak_leaf_litter", "betterbiomes:pebbles",
    "betterbiomes:trampled_grass",
    # волна 9 (§6)
    "betterbiomes:plains_bush",
}
# лиственные блоки для проверки самоопадания (distance=7, persistent=false)
LEAF_BLOCKS = {"minecraft:oak_leaves", "betterbiomes:apple_oak_leaves"}


def color_for(name):
    c = BLOCK_COLORS.get(name)
    if c is None:
        if name in BB_BLOCKS:
            c = (0x88, 0x44, 0x88)
        else:
            h = (hash(name) & 0x7FFFFF)
            c = ((h >> 16) % 192 + 32, (h >> 8) % 192 + 32, h % 192 + 32)
    return c


def palette_indices(section, cx, cy, cz):
    bs = section.get("block_states")
    if not bs:
        return None
    palette = bs.get("palette")
    if not isinstance(palette, list):
        return None
    data = bs.get("data")
    if data is None:
        return [palette_name(palette[0])]
    bits = max(4, (len(palette) - 1).bit_length())
    per_long = 64 // bits
    idx = (cx & 15) | ((cz & 15) << 4) | ((cy & 15) << 8)
    long_i = idx // per_long
    bit_off = (idx % per_long) * bits
    word = data[long_i] & 0xFFFFFFFFFFFFFFFF
    val = (word >> bit_off) & ((1 << bits) - 1)
    return [palette_name(palette[val])]


def palette_name(entry):
    if isinstance(entry, dict):
        return entry.get("Name", "?")
    return str(entry)


def palette_entry(section, cx, cy, cz):
    """(name, properties-dict|None) для одной ячейки секции."""
    bs = section.get("block_states")
    if not bs:
        return None
    palette = bs.get("palette")
    if not isinstance(palette, list):
        return None
    data = bs.get("data")
    if data is None:
        e = palette[0]
    else:
        bits = max(4, (len(palette) - 1).bit_length())
        per_long = 64 // bits
        idx = (cx & 15) | ((cz & 15) << 4) | ((cy & 15) << 8)
        long_i = idx // per_long
        if long_i >= len(data):
            e = palette[0]
        else:
            word = data[long_i] & 0xFFFFFFFFFFFFFFFF
            val = (word >> ((idx % per_long) * bits)) & ((1 << bits) - 1)
            e = palette[val] if val < len(palette) else palette[0]
    props = e.get("Properties") if isinstance(e, dict) else None
    return palette_name(e), props


def biome_for(sec, bx, by, bz):
    """Биом в ячейке 4x4x4 сетки biomes внутри секции (Y секции ~ поверхность)."""
    bs = sec.get("biomes")
    if not bs:
        return None
    palette = bs.get("palette")
    if not isinstance(palette, list) or not palette:
        return None
    data = bs.get("data")
    x, y, z = (bx >> 2) & 3, by >> 2, (bz >> 2) & 3
    if len(palette) == 1:
        return palette_name(palette[0])
    if data is None or not isinstance(data, list) or not data:
        return palette_name(palette[0])
    bits = max(3, (len(palette) - 1).bit_length())
    per_long = 64 // bits
    idx = x | (z << 2) | (y << 4)
    long_i = idx // per_long
    if long_i >= len(data):
        return palette_name(palette[0])
    bit_off = (idx % per_long) * bits
    word = data[long_i] & 0xFFFFFFFFFFFFFFFF
    val = (word >> bit_off) & ((1 << bits) - 1)
    if val >= len(palette):
        return palette_name(palette[0])
    return palette_name(palette[val])


def get_span(chunks, rx, rz, x0, z0, x1, z1):
    """Возвращает функцию world block name по абсолютным координатам (поверхностный блок)."""
    cache = {}

    def surface(x, z):
        key = (x, z)
        if key in cache:
            return cache[key]
        cx, cz = x >> 4, z >> 4
        nbt = chunks.get((cx & 31, cz & 31)) if (rx, rz) else None
        res = None
        if nbt:
            sections = nbt.get("sections") or []
            for sec in reversed(sections):
                y = sec.get("Y", 0)
                if not (x0 <= y <= x1 or True):
                    continue
                if "block_states" not in sec:
                    continue
                for yy in range(15, -1, -1):
                    names = palette_indices(sec, x, yy, z)
                    if not names:
                        continue
                    n = names[0]
                    if n != "minecraft:air":
                        res = (n, y * 16 + yy)
                        break
                if res:
                    break
        cache[key] = res
        return res

    return surface



def main():
    radius = int(sys.argv[1]) if len(sys.argv) > 1 else 96
    outpng = sys.argv[2] if len(sys.argv) > 2 else os.path.join(BASE, 'tools', 'world_map.png')
    world_dir = sys.argv[3] if len(sys.argv) > 3 else WORLD
    globals()['WORLD'] = world_dir

    spawn = (0, 0)
    lv = os.path.join(WORLD, 'level.dat')
    if os.path.exists(lv):
        try:
            nbt = parse_nbt(gzip.open(lv, 'rb').read())
            data = nbt.get('Data', nbt)
            spawn = (data.get('SpawnX', 0), data.get('SpawnZ', 0))
        except Exception as e:
            print('level.dat:', e)

    reg_dir = os.path.join(WORLD, 'region')
    files = [f for f in os.listdir(reg_dir) if f.endswith('.mca')] if os.path.isdir(reg_dir) else []
    print('regions:', len(files), 'spawn:', spawn)

    surfaces = {}
    col_biomes = {}
    counts_abs = collections.Counter()
    log_columns = []
    log_cols_y = {}          # (x,z) -> (best_run, topY, bottomY) для oak_log
    apple_above = {}         # (x,z) -> True, если в столбце над стволом (top+1..top+4) есть apple_oak_leaves
    total_cols = 0

    # метрики по целевым биомам (plains+forest)
    target_cols = 0
    target_flowers = collections.Counter()
    target_bb = collections.Counter()
    tg_forest = 0            # волна 9: наша высокая трава отдельно по биомам
    tg_plains = 0
    bush_candidates = []     # (x, z) — колонны oak_leaves 1..2 прямо над землёй
    # диагностика волны 4
    hanging = []             # (x, z, y, name, below) — наши растения без почвенной опоры
    bombs = collections.Counter()  # листва distance=7 & !persistent — опадёт на тиках
    stumps_raw = []          # (x, z, len) — вертикальные колонны oak_log 1-2 на земле
    leaf_ys = {}             # (x,z) -> список Y всех лиственных блоков (для метрики лысых стволов)
    target_leaves = collections.Counter()  # presence листвы в целевых биомах
    yrun_best = {}           # (x,z) -> (len, top) лучший вертикальный прогон oak_log axis=y
    struct_ys = {}           # (x,z) -> список Y деревянных деталей построек (лестницы/доски/заборы/люки)
    # волна 7: кувшинки по контексту биома (реки — НЕТ, озёра plains/forest — ДА)
    lily_river = 0
    lily_lake = 0
    lily_other = 0
    # волна 8: Y-позиции дубового опада по колонкам (метрика «опад под кронами»)
    litter_ys = {}

    def is_target(bi):
        return bool(bi) and ('plains' in bi or 'forest' in bi)

    for rf in files:
        try:
            rx, rz = map(int, rf.replace('r.', '').replace('.mca', '').split('.'))
        except ValueError:
            continue
        if os.path.getsize(os.path.join(reg_dir, rf)) < 8192:
            continue
        minx, minz = rx * 512, rz * 512
        chunks = load_region(os.path.join(reg_dir, rf))
        for (lx, lz), nbt in chunks.items():
            ax, az = minx + lx * 16, minz + lz * 16
            status = nbt.get('Status')
            if status and status != 'minecraft:full':
                continue
            sections = [s for s in (nbt.get('sections') or []) if 1 <= s.get('Y', 0) <= 12]
            sec_map = {s.get('Y', 0): s for s in sections}
            for bx in range(16):
                for bz in range(16):
                    wx, wz = ax + bx, az + bz
                    total_cols += 1
                    top = None
                    for sec in reversed(sections):
                        sy = sec.get('Y', 0)
                        for by in range(15, -1, -1):
                            names = palette_indices(sec, bx, by, bz)
                            n = names[0] if names else 'minecraft:air'
                            if n != 'minecraft:air':
                                top = (n, sy * 16 + by)
                                break
                        if top:
                            break
                    bi = None
                    for sec in reversed(sections):
                        bi = biome_for(sec, bx, 4, bz)
                        if bi:
                            break
                    if bi:
                        col_biomes[(wx, wz)] = bi
                    tgt = is_target(bi)
                    if tgt:
                        target_cols += 1
                    if top:
                        surfaces[(wx, wz)] = top[0]
                    run = best = 0
                    best_y = -1
                    prev = None          # (wy, name) предыдущая ячейка того же столбца
                    srun = 0             # вертикальный прогон oak_log (кандидат в пеньки)
                    srun_below = None
                    yrun = yrun_b = 0    # прогон ТОЛЬКО oak_log с axis=y (настоящий ствол)
                    yrun_t = -1
                    for sec in sections:
                        sy = sec.get('Y', 0)
                        if prev is not None and sy * 16 != prev[0] + 1:
                            prev = None  # разрыв секций — «низ» неизвестен
                        for by in range(16):
                            ent = palette_entry(sec, bx, by, bz)
                            if ent:
                                n, props = ent
                            else:
                                n, props = 'minecraft:air', None
                            counts_abs[n] += 1
                            if tgt:
                                if n in FLOWERS:
                                    target_flowers[n] += 1
                                elif n.startswith('betterbiomes:'):
                                    target_bb[n] += 1
                                if n in OUR_TALL_GRASS:
                                    if 'forest' in bi:
                                        tg_forest += 1
                                    elif 'plains' in bi:
                                        tg_plains += 1
                            if n == 'minecraft:lily_pad':
                                if bi and 'river' in bi:
                                    lily_river += 1
                                elif tgt:
                                    lily_lake += 1
                                else:
                                    lily_other += 1
                            if n == 'betterbiomes:oak_leaf_litter':
                                litter_ys.setdefault((wx, wz), []).append(wy)
                            wy = sy * 16 + by
                            contiguous = prev is not None and prev[0] == wy - 1
                            # висячие растения: наш plant без почвенной опоры снизу
                            if n in PLANTS and contiguous and prev[1] not in GROUND:
                                hanging.append((wx, wz, wy, n, prev[1]))
                            # «бомбы замедленного действия»: опадающая листва distance=7
                            if n in LEAF_BLOCKS:
                                leaf_ys.setdefault((wx, wz), []).append(wy)
                                if tgt:
                                    target_leaves[n] += 1
                                if props and (str(props.get('persistent', 'false')) != 'true'
                                        and str(props.get('distance', '')) == '7'):
                                    bombs[n] += 1
                            # деревянные детали построек (деревни/корабли) — маркер «не дерево»
                            if n.startswith('minecraft:') and any(
                                    p in n for p in ('_stairs', '_planks', '_fence',
                                                     '_trapdoor', '_slab', '_door')):
                                struct_ys.setdefault((wx, wz), []).append(wy)
                            if n == 'minecraft:oak_log':
                                if srun == 0:
                                    srun_below = prev[1] if contiguous else None
                                srun += 1
                                run += 1
                                if run > best:
                                    best = run
                                    best_y = wy
                                if str((props or {}).get('axis', 'y')) == 'y':
                                    yrun += 1
                                    if yrun > yrun_b:
                                        yrun_b = yrun
                                        yrun_t = wy
                                else:
                                    yrun = 0
                            else:
                                if 1 <= srun <= 2 and n == 'minecraft:air' \
                                        and srun_below in GROUND:
                                    stumps_raw.append((wx, wz, srun))
                                srun = 0
                                run = 0
                                yrun = 0
                            prev = (wy, n)
                    if best >= 4:
                        log_columns.append((wx, wz))
                        log_cols_y[(wx, wz)] = (best, best_y, best_y - best + 1)
                    if yrun_b >= 4:
                        yrun_best[(wx, wz)] = (yrun_b, yrun_t)
                    # верхний Y лучшего ствола: спускаемся вниз от верха колонки
                    if tgt and top and top[0] == 'minecraft:oak_leaves':
                        #Potential bush: считаем листовой прогон сверху вниз
                        y = top[1]
                        r = 0
                        while True:
                            sec = sec_map.get(y >> 4)
                            nm = palette_indices(sec, bx, y & 15, bz) if sec else None
                            nn = nm[0] if nm else 'minecraft:air'
                            if nn != 'minecraft:oak_leaves':
                                break
                            r += 1
                            y -= 1
                            if y < 16:
                                break
                        below = sec_map.get(y >> 4)
                        bn = palette_indices(below, bx, y & 15, bz) if below else None
                        bnn = bn[0] if bn else 'minecraft:air'
                        if 1 <= r <= 2 and bnn in GROUND:
                            bush_candidates.append((wx, wz, r))

    print('columns scanned:', total_cols, ' surface px:', len(surfaces))

    # --- hero-деревья: 2x2 колонны oak_log (giant_trunk_placer). Ствол может быть
    # срезан canFit до 3-4 брёв — поэтому якорь run>=4, углы run>=3, низа выровнены. ---
    giant_groups = {}
    giants = []
    gid = 0
    for (x, z) in sorted(log_cols_y):
        b, t, bo = log_cols_y[(x, z)]
        if b < 4:
            continue
        hits = 0
        cells = [(x, z)]
        for dx, dz in ((1, 0), (0, 1), (1, 1)):
            o = log_cols_y.get((x + dx, z + dz))
            if o and o[0] >= 3 and abs(o[1] - t) <= 2 and abs(o[2] - bo) <= 1:
                hits += 1
                cells.append((x + dx, z + dz))
        if hits >= 2:
            giants.append((x, z, t))
            for c in cells:
                if c not in giant_groups:
                    giant_groups[c] = gid
            gid += 1

    # --- кусты: отсекаем колонны рядом со стволами (ложные края крон) ---
    trunk_near = set()
    for (x, z), (b, t, _bo) in log_cols_y.items():
        rad = 5 if b >= 6 else 3
        for dx in range(-rad, rad + 1):
            for dz in range(-rad, rad + 1):
                if dx * dx + dz * dz <= rad * rad:
                    trunk_near.add((x + dx, z + dz))
    bushes = [c for c in bush_candidates if (c[0], c[1]) not in trunk_near]
    bushes_plains = [c for c in bushes if col_biomes.get((c[0], c[1]), '').endswith('plains')]
    stumps = [c for c in stumps_raw if (c[0], c[1]) not in trunk_near]

    # ------------------------------------------------ wave 4 diagnostics
    per1000 = 1000.0 / max(1, total_cols)
    print(chr(10) + '== Wave 4 diagnostics ==')
    print('  висячие растения (наш plant без почвы снизу): %d  (~%.2f/1000 cols, цель 0)'
          % (len(hanging), len(hanging) * per1000))
    for h in hanging[:8]:
        print('    ', h)
    total_bombs = sum(bombs.values())
    print('  decay bombs (oak/apple leaves distance=7 & !persistent): %d  (~%.2f/1000 cols) %s'
          % (total_bombs, total_bombs * per1000, dict(bombs)))
    print('  кусты (leaf columns): raw=%d, вне крон=%d, в plains=%d  (~%.2f/1000 cols)'
          % (len(bush_candidates), len(bushes), len(bushes_plains), len(bushes) * per1000))
    print('  пеньки (вертик. oak_log 1-2 на земле, вне стволов): %d  (~%.2f/1000 cols)'
          % (len(stumps), len(stumps) * per1000))
    # --- «ЛЫСЫЕ СТВОЛЫ»: вертикальный ствол из oak_log axis=y длиной 4..9 (наши деревья:
    # straight 4-7, giant 6-9), над верхушкой которого (top..top+2, радиус 2 по XZ) нет ни
    # одной ячейки oak_leaves / apple_oak_leaves. Столбы с горизонтальными брёвнами внутри,
    # высотой >=10 и/или с деревянными деталями построек рядом — скелеты деревень/кораблей,
    # они считаются отдельно. Цель по «нашим» лысым: 0. ---
    bald, bald_struct = [], 0
    for (x, z), (ln, t) in sorted(yrun_best.items()):
        crown = False
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                ys = leaf_ys.get((x + dx, z + dz))
                if ys and any(t <= y <= t + 2 for y in ys):
                    crown = True
                    break
            if crown:
                break
        if crown:
            continue
        if ln > 9:
            bald_struct += 1
            continue
        struct = False
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                ys = struct_ys.get((x + dx, z + dz))
                if ys and any(t - 3 <= y <= t + 3 for y in ys):
                    struct = True
                    break
            if struct:
                break
        if struct:
            bald_struct += 1
            continue
        bald.append((x, z, t, ln, col_biomes.get((x, z), '?').split(':')[-1]))
    print('  ЛЫСЫЕ СТВОЛЫ (наши деревья: axis-y run 4..9, над верхушкой нет листвы): %d  (цель 0)'
          % len(bald))
    for s in bald[:8]:
        print('    ', s)
    print('  похожего мусора построек (скелеты деревень/кораблей) отфильтровано: %d' % bald_struct)
    print('  leaf presence: oak_leaves=%d, apple_oak_leaves=%d блоков, leaf-колонок=%d; '
          'target(plains/forest): oak=%d, apple=%d'
          % (counts_abs.get('minecraft:oak_leaves', 0),
             counts_abs.get('betterbiomes:apple_oak_leaves', 0),
             len(leaf_ys),
             target_leaves.get('minecraft:oak_leaves', 0),
             target_leaves.get('betterbiomes:apple_oak_leaves', 0)))
    print('  presence: fallen_oak_log=%d, fallen_oak_log_leafy=%d, oak_log_slab=%d,'
          ' oak_roots=%d, apple_oak_leaves=%d'
          % (counts_abs.get('betterbiomes:fallen_oak_log', 0),
             counts_abs.get('betterbiomes:fallen_oak_log_leafy', 0),
             counts_abs.get('betterbiomes:oak_log_slab', 0),
             counts_abs.get('betterbiomes:oak_roots', 0),
             counts_abs.get('betterbiomes:apple_oak_leaves', 0)))


    bc = collections.Counter(col_biomes.values())
    print(chr(10) + '== Biomes (columns) ==')
    for b, n in bc.most_common(10):
        print('  ', b, n)

    sc = collections.Counter(surfaces.values())
    print(chr(10) + '== betterbiomes blocks on surface ==')
    for n in sorted(sc):
        if n.startswith('betterbiomes:') and sc[n] > 0:
            print('  ', n, sc[n])

    print(chr(10) + '== all blocks with betterbiomes prefix (all Y) ==')
    for n in sorted(counts_abs):
        if n.startswith('betterbiomes:') and counts_abs[n] > 0:
            print('  ', n, counts_abs[n])

    # ------------------------------------------------------------------ целевые метрики
    per = 6400.0 / max(1, target_cols)
    print(chr(10) + '== TARGET biomes (plains+forest): columns =', target_cols)
    print('  vanilla flowers:')
    tot_fl = 0
    for n in FLOWERS:
        c = target_flowers.get(n, 0)
        if c:
            print('    %-38s %6d  (~%d/6400 cols)' % (n, c, round(c * per)))
            tot_fl += c
    print('    TOTAL flowers (куртины, волна 9: коридор 40-90/6400 cols): %d  (~%d/6400 cols)'
          % (tot_fl, round(tot_fl * per)))
    tg = sum(target_bb.get(n, 0) for n in OUR_TALL_GRASS)
    print('  our tall grass blocks (инфо): %d  (~%d/6400 cols)' % (tg, round(tg * per)))
    print('    из них ЛЕС: %d (~%d/6400 cols, коридор 900-1500), РАВНИНЫ: %d (~%d/6400)'
          % (tg_forest, round(tg_forest * per), tg_plains, round(tg_plains * per)))
    for n in ('betterbiomes:pink_lupine', 'betterbiomes:violet_lupine',
              'betterbiomes:pink_flower_carpet', 'betterbiomes:white_flower_carpet',
              'betterbiomes:wheat_sheaf', 'betterbiomes:oak_roots',
              'betterbiomes:apple_oak_leaves'):
        c = target_bb.get(n, 0)
        if c:
            print('    %-38s %6d' % (n, c))
    # --- волна 7 (инфо): кустики/корни убраны из генерации в волне 8 ---
    shrubs = sum(target_bb.get(n, 0) for n in OUR_SHRUBS)
    print('  our shrubs (leafy+wild, убраны в волне 8): %d  (~%d/6400 cols)'
          % (shrubs, round(shrubs * per)))
    print('  lily pads (инфо): river=%d, plains/forest=%d, прочие=%d'
          % (lily_river, lily_lake, lily_other))

    # --- волна 8: новые блоки, опад под кронами, старая декорация, деревья ---
    trunk_target = sum(1 for p in log_columns if is_target(col_biomes.get(p, '')))
    old_surface = sum(1 for nm in surfaces.values() if nm in OLD_DECOR)
    old_total = sum(counts_abs.get(nm, 0) for nm in OLD_DECOR)
    litter_under_crown = 0
    for (x, z), ys in litter_ys.items():
        lys = leaf_ys.get((x, z))
        if lys and any(ly > y for y in ys for ly in lys):
            litter_under_crown += 1
    print(chr(10) + '== Wave 8 blocks (target biomes) ==')
    for nm in WAVE8_NEW:
        c = target_bb.get(nm, 0)
        print('    %-38s %6d  (~%.1f/6400 cols)' % (nm, c, c * per))
    print('  litter: колонок=%d, под кронами=%d  (цель >0)' % (len(litter_ys), litter_under_crown))
    print('  старая декорация: на поверхности=%d, всего=%d  (цель 0)' % (old_surface, old_total))
    print('  деревья (стволы run>=4) в target: %d  (цель >0)' % trunk_target)

    print(chr(10) + '== Wave 8 goals ==')
    goals = []
    for nm in WAVE8_NEW:
        c = target_bb.get(nm, 0)
        goals.append(('presence %s > 0' % nm.split(':')[1], c > 0,
                      '%d (~%.1f/6400)' % (c, c * per)))
    goals += [
        ('опад под кронами > 0', litter_under_crown > 0, str(litter_under_crown)),
        ('старая декорация на поверхности == 0', old_surface == 0,
         '%d (surf) / %d (all)' % (old_surface, old_total)),
        ('деревья в target > 0', trunk_target > 0, str(trunk_target)),
        ('висячие растения == 0', len(hanging) == 0, str(len(hanging))),
    ]
    all_ok = True
    for name, passed, val in goals:
        all_ok = all_ok and passed
        print('  [%s] %-52s %s' % ('PASS' if passed else 'FAIL', name, val))
    print('  ИТОГ:', 'ALL PASS' if all_ok else 'ЕСТЬ ПРОВАЛЫ')
    print('  bush columns raw (у земли, до отсечения крон): %d  (~%d/6400 cols)'
          % (len(bush_candidates), round(len(bush_candidates) * per)))
    print('  bush columns (oak_leaves run 1-2 у земли, вне крон): %d  (~%d/6400 cols, ориентир >=40)'
          % (len(bushes), round(len(bushes) * per)))
    print('    из них в plains: %d' % len(bushes_plains))
    if bushes:
        import statistics
        print('    bush heights:', dict(collections.Counter(c[2] for c in bushes)))
    gcols = collections.Counter()
    for (x, z, t) in giants:
        gcols[col_biomes.get((x, z), '?')] += 1
    gt = sum(n for b, n in gcols.items() if is_target(b))
    print('  hero 2x2 trees: total %d, в target-биомах %d, по биомам: %s  (ориентир >=1 на ~500 cols)'
          % (len(giants), gt, dict(gcols)))
    print('  tree trunks (run>=4) в target-колонках:',
          sum(1 for p in log_columns if is_target(col_biomes.get(p, ''))))

    target_keys = sorted([b for b in bc if ('plains' in b or 'forest' in b)], key=lambda b: -bc[b])
    cx0, cz0 = spawn
    if target_keys:
        tk = target_keys[0]
        pts = [p for p, b in col_biomes.items() if b == tk]
        cx0 = int(sum(p[0] for p in pts) / len(pts))
        cz0 = int(sum(p[1] for p in pts) / len(pts))
        print(chr(10) + 'map centered on ' + tk + ' at', (cx0, cz0), 'columns=', len(pts))

    import types as _t
    w = 2 * radius + 1
    x0, z0 = cx0 - radius, cz0 - radius
    gm = _t.ModuleType('g')
    gpath = os.path.join(BASE, 'tools', 'gen_textures_v3.py')
    gm.__dict__['__file__'] = gpath
    gsrc = open(gpath, encoding='utf-8').read()
    exec(compile(gsrc[:gsrc.index('if __name__')], 'g', 'exec'), gm.__dict__)
    px = [[(40, 40, 40, 255)] * w for _ in range(w)]
    for (wx, wz), nm in surfaces.items():
        c = color_for(nm)
        if c is None:
            continue
        ix, iz = wx - x0, wz - z0
        if 0 <= ix < w and 0 <= iz < w:
            px[iz][ix] = (c[0], c[1], c[2], 255)
    gm.write_png(outpng, w, w, px)
    print('map:', outpng)

    print(chr(10) + '== tree trunks (oak_log run>=4):', len(log_columns))
    # Зона героя: любая колонка в Chebyshev<=1 от ног 2x2 — это "нога/плечо" героя.
    # В 1.20.1 декорация идёт по чанкам и не видит фичи соседнего чанка, поэтому два
    # героя из соседних чанков могут соприкасаться ногами — это роща, а не наложение
    # деревьев. Настоящее наложение = ствол-одиночка vs другой ствол (<2.5, по высоте
    # пересекаются) либо ноги РАЗНЫХ гигантских квадратов, чьи центры ближе 2 клеток.
    zone_gid = {}
    for (cx, cz), g in giant_groups.items():
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                zone_gid.setdefault((cx + dx, cz + dz), g)

    def anchor_near(wx, wz):
        for (ax, az, at) in giants:
            if abs(wx - ax) <= 1 and abs(wz - az) <= 1:
                return (ax, az)
        return None

    pts = sorted(log_columns)
    bad = 0
    hard = 0
    grove = 0
    near_only = 0
    samples = []
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            dx = pts[j][0] - pts[i][0]
            if dx > 2:
                break
            dz = pts[j][1] - pts[i][1]
            if 0 < math.hypot(dx, dz) < 2.5:
                ri = log_cols_y[pts[i]]
                rj = log_cols_y[pts[j]]
                if max(ri[2], rj[2]) > min(ri[1], rj[1]):
                    near_only += 1  # рядом, но стволы на разных уровнях (уклон)
                    continue
                gi = giant_groups.get(pts[i], zone_gid.get(pts[i]))
                gj = giant_groups.get(pts[j], zone_gid.get(pts[j]))
                if gi is not None and gi == gj:
                    continue  # ноги одного героя
                if gi is not None and gj is not None:
                    ai = anchor_near(*pts[i])
                    aj = anchor_near(*pts[j])
                    if ai and aj and abs(ai[0] - aj[0]) <= 2 and abs(ai[1] - aj[1]) <= 2:
                        grove += 1  # смежные гиганты из разных чанков — роща
                        continue
                bad += 1
                if math.hypot(dx, dz) < 2.0:
                    hard += 1
                if len(samples) < 8:
                    samples.append((pts[i], pts[j], dx, dz,
                                    col_biomes.get(pts[i], '?').split(':')[-1],
                                    col_biomes.get(pts[j], '?').split(':')[-1],
                                    gi, gj))
    print('true overlaps (<2.5, стволы пересекаются по высоте, не одна роща):', bad,
          '(%.1f%% от trunk-колонок, ориентир <=1%%)' % (100.0 * bad / max(1, len(pts))))
    print('   из них жёстких d<2.0 (деревья реально вплотную):', hard,
          '(%.2f%%)' % (100.0 * hard / max(1, len(pts))))
    print('   мягкие 2.0<=d<2.5 (граница порога метрики):', bad - hard)
    print('смежные ноги разных гигантов (роща, ограничение per-chank 1.20.1):', grove)
    print('рядом, но без пересечения по высоте (склоны):', near_only)
    for s in samples:
        print('   bad pair', s[0], s[1], 'd=(%d,%d)' % (s[2], s[3]), s[4], s[5], 'gids', s[6], s[7])
    print('heightmap-проверка: bushes near giants:',
          sum(1 for c in bushes if giant_groups.get((c[0], c[1])) is not None))


if __name__ == '__main__':
    main()
