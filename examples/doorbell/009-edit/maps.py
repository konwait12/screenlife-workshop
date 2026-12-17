"""Screen-life location share and the two floor-plan attachments."""

from ui import *
from functools import lru_cache
import math

NAVY = "#1c394c"
BLUE = "#1681eb"
TEAL = "#0b9c73"
RED = "#df4938"
OCHRE = "#ac682b"
GREY = "#6a757c"


def _pin(m, x, y, label, color, arm=0):
    d = Draw(m)
    w = 19 + font(13).getlength(label) / 3
    cx = x + arm
    d.circle(x, y, 7.6, white)
    d.circle(x, y, 5.6, color)
    d.poly([x, y - 6, cx - 7, y - 21, cx + 7, y - 21], color)
    d.rect(cx - w / 2, y - 45, w, 27, "#9ca8a7", 6)
    d.rect(cx - w / 2, y - 46, w, 27, color, 6)
    d.txt(cx, y - 32, label, 13, white, b=True)


@lru_cache(1)
def _map():
    # All markers share one local coordinate system.
    m = base("#edf0ed", 550, 480)
    d = Draw(m)
    d.rect(72, 55, 336, 374, "#e4e9e7", 10)
    d.rect(89, 75, 302, 305, "#d1e9d5", 9)
    d.rect(142, 189, 197, 79, "#bce5bf", 9)
    d.rect(232, 201, 91, 45, "#97d3e7", 17, "#b9dfea", 3)
    for x, y in [
        (58, 33),
        (294, 48),
        (121, 9),
        (23, 227),
        (419, 13),
        (449, 168),
        (19, 478),
        (16, 323),
        (417, 297),
        (268, 498),
        (367, 480),
        (190, 479),
        (283, 14),
    ]:
        d.rect(x, y, 51, 31, "#d7dfdf", 1)
        d.rect(x - 2, y - 2, 48, 28, "#e5eaea", 1, "#d1d8dc", 0.6)
    roads = [
        ([0, 48, 480, 48], 21),
        ([53, 0, 53, 550], 22),
        ([426, 0, 426, 550], 16),
        ([0, 410, 480, 410], 26),
        ([0, 438, 480, 438], 19),
    ]
    for a, w in roads:
        d.path(a, "#d4dce0", w + 2)
        d.path(a, "#fffefb", w)
    for a in [
        [84, 81, 84, 363, 395, 363, 395, 81, 84, 81],
        [85, 182, 394, 182],
        [84, 267, 395, 267],
        [212, 182, 212, 410],
        [215, 277, 265, 277, 265, 410],
        [134, 362, 134, 266],
        [340, 266, 340, 363],
        [85, 219, 130, 219, 130, 268],
    ]:
        d.path(a, "#d8dfdf", 9)
        d.path(a, "#fcfdfb", 7)
    for x, y, w, txt in [
        (96, 100, 68, "5栋"),
        (175, 92, 116, "6栋"),
        (305, 100, 79, "7栋"),
        (93, 140, 72, "2栋"),
        (174, 133, 117, "3号楼"),
        (305, 140, 78, "4栋"),
        (100, 282, 98, "1栋"),
        (276, 286, 108, "8栋"),
        (103, 322, 102, "9栋"),
        (272, 324, 108, "10栋"),
    ]:
        for dx, col in [(3, "#bdc8cd"), (0, "#e0e5e8")]:
            d.rect(x + dx, y + dx, w, 23, col, 1, "#c1cbd1", 0.65)
            for j in range(4, int(w - 11), 20):
                d.rect(x + j + dx, y + 20 + dx, 11, 6, col, 1)
        d.txt(
            x + w / 2,
            y + 12,
            txt,
            11 if txt != "3号楼" else 13,
            NAVY if txt == "3号楼" else "#738188",
            b=txt == "3号楼",
        )
    for i in range(6):
        d.rect(226 + i * 5, 398, 2.4, 24, "#e8ecec")
    d.rect(228, 370, 27, 18, "#e8ddce", 2, "#baae99", 1)
    d.txt(285, 381, "南门值班室", 12, OCHRE, "lm", True)
    d.txt(153, 229, "青禾里", 16, "#57946b", b=True)
    d.txt(277, 223, "荷塘", 11, "#377d9a")
    d.txt(175, 410, "青 桐 路", 12, "#7e8b91")
    d.txt(317, 431, "青禾里南门", 11, "#405b64")
    d.txt(108, 385, "便利店", 11, "#9d7961", "lm")
    d.txt(311, 474, "青桐路小学", 12, "#78888c")
    for x in (125, 357):
        d.rect(x, 433, 10, 11, "#6789b8", 2)
        d.txt(x + 5, 438, "P", 8, white, b=True)
    # The user's own GPS fix aligns with the building. The other two
    # reports are inside the same guard booth, about two metres apart.
    d.circle(237, 177, 20, None, "#89b2e2", 0.9)
    d.circle(236, 374, 17, None, "#73b599", 0.9)
    _pin(m, 237, 177, "我", BLUE, -56)
    _pin(m, 234, 374, "小夏", TEAL, -35)
    _pin(m, 241, 374, "物业 · 齐叔", "#344a60", 46)
    return m


@lru_cache(5)
def _gps_frame(minute, focus):
    m = base(white)
    d = Draw(m)
    status(d, minute)
    d.txt(180, 48, "共享实时位置", 16, ink, b=True)
    d.path([16, 46, 24, 54, 32, 46], ink, 1.6)
    d.txt(340, 48, "退出", 14, "#cf483b", "rm")
    d.rect(158, 442, 44, 4, "#d8dadd", 2)
    d.txt(15, 469, "3 人正在共享位置", 14, ink, "lm", True)
    for i, (name, addr, who, c) in enumerate(
        [
            ("小方", "青禾里 · 3号楼", "R", BLUE),
            ("小夏", "南门值班室", "Z", TEAL),
            ("物业 · 齐叔", "南门值班室", "G", "#344a60"),
        ]
    ):
        y = 503 + i * 46
        if i == focus:
            d.rect(0, y - 21, 360, 43, "#eff7f4")
        put(m, avatar(who).resize(pts(32, 32)), 15, y - 16, 5)
        d.txt(57, y - 7, name, 13, ink, "lm", True)
        d.txt(57, y + 9, addr, 11, GREY, "lm")
        d.txt(339, y, "我" if not i else "距我 78 米", 12, c, "rm", True)
        if i < 2:
            d.path([57, y + 22, 360, y + 22], "#e9eded", 0.5)
    home(d)
    return m


@lru_cache(12)
def _clipmap(scale, down):
    # 78 metres is represented by 197 logical points at the initial scale.
    x, y = 240, 276 + down
    w, h = 180 / scale, 182.5 / scale
    im = _map().resize(
        pts(360, 365),
        Image.Resampling.BILINEAR,
        box=tuple(v * 3 for v in (x - w, y - h, x + w, y + h)),
    )
    d = Draw(im)
    d.circle(330, 31, 16, white, "#d1d8d6", 0.7)
    d.poly([330, 19, 325, 33, 335, 33], "#dc4c46")
    d.poly([325, 33, 335, 33, 330, 43], "#a6adb1")
    d.rect(309, 309, 35, 35, white, 6, "#d4dcdc", 0.7)
    d.circle(326.5, 326.5, 7.2, None, "#535e66", 1.1)
    d.circle(326.5, 326.5, 3, BLUE)
    for a in range(4):
        u, v = math.cos(a * math.pi / 2), math.sin(a * math.pi / 2)
        d.path(
            [326.5 + 7 * u, 326.5 + 7 * v, 326.5 + 10 * u, 326.5 + 10 * v], "#535e66", 1
        )
    length = 197 * scale * 20 / 78
    d.rect(12, 326, length + 13, 29, white, 3)
    d.txt(18 + length / 2, 336, "20 米", 10, "#485861")
    d.path([18, 342, 18, 347, 18 + length, 347, 18 + length, 342], "#485861", 1)
    return im


def gps(t, elapsed):
    q = ease((elapsed - 0.8) / 0.55) - ease((elapsed - 3.7) / 0.55)
    z = 0
    s = 1 + 0.27 * q + 0.35 * z
    dy = 32 * q + 99 * z
    m = _gps_frame(int(t), 1 if q > 0.5 else 2 if z > 0.5 else -1).copy()
    put(m, _clipmap(round(s, 4), round(dy, 3)), 0, 70)
    d = Draw(m)
    r = (t % 1.75) / 1.75
    col = tuple(
        int(c * (1 - r) + e * r) for c, e in zip((30, 164, 133), (214, 225, 216))
    )
    d.circle(180 - 3.5 * s, 252.5 + (98 - dy) * s, (9 + 8 * r) * s, None, col, 1.08)
    return m
