package com.dk.betterbiomes.worldgen;

import com.dk.betterbiomes.block.ModBlocks;
import com.mojang.serialization.Codec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.NoneFeatureConfiguration;

/**
 * A cut-looking oak stump: a vertical run of 1-2 oak logs on a plantable grass/dirt surface,
 * with a 50% chance of an {@code betterbiomes:oak_log_slab} piece and a 30% chance of exposed
 * {@code betterbiomes:oak_roots} leaning against it.
 *
 * <p>Like {@link FallenLogFeature}, the origin must be air and must sit directly on a plantable
 * surface, and nothing is ever placed over existing blocks (missing log segments simply stop the
 * vertical run).
 *
 * <p>Registered as a {@code Feature} under {@code betterbiomes:stump_oak}
 * (see {@link ModConfiguredFeatures}); the JSON configured feature is:
 * <pre>{@code
 * {
 *     "type": "betterbiomes:stump_oak",
 *     "config": {}
 * }
 * }</pre>
 */
public class StumpFeature extends Feature<NoneFeatureConfiguration> {

    public static final StumpFeature INSTANCE = new StumpFeature(NoneFeatureConfiguration.CODEC);

    /** Chance that the stump is two blocks tall instead of one. */
    private static final double TALL_STUMP_CHANCE = 0.45D;
    /** Chance of a log-slab piece next to the stump. */
    private static final double SLAB_CHANCE = 0.5D;
    /** Chance of exposed oak roots next to the stump. */
    private static final double ROOTS_CHANCE = 0.3D;

    public StumpFeature(Codec<NoneFeatureConfiguration> codec) {
        super(codec);
    }

    @Override
    public boolean place(FeaturePlaceContext<NoneFeatureConfiguration> context) {
        WorldGenLevel level = context.level();
        BlockPos origin = context.origin();
        RandomSource random = context.random();

        if (!level.isEmptyBlock(origin)) {
            return false;
        }
        if (!FallenLogFeature.isPlantableOn(level.getBlockState(origin.below()))) {
            return false;
        }

        boolean placedAny = false;
        int height = random.nextDouble() < TALL_STUMP_CHANCE ? 2 : 1;
        for (int i = 0; i < height; i++) {
            BlockPos logPos = origin.above(i);
            if (!level.isEmptyBlock(logPos)) {
                break;
            }
            level.setBlock(logPos, Blocks.OAK_LOG.defaultBlockState(), 2);
            placedAny = true;
        }
        if (!placedAny) {
            return false;
        }

        // A chopped-off slab piece leaning next to the stump.
        if (random.nextDouble() < SLAB_CHANCE) {
            BlockPos slabPos = origin.relative(Direction.from2DDataValue(random.nextInt(4)));
            if (level.isEmptyBlock(slabPos) && !level.getBlockState(slabPos.below()).isAir()) {
                level.setBlock(slabPos, ModBlocks.OAK_LOG_SLAB.defaultBlockState(), 2);
            }
        }

        // Exposed roots at the foot of the stump.
        if (random.nextDouble() < ROOTS_CHANCE) {
            BlockPos rootPos = origin.relative(Direction.from2DDataValue(random.nextInt(4)));
            if (level.isEmptyBlock(rootPos) && FallenLogFeature.isPlantableOn(level.getBlockState(rootPos.below()))) {
                level.setBlock(rootPos, ModBlocks.OAK_ROOTS.defaultBlockState(), 2);
            }
        }

        return true;
    }
}
