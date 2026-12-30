package com.dk.betterbiomes.worldgen;

import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.data.worldgen.placement.VegetationPlacements;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.feature.ConfiguredFeature;
import net.minecraft.world.level.levelgen.placement.BiomeFilter;
import net.minecraft.world.level.levelgen.placement.CountPlacement;
import net.minecraft.world.level.levelgen.placement.HeightmapPlacement;
import net.minecraft.world.level.levelgen.placement.InSquarePlacement;
import net.minecraft.world.level.levelgen.placement.PlacedFeature;
import net.minecraft.world.level.levelgen.placement.PlacementModifier;
import net.minecraft.world.level.levelgen.placement.RarityFilter;
import net.minecraft.world.level.levelgen.placement.SurfaceWaterDepthFilter;

import java.util.List;

/**
 * The mod's placed features (configured feature + placement modifiers).
 *
 * <p>As explained in {@link ModConfiguredFeatures}, {@code PLACED_FEATURE} is a datapack
 * registry in 1.20.1: the in-memory {@link Holder}s below document and mirror the exact
 * placement definitions, while the public {@link ResourceKey} fields are the ids consumed by
 * {@link ModBiomeModifications}. For biomes to actually receive these features, matching JSON
 * files must exist under {@code data/betterbiomes/worldgen/placed_feature/} with ids:
 * {@code grass_patch_lush}, {@code grass_patch_dry}, {@code grass_patch_mossy},
 * {@code patch_tall_grass_plains}, {@code patch_tall_grass_forest}, {@code patch_lupines},
 * {@code patch_flower_carpets}, {@code patch_wheat_sheaves}, {@code patch_oak_roots},
 * {@code patch_poppy_plains}, {@code patch_poppy_forest}, {@code patch_cornflower_plains},
 * {@code patch_cornflower_forest}, {@code patch_dandelion_plains}, {@code patch_dandelion_forest},
 * {@code patch_oxeye_plains}, {@code patch_oxeye_forest}, {@code patch_allium_plains},
 * {@code patch_allium_forest}, {@code patch_tulips_plains}, {@code patch_shrubs_flowers_forest},
 * {@code patch_leafy_shrub_plains}, {@code patch_leafy_shrub_forest},
 * {@code patch_wild_shrub_plains}, {@code patch_wild_shrub_forest}, {@code patch_fern_forest},
 * {@code patch_azalea_forest}, {@code patch_flower_carpets_forest}, {@code bush_oak_plains},
 * {@code bush_oak_forest}, {@code trees_great_plains}, {@code trees_great_forest},
 * {@code trees_improved_oak_plains},
 * {@code trees_improved_oak_forest}, {@code trees_apple_oak_forest}, {@code fallen_logs_plains},
 * {@code fallen_logs_forest}, {@code logs_debris_plains}, {@code logs_debris_forest},
 * {@code stump_plains}, {@code stump_forest}, {@code patch_river_reeds}, {@code patch_lily_pads},
 * {@code patch_lily_pads_plains}, {@code patch_lily_pads_forest}.
 * Example ({@code trees_improved_oak_plains.json}):
 * <pre>{@code
 * {
 *     "feature": "betterbiomes:improved_oak",
 *     "placement": [
 *         { "type": "minecraft:rarity_filter", "chance": 3 },
 *         { "type": "minecraft:surface_water_depth_filter", "max_water_depth": 0 },
 *         { "type": "minecraft:in_square" },
 *         { "type": "minecraft:heightmap", "heightmap": "OCEAN_FLOOR" },
 *         { "type": "betterbiomes:tree_clearance", "radius": 2, "low_height": 6,
 *           "core_radius": 1, "total_height": 10 },
 *         { "type": "minecraft:biome" }
 *     ]
 * }
 * }</pre>
 */
public class ModPlacedFeatures {

    // ---------------------------------------------------------------------
    // Registry keys (ids of the datapack JSON entries, used by BiomeModifications)
    // ---------------------------------------------------------------------

    public static final ResourceKey<PlacedFeature> GRASS_PATCH_LUSH_KEY = placedKey("grass_patch_lush");
    public static final ResourceKey<PlacedFeature> GRASS_PATCH_DRY_KEY = placedKey("grass_patch_dry");
    public static final ResourceKey<PlacedFeature> GRASS_PATCH_MOSSY_KEY = placedKey("grass_patch_mossy");
    public static final ResourceKey<PlacedFeature> PATCH_TALL_GRASS_PLAINS_KEY = placedKey("patch_tall_grass_plains");
    public static final ResourceKey<PlacedFeature> PATCH_TALL_GRASS_FOREST_KEY = placedKey("patch_tall_grass_forest");
    public static final ResourceKey<PlacedFeature> PATCH_LUPINES_KEY = placedKey("patch_lupines");
    public static final ResourceKey<PlacedFeature> PATCH_FLOWER_CARPETS_KEY = placedKey("patch_flower_carpets");
    public static final ResourceKey<PlacedFeature> PATCH_FLOWER_CARPETS_FOREST_KEY = placedKey("patch_flower_carpets_forest");
    public static final ResourceKey<PlacedFeature> PATCH_WHEAT_SHEAVES_KEY = placedKey("patch_wheat_sheaves");
    public static final ResourceKey<PlacedFeature> PATCH_OAK_ROOTS_KEY = placedKey("patch_oak_roots");
    public static final ResourceKey<PlacedFeature> PATCH_POPPY_PLAINS_KEY = placedKey("patch_poppy_plains");
    public static final ResourceKey<PlacedFeature> PATCH_POPPY_FOREST_KEY = placedKey("patch_poppy_forest");
    public static final ResourceKey<PlacedFeature> PATCH_CORNFLOWER_PLAINS_KEY = placedKey("patch_cornflower_plains");
    public static final ResourceKey<PlacedFeature> PATCH_CORNFLOWER_FOREST_KEY = placedKey("patch_cornflower_forest");
    public static final ResourceKey<PlacedFeature> PATCH_DANDELION_PLAINS_KEY = placedKey("patch_dandelion_plains");
    public static final ResourceKey<PlacedFeature> PATCH_DANDELION_FOREST_KEY = placedKey("patch_dandelion_forest");
    public static final ResourceKey<PlacedFeature> PATCH_OXEYE_PLAINS_KEY = placedKey("patch_oxeye_plains");
    public static final ResourceKey<PlacedFeature> PATCH_OXEYE_FOREST_KEY = placedKey("patch_oxeye_forest");
    public static final ResourceKey<PlacedFeature> PATCH_ALLIUM_PLAINS_KEY = placedKey("patch_allium_plains");
    public static final ResourceKey<PlacedFeature> PATCH_ALLIUM_FOREST_KEY = placedKey("patch_allium_forest");
    public static final ResourceKey<PlacedFeature> PATCH_TULIPS_PLAINS_KEY = placedKey("patch_tulips_plains");
    public static final ResourceKey<PlacedFeature> PATCH_SHRUBS_FLOWERS_FOREST_KEY = placedKey("patch_shrubs_flowers_forest");
    public static final ResourceKey<PlacedFeature> PATCH_LEAFY_SHRUB_PLAINS_KEY = placedKey("patch_leafy_shrub_plains");
    public static final ResourceKey<PlacedFeature> PATCH_LEAFY_SHRUB_FOREST_KEY = placedKey("patch_leafy_shrub_forest");
    public static final ResourceKey<PlacedFeature> PATCH_WILD_SHRUB_PLAINS_KEY = placedKey("patch_wild_shrub_plains");
    public static final ResourceKey<PlacedFeature> PATCH_WILD_SHRUB_FOREST_KEY = placedKey("patch_wild_shrub_forest");
    public static final ResourceKey<PlacedFeature> PATCH_FERN_FOREST_KEY = placedKey("patch_fern_forest");
    public static final ResourceKey<PlacedFeature> PATCH_AZALEA_FOREST_KEY = placedKey("patch_azalea_forest");
    public static final ResourceKey<PlacedFeature> BUSH_OAK_PLAINS_KEY = placedKey("bush_oak_plains");
    public static final ResourceKey<PlacedFeature> BUSH_OAK_FOREST_KEY = placedKey("bush_oak_forest");
    public static final ResourceKey<PlacedFeature> TREES_IMPROVED_OAK_PLAINS_KEY = placedKey("trees_improved_oak_plains");
    public static final ResourceKey<PlacedFeature> TREES_IMPROVED_OAK_FOREST_KEY = placedKey("trees_improved_oak_forest");
    public static final ResourceKey<PlacedFeature> TREES_APPLE_OAK_FOREST_KEY = placedKey("trees_apple_oak_forest");
    public static final ResourceKey<PlacedFeature> TREES_GREAT_PLAINS_KEY = placedKey("trees_great_plains");
    public static final ResourceKey<PlacedFeature> TREES_GREAT_FOREST_KEY = placedKey("trees_great_forest");
    public static final ResourceKey<PlacedFeature> FALLEN_LOGS_PLAINS_KEY = placedKey("fallen_logs_plains");
    public static final ResourceKey<PlacedFeature> FALLEN_LOGS_FOREST_KEY = placedKey("fallen_logs_forest");
    public static final ResourceKey<PlacedFeature> LOGS_DEBRIS_PLAINS_KEY = placedKey("logs_debris_plains");
    public static final ResourceKey<PlacedFeature> LOGS_DEBRIS_FOREST_KEY = placedKey("logs_debris_forest");
    public static final ResourceKey<PlacedFeature> STUMP_PLAINS_KEY = placedKey("stump_plains");
    public static final ResourceKey<PlacedFeature> STUMP_FOREST_KEY = placedKey("stump_forest");
    public static final ResourceKey<PlacedFeature> PATCH_RIVER_REEDS_KEY = placedKey("patch_river_reeds");
    public static final ResourceKey<PlacedFeature> PATCH_LILY_PADS_KEY = placedKey("patch_lily_pads");
    public static final ResourceKey<PlacedFeature> PATCH_LILY_PADS_PLAINS_KEY = placedKey("patch_lily_pads_plains");
    public static final ResourceKey<PlacedFeature> PATCH_LILY_PADS_FOREST_KEY = placedKey("patch_lily_pads_forest");

    // ---------------------------------------------------------------------
    // In-code placed feature definitions (direct holders)
    // ---------------------------------------------------------------------

    public static final Holder<PlacedFeature> GRASS_PATCH_LUSH = placed(ModConfiguredFeatures.GRASS_PATCH_LUSH,
            grassPatchPlacement(8));
    public static final Holder<PlacedFeature> GRASS_PATCH_DRY = placed(ModConfiguredFeatures.GRASS_PATCH_DRY,
            grassPatchPlacement(3));
    public static final Holder<PlacedFeature> GRASS_PATCH_MOSSY = placed(ModConfiguredFeatures.GRASS_PATCH_MOSSY,
            grassPatchPlacement(4));

    /** Высокая трава: биомам нужны разные плотности, поэтому PF разделён (равнины — редко). */
    public static final Holder<PlacedFeature> PATCH_TALL_GRASS_PLAINS = placed(
            ModConfiguredFeatures.PATCH_TALL_GRASS_VARIANTS,
            VegetationPlacements.worldSurfaceSquaredWithCount(2));
    public static final Holder<PlacedFeature> PATCH_TALL_GRASS_FOREST = placed(
            ModConfiguredFeatures.PATCH_TALL_GRASS_VARIANTS,
            VegetationPlacements.worldSurfaceSquaredWithCount(3));

    /** Люпины: волна 7, пестрота −50% — count 5→3 (tries CF тоже вдвое). */
    public static final Holder<PlacedFeature> PATCH_LUPINES = placed(
            ModConfiguredFeatures.PATCH_LUPINES,
            VegetationPlacements.worldSurfaceSquaredWithCount(3));
    /** Ковры: волна 7, пестрота −50% — plains count 2→1 (tries CF 8→4). */
    public static final Holder<PlacedFeature> PATCH_FLOWER_CARPETS = placed(
            ModConfiguredFeatures.PATCH_FLOWER_CARPETS,
            VegetationPlacements.worldSurfaceSquaredWithCount(1));
    /** Ковры в лесу гуще: «лежащие цветы» под кронами; волна 7: count 3→2. */
    public static final Holder<PlacedFeature> PATCH_FLOWER_CARPETS_FOREST = placed(
            ModConfiguredFeatures.PATCH_FLOWER_CARPETS,
            VegetationPlacements.worldSurfaceSquaredWithCount(2));
    public static final Holder<PlacedFeature> PATCH_WHEAT_SHEAVES = placed(
            ModConfiguredFeatures.PATCH_WHEAT_SHEAVES,
            VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_OAK_ROOTS = placed(
            ModConfiguredFeatures.PATCH_OAK_ROOTS,
            VegetationPlacements.worldSurfaceSquaredWithCount(3));

    // --- Однородные куртины цветов (равнины гуще, лес реже) ---------------

    public static final Holder<PlacedFeature> PATCH_POPPY_PLAINS = placed(
            ModConfiguredFeatures.PATCH_POPPY, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_POPPY_FOREST = placed(
            ModConfiguredFeatures.PATCH_POPPY, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_CORNFLOWER_PLAINS = placed(
            ModConfiguredFeatures.PATCH_CORNFLOWER, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_CORNFLOWER_FOREST = placed(
            ModConfiguredFeatures.PATCH_CORNFLOWER, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_DANDELION_PLAINS = placed(
            ModConfiguredFeatures.PATCH_DANDELION, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_DANDELION_FOREST = placed(
            ModConfiguredFeatures.PATCH_DANDELION, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_OXEYE_PLAINS = placed(
            ModConfiguredFeatures.PATCH_OXEYE, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_OXEYE_FOREST = placed(
            ModConfiguredFeatures.PATCH_OXEYE, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_ALLIUM_PLAINS = placed(
            ModConfiguredFeatures.PATCH_ALLIUM, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_ALLIUM_FOREST = placed(
            ModConfiguredFeatures.PATCH_ALLIUM, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_TULIPS_PLAINS = placed(
            ModConfiguredFeatures.PATCH_TULIPS, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_SHRUBS_FLOWERS_FOREST = placed(
            ModConfiguredFeatures.PATCH_SHRUBS_FLOWERS, VegetationPlacements.worldSurfaceSquaredWithCount(1));

    // --- Зелёные кустики и подлесок («больше зелени» вместо пестроты) --------

    public static final Holder<PlacedFeature> PATCH_LEAFY_SHRUB_PLAINS = placed(
            ModConfiguredFeatures.PATCH_LEAFY_SHRUB, VegetationPlacements.worldSurfaceSquaredWithCount(2));
    public static final Holder<PlacedFeature> PATCH_LEAFY_SHRUB_FOREST = placed(
            ModConfiguredFeatures.PATCH_LEAFY_SHRUB, VegetationPlacements.worldSurfaceSquaredWithCount(4));
    public static final Holder<PlacedFeature> PATCH_WILD_SHRUB_PLAINS = placed(
            ModConfiguredFeatures.PATCH_WILD_SHRUB, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_WILD_SHRUB_FOREST = placed(
            ModConfiguredFeatures.PATCH_WILD_SHRUB, VegetationPlacements.worldSurfaceSquaredWithCount(3));
    public static final Holder<PlacedFeature> PATCH_FERN_FOREST = placed(
            ModConfiguredFeatures.PATCH_FERN, VegetationPlacements.worldSurfaceSquaredWithCount(3));
    public static final Holder<PlacedFeature> PATCH_AZALEA_FOREST = placed(
            ModConfiguredFeatures.PATCH_AZALEA, VegetationPlacements.worldSurfaceSquaredWithCount(1));

    // --- Кусты-шапки листвы (ровно один-два на чанк, «ландшафт глаже») -------

    public static final Holder<PlacedFeature> BUSH_OAK_PLAINS = placed(
            ModConfiguredFeatures.BUSH_OAK, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> BUSH_OAK_FOREST = placed(
            ModConfiguredFeatures.BUSH_OAK, VegetationPlacements.worldSurfaceSquaredWithCount(3));

    /** Редкие наши дубы на равнинах: попытка в среднем раз в 3 чанка (ванильные дубы остаются). */
    public static final Holder<PlacedFeature> TREES_IMPROVED_OAK_PLAINS = placed(
            ModConfiguredFeatures.IMPROVED_OAK,
            treePlacementClearance(RarityFilter.onAverageOnceEvery(3)));

    /** Improved oaks replacing part of the regular forest tree density: ровно 2 попытки на чанк. */
    public static final Holder<PlacedFeature> TREES_IMPROVED_OAK_FOREST = placed(
            ModConfiguredFeatures.IMPROVED_OAK,
            treePlacementClearance(CountPlacement.of(2)));

    /** Apple oaks as an uncommon forest tree: 2 попытки на чанк (раньше 3+20%). */
    public static final Holder<PlacedFeature> TREES_APPLE_OAK_FOREST = placed(
            ModConfiguredFeatures.APPLE_OAK,
            treePlacementClearance(CountPlacement.of(2)));

    /**
     * Hero tree of the plains: rarity_filter 12 (один герой в среднем на 12 чанков).
     * Count-режим (2, затем 5 попыток на чанк) давал «рощу баобабов» — удалён.
     */
    public static final Holder<PlacedFeature> TREES_GREAT_PLAINS = placed(
            ModConfiguredFeatures.GREAT_APPLE_OAK,
            greatTreePlacement(RarityFilter.onAverageOnceEvery(12)));

    /** Hero tree of the forest: rarity_filter 9 — в густом лесе герой чуть заметнее, чем на равнинах. */
    public static final Holder<PlacedFeature> TREES_GREAT_FOREST = placed(
            ModConfiguredFeatures.GREAT_OAK,
            greatTreePlacement(RarityFilter.onAverageOnceEvery(9)));

    public static final Holder<PlacedFeature> FALLEN_LOGS_PLAINS = placed(
            ModConfiguredFeatures.FALLEN_OAK_LOG, fallenLogsPlacement(3));
    public static final Holder<PlacedFeature> FALLEN_LOGS_FOREST = placed(
            ModConfiguredFeatures.FALLEN_OAK_LOG, fallenLogsPlacement(2));

    /** Короткие обломки 1-2 бревна — «мелкий мусор» между полными стволами. */
    public static final Holder<PlacedFeature> LOGS_DEBRIS_PLAINS = placed(
            ModConfiguredFeatures.LOG_DEBRIS, fallenLogsPlacement(3));
    public static final Holder<PlacedFeature> LOGS_DEBRIS_FOREST = placed(
            ModConfiguredFeatures.LOG_DEBRIS, fallenLogsPlacement(2));

    /** Пеньки: реже упавших стволов (rarity 6 равнины / 4 лес). */
    public static final Holder<PlacedFeature> STUMP_PLAINS = placed(
            ModConfiguredFeatures.STUMP_OAK, fallenLogsPlacement(6));
    public static final Holder<PlacedFeature> STUMP_FOREST = placed(
            ModConfiguredFeatures.STUMP_OAK, fallenLogsPlacement(4));

    /**
     * Проба рек: тростник по берегам (попытка раз в 3 чанка, сверх ванильного
     * patch_sugar_cane, который уже есть в river/beach).
     */
    public static final Holder<PlacedFeature> PATCH_RIVER_REEDS = placed(
            ModConfiguredFeatures.PATCH_RIVER_REEDS,
            List.of(
                    RarityFilter.onAverageOnceEvery(3),
                    InSquarePlacement.spread(),
                    HeightmapPlacement.onHeightmap(Heightmap.Types.MOTION_BLOCKING),
                    BiomeFilter.biome()));

    /**
     * Проба рек: кувшинки на поверхности воды — размещение зеркалит ванильный
     * patch_waterlily (count + WORLD_SURFACE_WG), count 3.
     *
     * @deprecated Волна 7: из RIVER кувшинки убраны (реки — только тростник); holder
     * сохранён, в биомы не подключается. Озёра равнин/леса используют
     * {@link #PATCH_LILY_PADS_PLAINS} / {@link #PATCH_LILY_PADS_FOREST}.
     */
    @Deprecated
    public static final Holder<PlacedFeature> PATCH_LILY_PADS = placed(
            ModConfiguredFeatures.PATCH_LILY_PADS,
            List.of(
                    CountPlacement.of(3),
                    InSquarePlacement.spread(),
                    HeightmapPlacement.onHeightmap(Heightmap.Types.WORLD_SURFACE_WG),
                    BiomeFilter.biome()));

    /**
     * Кувшинки на внутренних водоёмах («озёрах») равнин: тот же placement, что и у
     * речного patch_lily_pads (count + in_square + WORLD_SURFACE_WG + biome), count 1.
     */
    public static final Holder<PlacedFeature> PATCH_LILY_PADS_PLAINS = placed(
            ModConfiguredFeatures.PATCH_LILY_PADS,
            List.of(
                    CountPlacement.of(1),
                    InSquarePlacement.spread(),
                    HeightmapPlacement.onHeightmap(Heightmap.Types.WORLD_SURFACE_WG),
                    BiomeFilter.biome()));

    /** Кувшинки на лесных водоёмах: копия placement равнин, count 1. */
    public static final Holder<PlacedFeature> PATCH_LILY_PADS_FOREST = placed(
            ModConfiguredFeatures.PATCH_LILY_PADS,
            List.of(
                    CountPlacement.of(1),
                    InSquarePlacement.spread(),
                    HeightmapPlacement.onHeightmap(Heightmap.Types.WORLD_SURFACE_WG),
                    BiomeFilter.biome()));

    // ---------------------------------------------------------------------
    // Helpers
    // ---------------------------------------------------------------------

    /**
     * Placement for the grass-block patches: {@code count} attempts per chunk, spread within
     * the chunk, snapped to the motion-blocking heightmap (the feature itself re-samples the
     * surface height for every column).
     */
    private static List<PlacementModifier> grassPatchPlacement(int count) {
        return List.of(
                CountPlacement.of(count),
                InSquarePlacement.spread(),
                HeightmapPlacement.onHeightmap(Heightmap.Types.MOTION_BLOCKING),
                BiomeFilter.biome());
    }

    /**
     * Placement для деревьев: ванильный набор + проверка чистого места,
     * чтобы деревья не ставились друг на друга и сквозь чужие кроны.
     * (Зазор {@link TreeClearancePlacement#tree()} — 2/6/1/10: шире «юбка» кроны improved дуба.)
     */
    private static List<PlacementModifier> treePlacementClearance(PlacementModifier count) {
        List<PlacementModifier> base = new java.util.ArrayList<>(VegetationPlacements.treePlacement(count));
        base.add(TreeClearancePlacement.tree());
        return List.copyOf(base);
    }

    /**
     * Placement для hero-деревьев (2x2 ствол, крона радиуса 4): один {@code attempts}-модификатор
     * (rarity_filter — герой ставится редко) + in-square разброс, зазор
     * {@code tree_clearance(radius 2, low 7, core 1, total 12)}: ствол 2x2 + ближайшая
     * юбка кроны (5x5 у земли на 7 блоков) чисты от стволов/рельефа, выше —
     * тонкий коридор 3x3 (крона радиуса 4 смешивается с чужой листвой — это нормально).
     * Вариант плана (3,7,1,12) на плотном лесу не дал ни одного героя за два прогона
     * (0/4 регионов) — нижняя полоса сужена до radius 2.
     */
    private static List<PlacementModifier> greatTreePlacement(PlacementModifier attempts) {
        return List.of(
                attempts,
                InSquarePlacement.spread(),
                SurfaceWaterDepthFilter.forMaxDepth(0),
                HeightmapPlacement.onHeightmap(Heightmap.Types.OCEAN_FLOOR),
                new TreeClearancePlacement(2, 7, 1, 12),
                BiomeFilter.biome());
    }

    /**
     * Placement for the fallen-log decorations: one attempt on average every {@code rarity}
     * chunks, spread within the chunk, on the world surface (foliage included), biome-filtered.
     */
    private static List<PlacementModifier> fallenLogsPlacement(int rarity) {
        return List.of(
                RarityFilter.onAverageOnceEvery(rarity),
                InSquarePlacement.spread(),
                HeightmapPlacement.onHeightmap(Heightmap.Types.WORLD_SURFACE),
                TreeClearancePlacement.logDecoration(),
                BiomeFilter.biome());
    }

    private static Holder<PlacedFeature> placed(Holder<ConfiguredFeature<?, ?>> feature,
                                                List<PlacementModifier> modifiers) {
        return Holder.direct(new PlacedFeature(feature, modifiers));
    }

    private static ResourceKey<PlacedFeature> placedKey(String name) {
        return ResourceKey.create(Registries.PLACED_FEATURE, new ResourceLocation("betterbiomes", name));
    }

    /**
     * Forces the static initializer of this class to run (builds all in-code placed feature
     * definitions and their registry keys). Requires {@link ModConfiguredFeatures#init()} to
     * have been called first.
     */
    public static void init() {
    }
}
