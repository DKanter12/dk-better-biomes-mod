package com.dk.betterbiomes.worldgen;

import com.dk.betterbiomes.block.ModBlocks;
import com.dk.betterbiomes.block.custom.FlowerCarpetBlock;
import net.minecraft.core.BlockPos;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

/**
 * Дубовый опад под деревьями ({@code betterbiomes:oak_leaf_litter}).
 *
 * <p>Условия запуска в {@code origin} (placement даёт воздух над грунтом —
 * heightmap {@code MOTION_BLOCKING_NO_LEAVES}):
 * <ul>
 *     <li>{@code origin} — воздух, опора снизу — грунт ({@link FlowerCarpetBlock#canRootIn});</li>
 *     <li>триггер: в колонке {@code origin..origin+5} есть {@code minecraft:oak_log} (ствол)
 *         ИЛИ над {@code origin} (1..4) есть {@code oak_leaves}/{@code apple_oak_leaves} (крона)
 *         ИЛИ в радиусе 1 по XZ уже стоит {@code oak_leaf_litter} («от такой же листвы»);</li>
 * </ul>
 * затем ставит опад в {@code origin} и до 2 шагов цепочки: случайный сосед радиус 1,
 * если воздух + грунт и рядом уже есть опад → ставит с вероятностью 0.6.
 *
 * <p>JSON configured feature:
 * <pre>{@code
 * { "type": "betterbiomes:oak_leaf_litter", "config": {} }
 * }</pre>
 */
public class OakLeafLitterFeature extends Feature<NoneFeatureConfiguration> {

    public static final OakLeafLitterFeature INSTANCE = new OakLeafLitterFeature(NoneFeatureConfiguration.CODEC);

    /** Высота просмотра колонки на ствол (origin..origin+5). */
    private static final int TRUNK_SCAN_UP = 5;
    /** Высота просмотра на крону (origin+1..origin+4). */
    private static final int CROWN_SCAN_UP = 4;
    /** Шагов цепочки роста пятна после первого блока. */
    private static final int CHAIN_STEPS = 2;
    /** Вероятность поставить блок цепочки. */
    private static final float CHAIN_CHANCE = 0.6F;

    public OakLeafLitterFeature(com.mojang.serialization.Codec<NoneFeatureConfiguration> codec) {
        super(codec);
    }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        WorldGenLevel level = context.level();
        BlockPos origin = context.origin();
        RandomSource random = context.random();

        if (!canPlaceAt(level, origin)) {
            return false;
        }
        if (!isUnderOak(level, origin) && !hasLitterNearby(level, origin)) {
            return false;
        }

        BlockState litter = ModBlocks.OAK_LEAF_LITTER.defaultBlockState();
        level.setBlock(origin, litter, 2);

        // Цепочка: до 2 шагов от уже поставленного блока.
        BlockPos cursor = origin;
        for (int step = 0; step < CHAIN_STEPS; step++) {
            BlockPos next = cursor.offset(random.nextInt(3) - 1, 0, random.nextInt(3) - 1);
            if (next.equals(cursor)) {
                continue;
            }
            if (!canPlaceAt(level, next) || !hasLitterNearby(level, next)) {
                continue;
            }
            if (random.nextFloat() >= CHAIN_CHANCE) {
                continue;
            }
            level.setBlock(next, litter, 2);
            cursor = next;
        }
        return true;
    }

    /** Origin — воздух, опора снизу — грунт (как у ковра из цветов). */
    private static boolean canPlaceAt(WorldGenLevel level, BlockPos pos) {
        return level.isEmptyBlock(pos)
                && FlowerCarpetBlock.canRootIn(level.getBlockState(pos.below()));
    }

    /** В колонке есть ствол дуба (0..5) или крона (листва 1..4 над origin). */
    private static boolean isUnderOak(WorldGenLevel level, BlockPos origin) {
        BlockPos.MutableBlockPos cursor = new BlockPos.MutableBlockPos();
        for (int dy = 0; dy <= TRUNK_SCAN_UP; dy++) {
            cursor.setWithOffset(origin, 0, dy, 0);
            if (level.getBlockState(cursor).is(Blocks.OAK_LOG)) {
                return true;
            }
        }
        for (int dy = 1; dy <= CROWN_SCAN_UP; dy++) {
            cursor.setWithOffset(origin, 0, dy, 0);
            BlockState state = level.getBlockState(cursor);
            if (state.is(Blocks.OAK_LEAVES) || state.is(ModBlocks.APPLE_OAK_LEAVES)) {
                return true;
            }
        }
        return false;
    }

    /** В радиусе 1 по XZ уже стоит дубовый опад. */
    private static boolean hasLitterNearby(WorldGenLevel level, BlockPos pos) {
        BlockPos.MutableBlockPos cursor = new BlockPos.MutableBlockPos();
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                if (dx == 0 && dz == 0) {
                    continue;
                }
                cursor.setWithOffset(pos, dx, 0, dz);
                if (level.getBlockState(cursor).is(ModBlocks.OAK_LEAF_LITTER)) {
                    return true;
                }
            }
        }
        return false;
    }
}
