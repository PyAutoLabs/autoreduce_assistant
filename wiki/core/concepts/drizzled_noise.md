---
title: Noise in drizzled images
sources:
  - project: PyAutoReduce
    paths:
      - autoreduce/noise/rms.py
      - docs/design/hst_acs_pipeline.md
    pinned_commit: d52ceda7bbc3b0e04877fe4a01ba906a2af21ada
  - project: autoreduce_workspace
    paths:
      - scripts/guides/noise_maps.py
    pinned_commit: b0e6a33d15c8c2e8ea7adb0417d1cc157542c04f
last_updated: 2026-12-21
content_sha256: 2702e026274ef3d421196cf36e35cce13fca446d14ef6e6690ca0192803161f1
---

# Noise in drizzled images

A lens model compares data and model one pixel at a time, and assumes each pixel's noise is independent.
Drizzling breaks that. Each detector pixel is shared among several output pixels, so neighbours share noise.
The scatter of single pixels then looks smaller than the real uncertainty on anything larger than a pixel.

## What PyAutoReduce does for Hubble

It measures the noise on blank sky. The key number is **`sigma_5`**: add up the sky in 5 x 5 pixel blocks,
take the scatter of the sums, and divide by 5. An uncorrelated noise map of that level would give the same
scatter on the scale of a lensed arc.

The noise map is (`PyAutoReduce:docs/design/hst_acs_pipeline.md`, stage 4):

```
sigma = sqrt( k^2 / W  +  max(N - S, 0) / t )
```

- `W` is the drizzle's weight map, so `1/sqrt(W)` is its own estimate of the background noise.
- `k` scales that estimate so it equals `sigma_5` on blank sky. It does not touch the source term.
- `N` is the image, `S` the sky left in it, and `t` the exposure time. Leftover sky is not source light.

On three ACS F814W mosaics `k` was 1.134, 1.167 and 1.099 (`PyAutoReduce:docs/design/hst_acs_pipeline.md`).

## The Casertano factor R is a reference only

R predicts how correlated a drizzled image is, from the pixel size and drop size. It is 1.364 at the ACS
defaults, and measured values on real mosaics agree: `sigma_5` is 1.37 to 1.39 times the pixel scatter
(`PyAutoReduce:docs/design/hst_acs_pipeline.md`).

It is still wrong to multiply the weight-map noise by R. That noise is already 1.21 to 1.27 times the pixel
scatter, so R counts most of the correlation twice. Older maps made that way were about 23% too high, and
their chi-squared about 1.5 times too small (`autoreduce_workspace:scripts/guides/noise_maps.py`).

## The settings

`TargetSpec(noise_calibration=...)` takes three values, for Hubble only:

| Value | Meaning |
|---|---|
| `"empirical"` (default) | Measure `k` on the field's blank sky. Stops with an error if there are fewer than 200 clean blocks. |
| `"ivm"` | `k = 1`. For crowded or small fields. About 11% below `sigma_5` on ACS F814W. |
| `"ivm_times_r"` | The old recipe. Only for reproducing an old dataset. |

Source: `autoreduce_workspace:scripts/guides/noise_maps.py`.

## Reading a chi-squared on a mosaic

The map is set at the 5 x 5 pixel level, which is higher than the scatter of single pixels. So a *perfect*
model gives a per-pixel chi-squared below 1 on blank sky. With `sigma_5` at 1.37 to 1.39 times the pixel
scatter, the expected value is about 0.5 (one over the ratio squared). Two things follow:

- Don't tune the noise map until chi-squared is 1.
- Don't read a chi-squared slightly under 1 as proof that a fit is good.

## Exposures avoid the problem

An individual exposure has not been resampled, so its noise is independent and needs no correction
(`autoreduce_workspace:scripts/hst_wfc3_ir/individual.py`).

## What has been checked

The calibration was validated on three ACS F814W mosaics. The guide says it has not been checked on WFC3 data
(`autoreduce_workspace:scripts/guides/noise_maps.py`). JWST and Keck use other recipes, described there too.

## See also

- [`ar_calibrate_noise`](../../../skills/ar_calibrate_noise.md): check a noise map.
