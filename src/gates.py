"""The coast, the doorway and the night sky of the Ever-After."""

import cv2 as cv
import numpy as np
from PIL import Image

from cut import blur, byte, f, ramp, s, sat, tint
from series import (
    dust,
    figure,
    finish,
    lettering,
    local_luma,
    mask_at,
    movie_title,
    offset,
    plate,
    points,
    refine_edge,
    still,
)
from studio import SHAPE, K, Poster, X, Y, frame, haze, soft, toned
from weather import place, sprite

SUZUME = """
106 740 130 662 140 648 177 632 200 590 239 530 265 494 270 449 279 413 306 338
281 374 257 401 245 408 255 399 277 365 299 320 324 255 344 202 373 132 389 107
411 92 430 90 448 102 478 70 506 54 536 47 586 44 617 46 624 32 633 24 624 38
622 48 638 51 649 33 664 18 678 11 696 8 680 12 659 29 645 48 643 55 664 65
680 64 702 75 721 93 734 104 747 128 756 161 769 196 772 228 767 257 752 293
728 325 706 419 688 501 677 531 665 556 674 522 679 467 683 403 666 422 603 477
595 480 584 477 553 460 545 475 554 488 554 507 564 507 592 517 627 536 633 556
660 570 680 588 694 609 700 649 698 715 723 740
"""
PONYTAIL = """
377 455 384 327 393 265 402 216 404 251 424 303 438 336 426 337 415 346
428 341 438 345 439 357 422 410 400 406 395 410 386 439
"""
COAST = [
    (0, "040c27"),
    (50, "08224c"),
    (87, "08386a"),
    (114, "036186"),
    (139, "008daa"),
    (182, "35dce0"),
    (224, "ebfbe5"),
    (254, "fffdce"),
]


def petals():
    original = still("s0.jpg")
    bag = []
    for i, (x, y, x2, y2) in enumerate(
        [(1700, 440, 1895, 606), (2250, 1090, 2440, 1235), (395, 1450, 605, 1636)]
    ):
        raw = original[y:y2, x:x2]
        r, g, b = cv.split(f(raw))
        if i == 1:
            a = s(3, 67, r - g) * s(107, 162, r)
        elif i == 2:
            a = s(-3, 31, r - b) * s(37, 79, g)
        else:
            a = refine_edge(
                raw,
                points(
                    r.shape,
                    "36 129 75 117 91 100 114 68 112 54 122 31 133 22 141 41 135 79 123 110 113 125 94 135 66 137",
                ),
                4,
            )
        a = blur(a, 1.25)
        a = s(0.27, 0.77, a)
        bag.append(sprite(byte(f(raw) * [1.16, 1.1, 1.07]), a))
    return bag


def wind(p, bank, items, name):
    plane = Image.new("RGBA", SHAPE)
    for i, x, y, width, angle, r, o, flip in items:
        place(plane, bank[i], x, y, width, angle, r, o, flip)
    p.add(name, plane)


def shore(p, side):
    p.group("01  海岸 · 此岸与彼岸")
    sky = still("z28.png")
    star = frame(sky if side == 1 else sky[:, ::-1].copy(), 122, 0, 655)
    p.add(
        "常世 · 星河",
        toned(
            star,
            [
                (0, "050625"),
                (38, "121136"),
                (73, "243378"),
                (114, "793998"),
                (166, "e477ac"),
                (212, "ffad83"),
                (247, "fff3bc"),
            ],
            0.61,
        ),
        smart=True,
    )
    p.light("暮色 · 星尘", "281349", s(445, 33, Y), 0.34, "multiply")
    sea = still("z16.jpg")[:714, 801:]
    if side < 0:
        sea = sea[:, ::-1].copy()
    water = frame(sea, 11, -297, 714)
    p.add(
        "海岸 · 浮光",
        toned(water, COAST, 0.76, 1.17, 112),
        mask=np.broadcast_to(s(417, 593, Y), SHAPE),
        smart=True,
    )
    p.light("向晚 · 远海", "213057", haze(694, 562, 714, 77), 0.35, "multiply")
    p.light("潮汐 · 蓝", "030b34", s(564, 864, Y), 0.96, "multiply")
    p.light("暮色 · 深蓝", "080d35", s(615, 992, Y), 0.63, "normal")
    u = 858 if side == 1 else 150
    p.light("海面 · 水汽", "32ebfc", haze(u, 585, 245, 64), 0.34)
    p.light("海上 · 浅金", "ffb756", haze(u, 543, 231, 70), 0.40)
    p.light("海平线 · 金边", "ffced4", haze(u, 545, 273, 3), 0.47)
    p.light("海面 · 涟漪", "41f8ff", haze(u + 42, 653, 87, 1.6) + haze(u - 50, 635, 49, 2.1), 0.29)
    p.group("02  来风 · 彼岸花瓣")
    bank = petals()
    wind(
        p,
        bank,
        [
            (2, 936, 203, 38, 16, 0.4, 0.8, 0),
            (0, 82, 316, 31, -48, 0.52, 0.84, 0),
            (1, 49, 463, 39, 19, 0.45, 0.93, 1),
            (0, 849, 386, 22, 133, 0.7, 0.81, 1),
            (1, 734, 81, 23, 7, 0.45, 0.96, 1),
            (2, 308, 102, 27, -27, 0.5, 0.82, 0),
        ],
        "风起 · 零落",
    )
    dust(
        p,
        350,
        738,
        (0, 0, 1000, 540),
        [(126, 118, 6), (913, 158, 7), (847, 324, 6), (544, 73, 4)],
        s(291, 542, Y),
        "f4f5ff",
        0.55,
    )
    return bank


def suzume(output):
    p = Poster(output)
    bank = shore(p, 1)
    p.group("03  岩戸鈴芽 · 回望")
    raw = still("z16.jpg")[:718].copy()
    v = local_luma(raw, 0.38)
    guide = points(v.shape, SUZUME) * (1 - points(v.shape, PONYTAIL))
    guide *= 1 - points(v.shape, "358 556 363 501 362 534")
    alpha = refine_edge(raw, guide, 5)
    y = cv.bilateralFilter(v, 9, 5.1, 3)
    r, g, b = cv.split(f(raw))
    blush = ramp(
        y,
        [
            (0, "130b26"),
            (44, "25132c"),
            (77, "703346"),
            (110, "bc655d"),
            (126, "ed9371"),
            (168, "ffa67b"),
            (210, "ffcb96"),
            (242, "fff5d1"),
        ],
    )
    night = ramp(
        y,
        [
            (0, "050822"),
            (40, "0b0e28"),
            (64, "171938"),
            (78, "222544"),
            (97, "4d4368"),
            (126, "6875a3"),
            (204, "c8dded"),
            (240, "fff7dc"),
            (255, "fffaf4"),
        ],
    )
    warm = s(13, 39, blur(r - b, 0.92))
    hair = tint(f(raw), night, 0.84)
    skin = tint(f(raw), blush, 0.87)
    graded = tint(hair, skin, warm)
    for edge, cx, cy, rx, ry in [
        ("553 265 565 251 583 249 602 251 616 259 612 290 595 307 570 301 554 288", 576, 273, 16.5, 22),
        ("665 303 687 282 704 280 709 302 698 324 683 336 665 332", 681.4, 308, 13.1, 22.7),
    ]:
        yy, xx = np.ogrid[: len(y), : y.shape[1]]
        q = ((xx - cx + 0.31 * (yy - cy)) / rx) ** 2 + ((yy - cy) / ry) ** 2
        eye = ramp(
            y,
            [
                (0, "07061a"),
                (39, "160c21"),
                (86, "633334"),
                (121, "cf672f"),
                (146, "ffcf76"),
                (171, "fffadb"),
            ],
        )
        white = ramp(
            y,
            [
                (3, "080925"),
                (56, "160c26"),
                (95, "915b77"),
                (133, "dac2be"),
                (154, "faedde"),
                (194, "fffff9"),
            ],
        )
        iris = s(1.18, 0.85, q)
        # Preserve the small change in value between the bright specular and the sclera.
        edge_band = s(0.68, 1.0, q) * s(1.28, 1.01, q) * s(112, 145, y)
        light = s(155, 174, y)
        detail = tint(white, eye, iris)
        detail *= 1 - (edge_band * (1 - light) * 0.29)[:, :, None]
        graded = tint(graded, detail, blur(points(v.shape, edge), 1.43))
    lip = points(v.shape, "591 406 602 404 616 406 622 411 620 415 601 410")
    graded = tint(graded, [255, 236, 207], blur(lip, 1.2) * s(59, 119, y))
    graded = blur(cv.bilateralFilter(f(graded), 9, 18, 2.8), 0.62)
    box = (221, -113, 831)
    a = figure(
        p,
        raw,
        graded,
        alpha,
        box,
        [(582, 276, 49, 40), (692, 310, 35, 37), (610, 409, 30, 19)],
        "铃芽 · 琥珀瞳",
    )
    p.group("04  天光 · 黄昏")
    gold = sat(a - offset(a, 2.4, -1.6)) * haze(226, 449, 186, 313)
    pink = sat(a - offset(a, -1.7, 1.7)) * haze(552, 247, 253, 439)
    p.light("发丝 · 浅金", "ffc85a", gold + 0.71 * soft(gold, 5), 0.91)
    p.light("发丝 · 透光", "ff9845", soft(gold, 14), 4.3)
    p.light(
        "发梢 · 海上微光", "36bedb", sat(a - offset(a, -1.74, -0.69)) * haze(573, 733, 53, 145), 0.56
    )
    p.light("耳旁 · 紫", "a768ff", a * haze(214, 251, 207, 177), 0.23)
    p.light("右侧 · 玫红", "ff5395", pink + 0.69 * soft(pink, 6), 0.65)
    p.light("脸侧 · 暖色", "ff9a58", a * haze(448, 583, 173, 117), 0.17)
    p.light("面颊 · 红晕", "fa6666", a * haze(416, 501, 61, 27, 21), 0.17, "multiply")
    p.light("双肩 · 海色", "062647", a * s(663, 1007, Y + 0.009 * X), 0.78, "multiply")
    p.light("书包 · 侧光", "069eec", a * haze(119, 867, 201, 87, -21), 0.24)
    p.light("衣领 · 反光", "28d4e8", a * haze(459, 766, 112, 40, 16), 0.28)
    p.light("海面 · 琥珀", "ffb763", haze(841, 531, 147, 19, -9), 0.34)
    letters = lettering(p, "Suzume", "岩戸 鈴芽", (346, 774, 781, 8, 154, 790, 907), weight=0.004)
    p.group("06  风过 · 余晖")
    wind(
        p,
        bank,
        [
            (1, 932, 642, 58, 14, 0.67, 0.92, 1),
            (2, 127, 660, 46, 116, 0.47, 0.95, 0),
            (0, 191, 73, 66, 24, 1.5, 0.82, 1),
            (2, 451, 903, 41, 3, 0.65, 0.87, 1),
            (1, 795, 447, 32, 13, 0.29, 0.88, 1),
        ],
        "花影 · 近处",
    )
    wind(
        p,
        bank,
        [
            (0, 36, 937, 157, 5, 3.25, 0.95, 0),
            (1, 971, 315, 111, 40, 2.46, 0.78, 0),
            (1, 520, 1015, 132, 6, 3, 0.81, 1),
        ],
        "花影 · 虚焦",
    )
    dust(
        p,
        316,
        348,
        (0, 0, 1000, 1000),
        [(94, 818, 7), (412, 715, 5), (931, 467, 6), (734, 566, 8), (575, 860, 5)],
        sat(0.56 * a + soft(letters, 5) * 4 + haze(419, 461, 223, 231)),
        "fff3aa",
    )
    return finish(p, 7, "07 铃芽户缔 · 岩户铃芽")


# The door, vines and figure use pixel coordinates relative to x=549, y=41 of z2.
TRAVELER = """
332 335 335 311 347 297 357 293 373 292 372 279 375 283 375 292 382 287 382 293
390 311 393 335 396 349 391 357 378 371 385 390 413 399 435 442 438 453
461 469 489 502 502 502 510 510 526 512 526 521 511 522 501 530 485 524 471 504
431 472 418 478 404 473 399 498 414 550 420 604 417 671 404 675 400 699
401 755 396 844 401 869 395 880 381 880 375 871 381 842 372 682 349 682 345 731
348 768 339 878 346 889 339 900 319 903 313 899 320 878 318 754 322 686 306 681
308 624 315 556 327 508 328 483 319 481 319 502 292 581 286 602 294 607 291 620
295 625 285 631 273 617 278 577 290 517 303 477 296 474 316 405 326 399 342 392
350 376 346 368 332 354
"""
JAMB = """199 107 385 106 456 93 551 92 593 106 596 833 631 835 654 837 657 882 596 885
596 890 203 889 182 863 153 867 126 889 57 887 56 821 70 803 159 812 171 774
201 770 202 662"""
OPENING = """224 131 554 131 519 152 519 827 554 865 226 868"""


def doorway(output):
    p = Poster(output)
    p.group("01  废墟 · 夜色")
    ruin = plate("s3.jpg", (3, -42, 994))
    steps = [
        (0, "020420"),
        (40, "080c2b"),
        (70, "0c193c"),
        (118, "0b3652"),
        (147, "124068"),
        (175, "235880"),
        (211, "4793aa"),
        (232, "7bc2ce"),
        (250, "c8f8ef"),
    ]
    p.add("水面 · 旧温泉街", toned(ruin, steps, 0.97), smart=True)
    galaxy = plate("z28.png", (105, -10, 730))
    night = toned(
        galaxy,
        [
            (0, "051337"),
            (33, "0d1137"),
            (66, "271964"),
            (101, "6e328f"),
            (149, "ea739f"),
            (190, "ffbf91"),
            (249, "fff5df"),
        ],
        0.77,
    )
    p.add("银河 · 流光", night, mask=np.broadcast_to(s(575, 418, Y), SHAPE), smart=True)
    p.light("星夜 · 题字衬底", "0d0937", haze(495, 179, 323, 84), 0.35, "multiply")
    p.light("云端 · 褪色", "041a48", s(494, 102, Y), 0.47, "multiply")
    p.light("空气 · 海蓝", "009ddc", haze(92, 569, 498, 76) + haze(934, 538, 349, 83), 0.56)
    p.light("暮光 · 绯色", "ff507a", haze(312, 416, 405, 71, -12), 0.21)
    p.light("水中 · 暗角", "0a0e3e", s(552, 816, Y), 0.47, "multiply")
    p.light("水面 · 天光", "05d5cd", haze(206, 838, 235, 51) + haze(974, 839, 326, 48), 0.32)
    p.group("02  门内 · 天边的落日")
    raw = still("z2.jpg")
    box = (215, -309, 1464)
    shape = raw.shape[:2]

    def rel(poly):
        return np.pad(points((957, 781), poly), ((41, shape[0] - 998), (549, shape[1] - 1330)))

    guide = rel(JAMB)
    hole = rel(OPENING)
    alpha = refine_edge(raw, guide, 4)
    # Keep the ivy in front of the opening. Restrict green extraction to the jamb.
    yy, xx = np.ogrid[: shape[0], : shape[1]]
    r, g, b = cv.split(f(raw))
    zone = rel("363 68 585 68 621 106 617 337 566 330 560 161 391 149") + rel(
        "173 581 247 589 248 876 185 878"
    )
    ivy = s(6, 30, g - b) * s(-1, 14, g - r) * zone
    alpha = sat(alpha + ivy)
    # Inner edges around the leaves include patches of the original waterfront.
    alpha *= 1 - (1 - ivy) * zone * s(588, 607, xx - 549) * 0.92
    hole = hole * (1 - ivy)
    proj = mask_at(alpha, box)
    glass = mask_at(hole, box)
    dusk = plate("s0.jpg", (-610, -27, 2735))
    rich = toned(
        dusk,
        [
            (0, "060a23"),
            (53, "142850"),
            (96, "444094"),
            (132, "bb518a"),
            (161, "ff8084"),
            (196, "ffbb6e"),
            (225, "fff296"),
            (248, "ffffde"),
        ],
        0.45,
        1.04,
    )
    p.add("常世 · 日落与草地", rich, mask=soft(glass, 0.6), smart=True)
    # Bring quieter sky into the small opening behind the sleeve.
    clear = s(473, 444, X) * s(514, 552, Y) * s(638, 605, Y)
    p.add("袖边 · 云霞", offset(rich, -76, 16), mask=glass * clear)
    p.light("日心 · 相遇", "fff399", haze(561, 640, 30, 20) * glass, 0.64)
    p.light("天空 · 幽蓝", "152576", glass * s(626, 421, Y), 0.51, "multiply")
    p.group("03  门扉 · 门槛")
    jamb = toned(
        raw,
        [
            (0, "030720"),
            (42, "0a1533"),
            (98, "19356b"),
            (137, "36669b"),
            (170, "6690b9"),
            (198, "9cced3"),
            (231, "fff4c9"),
            (247, "fffedd"),
        ],
        0.88,
    )
    a = proj * (1 - glass)
    ivy_tone = mask_at(f(zone), box) * mask_at(f(ivy), box)
    p.add("门框 · 木纹与藤蔓", frame(jamb, *box), mask=a, smart=True)
    p.light("藤蔓 · 翡翠", "1a7765", ivy_tone, 0.70, "normal")
    p.light("藤蔓 · 琥珀", "eabd56", ivy_tone * haze(595, 346, 133, 89), 0.38)
    p.light("砖石 · 阴影", "0a1433", a * s(768, 813, Y) * s(417, 365, X), 0.70, "multiply")
    p.light("门侧 · 天光", "f5d67a", haze(588, 641, 24, 112) * a, 0.63)
    p.light("门框 · 蓝影", "283486", a * s(643, 835, Y), 0.43, "multiply")
    p.group("04  铃芽 · 门的另一边")
    m = refine_edge(raw, rel(TRAVELER), 4)
    sky = toned(
        raw,
        [
            (0, "050820"),
            (48, "0c0b2e"),
            (81, "1b2347"),
            (107, "17325a"),
            (148, "277b77"),
            (184, "d69093"),
            (213, "fff1cf"),
            (249, "ffffe3"),
        ],
        0.65,
        1.11,
    )
    skin = s(13, 47, r - b)
    person = tint(f(sky), f(raw) * [1.01, 0.78, 0.8], skin * 0.67)
    # The edge between the fingers and the brass knob is a dark line in the still.
    grip = np.exp(-(((xx - 1049.5) / 4.1) ** 2 + ((yy - 556) / 13) ** 2))
    hand = blur(f(person), 2.25)
    person = tint(person, np.minimum(hand * [1.14, 1.12, 1.08], 255), grip * 0.91)
    person = blur(person, 0.59)
    who = figure(
        p,
        raw,
        person,
        m,
        box,
        [(909, 379, 42, 59), (1033, 553, 53, 52), (835, 649, 27, 34)],
        "铃芽 · 迈步",
    )
    edge = sat(who - offset(who, -1.42, 0.75))
    p.light("裙摆 · 月光", "66c3fa", sat(who - offset(who, 1.43, 1.1)), 0.48)
    p.light("夕阳 · 发缘", "ffbb46", edge + soft(edge, 5) * 1.6, 0.91)
    p.light("余晖 · 门边", "ff7e46", haze(579, 588, 50, 89) * who, 0.22)
    p.light("把手 · 暗金", "481e1e", who * haze(585, 592, 11, 10), 0.39, "multiply")
    p.light(
        "夕照 · 指尖",
        "ff883f",
        (haze(565, 633, 42, 43) + haze(571, 637, 106, 3)) * (1 - who * 0.91),
        0.38,
    )
    p.light("背光 · 衣衫", "242450", who * s(426, 744, Y), 0.52, "multiply")
    p.group("05  水镜 · 倒影")
    # Reflect the actual composition through a height field with a stable wave phase.
    rng = np.random.default_rng(826)
    chop = cv.resize(
        rng.standard_normal((321, 16)).astype(np.float32), SHAPE, interpolation=cv.INTER_CUBIC
    )
    phase = f(Y * 0.36 + np.sin(0.03 * X + Y * 0.11) + np.sin(Y * 0.19) * 0.66 + chop * 0.92)
    depth = s(838, 1042, Y)
    u = f(K * (X + np.sin(phase) * (0.9 + 12 * depth)))
    v = f(K * (1684 - Y + np.cos(phase * 1.27 + X * 0.028) * (0.6 + 10 * depth)))
    reflection = cv.remap(p.canvas, u, v, cv.INTER_CUBIC, borderMode=cv.BORDER_REFLECT_101)
    p.add(
        "倒影 · 波动",
        soft(reflection, 0.77),
        0.58,
        mask=s(834, 861, Y + 0.6 * np.sin(phase)) * s(1088, 839, Y) * s(218, 372, X) * s(752, 594, X),
    )
    p.light("石块 · 倒影", "020a21", haze(314, 848, 64, 8) + haze(657, 846, 46, 7), 0.76, "multiply")
    p.light("水色 · 余霞", "9867db", haze(472, 927, 302, 41), 0.38)
    p.light("门槛 · 微光", "ffce76", haze(555, 849, 165, 3) * (1 - who * 0.92), 0.35)
    p.light("水面 · 倒映星云", "e04187", haze(432, 996, 223, 35), 0.24)
    p.group("06  题字 · すずめの戸締まり")
    letters = movie_title(p, "すずめの戸締まり", 495, 500, 178, 0.18)
    bank = petals()
    wind(
        p,
        bank,
        [
            (2, 805, 352, 52, 17, 0.43, 0.92, 0),
            (1, 178, 460, 37, 15, 0.38, 0.88, 0),
            (2, 108, 725, 31, -8, 0.52, 0.94, 1),
            (0, 679, 247, 32, 125, 0.19, 0.92, 1),
            (1, 763, 653, 50, -5, 0.6, 0.95, 1),
            (1, 306, 307, 27, 26, 0.19, 0.87, 0),
            (2, 645, 879, 35, 18, 0.32, 0.88, 1),
        ],
        "门前 · 流转",
    )
    wind(
        p,
        bank,
        [
            (0, 938, 747, 111, 27, 1.81, 0.85, 1),
            (1, 17, 340, 113, 41, 2.39, 0.87, 1),
            (2, 156, 969, 104, -16, 2.55, 0.95, 0),
        ],
        "花瓣 · 近处",
    )
    dust(
        p,
        723,
        864,
        (0, 0, 1000, 1000),
        [(128, 783, 8), (221, 283, 9), (843, 451, 6), (746, 817, 6), (356, 438, 7), (598, 934, 9)],
        sat(soft(letters, 5) * 4 + 0.82 * proj),
        "e1f4ff",
        0.74,
    )
    return finish(p, 8, "08 铃芽户缔 · 常世之门")


SOUTA = """
398 -7 372 5 337 29 313 61 304 87 320 59 359 31 383 22 342 72 321 113 317 146
329 116 349 90 368 72 358 129 358 168 365 201 377 231 373 180 380 137 389 185
399 212 428 248 425 215 448 254 446 278 429 301 409 318 382 328 351 331 329 324
355 337 319 325 295 305 254 262 232 235 202 208 180 199 157 198 134 206 134 212
161 215 191 227 222 248 252 282 292 325 313 338 268 318 224 295 192 285 147 281
106 291 73 307 52 327 39 355 42 366 51 366 71 341 105 315 135 302 170 299 218 309
246 326 205 319 163 324 112 341 78 367 62 398 58 429 66 455 92 428 132 413 168 408
193 415 213 430 267 491 292 509 255 510 202 523 173 520 141 503 122 502 128 543
115 539 112 544 130 560 198 597 225 608 253 611 329 605 375 606 451 618 390 630
355 634 334 651 300 662 278 696 216 720 192 741 157 824 145 862 1132 863 1132 -7"""
# Negative spaces between the windblown locks.
HAIR_SLOTS = [
    "242 441 305 479 355 498 384 499 403 495 400 507 355 511 321 507 284 482",
    "225 597 310 594 285 600 250 601",
    "454 619 497 611 466 630",
]


def souta(output):
    p = Poster(output)
    bank = shore(p, -1)
    # The same shot in the distributor's wider still includes the lower shoulder.
    # Align it with the larger portrait and use it only below the face.
    primary = still("z17.jpg")[:, 60:].copy()
    lower = cv.warpAffine(
        still("z23.png"),
        f([[2.133, 0, -60], [0, 2.133, 2]]),
        (primary.shape[1], primary.shape[0]),
        flags=cv.INTER_CUBIC,
        borderMode=cv.BORDER_REPLICATE,
    )
    raw = byte(tint(f(primary), f(lower), s(681, 714, np.arange(len(primary))[:, None])))
    guide = points(raw.shape[:2], SOUTA)
    for poly in HAIR_SLOTS:
        guide *= 1 - points(guide.shape, poly)
    m = refine_edge(raw, guide, 5)
    v = local_luma(raw, 0.52)
    shade = cv.bilateralFilter(v, 11, 6.5, 3.3)
    y = v * 0.21 + shade * 0.79
    yy, xx = np.ogrid[: y.shape[0], : y.shape[1]]
    streak = s(378, 316, xx) * s(0, 76, y) + s(207, 91, yy) * s(291, 435, xx)
    streak = np.maximum(streak, s(439, 400, xx) * s(632, 560, yy) * s(256, 295, yy))
    fringe = tint(y, 35 + np.maximum(y - 35, 0) * 0.21, sat(streak) * s(46, 88, y))
    locks = blur(
        points(y.shape, "1 323 132 268 259 239 406 350 427 346 502 491 551 526 459 617 107 640 2 533"),
        12,
    )
    # Remove the strong cyan flares belonging to the original water.
    fringe = tint(fringe, 32 + np.minimum(8, np.maximum(-8, blur(y, 4) - 33)), locks * 0.79)
    fringe = tint(fringe, 34 + np.maximum(y - 34, 0) * 0.11, sat(s(395, 311, xx) * s(293, 236, yy)))
    fringe = tint(fringe, 36, blur(points(y.shape, "404 317 434 304 456 330 451 372 392 365"), 3) * 0.87)
    hair = ramp(
        fringe,
        [
            (0, "040520"),
            (26, "090a20"),
            (34, "15152d"),
            (41, "1e2140"),
            (50, "3b4263"),
            (66, "53608b"),
            (91, "8e99bf"),
            (123, "c7dbff"),
            (197, "9ce5ff"),
            (246, "f6fcff"),
        ],
    )
    skin = ramp(
        y,
        [
            (0, "090722"),
            (26, "0f0c21"),
            (36, "20122d"),
            (53, "613649"),
            (67, "924e63"),
            (83, "cb7b6d"),
            (93, "e69d7b"),
            (111, "ffc897"),
            (143, "fff5b7"),
        ],
    )
    face = points(
        y.shape, "402 177 499 29 597 99 667 174 704 273 693 347 567 436 459 475 422 326 417 241"
    )
    neck = points(y.shape, "556 487 739 417 847 870 481 870 562 611 552 538")
    r, g, b = cv.split(f(raw))
    graded = tint(
        hair, skin, s(40, 67, y) * np.maximum(blur(face, 5), blur(neck, 3) * s(4, 21, blur(r - b, 1.2)))
    )
    bridge = blur(points(y.shape, "427 287 451 252 463 251 467 284 485 296 438 314 416 304"), 3.9)
    graded = tint(
        graded,
        ramp(y, [(37, "22142a"), (68, "8d4959"), (86, "cc806e"), (98, "e99b78"), (170, "ffc98b")]),
        bridge,
    )
    # The existing eye whites are in shadow; restore the light blue iris independently.
    for outline, cx, cy, rx, ry in [
        ("520 202 536 190 564 186 585 188 593 193 577 204 552 216 535 218", 547, 202, 13.2, 16.7),
        ("443 226 457 221 468 218 467 237 456 251 446 253", 454, 235, 8.5, 14.5),
    ]:
        yy, xx = np.ogrid[: y.shape[0], : y.shape[1]]
        q = ((xx - cx + 0.16 * (yy - cy)) / rx) ** 2 + ((yy - cy) / ry) ** 2
        white = ramp(
            y,
            [
                (0, "07081a"),
                (29, "0f0b1c"),
                (48, "30213c"),
                (71, "987894"),
                (92, "f2e1df"),
                (117, "fffbec"),
            ],
        )
        pupil = ramp(
            y,
            [
                (0, "07071a"),
                (28, "060b1c"),
                (40, "0a2941"),
                (62, "0a899d"),
                (78, "4bd7dc"),
                (96, "c8f8ff"),
                (105, "ffffff"),
            ],
        )
        graded = tint(graded, tint(white, pupil, s(1.25, 0.84, q)), blur(points(y.shape, outline), 1.27))
    lip = points(y.shape, "477 382 488 379 512 378 526 381 501 383 481 389")
    graded = tint(graded, [255, 242, 216], blur(lip, 1.15) * s(38, 79, y))
    graded = blur(cv.bilateralFilter(f(graded), 7, 17, 2.7), 0.58)
    graded = tint(
        graded, [255, 222, 155], np.exp(-(((xx - 577) / 8) ** 2) - ((yy - 782) / 8) ** 2) * 0.68
    )
    box = (2, 0, 856)
    p.group("03  宗像草太 · 海边")
    a = figure(
        p,
        raw,
        graded,
        m,
        box,
        [(547, 200, 59, 27), (454, 235, 22, 23), (499, 381, 40, 17), (567, 233, 16, 21)],
        "草太 · 眼睑与泪痣",
    )
    p.group("04  晚风 · 海面反射")
    gold = sat(a - offset(a, 1.4, -0.58)) * (1 - haze(490, 361, 67, 38))
    warm = haze(422, 373, 146, 242)
    p.light("侧影 · 金边", "ffba5c", gold * warm + 0.34 * soft(gold, 4) * warm, 0.84)
    p.light("碎光 · 海面", "ffbb6a", soft(gold, 14) * warm, 2.84)
    p.light("远光 · 发际", "a993ff", sat(a - offset(a, 1.3, 1.5)) * s(482, 110, Y), 0.48)
    p.light("发丝 · 蔷薇", "e757b2", a * haze(259, 72, 226, 287, -32), 0.17)
    p.light("迎光 · 肤色", "ffbb67", a * haze(515, 327, 132, 180), 0.24)
    p.light("余热 · 脸颊", "f56364", a * haze(680, 305, 76, 26, -19), 0.13, "multiply")
    p.light("暮蓝 · 暗部", "071038", a * s(559, 1004, Y - X * 0.02), 0.68, "multiply")
    p.light("散射 · 衣领", "43b4f7", a * haze(921, 956, 168, 125, 7), 0.22)
    p.light("发丝 · 蓝色", "3741a7", a * haze(927, 423, 188, 417, -8), 0.33)
    p.light(
        "海面 · 反射",
        "17cbff",
        (haze(32, 445, 216, 18, 4) + haze(291, 659, 170, 44, -8)) * (1 - a * 0.88),
        0.29,
    )
    p.light("发尾 · 微蓝", "80c8fa", sat(a - offset(a, 1.32, -1.46)) * haze(177, 465, 213, 241), 0.44)
    p.light("发顶 · 星光", "ffb46a", a * haze(461, 192, 185, 83, 11), 0.10)
    p.light("潮光 · 发侧", "a252e4", a * haze(911, 619, 183, 191, -21), 0.16)
    p.light("潮水 · 背光", "040b35", haze(270, 855, 243, 103, -12), 0.86, "normal")
    letters = lettering(p, "Souta", "宗像 草太", (316, 239, 815, 7, 143, 253, 931), weight=0.004)
    p.group("06  来风 · 余香")
    wind(
        p,
        bank,
        [
            (1, 543, 646, 39, 34, 0.41, 0.94, 1),
            (0, 112, 177, 31, 23, 0.38, 0.93, 1),
            (2, 166, 516, 36, 6, 0.6, 0.88, 1),
            (1, 877, 557, 64, 16, 0.79, 0.88, 0),
            (0, 926, 744, 56, -29, 0.48, 0.93, 1),
        ],
        "花瓣 · 抚过发梢",
    )
    wind(
        p,
        bank,
        [
            (1, 15, 103, 162, 35, 2.45, 0.79, 0),
            (2, 641, 986, 144, 7, 3.45, 0.87, 1),
            (0, 999, 463, 193, 19, 3.1, 0.92, 0),
        ],
        "花瓣 · 近处",
    )
    dust(
        p,
        87,
        446,
        (0, 0, 1000, 1000),
        [(257, 107, 5), (913, 614, 6), (825, 312, 7), (503, 764, 5), (601, 938, 7)],
        sat(0.64 * a + soft(letters, 5) * 4 + haze(508, 365, 260, 255)),
        "ffdaa3",
        0.78,
    )
    return finish(p, 9, "09 铃芽户缔 · 宗像草太")
