package com.dk.betterbiomes.item;

import com.dk.betterbiomes.BetterBiomesMod;
import com.dk.betterbiomes.block.ModBlocks;
import net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroup;
import net.fabricmc.fabric.api.itemgroup.v1.ItemGroupEvents;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;

public class ModCreativeModeTabs {

    public static final ResourceLocation TAB_ID = new ResourceLocation(BetterBiomesMod.MOD_ID, "tab");

    public static final CreativeModeTab BETTER_BIOMES_TAB = Registry.register(
            BuiltInRegistries.CREATIVE_MODE_TAB,
            TAB_ID,
            FabricItemGroup.builder()
                    .title(Component.translatable("itemGroup.betterbiomes.tab"))
                    .icon(() -> new ItemStack(ModBlocks.APPLE_OAK_LEAVES))
                    .build());

    public static void register() {
        ItemGroupEvents.modifyEntriesEvent(ResourceKey.create(Registries.CREATIVE_MODE_TAB, TAB_ID))
                .register(entries -> {
                    entries.accept(ModItems.LUSH_GRASS_BLOCK);
                    entries.accept(ModItems.DRY_GRASS_BLOCK);
                    entries.accept(ModItems.MOSSY_GRASS_BLOCK);
                    entries.accept(ModItems.LUSH_TALL_GRASS);
                    entries.accept(ModItems.BUSHY_TALL_GRASS);
                    entries.accept(ModItems.WILD_TALL_GRASS);
                    entries.accept(ModItems.PINK_LUPINE);
                    entries.accept(ModItems.VIOLET_LUPINE);
                    entries.accept(ModItems.PINK_FLOWER_CARPET);
                    entries.accept(ModItems.WHITE_FLOWER_CARPET);
                    entries.accept(ModItems.WHEAT_SHEAF);
                    entries.accept(ModItems.FALLEN_OAK_LOG);
                    entries.accept(ModItems.FALLEN_OAK_LOG_LEAFY);
                    entries.accept(ModItems.OAK_LOG_SLAB);
                    entries.accept(ModItems.APPLE_OAK_LEAVES);
                    entries.accept(ModItems.OAK_ROOTS);
                    entries.accept(ModItems.LEAFY_SHRUB);
                    entries.accept(ModItems.WILD_SHRUB);
                    // Волна 8
                    entries.accept(ModItems.TRAMPLED_DIRT);
                    entries.accept(ModItems.FLOWERING_DIRT);
                    entries.accept(ModItems.BUTTERCUP);
                    entries.accept(ModItems.PLAINS_BERRY_BUSH);
                    entries.accept(ModItems.PLAINS_BUSH);
                    entries.accept(ModItems.PLAINS_BERRIES);
                    entries.accept(ModItems.OAK_LEAF_LITTER);
                    entries.accept(ModItems.PEBBLES);
                    entries.accept(ModItems.TRAMPLED_GRASS);
                });
    }
}
