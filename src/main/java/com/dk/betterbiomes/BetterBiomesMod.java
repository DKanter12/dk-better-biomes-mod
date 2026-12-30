package com.dk.betterbiomes;

import com.dk.betterbiomes.block.ModBlocks;
import com.dk.betterbiomes.item.ModCreativeModeTabs;
import com.dk.betterbiomes.item.ModItems;
import com.dk.betterbiomes.worldgen.ModBiomeModifications;
import com.dk.betterbiomes.worldgen.ModWorldGen;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.registry.FlammableBlockRegistry;
import net.fabricmc.fabric.api.registry.FuelRegistry;
import net.minecraft.world.level.block.ComposterBlock;

public class BetterBiomesMod implements ModInitializer {
    public static final String MOD_ID = "betterbiomes";

    @Override
    public void onInitialize() {
        // Touch registries so static registration happens.
        ModBlocks.register();
        ModItems.register();
        ModCreativeModeTabs.register();
        com.dk.betterbiomes.entity.ModEntities.register();
        com.dk.betterbiomes.entity.ModEntityItems.register();

        registerCompostables();
        registerFuel();
        registerFlammables();

        // Worldgen: configured/placed features and biome modifications.
        ModWorldGen.init();
        ModBiomeModifications.init();
    }

    private static void registerCompostables() {
        ComposterBlock.COMPOSTABLES.put(ModBlocks.LUSH_TALL_GRASS, 0.3F);
        ComposterBlock.COMPOSTABLES.put(ModBlocks.BUSHY_TALL_GRASS, 0.3F);
        ComposterBlock.COMPOSTABLES.put(ModBlocks.WILD_TALL_GRASS, 0.3F);
        ComposterBlock.COMPOSTABLES.put(ModBlocks.PINK_LUPINE, 0.65F);
        ComposterBlock.COMPOSTABLES.put(ModBlocks.VIOLET_LUPINE, 0.65F);
        ComposterBlock.COMPOSTABLES.put(ModBlocks.PINK_FLOWER_CARPET, 0.3F);
        ComposterBlock.COMPOSTABLES.put(ModBlocks.WHITE_FLOWER_CARPET, 0.3F);
        ComposterBlock.COMPOSTABLES.put(ModBlocks.WHEAT_SHEAF, 0.65F);
        ComposterBlock.COMPOSTABLES.put(ModBlocks.PLAINS_BUSH, 0.3F);
        ComposterBlock.COMPOSTABLES.put(ModBlocks.LEAFY_SHRUB, 0.3F);
        ComposterBlock.COMPOSTABLES.put(ModBlocks.WILD_SHRUB, 0.3F);
        ComposterBlock.COMPOSTABLES.put(ModBlocks.APPLE_OAK_LEAVES, 0.3F);
        // Волна 8
        ComposterBlock.COMPOSTABLES.put(ModBlocks.BUTTERCUP, 0.65F);
        ComposterBlock.COMPOSTABLES.put(ModBlocks.OAK_LEAF_LITTER, 0.3F);
        ComposterBlock.COMPOSTABLES.put(ModBlocks.TRAMPLED_GRASS, 0.3F);
        ComposterBlock.COMPOSTABLES.put(ModItems.PLAINS_BERRIES, 0.3F);
    }

    private static void registerFuel() {
        FuelRegistry.INSTANCE.add(ModItems.FALLEN_OAK_LOG, 300);
        FuelRegistry.INSTANCE.add(ModItems.FALLEN_OAK_LOG_LEAFY, 300);
        FuelRegistry.INSTANCE.add(ModItems.OAK_LOG_SLAB, 150);
    }

    private static void registerFlammables() {
        FlammableBlockRegistry flammable = FlammableBlockRegistry.getDefaultInstance();
        flammable.add(ModBlocks.LUSH_TALL_GRASS, 60, 100);
        flammable.add(ModBlocks.BUSHY_TALL_GRASS, 60, 100);
        flammable.add(ModBlocks.WILD_TALL_GRASS, 60, 100);
        flammable.add(ModBlocks.PINK_LUPINE, 60, 100);
        flammable.add(ModBlocks.VIOLET_LUPINE, 60, 100);
        flammable.add(ModBlocks.PINK_FLOWER_CARPET, 60, 100);
        flammable.add(ModBlocks.WHITE_FLOWER_CARPET, 60, 100);
        flammable.add(ModBlocks.WHEAT_SHEAF, 60, 100);
        flammable.add(ModBlocks.PLAINS_BUSH, 60, 100);
        // OAK_ROOTS — земля с корнями: не горит (0/0), не компостируется.
        flammable.add(ModBlocks.LEAFY_SHRUB, 60, 100);
        flammable.add(ModBlocks.WILD_SHRUB, 60, 100);
        flammable.add(ModBlocks.APPLE_OAK_LEAVES, 30, 60);
        flammable.add(ModBlocks.FALLEN_OAK_LOG, 5, 5);
        flammable.add(ModBlocks.FALLEN_OAK_LOG_LEAFY, 5, 20);
        flammable.add(ModBlocks.OAK_LOG_SLAB, 5, 5);
        // Волна 8: опад и примятая трава горят как листва/трава, лютик как цветы.
        // Куст ягод — как ванильный sweet_berry_bush: не горюч. Камешки/земля — не горят.
        flammable.add(ModBlocks.BUTTERCUP, 60, 100);
        flammable.add(ModBlocks.OAK_LEAF_LITTER, 60, 100);
        flammable.add(ModBlocks.TRAMPLED_GRASS, 60, 100);
    }
}
