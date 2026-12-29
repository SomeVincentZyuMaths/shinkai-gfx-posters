"""Sun showers above the rooftop in Yoyogi."""

import cv2 as cv
import numpy as np

from cut import blur, byte, f, gray, img, ramp, s, sat, tint
from poster import CITY, STORM
from series import (
    dust,
    figure,
    finish,
    lettering,
    local_luma,
    movie_title,
    offset,
    points,
    refine_edge,
)
from studio import K, Poster, X, Y, frame, haze, soft, toned
from weather import beads, leafbank, leaves

# Coordinates relative to the crop x=580, including the loop of hair and finger gaps.
HINA = """
427 -1 391 16 319 60 286 76 202 92 168 104 275 99 197 129 151 152 128 177 111 214
143 178 175 159 253 142 206 172 175 205 162 240 160 270 177 227 206 201 237 184
193 235 173 280 174 331 190 258 186 303 194 353 215 386 205 349 210 296 226 267
270 217 244 265 233 304 239 350 243 320 259 384 260 325 268 371 276 330 285 377
275 426 259 453 228 486 191 505 134 523 205 508 249 486 214 523 142 576 117 596
154 578 117 620 148 602 215 580 258 558 218 607 281 551 302 525 318 491
322 532 332 560 361 592 324 609 283 614 216 613 184 622 215 618 280 633 223 649
198 668 181 696 201 680 246 669 304 675 240 714 191 726 177 736 232 747 231 751
312 760 266 774 247 784 319 774 360 761 341 813 340 827 314 842 291 869 275 918
259 894 251 895 249 917 205 877 185 872 182 838 176 818 165 808 156 809 153 832
156 868 135 867 130 828 121 812 112 807 104 817 103 871 97 871 86 857 79 853
72 858 71 922 54 923 48 930 53 941 71 949 72 955 63 956 58 964 48 965 43 973
55 994 52 1036 66 1073 916 1073 955 937 1013 865 1041 816 1040 792 1019 741 999 712
1021 712 1043 699 1061 653 1086 614 1089 578 1070 549 1082 512 1078 490 1062 474
1034 469 1003 473 923 499 889 505 854 499 817 474 802 446 830 424 844 389 845 353
835 320 806 277 779 176 746 106 703 58 666 32 623 16 562 6 540 -3
"""
CUTS = [
    "943 521 992 496 1027 485 1055 486 1070 495 1072 518 1062 546 1036 533 1001 525",
    "677 558 692 532 729 492 749 495 722 516 706 542 699 576 702 594 712 602 686 615",
    "717 556 729 531 721 555 721 582",
    "496 678 515 654 519 678",
    "141 919 154 929 155 958 148 946",
]


def hina_layers():
    raw = img(3045)[:, 580:1690].copy()
    guide = points(raw.shape[:2], HINA)
    for gap in CUTS:
        guide *= 1 - points(guide.shape, gap)
    alpha = refine_edge(raw, guide, 5)
    alpha = blur(alpha, 0.8)
    y = local_luma(raw, 0.8)
    r, g, b = cv.split(f(raw))
    # The cast on the white raincoat stays lavender in the shadows.
    base = f(cv.bilateralFilter(raw, 11, 13, 4.8))
    y = gray(base) * 0.82 + y * 0.18
    teal = ramp(
        y,
        [
            (0, "030b20"),
            (43, "091333"),
            (68, "112d52"),
            (94, "24476a"),
            (128, "4f7192"),
            (162, "99bdd0"),
            (201, "daecfe"),
            (243, "fffdf8"),
        ],
    )
    ruby = ramp(
        y,
        [
            (0, "060921"),
            (48, "0e1230"),
            (78, "2b2143"),
            (113, "723f60"),
            (155, "b66772"),
            (180, "e49281"),
            (214, "ffbd8e"),
            (237, "ffdeb7"),
            (251, "fff9ef"),
        ],
    )
    shadow = base * 0.55 + teal * 0.45
    t = s(28, 5, base[:, :, 0] - base[:, :, 2])
    coat = s(-4, 16, b - r)
    skin = tint(ruby, base, 0.48)
    graded = tint(skin, shadow, t)
    hair = s(168, 116, y) * s(22, -6, r - g)
    graded = tint(graded, teal, hair * 0.54)
    graded = tint(
        graded,
        ramp(
            y,
            [
                (0, "030b23"),
                (75, "191433"),
                (108, "453762"),
                (148, "786baa"),
                (175, "a6a3f6"),
                (222, "c9d3ff"),
                (246, "fffffe"),
            ],
        ),
        coat * 0.45 * s(96, 156, y),
    )
    yy, xx = np.ogrid[: y.shape[0], : y.shape[1]]
    eyes = np.maximum.reduce(
        [
            s(1.48, 0.97, ((xx - x) / rx) ** 2 + ((yy - cy) / ry) ** 2)
            for x, cy, rx, ry in [(357, 407, 22, 32), (522, 332, 34, 38)]
        ]
    )
    ink = ramp(
        y,
        [
            (0, "05061b"),
            (90, "10152c"),
            (120, "254572"),
            (157, "246287"),
            (178, "2f99ce"),
            (206, "85eaff"),
            (233, "fff6e9"),
            (251, "fffef9"),
        ],
    )
    graded = tint(graded, ink, eyes * s(235, 188, y) * 0.79)
    # Dark lines in the smile, nose and upper lids are very pale in the sun.
    face = blur(
        points(
            y.shape, "300 348 373 291 413 241 556 216 622 301 602 424 552 534 458 622 331 574 301 438"
        ),
        14,
    )
    shadowline = s(12, 44, blur(gray(f(raw)), 3.6) - gray(f(raw)))
    graded = tint(graded, f(graded) * [0.61, 0.33, 0.47], face * shadowline * 0.73)
    graded = tint(graded, f(graded) * [0.38, 0.33, 0.48], face * s(166, 101, y) * 0.62)
    graded = blur(cv.bilateralFilter(f(graded), 7, 13, 2.4), 0.54)
    # Restore a few pixels cropped by the frame edge using the adjacent hair tones.
    pad = ((13, 0), (0, 48))
    alpha = np.pad(alpha, pad)
    cap = points(alpha.shape, "388 31 407 21 435 10 461 6 487 5 511 6 545 12 586 22 601 36 437 55")
    alpha = np.maximum(alpha, blur(cap, 1.4))
    alpha[:68] = blur(alpha, 2.86)[:68]
    return np.pad(raw, (*pad, (0, 0)), mode="edge"), np.pad(graded, (*pad, (0, 0)), mode="edge"), alpha


def rooftop(p):
    p.group("01  日光 · 雨后的东京")
    sky = frame(img(3030), 334, 5, 1042)
    p.add("破云 · 天光", toned(blur(byte(f(sky) * 0.87), K * 0.73), STORM, 0.86, 1.18, 173), smart=True)
    p.light("晴空 · 蔚蓝", "0079bc", s(67, 416, Y + 0.14 * X), 0.66, "overlay")
    p.light("远处 · 雨云", "112b5b", s(219, 721, Y), 0.62, "multiply")
    tower = img(2965)
    copy = frame(tower[:, ::-1].copy(), 4, -123, 991)
    horizon = frame(tower, -483, -108, 991)
    base = byte(tint(f(copy), f(horizon), s(420, 516, X)))
    p.add("远处 · 楼群", toned(base, CITY, 0.8, 1.17, 136), mask=s(369, 575, Y - X * 0.06), smart=True)
    p.light("东京 · 水汽", "44dbff", haze(825, 587, 246, 90, 2) + haze(65, 528, 300, 87), 0.54)
    p.light("屋顶 · 钴蓝", "090f41", s(505, 815, Y + 0.05 * X), 0.93, "multiply")
    p.light("逆光 · 楼群上缘", "55c2fb", haze(796, 680, 172, 72, 9), 0.45)
    p.light("晴日 · 主光", "fffcf3", haze(788, 118, 55, 47), 0.85)
    p.light("上空 · 余光", "ffdb82", haze(785, 134, 302, 64, -15), 0.25)
    p.light("天光 · 光柱", "fff4d4", haze(790, 119, 372, 22, -22), 0.3)


def hina(output):
    p = Poster(output)
    rooftop(p)
    bank = leafbank()
    p.group("02  细雨 · 抬升")
    leaves(
        p,
        bank,
        [
            (13, 139, 80, 21, 49, 0.2, 0.91, 0),
            (4, 936, 406, 63, 64, 0.48, 0.88, 1),
            (0, 724, 44, 33, 6, 0.67, 0.76, 0),
            (12, 724, 200, 18, -19, 0.2, 0.85, 1),
            (11, 869, 534, 19, -9, 0.5, 0.91, 1),
            (4, 947, 691, 32, -8, 0.7, 0.83, 1),
            (11, 593, 80, 28, -5, 0.42, 0.81, 0),
            (0, 893, 372, 22, 70, 0.36, 0.76, 1),
        ],
        "暖风 · 叶片",
    )
    beads(
        p,
        [
            (1, 963, 476, 16, 17, 0.35, 0.92),
            (2, 741, 255, 13, -18, 0.42, 0.96),
            (0, 930, 463, 27, -4, 0.3, 0.97),
            (3, 907, 339, 18, 23, 0.46, 0.86),
            (6, 794, 544, 6, -12, 0.32, 0.76),
            (1, 912, 151, 9, -7, 0.28, 0.94),
        ],
        "微雨 · 光斑",
    )
    raw, graded, m = hina_layers()
    p.group("03  天野陽菜 · 雨过")
    # Face toward the centre of the triptych. Keep the hands in the frame.
    a = figure(
        p,
        raw[:, ::-1].copy(),
        graded[:, ::-1].copy(),
        m[:, ::-1].copy(),
        (15, -72, 1157),
        [(807, 408, 48, 51), (637, 334, 61, 62), (688, 536, 71, 39), (158, 952, 104, 120)],
        "阳菜 · 晴空与双手",
    )
    p.group("04  艳阳 · 迎光")
    rim = sat(a - offset(a, -1.9, 1.9))
    edge = haze(729, 178, 267, 217, -12)
    p.light("暖阳 · 发梢", "ffe294", (rim + 0.77 * soft(rim, 4)) * edge, 0.8)
    p.light("日晕 · 溢光", "ffd687", soft(rim, 14) * edge, 3.5)
    p.light("后颈 · 青蓝", "62d7fc", a * haze(237, 420, 184, 279), 0.15)
    p.light("风起 · 发尾", "69dfff", rim * haze(783, 668, 105, 112), 0.51)
    p.light("祈愿 · 项坠", "45deff", a * haze(553, 698, 16, 17), 0.58)
    p.light("颊 · 桃红", "ec766e", a * haze(529, 389, 73, 29, -8), 0.17, "multiply")
    p.light("晴空 · 云影", "131739", a * s(551, 993, Y - X * 0.29), 0.65, "multiply")
    p.light("潮蓝 · 左下角", "031445", s(532, 966, Y - X * 0.38), 0.91, "normal")
    p.light("天台 · 光斑", "69fdff", haze(851, 613, 183, 53, -10), 0.31)
    p.light("日光 · 发梢", "ffdd80", haze(809, 141, 260, 44, -24), 0.41)
    p.light("云影 · 托字", "071240", haze(241, 809, 214, 134, -15), 0.63, "normal")
    letters = lettering(p, "Hina", "天野 陽菜", (351, 275, 789, 8, 151, 304, 911), weight=0.004)
    p.group("06  晴女 · 逆风")
    leaves(
        p,
        bank,
        [
            (4, 63, 364, 47, 28, 0.39, 0.95, 1),
            (0, 255, 93, 48, -15, 1, 0.84, 1),
            (11, 736, 688, 24, -33, 0.69, 0.91, 1),
            (12, 152, 559, 24, 24, 0.53, 0.87, 0),
            (11, 571, 885, 21, 29, 0.52, 0.97, 1),
            (4, 947, 594, 53, 84, 0.35, 0.93, 1),
            (0, 578, 978, 85, 24, 1.89, 0.74, 0),
        ],
        "风过 · 近处的叶片",
    )
    leaves(
        p,
        bank,
        [
            (10, -12, 812, 85, 52, 3.9, 0.8, 0),
            (8, 1020, 358, 153, 18, 3.52, 0.9, 1),
            (2, 805, 1023, 187, 1, 4, 0.88, 0),
        ],
        "风过 · 近景散焦",
    )
    beads(
        p,
        [
            (3, 61, 471, 31, -18, 1.57, 0.54),
            (1, 512, 782, 11, 19, 0.3, 0.87),
            (1, 627, 865, 14, -8, 0.41, 0.9),
            (6, 605, 872, 6, 9, 0.66, 0.78),
            (4, 339, 154, 9, 5, 0.27, 0.97),
        ],
        "散落的雨滴",
    )
    dust(
        p,
        722,
        368,
        (0, 0, 1000, 1000),
        [(832, 563, 6), (61, 186, 4), (813, 745, 4), (130, 526, 5), (477, 633, 8), (584, 885, 4)],
        sat(0.35 * a + soft(letters, 4) * 4 + haze(599, 408, 235, 274)),
        "edffff",
    )
    return finish(p, 4, "04 天气之子 · 天野阳菜")


def after_rain(output):
    p = Poster(output)
    p.group("01  映空 · 穿云")
    # Only the upper half of the cloud shot is clear of people. Continue the sky with
    # a wider patch of low clouds behind the arms, avoiding the original backlit heads.
    cloud = img(3039)
    upper = frame(cloud, 546, 7, 1080)
    stretch = frame(img(3030)[:561], 203, -264, 1180)
    sky = byte(tint(f(upper), f(stretch), s(454, 525, Y)))
    stops = [
        (0, "040d39"),
        (70, "0d2356"),
        (99, "0d4085"),
        (134, "0474bb"),
        (174, "3eb6dd"),
        (202, "9be2fb"),
        (228, "e5f7ff"),
        (246, "fff5d8"),
        (255, "fffef0"),
    ]
    # Suppress block boundaries before expanding the mid-tones of the cloud plate.
    denoise = cv.bilateralFilter(sky, 17, 31, 6)
    denoise = soft(denoise, 1.42)
    sky = byte((f(sky) * 0.12 + f(denoise) * 0.88) * 0.95 + 2)
    sky = soft(toned(sky, stops, 0.74, 1.01, 148), 1.18)
    p.add("阵雨 · 云层", sky, smart=True)
    p.light("天顶 · 深蓝", "081541", s(256, 19, Y), 0.86, "multiply")
    p.light("光心 · 逆光", "fff7d8", haze(497, 268, 46, 36), 0.44)
    p.light("天空 · 雨后", "0185e3", haze(502, 357, 540, 174), 0.46, "overlay")
    p.light("云缘 · 金", "ffb955", haze(695, 294, 456, 21, -6), 0.38)
    p.light("折射 · 蓝", "2ad8ff", haze(844, 459, 296, 13, 35) + haze(204, 425, 369, 23, -28), 0.41)
    p.group("02  天台 · 栏杆的倒影")
    raw = img(3105)[:, 378:1490].copy()
    box = (49, -18, 1089)
    yy, xx = np.ogrid[:1072, :1112]
    base = frame(raw, *box)
    floor = [
        (0, "07082b"),
        (47, "0b1a42"),
        (85, "19548a"),
        (126, "3089ab"),
        (163, "6cc1d5"),
        (211, "ffdfaf"),
        (234, "fff6ce"),
        (251, "ffffff"),
    ]
    ground = toned(base, floor, 0.58, 1.15, 123)
    lower = toned(
        base,
        [
            (0, "081735"),
            (54, "042e53"),
            (101, "06696c"),
            (141, "73a947"),
            (198, "ffd95d"),
            (231, "fff9be"),
        ],
        0.39,
        1.14,
        83,
    )
    ground = byte(tint(f(ground), f(lower), s(837, 964, Y) * np.maximum(s(334, 239, X), s(727, 811, X))))
    v = gray(f(raw))
    # Retain the rails and their glints against the brighter opening in the sky.
    rails = s(15, 44, np.abs(v - 170)) * s(603, 613, yy)
    rails = np.maximum(rails, s(6, 31, np.abs(v - blur(v, 10.0))) * s(605, 618, yy))
    rails = np.maximum(rails, s(609, 612, yy) * s(627, 622, yy))
    rails = np.maximum(rails, s(652, 740, yy))
    rails = sat(rails * sat(s(458, 439, xx) + s(690, 712, xx) + s(663, 706, yy)))
    p.add("楼群 · 花台", ground, mask=sat(frame(f(rails), *box)), smart=True)
    p.light("冷蓝 · 轮廓衬光", "0361a4", haze(613, 439, 62, 68), 0.42, "multiply")
    p.light("暖风 · 楼顶", "ffe488", haze(555, 643, 579, 60), 0.49)
    p.light("薄雾 · 远处", "96ffed", haze(836, 709, 353, 38, -4) + haze(211, 716, 236, 66), 0.33)
    p.light("花台 · 底色", "0a1a49", s(691, 1027, Y), 0.21, "multiply")
    p.group("03  约定 · 两人")
    guide = points(
        v[370:].shape,
        """
    335 709 338 444 323 449 317 433 317 328 324 273 317 270 337 186 345 174 364 165 384 151 390 135 371 105
    366 83 370 62 394 33 412 26 436 30 453 41 472 59 463 60 456 98 462 108
    447 141 422 141 421 154 446 165 456 176 486 239 481 245 491 260 563 258 582 255
    599 255 620 261 695 256 710 239 711 215 727 184 727 175 744 151 742 136 721 143
    704 113 712 101 701 72 708 49 721 38 763 29 780 34 796 47 806 70 803 96 784 123
    791 144 804 147 805 165 814 172 815 181 800 208 796 249 816 255 827 280 831 355
    828 368 825 366 824 341 818 352 800 352 800 372 806 407 814 517 799 520 834 707""",
    )
    guide *= 1 - points(
        guide.shape,
        """446 710 454 371 453 305 445 285 443 252 458 264 462 261
             479 286 566 274 588 284 604 283 620 276 701 281 712 274 694 341 706 374 700 441 670 708""",
    )
    guide = np.pad(guide, ((370, 0), (0, 0)))
    m = refine_edge(raw, guide, 5) * s(868, 745, yy)
    local = local_luma(raw, 0.56)
    palette = [
        (0, "060a25"),
        (41, "081432"),
        (66, "11254d"),
        (103, "554064"),
        (156, "a85461"),
        (204, "ffc795"),
        (252, "fffadc"),
    ]
    warm = ramp(local, palette)
    cool = ramp(
        local,
        [
            (0, "08092a"),
            (55, "0b1f4b"),
            (89, "25426b"),
            (129, "6f6398"),
            (171, "c896b6"),
            (239, "fff5cb"),
        ],
    )
    red = s(-3, 19, f(raw[:, :, 0]) - f(raw[:, :, 2]))
    ink = tint(cool, warm, red)
    graded = tint(f(raw), ink, 0.73)
    graded = tint(graded, graded * [1.18, 1.10, 1.09], s(662, 783, yy))
    a = figure(
        p,
        raw,
        graded,
        m,
        box,
        [(578, 641, 47, 31), (438, 473, 33, 35), (731, 478, 45, 46)],
        "帆高与阳菜 · 握手",
    )
    p.group("04  风口 · 折光")
    glow = sat(a - offset(a, 0, 1.6))
    p.light("边光 · 手臂", "ffdc89", glow + 0.57 * soft(glow, 3), 0.87)
    p.light("天光 · 发梢", "ffe693", soft(glow, 13) * s(633, 469, Y), 3.63)
    p.light("日光 · 空气", "ffe399", haze(496, 498, 115, 127) * (1 - 0.83 * a), 0.44)
    p.light("淡蓝 · 散射", "3ebdff", haze(141, 549, 193, 342) + haze(952, 604, 302, 145), 0.24)
    p.light("雨幕 · 远处", "ffd18c", haze(486, 686, 457, 34) * (1 - a), 0.28)
    p.group("05  题字 · 天気の子")
    letters = movie_title(p, "天気の子", 299, 498, 131, 0.19)
    p.group("06  西风 · 日光雨")
    bank = leafbank()
    leaves(
        p,
        bank,
        [
            (11, 281, 349, 17, -11, 0.83, 0.86, 1),
            (0, 138, 485, 39, 13, 0.46, 0.94, 1),
            (4, 863, 393, 35, 26, 0.4, 0.88, 1),
            (12, 780, 136, 18, 22, 0.4, 0.74, 1),
            (11, 460, 730, 18, 18, 0.33, 0.83, 0),
            (11, 85, 903, 23, -12, 0.3, 1, 0),
            (12, 201, 426, 13, 21, 0.2, 0.9, 0),
        ],
        "花瓣 · 微风",
    )
    leaves(
        p,
        bank,
        [
            (4, 988, 355, 84, 51, 2.7, 0.79, 0),
            (2, -1, 703, 157, 32, 3.7, 0.79, 0),
            (8, 927, 958, 167, 22, 4.2, 0.81, 1),
            (0, 72, 988, 99, 9, 2.5, 0.91, 0),
        ],
        "近景 · 草叶",
    )
    beads(
        p,
        [
            (0, 808, 528, 21, 5, 0.35, 0.93),
            (1, 843, 498, 8, 3, 0.4, 0.73),
            (2, 139, 382, 13, 7, 0.7, 0.74),
            (5, 218, 471, 7, 15, 0.41, 0.87),
            (6, 770, 775, 19, 21, 0.65, 0.88),
        ],
        "水滴 · 光点",
    )
    dust(
        p,
        592,
        486,
        (0, 12, 1000, 1000),
        [(112, 701, 6), (244, 535, 7), (533, 623, 4), (835, 812, 6), (375, 917, 4)],
        sat(0.87 * a + soft(letters, 6) * 4),
        "dbfaff",
    )
    return finish(p, 5, "05 天气之子 · 云间放晴")
