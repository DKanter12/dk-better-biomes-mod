#!/usr/bin/env python3
"""АГЕНТ-МОБИСТ волны 11 (tools/w11_cow): buttercup_cow_v4 — УБОРКА плоских лютиков.

Основание: лютики теперь ОБЪЁМНЫЕ — их рисует ButtercupFlowerLayer
(client/entity) реальными block-моделями через renderSingleBlock, как ванильный
MushroomCowMushroomLayer рисует грибы муушрума (в 1.20.1 грибы НЕ запечены в
текстуру — w9_cow/PALETTES.md §5). Значит пиксельные цветы на UV-развёртке
больше не нужны и должны быть заменены чистой шерстью.

Алгоритм (механический, без процедурной случайности):
  база  = tools/w9_redo/out/buttercup_cow_v3.png (== текущая src-текстура, hash EE2B87B0...);
  для каждого непрозрачного px, тон которого входит в ЦВЕТОЧНОЕ множество
  (все тона лютика: старый src-лютик + новый мировой buttercup_v2 + промежуточные
  из ТЗ волны 11), заменить тон на ШЕРСТЯНОЙ по карте w9_cow/PALETTES.md §3:
  взять ТОТ ЖЕ пиксель из ванильной cow.png (tools/w9_cow/ref/cow.png) и
  применить маппинг brown->yellow (шерсть/пятна):
      #443626->#D9BE6A  #3F3024->#B99B4F  #352A1F->#8F7639
      #B3B3B3->#EBDCA6  #A1A1A1->#D9C68E  #818181->#B9A871
  (w9_redo/gen.py гарантировал, что все 42 цветочных px стоят на ванильных
  шерстяных/пятнистых тонах WOOL_KEEP — assert ниже это перепроверяет).

Выход: out/buttercup_cow_v4.png; compare/cow_v4.png ([v3 | v4] x4 nearest);
копия v4 -> src/main/resources/assets/betterbiomes/textures/entity/cow/buttercup_cow.png;
build.log.
"""
import hashlib
import os
from collections import Counter
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
CMP = os.path.join(HERE, "compare")
ROOT = os.path.dirname(TOOLS)

V3 = os.path.join(TOOLS, "w9_redo", "out", "buttercup_cow_v3.png")
COW = os.path.join(TOOLS, "w9_cow", "ref", "cow.png")
BUTTERCUP = os.path.join(ROOT, "src", "main", "resources", "assets", "betterbiomes",
                         "textures", "block", "buttercup.png")
SRC_COW_TEX = os.path.join(ROOT, "src", "main", "resources", "assets", "betterbiomes",
                           "textures", "entity", "cow", "buttercup_cow.png")

LOG = []


def log(s=""):
    LOG.append(s)
    print(s)


def hx(rgb):
    return "#%02X%02X%02X" % (rgb[0], rgb[1], rgb[2])


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# ---------------------------------------------------------------------------
# ЦВЕТОЧНОЕ множество: все тона лютика (старые src, новые мировые buttercup_v2,
# промежуточные из ТЗ волны 11 — «и ближайшие из PALETTES.md агента №4»).
# ---------------------------------------------------------------------------
FLOWER_TONES = {
    # старый src-лютик (w9_cow/PALETTES.md §4):
    (0xFB, 0xE4, 0x7A), (0xF4, 0xD0, 0x3C), (0xC8, 0x8A, 0x1C), (0x57, 0xA0, 0x2C),
    # новый мировой лютик buttercup_v2 (= фактическая палитра block/buttercup.png):
    (0xFF, 0xEC, 0x4F), (0xFE, 0xD6, 0x39), (0xBD, 0x6A, 0x22), (0x17, 0x7C, 0x04),
    (0x4A, 0x8F, 0x28), (0xF1, 0x9D, 0x25),
    # дополнительные «ближайшие» из ТЗ волны 11:
    (0xE8, 0xB8, 0x30),
}

# Карта шерсти brown->yellow (w9_cow/PALETTES.md §3, только шерсть/пятна).
WOOL_MAP = {
    (0x44, 0x36, 0x26): (0xD9, 0xBE, 0x6A),  # шерсть база
    (0x3F, 0x30, 0x24): (0xB9, 0x9B, 0x4F),  # шерсть тень
    (0x35, 0x2A, 0x1F): (0x8F, 0x76, 0x39),  # шерсть глубокая тень
    (0xB3, 0xB3, 0xB3): (0xEB, 0xDC, 0xA6),  # пятно светлое / крем
    (0xA1, 0xA1, 0xA1): (0xD9, 0xC6, 0x8E),  # пятно среднее
    (0x81, 0x81, 0x81): (0xB9, 0xA8, 0x71),  # пятно теневое
}


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(CMP, exist_ok=True)
    log("=" * 78)
    log("buttercup_cow_v4: уборка плоских лютиков (объёмные — в ButtercupFlowerLayer)")
    log("=" * 78)

    v3 = Image.open(V3).convert("RGBA")
    cow = Image.open(COW).convert("RGBA")
    assert v3.size == (64, 32) and cow.size == (64, 32)
    log("база v3: %s" % V3)
    log("sha256 v3   = %s" % sha256(V3))
    log("sha256 src  = %s (%s)" % (sha256(SRC_COW_TEX),
                                     "совпадает — src == v3" if sha256(SRC_COW_TEX) == sha256(V3) else "НЕ совпадает!"))

    # палитра мирового лютика — убедиться, что FLOWER_TONES её покрывает
    bc = Image.open(BUTTERCUP).convert("RGBA")
    bcpx = bc.load()
    bc_tones = {bcpx[x, y][:3] for y in range(16) for x in range(16) if bcpx[x, y][3] == 255}
    assert bc_tones <= FLOWER_TONES, "палитра block/buttercup.png не покрыта: %s" % sorted(map(hx, bc_tones - FLOWER_TONES))
    log("палитра block/buttercup.png: %s — покрыта FLOWER_TONES OK" % " ".join(hx(t) for t in sorted(bc_tones)))

    v3px, cpx = v3.load(), cow.load()
    v4 = v3.copy()
    v4px = v4.load()

    replaced = Counter()   # (flower tone -> wool tone) -> n
    positions = []
    for y in range(32):
        for x in range(64):
            r, g, b, a = v3px[x, y]
            if a == 0:
                continue
            t = (r, g, b)
            if t not in FLOWER_TONES:
                continue
            van = cpx[x, y]
            assert van[3] == 255, "цветочный px (%d,%d) на прозрачном ванильном" % (x, y)
            vt = van[:3]
            assert vt in WOOL_MAP, "цветочный px (%d,%d) на не-шерстяном ванильном тоне %s" % (x, y, hx(vt))
            new = WOOL_MAP[vt]
            v4px[x, y] = new + (255,)
            replaced[(t, vt, new)] += 1
            positions.append((x, y))

    total = sum(replaced.values())
    log("")
    log("перекрашено цветочных px: %d (ожидалось 42 — раскладка v2/v3)" % total)
    assert total == 42, "цветов %d != 42" % total
    log("  цветочный тон -> ваниль под px -> шерстяной тон v4   px")
    for (t, vt, new), n in sorted(replaced.items(), key=lambda kv: -kv[1]):
        log("  %s -> %s -> %s   %2d" % (hx(t), hx(vt), hx(new), n))
    log("")
    log("позиции (%d): %s" % (len(positions), " ".join("(%d,%d)" % p for p in positions)))

    # ---------------- валидация v4 ----------------
    log("")
    log("валидация buttercup_cow_v4:")
    tones = Counter()
    leftover = []
    for y in range(32):
        for x in range(64):
            r, g, b, a = v4px[x, y]
            assert a in (0, 255), "альфа не бинарна в (%d,%d)" % (x, y)
            assert (a == 255) == (cpx[x, y][3] == 255), "альфа-маска != cow.png в (%d,%d)" % (x, y)
            if a == 255:
                t = (r, g, b)
                tones[t] += 1
                if t in FLOWER_TONES:
                    leftover.append((x, y))
    assert not leftover, "остались цветочные тона: %s" % leftover[:8]
    log("  размер 64x32 OK; альфа бинарна OK; альфа-маска == cow.png OK")
    log("  цветочных тонов не осталось: OK")

    # diff v3->v4 = ровно цветочные позиции
    d = [(x, y) for y in range(32) for x in range(64) if v3px[x, y] != v4px[x, y]]
    assert set(d) == set(positions), "diff v3->v4 шире цветов!"
    log("  diff v3->v4: %d px = ровно позиции цветов, ничего сверх OK" % len(d))

    # тона v4 = шерсть/пятна (жёлтая схема) + ванильные restore-регионы v3
    wool_new = set(WOOL_MAP.values())
    log("  тона (%d): %s" % (len(tones), " ".join("%s x%d" % (hx(t), n) for t, n in tones.most_common())))
    n_wool = sum(n for t, n in tones.items() if t in wool_new)
    log("  из них жёлтая шерсть/пятна: %d px" % n_wool)

    def chroma(rgb):
        return (max(rgb) - min(rgb)) / 255.0
    worst = max((chroma(t), t) for t in tones)
    log("  chroma max = %.3f (%s) <= 0.45 OK" % (worst[0], hx(worst[1])))
    assert worst[0] <= 0.45

    out_v4 = os.path.join(OUT, "buttercup_cow_v4.png")
    v4.save(out_v4)
    log("")
    log("сохранено: %s (sha256 %s)" % (out_v4, sha256(out_v4)))

    # копия в src (территория задачи разрешает)
    v4.save(SRC_COW_TEX)
    log("скопировано в src: %s (sha256 %s)" % (SRC_COW_TEX, sha256(SRC_COW_TEX)))

    # ---------------- compare/cow_v4.png: [v3 | v4] z4 ----------------
    Z, m, gap = 4, 8, 8
    w, h = 64 * Z, 32 * Z
    sheet = Image.new("RGBA", (m * 2 + w * 2 + gap, m * 2 + h), (0x20, 0x20, 0x20, 255))
    for i, im in enumerate((v3, v4)):
        big = im.resize((w, h), Image.NEAREST)
        sheet.paste(big, (m + i * (w + gap), m), big)
    sheet.save(os.path.join(CMP, "cow_v4.png"))
    log("compare/cow_v4.png: [v3 | v4] x4 nearest, тёмный фон")

    with open(os.path.join(HERE, "build.log"), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")
    print("\nOK: out/buttercup_cow_v4.png, compare/cow_v4.png, src-копия")


if __name__ == "__main__":
    main()
