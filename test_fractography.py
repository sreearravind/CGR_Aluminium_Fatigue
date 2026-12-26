import argparse
import json
import tempfile
import unittest
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from PIL import Image, ImageDraw
from fractography import measure, analyse


class Measurements(unittest.TestCase):
    points = [(10, 90), (110, 90), (20, 40), (70, 40)]

    def test_diagonal(self):
        result = measure([(0, 0), (3, 4), (0, 0), (0, 10)], 2, 4, (11, 11))
        self.assertEqual(result["mean_projected_spacing_um"], 1)

    def test_reject_invalid(self):
        for scale, count in [(0, 2), (float("nan"), 2), (1, 0), (1, 2.1)]:
            with self.assertRaises(ValueError):
                measure(self.points, scale, count, (120, 100))
        for index, point in [(0, (110, 90)), (3, (20, 40)), (1, (120, 90))]:
            points = self.points.copy()
            points[index] = point
            with self.assertRaises(ValueError):
                measure(points, 10, 5, (120, 100))

    def test_synthetic_export(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            im = Image.new("L", (120, 100))
            draw = ImageDraw.Draw(im)
            draw.line(self.points[:2], fill=255)
            for x in range(20, 71, 10):
                draw.line([(x, 20), (x, 60)], fill=255)
            im.save(root / "demo.tif")
            args = argparse.Namespace(image=root / "demo.tif", specimen="demo",
                                      condition="synthetic", roi="1", bar_um=10,
                                      intervals=5, out=root / "result")
            analyse(args, self.points)
            data = json.loads((args.out / "measurement.json").read_text())
            self.assertEqual(data["mean_projected_spacing_um"], 1)
            with Image.open(args.out / "overlay.png") as overlay:
                overlay.verify()
            with self.assertRaises(FileExistsError):
                analyse(args, self.points)
