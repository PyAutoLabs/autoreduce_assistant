---
title: HST WFC3 (IR and UVIS)
type: entity
topics: [hst, wfc3, infrared, ccd]
status: drafted
---

# HST WFC3 (IR and UVIS)

Wide Field Camera 3 has two separate channels. They need different treatment.

- **IR** has a severely undersampled PSF. STScI's empirical models have four samples per pixel and vary over a 3 x 3
  grid (`Anderson2016`).
- **UVIS** is a CCD channel with pixels of about 0.04 arcsec. `Bayer2023b` gives a published lens reduction in F390W, and
  `Chen2024` gives a cosmic-ray model for all UVIS filters.

Don't carry a UVIS result over to IR, or the other way round.

Read [PSFs](../sources/point_spread_functions.md), [correlated noise](../sources/correlated_noise.md) and
[strong-lens reductions](../sources/strong_lens_reductions.md).

> **Background only.** These papers explain methods. They don't show that a reduction works in PyAutoReduce.
> PyAutoReduce's own maturity record (`autoreduce/maturity.yaml`) decides which reductions the assistant supports.
