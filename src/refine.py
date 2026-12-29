"""Tangent filtering at final print size. All samples come from the source pixels."""

import cv2 as cv
import numpy as np

from cut import blur, byte, f, gray, s

HODAKA = ((845, 415, 61, 46), (984, 458, 45, 44), (905, 574, 45, 25))


def clarify(image, scale, left=298, top=111, details=HODAKA):
    if scale < 1.35:
        return image
    y = gray(f(image))
    rgb = f(image)
    cx = np.arange(y.shape[1], dtype="float32")[None, :]
    cy = np.arange(y.shape[0], dtype="float32")[:, None]
    for _ in range(2):
        z = blur(y, scale * 0.43)
        gx = cv.Sobel(z, cv.CV_32F, 1, 0) * 0.125
        gy = cv.Sobel(z, cv.CV_32F, 0, 1) * 0.125
        a, b, c = [blur(k, scale * 1.26) for k in (gx * gx, gx * gy, gy * gy)]
        angle = 0.5 * np.arctan2(2 * b, a - c)
        quality = np.hypot(a - c, 2 * b) / (a + c + 1.2)
        dx = -np.sin(angle) * quality * scale
        dy = np.cos(angle) * quality * scale
        tmp = y * 0.26
        for t, w in ((-1.68, 0.135), (-0.85, 0.235), (0.85, 0.235), (1.68, 0.135)):
            tmp += w * cv.remap(
                y, cx + t * dx, cy + t * dy, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE
            )
        y = tmp
    kernel = cv.getStructuringElement(cv.MORPH_ELLIPSE, (9, 9))
    d = cv.dilate(y, kernel) - y
    e = y - cv.erode(y, kernel)
    # Gain is strongest on broad edges. Bound by the local range to keep cel lines clean.
    detail = (y - blur(y, scale * 0.88)) * 1.08
    out = y + np.clip(detail, -e * 0.93, d * 0.93) * s(2.3, 15, d + e)
    # Keep high-frequency information on the lashes, irises and lip line.
    # Restrict expansion to the local range on either side of a genuine edge.
    x = cx / scale + left
    y = cy / scale + top
    focus = np.zeros_like(out)
    for ux, uy, rx, ry in details:
        focus = np.maximum(focus, s(1.52, 0.42, ((x - ux) / rx) ** 2 + ((y - uy) / ry) ** 2))
    band = blur(out, scale * 0.31) - blur(out, scale * 1.1)
    gain = np.clip(band * 0.8, -e * 0.56, d * 0.52) * s(9, 39, d + e)
    out += focus * (gain + np.clip((out - 169) * 0.118, -13, 4) * s(202, 120, out))
    return byte(rgb + (out - gray(rgb))[:, :, None])
