package com.dk.betterbiomes.item;

import com.dk.betterbiomes.BetterBiomesMod;
import com.dk.betterbiomes.block.ModBlocks;
import net.fabricmc.fabric.api.item.v1.FabricItemSettings;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;

public class ModItems {

    public static final Item LUSH_GRASS_BLOCK = registerBlockItem("lush_grass_block", ModBlocks.LUSH_GRASS_BLOCK);
    public static final Item DRY_GRASS_BLOCK = registerBlockItem("dry_grass_block", ModBlocks.DRY_GRASS_BLOCK);
    public static final Item MOSSY_GRASS_BLOCK = registerBlockItem("mossy_grass_block", ModBlocks.MOSSY_GRASS_BLOCK);

    public static final Item LUSH_TALL_GRASS = registerBlockItem("lush_tall_grass", ModBlocks.LUSH_TALL_GRASS);
    public static final Item BUSHY_TALL_GRASS = registerBlockItem("bushy_tall_grass", ModBlocks.BUSHY_TALL_GRASS);
    public static final Item WILD_TALL_GRASS = registerBlockItem("wild_tall_grass", ModBlocks.WILD_TALL_GRASS);
    public static final Item PINK_LUPINE = registerBlockItem("pink_lupine", ModBlocks.PINK_LUPINE);
    public static final Item VIOLET_LUPINE = registerBlockItem("violet_lupine", ModBlocks.VIOLET_LUPINE);

    public static final Item PINK_FLOWER_CARPET = registerBlockItem("pink_flower_carpet", ModBlocks.PINK_FLOWER_CARPET);
    public static final Item WHITE_FLOWER_CARPET = registerBlockItem("white_flower_carpet", ModBlocks.WHITE_FLOWER_CARPET);

    public static final Item WHEAT_SHEAF = registerBlockItem("wheat_sheaf", ModBlocks.WHEAT_SHEAF);

    public static final Item FALLEN_OAK_LOG = registerBlockItem("fallen_oak_log", ModBlocks.FALLEN_OAK_LOG);
    public static final Item FALLEN_OAK_LOG_LEAFY = registerBlockItem("fallen_oak_log_leafy", ModBlocks.FALLEN_OAK_LOG_LEAFY);
    public static final Item OAK_LOG_SLAB = registerBlockItem("oak_log_slab", ModBlocks.OAK_LOG_SLAB);

    public static final Item APPLE_OAK_LEAVES = registerBlockItem("apple_oak_leaves", ModBlocks.APPLE_OAK_LEAVES);

    public static final Item OAK_ROOTS = registerBlockItem("oak_roots", ModBlocks.OAK_ROOTS);
    public static final Item LEAFY_SHRUB = registerBlockItem("leafy_shrub", ModBlocks.LEAFY_SHRUB);
    public static final Item WILD_SHRUB = registerBlockItem("wild_shrub", ModBlocks.WILD_SHRUB);

    private static Item registerBlockItem(String name, Block block) {
        return Registry.register(BuiltInRegistries.ITEM, new ResourceLocation(BetterBiomesMod.MOD_ID, name),
                new BlockItem(block, new FabricItemSettings()));
    }

    public static void register() {
        // Статическая инициализация предметов происходит при обращении к классу.
    }
}
