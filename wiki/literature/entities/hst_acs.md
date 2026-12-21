---
title: HST ACS/WFC
type: entity
topics: [hst, acs, ccd]
status: drafted
---

# HST ACS/WFC

The Wide Field Channel of Hubble's Advanced Camera for Surveys is an optical CCD camera with pixels of about
0.05 arcsec. The SLACS and BELLS lens surveys used it.

What the literature says to watch for:

- **Focus.** The PSF changes with telescope focus and with position on the detector (`AndersonKing2006`, `Rhodes2007`,
  `Bellini2018`).
- **Aliasing.** Drizzling onto 0.05 arcsec pixels makes star shapes vary. A finer grid helps (`Rhodes2007`).
- **Charge trails.** Radiation damage trails light along columns (`AndersonBedin2010`, `Massey2010`).
- **Distortion.** It is strong, about 7 to 10% (`Koekemoer2007`).

Read [PSFs](../sources/point_spread_functions.md), [cosmic rays and charge transfer](../sources/cosmic_rays_and_cte.md)
and [strong-lens reductions](../sources/strong_lens_reductions.md).

> **Background only.** These papers explain methods. They don't show that a reduction works in PyAutoReduce.
> PyAutoReduce's own maturity record (`autoreduce/maturity.yaml`) decides which reductions the assistant supports.
