# -*- coding: utf-8 -*-
"""
w10_ground — ВАЛИДАЦИЯ: перечитывает out/*.png и проверяет:
 1) размер 16x16 RGBA;
 2) альфа бинарна {0,255}; прозрачные px = (0,0,0,0);
 3) тона ⊆ рабочий набор слота (PALETTES.md), ≤6 (+яблочные акценты);
 4) v1 != v2;
 5) асимметрия: нет зеркальных совпадений (гор./верт.);
 6) overlay: 40–50 непрозрачных px, низ прозрачен;
 7) apple_oak_leaves: 6–9 прозрачных px;
 8) grass_top_*: только серые (R==G==B), полная непрозрачность;
 9) остальные сплошные слоты: 256 opaque.
"""
import os, sys
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

def H(r, g, b):
    return (r << 16) | (g << 8) | b

GT_GRAY = {H(0x81, 0x81, 0x81), H(0x8A, 0x8A, 0x8A), H(0x91, 0x91, 0x91),
           H(0x97, 0x97, 0x97), H(0xA7, 0xA7, 0xA7)}
OV_GRAY = {H(0x84, 0x84, 0x84), H(0x90, 0x90, 0x90), H(0x96, 0x96, 0x96),
           H(0xA9, 0xA9, 0xA9), H(0xB2, 0xB2, 0xB2)}
LOG6 = {H(0x74, 0x5A, 0x36), H(0x91, 0x71, 0x42), H(0x5F, 0x4A, 0x2B),
        H(0x4C, 0x3D, 0x26), H(0x38, 0x2B, 0x18), H(0x98, 0x78, 0x49)}
MOSS = {H(0x64, 0x72, 0x33), H(0x49, 0x5E, 0x27)}
LEAF3 = {H(0x56, 0x7E, 0x22), H(0x47, 0x67, 0x1C), H(0x38, 0x4E, 0x16)}
LEAF4 = LEAF3 | {H(0x31, 0x43, 0x13)}
ENDT = {H(0xAF, 0x8F, 0x55), H(0xB8, 0x94, 0x5F), H(0x5F, 0x4A, 0x2B),
        H(0x96, 0x74, 0x41), H(0x9F, 0x84, 0x4D), H(0x4C, 0x3D, 0x26),
        H(0xC2, 0x9D, 0x62)}
ROOTS = {H(0x79, 0x55, 0x3A), H(0x96, 0x6C, 0x4A), H(0xAD, 0x7D, 0x65),
         H(0x59, 0x3D, 0x29), H(0x90, 0x57, 0x40), H(0xBB, 0x97, 0x89)}
APPLE = {H(0xDD, 0x17, 0x25), H(0xB4, 0x13, 0x1E), H(0xFF, 0x5E, 0x69),
         H(0x9C, 0x10, 0x17)}

ALLOWED = {
    "grass_top_a": GT_GRAY, "grass_top_b": GT_GRAY, "grass_top_c": GT_GRAY,
    "grass_overlay_a": OV_GRAY, "grass_overlay_b": OV_GRAY,
    "grass_overlay_c": OV_GRAY,
    "fallen_oak_log_side": LOG6,
    "fallen_oak_log_top": LOG6 | MOSS,
    "fallen_oak_log_leafy_top": {H(0x74, 0x5A, 0x36), H(0x91, 0x71, 0x42),
                                  H(0x4C, 0x3D, 0x26)} | LEAF3,
    "fallen_oak_log_end": ENDT,
    "oak_roots_side": ROOTS, "oak_roots_top": ROOTS,
    "apple_oak_leaves": LEAF4 | APPLE,
}
SOLID = [s for s in ALLOWED if not s.startswith("grass_overlay")
         and s != "apple_oak_leaves"]

fails = []
def check(cond, msg):
    if not cond:
        fails.append(msg)
    return cond

def pixels(img):
    px = img.load()
    return [[px[x, y] for x in range(16)] for y in range(16)]

def tone_set(pxl):
    return set(H(p[0], p[1], p[2]) for row in pxl for p in row if p[3] > 0)

results = []
for slot in sorted(ALLOWED):
    imgs = {}
    for var in ("v1", "v2"):
        path = os.path.join(OUT, "%s_%s.png" % (slot, var))
        check(os.path.exists(path), "%s: нет файла" % path)
        img = Image.open(path)
        check(img.size == (16, 16), "%s %s: размер %s != 16x16" % (slot, var, img.size))
        check(img.mode == "RGBA", "%s %s: mode %s != RGBA" % (slot, var, img.mode))
        img = img.convert("RGBA")
        pxl = pixels(img)
        imgs[var] = (img, pxl)
        # альфа бинарна + прозрачные RGB=0
        alphas = set(p[3] for row in pxl for p in row)
        check(alphas <= {0, 255}, "%s %s: альфа не бинарна %s" % (slot, var, sorted(alphas)))
        bad = [(x, y) for y, row in enumerate(pxl) for x, p in enumerate(row)
               if p[3] == 0 and p[:3] != (0, 0, 0)]
        check(not bad, "%s %s: прозрачные px с ненулевым RGB: %s" % (slot, var, bad[:5]))
        # тона
        ts = tone_set(pxl)
        extra = ts - ALLOWED[slot]
        check(not extra, "%s %s: лишние тона %s" %
              (slot, var, ["#%06X" % t for t in sorted(extra)]))
        nop = sum(1 for row in pxl for p in row if p[3] > 0)
        # лимит тонов
        if slot == "apple_oak_leaves":
            check(len(ts & LEAF4) <= 4 and len(ts & APPLE) <= 4,
                  "%s %s: слишком много тонов" % (slot, var))
        else:
            check(len(ts) <= 6, "%s %s: %d тонов > 6" % (slot, var, len(ts)))
        # специальная проверка
        if slot.startswith("grass_overlay"):
            check(40 <= nop <= 50, "%s %s: opaque %d вне 40–50" % (slot, var, nop))
            bottom = [p for p in pxl[15] if p[3] > 0]
            check(not bottom, "%s %s: нижний ряд не прозрачен" % (slot, var))
            rows_occ = [sum(1 for p in row if p[3] > 0) for row in pxl]
            check(max(i for i, o in enumerate(rows_occ) if o) <= 6,
                  "%s %s: бахрома глубже y6" % (slot, var))
        elif slot == "apple_oak_leaves":
            check(6 <= 256 - nop <= 9,
                  "%s %s: дырок %d вне 6–9" % (slot, var, 256 - nop))
        else:
            check(nop == 256, "%s %s: opaque %d != 256" % (slot, var, nop))
        if slot.startswith("grass_top"):
            gray = all(p[0] == p[1] == p[2] for row in pxl for p in row)
            check(gray, "%s %s: не серые тона!" % (slot, var))
        # асимметрия
        mh = ImageOps.mirror(img)
        mv = img.transpose(Image.FLIP_TOP_BOTTOM)
        d1 = img.tobytes() != mh.tobytes()
        d2 = img.tobytes() != mv.tobytes()
        check(d1, "%s %s: симметричен по горизонтали!" % (slot, var))
        check(d2, "%s %s: симметричен по вертикали!" % (slot, var))
    # v1 != v2
    i1, p1 = imgs["v1"]
    i2, p2 = imgs["v2"]
    check(i1.tobytes() != i2.tobytes(), "%s: v1 == v2!" % slot)
    n1, n2 = len(tone_set(p1)), len(tone_set(p2))
    results.append((slot, n1, n2,
                    sum(1 for row in p1 for p in row if p[3] > 0),
                    sum(1 for row in p2 for p in row if p[3] > 0)))

# сверка с ванильными оригиналами: все тона — подмножество палитр оригиналов
# (включая запечённые leaf-тона и apple-тона)
ref_union = set()
REFD = os.path.join(HERE, "ref")
for fn in os.listdir(REFD):
    img = Image.open(os.path.join(REFD, fn)).convert("RGBA")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            p = px[x, y]
            if p[3] > 0:
                ref_union.add(H(p[0], p[1], p[2]))
extra_all = set()
for slot in ALLOWED:
    for var in ("v1", "v2"):
        img = Image.open(os.path.join(OUT, "%s_%s.png" % (slot, var))).convert("RGBA")
        extra_all |= (tone_set(pixels(img)) - ref_union)
# запечённые leaf-тона и тон #47671C не входят в ref — разрешены явно
allowed_extra = LEAF4 | APPLE
bad_extra = extra_all - allowed_extra
check(not bad_extra, "глобально: тона вне оригиналов %s" %
      ["#%06X" % t for t in sorted(bad_extra)])

print("%-28s %5s %5s %7s %7s" % ("slot", "т.v1", "т.v2", "opq.v1", "opq.v2"))
for r in results:
    print("%-28s %5d %5d %7d %7d" % r)
print()
if fails:
    print("FAIL (%d):" % len(fails))
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("ALL PASS: 26 файлов, все проверки зелёные")
