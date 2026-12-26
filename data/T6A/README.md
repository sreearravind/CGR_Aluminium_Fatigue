# Al 6063 T6A | Fatigue SEM pilot

The five TESCAN VEGA3 TIFFs are supplied by Dr. Sreearravind M for this research example. Copyright remains with the rights holder. No separate open-data licence is granted here. The files have shorter names for use in scripts. Their bytes are unchanged. Verify from the repository root with `sha256sum -c data/T6A/SHA256SUMS`.

| File | Thesis panel | Nominal magnification | Bar | Field |
|---|---|---:|---:|---|
| [Figure8_a.tif](Figure8_a.tif) | 5.13(a) | 50× | 1 mm | Overview |
| [Figure8_b.tif](Figure8_b.tif) | 5.13(d) | 500× | 100 µm | Beach mark annotation |
| [Figure8_c.tif](Figure8_c.tif) | 5.13(b) | 500× | 100 µm | Planar region |
| [Figure8_d.tif](Figure8_d.tif) | 5.13(e) | 250× | 200 µm | Granular region |
| [Figure8_e.tif](Figure8_e.tif) | 5.13(c) | 2,000× | 20 µm | Candidate striations |

These are five fields from one condition. Panel descriptions are research annotations. The 50× view clips parts of the perimeter, limiting whole-face area estimates.

## Repeat the profile

From the repository root install requirements and run `python t6a_pilot.py measurements/T6A-01`. Use a fresh output directory each time. The script reads the physical pixel sizes in metres from private TIFF tag 50431, removes the 90-row footer from each analysis field, and checks the known bar lengths against detected end ticks. The footer layout and bar labels are specific to these files.

The profile starts at (285, 295) in original pixel coordinates, with y increasing down. It follows 47° clockwise from the positive x axis for 130 samples at one-pixel steps. Average five parallel bilinearly sampled traces, scale by 1/256, then subtract Gaussian smoothing at 6 px from smoothing at 1 px. Retain maxima with prominence at least 20 and separation at least 5 px within the selected 38–120 px window. These choices reproduce a visually selected example.

Inspect profile.png and review.json. The central trace gives seven peaks across 77 px. With 20 µm per 148 px, the six gaps average 1.734 µm in projection. Moving the strip by +4 px leaves five peaks. Offsets overlap and cannot be treated as independent specimens.

## Interpretation and validation

The historical ImageJ transect and count are unknown. This is a software regression example only. Repeat the span in ImageJ from (312.28, 324.25) to (364.79, 380.57) after setting the scale. Separately have analysts select features without seeing the detected peaks. Review local direction, competing finer features and missed ridges before interpreting a spacing. Do not convert these peaks to cycles or da/dN.
