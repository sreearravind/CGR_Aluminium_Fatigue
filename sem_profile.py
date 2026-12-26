"""Sample a strip in original pixel coordinates, independently of the display."""
import csv
from io import BytesIO, StringIO
from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.signal import find_peaks
from matplotlib.figure import Figure
from t6a_pilot import read_field


def load_field(raw):
    with Image.open(BytesIO(raw)) as im:
        if im.format != "TIFF" or im.n_frames != 1 or not 16 <= min(im.size) or max(im.size) > 4096:
            raise ValueError("Use one grayscale TIFF frame, 16–4096 pixels per side.")
        if im.getexif().get(274, 1) != 1:
            raise ValueError("Export the image in top-left orientation first.")
        if im.mode not in ("L", "I;16", "I;16L", "I;16B"):
            raise ValueError("Use 8-bit or 16-bit grayscale data.")
        if 50431 in im.tag_v2 and im.mode == "I;16":
            return read_field(BytesIO(raw))
        return np.asarray(im), None, None


def sample(image, origin, angle, count, half, prominence, distance):
    theta = np.deg2rad(angle)
    axis = np.array([np.cos(theta), np.sin(theta)])
    xy = np.asarray(origin) + np.arange(count)[:, None] * axis
    strip = xy + np.arange(-half, half+1)[:, None, None] * [-axis[1], axis[0]]
    if not np.isfinite(strip).all() or (strip < -1e-8).any() or (
            strip > np.array(image.shape[::-1])-1+1e-8).any():
        raise ValueError("The strip crosses the field edge. Drag a shorter line inside the image or reduce its width.")
    values = map_coordinates(image, [strip[..., 1], strip[..., 0]],
                             order=1, output=float, mode="nearest").mean(0)
    values /= 256 if image.itemsize == 2 else 1
    signal = gaussian_filter1d(values, 1) - gaussian_filter1d(values, 6)
    return xy, signal, find_peaks(signal, prominence=prominence, distance=distance)[0]


def parse_peaks(text, lo, hi):
    p = sorted(int(s.strip()) for s in text.split(",")) if text.strip() else []
    if len(set(p)) != len(p) or any(i < lo or i > hi for i in p):
        raise ValueError("Use unique indices inside the review window.")
    return np.array(p, dtype=int)


def csv_bytes(xy, signal, candidates, selected, settings):
    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(["index_px", "x_px", "y_px", "contrast", "candidate",
                     "selected", "gap_from_previous_selected_um", *settings])
    previous = None
    for i, ((x, y), v) in enumerate(zip(xy, signal)):
        gap = ""
        if i in selected:
            if previous is not None:
                gap = (i-previous)*settings["um_per_px"]
            previous = i
        writer.writerow([i, x, y, v, int(i in candidates), int(i in selected), gap, *settings.values()])
    return buf.getvalue().encode()


def review_png(image, xy, signal, selected, window, scale, title):
    fig = Figure(figsize=(9, 4.4), layout="constrained")
    ax, plot = fig.subplots(1, 2)
    pad = max(10, len(xy)*.16)
    left, top = np.maximum(0, np.floor(xy.min(0)-pad)).astype(int)
    right, bottom = np.ceil(xy.max(0)+pad).astype(int)+1
    field = image[top:bottom, left:right]
    ax.imshow(field, cmap="gray", extent=(left-.5,left+field.shape[1]-.5,
                                          top+field.shape[0]-.5,top-.5))
    ax.plot(*xy.T, color="#45dfdc", lw=.9)
    ax.scatter(*xy[selected].T, s=48, facecolors="none", edgecolors="#ffb32e", lw=1.6)
    ax.set(title="Sampling line · original coordinates", xlabel="x (px)", ylabel="y (px)")
    plot.axvspan(*window, color="#e0f3f0")
    plot.plot(signal, color="#086969")
    plot.scatter(selected, signal[selected], color="#ee9424", zorder=4)
    plot.set(title="Filtered contrast", xlabel="Distance from start (px)", ylabel="Contrast (a.u.)")
    fig.suptitle(f"{title}   /   {scale:.6g} µm/px   /   Exploratory peaks", fontsize=11)
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=155)
    return buf.getvalue()
