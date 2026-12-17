"""Fixed corridor optics. t uses the recording clock relative to the lock screen."""

from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps
import numpy as np
from math import sin, cos, exp, pi, hypot, sqrt
import hall

D = 1720


def ramp(t, a, b):
    s = max(0, min(1, (t - a) / (b - a)))
    return s * s * (3 - 2 * s)


@lru_cache(12)
def background(cam, n):
    y, x = np.mgrid[:n, :n].astype("f") / n - 0.5
    r = x * x + y * y
    k = (1 + 0.64 * r) * 1.67
    dx = x * k
    dy = y * k + 0.205
    dz = 1 - y * k * 0.205
    far = D / dz
    t = np.minimum(far, np.where(dy > 0, 977, -823) / np.where(dy == 0, 1e-7, dy))
    X = 1115 + t * dx
    Y = 823 + t * dy
    Z = D - t * dz
    wall = hall.tex({"603": "604", "601": "602", "602": "601"}[cam])
    floor = hall.tex("floor")

    def mirror(x, n):
        return np.minimum(x % (2 * n - 2), 2 * n - 2 - x % (2 * n - 2)).astype(int)

    rgb = wall[Y.clip(0, 1799).astype(int), X.clip(0, 2199).astype(int)].astype("f")
    ext = (X < 0) | (X >= 2200)
    rgb[ext] = wall[
        Y[ext].clip(0, 1799).astype(int),
        np.where(X[ext] < 0, 505, 1784) + mirror(X[ext], 70),
    ]
    ground = t != far
    rgb[ground] = floor[Z[ground].clip(0, 1839).astype(int), mirror(X[ground], 2200)]
    rgb[(dy < 0) & ground] *= 0.83
    rgb *= np.clip(
        1.02 - 1.52 * r - 0.0004 * np.maximum(abs(X - 1115) - 820, 0), 0.1, 1
    )[:, :, None]
    rgb += [2, 4, 7]
    return Image.fromarray(hall.u8(rgb)).filter(ImageFilter.GaussianBlur(n / 1080))


def project(x, y, z, n):
    # x positive to screen right, y measured down from camera, z forward
    f = z + 0.205 * y
    a = x * 1.042025 / f
    b = (y - 0.205 * z) / f
    k = 1.67
    for _ in range(6):
        k = (k + 1.67 * (1 + 0.64 * (a * a + b * b) / (k * k))) * 0.5
    return (n * (0.5 + a / k), n * (0.5 + b / k))


def blocking(t):
    # Positive x travels south along the landing. The camera faces west.
    walk = ramp(t, 0, 4.7)
    return -1580 + 1420 * walk, 760 - 220 * walk, 0.5 * (1 - ramp(t, 3, 4.8)), walk * 4


@lru_cache(4)
def grain(n, index):
    a = np.random.default_rng(index).normal(13, 4.35, (n, n)).astype("uint8")
    return Image.fromarray(a).convert("RGB")


import ctypes, subprocess, tempfile
from pathlib import Path


@lru_cache(1)
def engine():
    with tempfile.TemporaryDirectory() as tmp:
        import sys

        mac = sys.platform == "darwin"
        lib = Path(tmp) / ("coat.dylib" if mac else "coat.so")
        subprocess.run(
            [
                "clang++",
                "-std=c++17",
                "-O3",
                *(["-dynamiclib"] if mac else ["-shared", "-fPIC"]),
                str(Path(__file__).with_name("coat.cpp")),
                "-o",
                str(lib),
            ],
            check=True,
        )
        fn = ctypes.CDLL(str(lib)).paint
        fn.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_double, ctypes.c_int] + [
            ctypes.c_double
        ] * 4
        fn.restype = None
        return fn


def view(t, n=540):
    buf = np.array(background("602", n))
    x, z, yaw, steps = blocking(t)
    engine()(buf.ctypes.data, n, t, 602, -x, D - z, yaw - 1, steps)
    m = Image.fromarray(buf)
    return ImageChops.add(m, grain(n, int(t * 12) % 4), offset=-12)
