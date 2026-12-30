package com.dk.betterbiomes.client;

import com.dk.betterbiomes.block.ModBlocks;
import com.dk.betterbiomes.item.ModItems;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.blockrenderlayer.v1.BlockRenderLayerMap;
import net.fabricmc.fabric.api.client.rendering.v1.ColorProviderRegistry;
import net.minecraft.client.renderer.BiomeColors;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.world.level.GrassColor;

public class BetterBiomesClient implements ClientModInitializer {

    @Override
    public void onInitializeClient() {
        // OAK_ROOTS — полный куб: НЕ cutout (обычный solid-рендер).
        BlockRenderLayerMap.INSTANCE.putBlocks(RenderType.cutout(),
                ModBlocks.LUSH_TALL_GRASS,
                ModBlocks.BUSHY_TALL_GRASS,
                ModBlocks.WILD_TALL_GRASS,
                ModBlocks.PINK_LUPINE,
                ModBlocks.VIOLET_LUPINE,
                ModBlocks.PINK_FLOWER_CARPET,
                ModBlocks.WHITE_FLOWER_CARPET,
                ModBlocks.WHEAT_SHEAF,
                ModBlocks.LEAFY_SHRUB,
                ModBlocks.WILD_SHRUB,
                ModBlocks.LUSH_GRASS_BLOCK,
                ModBlocks.DRY_GRASS_BLOCK,
                ModBlocks.MOSSY_GRASS_BLOCK,
                // Волна 8: растения/литтер/камешки/куст — cutout (прозрачные пиксели).
                // trampled_dirt/flowering_dirt — полные кубы, cutout НЕ нужен.
                ModBlocks.BUTTERCUP,
                ModBlocks.PLAINS_BERRY_BUSH,
                ModBlocks.OAK_LEAF_LITTER,
                ModBlocks.PEBBLES,
                ModBlocks.TRAMPLED_GRASS,
                ModBlocks.PLAINS_BUSH);

        BlockRenderLayerMap.INSTANCE.putBlock(ModBlocks.APPLE_OAK_LEAVES, RenderType.cutoutMipped());

        // Вся трава (наземная и высокая) — серые спрайты, красятся цветом травы биома,
        // как ванила: различия только в расположении пикселей.
        ColorProviderRegistry.BLOCK.register(
                (state, view, pos, tintIndex) -> view != null && pos != null
                        ? BiomeColors.getAverageGrassColor(view, pos)
                        : GrassColor.get(0.5D, 1.0D),
                ModBlocks.LUSH_GRASS_BLOCK,
                ModBlocks.DRY_GRASS_BLOCK,
                ModBlocks.MOSSY_GRASS_BLOCK,
                ModBlocks.LUSH_TALL_GRASS,
                ModBlocks.BUSHY_TALL_GRASS,
                ModBlocks.WILD_TALL_GRASS);

        ColorProviderRegistry.ITEM.register(
                (stack, tintIndex) -> GrassColor.get(0.5D, 1.0D),
                ModItems.LUSH_GRASS_BLOCK,
                ModItems.DRY_GRASS_BLOCK,
                ModItems.MOSSY_GRASS_BLOCK,
                ModItems.LUSH_TALL_GRASS,
                ModItems.BUSHY_TALL_GRASS,
                ModItems.WILD_TALL_GRASS);
    }
}
