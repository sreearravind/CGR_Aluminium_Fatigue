"""Manual, projected SEM measurements for low-cycle fatigue specimens."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
from PIL import Image


def measure(points, bar_um, intervals, size):
    """Return projected lengths for a ruler and a straight measurement line."""
    if not math.isfinite(bar_um) or bar_um <= 0:
        raise ValueError("Scale length must be positive and finite")
    if type(intervals) is not int or intervals < 1:
        raise ValueError("Count gaps between ridges as a positive integer")
    if len(points) != 4:
        raise ValueError("Four endpoints required")
    width, height = size
    for x, y in points:
        if not (0 <= x <= width - 1 and 0 <= y <= height - 1):
            raise ValueError("Endpoint outside the image")
    bar = math.dist(*points[:2])
    span = math.dist(*points[2:])
    if min(bar, span) == 0:
        raise ValueError("Endpoints must be distinct on each line")
    scale = bar_um / bar
    length = span * scale
    if not all(math.isfinite(v) and v > 0 for v in (scale, length, length / intervals)):
        raise ValueError("Unrepresentable measurement")
    return dict(scale_um_per_px=scale, span_um=length,
                mean_projected_spacing_um=length / intervals)


def analyse(args, points=None):
    with Image.open(args.image) as image:
        if getattr(image, "n_frames", 1) != 1:
            raise ValueError("Export a single frame before measuring")
        size = image.size
        fig, ax = plt.subplots(figsize=(12, 8))
        ax.imshow(image, cmap="gray", interpolation="nearest")
    try:
        if points is None:
            ax.set_title("Click scale bar ends, then first and last ridges. Right-click undoes. Enter cancels early.")
            points = fig.ginput(4, timeout=0)
        result = measure(points, args.bar_um, args.intervals, size)
        for pair, colour in [(points[:2], "cyan"), (points[2:], "orange")]:
            ax.plot(*zip(*pair), "o-", color=colour, lw=1, ms=4)
        ax.set_title(f"Scale {args.bar_um:g} µm (cyan) | {args.intervals} gaps (orange) | "
                     f"Mean projected spacing {result['mean_projected_spacing_um']:.5g} µm")
        record = dict(specimen=args.specimen, condition=args.condition, roi=args.roi,
                      image=args.image.name, sha256=hashlib.sha256(args.image.read_bytes()).hexdigest(),
                      size_px=size, bar_um=args.bar_um, intervals=args.intervals,
                      bar_xy_px=points[:2], span_xy_px=points[2:], **result)
        args.out.mkdir(parents=True, exist_ok=False)
        fig.savefig(args.out / "overlay.png", dpi=160, bbox_inches="tight")
        (args.out / "measurement.json").write_text(
            json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        return record
    finally:
        plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("image", type=Path)
    p.add_argument("--specimen", required=True)
    p.add_argument("--condition", required=True)
    p.add_argument("--roi", required=True, help="Field or transect ID")
    p.add_argument("--bar-um", type=float, required=True)
    p.add_argument("--intervals", type=int, required=True, help="Number of gaps, not ridges")
    p.add_argument("--out", type=Path, required=True, help="New output directory")
    p.add_argument("--points", type=float, nargs=8, help="Replay x1 y1 ... x4 y4 in pixels")
    args = p.parse_args()
    points = list(zip(args.points[::2], args.points[1::2])) if args.points else None
    try:
        print(json.dumps(analyse(args, points), indent=2))
    except (ValueError, OSError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
