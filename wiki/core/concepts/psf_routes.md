---
title: PSF routes
sources:
  - project: PyAutoReduce
    paths:
      - docs/maturity/psf_default_hst.md
      - autoreduce/psf/stdpsf.py
      - autoreduce/validation/star_tests.py
    pinned_commit: d52ceda7bbc3b0e04877fe4a01ba906a2af21ada
  - project: autoreduce_workspace
    paths:
      - scripts/hst_acs/psf.py
    pinned_commit: b0e6a33d15c8c2e8ea7adb0417d1cc157542c04f
last_updated: 2026-12-21
content_sha256: 90f791420d7c2d460078d2b092b588d19af763c861720bf3879d259c716d897f
---

# PSF routes

The PSF describes how the telescope blurs the sky. If it is wrong, a lens model leaves residuals on the arcs
and in the lens core, and those can look like dark matter substructure.

One rule holds for every route: **the PSF must be made the same way as the data.** A mosaic needs a PSF
drizzled with the same pixel size, drop size and kernel. A single exposure needs a PSF on the detector's own
pixels. Mixing the two gives the wrong blur.

## The routes

`TargetSpec(psf_backend=...)` picks the route for the mosaic. Left unset, it takes the instrument's default.

| Value | What it is | Use it when |
|---|---|---|
| `"stdpsf"` | The PSF STScI publishes for the filter, evaluated at the target on every exposure and drizzled like the data. On ACS the focus is fitted to the field's stars. | The Hubble default. |
| `"epsf"` ("route A") | Built from stars in the field. Needs at least 8 usable stars. | The default outside Hubble. On Hubble, only as a comparison. |
| `"starred"` | Built from the same stars with the STARRED code. Needs the `starred` extra. | Well sampled, crowded or star-poor fields. It broadens undersampled PSFs. |

Sources: `PyAutoReduce:autoreduce/target.py`, `autoreduce_workspace:scripts/hst_acs/psf.py`.

## Why the library PSF is the Hubble default

On F814W it fits stars it has not seen better than route A in all three fields tested. The numbers are reduced
chi-squared, the median over the brighter half of the held-out stars
(`PyAutoReduce:docs/maturity/psf_default_hst.md`):

| Field | Library PSF | Route A |
|---|---|---|
| 0946+1006 | 1.40 | 2.62 |
| 1430+4105 | 5.50 | 8.90 |
| 0252+0039 | 2.65 | 4.47 |

On F160W, route A gives a mosaic PSF 0.191" to 0.203" wide, against 0.175" to 0.184" for the library, and two
of the three fields had too few stars to test it. On individual exposures a field-star PSF is far worse: it
leaves 25-40% core residuals on F814W, against 0.6-1.2% for the library (same page).

The page also lists what was not tested. **For WFC3/UVIS the library PSF is the default by decision, not by
evidence.**

## Star tests

A star is a point of light, so its image is the PSF. That makes stars the cleanest test, with no lens model
involved. A reduction runs these tests and stores them under `validation` in `reduction.json`:

- **`heldout_chi2`**: builds or tunes the PSF on half the stars, and scores the other half. The bright half is
  the number to read, because faint stars are limited by noise whatever the PSF.
- **`aliasing`**: fits the same stars on the exposures and on the mosaic. If the mosaic is much worse, the
  mosaic is the problem and not the PSF model. Needs `validate_exposures=True`.
- **`pixels_per_fwhm`**: how well the detector samples the PSF. See
  [undersampling and drizzling](./undersampling_and_drizzling.md).

## One PSF, one position

A drizzled PSF is exact only where it was made, which is at the lens. Elsewhere the exposures' pixels line up
differently with the mosaic's. On F814W that is why bright stars across the mosaic are missed by 2.68% of
their peak, and by 0.96% when the PSF is made at each star
(`PyAutoReduce:docs/maturity/hst_acs_F814W_exposures.md`). Treat residuals of that size in a bright core or a
compact image as the PSF, not as new physics (`autoreduce_workspace:scripts/hst_acs/start_here.py`).

## Widths are not comparable between routes

Different routes measure the width in different ways, so don't compare `fwhm_pix` between them
(`autoreduce_workspace:scripts/hst_acs/psf.py`). Compare star residuals instead.

## See also

- [`ar_judge_psf`](../../../skills/ar_judge_psf.md): judge the PSF of a dataset.
