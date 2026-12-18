"""System fonts and wallpaper texture helpers for the phone UI."""

from pathlib import Path
from PIL import Image
import numpy as np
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
