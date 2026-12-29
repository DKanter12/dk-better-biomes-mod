package com.dk.betterbiomes.worldgen;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.placement.PlacementContext;
import net.minecraft.world.level.levelgen.placement.PlacementModifier;
import net.minecraft.world.level.levelgen.placement.PlacementModifierType;

import java.util.stream.Stream;

/**
 * Пропускает точку размещения, только если над ней достаточно чистого воздушного столба —
 * деревья не ставятся друг в друга и сквозь чужие кроны.
 *
 * <p>Проверки: под точкой есть опора (не воздух, не листва, не брёвна); в квадрате
 * {@code (2*radius+1)^2} на высотах {@code 0..low_height-1} и в квадрате
 * {@code (2*coreRadius+1)^2} выше допускаются воздух, заменяемая растительность
 * (тег {@code minecraft:replaceable}) и листва (тег {@code minecraft:leaves}) —
 * чужие кроны и кусты не блокируют дерево, стволы и рельеф блокируют.
 */
public class TreeClearancePlacement extends PlacementModifier {

    public static final Codec<TreeClearancePlacement> CODEC = RecordCodecBuilder.create(instance ->
            instance.group(
                    Codec.intRange(1, 4).fieldOf("radius").forGetter(p -> p.radius),
                    Codec.intRange(1, 8).fieldOf("low_height").forGetter(p -> p.lowHeight),
                    Codec.intRange(0, 3).fieldOf("core_radius").forGetter(p -> p.coreRadius),
                    Codec.intRange(1, 16).fieldOf("total_height").forGetter(p -> p.totalHeight)
            ).apply(instance, TreeClearancePlacement::new));

    public static final PlacementModifierType<TreeClearancePlacement> TYPE = Registry.register(
            BuiltInRegistries.PLACEMENT_MODIFIER_TYPE,
            new ResourceLocation("betterbiomes", "tree_clearance"),
            () -> CODEC);

    private final int radius;
    private final int lowHeight;
    private final int coreRadius;
    private final int totalHeight;

    public TreeClearancePlacement(int radius, int lowHeight, int coreRadius, int totalHeight) {
        this.radius = radius;
        this.lowHeight = lowHeight;
        this.coreRadius = coreRadius;
        this.totalHeight = totalHeight;
    }

    /**
     * Стандартная проверка для деревьев: широкий зазор внизу (крона R=3 + юбка), узкий на высоте
     * ствола. Волна 4: (2,6,1,10) вместо (2,5,1,9) — «менее кучно», плотнее к чужим стволам.
     */
    public static TreeClearancePlacement tree() {
        return new TreeClearancePlacement(2, 6, 1, 10);
    }

    /** Лёгкая проверка для лежащих брёвен: достаточно чистых 3x3 на 2 блока в height. */
    public static TreeClearancePlacement logDecoration() {
        return new TreeClearancePlacement(1, 2, 0, 2);
    }

    public static void register() {
        // Инициализация класса регистрирует TYPE.
    }

    @Override
    public PlacementModifierType<?> type() {
        return TYPE;
    }

    @Override
    public Stream<BlockPos> getPositions(PlacementContext context, RandomSource random, BlockPos pos) {
        return isClear(context, pos) ? Stream.of(pos) : Stream.empty();
    }

    private boolean isClear(PlacementContext context, BlockPos pos) {
        net.minecraft.world.level.BlockGetter level = context.getLevel();
        BlockState below = level.getBlockState(pos.below());
        if (below.isAir() || below.is(BlockTags.LEAVES) || below.is(BlockTags.LOGS)) {
            return false;
        }
        for (int dy = 0; dy < totalHeight; dy++) {
            int r = dy < lowHeight ? radius : coreRadius;
            for (int dx = -r; dx <= r; dx++) {
                for (int dz = -r; dz <= r; dz++) {
                    BlockState state = level.getBlockState(pos.offset(dx, dy, dz));
                    if (state.isAir() || state.is(BlockTags.REPLACEABLE)
                            || state.is(BlockTags.LEAVES)) {
                        continue; // листва (чужие кроны и кусты) не мешает — кроны смешиваются
                    }
                    return false;
                }
            }
        }
        return true;
    }
}
