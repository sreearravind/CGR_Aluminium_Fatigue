# LCF-FractoPy | Aluminium fatigue fractography

Review projected ridge spacing on grayscale SEM micrographs. The app proposes contrast peaks for expert review. It cannot establish striation identity, cycle count or da/dN.

## Start the interactive app

Use Python 3.12 (tested) in a virtual environment. Run from the repository root on the feature/lcf-fractography branch.

~~~sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
~~~

Open the local URL printed by Streamlit. For Streamlit Community Cloud, select this repository, branch `feature/lcf-fractography` and entry file `app.py`. Keep the line_picker folder alongside app.py. A hosted instance receives uploaded files on its server. Use a local instance for confidential data. The app does not commit uploads to GitHub.

1. Start with example E. The saved geometry reproduces seven exploratory peaks and six gaps averaging 1.734 µm. Use the sidebar to select any of the five T6A fields or upload a single grayscale 8- or 16-bit TIFF (16–4096 px per side, top-left orientation, square pixels).
2. Check calibration. The examples offer a footer scale bar and metadata. Compatible 16-bit TESCAN images use tag 50431 and omit the instrument strip from analysis. For plain TIFFs enter the physical bar length in µm and its pixel length. Keep the sampling strip away from labels and footers.
3. Drag across the field to define a strip. The gold dot marks the start. For precise placement use the coordinate controls, with x rightward, y downward and positive angles clockwise. Review the zoom and choose a window along the line. Set the strip half-width, prominence and minimum peak separation before making manual edits.
4. Add or remove integer peak indices in the text field and press Enter. Use Restore detected peaks to discard corrections. Expand the distribution to see individual projected gaps. The sample SD reflects variation along one trace, not calibration uncertainty or specimen variability.
5. Download the annotated PNG and profile CSV before changing the line or settings. The CSV includes all samples, automatic and selected flags, gap lengths, source SHA-256, calibration and geometry. Keep the source TIFF with each export.

The [pilot protocol](data/T6A/README.md) explains the filtering and why adjacent traces matter. Detection defaults are exploratory, especially outside field E. The historical ImageJ transect remains unknown.

## Manual command-line measurement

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
