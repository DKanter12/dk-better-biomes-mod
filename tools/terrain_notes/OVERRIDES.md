# Волна 12 — терраин: оверрайды worldgen (OVERRIDES)

Цель (референсы игрока): длинные связанные хребты, плавные предгорья, скальные
обрывы с осыпями, широкие долины между вершинами, снежные шапки по высоте,
крупные входы пещер на склонах, ледники; разновидности: зелёные/скалистые/
снежные горы.

Источник ванили: `tools/terrain_vanilla/jar/data/minecraft/worldgen/**`
(извлечено из `minecraft-common-*.jar` в loom-cache скриптом
`tools/terrain_vanilla/extract.py` — не угадано).

Генератор оверрайдов: `tools/terrain_build/build_overrides.py`
(все числа — в `PARAMS` наверху файла; `--clean` — откат к ванили,
`--report` — эта диф-таблица). Проверка минимальности диффа:
`tools/terrain_build/verify_diff.py` (структурный диф ваниль→мы).

Комментарии в самих JSON недоступны (формат не JSON5) — весь диф и rationale
здесь. Файлы оверрайдов:

```
src/main/resources/data/minecraft/worldgen/noise_settings/overworld.json   (полная копия + 4 surface-правила)
src/main/resources/data/minecraft/worldgen/density_function/overworld/ridges.json
src/main/resources/data/minecraft/worldgen/density_function/overworld/offset.json
src/main/resources/data/minecraft/worldgen/density_function/overworld/jaggedness.json
src/main/resources/data/minecraft/worldgen/biome/{windswept_hills,windswept_gravelly_hills,
  windswept_forest,meadow,grove,snowy_slopes,jagged_peaks,frozen_peaks,stony_peaks}.json
src/main/resources/data/betterbiomes/worldgen/configured_carver/mountain_cave.json
```

НЕ трогаем: `ridges_folded.json` (его формулу дублирует Java
`PeaksAndValleys` для климата/биомов — расхождение дало бы пики в долинах),
`factor.json`, `continentalness/erosion` (масштаб континентов не меняем),
caves/* (пещерный шум ванильный), spawn_target, aquifer-функции.

---

## 1. Форма рельефа (density_function)

### 1.1 ridges.json — ДЛИННЫЕ ХРЕБТЫ

Единственная правка: частота ridge-нойзы. Меньше xz_scale → больше длина волны
→ вершины сливаются в связанные цепи вместо изолированных пиков.

| что | ваниль | мы (iter2) | эффект |
|---|---|---|---|
| `argument.xz_scale` | 0.25 | **0.15** | длина хребта ×1.67 |

Так как `noise_router.ridges` в overworld.json ссылается на эту же функцию,
климат-параметр peaks_valleys (и значит границы jagged/frozen/stony peaks,
meadow, grove) следует за рельефом — биомы и форма согласованы.

### 1.2 offset.json — ДОЛИНЫ / ПИКИ / ПРЕДГОРЬЯ (peaks&valleys сплайн)

Структура ванили: `continents → erosion → ridges_folded` сплайны.
Правим ТОЛЬКО значения/производные точек, топология не меняется.

**Горные ветки** (continents 0.25/1.0, erosion −0.85/−0.7/−0.4, 3 точки
«долина @−1 / склон @0 / пик @1»):

| точка | множитель (iter2) | пример: ваниль → мы (c=0.25, e=−0.85) | смысл |
|---|---|---|---|
| долина @−1 value | ×0.65 | 0.202 → 0.131 | дно долин ниже → долины шире/выраженнее |
| склон @0 value / deriv | ×0.82 / ×1.35 | 0.716 → 0.587; 0.514 → 0.694 | середина ниже, уклон растёт |
| пик @1 value / deriv | ×1.14 / ×1.30 | 1.23 → 1.402; 0.514 → 0.668 | вершины выше (~y243), подход круче → скальные обрывы |

Перевод в высоты (грубо y ≈ 63 + 128·spline): долина 89→80, пик 221→243
(самая высокая ветка c=1.0/e=−0.85: 1.5→1.71, обрезается ванильным taper
240–256 → высокое плато-кап ~250 у редких гигантов).

**Предгорья** (continents −0.16/−0.15/−0.1, erosion −0.85/−0.7, 2 точки):

| точка | ваниль | мы |
|---|---|---|
| пик @1 value | 0.69 / 0.64 | ×0.85 → 0.5865 / 0.544 |
| deriv @−1/@1 | 0.3894 / 0.3779 | ×0.82 → 0.3193 / 0.3099 |

У подножий хребты становятся ниже и положе — пандус к равнине вместо
резкого скачка; контраст «предгорье → альпика» усиливается.

### 1.3 jaggedness.json — СКАЛЬНЫЕ ЗАЗУБРЕННЫЕ ПИКИ

Внутренние `ridges`-сплайны (зазубренность вершин) ×1.45 (iter2):

| что | ваниль | мы |
|---|---|---|
| jaggedness @ridges −0.01 (continents 0.65) | 0.63 | 0.9135 |
| jaggedness @ridges +0.01 (continents 0.65) | 0.30 | 0.435 |
| jaggedness @ridges −0.01 (continents 0.03) | 0.315 | 0.45675 |
| jaggedness @ridges +0.01 (continents 0.03) | 0.15 | 0.2175 |

`sloped_cheese = 4·quarter_negative((depth + jaggedness·half_negative(jagged))·factor)`
— выше jaggedness → чаще «рваные» каменные выступы у вершин jagged/stony peaks.

---

## 2. Поверхность (surface_rule внутри noise_settings/overworld.json)

Файл — ПОЛНАЯ копия ванили, в главную sequence (`above_preliminary_surface`)
вставлены 4 правила в позицию 2 (до ванильных floor-правил, first-match-wins).
Порядок: обрывы (S1a) → открытые осыпи (S1b) → ледники (S3) → снежная линия (S2).

### S1 Обрывы и осыпи (горные биомы)

`steep` в 1.20.1 (javap: `SurfaceRules$Context$SteepMaterialCondition`) — это
перепад heightmap WORLD_SURFACE_WG **>= 4 блоков между соседними клетками**
(т.е. только отвесные обрывы), вычисляемый внутри чанка. Поэтому осыпи сделаны
двумя правилами:

**S1a — обрывы (steep), пояс y68..140:**
```
IF biome[windswept_hills, windswept_gravelly_hills, windswept_forest, meadow,
         grove, snowy_slopes, jagged_peaks, stony_peaks]
 IF steep
  IF y_above(68) IF NOT y_above(140)      # выше 140 снег-шапки не трогаем
   IF water(offset=-1)                    # суша/мелководье, как ваниль
    SEQ:
     IF NOT y_above(155)
      IF stone_depth<=0(floor)
       IF noise(gravel in [-0.22, 0.22]) -> gravel   # осыпь на полке обрыва
     IF stone_depth<=0(floor)             -> stone   # голый камень вместо дёрна
     IF stone_depth<=0(floor,add_surface) -> stone   # убран dirt-слой: стена 2-3 блока
```

**S1b — осыпные поля скалистых разновидностей (без steep):**
```
IF biome[windswept_hills, windswept_gravelly_hills, stony_peaks, jagged_peaks]
 IF y_above(68) IF NOT y_above(120)       # ниже снежной линии
  IF water(offset=-1)
   IF stone_depth<=0(floor)
    IF noise(gravel in [-0.22, 0.22]) -> gravel      # пятна осыпи по склону
```

frozen_peaks намеренно НЕ в списке S1a: там ваниль даёт STEEP→packed_ice
(ледяные обрывы ледников).

### S2 Снежная линия НЕснежных гор (резкая граница по высоте)

```
IF biome[windswept_hills, windswept_gravelly_hills, windswept_forest,
         meadow, stony_peaks]
 IF y_above(120)                            # жёсткий порог → резкая граница шапки
  IF water(offset=-1)
   SEQ: IF stone_depth<=0(floor) -> snow_block
        IF stone_depth<=0(floor,add_surface) -> stone   # снег лежит на скале
```

Условие `temperature` для этого не годится (оно про замерзание воды,
в jar применяется только во frozen_ocean), поэтому линия снега —
биом-фильтр + абсолютная высота, как и допускало ТЗ.

### S3 Ледники (grove / snowy_slopes выше 110)

```
IF biome[grove, snowy_slopes]
 IF y_above(110)
  IF water(offset=-1)
   IF stone_depth<=0(floor)
    IF noise(packed_ice in [0.0, 0.2]) -> packed_ice   # пятна, не сплошняк
```

Не совпало с noise → правило молчит → дальше ваниль кладёт snow_block
(снежные биомы остаются снежными, лёд — вкраплениями). frozen_peaks уже
имеет ванильные packed_ice/ice-правила (STEEP→packed_ice и noise-пятна).

---

## 3. Пещеры-входы на склонах (biome + configured_carver)

Новый карвер `data/betterbiomes/worldgen/configured_carver/mountain_cave.json`
(type `minecraft:cave`, полная ванильная схема полей):

| параметр | ваниль cave | мы (iter2) | эффект |
|---|---|---|---|
| probability | 0.15 | **0.32** | в 2× больше тоннелей на чанк |
| y | above_bottom 8 .. abs 180 | **abs 40 .. abs 150** | стволы тоннелей в поясе склонов |
| yScale | 0.1..0.9 | **0.25..1.25** | тоннели выше → чаще пробивают склон |
| horizontal_radius_multiplier | 0.7..1.4 | **1.0..2.0** | шире пасти |
| vertical_radius_multiplier | 0.8..1.3 | **0.8..1.5** | — |
| floor_level | −1.0..−0.4 | −1.0..−0.4 (ваниль) | — |

Оверрайд biome-JSON (полные копии из jar, единственная правка):
`carvers.air = [cave, cave_extra_underground, canyon] + betterbiomes:mountain_cave`
в 9 горных биомах: windswept_hills, windswept_gravelly_hills, windswept_forest,
meadow, grove, snowy_slopes, jagged_peaks, frozen_peaks, stony_peaks.

---

## 4. Итерации (метрики по прогонам)

Инструменты: `tools/terrain_profile.py` (разрез 256 блоков через авто-центр
высшей точки пикового биома + heightmap-панель + полоса биомов + метрики),
`tools/terrain_build/surface_census.py` (census верхних блоков горных биомов),
`tools/terrain_build/compare_metrics.py` (сводная таблица).
Прогон цикла: `tools/terrain_build/run_cycle.py <seed> <tag> <hold> <half> <scan> [cx cz]`
(rm run/world -> gradlew runServer -> Done+60s -> rcon forceload тайлами по 256
чанков (лимит команды!) -> hold -> rcon stop -> снапшот регионов -> анализы).

Глобальные метрики (входы пещер, компоненты хребтов, census) считаются по
ОБЩЕМУ квадрату forceload ±512 блока, чтобы before/after были сопоставимы
несмотря на сно спавна (спавн-точка меняется вместе с рельефом!).
Ленточные метрики (снег/осыпи/обрывы/входы в ленте, acf) привязаны к
авто-центру и между прогонами сравниваются только ориентировочно.

Сид всех прогонов: **149796555** (выбран из предложенных: у спавна горный
массив jagged/snowy/grove/meadow; -458084234 дал спавн в frozen_ocean).

### 4.1 Сводная таблица (before = ваниль, iter3 = финал)

| метрика | before | iter1 | iter2 | iter3 (финал) |
|---|---|---|---|---|
| лента: центр / topY | (81,377)/158 | (124,482)/147 | (-437,-465)/157 | (-437,-465)/157 |
| лента: max height | 158 | 147 | 158 | 158 |
| лента: steep% (\|dh\|>=2) | 21.6 | 18.4 | 18.8 | 16.9 |
| лента: снег-px (y>=100) | 104 | 144 | 102 | 102 |
| лента: входы пещер | 36 | 12 | 26 | 21 |
| GLOBAL входы пещер /1000 горных колонок | 28.0 | 43.4 | 58.0 | **57.2** |
| хребты: компонент (маска h>=100) | 103 | 129 | 104 | **99** |
| хребты: длина крупнейшего, блоков | 825 | 1024 | 866 | **866** |
| хребты: вытянутость top5 | 1.28 | 1.43 | 1.40 | **1.39** |
| хребты: площадь маски, колонок | 333907 | 346899 | 355384 | **353942** |
| census: snow_block/powder tops | 1070 | 26186 | 28187 | **28161** |
| census: packed_ice tops (ледники) | 0 | 4007 | 1743 | **1743** |
| census: meadow stone tops (обрывы) | 270 | 3127 | 5558 | **5058** |
| census: meadow gravel tops (осыпи) | 0 | 410 | 423 | **933** |

### 4.2 Решения по итерациям

- **iter1** (ridge xz 0.166; peaks ×1.10/deriv ×1.20; valleys ×0.72; jagged ×1.2;
  carver prob 0.32; S1 только steep+gravel): хребет-компонента 825→1024 блока,
  входы ×1.55, снежные шапки и ледники появились (snow tops 1070→26186).
  Провал: осыпи ~0 — `steep` в 1.20.1 (javap `SurfaceRules$Context$SteepMaterialCondition`)
  это перепад heightmap >=4 между соседними клетками, т.е. ТОЛЬКО отвесные
  стены; пологие скалистые склоны не попадают.
- **iter2** (ridge 0.15; peaks ×1.14/×1.30; valleys ×0.65; jagged ×1.45; +S1b
  открытые осыпные поля по gravel-noise; carver радиусы 1.0-2.0/0.25-1.25):
  входы 58/1000 (×2.07 к ванили), обрывы meadow-stone 5558, площадь хребтов
  +6%, вытянутость 1.40. Провал: правило обрывов съедало снег на гребнях
  выше y140; осыпные пятна узкие (gravel ±0.12).
- **iter3 = ФИНАЛ** (cliff_y_max=140 — выше снег/ваниль нетронуты; осыпные
  noise ±0.22 и там и там): осыпи ×2.2 (933 колонок гравия на полках обрывов),
  снежные шапки целы (28161), входы 57.2/1000, хребет 866 блока при 99
  компонентах (ваниль: 825 при 103 — цепи длиннее и слитнее).

PNG профилей: `profile_before.png` (ваниль: одинокий конус с тонкой снежной
кромкой) vs `profile_iter3.png`/`profile_after.png` (массив с седловиной,
снежными плечами, чёрными пастями пещер на склоне и озером у входа; пологие
травяные предгорья по краям). Top-down: `world_scan_before.png` /
`world_scan_iter3.png`. Логи: `server_*.log`, `cycle_*.log`, `scan_*.log`,
`metrics_*.txt`, `census_*.txt` в `tools/terrain_build/`.

### 4.3 Замечания честности измерений

- Окна генерации before/iter различаются (спавн-точка движется вместе с
  рельефом, spawn-prep регион попадает в разные union-области), поэтому
  все глобальные метрики нормированы на квадрат forceload ±512.
- Ленточная acf half-lag НЕ сопоставима между прогонами (разные ленты):
  для длин хребтов используется инвариантная метрика компонент связности
  маски h>=100 в общем квадрате.
- rocky-разновидности (windswept_hills/gravelly, stony_peaks) в тестовом
  окне после растяжки ridge-нойзы почти отсутствуют (их зоны уехали за
  ±512); оверрайды их НЕ отменяют — S1b/snowline на них рассчитаны. В окне
  представлены зелёные (meadow+шапка), скалистые (jagged/каменные обрывы)
  и снежные (snowy_slopes/grove+ледники) разновидности.

---

## 5. Список файлов волны 12

Оверрайды (в моде):
```
src/main/resources/data/minecraft/worldgen/noise_settings/overworld.json
src/main/resources/data/minecraft/worldgen/density_function/overworld/ridges.json
src/main/resources/data/minecraft/worldgen/density_function/overworld/offset.json
src/main/resources/data/minecraft/worldgen/density_function/overworld/jaggedness.json
src/main/resources/data/minecraft/worldgen/biome/windswept_hills.json
src/main/resources/data/minecraft/worldgen/biome/windswept_gravelly_hills.json
src/main/resources/data/minecraft/worldgen/biome/windswept_forest.json
src/main/resources/data/minecraft/worldgen/biome/meadow.json
src/main/resources/data/minecraft/worldgen/biome/grove.json
src/main/resources/data/minecraft/worldgen/biome/snowy_slopes.json
src/main/resources/data/minecraft/worldgen/biome/jagged_peaks.json
src/main/resources/data/minecraft/worldgen/biome/frozen_peaks.json
src/main/resources/data/minecraft/worldgen/biome/stony_peaks.json
src/main/resources/data/betterbiomes/worldgen/configured_carver/mountain_cave.json
```

Инструменты (мои, территория terrain_*):
```
tools/terrain_profile.py                  — профиль-разрез + метрики
tools/terrain_vanilla/extract.py          — извлечение ванили из minecraft-common jar
tools/terrain_vanilla/spline_dump.py      — дамп сплайн-деревьев density_function
tools/terrain_vanilla/surface_dump.py     — дамп surface_rule дерева
tools/terrain_vanilla/noise_probe.py      — пороги noise_threshold ванили
tools/terrain_vanilla/cond_probe.py       — схема условий surface rules
tools/terrain_vanilla/jar/**              — извлечённая ваниль (эталон)
tools/terrain_build/build_overrides.py    — генератор оверрайдов (PARAMS = все числа)
tools/terrain_build/verify_diff.py        — структурный диф ваниль -> мы
tools/terrain_build/run_cycle.py          — тест-цикл (сервер+forceload+анализы)
tools/terrain_build/compare_metrics.py    — свод метрик по тегам
tools/terrain_build/surface_census.py     — census верхних блоков
tools/terrain_build/world_{before,iter1,iter2,iter3}/ — снапшоты регионов
tools/terrain_build/*.{png,txt,log}       — артефакты прогонов
tools/terrain_notes/OVERRIDES.md          — этот отчёт
```

Коммит НЕ делал (по ТЗ). Java не трогал (всё решено JSON-оверрайдами).
Чужие территории (textures/models/entity/mixin/w9-w11/world_scan.py) не менял;
конфликт с параллельной волной 12 (volcano/waterfall): их битый structure_set
чинили они сами, мои прогоны от этого один раз упали — учтено в FATAL-детекторе
и снапшотах мира.

### 5.1 Перекрёстная проверка world_scan (before vs iter3)

Цели волны 8 (декорации plains/forest) в финальном терраине: все PASS, кроме
предсуществующего FAIL «висячие растения» (14 в before, 6 в iter3) — растения
мода на netherrack/magma ВУЛКАНОВ параллельной волны 12; к терраин-оверрайдам
отношения не имеет (present в обоих прогонах). Деревья в target: 6441 → 3772
(меньше окно итерации, доля на 6400 колонок сопоставима). Биом-счётчики:
meadow 88128 → 124112 колонок (горный кластер стал плотнее после растяжки
хребтов). Артефакты: `scan_before_final.log`, `scan_iter3.log`,
`world_scan_before.png`, `world_scan_iter3.png`.

---

## 6. Волна 13 — собственные горные биомы мода (климат + поверхности)

Цель: 4 биома мода (`betterbiomes:green_mountains`, `rocky_mountains`,
`snowy_mountains`, `volcanic_mountains`) генерируются в ЛЮБОМ мире/сиде и
находятся через `/locate biome betterbiomes:<имя>`.

### 6.1 КЛЮЧЕВОЕ ОТКРЫТИЕ: parameter_list-реестр не редактируется датапаком

Ванильный `data/minecraft/worldgen/multi_noise_biome_source_parameter_list/overworld.json`
в jar содержит ТОЛЬКО `{"preset": "minecraft:overworld"}`. Декомпиляция
(vineflower, `tools/w13_vanilla/decomp/`) показала:
`MultiNoiseBiomeSourceParameterList.DIRECT_CODEC` = RecordCodecBuilder с
единственным полем `"preset"` (Preset.CODEC — ResourceLocation → BY_NAME, где
только `nether`/`overworld`). Поля `"parameters"` в 1.20.1 НЕТ — полный
климат-лист живёт в Java (`OverworldBiomeBuilder`).

Рабочий механизм (тот же, что использует Terralith): оверрайд
**`data/minecraft/dimension/overworld.json`** — `MultiNoiseBiomeSource.CODEC =
mapEither(DIRECT_CODEC("biomes" — inline Climate.ParameterList), PRESET_CODEC("preset"))`,
т.е. biome_source дименшена принимает инлайн-список точек. Ванильный
built-in dimension эквивалентен:

```json
{"type": "minecraft:overworld",
 "generator": {"type": "minecraft:noise",
   "biome_source": {"type": "minecraft:multi_noise", "preset": "minecraft:overworld"},
   "settings": "minecraft:overworld"}}
```

Наш оверрайд — та же структура, но `"biomes": [...]` = ТОЧНАЯ реплика ванильного
списка (порт `OverworldBiomeBuilder.addBiomes()` в `tools/w13_climate.py`:
7593 точки — 13 weirdness-срезов × 25 (t,h) × 11–14 слотов × 2 depth +
off-coast/underground) + патч волны 13. Числа — литералы Java-источника
(квантование `(long)(f*10000F)` на загрузке совпадает с код-пресетом).

### 6.2 Схема вытеснения (EPS-offset)

Все ванильные surface-точки имеют offset=0. Наши точки (offset=0) с более
узкими диапазонами давали бы НИЧЬЮ fitness с ванильным слотом (порядок RTree
решает — ненадёжно). Поэтому вытесняемым ванильным точкам ставится
`offset=EPS=0.01` (штраф fitness 100²=10000): внутри наших диапазонов наши
точки (fitness 0) выигрывают детерминированно; вне — ваниль сохраняется
(конкуренты дальше √EPS=0.01 по любой оси). Финал: **372 EPS-точек, 26 наших
точек (52 записи с depth 0/1)**. Корректность гарантирована tie-аудитом
(`tools/w13_tie_audit.py`): пересечение ВНУТРЕННОСТЕЙ боксов наших точек с
невытесненными ванильными (offset=0) = **0 пар** (аудит нашёл и заставил
закрыть 4 tie-hazard'а: jagged T0 peaks− E0/E1, H3 T0 j0,j1, L1
snowy_plains/ice_spikes T0 j0,j1).

Таблица «ванильный слот → наш биом» (t=temperature-колонка, h=humidity,
c=continentalness, e=erosion, w=weirdness-срез; E0=[-1,-0.78], E1=[-0.78,-0.375],
E2=[-0.375,-0.2225], E3=[-0.2225,0.05]; MID_FAR=[0.03,1], NEAR_FAR=[-0.11,1],
FAR=[0.3,1], MID=[0.03,0.3]; peaks±=[±0.5667,±0.7667], high±, mid±, low± —
срезы ванильного addInlandBiomes):

| наш биом | климат-точки | вытесненные ванильные слоты | что осталось ванили |
|---|---|---|---|
| snowy_mountains (8 точек) | T0=[-1,-0.45]: peaks+ E0 и E1 (c=MID_FAR, h весь); ВСЕ склоновые слоты T0 j0,j1 одной точкой на полуось w: c=NEAR_FAR, e=E0+E1, w=(0.05,1) и w=(-1,-0.05) | frozen_peaks peaks+ E0(30)+E1(30); snowy_slopes T0 j0,j1 во всех срезах (M1/M2/M3/H2/H4/H5/L1/L2/P2, ~60); tie-guard'ы: jagged T0 peaks− E0(10)+E1(10), H3(frozen/jagged) T0 j0,j1(16), L1 snowy_plains/ice_spikes T0 j0,j1(8+2) | frozen_peaks: high-срезы E0 (T0 j2+, T1,T2 все), near-inland полоса peaks+; jagged_peaks: peaks− E0 near-полоса + T0 j2+; snowy_slopes: T1,T2 слоты (~2/3 объёма); grove не тронут |
| rocky_mountains (4 точки) | t=[-0.45,0.2] (T1+T2): peaks+ E0 и E1 (c=MID_FAR, h весь); peaks− E1 и E0 far (c=MID_FAR, h весь) | frozen_peaks peaks+ T1,T2 E0(20)+E1(20); jagged_peaks peaks− E1 MID_FAR T1,T2(20) + E0 COAST_FAR T1,T2(20) | jagged: peaks− E0 near-полоса c=[-0.19,0.03], high-срезы; frozen: как у snowy |
| green_mountains (16 точек) | t=[-0.45,0.2], h: сухие j0,j1=[-1,-0.1] и мокрые j2,j3=[-0.1,0.3] (T2): plateau E2 (high− c=MID_FAR; mid− c=FAR; high+/mid+ j2,j3 T1); plateau E3 c=FAR (high−, peaks−); middle E2 c=MID (mid±, w1/w13); middle E2+E3 c=MID (low±) | meadow-плато: E2 w−(16)+E2 w+ j2,j3(8)+E3 high−(12)+E3 peaks−(12); plains/flower_forest/sunflower_plains: M5 E2 mid-inland mid±(16)+w1/w13(16)+L4 E2E3 mid-inland low±(16) | meadow: E2 mid-inland… нет (взят), но остались E2 c=near (M4), влажные i2 j2,j3 mid+, w+ i1 j1, E3 mid-slice mid-inland, low/mid slice plateau far; plains: valleys/low/E3/E4/near-слоты (11.3% окна — второй биом после forest); flower_forest/sunflower: near-E2 и прочие слоты |
| volcanic_mountains (2 точки) | t=[0.2,0.55] (T3), h=[-1,-0.1] (j0..j2), c=FAR, e=E0 и E1, peaks+ | stony_peaks peaks+ T3 j0..j2: E0(6)+E1(6) | stony_peaks: влажные j3,j4, near-полоса, high-срезы, peaks− (0.74% окна); badlands-семейство не тронуто |

Наши точки вставляются в конец списка ×2 (depth 0.0 и 1.0 — как ванильный
`addSurfaceBiome`). Побочный эффект EPS в береговой полосе c=[-0.19,-0.11]
peaks+-среза: stony_shore (offset 0) теперь детерминированно выигрывает у
frozen/stony_peaks-ε (в ванили была ничья по порядку RTree) — узкая полоса.
L1-coastic полоса P2 (peaks±, c=[-0.19,-0.11], E1, T0) остаётся snowy_slopes
(ε-точка выигрывает у конкурентов вне нашего c-диапазона).

Результат в тестовом окне (сид 149796555, 3.98M колонок поверхности, финал):
**наши 8.53%** (green 4.81 / snowy 3.56 / volcanic 0.10 / rocky 0.06).
Сравнение spawn-квадрата 1024×1024 (iter2→iter3, y=128-кванты): dark_forest,
forest, savanna, river, jungle, birch, stony_shore, og_birch, lukewarm_ocean,
flower_forest, cherry_grove, grove, sparse_jungle — ИДЕНТИЧНЫ колонка-в-колонку;
meadow 10.2→6.4% (green), plains 11.8→11.0% (green-F), jagged 0.2→0 (взял
rocky 1:1), green 0.2→4.8%. Равнины/леса/океаны не сломаны.

### 6.3 Surface rules (тот же файл noise_settings/overworld.json, позиция после S2)

Генератор: `tools/w13_surface.py` (идемпотентен). Изменения в sequence
`above_preliminary_surface` (first-match-wins, правила волны 12 на позициях
2–5, наши на 6–9):

| правило | биом | логика |
|---|---|---|
| S1a (волна 12, список расширен) | +rocky_mountains, +green_mountains | steep-обрывы y68..140 → камень/гравий-полки |
| S2 (волна 12, список расширен) | +rocky_mountains, +green_mountains | снежная линия y>120 |
| W13-G | green_mountains | floor: noise `surface`∈[0.55,0.9] → coarse_dirt (подлесок), иначе grass_block; add_surface → dirt |
| W13-R | rocky_mountains | floor: noise `gravel`∈[-0.22,0.22] → gravel (осыпи), иначе stone; add_surface → stone |
| W13-S | snowy_mountains | floor: steep → packed_ice (ледяные обрывы); noise `packed_ice`∈[0.0,0.3] → packed_ice (ледники пятнами, шире S3); иначе snow_block; add_surface → stone. Под водой (ozёра) правило молчит → freeze_top_layer даёт замёрзшие озёра |
| W13-V | volcanic_mountains | floor: noise `gravel`∈[-0.1,0.1] → magma_block (вкрапления); noise `surface`∈[-0.9,-0.5] → blackstone (пятна); иначе basalt; add_surface: тот же surface-noise → blackstone, иначе smooth_basalt |

### 6.4 Биом-JSON (data/betterbiomes/worldgen/biome/, генератор tools/w13_biomes.py)

| биом | база | temperature/downfall | эффекты (цвет) | features-особенности | spawners |
|---|---|---|---|---|---|
| green_mountains | meadow | 0.5 / 0.8, осадки | grass #79C035, foliage #5FAF3D, sky 7907327, вода meadow (937679), музыка meadow | [2]: forest_rock (малые скалы) + betterbiomes:waterfall; [8]: meadow-флора + trees_meadow (разреженный дуб/берёза) | meadow (donkey/rabbit/sheep) |
| rocky_mountains | stony_peaks | 1.0 / 0.3, осадки | sky 7776511 (stony_peaks), музыка stony_peaks | [2]: betterbiomes:waterfall; carver mountain_cave | stony_peaks + goat (из jagged_peaks) |
| snowy_mountains | snowy_slopes | -0.45 / 0.9, осадки (снег) | sky 8560639, музыка snowy_slopes | [2]: betterbiomes:waterfall; [7]: spring_lava_frozen; carver mountain_cave | snowy_slopes (rabbit/goat) |
| volcanic_mountains | badlands (структура JSON) | 2.0 / 0.0, БЕЗ осадков | fog #565656 (пепел), sky #404040, вода #34346A/#1A1A26, grass/foliage badlands, музыка badlands | badlands-набор (ore_gold_extra, cactus/dead bush); БЕЗ waterfall; carvers ванильные (конус не размывать) | badlands-монстры + magma_cube (w40, 1–2) |

Carvers: green/rocky/snowy = cave, cave_extra_underground, canyon +
`betterbiomes:mountain_cave` (snowy — осознанное расширение ТЗ: горный биом).

### 6.5 Теги и структура

- `data/minecraft/tags/worldgen/biome/is_mountain.json` — копия ванили (6) +
  наши 4 (используют mineshaft, pillager_outpost, ruined_portal_mountain).
- `data/minecraft/tags/worldgen/biome/is_overworld.json` — копия ванили (53) +
  наши 4 (использует stronghold; без него наши биомы были бы «не оверворлд»).
- `data/betterbiomes/worldgen/structure/volcano.json` — biomes +=
  `betterbiomes:volcanic_mountains` (вулкан встаёт в своём биоме; остальные
  хост-биомы волны 12 сохранены).

### 6.6 Файлы волны 13

```
src/main/resources/data/minecraft/dimension/overworld.json          (НОВЫЙ, ~4.5MB — климат-лист)
src/main/resources/data/betterbiomes/worldgen/biome/{green_mountains,rocky_mountains,snowy_mountains,volcanic_mountains}.json
src/main/resources/data/minecraft/worldgen/noise_settings/overworld.json  (правила W13-G/R/S/V + списки S1a/S2)
src/main/resources/data/minecraft/tags/worldgen/biome/{is_mountain,is_overworld}.json
src/main/resources/data/betterbiomes/worldgen/structure/volcano.json      (+volcanic_mountains)
tools/w13_extract.py, w13_extract2.py, w13_decompile.py, w13_taggrep.py   (извлечение/декомпиляция ванили)
tools/w13_climate.py        (порт OverworldBiomeBuilder + патч → dimension)
tools/w13_biomes.py         (генератор 4 биом-JSON)
tools/w13_tags.py           (генератор тегов)
tools/w13_surface.py        (идемпотентный патчер surface rules)
tools/w13_cycle.py          (тест-цикл: сервер+locate×4+forceload+анализы)
tools/w13_rcon.py           (RCON-клиент с длинным recv-таймаутом — locate редких биомов идёт 4-10с, rcon_cmd.py их терял)
tools/w13_falls.py          (агрегаты: доли биомов, водопады по биомам, volcanic-колонки)
tools/w13_tie_audit.py      (аудит ничьих наши-vs-ваниль: 0 = детерминированное вытеснение)
tools/w13_slots.py, w13_spawnsq.py, w13_cone.py, w13_verify_replica.py    (анализы)
tools/w13_rockyrun.py       (доп. прогон без wipe — расширение rocky-окна для водопадов)
tools/w13_vanilla/**        (извлечённая ваниль + декомпиляты + реплика — эталон)
tools/w13_world_iter{1..4}/, w13_world_final/   (снапшоты регионов)
tools/w13_{scan,check,profile,cycle,server,locate,rockyrun}*_{iter1..4,final}.{log,txt}
tools/w13_guide_profile.png (разрез через rocky-хребет, центр (-448,-448))
tools/w13_snowy_profile.png (разрез через snowy-массив, центр (-4405,-1734))
tools/w13_world_{iter*,final}.png (top-down карты world_scan)
```

### 6.7 Итерации тест-цикла (сид 149796555, rcon /locate + forceload + снапшоты)

| итерация | климат | доля наших (окно) | locate ×4 | выводы |
|---|---|---|---|---|
| iter1 | 10 наших точек, 52 EPS (peaks+ E0 + meadow-plateau dry) | 1.42%* | green ✓, остальные — потеря rcon-ответов | *баг порта: lush_caves depth=FULL вместо (0.2,0.9) — съел 78% колонок (ничья с surface при h≥0.7); исправлено |
| iter2 | +фикс lush | 1.42% | green ✓ rocky ✓(12k) snowy/volcanic — ответы терялись (recv 3с < поиска 4-8с) | написан w13_rcon.py (recv 150с); доли малы → расширение |
| iter3 | +E1 peaks+, jagged-E1-far, slopes T0 (mid/high внутр.), plateau w+ j2,j3, E3-far high−, M5 mid-inland (23 точки, 192 EPS) | 5.04% | ВСЕ 4 ✓ (181/633/4742/3879 блоков) | spawn-квадрат: ваниль идентична кроме вытеснений; meadow 10.2→6.4, plains 11.8→11.0, green 0.2→4.8 |
| iter4 | +snowy-X (ВСЕ slopes T0 j0,j1), rocky jagged-E0-far, green M5-outer/L4/meadow-peaks−E3 (26 точек, 328 EPS) | 8.37% | ВСЕ 4 ✓ | цель 8-20% достигнута; tie-аудит нашёл 4 hazard'а |
| final | +4 tie-guard EPS (372) | **8.53%** | ВСЕ 4 ✓ (те же точки) | водопады: green 310, snowy 150; rocky 0 в этом окне (площадь 2480 колонок) → доп. прогон w13_rockyrun с окном ±640 вокруг дальних rocky-массивов |

Метрики final-прогона: водопады green 310 (лучший run=29 у (18,85,580)),
snowy 150 (run=35 у (-4405,95,-1734); run=91 — ледяная стена у (-4511,106,-1288)),
volcanic 369 водных колонн — ПРИРОДНЫЕ springs (PF waterfall в биом не добавлен
по ТЗ, его features[2] = [amethyst_geode]); volcanic-поверхность: basalt floor +
blackstone/smooth_basalt подслой (чанки (-3472..-3440,1792..1840) дают 900-1405
volcanic-блоков на чанк); конус betterbiomes:volcano в ~250 блоках от
volcanic-биома (-3616,1968) + биом-хост добавлен в structure/volcano.json —
критерий ТЗ «вулкан в volcanic_mountains (или рядом + хост в списке)» выполнен.
Профили: w13_guide_profile.png (центр rocky (-448,-448): green x68/rocky x32/
meadow/grove на полосе, topY 143, cave entrances 8), w13_snowy_profile.png
(центр (-4405,-1734): snowy_mountains x69, snow px 154, packed_ice 48 —
ледники, cave entrances 48).
