package com.dk.betterbiomes.worldgen;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.world.level.levelgen.feature.configurations.FeatureConfiguration;

/**
 * Parameters of {@link FallenLogFeature} ("fallen oak" ground decorations).
 *
 * <p>All fields are optional in JSON, so the pre-existing configured features keep working with
 * an empty {@code "config": {}} object — the {@link #DEFAULT} values reproduce the original,
 * hard-coded behaviour of the feature (a 3-5 segment trunk run, 35% leafy segments, a 60% chance
 * of a log-slab piece and an unconditional 1-2 exposed roots).
 *
 * <p>{@link #DEBRIS} is the "short debris" variant: 1-2 log segments, fewer decorations, and a
 * share of placements that collapse to a single stray log.
 */
public record FallenLogConfig(int minLength, int maxLength, float leafyChance, float slabChance,
                              float rootsChance, float singleLogMode) implements FeatureConfiguration {

    public static final Codec<FallenLogConfig> CODEC = RecordCodecBuilder.create(instance ->
            instance.group(
                    Codec.intRange(1, 8).optionalFieldOf("min_length", 3).forGetter(FallenLogConfig::minLength),
                    Codec.intRange(1, 8).optionalFieldOf("max_length", 5).forGetter(FallenLogConfig::maxLength),
                    Codec.floatRange(0.0F, 1.0F).optionalFieldOf("leafy_chance", 0.35F).forGetter(FallenLogConfig::leafyChance),
                    Codec.floatRange(0.0F, 1.0F).optionalFieldOf("slab_chance", 0.6F).forGetter(FallenLogConfig::slabChance),
                    Codec.floatRange(0.0F, 1.0F).optionalFieldOf("roots_chance", 1.0F).forGetter(FallenLogConfig::rootsChance),
                    Codec.floatRange(0.0F, 1.0F).optionalFieldOf("single_log_mode", 0.0F).forGetter(FallenLogConfig::singleLogMode)
            ).apply(instance, FallenLogConfig::new));

    /** Exactly what the feature did before parameterisation (3-5 segments, all decorations). */
    public static final FallenLogConfig DEFAULT = new FallenLogConfig(3, 5, 0.35F, 0.6F, 1.0F, 0.0F);

    /** Short scattered debris: 1-2 segments, sometimes a lone log, sparse slab/roots decoration. */
    public static final FallenLogConfig DEBRIS = new FallenLogConfig(1, 2, 0.3F, 0.2F, 0.3F, 0.35F);
}
