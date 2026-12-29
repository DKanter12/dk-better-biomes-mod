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
 * A "wide oak dome" foliage placer used by all trees of this mod.
 *
 * <p>The crown is built from six square layers relative to the foliage attachment
 * ({@link FoliageAttachment#pos()}, i.e. the level just above the topmost trunk log), where
 * {@code R} is the configured {@link #radius}. The bottom of the crown is the widest, densest
 * part of an oak — the dome sits on the trunk instead of being a bald pole with a flat top:
 * <ul>
 *     <li>{@code dy =  0}: radius {@code R}, 5% of the cells are skipped (full skirt at trunk top);</li>
 *     <li>{@code dy = +1}: radius {@code R}, 10% skipped;</li>
 *     <li>{@code dy = +2}: radius {@code R - 1}, 20% skipped;</li>
 *     <li>{@code dy = +3}: radius {@code max(1, R - 2)}, 30% skipped — for {@code R <= 3} the layer
 *         collapses to the central plus/cross; a 3-4 layer dome above the attachment;</li>
 *     <li>{@code dy = -1}: radius {@code R}, 55% skipped (downward skirt, denser than the old 75%
 *         so the crown reads as "big at the bottom");</li>
 *     <li>{@code dy = -2}: radius {@code R - 1}, 70% skipped (skirt tip).</li>
 * </ul>
 *
 * <p>The corners of every square layer ({@code |dx| == r && |dz| == r}) are never filled, which
 * keeps the crown looking rounded instead of boxy.
 *
 * <p><b>Placement is deliberately dumb.</b> Every cell that passes its skip roll goes straight to
 * {@code tryPlaceLeaf} — no connectivity walk, no read-back, no self-censoring of any kind.
 * During feature placement neighbouring chunks are ungenerated stubs, so any such check lies:
 * it used to drop whole crowns next to chunk borders and produced the "bald trunk" artefact.
 * {@code tryPlaceLeaf} itself only overwrites air/leaves, so logs and terrain are safe, and
 * {@code TreeFeature.updateLeaves} plus the vanilla {@code LeavesBlock} neighbour logic sort out
 * the {@code distance} property afterwards. Persistence comes from the providers: the plain
 * {@code oak_leaves} entries are {@code persistent=true}, so crowns never rain down after
 * generation; the non-persistent apple leaves decay only by the vanilla rule when the trunk
 * is actually removed.
 *
 * <p>Note on the 1.20.1 API (official Mojang mappings): the abstract generation method is
 * {@code createFoliage(LevelSimulatedReader, FoliageSetter, RandomSource, TreeConfiguration,
 * int, FoliageAttachment, int, int, int)} and leaves are placed through the protected static
 * helper {@code tryPlaceLeaf(LevelSimulatedReader, FoliageSetter, RandomSource, TreeConfiguration, BlockPos)}.
 * The incoming {@code foliageHeight}/{@code foliageRadius} arguments are intentionally ignored;
 * this placer always builds the fixed six-layer scheme above using {@link #radius}.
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
     * Number of crown layers above the foliage attachment (dy = 0, +1, +2, +3). The value is used
     * by {@code TreeFeature} to reserve vertical space; the actual layer scheme below is fixed.
     */
    @Override
    public int foliageHeight(RandomSource random, int trunkHeight, TreeConfiguration config) {
        return 4;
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
        BlockPos base = attachment.pos();
        placeLayer(level, foliageSetter, random, config, base, 0, radius, 0.05F);
        placeLayer(level, foliageSetter, random, config, base, 1, radius, 0.10F);
        placeLayer(level, foliageSetter, random, config, base, 2, Math.max(1, radius - 1), 0.20F);
        placeLayer(level, foliageSetter, random, config, base, 3, Math.max(1, radius - 2), 0.30F);
        placeLayer(level, foliageSetter, random, config, base, -1, radius, 0.55F);
        placeLayer(level, foliageSetter, random, config, base, -2, Math.max(1, radius - 1), 0.70F);
    }

    /**
     * Places the square layer at {@code dy} around {@code base}: corner cells are skipped, the
     * rest go through the per-layer {@code skipChance} roll and are then placed unconditionally
     * with {@code tryPlaceLeaf} (which internally refuses to overwrite anything but air/leaves).
     */
    private static void placeLayer(LevelSimulatedReader level,
                                   FoliageSetter foliageSetter,
                                   RandomSource random,
                                   TreeConfiguration config,
                                   BlockPos base,
                                   int dy,
                                   int layerRadius,
                                   float skipChance) {
        for (int dx = -layerRadius; dx <= layerRadius; dx++) {
            for (int dz = -layerRadius; dz <= layerRadius; dz++) {
                // Never fill the corners of the square (also avoids emptying the radius-0 layer).
                if (layerRadius > 0 && Math.abs(dx) == layerRadius && Math.abs(dz) == layerRadius) {
                    continue;
                }
                if (skipChance > 0.0F && random.nextFloat() < skipChance) {
                    continue;
                }
                tryPlaceLeaf(level, foliageSetter, random, config,
                        new BlockPos(base.getX() + dx, base.getY() + dy, base.getZ() + dz));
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
