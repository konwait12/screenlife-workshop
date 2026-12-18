from ui import *
import maps
from stills import StillTrack


@lru_cache(1)
def photos():
    starts = [i for i, (_, key, _) in enumerate(T["scenes"]) if key == "live"]
    if len(starts) != 1:
        raise ValueError("This example expects one live scene")
    i = starts[0]
    end = T["scenes"][i + 1][0] if i + 1 < len(T["scenes"]) else D
    return StillTrack(
        T["peephole"],
        P / "007-assets" / "peephole",
        round((end - T["scenes"][i][0]) * FPS),
    )


@lru_cache(140)
def bubble(side, text):
    if side == "stamp":
        m = base(paper, 39)
        Draw(m).txt(180, 20, text, 11.7, "#919191")
        return m
    right = side == "R"
    y = 0 if right else 18
    f = font(16)
    lines = [""]
    for ch in text:
        if f.getlength(lines[-1] + ch) > px(219):
            lines.append("")
        lines[-1] += ch
    h = 18 + 22 * len(lines)
    w = max(f.getlength(a) for a in lines) / 3 + 22
    if text == "#gps":
        w, h = 226, 80
    m = base(paper, y + h + 15)
    d = Draw(m)
    col = green if right else white
    x = 300 - w if right else 60
    put(m, avatar(side), 310 if right else 12, 0, 5)
    if not right:
        d.txt(x, 6, T["people"][side], 11.6, "#808080", "lm")
    if w:
        d.rect(x, y, w, h, col, 5)
        d.poly(
            [299, y + 13, 305, y + 19, 299, y + 25]
            if right
            else [61, y + 13, 55, y + 19, 61, y + 25],
            col,
        )
        if text == "#gps":
            d.circle(89, 44, 15, "#20b879")
            d.poly([80, 44, 97, 36, 90, 54, 88, 46], white)
            d.txt(115, 44, "共享实时位置", 16, ink, "lm")
            d.path([72, 70, 275, 70], paper, 0.6)
            d.txt(72, 83, "小夏发起了位置共享", 11, "#848484", "lm")
        else:
            for i, line in enumerate(lines):
                d.txt(x + 11, y + 20 + i * 22, line, 16, ink, "lm")
    return m


def chat(t):
    m = base(paper)
    d = Draw(m)
    k = max((gate(t, a, b + 0.23, 0.22) for a, b in T["keyboard"]), default=0)
    foot = 640 - round(k * 264)
    y = foot - 50 - round(23 * (1 - k))
    items = []
    total = 0
    for start, side, text in T["messages"]:
        if t < start:
            continue
        p = bubble(side, text)
        alpha = ease((t - start) / 0.18)
        items.append((p, alpha))
        total += p.height / 3 * alpha
    top = min(77, y - total - 2)
    for p, a in items:
        if top + p.height / 3 > 70:
            put(
                m,
                p if a == 1 else Image.blend(base(paper, p.height / 3), p, a),
                0,
                top + 6 * (1 - a),
            )
        top += p.height / 3 * a
    d.rect(0, 0, 360, 70, paper)
    d.path([0, 69.5, 360, 69.5], "#d9d9d9", 0.4)
    status(d, t)
    d.path([20, 39, 12, 47, 20, 55], ink, 2)
    d.rect(26, 38, 25, 18, "#dcdcdc", 10)
    d.txt(38, 47, "3", 12)
    d.txt(180, 47, T["chat"], 16, b=True)
    for i in range(3):
        d.circle(330 + i * 6, 47, 1.6, ink)
    done = ime = ""
    if k > 0:
        foot, done, ime = keyboard(m, t, k)
    d.rect(0, y, 360, foot - y, "#f7f7f7")
    d.path([0, y, 360, y], "#d2d2d2", 0.5)
    d.rect(43, y + 7, 231, 36, white, 5)
    for x in (21, 296, 335):
        d.circle(x, y + 25, 12, None, ink, 1.4)
    for r in [3, 6, 9]:
        d.arc(16, y + 25, r, -52, 52, ink, 1)
    for x in [292, 300]:
        d.circle(x, y + 22, 1.2, ink)
    d.arc(296, y + 24, 7, 27, 153, ink, 1.3)
    d.path([328, y + 25, 342, y + 25], ink, 1.3)
    d.path([335, y + 18, 335, y + 32], ink, 1.3)
    d.txt(51, y + 25, done, 16, ink, "lm")
    tx = 51 + font(16).getlength(done) / 3
    if ime:
        w = font(16, False, True).getlength(ime) / 3
        d.rect(tx, y + 14, w, 22, "#e1eefb")
        d.txt(tx, y + 25, ime, 16, ink, "lm")
        tx += w
    if k > 0.9 and (ime or t % 1 < 0.58):
        d.rect(tx, y + 14, 1.55, 22, "#07a05a")
    home(d)
    return m


slate = "#101318"
light = "#b0bac6"
sea = "#39c9af"


def heading(d, t, title, info):
    status(d, t, white)
    d.path([22, 43, 14, 51, 22, 59], white, 1.8)
    d.txt(180, 43, title, 15, white, b=True)
    d.txt(180, 62, info, 10.5, light)
    for i in range(3):
        d.circle(324 + i * 6, 51, 1.6, white)
    home(d, white)


def camera(t, elapsed):
    m = base(slate)
    d = Draw(m)
    heading(d, t, "我家门口", "602   ·   智能猫眼")
    y = 87
    pic = photos().image(round(elapsed * FPS))
    put(m, pic, 0, y)
    d.rect(9, y + 8, 118, 20, "#10181a", 3)
    d.txt(15, y + 18, clock(t, True) + "   CAM 602", 11, white, "lm", True)
    d.circle(302, y + 17.5, 3, sea)
    d.txt(328, y + 18, "实时", 11, white)
    d.circle(180, 538, 29, "#25323c")
    for x in (71, 289):
        d.circle(x, 539, 22, "#202830")
    d.rect(174, 524, 12, 20, white, 6)
    d.arc(180, 538, 10, 0, 180, white, 1.6)
    d.path([180, 548, 180, 553], white, 1.8)
    d.rect(59, 531, 24, 17, None, 3, white, 1.5)
    d.rect(65, 528, 12, 4, white, 2)
    d.circle(71, 539, 5, None, white, 1.5)
    d.rect(277, 531, 16, 15, None, 2, white, 1.6)
    d.path([293, 535, 300, 531, 300, 546, 293, 542], white, 1.6)
    for x, txt in [(71, "截屏"), (180, "按住对讲"), (289, "录像")]:
        d.txt(x, 588, txt, 13, light)
    return m


def scene(t, key):
    elapsed = t - T["scenes"][shot(t)][0]
    if key == "lock":
        return lock(t)
    if key == "chat":
        return chat(t)
    if key == "gps":
        return maps.gps(t, elapsed)
    if key == "live":
        return camera(t, elapsed)
    if key == "black":
        return base("#000000")
    raise ValueError(key)


def shot(t):
    return max(i for i, row in enumerate(T["scenes"]) if t >= row[0])


def frame(t):
    i = shot(t)
    a, k, _ = T["scenes"][i]
    m = scene(t, k)
    if i and t - a < 0.34 and k not in ("black", "title"):
        b, prior, _ = T["scenes"][i - 1]
        v = ease((t - a) / 0.34)
        old = scene(a - 1 / FPS, prior)
        if prior == "lock":
            put(m, old, 0, -640 * v)
        elif k in ("live",) or prior == "live":
            # Switch between two full-screen applications with a horizontal gesture.
            sign = 1 if prior == "live" else -1
            layer = base("#090c10")
            for item, shift, frac in [(old, sign * v, v), (m, -sign * (1 - v), 1 - v)]:
                scale = 1 - 0.08 * frac
                w, h = round(W * scale), round(H * scale)
                tile = item.resize((w, h), Image.Resampling.BILINEAR)
                put(layer, tile, shift * 371 + (W - w) / 6, (H - h) / 6, 14 * frac)
            m = layer
        else:
            enter = k != "chat"
            p = v if enter else 1 - v
            back, front = (old, m) if enter else (m, old)
            put(back, front, 360 * (1 - p), 0)
            m = back
    if k == "live":
        for a, b, who, msg, app in T["banner"]:
            if a <= t < b:
                v = gate(
                    t,
                    a,
                    min(b, T["scenes"][i + 1][0] if i + 1 < len(T["scenes"]) else D),
                    0.24,
                )
                banner(m, t, who, msg, app, 29 - 110 * (1 - v), v)
    if t < 0.24:
        m = ImageEnhance.Brightness(m).enhance(0.25 + 0.75 * ease(t / 0.24))
    return m


def boardproof(file, times):
    cols = 5
    sheet = Image.new("RGB", (cols * 234, 416 * math.ceil(len(times) / cols)))
    for i, t in enumerate(times):
        img = frame(t).resize((234, 416), Image.Resampling.LANCZOS)
        sheet.paste(img, (i % cols * 234, i // cols * 416))
    sheet.save(file, quality=92)
