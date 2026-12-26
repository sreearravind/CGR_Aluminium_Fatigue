# Aluminium low-cycle fatigue fractography

Python research prototype for measuring **mean projected spacing** across a manually identified group of candidate fatigue striations on a single SEM image. It does not identify striations automatically, infer cycles or calculate da/dN.

## Run locally

Use Python 3.10+ with a desktop Matplotlib backend. Install dependencies in a virtual environment. Keep unpublished images in the ignored local_data directory.

~~~sh
python -m pip install -r requirements.txt
python -m unittest -v
python fractography.py local_data/field.tif --specimen demo01 --condition T6A --roi F01-L01 --bar-um 10 --intervals 5 --out measurements/demo01-F01-L01
~~~

Replace all example values. Use the physical **scale bar length in µm** and count gaps between ridge centres. Six consecutive ridges span five gaps. Use a new output directory per transect.

1. Select a clear field with locally parallel ridges and a trustworthy scale bar. Use square pixels and an undistorted image. Avoid obscured or ambiguous gaps.
2. Click the two ends of the scale bar, then the centres of the first and last ridges along a straight line perpendicular to them. The fourth click completes selection.
3. Review the cyan calibration line and orange transect in overlay.png. Reject misplaced lines. Save the original image together with measurement.json, which records its SHA-256 digest, pixel coordinates, scale and result.
4. Replay by appending `--points x1 y1 x2 y2 x3 y3 x4 y4` with numeric coordinates in the same order and changing the output directory. Pixel centre (0, 0) is at top left. Use a noninteractive backend for headless runs.

Mean projected spacing (µm) = transect length (px) × bar length (µm) / [bar length (px) × number of gaps].

A 100 px bar representing 10 µm and a 50 px transect over five gaps yield 1 µm. This is a synthetic check. Surface tilt and local topography remain uncorrected. The result cannot resolve individual gap variability.

## Research direction

See the [source review, standards and proposed Al 6063 pilot](docs/research.md). Next steps include reviewed fracture-zone maps, defect contours and links to cyclic test histories. No experimental validation or standards compliance is claimed.

## Original crack-growth work

The [Fortran Paris-law calculator](paris_law.f90), [practice notebook](Fortran_practice.ipynb) and [theory notes](docs/theory_notes.md) are preserved as a separate learning exercise. The calculator evaluates da/dN = C(ΔK)^m from supplied parameters. It does not derive those parameters from micrographs.

## T6A experimental example

[Five TESCAN TIFFs and the measurement protocol](data/T6A/README.md) support a reproducible contrast-profile example. With dependencies installed, run:

~~~sh
python t6a_pilot.py measurements/T6A-01
~~~

Open profile.png and review.json in that new directory to inspect calibration, candidate peaks and sensitivity to line placement. The historical ImageJ transect is unknown. The example has no independently verified striation labels.
