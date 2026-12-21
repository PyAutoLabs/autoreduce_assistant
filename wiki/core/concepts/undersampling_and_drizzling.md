---
title: Undersampling and drizzling
sources:
  - project: PyAutoReduce
    paths:
      - docs/design/wfc3.md
      - docs/maturity/hst_wfc3_ir_F160W_mosaic.md
      - autoreduce/validation/star_tests.py
    pinned_commit: d52ceda7bbc3b0e04877fe4a01ba906a2af21ada
  - project: autoreduce_workspace
    paths:
      - scripts/hst_wfc3_ir/start_here.py
      - scripts/hst_acs/start_here.py
      - scripts/hst_acs/dials.py
    pinned_commit: b0e6a33d15c8c2e8ea7adb0417d1cc157542c04f
last_updated: 2026-12-21
content_sha256: cae04366c4152cd9521927b2b239087914c47828612611db3b305c5e22be1bc7
---

# Undersampling and drizzling

A telescope takes several exposures of a target. **Drizzling** combines them onto one new pixel grid. The
result is deeper and easier to use, but every pixel has been resampled. Whether that does harm depends on how
well the detector samples the PSF.

## Pixels per FWHM

Count the detector pixels across the PSF's full width at half maximum. Two or more is well sampled
(`autoreduce_workspace:scripts/hst_wfc3_ir/start_here.py`). With fewer, a star's light changes so fast between
neighbouring pixels that combining exposures cannot preserve it.

| Data | Detector pixels per FWHM | Source |
|---|---|---|
| HST ACS F814W | about 1.5 | `autoreduce_workspace:scripts/hst_acs/start_here.py` |
| HST WFC3/IR F160W | about 1.1 | `autoreduce_workspace:scripts/hst_wfc3_ir/start_here.py` |

A reduction records two values in `reduction.json`, under `validation.pixels_per_fwhm`:

- `native` is the detector's own sampling. It is the one to judge by, and needs `validate_exposures=True`.
- `drizzled_kernel` is larger, because drizzling broadens the PSF. Don't compare it with `native`.

You may also meet native values of 1.65 (F814W) and 1.31 (F160W) in
`PyAutoReduce:autoreduce/validation/star_tests.py`. They come from earlier science projects. The table above
matches what the current library records. Both sets put F160W well below F814W.

## What goes wrong

Fit a star with the right PSF and only noise should remain. The **core residual** is what is left within two
detector pixels of the star's centre, as a fraction of its peak. For bright stars, as medians:

| Data | Exposures | Mosaic | Source |
|---|---|---|---|
| F160W, 18 stars | 0.7% | 2.5% to 3.7%, depending on the settings | `autoreduce_workspace:scripts/hst_wfc3_ir/start_here.py` |
| F814W, 18 stars | 0.83% | 2.68% | `PyAutoReduce:docs/maturity/hst_acs_F814W_exposures.md` |

The two mosaics fail for different reasons:

- **F160W: the resampling itself.** A PSF made at each star did not help
  (`autoreduce_workspace:scripts/hst_acs/start_here.py`). The errors are neighbouring positive and negative
  pixels, like a checkerboard, and they also appear in lens cores
  (`PyAutoReduce:docs/maturity/hst_wfc3_ir_F160W_mosaic.md`).
- **F814W: one PSF for the whole image.** With a PSF drizzled at each star, the same mosaic pixels fit to
  0.96% (`PyAutoReduce:docs/maturity/hst_acs_F814W_exposures.md`). The pixels are sound.

## The drizzle settings are not a fix

For F160W, changing the output pixel size or the drop size does not reach the 0.7% of the exposures. The best
setting tried, 0.13" pixels, still misses stars by 2.5%
(`autoreduce_workspace:scripts/hst_wfc3_ir/start_here.py`). A PSF built from field stars reaches 3.1% on the
mosaic, so a better mosaic PSF is not the answer either.

Two other faults also blur F160W stars, and the library now handles both
(`PyAutoReduce:docs/design/wfc3.md`). Exposures that disagree by more than 0.1 pixels are aligned first.
AstroDrizzle's cosmic-ray step is off by default for WFC3/IR, because it clipped the cores of bright stars.

## The drizzle settings

- **`final_scale`**: output pixel size. The default is each instrument's recommendation: 0.05" for ACS and
  0.065" for WFC3/IR (`PyAutoReduce:autoreduce/target.py`).
- **`final_pixfrac`**: how much each input pixel shrinks before it lands on the new grid. The default is 0.8.
  Smaller drops share less noise between pixels but need more dithers to fill the grid.
- **`final_kernel`**: the drop's shape. The default is `square`.

`autoreduce_workspace:scripts/hst_acs/dials.py` explains each one and what published surveys chose.

## See also

- [`ar_choose_product`](../../../skills/ar_choose_product.md): decide between the mosaic and the exposures.
- [PSF routes](./psf_routes.md) and [noise in drizzled images](./drizzled_noise.md).
