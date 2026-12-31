#!/usr/bin/env python3
"""Блочная верификация волны 12: конус вулкана A', водопад, «чужой» базальт."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import w12_check as w  # noqa: E402

RD = os.path.join(w.BASE, "run", "world", "region")
if len(sys.argv) > 1:
    RD = os.path.join(sys.argv[1], "region")


def column_dump(nbt, lx, lz, ymin, ymax):
    out = []
    for s in nbt.get("sections", []):
        sy = s["Y"]
        if sy * 16 + 15 < ymin or sy * 16 > ymax:
            continue
        get = w.unpack_states(s, "block_states", 4)
        if get is None:
            continue
        for ly in range(16):
            y = sy * 16 + ly
            if ymin <= y <= ymax:
                out.append((y, get(lx, ly, lz)))
    out.sort()
    return out


def show(nbt, lx, lz, ymin, ymax, label, skip_air=True):
    print(f"--- {label} (local {lx},{lz}):")
    for y, name in column_dump(nbt, lx, lz, ymin, ymax):
        if skip_air and name == "minecraft:air":
            continue
        print(f"  y={y} {name.replace('minecraft:', '')}")


def main():
    targets = {(-63, -226): "volcano A'' center", (-25, -33): "waterfall meadow",
               (-2, -3): "terrain basalt?"}
    found = {}
    for ccx, ccz, nbt in w.iter_chunks(RD):
        if (ccx, ccz) in targets:
            found[(ccx, ccz)] = nbt
        if len(found) == len(targets):
            break

    v = found.get((-63, -226))
    if v:
        print(f"chunk -63,-226: Status={v.get('Status')} LastUpdate={v.get('LastUpdate')}")
        show(v, 0, 0, 60, 160, "VOLCANO A'' центр кратера (-1008, -3616)")
        show(v, 8, 0, 60, 160, "VOLCANO A'' +8x от центра")
        show(v, 15, 8, 60, 160, "VOLCANO A'' склон (+15x +8z)")
    else:
        print("chunk -63,-226: НЕТ")

    f = found.get((-25, -33))
    if f:
        show(f, 0, 0, 60, 105, "WATERFALL (-400,-528) run=15")
        show(f, 1, 0, 60, 105, "WATERFALL сосед (-399,-528)")
        show(f, 0, 1, 60, 105, "WATERFALL сосед (-400,-527)")
    else:
        print("chunk -25,-33: НЕТ")

    t = found.get((-2, -3))
    if t:
        # Y-распределение базальта/чернокамня в чанке
        hist = {}
        for s in t.get("sections", []):
            get = w.unpack_states(s, "block_states", 4)
            if get is None:
                continue
            for lx in range(16):
                for lz in range(16):
                    for ly in range(16):
                        nm = get(lx, ly, lz)
                        if nm in ("minecraft:basalt", "minecraft:blackstone"):
                            b = (s["Y"] * 16 + ly) // 16 * 16
                            hist[b] = hist.get(b, 0) + 1
        print("--- TERRAIN BASALT chunk -2,-3: Y-гистограмма basalt/blackstone:")
        for b in sorted(hist):
            print(f"  y {b}..{b+15}: {hist[b]}")
    else:
        print("chunk -2,-3: НЕТ")


if __name__ == "__main__":
    main()
