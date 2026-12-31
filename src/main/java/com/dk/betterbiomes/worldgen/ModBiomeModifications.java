package com.dk.betterbiomes.worldgen;

import net.fabricmc.fabric.api.biome.v1.BiomeModifications;
import net.fabricmc.fabric.api.biome.v1.BiomeSelectors;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.levelgen.GenerationStep;
import net.minecraft.world.level.levelgen.placement.PlacedFeature;

/**
 * Injects the mod's placed features into the vanilla plains and forest biomes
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
 * <p><b>Волна 8:</b> генерация пересобрана — из биомов убрана ВСЯ старая декорация
 * (grass patches, высокая трава старых PF, люпины, ковры, пшеница, упавшие брёвна/пни/обломки,
 * корни, кустики, папоротник/азалия, куртины цветов, кусты-шапки листвы, тростник в реках,
 * кувшинки). Остались только деревья ({@code TREES_*}), добавлена новая декорация.
 * Порядок {@code addFeature} внутри биома: деревья → опад (litter ищет ствол/крону, поэтому
 * ПОСЛЕ деревьев) → наземные пятна → растения. Ванильные деревья биомов не тронуты.
 * addSpawn мобов — не здесь (зона ответственности моб-агента).
 *
 * <p><b>Волна 9 (§6):</b> добавлены редкие маленькие куртины ванильных цветов
 * (poppy/cornflower/dandelion/oxeye в обоих биомах, allium только в лесу; тюльпаны не
 * возвращены) и куст без ягод {@code patch_plains_bush}. Люпины/ковры НЕ возвращены —
 * «пестрота» остаётся пониженной (метрика «старая декорация == 0»).
 *
 * <p>Called from the mod initializer (after {@link ModWorldGen#init()}).
 */
public class ModBiomeModifications {

    public static void init() {
        addPlainsFeatures();
        addForestFeatures();
        addMountainFeatures();
    }

    private static void addPlainsFeatures() {
        // Деревья
        add(Biomes.PLAINS, ModPlacedFeatures.TREES_IMPROVED_OAK_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.TREES_GREAT_PLAINS_KEY);
        // Дубовый опад — строго после деревьев
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_OAK_LEAF_LITTER_PLAINS_KEY);
        // Наземные пятна
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_TRAMPLED_DIRT_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_FLOWERING_DIRT_PLAINS_KEY);
        // Растения
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_BUTTERCUP_PLAINS_KEY);
        // Волна 9 (§6): редкие маленькие куртины цветов (тюльпаны/allium на равнинах — нет)
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_POPPY_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_CORNFLOWER_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_DANDELION_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_OXEYE_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_BERRY_BUSH_ZONES_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_PLAINS_BUSH_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_PEBBLES_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_TRAMPLED_GRASS_PLAINS_KEY);
        add(Biomes.PLAINS, ModPlacedFeatures.PATCH_IMPROVED_TALL_GRASS_PLAINS_KEY);
    }

    private static void addForestFeatures() {
        // Деревья
        add(Biomes.FOREST, ModPlacedFeatures.TREES_IMPROVED_OAK_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.TREES_APPLE_OAK_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.TREES_GREAT_FOREST_KEY);
        // Дубовый опад — строго после деревьев
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_OAK_LEAF_LITTER_FOREST_KEY);
        // Наземные пятна
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_TRAMPLED_DIRT_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_FLOWERING_DIRT_FOREST_KEY);
        // Растения
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_BUTTERCUP_FOREST_KEY);
        // Волна 9 (§6): редкие маленькие куртины цветов + лесной allium без rarity
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_POPPY_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_CORNFLOWER_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_DANDELION_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_OXEYE_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_ALLIUM_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_BERRY_BUSH_ZONES_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_PLAINS_BUSH_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_PEBBLES_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_TRAMPLED_GRASS_FOREST_KEY);
        add(Biomes.FOREST, ModPlacedFeatures.PATCH_IMPROVED_TALL_GRASS_FOREST_KEY);
    }

    private static void add(ResourceKey<Biome> biome, ResourceKey<PlacedFeature> placedFeature) {
        BiomeModifications.addFeature(
                BiomeSelectors.includeByKey(biome),
                GenerationStep.Decoration.VEGETAL_DECORATION,
                placedFeature);
    }

    // --- Волна 12 (ЗАДАЧА А): водопады в горных биомах -------------------------

    /**
     * Водопад — не растительность, поэтому шаг {@code LOCAL_MODIFICATIONS}
     * (как у ванильных озёр): вода ставится до флоры и не конфликтует с ней.
     * Редкость — rarity_filter(6) в PF (водопад событие, не декор).
     * Биомы-хозяева (ТЗ волны 12): windswept_*, meadow, grove, *_peaks, snowy_slopes.
     */
    private static void addMountainFeatures() {
        BiomeModifications.addFeature(
                BiomeSelectors.includeByKey(
                        Biomes.WINDSWEPT_HILLS,
                        Biomes.WINDSWEPT_GRAVELLY_HILLS,
                        Biomes.WINDSWEPT_FOREST,
                        Biomes.MEADOW,
                        Biomes.GROVE,
                        Biomes.SNOWY_SLOPES,
                        Biomes.JAGGED_PEAKS,
                        Biomes.FROZEN_PEAKS,
                        Biomes.STONY_PEAKS),
                GenerationStep.Decoration.LOCAL_MODIFICATIONS,
                ModPlacedFeatures.WATERFALL_KEY);
    }
}
