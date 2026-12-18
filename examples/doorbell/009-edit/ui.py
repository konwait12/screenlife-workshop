from score import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
import random
import screen

W, H = 1080, 1920
ink = "#141414"
paper = "#EDEDED"
white = "#ffffff"
green = "#95ec69"


def px(x):
    return round(x * 3)


def pts(*xy):
    return tuple(map(px, xy))


@lru_cache(125)
def font(sz, bold=False, latin=False):
    if latin:
        f = screen.latin if bold else screen.regular
        return ImageFont.truetype(f, px(sz))
    return ImageFont.truetype(screen.han, px(sz), index=0)


class Draw:
    def __init__(self, m):
        self.m = m
        self.d = ImageDraw.Draw(m)

    def rect(self, x, y, w, h, c, r=0, edge=None, sw=1):
        self.d.rounded_rectangle(
            pts(x, y, x + w, y + h), px(r), fill=c, outline=edge, width=px(sw)
        )

    def circle(self, x, y, r, c, edge=None, sw=1):
        self.d.ellipse(pts(x - r, y - r, x + r, y + r), c, edge, px(sw))

    def arc(self, x, y, r, a, b, c, sw=1):
        self.d.arc(pts(x - r, y - r, x + r, y + r), a, b, c, px(sw))

    def path(self, a, c=ink, sw=1.5):
        self.d.line(pts(*a), c, px(sw), joint="curve")

    def poly(self, a, c):
        self.d.polygon(pts(*a), c)

    def txt(self, x, y, s, sz=16, c=ink, anchor="mm", b=False):
        ascii = s.isascii()
        f = font(sz, b, ascii)
        self.d.text(
            pts(x, y + (0 if ascii else -0.7)),
            s,
            c,
            font=f,
            anchor=anchor,
            stroke_width=int(b and not ascii),
            stroke_fill=c,
        )


def base(c, h=640, w=360):
    return Image.new("RGB", pts(w, h), c)


def mask(im, r):
    a = Image.new("L", im.size)
    ImageDraw.Draw(a).rounded_rectangle(
        (0, 0, im.width - 1, im.height - 1), round(r), 255
    )
    return a


def put(m, p, x, y, r=0):
    m.paste(p, pts(x, y), mask(p, px(r)) if r else None)


def status(d, t, col=ink, lock=False):
    if not lock:
        d.txt(44, 16, clock(t), 14, col, b=True)
    else:
        d.txt(42, 16, "中国移动", 11, col)
    for j in range(4):
        d.rect(275 + 4 * j, 18.5 - 2.6 * j, 2.6, 4 + 2.6 * j, col, 0.7)
    for r in [6, 9.5]:
        d.arc(301, 22, r, 224, 316, col, 2.1)
    d.circle(301, 20, 1.8, col)
    d.rect(315, 10.5, 22, 11, None, 3, col, 0.85)
    d.rect(317, 12.4, 7.5, 7.3, col, 1)
    d.rect(338, 14, 1.4, 4, col, 0.6)


def home(d, col=ink):
    d.rect(119, 630, 122, 4.5, col, 2.25)


@lru_cache(8)
def avatar(i):
    m = base("#26414c" if i == "R" else "#e3a86b", 38, 38)
    d = Draw(m)
    if i == "M":
        d.rect(0, 0, 38, 38, "#25403d")
        for x, y, r in [(8, 4, 8), (31, 28, 12), (9, 30, 7), (20, 17, 14)]:
            for k in range(7):
                d.circle(
                    x + r * 0.51 * math.cos(6.28 * k / 7),
                    y + r * 0.51 * math.sin(6.28 * k / 7),
                    r * 0.48,
                    "#ec91a3" if r == 14 else "#9c4a60",
                )
            d.circle(x, y, 0.23 * r, "#ffdb85")
    elif i == "Z":
        d.rect(0, 0, 38, 38, "#344358")
        d.circle(14, 15, 12, "#fc985e")
        d.rect(0, 24, 38, 16, "#202732")
        for x in [9, 30]:
            d.circle(x, 26, 6, "#111722", "#9ba0a2", 1.7)
        d.poly([6, 19, 15, 18, 21, 13, 26, 13, 33, 24, 29, 24, 17, 27], "#0c1820")
        d.path([11, 19, 21, 19, 26, 14], "#f4c38f", 1.8)
        d.circle(29, 17, 2, white)
    elif i == "A":
        d.rect(0, 0, 38, 38, "#bfc9ea")
        d.circle(24, 12, 8, "#fff6df")
        d.poly([0, 23, 22, 18, 38, 21, 38, 38, 0, 38], "#787daf")
        for j in range(5):
            d.path([j * 9, 24 + j * 2, j * 9 + 10, 23 + j * 2], "#dacadd", 1)
        d.path([14, 31, 16, 19, 17, 32], "#202338", 3)
        d.circle(16, 16, 3, "#222238")
    elif i == "G":
        d.rect(0, 0, 38, 38, "#184978")
        d.poly([6, 9, 19, 4, 32, 9, 30, 26, 19, 34, 8, 26], "#e8c773")
        d.poly([8, 10, 19, 6, 30, 10, 28, 25, 19, 31, 10, 25], "#1b4162")
        d.path([12, 18, 19, 12, 26, 18, 26, 25, 12, 25, 12, 18], white, 1.4)
        d.rect(17, 19, 4, 6, white)
    elif i == "L":
        d.circle(21, 20, 19, "#f2c793")
        d.poly([3, 14, 8, 3, 17, 11, 24, 11, 34, 3, 37, 23, 30, 33, 7, 34], "#272522")
        d.circle(20, 22, 16, "#282422")
        for x in (12, 27):
            d.circle(x, 19, 4, "#f4e7a5")
            d.circle(x + 1, 18.7, 2.3, ink)
        d.poly([17, 22, 22, 22, 19, 24], "#ffb89a")
        d.circle(19, 43, 16, "#f3ecde")
        for i in (0, 1):
            d.path([8, 23 + 2 * i, 0, 21 + 4 * i], "#faecdf", 0.45)
            d.path([30, 23 + 2 * i, 38, 21 + 4 * i], "#faecdf", 0.45)
    else:
        d.circle(25, 11, 7, "#efd0a1")
        for y, c in [(26, "#648283"), (32, "#345866"), (36, "#132d36")]:
            d.poly(
                [0, y, 11, y - 10, 23, y - 2, 36, y - 7, 40, y + 3, 40, 39, 0, 39], c
            )
        d.path([9, 31, 9, 9, 17, 9, 17, 12], "#1c2c2e", 1.3)
        d.circle(17, 13, 1.4, "#ffd6a3")
    return m


@lru_cache(3)
def appicon(k):
    a = base("#0ebb62" if k == "chat" else "#0d807b", 38, 38)
    d = Draw(a)
    if k == "chat":
        for x, y, r, c in [
            (15, 16, 11, white),
            (24, 23, 10, "#0ebb62"),
            (24, 23, 9, white),
        ]:
            d.d.ellipse(pts(x - r, y - r * 0.83, x + r, y + r * 0.83), c)
            s = 1 if x > 18 else -1
            d.poly([x, y + 5, x + 7 * s, y + 10, x + 6 * s, y + 4], c)
            for dx in [-1, 1]:
                d.circle(x + dx * r * 0.37, y - 2, r * 0.11, "#0ebb62")
    else:
        d.path([6, 18, 19, 7, 32, 18], white, 2.3)
        d.path([10, 17, 10, 29, 28, 29, 28, 17], white, 2.1)
        d.circle(19, 20, 3.4, white)
    return a


@lru_cache(1)
def wallpaper():
    y, x = np.mgrid[0:H, 0:W].astype("f")
    f = (y / H) ** 1.45
    a = np.array([11, 27, 46]) + f[:, :, None] * [72, 99, 94]
    a += screen.noise(W, H, 140, 41)[:, :, None] * f[:, :, None] * 7
    a += screen.noise(W, H, 2)[:, :, None] * 1.4
    a += np.exp(-(((x - 791) / 173) ** 2) - ((y - 703) / 173) ** 2)[:, :, None] * [
        32,
        34,
        29,
    ]
    m = Image.fromarray(screen.u8(a))
    d = Draw(m)
    d.circle(263, 234, 11, "#ffedc4")
    rng = random.Random(338)
    for k, c in enumerate(["#2b4959", "#192f3c", "#0b1824"]):
        x = -15
        while x < 360:
            w = rng.randrange(35, 89)
            y = rng.randrange(268 + k * 43, 420 + k * 39)
            d.rect(x, y, w, 640 - y, c)
            d.rect(x + 8, y - 10, w * 0.4, 11, c)
            d.path([x + 14, y, x + 14, y - 28], c, 1)
            for cx in range(x + 4, x + w - 6, 8):
                for cy in range(y + 6, 640, 12):
                    d.rect(
                        cx,
                        cy,
                        4,
                        6,
                        rng.choice(["#c29e78", "#637780", "#f8ca89"])
                        if rng.random() < 0.077
                        else "#142432",
                    )
            x += w
    for k in [0, 4, 21]:
        d.path(
            [
                i
                for j in range(37)
                for i in (j * 10, 297 + k - 52 * ((j - 19) / 18) ** 2)
            ],
            "#142739",
            0.7,
        )
    m.paste(
        (3, 12, 23),
        (0, 0, W, H),
        Image.linear_gradient("L").resize((W, H)).point(lambda x: x * 0.61),
    )
    return m


def banner(m, t, title, body, k, y=28, alpha=1):
    x = 9
    under = m.crop(pts(x, y, x + 342, y + 75))
    bg = Image.blend(
        under.filter(ImageFilter.GaussianBlur(27)), base("#f5f6f8", 75, 342), 0.89
    )
    put(bg, appicon(k), 12, 18, 9)
    d = Draw(bg)
    d.txt(62, 25, title, 14, ink, "lm", True)
    d.txt(62, 48, body, 14, ink, "lm")
    d.txt(327, 23, "现在", 11, "#77777c", "rm")
    put(m, Image.blend(under, bg, alpha), x, y, 19)


def lock(t):
    m = wallpaper().copy()
    d = Draw(m)
    status(d, t, white, True)
    d.arc(180, 39, 6, 180, 360, white, 2.1)
    d.rect(172.5, 39, 15, 12, white, 2)
    d.txt(180, 92, T["date"], 18, "#dbe9ec", b=True)
    d.txt(180, 149, clock(t).lstrip("0"), 85, "#e4efef", b=True)
    ts, side, msg = next(row for row in T["messages"] if row[0] > 0)
    if t >= ts:
        a = ease((t - ts) / 0.23)
        banner(
            m,
            t,
            T["chat"],
            T["people"][side] + "：" + msg,
            "chat",
            469 + (1 - a) * 28,
            a,
        )
    for x in (54, 306):
        d.circle(x, 580, 23, "#24333d")
    d.poly(
        [48, 569, 60, 569, 60, 573, 57, 578, 57, 591, 51, 591, 51, 578, 48, 573], white
    )
    d.path([48, 572, 60, 572], "#24333d", 1)
    d.rect(295, 574, 22, 14, white, 3)
    d.rect(301, 571, 10, 4, white, 1)
    d.circle(306, 581, 5, "#24333d")
    d.txt(180, 608, "向上轻扫以解锁", 12, white)
    home(d, white)
    return m


@lru_cache(1)
def board():
    m = base("#d2d5dc", 264)
    d = Draw(m)
    for i, row in enumerate(["qwertyuiop", "asdfghjkl", "zxcvbnm"]):
        for j, c in enumerate(row):
            x = 180 + (j - (len(row) - 1) / 2) * 36
            y = 57 + i * 47
            d.rect(x - 15.5, y - 19, 31, 39, "#8f9298", 4.6)
            d.rect(x - 15.5, y - 20, 31, 39, white, 4.6)
            d.txt(x, y - 1, c, 23)
    for x in [3, 317]:
        d.rect(x, 131, 40, 39, "#afb4be", 5)
    d.path(
        [13, 151, 23, 140, 33, 151, 28, 151, 28, 160, 18, 160, 18, 151, 13, 151],
        ink,
        1.15,
    )
    d.path([326, 151, 333, 143, 347, 143, 347, 159, 333, 159, 326, 151], ink, 1.3)
    d.path([336, 147, 343, 154], ink, 1)
    d.path([343, 147, 336, 154], ink, 1)
    for x, w, label, c in [
        (3, 40, "123", "#afb4be"),
        (49, 40, "", " #afb4be".strip()),
        (95, 170, "空格", white),
        (271, 86, "发送", "#087ef8"),
    ]:
        d.rect(x, 179, w, 39, "#8f9298", 5)
        d.rect(x, 178, w, 39, c, 5)
        d.txt(x + w / 2, 198, label, 15, white if x == 271 else ink)
    d.circle(69, 198, 10, None, ink, 1.3)
    for x in (66, 72):
        d.circle(x, 195, 1.15, ink)
    d.arc(69, 197, 6, 30, 150, ink, 1.3)
    d.circle(32, 239, 10, None, "#51555b", 1.25)
    d.d.ellipse(pts(28, 229, 36, 249), None, "#51555b", 4)
    d.path([22, 239, 42, 239], "#51555b", 1)
    d.rect(322, 228, 9, 14, "#575961", 5)
    d.arc(326.5, 236, 8, 0, 180, "#575961", 1.6)
    d.path([326.5, 244, 326.5, 248], "#575961", 1.8)
    return m


candidates = {spell: word for row in T["input"] for spell, word in row["words"]}


def keyboard(m, t, k):
    y = 640 - round(k * 264)
    put(m, board(), 0, y)
    d = Draw(m)
    active = next((item for item in reversed(keys) if item[0] <= t < item[1]), None)
    done, ime = "", ""
    labels = "好的  这个  我  可以  就是  怎么  有"
    if active:
        start, _, done, ime, c = active
        if ime:
            first = candidates.get(
                ime,
                next((v for key, v in candidates.items() if key.startswith(ime)), ime),
            )
            first = next(
                (
                    v
                    for row in T["input"]
                    if row["at"] <= t < row["until"]
                    for key, v in row["words"]
                    if key.startswith(ime)
                ),
                first,
            )
            labels = (
                first
                + "    "
                + (
                    "沃  我们  我的  喔  握"
                    if ime.startswith("w")
                    else "的  了  是  你  我  吗  好"
                )
            )
        if t - start < 0.095 and c:
            if c == "-":
                d.rect(317, y + 131, 40, 39, "#91959b", 4)
            else:
                for i, row in enumerate(["qwertyuiop", "asdfghjkl", "zxcvbnm"]):
                    if c in row:
                        x = 180 + (row.index(c) - (len(row) - 1) / 2) * 36
                        yy = y + 57 + 47 * i
                        d.rect(x - 15.5, yy - 35, 31, 53, white, 4)
                        cx = min(337, max(24, x))
                        d.rect(cx - 23, yy - 69, 46, 48, white, 10, "#c2c2c2", 0.5)
                        d.txt(cx, yy - 46, c, 28)
    if not (
        active and t - active[0] < 0.095 and active[4] in "qwertyuiop" and active[4]
    ):
        d.txt(10, y + 17, labels, 14, ink, "lm")
        d.path([336, y + 14, 342, y + 20, 348, y + 14], ink, 1)
    return y, done, ime
