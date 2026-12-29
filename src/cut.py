"""Hand-selected raster mattes, edge recovery and colour work. Source coordinates are pixels."""

import cv2 as cv
import numpy as np


def sat(a):
    return np.clip(a, 0, 1)


def s(a, b, x):
    u = sat((x - a) / (b - a))
    return u * u * (3 - 2 * u)


def blur(x, r):
    if r < 0.12:
        return x
    return cv.GaussianBlur(x, (0, 0), r, borderType=cv.BORDER_REFLECT_101)


def byte(x):
    return np.clip(x + 0.5, 0, 255).astype(np.uint8)


def f(x):
    return np.asarray(x, np.float32)


def ramp(vals, stops):
    xp, colors = zip(*stops)
    cols = np.array([list(bytes.fromhex(c.strip("#"))) for c in colors])
    lut = np.stack([np.interp(np.arange(256), xp, col) for col in cols.T], axis=1).astype("float32")
    return lut[byte(vals)]


def tint(a, b, p):
    if isinstance(p, np.ndarray) and p.ndim == 2 and max(np.ndim(a), np.ndim(b)) == 3:
        p = p[:, :, None]
    return a * (1 - p) + b * p


def gray(rgb):
    return cv.cvtColor(rgb, cv.COLOR_RGB2GRAY)


def img(n):
    a = cv.imread(f"r{n}.jpg")
    if a is None or a.shape != (1072, 1920, 3):
        raise ValueError(f"Expected a 1920 × 1072 RGB still for r{n}.jpg")
    return a[:, :, ::-1].copy()


# Selection only. Source coordinates follow the outline of frame 3007.
SILHOUETTE = """
373 1074 384 1033 399 987 418 929 433 880 450 830 463 796 475 772 485 762
502 750 536 727 553 716 577 704 589 699 605 698 628 701 652 707 677 716
702 706 711 704 731 710 739 695 745 679 748 657 742 632 737 596 732 583 708 544
702 545 696 557 693 535 683 540 668 545 675 538 684 522 689 501 687 483
676 493 657 497 673 481 682 468 687 454 691 419 695 393 702 366 713 344
721 321 736 299 759 273 783 255 808 241 844 226 885 211 917 200
941 196 960 196 974 200 953 206 931 217 984 216 1017 221 1043 230 1057 240
1035 241 1016 246 1067 271 1101 281 1093 287 1069 291 1093 311 1110 331
1125 352 1134 375 1108 350 1117 387 1126 408 1135 423 1117 420 1103 411
1113 438 1117 457 1116 482 1098 451 1098 475 1093 502 1083 530 1074 484
1065 507 1049 529 1047 514 1034 537 1030 531 1025 555 1018 582 1010 604
1000 619 986 630 969 641 941 657 930 664 922 678 912 712 897 781 891 802
897 808 906 806 915 808 923 821 936 853 948 859 953 867 970 874 992 884
1015 896 1030 907 1042 921 1053 940 1061 963 1069 1006 1079 1051 1084 1075
"""


def subject_mask(a):
    pts = np.fromstring(SILHOUETTE, dtype=np.int32, sep=" ").reshape(-1, 2)
    guide = np.zeros(a.shape[:2], np.uint8)
    cv.fillPoly(guide, [pts], 255)
    band = cv.dilate(guide, np.ones((11, 11), np.uint8)) > 0
    # Relax the hand mask only in a narrow strip. Sample real colours on either side.
    dist = cv.distanceTransform(guide, cv.DIST_L2, 5) - cv.distanceTransform(255 - guide, cv.DIST_L2, 5)
    ny, nx = np.gradient(blur(dist, 2.1))
    yy, xx = np.where(band & (dist < 7))
    unit = np.maximum(0.35, np.hypot(nx[yy, xx], ny[yy, xx]))
    ux, uy = nx[yy, xx] / unit, ny[yy, xx] / unit
    d = dist[yy, xx]

    def sample(delta):
        x = np.clip(np.rint(xx + ux * (delta - d)).astype(int), 0, 1919)
        y = np.clip(np.rint(yy + uy * (delta - d)).astype(int), 0, 1071)
        return f(a[y, x])

    inside = sample(6)
    outside = sample(-6)
    line = inside - outside
    l2 = np.sum(line * line, axis=1)
    match = sat(np.sum((f(a[yy, xx]) - outside) * line, axis=1) / np.maximum(l2, 1))
    confidence = s(180, 1800, l2) * s(5.2, 1.0, np.abs(d))
    alpha = f(guide) / 255
    alpha[yy, xx] = tint(s(-2, 2, d), s(0.08, 0.96, match), confidence)
    alpha = s(0.25, 0.78, blur(alpha, 1.38))
    # Preserve the fine triangular notches. Regularise only one-pixel ledges.
    a1 = s(0.275, 0.725, blur(alpha, 2.2))
    a2 = s(0.29, 0.71, blur(alpha, 1.4))
    yy, xx = np.ogrid[:1072, :1920]
    alpha = tint(a2, a1, np.maximum(s(315, 261, yy) * s(960, 899, xx), s(610, 690, yy)))
    # Restore the lighter part of the windblown leaf touching the hair.
    g = a[280:354, 632:739].astype("float32")
    alpha[280:354, 632:739] = np.maximum(alpha[280:354, 632:739], s(9, 57, g[:, :, 1] - g[:, :, 2]))
    patch = (
        s(868, 890, np.arange(1920)[None, :])
        * s(640, 675, np.arange(1072)[:, None])
        * s(822, 803, np.arange(1072)[:, None])
    )
    alpha = tint(alpha, s(0.15, 0.85, blur(f(guide) / 255, 1.6)), patch)
    return blur(f(alpha), 0.48)


def restore(raw):
    """Conservative line recovery on luminance, bounded by local extrema."""
    rgb = f(cv.bilateralFilter(raw, 5, 9, 1.15))
    y = gray(rgb)
    lo = cv.erode(y, np.ones((5, 5), "uint8"))
    hi = cv.dilate(y, np.ones((5, 5), "uint8"))
    weight = s(3, 20, hi - lo)
    delta = (y - blur(y, 1.25)) * 0.7 + (y - blur(y, 2.0)) * 0.28
    target = np.clip(y + delta * weight, lo - 1, hi + 1)
    return np.clip(rgb + (target - y)[:, :, None], 0, 255)


def portrait():
    original = img(3007)
    matte = subject_mask(original)
    a = restore(original)
    y = gray(a)
    # The frame is a little grey. Neutralise that cast only in the hair and cotton.
    dark = ramp(
        y,
        [
            (0, "010526"),
            (30, "07112e"),
            (41, "0c1937"),
            (52, "152a47"),
            (69, "25445c"),
            (98, "4e6477"),
            (139, "9eaec4"),
            (202, "d9eaea"),
            (244, "fffff2"),
        ],
    )
    skin = ramp(
        y,
        [
            (10, "080d28"),
            (45, "291f32"),
            (68, "492f45"),
            (110, "986259"),
            (131, "c9826e"),
            (160, "d79880"),
            (182, "fbbd99"),
            (201, "ffdab9"),
            (218, "ffedca"),
            (249, "fffdf6"),
        ],
    )
    r, g, b = cv.split(a)
    warm = s(0, 22, r - b) * s(27, 75, y)
    col = tint(dark, skin, warm)
    col += (a - y[:, :, None]) * 0.22
    col = tint(col, a * 0.97 + 9, s(108, 158, y) * s(23, 5, r - b))
    # Deep greens and tiny reflected flecks stay in the original drawing.
    leaf = s(5, 27, g - r) * s(15, 48, g - b)
    col = tint(col, a * [1.1, 1.35, 1.1], leaf)
    yy, xx = np.ogrid[:1072, :1920]
    iris = np.zeros_like(y)
    for cx, cy, rx, ry in [(845, 416, 26, 29), (985, 459, 18, 28)]:
        iris = np.maximum(iris, s(1.36, 0.7, ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))
    amber = ramp(
        y,
        [
            (0, "100d24"),
            (45, "22152b"),
            (72, "40252d"),
            (98, "6b3d29"),
            (135, "cf7f37"),
            (165, "ffc96c"),
            (210, "ffefca"),
            (249, "feffff"),
        ],
    )
    amber = tint(amber, np.clip((a - 120) * 1.4 + 153, 0, 255), s(130, 180, y) * s(30, 0, r - b))
    col = tint(col, amber, iris * 0.7)
    col = tint(col, a * 1.08, s(9, 25, b - g) * s(15, 41, r - g) * 0.95)
    col = tint(col, a * [1.1, 0.99, 1.01], s(0.0, 15.0, b - g) * s(18, 42, r - g) * 0.7)
    mouth = s(1, 0.65, ((xx - 905) / 50) ** 2 + ((yy - 574) / 26) ** 2)
    col = tint(col, a * [1.075, 1.005, 1.035], mouth * s(199, 166, y) * 0.8)
    col = tint(col, a * [1.04, 1.015, 1.045], s(83, 145, y) * 0.25)
    # Subpixel softening to remove isolated block edges without reducing the line contrast.
    col = blur(f(col), 0.48)
    return original, byte(col), f(matte)
