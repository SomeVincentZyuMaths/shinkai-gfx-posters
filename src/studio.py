"""Raster layout tools for a square poster. All measurements are per 1000 units."""

import json
import math
import os
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from cut import blur, byte, f, gray, ramp, sat, tint

SIZE = int(os.environ.get("PROOF_SIZE", "2160"))
K = SIZE / 1000.0
SHAPE = (SIZE, SIZE)


def E(x):
    return round(K * x)


X = (np.arange(SIZE, dtype="float32")[None, :] + 0.5) / K
Y = X.T


def color(c):
    return f(list(bytes.fromhex(c.strip("#"))))


def haze(x, y, rx, ry, theta=0):
    t = math.radians(theta)
    co, si = math.cos(t), math.sin(t)
    u = (X - x) * co + (Y - y) * si
    v = (Y - y) * co - (X - x) * si
    return np.exp(-((u / rx) ** 2 + (v / ry) ** 2))


def soft(a, r):
    if r < 0.1:
        return a
    if K * r < 5:
        return blur(a, K * r)
    factor = math.ceil(K * r / 4)
    h, w = a.shape[:2]
    b = cv.resize(a, (max(1, w // factor), max(1, h // factor)), interpolation=cv.INTER_AREA)
    return cv.resize(blur(b, K * r / factor), (w, h), interpolation=cv.INTER_LINEAR)


def frame(a, left, top, span):
    m = SIZE / span
    t = f([[m, 0, -left * m], [0, m, -top * m]])
    return cv.warpAffine(a, t, (SIZE, SIZE), flags=cv.INTER_CUBIC, borderMode=cv.BORDER_REFLECT_101)


def toned(a, stops, amount=0.9, contrast=1, center=128):
    t = f(a)
    return byte(tint(t, ramp((gray(t) - center) * contrast + center, stops), amount))


def save(dest, im):
    if isinstance(im, np.ndarray):
        im = Image.fromarray(im)
    im.save(dest, compress_level=2)


class Poster:
    def __init__(self, output):
        self.canvas = np.zeros((SIZE, SIZE, 3), np.uint8)
        self.output = output
        self.layout = []
        if output:
            Path(output).mkdir(exist_ok=True, parents=True)

    def group(self, name):
        self.name = name

    def add(self, name, im, opacity=1, mode="normal", mask=None, smart=False, hidden=False):
        op = round(opacity * 255) / 255
        if isinstance(im, str):
            im = np.broadcast_to(byte(color(im)), (SIZE, SIZE, 3))
        if isinstance(im, Image.Image):
            im = np.asarray(im)
        assert im.dtype == np.uint8 and im.shape[:2] == SHAPE, name
        if mask is not None:
            m = byte(sat(mask) * 255)
            assert m.shape == SHAPE, (name, m.shape)
        alpha = im[:, :, 3] if im.shape[2] == 4 else None
        if self.output:
            spot = f"{len(self.layout) + 1:02d}"
            key = "plate" + spot + ".png"
            rect = (0, 0, SIZE, SIZE)
            matte = None
            if alpha is not None and not smart:
                rect = Image.fromarray(alpha).getbbox()
                if rect is None:
                    return
            x, y, r, b = rect
            save(Path(self.output) / key, im[y:b, x:r])
            if mask is not None:
                matte = "mask" + spot + ".png"
                save(Path(self.output) / matte, m[y:b, x:r])
            self.layout.append(
                {
                    "name": name,
                    "group": self.name,
                    "opacity": op,
                    "blendMode": mode,
                    "image": key,
                    "left": x,
                    "top": y,
                    "mask": matte,
                    "smart": smart,
                    "hidden": hidden,
                }
            )
        if hidden:
            return
        source = f(im[:, :, :3])
        base = f(self.canvas)
        if mode == "screen":
            source = 255 - (255 - source) * (255 - base) / 255
        elif mode == "multiply":
            source = source * base / 255
        elif mode == "linear dodge":
            source = np.minimum(255, base + source)
        elif mode == "overlay":
            source = np.where(
                base < 128, 2 * source * base / 255, 255 - 2 * (255 - source) * (255 - base) / 255
            )
        elif mode != "normal":
            raise ValueError(mode)
        if alpha is not None:
            op = op * (f(alpha) / 255)
        if mask is not None:
            op = op * (f(m) / 255)
        self.canvas = byte(tint(base, source, op))

    def light(self, name, c, m, op=1, mode="screen"):
        a = np.empty((*SHAPE, 4), np.uint8)
        a[:, :, :3] = byte(color(c))
        a[:, :, 3] = byte(sat(m * op) * 255)
        self.add(name, a, 1, mode)

    def finish(self, title):
        if self.output:
            p = {"title": title, "width": SIZE, "height": SIZE, "layers": self.layout}
            (Path(self.output) / "layout.json").write_text(
                json.dumps(p, ensure_ascii=False, indent=2), encoding="utf8"
            )
        return Image.fromarray(self.canvas)


def label(txt, font, width, cx, cy, angle=0, tracking=0, weight=0.0):
    px = max(160, E(width) * 2 // len(txt))
    ff = ImageFont.truetype(font + ".ttf", px)
    line = Image.new("L", (round((ff.getlength(txt) + len(txt) * tracking * px) + 4 * px), px * 4))
    d = ImageDraw.Draw(line)
    if tracking:
        pen = 2 * px
        for char in txt:
            d.text((pen, px), char, font=ff, fill=255, stroke_width=round(weight * px))
            pen += ff.getlength(char) + tracking * px
    else:
        d.text((2 * px, px), txt, font=ff, fill=255, stroke_width=round(weight * px))
    line = line.crop(line.getbbox())
    if angle:
        line = line.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
        line = line.crop(line.getbbox())
    line = line.resize((E(width), round(E(width) * line.height / line.width)), Image.Resampling.LANCZOS)
    ret = Image.new("L", (SIZE, SIZE))
    ret.paste(line, (E(cx) - line.width // 2, E(cy) - line.height // 2))
    return f(ret) / 255
