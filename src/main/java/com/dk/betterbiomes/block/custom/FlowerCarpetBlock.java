package com.dk.betterbiomes.block.custom;

import com.dk.betterbiomes.block.ModBlocks;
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
 * Низкий коврик из мелких цветов, лежащий прямо на траве (по типу мохового ковра).
 *
 * <p>Опора — только почва: ванильные блоки земли/травы (тег {@code minecraft:dirt}), грядка и
 * три травяных блока мода. Листья, брёвна и прочие «rigid» блоки не считаются: у листвы есть
 * полная коллизия, и старый {@code canSupportRigidBlock} пропускал коврики поверх кустов и крон.
 */
public class FlowerCarpetBlock extends Block {
    protected static final VoxelShape SHAPE = Block.box(0.0D, 0.0D, 0.0D, 16.0D, 2.0D, 16.0D);

    public FlowerCarpetBlock(Properties properties) {
        super(properties);
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    public boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        return canRootIn(level.getBlockState(pos.below()));
    }

    /** Только грунт: тег {@code dirt} (земля, трава, подзол, мицелий, мох…), грядка, наши grass-блоки. */
    public static boolean canRootIn(BlockState below) {
        return below.is(BlockTags.DIRT)
                || below.is(Blocks.FARMLAND)
                || below.is(ModBlocks.LUSH_GRASS_BLOCK)
                || below.is(ModBlocks.DRY_GRASS_BLOCK)
                || below.is(ModBlocks.MOSSY_GRASS_BLOCK);
    }
}
