#!/usr/bin/env python3
import json
import sys

d = json.load(open(sys.argv[1], encoding='utf-8'))
seen = set()


def walk(n):
    if isinstance(n, dict):
        if n.get('type') == 'minecraft:noise_threshold':
            key = (n.get('noise'), n.get('min_threshold'), n.get('max_threshold'))
            if key not in seen:
                seen.add(key)
                print('noise=%-24s min=%-24s max=%s' % (n.get('noise'), n.get('min_threshold'), n.get('max_threshold')))
        for v in n.values():
            walk(v)
    elif isinstance(n, list):
        for v in n:
            walk(v)


walk(d)
