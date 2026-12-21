---
title: "Sources: HST reductions of strong lenses"
type: sources
topics: [strong-lensing, slacs, bells, sl2s, hst]
status: drafted
---

# Sources: HST reductions of strong lenses

These papers describe how lens surveys reduced their HST images. They are useful examples because their choices
differ. Several avoided drizzle or changed its settings, often because of few exposures or correlated noise.

> **Background only.** These papers explain methods. They don't show that a reduction works in PyAutoReduce.
> PyAutoReduce's own maturity record (`autoreduce/maturity.yaml`) decides which reductions the assistant supports.

## Bolton et al. 2008: SLACS V, the ACS sample

**Canonical BibTeX key:** `Bolton2008`
**Reference:** ApJ 682, 964. DOI 10.1086/589327. https://arxiv.org/abs/0805.1931
**Read:** abstract and the ACS image processing steps.

**Supports:**
- Presents ACS imaging of 131 lens candidates and confirms 70 clear lenses.
- The team did not drizzle. They moved each frame to a 0.05 arcsec grid by bilinear interpolation, then stacked the dithered exposures.
- Cosmic rays were masked in each frame with L.A.Cosmic. Stacks had a second rejection step.
- The PSF was a Tiny Tim model, resampled in the same way as the images.

**Use when:**
- Describing the original SLACS ACS reduction, or comparing it with a drizzled one.

**Do not use for:**
- Saying that SLACS ACS images were drizzled.

## Auger et al. 2009: SLACS IX, WFPC2 and NICMOS

**Canonical BibTeX key:** `Auger2009`
**Reference:** ApJ 705, 1099. DOI 10.1088/0004-637X/705/2/1099. https://arxiv.org/abs/0911.2471
**Read:** abstract and section 2 on imaging.

**Supports:**
- Adds WFPC2 and NICMOS images. The ACS data follow the methods of Bolton et al. 2008.
- WFPC2 images were drizzled to 0.05 arcsec with `pixfrac` 0.6. NICMOS images used 0.05 arcsec with `pixfrac` 0.8.
- For NICMOS they drizzled a variance map for each exposure and combined these with the drizzle weights.
- Large lens galaxies made the NICMOS bias hard to measure, so an iterative correction was needed.

**Use when:**
- Published drizzle settings for lens images, or an example of building a noise map from variance images.

**Do not use for:**
- Correlated noise. The variance maps described are per pixel.

## Brownstein et al. 2012: BELLS I

**Canonical BibTeX key:** `Brownstein2012`
**Reference:** ApJ 744, 41. DOI 10.1088/0004-637X/744/1/41. https://arxiv.org/abs/1112.3683
**Read:** abstract and the ACS image processing steps.

**Supports:**
- Presents 25 definite and 11 probable lenses at redshifts of about 0.4 to 0.7, from ACS F814W images of 44 candidates.
- Each target had one orbit, split into four dithered exposures of about 500 s.
- The pipeline generalised the SLACS one. It masked cosmic rays with L.A.Cosmic, resampled to 0.05 arcsec with north up, then stacked.
- The Tiny Tim PSF was resampled and combined in the same way.

**Use when:**
- Describing a four-exposure ACS lens reduction.

**Do not use for:**
- Drizzle settings. The paper describes resampling and stacking instead.

## Gavazzi et al. 2012: SL2S I

**Canonical BibTeX key:** `Gavazzi2012`
**Reference:** ApJ 761, 170. DOI 10.1088/0004-637X/761/2/170. https://arxiv.org/abs/1202.3852
**Read:** abstract and the HST data section.

**Supports:**
- For WFPC2 data, the team used MultiDrizzle but kept the detector's orientation and pixel scale. The stated reason was to avoid correlated noise.
- WFPC2 exposures were split into three, which made cosmic-ray removal work well.
- ACS and WFC3 data had only one or two exposures. They used L.A.Cosmic on each, then combined them with SWarp.

**Use when:**
- An example of choosing the output grid to limit correlated noise.
- An example of handling one or two exposures.

**Do not use for:**
- Proof that this grid removes all correlated noise. The paper gives it as the aim and does not test it in the section read.

## Bayer et al. 2023b: WFC3/UVIS imaging of SDSS J0252+0039

**Canonical BibTeX key:** `Bayer2023b`
**Reference:** MNRAS 523, 1310. DOI 10.1093/mnras/stad1402. https://arxiv.org/abs/1803.05952
**Read:** abstract and section 3 on data.

**Supports:**
- Combines eight dithered F390W exposures with AstroDrizzle, using 0.0396 arcsec pixels and `pixfrac` 1.
- The image keeps the original detector rotation.
- The team compared several drizzle settings, and exposures with and without a charge transfer correction. They kept the default settings and uncorrected exposures.
- The PSF was a Tiny Tim model.

**Use when:**
- A published WFC3/UVIS lens reduction with stated drizzle settings.

**Do not use for:**
- A general reason to skip charge transfer correction. The choice was made for one noise power spectrum analysis.

## See also

- [Correlated noise](./correlated_noise.md) covers the companion paper, Bayer et al. 2023a.
- [Cosmic rays and charge transfer](./cosmic_rays_and_cte.md) and [PSFs](./point_spread_functions.md)
- Entities: [HST ACS](../entities/hst_acs.md), [HST WFC3](../entities/hst_wfc3.md)
- [PyAutoReduce reference](../../core/index.md)
