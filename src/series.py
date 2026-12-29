"""Compositing helpers for V3. Crops and selection points refer to original film pixels."""

import cv2 as cv
import numpy as np
from PIL import Image

from cut import blur, byte, f, gray, s, sat, tint
from refine import clarify
from studio import SHAPE, SIZE, K, X, Y, frame, haze, label, soft


def still(name):
    with Image.open(name) as im:
        return np.array(im.convert("RGB"))


def plate(name, box):
    return frame(still(name), *box)


def points(shape, coords):
    mask = np.zeros(shape, np.uint8)
    outline = np.fromstring(coords, dtype=np.int32, sep=" ").reshape(-1, 2)
    cv.fillPoly(mask, [outline], 255)
    return f(mask) / 255.0


def refine_edge(raw, guide, radius=6, amount=1):
    """Take colour samples either side of the rough selection and infer pixel coverage."""
    height, width = raw.shape[:2]
    solid = np.uint8(guide > 0.5)
    d = cv.distanceTransform(solid, cv.DIST_L2, 5) - cv.distanceTransform(1 - solid, cv.DIST_L2, 5)
    gy, gx = np.gradient(blur(d, 2.35))
    yy, xx = np.where(np.abs(d) <= radius)
    dist = d[yy, xx]
    norm = np.maximum(np.hypot(gy[yy, xx], gx[yy, xx]), 0.32)
    dx, dy = gx[yy, xx] / norm, gy[yy, xx] / norm

    def sample(offset):
        nx = np.rint(xx + dx * (offset - dist)).astype(int).clip(0, width - 1)
        ny = np.rint(yy + dy * (offset - dist)).astype(int).clip(0, height - 1)
        return f(raw[ny, nx])

    outer = sample(-radius)
    inner = sample(radius)
    delta = inner - outer
    power = np.sum(delta**2, axis=1)
    coverage = sat(np.sum((f(raw[yy, xx]) - outer) * delta, axis=1) / np.maximum(power, 1))
    confidence = s(125, 2000, power) * s(radius, 1, np.abs(dist)) * amount
    result = guide.copy()
    result[yy, xx] = tint(s(-2, 2, dist), s(0.12, 0.90, coverage), confidence)
    return s(0.18, 0.82, blur(f(result), 1.4))


def mask_at(m, box):
    a = s(0.15, 0.85, soft(sat(frame(f(m), *box)), 1.1))
    if box[1] < 0:
        a *= s(0, 3, box[1] + Y * box[2] * 0.001)
    return a


def offset(a, x, y):
    return cv.warpAffine(
        a, f([[1, 0, x * K], [0, 1, y * K]]), (SIZE, SIZE), borderMode=cv.BORDER_REPLICATE
    )


def figure(p, source, graded, alpha, box, focus, name):
    mask = mask_at(alpha, box)
    p.add("原片 · 关闭校色时参考", frame(source, *box), mask=mask, smart=True, hidden=True)
    result = clarify(frame(byte(graded), *box), SIZE / box[2], *box[:2], focus)
    p.add(name, result, mask=mask, smart=True)
    return mask


def local_luma(source, gain=0.46):
    a = f(cv.bilateralFilter(source, 5, 7, 1.4))
    v = gray(a)
    kernel = np.ones((5, 5), "uint8")
    small = cv.erode(v, kernel)
    large = cv.dilate(v, kernel)
    detail = (v - blur(v, 1.4)) * gain * s(4, 15, large - small)
    return np.clip(v + detail, small, large)


def lettering(p, english, jp, layout, mode="pinyon", weight=0.002):
    width, x, y, angle, jwidth, jx, jy = layout
    p.group("05  题字 · " + english)
    mark = label(english, mode, width, x, y, angle, weight=weight)
    sub = label(jp, "ship", jwidth, jx, jy, angle, tracking=0.24, weight=0.006)
    p.light("投影 · 深靛", "0a0b24", offset(soft(mark + sub, 7.7), 0, 3), 0.95, "multiply")
    p.light(english + " · 手写体", "fffdf0", mark, 1, "normal")
    p.light(jp + " · 明朝体", "fff3d7", sub, 1, "normal")
    return sat(mark + sub)


def movie_title(p, jp, width, cx, cy, tracking=0.14):
    mark = label(jp, "ship", width, cx, cy, tracking=tracking, weight=0.004)
    p.light("题字 · 暗部衬底", "190e38", offset(soft(mark, 5.3), 0, 2), 0.92, "multiply")
    p.light("月白 · " + jp, "fffaf0", mark, 1, "normal")
    return mark


def dust(p, seed, amount, area=(0, 0, 1000, 1000), stars=(), avoid=0, ink="fff6db", opacity=0.84):
    rng = np.random.default_rng(seed)
    a = np.zeros(SHAPE, np.float32)
    b = np.zeros_like(a)
    for _ in range(amount):
        x, y = rng.uniform(area[:2], area[2:])
        r = (0.22 + 1.35 * rng.random() ** 5) * K
        cv.circle(a, (round(x * K), round(y * K)), max(1, round(r)), rng.uniform(0.1, 0.91), -1)
    for x, y, size in stars:
        u, v = (X - x + 0.14 * (Y - y)) / size, (Y - y - 0.14 * (X - x)) / size
        b += (
            np.exp(-abs(u) * 14 - abs(v) * 1.7)
            + np.exp(-abs(v) * 16 - abs(u) * 2.3)
            + 0.13 * np.exp(-3 * (u * u + v * v))
        )
    p.light("微光 · 悬尘", ink, (soft(a, 0.59) + soft(a, 2.8) * 2.35) * (1 - avoid), opacity)
    if stars:
        p.light("掠光 · 星芒", ink, (b + soft(b, 3.9) * 2.4) * (1 - avoid), 0.93, "linear dodge")


def finish(p, n, title):
    p.group("07  乳剂")
    grain = byte(np.random.default_rng(1227 + n).normal(127.5, 13, SHAPE))
    p.add("细颗粒 · 调和画面", cv.cvtColor(grain, cv.COLOR_GRAY2RGB), 0.17, "overlay")
    return p.finish(title)


def stars_and_comet(p, x, y, angle, scale, seed, ink, core, weight=1):
    """A narrow filament, a diffuse plasma tail and a spray of fragments with a repeatable seed."""
    t = np.deg2rad(angle)
    co, si = np.cos(t), np.sin(t)
    u = f(((X - x) * co + (Y - y) * si) / scale)
    v = f(((Y - y) * co - (X - x) * si) / scale)
    w = 1 + 0.027 * np.maximum(u, 0)
    field = np.abs((v - 0.000034 * u * u) / w)
    taper = s(-3, 8, u) * np.exp(-np.abs(u) / 610)
    p.light(
        "彗尾 · 离子光",
        ink,
        (
            (np.exp(-field * 0.78) * 0.72 + np.exp(-field * 0.135) * 0.37) * taper
            + haze(x, y, 21 * scale, 21 * scale) * 0.7
        ),
        weight,
    )
    p.light(
        "彗尾 · 光芯",
        core,
        (
            np.exp(-field * field * 6.8) * taper * 0.98
            + haze(x, y, 26 * scale, 1.3 * scale)
            + haze(x, y, 2 * scale, 5 * scale)
        ),
        weight,
    )
    a = np.zeros(SHAPE, np.float32)
    rng = np.random.default_rng(seed)
    for _ in range(530):
        z = rng.exponential(165)
        off = rng.normal(0, (2 + z * 0.057))
        xx = (x + scale * (co * z - si * off)) * K
        yy = (y + scale * (si * z + co * off)) * K
        length = rng.exponential(2.9) * K
        cv.line(
            a,
            (round(xx), round(yy)),
            (round(xx + co * length), round(yy + si * length)),
            rng.uniform(0.15, 1),
            max(1, round(K * 0.53)),
        )
    p.light("流星 · 残屑", core, soft(a, 0.54) + soft(a, 2.45) * 1.8, weight * 0.68)
