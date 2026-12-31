#!/usr/bin/env python3
"""Читаемый дамп surface_rule дерева.
Запуск: python tools/terrain_vanilla/surface_dump.py [file_with_rule.json]
"""
import json
import sys


def cond_str(c):
    t = c.get('type', '?').replace('minecraft:', '')
    if t == 'biome':
        return 'biome[' + ','.join(x.split(':')[-1] for x in c.get('biome_is', [])) + ']'
    if t == 'stone_depth':
        return 'stone_depth<=%s(floor=%s,add_surface=%s,add_stone=%s)' % (
            c.get('offset'), c.get('surface_type'), c.get('add_surface_depth'), c.get('add_stone_depth'))
    if t == 'y_above':
        return 'y_above(%s,add_stone=%s)' % (json.dumps(c.get('anchor')), c.get('add_stone_depth'))
    if t == 'vertical_gradient':
        return 'vgrad(%s..%s)' % (json.dumps(c.get('true_at_and_below')), json.dumps(c.get('false_at_and_above')))
    if t == 'noise_threshold':
        return 'noise(%s in [%s,%s])' % (c.get('noise'), c.get('min_inclusive'), c.get('max_exclusive'))
    if t == 'water':
        return 'water(offset=%s,depth=%s)' % (c.get('offset'), c.get('surface_depth'))
    if t == 'not':
        return 'NOT(' + cond_str(c['invert']) + ')'
    if t == 'hole':
        return 'hole'
    if t == 'steep':
        return 'STEEP'
    if t == 'above_preliminary_surface':
        return 'above_prelim'
    if t == 'all_of' or t == 'any_of':
        return ('AND' if t == 'all_of' else 'OR') + '(' + ','.join(cond_str(x) for x in c.get('features', [])) + ')'
    if t == 'temperature':
        return 'temperature'
    return t + ':' + json.dumps({k: v for k, v in c.items() if k != 'type'})[:90]


def result_str(r):
    t = r.get('type', '?').replace('minecraft:', '')
    if t == 'block':
        return 'BLOCK ' + r.get('result_state', {}).get('Name', '?')
    if t == 'sequence':
        return 'seq(%d)' % len(r.get('sequence', []))
    if t == 'condition':
        return 'if ' + cond_str(r['if_true'])
    return t


def dump(node, depth=0):
    ind = '  ' * depth
    t = node.get('type', '?').replace('minecraft:', '')
    if t == 'condition':
        print(ind + 'IF ' + cond_str(node['if_true']))
        dump(node['then_run'], depth + 1)
    elif t == 'sequence':
        for e in node.get('sequence', []):
            dump(e, depth)
    elif t == 'block':
        print(ind + '-> ' + result_str(node))
    else:
        print(ind + '?? ' + json.dumps(node)[:120])


if __name__ == '__main__':
    d = json.load(open(sys.argv[1], encoding='utf-8'))
    dump(d)
