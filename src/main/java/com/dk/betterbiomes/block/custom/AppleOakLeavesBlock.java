package com.dk.betterbiomes.block.custom;

import net.minecraft.world.level.block.LeavesBlock;

/**
 * Яблочная листва дуба.
 *
 * <p>Это обычный {@link LeavesBlock} без всякого «ремонта» и самодеятельности: никаких своих
 * randomTick/BFS. Живёт она по ванильным правилам: при генерации {@code TreeFeature} и соседние
 * обновления выставляют {@code distance}, а опадает листва только когда рвётся цепочка distance
 * до бревна (ствол срубили — обычный ванильный распад каскадом, лут с яблоками не тронут).
 *
 * <p>История: здесь жил кастомный randomTick, который «чинил» distance=7 своим BFS до бревна.
 * Во время генерации и сразу после неё соседние чанки могут быть ещё не сгенерированы, BFS не
 * доходил до ствола, и лист удалялся как «недостижимый» — то есть крона сама себя объедала.
 * Удалено; класс оставлен как тривиальный наследник, чтобы у блока был свой хук на будущее.
 */
public class AppleOakLeavesBlock extends LeavesBlock {

    public AppleOakLeavesBlock(Properties properties) {
        super(properties);
    }
}
