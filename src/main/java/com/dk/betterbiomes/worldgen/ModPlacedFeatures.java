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
 * {@code trees_improved_oak_plains}, {@code trees_improved_oak_forest},
 * {@code trees_apple_oak_forest}, {@code trees_great_plains}, {@code trees_great_forest},
 * {@code patch_trampled_dirt_plains}, {@code patch_trampled_dirt_forest},
 * {@code patch_flowering_dirt_plains}, {@code patch_flowering_dirt_forest},
 * {@code patch_buttercup_plains}, {@code patch_buttercup_forest},
 * {@code patch_berry_bush_zones_plains}, {@code patch_berry_bush_zones_forest},
 * {@code patch_oak_leaf_litter_plains}, {@code patch_oak_leaf_litter_forest},
 * {@code patch_pebbles_plains}, {@code patch_pebbles_forest},
 * {@code patch_trampled_grass_plains}, {@code patch_trampled_grass_forest},
 * {@code patch_improved_tall_grass_plains}, {@code patch_improved_tall_grass_forest},
 * {@code patch_poppy_plains}, {@code patch_poppy_forest}, {@code patch_cornflower_plains},
 * {@code patch_cornflower_forest}, {@code patch_dandelion_plains}, {@code patch_dandelion_forest},
 * {@code patch_oxeye_plains}, {@code patch_oxeye_forest}, {@code patch_allium_forest},
 * {@code patch_plains_bush_plains}, {@code patch_plains_bush_forest}.
 *
 * <p><b>Волна 8:</b> PF старой декорации (grass patches, люпины, ковры, пшеница, корни,
 * кустики, папоротник/азалия, цветы, кусты-шапки, упавшие брёвна/пни/обломки, тростник,
 * кувшинки) удалены вместе с JSON — в генерации остались только деревья и новая декорация.
 *
 * <p><b>Волна 9 (§6):</b> равнина — простор с небольшими естественными группами, лес —
 * неравномерная трава + акценты, ничего «через каждый блок». Цвета вернулись МАЛЕНЬКИМИ
 * РЕДКИМИ куртинами: plains poppy/cornflower/dandelion/oxeye = count 1 + rarity_filter(2);
 * forest то же + allium count 1 без rarity; тюльпаны и равнинный allium НЕ возвращены.
 * Ягодные зоны реже и компактнее, улучшенная трава в лесу count 6, земляные пятна и
 * камешки реже, добавлен куст без ягод {@code patch_plains_bush}.
 *
 * <p>Example ({@code trees_improved_oak_plains.json}):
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

    public static final ResourceKey<PlacedFeature> TREES_IMPROVED_OAK_PLAINS_KEY = placedKey("trees_improved_oak_plains");
    public static final ResourceKey<PlacedFeature> TREES_IMPROVED_OAK_FOREST_KEY = placedKey("trees_improved_oak_forest");
    public static final ResourceKey<PlacedFeature> TREES_APPLE_OAK_FOREST_KEY = placedKey("trees_apple_oak_forest");
    public static final ResourceKey<PlacedFeature> TREES_GREAT_PLAINS_KEY = placedKey("trees_great_plains");
    public static final ResourceKey<PlacedFeature> TREES_GREAT_FOREST_KEY = placedKey("trees_great_forest");
    public static final ResourceKey<PlacedFeature> PATCH_TRAMPLED_DIRT_PLAINS_KEY = placedKey("patch_trampled_dirt_plains");
    public static final ResourceKey<PlacedFeature> PATCH_TRAMPLED_DIRT_FOREST_KEY = placedKey("patch_trampled_dirt_forest");
    public static final ResourceKey<PlacedFeature> PATCH_FLOWERING_DIRT_PLAINS_KEY = placedKey("patch_flowering_dirt_plains");
    public static final ResourceKey<PlacedFeature> PATCH_FLOWERING_DIRT_FOREST_KEY = placedKey("patch_flowering_dirt_forest");
    public static final ResourceKey<PlacedFeature> PATCH_BUTTERCUP_PLAINS_KEY = placedKey("patch_buttercup_plains");
    public static final ResourceKey<PlacedFeature> PATCH_BUTTERCUP_FOREST_KEY = placedKey("patch_buttercup_forest");
    public static final ResourceKey<PlacedFeature> PATCH_BERRY_BUSH_ZONES_PLAINS_KEY = placedKey("patch_berry_bush_zones_plains");
    public static final ResourceKey<PlacedFeature> PATCH_BERRY_BUSH_ZONES_FOREST_KEY = placedKey("patch_berry_bush_zones_forest");
    public static final ResourceKey<PlacedFeature> PATCH_OAK_LEAF_LITTER_PLAINS_KEY = placedKey("patch_oak_leaf_litter_plains");
    public static final ResourceKey<PlacedFeature> PATCH_OAK_LEAF_LITTER_FOREST_KEY = placedKey("patch_oak_leaf_litter_forest");
    public static final ResourceKey<PlacedFeature> PATCH_PEBBLES_PLAINS_KEY = placedKey("patch_pebbles_plains");
    public static final ResourceKey<PlacedFeature> PATCH_PEBBLES_FOREST_KEY = placedKey("patch_pebbles_forest");
    public static final ResourceKey<PlacedFeature> PATCH_TRAMPLED_GRASS_PLAINS_KEY = placedKey("patch_trampled_grass_plains");
    public static final ResourceKey<PlacedFeature> PATCH_TRAMPLED_GRASS_FOREST_KEY = placedKey("patch_trampled_grass_forest");
    public static final ResourceKey<PlacedFeature> PATCH_IMPROVED_TALL_GRASS_PLAINS_KEY = placedKey("patch_improved_tall_grass_plains");
    public static final ResourceKey<PlacedFeature> PATCH_IMPROVED_TALL_GRASS_FOREST_KEY = placedKey("patch_improved_tall_grass_forest");
    // Волна 9 (§6): редкие маленькие куртины цветов + куст без ягод
    public static final ResourceKey<PlacedFeature> PATCH_POPPY_PLAINS_KEY = placedKey("patch_poppy_plains");
    public static final ResourceKey<PlacedFeature> PATCH_POPPY_FOREST_KEY = placedKey("patch_poppy_forest");
    public static final ResourceKey<PlacedFeature> PATCH_CORNFLOWER_PLAINS_KEY = placedKey("patch_cornflower_plains");
    public static final ResourceKey<PlacedFeature> PATCH_CORNFLOWER_FOREST_KEY = placedKey("patch_cornflower_forest");
    public static final ResourceKey<PlacedFeature> PATCH_DANDELION_PLAINS_KEY = placedKey("patch_dandelion_plains");
    public static final ResourceKey<PlacedFeature> PATCH_DANDELION_FOREST_KEY = placedKey("patch_dandelion_forest");
    public static final ResourceKey<PlacedFeature> PATCH_OXEYE_PLAINS_KEY = placedKey("patch_oxeye_plains");
    public static final ResourceKey<PlacedFeature> PATCH_OXEYE_FOREST_KEY = placedKey("patch_oxeye_forest");
    public static final ResourceKey<PlacedFeature> PATCH_ALLIUM_FOREST_KEY = placedKey("patch_allium_forest");
    public static final ResourceKey<PlacedFeature> PATCH_PLAINS_BUSH_PLAINS_KEY = placedKey("patch_plains_bush_plains");
    public static final ResourceKey<PlacedFeature> PATCH_PLAINS_BUSH_FOREST_KEY = placedKey("patch_plains_bush_forest");
    // Волна 12 (ЗАДАЧА А): водопады — один PF, биомы отбирает ModBiomeModifications
    public static final ResourceKey<PlacedFeature> WATERFALL_KEY = placedKey("waterfall");

    // ---------------------------------------------------------------------
    // In-code placed feature definitions (direct holders)
    // ---------------------------------------------------------------------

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

    // --- Волна 8: наземные пятна и растения ---------------------------------

    /** Притоптанная земля: равнины count 2, лес count 1 (волна 9 реже; heightmap MOTION_BLOCKING). */
    public static final Holder<PlacedFeature> PATCH_TRAMPLED_DIRT_PLAINS = placed(
            ModConfiguredFeatures.PATCH_TRAMPLED_DIRT, groundPatchPlacement(2));
    public static final Holder<PlacedFeature> PATCH_TRAMPLED_DIRT_FOREST = placed(
            ModConfiguredFeatures.PATCH_TRAMPLED_DIRT, groundPatchPlacement(1));

    /** Земля с цветами: равнины count 1, лес count 1 + rarity_filter(2) (волна 9 реже). */
    public static final Holder<PlacedFeature> PATCH_FLOWERING_DIRT_PLAINS = placed(
            ModConfiguredFeatures.PATCH_FLOWERING_DIRT, groundPatchPlacement(1));
    public static final Holder<PlacedFeature> PATCH_FLOWERING_DIRT_FOREST = placed(
            ModConfiguredFeatures.PATCH_FLOWERING_DIRT, rareGroundPatchPlacement(2, 1));

    /** Лютик: разброс одиночками — равнины count 2, лес count 1. */
    public static final Holder<PlacedFeature> PATCH_BUTTERCUP_PLAINS = placed(
            ModConfiguredFeatures.PATCH_BUTTERCUP,
            VegetationPlacements.worldSurfaceSquaredWithCount(2));
    public static final Holder<PlacedFeature> PATCH_BUTTERCUP_FOREST = placed(
            ModConfiguredFeatures.PATCH_BUTTERCUP,
            VegetationPlacements.worldSurfaceSquaredWithCount(1));

    /** Ягодный куст (волна 9: зоны компактнее и реже, между ними пусто):
     *  равнины rarity 5 + count 2, лес rarity 6 + count 3 (count 3 — корректирующая
     *  итерация: с count 2 было ~13.6/6400 при коридоре 15-35). */
    public static final Holder<PlacedFeature> PATCH_BERRY_BUSH_ZONES_PLAINS = placed(
            ModConfiguredFeatures.PATCH_BERRY_BUSH_ZONES, rarePatchPlacement(5, 2));
    public static final Holder<PlacedFeature> PATCH_BERRY_BUSH_ZONES_FOREST = placed(
            ModConfiguredFeatures.PATCH_BERRY_BUSH_ZONES, rarePatchPlacement(6, 3));

    /**
     * Дубовый опад: ПОСЛЕ деревьев (feature ищет ствол/крону в колонке). Heightmap
     * MOTION_BLOCKING_NO_LEAVES — origin это воздух над грунтом даже под кроной.
     * Равнины count 4, лес count 8 (волна 9: чуть реже).
     */
    public static final Holder<PlacedFeature> PATCH_OAK_LEAF_LITTER_PLAINS = placed(
            ModConfiguredFeatures.PATCH_OAK_LEAF_LITTER, leafLitterPlacement(4));
    public static final Holder<PlacedFeature> PATCH_OAK_LEAF_LITTER_FOREST = placed(
            ModConfiguredFeatures.PATCH_OAK_LEAF_LITTER, leafLitterPlacement(8));

    /** Мелкие камешки (волна 9 реже): равнины и лес — rarity 2 + count 1. */
    public static final Holder<PlacedFeature> PATCH_PEBBLES_PLAINS = placed(
            ModConfiguredFeatures.PATCH_PEBBLES, rarePatchPlacement(2, 1));
    public static final Holder<PlacedFeature> PATCH_PEBBLES_FOREST = placed(
            ModConfiguredFeatures.PATCH_PEBBLES, rarePatchPlacement(2, 1));

    /** Примятая трава: равнины count 3, лес count 1. */
    public static final Holder<PlacedFeature> PATCH_TRAMPLED_GRASS_PLAINS = placed(
            ModConfiguredFeatures.PATCH_TRAMPLED_GRASS,
            VegetationPlacements.worldSurfaceSquaredWithCount(3));
    public static final Holder<PlacedFeature> PATCH_TRAMPLED_GRASS_FOREST = placed(
            ModConfiguredFeatures.PATCH_TRAMPLED_GRASS,
            VegetationPlacements.worldSurfaceSquaredWithCount(1));

    /**
     * Улучшенная высокая трава (существующий CF patch_tall_grass_variants):
     * лес count 6 (волна 9: не перекрывать землю), равнины — редкие островки rarity 3 + count 1.
     */
    public static final Holder<PlacedFeature> PATCH_IMPROVED_TALL_GRASS_PLAINS = placed(
            ModConfiguredFeatures.PATCH_TALL_GRASS_VARIANTS, rarePatchPlacement(3, 1));
    public static final Holder<PlacedFeature> PATCH_IMPROVED_TALL_GRASS_FOREST = placed(
            ModConfiguredFeatures.PATCH_TALL_GRASS_VARIANTS,
            VegetationPlacements.worldSurfaceSquaredWithCount(6));

    // --- Волна 9 (§6): цветы маленькими редкими куртинами + куст без ягод --------

    /**
     * Цветы равнин: count 1 + rarity_filter(2) на ВСЕ flower-PF — группы есть, но не везде;
     * между куртинами открытые пространства. Тюльпаны/allium на равнинах не возвращаются.
     */
    public static final Holder<PlacedFeature> PATCH_POPPY_PLAINS = placed(
            ModConfiguredFeatures.PATCH_POPPY, rarePatchPlacement(2, 1));
    public static final Holder<PlacedFeature> PATCH_CORNFLOWER_PLAINS = placed(
            ModConfiguredFeatures.PATCH_CORNFLOWER, rarePatchPlacement(2, 1));
    public static final Holder<PlacedFeature> PATCH_DANDELION_PLAINS = placed(
            ModConfiguredFeatures.PATCH_DANDELION, rarePatchPlacement(2, 1));
    public static final Holder<PlacedFeature> PATCH_OXEYE_PLAINS = placed(
            ModConfiguredFeatures.PATCH_OXEYE, rarePatchPlacement(2, 1));

    /** Цветы леса: те же rarity 2 + count 1; allium — лесной акцент count 1 без rarity. */
    public static final Holder<PlacedFeature> PATCH_POPPY_FOREST = placed(
            ModConfiguredFeatures.PATCH_POPPY, rarePatchPlacement(2, 1));
    public static final Holder<PlacedFeature> PATCH_CORNFLOWER_FOREST = placed(
            ModConfiguredFeatures.PATCH_CORNFLOWER, rarePatchPlacement(2, 1));
    public static final Holder<PlacedFeature> PATCH_DANDELION_FOREST = placed(
            ModConfiguredFeatures.PATCH_DANDELION, rarePatchPlacement(2, 1));
    public static final Holder<PlacedFeature> PATCH_OXEYE_FOREST = placed(
            ModConfiguredFeatures.PATCH_OXEYE, rarePatchPlacement(2, 1));
    public static final Holder<PlacedFeature> PATCH_ALLIUM_FOREST = placed(
            ModConfiguredFeatures.PATCH_ALLIUM,
            VegetationPlacements.worldSurfaceSquaredWithCount(1));

    /** Куст без ягод: равнины rarity_filter(4) + count 2, лес rarity_filter(5) + count 2. */
    public static final Holder<PlacedFeature> PATCH_PLAINS_BUSH_PLAINS = placed(
            ModConfiguredFeatures.PATCH_PLAINS_BUSH, rarePatchPlacement(4, 2));
    public static final Holder<PlacedFeature> PATCH_PLAINS_BUSH_FOREST = placed(
            ModConfiguredFeatures.PATCH_PLAINS_BUSH, rarePatchPlacement(5, 2));

    // --- Волна 12 (ЗАДАЧА А): водопады ----------------------------------------

    /**
     * Водопад — событие, а не декор: rarity_filter(6) + in_square + heightmap
     * WORLD_SURFACE_WG + biome-фильтр. Горные биомы навешивает
     * {@link ModBiomeModifications#addMountainFeatures()}. Тот же расклад обязан
     * быть в JSON PF {@code waterfall.json} (1:1).
     */
    public static final Holder<PlacedFeature> WATERFALL = placed(
            ModConfiguredFeatures.WATERFALL,
            List.of(
                    RarityFilter.onAverageOnceEvery(6),
                    InSquarePlacement.spread(),
                    HeightmapPlacement.onHeightmap(Heightmap.Types.WORLD_SURFACE_WG),
                    BiomeFilter.biome()));

    // ---------------------------------------------------------------------
    // Helpers
    // ---------------------------------------------------------------------

    /**
     * Placement наземных replace-пятен (grass_block_patch): {@code count} попыток на чанк,
     * разброс по чанку, heightmap MOTION_BLOCKING (фича сама пересчитывает поверхность
     * для каждой колонки).
     */
    private static List<PlacementModifier> groundPatchPlacement(int count) {
        return List.of(
                CountPlacement.of(count),
                InSquarePlacement.spread(),
                HeightmapPlacement.onHeightmap(Heightmap.Types.MOTION_BLOCKING),
                BiomeFilter.biome());
    }

    /** То же, что {@link #groundPatchPlacement(int)}, но с rarity_filter (волна 9: лесная
     *  цветущая земля — не в каждом чанке). */
    private static List<PlacementModifier> rareGroundPatchPlacement(int rarity, int count) {
        return List.of(
                RarityFilter.onAverageOnceEvery(rarity),
                CountPlacement.of(count),
                InSquarePlacement.spread(),
                HeightmapPlacement.onHeightmap(Heightmap.Types.MOTION_BLOCKING),
                BiomeFilter.biome());
    }

    /**
     * Placement редких зон-куртин: rarity_filter + count, разброс по чанку,
     * heightmap WORLD_SURFACE_WG (как у травянистых patches), biome-фильтр.
     */
    private static List<PlacementModifier> rarePatchPlacement(int rarity, int count) {
        return List.of(
                RarityFilter.onAverageOnceEvery(rarity),
                CountPlacement.of(count),
                InSquarePlacement.spread(),
                HeightmapPlacement.onHeightmap(Heightmap.Types.WORLD_SURFACE_WG),
                BiomeFilter.biome());
    }

    /**
     * Placement дубового опада: origin обязан быть воздухом НАД ГРУНТОМ (в т.ч. под кроной),
     * поэтому heightmap MOTION_BLOCKING_NO_LEAVES (листва не считается поверхностью).
     */
    private static List<PlacementModifier> leafLitterPlacement(int count) {
        return List.of(
                CountPlacement.of(count),
                InSquarePlacement.spread(),
                HeightmapPlacement.onHeightmap(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES),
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
