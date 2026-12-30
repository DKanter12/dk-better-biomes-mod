#!/usr/bin/env python3
"""АГЕНТ №2 (w9_blocks). Извлечение ванильных оригиналов из clientOnly jar в ref/
и анализ их палитр (точные hex + ASCII-дампы для изучения пиксель-групп).
Только запись/чтение/анализ — никакой процедурной генерации дизайна."""
import os
import struct
import zipfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)                      # tools/
ROOT = os.path.dirname(BASE)                      # репозиторий
REF = os.path.join(HERE, "ref")
JAR = os.path.join(
    ROOT, ".gradle", "loom-cache", "minecraftMaven", "net", "minecraft",
    "minecraft-clientOnly-b7a764897f",
    "1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2",
    "minecraft-clientOnly-b7a764897f-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar")

WANT = [
    "block/dirt.png",
    "block/coarse_dirt.png",
    "block/rooted_dirt.png",
    "block/podzol_top.png",
    "block/gravel.png",
    "block/stone.png",
    "block/oak_leaves.png",
    # moss_carpet в 1.20.1 не имеет своей текстуры — модель ссылается на block/moss_block
    "block/moss_block.png",
    "block/pink_petals.png",
    "block/dirt_path_top.png",
    # дополнительные референсы (палитры цветочков и зелени куста)
    "block/sweet_berry_bush_stage2.png",
    "block/sweet_berry_bush_stage3.png",
    "block/dandelion.png",
    "block/oxeye_daisy.png",
    "block/grass_block_top.png",
]


def read_png(path):
    with open(path, "rb") as f:
        data = f.read()
    pos = 8
    idat = b""
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        if ctype == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", chunk[:10])
        elif ctype == b"IDAT":
            idat += chunk
        pos += 12 + length
    raw = zlib.decompress(idat)
    ch = 4 if ct == 6 else 3
    stride = w * ch
    px = [[(0, 0, 0, 0)] * w for _ in range(h)]
    prev = bytearray(stride)
    i = 0
    for y in range(h):
        filt = raw[i]
        i += 1
        line = bytearray(raw[i:i + stride])
        i += stride
        if filt == 1:
            for x in range(ch, stride):
                line[x] = (line[x] + line[x - ch]) & 255
        elif filt == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif filt == 3:
            for x in range(stride):
                a = line[x - ch] if x >= ch else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif filt == 4:
            for x in range(stride):
                a = line[x - ch] if x >= ch else 0
                b = prev[x]
                c = prev[x - ch] if x >= ch else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        for x in range(w):
            a = line[x * ch + 3] if ch == 4 else 255
            px[y][x] = (line[x * ch], line[x * ch + 1], line[x * ch + 2], a)
    return w, h, px


def hx(c):
    return "#%02X%02X%02X" % (c[0], c[1], c[2])


def analyze(name, path, out):
    w, h, px = read_png(path)
    counts = {}
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[y][x]
            if a > 0:
                counts[(r, g, b)] = counts.get((r, g, b), 0) + 1
    order = sorted(counts.items(), key=lambda kv: -kv[1])
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!?"
    out.append("%s (%dx%d, %d тонов непрозрачных)" % (name, w, h, len(order)))
    out.append("  палитра (тон=буква, кол-во px):")
    for i, (c, n) in enumerate(order):
        L = letters[i] if i < len(letters) else "*"
        out.append("    %s %s  x%-4d %s" % (L, hx(c), n, c))
    out.append("  ASCII-дамп (буква = тон по частоте, * = редкие тона вне алфавита):")
    for y in range(h):
        row = ""
        for x in range(w):
            r, g, b, a = px[y][x]
            if a == 0:
                row += "."
            else:
                key = (r, g, b)
                idx = [c for c, _ in order].index(key)
                row += letters[idx] if idx < len(letters) else "*"
        out.append("    " + row)
    out.append("")


def main():
    os.makedirs(REF, exist_ok=True)
    with zipfile.ZipFile(JAR) as z:
        for rel in WANT:
            src = "assets/minecraft/textures/" + rel
            dst = os.path.join(REF, os.path.basename(rel))
            with z.open(src) as fsrc, open(dst, "wb") as fdst:
                fdst.write(fsrc.read())
            print("извлечено:", dst)
    out = []
    for rel in WANT:
        p = os.path.join(REF, os.path.basename(rel))
        analyze(os.path.basename(rel), p, out)
    log = os.path.join(HERE, "ref_analysis.log")
    with open(log, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("анализ записан:", log)


if __name__ == "__main__":
    main()
