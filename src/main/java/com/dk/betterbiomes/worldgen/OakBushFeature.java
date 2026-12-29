package com.dk.betterbiomes.worldgen;

import com.mojang.serialization.Codec;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

/**
 * A low oak bush: one persistent oak-leaf block on a plantable surface, sometimes with a second
 * leaf block on top and, rarely, a second bush one step aside.
 *
 * <p>Replaces the old {@code minecraft:block_column} configuration of {@code betterbiomes:bush_oak}.
 * {@code block_column} only required "air here + any solid block below", so on slopes and in niche
 * recesses it pushed leaves into overhangs; those unsupported bushes were the visual bug this
 * feature fixes. The new placement rules are:
 * <ul>
 *     <li>the origin (or one of the up to {@link #TRIES} jittered spots around it) is empty;</li>
 *     <li>the block directly below has a rigid top face ({@link Block#canSupportRigidBlock}) — no
 *         floating bushes;</li>
 *     <li>that supporting block is not leaves or logs (a bush never grows on a tree) and is not
 *         water (no bushes in rivers);</li>
 *     <li>all placed leaves are {@code persistent=true, distance=7}, so nothing ever decays.</li>
 * </ul>
 *
 * <p>Registered as a {@code Feature} under {@code betterbiomes:oak_bush}
 * (see {@link ModConfiguredFeatures}); the JSON configured feature is:
 * <pre>{@code
 * {
 *     "type": "betterbiomes:oak_bush",
 *     "config": {}
 * }
 * }</pre>
 */
public class OakBushFeature extends Feature<NoneFeatureConfiguration> {

    public static final OakBushFeature INSTANCE = new OakBushFeature(NoneFeatureConfiguration.CODEC);

    /** Candidate spots per placement attempt; the first valid one builds the bush (was CF tries 6). */
    private static final int TRIES = 4;
    /** Chance that a second leaf block is stacked on top of the bush. */
    private static final double DOUBLE_LEAF_CHANCE = 0.35D;
    /** Chance of an extra bush within one block to the side. */
    private static final double NEIGHBOR_BUSH_CHANCE = 0.12D;
    /** Horizontal jitter of the fallback tries (±3 blocks around the origin). */
    private static final int JITTER = 3;

    public OakBushFeature(Codec<NoneFeatureConfiguration> codec) {
        super(codec);
    }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        WorldGenLevel level = context.level();
        BlockPos origin = context.origin();
        RandomSource random = context.random();
        BlockState bushLeaf = persistentOakLeaves();

        for (int t = 0; t < TRIES; t++) {
            int dx = t == 0 ? 0 : random.nextInt(2 * JITTER + 1) - JITTER;
            int dz = t == 0 ? 0 : random.nextInt(2 * JITTER + 1) - JITTER;
            BlockPos pos = origin.offset(dx, 0, dz);
            if (!level.isEmptyBlock(pos) || !hasGroundSupport(level, pos)) {
                continue;
            }

            level.setBlock(pos, bushLeaf, 2);
            if (random.nextDouble() < DOUBLE_LEAF_CHANCE && level.isEmptyBlock(pos.above())) {
                level.setBlock(pos.above(), bushLeaf, 2);
            }

            // Rare companion bush one step to the side (the patch keeps its clumpy feel).
            if (random.nextDouble() < NEIGHBOR_BUSH_CHANCE) {
                BlockPos second = pos.offset(random.nextBoolean() ? 1 : -1, 0, random.nextBoolean() ? 1 : -1);
                if (level.isEmptyBlock(second) && hasGroundSupport(level, second)) {
                    level.setBlock(second, bushLeaf, 2);
                    if (random.nextDouble() < DOUBLE_LEAF_CHANCE && level.isEmptyBlock(second.above())) {
                        level.setBlock(second.above(), bushLeaf, 2);
                    }
                }
            }

            return true;
        }
        return false;
    }

    /**
     * Whether a bush may stand on {@code pos}: rigid surface below, and that surface is not
     * foliage, not a log and not water.
     */
    private static boolean hasGroundSupport(WorldGenLevel level, BlockPos pos) {
        BlockPos belowPos = pos.below();
        BlockState below = level.getBlockState(belowPos);
        if (below.isAir() || below.is(BlockTags.LEAVES) || below.is(BlockTags.LOGS)) {
            return false;
        }
        if (!below.getFluidState().isEmpty()) {
            return false;
        }
        return Block.canSupportRigidBlock(level, belowPos);
    }

    /** Persistent oak leaves: distance 7 but persistent, so {@code LeavesBlock} never decays them. */
    private static BlockState persistentOakLeaves() {
        return Blocks.OAK_LEAVES.defaultBlockState()
                .setValue(BlockStateProperties.DISTANCE, 7)
                .setValue(BlockStateProperties.PERSISTENT, true);
    }
}
