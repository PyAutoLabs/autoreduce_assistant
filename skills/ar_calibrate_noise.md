---
name: ar_calibrate_noise
description: Check or choose the noise map of a drizzled dataset. Covers blank-sky statistics, correlated noise, the noise_calibration setting, and what a chi-squared on a mosaic means. Use when chi-squared looks too low or too high, blank sky doesn't match the noise map, or a reduction stops with too little blank sky. Not for ALMA weights.
---

# Checking the noise map

Every chi-squared and every evidence depends on the noise map. For a mosaic it's harder to get right than it
looks, because drizzling makes neighbouring pixels share noise. The background is in
[noise in drizzled images](../wiki/core/concepts/drizzled_noise.md).

## First, check the maturity record

If this could end in "reduce it again", find out whether that reduction is worth having:

```python
import autoreduce

for row in autoreduce.maturity(instrument="hst_acs"):
    print(row.filter, row.product, "| stars:", row.bar1_stars.label, "| lensing:", row.bar2_lensing.label)
```

A better noise map can't rescue a product that has failed. For undersampled data the individual exposures may
be the better route, and their noise needs no correction. See [`ar_choose_product`](./ar_choose_product.md).

## Read the blank-sky numbers

A Hubble mosaic records them:

```python
import json
from pathlib import Path

folder = Path("/absolute/path/to/output/my_target")
noise = json.loads((folder / "reduction.json").read_text())["noise"]
sky = noise.get("blank_sky", {})

print("Mode:", noise.get("mode"))
print("k, applied to the background:", noise.get("background_scale"))
print("R, for reference:", noise.get("casertano_r_reference"))
print("Clean blocks:", sky.get("n_blocks"))
print("sigma_5 (noise at arc scale):", sky.get("sigma_5"))
print("sigma_5 / pixel scatter:", sky.get("sigma_5_over_pixel_rms"))
print("Neighbouring-pixel correlation:", sky.get("adjacent_corr_x"), sky.get("adjacent_corr_y"))
print("Sky left in the image:", sky.get("sky_level"))
```

- **`k`** was between 1.10 and 1.17 on three ACS F814W mosaics
  (`autoreduce_workspace:scripts/guides/noise_maps.py`). Other instruments and grids will differ. A value far
  from 1 is a reason to look, not proof of a fault.
- **`sigma_5 / pixel scatter`** says how correlated the noise is. It should be near `R`. If it isn't, look for
  sources or structure in the "blank" sky.
- **`sigma_10` above `sigma_5`** is normal. It comes from faint sources and the sky, and the noise map leaves
  it out on purpose.

## Check the map against the sky

Mosaics keep only the cutout by default. This compares the map's quietest pixels with `sigma_5`:

```python
import numpy as np
from astropy.io import fits

from autoreduce.noise.rms import MASKED_NOISE_VALUE

noise_map = fits.getdata(folder / "noise_map.fits").astype(float)
physical = noise_map[noise_map < MASKED_NOISE_VALUE]
print("Noise floor / sigma_5:", np.percentile(physical, 5) / sky["sigma_5"])  # should be near 1
```

The blank-sky panel in `reduction.png` shows the same thing.

To measure `k` yourself on a whole mosaic, reduce with `keep_work=True` and use `measure_background_scale`
(`PyAutoReduce:autoreduce/noise/rms.py`):

```python
from autoreduce.noise.rms import measure_background_scale


def background_scale(image, weight, target_xy, pixel_scale):
    """k for a full mosaic. `target_xy` is the lens position in pixels, as (x, y) from zero."""
    return measure_background_scale(image, weight, target_xy=target_xy, pixel_scale=pixel_scale)
```

Don't run it on a cutout. It needs at least 200 clean blocks of 20 x 20 pixels.

## Choosing `noise_calibration`

- **`"empirical"`**, the default: keep it.
- **`"ivm"`**: only when the reduction stops because the field has too little blank sky. The noise will be
  about 11% low on ACS F814W, so say so (`autoreduce_workspace:scripts/guides/noise_maps.py`).
- **`"ivm_times_r"`**: only to reproduce an old dataset.

Never multiply the noise map by R yourself. The weight map already holds most of that correlation.

## "My chi-squared isn't 1"

- **Below 1 on blank sky in a mosaic:** expected. The map is set for 5 x 5 pixel blocks, not single pixels.
  Don't rescale it.
- **About 1.5 times too small on an older ACS dataset:** check whether `mode` is `ivm_times_r`, or missing.
  Those maps ran about 23% high (`autoreduce_workspace:scripts/guides/noise_maps.py`).
- **High only in the lens core or bright images:** suspect the PSF first, with
  [`ar_judge_psf`](./ar_judge_psf.md).
- **A dataset with no record:** compare its noise with its blank sky, and check that its exposure time agrees
  with the archive. Older noise maps can assume the wrong one.

## What to check

- The mode, and why it was chosen.
- The noise floor against `sigma_5`.
- Whether the calibration has been validated for this instrument. The guide lists ACS F814W only.
- You didn't scale a noise map to make chi-squared equal 1.

## Further reading

- [noise_maps.py](https://github.com/PyAutoLabs/autoreduce_workspace/blob/main/scripts/guides/noise_maps.py):
  the full story, and it runs offline.
