package com.dk.betterbiomes.worldgen;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.util.RandomSource;
import net.minecraft.util.valueproviders.ConstantInt;
import net.minecraft.world.level.LevelSimulatedReader;
import net.minecraft.world.level.levelgen.feature.configurations.TreeConfiguration;
import net.minecraft.world.level.levelgen.feature.foliageplacers.FoliagePlacer;
import net.minecraft.world.level.levelgen.feature.foliageplacers.FoliagePlacerType;

/**
 * A "wide flat crown" foliage placer used by the improved oak trees of this mod.
 *
 * <p>The crown is built from five square layers relative to the foliage attachment
 * ({@link FoliageAttachment#pos()}), where {@code R} is the configured {@link #radius}:
 * <ul>
 *     <li>{@code dy = -2}: radius {@code R}, 75% of the cells are skipped;</li>
 *     <li>{@code dy = -1}: radius {@code R}, 35% of the cells are skipped;</li>
 *     <li>{@code dy =  0}: radius {@code R}, 10% of the cells are skipped;</li>
 *     <li>{@code dy = +1}: radius {@code R - 1}, no skipping;</li>
 *     <li>{@code dy = +2}: radius {@code 1} (a plus/cross shape with a centre block), no skipping.</li>
 * </ul>
 *
 * <p>The corners of every square layer ({@code |dx| == r && |dz| == r}) are never filled,
 * which keeps the crown looking rounded instead of boxy.
 *
 * <p>Note on the 1.20.1 API (official Mojang mappings): the abstract generation method is
 * {@code createFoliage(LevelSimulatedReader, FoliageSetter, RandomSource, TreeConfiguration,
 * int, FoliageAttachment, int, int, int)} and leaves are placed through the protected static
 * helper {@code tryPlaceLeaf(LevelSimulatedReader, FoliageSetter, RandomSource, TreeConfiguration, BlockPos)}.
 * The incoming {@code foliageHeight}/{@code foliageRadius} arguments are intentionally ignored;
 * this placer always builds the fixed five-layer scheme above using {@link #radius}.
 */
public class WideCrownFoliagePlacer extends FoliagePlacer {

    public static final Codec<WideCrownFoliagePlacer> CODEC = RecordCodecBuilder.create(instance ->
            instance.group(
                    Codec.intRange(1, 6).fieldOf("radius").forGetter(placer -> placer.radius)
            ).apply(instance, WideCrownFoliagePlacer::new));

    /**
     * Radius of the widest crown layers. This {@code int} field intentionally shadows the
     * {@code IntProvider radius} field of the base class: the base provider is fed a constant
     * value from the same number, while the layer code below works with the plain int.
     */
    private final int radius;

    public WideCrownFoliagePlacer(int radius) {
        super(ConstantInt.of(radius), ConstantInt.ZERO);
        this.radius = radius;
    }

    @Override
    protected FoliagePlacerType<?> type() {
        return ModFoliagePlacers.WIDE_CROWN;
    }

    /**
     * Number of crown layers above the foliage attachment (dy = 0, +1, +2). The value is used
     * by {@code TreeFeature} to reserve vertical space; the actual layer scheme below is fixed.
     */
    @Override
    public int foliageHeight(RandomSource random, int trunkHeight, TreeConfiguration config) {
        return 3;
    }

    @Override
    protected void createFoliage(LevelSimulatedReader level,
                                 FoliageSetter foliageSetter,
                                 RandomSource random,
                                 TreeConfiguration config,
                                 int maxFreeTreeHeight,
                                 FoliageAttachment attachment,
                                 int foliageHeight,
                                 int foliageRadius,
                                 int offset) {
        // foliageHeight / foliageRadius / offset from the arguments are ignored on purpose:
        // the wide crown always uses its own fixed layer scheme based on this.radius.
        int crownRadius = this.radius;
        BlockPos base = attachment.pos();

        placeLayer(level, foliageSetter, random, config, base, -2, crownRadius, 0.75F);
        placeLayer(level, foliageSetter, random, config, base, -1, crownRadius, 0.35F);
        placeLayer(level, foliageSetter, random, config, base, 0, crownRadius, 0.10F);
        placeLayer(level, foliageSetter, random, config, base, 1, Math.max(0, crownRadius - 1), 0.0F);
        // Radius 1 with the corner rule produces the "plus sign + centre" shape.
        placeLayer(level, foliageSetter, random, config, base, 2, 1, 0.0F);
    }

    /**
     * Places one horizontal square layer of leaves centred on {@code base.getX()/getZ()} at
     * vertical offset {@code dy}. Corners are always skipped; every remaining cell is skipped
     * with probability {@code skipChance}.
     */
    private void placeLayer(LevelSimulatedReader level,
                            FoliageSetter foliageSetter,
                            RandomSource random,
                            TreeConfiguration config,
                            BlockPos base,
                            int dy,
                            int layerRadius,
                            float skipChance) {
        BlockPos.MutableBlockPos cursor = new BlockPos.MutableBlockPos();
        for (int dx = -layerRadius; dx <= layerRadius; dx++) {
            for (int dz = -layerRadius; dz <= layerRadius; dz++) {
                // Never fill the corners of the square (also avoids emptying the radius-0 layer).
                if (layerRadius > 0 && Math.abs(dx) == layerRadius && Math.abs(dz) == layerRadius) {
                    continue;
                }
                if (skipChance > 0.0F && random.nextFloat() < skipChance) {
                    continue;
                }
                cursor.setWithOffset(base, dx, dy, dz);
                tryPlaceLeaf(level, foliageSetter, random, config, cursor);
            }
        }
    }

    /**
     * Only used by the vanilla {@code placeLeavesRow} helpers, which this placer does not call.
     * Implemented with the same "skip the square corners" rule for consistency.
     */
    @Override
    protected boolean shouldSkipLocation(RandomSource random, int dx, int dy, int dz, int radius, boolean large) {
        return Math.abs(dx) == radius && Math.abs(dz) == radius;
    }
}
