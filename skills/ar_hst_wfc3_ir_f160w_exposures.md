---
name: ar_hst_wfc3_ir_f160w_exposures
description: Reduce Hubble WFC3/IR F160W imaging into individual exposures ready for lens modelling, check them on the field's stars, and load them with the right geometry. Use for F160W or H-band Hubble data of a lens or galaxy. Not for other filters, and not for modelling the F160W mosaic.
requires_maturity: hst_wfc3_ir F160W exposures bar1_stars
maturity_record: PyAutoReduce:autoreduce/maturity.yaml
---

# F160W: model the individual exposures

F160W pixels are large, and the PSF is only about 1.1 pixels wide. Combining exposures loses detail that can't
be recovered. So keep them separate: bright stars typically fit to 0.7% of their peak on the exposures, and
are missed by 2.5% to 3.7% on the mosaic (`autoreduce_workspace:scripts/hst_wfc3_ir/start_here.py`; the
record's note may give a different range, from other settings). The reasons are in
[undersampling and drizzling](../wiki/core/concepts/undersampling_and_drizzling.md).

## Step 1: confirm the record

```python
import autoreduce

(row,) = autoreduce.maturity(instrument="hst_wfc3_ir", filter="F160W", product="exposures")
print("Stars:", row.bar1_stars.label, "|", row.bar1_stars.note)
print("Lensing:", row.bar2_lensing.label, "|", row.bar2_lensing.note)
if row.bar1_stars.status != "passed":
    raise SystemExit("The stars bar has not passed: don't follow this skill. Use ar_choose_product.")
```

Tell the user both results. This skill rests on the stars bar only. A pass there doesn't mean lens models on
the exposures are proven.

If you can't run code in this session, read the record on GitHub instead (the link is in `AGENTS.md`), help the
user plan, and leave the reduction and its star residuals to a session that can run them.

## Ask

- *"What are the RA, Dec and proposal ID?"*
- *"Can I start a download?"* The first run can take twenty minutes, then a few minutes after that
  (`autoreduce_workspace:scripts/hst_wfc3_ir/start_here.py`).

## Reduce

Save this in `scripts/`. It needs the `hst` extra.

```python
"""
Reduce: SDSS J0252+0039 in HST WFC3/IR F160W
============================================

Package each F160W exposure for lens modelling, with its own noise map and PSF.

__Contents__

- **Target:** The lens and the two settings that differ from the defaults.
- **Reduce:** Make the exposures, and a mosaic to look at.
- **Stars:** Check the PSF on this field's own stars.
"""
from pathlib import Path

from autoreduce import TargetSpec, reduce_target

ROOT = Path(__file__).resolve().parents[1]

"""
__Target__

`frame_products=True` packages each exposure. `validate_exposures=True` tests the PSF on its stars.
Everything else is the default (`autoreduce_workspace:scripts/hst_wfc3_ir/start_here.py`). The scale
is for the mosaic only.
"""
spec = TargetSpec(
    name="j0252+0039_f160w",
    ra=43.188375,
    dec=0.666222,
    instrument="wfc3_ir",
    filter_name="F160W",
    proposal_ids=("11202",),
    final_scale=0.065,
    frame_products=True,
    validate_exposures=True,
)

"""
__Reduce__
"""
record = reduce_target(spec, cache_root=ROOT / "cache", output_root=ROOT / "output")
print("Exposures in:", ROOT / "output" / spec.name / "frames")

"""
__Stars__

If the exposures fit to about 1% of the peak, this field behaves like the ones we tested.
"""
validation = record["validation"]
print("Pixels per FWHM:", validation["pixels_per_fwhm"]["native"].get("pixels_per_fwhm"))
common = validation["aliasing"].get("summary", {}).get("common", {})
if common.get("n_common"):
    print("Stars:", common["n_common"])
    print(f"Exposures: {100 * common['exposures']['core_rms_frac']:.2f}% of peak")
    print(f"Mosaic:    {100 * common['drizzle']['core_rms_frac']:.2f}% of peak")
else:
    print("No star here is bright enough for the test.")
```

Leave these alone:

- **`psf_backend`**: the STScI library PSF is the default. A PSF from field stars misses stars on these
  exposures by more than half their peak (same source).
- **`cr_method`**: the default for WFC3/IR skips AstroDrizzle's cosmic-ray step, which clips star cores. The
  detector's own calibration has already removed cosmic rays (`PyAutoReduce:docs/design/wfc3.md`).

## Load the exposures

Two things differ from a mosaic. Keep the detector's orientation, and use a pixel scale for each axis. One
scale would stretch the lens by about 12%, which a model can mistake for shear
(`autoreduce_workspace:scripts/hst_wfc3_ir/individual.py`).

```python
import json
from pathlib import Path

import autoarray as aa

frames = Path("/absolute/path/to/output/j0252+0039_f160w/frames")
manifest = json.loads((frames / "manifest.json").read_text())
centre_y, centre_x = ((size - 1) / 2 for size in manifest["frame_cutout_shape"])

datasets, offsets = [], []
for entry in manifest["frames"]:
    folder = frames / entry["dir"]
    scales = tuple(entry["pixel_scales_arcsec"])  # (y, x)
    datasets.append(
        aa.Imaging.from_fits(
            data_path=folder / "data.fits",
            noise_map_path=folder / "noise_map.fits",
            psf_path=folder / "psf.fits",
            pixel_scales=scales,
            orientation="native",
        )
    )
    x, y = entry["target_pixel"]
    offsets.append((-(y - centre_y) * scales[0], (x - centre_x) * scales[1]))
    print(entry["dir"], "scales", scales, "lens at", offsets[-1], "arcsec (y, x)")
```

The offsets are where the lens sits in each exposure. Use them to start the offset of each dataset.

## Model them together

Fit all the exposures at once, with one lens model. Let each exposure shift slightly, and hold either the lens
centre or the first exposure's offset fixed. A bright core is sensitive to shifts of a few hundredths of a
pixel. The script to adapt is
[hst_wfc3_ir_f160w.py](https://github.com/PyAutoLabs/autolens_workspace/blob/main/scripts/imaging/data_preparation/hst_wfc3_ir_f160w.py).

Angles come out in the detector's frame, not from north. `psf_oversampled.fits` already includes the blur of
the detector's own pixels, so a model that bins it down must not apply that twice
(`PyAutoReduce:docs/design/fits_contract.md`).

## What the mosaic is for

Use it to look at the lens, choose a mask and mark image positions. Don't model it, and don't try to rescue it
with another scale, drop size or PSF. Those have been tried.

## What isn't known

- The star result rests on 18 stars in three fields. Four are worse than the rest. The worst is at 4.6%, and
  nobody knows why (`PyAutoReduce:docs/maturity/hst_wfc3_ir_F160W_exposures.md`).
- One lens has been fitted with the packaged exposures, using a simple model. Its core fitted to 0.4% to 0.7%
  of the peak, against 1.4% on the mosaic (`autoreduce_workspace:scripts/hst_wfc3_ir/start_here.py`).
- Other WFC3/IR filters have no evidence of their own.

## What to check

- Step 1 passed, live, in this session.
- Every expected exposure is in the manifest. Read `frames/reduction.md` too.
- The star residuals on *this* field, and how many stars there are.
- `registration.residual_error_px` for each exposure is a few hundredths of a pixel.
- Each dataset has two different pixel scales.

Then use [`ar_judge_psf`](./ar_judge_psf.md) for a closer look at the PSF, and
[`ar_check_centring_and_frame`](./ar_check_centring_and_frame.md) for the lens position.
