import csv
import unittest
from io import BytesIO, StringIO

import numpy as np
from PIL import Image
from sem_profile import load_field, sample, parse_peaks, csv_bytes
from t6a_pilot import DATA, trace


class ProfileReview(unittest.TestCase):
    def test_demo_matches_reference(self):
        image, footer, scale = load_field((DATA / "Figure8_e.tif").read_bytes())
        self.assertEqual(footer.shape[0], 90)
        xy, signal, p = sample(image, (285,295), 47, 130, 2, 20, 5)
        original, expected = trace(image)
        np.testing.assert_allclose(signal, original)
        p = p[(p >= 38) & (p <= 120)]
        np.testing.assert_array_equal(p, expected)
        edits = parse_peaks("117,40,52", 38, 120)
        raw = csv_bytes(xy, signal, p, edits, dict(um_per_px=scale))
        rows = list(csv.DictReader(StringIO(raw.decode())))
        self.assertEqual(rows[53]["selected"], "0")
        self.assertEqual(rows[52]["candidate"], "0")
        self.assertAlmostEqual(float(rows[52]["gap_from_previous_selected_um"]), 12*scale)

    def test_manual_scale_and_bounds(self):
        buf = BytesIO()
        Image.new("L", (35, 30)).save(buf, format="TIFF")
        image, footer, scale = load_field(buf.getvalue())
        self.assertIsNone(scale)
        self.assertIsNone(footer)
        self.assertFalse(sample(image,(5,5),90,20,1,20,5)[2].size)
        with self.assertRaises(ValueError):
            sample(image,(5,5),90,30,1,20,5)
        for text in ("4,4","3,9","3,5.5"):
            with self.assertRaises(ValueError):
                parse_peaks(text, 0, 8)

    def test_streamlit(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file("app.py", default_timeout=20).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[1].value, "1.734 µm")
        app.text_input[0].set_value("40, 53").run()
        self.assertEqual(app.metric[0].value, "1")
        next(b for b in app.button if b.label.startswith("Restore")).click().run()
        self.assertEqual(app.metric[0].value, "6")
