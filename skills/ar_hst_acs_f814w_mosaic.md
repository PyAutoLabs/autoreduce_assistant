---
name: ar_hst_acs_f814w_mosaic
description: Reduce Hubble ACS F814W imaging into a drizzled mosaic ready for lens modelling, and check its coverage, noise and PSF. Use for F814W ACS data of a lens or galaxy, only while the maturity record says its stars bar has passed. Not for other filters or for individual exposures.
requires_maturity: hst_acs F814W mosaic bar1_stars
maturity_record: PyAutoReduce:autoreduce/maturity.yaml
---

# F814W: model the mosaic

For ACS F814W the product to model is the drizzled mosaic. The individual exposures fit stars better, but ACS
pixels are skewed on the sky and PyAutoLens can't describe that yet
(`autoreduce_workspace:scripts/hst_acs/start_here.py`).

## Step 1: confirm the record

This skill is published only while the stars bar has passed. Check it live, and stop if it hasn't:

```python
import autoreduce

(row,) = autoreduce.maturity(instrument="hst_acs", filter="F814W", product="mosaic")
print("Stars:", row.bar1_stars.label, "|", row.bar1_stars.note)
print("Lensing:", row.bar2_lensing.label, "|", row.bar2_lensing.note)
if row.bar1_stars.status != "passed":
    raise SystemExit("The stars bar has not passed: don't follow this skill. Use ar_choose_product.")
```

If it stops, use [`ar_choose_product`](./ar_choose_product.md) and [`ar_reduce_target`](./ar_reduce_target.md),
and tell the user the reduction is still being tested. If it passes, give the user both results, and read the
note for what changed. The limits below may be out of date by then.

## Ask

- *"What are the RA, Dec and proposal ID?"*
- *"Can I start a download?"* Allow ten minutes to an hour for the first run
  (`autoreduce_workspace:scripts/hst_acs/start_here.py`).

## Reduce

The defaults are the recommended settings. Save this in `scripts/`. It needs the `hst` extra.

```python
"""
Reduce: SDSS J0008-0004 in HST ACS F814W
========================================

Combine the archive exposures into a mosaic for lens modelling, and test its PSF on stars.

__Contents__

- **Target:** The lens, with the recommended settings.
- **Reduce:** One call.
- **Checks:** Coverage, PSF width and stars.
"""
from pathlib import Path

from autoreduce import TargetSpec, reduce_target

ROOT = Path(__file__).resolve().parents[1]

"""
__Target__

The scale is the ACS default, written out so the script says what was made. The one addition is
`validate_exposures=True`, which tests the PSF on this field's own stars
(`autoreduce_workspace:scripts/hst_acs/start_here.py`).
"""
spec = TargetSpec(
    name="slacs0008-0004",
    ra=2.012333,
    dec=-0.068944,
    instrument="acs_wfc",
    filter_name="F814W",
    proposal_ids=("10886",),
    final_scale=0.05,
    validate_exposures=True,
)

"""
__Reduce__
"""
record = reduce_target(spec, cache_root=ROOT / "cache", output_root=ROOT / "output")
print("Written to:", ROOT / "output" / spec.name)

"""
__Checks__
"""
drizzle = record["drizzle"]
print("Exposures:", drizzle["n_exposures"])
print("Coverage:", drizzle["weight_uniformity"]["wht_rms_over_median"], "limit", drizzle["weight_uniformity"]["limit"])
print("Coverage near the lens:", drizzle["local_weight_deficit"]["min_line_ratio"])
print("PSF width (pixels):", record["psf"]["fwhm_pix"])
common = record["validation"]["aliasing"].get("summary", {}).get("common", {})
if common.get("n_common"):
    print("Stars:", common["n_common"])
    print(f"Exposures: {100 * common['exposures']['core_rms_frac']:.2f}% of peak")
    print(f"Mosaic:    {100 * common['drizzle']['core_rms_frac']:.2f}% of peak")
```

## Read the checks

- **Coverage** should be under 0.2. If it's above, raise `final_pixfrac`.
- **Coverage near the lens** under 0.9 means a detector stripe with fewer exposures crosses the lens. It was
  about 0.8 in two of three SLACS fields. The noise map allows for it
  (`PyAutoReduce:docs/design/hst_acs_pipeline.md`).
- **PSF width** should be close to 1.8 pixels (`autoreduce_workspace:scripts/hst_acs/start_here.py`).
- **Stars on the exposures** at about 1% mean the PSF model suits this field.
- **Stars on the mosaic** will be worse, typically about 2.7%. The PSF is exact only at the lens.

## Load it

```python
from pathlib import Path

import autoarray as aa

folder = Path("/absolute/path/to/output/slacs0008-0004")
dataset = aa.Imaging.from_fits(
    data_path=folder / "data.fits",
    noise_map_path=folder / "noise_map.fits",
    psf_path=folder / "psf.fits",
    pixel_scales=0.05,
    orientation="wcs",  # north up
)
print(dataset.shape_native)
```

The modelling script to adapt is
[hst_acs_f814w.py](https://github.com/PyAutoLabs/autolens_workspace/blob/main/scripts/imaging/data_preparation/hst_acs_f814w.py).

## What to be careful about

- **Small residuals in a bright core or a compact image.** Treat anything near 2.7% of the peak as the PSF, not
  as new physics (`autoreduce_workspace:scripts/hst_acs/start_here.py`).
- **The mass slope can depend on the PSF.** It moved by about two sigma in one lens
  (`PyAutoReduce:docs/maturity/hst_acs_F814W_mosaic.md`). If the slope matters, fit with two PSFs.
- **Open puzzles** when this was written: stars in the 1430+4105 field fit less well than elsewhere, and lens
  cores fit slightly worse than on the original SLACS images. Check the decision page for news.

## What to check

- Step 1 passed, live, in this session.
- The four checks above, and every warning in `reduction.md`.
- The noise map, with [`ar_calibrate_noise`](./ar_calibrate_noise.md).
- The lens position, with [`ar_check_centring_and_frame`](./ar_check_centring_and_frame.md).
