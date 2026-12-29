import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world_scan as ws

LOG = sys.argv[1] if len(sys.argv) > 1 else 'minecraft:oak_log'
MIN_RUN = int(sys.argv[2]) if len(sys.argv) > 2 else 6

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
runs = {}
biomes = {}
for rf in os.listdir(os.path.join(BASE, 'run', 'world', 'region')):
    if not rf.endswith('.mca'):
        continue
    rx, rz = map(int, rf[2:-4].split('.'))
    chunks = ws.load_region(os.path.join(BASE, 'run', 'world', 'region', rf))
    for (lx, lz), nbt in chunks.items():
        if nbt.get('Status') != 'minecraft:full':
            continue
        ax, az = rx * 512 + lx * 16, rz * 512 + lz * 16
        secs = [s for s in (nbt.get('sections') or []) if 1 <= s.get('Y', 0) <= 12]
        for bx in range(16):
            for bz in range(16):
                bi = None
                for sec in reversed(secs):
                    bi = ws.biome_for(sec, bx, 4, bz)
                    if bi:
                        break
                run = best = 0
                besty = -1
                for s in secs:
                    sy = s.get('Y', 0)
                    for by in range(16):
                        n = ws.palette_indices(s, bx, by, bz)
                        n = n[0] if n else 'minecraft:air'
                        if n == LOG:
                            run += 1
                            if run > best:
                                best, besty = run, sy * 16 + by
                        else:
                            run = 0
                if best >= 5:
                    runs[(ax + bx, az + bz)] = (best, besty, bi)

print('cols with run>=%d: %d (%s)' % (MIN_RUN, len(runs), LOG))
print(collections.Counter(v[0] for v in runs.values()))
print('biomes of run>=%d cols: %s' % (MIN_RUN, collections.Counter(v[2] for v in runs.values() if v[0] >= MIN_RUN)))
groups = 0
for (x, z), (b, t, bi) in sorted(runs.items()):
    if b >= MIN_RUN:
        ok = True
        for dx, dz in ((1, 0), (0, 1), (1, 1)):
            o = runs.get((x + dx, z + dz))
            if not o or o[0] < MIN_RUN - 1 or o[1] not in (t, t - 1):
                ok = False
                break
        if ok:
            groups += 1
            print('2x2 group at', (x, z), 'topY', t, 'biome', bi)
print('2x2 groups:', groups)
