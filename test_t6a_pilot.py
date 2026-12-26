import tempfile
import unittest
from pathlib import Path

from t6a_pilot import DATA, read_field, run, tick_centres, trace


class TestPilot(unittest.TestCase):
    def test_calibration(self):
        image, strip, scale = read_field(DATA / "Figure8_e.tif")
        self.assertEqual(image.shape, (768, 768))
        self.assertEqual(strip.shape, (90, 768))
        self.assertAlmostEqual(scale, .13517)
        self.assertEqual(tick_centres(strip), [384.5, 532.5])
        with self.assertRaises(ValueError):
            tick_centres(strip * 0)
        with self.assertRaises(ValueError):
            trace(image[:100])

    def test_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "trial"
            result = run(out)
            self.assertEqual(len(result["calibration"]), 5)
            offsets = result["peak_positions_by_offset_px"]
            self.assertEqual(offsets["0"], [40, 53, 66, 79, 92, 105, 117])
            self.assertNotEqual(offsets["4"], offsets["0"])
            self.assertAlmostEqual(result["mean_projected_spacing_um"], 77*20/148/6)
            self.assertTrue((out / "profile.png").is_file())
