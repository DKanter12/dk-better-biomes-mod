package com.dk.betterbiomes.item;

import com.dk.betterbiomes.BetterBiomesMod;
import com.dk.betterbiomes.block.ModBlocks;
import net.fabricmc.fabric.api.item.v1.FabricItemSettings;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;

public class ModItems {

    public static final Item SAPPHIRE = registerItem("sapphire", new Item(new Item.Properties()));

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

    // --- Волна 8 ---
    public static final Item TRAMPLED_DIRT = registerBlockItem("trampled_dirt", ModBlocks.TRAMPLED_DIRT);
    public static final Item FLOWERING_DIRT = registerBlockItem("flowering_dirt", ModBlocks.FLOWERING_DIRT);
    public static final Item BUTTERCUP = registerBlockItem("buttercup", ModBlocks.BUTTERCUP);
    public static final Item PLAINS_BERRY_BUSH = registerBlockItem("plains_berry_bush", ModBlocks.PLAINS_BERRY_BUSH);
    public static final Item PLAINS_BUSH = registerBlockItem("plains_bush", ModBlocks.PLAINS_BUSH);
    public static final Item OAK_LEAF_LITTER = registerBlockItem("oak_leaf_litter", ModBlocks.OAK_LEAF_LITTER);
    public static final Item PEBBLES = registerBlockItem("pebbles", ModBlocks.PEBBLES);
    public static final Item TRAMPLED_GRASS = registerBlockItem("trampled_grass", ModBlocks.TRAMPLED_GRASS);

    /** Ягоды равнин: еда nutrition 2, saturation 0.4 (FoodProperties.Builder этого jar). */
    public static final Item PLAINS_BERRIES = Registry.register(
            BuiltInRegistries.ITEM, new ResourceLocation(BetterBiomesMod.MOD_ID, "plains_berries"),
            new Item(new FabricItemSettings().food(new FoodProperties.Builder()
                    .nutrition(2)
                    .saturationMod(0.4F)
                    .build())));

    private static Item registerBlockItem(String name, Block block) {
        return Registry.register(BuiltInRegistries.ITEM, new ResourceLocation(BetterBiomesMod.MOD_ID, name),
                new BlockItem(block, new FabricItemSettings()));
    }

    private static Item registerItem(String name, Item item){
        return Registry.register(BuiltInRegistries.ITEM, new ResourceLocation(BetterBiomesMod.MOD_ID, name), item);
    }

    public static void register() {
        // Статическая инициализация предметов происходит при обращении к классу.
    }
}
