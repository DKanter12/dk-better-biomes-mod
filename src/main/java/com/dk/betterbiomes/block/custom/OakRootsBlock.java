package com.dk.betterbiomes.block.custom;

import net.minecraft.core.BlockPos;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * «Корневая земля» — полный куб-блок (по примеру ванильной rooted dirt / мангровых корней),
 * которым выкладывается земля вокруг брёвен и пней.
 *
 * <p>canSurvive как у {@code BushBlock}: снизу обязателен блок из тега
 * {@code minecraft:dirt} (в него входят и наши травяные блоки) или пашня. Без этой проверки
 * {@code SimpleBlockFeature} (он вызывает {@code state.canSurvive}, но дефолт у обычного
 * {@code Block} — true) ставил бы кубы висящими в воздухе: у {@code patch_oak_roots}
 * y_spread=1, и пробы на блок выше поверхности проходили бы inline-фильтр «воздух».
 */
public class OakRootsBlock extends Block {

    public OakRootsBlock(Properties properties) {
        super(properties);
    }

    @Override
    public boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        BlockPos below = pos.below();
        BlockState belowState = level.getBlockState(below);
        return belowState.is(BlockTags.DIRT) || belowState.is(Blocks.FARMLAND);
    }
}
