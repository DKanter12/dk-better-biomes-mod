package com.dk.betterbiomes.block.custom;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashSet;
import java.util.Set;

/**
 * Яблочная листва дуба.
 *
 * <p>Ванильный {@link LeavesBlock} в 1.20.1 устроен так: блок вообще участвует в randomTick
 * только когда сохранён {@code distance=7} и {@code persistent=false}
 * ({@link LeavesBlock#isRandomlyTicking}), а {@code randomTick} удаляет его без всякой
 * перепроверки мира ({@code decaying()}). После генерации это ловушка: {@code TreeFeature}
 * пересчитывает distance только внутри собственного bounding box, поэтому лист, оказавшийся
 * связанным с бревном через кроны соседних деревьев или через записи в соседний чанк,
 * сохраняется с distance=7 и «опередает сам себя» при первом же случайном тике.
 *
 * <p>Здесь randomTick делает честную проверку: BFS по листве (тег {@code leaves}) глубиной 6
 * шагов ищет бревно (тег {@code logs}). Найден — починить сохранённый distance и остаться;
 * не найден — вести себя как ваниль (дроп + удаление), т.е. рубка ствола по-прежнему
 * вызывает обычный каскад распада и сыплет яблоки.
 */
public class AppleOakLeavesBlock extends LeavesBlock {

    /** Максимальное число шагов по листве до бревна (ванильный DECAY_DISTANCE-1). */
    private static final int MAX_STEPS = 6;

    public AppleOakLeavesBlock(Properties properties) {
        super(properties);
    }

    @Override
    public void randomTick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        // Вызываемся только для saved distance==7 && !persistent (vanilla isRandomlyTicking).
        int distance = distanceToLog(level, pos);
        if (distance >= 7) {
            dropResources(state, level, pos);
            level.removeBlock(pos, false);
        } else {
            level.setBlock(pos, state.setValue(LeavesBlock.DISTANCE, distance), 2);
        }
    }

    /**
     * Кратчайший путь от этой листвы до любого бревна через смежную листву;
     * {@code 7} — связь отсутствует, лист действительно опадает.
     */
    private static int distanceToLog(LevelReader level, BlockPos start) {
        Set<BlockPos> seen = new HashSet<>();
        Deque<BlockPos> frontier = new ArrayDeque<>();
        seen.add(start);
        frontier.add(start);
        BlockPos.MutableBlockPos cursor = new BlockPos.MutableBlockPos();
        for (int step = 1; step <= MAX_STEPS; step++) {
            int size = frontier.size();
            for (int i = 0; i < size; i++) {
                BlockPos current = frontier.poll();
                for (Direction direction : Direction.values()) {
                    cursor.setWithOffset(current, direction);
                    if (!seen.add(cursor.immutable())) {
                        continue;
                    }
                    BlockState neighbor = level.getBlockState(cursor);
                    if (neighbor.is(BlockTags.LOGS)) {
                        return step;
                    }
                    if (neighbor.is(BlockTags.LEAVES)) {
                        frontier.add(cursor.immutable());
                    }
                }
            }
        }
        return 7;
    }
}
