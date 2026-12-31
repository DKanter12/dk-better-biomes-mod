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
