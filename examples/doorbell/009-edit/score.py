"""Event clock shared by picture, subtitles and original stereo Foley."""

from pathlib import Path
from functools import lru_cache
import json, wave, math
import numpy as np

P = Path(__file__).resolve().parents[1]
T = json.loads((P / "004-timeline/timeline.json").read_text())
FPS = T["format"]["fps"]
N = T["format"]["durationFrames"]
D = N / FPS
clock0 = sum(int(n) * 60**i for i, n in enumerate(reversed(T["clock"].split(":"))))


def clock(t, full=False):
    v = int(clock0 + t)
    return "%02d:%02d" % (v // 3600 % 24, v // 60 % 60) + (
        ":%02d" % (v % 60) if full else ""
    )


def unit(x):
    return min(1, max(0, x))


def ease(x):
    x = unit(x)
    return x * x * (3 - 2 * x)


def gate(t, a, b, w=0.25):
    return ease((t - a) / w) * ease((b - t) / w)


def actions():
    rng = np.random.default_rng(145)
    for s in T["input"]:
        letters = []
        for spelling, word in s["words"]:
            for c in spelling:
                letters.append((c, None, rng.uniform(0.71, 1.28) if c != "-" else 2.4))
            if spelling != "-":
                letters.append(("", word, 1.45 if word != "有" else 2.4))
        used = 0
        scale = (s["until"] - s["at"] - 0.16) / sum(row[2] for row in letters)
        done = ime = ""
        for k, (c, commit, duration) in enumerate(letters):
            if c == "-":
                done = done[:-1]
                ime = ""
            elif commit is not None:
                done += commit
                ime = ""
            else:
                ime += c
            yield s["at"] + used, s["until"], done, ime, c
            used += scale * duration


keys = list(actions())


def sound():
    A = P / "008-audio"
    A.mkdir(exist_ok=True)
    sr = 48000
    rng = np.random.default_rng(602)

    def axis(s):
        return np.arange(round(s * sr)) / sr

    def sin(x):
        return np.sin(x * 2 * np.pi)

    def dust(t, color=1200):
        n = len(t)
        u = np.arange(n) * color / sr
        return np.interp(
            u, np.arange(int(u[-1]) + 2), rng.standard_normal(int(u[-1]) + 2)
        )

    amb = np.zeros((round(D * sr), 2), dtype="f")
    dry = amb.copy()

    def put(dst, when, x, pan=0):
        start = round(when * sr)
        end = min(len(amb), start + len(x))
        if start < end:
            dst[start:end] += x[: end - start, None] * np.array([1 - pan, 1 + pan])

    knots = T["ambience"]
    # Render the sustained tracks in blocks to keep memory bounded.
    for start in range(0, math.ceil(D), 8):
        t = axis(min(8, D - start)) + start
        fog = np.interp(t, *zip(*knots))
        env = np.interp(t, [0, 0.2, D - 1, D], [0.15, 0.62, 0.62, 0])
        for ch in (0, 1):
            air = env * (
                0.009 * dust(t, 730)
                + 0.0033 * dust(t, 7700)
                + 0.012 * sin(100 * t + 0.12 * ch)
                + 0.003 * sin(201 * t + 0.31 * ch)
            )
            air += fog * (
                0.065 * sin(55 * t + 0.14 * ch)
                + 0.032 * sin(t * 55.51)
                + 0.025 * sin(109.6 * t + 0.26 * sin(t * 0.18))
                + 0.016 * sin(165.07 * t + 0.42 * ch)
                + 0.012 * sin(219.39 * t + 0.2 * ch)
            )
            air += fog**2 * (
                0.014 * sin(329.4 * t + 0.3 * sin(t * 0.13))
                + 0.009 * sin(t * 330.1 + 0.1 * ch)
            )
            amb[start * sr : start * sr + len(t), ch] = air

    def foley(at, kind, amp=1):
        jitter = rng.uniform(0.958, 1.04)
        pan = rng.uniform(-0.14, 0.14)
        if kind in ["step", "hit", "latch"]:
            t = axis(0.72)
            hz = (1 if kind == "hit" else 0.66 if kind == "step" else 1.6) * jitter
            x = sum(
                g * sin(h * t * hz + 0.24 * np.exp(-190 * t)) * np.exp(-t / tau)
                for h, g, tau in [
                    (112, 0.62, 0.077),
                    (189, 0.71, 0.047),
                    (268, 0.36, 0.063),
                    (450, 0.27, 0.022),
                    (712, 0.17, 0.015),
                    (1250, 0.1, 0.008),
                ]
            )
            x += (dust(t, 1300) * 0.41 + dust(t, 8000) * 0.19) * np.exp(-t / 0.014)
            x *= 0.43 * (1 - np.exp(-2200 * t))
            if kind == "step":
                x = x * 0.64 + 0.058 * dust(t, 920) * np.exp(
                    -(((t - 0.08) / 0.055) ** 2)
                )

        elif kind in ["key", "tap", "snap"]:
            t = axis(0.066)
            hz = jitter * (1280 if kind == "key" else 700)
            x = (
                0.098
                * (sin(t * hz) + 0.4 * sin(t * hz * 2.07) + 1.8 * dust(t, 6700))
                * np.exp(-t / 0.0055)
            )
            x += 0.048 * dust(t, 4400) * np.exp(-(((t - 0.017) / 0.005) ** 2))
        elif kind in ["in", "send", "chime", "buzz"]:
            t = axis(0.85)
            if kind == "buzz":
                x = (
                    0.089
                    * (sin(151 * t) + 0.26 * sin(301 * t) + dust(t, 480) * 0.26)
                    * np.exp(-(((t - 0.119) / 0.087) ** 6))
                )
            elif kind == "chime":
                x = (
                    0.17
                    * (sin(987.77 * t) + 0.45 * sin(1975.5 * t) + 0.35 * sin(2969 * t))
                    * np.exp(-6 * t)
                )
                x += (
                    0.14
                    * sin(1318.51 * t)
                    * np.exp(-6 * np.maximum(t - 0.142, 0))
                    * (t > 0.142)
                )
            else:
                f, k = (790, -1380) if kind == "in" else (476, 1850)
                x = (
                    0.13
                    * (sin(t * f + k * t * t) + 0.19 * sin(t * 2 * f + 2 * k * t * t))
                    * np.exp(-21 * t)
                    * (1 - np.exp(-600 * t))
                )
        elif kind in ("beep", "end", "horn", "ring", "scrape", "siren"):
            if kind == "ring":
                t = axis(1.45)
                x = np.zeros_like(t)
                for j, lag in enumerate([0, 0.082, 0.163, 0.35, 0.403, 0.684]):
                    u = np.maximum(0, t - lag)
                    x += (
                        (t >= lag)
                        * (
                            0.06 * sin(u * 2150 * jitter)
                            + 0.026 * sin(u * 4231)
                            + 0.03 * dust(u, 8000) * np.exp(-u * 44)
                        )
                        * np.exp(-u * 9)
                        * (0.93**j)
                    )
            elif kind == "scrape":
                t = axis(1.6)
                x = (
                    (0.093 * dust(t, 510) + 0.08 * dust(t, 302) + 0.012 * dust(t, 6000))
                    * (0.6 + 0.38 * sin(6 * t))
                    * (np.sin(t * math.pi / 1.6) ** 2)
                )
            elif kind == "siren":
                t = axis(11)
                x = (
                    0.02
                    * (
                        sin(775 * t + 62 * sin(0.46 * t))
                        + 0.35 * sin(1550 * t + 124 * sin(0.46 * t))
                    )
                    * np.sin(t * np.pi / 11) ** 2
                )
            elif kind == "horn":
                t = axis(0.51)
                x = (
                    0.05
                    * (sin(391 * t) + 0.79 * sin(494 * t) + 0.5 * sin(782 * t))
                    * np.exp(-(((t - 0.13) / 0.105) ** 6))
                )
            else:
                t = axis(0.26)
                hz = 1300 if kind == "beep" else 900
                x = 0.087 * sin(hz * t) * np.exp(-(((t - 0.086) / 0.068) ** 8))
        elif kind == "motor":
            t = axis(0.68)
            x = (
                0.080
                * (
                    sin(379 * t - 100 * t * t)
                    + 0.65 * sin(761 * t - 198 * t * t)
                    + 0.71 * dust(t, 2600)
                )
                * np.exp(-(((t - 0.30) / 0.235) ** 8))
            )
            x += 0.25 * dust(t, 2480) * np.exp(-(((t - 0.56) / 0.014) ** 2))
        elif kind == "hinge":
            t = axis(1.16)
            x = (
                0.031 * sin(481 * t + 27 * t * t + sin(9 * t) * 0.34)
                + 0.025 * sin(224 * t + 8 * t * t)
                + 0.086 * dust(t, 490)
            ) * (np.sin(np.pi * t / 1.16) ** 2)
        else:
            t = axis(0.34)
            x = (
                0.023
                * (dust(t, 610) + 0.34 * dust(t, 4600))
                * np.exp(-(((t - 0.16) / 0.078) ** 2))
            )
        put(dry, at, x * amp, pan)
        if kind in ["hit", "step", "motor", "latch"]:
            for lag in [
                0.019,
                0.032,
                0.059,
                0.084,
                0.121,
                0.16,
                0.196,
                0.252,
                0.33,
                0.42,
            ]:
                put(
                    dry,
                    at + lag,
                    x * amp * rng.uniform(0.095, 0.20) * np.exp(-lag * 7),
                    rng.uniform(-0.69, 0.69),
                )

    for row in T["effects"]:
        foley(*row)
    for t, _, _, _, c in keys:
        foley(t, "key" if c else "tap", 0.55 if c else 0.31)
    for t, side, msg in T["messages"]:
        if t > 0:
            foley(t, "send" if side == "R" else "in", 0.59 if t < 400 else 0.42)
    for t, _, _ in T["scenes"][1:]:
        foley(t, "swipe")
    for row in T["banner"]:
        foley(row[0], "buzz", 0.78)
    mix = np.tanh(1.53 * (dry + amb))
    mix *= 0.83 / np.max(abs(mix))
    with wave.open(str(A / "mix.wav"), "wb") as out:
        out.setparams((2, 2, sr, 0, "NONE", "uncompressed"))
        out.writeframes(np.asarray(mix * 32767, dtype="<i2").tobytes())
    print(
        "duration",
        D,
        "audio",
        mix.shape,
        "peak",
        20 * np.log10(np.max(abs(mix))),
        "average",
        20 * np.log10(np.mean(mix**2) ** 0.5),
    )


if __name__ == "__main__":
    sound()
