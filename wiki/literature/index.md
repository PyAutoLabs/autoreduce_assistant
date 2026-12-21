# Data Reduction Literature Wiki: Index

Start here to find what the literature says about reducing astronomical images. [`AGENTS.md`](./AGENTS.md) explains how
to use and extend these pages. The PyAutoReduce reference is in [`../core/`](../core/index.md).

> **Background only.** These papers explain methods. They don't show that a reduction works in PyAutoReduce.
> PyAutoReduce's own maturity record (`autoreduce/maturity.yaml`) decides which reductions the assistant supports.

## Find a page by question

| Question | Page |
|---|---|
| What does drizzle do? What are `pixfrac` and the output scale? | [Drizzle](./sources/drizzle.md) |
| Why is my measured noise too low? What does a weight map mean? | [Correlated noise](./sources/correlated_noise.md) |
| Can I interlace instead? Is there something better than drizzle? | [Alternatives to drizzle](./sources/alternatives_to_drizzle.md) |
| How do I get a PSF from stars? What is an ePSF? What does STARRED do? | [Point spread functions](./sources/point_spread_functions.md) |
| How are cosmic rays removed? What are the trails on CCD images? | [Cosmic rays and charge transfer](./sources/cosmic_rays_and_cte.md) |
| How did SLACS, BELLS or SL2S reduce their lens images? | [Strong-lens reductions](./sources/strong_lens_reductions.md) |
| How do I handle the PSF and distortion of Keck images? | [Keck adaptive optics](./sources/keck_adaptive_optics.md) |
| Can PyAutoReduce do this reduction? | Not here. Read PyAutoReduce's maturity record, then [`../core/`](../core/index.md). |

## Instruments and software

- [HST ACS/WFC](./entities/hst_acs.md)
- [HST WFC3 (IR and UVIS)](./entities/hst_wfc3.md)
- [Keck NIRC2](./entities/keck_nirc2.md)
- [DrizzlePac and AstroDrizzle](./entities/drizzlepac.md)
- [STARRED](./entities/starred.md)

JWST NIRCam has one PSF paper, on the [PSF page](./sources/point_spread_functions.md). ALMA is not covered.

## References

Full citation details are in [`autoreduce_literature.bib`](./bibliography/autoreduce_literature.bib).
