package com.dk.betterbiomes.worldgen;

import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.data.worldgen.placement.PlacementUtils;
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
 * {@code bush_oak_plains}, {@code bush_oak_forest}, {@code trees_great_plains},
 * {@code trees_great_forest}, {@code trees_improved_oak_plains}, {@code trees_improved_oak_forest},
 * {@code trees_apple_oak_forest}, {@code fallen_logs_plains}, {@code fallen_logs_forest}.
 * Example ({@code trees_improved_oak_plains.json}):
 * <pre>{@code
 * {
 *     "feature": "betterbiomes:improved_oak",
 *     "placement": [
 *         { "type": "minecraft:count_extra", "count": 1, "extra_chance": 0.1, "extra_count": 1 },
 *         { "type": "minecraft:surface_water_depth_filter", "max_water_depth": 0 },
 *         { "type": "minecraft:in_square" },
 *         { "type": "minecraft:heightmap", "heightmap": "OCEAN_FLOOR" },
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
    public static final ResourceKey<PlacedFeature> BUSH_OAK_PLAINS_KEY = placedKey("bush_oak_plains");
    public static final ResourceKey<PlacedFeature> BUSH_OAK_FOREST_KEY = placedKey("bush_oak_forest");
    public static final ResourceKey<PlacedFeature> TREES_IMPROVED_OAK_PLAINS_KEY = placedKey("trees_improved_oak_plains");
    public static final ResourceKey<PlacedFeature> TREES_IMPROVED_OAK_FOREST_KEY = placedKey("trees_improved_oak_forest");
    public static final ResourceKey<PlacedFeature> TREES_APPLE_OAK_FOREST_KEY = placedKey("trees_apple_oak_forest");
    public static final ResourceKey<PlacedFeature> TREES_GREAT_PLAINS_KEY = placedKey("trees_great_plains");
    public static final ResourceKey<PlacedFeature> TREES_GREAT_FOREST_KEY = placedKey("trees_great_forest");
    public static final ResourceKey<PlacedFeature> FALLEN_LOGS_PLAINS_KEY = placedKey("fallen_logs_plains");
    public static final ResourceKey<PlacedFeature> FALLEN_LOGS_FOREST_KEY = placedKey("fallen_logs_forest");

    // ---------------------------------------------------------------------
    // In-code placed feature definitions (direct holders)
    // ---------------------------------------------------------------------

    public static final Holder<PlacedFeature> GRASS_PATCH_LUSH = placed(ModConfiguredFeatures.GRASS_PATCH_LUSH,
            grassPatchPlacement(10));
    public static final Holder<PlacedFeature> GRASS_PATCH_DRY = placed(ModConfiguredFeatures.GRASS_PATCH_DRY,
            grassPatchPlacement(6));
    public static final Holder<PlacedFeature> GRASS_PATCH_MOSSY = placed(ModConfiguredFeatures.GRASS_PATCH_MOSSY,
            grassPatchPlacement(5));

    /** Высокая трава: биомам нужны разные плотности, поэтому PF разделён (равнины гуще). */
    public static final Holder<PlacedFeature> PATCH_TALL_GRASS_PLAINS = placed(
            ModConfiguredFeatures.PATCH_TALL_GRASS_VARIANTS,
            VegetationPlacements.worldSurfaceSquaredWithCount(12));
    public static final Holder<PlacedFeature> PATCH_TALL_GRASS_FOREST = placed(
            ModConfiguredFeatures.PATCH_TALL_GRASS_VARIANTS,
            VegetationPlacements.worldSurfaceSquaredWithCount(9));

    public static final Holder<PlacedFeature> PATCH_LUPINES = placed(
            ModConfiguredFeatures.PATCH_LUPINES,
            VegetationPlacements.worldSurfaceSquaredWithCount(5));
    public static final Holder<PlacedFeature> PATCH_FLOWER_CARPETS = placed(
            ModConfiguredFeatures.PATCH_FLOWER_CARPETS,
            VegetationPlacements.worldSurfaceSquaredWithCount(3));
    public static final Holder<PlacedFeature> PATCH_WHEAT_SHEAVES = placed(
            ModConfiguredFeatures.PATCH_WHEAT_SHEAVES,
            VegetationPlacements.worldSurfaceSquaredWithCount(2));
    public static final Holder<PlacedFeature> PATCH_OAK_ROOTS = placed(
            ModConfiguredFeatures.PATCH_OAK_ROOTS,
            VegetationPlacements.worldSurfaceSquaredWithCount(3));

    // --- Однородные куртины цветов (равнины гуще, лес реже) ---------------

    public static final Holder<PlacedFeature> PATCH_POPPY_PLAINS = placed(
            ModConfiguredFeatures.PATCH_POPPY, VegetationPlacements.worldSurfaceSquaredWithCount(2));
    public static final Holder<PlacedFeature> PATCH_POPPY_FOREST = placed(
            ModConfiguredFeatures.PATCH_POPPY, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_CORNFLOWER_PLAINS = placed(
            ModConfiguredFeatures.PATCH_CORNFLOWER, VegetationPlacements.worldSurfaceSquaredWithCount(2));
    public static final Holder<PlacedFeature> PATCH_CORNFLOWER_FOREST = placed(
            ModConfiguredFeatures.PATCH_CORNFLOWER, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_DANDELION_PLAINS = placed(
            ModConfiguredFeatures.PATCH_DANDELION, VegetationPlacements.worldSurfaceSquaredWithCount(2));
    public static final Holder<PlacedFeature> PATCH_DANDELION_FOREST = placed(
            ModConfiguredFeatures.PATCH_DANDELION, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_OXEYE_PLAINS = placed(
            ModConfiguredFeatures.PATCH_OXEYE, VegetationPlacements.worldSurfaceSquaredWithCount(2));
    public static final Holder<PlacedFeature> PATCH_OXEYE_FOREST = placed(
            ModConfiguredFeatures.PATCH_OXEYE, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_ALLIUM_PLAINS = placed(
            ModConfiguredFeatures.PATCH_ALLIUM, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_ALLIUM_FOREST = placed(
            ModConfiguredFeatures.PATCH_ALLIUM, VegetationPlacements.worldSurfaceSquaredWithCount(1));
    public static final Holder<PlacedFeature> PATCH_TULIPS_PLAINS = placed(
            ModConfiguredFeatures.PATCH_TULIPS, VegetationPlacements.worldSurfaceSquaredWithCount(2));
    public static final Holder<PlacedFeature> PATCH_SHRUBS_FLOWERS_FOREST = placed(
            ModConfiguredFeatures.PATCH_SHRUBS_FLOWERS, VegetationPlacements.worldSurfaceSquaredWithCount(2));

    // --- Кусты-шапки листвы -------------------------------------------------

    public static final Holder<PlacedFeature> BUSH_OAK_PLAINS = placed(
            ModConfiguredFeatures.BUSH_OAK, VegetationPlacements.worldSurfaceSquaredWithCount(6));
    public static final Holder<PlacedFeature> BUSH_OAK_FOREST = placed(
            ModConfiguredFeatures.BUSH_OAK, VegetationPlacements.worldSurfaceSquaredWithCount(8));

    /** Sparse improved oaks scattered through the plains (1 per chunk + 10% chance of one extra). */
    public static final Holder<PlacedFeature> TREES_IMPROVED_OAK_PLAINS = placed(
            ModConfiguredFeatures.IMPROVED_OAK,
            treePlacementClearance(PlacementUtils.countExtra(1, 0.1F, 1)));

    /** Improved oaks replacing part of the regular forest tree density. */
    public static final Holder<PlacedFeature> TREES_IMPROVED_OAK_FOREST = placed(
            ModConfiguredFeatures.IMPROVED_OAK,
            treePlacementClearance(PlacementUtils.countExtra(2, 0.1F, 1)));

    /** Apple oaks as an uncommon forest tree. */
    public static final Holder<PlacedFeature> TREES_APPLE_OAK_FOREST = placed(
            ModConfiguredFeatures.APPLE_OAK,
            treePlacementClearance(PlacementUtils.countExtra(3, 0.2F, 1)));

    /** Hero tree of the plains: ~4 great apple oak attempts per chunk, wide clearance. */
    public static final Holder<PlacedFeature> TREES_GREAT_PLAINS = placed(
            ModConfiguredFeatures.GREAT_APPLE_OAK, greatTreePlacement(4));

    /** Hero tree of the forest: ~8 great oak attempts per chunk (роща giants). */
    public static final Holder<PlacedFeature> TREES_GREAT_FOREST = placed(
            ModConfiguredFeatures.GREAT_OAK, greatTreePlacement(8));

    public static final Holder<PlacedFeature> FALLEN_LOGS_PLAINS = placed(
            ModConfiguredFeatures.FALLEN_OAK_LOG, fallenLogsPlacement(5));
    public static final Holder<PlacedFeature> FALLEN_LOGS_FOREST = placed(
            ModConfiguredFeatures.FALLEN_OAK_LOG, fallenLogsPlacement(3));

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
     */
    private static List<PlacementModifier> treePlacementClearance(PlacementModifier count) {
        List<PlacementModifier> base = new java.util.ArrayList<>(VegetationPlacements.treePlacement(count));
        base.add(TreeClearancePlacement.tree());
        return List.copyOf(base);
    }

    /**
     * Placement для hero-деревьев (2x2 ствол, крона радиуса 4): несколько попыток на чанк
     * вместо rarity (in-square даёт разброс, а vanilla canFit сам не ставит стволы вплотную),
     * зазор {@code tree_clearance(radius 1, low 5, core 1, total 11)}:
     * нижняя лента проверяет только колонки стволов/рельеф вокруг будущих 2x2 ног,
     * выше — чистый коридор 3x3 под крону, иначе в лесу attempts почти всегда падали.
     */
    private static List<PlacementModifier> greatTreePlacement(int count) {
        return List.of(
                CountPlacement.of(count),
                InSquarePlacement.spread(),
                SurfaceWaterDepthFilter.forMaxDepth(0),
                HeightmapPlacement.onHeightmap(Heightmap.Types.OCEAN_FLOOR),
                new TreeClearancePlacement(1, 5, 1, 11),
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
