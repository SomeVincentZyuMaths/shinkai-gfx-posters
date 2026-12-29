"""Wind on the rooftop. Produce individual raster layers and the composite preview."""

import cv2 as cv
import numpy as np

from cut import blur, byte, f, img, portrait, s, sat, tint
from refine import clarify
from studio import SHAPE, SIZE, E, K, Poster, X, Y, frame, haze, label, soft, toned
from weather import breeze, foreground, specks

TITLE = "06 天气之子 · 森岛帆高"
STORM = [
    (0, "08162d"),
    (57, "0a2c54"),
    (98, "133f78"),
    (132, "236fba"),
    (160, "37addb"),
    (191, "9fdbef"),
    (215, "e3f3f5"),
    (234, "ffeccf"),
    (255, "fffbdc"),
]
CITY = [
    (0, "020825"),
    (43, "081134"),
    (80, "103456"),
    (119, "126987"),
    (159, "4fabc1"),
    (191, "b4eee5"),
    (224, "fff8d4"),
    (255, "fff2bf"),
]


def sky(p):
    p.group("01  台风过境 · 东京")
    cloud = frame(img(3030), 902, 16, 1010)
    cloud = blur(byte(f(cloud) * 0.868), 0.65 * K)
    p.add("云层 · 青蓝和暖白", toned(cloud, STORM, 0.82, 1.13, 171), smart=True)
    p.light("光心 · 金色过渡", "ffdfae", haze(251, 125, 115, 90), 0.33, "multiply")
    p.light("云缝 · 太阳", "fffffc", haze(254, 113, 38, 35), 0.94)
    p.light("冷锋 · 云的下缘", "132e64", s(370, 787, Y + X * 0.15), 0.69, "multiply")
    p.light("蓝天 · 高空", "0e68bc", haze(16, 143, 528, 188, -19), 0.66, "overlay")
    p.light("风雨之后 · 透光", "ffcd88", haze(172, 85, 374, 63, 2) + haze(240, 98, 145, 149), 0.27)
    # Take the unobstructed skyline either side of the couple. The joins sit behind the portrait.
    city = img(2965)
    left = frame(city[:, ::-1].copy(), 7, -47, 982)
    right = frame(city, -473, -91, 982)
    twin = byte(tint(f(left), f(right), s(508, 555, X)))
    rooftops = toned(twin, CITY, 0.88, 1.12, 144)
    horizon = s(367, 572, Y + 0.04 * X)
    p.add("护栏与东京天际线", rooftops, 1, mask=horizon, smart=True)
    p.light("屋顶 · 微光", "b4f9ff", haze(130, 521, 413, 83, -6) + haze(698, 595, 249, 66), 0.38)
    p.light("雨云投影", "0b1042", s(500, 887, Y - 0.12 * X), 0.95, "multiply")
    p.light("左下角 · 深海蓝", "041036", s(585, 940, Y - 0.13 * X), 0.73)
    p.light(
        "湿润空气 · 楼群", "3ec3fb", haze(771, 608, 299, 251, 17) + haze(-56, 559, 272, 130, -9), 0.31
    )
    p.light("纵深 · 远处雨幕", "070f35", s(543, 829, Y + 0.06 * X), 0.38, "normal")


def person(p):
    p.group("02  迎风 · 森嶋帆高")
    left, top, span = 298, 111, 894
    ori, graded, alpha = portrait()
    mask = sat(frame(alpha, left, top, span))
    mask = s(0.16, 0.84, soft(mask, 1.22))
    rgb = frame(graded, left, top, span)
    rgb = clarify(rgb, SIZE / span)
    p.add("原片 · 关闭校色时参考", frame(ori, left, top, span), mask=mask, smart=True, hidden=True)
    p.add("帆高 · 还原线条和肤色", rgb, mask=mask, smart=True)
    p.group("03  风与日光 · 人物受光")

    # Offset the *actual* transparency to find the edge facing the light.
    def offset(x, y):
        return cv.warpAffine(
            mask, f([[1, 0, x * K], [0, 1, y * K]]), (SIZE, SIZE), borderMode=cv.BORDER_REPLICATE
        )

    topmask = s(594, 354, Y) * s(928, 472, X)
    gold = sat(mask - offset(2.3, 3.3))
    side = sat(mask - offset(-1.8, 1.4))
    p.light(
        "发丝 · 茶金", "ffdc83", gold * (0.04 + 0.96 * topmask) + soft(gold, 6) * topmask * 0.72, 0.91
    )
    breeze_light = side * (0.07 + 0.56 * s(421, 875, X)) * s(713, 466, Y)
    collar = gold * s(502, 713, Y) * haze(341, 660, 92, 91) * 0.13
    p.light("领口与发梢 · 反射", "9deaff", breeze_light + collar, 0.82)
    p.light("云隙光 · 轮廓", "ffd283", soft(gold, 18) * topmask * 5.6, 0.55)
    p.light(
        "冷蓝 · 天光",
        "0c8ed1",
        mask * (0.62 * haze(1010, 621, 186, 563, 23) + haze(261, 821, 231, 234)),
        0.35,
    )
    p.light("肩头的暗面", "111034", mask * s(737, 998, Y + 0.14 * X), 0.62, "multiply")
    p.light(
        "天光 · 肩部",
        "31bafc",
        mask * (haze(240, 707, 204, 50, -16) + 0.45 * haze(850, 932, 230, 58, 29)),
        0.38,
    )
    p.light(
        "侧逆光 · 眼睫与皮肤",
        "ffc47d",
        mask * (haze(507, 361, 67, 104) + 0.26 * haze(735, 404, 199, 175)),
        0.13,
    )


def light(p):
    p.group("04  晴间 · 逆光")
    x, y = (414, 208)
    p.light(
        "发际 · 蜜色",
        "ffc45a",
        haze(x - 42, y + 28, 118, 89) + 0.45 * haze(x - 31, y + 128, 88, 181, 22),
        0.31,
    )
    p.light(
        "太阳透过水汽",
        "fff9e4",
        haze(x - 58, y + 36, 209, 24, 21) + 0.7 * haze(x - 66, y + 47, 140, 65, 22),
        0.38,
    )
    p.light("冷色溢光", "22cdef", haze(16, 574, 326, 59, -8) + haze(973, 436, 81, 249), 0.42)
    p.light("肩头 · 青色漫反射", "0cbbf0", haze(1045, 927, 322, 127, -31), 0.42)
    p.light("蓝紫色环境光", "184ad3", haze(712, 1120, 377, 292, -20), 0.46)
    p.light("散射 · 斜阳", "ff9c6a", haze(265, 132, 437, 57, 16) + haze(380, 275, 155, 132), 0.16)
    p.light("水色 · 天台", "75e8ff", haze(311, 562, 310, 11, -4) + haze(334, 559, 92, 13, -4), 0.28)
    p.light(
        "霓光 · 领口", "508cff", haze(824, 885, 252, 2, -5) + 0.5 * haze(847, 887, 202, 24, -5), 0.19
    )


def type_layers(p):
    p.group("05  题字 · 风起")
    width, cx, cy, angle = (482, 301, 769, 8)
    sign = label("Hodaka", "pinyon", width, cx, cy, angle, weight=0.002)
    jp = label("森嶋 帆高", "ship", 162, cx + 17, cy + 105, angle, tracking=0.27, weight=0.006)
    under = soft(sign + jp, 6.6)
    p.light("水蓝色投影", "040e24", np.roll(under, E(3), axis=0), 0.93, "multiply")
    p.light("Hodaka · Pinyon Script", "fffdef", sign, 1, "normal")
    p.light("森嶋 帆高 · しっぽり明朝", "fff9db", jp, 1, "normal")
    return sat(sign + jp)


def make(output=None):
    p = Poster(output)
    sky(p)
    bank = breeze(p)
    person(p)
    light(p)
    letters = type_layers(p)
    foreground(p, bank)
    specks(p, letters)
    p.group("07  乳剂")
    grain = byte(np.random.default_rng(1227).normal(127.5, 13, SHAPE))
    p.add("细颗粒 · 调和画面", cv.cvtColor(grain, cv.COLOR_GRAY2RGB), 0.17, "overlay")
    return p.finish(TITLE)
