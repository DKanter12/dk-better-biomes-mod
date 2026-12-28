import types, os

src = open('tools/gen_textures_v3.py', encoding='utf-8').read()
g = types.ModuleType('g')
g.__file__ = os.path.abspath('tools/gen_textures_v3.py')
exec(compile(src[:src.index('if __name__')], 'g', 'exec'), g.__dict__)
read_png, write_png, clone = g.read_png, g.write_png, g.clone

BASE = os.path.abspath('.')
TEX = 'src/main/resources/assets/betterbiomes/textures/block'
A = 'tools/artists_a/out'
B = 'tools/artists_b/out'

# слот -> (итоговое имя, выбор 1-6)
SEL = {
    'grass_top_A': ('lush_grass_top', 6),
    'grass_top_B': ('dry_grass_top', 4),
    'grass_top_C': ('mossy_grass_top', 4),
    'grass_overlay_A': ('lush_grass_side_overlay', 6),
    'grass_overlay_B': ('dry_grass_side_overlay', 6),
    'grass_overlay_C': ('mossy_grass_side_overlay', 6),
    'tall_grass_lush': ('lush_tall_grass', 6),
    'tall_grass_bushy': ('bushy_tall_grass', 1),
    'tall_grass_wild': ('wild_tall_grass', 1),
    'lupine_pink': ('pink_lupine', 4),
    'lupine_violet': ('violet_lupine', 3),
    'carpet_pink': ('pink_flower_carpet_top', 1),
    'carpet_white': ('white_flower_carpet_top', 2),
    'wheat_sheaf': ('wheat_sheaf', 2),
    'log_side': ('fallen_oak_log_side', 2),
    'log_top': ('fallen_oak_log_top', 6),
    'log_leafy_top': ('fallen_oak_log_leafy_top', 2),
    'log_end': ('fallen_oak_log_end', 4),
    'apple_leaves': ('apple_oak_leaves', 3),
    'roots': ('oak_roots', 4),
}


def load(slot, num):
    root = A if num <= 3 else B
    local = num if num <= 3 else num - 3
    return read_png(os.path.join(root, f'{slot}_v{local}.png'))


count = 0
for slot, (final, num) in SEL.items():
    w, h, px = load(slot, num)
    if slot == 'wheat_sheaf':
        # без чёрной полоски: возвращаем базовые пиксели пшеницы там, где была перевязь
        _, _, wheat = read_png('tools/vanilla_ref/wheat_stage7.png')
        _, _, log = read_png('tools/vanilla_ref/oak_log.png')
        band_candidates = set()
        for row in log:
            for p in row:
                if p[3] and sum(p[:3]) < 300:
                    band_candidates.add(p[:3])
        for y in range(16):
            for x in range(16):
                if px[y][x][:3] in band_candidates and px[y][x][3]:
                    px[y][x] = wheat[y][x] if wheat[y][x][3] else (0, 0, 0, 0)
    write_png(os.path.join(TEX, final + '.png'), w, h, px)
    count += 1
    print(f'{slot} #{num} -> {final}.png ({w}x{h})')

# боковые полоски ковриков из выбранных верхушек (строки 13-15)
for slot, (final, num) in SEL.items():
    if slot.startswith('carpet_'):
        w, h, top = load(slot, num)
        side = g.canvas(16, 16)
        for i, sy in enumerate((13, 14, 15)):
            side[13 + i] = top[sy][:]
        name = final.replace('_top', '_side')
        write_png(os.path.join(TEX, name + '.png'), 16, 16, side)
        count += 1
        print(f'{slot} side derived -> {name}.png')

print('APPLIED', count, 'files')
