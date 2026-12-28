#!/usr/bin/env python3
"""Смоук-тест генерации betterbiomes БЕЗ клиента.

1. Читает run/world (anvil region), находит спавн из level.dat.
2. Рендерит top-down PNG (цвет по верхнему непрозрачному блоку, имитация biome-tint).
3. Считает presence всех блоков мода.
4. Проверяет деревья: колонны дубовых брёвен >=4 не должны стоять ближе 3 блоков
   друг к другу (то есть деревья не спавнятся друг на друге).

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
    "minecraft:dandelion": (0xD8, 0xC0, 0x3A),
    "minecraft:oxeye_daisy": (0xDD, 0xDD, 0xC8),
    "minecraft:azure_bluet": (0xC8, 0xB0, 0xA0),
    "minecraft:allium": (0xB0, 0x60, 0xD0),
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
    "betterbiomes:oak_roots": (0x77, 0x60, 0x40),
}

BB_BLOCKS = set(k for k in BLOCK_COLORS if k.startswith("betterbiomes:"))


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
    total_cols = 0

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
                    if top:
                        surfaces[(wx, wz)] = top[0]
                    run = best = 0
                    for sec in sections:
                        for by in range(16):
                            names = palette_indices(sec, bx, by, bz)
                            n = names[0] if names else 'minecraft:air'
                            counts_abs[n] += 1
                            if n == 'minecraft:oak_log':
                                run += 1
                                best = max(best, run)
                            else:
                                run = 0
                    if best >= 4:
                        log_columns.append((wx, wz))

    print('columns scanned:', total_cols, ' surface px:', len(surfaces))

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
    pts = sorted(log_columns)
    bad = 0
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            dx = pts[j][0] - pts[i][0]
            if dx > 2:
                break
            dz = pts[j][1] - pts[i][1]
            if 0 < math.hypot(dx, dz) < 2.5:
                bad += 1
    print('pairs closer than 2.5 blocks:', bad)


if __name__ == '__main__':
    main()
