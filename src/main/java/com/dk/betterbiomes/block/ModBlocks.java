package com.dk.betterbiomes.block;

import com.dk.betterbiomes.BetterBiomesMod;
import com.dk.betterbiomes.block.custom.AppleOakLeavesBlock;
import com.dk.betterbiomes.block.custom.FallenLogBlock;
import com.dk.betterbiomes.block.custom.FlowerCarpetBlock;
import com.dk.betterbiomes.block.custom.GroundPlantBlock;
import com.dk.betterbiomes.block.custom.OakLeafLitterBlock;
import com.dk.betterbiomes.block.custom.OakRootsBlock;
import com.dk.betterbiomes.block.custom.PebblesBlock;
import com.dk.betterbiomes.block.custom.PlainsBerryBushBlock;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.FlowerBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.TallGrassBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;

public class ModBlocks {

    // --- Варианты травяного блока (подвиды земли) ---
    public static final Block LUSH_GRASS_BLOCK = registerBlock("lush_grass_block",
            new Block(BlockBehaviour.Properties.of().mapColor(MapColor.GRASS).strength(0.6F).sound(SoundType.GRASS)));
    public static final Block DRY_GRASS_BLOCK = registerBlock("dry_grass_block",
            new Block(BlockBehaviour.Properties.of().mapColor(MapColor.GRASS).strength(0.6F).sound(SoundType.GRASS)));
    public static final Block MOSSY_GRASS_BLOCK = registerBlock("mossy_grass_block",
            new Block(BlockBehaviour.Properties.of().mapColor(MapColor.GRASS).strength(0.6F).sound(SoundType.GRASS)));

    // --- 3 вида высокой травы (один цвет, отличается расположение пикселей) ---
    public static final Block LUSH_TALL_GRASS = registerBlock("lush_tall_grass",
            new TallGrassBlock(grassPlantProperties()));
    public static final Block BUSHY_TALL_GRASS = registerBlock("bushy_tall_grass",
            new TallGrassBlock(grassPlantProperties()));
    public static final Block WILD_TALL_GRASS = registerBlock("wild_tall_grass",
            new TallGrassBlock(grassPlantProperties()));

    // --- Люпины (большие соцветия с референса) ---
    public static final Block PINK_LUPINE = registerBlock("pink_lupine",
            new FlowerBlock(MobEffects.HEAL, 1, grassPlantProperties()));
    public static final Block VIOLET_LUPINE = registerBlock("violet_lupine",
            new FlowerBlock(MobEffects.NIGHT_VISION, 3, grassPlantProperties()));

    // --- Цветочные ковры («мох» из мелких цветов прямо на траве) ---
    public static final Block PINK_FLOWER_CARPET = registerBlock("pink_flower_carpet",
            new FlowerCarpetBlock(BlockBehaviour.Properties.of().mapColor(MapColor.PLANT).noCollission().instabreak().sound(SoundType.MOSS_CARPET).offsetType(BlockBehaviour.OffsetType.XZ)));
    public static final Block WHITE_FLOWER_CARPET = registerBlock("white_flower_carpet",
            new FlowerCarpetBlock(BlockBehaviour.Properties.of().mapColor(MapColor.PLANT).noCollission().instabreak().sound(SoundType.MOSS_CARPET).offsetType(BlockBehaviour.OffsetType.XZ)));

    // --- Сноп пшеницы ---
    public static final Block WHEAT_SHEAF = registerBlock("wheat_sheaf",
            new GroundPlantBlock(Block.box(3.0D, 0.0D, 3.0D, 13.0D, 14.0D, 13.0D),
                    BlockBehaviour.Properties.of().mapColor(MapColor.PLANT).noCollission().instabreak().sound(SoundType.GRASS)));

    // --- Упавшие брёвна и полублок из бревна ---
    public static final Block FALLEN_OAK_LOG = registerBlock("fallen_oak_log",
            new FallenLogBlock(BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(2.0F).sound(SoundType.WOOD)));
    public static final Block FALLEN_OAK_LOG_LEAFY = registerBlock("fallen_oak_log_leafy",
            new FallenLogBlock(BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(2.0F).sound(SoundType.WOOD)));
    public static final Block OAK_LOG_SLAB = registerBlock("oak_log_slab",
            new SlabBlock(BlockBehaviour.Properties.of().mapColor(MapColor.WOOD).strength(2.0F).sound(SoundType.WOOD)));

    // --- Листва с яблоками ---
    public static final Block APPLE_OAK_LEAVES = registerBlock("apple_oak_leaves",
            new AppleOakLeavesBlock(BlockBehaviour.Properties.of().mapColor(MapColor.PLANT).strength(0.2F)
                    .sound(SoundType.GRASS).noOcclusion()
                    .isSuffocating((state, level, pos) -> false)
                    .isViewBlocking((state, level, pos) -> false)));

    // --- Корневая земля: полный куб у корней деревьев (по примеру ванильной rooted dirt) ---
    public static final Block OAK_ROOTS = registerBlock("oak_roots",
            new OakRootsBlock(BlockBehaviour.Properties.of().mapColor(MapColor.DIRT).strength(0.5F).sound(SoundType.ROOTS)));

    // --- Зелёные кустики (cross, запечённый цвет — без biome-tint, в отличие от трав) ---
    public static final Block LEAFY_SHRUB = registerBlock("leafy_shrub",
            new TallGrassBlock(grassPlantProperties()));
    public static final Block WILD_SHRUB = registerBlock("wild_shrub",
            new TallGrassBlock(grassPlantProperties()));

    // =====================================================================
    // Волна 8: «обжитая» равнина — притоптанная земля, цветы, куст, опад
    // =====================================================================

    /**
     * Притоптанная земля: куб (cube_bottom_top: top/side свои, bottom — ванильная dirt).
     * Звук GRASS — блок заменяет травяной блок и остаётся «землёй с травой»;
     * прочность 0.55 (между dirt 0.5 и grass_block 0.6), копается лопатой.
     */
    public static final Block TRAMPLED_DIRT = registerBlock("trampled_dirt",
            new Block(BlockBehaviour.Properties.of().mapColor(MapColor.DIRT).strength(0.55F).sound(SoundType.GRASS)));

    /** Земля с цветами: куб, «достаточно дефолтная, только с цветочками». */
    public static final Block FLOWERING_DIRT = registerBlock("flowering_dirt",
            new Block(BlockBehaviour.Properties.of().mapColor(MapColor.GRASS).strength(0.6F).sound(SoundType.GRASS)));

    /** Лютик: жёлтый цветок (cross), эффект насыщенности 4 с. */
    public static final Block BUTTERCUP = registerBlock("buttercup",
            new FlowerBlock(MobEffects.SATURATION, 4, grassPlantProperties()));

    /**
     * Куст с ягодами равнин: по образцу ванильного sweet_berry_bush (age 0-3, рост на
     * random tick, сбор 1-2 ягод на age 2-3). Без offset (у ванильного куста нет),
     * звук SWEET_BERRY_BUSH, randomTicks обязателен для роста.
     */
    public static final Block PLAINS_BERRY_BUSH = registerBlock("plains_berry_bush",
            new PlainsBerryBushBlock(BlockBehaviour.Properties.of().mapColor(MapColor.PLANT).noCollission()
                    .randomTicks().strength(0.4F).sound(SoundType.SWEET_BERRY_BUSH)));

    /** Взрослый куст без ягод (декоративный вариант ягодного куста). */
    public static final Block PLAINS_BUSH = registerBlock("plains_bush",
            new GroundPlantBlock(Block.box(2.0D, 0.0D, 2.0D, 14.0D, 13.0D, 14.0D),
                    BlockBehaviour.Properties.of().mapColor(MapColor.PLANT).noCollission()
                            .instabreak().sound(SoundType.GRASS).offsetType(BlockBehaviour.OffsetType.XZ)));

    /** Дубовый опад: плоский слой 1px (как moss carpet, но тоньше), опора — только грунт. */
    public static final Block OAK_LEAF_LITTER = registerBlock("oak_leaf_litter",
            new OakLeafLitterBlock(BlockBehaviour.Properties.of().mapColor(MapColor.PLANT).noCollission()
                    .instabreak().sound(SoundType.GRASS)));

    /** Мелкие камешки: плоский слой 2px, опора — грунт/гравий/камень, звук GRAVEL. */
    public static final Block PEBBLES = registerBlock("pebbles",
            new PebblesBlock(BlockBehaviour.Properties.of().mapColor(MapColor.STONE).noCollission()
                    .instabreak().sound(SoundType.GRAVEL)));

    /**
     * Примятая трава: низкий крест (shape 2..14 x 0..6), запечённый приглушённо-зелёный
     * цвет (#6E8F4A диапазон, БЕЗ biome-tint), offset XZ, replaceable.
     */
    public static final Block TRAMPLED_GRASS = registerBlock("trampled_grass",
            new GroundPlantBlock(Block.box(2.0D, 0.0D, 2.0D, 14.0D, 6.0D, 14.0D), grassPlantProperties()));

    private static BlockBehaviour.Properties grassPlantProperties() {
        return BlockBehaviour.Properties.of().mapColor(MapColor.PLANT).noCollission().instabreak()
                .sound(SoundType.GRASS).offsetType(BlockBehaviour.OffsetType.XZ);
    }

    private static Block registerBlock(String name, Block block) {
        return Registry.register(BuiltInRegistries.BLOCK, new net.minecraft.resources.ResourceLocation(BetterBiomesMod.MOD_ID, name), block);
    }

    public static void register() {
        // Статическая инициализация блоков происходит при обращении к классу.
    }
}
