# W11_COW — ОБЪЁМНЫЕ ЛЮТИКИ НА ЛЮТИКОВОЙ КОРОВЕ (агент-мобист, волна 11)

Задача: лютики на спине ButtercupCow должны быть объёмными, как грибы у муушрума
(MushroomCowMushroomLayer), а не пикселями на текстуре.

## 1. Выбор подхода: renderSingleBlock (а НЕ ModelPart-боксы) — обоснование

Изучена декомпиляция ванили из mapped-jar
(`.gradle/loom-cache/.../minecraft-clientOnly-...layered+hash.2198-v2.jar`,
vineflower-декомпиляция уже лежала в `tools/w9_cow/ref/decomp/MushroomCowMushroomLayer.java`,
перепроверена javap по тому же jar).

**Ключевой факт: ваниль НЕ использует ModelPart-боксы.** В 1.20.1
`MushroomCowMushroomLayer` рисует грибы реальными block-моделями:
`blockRenderer.getBlockModel(state)` + `BlockRenderDispatcher.renderSingleBlock(...)`
(или `getModelRenderer().renderModel(...)` в `RenderType.outline(LOCATION_BLOCKS)`
для случая «glowing + невидимый»). Никаких собственных кубов/UV у слоя нет.

Поэтому вариант ТЗ «собственные ModelPart-боксы (стебель 2x3x2 + головка 4x3x4)»
отклонён:
- он НЕ повторяет ваниль (отклонение от «1:1 по структуре»);
- `block/buttercup.png` — крест-текстура 16x16, а не box-UV-развёртка: натягивание
  регионов стебля/головки на боксы дало бы швы и потребовало бы новую UV-раскладку
  и новый ModelLayer;
- renderSingleBlock даёт пиксель-в-пиксель тот же цветок, что растёт в мире,
  корректный свет (packedLight из рендера сущности) и outline-ветку бесплатно.

**Выбрано: `ButtercupFlowerLayer` = структурный клон ванильного слоя**, тот же
механизм (renderSingleBlock блок-модели `betterbiomes:buttercup`, cross-модель
`parent: minecraft/block/cross`, двусторонние квады — видно с любой стороны).

### Позы — 1:1 с ванилью (3 цветка: 2 на спине + 1 на макушке)

| # | поза (копия ванильного гриба) | смысл |
|---|---|---|
| 1 | translate(0.2,−0.35,0.5) → Y−48° → scale(−1,−1,1) → translate(−0.5,−0.5,−0.5) | спина, правее/к переду |
| 2 | translate(0.2,−0.35,0.5) → Y+42° → translate(0.1,0,−0.6) → Y−48° → scale(−1,−1,1) → translate(−0.5,−0.5,−0.5) | спина, левее/к заду |
| 3 | head.translateAndRotate → translate(0,−0.7,−0.2) → Y−78° → scale(−1,−1,1) → translate(−0.5,−0.5,−0.5) | макушка, следует за головой |

Геометрическая проверка по декомпилированным CowModel/QuadrupedModel
(tools/w9_cow/ref/decomp): top поверхности спины коровы = y≈2px модели (body box
повёрнут на π/2, pivot y=5); центр ванильного «куба» на спине y=−0.35u=−5.6px,
полувысота 8px → низ = +2.4px = ровно поверхность спины. Крест-модель лютика
после тех же трансформаций занимает тот же вертикальный диапазон (низ стебля
+2.4px, верх головки −13.6px): цветок «растёт» из спины как гриб.
`scale(−1,−1,1)` обязателен (блок-y вверх, pose-y вниз — переворот ставит блок
вертикально, цветок НЕ вверх ногами).

### Масштаб и вариативность

- Масштаб = ванильный 1.0 (без дополнительного scale 0.6 из альтернативы ТЗ): ванильный гриб —
  полноразмерный 16px-куб, наш крест 16px занимает ту же силуэтную высоту
  (16px), т.е. пропорции «как у ванильных грибов» буквально. 0.6 дал бы цветок
  9.6px — мельче любого ванильного гриба.
- Поворот по id сущности НЕ добавлен: в ванили все муушрумы идентичны
  (детерминированные фиксированные углы) — строгий parity.
- Телята: ваниль рисует грибы только `if (!mushroomCow.isBaby())` — у нас так же
  (у телят цветов нет). Стрижка: ButtercupCow.shear() превращает её в обычную
  корову, «постриженного» состояния нет → слой рендерится для всех взрослых
  ButtercupCow (как и требовало ТЗ).
- Невидимость/glowing: скопирована ванильная логика (`!isInvisible() || bl`,
  outline-ветка `renderModel(RenderType.outline(TextureAtlas.LOCATION_BLOCKS))`).

### UV-регионы

Не задаются вручную: берётся baked-модель блока `betterbiomes:buttercup`
(blockstates/buttercup.json → models/block/buttercup.json, `parent:
minecraft:block/cross`, texture `betterbiomes:block/buttercup` 16x16, uv
[0,0,16,16] на обеих сторонах каждого из двух перекрещенных элементов).
«Стебель» = нижние ~10px текстуры (#177C04/#4A8F28), «головка» = верхние ~6px
(#FFEC4F/#FED639/#BD6A22/#F19D25) — их рисует сама мировая текстура лютика.

## 2. Текстура v4: плоские лютики убраны

- База: `tools/w9_redo/out/buttercup_cow_v3.png` (sha256 ee2b87b0… == тогдашней
  src-текстуре, проверено).
- Метод (механический): каждый непрозрачный px цветочного тона → тон шерсти по
  карте `w9_cow/PALETTES.md §3`: взят ТОТ ЖЕ пиксель из ванильной
  `tools/w9_cow/ref/cow.png` и применён маппинг brown→yellow
  (#443626→#D9BE6A, #3F3024→#B99B4F, #352A1F→#8F7639, #B3B3B3→#EBDCA6,
  #A1A1A1→#D9C68E, #818181→#B9A871).
- Цветочное множество = 11 тонов ТЗ (старый src-лютик #FBE47A/#F4D03C/#C88A1C/
  #57A02C, новый мировой #FFEC4F/#FED639/#BD6A22/#177C04, ближайшие #E8B830/
  #F19D25/#4A8F28); фактическая палитра block/buttercup.png
  (#177C04 #4A8F28 #BD6A22 #F19D25 #FED639 #FFEC4F) покрыта полностью.
- **Diff v3→v4: ровно 42 px** (= число цветочных px v2/v3 по CONTROL.md), все на
  ванильных шерстяных/пятнистых тонах (assert), ничего сверх. В v3 цветочные px
  имели 4 тона: #FED639 x18, #177C04 x12, #FFEC4F x6, #BD6A22 x6.
- Позиции убранных цветов (раскладка v2 «седло + у шеи + бок + макушка»):
  макушка (9..11,0..4) 7px; грудь (32..34,5..9) 7px; бок (20..24,15..17) 7px;
  спина-седло (51..60,20..24) 21px (3 цветка u≈52/55/59).
- Валидация v4: 64x32, альфа бинарна, альфа-маска == cow.png, цветочных тонов не
  осталось, chroma max 0.435 ≤ 0.45, счётчики шерсти вернулись к ванильным
  количествам (#D9BE6A x421, #B99B4F x421, #8F7639 x238 — как 421/421/238 у
  cow.png §2).

## 3. Файлы

- `src/client/java/com/dk/betterbiomes/client/entity/ButtercupFlowerLayer.java` — НОВЫЙ (слой).
- `src/client/java/com/dk/betterbiomes/client/entity/ButtercupCowRenderer.java` — addLayer в конструкторе
  (`new ButtercupFlowerLayer(this, context.getBlockRenderDispatcher())`).
- `src/main/resources/assets/betterbiomes/textures/entity/cow/buttercup_cow.png` — v4 (sha256 85f7a5c2…).
- `tools/w11_cow/gen.py` — генератор v4 + compare (с ассертами).
- `tools/w11_cow/out/buttercup_cow_v4.png` — v4.
- `tools/w11_cow/compare/cow_v4.png` — лист [v3 | v4] x4 nearest, тёмный фон.
- `tools/w11_cow/build.log` — лог генерации.
- `tools/w11_cow/REPORT.md` — этот отчёт.

## 4. Build-статус

- `gradlew compileClientJava` — BUILD SUCCESSFUL (единственная note: deprecated
  API = `TextureAtlas.LOCATION_BLOCKS`, deprecated во franken-маппинге, но
  ванильный слой использует ровно его — parity сохранён; на jar не влияет).
- `gradlew build` — BUILD SUCCESSFUL.
- Проверка jar: `betterbiomes-1.0.0.jar` содержит v4-текстуру (sha256 85f7a5c2…)
  и `ButtercupFlowerLayer.class` ✓.
- git НЕ коммитил (по ТЗ). runServer не нужен (клиентская фича).
