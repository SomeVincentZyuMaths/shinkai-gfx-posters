"""Foreground cutouts and raindrops. Everything is composited on pixel grids."""

import random

import cv2 as cv
import numpy as np
from PIL import Image

from cut import blur, byte, f, gray, img, ramp, s, sat, tint
from studio import SHAPE, E, K, color, haze, soft


def sprite(rgb, mask):
    a = byte(sat(mask) * 255)
    im = Image.fromarray(np.dstack((byte(rgb), a)))
    return im.crop(im.getbbox())


def place(layer, pic, x, y, w, angle=0, defocus=0, op=1, mirror=False):
    if mirror:
        pic = pic.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    width = E(w)
    pic = pic.resize((width, max(1, round(width * pic.height / pic.width))), Image.Resampling.LANCZOS)
    if angle:
        pic = pic.rotate(angle, Image.Resampling.BICUBIC, expand=True)
    if defocus:
        rad = defocus * K
        # Blur the premultiplied colour with the same kernel as the matte.
        prem = f(np.asarray(pic.convert("RGBa")))
        pad = round(3 * rad) + 3
        prem = blur(np.pad(prem, ((pad, pad), (pad, pad), (0, 0))), rad)
        prem[:, :, :3] *= 255 / np.maximum(prem[:, :, 3:], 0.3)
        pic = Image.fromarray(byte(prem))
    if op < 1:
        pic.putalpha(pic.getchannel("A").point(lambda i: i * op))
    layer.alpha_composite(pic, (E(x) - pic.width // 2, E(y) - pic.height // 2))


def leafbank():
    # Each item refers to the shot number and a tight crop in source pixels.
    leafsrc = {
        0: (3007, 387, 5, 461, 68),
        2: (3007, 1234, 655, 1396, 724),
        4: (3008, 393, 672, 482, 768),
        8: (3009, 1305, 428, 1490, 530),
        10: (3009, 1683, 770, 1847, 1051),
        11: (3009, 1376, 788, 1447, 842),
        12: (3009, 1381, 129, 1457, 214),
        13: (3008, 1368, 81, 1414, 157),
    }
    frames = {n: img(n) for n in (3007, 3008, 3009)}
    spr = {}
    for i, (n, x, y, x1, y1) in leafsrc.items():
        arr = f(frames[n][y:y1, x:x1])
        r, g, b = cv.split(arr)
        alpha = s(5, 38, g - b) if i not in (2, 8) else s(-3, 17, g - b) * s(2, 12, g - r)
        if i == 11:
            alpha = s(15, 114, r - b)
        alpha = s(0.20, 0.81, blur(f(alpha), 1.27))
        if i == 4:
            alpha = s(0.2, 0.82, blur(alpha, 2.1))
            g = blur(g, 1.31) + np.linspace(14, -6, g.shape[1], dtype="float32")
        ink = ramp(
            g,
            [
                (0, "001734"),
                (42, "012242"),
                (75, "007e68"),
                (117, "278a48"),
                (148, "8ac33d"),
                (201, "d1ed62"),
                (245, "fffcc8"),
            ],
        )
        gold = ramp(
            g,
            [
                (60, "00827e"),
                (124, "b4de33"),
                (172, "ffdc16"),
                (212, "ffdb1b"),
                (239, "fff690"),
                (255, "fffeda"),
            ],
        )
        edge = sat(alpha - np.roll(alpha, 2, axis=0))[:, :, None]
        c = gold if i == 11 else ink
        spr[i] = sprite(tint(c, color("fffdba"), edge * 0.75), alpha)
    return spr


def leaves(p, bank, items, name):
    layer = Image.new("RGBA", SHAPE)
    for i, x, y, width, angle, rad, opacity, mirror in items:
        place(layer, bank[i], x, y, width, angle, rad, opacity, mirror)
    p.add(name, layer)


def flowers(p):
    src = f(img(2999)[:, :1490])
    r, g, b = cv.split(src)
    yy, xx = np.ogrid[:1072, :1490]
    a = s(6, 32, g - b) * s(9, 20, g)
    a = np.maximum(a, s(6, 24, g - b) * s(5, 29, g - r))
    a *= s(877, 1030, yy) + s(1030, 877, yy) * s(1400, 1287, xx)
    a *= s(210, 260, yy) * s(99, 236, xx) * np.maximum(s(457, 510, yy), s(520, 620, xx))
    # Remove isolated chroma noise. Smooth the stem edges before sharpening the matte.
    a = f(a)
    _, ids, stats, _ = cv.connectedComponentsWithStats((a > 0.24).astype("uint8"), 8)
    keep = stats[:, cv.CC_STAT_AREA] > 130
    keep[0] = False
    a = s(0.19, 0.78, blur(a * keep[ids], 1.53))
    a = s(0.14, 0.86, blur(a, 1.13))
    y = gray(src)
    plant = ramp(
        y,
        [
            (0, "030c24"),
            (39, "001b34"),
            (73, "023451"),
            (110, "067976"),
            (134, "47a452"),
            (163, "b7cf32"),
            (192, "f8f58d"),
            (225, "feffd2"),
        ],
    )
    bud = ramp(
        y,
        [
            (0, "001a37"),
            (65, "673215"),
            (109, "b95c0b"),
            (159, "ea9c16"),
            (183, "faca40"),
            (223, "fceea3"),
            (247, "fffde0"),
        ],
    )
    col = tint(plant, bud, s(-0.16, 0.0, (r - g) / np.maximum(g, 1)) * s(90, 131, r))
    weight = blur(a, 1.8)
    col = blur(f(col * a[:, :, None]), 1.8) / np.maximum(0.01, weight[:, :, None])
    col = tint(col, color("ffefab"), sat(a - np.roll(a, 3, axis=0))[:, :, None] * 0.27)
    col = blur(f(col), 0.67)
    plant = Image.fromarray(np.dstack((byte(col), byte(sat(a) * 255)))).crop((100, 239, 1489, 1072))
    layer = Image.new("RGBA", SHAPE)
    place(layer, plant, 873, 917, 599, -6, 0.57)
    p.add("天台的黄花 · 雨后", layer)
    fg = Image.new("RGBA", SHAPE)
    patch = sprite(col[831:1072, 415:755], a[831:1072, 415:755])
    place(fg, patch, 863, 1134, 535, 12, 5.8)
    place(fg, patch, 47, 1095, 292, -15, 3.6, 0.92)
    p.add("近处叶丛 · 散焦", fg)
    p.light("花瓣的余晖", "ffb027", haze(922, 794, 126, 85) + haze(704, 924, 70, 53), 0.115)


def beads(p, items, name):
    """Isolate the uneven, windblown droplets already present in the flower shot."""
    boxes = [
        (514, 386, 570, 444),
        (804, 528, 850, 580),
        (1174, 312, 1239, 379),
        (1320, 645, 1387, 731),
        (1264, 734, 1299, 784),
        (967, 800, 1008, 844),
        (1730, 805, 1783, 867),
    ]
    frame = gray(f(img(2999)))
    rgb = Image.new("RGBA", SHAPE)
    for i, x, y, w, angle, rad, op in items:
        x0, y0, x1, y1 = boxes[i]
        crop = frame[y0:y1, x0:x1]
        h, k = crop.shape
        yy, xx = np.mgrid[:h, :k]
        border = np.minimum.reduce((xx, k - 1 - xx, yy, h - 1 - yy))
        # Fit local cloud brightness to the perimeter before separating reflections.
        basis = np.stack((xx, yy, xx * yy, np.ones_like(xx)), axis=-1)
        sample = border < 3
        coef = np.linalg.lstsq(basis[sample], crop[sample], rcond=None)[0]
        delta = f(crop - basis @ coef)
        delta = blur(delta, 0.74)
        light = s(2, 59, delta)
        shade = s(7, 62, -delta)
        highlight = s(210, 246, crop) * s(6, 25, delta)
        blue = tint(color("185285"), color("cafbff"), s(-5, 28, delta)[:, :, None])
        blue = tint(blue, color("fffef6"), highlight)
        ink = s(0, 4, border) * sat(
            0.82 * light + 0.7 * shade + highlight + 0.16 * s(4, 18, np.abs(delta))
        )
        # Let the lower edge disappear into the sky or coat. Leave the glints.
        lit = s(0.80, 0.22, yy / h + 0.12 * (xx / k - 0.5))
        ink *= np.maximum(highlight, 1 - s(-6, 19, delta) * (0.93 - 0.62 * lit))
        drop = sprite(blue, ink)
        place(rgb, drop, x, y, w, angle, rad, op)
    p.add(name, rgb)


def specks(p, mask):
    rnd = random.Random(727)
    dust = np.zeros(SHAPE, np.float32)
    stars = np.zeros(SHAPE, np.float32)
    for i in range(510):
        x = rnd.uniform(-10, 1010)
        y = rnd.uniform(-10, 1010)
        if (x - 678) ** 2 / 265**2 + (y - 414) ** 2 / 306**2 < 1:
            continue
        if y > 610 and x < 620 and rnd.random() < 0.68:
            continue
        radius = 0.32 + rnd.random() ** 4 * 1.65
        value = rnd.uniform(0.2, 0.88)
        cv.circle(dust, (E(x), E(y)), max(1, E(radius)), value, -1)
    for x, y, r in [
        (125, 261, 6),
        (821, 80, 4),
        (753, 764, 4),
        (394, 514, 5),
        (58, 665, 6.5),
        (479, 911, 5),
        (967, 509, 4),
        (282, 434, 8),
        (585, 859, 3),
    ]:
        h = E(r * 2.4)
        sy, sx = np.mgrid[-h : h + 1, -h : h + 1] / (r * K)
        u, v = sx + 0.24 * sy, sy - 0.24 * sx
        star = (
            np.exp(-np.abs(u * 12) - np.abs(v * 2))
            + np.exp(-np.abs(u * 1.6) - np.abs(v * 13))
            + 0.21 * np.exp(-3 * (u * u + v * v))
        )
        stars[E(y) - h : E(y) + h + 1, E(x) - h : E(x) + h + 1] += f(star) * 1.14
    p.light("悬浮的细雨", "cbfaff", (soft(dust, 0.6) + soft(dust, 2.75) * 1.9) * (1 - 0.88 * mask), 0.84)
    p.light("碎光 · 雨珠", "fffce3", stars + soft(stars, 3.4) * 2.2, 0.95, "linear dodge")


def breeze(p):
    bank = leafbank()
    leaves(
        p,
        bank,
        [
            (12, 377, 71, 16, 55, 0.24, 0.77, 1),
            (0, 318, 441, 42, 6, 0.35, 0.86, 1),
            (13, 185, 166, 14, -36, 0.76, 0.84, 0),
            (11, 249, 357, 15, -12, 0.22, 0.84, 0),
            (11, 353, 113, 19, -9, 0.51, 0.94, 0),
            (11, 889, 528, 21, 21, 0.4, 0.96, 1),
            (0, 983, 510, 22, -35, 1.2, 0.8, 1),
            (4, 953, 54, 46, -22, 1.1, 0.7, 1),
            (11, 176, 562, 15, 38, 0.46, 0.97, 1),
        ],
        "风中的叶子 · 远处",
    )
    beads(
        p,
        [
            (2, 317, 335, 17, 7, 0.28, 0.73),
            (5, 204, 463, 9, 18, 0.42, 0.75),
            (4, 111, 216, 9, -7, 0.36, 0.85),
            (0, 160, 402, 30, 9, 0.28, 0.94),
            (6, 173, 419, 4, -14, 0.23, 0.79),
            (1, 372, 526, 9, -6, 0.28, 0.7),
            (3, 961, 455, 16, 19, 0.39, 0.74),
        ],
        "逆重力的雨 · 中景",
    )
    return bank


def foreground(p, bank):
    p.group("06  天台 · 湿润的风")
    flowers(p)
    leaves(
        p,
        bank,
        [
            (4, 194, 266, 77, 77, 0.44, 0.96, 0),
            (12, 130, 340, 19, -35, 0.38, 0.88, 1),
            (4, 971, 665, 85, 20, 1.05, 0.9, 0),
            (13, 836, 594, 19, -30, 0.56, 0.89, 0),
            (11, 600, 817, 17, -28, 0.4, 1, 1),
            (0, 533, 39, 49, 13, 1.1, 0.9, 0),
            (4, 288, 147, 31, 17, 0.15, 1, 1),
        ],
        "回旋的风 · 新绿",
    )
    leaves(
        p,
        bank,
        [
            (10, -3, 167, 80, 43, 3.8, 0.73, 1),
            (8, 1021, 441, 149, 20, 3.5, 0.94, 0),
            (4, 18, 984, 133, 61, 4, 0.78, 0),
            (2, 544, 1020, 200, 19, 4.6, 0.84, 1),
        ],
        "叶影掠过 · 近景",
    )
    beads(
        p,
        [
            (3, 61, 508, 34, -18, 1.77, 0.53),
            (5, 81, 522, 6, -17, 0.5, 0.72),
            (4, 750, 823, 8, -15, 0.35, 0.70),
            (1, 827, 688, 15, -12, 0.38, 0.8),
            (6, 431, 94, 17, 12, 1.68, 0.56),
            (5, 27, 647, 12, 21, 0.48, 0.62),
        ],
        "反射 · 虚实水滴",
    )
