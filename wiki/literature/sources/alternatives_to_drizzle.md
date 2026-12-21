---
title: "Sources: alternatives to drizzle"
type: sources
topics: [image-combination, undersampling, interlacing]
status: drafted
---

# Sources: alternatives to drizzle

Drizzle is not the only way to combine undersampled images. Interlacing is the simplest alternative, and
[Fruchter & Hook](./drizzle.md) explain why it rarely works for HST. The methods here aim to recover a well-sampled
image more exactly, at the cost of stricter input or more computing.

> **Background only.** These papers explain methods. They don't show that a reduction works in PyAutoReduce.
> PyAutoReduce's own maturity record (`autoreduce/maturity.yaml`) decides which reductions the assistant supports.

## Lauer 1999: Fourier reconstruction

**Canonical BibTeX key:** `Lauer1999`
**Reference:** PASP 111, 227. DOI 10.1086/316319. https://arxiv.org/abs/astro-ph/9810394
**Read:** abstract only.

**Supports:**
- Combines the Fourier transforms of dithered images so that the aliased parts cancel. The result is a Nyquist-sampled image.
- The method has no free parameters and loses no resolution at the Nyquist scale.
- It needs dithers that are pure shifts, constant in pixels across the object.

**Use when:**
- Explaining an exact alternative to drizzle for small, well-dithered fields.

**Do not use for:**
- Data with rotation, or with distortion that changes the shift across the object.

## Fruchter 2011: iterative drizzle (iDrizzle)

**Canonical BibTeX key:** `Fruchter2011`
**Reference:** PASP 123, 497. DOI 10.1086/659313. https://arxiv.org/abs/1102.0292
**Read:** abstract only.

**Supports:**
- Drizzle was designed for small, faint, partly resolved sources. It is not the best choice for bright, unresolved ones.
- iDrizzle starts from a drizzled image and iterates towards a band-limited image that fits the data.
- It reduces the high-frequency artefacts and extra smoothing that drizzle can add. It copes with distortion and missing pixels.
- The author suggests it may help most in making accurate PSFs from undersampled images.

**Use when:**
- Explaining the limits of drizzle for bright stars and PSF work.

**Do not use for:**
- Suggesting that PyAutoReduce or AstroDrizzle runs iDrizzle.

## Rowe et al. 2011: optimal linear combination (IMCOM)

**Canonical BibTeX key:** `Rowe2011`
**Reference:** ApJ 741, 46. DOI 10.1088/0004-637X/741/1/46. https://arxiv.org/abs/1105.2852
**Read:** abstract, introduction and the start of the formalism section.

**Supports:**
- Finds the linear combination of input pixels that best gives a chosen output PSF. It works for any pixel layout.
- It also returns the noise covariance of the output and a measure of unwanted PSF distortion.
- The user controls the trade between low noise and a faithful PSF.
- The input PSF must be known in advance for every exposure.

**Use when:**
- Explaining a method that treats noise covariance and the output PSF explicitly.

**Do not use for:**
- Data with a poorly known PSF.
- Routine HST reductions. The paper's tests use simulations of a planned wide-field infrared mission.

## See also

- [Drizzle](./drizzle.md), [correlated noise](./correlated_noise.md) and [PSFs](./point_spread_functions.md)
- [PyAutoReduce reference](../../core/index.md)
