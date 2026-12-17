"""Generate procedural apartment doors and floor textures."""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
import numpy as np
from functools import lru_cache
import math, random

out = Path(__file__).resolve().parents[1] / "007-assets"
out.mkdir(exist_ok=True)
import os


def system_font(key, *locations):
    for path in (os.getenv(key), *locations):
        if path and Path(path).is_file():
            return path
    raise FileNotFoundError("Set " + key + " to an installed font file")


latin = system_font(
    "FILM_BOLD",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
)
regular = system_font(
    "FILM_REGULAR",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
)
han = system_font(
    "FILM_CJK",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
)
rng = np.random.default_rng(512)


def noise(w, h, sx, sy=None):
    return np.asarray(
        Image.fromarray(
            rng.standard_normal((max(2, h // (sy or sx)), max(2, w // sx))).astype("f")
        ).resize((w, h), Image.Resampling.BICUBIC)
    )


def u8(a):
    return np.clip(a, 0, 255).astype("uint8")


def wall(old, number=None):
    random.seed(482)
    w, h = 2200, 1800
    im = Image.new("RGB", (w, h), (144, 156, 142))
    d = ImageDraw.Draw(im)
    r, l, c = d.rectangle, d.line, d.ellipse

    def panel(x, y, a, b, colors, ww):
        for color, k in zip(colors, ww):
            r((x, y, a, b), color)
            x += k
            y += k
            a -= k
            b -= k

    r((0, 1080, w, 1799), "#5a7470")
    for k, col in [
        (1080, "#334543"),
        (1086, "#506059"),
        (1092, "#364f4c"),
        (1687, "#9bada3"),
        (1693, "#242c2b"),
    ]:
        r((0, k, w, k + (106 if k == 1693 else 5)), col)
    for i in range(3000):
        x = random.randint(0, w)
        y = int(1788 - random.expovariate(0.005))
        l(
            (x, y, x + random.randint(-4, 5), y - random.randrange(2, 18)),
            random.choice(["#72847a", "#415752", "#33433d"]),
            random.choice([1, 1, 3]),
        )
    for n in range(42):
        x = random.randrange(w)
        y = random.choice([0, 1085, 1700])
        for j in range(random.randrange(7, 28)):
            a, b = x + random.randint(-8, 8), y + random.randrange(15)
            l((x, y, a, b), "#515a51", 1)
            x, y = a, b
    # Exposed conduit and meter box
    for x in [248, 267, 285, 1880, 1923]:
        for k, cl in [(18, "#525e58"), (12, "#747e74"), (7, "#96988b"), (2, "#9f9f93")]:
            l((x + k // 3, 0, x + k // 3, 800 if x < 300 else h), cl, k)
        for y in range(270, 1700 if x > 300 else 600, 420):
            r((x - 11, y, x + 12, y + 16), "#3b4541")
            l((x - 11, y, x + 12, y), "#afb4ac", 3)
    panel(
        94,
        570,
        491,
        984,
        ["#48514c", "#bec5b4", "#82948c", "#3a4340", "#a4a99a"],
        [8, 5, 18, 5, 1],
    )
    for x in (152, 261, 370):
        panel(
            x,
            675,
            x + 84,
            787,
            ["#3a413b", "#6b756d", "#161e1d", "#0c1415"],
            [6, 4, 4, 1],
        )
        r((x + 15, 695, x + 61, 718), "#3f4d45")
        c((x + 40, 750, x + 46, 756), "#ed5034")
    for y in range(845, 900, 8):
        l((175, y, 395, y), "#333c35", 3)
    r((435, 800, 455, 833), "#363e3a")
    for x, y in [(1572, 792), (1611, 1230)]:
        r((x, y, x + 113, y + 154), "#adac90")
        r((x + 12, y + 12, x + 100, y + 26), "#8b4431")
        for yy in range(y + 43, y + 150, 11):
            l((x + 8, yy, x + random.randint(70, 103), yy), "#5b5341", 3)
    # Fluorescent bar and entrance
    panel(
        730, 60, 1460, 138, ["#36423d", "#858e81", "#5e6558", "#afbbb3"], [9, 4, 9, 2]
    )
    r((776, 83, 1412, 115), "#ffffff")
    panel(
        690,
        328,
        1545,
        1799,
        [
            "#50564a",
            "#1b201c",
            "#373733",
            "#141917",
            "#31312d",
            "#080b0a",
            "#79725b",
            "#343631",
            "#1c201d",
            "#0c0d0c",
            "#513d32" if not old else "#485252",
        ],
        [16, 10, 9, 11, 21, 6, 4, 9, 8, 9, 1],
    )
    cols = (
        [
            "#141715",
            "#976f48",
            "#583e2e",
            "#35241c",
            "#251e18",
            "#79543a",
            "#62422e",
            "#553c2e",
        ]
        if not old
        else [
            "#282e2c",
            "#868b7d",
            "#48514c",
            "#303832",
            "#222721",
            "#6b756d",
            "#494e47",
            "#4a4f46",
        ]
    )
    for y, b in [(456, 1130), (1190, 1701)]:
        panel(828, y, 1397, b, cols, [4, 4, 9, 6, 6, 9, 5, 1])
        for x in (871, 1351):
            l((x, y + 44, x, b - 44), "#262322", 4)
    for x in [797, 1423]:
        l((x, 431, x, 1742), "#816b54", 2)
    for y in [540, 951, 1500]:
        panel(1450, y, 1476, y + 95, ["#080907", "#68664d", "#302f26"], [4, 4, 1])
    # Number, optics and lock
    panel(
        991, 559, 1239, 682, ["#0b0f0e", "#a69a76", "#4b4335", "#201f1c"], [5, 5, 3, 1]
    )
    d.text(
        (1115, 620),
        number or ("601" if old else "602"),
        "#ffe8b2",
        font=ImageFont.truetype(latin, 93),
        anchor="mm",
        stroke_width=1,
    )
    for x in [1008, 1221]:
        c((x - 4, 615, x + 4, 624), "#dec79a")
    for radius, col in [
        (32, "#1a1713"),
        (27, "#927e5b"),
        (23, "#151615"),
        (15, "#050506"),
        (7, "#172423"),
    ]:
        c((1115 - radius, 823 - radius, 1115 + radius, 823 + radius), col)
    c((1109, 812, 1119, 818), "#e6ecc8")
    for x, y in [(794, 894)]:
        panel(
            x,
            y,
            x + 66,
            y + 302,
            ["#090908", "#aca081", "#5b5142", "#121513"],
            [4, 4, 5, 1],
        )
        r((x + 19, y + 33, x + 46, y + 36), "#518884")
        c((805, 1041, 850, 1086), "#a39374")
        panel(
            821,
            1047,
            974,
            1076,
            ["#130f0e", "#807966", "#b4ac9a", "#534e41"],
            [4, 2, 3, 1],
        )
    if number:
        r((1262, 1060, 1382, 1213), "#91453b")
        r((1272, 1070, 1370, 1203), "#683229")
    elif old:
        r((1136, 1157, 1231, 1263), "#742322")
    else:
        # Folded yellow umbrella on the right of the door
        shade = Image.new("L", im.size)
        z = ImageDraw.Draw(shade)
        z.line((1525, 1135, 1374, 1798), 200, 76)
        im.paste((6, 9, 7), (0, 0, w, h), shade.filter(ImageFilter.GaussianBlur(24)))
        d.arc((1469, 1092, 1566, 1195), 176, 372, "#211910", 24)
        d.arc((1474, 1096, 1560, 1196), 190, 344, "#b68948", 6)
        l((1481, 1145, 1452, 1275), "#161714", 20)
        l((1478, 1143, 1449, 1275), "#99712f", 6)
        l((1378, 1721, 1362, 1799), "#1f1b11", 17)
        for i, color in enumerate(
            [
                "#603b07",
                "#ba7914",
                "#ecb327",
                "#ffe26b",
                "#d59212",
                "#fac034",
                "#e6a324",
                "#9a5c0d",
                "#784100",
            ]
        ):
            x = 1397 + i * 16
            y = 1212 + random.randrange(36)
            d.polygon(
                [
                    (x, y),
                    (x + 20, y - 11),
                    (x + 3, y + 113),
                    (1382, 1744),
                    (1363, 1738),
                    (x - 19, y + 92),
                ],
                color,
            )
        l((1395, 1367, 1482, 1388), "#563311", 18)
        l((1397, 1363, 1482, 1384), "#c98823", 8)
    y, x = np.mgrid[:h, :w].astype("f")
    a = np.array(im, dtype="f")
    grain = (
        noise(w, h, 1) * 6
        + noise(w, h, 4) * 4
        + noise(w, h, 23) * 3
        + noise(w, h, 109) * 4
    )
    grain += np.where(
        (x > 787) & (x < 1443) & (y > 421),
        noise(w, h, 3, 264) * 3,
        noise(w, h, 19, 230) * 4,
    )
    a += grain[:, :, None]
    lit = 0.26 + 0.78 * np.exp(-(((x - 1050) / 915) ** 2) - ((y - 285) / 1470) ** 2)
    lit *= 1 - 0.51 * np.exp(-(((x - 1553) / 50) ** 2)) * (y > 366)
    lit *= 1 - 0.37 * np.exp(-(((x - 667) / 27) ** 2)) * (y > 360)
    lit *= 1 - 0.46 * np.exp(-(((y - 1794) / 49) ** 2))
    lit += 0.34 * np.exp(-(((x - 1443) / 193) ** 2) - ((y - 1280) / 490) ** 2)
    a = a * lit[:, :, None] * [0.91, 1.01, 1.02]
    glow = np.exp(
        -((np.maximum(0, np.abs(x - 1096) - 310) / 124) ** 2 + ((y - 96) / 97) ** 2)
    )
    a += glow[:, :, None] * [122, 151, 156]
    return u8(a)


def build():
    for old in (True, False):
        Image.fromarray(wall(old)).save(out / ("601.png" if old else "602.png"))
    Image.fromarray(wall(False, "604")).save(out / "604.png")
    w, h = 1840, 1800
    a = noise(w, h, 1) * 5 + noise(w, h, 14) * 4 + noise(w, h, 110) * 4
    y, x = np.mgrid[:h, :w].astype("f")
    a += 72 - 31 * (y > 1080) - 27 * (y > 1690) - 17 * (x % 410 < 5)
    a += 19 * np.exp(-(((x - 800) / 800) ** 2))
    a *= 1 - 0.45 * np.exp(-((x / 67) ** 2))
    a += 90 * np.exp(-(((x - 840) / 190) ** 2) - ((y - 500) / 210) ** 2)
    Image.fromarray(u8(a[:, :, None] * [0.74, 1, 0.98])).save(out / "side.png")
    w, h = 2200, 1840
    y, x = np.mgrid[:h, :w].astype("f")
    a = noise(w, h, 1) * 8 + noise(w, h, 6) * 3 + noise(w, h, 90) * 5 + 54
    a -= 24 * ((x % 395 < 5) | (y % 395 < 5))
    a += 63 * np.exp(-(((x - 1087) / 301) ** 2) - ((y - 1240) / 410) ** 2)
    a -= 32 * np.exp(-(((x - 1100) / 534) ** 4) - ((y - 73) / 256) ** 4)
    a -= 23 * np.exp(-(((x - 1350) / 65) ** 2) - ((y - 68) / 55) ** 2)
    Image.fromarray(u8(a[:, :, None] * [0.83, 1, 0.96])).save(out / "floor.png")


@lru_cache(None)
def tex(f):
    return np.asarray(Image.open(out / (f + ".png")))


if __name__ == "__main__":
    build()
