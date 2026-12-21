---
title: "Sources: drizzle and AstroDrizzle"
type: sources
topics: [drizzle, astrodrizzle, pixel-scale, pixfrac]
status: drafted
---

# Sources: drizzle and AstroDrizzle

Drizzle combines dithered exposures into one image. Two settings matter most. `pixfrac` shrinks each input pixel
before it is dropped onto the output grid. The output pixel scale sets how fine that grid is. The cost of drizzling is
correlated noise, which has [its own page](./correlated_noise.md).

> **Background only.** These papers explain methods. They don't show that a reduction works in PyAutoReduce.
> PyAutoReduce's own maturity record (`autoreduce/maturity.yaml`) decides which reductions the assistant supports.

## Fruchter & Hook 2002: the drizzle method

**Canonical BibTeX key:** `FruchterHook2002`
**Reference:** PASP 114, 144. DOI 10.1086/338393. https://arxiv.org/abs/astro-ph/9808087
**Read:** abstract, the introduction to the method and the noise section (7).

**Supports:**
- Drizzle combines undersampled, dithered images linearly. It conserves flux, uses pixel weights and removes geometric distortion.
- `pixfrac` spans two older methods. Interlacing is the limit as `pixfrac` goes to 0, and shift-and-add is `pixfrac` = 1.
- True interlacing is often not possible with HST. Pointing errors and distortion spoil the regular pixel offsets it needs.
- Drizzling spreads one input pixel over several output pixels, so neighbouring output pixels have correlated noise.

**Use when:**
- Explaining what drizzle does, or what `pixfrac` and the output scale mean.

**Do not use for:**
- Choosing the best `pixfrac` for one dataset. That depends on the dithers and the weight map.
- Current AstroDrizzle parameter names or defaults.

## Koekemoer et al. 2007: the COSMOS ACS mosaics

**Canonical BibTeX key:** `Koekemoer2007`
**Reference:** ApJS 172, 196. DOI 10.1086/520086. https://arxiv.org/abs/astro-ph/0703095
**Read:** abstract and the image combination and product sections.

**Supports:**
- A worked ACS/WFC F814W reduction, from calibrated exposures through registration to a MultiDrizzle mosaic.
- The team tried several values of `pixfrac` and chose 0.8, matched to their output scale and dither pattern.
- They made 0.03 arcsec images with a Gaussian kernel for lensing shapes. They also made 0.05 arcsec images with a square kernel for general use.
- The Gaussian kernel gave a steadier PSF but added some correlated noise.

**Use when:**
- Giving a published example of ACS drizzle settings and the reasons for them.

**Do not use for:**
- Claiming that 0.03 arcsec or `pixfrac` 0.8 is right for every ACS dataset.

## Rhodes et al. 2007: aliasing of the drizzled PSF

**Canonical BibTeX key:** `Rhodes2007`
**Reference:** ApJS 172, 203. DOI 10.1086/516592. https://arxiv.org/abs/astro-ph/0702140
**Read:** abstract, the section on image reduction and its figure captions.

**Supports:**
- Resampling onto a new grid changes a star's shape by an amount that depends on where it falls in a pixel.
- This aliasing is worst when the output scale equals the 0.05 arcsec input scale. Smaller output pixels reduce it, and so do more dithers.
- In their simulated star fields the result depended only weakly on `pixfrac`. The output scale mattered much more.
- The ACS PSF also changes with telescope focus. About ten good stars per COSMOS field were enough to pick the best-fit focus of a Tiny Tim model.

**Use when:**
- Explaining why the PSF of a drizzled image varies from star to star.
- Explaining focus changes in ACS data, or fitting focus from a few stars.

**Do not use for:**
- Correlated-noise formulae. See [correlated noise](./correlated_noise.md).

## Anand et al. 2025: the DrizzlePac Handbook

**Canonical BibTeX key:** `Anand2025`
**Reference:** STScI, Version 3.0, January 2025. https://hst-docs.stsci.edu/drizzpac
**Read:** the online front page and sections 3.3 and 6.3 only.

**Supports:**
- The STScI guide to the software that runs drizzle for HST.
- It suggests an output scale finer than the input pixel, even with few images. About half the input pixel is suggested for two or three well-dithered images.
- It advises keeping `pixfrac` above about 0.7 when there are four or fewer dithers, so that coverage stays good.
- It describes the cosmic-ray step: drizzle each image separately, take the median, blot it back to each exposure and flag pixels that differ.
- It warns that poor alignment, worse than about 0.1 pixel, can flag the centres of bright stars as cosmic rays.

**Use when:**
- Practical advice on AstroDrizzle settings and checks.

**Do not use for:**
- The `r <= 1` correlated-noise formula in the online section 3.3. It disagrees with the original paper. See [correlated noise](./correlated_noise.md).

## See also

- [Correlated noise](./correlated_noise.md), [alternatives to drizzle](./alternatives_to_drizzle.md) and
  [strong-lens reductions](./strong_lens_reductions.md)
- Entities: [DrizzlePac](../entities/drizzlepac.md), [HST ACS](../entities/hst_acs.md)
- [PyAutoReduce reference](../../core/index.md)
