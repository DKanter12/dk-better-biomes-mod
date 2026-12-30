package com.dk.betterbiomes.entity;

import com.dk.betterbiomes.BetterBiomesMod;
import com.dk.betterbiomes.item.ModCreativeModeTabs;
import net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroupEntries;
import net.fabricmc.fabric.api.itemgroup.v1.ItemGroupEvents;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.SpawnEggItem;

/**
 * Предметы сущностей (яйцо призыва лютиковой коровы) и их место в творческой вкладке.
 * Не трогает ModItems/ModCreativeModeTabs напрямую.
 */
public class ModEntityItems {

    // Цвета яйца: жёлтый лютика / зелёный стебля.
    public static final Item BUTTERCUP_COW_SPAWN_EGG = Registry.register(
            BuiltInRegistries.ITEM,
            new ResourceLocation(BetterBiomesMod.MOD_ID, "buttercup_cow_spawn_egg"),
            new SpawnEggItem(ModEntities.BUTTERCUP_COW, 0xE8C84A, 0x8FA832, new Item.Properties()));

    public static void register() {
        ItemGroupEvents.modifyEntriesEvent(
                        ResourceKey.create(Registries.CREATIVE_MODE_TAB, ModCreativeModeTabs.TAB_ID))
                .register(entries -> addContents(entries));
    }

    private static void addContents(FabricItemGroupEntries entries) {
        entries.accept(BUTTERCUP_COW_SPAWN_EGG);
    }
}
