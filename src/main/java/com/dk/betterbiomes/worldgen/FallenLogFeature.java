package com.dk.betterbiomes.worldgen;

import com.dk.betterbiomes.block.ModBlocks;
import com.mojang.serialization.Codec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;

/**
 * Places a small "fallen oak" decoration: a horizontal run of log blocks (a share of them leafy),
 * an optional log-slab stump piece next to the start of the trunk and a single exposed oak-roots
 * cube scattered nearby.
 *
 * <p>All shape parameters live in {@link FallenLogConfig}; the default configuration reproduces
 * the original behaviour of this feature (3-5 segment trunk, 35% leafy, 60% slab, always roots),
 * while {@code betterbiomes:log_debris} uses the short-debris preset (1-2 segments, sometimes a
 * single stray log, sparse decorations).
 *
 * <p>Placement only starts when the origin itself is air and the block below it is a plantable
 * grass/dirt surface (vanilla grass/dirt or one of the mod's custom grass blocks). Individual log
 * segments are skipped when their position is not empty, so the feature blends into existing
 * terrain instead of carving through it.
 *
 * <p>Registered as a {@code Feature} under {@code betterbiomes:fallen_log}
 * (see {@link ModConfiguredFeatures}); the JSON configured features look like:
 * <pre>{@code
 * {
 *     "type": "betterbiomes:fallen_log",
 *     "config": {}
 * }
 * }</pre>
 * or, for the debris variant:
 * <pre>{@code
 * {
 *     "type": "betterbiomes:fallen_log",
 *     "config": { "min_length": 1, "max_length": 2, "slab_chance": 0.2, "roots_chance": 0.3 }
 * }
 * }</pre>
 */
public class FallenLogFeature extends Feature<FallenLogConfig> {

    public static final FallenLogFeature INSTANCE = new FallenLogFeature(FallenLogConfig.CODEC);

    public FallenLogFeature(Codec<FallenLogConfig> codec) {
        super(codec);
    }

    @Override
    public boolean place(FeaturePlaceContext<FallenLogConfig> context) {
        WorldGenLevel level = context.level();
        BlockPos origin = context.origin();
        RandomSource random = context.random();
        FallenLogConfig config = context.config();

        if (!level.isEmptyBlock(origin)) {
            return false;
        }
        if (!isPlantableOn(level.getBlockState(origin.below()))) {
            return false;
        }

        boolean placedAny = false;

        // The main trunk: a horizontal run of fallen logs along a random X or Z axis.
        Direction.Axis axis = random.nextBoolean() ? Direction.Axis.X : Direction.Axis.Z;
        Direction direction = Direction.fromAxisAndDirection(axis,
                random.nextBoolean() ? Direction.AxisDirection.POSITIVE : Direction.AxisDirection.NEGATIVE);
        int minLength = Math.min(config.minLength(), config.maxLength());
        int maxLength = Math.max(config.minLength(), config.maxLength());
        int length = random.nextFloat() < config.singleLogMode()
                ? 1
                : minLength + random.nextInt(maxLength - minLength + 1);

        for (int i = 0; i < length; i++) {
            BlockPos logPos = origin.relative(direction, i);
            if (!level.isEmptyBlock(logPos)) {
                continue;
            }
            Block logBlock = random.nextFloat() < config.leafyChance() ? ModBlocks.FALLEN_OAK_LOG_LEAFY : ModBlocks.FALLEN_OAK_LOG;
            BlockState logState = logBlock.defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_AXIS, axis);
            level.setBlock(logPos, logState, 2);
            placedAny = true;
        }

        // A stump piece next to the start of the trunk.
        if (random.nextFloat() < config.slabChance()) {
            Direction perpendicular = axis == Direction.Axis.X
                    ? (random.nextBoolean() ? Direction.NORTH : Direction.SOUTH)
                    : (random.nextBoolean() ? Direction.EAST : Direction.WEST);
            BlockPos slabPos = origin.relative(perpendicular);
            if (level.isEmptyBlock(slabPos) && !level.isEmptyBlock(slabPos.below())) {
                level.setBlock(slabPos, ModBlocks.OAK_LOG_SLAB.defaultBlockState(), 2);
                placedAny = true;
            }
        }

        // A single exposed roots cube near the trunk (кубы заметнее крестов — ровно один).
        if (random.nextFloat() < config.rootsChance()) {
            int rootCount = 1;
            for (int r = 0; r < rootCount; r++) {
                int dx = (1 + random.nextInt(2)) * (random.nextBoolean() ? 1 : -1);
                int dz = (1 + random.nextInt(2)) * (random.nextBoolean() ? 1 : -1);
                BlockPos rootPos = origin.offset(dx, 0, dz);
                if (level.isEmptyBlock(rootPos) && isPlantableOn(level.getBlockState(rootPos.below()))) {
                    level.setBlock(rootPos, ModBlocks.OAK_ROOTS.defaultBlockState(), 2);
                    placedAny = true;
                }
            }
        }

        return placedAny;
    }

    /**
     * Whether a ground decoration (fallen logs, stumps) may rest on this block: vanilla grass/dirt
     * or any of the mod's custom grass blocks. Also used by {@link StumpFeature}.
     */
    public static boolean isPlantableOn(BlockState state) {
        return state.is(Blocks.GRASS_BLOCK)
                || state.is(Blocks.DIRT)
                || state.is(ModBlocks.LUSH_GRASS_BLOCK)
                || state.is(ModBlocks.DRY_GRASS_BLOCK)
                || state.is(ModBlocks.MOSSY_GRASS_BLOCK);
    }
}
