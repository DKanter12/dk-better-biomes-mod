#!/usr/bin/env python3
"""Волна 12: проверка водопадов и вулкана по сгенерированному run/world (anvil).

Метрики:
1. ВОДОПАДЫ: колонки с вертикальным run'ом воды >= 4 блоков, у которых верх воды
   на Y >= 70 (горы, выше уровня моря 62) и над верхом воздух (открытое небо),
   а под низом не воздух. Биом колонки — горный (windswept*/meadow/grove/
   snowy_slopes/*_peaks). Ваниль такие колонки на поверхности гор не генерирует
   (базовая метрика «до» = 0 по построению), поэтому счётчик «после» — число
   водопадов мода в просканированных чанках.
2. ВУЛКАН: чанки с большим числом basalt/blackstone/magma/lava (порог 200) —
   кандидаты на конус; колонки basalt-подобных >= 8 вертикально — тело конуса.

Использование: python tools/w12_check.py [world_dir]
"""
import gzip
import math
import os
import struct
import sys
import zlib

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MOUNTAIN_BIOMES = {
    "minecraft:windswept_hills", "minecraft:windswept_gravelly_hills",
    "minecraft:windswept_forest", "minecraft:meadow", "minecraft:grove",
    "minecraft:snowy_slopes", "minecraft:jagged_peaks",
    "minecraft:frozen_peaks", "minecraft:stony_peaks",
    # волна 13: собственные горные биомы мода (водопады в green/rocky/snowy)
    "betterbiomes:green_mountains", "betterbiomes:rocky_mountains",
    "betterbiomes:snowy_mountains", "betterbiomes:volcanic_mountains",
}
# basalt/blackstone в оверворлде естественно НЕ генерируются — однозначный маркер
# вулкана. magma/lava — генерируются (подземные озёра/аквиферы), поэтому в
# детекции конуса НЕ участвуют (учитываются только в справочном счётчике).
VOLCANIC = {"minecraft:basalt", "minecraft:blackstone",
            "minecraft:polished_basalt", "minecraft:smooth_basalt"}
EXTRA_COUNT = {"minecraft:magma_block", "minecraft:lava",
               "minecraft:deepslate_gold_ore", "minecraft:deepslate_redstone_ore"}

# ---------------------------------------------------------------- NBT reader
TAG_END, TAG_BYTE, TAG_SHORT, TAG_INT, TAG_LONG, TAG_FLOAT, TAG_DOUBLE, \
    TAG_BYTE_ARRAY, TAG_STRING, TAG_LIST, TAG_COMPOUND, TAG_INT_ARRAY, \
    TAG_LONG_ARRAY = range(13)


def read_payload(buf, p, t):
    if t == TAG_BYTE:
        return struct.unpack_from(">b", buf, p)[0], p + 1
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
    if t == TAG_BYTE_ARRAY:
        n = struct.unpack_from(">i", buf, p)[0]
        return buf[p + 4:p + 4 + n], p + 4 + n
    if t == TAG_STRING:
        n = struct.unpack_from(">H", buf, p)[0]
        return buf[p + 2:p + 2 + n].decode("utf-8", "replace"), p + 2 + n
    if t == TAG_LIST:
        et = buf[p]
        n = struct.unpack_from(">i", buf, p + 1)[0]
        p += 5
        out = []
        for _ in range(n):
            v, p = read_payload(buf, p, et)
            out.append(v)
        return out, p
    if t == TAG_COMPOUND:
        out = {}
        while True:
            et = buf[p]
            p += 1
            if et == TAG_END:
                return out, p
            n = struct.unpack_from(">H", buf, p)[0]
            name = buf[p + 2:p + 2 + n].decode("utf-8", "replace")
            p += 2 + n
            v, p = read_payload(buf, p, et)
            out[name] = v
    if t == TAG_INT_ARRAY:
        n = struct.unpack_from(">i", buf, p)[0]
        return list(struct.unpack_from(">%di" % n, buf, p + 4)), p + 4 + 4 * n
    if t == TAG_LONG_ARRAY:
        n = struct.unpack_from(">i", buf, p)[0]
        return list(struct.unpack_from(">%dq" % n, buf, p + 4)), p + 4 + 8 * n
    raise ValueError(f"tag {t}")


def read_nbt(buf):
    t = buf[0]
    n = struct.unpack_from(">H", buf, 1)[0]
    p = 3 + n
    v, _ = read_payload(buf, p, t)
    return v


# ---------------------------------------------------------------- anvil

def iter_chunks(region_dir):
    for fn in sorted(os.listdir(region_dir)):
        if not fn.endswith(".mca"):
            continue
        _, rx, rz, _ = fn.split(".")
        rx, rz = int(rx), int(rz)
        try:
            with open(os.path.join(region_dir, fn), "rb") as f:
                data = f.read()
        except OSError:
            continue  # файл исчез/недоступен (мир мог писаться параллельно)
        if len(data) < 8192:
            continue  # пустой/обрезанный region-файл
        for ci in range(1024):
            off = struct.unpack_from(">I", data, ci * 4)[0] >> 8
            if off == 0:
                continue
            start = off * 4096
            ln = struct.unpack_from(">i", data, start)[0]
            comp = data[start + 4]
            raw = data[start + 5:start + 4 + ln]
            if comp == 2:
                raw = zlib.decompress(raw)
            elif comp == 3:
                raw = gzip.decompress(raw)
            elif comp == 1:
                continue  # не должно встречаться
            cx = rx * 32 + ci % 32
            cz = rz * 32 + ci // 32
            yield cx, cz, read_nbt(raw)


def unpack_states(section, key, min_bits):
    """Palette-контейнер секции -> (get(x,y,z)->name) для блоков/биомов.

    1.20.1: block_states.palette — list of {Name,Properties?}; biomes.palette —
    list of СТРОК (id биома) — проверено по сырым байтам чанка.
    """
    cont = section.get(key)
    if cont is None:
        return None
    palette = [(e if isinstance(e, str) else e.get("Name", "?"))
               for e in cont.get("palette", [])]
    data = cont.get("data")
    if data is None:
        name = palette[0] if palette else "minecraft:air"
        return lambda x, y, z: name
    # bits per entry: минимальные, согласованные с длиной data-массива
    # (1.18+: long'и не разделяются между записями, per_long = 64 // bits)
    bits = None
    for b in range(min_bits, 9):
        per = 64 // b
        longs = -(-64 // per)
        if longs == len(data) and (1 << b) >= len(palette):
            bits = b
            break
    if bits is None:
        bits = max(min_bits, math.ceil(math.log2(len(palette))) if len(palette) > 1 else 1)
    per_long = 64 // bits
    mask = (1 << bits) - 1

    def get(x, y, z):
        idx = (y & 15) * 256 + (z & 15) * 16 + (x & 15) if key == "block_states" else \
            ((y & 15) >> 2) * 16 + ((z & 15) >> 2) * 4 + ((x & 15) >> 2)
        li = idx // per_long
        si = (idx % per_long) * bits
        if li >= len(data):
            return palette[0]
        return palette[(data[li] >> si) & mask]

    return get


def main():
    world = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "run", "world")
    region_dir = os.path.join(world, "region")
    if not os.path.isdir(region_dir):
        print(f"нет {region_dir}")
        return

    chunks = 0
    falls = []          # (x, yTop, z, runLen, biome)
    volcanic_chunks = []  # (cx, cz, counts)
    tall_volcanic_cols = 0

    for cx, cz, nbt in iter_chunks(region_dir):
        chunks += 1
        sections = {s["Y"]: s for s in nbt.get("sections", []) if "block_states" in s or "biomes" in s}
        volc_count = 0
        # колонки: кэш (x,z) -> [(y, name)] только для секций с водой/вулканитами
        cols = {}
        for sy, s in sections.items():
            get = unpack_states(s, "block_states", 4)
            bio = unpack_states(s, "biomes", 1)
            if get is None:
                continue
            base_y = sy * 16
            for lx in range(16):
                for lz in range(16):
                    col = None
                    for ly in range(16):
                        name = get(lx, ly, lz)
                        if name == "minecraft:water" or name in VOLCANIC:
                            if col is None:
                                col = cols.setdefault((lx, lz), [])
                            col.append((base_y + ly, name, bio, s, lx, lz))
                            if name in VOLCANIC:
                                volc_count += 1
        # анализ колонок
        for (lx, lz), entries in cols.items():
            entries.sort()
            # вулканическая колонка >= 8 подряд
            run = 1
            for i in range(1, len(entries)):
                if entries[i][0] == entries[i - 1][0] + 1 and entries[i][1] in VOLCANIC and entries[i - 1][1] in VOLCANIC:
                    run += 1
                    if run == 8:
                        tall_volcanic_cols += 1
                else:
                    run = 1
            # водяные run'ы
            i = 0
            while i < len(entries):
                if entries[i][1] != "minecraft:water":
                    i += 1
                    continue
                j = i
                while (j + 1 < len(entries) and entries[j + 1][1] == "minecraft:water"
                       and entries[j + 1][0] == entries[j][0] + 1):
                    j += 1
                top_y = entries[j][0]
                run_len = top_y - entries[i][0] + 1
                if run_len >= 4 and top_y >= 70:
                    y, name, bio, s, bx, bz = entries[j]
                    ny = y + 1
                    ns = sections.get(ny // 16)
                    above = unpack_states(ns, "block_states", 4)(bx, ny % 16, bz) if ns else "?"
                    biome_name = bio(bx, y % 16, bz) if bio else "?"
                    if above in ("minecraft:air", "minecraft:cave_air") and biome_name in MOUNTAIN_BIOMES:
                        wx = cx * 16 + lx
                        wz = cz * 16 + lz
                        falls.append((wx, top_y, wz, run_len, biome_name))
                i = j + 1
        if volc_count >= 200:
            volcanic_chunks.append((cx, cz, volc_count))

    print(f"чанков просканировано: {chunks}")
    print(f"ВОДОПАДЫ (water-run>=4, верх>=70, открытое небо, горный биом): {len(falls)}")
    for f in sorted(falls, key=lambda t: -t[3])[:40]:
        print(f"  x={f[0]} y={f[1]} z={f[2]} run={f[3]} biome={f[4]}")
    print(f"ВУЛКАН: чанков с volcanic-блоками>=200: {len(volcanic_chunks)}")
    for c in volcanic_chunks[:20]:
        print(f"  chunk {c[0]},{c[1]} (block {c[0]*16}..{c[0]*16+15}, {c[1]*16}..{c[1]*16+15}) volcanic={c[2]}")
    print(f"ВУЛКАН: колонок volcanic>=8 подряд: {tall_volcanic_cols}")


if __name__ == "__main__":
    main()
