package com.dk.betterbiomes.worldgen;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.util.valueproviders.ConstantInt;
import net.minecraft.world.level.LevelSimulatedReader;
import net.minecraft.world.level.levelgen.feature.TreeFeature;
import net.minecraft.world.level.levelgen.feature.configurations.TreeConfiguration;
import net.minecraft.world.level.levelgen.feature.foliageplacers.FoliagePlacer;
import net.minecraft.world.level.levelgen.feature.foliageplacers.FoliagePlacerType;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * A "wide oak dome" foliage placer used by all trees of this mod.
 *
 * <p>The crown is built from six square layers relative to the foliage attachment
 * ({@link FoliageAttachment#pos()}, i.e. the topmost trunk log), where {@code R} is the configured
 * {@link #radius}. The bottom of the crown is the widest, densest part of an oak — the dome sits
 * on the trunk instead of being a bald pole with a flat top:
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
 * <p><b>Anti-decay guarantee.</b> Vanilla 1.20.1 {@code TreeFeature.updateLeaves} recomputes the
 * {@code distance} property of every leaf of the tree; a leaf that ends up {@code distance=7} and
 * {@code persistent=false} (i.e. not connected to any log within 6 leaf steps) is removed by the
 * first random tick after the chunk loads — this was the "foliage raining down" artefact of the
 * sparse skirt layers. To prevent it, every cell that passes its skip roll is placed through a
 * spanning-tree walk: a leaf is only placed once this tree's own log or one of its own already
 * placed leaves backs the chain toward the trunk (parents may be force-placed as connectors, so
 * the crown only ever gets denser, never disconnected). Cells that cannot be connected are
 * dropped instead of placed; a leaf whose write was silently dropped by the world generator
 * (neighbour chunk not created yet) is detected via read-back and not used as a parent either.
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
        CrownBuilder crown = new CrownBuilder(level, foliageSetter, random, config, attachment.pos());
        crown.placeLayer(0, radius, 0.05F);
        crown.placeLayer(1, radius, 0.10F);
        crown.placeLayer(2, Math.max(1, radius - 1), 0.20F);
        crown.placeLayer(3, Math.max(1, radius - 2), 0.30F);
        crown.placeLayer(-1, radius, 0.55F);
        crown.placeLayer(-2, Math.max(1, radius - 1), 0.70F);
    }

    /**
     * Only used by the vanilla {@code placeLeavesRow} helpers, which this placer does not call.
     * Implemented with the same "skip the square corners" rule for consistency.
     */
    @Override
    protected boolean shouldSkipLocation(RandomSource random, int dx, int dy, int dz, int radius, boolean large) {
        return Math.abs(dx) == radius && Math.abs(dz) == radius;
    }

    /**
     * Per-tree helper placing one layer of the dome at a time. All mutable state (which cells are
     * connected / already failed) is local to a single {@code createFoliage} call, so the placer
     * instance itself stays thread-safe for parallel worldgen.
     */
    private static final class CrownBuilder {
        private final LevelSimulatedReader level;
        private final FoliageSetter foliageSetter;
        private final RandomSource random;
        private final TreeConfiguration config;
        private final BlockPos base;
        /** Cells holding a placed (or already present) leaf, or a trunk log — "connected". */
        private final Set<Long> connected = new HashSet<>();
        /** Cells that can never host a connected leaf (occupied by non-foliage blocks). */
        private final Set<Long> blocked = new HashSet<>();

        CrownBuilder(LevelSimulatedReader level,
                     FoliageSetter foliageSetter,
                     RandomSource random,
                     TreeConfiguration config,
                     BlockPos base) {
            this.level = level;
            this.foliageSetter = foliageSetter;
            this.random = random;
            this.config = config;
            this.base = base;
        }

        /**
         * Attempts the square layer at {@code dy}: cells outside the rounded corners and beyond the
         * per-layer {@code skipChance} roll are connected to the trunk through {@link #connectLeaf}.
         */
        void placeLayer(int dy, int layerRadius, float skipChance) {
            for (int dx = -layerRadius; dx <= layerRadius; dx++) {
                for (int dz = -layerRadius; dz <= layerRadius; dz++) {
                    // Never fill the corners of the square (also avoids emptying the radius-0 layer).
                    if (layerRadius > 0 && Math.abs(dx) == layerRadius && Math.abs(dz) == layerRadius) {
                        continue;
                    }
                    if (skipChance > 0.0F && random.nextFloat() < skipChance) {
                        continue;
                    }
                    connectLeaf(new BlockPos(base.getX() + dx, base.getY() + dy, base.getZ() + dz), 0);
                }
            }
        }

        /**
         * Places a leaf at {@code pos} only once a path toward the trunk is secured. Returns
         * whether the cell is (or became) connected foliage. Depth is capped for safety; in
         * practice the walk is strictly monotone toward the trunk column, so it cannot loop.
         */
        private boolean connectLeaf(BlockPos pos, int depth) {
            long key = pos.asLong();
            if (connected.contains(key)) {
                return true;
            }
            if (blocked.contains(key) || depth > 12) {
                return false;
            }
            // Sources: THIS tree's trunk logs and leaves we placed during this call only.
            // Foreign foliage must NOT be trusted: TreeFeature.updateLeaves seeds the distance
            // BFS from this tree's logs, so a chain running through a neighbour's crown keeps
            // the saved distance=7 (apple leaves would self-decay) even if the merged blob of
            // blocks is geometrically connected.
            boolean trunkLog = level.isStateAtPosition(pos, s -> s.is(BlockTags.LOGS));
            if (trunkLog) {
                connected.add(key);
                return true;
            }
            if (!TreeFeature.validTreePos(level, pos)) {
                blocked.add(key);
                return false;
            }
            for (BlockPos parent : parents(pos)) {
                if (connectLeaf(parent, depth + 1)) {
                    // In this mapping set tryPlaceLeaf returns whether the leaf actually went in.
                    // Note: FoliageSetter writes immediately, but setBlock into a neighbour chunk
                    // that is not generated yet is silently DROPPED - a parent that only "exists"
                    // in that phantom state would orphan every child behind it (distance=7 apple
                    // leaves = self-decay bombs). Verify the leaf really landed before trusting it.
                    if (tryPlaceLeaf(level, foliageSetter, random, config, pos)
                            && level.isStateAtPosition(pos, s -> s.is(BlockTags.LEAVES))) {
                        connected.add(key);
                        return true;
                    }
                    break;
                }
            }
            blocked.add(key);
            return false;
        }

        /**
         * Ordered neighbour candidates that walk toward the trunk: vertically toward the
         * attachment layer first (the trunk fills the centre column), then horizontally toward the
         * centre axis with the larger offset. Both steps strictly reduce the manhattan distance to
         * the trunk, hence the recursion always terminates at a log, existing leaf or dead end.
         */
        private List<BlockPos> parents(BlockPos pos) {
            int dx = pos.getX() - base.getX();
            int dy = pos.getY() - base.getY();
            int dz = pos.getZ() - base.getZ();
            List<BlockPos> out = new ArrayList<>(3);
            if (dy > 0) {
                out.add(pos.below());
            } else if (dy < 0) {
                out.add(pos.above());
            }
            boolean stepXFirst = Math.abs(dx) >= Math.abs(dz);
            if (dx != 0 && (stepXFirst || dz == 0)) {
                out.add(pos.relative(dx > 0 ? Direction.EAST : Direction.WEST, 1));
            }
            if (dz != 0 && (!stepXFirst || dx == 0)) {
                out.add(pos.relative(dz > 0 ? Direction.SOUTH : Direction.NORTH, 1));
            }
            return out;
        }
    }
}
