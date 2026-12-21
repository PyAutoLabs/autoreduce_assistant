---
title: "Sources: Keck adaptive optics imaging"
type: sources
topics: [keck, nirc2, adaptive-optics, psf, distortion]
status: drafted
---

# Sources: Keck adaptive optics imaging

Keck adaptive optics (AO) images can be sharper than HST images, but their PSF is less stable. The camera's geometric
distortion also changed in 2015, so the date of the data matters.

> **Background only.** These papers explain methods. They don't show that a reduction works in PyAutoReduce.
> PyAutoReduce's own maturity record (`autoreduce/maturity.yaml`) decides which reductions the assistant supports.

## Yelda et al. 2010: NIRC2 distortion before 2015

**Canonical BibTeX key:** `Yelda2010`
**Reference:** ApJ 725, 331. DOI 10.1088/0004-637X/725/1/331. https://arxiv.org/abs/1010.0064
**Read:** abstract only.

**Supports:**
- Gives a public distortion model for the NIRC2 narrow camera, built from on-sky measurements.
- On widely dithered images, it made the leftover errors in star separations about three times smaller than earlier models.

**Use when:**
- Citing the distortion solution for NIRC2 narrow data taken before the 2015 realignment.

**Do not use for:**
- Data taken after 13 April 2015.

## Service et al. 2016: NIRC2 distortion after 2015

**Canonical BibTeX key:** `Service2016`
**Reference:** PASP 128, 095004. DOI 10.1088/1538-3873/128/967/095004.
**Read:** abstract only, from the OpenAlex record of the DOI.

**Supports:**
- The AO system and NIRC2 were realigned on 13 April 2015, and the distortion changed significantly.
- The solution made just before the realignment agrees with the older one. The distortion had been stable to about 0.5 mas.
- The new narrow-camera model has a total accuracy of about 1.1 mas.

**Use when:**
- Choosing or citing a NIRC2 distortion solution by date.

**Do not use for:**
- The wide camera, which the abstract does not cover.

## Lagattuta et al. 2012: SHARP I, B1938+666

**Canonical BibTeX key:** `Lagattuta2012`
**Reference:** MNRAS 424, 2800. DOI 10.1111/j.1365-2966.2012.21406.x. https://arxiv.org/abs/1206.1681
**Read:** abstract and the data and PSF passages.

**Supports:**
- Compares Keck AO and HST models of one Einstein ring. For this lens, AO gave tighter constraints.
- The AO PSF changes quickly, and the team could not observe a PSF star at the same time as the lens.
- They modelled the lens with several PSF stars taken at different times. The choice did not significantly change this lens model.

**Use when:**
- Explaining why AO work should compare several PSF stars.

**Do not use for:**
- Assuming the PSF choice never matters. The authors link this result to an extended arc and low dynamic range.

## Chen et al. 2016: SHARP III, PSF from the lens

**Canonical BibTeX key:** `Chen2016`
**Reference:** MNRAS 462, 3457. DOI 10.1093/mnras/stw991. https://arxiv.org/abs/1601.01321
**Read:** abstract only.

**Supports:**
- Recovers an unknown AO PSF from the images of a lensed quasar.
- Blind tests on two mock datasets recovered the key lens parameters.
- For RXJ1131-1231, results agreed with HST within 1 sigma. The time-delay distance constraint was about 50% tighter.
- The method applies to data with several nearby point sources.

**Use when:**
- Explaining PSF reconstruction when no good PSF star exists.

**Do not use for:**
- Lenses without point-like images.
- A claim that a reduction pipeline can do this step alone. Here it is part of the lens modelling.

## See also

- [PSFs](./point_spread_functions.md) for HST and JWST
- Entity: [Keck NIRC2](../entities/keck_nirc2.md)
- [PyAutoReduce reference](../../core/index.md)
