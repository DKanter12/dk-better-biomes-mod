#!/usr/bin/env python3
"""
Заглушка textures/entity/cow/buttercup_cow.png (64x32) для волны 8.

UV-карта из декомпилированного net.minecraft.client.model.CowModel.createBodyLayer() (1.20.1 mojmap):
- head  box 8x8x6 @ texOffs(0,0):  top(6,0)8x6  bottom(14,0)8x6  side(0,6)6x8  face(6,6)8x8  side(14,6)6x8  back(20,6)6x8
- horns box 1x3x1 @ texOffs(22,0): region (22,0)-(25,3)
- body  box 12x18x10 @ texOffs(18,4): rear(28,4)12x10  front(40,4)12x10
        flank(18,14)10x18  back/top(28,14)12x18  flank(40,14)10x18  belly(50,14)10x18
  (body повёрнут на PI/2: u сторон = верх->низ коровы, v = голова->хвост; back/top: u=левый->правый бок, v=голова->хвост)
- udder box 4x6x1 @ texOffs(52,0): top(53,0)4x1 bottom(57,0)4x1 sides(52..58,1) y=1..6
- legs  box 4x12x4 @ texOffs(0,16): top(4,16)4x4 bottom(8,16)4x4 sides(0,20)/(4,20)/(8,20)/(12,20) 4x12, y=20..31

Палитра (по ТЗ): тёпло-жёлтая корова #E8C84A, светлый #EDD25C, тени #D4B23C/#C09A2E,
кремовые пятна #F4E3A1, лютики: лепестки #FFD75E, серединка #F2A93B, стебель #7FA832, лист #5C8A2E.
"""
from PIL import Image

W, H = 64, 32

BASE   = (0xE8, 0xC8, 0x4A)
LIGHT  = (0xED, 0xD2, 0x5C)
SHADE  = (0xD4, 0xB2, 0x3C)
DARK   = (0xC0, 0x9A, 0x2E)
CREAM  = (0xF4, 0xE3, 0xA1)
EYE    = (0x3B, 0x2F, 0x1A)
HOOF   = (0x8A, 0x6D, 0x1F)
HORN   = (0xF4, 0xE3, 0xA1)
HORN_T = (0xC9, 0xB1, 0x83)
UDDER  = (0xE8, 0xA0, 0xAC)
UDDER_D= (0xC7, 0x7E, 0x8C)
PETAL  = (0xFF, 0xD7, 0x5E)
CENTER = (0xF2, 0xA9, 0x3B)
STEM   = (0x7F, 0xA8, 0x32)
LEAF   = (0x5C, 0x8A, 0x2E)

img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
px = img.load()


def fill(x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = color + (255,)


def setp(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        px[x, y] = color + (255,)


def flower3(x, y):
    """Лютик 3x3: головка (крест лепестков + серединка) + стебель с листом."""
    setp(x + 1, y, PETAL)
    setp(x, y + 1, PETAL); setp(x + 1, y + 1, CENTER); setp(x + 2, y + 1, PETAL)
    setp(x + 1, y + 2, STEM)
    setp(x, y + 2, LEAF)


def flower2(x, y):
    """Маленький лютик 2x3."""
    setp(x, y, PETAL); setp(x + 1, y, PETAL)
    setp(x, y + 1, CENTER); setp(x + 1, y + 1, PETAL)
    setp(x, y + 2, STEM)


# ================= НОГИ (0,16)-(15,31) =================
fill(4, 16, 7, 19, BASE)                      # верх ноги
fill(8, 16, 11, 19, HOOF)                     # низ (копыто, вид снизу)
for fx in (0, 4, 8, 12):                      # 4 стороны ноги
    fill(fx, 20, fx + 3, 31, BASE)
    for x in range(fx, fx + 4):
        setp(x, 20, LIGHT)
        setp(x, 29, DARK)
        setp(x, 30, DARK)
        setp(x, 31, HOOF)

# ================= ГОЛОВА (0,0)-(25,13) =================
fill(6, 0, 13, 5, BASE)                       # верх головы
fill(9, 1, 10, 3, LIGHT)                      # светлая прядь
fill(14, 0, 21, 5, CREAM)                     # низ головы (подбородок, кремовый)
fill(0, 6, 5, 13, BASE)                       # правая сторона
fill(14, 6, 19, 13, BASE)                     # левая сторона
fill(20, 6, 25, 13, BASE)                     # затылок
for x in range(0, 6):                         # тени снизу на боках головы
    setp(x, 12, SHADE); setp(x, 13, DARK)
for x in range(14, 20):
    setp(x, 12, SHADE); setp(x, 13, DARK)
for x in range(20, 26):
    setp(x, 13, SHADE)
setp(20, 6, SHADE); setp(25, 6, SHADE)

# морда (6,6)-(13,13)
fill(6, 6, 13, 13, BASE)
fill(9, 6, 10, 7, LIGHT)                      # светлый лоб
fill(6, 10, 13, 12, CREAM)                    # кремовая морда
setp(6, 13, SHADE); setp(13, 13, SHADE)       # уголки
fill(7, 13, 12, 13, CREAM)
setp(8, 12, DARK); setp(11, 12, DARK)         # ноздри
fill(7, 8, 8, 9, EYE)                         # глаза 2x2
fill(11, 8, 12, 9, EYE)
setp(7, 8, (0x5A, 0x46, 0x26)); setp(11, 8, (0x5A, 0x46, 0x26))  # блик

# рога (22,0)-(25,3)
fill(22, 0, 25, 3, HORN)
setp(22, 1, HORN_T); setp(25, 1, HORN_T)      # кончики темнее
setp(23, 0, HORN_T); setp(24, 0, HORN_T)

# ================= ТЕЛО =================
# зад (28,4)-(39,13)
fill(28, 4, 39, 13, BASE)
for x in range(28, 40):
    setp(x, 4, LIGHT); setp(x, 5, LIGHT)
    setp(x, 12, SHADE); setp(x, 13, DARK)
fill(32, 7, 35, 10, CREAM)                    # кремовое пятно на заду

# перед/грудь (40,4)-(51,13)
fill(40, 4, 51, 13, BASE)
for x in range(40, 52):
    setp(x, 4, LIGHT)
    setp(x, 12, SHADE); setp(x, 13, DARK)
fill(44, 8, 47, 11, CREAM)                    # кремовая грудь

# вымя (52,0)-(58,6)
fill(52, 0, 58, 6, UDDER)
fill(57, 0, 58, 0, UDDER_D)
for x in range(52, 59):
    setp(x, 6, UDDER_D)
setp(53, 4, UDDER_D); setp(56, 4, UDDER_D)    # соски

# спина/верх (28,14)-(39,31): u = левый->правый бок, v = голова->хвост
fill(28, 14, 39, 31, BASE)
for y in range(14, 32):
    setp(28, y, SHADE); setp(39, y, SHADE)    # затемнённые края спины
    setp(33, y, LIGHT); setp(34, y, LIGHT)    # светлый хребет
for y in (30, 31):                            # круп у хвоста темнее
    for x in range(29, 39):
        setp(x, y, SHADE)

# бок правый (18,14)-(27,31): u = верх->низ коровы
fill(18, 14, 27, 31, BASE)
for y in range(14, 32):
    setp(18, y, LIGHT); setp(19, y, LIGHT)    # верх бока светлее
    setp(26, y, SHADE); setp(27, y, DARK)     # низ бока темнее
fill(20, 22, 24, 27, CREAM)                   # кремовое пятно
setp(20, 22, BASE); setp(24, 27, BASE)        # рваные края пятна

# бок левый (40,14)-(49,31)
fill(40, 14, 49, 31, BASE)
for y in range(14, 32):
    setp(40, y, LIGHT); setp(41, y, LIGHT)
    setp(48, y, SHADE); setp(49, y, DARK)
fill(43, 16, 47, 19, CREAM)                   # кремовое пятно
setp(43, 16, BASE); setp(47, 19, BASE)

# живот (50,14)-(59,31)
fill(50, 14, 59, 31, CREAM)
for y in range(14, 32):
    setp(50, y, SHADE)
    setp(59, y, SHADE)
for x in range(50, 60):
    setp(x, 31, SHADE)

# ================= ЛЮТИКИ =================
flower3(30, 16)   # спина, ближе к голове
flower3(35, 21)   # спина, середина
flower3(29, 25)   # спина, ближе к хвосту
flower2(21, 17)   # правый бок
flower2(45, 24)   # левый бок
# пара зелёных листиков рядом с цветами на спине
setp(34, 18, LEAF); setp(31, 23, LEAF); setp(33, 27, LEAF)

img.save(r"C:\Users\1\IdeaProjects\dk-better-biomes-mod\src\main\resources\assets\betterbiomes\textures\entity\cow\buttercup_cow.png")
print("saved buttercup_cow.png")
