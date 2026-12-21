---
title: Keck NIRC2
type: entity
topics: [keck, adaptive-optics, infrared]
status: drafted
---

# Keck NIRC2

NIRC2 is the near-infrared camera behind the adaptive optics system on the Keck II telescope. The narrow camera has
pixels of about 0.01 arcsec.

- **Distortion depends on date.** Use `Yelda2010` before the realignment of 13 April 2015 and `Service2016` after it.
- **The PSF changes quickly.** `Lagattuta2012` compared PSF stars from different times. `Chen2016` recovered the PSF from
  the lensed quasar itself.

Read [Keck adaptive optics](../sources/keck_adaptive_optics.md) for the details.

> **Background only.** These papers explain methods. They don't show that a reduction works in PyAutoReduce.
> PyAutoReduce's own maturity record (`autoreduce/maturity.yaml`) decides which reductions the assistant supports.
