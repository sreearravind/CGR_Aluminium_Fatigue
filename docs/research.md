# Quantitative fractography research notes

## Reusable ideas

These are references for design. No external source code, model weights or micrographs are bundled. Check licensing separately for each artefact before reuse.

| Source | Idea to evaluate | Boundary |
| --- | --- | --- |
| [SEM-killer-defect-detection](https://github.com/LiziSchli/SEM-killer-defect-detection) | Analyst outlines a candidate origin defect, then reviews an edge-refined contour | A contour alone cannot establish initiation. Reuse permission unverified. |
| [SEMDimpleExtractor](https://github.com/RESSLab-Team/SEMDimpleExtractor) (MIT) | Compare calibrated dimple diameters against hand traces | Contrast and shadow can split or merge features. Start in reviewed ductile regions. |
| [Quantitative fractography with U-Net](https://github.com/SteliosTsop/QF-image-segmentation-keras) (GPL-3.0 license file) | Learn from the mask workflow | Brittle fracture labels do not map directly to LCF zones. |
| [CrackPy](https://github.com/dlr-wf/crackpy) (MIT) | Separate DIC crack-tip tracking from postmortem analysis | Requires displacement-field data for that workflow. |
| [AM-SEM-images](https://github.com/RoiLang/AM-SEM-images) | Candidate fatigue surface examples | Verify access rights, calibration and loading history before use. AM material is outside the first Al 6063 pilot. |
| [ImageJ Analyze menu](https://imagej.net/ij/docs/menus/analyze.html) | Independently set scale and measure a transect | Repeat identical endpoints for software comparison, then independently select endpoints to study operator effects. |

[Al 5005 study](https://arxiv.org/abs/2305.07460) reports no correlation between average spacing and growth rate in its experiments. This motivates a separate validation experiment for Al 6063. Do not assume one visible ridge per cycle.

## Standards to consult

Public scopes guide the design. Record the edition used in each laboratory test. Review full applicable procedures before claiming conformity.

- [ASTM E606/E606M](https://store.astm.org/e0606_e0606m-19e01.html) guides strain-controlled test context. Link specimen ID to strain amplitude and units, strain ratio, frequency, waveform, temperature, failure definition and cycles to failure.
- [ASTM E766](https://store.astm.org/standards/e766) covers SEM magnification calibration. Preserve instrument calibration records. Clicking a scale bar only transfers the displayed scale.
- [ASTM E647](https://store.astm.org/standards/e647) addresses fatigue crack growth rates. Consider crack size, geometry, loading history and plasticity before using stress intensity or fitting Paris parameters. Keep cycle-resolved crack measurements separate.

## Proposed Al 6063 pilot

1. Pair a whole-face overview with located high-magnification fields for each specimen. Start with T6A, CT6 and ECAP90 if comparable images exist. Preserve raw images privately. Record detector, tilt, pixel dimensions and scale provenance.
2. Mark candidate origins, propagation, final fracture and uncertain areas. Allow multiple origins. Record evidence and confidence before labelling a mechanism. Distinguish striations from slip traces, rubbing and machining marks.
3. Preselect fields at comparable positions. Record rejected fields and reasons. On locally parallel ridges use straight transects normal to the ridges. Log uncertain counts separately. For a sensitivity check, repeat with plausible alternative gap counts.
4. Compare identical transects in ImageJ, then repeat independently with two analysts. Report paired differences and repeatability by specimen. Define acceptable error from resolution and calibration before comparing treatments.
5. Keep transects nested within fields and specimens. Avoid treating multiple fields as independent specimens or splitting one specimen across ML training and testing. Link to fatigue history by specimen ID only after review.
