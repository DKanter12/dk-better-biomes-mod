package com.dk.betterbiomes.block.custom;

import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import org.jetbrains.annotations.Nullable;

/**
 * Лежащее бревно: полно-size куб, но ось может быть только горизонтальной (X или Z).
 */
public class FallenLogBlock extends Block {
    public static final EnumProperty<Direction.Axis> HORIZONTAL_AXIS = BlockStateProperties.HORIZONTAL_AXIS;

    public FallenLogBlock(Properties properties) {
        super(properties);
        this.registerDefaultState(this.stateDefinition.any().setValue(HORIZONTAL_AXIS, Direction.Axis.X));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(HORIZONTAL_AXIS);
    }

    @Nullable
    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction.Axis axis = context.getClickedFace().getAxis();
        // Кладём бревно вдоль линии клика, но никогда не вертикально.
        Direction.Axis horizontal = axis.isVertical() ? context.getHorizontalDirection().getAxis() : axis;
        return this.defaultBlockState().setValue(HORIZONTAL_AXIS, horizontal);
    }

    @Override
    public BlockState rotate(BlockState state, Rotation rotation) {
        return changeAxis(state, rotation.rotate(state.getValue(HORIZONTAL_AXIS) == Direction.Axis.X ? Direction.WEST : Direction.SOUTH).getAxis());
    }

    @Override
    public BlockState mirror(BlockState state, Mirror mirror) {
        return state;
    }

    private static BlockState changeAxis(BlockState state, Direction.Axis axis) {
        if (axis.isVertical()) {
            return state;
        }
        return state.setValue(HORIZONTAL_AXIS, axis);
    }
}
