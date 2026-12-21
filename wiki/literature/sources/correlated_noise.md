---
title: "Sources: correlated noise in drizzled images"
type: sources
topics: [noise, drizzle, weight-map]
status: drafted
---

# Sources: correlated noise in drizzled images

Neighbouring pixels in a drizzled image share some of the same input pixels. Their noise is therefore correlated.
The scatter measured pixel by pixel looks too small. Noise added up over a larger area is higher than that scatter
suggests.

> **Background only.** These papers explain methods. They don't show that a reduction works in PyAutoReduce.
> PyAutoReduce's own maturity record (`autoreduce/maturity.yaml`) decides which reductions the assistant supports.

## Fruchter & Hook 2002: the noise correlation ratio

**Canonical BibTeX key:** `FruchterHook2002`
**Reference:** PASP 114, 144, section 7. DOI 10.1086/338393. https://arxiv.org/abs/astro-ph/9808087
**Read:** section 7 in full, including equations 6 to 10.

**Supports:**
- Defines the noise correlation ratio R. It is the large-area noise per pixel divided by the noise measured on single output pixels.
- For many evenly spread dithers, with r = `pixfrac` / scale: R = r / (1 - 1/(3r)) if r >= 1, and R = 1 / (1 - r/3) if r <= 1.
- The paper's worked example is `pixfrac` 0.6 and scale 0.5, which gives R = 1.662.
- The formulae assume uniform, filled dithers. In general R depends on the dither pattern and often varies across an image.

**Use when:**
- Estimating how far the pixel-to-pixel scatter understates the noise on larger scales.

**Do not use for:**
- An exact R for a few exposures or uneven coverage. Measure the noise on blank sky instead.

## Casertano et al. 2000: weight maps that give the right noise

**Canonical BibTeX key:** `Casertano2000`
**Reference:** AJ 120, 2747. DOI 10.1086/316851. https://arxiv.org/abs/astro-ph/0010245
**Read:** abstract, section 3.5.1 and parts of appendix A.

**Supports:**
- Describes the WFPC2 images of the Hubble Deep Field South and how their noise was modelled.
- The weight maps were designed so that 1/sqrt(weight) is an equivalent single-pixel noise. It is right over large areas, and is not the scatter between adjacent pixels.
- A full noise description needs a covariance for each pair of correlated pixels, which is expensive to compute.
- Appendix A gives the correction for a region of finite size. The correction shrinks as the region grows.

**Use when:**
- Explaining what an inverse-variance weight map from drizzle means.
- Citing the origin of the correlated-noise correction.

**Do not use for:**
- Assuming every weight map follows this definition. It depends on how the weights were made.

## Bayer et al. 2023a: correlated noise in lens images

**Canonical BibTeX key:** `Bayer2023a`
**Reference:** MNRAS 523, 1326. DOI 10.1093/mnras/stad1403. https://arxiv.org/abs/2302.00480
**Read:** abstract, section 3 (data) and section 4.5 on noise.

**Supports:**
- Measures noise correlations in drizzled WFC3/UVIS F390W images of SLACS lenses, using nearby blank sky.
- Compared with uncorrelated noise of the same variance, the drizzled sky has more power on large scales and less below about 0.1 arcsec.
- In their test, a smaller output scale and `pixfrac` did not substantially flatten the noise power spectrum.
- A blank-sky estimate is only valid if the sky is drizzled with the same settings as the science image.

**Use when:**
- Showing how to measure correlated noise directly, for lens data.

**Do not use for:**
- A general claim that `pixfrac` has no effect. This is one test on one region, and the theory predicts lower R for smaller `pixfrac`.

## See also

**A formula to watch.** On 2026-12-21 the online DrizzlePac Handbook (section 3.3) printed the r <= 1 case as
r / (1 - r/3). Fruchter & Hook's equation 10 has 1 in the numerator, not r. The paper's version is the sensible one:
R must go to 1 as `pixfrac` goes to 0, because the correlation disappears. The two agree only at r = 1. Use the paper.

- [Drizzle](./drizzle.md) and [alternatives to drizzle](./alternatives_to_drizzle.md)
- Entity: [DrizzlePac](../entities/drizzlepac.md)
- [PyAutoReduce reference](../../core/index.md)
