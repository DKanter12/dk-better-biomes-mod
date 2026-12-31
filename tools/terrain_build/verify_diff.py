#!/usr/bin/env python3
"""Самопроверка: диф ваниль -> сгенерированный оверрайд (структурный, по путям JSON)."""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VAN = os.path.join(BASE, "tools", "terrain_vanilla", "jar", "data", "minecraft", "worldgen")
RES = os.path.join(BASE, "src", "main", "resources", "data", "minecraft", "worldgen")


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def diff(a, b, path=""):
    out = []
    if type(a) != type(b):
        out.append((path, "TYPE %s->%s" % (type(a).__name__, type(b).__name__)))
    elif isinstance(a, dict):
        for k in set(a) | set(b):
            if k not in a:
                out.append((path + "/" + k, "ADDED " + json.dumps(b[k])[:100]))
            elif k not in b:
                out.append((path + "/" + k, "REMOVED"))
            else:
                out += diff(a[k], b[k], path + "/" + k)
    elif isinstance(a, list):
        if len(a) != len(b):
            out.append((path, "LEN %d -> %d" % (len(a), len(b))))
        for i in range(min(len(a), len(b))):
            out += diff(a[i], b[i], path + "[%d]" % i)
    elif a != b:
        out.append((path, "%s -> %s" % (a, b)))
    return out


for rel in ("density_function/overworld/ridges.json",
            "density_function/overworld/jaggedness.json",
            "density_function/overworld/offset.json",
            "noise_settings/overworld.json"):
    print("=====", rel)
    d = diff(load(os.path.join(VAN, *rel.split("/"))), load(os.path.join(RES, *rel.split("/"))))
    for p, s in d[:60]:
        print("  ", p, "::", s)
    print("   total diffs:", len(d))
