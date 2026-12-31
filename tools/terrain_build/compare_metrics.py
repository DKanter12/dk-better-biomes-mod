#!/usr/bin/env python3
"""Сравнение метрик terrain_profile между прогонами.
Запуск: python tools/terrain_build/compare_metrics.py tag1 tag2 [tag3 ...]
Читает tools/terrain_build/metrics_<tag>.txt, сводит ключевые числа в таблицу.
"""
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(BASE, "tools", "terrain_build")

KEYS = [
    ("loaded columns", r"loaded columns: (\d+)\s+chunks: (\d+)"),
    ("mountain cols", r"mountain biome columns: (\d+)"),
    ("center", r"profile center: \((-*\d+), (-*\d+)\) topY=(-*\d+)"),
    ("max height", r"max height: (-*\d+)"),
    ("steep>=2 %", r"steep columns \(\|dh\|>=2\): \d+/\d+ = ([\d.]+)%"),
    ("game-steep>=4", r"game-steep \(\|dh\|>=4\): (\d+)"),
    ("snow px>=100", r"snow px \(top block snowy, y>=100\): (\d+)"),
    ("packed_ice px", r"packed_ice px: (\d+)"),
    ("scree px", r"scree px \(gravel top, y68..155, mountain biomes\): (\d+)"),
    ("cliff px", r"cliff px \(stone top on game-steep, y>=68\): (\d+)"),
    ("cave entrances", r"cave entrances in profile band: (\d+)"),
    ("GLOBAL ent/1000", r"GLOBAL cave entrances: \d+ per \d+ mountain cols = ([\d.]+)/1000"),
    ("ridge comps", r"components=(\d+)"),
    ("ridge longest", r"longest=(\d+) blocks"),
    ("ridge elong top5", r"mean elong\(top5\)=([\d.]+)"),
    ("ridge area", r"total area=(\d+) cols"),
    ("acf half-lag", r"half-width lag=(\S+)"),
    ("acf zero-lag", r"zero lag=(\S+)"),
    ("acf64", r"acf\(64\)=(-?[\d.]+)"),
    ("acf96", r"acf\(96\)=(-?[\d.]+)"),
]


def grab(tag):
    p = os.path.join(TOOLS, "metrics_%s.txt" % tag)
    if not os.path.exists(p):
        return None
    raw = open(p, "rb").read()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        txt = raw.decode("utf-16", errors="replace")
    else:
        txt = raw.decode("utf-8", errors="replace")
    out = {}
    for name, rx in KEYS:
        m = re.search(rx, txt)
        out[name] = m.groups() if m else ("-",)
    return out


def main():
    tags = sys.argv[1:] or ["before", "iter1"]
    data = {t: grab(t) for t in tags}
    hdr = "%-18s" % "metric" + "".join("%-22s" % t for t in tags)
    print(hdr)
    print("-" * len(hdr))
    for name, _rx in KEYS:
        row = "%-18s" % name
        for t in tags:
            v = data.get(t)
            row += "%-22s" % ("/".join(v[name]) if v else "n/a")
        print(row)


if __name__ == "__main__":
    main()
