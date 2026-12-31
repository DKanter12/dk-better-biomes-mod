package com.dk.betterbiomes.worldgen;

import com.dk.betterbiomes.block.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.data.worldgen.placement.PlacementUtils;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.random.SimpleWeightedRandomList;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.levelgen.blockpredicates.BlockPredicate;
import net.minecraft.world.level.levelgen.feature.ConfiguredFeature;
import net.minecraft.world.level.levelgen.feature.Feature;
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
 * are <i>datapack</i> registries - mods ship their content as JSON in the mod jar
 * ({@code data/<modid>/worldgen/configured_feature/*.json} and {@code .../placed_feature/*.json}).
 *
 * <p>This class therefore does two things:
 * <ul>
 *     <li>registers the mod's custom {@link Feature} types in the <i>static</i>
 *     {@code BuiltInRegistries.FEATURE} registry: {@code betterbiomes:grass_block_patch},
 *     {@code betterbiomes:oak_leaf_litter} and {@code betterbiomes:waterfall} (волна 12);</li>
 *     <li>builds every configured feature in code as an in-memory {@link Holder} (direct holder)
 *     and exposes the {@link ResourceKey}s that the datapack JSON entries must use.</li>
 * </ul>
 *
 * <p><b>Волна 8:</b> генерация пересобрана — старая декорация (grass patches, люпины, ковры,
 * пшеница, упавшие брёвна/пни/обломки, корни, кустики, папоротник/азалия, куртины цветов,
 * тростник, кувшинки) из биомов убрана вместе со своими CF/PF JSON и holder'ами. Остались
 * только деревья и высокая трава, добавлены: притоптанная/цветущая земля, лютик, ягодный куст,
 * дубовый опад, камешки, примятая трава.
 *
 * <p><b>Волна 9 (§6):</b> равнина — простор с небольшими естественными группами, лес —
 * неравномерная улучшенная трава + акценты. Возвращены цветы МАЛЕНЬКИМИ РЕДКИМИ куртинами
 * (tries 3, xz 2 — poppy/cornflower/dandelion/oxeye + allium только в лесу; тюльпаны не
 * возвращаются; tries 5 из ТЗ давал ~114/6400 при коридоре 40-90 — корректирующая итерация),
 * добавлен куст без ягод {@code patch_plains_bush}; ягодные зоны компактнее
 * и реже (tries 8, xz 3; лес count 3 — итерация по коридору 15-35), улучшенная трава тише
 * (tries 40), земляные пятна реже (chance 0.6/0.5).
 *
 * <p>For the biome wiring in {@link ModBiomeModifications} to resolve, matching JSON files must
 * exist under {@code data/betterbiomes/worldgen/configured_feature/} with exactly these ids:
 * {@code improved_oak}, {@code apple_oak}, {@code great_apple_oak}, {@code great_oak},
 * {@code patch_tall_grass_variants}, {@code patch_trampled_dirt}, {@code patch_flowering_dirt},
 * {@code patch_buttercup}, {@code patch_berry_bush_zones}, {@code patch_oak_leaf_litter},
 * {@code patch_pebbles}, {@code patch_trampled_grass}, {@code patch_poppy},
 * {@code patch_cornflower}, {@code patch_dandelion}, {@code patch_oxeye}, {@code patch_allium},
 * {@code patch_plains_bush}.
 */
public class ModConfiguredFeatures {

    // ---------------------------------------------------------------------
    // Custom feature types (static registry - registered from code, works)
    // ---------------------------------------------------------------------

    public static final GrassBlockPatchFeature GRASS_BLOCK_PATCH = Registry.register(
            BuiltInRegistries.FEATURE,
            new ResourceLocation("betterbiomes", "grass_block_patch"),
            GrassBlockPatchFeature.INSTANCE);

    public static final OakLeafLitterFeature OAK_LEAF_LITTER_FEATURE = Registry.register(
            BuiltInRegistries.FEATURE,
            new ResourceLocation("betterbiomes", "oak_leaf_litter"),
            OakLeafLitterFeature.INSTANCE);

    /** Волна 12 (ЗАДАЧА А): естественные водопады на горных уступах. */
    public static final WaterfallFeature WATERFALL_FEATURE = Registry.register(
            BuiltInRegistries.FEATURE,
            new ResourceLocation("betterbiomes", "waterfall"),
            WaterfallFeature.INSTANCE);

    // ---------------------------------------------------------------------
    // Registry keys (ids of the datapack JSON entries)
    // ---------------------------------------------------------------------

    public static final ResourceKey<ConfiguredFeature<?, ?>> IMPROVED_OAK_KEY = configuredKey("improved_oak");
    public static final ResourceKey<ConfiguredFeature<?, ?>> APPLE_OAK_KEY = configuredKey("apple_oak");
    public static final ResourceKey<ConfiguredFeature<?, ?>> GREAT_APPLE_OAK_KEY = configuredKey("great_apple_oak");
    public static final ResourceKey<ConfiguredFeature<?, ?>> GREAT_OAK_KEY = configuredKey("great_oak");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_TALL_GRASS_VARIANTS_KEY = configuredKey("patch_tall_grass_variants");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_TRAMPLED_DIRT_KEY = configuredKey("patch_trampled_dirt");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_FLOWERING_DIRT_KEY = configuredKey("patch_flowering_dirt");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_BUTTERCUP_KEY = configuredKey("patch_buttercup");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_BERRY_BUSH_ZONES_KEY = configuredKey("patch_berry_bush_zones");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_OAK_LEAF_LITTER_KEY = configuredKey("patch_oak_leaf_litter");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_PEBBLES_KEY = configuredKey("patch_pebbles");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_TRAMPLED_GRASS_KEY = configuredKey("patch_trampled_grass");
    // Волна 9 (§6): цветы маленькими редкими куртинами + куст без ягод
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_POPPY_KEY = configuredKey("patch_poppy");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_CORNFLOWER_KEY = configuredKey("patch_cornflower");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_DANDELION_KEY = configuredKey("patch_dandelion");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_OXEYE_KEY = configuredKey("patch_oxeye");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_ALLIUM_KEY = configuredKey("patch_allium");
    public static final ResourceKey<ConfiguredFeature<?, ?>> PATCH_PLAINS_BUSH_KEY = configuredKey("patch_plains_bush");
    // Волна 12 (ЗАДАЧА А): водопады
    public static final ResourceKey<ConfiguredFeature<?, ?>> WATERFALL_KEY = configuredKey("waterfall");

    // ---------------------------------------------------------------------
    // In-code configured feature definitions (direct holders)
    // ---------------------------------------------------------------------

    /** Inline filter used by every flower/grass patch: only overwrite air. */
    private static final BlockPredicate ONLY_IN_AIR_PREDICATE = BlockPredicate.matchesBlocks(Blocks.AIR);

    /**
     * Растение не должно стоять на листве или бревне (чужая крона, упавший ствол):
     * опора снизу — не тег {@code minecraft:leaves} и не {@code minecraft:logs}.
     */
    private static final BlockPredicate NOT_ON_TREE_PREDICATE = BlockPredicate.allOf(
            BlockPredicate.not(BlockPredicate.matchesTag(new BlockPos(0, -1, 0), BlockTags.LEAVES)),
            BlockPredicate.not(BlockPredicate.matchesTag(new BlockPos(0, -1, 0), BlockTags.LOGS)));

    /** Inline-фильтр всех наших травянистых patches: воздух в точке + не на листве/бревне. */
    private static final PlacementModifier ONLY_IN_AIR_ON_GROUND =
            BlockPredicateFilter.forPredicate(BlockPredicate.allOf(ONLY_IN_AIR_PREDICATE, NOT_ON_TREE_PREDICATE));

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

    /** Три вида высокой травы (одинаковый цвет, разные расположения пикселей), плотная куртина.
     *  Волна 9: tries 48 → 40 — трава не должна перекрывать землю. */
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_TALL_GRASS_VARIANTS = Holder.direct(
            new ConfiguredFeature<>(Feature.RANDOM_PATCH, new RandomPatchConfiguration(40, 7, 1,
                    PlacementUtils.inlinePlaced(Feature.SIMPLE_BLOCK, new SimpleBlockConfiguration(
                            new WeightedStateProvider(SimpleWeightedRandomList.<BlockState>builder()
                                    .add(ModBlocks.LUSH_TALL_GRASS.defaultBlockState(), 45)
                                    .add(ModBlocks.WILD_TALL_GRASS.defaultBlockState(), 30)
                                    .add(ModBlocks.BUSHY_TALL_GRASS.defaultBlockState(), 25))),
                            ONLY_IN_AIR_ON_GROUND))));

    // --- Волна 8: «обжитая» равнина -----------------------------------------

    /** Притоптанная земля: replace-пятна grass_block (radius 2, chance 0.6 — волна 9 реже). */
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_TRAMPLED_DIRT =
            grassPatch(ModBlocks.TRAMPLED_DIRT, 2, 0.6F);

    /** Земля с цветами: тот же replace-feature (radius 2, chance 0.5 — волна 9 реже). */
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_FLOWERING_DIRT =
            grassPatch(ModBlocks.FLOWERING_DIRT, 2, 0.5F);

    /** Лютик: редкие одиночки (random_patch tries 6, xz 8, y 1). */
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_BUTTERCUP = simplePatch(
            ModBlocks.BUTTERCUP.defaultBlockState(), 6, 8, 1);

    /** Ягодный куст: зоны-куртины (волна 9: компактнее — random_patch tries 8, xz 3, y 1),
     *  сажаем age 0. */
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_BERRY_BUSH_ZONES = simplePatch(
            ModBlocks.PLAINS_BERRY_BUSH.defaultBlockState(), 8, 3, 1);

    /** Дубовый опад: собственный feature (ствол/крона/соседний опад + цепочка). */
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_OAK_LEAF_LITTER = Holder.direct(
            new ConfiguredFeature<>(OAK_LEAF_LITTER_FEATURE, NoneFeatureConfiguration.INSTANCE));

    /** Мелкие камешки: random_patch tries 8, xz 6, y 1. */
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_PEBBLES = simplePatch(
            ModBlocks.PEBBLES.defaultBlockState(), 8, 6, 1);

    /** Примятая трава: random_patch tries 12, xz 5, y 1. */
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_TRAMPLED_GRASS = simplePatch(
            ModBlocks.TRAMPLED_GRASS.defaultBlockState(), 12, 5, 1);

    // --- Волна 9 (§6): цветы МАЛЕНЬКИМИ РЕДКИМИ куртинами + куст без ягод --------

    /**
     * Куртина ванильных цветов: random_patch tries 3, xz_spread 2, y_spread 1 — маленькая
     * редкая группа с открытыми пространствами вокруг (итерация корректировки по коридору
     * world_scan 40-90/6400: с tries 5 суммарно выходило ~114/6400). Тот же inline-фильтр
     * «воздух + не на листве/бревне», что и у прочих травянистых patches.
     */
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_POPPY = simplePatch(
            Blocks.POPPY.defaultBlockState(), 3, 2, 1);
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_CORNFLOWER = simplePatch(
            Blocks.CORNFLOWER.defaultBlockState(), 3, 2, 1);
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_DANDELION = simplePatch(
            Blocks.DANDELION.defaultBlockState(), 3, 2, 1);
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_OXEYE = simplePatch(
            Blocks.OXEYE_DAISY.defaultBlockState(), 3, 2, 1);
    /** Аллиум — только лесной акцент (на равнинах тюльпаны/аллиум не возвращаются). */
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_ALLIUM = simplePatch(
            Blocks.ALLIUM.defaultBlockState(), 3, 2, 1);

    /** Куст без ягод (декоративный вариант ягодного куста): random_patch tries 6, xz 3, y 1. */
    public static final Holder<ConfiguredFeature<?, ?>> PATCH_PLAINS_BUSH = simplePatch(
            ModBlocks.PLAINS_BUSH.defaultBlockState(), 6, 3, 1);

    // --- Волна 12 (ЗАДАЧА А): водопады ----------------------------------------

    /**
     * Водопад: уступ 4..24 блока с каменным подножьем, фронт до 3 струй.
     * Тот же расклад обязан быть в JSON CF {@code waterfall.json} (1:1).
     */
    public static final Holder<ConfiguredFeature<?, ?>> WATERFALL = Holder.direct(
            new ConfiguredFeature<>(WATERFALL_FEATURE,
                    new WaterfallFeature.WaterfallConfig(4, 24, 3)));

    // ---------------------------------------------------------------------
    // Helpers
    // ---------------------------------------------------------------------

    /** Одиночное состояние в random_patch с фильтром «воздух + не на листве/бревне». */
    private static Holder<ConfiguredFeature<?, ?>> simplePatch(BlockState state, int tries, int xzSpread, int ySpread) {
        return Holder.direct(new ConfiguredFeature<>(Feature.RANDOM_PATCH,
                new RandomPatchConfiguration(tries, xzSpread, ySpread,
                        PlacementUtils.inlinePlaced(Feature.SIMPLE_BLOCK,
                                new SimpleBlockConfiguration(BlockStateProvider.simple(state)),
                                ONLY_IN_AIR_ON_GROUND))));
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
        // Обычная листва ставится persistent=true (не осыпается никогда; distance для неё —
        // косметика), яблочная — distance=7, persistent=false (ровно дефолт блока; осыпается по
        // ванильному правилу при удалении ствола и роняет яблоки). Взрывные яблочные клетки на
        // истинном расстоянии >= 7 от ствола подавляет WideCrownFoliagePlacer: дальние клетки он
        // меняет на persistent-дуб, а связность кроны гарантирует, что остальным distance
        // пересчитает TreeFeature.updateLeaves. Тот же расклад обязан быть в JSON CF (1:1).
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
        // Побайтово как в JSON CF: distance=7 (для persistent — косметика, TreeFeature всё
        // равно пересчитает distance), persistent=true, waterlogged=false по умолчанию.
        return Blocks.OAK_LEAVES.defaultBlockState()
                .setValue(BlockStateProperties.DISTANCE, 7)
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
