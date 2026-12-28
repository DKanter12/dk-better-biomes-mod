package com.dk.betterbiomes.worldgen;

/**
 * Entry point for all worldgen registration of the mod.
 *
 * <p>Call {@link #init()} from the {@code ModInitializer}, followed by
 * {@link ModBiomeModifications#init()} which wires the features into the vanilla biomes:
 * <pre>{@code
 * @Override
 * public void onInitialize() {
 *     ...
 *     ModWorldGen.init();
 *     ModBiomeModifications.init();
 * }
 * }</pre>
 *
 * <p>The order below matters: the foliage placer type must be registered before the configured
 * features that instantiate {@link WideCrownFoliagePlacer}, and the configured features must
 * exist before the placed features reference them.
 */
public class ModWorldGen {

    public static void init() {
        ModFoliagePlacers.init();
        TreeClearancePlacement.register();
        ModConfiguredFeatures.init();
        ModPlacedFeatures.init();
    }
}
