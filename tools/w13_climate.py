#!/usr/bin/env python3
"""Волна 13: генератор climate-списка оверворлда (dimension override).

Прямой порт net.minecraft.world.level.biome.OverworldBiomeBuilder (декомпилат
vineflower: tools/w13_vanilla/decomp/...) в Python. Генерирует ТОЧНУЮ ванильную
параметр-лист multi_noise (~660 точек), затем применяет патч волны 13:

  1. вытесняемым ванильным точкам ставится offset=EPS (0.01) — они проигрывают
     нашим точкам (offset=0) внутри наших диапазонов, но сохраняются вне их;
  2. наши 4 биома вставляются точками в конце списка (x2: depth 0 и depth 1,
     как ванильный addSurfaceBiome).

ВАЖНО: в 1.20.1 реестр multi_noise_biome_source_parameter_list принимает ТОЛЬКО
"preset" (MultiNoiseBiomeSourceParameterList.DIRECT_CODEC — поле preset, без
варианта "parameters"), поэтому климат правится через оверрайд
data/minecraft/dimension/overworld.json (biome_source.type=multi_noise c inline
"biomes" — MultiNoiseBiomeSource.CODEC = mapEither(DIRECT_CODEC"biomes",
PRESET_CODEC"preset")). Механизм тот же, что использует Terralith.

Запуск:
  python tools/w13_climate.py --replica   # чистая ваниль (проверка порта)
  python tools/w13_climate.py             # ваниль + патч волны 13 (в src/)
  python tools/w13_climate.py --stats     # только статистика по списку
"""
import argparse
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIM = os.path.join(BASE, "src", "main", "resources", "data", "minecraft",
                       "dimension", "overworld.json")
OUT_REPLICA = os.path.join(BASE, "tools", "w13_vanilla", "replica_dimension.json")

EPS = 0.01  # offset вытесняемых ванильных точек (fitness-штраф 100^2=10000)

# ---------------------------------------------------------------------------
# Литералы — ТОЧНО как в Java-источнике (float32; JSON-парсер игры квантует
# их той же формулой (long)(f*10000F), что и код-пресет).
# ---------------------------------------------------------------------------
FULL = (-1.0, 1.0)
TEMPERATURES = [(-1.0, -0.45), (-0.45, -0.15), (-0.15, 0.2), (0.2, 0.55), (0.55, 1.0)]
HUMIDITIES = [(-1.0, -0.35), (-0.35, -0.1), (-0.1, 0.1), (0.1, 0.3), (0.3, 1.0)]
EROSIONS = [(-1.0, -0.78), (-0.78, -0.375), (-0.375, -0.2225), (-0.2225, 0.05),
            (0.05, 0.45), (0.45, 0.55), (0.55, 1.0)]
FROZEN_RANGE = TEMPERATURES[0]
UNFROZEN_RANGE = (TEMPERATURES[1][0], TEMPERATURES[4][1])          # (-0.45, 1.0)
MUSHROOM_C = (-1.2, -1.05)
DEEP_OCEAN_C = (-1.05, -0.455)
OCEAN_C = (-0.455, -0.19)
COAST_C = (-0.19, -0.11)
INLAND_C = (-0.11, 0.55)
NEAR_INLAND_C = (-0.11, 0.03)
MID_INLAND_C = (0.03, 0.3)
FAR_INLAND_C = (0.3, 1.0)


def span2(a, b):
    """Climate.Parameter.span(Parameter, Parameter) -> (a.min, b.max)."""
    return (a[0], b[1])


E0E1 = span2(EROSIONS[0], EROSIONS[1])     # (-1.0, -0.375)
E2E3 = span2(EROSIONS[2], EROSIONS[3])     # (-0.375, 0.05)
E0E2 = span2(EROSIONS[0], EROSIONS[2])     # (-1.0, -0.2225)
E2E5 = span2(EROSIONS[2], EROSIONS[5])     # (-0.375, 0.55)
COAST_FAR = span2(COAST_C, FAR_INLAND_C)      # (-0.19, 1.0)
COAST_NEAR = span2(COAST_C, NEAR_INLAND_C)    # (-0.19, 0.03)
NEAR_FAR = span2(NEAR_INLAND_C, FAR_INLAND_C)  # (-0.11, 1.0)
MID_FAR = span2(MID_INLAND_C, FAR_INLAND_C)    # (0.03, 1.0)
INLAND_FAR = span2(INLAND_C, FAR_INLAND_C)     # (-0.11, 1.0)

OCEANS = [
    ["deep_frozen_ocean", "deep_cold_ocean", "deep_ocean", "deep_lukewarm_ocean", "warm_ocean"],
    ["frozen_ocean", "cold_ocean", "ocean", "lukewarm_ocean", "warm_ocean"],
]
MIDDLE_BIOMES = [
    ["snowy_plains", "snowy_plains", "snowy_plains", "snowy_taiga", "taiga"],
    ["plains", "plains", "forest", "taiga", "old_growth_spruce_taiga"],
    ["flower_forest", "plains", "forest", "birch_forest", "dark_forest"],
    ["savanna", "savanna", "forest", "jungle", "jungle"],
    ["desert", "desert", "desert", "desert", "desert"],
]
MIDDLE_BIOMES_VARIANT = [
    ["ice_spikes", None, "snowy_taiga", None, None],
    [None, None, None, None, "old_growth_pine_taiga"],
    ["sunflower_plains", None, None, "old_growth_birch_forest", None],
    [None, None, "plains", "sparse_jungle", "bamboo_jungle"],
    [None, None, None, None, None],
]
PLATEAU_BIOMES = [
    ["snowy_plains", "snowy_plains", "snowy_plains", "snowy_taiga", "snowy_taiga"],
    ["meadow", "meadow", "forest", "taiga", "old_growth_spruce_taiga"],
    ["meadow", "meadow", "meadow", "meadow", "dark_forest"],
    ["savanna_plateau", "savanna_plateau", "forest", "forest", "jungle"],
    ["badlands", "badlands", "badlands", "wooded_badlands", "wooded_badlands"],
]
PLATEAU_BIOMES_VARIANT = [
    ["ice_spikes", None, None, None, None],
    ["cherry_grove", None, "meadow", "meadow", "old_growth_pine_taiga"],
    ["cherry_grove", "cherry_grove", "forest", "birch_forest", None],
    [None, None, None, None, None],
    ["eroded_badlands", "eroded_badlands", None, None, None],
]
SHATTERED_BIOMES = [
    ["windswept_gravelly_hills", "windswept_gravelly_hills", "windswept_hills", "windswept_forest", "windswept_forest"],
    ["windswept_gravelly_hills", "windswept_gravelly_hills", "windswept_hills", "windswept_forest", "windswept_forest"],
    ["windswept_hills", "windswept_hills", "windswept_hills", "windswept_forest", "windswept_forest"],
    [None, None, None, None, None],
    [None, None, None, None, None],
]


def neg(w):
    """Java: parameter.max() < 0 (weirdness-срез отрицательный)."""
    return w[1] < 0


class OverworldBiomeBuilder:
    def __init__(self):
        self.out = []

    def add_surface(self, t, h, c, e, w, offset, biome):
        """addSurfaceBiome: две точки — depth 0.0 и depth 1.0."""
        for d in (0.0, 1.0):
            self.out.append({"t": t, "h": h, "c": c, "e": e, "d": (d, d),
                             "w": w, "offset": offset, "biome": biome})

    # ---------------------------------------------------------------- pickers
    def pick_middle(self, i, j, w):
        if neg(w):
            return MIDDLE_BIOMES[i][j]
        v = MIDDLE_BIOMES_VARIANT[i][j]
        return v if v is not None else MIDDLE_BIOMES[i][j]

    def pick_middle_or_badlands_if_hot(self, i, j, w):
        return self.pick_badlands(j, w) if i == 4 else self.pick_middle(i, j, w)

    def pick_middle_or_badlands_if_hot_or_slope_if_cold(self, i, j, w):
        if i == 0:
            return self.pick_slope(i, j, w)
        return self.pick_middle_or_badlands_if_hot(i, j, w)

    def maybe_pick_windswept_savanna(self, i, j, w, fallback):
        if i > 1 and j < 4 and not neg(w):
            return "windswept_savanna"
        return fallback

    def pick_shattered_coast(self, i, j, w):
        r = self.pick_middle(i, j, w) if not neg(w) else self.pick_beach(i, j)
        return self.maybe_pick_windswept_savanna(i, j, w, r)

    def pick_beach(self, i, j):
        if i == 0:
            return "snowy_beach"
        return "desert" if i == 4 else "beach"

    def pick_badlands(self, j, w):
        if j < 2:
            return "badlands" if neg(w) else "eroded_badlands"
        return "badlands" if j < 3 else "wooded_badlands"

    def pick_plateau(self, i, j, w):
        if not neg(w):
            v = PLATEAU_BIOMES_VARIANT[i][j]
            if v is not None:
                return v
        return PLATEAU_BIOMES[i][j]

    def pick_peak(self, i, j, w):
        if i <= 2:
            return "jagged_peaks" if neg(w) else "frozen_peaks"
        if i == 3:
            return "stony_peaks"
        return self.pick_badlands(j, w)

    def pick_slope(self, i, j, w):
        if i >= 3:
            return self.pick_plateau(i, j, w)
        return "snowy_slopes" if j <= 1 else "grove"

    def pick_shattered(self, i, j, w):
        r = SHATTERED_BIOMES[i][j]
        return r if r is not None else self.pick_middle(i, j, w)

    # ----------------------------------------------------------------- slices
    def add_off_coast(self):
        self.add_surface(FULL, FULL, MUSHROOM_C, FULL, FULL, 0.0, "mushroom_fields")
        for i, t in enumerate(TEMPERATURES):
            self.add_surface(t, FULL, DEEP_OCEAN_C, FULL, FULL, 0.0, OCEANS[0][i])
            self.add_surface(t, FULL, OCEAN_C, FULL, FULL, 0.0, OCEANS[1][i])

    def add_inland(self):
        self.add_mid_slice((-1.0, -0.93333334))
        self.add_high_slice((-0.93333334, -0.7666667))
        self.add_peaks((-0.7666667, -0.56666666))
        self.add_high_slice((-0.56666666, -0.4))
        self.add_mid_slice((-0.4, -0.26666668))
        self.add_low_slice((-0.26666668, -0.05))
        self.add_valleys((-0.05, 0.05))
        self.add_low_slice((0.05, 0.26666668))
        self.add_mid_slice((0.26666668, 0.4))
        self.add_high_slice((0.4, 0.56666666))
        self.add_peaks((0.56666666, 0.7666667))
        self.add_high_slice((0.7666667, 0.93333334))
        self.add_mid_slice((0.93333334, 1.0))

    def add_peaks(self, w):
        for i, t in enumerate(TEMPERATURES):
            for j, h in enumerate(HUMIDITIES):
                mid = self.pick_middle(i, j, w)
                mid_hot = self.pick_middle_or_badlands_if_hot(i, j, w)
                mid_hot_slope_cold = self.pick_middle_or_badlands_if_hot_or_slope_if_cold(i, j, w)
                plateau = self.pick_plateau(i, j, w)
                shattered = self.pick_shattered(i, j, w)
                savanna = self.maybe_pick_windswept_savanna(i, j, w, shattered)
                peak = self.pick_peak(i, j, w)
                self.add_surface(t, h, COAST_FAR, EROSIONS[0], w, 0.0, peak)
                self.add_surface(t, h, COAST_NEAR, EROSIONS[1], w, 0.0, mid_hot_slope_cold)
                self.add_surface(t, h, MID_FAR, EROSIONS[1], w, 0.0, peak)
                self.add_surface(t, h, COAST_NEAR, E2E3, w, 0.0, mid)
                self.add_surface(t, h, MID_FAR, EROSIONS[2], w, 0.0, plateau)
                self.add_surface(t, h, MID_INLAND_C, EROSIONS[3], w, 0.0, mid_hot)
                self.add_surface(t, h, FAR_INLAND_C, EROSIONS[3], w, 0.0, plateau)
                self.add_surface(t, h, COAST_FAR, EROSIONS[4], w, 0.0, mid)
                self.add_surface(t, h, COAST_NEAR, EROSIONS[5], w, 0.0, savanna)
                self.add_surface(t, h, MID_FAR, EROSIONS[5], w, 0.0, shattered)
                self.add_surface(t, h, COAST_FAR, EROSIONS[6], w, 0.0, mid)

    def add_high_slice(self, w):
        for i, t in enumerate(TEMPERATURES):
            for j, h in enumerate(HUMIDITIES):
                mid = self.pick_middle(i, j, w)
                mid_hot = self.pick_middle_or_badlands_if_hot(i, j, w)
                mid_hot_slope_cold = self.pick_middle_or_badlands_if_hot_or_slope_if_cold(i, j, w)
                plateau = self.pick_plateau(i, j, w)
                shattered = self.pick_shattered(i, j, w)
                savanna = self.maybe_pick_windswept_savanna(i, j, w, mid)   # ВАЖНО: fallback=mid (resourceKey)
                slope = self.pick_slope(i, j, w)
                peak = self.pick_peak(i, j, w)
                self.add_surface(t, h, COAST_C, E0E1, w, 0.0, mid)
                self.add_surface(t, h, NEAR_INLAND_C, EROSIONS[0], w, 0.0, slope)
                self.add_surface(t, h, MID_FAR, EROSIONS[0], w, 0.0, peak)
                self.add_surface(t, h, NEAR_INLAND_C, EROSIONS[1], w, 0.0, mid_hot_slope_cold)
                self.add_surface(t, h, MID_FAR, EROSIONS[1], w, 0.0, slope)
                self.add_surface(t, h, COAST_NEAR, E2E3, w, 0.0, mid)
                self.add_surface(t, h, MID_FAR, EROSIONS[2], w, 0.0, plateau)
                self.add_surface(t, h, MID_INLAND_C, EROSIONS[3], w, 0.0, mid_hot)
                self.add_surface(t, h, FAR_INLAND_C, EROSIONS[3], w, 0.0, plateau)
                self.add_surface(t, h, COAST_FAR, EROSIONS[4], w, 0.0, mid)
                self.add_surface(t, h, COAST_NEAR, EROSIONS[5], w, 0.0, savanna)
                self.add_surface(t, h, MID_FAR, EROSIONS[5], w, 0.0, shattered)
                self.add_surface(t, h, COAST_FAR, EROSIONS[6], w, 0.0, mid)

    def add_mid_slice(self, w):
        self.add_surface(FULL, FULL, COAST_C, E0E2, w, 0.0, "stony_shore")
        self.add_surface(span2(TEMPERATURES[1], TEMPERATURES[2]), FULL, NEAR_FAR, EROSIONS[6], w, 0.0, "swamp")
        self.add_surface(span2(TEMPERATURES[3], TEMPERATURES[4]), FULL, NEAR_FAR, EROSIONS[6], w, 0.0, "mangrove_swamp")
        for i, t in enumerate(TEMPERATURES):
            for j, h in enumerate(HUMIDITIES):
                mid = self.pick_middle(i, j, w)
                mid_hot = self.pick_middle_or_badlands_if_hot(i, j, w)
                mid_hot_slope_cold = self.pick_middle_or_badlands_if_hot_or_slope_if_cold(i, j, w)
                shattered = self.pick_shattered(i, j, w)
                plateau = self.pick_plateau(i, j, w)
                beach = self.pick_beach(i, j)
                savanna = self.maybe_pick_windswept_savanna(i, j, w, mid)   # fallback=mid
                shattered_coast = self.pick_shattered_coast(i, j, w)
                slope = self.pick_slope(i, j, w)
                self.add_surface(t, h, NEAR_FAR, EROSIONS[0], w, 0.0, slope)
                self.add_surface(t, h, span2(NEAR_INLAND_C, MID_INLAND_C), EROSIONS[1], w, 0.0, mid_hot_slope_cold)
                self.add_surface(t, h, FAR_INLAND_C, EROSIONS[1], w, 0.0,
                                 slope if i == 0 else plateau)
                self.add_surface(t, h, NEAR_INLAND_C, EROSIONS[2], w, 0.0, mid)
                self.add_surface(t, h, MID_INLAND_C, EROSIONS[2], w, 0.0, mid_hot)
                self.add_surface(t, h, FAR_INLAND_C, EROSIONS[2], w, 0.0, plateau)
                self.add_surface(t, h, COAST_NEAR, EROSIONS[3], w, 0.0, mid)
                self.add_surface(t, h, MID_FAR, EROSIONS[3], w, 0.0, mid_hot)
                if neg(w):
                    self.add_surface(t, h, COAST_C, EROSIONS[4], w, 0.0, beach)
                    self.add_surface(t, h, NEAR_FAR, EROSIONS[4], w, 0.0, mid)
                else:
                    self.add_surface(t, h, COAST_FAR, EROSIONS[4], w, 0.0, mid)
                self.add_surface(t, h, COAST_C, EROSIONS[5], w, 0.0, shattered_coast)
                self.add_surface(t, h, NEAR_INLAND_C, EROSIONS[5], w, 0.0, savanna)
                self.add_surface(t, h, MID_FAR, EROSIONS[5], w, 0.0, shattered)
                if neg(w):
                    self.add_surface(t, h, COAST_C, EROSIONS[6], w, 0.0, beach)
                else:
                    self.add_surface(t, h, COAST_C, EROSIONS[6], w, 0.0, mid)
                if i == 0:
                    self.add_surface(t, h, NEAR_FAR, EROSIONS[6], w, 0.0, mid)

    def add_low_slice(self, w):
        self.add_surface(FULL, FULL, COAST_C, E0E2, w, 0.0, "stony_shore")
        self.add_surface(span2(TEMPERATURES[1], TEMPERATURES[2]), FULL, NEAR_FAR, EROSIONS[6], w, 0.0, "swamp")
        self.add_surface(span2(TEMPERATURES[3], TEMPERATURES[4]), FULL, NEAR_FAR, EROSIONS[6], w, 0.0, "mangrove_swamp")
        for i, t in enumerate(TEMPERATURES):
            for j, h in enumerate(HUMIDITIES):
                mid = self.pick_middle(i, j, w)
                mid_hot = self.pick_middle_or_badlands_if_hot(i, j, w)
                mid_hot_slope_cold = self.pick_middle_or_badlands_if_hot_or_slope_if_cold(i, j, w)
                beach = self.pick_beach(i, j)
                savanna = self.maybe_pick_windswept_savanna(i, j, w, mid)   # fallback=mid
                shattered_coast = self.pick_shattered_coast(i, j, w)
                self.add_surface(t, h, NEAR_INLAND_C, E0E1, w, 0.0, mid_hot)
                self.add_surface(t, h, MID_FAR, E0E1, w, 0.0, mid_hot_slope_cold)
                self.add_surface(t, h, NEAR_INLAND_C, E2E3, w, 0.0, mid)
                self.add_surface(t, h, MID_FAR, E2E3, w, 0.0, mid_hot)
                self.add_surface(t, h, COAST_C, span2(EROSIONS[3], EROSIONS[4]), w, 0.0, beach)
                self.add_surface(t, h, NEAR_FAR, EROSIONS[4], w, 0.0, mid)
                self.add_surface(t, h, COAST_C, EROSIONS[5], w, 0.0, shattered_coast)
                self.add_surface(t, h, NEAR_INLAND_C, EROSIONS[5], w, 0.0, savanna)
                self.add_surface(t, h, MID_FAR, EROSIONS[5], w, 0.0, mid)
                self.add_surface(t, h, COAST_C, EROSIONS[6], w, 0.0, beach)
                if i == 0:
                    self.add_surface(t, h, NEAR_FAR, EROSIONS[6], w, 0.0, mid)

    def add_valleys(self, w):
        # здесь w=(-0.05,0.05): max>=0 -> ветка "не negative"
        self.add_surface(FROZEN_RANGE, FULL, COAST_C, E0E1, w, 0.0,
                         "stony_shore" if neg(w) else "frozen_river")
        self.add_surface(UNFROZEN_RANGE, FULL, COAST_C, E0E1, w, 0.0,
                         "stony_shore" if neg(w) else "river")
        self.add_surface(FROZEN_RANGE, FULL, NEAR_INLAND_C, E0E1, w, 0.0, "frozen_river")
        self.add_surface(UNFROZEN_RANGE, FULL, NEAR_INLAND_C, E0E1, w, 0.0, "river")
        self.add_surface(FROZEN_RANGE, FULL, COAST_FAR, E2E5, w, 0.0, "frozen_river")
        self.add_surface(UNFROZEN_RANGE, FULL, COAST_FAR, E2E5, w, 0.0, "river")
        self.add_surface(FROZEN_RANGE, FULL, COAST_C, EROSIONS[6], w, 0.0, "frozen_river")
        self.add_surface(UNFROZEN_RANGE, FULL, COAST_C, EROSIONS[6], w, 0.0, "river")
        self.add_surface(span2(TEMPERATURES[1], TEMPERATURES[2]), FULL, INLAND_FAR, EROSIONS[6], w, 0.0, "swamp")
        self.add_surface(span2(TEMPERATURES[3], TEMPERATURES[4]), FULL, INLAND_FAR, EROSIONS[6], w, 0.0, "mangrove_swamp")
        self.add_surface(FROZEN_RANGE, FULL, INLAND_FAR, EROSIONS[6], w, 0.0, "frozen_river")
        for i, t in enumerate(TEMPERATURES):
            for j, h in enumerate(HUMIDITIES):
                mid_hot = self.pick_middle_or_badlands_if_hot(i, j, w)
                self.add_surface(t, h, MID_FAR, E0E1, w, 0.0, mid_hot)

    def add_underground(self):
        # addUndergroundBiome: depth span(0.2, 0.9), одна точка
        self.out.append({"t": FULL, "h": FULL, "c": (0.8, 1.0), "e": FULL,
                         "d": (0.2, 0.9), "w": FULL, "offset": 0.0,
                         "biome": "dripstone_caves"})
        self.out.append({"t": FULL, "h": (0.7, 1.0), "c": FULL, "e": FULL,
                         "d": (0.2, 0.9), "w": FULL, "offset": 0.0,
                         "biome": "lush_caves"})
        # addBottomBiome: depth point(1.1)
        self.out.append({"t": FULL, "h": FULL, "c": FULL, "e": E0E1,
                         "d": (1.1, 1.1), "w": FULL, "offset": 0.0,
                         "biome": "deep_dark"})

    def build(self):
        self.add_off_coast()
        self.add_inland()
        self.add_underground()
        return self.out


# ---------------------------------------------------------------------------
# Патч волны 13: наши точки + EPS вытесняемым ванильным
# ---------------------------------------------------------------------------
PEAKS_POS_W = (0.56666666, 0.7666667)
PEAKS_NEG_W = (-0.7666667, -0.56666666)
HIGH_NEG_W = (-0.56666666, -0.4)
HIGH_POS_W = (0.4, 0.56666666)
MID_NEG_W = (-0.4, -0.26666668)
MID_POS_W = (0.26666668, 0.4)
LOW_NEG_W = (-0.26666668, -0.05)
LOW_POS_W = (0.05, 0.26666668)
OUTER_MID_NEG_W = (-1.0, -0.93333334)
OUTER_MID_POS_W = (0.93333334, 1.0)
OUTER_HIGH_NEG_W = (-0.93333334, -0.7666667)
OUTER_HIGH_POS_W = (0.7666667, 0.93333334)
J0J1 = (HUMIDITIES[0], HUMIDITIES[1])
J0J1J2 = (HUMIDITIES[0], HUMIDITIES[1], HUMIDITIES[2])
J2J3 = (HUMIDITIES[2], HUMIDITIES[3])
T1T2 = (TEMPERATURES[1], TEMPERATURES[2])
SLOPE_W_SET = (MID_POS_W, HIGH_POS_W, MID_NEG_W, HIGH_NEG_W)


def eq(a, b):
    return abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9


def patch_entries(entries):
    """Возвращает (n_eps, our_points). Мутирует entries: EPS + вставка наших."""
    n_eps = 0

    def mark(pred):
        nonlocal n_eps
        for en in entries:
            if pred(en) and en["offset"] == 0.0:
                en["offset"] = EPS
                n_eps += 1

    # --- PEAKS+ срез (w=[0.5667,0.7667]): E0 (широкая c) и E1 (mid..far c) ----
    # frozen_peaks T0 -> snowy_mountains; T1,T2 -> rocky_mountains
    mark(lambda en: en["biome"] == "frozen_peaks" and eq(en["w"], PEAKS_POS_W)
         and en["e"] in (EROSIONS[0], EROSIONS[1])
         and ((eq(en["e"], EROSIONS[0]) and eq(en["c"], COAST_FAR))
              or (eq(en["e"], EROSIONS[1]) and eq(en["c"], MID_FAR)))
         and en["t"] in (TEMPERATURES[0], TEMPERATURES[1], TEMPERATURES[2]))
    # stony_peaks T3 j0..j2 -> volcanic_mountains (E0 широкая c + E1 far c)
    mark(lambda en: en["biome"] == "stony_peaks" and eq(en["w"], PEAKS_POS_W)
         and ((eq(en["e"], EROSIONS[0]) and eq(en["c"], COAST_FAR))
              or (eq(en["e"], EROSIONS[1]) and eq(en["c"], MID_FAR)))
         and eq(en["t"], TEMPERATURES[3]) and en["h"] in J0J1J2)
    # --- PEAKS- срез: jagged_peaks E1 far T0..T2 -> snowy(T0)/rocky(T1,T2) -----
    mark(lambda en: en["biome"] == "jagged_peaks" and eq(en["w"], PEAKS_NEG_W)
         and eq(en["e"], EROSIONS[1]) and eq(en["c"], MID_FAR)
         and en["t"] in (TEMPERATURES[0], TEMPERATURES[1], TEMPERATURES[2]))
    # --- tie-guard iter4: jagged T0 peaks- E0 (широкая c) — внутри snowy-X бокса
    mark(lambda en: en["biome"] == "jagged_peaks" and eq(en["w"], PEAKS_NEG_W)
         and eq(en["e"], EROSIONS[0]) and eq(en["c"], COAST_FAR)
         and eq(en["t"], TEMPERATURES[0]))
    # --- tie-guard iter4: H3 (high-срезы E0 MID_FAR) T0 j0,j1 — внутри snowy-X
    mark(lambda en: en["biome"] in ("frozen_peaks", "jagged_peaks")
         and eq(en["e"], EROSIONS[0]) and eq(en["c"], MID_FAR)
         and en["w"] in (HIGH_POS_W, HIGH_NEG_W, OUTER_HIGH_NEG_W, OUTER_HIGH_POS_W)
         and eq(en["t"], TEMPERATURES[0]) and en["h"] in J0J1)
    # --- tie-guard iter4: L1 (NEAR E0E1 low±) T0 j0,j1 — внутри snowy-X бокса;
    # w- слот = snowy_plains, w+ вариант j0 = ice_spikes
    mark(lambda en: en["biome"] in ("snowy_plains", "ice_spikes")
         and eq(en["c"], NEAR_INLAND_C)
         and eq(en["e"], E0E1) and en["w"] in (LOW_POS_W, LOW_NEG_W)
         and eq(en["t"], TEMPERATURES[0]) and en["h"] in J0J1)
    # --- SLOPES: ВСЕ snowy_slopes T0 j0,j1 -> snowy_mountains (iter4) ----------
    # слоты: M1/M2/M3 (mid±,w1,w13), H2/H4/H5 (high4), L1/L2 (low±), P2 (peaks±)
    mark(lambda en: en["biome"] == "snowy_slopes" and eq(en["t"], TEMPERATURES[0])
         and en["h"] in J0J1)
    # --- jagged_peaks E0 peaks- far inland -> rocky_mountains (iter4) ----------
    mark(lambda en: en["biome"] == "jagged_peaks" and eq(en["w"], PEAKS_NEG_W)
         and eq(en["e"], EROSIONS[0]) and eq(en["c"], COAST_FAR)
         and en["t"] in T1T2)
    # --- PLATEAU E2 (meadow) -> green_mountains --------------------------------
    # w-: high- MID_FAR (H7) + mid- FAR (M6), сухие j0,j1 (T1,T2) и мокрые j2,j3 (T2)
    mark(lambda en: en["biome"] == "meadow" and eq(en["e"], EROSIONS[2])
         and ((eq(en["w"], HIGH_NEG_W) and eq(en["c"], MID_FAR))
              or (eq(en["w"], MID_NEG_W) and eq(en["c"], FAR_INLAND_C)))
         and en["t"] in T1T2 and en["h"] in J0J1)
    mark(lambda en: en["biome"] == "meadow" and eq(en["e"], EROSIONS[2])
         and ((eq(en["w"], HIGH_NEG_W) and eq(en["c"], MID_FAR))
              or (eq(en["w"], MID_NEG_W) and eq(en["c"], FAR_INLAND_C)))
         and eq(en["t"], TEMPERATURES[2]) and en["h"] in J2J3)
    # w+: high+ MID_FAR (i1 j2,j3 = meadow-вариант) + mid+ FAR (i1 j2,j3)
    mark(lambda en: en["biome"] == "meadow" and eq(en["e"], EROSIONS[2])
         and ((eq(en["w"], HIGH_POS_W) and eq(en["c"], MID_FAR))
              or (eq(en["w"], MID_POS_W) and eq(en["c"], FAR_INLAND_C)))
         and eq(en["t"], TEMPERATURES[1]) and en["h"] in J2J3)
    # --- PLATEAU E3 far (H9 high-) -> green_mountains ---------------------------
    mark(lambda en: en["biome"] == "meadow" and eq(en["e"], EROSIONS[3])
         and eq(en["c"], FAR_INLAND_C) and eq(en["w"], HIGH_NEG_W)
         and en["t"] in T1T2 and en["h"] in J0J1)
    mark(lambda en: en["biome"] == "meadow" and eq(en["e"], EROSIONS[3])
         and eq(en["c"], FAR_INLAND_C) and eq(en["w"], HIGH_NEG_W)
         and eq(en["t"], TEMPERATURES[2]) and en["h"] in J2J3)
    # --- MIDDLE E2 mid-inland (M5 mid±) -> green_mountains ----------------------
    # i1j0,i1j1,i2j1 = plains; i2j0 = flower_forest (w-) / sunflower_plains (w+)
    mark(lambda en: en["biome"] in ("plains", "flower_forest", "sunflower_plains")
         and eq(en["e"], EROSIONS[2]) and eq(en["c"], MID_INLAND_C)
         and en["w"] in (MID_POS_W, MID_NEG_W)
         and en["t"] in T1T2 and en["h"] in J0J1)
    # --- iter4: M5 во внешних mid-срезах (w1,w13) -------------------------------
    mark(lambda en: en["biome"] in ("plains", "flower_forest", "sunflower_plains")
         and eq(en["e"], EROSIONS[2]) and eq(en["c"], MID_INLAND_C)
         and en["w"] in (OUTER_MID_NEG_W, OUTER_MID_POS_W)
         and en["t"] in T1T2 and en["h"] in J0J1)
    # --- iter4: L4 low-срезы (MID_FAR E2E3 -> middle), mid-inland часть ---------
    mark(lambda en: en["biome"] in ("plains", "flower_forest", "sunflower_plains")
         and eq(en["e"], E2E3) and eq(en["c"], MID_FAR)
         and en["w"] in (LOW_POS_W, LOW_NEG_W)
         and en["t"] in T1T2 and en["h"] in J0J1)
    # --- iter4: meadow peaks- FAR E3 (последний крупный meadow-слот) ------------
    mark(lambda en: en["biome"] == "meadow" and eq(en["e"], EROSIONS[3])
         and eq(en["c"], FAR_INLAND_C) and eq(en["w"], PEAKS_NEG_W)
         and ((en["t"] in T1T2 and en["h"] in J0J1)
              or (eq(en["t"], TEMPERATURES[2]) and en["h"] in J2J3)))

    ours = []

    def our(t, h, c, e, w, biome):
        for d in (0.0, 1.0):
            ours.append({"t": t, "h": h, "c": c, "e": e, "d": (d, d),
                         "w": w, "offset": 0.0, "biome": biome})

    SNOWY = "betterbiomes:snowy_mountains"
    ROCKY = "betterbiomes:rocky_mountains"
    GREEN = "betterbiomes:green_mountains"
    VOLC = "betterbiomes:volcanic_mountains"

    # snowy_mountains: frozen_peaks-слоты peaks+ (T0, E0+E1)
    our(TEMPERATURES[0], FULL, MID_FAR, EROSIONS[0], PEAKS_POS_W, SNOWY)
    our(TEMPERATURES[0], FULL, MID_FAR, EROSIONS[1], PEAKS_POS_W, SNOWY)
    # snowy_mountains (iter4): ВСЕ склоновые слоты T0 j0,j1 — одной точкой на
    # полуось weirdness (c=near..far, e=E0+E1, w вне valleys-среза: реки целы)
    our(TEMPERATURES[0], span2(HUMIDITIES[0], HUMIDITIES[1]), NEAR_FAR,
        E0E1, (0.05, 1.0), SNOWY)
    our(TEMPERATURES[0], span2(HUMIDITIES[0], HUMIDITIES[1]), NEAR_FAR,
        E0E1, (-1.0, -0.05), SNOWY)
    # rocky_mountains: peaks+ (T1,T2, E0+E1) + jagged-слоты peaks- (E1 far, E0 far)
    our(span2(TEMPERATURES[1], TEMPERATURES[2]), FULL, MID_FAR, EROSIONS[0],
        PEAKS_POS_W, ROCKY)
    our(span2(TEMPERATURES[1], TEMPERATURES[2]), FULL, MID_FAR, EROSIONS[1],
        PEAKS_POS_W, ROCKY)
    our(span2(TEMPERATURES[1], TEMPERATURES[2]), FULL, MID_FAR, EROSIONS[1],
        PEAKS_NEG_W, ROCKY)
    our(span2(TEMPERATURES[1], TEMPERATURES[2]), FULL, MID_FAR, EROSIONS[0],
        PEAKS_NEG_W, ROCKY)
    # green_mountains: plateau E2 (сухие j0,j1 + мокрые i2 j2,j3) w-;
    # plateau E2 w+ (i1 j2,j3); plateau E3 far w-; middle E2 mid-inland w±
    our(span2(TEMPERATURES[1], TEMPERATURES[2]),
        span2(HUMIDITIES[0], HUMIDITIES[1]), MID_FAR, EROSIONS[2], HIGH_NEG_W, GREEN)
    our(span2(TEMPERATURES[1], TEMPERATURES[2]),
        span2(HUMIDITIES[0], HUMIDITIES[1]), FAR_INLAND_C, EROSIONS[2], MID_NEG_W, GREEN)
    our(TEMPERATURES[2], span2(HUMIDITIES[2], HUMIDITIES[3]), MID_FAR,
        EROSIONS[2], HIGH_NEG_W, GREEN)
    our(TEMPERATURES[2], span2(HUMIDITIES[2], HUMIDITIES[3]), FAR_INLAND_C,
        EROSIONS[2], MID_NEG_W, GREEN)
    our(TEMPERATURES[1], span2(HUMIDITIES[2], HUMIDITIES[3]), MID_FAR,
        EROSIONS[2], HIGH_POS_W, GREEN)
    our(TEMPERATURES[1], span2(HUMIDITIES[2], HUMIDITIES[3]), FAR_INLAND_C,
        EROSIONS[2], MID_POS_W, GREEN)
    our(span2(TEMPERATURES[1], TEMPERATURES[2]),
        span2(HUMIDITIES[0], HUMIDITIES[1]), FAR_INLAND_C, EROSIONS[3], HIGH_NEG_W, GREEN)
    our(TEMPERATURES[2], span2(HUMIDITIES[2], HUMIDITIES[3]), FAR_INLAND_C,
        EROSIONS[3], HIGH_NEG_W, GREEN)
    our(span2(TEMPERATURES[1], TEMPERATURES[2]),
        span2(HUMIDITIES[0], HUMIDITIES[1]), MID_INLAND_C, EROSIONS[2], MID_POS_W, GREEN)
    our(span2(TEMPERATURES[1], TEMPERATURES[2]),
        span2(HUMIDITIES[0], HUMIDITIES[1]), MID_INLAND_C, EROSIONS[2], MID_NEG_W, GREEN)
    # iter4: M5 во внешних mid-срезах + L4 low-срезы (mid-inland часть)
    our(span2(TEMPERATURES[1], TEMPERATURES[2]),
        span2(HUMIDITIES[0], HUMIDITIES[1]), MID_INLAND_C, EROSIONS[2],
        OUTER_MID_POS_W, GREEN)
    our(span2(TEMPERATURES[1], TEMPERATURES[2]),
        span2(HUMIDITIES[0], HUMIDITIES[1]), MID_INLAND_C, EROSIONS[2],
        OUTER_MID_NEG_W, GREEN)
    our(span2(TEMPERATURES[1], TEMPERATURES[2]),
        span2(HUMIDITIES[0], HUMIDITIES[1]), MID_INLAND_C, E2E3, LOW_POS_W, GREEN)
    our(span2(TEMPERATURES[1], TEMPERATURES[2]),
        span2(HUMIDITIES[0], HUMIDITIES[1]), MID_INLAND_C, E2E3, LOW_NEG_W, GREEN)
    # iter4: последний крупный meadow-слот — peaks- far E3 (i1 j0,j1 + i2 j0..j3)
    our(span2(TEMPERATURES[1], TEMPERATURES[2]),
        span2(HUMIDITIES[0], HUMIDITIES[1]), FAR_INLAND_C, EROSIONS[3],
        PEAKS_NEG_W, GREEN)
    our(TEMPERATURES[2], span2(HUMIDITIES[2], HUMIDITIES[3]), FAR_INLAND_C,
        EROSIONS[3], PEAKS_NEG_W, GREEN)
    # volcanic_mountains: часть stony_peaks-слота peaks+ (T3, сухо j0..j2, far, E0+E1)
    our(TEMPERATURES[3], span2(HUMIDITIES[0], HUMIDITIES[2]), FAR_INLAND_C,
        EROSIONS[0], PEAKS_POS_W, VOLC)
    our(TEMPERATURES[3], span2(HUMIDITIES[0], HUMIDITIES[2]), FAR_INLAND_C,
        EROSIONS[1], PEAKS_POS_W, VOLC)

    entries.extend(ours)
    return n_eps, ours


def param_json(p):
    if abs(p[0] - p[1]) < 1e-12:
        return p[0]
    return [p[0], p[1]]


def entries_to_json_list(entries):
    out = []
    for en in entries:
        biome = en["biome"]
        if ":" not in biome:
            biome = "minecraft:" + biome
        out.append({
            "parameters": {
                "temperature": param_json(en["t"]),
                "humidity": param_json(en["h"]),
                "continentalness": param_json(en["c"]),
                "erosion": param_json(en["e"]),
                "depth": param_json(en["d"]),
                "weirdness": param_json(en["w"]),
                "offset": en["offset"],
            },
            "biome": biome,
        })
    return out


def make_dimension(entries):
    return {
        "type": "minecraft:overworld",
        "generator": {
            "type": "minecraft:noise",
            "biome_source": {
                "type": "minecraft:multi_noise",
                "biomes": entries_to_json_list(entries),
            },
            "settings": "minecraft:overworld",
        },
    }


def stats(entries):
    import collections
    bc = collections.Counter(e["biome"] for e in entries)
    print("total entries:", len(entries))
    eps = sum(1 for e in entries if e["offset"] != 0.0)
    print("entries with offset=EPS:", eps)
    ours = [b for b in bc if b.startswith("betterbiomes:")]
    print("distinct biomes:", len(bc))
    for b in sorted(ours):
        print("  OUR %-40s %d entries" % (b, bc[b]))
    # климат-объём наших точек против всего списка (грубая оценка доли)
    def vol(e):
        v = 1.0
        for k in ("t", "h", "c", "e", "w"):
            v *= (e[k][1] - e[k][0])
        return v
    tot = sum(vol(e) for e in entries if e["d"] == (0.0, 0.0))
    ourv = sum(vol(e) for e in entries if e["biome"].startswith("betterbiomes:")
               and e["d"] == (0.0, 0.0))
    print("climate-volume share (ours/total, depth=0 entries): %.3f%%"
          % (100.0 * ourv / tot))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--replica", action="store_true",
                    help="чистая ваниль в tools/w13_vanilla/replica_dimension.json")
    ap.add_argument("--stats", action="store_true", help="только статистика")
    args = ap.parse_args()

    entries = OverworldBiomeBuilder().build()
    if args.replica:
        stats(entries)
        doc = make_dimension(entries)
        with open(OUT_REPLICA, "w", encoding="utf-8") as f:
            json.dump(doc, f, indent=2)
        print("replica ->", OUT_REPLICA)
        return
    n_eps, ours = patch_entries(entries)
    print("EPS-marked vanilla entries:", n_eps, " our entries:", len(ours))
    stats(entries)
    if args.stats:
        return
    doc = make_dimension(entries)
    os.makedirs(os.path.dirname(OUT_DIM), exist_ok=True)
    with open(OUT_DIM, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2)
    print("dimension override ->", OUT_DIM)


if __name__ == "__main__":
    main()
