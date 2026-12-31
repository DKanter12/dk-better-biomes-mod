#!/usr/bin/env python3
"""Дамп дерева сплайнов density_function файла в человекочитаемом виде.
Запуск: python tools/terrain_vanilla/spline_dump.py <file.json>
"""
import json
import sys


def dump(node, depth=0):
    ind = '  ' * depth
    if isinstance(node, dict):
        t = node.get('type')
        if t == 'minecraft:spline' or ('coordinate' in node and 'points' in node):
            sp = node.get('spline', node)
            print(ind + 'SPLINE coordinate=' + json.dumps(sp.get('coordinate')))
            for p in sp.get('points', []):
                loc = p.get('location')
                der = p.get('derivative')
                val = p.get('value')
                if isinstance(val, dict):
                    print(ind + '  @%-8s der=%s:' % (loc, der))
                    dump(val, depth + 2)
                else:
                    print(ind + '  @%-8s der=%s -> %s' % (loc, der, val))
            return
        # generic
        keys = list(node.keys())
        print(ind + t + ' ' + str({k: v for k, v in node.items() if not isinstance(v, (dict, list))}))
        for k in ('argument', 'argument1', 'argument2', 'input', 'when_in_range', 'when_out_of_range'):
            if k in node and isinstance(node[k], (dict, list)):
                print(ind + ' ' + k + ':')
                dump(node[k], depth + 1)
    elif isinstance(node, str):
        print(ind + 'ref: ' + node)
    else:
        print(ind + repr(node))


if __name__ == '__main__':
    d = json.load(open(sys.argv[1], encoding='utf-8'))
    dump(d)
