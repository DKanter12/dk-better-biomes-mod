package com.dk.betterbiomes.block.custom;

import net.minecraft.core.BlockPos;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Мелкие камешки — плоский слой высотой 2px из 3-4 серых камешков.
 *
 * <p>Опора шире, чем у растений: грунт (как {@link FlowerCarpetBlock#canRootIn}),
 * гравий и камень (тег {@code minecraft:base_stone_overworld}).
 */
public class PebblesBlock extends Block {

    protected static final VoxelShape SHAPE = Block.box(0.0D, 0.0D, 0.0D, 16.0D, 2.0D, 16.0D);

    public PebblesBlock(Properties properties) {
        super(properties);
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    public boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        BlockState below = level.getBlockState(pos.below());
        return FlowerCarpetBlock.canRootIn(below)
                || below.is(Blocks.GRAVEL)
                || below.is(BlockTags.BASE_STONE_OVERWORLD);
    }
}
