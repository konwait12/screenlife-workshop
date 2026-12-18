"""Self-contained asset-loader tests. Color swatches are test fixtures only."""

import sys
import unittest
import tempfile
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "009-edit"))
from stills import StillTrack, read_photo


class TestStills(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(read_photo.cache_clear)
        self.directory = Path(tmp.name)
        self.rows = [
            dict(file="a.png", frame=0, beat="A"),
            dict(file="b.png", frame=17, beat="B"),
        ]

    def track(self):
        return StillTrack(self.rows, self.directory, 40)

    def swatch(self, name, colour, shape=(720, 720)):
        Image.new("RGB", shape, colour).save(self.directory / name)

    def test_exact_cut(self):
        self.swatch("a.png", "red")
        self.swatch("b.png", "blue")
        track = self.track()
        track.require_all()
        self.assertEqual(track.image(0).size, (1080, 1080))
        self.assertEqual(track.image(16).getpixel((80, 80)), (255, 0, 0))
        self.assertEqual(track.image(17).getpixel((80, 80)), (0, 0, 255))
        self.assertEqual(track.image(39).getpixel((80, 80)), (0, 0, 255))

    def test_missing(self):
        track = self.track()
        self.assertEqual(track.missing, ["a.png", "b.png"])
        with self.assertRaisesRegex(ValueError, "Missing photographs"):
            track.require_all()

    def test_duplicate(self):
        for name in ["a.png", "b.png"]:
            self.swatch(name, "blue")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.track()

    def test_dimensions(self):
        self.swatch("b.png", "red", (720, 1080))
        with self.assertRaisesRegex(ValueError, "square"):
            self.track()

    def test_bad_timing(self):
        for start, end in [(1, 17), (0, 40), (0, 0), (0, 5.5)]:
            self.rows[0]["frame"] = start
            self.rows[1]["frame"] = end
            with self.assertRaises(ValueError):
                self.track()

    def test_path(self):
        self.rows[0]["file"] = "../a.png"
        with self.assertRaisesRegex(ValueError, "local photograph"):
            self.track()
