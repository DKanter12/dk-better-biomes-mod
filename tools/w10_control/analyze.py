# -*- coding: utf-8 -*-
"""АГЕНТ №6 (художественный контроль, волна 10): количественный анализ.
Чужие папки (tools/w10_ground, tools/w10_plants) — ТОЛЬКО чтение.
Всё пишется в tools/w10_control/.
"""
import os
from PIL import Image

ROOT = r"C:\Users\1\IdeaProjects\dk-better-biomes-mod"
CTRL = os.path.join(ROOT, "tools", "w10_control")
GND = os.path.join(ROOT, "tools", "w10_ground")
PLT = os.path.join(ROOT, "tools", "w10_plants")
os.makedirs(CTRL, exist_ok=True)

LOG = []


def log(s=""):
    LOG.append(s)
    print(s)


def hx(t):
    return "#%02X%02X%02X" % t[:3]


def load(p):
    return Image.open(p).convert("RGBA")


def pxmap(img):
    return img.load()


def tones_of(img):
    d = {}
    px = pxmap(img)
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a:
                d[(r, g, b)] = d.get((r, g, b), 0) + 1
    return d


def alpha_rows(img):
    px = pxmap(img)
    rows = []
    for y in range(img.height):
        rows.append(sum(1 for x in range(img.width) if px[x, y][3]))
    return rows


def mirror_equal(img, axis):
    px = pxmap(img)
    w, h = img.size
    for y in range(h):
        for x in range(w):
            if axis == "x" and px[x, y] != px[w - 1 - x, y]:
                return False
            if axis == "y" and px[x, y] != px[x, h - 1 - y]:
                return False
    return True


def alpha_equal(a, b):
    if a.size != b.size:
        return False
    pa, pb = pxmap(a), pxmap(b)
    return all((pa[x, y][3] > 0) == (pb[x, y][3] > 0)
               for y in range(a.height) for x in range(a.width))


def components(img, pred):
    """4-связные компоненты пикселей, удовлетворяющих pred(rgba)."""
    px = pxmap(img)
    w, h = img.size
    seen = [[False] * w for _ in range(h)]
    comps = []
    for y in range(h):
        for x in range(w):
            if seen[y][x] or not pred(px[x, y]):
                continue
            stack = [(x, y)]
            seen[y][x] = True
            comp = []
            while stack:
                cx, cy = stack.pop()
                comp.append((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx] and pred(px[nx, ny]):
                        seen[ny][nx] = True
                        stack.append((nx, ny))
            comps.append(sorted(comp))
    return comps


def lum(t):
    return (t[0] * 299 + t[1] * 587 + t[2] * 114) // 1000


# --------------------------------------------------------------- палитры ТЗ
G_GRAY_TOP = {"#818181", "#8A8A8A", "#919191", "#979797", "#A7A7A7"}
G_GRAY_OVL = {"#848484", "#909090", "#969696", "#A9A9A9", "#B2B2B2"}
G_LOG_SIDE = {"#745A36", "#917142", "#5F4A2B", "#4C3D26", "#382B18", "#987849"}
G_LOG_TOP = {"#745A36", "#917142", "#5F4A2B", "#4C3D26", "#647233", "#495E27"}
G_LOG_LEAFY = {"#745A36", "#917142", "#4C3D26", "#567E22", "#47671C", "#384E16"}
G_LOG_END1 = {"#B8945F", "#AF8F55", "#967441", "#9F844D", "#5F4A2B", "#4C3D26"}
G_LOG_END2 = {"#B8945F", "#967441", "#9F844D", "#C29D62", "#5F4A2B", "#4C3D26"}
G_ROOTS = {"#79553A", "#966C4A", "#AD7D65", "#593D29", "#905740", "#BB9789"}
G_APPLE_LEAVES = {"#567E22", "#47671C", "#384E16", "#314313",
                  "#DD1725", "#B4131E", "#FF5E69", "#9C1017"}
G_PAL = {
    "grass_top_a": G_GRAY_TOP, "grass_top_b": G_GRAY_TOP, "grass_top_c": G_GRAY_TOP,
    "grass_overlay_a": G_GRAY_OVL, "grass_overlay_b": G_GRAY_OVL, "grass_overlay_c": G_GRAY_OVL,
    "fallen_oak_log_side": G_LOG_SIDE, "fallen_oak_log_top": G_LOG_TOP,
    "fallen_oak_log_leafy_top": G_LOG_LEAFY, "fallen_oak_log_end": None,  # v1/v2 отдельно
    "oak_roots_side": G_ROOTS, "oak_roots_top": G_ROOTS,
    "apple_oak_leaves": G_APPLE_LEAVES,
}
P_PAL = {
    "tall_grass_lush": {"#B8B7B8", "#A0A0A0", "#919191", "#838183", "#767776", "#6C6C6C"},
    "tall_grass_bushy": {"#A5A2A5", "#949194", "#8C8A8C", "#7C7E7C", "#6B6E6B", "#585958"},
    "tall_grass_wild": {"#ACAAAC", "#949194", "#838183", "#737573", "#676967"},
    "lupine_pink": {"#D2A6F6", "#B878ED", "#7B4EA0", "#4A8F28", "#55AB2D", "#177C04"},
    "lupine_violet": {"#F6A6F6", "#ED78ED", "#A04EA0", "#4A8F28", "#55AB2D", "#177C04"},
    "carpet_pink_top": {"#FCCBE7", "#F7B9DC", "#F6A1D4", "#E563A3", "#F5DAEF"},
    "carpet_white_top": {"#F7F7F7", "#D6E8E8", "#9BBDBD", "#FED639"},
    "wheat_sheaf": {"#DCBB65", "#CDB159", "#A69553", "#4C3D26", "#382B18"},
    "shrub_leafy": {"#567E22", "#46661C", "#304313", "#70922D", "#50692C", "#44300F"},
    "shrub_wild": {"#4D6C1E", "#415C19", "#314913", "#293B10", "#A69553"},
}
TINTED_GRAY = {"grass_top_a", "grass_top_b", "grass_top_c",
               "grass_overlay_a", "grass_overlay_b", "grass_overlay_c",
               "tall_grass_lush", "tall_grass_bushy", "tall_grass_wild"}


def check_basic(name, img, allowed):
    """Базовые проверки: альфа, палитра, симметрия. Возвращает tones."""
    w, h = img.size
    px = pxmap(img)
    tones = tones_of(img)
    alphas = set()
    bad_alpha_rgb = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            alphas.add(a)
            if a == 0 and (r, g, b) != (0, 0, 0):
                bad_alpha_rgb += 1
    log("  размер %dx%d  альфа=%s  тонов=%d  opaque=%d" %
        (w, h, sorted(alphas), len(tones), sum(tones.values())))
    items = sorted(tones.items(), key=lambda kv: -kv[1])
    log("  тона: " + " ".join("%s x%d" % (hx(k), v) for k, v in items))
    if allowed is not None:
        bad = [hx(k) for k in tones if hx(k) not in allowed]
        log("  палитра: %s" % ("OK ⊆ ТЗ" if not bad else "!! ВНЕ ПАЛИТРЫ: " + " ".join(bad)))
    if alphas - {0, 255}:
        log("  !! ПОЛУПРОЗРАЧНОСТЬ")
    if bad_alpha_rgb:
        log("  !! прозрачные px с ненулевым RGB: %d" % bad_alpha_rgb)
    if (w, h) in ((16, 16), (16, 32)):
        mx, my = mirror_equal(img, "x"), mirror_equal(img, "y")
        if mx or my:
            log("  !! ЗЕРКАЛЬНАЯ СИММЕТРИЯ: X=%s Y=%s" % (mx, my))
        else:
            log("  симметрия: нет (OK)")
    return tones


def check_gray_spread(name, img):
    """§3 спец: размах каналов ≤8 у всех непрозрачных px (tinted-серые)."""
    px = pxmap(img)
    worst = 0
    worst_at = None
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a:
                s = max(r, g, b) - min(r, g, b)
                if s > worst:
                    worst, worst_at = s, (x, y, hx((r, g, b)))
    ok = worst <= 8
    log("  gray-spread: max=%d %s %s" % (worst, worst_at or "", "OK ≤8" if ok else "!! >8 → REDO"))
    return ok


def bake(t, tint=(0x77, 0xAB, 0x2F), mode="round"):
    f = (lambda v, c: round(v * c / 255)) if mode == "round" else (lambda v, c: int(v * c / 255))
    return (f(t[0], tint[0]), f(t[1], tint[1]), f(t[2], tint[2]))


def seam_metrics(img):
    """Тайлинг 3×3: средняя |ΔL| на швах vs внутри тайла; совпадения тонов на шве."""
    w, h = img.size
    big = Image.new("RGBA", (w * 3, h * 3))
    for ty in range(3):
        for tx in range(3):
            big.paste(img, (tx * w, ty * h), img)
    px = pxmap(big)

    def L(x, y):
        p = px[x, y]
        return lum(p) if p[3] else 0

    interior, seam = [], []
    for y in range(h):
        for x in range(w - 1):
            interior.append(abs(L(x, y) - L(x + 1, y)))
        for x in range(w):
            if y + 1 < h:
                interior.append(abs(L(x, y) - L(x, y + 1)))
    # вертикальные швы (x = w-1 -> w, 2w-1 -> 2w), все 3 тайла по высоте
    for sx in (w - 1, 2 * w - 1):
        for y in range(3 * h):
            seam.append(abs(L(sx, y) - L(sx + 1, y)))
    # горизонтальные швы
    for sy in (h - 1, 2 * h - 1):
        for x in range(3 * w):
            seam.append(abs(L(x, sy) - L(x, sy + 1)))
    mi = sum(interior) / len(interior)
    ms = sum(seam) / len(seam)
    # совпадение тона через шов vs внутри
    pxs = pxmap(img)
    same_seam = 0
    for y in range(h):
        if pxs[w - 1, y][:3] == pxs[0, y][:3] and pxs[w - 1, y][3] == pxs[0, y][3]:
            same_seam += 1
    same_bottom = 0
    for x in range(w):
        if pxs[x, h - 1][:3] == pxs[x, 0][:3] and pxs[x, h - 1][3] == pxs[x, 0][3]:
            same_bottom += 1
    same_int_h = 0
    cnt_int = 0
    for y in range(h):
        for x in range(w - 1):
            cnt_int += 1
            if pxs[x, y][:3] == pxs[x + 1, y][:3] and pxs[x, y][3] == pxs[x + 1, y][3]:
                same_int_h += 1
    rate_int = same_int_h / cnt_int
    log("  тайлинг: |ΔL| шов=%.2f interior=%.2f (ratio %.2f); тон-совпадений: правый шов %d/16, "
        "нижний %d/16, interior rate %.2f" %
        (ms, mi, (ms / mi if mi else 0), same_seam, same_bottom, rate_int))
    return ms, mi, same_seam, same_bottom


def row_means(img):
    px = pxmap(img)
    out = []
    for y in range(img.height):
        vals = [lum(px[x, y]) for x in range(img.width) if px[x, y][3]]
        out.append(round(sum(vals) / len(vals), 1) if vals else None)
    return out


def main():
    # -------------------------------------------------- 0. РЕФ-АУДИТ палитр
    log("=" * 90)
    log("0. АУДИТ ВАН ИЛЬНЫХ РЕФОВ (независимый пересчёт; сверка с PALETTES.md агентов)")
    log("=" * 90)
    ref_files = {
        "grass_block_top": os.path.join(GND, "ref", "grass_block_top.png"),
        "grass_block_side_overlay": os.path.join(GND, "ref", "grass_block_side_overlay.png"),
        "oak_log": os.path.join(GND, "ref", "oak_log.png"),
        "oak_log_top": os.path.join(GND, "ref", "oak_log_top.png"),
        "oak_leaves(gnd)": os.path.join(GND, "ref", "oak_leaves.png"),
        "rooted_dirt": os.path.join(GND, "ref", "rooted_dirt.png"),
        "moss_block": os.path.join(GND, "ref", "moss_block.png"),
        "apple": os.path.join(GND, "ref", "apple.png"),
        "grass": os.path.join(PLT, "ref", "grass.png"),
        "fern": os.path.join(PLT, "ref", "fern.png"),
        "tall_grass_bottom": os.path.join(PLT, "ref", "tall_grass_bottom.png"),
        "allium": os.path.join(PLT, "ref", "allium.png"),
        "lilac_top": os.path.join(PLT, "ref", "lilac_top.png"),
        "pink_petals": os.path.join(PLT, "ref", "pink_petals.png"),
        "wheat_stage7": os.path.join(PLT, "ref", "wheat_stage7.png"),
        "azalea_plant": os.path.join(PLT, "ref", "azalea_plant.png"),
        "oxeye_daisy": os.path.join(PLT, "ref", "oxeye_daisy.png"),
    }
    refs = {}
    for nm, p in ref_files.items():
        img = load(p)
        refs[nm] = img
        t = tones_of(img)
        rows = alpha_rows(img)
        lums = sorted(lum(k) for k in t)
        log("%s: тонов=%d opaque=%d lum %d..%d  rows=%s" %
            (nm, len(t), sum(t.values()), lums[0], lums[-1], rows))
        log("   " + " ".join("%s x%d" % (hx(k), v) for k, v in sorted(t.items(), key=lambda kv: -kv[1])[:14]))

    # запекание oak_leaves × #77AB2F
    ol = tones_of(refs["oak_leaves(gnd)"])
    log("oak_leaves bake round: " + " ".join("%s→%s" % (hx(k), hx(bake(k))) for k in ol))
    log("oak_leaves bake floor: " + " ".join("%s→%s" % (hx(k), hx(bake(k, mode='floor'))) for k in ol))

    # -------------------------------------------------- 1. GROUND слоты
    log("")
    log("=" * 90)
    log("1. w10_ground (13 слотов × v1/v2)")
    log("=" * 90)
    g_imgs = {}
    for slot in ["grass_top_a", "grass_top_b", "grass_top_c",
                 "grass_overlay_a", "grass_overlay_b", "grass_overlay_c",
                 "fallen_oak_log_side", "fallen_oak_log_top", "fallen_oak_log_leafy_top",
                 "fallen_oak_log_end", "oak_roots_side", "oak_roots_top",
                 "apple_oak_leaves"]:
        for v in ("v1", "v2"):
            name = "%s_%s" % (slot, v)
            p = os.path.join(GND, "out", name + ".png")
            img = load(p)
            g_imgs[name] = img
            log("")
            log("--- %s" % name)
            allowed = G_PAL[slot]
            if slot == "fallen_oak_log_end":
                allowed = G_LOG_END1 if v == "v1" else G_LOG_END2
            check_basic(name, img, allowed)
            if slot in TINTED_GRAY:
                check_gray_spread(name, img)
            if slot.startswith("grass_overlay"):
                rows = alpha_rows(img)
                total = sum(rows)
                deep = max([y for y in range(16) if rows[y]] or [-1])
                ok_n = 38 <= total <= 52
                ok_bot = all(rows[y] == 0 for y in range(7, 16))
                log("  overlay: opaque=%d %s; строки=%s; низ(7..15) пуст=%s; глубина бахромы y%d" %
                    (total, "OK 38-52" if ok_n else "!! ВНЕ 38-52", rows, ok_bot, deep))
            if slot.startswith("grass_top"):
                log("  rowLum=%s" % row_means(img))
                log("  colLum=%s" % row_means(img.transpose(Image.Transpose.TRANSPOSE)))
            if slot == "apple_oak_leaves":
                holes = 16 * 16 - sum(tones_of(img).values())
                red = {"#DD1725", "#B4131E", "#FF5E69", "#9C1017"}
                apples = components(img, lambda p: p[3] > 0 and hx(p) in red)
                log("  дырки(прозр. px)=%d %s" % (holes, "OK 5-10" if 5 <= holes <= 10 else "!! ВНЕ 5-10"))
                log("  яблоки: %d компонент %s" % (len(apples), "OK 4-5" if 4 <= len(apples) <= 5 else "!! ВНЕ 4-5"))
                for c in apples:
                    xs = [p[0] for p in c]
                    ys = [p[1] for p in c]
                    log("    %dpx bbox=(%d..%d,%d..%d) %s" %
                        (len(c), min(xs), max(xs), min(ys), max(ys),
                         [(hx(pxmap(img)[p]), p) for p in c]))
                leaf_tones = {hx(k) for k in tones_of(img) if hx(k) not in red}
                baked = {"#567E22", "#47671C", "#384E16", "#314313"}
                log("  лист-тона ⊆ запечённых oak×#77AB2F(round): %s (%s)" %
                    ("OK" if leaf_tones <= baked else "!!", " ".join(sorted(leaf_tones))))
            if slot in ("fallen_oak_log_side", "fallen_oak_log_top", "oak_roots_side",
                        "oak_roots_top", "fallen_oak_log_leafy_top"):
                log("  rowLum=%s" % row_means(img))
        # v1 vs v2
        a, b = g_imgs[slot + "_v1"], g_imgs[slot + "_v2"]
        same = list(a.getdata()) == list(b.getdata())
        log("%s: v1==v2 пикселями: %s %s" %
            (slot, same, "!! ОДИНАКОВЫЕ" if same else "(OK различны)"))
        if not alpha_equal(a, b):
            log("%s: силуэты v1/v2 различаются (OK)" % slot)

    # -------------------------------------------------- 2. PLANTS слоты
    log("")
    log("=" * 90)
    log("2. w10_plants (10 слотов × v1/v2)")
    log("=" * 90)
    p_imgs = {}
    for slot in ["tall_grass_lush", "tall_grass_bushy", "tall_grass_wild",
                 "lupine_pink", "lupine_violet", "carpet_pink_top", "carpet_white_top",
                 "wheat_sheaf", "shrub_leafy", "shrub_wild"]:
        for v in ("v1", "v2"):
            name = "%s_%s" % (slot, v)
            img = load(os.path.join(PLT, "out", name + ".png"))
            p_imgs[name] = img
            log("")
            log("--- %s" % name)
            check_basic(name, img, P_PAL[slot])
            if slot in TINTED_GRAY:
                check_gray_spread(name, img)
            if slot.startswith("lupine"):
                if img.size != (16, 32):
                    log("  !! РАЗМЕР НЕ 16x32")
                fl = {"#D2A6F6", "#B878ED", "#7B4EA0", "#F6A6F6", "#ED78ED", "#A04EA0"}
                t = tones_of(img)
                flower_px = sum(v2 for k, v2 in t.items() if hx(k) in fl)
                stem_px = sum(v2 for k, v2 in t.items() if hx(k) in {"#4A8F28", "#55AB2D", "#177C04"})
                log("  люпин: цветок px=%d, зелень px=%d" % (flower_px, stem_px))
            if slot.startswith("carpet"):
                t = tones_of(img)
                green = [hx(k) for k in t if k[1] > k[0] + 8 and k[1] > k[2] + 8]
                log("  ковёр: opaque=%d, зелёных px=%s, цветков-компонент=%d" %
                    (sum(t.values()), green if green else "нет (OK)",
                     len(components(img, lambda p: p[3] > 0))))
            if slot == "wheat_sheaf":
                px = pxmap(img)
                bind_rows = {}
                dark = []
                for y in range(16):
                    n4 = sum(1 for x in range(16) if hx(px[x, y]) in ("#4C3D26", "#382B18"))
                    if n4:
                        bind_rows[y] = n4
                for k in tones_of(img):
                    if lum(k) < 30:
                        dark.append(hx(k))
                log("  перевязь: тёмные px по строкам=%s; узел #382B18 x%d; почти-чёрных тонов: %s" %
                    (bind_rows, tones_of(img).get((0x38, 0x2B, 0x18), 0), dark if dark else "нет (OK)"))
                # самые длинные горизонтальные_runs тёмных
                run_max = 0
                for y in range(16):
                    run = 0
                    for x in range(16):
                        if hx(px[x, y]) in ("#4C3D26", "#382B18"):
                            run += 1
                            run_max = max(run_max, run)
                        else:
                            run = 0
                log("  макс. горизонтальный run перевязи: %d px" % run_max)
        a, b = p_imgs[slot + "_v1"], p_imgs[slot + "_v2"]
        same = list(a.getdata()) == list(b.getdata())
        log("%s: v1==v2: %s %s; силуэт v1==v2: %s" %
            (slot, same, "!! ОДИНАКОВЫЕ" if same else "(OK)", alpha_equal(a, b)))

    # люпин: силуэт violet == pink (по версиям)
    log("")
    log("lupine: alpha(violet_v1)==alpha(pink_v1): %s; alpha(violet_v2)==alpha(pink_v2): %s" %
        (alpha_equal(p_imgs["lupine_violet_v1"], p_imgs["lupine_pink_v1"]),
         alpha_equal(p_imgs["lupine_violet_v2"], p_imgs["lupine_pink_v2"])))

    # -------------------------------------------------- 3. ТАЙЛИНГ-МЕТРИКИ
    log("")
    log("=" * 90)
    log("3. ТАЙЛИНГ-МЕТРИКИ (§7.3) — шов vs interior")
    log("=" * 90)
    for base, dic in [("grass_top_a", g_imgs), ("grass_top_b", g_imgs), ("grass_top_c", g_imgs),
                      ("fallen_oak_log_side", g_imgs), ("fallen_oak_log_top", g_imgs),
                      ("apple_oak_leaves", g_imgs),
                      ("carpet_pink_top", p_imgs), ("carpet_white_top", p_imgs)]:
        for v in ("v1", "v2"):
            log("--- %s_%s" % (base, v))
            seam_metrics(dic["%s_%s" % (base, v)])
    log("--- REF grass_block_top (эталон)")
    seam_metrics(refs["grass_block_top"])
    log("--- REF oak_log (эталон)")
    seam_metrics(refs["oak_log"])
    log("--- REF oak_leaves (эталон)")
    seam_metrics(refs["oak_leaves(gnd)"])
    log("--- REF pink_petals (эталон)")
    seam_metrics(refs["pink_petals"])

    with open(os.path.join(CTRL, "analysis.log"), "w", encoding="utf-8") as f:
        f.write("\n".join(LOG))
    print("\n[analysis.log записан: %d строк]" % len(LOG))


if __name__ == "__main__":
    main()
