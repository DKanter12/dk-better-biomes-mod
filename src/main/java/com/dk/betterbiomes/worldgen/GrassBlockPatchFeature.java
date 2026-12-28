package com.dk.betterbiomes.worldgen;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.FeatureConfiguration;

/**
 * Replaces vanilla grass blocks inside a round-ish patch with a custom grass block state.
 *
 * <p>For every column in the {@code (2 * radius + 1)^2} square around the origin whose
 * distance from the centre does not exceed {@code radius}, the surface block
 * ({@code MOTION_BLOCKING} heightmap minus one) is replaced with {@link GrassPatchConfig#state()}
 * when it is a vanilla {@link Blocks#GRASS_BLOCK}. The replacement probability falls off
 * linearly from the centre: {@code p = chance * (1 - dist / (radius + 1))}, which produces
 * dense patches with soft, noisy edges.
 *
 * <p>Registered as a {@code Feature} under {@code betterbiomes:grass_block_patch}
 * (see {@link ModConfiguredFeatures}); JSON configured features reference it as:
 * <pre>{@code
 * {
 *     "type": "betterbiomes:grass_block_patch",
 *     "state": { "Name": "betterbiomes:lush_grass_block" },
 *     "radius": 3,
 *     "chance": 0.9
 * }
 * }</pre>
 */
public class GrassBlockPatchFeature extends Feature<GrassBlockPatchFeature.GrassPatchConfig> {

    public static final GrassBlockPatchFeature INSTANCE = new GrassBlockPatchFeature(GrassPatchConfig.CODEC);

    public GrassBlockPatchFeature(Codec<GrassPatchConfig> codec) {
        super(codec);
    }

    @Override
    public boolean place(FeaturePlaceContext<GrassPatchConfig> context) {
        WorldGenLevel level = context.level();
        BlockPos origin = context.origin();
        RandomSource random = context.random();
        GrassPatchConfig config = context.config();

        int radius = config.radius();
        boolean placedAny = false;
        BlockPos.MutableBlockPos cursor = new BlockPos.MutableBlockPos();

        for (int dx = -radius; dx <= radius; dx++) {
            for (int dz = -radius; dz <= radius; dz++) {
                double distance = Math.sqrt((double) (dx * dx + dz * dz));
                if (distance > (double) radius) {
                    continue;
                }

                float probability = (float) (config.chance() * (1.0 - distance / (radius + 1.0)));
                if (random.nextFloat() >= probability) {
                    continue;
                }

                int x = origin.getX() + dx;
                int z = origin.getZ() + dz;
                int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z) - 1;
                cursor.set(x, y, z);

                if (level.getBlockState(cursor).is(Blocks.GRASS_BLOCK)) {
                    level.setBlock(cursor, config.state(), 2);
                    placedAny = true;
                }
            }
        }

        return placedAny;
    }

    /**
     * Configuration of the grass patch.
     *
     * @param state  the block state to replace vanilla grass blocks with
     * @param radius patch radius in blocks (1..8)
     * @param chance replacement probability at the centre of the patch (0..1)
     */
    public record GrassPatchConfig(BlockState state, int radius, float chance) implements FeatureConfiguration {

        public static final Codec<GrassPatchConfig> CODEC = RecordCodecBuilder.create(instance ->
                instance.group(
                        BlockState.CODEC.fieldOf("state").forGetter(GrassPatchConfig::state),
                        Codec.intRange(1, 8).fieldOf("radius").forGetter(GrassPatchConfig::radius),
                        Codec.floatRange(0.0F, 1.0F).fieldOf("chance").forGetter(GrassPatchConfig::chance)
                ).apply(instance, GrassPatchConfig::new));
    }
}
