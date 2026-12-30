package com.dk.betterbiomes.entity;

import com.dk.betterbiomes.BetterBiomesMod;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricEntityTypeBuilder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.SpawnPlacements;
import net.minecraft.world.entity.animal.Animal;
import net.minecraft.world.entity.animal.Cow;
import net.minecraft.world.level.levelgen.Heightmap;

/**
 * Регистрация сущностей мода (волна 8: лютиковая корова).
 * Вызывается из BetterBiomesMod.onInitialize().
 */
public class ModEntities {

    // FabricEntityTypeBuilder: dimensions = ванильный sized(0.9, 1.4),
    // trackRangeChunks(10) = clientTrackingRange(10); defaultAttributes и
    // spawnRestriction регистрируются внутри build().
    public static final EntityType<ButtercupCow> BUTTERCUP_COW = Registry.register(
            BuiltInRegistries.ENTITY_TYPE,
            new ResourceLocation(BetterBiomesMod.MOD_ID, "buttercup_cow"),
            FabricEntityTypeBuilder.<ButtercupCow>createMob()
                    .entityFactory(ButtercupCow::new)
                    .spawnGroup(MobCategory.CREATURE)
                    // Те же правила спавна, что у ванильной коровы (трава, свет).
                    .spawnRestriction(SpawnPlacements.Type.ON_GROUND,
                            Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                            Animal::checkAnimalSpawnRules)
                    // Атрибуты как у ванильной коровы.
                    .defaultAttributes(Cow::createAttributes)
                    .dimensions(EntityDimensions.scalable(0.9F, 1.4F))
                    .trackRangeChunks(10)
                    .build());

    public static void register() {
        // Тип сущности, атрибуты и spawn-restriction зарегистрированы выше
        // (статическая инициализация + FabricEntityTypeBuilder.build()).
        ModEntitySpawns.register();
    }
}
