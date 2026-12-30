# -*- coding: utf-8 -*-
"""List candidate texture paths in the clientOnly jar."""
import zipfile, re
JAR = r"C:\Users\1\IdeaProjects\dk-better-biomes-mod\.gradle\loom-cache\minecraftMaven\net\minecraft\minecraft-clientOnly-b7a764897f\1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2\minecraft-clientOnly-b7a764897f-1.20.1-loom.mappings.1_20_1.layered+hash.2198-v2.jar"
pat = re.compile(r"(azalea|fern|tall_grass|oak_leaves|rooted_dirt|hanging_roots|moss_block)")
with zipfile.ZipFile(JAR) as z:
    names = [n for n in z.namelist() if n.endswith(".png") and pat.search(n)]
for n in sorted(names):
    print(n)
