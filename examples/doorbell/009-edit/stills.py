"""Hold each photograph until the next cut. Input times are scene-local frames."""

from bisect import bisect_right
from functools import lru_cache
from hashlib import sha256
from PIL import Image, ImageOps


@lru_cache(maxsize=8)
def read_photo(path):
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image)
        if image.width != image.height or image.width < 720:
            raise ValueError(f"{path.name} requires a square image of at least 720 px")
        if "A" in image.getbands() or "transparency" in image.info:
            if image.convert("RGBA").getchannel("A").getextrema()[0] != 255:
                raise ValueError(f"{path.name} contains transparent pixels")
        return image.convert("RGB").resize((1080, 1080), Image.Resampling.LANCZOS)


class StillTrack:
    def __init__(self, track, directory, duration):
        self.rows = track
        self.frames = [row["frame"] for row in track]
        if (
            len(track) < 2
            or any(type(i) is not int for i in self.frames)
            or self.frames[0] != 0
            or self.frames != sorted(set(self.frames))
            or self.frames[-1] >= duration
        ):
            raise ValueError(
                "Provide two or more ascending camera frames starting at 0 inside the scene"
            )
        self.paths = []
        self.missing = []
        fingerprints = set()
        for row in track:
            name = row["file"]
            path = (directory / name).resolve()
            if path.parent != directory.resolve() or path.suffix.lower() not in {
                ".png",
                ".jpg",
                ".jpeg",
                ".webp",
            }:
                raise ValueError("Expected a local photograph filename")
            self.paths.append(path)
            if not path.is_file():
                self.missing.append(name)
                continue
            digest = sha256(read_photo(path).tobytes()).digest()
            if digest in fingerprints:
                raise ValueError(
                    f"Duplicate photo at {name}. Hold the previous photo longer instead."
                )
            fingerprints.add(digest)

    def index(self, frame):
        if frame < 0:
            raise ValueError("Camera does not start before frame 0")
        return bisect_right(self.frames, frame) - 1

    def image(self, frame):
        idx = self.index(frame)
        if self.rows[idx]["file"] not in self.missing:
            return read_photo(self.paths[idx])
        return missing_card(idx, self.rows[idx]["file"], self.rows[idx]["beat"])

    def require_all(self):
        if self.missing:
            raise ValueError(
                "Missing photographs in 007-assets/peephole/: "
                + ", ".join(self.missing)
            )


@lru_cache(maxsize=16)
def missing_card(idx, name, beat):
    from ui import base, Draw, white

    canvas = base("#20262d", 360, 360)
    d = Draw(canvas)
    d.txt(180, 126, "排练画面 · 缺少照片", 18, "#ffcb83", b=True)
    d.txt(180, 172, f"{idx + 1:02d}   {beat}", 15, white, b=True)
    d.txt(180, 210, name, 13, "#c7cfd5")
    return canvas
