#!/usr/bin/env python3
"""Волна 12 (ЗАДАЧА Б): программная генерация structure NBT вулкана.

Конус ~48x40x48 из basalt/blackstone слоями с шумными краями, кратер-чаша с
лавовым озером, 2-3 лавовых потёка по склону, вкрапления magma_block, осыпь у
основания, редкие жилы deepslate_gold_ore / deepslate_redstone_ore в теле конуса.

NBT РАЗРЕЖЁННЫЙ: в списке blocks только блоки самого конуса (ни air, ни
structure_void). Проверено по StructureTemplate.placeInWorld (1.20.1): он ставит
КАЖДЫЙ блок из списка (air в списке вырубил бы ландшафт вокруг конуса), а
ванизные structure-блоки сохраняют шаблоны, пропуская structure_void позиции —
т.е. отсутствующая в списке позиция = «не трогать мир».

Формат сверен с ванильным data/minecraft/structures/igloo/top.nbt:
root{ size:[3 ints], entities:[], blocks:[{pos:[3],state:int}], palette:[{Name,Properties?}], DataVersion:3465 }, gzip.

Запуск: python tools/w12_make_volcano_nbt.py
Выход: src/main/resources/data/betterbiomes/structures/volcano.nbt
"""
import gzip
import math
import os
import random
import struct

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "src", "main", "resources", "data", "betterbiomes",
                   "structures", "volcano.nbt")

DATA_VERSION = 3465  # 1.20.1 (сверено с igloo/top.nbt)
SIZE = (48, 40, 48)
CX, CZ = 24.0, 24.0          # центр конуса (локальные координаты)
H = 28                        # высота конуса до кромки кратера
RB = 21.0                     # радиус основания
RT = 8.0                      # радиус верха (у кратера)
RC = 5.6                      # радиус кратерной чаши
FLOOR_Y = 22                  # дно кратера (лавовое озеро)
LAVA_R = 3.6                  # радиус лавового озера
SEED = 20261212

# ---------------------------------------------------------------- NBT writer

TAG_END, TAG_BYTE, TAG_SHORT, TAG_INT, TAG_LONG, TAG_FLOAT, TAG_DOUBLE, \
    TAG_BYTE_ARRAY, TAG_STRING, TAG_LIST, TAG_COMPOUND, TAG_INT_ARRAY, \
    TAG_LONG_ARRAY = range(13)


def _name(s):
    b = s.encode("utf-8")
    return struct.pack(">H", len(b)) + b


def _payload(tag, val):
    if tag == TAG_INT:
        return struct.pack(">i", val)
    if tag == TAG_STRING:
        b = val.encode("utf-8")
        return struct.pack(">H", len(b)) + b
    if tag == TAG_LIST:
        et, items = val
        out = struct.pack(">Bi", et, len(items))
        for it in items:
            out += _payload(et, it)
        return out
    if tag == TAG_COMPOUND:
        out = b""
        for k, (t, v) in val.items():
            out += bytes([t]) + _name(k) + _payload(t, v)
        return out + b"\x00"
    raise ValueError(tag)


def write_nbt(path, root_name, compound):
    data = bytes([TAG_COMPOUND]) + _name(root_name) + _payload(TAG_COMPOUND, compound)
    with gzip.open(path, "wb") as f:
        f.write(data)


# ---------------------------------------------------------------- шум (детерминированный)

def hash01(x, y, z, salt=0):
    """Детерминированный псевдослучай 0..1 по целочисленной позиции."""
    h = (x * 374761393 + y * 668265263 + z * 2147483647 + salt * 982451653) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0x7FFFFFFF) / 0x7FFFFFFF


# ---------------------------------------------------------------- палитра

PALETTE = [
    ("minecraft:basalt", {"axis": "y"}),
    ("minecraft:blackstone", None),
    ("minecraft:magma_block", None),
    ("minecraft:lava", {"level": "0"}),
    ("minecraft:deepslate_gold_ore", None),
    ("minecraft:deepslate_redstone_ore", None),
]
BASALT, BLACKSTONE, MAGMA, LAVA, GOLD_ORE, REDSTONE_ORE = range(6)


def main():
    rng = random.Random(SEED)

    # Лепестки края (угловые гармоники) — «шумные края» конуса.
    lobes = [(rng.uniform(0.8, 1.6), rng.choice([2, 3, 5]), rng.uniform(0, 6.283))
             for _ in range(3)]
    rim_lobe = (rng.uniform(0.5, 1.0), 4, rng.uniform(0, 6.283))

    def edge_lobe(theta):
        return sum(a * math.sin(k * theta + p) for a, k, p in lobes)

    def rim_lobe_f(theta):
        a, k, p = rim_lobe
        return a * math.sin(k * theta + p)

    blocks = {}  # (x,y,z) -> state id

    def put(x, y, z, state):
        if 0 <= x < SIZE[0] and 0 <= y < SIZE[1] and 0 <= z < SIZE[2]:
            blocks[(x, y, z)] = state

    def surface_material(x, y, z, top):
        """Слоистый склон: basalt/blackstone чередованием слоями с шумными краями."""
        band = (y + int(hash01(x, 0, z, 7) * 3)) % 6
        if band < 3:
            return BASALT
        return BLACKSTONE

    for x in range(SIZE[0]):
        for z in range(SIZE[2]):
            dx, dz = x + 0.5 - CX, z + 0.5 - CZ
            d = math.hypot(dx, dz)
            theta = math.atan2(dz, dx)

            r_eff = RB + edge_lobe(theta) + (hash01(x, 0, z, 11) - 0.5) * 2.0
            if d > r_eff + 2.6:
                continue

            # --- осыпь у основания (кольцо вокруг конуса)
            if d > r_eff - 0.5:
                if d <= r_eff + 2.4 and hash01(x, 1, z, 13) < 0.55:
                    put(x, 0, z, MAGMA if hash01(x, 2, z, 17) < 0.10 else BLACKSTONE)
                    if hash01(x, 3, z, 19) < 0.25:
                        put(x, 1, z, BLACKSTONE)
                continue

            # --- высота колонки
            if d < RC + rim_lobe_f(theta) * 0.5:
                # кратерная чаша: от дна FLOOR_Y к кромке
                t = max(0.0, d / RC)
                rim_y = H + 1 + round(rim_lobe_f(theta) + (hash01(x, 4, z, 23) - 0.5) * 2.0)
                top_y = int(FLOOR_Y + (rim_y - FLOOR_Y) * (t ** 1.4))
                if d <= LAVA_R:
                    top_y = FLOOR_Y  # плоское дно озера
            else:
                top_y = int(round(H * (r_eff - d) / (r_eff - RT)))
                top_y = max(1, min(H + 1, top_y + (1 if hash01(x, 5, z, 29) < 0.35 else 0)
                                   - (1 if hash01(x, 6, z, 31) < 0.35 else 0)))

            # --- заполнение колонки
            for y in range(0, top_y + 1):
                if d <= LAVA_R and y == FLOOR_Y:
                    put(x, y, z, LAVA)  # лавовое озеро
                elif d <= LAVA_R and y == FLOOR_Y - 1:
                    put(x, y, z, MAGMA if hash01(x, y, z, 37) < 0.35 else BLACKSTONE)
                elif d <= LAVA_R:
                    put(x, y, z, BLACKSTONE)
                elif y > top_y - 5:
                    put(x, y, z, surface_material(x, y, z, top_y))
                else:
                    # тело конуса: в основном blackstone, ~12% basalt, у кратера magma
                    r = hash01(x, y, z, 41)
                    if y > H - 7 and d < RC + 2.5 and r < 0.10:
                        put(x, y, z, MAGMA)  # редкие вкрапления у жерла
                    elif r < 0.12:
                        put(x, y, z, BASALT)
                    else:
                        put(x, y, z, BLACKSTONE)

    # --- лавовые потёки по склону (2-3 шт): от озера через кромку и вниз
    n_flows = rng.choice([2, 3])
    for fi in range(n_flows):
        theta = rng.uniform(0, 2 * math.pi)
        length = rng.randint(5, 12)
        drift = rng.uniform(-0.10, 0.10)
        r = LAVA_R - 1.0
        r_end = RT + length
        while r <= r_end:
            theta += drift * rng.uniform(0.4, 1.4)
            x = int(CX + r * math.cos(theta))
            z = int(CZ + r * math.sin(theta))
            dx, dz = x + 0.5 - CX, z + 0.5 - CZ
            d = math.hypot(dx, dz)
            if d > RB + 2.4:
                break
            # верхний блок колонки в этой точке → заменить лавой (канал стока)
            col_top = max((y for (xx, y, zz) in blocks if xx == x and zz == z), default=None)
            if col_top is not None and col_top > 0:
                put(x, col_top, z, LAVA)
            r += 1.0

    # --- редкие жилы в теле конуса: 4-6 позиций gold/redstone
    n_veins = rng.randint(4, 6)
    for _ in range(n_veins):
        theta = rng.uniform(0, 2 * math.pi)
        y = rng.randint(4, 20)
        r_max = max(2.0, RB * (1 - y / H) - 3.0)
        r = rng.uniform(3.0, r_max)
        x = int(CX + r * math.cos(theta))
        z = int(CZ + r * math.sin(theta))
        state = GOLD_ORE if rng.random() < 0.5 else REDSTONE_ORE
        for (ox, oy, oz) in [(0, 0, 0), (rng.choice([-1, 0, 1]), rng.choice([-1, 0, 1]), 0)]:
            if (x + ox, y + oy, z + oz) in blocks and blocks[(x + ox, y + oy, z + oz)] != LAVA:
                blocks[(x + ox, y + oy, z + oz)] = state

    # ---------------------------------------------------------------- сборка NBT
    palette_nbt = []
    for name, props in PALETTE:
        entry = {"Name": (TAG_STRING, name)}
        if props:
            entry["Properties"] = (TAG_COMPOUND,
                                   {k: (TAG_STRING, v) for k, v in props.items()})
        palette_nbt.append(entry)

    blocks_nbt = []
    for (x, y, z) in sorted(blocks, key=lambda p: (p[1], p[0], p[2])):
        blocks_nbt.append({
            "pos": (TAG_LIST, (TAG_INT, [x, y, z])),
            "state": (TAG_INT, blocks[(x, y, z)]),
        })

    root = {
        "size": (TAG_LIST, (TAG_INT, list(SIZE))),
        "entities": (TAG_LIST, (TAG_END, [])),
        "blocks": (TAG_LIST, (TAG_COMPOUND, blocks_nbt)),
        "palette": (TAG_LIST, (TAG_COMPOUND, palette_nbt)),
        "DataVersion": (TAG_INT, DATA_VERSION),
    }

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    write_nbt(OUT, "", root)

    counts = {}
    for s in blocks.values():
        counts[PALETTE[s][0]] = counts.get(PALETTE[s][0], 0) + 1
    print(f"written: {OUT}")
    print(f"size={SIZE} blocks={len(blocks)}")
    for k in sorted(counts):
        print(f"  {k}: {counts[k]}")
    ymax = max(y for (_, y, _) in blocks)
    print(f"max y={ymax} (template height {SIZE[1]})")


if __name__ == "__main__":
    main()
