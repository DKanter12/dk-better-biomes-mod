import zipfile, os
jar = r'C:\Users\1\IdeaProjects\dk-better-biomes-mod\.gradle\loom-cache\minecraftMaven\net\minecraft\minecraft-clientOnly-b7a764897f\1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2\minecraft-clientOnly-b7a764897f-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar'
z = zipfile.ZipFile(jar)
outdir = r'C:\Users\1\IdeaProjects\dk-better-biomes-mod\tools\w9_cow\ref\classes'
want = [n for n in z.namelist() if n.startswith('net/minecraft/client/model/geom/ModelPart$') and n.endswith('.class')]
want += [n for n in z.namelist() if 'MushroomCowMushroomLayer' in n and n.endswith('.class')]
for n in want:
    p = os.path.join(outdir, os.path.basename(n))
    open(p, 'wb').write(z.read(n))
    print('saved', p)
