---
title: STARRED
type: entity
topics: [software, psf, deconvolution]
status: drafted
---

# STARRED

STARRED is a Python package that builds a PSF from stars and can deconvolve images. Cite `Michalewicz2023` for the
software and `Millon2024` for the method and tests.

- **Good at:** using stars at different sub-pixel positions to build a PSF finer than the detector pixels.
- **Watch for:** faint stars with too fine a grid, and drizzled data. The published method assumes uncorrelated noise.

Read [PSFs](../sources/point_spread_functions.md) for the details.

> **Background only.** These papers explain methods. They don't show that a reduction works in PyAutoReduce.
> PyAutoReduce's own maturity record (`autoreduce/maturity.yaml`) decides which reductions the assistant supports.
