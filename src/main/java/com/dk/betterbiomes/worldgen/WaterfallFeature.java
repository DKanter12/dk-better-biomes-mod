package com.dk.betterbiomes.worldgen;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.feature.Feature;
import net.minecraft.world.level.levelgen.feature.FeaturePlaceContext;
import net.minecraft.world.level.levelgen.feature.configurations.FeatureConfiguration;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Set;

/**
 * Волна 12 (ЗАДАЧА А): естественный водопад на горном уступе.
 *
 * <p>Поиск точки (origin ставится placement'ом на heightmap {@code WORLD_SURFACE_WG}):
 * <ol>
 *     <li>колонка origin — кромка уступа: сам origin это воздух над верхним блоком
 *         (вершина плато), верхний блок не жидкость;</li>
 *     <li>проба по 4 сторонам света: соседняя колонка ниже на {@code fall} блоков,
 *         {@code min_fall <= fall <= max_fall}; её верхний блок stone-подобный
 *         (stone/andesite/diorite/granite/deepslate), а над ним воздух (подножье
 *         не затоплено и не засыпано);</li>
 *     <li>ширина фронта {@code 1..width}: пробы вдоль кромки (перпендикуляр к падению) —
 *         кромка той же высоты, подножье той же высоты (плоская площадка у подножья),
 *         те же stone-условия. Не прошли — струя уже.</li>
 * </ol>
 *
 * <p>Постановка (всё — water source, level 0; ванильная физика сама дотечёт и растечётся):
 * <ul>
 *     <li>источник на кромке уступа (над плато) — «голова» водопада;</li>
 *     <li>вертикальный столб источников вниз по лицу уступа до подножья
 *         (fall distance ограничен {@code max_fall} ещё на этапе отбора);</li>
 *     <li>у подножья бассейн 3x3 или 5x5 глубиной 1-2: вода выкапывается в грунте,
 *         низкие места дна/берега подсыпаются камнем подножья, по контуру
 *         (chebyshev == rw+1) низкий берег поднимается камнем до уровня воды —
 *         сдерживающая бровка, чтобы источник не растекался бесконечно
 *         мимо бассейна.</li>
 * </ul>
 *
 * <p>Зарегистрирован как {@code betterbiomes:waterfall} (см. {@link ModConfiguredFeatures});
 * JSON configured feature:
 * <pre>{@code
 * {
 *     "type": "betterbiomes:waterfall",
 *     "config": { "min_fall": 4, "max_fall": 24, "width": 3 }
 * }
 * }</pre>
 */
public class WaterfallFeature extends Feature<WaterfallFeature.WaterfallConfig> {

    public static final WaterfallFeature INSTANCE = new WaterfallFeature(WaterfallConfig.CODEC);

    /** Верх подножья обязан быть «скальным» — водопад льётся с каменного уступа.
     *  После волны 12 крутые склоны несут гравийные осыпи и коббл — это тоже скала. */
    private static final Set<Block> STONE_LIKE = Set.of(
            Blocks.STONE, Blocks.ANDESITE, Blocks.DIORITE, Blocks.GRANITE, Blocks.DEEPSLATE,
            Blocks.GRAVEL, Blocks.COBBLESTONE, Blocks.SMOOTH_BASALT, Blocks.BLACKSTONE);

    private static final BlockState WATER = Blocks.WATER.defaultBlockState();

    public WaterfallFeature(Codec<WaterfallConfig> codec) {
        super(codec);
    }

    @Override
    public boolean place(FeaturePlaceContext<WaterfallConfig> context) {
        WorldGenLevel level = context.level();
        BlockPos origin = context.origin();
        RandomSource random = context.random();
        WaterfallConfig config = context.config();

        // Кромка уступа: origin — воздух над верхним блоком плато (heightmap-позиция).
        int h0 = origin.getY();
        if (!level.getBlockState(origin).isAir()) {
            return false;
        }
        BlockState edgeTop = stateAt(level, origin.getX(), h0 - 1, origin.getZ());
        if (edgeTop.isAir() || !edgeTop.getFluidState().isEmpty()) {
            return false; // вершина плато не должна быть водой/лавой
        }
        // Скальность проверяется ПОСЛЕ выбора подножья: вода течёт по стене обрыва —
        // это грань колонки origin от h1 до h0-1; дёрн на самой кромке допустим
        // (луговые плато), но в толще стены обязан быть камень/гравий осыпи.

        List<Direction> directions = new ArrayList<>(List.of(
                Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST));
        // RandomSource не java.util.Random — тасуем Фишером-Йетсом сами
        for (int i = directions.size() - 1; i > 0; i--) {
            Collections.swap(directions, i, random.nextInt(i + 1));
        }

        for (Direction dir : directions) {
            int lx = origin.getX() + dir.getStepX();
            int lz = origin.getZ() + dir.getStepZ();
            int h1 = level.getHeight(Heightmap.Types.WORLD_SURFACE_WG, lx, lz);
            if (!acceptFoot(level, lx, lz, h0, h1, config)) {
                continue;
            }
            if (!rockyWall(level, origin.getX(), origin.getZ(), h1, h0)) {
                continue;
            }
            BlockState footTop = stateAt(level, lx, h1 - 1, lz);

            // Ширина фронта 1..width: пробы вдоль кромки, перпендикуляр падению.
            List<int[]> strands = new ArrayList<>(); // {edgeX, edgeZ, landX, landZ}
            strands.add(new int[]{origin.getX(), origin.getZ(), lx, lz});
            Direction perp = dir.getClockWise();
            int acceptedRight = 0;
            int acceptedLeft = 0;
            int[] sideOrder = {1, -1, 1, -1};
            for (int i = 0; i < sideOrder.length && strands.size() < config.width(); i++) {
                int side = sideOrder[i];
                int k = (side > 0 ? acceptedRight : acceptedLeft) + 1; // только смежная струя
                int ex = origin.getX() + perp.getStepX() * side * k;
                int ez = origin.getZ() + perp.getStepZ() * side * k;
                int sx = lx + perp.getStepX() * side * k;
                int sz = lz + perp.getStepZ() * side * k;
                // кромка той же высоты, подножье той же высоты (плоская площадка)
                if (level.getHeight(Heightmap.Types.WORLD_SURFACE_WG, ex, ez) != h0
                        || level.getHeight(Heightmap.Types.WORLD_SURFACE_WG, sx, sz) != h1
                        || !acceptFoot(level, sx, sz, h0, h1, config)) {
                    continue;
                }
                strands.add(new int[]{ex, ez, sx, sz});
                if (side > 0) {
                    acceptedRight = k;
                } else {
                    acceptedLeft = k;
                }
            }

            placeWaterfall(level, random, strands, h0, h1, footTop);
            return true;
        }
        return false;
    }

    /**
     * Проверка подножья: перепад в [min_fall, max_fall], верх stone-подобный,
     * над верхом воздух (не вода «уже» и не засыпано).
     */
    private static boolean acceptFoot(WorldGenLevel level, int x, int z, int h0, int h1,
                                      WaterfallConfig config) {
        int fall = h0 - h1;
        if (fall < config.minFall() || fall > config.maxFall()) {
            return false;
        }
        // Подножье — любая твёрдая земля (бассейн выроется в ней; каменное подножье
        // требовать нельзя: долины травяные, скала — на кромке, а не внизу).
        BlockState footTop = stateAt(level, x, h1 - 1, z);
        if (footTop.isAir() || !footTop.getFluidState().isEmpty()) {
            return false;
        }
        return stateAt(level, x, h1, z).isAir();
    }

    /** Камень на стене обрыва: от подножья до кромки (дёрн сверху допустим). */
    private static boolean rockyWall(WorldGenLevel level, int x, int z, int h1, int h0) {
        for (int y = h1; y < h0; y++) {
            if (STONE_LIKE.contains(stateAt(level, x, y, z).getBlock())) {
                return true;
            }
        }
        return false;
    }

    /** BlockGetter.getBlockState принимает только BlockPos — тонкий хелпер. */
    private static BlockState stateAt(WorldGenLevel level, int x, int y, int z) {
        return level.getBlockState(new BlockPos(x, y, z));
    }

    /**
     * Постановка: сначала бассейн (чтобы столбы падали уже в воду), потом source на
     * кромке и вертикальные столбы источников вдоль лица уступа.
     */
    private static void placeWaterfall(WorldGenLevel level, RandomSource random,
                                       List<int[]> strands, int h0, int h1, BlockState footTop) {
        int[] main = strands.get(0);
        int cx = main[2];
        int cz = main[3];
        int waterLevel = h1 - 1; // верхний блок воды бассейна = прежний верх подножья
        int rw = Math.max(1 + random.nextInt(2), strands.size() - 1); // 3x3 или 5x5, но все струи внутри
        int depth = 1 + random.nextInt(2);
        int floorLevel = waterLevel - depth + 1;

        for (int dx = -(rw + 1); dx <= rw + 1; dx++) {
            for (int dz = -(rw + 1); dz <= rw + 1; dz++) {
                int cheb = Math.max(Math.abs(dx), Math.abs(dz));
                if (cheb > rw + 1) {
                    continue;
                }
                int x = cx + dx;
                int z = cz + dz;
                int topY = level.getHeight(Heightmap.Types.WORLD_SURFACE_WG, x, z) - 1;
                if (cheb == rw + 1) {
                    // сдерживающая бровка: низкий берег поднять камнем до уровня воды
                    for (int y = topY + 1; y <= waterLevel; y++) {
                        level.setBlock(new BlockPos(x, y, z), footTop, 3);
                    }
                    continue;
                }
                if (topY > waterLevel) {
                    if (topY - waterLevel > 2) {
                        continue; // естественная скальная стена у бассейна — не копаем
                    }
                    for (int y = waterLevel + 1; y <= topY; y++) {
                        level.setBlock(new BlockPos(x, y, z), Blocks.AIR.defaultBlockState(), 3);
                    }
                } else {
                    // дно ниже уровня бассейна — подсыпать камень, иначе вода утечёт
                    for (int y = topY + 1; y <= floorLevel - 1; y++) {
                        level.setBlock(new BlockPos(x, y, z), footTop, 3);
                    }
                }
                for (int y = floorLevel; y <= waterLevel; y++) {
                    level.setBlock(new BlockPos(x, y, z), WATER, 3);
                }
            }
        }

        for (int[] strand : strands) {
            // источник на кромке уступа («голова»)
            level.setBlock(new BlockPos(strand[0], h0, strand[1]), WATER, 3);
            // вертикальный столб water source блоков вниз до подножья
            for (int y = h1; y <= h0; y++) {
                level.setBlock(new BlockPos(strand[2], y, strand[3]), WATER, 3);
            }
        }
    }

    /**
     * Конфигурация водопада.
     *
     * @param minFall минимальный перепад уступа (блоков)
     * @param maxFall максимальный перепад уступа (блоков) — ограничивает fall distance
     * @param width   максимальная ширина фронта водопада (1..3)
     */
    public record WaterfallConfig(int minFall, int maxFall, int width) implements FeatureConfiguration {

        public static final Codec<WaterfallConfig> CODEC = RecordCodecBuilder.create(instance ->
                instance.group(
                        Codec.intRange(1, 32).fieldOf("min_fall").forGetter(WaterfallConfig::minFall),
                        Codec.intRange(1, 64).fieldOf("max_fall").forGetter(WaterfallConfig::maxFall),
                        Codec.intRange(1, 3).fieldOf("width").forGetter(WaterfallConfig::width)
                ).apply(instance, WaterfallConfig::new));
    }
}
