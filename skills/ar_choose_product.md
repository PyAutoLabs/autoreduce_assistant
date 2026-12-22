---
name: ar_choose_product
description: Decide whether to model the drizzled mosaic or the individual exposures for a given instrument and filter, from the maturity record, pixels per PSF FWHM and star residuals. Use for "should I drizzle?", "mosaic or exposures?", a checkerboard in a lens core, or a plan to change the drizzle scale. Not for running the reduction.
---

# Mosaic or exposures?

A reduction can combine the exposures into one image, the **mosaic**, or keep them separate. The mosaic is
deeper and simpler to model. The exposures are untouched by resampling. How well the detector samples the PSF
decides which matters more.

## First, check the maturity record

```python
import autoreduce

for row in autoreduce.maturity(instrument="hst_wfc3_ir"):
    print(row.filter, row.product, "| stars:", row.bar1_stars.label, "| lensing:", row.bar2_lensing.label)
    print("   ", row.bar1_stars.note)
    print("   ", row.bar2_lensing.note)
```

If the record has verdicts for both products of the user's filter, that is most of the answer:

- **One passed on stars and the other failed:** model the one that passed.
- **A failed row:** don't recommend it for modelling, whatever settings the user has in mind.
- **Neither passed** (in research, failed or unresearched): recommend neither. Give the status and the note, then
  use the test below if the user wants to go ahead at their own risk.

Always give both bars. A product can pass on stars while lens models on it are still being tested.

## What was measured for two filters

This is evidence, not status. The live record decides what you recommend.

- **WFC3/IR F160W.** The PSF is about 1.1 detector pixels wide. Bright stars typically fit to 0.7% of their peak
  on the exposures, and are missed by 2.5% to 3.7% on the mosaic. Even when the exposures are modelled, use the
  mosaic to look at the target, choose a mask and mark positions
  (`autoreduce_workspace:scripts/hst_wfc3_ir/start_here.py`). The record's note may give a different range for
  the mosaic, because it comes from other settings. Quote either one with its source.
- **ACS F814W.** The PSF is about 1.5 pixels wide. The exposures fit stars better, but ACS pixels are skewed on
  the sky and PyAutoLens can't describe that yet. Positions near the lens would be wrong by up to about 0.12"
  (`autoreduce_workspace:scripts/hst_acs/start_here.py`). That page calls the mosaic the better of the
  two for now. Unless the mosaic has passed in the record, that is not a recommendation: say it is unproven,
  and that using it is at the user's own risk.

These don't carry over to other filters.

## For any other filter, measure it

Reduce one field with `validate_exposures=True`. For Hubble and JWST that tests stars on both products. Then:

```python
import json
from pathlib import Path

folder = Path("/absolute/path/to/output/my_target")
validation = json.loads((folder / "reduction.json").read_text())["validation"]

print("Detector pixels per FWHM:", validation["pixels_per_fwhm"]["native"].get("pixels_per_fwhm"))
common = validation["aliasing"].get("summary", {}).get("common", {})
if common.get("n_common"):
    print("Stars:", common["n_common"])
    print("Mosaic residual / exposure residual:", common["core_rms_ratio_drizzle_over_exposures"])
else:
    print("No star was tested on both products.")
```

- **Two or more pixels per FWHM** is well sampled, and the mosaic should be safe. Check the stars anyway.
- **Under about 1.5**, expect the mosaic to damage sharp features. The library's notes say no output scale
  fixes that (`PyAutoReduce:autoreduce/validation/star_tests.py`). Treat 1.5 as a rough guide: it goes with
  older width measurements that read higher than today's.
- **In between, or when stars disagree,** trust the stars over the pixel count.
- **Faint targets are different.** The mosaic has less noise. For faint F814W stars it fits better than single
  exposures (`autoreduce_workspace:scripts/hst_acs/start_here.py`).

One field with a few stars is a hint. The record needs more than that.

## Changing the drizzle scale is not a fix

Users often ask for a finer or coarser grid. For F160W, 0.10" and 0.13" pixels and wider drops were all tried.
The best still missed stars by 2.5% (`autoreduce_workspace:scripts/hst_wfc3_ir/start_here.py`). Going closer
to the detector's own scale helps a little and doesn't remove the problem. Neither does a PSF from field
stars. [Undersampling and drizzling](../wiki/core/concepts/undersampling_and_drizzling.md) explains why.

## If you model the exposures

- Fit them together, with one lens model and a small offset for each exposure.
- Hold either the lens centre or the first exposure's offset fixed. Otherwise the two trade off
  (`autoreduce_workspace:scripts/hst_wfc3_ir/start_here.py`).
- Load each with its own pixel scale per axis. See
  [outputs and frames](../wiki/core/concepts/outputs_and_frames.md).

## Comparing fits to two reductions

This is a lesson from our own science projects. **Don't compare Bayesian evidence or likelihoods between
different reductions.** The data and noise differ, so the numbers aren't on the same scale. Compare the
residual patterns and the mass parameters. Within one reduction, repeat the reference fit with a new random
seed first, so you know how much the evidence moves by chance.

## What to check

- Your answer names the instrument, filter and product, and gives both bars.
- Every number has a source.
- You said what isn't known, above all for lens models.

Next: [`ar_reduce_target`](./ar_reduce_target.md), or the skill for that filter in the [index](./README.md).
