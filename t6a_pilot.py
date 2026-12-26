"""Reproduce the provisional T6A contrast profile on the supplied SEM field."""
import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np
from matplotlib.figure import Figure
from PIL import Image
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.signal import find_peaks

from fractography import measure

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "T6A"
ORIGIN = np.array([285., 295.])
AXIS = np.array([np.cos(np.deg2rad(47)), np.sin(np.deg2rad(47))])
NORMAL = np.array([-AXIS[1], AXIS[0]])


def read_field(path):
    with Image.open(path) as im:
        tag = im.tag_v2.get(50431, b"")
        pixels = np.asarray(im)
        if im.n_frames != 1 or pixels.ndim != 2 or pixels.dtype != np.uint16:
            raise ValueError("Expected a single 16-bit grayscale frame")
    def field(name):
        match = re.search(rb"(?m)^" + name + rb"=([^\r\n]+)", tag)
        if not match:
            raise ValueError(f"Missing TESCAN field {name!r}")
        return match.group(1)
    strip = int(field(b"ImageStripSize"))
    scale = np.array([float(field(k)) for k in (b"PixelSizeX", b"PixelSizeY")]) * 1e6
    if not 0 < strip < len(pixels) or not np.all(np.isfinite(scale) & (scale > 0)):
        raise ValueError("Invalid strip height or pixel size")
    if not np.isclose(*scale):
        raise ValueError("Pilot requires square pixels")
    return pixels[:-strip], pixels[-strip:], float(scale[0])


def tick_centres(strip):
    # Known VEGA3 footer layout. Row 2 intersects only the two tall end ticks.
    indices = np.flatnonzero(strip[2, 380:600] > 50000) + 380
    groups = np.split(indices, np.where(np.diff(indices) > 1)[0] + 1)
    if len(groups) != 2:
        raise ValueError("Check scale bar manually")
    return [float(g.mean()) for g in groups]


def trace(image, offset=0):
    xy = (ORIGIN + np.arange(130)[:, None] * AXIS
          + (offset + np.arange(-2, 3))[:, None, None] * NORMAL)
    if np.any(xy < 0) or np.any(xy > np.array(image.shape[::-1]) - 1):
        raise ValueError("Transect outside image")
    values = map_coordinates(image, [xy[..., 1], xy[..., 0]], output=float, order=1)
    signal = values.mean(axis=0) / 256
    response = gaussian_filter1d(signal, 1) - gaussian_filter1d(signal, 6)
    peaks = find_peaks(response, prominence=20, distance=5)[0]
    return response, peaks[(peaks >= 38) & (peaks <= 120)]


def run(out):
    records = {}
    for line in (DATA / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        path = ROOT / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected input bytes for {name}")
        image, strip, size = read_field(path)
        ticks = tick_centres(strip)
        bar = dict(a=1000, b=100, c=100, d=200, e=20)[path.stem[-1]]
        records[name] = dict(metadata_um_per_px=size, bar_um=bar, ticks_px=ticks,
                             bar_um_per_px=bar / (ticks[1] - ticks[0]))
    image, strip, size = read_field(DATA / "Figure8_e.tif")
    ticks = tick_centres(strip)
    signal, peaks = trace(image)
    if len(peaks) < 2:
        raise ValueError("Too few peaks for a spacing")
    centres = ORIGIN + peaks[:, None] * AXIS
    points = [(x, len(image) + 2) for x in ticks] + centres[[0, -1]].tolist()
    result = measure(points, 20, len(peaks) - 1, (image.shape[1], len(image) + len(strip)))
    result.update(status="exploratory contrast peaks, no verified ImageJ reference",
                  calibration=records, xy_px=centres.tolist(), intervals=int(len(peaks)-1),
                  peak_positions_by_offset_px={str(i): trace(image, i)[1].tolist()
                                               for i in range(-4, 5)})
    fig = Figure(figsize=(10, 5), layout="constrained")
    ax, curve = fig.subplots(1, 2)
    ax.imshow(image, cmap="gray", interpolation="nearest")
    ax.set(xlim=(270, 406), ylim=(418, 274), title="Figure 8e | Candidate peaks",
           xlabel="x (px)", ylabel="y (px)")
    ax.scatter(*centres.T, facecolors="none", edgecolors="orange", s=70)
    curve.plot(signal, color="teal")
    curve.scatter(peaks, signal[peaks], color="orange", zorder=3)
    curve.axvspan(38, 120, alpha=.08, color="teal")
    curve.set(xlabel="Distance along profile (px)", ylabel="Filtered contrast (a.u.)",
              title="Selected window | Exploratory only")
    out.mkdir(parents=True, exist_ok=False)
    fig.savefig(out / "profile.png", dpi=160)
    (out / "review.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New results folder")
    print(json.dumps(run(parser.parse_args().output), indent=2))
