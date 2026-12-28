package com.dk.betterbiomes.worldgen;

import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.levelgen.feature.foliageplacers.FoliagePlacerType;

/**
 * Registration of the mod's custom {@link FoliagePlacerType}s.
 *
 * <p>The type is registered in the static {@code BuiltInRegistries.FOLIAGE_PLACER_TYPE}
 * registry under {@code betterbiomes:wide_crown}, so JSON-defined tree configured features
 * may reference it as:
 * <pre>{@code
 * "foliage_placer": {
 *     "type": "betterbiomes:wide_crown",
 *     "radius": 3
 * }
 * }</pre>
 *
 * <p>Note: in vanilla 1.20.1 the {@code FoliagePlacerType(Codec)} constructor is private,
 * but Fabric API ships a transitive access widener
 * ({@code fabric-transitive-access-wideners-v1}) that makes it accessible to mods depending
 * on Fabric API, so direct construction below compiles and runs.
 */
public class ModFoliagePlacers {

    public static final FoliagePlacerType<WideCrownFoliagePlacer> WIDE_CROWN = Registry.register(
            BuiltInRegistries.FOLIAGE_PLACER_TYPE,
            new ResourceLocation("betterbiomes", "wide_crown"),
            new FoliagePlacerType<>(WideCrownFoliagePlacer.CODEC));

    /**
     * Forces the static initializer of this class to run (and thus the registration above).
     * Must be called from the mod initializer before any worldgen data is loaded.
     */
    public static void init() {
    }
}
