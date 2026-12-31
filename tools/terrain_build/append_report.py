#!/usr/bin/env python3
"""Дописывает финальные разделы 4-5 в tools/terrain_notes/OVERRIDES.md."""
import os

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = os.path.join(BASE, "tools", "terrain_notes", "OVERRIDES.md")

TAIL = """## 4. Итерации (метрики по прогонам)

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
| лента: steep% (\\|dh\\|>=2) | 21.6 | 18.4 | 18.8 | 16.9 |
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
"""

with open(P, "a", encoding="utf-8") as f:
    f.write(TAIL)
print("appended", len(TAIL), "chars")
