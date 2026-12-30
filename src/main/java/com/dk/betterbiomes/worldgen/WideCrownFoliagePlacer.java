package com.dk.betterbiomes.worldgen;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.util.RandomSource;
import net.minecraft.util.valueproviders.ConstantInt;
import net.minecraft.world.level.LevelSimulatedReader;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.levelgen.feature.TreeFeature;
import net.minecraft.world.level.levelgen.feature.configurations.TreeConfiguration;
import net.minecraft.world.level.levelgen.feature.foliageplacers.FoliagePlacer;
import net.minecraft.world.level.levelgen.feature.foliageplacers.FoliagePlacerType;
import net.minecraft.world.level.material.Fluids;

/**
 * A "wide oak dome" foliage placer used by all trees of this mod.
 *
 * <p>The crown is built from six square layers relative to the foliage attachment
 * ({@link FoliageAttachment#pos()}, i.e. the level just above the topmost trunk log), where
 * {@code R} is the configured {@link #radius}. The bottom of the crown is the widest, densest
 * part of an oak — the dome sits on the trunk instead of being a bald pole with a flat top:
 * <ul>
 *     <li>{@code dy =  0}: radius {@code R}, rim cells skipped 25%;</li>
 *     <li>{@code dy = +1}: radius {@code R}, rim 30%;</li>
 *     <li>{@code dy = +2}: radius {@code R - 1}, rim 40%;</li>
 *     <li>{@code dy = +3}: radius {@code max(1, R - 2)}, rim 50%;</li>
 *     <li>{@code dy = -1}: radius {@code R}, rim 70% (downward skirt);</li>
 *     <li>{@code dy = -2}: radius {@code R - 1}, rim 85% (skirt tip).</li>
 * </ul>
 *
 * <p>Each layer is an always-filled inner square {@code (max(|dx|,|dz|) <= r - 1)} plus a
 * randomly-skipped outer rim; the corners ({@code |dx| == r && |dz| == r}) are never filled,
 * which keeps the crown round instead of boxy.
 *
 * <p><b>Why the inner square is mandatory (wave 6 fix).</b> {@code LeavesBlock} decays any
 * state with {@code distance == 7 && !persistent}: {@code isRandomlyTicking()} returns true
 * exactly for those states and {@code randomTick()} deletes the block — no broken trunk, no
 * neighbour update needed, the chunk being loaded is enough. {@code TreeFeature.updateLeaves()}
 * rewrites the distance of every leaf it can reach from the trunk through <i>placed</i> leaf
 * cells, but with per-cell random skipping across the whole layer an occasional island of
 * leaves survived disconnected; apple leaves (non-persistent by design) on such islands were
 * permanent decay bombs that ate holes into our crowns while the trunk stood intact. The
 * always-filled inner square makes every layer connected to the trunk, so the vanilla BFS
 * reaches every placed cell and no apple island can form.
 *
 * <p><b>Why far cells become plain leaves.</b> The BFS only assigns distances 1..6
 * (bucket list capped below {@code LeavesBlock.DECAY_DISTANCE}); a cell whose Manhattan path
 * to the nearest trunk log is 7 or longer is never rewritten. Oak entries from the providers
 * already carry {@code persistent=true} there and survive, but a non-persistent apple leaf at
 * true distance 7 <i>is</i> a legal vanilla decay — which contradicts the crown contract.
 * Therefore any rolled state that would decay ({@code !persistent} at distance {@code >= 7})
 * is replaced by a persistent oak leaf state before placement. Apple leaves end up strictly
 * within vanilla reach of the trunk: they then behave exactly like vanilla leaves — they only
 * fall when the chain of logs is actually removed (neighbour updates recompute distance to 7).
 *
 * <p>Placement itself stays read-back-free: the two rules above are pure arithmetic on the
 * intended shape, so nothing lies during chunk-border generation (the old spanning-tree and
 * read-back experiments produced the "bald trunk" artefact and are gone for good).
 *
 * <p>Note on the 1.20.1 API (official Mojang mappings): the abstract generation method is
 * {@code createFoliage(LevelSimulatedReader, FoliageSetter, RandomSource, TreeConfiguration,
 * int, FoliageAttachment, int, int, int)}. The incoming {@code foliageHeight}/{@code foliageRadius}
 * arguments are intentionally ignored; this placer always builds the fixed six-layer scheme
 * above using {@link #radius}.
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
        placeLayer(level, foliageSetter, random, config, base, 0, radius, 0.25F);
        placeLayer(level, foliageSetter, random, config, base, 1, radius, 0.30F);
        placeLayer(level, foliageSetter, random, config, base, 2, Math.max(1, radius - 1), 0.40F);
        placeLayer(level, foliageSetter, random, config, base, 3, Math.max(1, radius - 2), 0.50F);
        placeLayer(level, foliageSetter, random, config, base, -1, radius, 0.70F);
        placeLayer(level, foliageSetter, random, config, base, -2, Math.max(1, radius - 1), 0.85F);
    }

    /**
     * Places the square layer at {@code dy} around {@code base}. The inner square is always
     * filled (guarantees leaf connectivity to the trunk for {@code TreeFeature.updateLeaves()});
     * only the outer rim rolls the per-layer {@code skipChance}. Square corners are never filled.
     * Cells whose true Manhattan distance to the trunk is {@code >= 7} never get a vanilla
     * distance assigned, so a decayable state rolled there is swapped for a persistent oak leaf.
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
                boolean rim = Math.abs(dx) == layerRadius || Math.abs(dz) == layerRadius;
                // Never fill the corners of the square (also avoids emptying the radius-0 layer).
                if (layerRadius > 0 && Math.abs(dx) == layerRadius && Math.abs(dz) == layerRadius) {
                    continue;
                }
                if (rim && random.nextFloat() < skipChance) {
                    continue;
                }
                BlockPos pos = new BlockPos(base.getX() + dx, base.getY() + dy, base.getZ() + dz);
                BlockState state = config.foliageProvider.getState(random, pos);
                // |dy + 1| is the vertical run to the topmost trunk log, which sits at base - 1.
                int trunkDistance = Math.abs(dx) + Math.abs(dz) + Math.abs(dy + 1);
                if (trunkDistance >= LeavesBlock.DECAY_DISTANCE && isDecayable(state)) {
                    state = persistentOakLeaves();
                }
                placeLeaf(level, foliageSetter, config, pos, state);
            }
        }
    }

    /** A leaf state that vanilla will delete as soon as it is randomly ticked. */
    private static boolean isDecayable(BlockState state) {
        return state.hasProperty(LeavesBlock.PERSISTENT) && !state.getValue(LeavesBlock.PERSISTENT);
    }

    /** Persistent oak leaves: distance 7 but persistent, so {@code LeavesBlock} never decays them. */
    private static BlockState persistentOakLeaves() {
        return Blocks.OAK_LEAVES.defaultBlockState()
                .setValue(LeavesBlock.DISTANCE, LeavesBlock.DECAY_DISTANCE)
                .setValue(LeavesBlock.PERSISTENT, true);
    }

    /**
     * Mirrors the placement half of {@code FoliagePlacer.tryPlaceLeaf} (1.20.1 mojmap):
     * {@code validTreePos} guard, waterlogging from the position's fluid, then the setter.
     * The state is passed in instead of being re-rolled, so the far-cell swap above sticks.
     */
    private static void placeLeaf(LevelSimulatedReader level,
                                  FoliageSetter foliageSetter,
                                  TreeConfiguration config,
                                  BlockPos pos,
                                  BlockState state) {
        if (!TreeFeature.validTreePos(level, pos)) {
            return;
        }
        if (state.hasProperty(BlockStateProperties.WATERLOGGED)) {
            state = state.setValue(
                    BlockStateProperties.WATERLOGGED,
                    level.isFluidAtPosition(pos, fluidState -> fluidState.isSourceOfType(Fluids.WATER)));
        }
        foliageSetter.set(pos, state);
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
