---
title: "Sources: point spread functions"
type: sources
topics: [psf, epsf, undersampling, starred]
status: drafted
---

# Sources: point spread functions

Many space cameras have pixels that are large compared with the PSF, so one star does not show the PSF's true shape.
The effective PSF (ePSF) solves this by combining many stars at different positions within a pixel. The papers below
cover the idea, the STScI libraries built on it, and newer tools that build a PSF from stars.

> **Background only.** These papers explain methods. They don't show that a reduction works in PyAutoReduce.
> PyAutoReduce's own maturity record (`autoreduce/maturity.yaml`) decides which reductions the assistant supports.

## Anderson & King 2000: the effective PSF

**Canonical BibTeX key:** `AndersonKing2000`
**Reference:** PASP 112, 1360. DOI 10.1086/316632. https://arxiv.org/abs/astro-ph/0006325
**Read:** abstract only.

**Supports:**
- In undersampled images, a poor PSF gives systematic errors in star positions.
- The ePSF is the PSF as the pixels record it. It holds what is needed to measure positions and brightnesses.
- It can be built from dithered exposures of a rich star field by alternating between the PSF and the star positions.
- For WFPC2 this gave about 0.02 pixel precision for a reasonably bright star in one image.

**Use when:**
- Explaining what an ePSF is and why dithers help to build one.

**Do not use for:**
- Quoting its precision for other cameras.

## Anderson & King 2006: the ACS/WFC PSF library

**Canonical BibTeX key:** `AndersonKing2006`
**Reference:** STScI ACS ISR 2006-01. The report URL is in the .bib entry.
**Read:** abstract and introduction.

**Supports:**
- Provides ePSFs for F606W and five other ACS/WFC filters, on a 9 x 10 grid across the detector.
- Fitting well-exposed stars gives about 0.01 mag and 0.01 pixel accuracy.
- PSF changes over time come mainly from focus. One perturbation per image can describe them.
- The PSFs are for calibrated `flt` images that have not been resampled. Fitting single-exposure `drz` images can give errors up to 0.05 pixel or 0.05 mag.

**Use when:**
- Explaining the library PSFs, or why they belong to undrizzled frames.

**Do not use for:**
- Using a library ePSF directly as the PSF of a drizzled mosaic.

## Bellini et al. 2018: ACS PSFs that follow focus

**Canonical BibTeX key:** `Bellini2018`
**Reference:** STScI ACS/WFC ISR 2018-08. The report URL is in the .bib entry.
**Read:** abstract and introduction.

**Supports:**
- Telescope focus changes, mostly from uneven heating by the Sun, alter the ACS/WFC PSF. The light in the core changes by up to 5%.
- Correcting a library PSF image by image needs many bright, isolated stars.
- The report builds F606W and F814W models that vary with focus. They beat the static library, most clearly at extreme focus.
- The new models give results similar to per-image correction, without needing a crowded star field.

**Use when:**
- Choosing a PSF approach for ACS fields with few stars.

**Do not use for:**
- Filters other than F606W and F814W, which this report does not cover.

## Anderson 2016: the WFC3/IR PSF library

**Canonical BibTeX key:** `Anderson2016`
**Reference:** STScI WFC3 ISR 2016-12. The report URL is in the .bib entry.
**Read:** abstract, introduction and the model description.

**Supports:**
- The WFC3/IR PSF is severely undersampled, which complicates work on stars and barely resolved objects.
- Gives ePSFs for F105W, F110W, F125W, F140W and F160W.
- Each model has four samples per detector pixel and varies over a 3 x 3 grid of positions.
- Input pixels land irregularly on a drizzled grid. That makes point-source analysis of AstroDrizzle stacks difficult.

**Use when:**
- Explaining the STScI WFC3/IR PSFs and the case for fitting individual exposures.

**Do not use for:**
- Focus-dependent PSFs. The library in this report is one model per filter.

## Michalewicz et al. 2023: the STARRED software

**Canonical BibTeX key:** `Michalewicz2023`
**Reference:** JOSS 8, 5340. DOI 10.21105/joss.05340. https://arxiv.org/abs/2305.18526
**Read:** abstract only.

**Supports:**
- STARRED is a Python package that first builds a PSF from stars and then deconvolves the image.
- It uses starlets, a type of wavelet, to keep the solution stable.
- It models point sources and extended light separately. It aims for a sharper image, not one with the PSF fully removed.

**Use when:**
- Citing the STARRED software.

**Do not use for:**
- Evidence of its accuracy. Use Millon et al. 2024.

## Millon et al. 2024: the STARRED method and tests

**Canonical BibTeX key:** `Millon2024`
**Reference:** AJ 168, 55. DOI 10.3847/1538-3881/ad4da7. https://arxiv.org/abs/2402.08725
**Read:** abstract, the PSF method and the PSF comparison (section 3).

**Supports:**
- The PSF is an analytic Moffat profile plus a grid of pixels, fitted to stars at different sub-pixel positions.
- In a simulated HST-like test with six very bright stars, STARRED recovered the PSF better than PSFr and photutils, by factors of 3.3 and 4.5.
- Building the PSF at the original pixel size biased the photometry low by 3 to 11%. A finer PSF grid removed most of this at high signal-to-noise.
- At low signal-to-noise, too fine a PSF grid makes the reconstruction fail.
- The noise is assumed to be uncorrelated between pixels. The authors say a full covariance could be used instead.

**Use when:**
- Explaining how STARRED builds a PSF, and how it depends on star brightness and sampling.

**Do not use for:**
- Claiming the same gain on real or drizzled data. The test stars shared one identical PSF, and drizzled images break the default noise assumption.

## Zhuang et al. 2024: NIRCam PSFs in COSMOS-Web

**Canonical BibTeX key:** `Zhuang2024`
**Reference:** ApJ 962, 93. DOI 10.3847/1538-4357/ad1517.
**Read:** abstract only.

**Supports:**
- Describes a reduction and PSF models for the public COSMOS-Web NIRCam imaging available up to June 2023.
- The NIRCam PSF varies over short times and across the field, at random, in F115W, F150W, F277W and F444W.
- With these PSFs, host galaxies were detected in 142 of 143 X-ray-selected active galaxies.

**Use when:**
- Explaining why one fixed NIRCam PSF may not be enough.

**Do not use for:**
- HST PSFs, or a claim that PyAutoReduce supports NIRCam.

## See also

- [Drizzle](./drizzle.md) covers Rhodes et al. 2007 on PSF aliasing and focus.
- [Keck adaptive optics](./keck_adaptive_optics.md) covers PSFs that change quickly.
- Entities: [HST ACS](../entities/hst_acs.md), [HST WFC3](../entities/hst_wfc3.md), [STARRED](../entities/starred.md)
- [PyAutoReduce reference](../../core/index.md)
