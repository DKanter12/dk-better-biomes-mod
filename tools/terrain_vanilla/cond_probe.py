#!/usr/bin/env python3
import json
import re
import sys

s = open(sys.argv[1], encoding='utf-8').read()
for pat in ['all_of', 'any_of', 'not', 'steep', 'y_above', 'water', 'noise_threshold',
            'stone_depth', 'biome', 'hole', 'temperature', 'vertical_gradient']:
    ms = re.findall(r'\{[^{}]*"type": "minecraft:%s"[^{}]*\}' % pat, s)
    print(pat, len(ms), ms[0][:240] if ms else '')
