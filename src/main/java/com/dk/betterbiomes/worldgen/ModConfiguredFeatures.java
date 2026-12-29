package com.dk.betterbiomes.worldgen;

import com.dk.betterbiomes.block.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.data.worldgen.placement.PlacementUtils;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.random.SimpleWeightedRandomList;
import net.minecraft.util.valueproviders.BiasedToBottomInt;
import net.minecraft.util.valueproviders.UniformInt;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.level.levelgen.blockpredicates.BlockPredicate;
import net.minecraft.world.level.levelgen.feature.ConfiguredFeature;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.configurations.BlockColumnConfiguration;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;
import net.minecraft.world.level.levelgen.feature.configurations.RandomPatchConfiguration;
import net.minecraft.world.level.levelgen.feature.configurations.SimpleBlockConfiguration;
import net.minecraft.world.level.levelgen.feature.configurations.TreeConfiguration;
import net.minecraft.world.level.levelgen.feature.featuresize.TwoLayersFeatureSize;
import net.minecraft.world.level.levelgen.feature.stateproviders.BlockStateProvider;
import net.minecraft.world.level.levelgen.feature.stateproviders.WeightedStateProvider;
import net.minecraft.world.level.levelgen.feature.treedecorators.BeehiveDecorator;
import net.minecraft.world.level.levelgen.feature.trunkplacers.GiantTrunkPlacer;
import net.minecraft.world.level.levelgen.feature.trunkplacers.StraightTrunkPlacer;
import net.minecraft.world.level.levelgen.placement.BlockPredicateFilter;
import net.minecraft.world.level.levelgen.placement.PlacementModifier;

import java.util.List;

/**
 * The mod's configured features.
 *
 * <p><b>Important (Minecraft 1.20.1):</b> {@code CONFIGURED_FEATURE} and {@code PLACED_FEATURE}
 * are <i>datapack</i> registries since 1.19.4/1.20 - there is no writable built-in registry for
 * them at runtime any more (the old {@code net.minecraft.data.BuiltinRegistries.CONFIGURED_FEATURE}
 * no longer exists). Vanilla content is loaded from JSON inside the jar
 * ({@code data/minecraft/worldgen/...}), and mods ship their content as JSON in the mod jar as
 * well ({@code data/<modid>/worldgen/configured_feature/*.json} and {@code .../placed_feature/*.json};
 * Fabric Loader exposes mod-jar data folders as datapack content automatically).
 *
 * <p>This class therefore does two things:
 * <ul>
 *     <li>registers the mod's custom {@link Feature} types in the <i>static</i>
 *     {@code BuiltInRegistries.FEATURE} registry (this works from code in 1.20.1):
 *     {@code betterbiomes:grass_block_patch} and {@code betterbiomes:fallen_log};</li>
 *     <li>builds every configured feature in code as an in-memory {@link Holder} (direct holder)
 *     and exposes the {@link ResourceKey}s that the datapack JSON entries must use.</li>
 * </ul>
 *
 * <p>For the biome wiring in {@link ModBiomeModifications} to resolve, matching JSON files must
 * exist under {@code data/betterbiomes/worldgen/configured_feature/} with exactly these ids:
 * {@code improved_oak}, {@code apple_oak}, {@code great_apple_oak}, {@code great_oak},
 * {@code grass_patch_lush}, {@code grass_patch_dry}, {@code grass_patch_mossy},
 * {@code fallen_oak_log}, {@code patch_tall_grass_variants}, {@code patch_lupines},
 * {@code patch_flower_carpets}, {@code patch_wheat_sheaves}, {@code patch_oak_roots},
 * {@code patch_poppy}, {@code patch_cornflower}, {@code patch_dandelion}, {@code patch_oxeye},
 * {@code patch_allium}, {@code patch_tulips}, {@code patch_shrubs_flowers}, {@code bush_oak},
 * {@code patch_river_reeds}, {@code patch_lily_pads}.
 * The in-code definitions below are the canonical source for their contents, e.g. the improved
 * oak JSON:
 * <pre>{@code
 * {
 *     "type": "minecraft:tree",
 *     "config": {
 *         "trunk_provider": { "type": "minecraft:simple", "state": { "Name": "minecraft:oak_log" } },
 *         "trunk_placer": { "type": "minecraft:straight_trunk_placer", "base_height": 4, "height_rand_a": 2, "height_rand_b": 0 },
 *         "foliage_provider": {
 *             "type": "minecraft:weighted_state_provider",
 *             "entries": [
 *                 { "weight": 90, "data": { "Name": "minecraft:oak_leaves" } },
 *                 { "weight": 10, "data": { "Name": "betterbiomes:apple_oak_leaves" } }
 *             ]
 *         },
 *         "foliage_placer": { "type": "betterbiomes:wide_crown", "radius": 3 },
 *         "minimum_size": { "type": "minecraft:two_layers_feature_size", "limit": 1, "lower_size": 0, "upper_size": 2 },
 *         "dirt_provider": { "type": "minecraft:simple", "state": { "Name": "minecraft:dirt" } },
 *         "decorators": [ { "type": "minecraft:beehive", "probability": 0.02 } ]
 *     }
 * }
 * }</pre>
 */
public class ModConfiguredFeatures {

    // ---------------------------------------------------------------------
    // Custom feature types (static registry - registered from code, works)
    // ---------------------------------------------------------------------

    public static final GrassBlockPatchFeature GRASS_BLOCK_PATCH = Registry.register(
            BuiltInRegistries.FEATURE,
            new ResourceLocation("betterbiomes", "grass_block_patch"),
            GrassBlockPatchFeature.INSTANCE);

    public static final FallenLogFeature FALLEN_LOG_FEATURE = Registry.register(
            BuiltInRegistries.FEATURE,
            new ResourceLocation("betterbiomes", "fallen_log"),
            FallenLogFeature.INSTANCE);

    // ---------------------------------------------------------------------
    // Registry keys (ids of the datapack JSON entries)
    // ---------------------------------------------------------------------

    public static final ResourceKey<ConfiguredFeature<?, ?>> IMPROVED_OAK_KEY = configuredKey("improved_oak");
    public static final ResourceKey<ConfiguredFeature<?, ?>> APPLE_OAK_KEY = configuredKey("apple_oak");
    public static final ResourceKey<ConfiguredFeature<?, ?>> GREAT_APPLE_OAK_KEY = configuredKey("great_apple_oak");
    public static final ResourceKey<ConfiguredFeature<?, ?>> GREAT_OAK_KEY = configuredKey("great_oak");
    public static final ResourceKey<ConfiguredFeature<?, ?>> GRASS_PATCH_LUSH_KEY = configuredKey("grass_patch_lush");
    public static final ResourceKey<ConfiguredFeature<?, ?>> GRASS_PATCH_DRY_KEY = configuredKey("grass_patch_dry");
    public static final ResourceKey<ConfiguredFeature<?, ?>> GRASS_PATCH_MOSSY_KEY = configuredKey("grass_patch_mossy");
    public static final ResourceKey<ConfiguredFeature<?, ?>> FALLEN_OAK_LOG_KEY = configuredKey("fallen_oak_log");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_TALL_GRASS_VARIANTS_KEY = configuredKey("patch_tall_grass_variants");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_LUPINES_KEY = configuredKey("patch_lupines");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_FLOWER_CARPETS_KEY = configuredKey("patch_flower_carpets");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_WHEAT_SHEAVES_KEY = configuredKey("patch_wheat_sheaves");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_OAK_ROOTS_KEY = configuredKey("patch_oak_roots");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_POPPY_KEY = configuredKey("patch_poppy");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_CORNFLOWER_KEY = configuredKey("patch_cornflower");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_DANDELION_KEY = configuredKey("patch_dandelion");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_OXEY_KEY = configuredKey("patch_oxeye");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_ALLIUM_KEY = configuredKey("patch_allium");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_TULIPS_KEY = configuredKey("patch_tulips");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_SHRUBS_FLOWERS_KEY = configuredKey("patch_shrubs_flowers");
    public static final ResourceKey<ConfiguredFeature<?, ?>> BUSH_OAK_KEY = configuredKey("bush_oak");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_RIVER_REEDS_KEY = configuredKey("patch_river_reeds");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_LILY_PADS_KEY = configuredKey("patch_lily_pads");

    // ---------------------------------------------------------------------
    // In-code configured feature definitions (direct holders)
    // ---------------------------------------------------------------------

    /** Inline filter used by every flower/grass patch: only overwrite air. */
    private static final BlockPredicate ONLY_IN_AIR_PREDICATE = BlockPredicate.matchesBlocks(Blocks.AIR);

    /** Inline filter used by every flower/grass patch: only overwrite air. */
    private static final PlacementModifier ONLY_IN_AIR =
            BlockPredicateFilter.forPredicate(ONLY_IN_AIR_PREDICATE);

    /** Improved oak: 4-6 block trunk, wide crown, 4% apple leaves, 2% beehive. */
    public static final Holder<ConfiguredFeature<?, ?>> IMPROVED_OAK = Holder.direct(
            new ConfiguredFeature<>(Feature.TREE, oakConfiguration(4, 2, 96, 4, 0.02F)));

    /** Apple oak: taller trunk variance, 40% apple leaves, 3% beehive. */
    public static final Holder<ConfiguredFeature<?, ?>> APPLE_OAK = Holder.direct(
            new ConfiguredFeature<>(Feature.TREE, oakConfiguration(4, 3, 60, 40, 0.03F)));

    /**
     * Hero tree of the plains: 2x2 giant-oak trunk (6-9 blocks), wide crown of radius 4,
     * 40% apple leaves, 3% beehive. Placed rarely through {@code trees_great_plains}.
     */
    public static final Holder<ConfiguredFeature<?, ?>> GREAT_APPLE_OAK = Holder.direct(
            new ConfiguredFeature<>(Feature.TREE, greatOakConfiguration(6, 3, 60, 40, 0.03F)));

    /** Hero tree of the forest: same silhouette, mostly plain leaves (8% apple), 2% beehive. */
    public static final Holder<ConfiguredFeature<?, ?>> GREAT_OAK = Holder.direct(
            new ConfiguredFeature<>(Feature.TREE, greatOakConfiguration(6, 2, 92, 8, 0.02F)));

    public static final Holder<ConfiguredFeature<?, ?>> GRASS_PATCH_LUSH =
            grassPatch(ModBlocks.LUSH_GRASS_BLOCK, 3, 0.9F);
    public static final Holder<ConfiguredFeature<?, ?>> GRASS_PATCH_DRY =
            grassPatch(ModBlocks.DRY_GRASS_BLOCK, 2, 0.8F);
    public static final Holder<ConfiguredFeature<?, ?>> GRASS_PATCH_MOSSY =
            grassPatch(ModBlocks.MOSSY_GRASS_BLOCK, 2, 0.7F);

    public static final Holder<ConfiguredFeature<?, ?>> FALLEN_OAK_LOG = Holder.direct(
            new ConfiguredFeature<>(FALLEN_LOG_FEATURE, NoneFeatureConfiguration.INSTANCE));

    /** Три вида высокой травы (одинаковый цвет, разные расположения пикселей), плотная куртина. */
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_TALL_GRASS_VARIANTS = Holder.direct(
            new ConfiguredFeature<>(Feature.RANDOM_PATCH, new RandomPatchConfiguration(48, 7, 3,
                    PlacementUtils.inlinePlaced(Feature.SIMPLE_BLOCK, new SimpleBlockConfiguration(
                            new WeightedStateProvider(SimpleWeightedRandomList.<BlockState>builder()
                                    .add(ModBlocks.LUSH_TALL_GRASS.defaultBlockState(), 45)
                                    .add(ModBlocks.WILD_TALL_GRASS.defaultBlockState(), 30)
                                    .add(ModBlocks.BUSHY_TALL_GRASS.defaultBlockState(), 25)))))));

    public static final Holder<ConfiguredFeature<?, ?>> PATCH_LUPINES = Holder.direct(
            new ConfiguredFeature<>(Feature.RANDOM_PATCH, new RandomPatchConfiguration(10, 6, 2,
                    PlacementUtils.inlinePlaced(Feature.SIMPLE_BLOCK, new SimpleBlockConfiguration(
                            new WeightedStateProvider(SimpleWeightedRandomList.<BlockState>builder()
                                    .add(ModBlocks.PINK_LUPINE.defaultBlockState(), 70)
                                    .add(ModBlocks.VIOLET_LUPINE.defaultBlockState(), 30)))))));

    /** Лежачие коврики: частые небольшие пятна («парочка иногда»). */
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_FLOWER_CARPETS = Holder.direct(
            new ConfiguredFeature<>(Feature.RANDOM_PATCH, new RandomPatchConfiguration(8, 4, 2,
                    PlacementUtils.inlinePlaced(Feature.SIMPLE_BLOCK, new SimpleBlockConfiguration(
                            new WeightedStateProvider(SimpleWeightedRandomList.<BlockState>builder()
                                    .add(ModBlocks.PINK_FLOWER_CARPET.defaultBlockState(), 50)
                                    .add(ModBlocks.WHITE_FLOWER_CARPET.defaultBlockState(), 50)))))));

    public static final Holder<ConfiguredFeature<?, ?>> PATCH_WHEAT_SHEAVES = Holder.direct(
            new ConfiguredFeature<>(Feature.RANDOM_PATCH, new RandomPatchConfiguration(7, 2, 1,
                    PlacementUtils.inlinePlaced(Feature.SIMPLE_BLOCK, new SimpleBlockConfiguration(
                            BlockStateProvider.simple(ModBlocks.WHEAT_SHEAF))))));

    public static final Holder<ConfiguredFeature<?, ?>> PATCH_OAK_ROOTS = Holder.direct(
            new ConfiguredFeature<>(Feature.RANDOM_PATCH, new RandomPatchConfiguration(10, 5, 2,
                    PlacementUtils.inlinePlaced(Feature.SIMPLE_BLOCK, new SimpleBlockConfiguration(
                            BlockStateProvider.simple(ModBlocks.OAK_ROOTS))))));

    // --- Одновидовые плотные куртины цветов («луг Nature X») ----------------
    // Все patches: xz_spread 3 и y_spread 1 -> компактное пятно ~7x7 на уровне
    // поверхности; inline-фильтр «только воздух» не даёт цветам заменять блоки.

    public static final Holder<ConfiguredFeature<?, ?>> PATCH_POPPY =
            singleFlowerPatch(Blocks.POPPY, 3);
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_CORNFLOWER =
            singleFlowerPatch(Blocks.CORNFLOWER, 3);
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_DANDELION =
            singleFlowerPatch(Blocks.DANDELION, 3);
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_OXEYE =
            singleFlowerPatch(Blocks.OXEYE_DAISY, 3);
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_ALLIUM =
            singleFlowerPatch(Blocks.ALLIUM, 3);

    /** Куртина тюльпанов (только равнины): четыре цвета равновероятно, один цвет на куртину не гарантируется, но пятна получаются пастельными. */
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_TULIPS = weightedFlowerPatch(
            SimpleWeightedRandomList.<BlockState>builder()
                    .add(Blocks.RED_TULIP.defaultBlockState(), 25)
                    .add(Blocks.ORANGE_TULIP.defaultBlockState(), 25)
                    .add(Blocks.WHITE_TULIP.defaultBlockState(), 25)
                    .add(Blocks.PINK_TULIP.defaultBlockState(), 25)
                    .build(),
            3);

    /**
     * Куртины садовых кустов (только лес): сирень/шиповник/пион. SimpleBlockFeature
     * сам достраивает верхнюю половину DoublePlantBlock, если над точкой пусто.
     */
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_SHRUBS_FLOWERS = weightedFlowerPatch(
            SimpleWeightedRandomList.<BlockState>builder()
                    .add(Blocks.LILAC.defaultBlockState(), 40)
                    .add(Blocks.ROSE_BUSH.defaultBlockState(), 30)
                    .add(Blocks.PEONY.defaultBlockState(), 30)
                    .build(),
            4);

    /**
     * Куст-шапка листвы: колонка 1-2 блока дубовых листьев (persistent=true, не
     * осыпает сама себя) поверх травы. Обёрнут в random_patch (tries 6, xz 6, y 1), поэтому
     * куртины получаются небольшими и разрежёнными. Фильтр размещения требует,
     * чтобы точка была воздухом, а под ней — твёрдым блоком (куст не висит в воздухе).
     */
    public static final Holder<ConfiguredFeature<?, ?>> BUSH_OAK = Holder.direct(
            new ConfiguredFeature<>(Feature.RANDOM_PATCH, new RandomPatchConfiguration(6, 6, 1,
                    PlacementUtils.inlinePlaced(Feature.BLOCK_COLUMN,
                            new BlockColumnConfiguration(
                                    List.of(BlockColumnConfiguration.layer(
                                            UniformInt.of(1, 2),
                                            BlockStateProvider.simple(persistentOakLeaves()))),
                                    Direction.UP,
                                    BlockPredicate.matchesBlocks(Blocks.AIR),
                                    false),
                            BlockPredicateFilter.forPredicate(BlockPredicate.allOf(
                                    ONLY_IN_AIR_PREDICATE,
                                    BlockPredicate.not(BlockPredicate.solid(new BlockPos(0, -1, 0)))))))));

    /**
     * Проба рек: тростник по берегам. Точное зеркало ванильного {@code patch_sugar_cane}
     * (block_column biased_to_bottom 2-4, тот же inline-фильтр «воздух + would_survive +
     * вода по диагоналям снизу»), но tries 12 вместо 20 — берег украшаем, не забиваем.
     */
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_RIVER_REEDS = Holder.direct(
            new ConfiguredFeature<>(Feature.RANDOM_PATCH, new RandomPatchConfiguration(12, 4, 0,
                    PlacementUtils.inlinePlaced(Feature.BLOCK_COLUMN,
                            new BlockColumnConfiguration(
                                    List.of(BlockColumnConfiguration.layer(
                                            BiasedToBottomInt.of(2, 4),
                                            BlockStateProvider.simple(sugarCane()))),
                                    Direction.UP,
                                    BlockPredicate.matchesBlocks(Blocks.AIR),
                                    false),
                            BlockPredicateFilter.forPredicate(BlockPredicate.allOf(
                                    BlockPredicate.matchesBlocks(Blocks.AIR),
                                    BlockPredicate.wouldSurvive(sugarCane(), BlockPos.ZERO),
                                    BlockPredicate.anyOf(
                                            BlockPredicate.matchesFluids(new BlockPos(1, -1, 0),
                                                    Fluids.WATER, Fluids.FLOWING_WATER),
                                            BlockPredicate.matchesFluids(new BlockPos(-1, -1, 0),
                                                    Fluids.WATER, Fluids.FLOWING_WATER),
                                            BlockPredicate.matchesFluids(new BlockPos(0, -1, 1),
                                                    Fluids.WATER, Fluids.FLOWING_WATER),
                                            BlockPredicate.matchesFluids(new BlockPos(0, -1, -1),
                                                    Fluids.WATER, Fluids.FLOWING_WATER))))))));

    /** Кувшинки на воде: зеркало ванильного {@code patch_waterlily} (tries 10, xz 7, y 3). */
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_LILY_PADS = Holder.direct(
            new ConfiguredFeature<>(Feature.RANDOM_PATCH, new RandomPatchConfiguration(10, 7, 3,
                    PlacementUtils.inlinePlaced(Feature.SIMPLE_BLOCK,
                            new SimpleBlockConfiguration(BlockStateProvider.simple(Blocks.LILY_PAD)),
                            ONLY_IN_AIR))));

    // ---------------------------------------------------------------------
    // Helpers
    // ---------------------------------------------------------------------

    /** Состояние тростника как в ванильном JSON (age=0 по умолчанию). */
    private static BlockState sugarCane() {
        return Blocks.SUGAR_CANE.defaultBlockState();
    }

    /** Куртина из одного vanilla-цветка: random_patch(tries, 3, 1) -> simple_block, только воздух. */
    private static Holder<ConfiguredFeature<?, ?>> singleFlowerPatch(Block flower, int tries) {
        return Holder.direct(new ConfiguredFeature<>(Feature.RANDOM_PATCH,
                new RandomPatchConfiguration(tries, 3, 1,
                        PlacementUtils.inlinePlaced(Feature.SIMPLE_BLOCK,
                                new SimpleBlockConfiguration(BlockStateProvider.simple(flower)),
                                ONLY_IN_AIR))));
    }

    /** Куртина из взвешенного набора состояний (цветы/кусты), та же геометрия, что и singleFlowerPatch. */
    private static Holder<ConfiguredFeature<?, ?>> weightedFlowerPatch(SimpleWeightedRandomList<BlockState> states, int tries) {
        return Holder.direct(new ConfiguredFeature<>(Feature.RANDOM_PATCH,
                new RandomPatchConfiguration(tries, 3, 1,
                        PlacementUtils.inlinePlaced(Feature.SIMPLE_BLOCK,
                                new SimpleBlockConfiguration(new WeightedStateProvider(states)),
                                ONLY_IN_AIR))));
    }

    private static TreeConfiguration oakConfiguration(int baseHeight, int heightRandA,
                                                      int plainLeavesWeight, int appleLeavesWeight,
                                                      float beehiveProbability) {
        return treeConfiguration(baseHeight, heightRandA, plainLeavesWeight, appleLeavesWeight,
                beehiveProbability, new StraightTrunkPlacer(baseHeight, heightRandA, 0), 3,
                new TwoLayersFeatureSize(1, 0, 2));
    }

    /**
     * Конфиг «богатырского» дуба: ствол 2x2 через vanilla {@link GiantTrunkPlacer}
     * (ровно 2x2, один attachment листвы сверху, без боковых ветвей mega_jungle),
     * купол листвы betterbiomes:wide_crown радиуса 4.
     */
    private static TreeConfiguration greatOakConfiguration(int baseHeight, int heightRandA,
                                                           int plainLeavesWeight, int appleLeavesWeight,
                                                           float beehiveProbability) {
        return treeConfiguration(baseHeight, heightRandA, plainLeavesWeight, appleLeavesWeight,
                beehiveProbability, new GiantTrunkPlacer(baseHeight, heightRandA, 0), 4,
                new TwoLayersFeatureSize(1, 0, 1));
    }

    private static TreeConfiguration treeConfiguration(int baseHeight, int heightRandA,
                                                       int plainLeavesWeight, int appleLeavesWeight,
                                                       float beehiveProbability,
                                                       net.minecraft.world.level.levelgen.feature.trunkplacers.TrunkPlacer trunkPlacer,
                                                       int crownRadius,
                                                       TwoLayersFeatureSize minimumSize) {
        // Обычная листва ставится persistent=true (не осыпается после рубки),
        // яблочная — обычная (osыпается при удалении ствола и роняет яблоки).
        WeightedStateProvider foliageProvider = new WeightedStateProvider(
                SimpleWeightedRandomList.<BlockState>builder()
                        .add(persistentOakLeaves(), plainLeavesWeight)
                        .add(ModBlocks.APPLE_OAK_LEAVES.defaultBlockState(), appleLeavesWeight));

        return new TreeConfiguration.TreeConfigurationBuilder(
                BlockStateProvider.simple(Blocks.OAK_LOG),
                trunkPlacer,
                foliageProvider,
                new WideCrownFoliagePlacer(crownRadius),
                minimumSize)
                .dirt(BlockStateProvider.simple(Blocks.DIRT))
                .decorators(List.of(new BeehiveDecorator(beehiveProbability)))
                .build();
    }

    private static BlockState persistentOakLeaves() {
        return Blocks.OAK_LEAVES.defaultBlockState()
                .setValue(BlockStateProperties.PERSISTENT, true);
    }

    private static Holder<ConfiguredFeature<?, ?>> grassPatch(Block state, int radius, float chance) {
        return Holder.direct(new ConfiguredFeature<>(GRASS_BLOCK_PATCH,
                new GrassBlockPatchFeature.GrassPatchConfig(state.defaultBlockState(), radius, chance)));
    }

    private static ResourceKey<ConfiguredFeature<?, ?>> configuredKey(String name) {
        return ResourceKey.create(Registries.CONFIGURED_FEATURE, new ResourceLocation("betterbiomes", name));
    }

    /**
     * Forces the static initializer of this class to run: registers the custom feature types
     * and builds all in-code configured feature definitions. Must run before
     * {@link ModPlacedFeatures#init()}.
     */
    public static void init() {
    }
}
