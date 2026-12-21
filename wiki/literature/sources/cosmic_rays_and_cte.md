---
title: "Sources: cosmic rays and charge transfer"
type: sources
topics: [cosmic-rays, cte, calibration]
status: drafted
---

# Sources: cosmic rays and charge transfer

Two detector effects need care before exposures are combined. Cosmic rays leave sharp false signals. Radiation damage
makes CCDs lose charge during readout, which trails light along the columns. The second effect is called poor charge
transfer efficiency (CTE) or charge transfer inefficiency (CTI).

> **Background only.** These papers explain methods. They don't show that a reduction works in PyAutoReduce.
> PyAutoReduce's own maturity record (`autoreduce/maturity.yaml`) decides which reductions the assistant supports.

## van Dokkum 2001: L.A.Cosmic

**Canonical BibTeX key:** `vanDokkum2001`
**Reference:** PASP 113, 1420. DOI 10.1086/323894. https://arxiv.org/abs/astro-ph/0108003
**Read:** abstract only.

**Supports:**
- Finds cosmic rays in a single exposure from their sharp edges, using a form of Laplacian edge detection.
- It works for cosmic rays of any shape or size.
- It is designed to tell cosmic rays from poorly sampled stars. Examples include HST WFPC2 images.

**Use when:**
- Explaining cosmic-ray rejection when there is only one exposure.

**Do not use for:**
- Claiming it never flags real sources.

## Zhang & Bloom 2020: deepCR

**Canonical BibTeX key:** `ZhangBloom2020`
**Reference:** ApJ 889, 24. DOI 10.3847/1538-4357/ab3fa6. https://arxiv.org/abs/1907.09500
**Read:** abstract only.

**Supports:**
- A neural network that marks cosmic rays and can fill in the affected pixels. It was trained on ACS/WFC images.
- At a 0.5% false-positive rate it found close to 100% of cosmic rays in extragalactic and globular cluster fields.
- In resolved galaxy fields it found 91%. The authors report a clear gain over L.A.Cosmic.

**Use when:**
- Explaining a learned, single-exposure cosmic-ray mask for ACS/WFC.

**Do not use for:**
- Other cameras. The network depends on its training data.

## Chen et al. 2024: deepCR for WFC3/UVIS

**Canonical BibTeX key:** `Chen2024`
**Reference:** ApJ 962, 7. DOI 10.3847/1538-4357/ad1602.
**Read:** abstract only.

**Supports:**
- Trains deepCR without repeated exposures. Cosmic rays from dark frames are added to science images instead.
- Gives a WFC3/UVIS model, trained on Local Group galaxies, that is meant for all UVIS filters.
- Describes how to choose the threshold that turns the network output into a mask.
- In one large survey it added about 7% more good-quality stars.

**Use when:**
- Explaining the WFC3/UVIS deepCR model and why its threshold matters.

**Do not use for:**
- WFC3/IR data.
- Performance on strong lenses, which the abstract does not test.

## Anderson & Bedin 2010: pixel-based CTE correction

**Canonical BibTeX key:** `AndersonBedin2010`
**Reference:** PASP 122, 1035. DOI 10.1086/656399. https://arxiv.org/abs/1007.3987
**Read:** abstract only.

**Supports:**
- Measures ACS/WFC charge trails from warm pixels in 168 dark exposures.
- Inverts a model of the readout to estimate the original pixel values.
- Tests on star images show that the correction restores flux, position and shape.

**Use when:**
- Explaining how a pixel-based CTE correction works on HST CCD data.

**Do not use for:**
- Describing the current STScI pipeline. It has changed since 2010.

## Massey et al. 2010: CTI correction for ACS

**Canonical BibTeX key:** `Massey2010`
**Reference:** MNRAS 401, 371. DOI 10.1111/j.1365-2966.2009.15638.x. https://arxiv.org/abs/0909.0507
**Read:** abstract only.

**Supports:**
- Corrects ACS/WFC images with a physical model that moves trailed electrons back to their original pixels.
- The correction acts on raw data, before other processing.
- On COSMOS images it cut the trails by a factor of about 30, a correction of 97%.
- The authors measure how it changes galaxy brightness, position and shape.

**Use when:**
- Explaining why CTE matters for galaxy shapes and why it is corrected early.

**Do not use for:**
- The size of the CTE effect at other dates. Radiation damage grows with time.

## See also

- [Strong-lens reductions](./strong_lens_reductions.md) shows which cosmic-ray methods lens surveys used.
- [Drizzle](./drizzle.md) covers cosmic-ray rejection from a stack of exposures.
- Entities: [HST ACS](../entities/hst_acs.md), [HST WFC3](../entities/hst_wfc3.md)
- [PyAutoReduce reference](../../core/index.md)
