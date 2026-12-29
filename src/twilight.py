"""Kataware-doki. Three views of twilight at the crater rim."""

import cv2 as cv
import numpy as np

from cut import blur, byte, f, ramp, s, sat, tint
from series import (
    dust,
    figure,
    finish,
    lettering,
    local_luma,
    movie_title,
    offset,
    plate,
    points,
    refine_edge,
    stars_and_comet,
    still,
)
from studio import SHAPE, Poster, X, Y, frame, haze, soft, toned

TAKI = """
593 -9 578 39 551 35 507 35 549 61 511 73 474 96 427 125 473 127 423 191
461 181 444 219 436 281 459 257 457 310 462 367 469 405 486 365 513 447 417 453
387 458 378 465 371 486 350 493 322 522 289 590 219 615 211 627 193 648 186 675
124 1092 1016 1092 1008 963 1007 885 1000 703 996 683 985 674 982 666 967 657
890 622 888 595 879 570 865 551 858 549 852 528 816 489 838 453 848 433 856 402
869 428 878 408 883 360 897 329 902 346 912 326 919 296 942 327 933 232 953 268
953 226 946 184 934 159 982 162 943 138 894 95 918 91 943 80 894 64 837 40 872 36
832 21 776 10 738 10 768 -7 677 -6 626 17 635 -9
"""
NIGHT = [
    (0, "090e33"),
    (54, "11265d"),
    (92, "36448e"),
    (128, "905ca4"),
    (171, "df7294"),
    (201, "ff9d79"),
    (228, "ffd399"),
    (254, "fffad8"),
]
DUSK = [
    (0, "070a2a"),
    (25, "101431"),
    (38, "1c2651"),
    (50, "34396b"),
    (61, "785079"),
    (66, "a46671"),
    (76, "eca487"),
    (84, "f8b996"),
    (99, "ffe5b0"),
    (162, "fffedc"),
]


def twine(p, seed, height, slant, amp, phase, width, sigma=0, op=1):
    """Sample a continuous, twisting braided cord across the print."""
    center = (
        height + (X - 500) * slant + amp * np.sin(phase + 0.006 * X) + 14 * np.sin(0.0125 * X + phase)
    )
    thickness = width * (0.78 + 0.28 * np.sin(0.011 * X + phase))
    v = (Y - center) / thickness
    alpha = s(1.13, 0.81, np.abs(v))
    wave = X * 0.72 + seed
    woven = 0.5 + 0.5 * np.sin(wave + 4.9 * np.abs(v) + 1.05 * np.sign(v))
    luma = 137 - 70 * v + 42 * woven - 65 * v * v
    rgb = ramp(
        luma,
        [
            (0, "3e0836"),
            (64, "9a0c41"),
            (123, "e72a39"),
            (174, "ff5545"),
            (201, "ffb34f"),
            (235, "ffedd3"),
        ],
    )
    if sigma:
        rgb = soft(rgb, sigma * 0.76)
        alpha = soft(alpha, sigma)
    p.light("结绳 · 漫反射", "fa0655", soft(alpha, 7), 0.21 * op)
    p.add("组纽 · " + ("前" if sigma else "后"), np.dstack([byte(rgb), byte(255 * alpha)]), op)


def evening(p, box, flip=False):
    cloud = still("y9410.jpg")
    if flip:
        cloud = cloud[:, ::-1].copy()
    p.group("01  日落 · 云海")
    glow = frame(cloud, *box)
    p.add("云峰 · 霞色", toned(glow, NIGHT, 0.74, 1.21, 153), smart=True)
    stars = plate("k7.png", (210, 0, 1300))
    violet = toned(
        stars, [(0, "030823"), (53, "08134b"), (84, "26388b"), (152, "945790"), (240, "ff8899")], 0.9
    )
    p.add("深空 · 町的彼端", violet, 0.95, mask=s(405, 46, Y + 0.04 * X), smart=True)
    p.light("云底 · 蓝调", "171442", s(552, 955, Y), 0.71, "multiply")
    p.light("深空 · 边缘", "100728", s(733, 1020, Y), 0.53, "multiply")


def grade_twilight(raw, boy, eyes, iris):
    v = local_luma(raw, 0.48)
    h, w = v.shape
    yy, xx = np.ogrid[:h, :w]
    shade = cv.bilateralFilter(f(v), 11, 6, 3.6)
    v = v * 0.27 + shade * 0.73
    skin = ramp(v * 0.66 + shade * 0.34, DUSK)
    hair = ramp(
        v * 0.64 + shade * 0.36,
        [
            (0, "060720"),
            (24, "080b26"),
            (36, "171630"),
            (43, "252749"),
            (56, "47436c"),
            (66, "a17e99"),
            (86, "d19196"),
            (133, "ffce93"),
        ],
    )
    if boy:
        zone = s(504, 530, xx) * s(902, 865, xx) * s(140, 193, yy) * s(639, 619, yy)
        neck = s(541, 568, xx) * s(738, 702, xx) * s(626, 596, yy) * s(511, 548, yy)
        zone = np.maximum(neck, zone * s(588, 555, yy))
        outfit = ramp(
            v * 0.44 + shade * 0.56,
            [
                (15, "060c24"),
                (31, "080c2b"),
                (38, "101c44"),
                (44, "282d53"),
                (52, "4e5173"),
                (64, "8586ab"),
                (77, "9e86a8"),
                (114, "ffd4b3"),
            ],
        )
        hair = tint(hair, outfit, s(451, 577, yy))
    else:
        zone = s(574, 527, yy)
    face = tint(hair, skin, zone * s(39, 60, shade))
    # The pale iris reflections and eye whites are different colours at the same exposure.
    whites = blur(np.maximum.reduce([points(v.shape, island) for island in eyes.split("|")]), 1.55)
    eye = ramp(
        v,
        [
            (0, "070a29"),
            (32, "17142a"),
            (52, "4e3453"),
            (71, "9a859c"),
            (81, "debbc2"),
            (93, "fff5dc"),
            (116, "fffdf3"),
        ],
    )
    face = tint(face, eye, whites)
    for cx, cy, rx, ry in iris:
        q = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
        pup = ramp(
            v,
            [
                (0, "08102a"),
                (26, "090c21"),
                (38, "251831"),
                (45, "583244"),
                (56, "ac6443"),
                (64, "e59958"),
                (78, "fff1b7"),
                (87, "fffef4"),
            ],
        )
        face = tint(face, pup, s(1.45, 0.79, q) * whites)
    face = cv.bilateralFilter(f(face), 7, 16, 2.2)
    return blur(face, 0.54)


def taki(output):
    p = Poster(output)
    evening(p, (73, -64, 1150))
    p.light("晚照 · 金边", "ff923f", haze(765, 483, 189, 104), 0.46)
    p.light("暮色 · 西沉", "ff6175", haze(784, 545, 358, 12, -5), 0.22)
    p.group("02  记忆 · 彗星")
    stars_and_comet(p, 764, 203, -51, 0.90, 41, "49e5ff", "f1feff")
    dust(
        p,
        36,
        734,
        (0, 0, 1000, 400),
        [(682, 76, 4), (792, 310, 5), (944, 185, 7), (102, 164, 4)],
        s(66, 334, Y),
        "f1e5ff",
        0.61,
    )
    twine(p, 29, 541, -0.36, 49, 1.6, 3.33, 0, op=0.94)
    raw = still("y9421.jpg")
    guide = points(raw.shape[:2], TAKI)
    guide *= 1 - points(guide.shape, "521 445 522 430 528 446")
    matte = refine_edge(raw, guide)
    # The collar follows the jaw below the sunlit cheek.
    graded = grade_twilight(
        raw,
        True,
        "688 278 707 258 737 257 754 266 752 300 743 310 721 311 703 300 692 286|825 287 850 285 869 296 850 340 831 332 823 316 829 297 823 289",
        [(725, 284, 15, 26), (841, 314, 11, 23)],
    )
    p.group("03  立花瀧 · 回首")
    a = figure(
        p,
        raw,
        graded,
        matte,
        (315, 0, 1050),
        [(726, 284, 50, 35), (843, 313, 36, 36), (785, 432, 45, 20)],
        "泷 · 眉眼与领口",
    )
    p.group("04  片割时 · 逆光")
    glint = sat(a - offset(a, -2.35, -1.7))
    warm = haze(606, 441, 225, 453)
    cheek = haze(490, 415, 45, 82, 20)
    p.light("下颌 · 暖灰收线", "512239", sat(a - offset(a, -2.2, -1.2)) * cheek, 0.73, "multiply")
    warm = warm * (1 - 0.96 * cheek)
    p.light("金光 · 发缘", "ffc474", (glint + 0.5 * soft(glint, 5)) * warm, 0.97)
    p.light("碎光 · 发梢", "ff914d", soft(glint, 18) * warm, 3.8)
    p.light("天光 · 蓝紫", "9282ff", sat(a - offset(a, 1.4, 1.7)) * s(470, 5, X), 0.49)
    p.light("晚霞 · 耳侧", "db435f", a * haze(132, 422, 142, 242, 16), 0.22)
    p.light("斜阳 · 下颌", "ff9949", a * haze(564, 469, 167, 189, -32), 0.32)
    p.light("霞光 · 脸颊", "ef656c", a * haze(359, 359, 101, 60), 0.13, "multiply")
    p.light("余晖 · 眼睑", "ffd099", a * haze(492, 302, 94, 167), 0.13)
    p.light("夜蓝 · 后颈", "544bbd", a * haze(208, 111, 216, 445), 0.24)
    p.light("夹克 · 蓝影", "070830", a * s(605, 956, Y), 0.74, "multiply")
    p.light("肩头 · 紫", "8a6eff", a * haze(145, 575, 184, 64, 12), 0.27)
    p.light("日光 · 飞霞", "ff7840", haze(602, 505, 226, 58, 4) + haze(635, 500, 143, 187), 0.34)
    letters = lettering(p, "Taki", "立花 瀧", (343, 288, 767, 7, 138, 314, 903))
    p.group("06  组纽 · 时间的结")
    twine(p, 24, 999, -0.19, 77, -0.92, 8.1, 1.1)
    dust(
        p,
        66,
        290,
        (0, 120, 1000, 1000),
        [(136, 428, 4), (814, 703, 7), (567, 815, 5), (707, 552, 4)],
        sat(soft(letters, 6) * 3 + haze(388, 275, 289, 251) + 0.44 * a),
        "ffdfa2",
    )
    p.light("橘色余辉", "ff5646", haze(954, 837, 116, 244, 21), 0.42)
    return finish(p, 1, "01 你的名字 · 立花泷")


def encounter(output):
    p = Poster(output)
    p.group("01  天顶 · 入夜")
    box = (206, -437, 1526)
    top = plate("k7.png", (218, -65, 1398))
    deep = [
        (0, "090922"),
        (35, "080c34"),
        (73, "101d55"),
        (121, "253f88"),
        (194, "ed958a"),
        (254, "ffebbe"),
    ]
    p.add("天幕 · 绀色", toned(top, deep, 0.94), smart=True)
    raw = still("y9474.jpg")
    sheet = frame(raw, *box)
    grade = [
        (0, "060922"),
        (41, "0f1748"),
        (65, "202569"),
        (92, "3b429c"),
        (141, "965ea8"),
        (179, "f57e97"),
        (205, "ffa07c"),
        (233, "ffd7a1"),
        (255, "fffae6"),
    ]
    scene = toned(sheet, grade, 0.8, 1.08, 121)
    p.add("晚霞 · 火山口", scene, mask=np.broadcast_to(s(284, 382, Y), SHAPE), smart=True)
    p.light("入夜 · 靛蓝", "191456", s(500, 147, Y), 0.48, "multiply")
    p.light("云影 · 淡紫", "b942d1", haze(1006, 372, 241, 327, 22), 0.26)
    p.light("左侧微光", "00a3fb", haze(43, 335, 397, 165, -44), 0.29)
    p.light("火山岩 · 近岸", "160d40", s(892, 1010, Y), 0.77, "multiply")
    p.group("02  分离的星轨")
    dust(
        p,
        138,
        1687,
        (0, 0, 1000, 640),
        [(162, 223, 6), (244, 54, 5), (284, 409, 4), (665, 326, 7), (826, 172, 6), (78, 331, 4)],
        sat(s(160, 575, Y) + haze(503, 270, 249, 58)),
        "daeaff",
        0.72,
    )
    stars_and_comet(p, 368, 161, -34, 1.36, 42, "00ccff", "eaffff", 1.18)
    stars_and_comet(p, 529, 119, -51, 0.89, 86, "ff327e", "fff0ec", 1.03)
    p.light("分裂 · 暖桃", "ff366f", haze(554, 92, 217, 22, -52), 0.34)
    p.light("星芒 · 水蓝", "44ddff", haze(369, 161, 144, 2) + haze(369, 161, 38, 27), 0.6)
    p.light("星芒 · 鲜红", "ff4272", haze(529, 119, 82, 1.63) + haze(529, 119, 37, 16), 0.68)
    p.group("03  山巅 · 再会")
    yy, xx = np.ogrid[: raw.shape[0], : raw.shape[1]]
    v = local_luma(raw, 0.26)
    bg = np.median(v[:, 736:765], axis=1)[:, None]
    bg = bg + (np.median(v[:, 1180:1220], axis=1)[:, None] - bg) * sat((xx - 760) / 433)
    silhouette = s(22, 46, bg - v)
    m = f(silhouette * s(755, 772, xx) * s(1186, 1167, xx) * s(818, 401, yy))
    m = s(0.18, 0.82, blur(m, 0.93)) * (yy > 129)
    shadow = [
        (0, "05061e"),
        (28, "09102c"),
        (37, "131432"),
        (47, "272042"),
        (62, "654055"),
        (79, "a85961"),
        (118, "cb6273"),
        (166, "e97160"),
        (212, "ffc29b"),
        (255, "fff9d1"),
    ]
    v = cv.bilateralFilter(v, 9, 5.5, 2.4)
    person = ramp(v, shadow)
    # Preserve facial colour separation in the two small half-tones.
    zone = s(359, 305, np.arange(v.shape[0])[:, None]) * s(128, 137, np.arange(v.shape[0])[:, None])
    face = ramp(
        v,
        [
            (0, "080924"),
            (31, "101029"),
            (40, "231734"),
            (47, "995869"),
            (55, "c57772"),
            (62, "c17672"),
            (79, "ffa190"),
        ],
    )
    person = tint(person, face, zone * 0.85)
    person = tint(person, ramp(v, grade), s(577, 701, yy) * 0.42)
    edge = sat(m - blur(m, 2.1))
    person = tint(person, blur(f(person), 1.7), edge)
    person = tint(person, (f(person) * 0.42), sat(edge * 2.98) * s(681, 517, yy))
    a = figure(
        p,
        raw,
        person,
        m,
        box,
        [(906, 248, 80, 75), (1040, 300, 63, 64), (937, 405, 71, 68)],
        "隔着三年 · 两人",
    )
    p.group("04  光线 · 黄昏")
    sun = haze(497, 824, 156, 68)
    p.light("远方 · 云上金光", "ff7439", sun * (1 - a * 0.86), 0.65, "linear dodge")
    rim = sat(a - offset(a, 1, -2.3)) + sat(a - offset(a, -1.8, -1))
    p.light("轮廓 · 琥珀", "ffa968", (rim + soft(rim, 3) * 0.67) * s(315, 550, Y) * s(746, 628, Y), 0.26)
    p.light("发梢 · 星蓝", "728bff", sat(a - offset(a, 1.4, 1.9)) * s(615, 431, Y), 0.29)
    hand = haze(444, 707, 16, 19, 18)
    p.light("垂手 · 夕照", "ff7535", hand, 0.43)
    p.light("黄昏 · 侧脸", "ff915a", haze(487, 470, 66, 46), 0.13)
    p.light("地平线 · 余晖", "ff7558", haze(478, 819, 562, 20), 0.35)
    p.light("霞光 · 余韵", "fc8193", haze(552, 756, 166, 132), 0.17)
    p.light(
        "日心 · 一线",
        "ffe1a3",
        (haze(503, 814, 74, 0.89) + haze(503, 814, 0.81, 68) + haze(503, 814, 31, 36)) * (1 - a * 0.79),
        0.68,
    )
    p.group("05  题字 · 君の名は。")
    movie_title(p, "君の名は。", 362, 518, 263, 0.18)
    p.group("06  空中的余火")
    dust(
        p,
        727,
        186,
        (0, 720, 1000, 1000),
        [(133, 752, 7), (713, 706, 5), (314, 873, 6), (866, 912, 6)],
        0,
        "fff6bd",
        0.89,
    )
    p.light("山石 · 晚光", "e74354", haze(462, 967, 123, 58, 3), 0.39)
    return finish(p, 2, "02 你的名字 · 黄昏之时")


# Selection in the 850..1700 crop. Keep the three breaks of sky between loose strands.
MITSUHA = """
194 69 208 77 258 89 291 91 309 87 335 77 375 74 418 62 453 60 488 64 515 73 533 87
556 95 593 124 617 146 637 173 653 213 668 276 675 336 674 383 665 436 651 471 634 501
626 510 637 469 602 517 595 519 601 500 577 523 571 525 574 513 551 531 547 528 550 513
534 523 536 516 523 522 521 601 542 608 547 615 555 655 582 668 648 691 669 698 687 695
710 703 715 712 739 718 747 743 754 799 761 889 773 1092 87 1092 113 923 147 765 154 756
164 752 169 732 180 727 201 725 251 705 310 679 328 661 342 656 364 603 370 596 382 594
377 553 346 557 337 555 316 536 281 552 273 552 279 533 260 548 257 546 259 517
229 548 223 561 217 554 214 538 211 562 197 552 190 532 187 502 188 482 195 454 163 495
148 528 143 553 135 536 133 507 140 470 154 424 171 383 146 413 120 452 105 487
99 515 95 496 99 463 112 420 138 375 167 338 159 327 151 265 154 241 174 193 147 219 129 255
130 235 139 210 156 181 180 151 213 122 246 105 216 101 201 94 195 83
"""


def mitsuha(output):
    p = Poster(output)
    evening(p, (52, -62, 1140), True)
    p.light("云隙 · 夕阳", "ff7458", haze(220, 524, 207, 121), 0.54)
    p.light("暮色 · 下沉", "180a36", s(556, 939, Y), 0.78, "multiply")
    p.group("02  彗星 · 另一半")
    stars_and_comet(p, 244, 194, -135, 0.9, 91, "ff367b", "fff7eb", 1.12)
    dust(
        p,
        86,
        757,
        (0, 0, 1000, 428),
        [(153, 174, 6), (261, 327, 5), (235, 55, 4), (346, 269, 5)],
        s(53, 385, Y),
        "ffe3ff",
        0.76,
    )
    twine(p, 21, 450, 0.31, 45, 0.13, 3.3, 0, 0.94)
    raw = still("y9419.jpg")[:, 850:1700].copy()
    matte = refine_edge(raw, points(raw.shape[:2], MITSUHA))
    v = local_luma(raw, 0.35)
    v = cv.bilateralFilter(f(v), 9, 5, 2.9)

    def area(poly, b=1.1):
        return blur(points(v.shape, poly), b)

    skin = area(
        "222 294 244 209 289 133 484 216 519 284 599 292 596 408 527 495 521 619 504 624 485 681 470 681 471 663 444 660 443 632 433 624 395 615 383 611 378 555 353 567 289 518 252 465 236 361"
    )
    hair = ramp(
        v,
        [(0, "06061f"), (30, "101029"), (35, "171636"), (52, "3f426a"), (85, "956988"), (146, "e98b83")],
    )
    complexion = ramp(
        v,
        [
            (0, "0b0a22"),
            (33, "101029"),
            (46, "3d2649"),
            (54, "8d5567"),
            (68, "ce8281"),
            (79, "faa47f"),
            (86, "ffbb97"),
            (99, "ffd5a1"),
            (136, "fffddd"),
        ],
    )
    head = tint(hair, complexion, skin * s(36, 58, v))
    for eye, cx, cy, rx, ry in [
        (
            "256 337 268 322 285 318 301 323 310 340 302 360 285 371 274 374 268 372 262 363",
            293,
            344,
            14,
            29,
        ),
        (
            "387 297 400 280 425 277 447 282 460 301 447 322 416 334 405 334 397 329 391 317",
            429,
            306,
            17,
            27,
        ),
    ]:
        whites = area(eye, 1.96)
        yy, xx = np.ogrid[: v.shape[0], : v.shape[1]]
        q = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
        iris = ramp(
            v,
            [
                (0, "07071c"),
                (30, "120b27"),
                (44, "5b2d36"),
                (57, "b95643"),
                (77, "ffa94e"),
                (86, "fff8cc"),
                (90, "fffdfa"),
            ],
        )
        sclera = ramp(
            v, [(11, "0a0b21"), (36, "150d29"), (59, "bb827e"), (83, "ffe5cc"), (93, "fffef9")]
        )
        head = tint(head, tint(sclera, iris, s(1.51, 0.78, q)), whites)
    cloth = ramp(
        v,
        [
            (0, "060623"),
            (30, "0b0c29"),
            (47, "27325a"),
            (56, "464778"),
            (67, "7c799a"),
            (85, "dbb6bc"),
            (99, "ffe3ce"),
            (153, "fff9dd"),
        ],
    )
    bow = area(
        "369 666 395 661 451 683 471 680 492 681 543 661 576 666 573 749 588 768 536 831 490 740 467 740 414 853 374 808 356 772 371 755"
    )
    graded = tint(cloth, head, np.maximum(s(592, 551, np.arange(len(v))[:, None]), skin))
    graded = tint(
        graded,
        ramp(v, [(11, "180828"), (25, "400831"), (34, "9b1746"), (43, "e63445"), (53, "ff7449")]),
        bow,
    )
    graded = blur(cv.bilateralFilter(f(graded), 7, 17, 2.4), 0.58)
    p.group("03  宮水三葉 · 迎风")
    box = (-279, 9, 1047)
    # The still is narrower than the frame. Prevent a reflected copy beyond the left edge.
    alpha = np.pad(matte, ((0, 0), (300, 0)))
    raw = np.pad(raw, ((0, 0), (300, 0), (0, 0)))
    graded = np.pad(graded, ((0, 0), (300, 0), (0, 0)))
    a = figure(
        p,
        raw,
        graded,
        alpha,
        (box[0] + 300, *box[1:]),
        [(585, 345, 41, 35), (723, 305, 53, 35), (654, 470, 46, 21)],
        "三叶 · 眼神与领结",
    )
    p.group("04  暮光 · 侧颜")
    rim = sat(a - offset(a, 2.0, -1.8))
    warm = haze(389, 491, 196, 317)
    p.light("发梢 · 背光", "100933", a * haze(412, 425, 114, 146), 0.37, "multiply")
    p.light("发梢 · 橘金", "ffc366", (rim + 0.46 * soft(rim, 5)) * warm, 0.85)
    p.light("发丝 · 透光", "ff8745", soft(rim, 15) * warm, 3.3)
    p.light("夜色 · 发顶", "7f79ef", a * haze(891, 172, 245, 383), 0.24)
    p.light("碎光 · 凉色", "8f9cff", sat(a - offset(a, -1.2, 1.8)) * haze(827, 260, 236, 406), 0.51)
    p.light("暮光 · 颊", "ff5961", a * haze(660, 368, 115, 42, -12), 0.17, "multiply")
    p.light("夕阳 · 脸侧", "ffc270", a * haze(508, 359, 108, 169, -21), 0.28)
    p.light("披肩 · 夜蓝", "190e47", a * s(623, 919, Y), 0.75, "multiply")
    p.light("右肩 · 反光", "716aff", a * haze(939, 659, 146, 99, 20), 0.29)
    p.light("残照 · 衣领", "ff6166", haze(448, 539, 181, 41, -12), 0.28)
    letters = lettering(p, "Mitsuha", "宮水 三葉", (299, 207, 764, 7, 150, 219, 879), weight=0.006)
    p.group("06  组纽 · 回声")
    twine(p, 44, 1033, 0.18, 61, 1.93, 7.9, 1.08)
    dust(
        p,
        407,
        361,
        (0, 178, 1000, 1000),
        [(54, 544, 7), (222, 615, 6), (566, 688, 5), (837, 821, 4)],
        sat(soft(letters, 7) * 3 + haze(592, 331, 217, 216) + 0.77 * a),
        "fff1bd",
    )
    p.light("暖风 · 边缘", "ff5048", haze(34, 852, 125, 213, 21), 0.27)
    return finish(p, 3, "03 你的名字 · 宫水三叶")
