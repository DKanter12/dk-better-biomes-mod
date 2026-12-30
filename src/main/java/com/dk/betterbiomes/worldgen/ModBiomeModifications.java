package com.dk.betterbiomes.worldgen;

import net.fabricmc.fabric.api.biome.v1.BiomeModifications;
import net.fabricmc.fabric.api.biome.v1.BiomeSelectors;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.levelgen.GenerationStep;
import net.minecraft.world.level.levelgen.placement.PlacedFeature;

/**
 * Injects the mod's placed features into the vanilla plains, forest, river and beach biomes
 * through Fabric's {@link BiomeModifications} API.
 *
 * <p><b>Runtime prerequisite (1.20.1):</b> {@code BiomeModifications.addFeature} resolves each
 * {@link ResourceKey} against the loaded datapack registries when a world loads. If the JSON
 * placed-feature entries listed in {@link ModPlacedFeatures} (and the configured features they
 * reference, listed in {@link ModConfiguredFeatures}) are not present in
 * {@code data/betterbiomes/worldgen/}, Fabric throws
 * {@code IllegalArgumentException: Couldn't find registry entry for betterbiomes:...} during
 * world load. Make sure the JSON files ship with the mod before calling {@link #init()}.
 *
 * <p>Called from the mod initializer (after {@link ModWorldGen#init()}).
 */
public class ModBiomeModifications {

    public static void init() {
        addPlainsFeatures();
        addForestFeatures();
        addRiverFeatures();
    }

    private static void addPlainsFeatures() {
        add(Biomes.PLAINS, ModPlacedFeatures.GRASS_PATCH_LUSH_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.GRASS_PATCH_DRY_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.GRASS_PATCH_MOSSY_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_TALL_GRASS_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_LUPINES_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_FLOWER_CARPETS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_WHEAT_SHEAVES_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_POPPY_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_CORNFLOWER_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_DANDELION_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_OXEYE_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_ALLIUM_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_TULIPS_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_LEAFY_SHRUB_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_WILD_SHRUB_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_LILY_PADS_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.BUSH_OAK_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.TREES_IMPROVED_OAK_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.TREES_GREAT_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.FALLEN_LOGS_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.LOGS_DEBRIS_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.STUMP_PLAINS_KEY);
    }

    private static void addForestFeatures() {
        add(Biomes.FOREST, ModPlacedFeatures.GRASS_PATCH_LUSH_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.GRASS_PATCH_MOSSY_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_TALL_GRASS_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_LUPINES_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_FLOWER_CARPETS_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_OAK_ROOTS_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_POPPY_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_CORNFLOWER_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_DANDELION_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_OXEYE_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_ALLIUM_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_SHRUBS_FLOWERS_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_LEAFY_SHRUB_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_WILD_SHRUB_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_FERN_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_AZALEA_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_LILY_PADS_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.BUSH_OAK_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.TREES_IMPROVED_OAK_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.TREES_APPLE_OAK_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.TREES_GREAT_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.FALLEN_LOGS_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.LOGS_DEBRIS_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.STUMP_FOREST_KEY);
    }

    /**
     * Реки — ПРОБА (только декор берегов, форму overworld-шума не трогаем): тростник в
     * RIVER и BEACH. Ванильный patch_sugar_cane там уже есть — наш добавляет вторую, более
     * мягкую попытку уреза воды. Волна 7: кувшинки из рек убраны (игрок: «реки НЕТ,
     * озёра ДА») — они теперь на внутренних водоёмах равнин/леса
     * ({@code patch_lily_pads_plains}/{@code _forest}).
     */
    private static void addRiverFeatures() {
        add(Biomes.RIVER, ModPlacedFeatures.PATCH_RIVER_REEDS_KEY);
        add(Biomes.BEACH, ModPlacedFeatures.PATCH_RIVER_REEDS_KEY);
    }

    private static void add(ResourceKey<Biome> biome, ResourceKey<PlacedFeature> placedFeature) {
        BiomeModifications.addFeature(
                BiomeSelectors.includeByKey(biome),
                GenerationStep.Decoration.VEGETAL_DECORATION,
                placedFeature);
    }
}
