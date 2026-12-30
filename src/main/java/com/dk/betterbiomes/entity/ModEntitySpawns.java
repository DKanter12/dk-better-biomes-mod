package com.dk.betterbiomes.entity;

import net.fabricmc.fabric.api.biome.v1.BiomeModifications;
import net.fabricmc.fabric.api.biome.v1.BiomeSelectors;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.level.biome.Biomes;

/**
 * Естественный спавн лютиковой коровы: равнины (PLAINS),
 * вес 6, группы 2–3 — как у ванильной коровы в равнинах.
 */
public class ModEntitySpawns {

    public static void register() {
        BiomeModifications.addSpawn(
                BiomeSelectors.includeByKey(Biomes.PLAINS),
                MobCategory.CREATURE,
                ModEntities.BUTTERCUP_COW,
                6, 2, 3);
    }
}
