package com.dk.betterbiomes.block.custom;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Дубовый опад — плоский слой высотой 1px (как моховой ковёр, но тоньше: модель-элемент 0..1).
 *
 * <p>Опора — только грунт, как у {@link FlowerCarpetBlock} (тег {@code minecraft:dirt},
 * грядка и травяные блоки мода).
 */
public class OakLeafLitterBlock extends Block {

    protected static final VoxelShape SHAPE = Block.box(0.0D, 0.0D, 0.0D, 16.0D, 1.0D, 16.0D);

    public OakLeafLitterBlock(Properties properties) {
        super(properties);
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    public boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        return FlowerCarpetBlock.canRootIn(level.getBlockState(pos.below()));
    }
}
