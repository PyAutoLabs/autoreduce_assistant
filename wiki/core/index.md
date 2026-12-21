---
title: Core wiki
sources: []
last_updated: 2026-12-21
---

# Core wiki

What you need to know to judge a reduction made with PyAutoReduce, one page per idea.

- [The maturity record](./concepts/maturity_record.md): how far each reduction has been proven, and by
  whom. **Read this before you recommend any reduction.**
- [Undersampling and drizzling](./concepts/undersampling_and_drizzling.md): pixels per FWHM, and why some
  data should not be combined into one image.
- [Noise in drizzled images](./concepts/drizzled_noise.md): correlated noise, and how the noise map is
  measured.
- [PSF routes](./concepts/psf_routes.md): the STScI library PSF, field-star PSFs, and how to test them.
- [Outputs and frames](./concepts/outputs_and_frames.md): the files a reduction writes, which way up they
  are, and what older datasets do instead.

The papers behind these ideas are in the [literature wiki](../literature/index.md).

## Where the facts come from

The write-ups in `autoreduce_workspace:scripts/` are the main source, and they show their evidence.
Start with `autoreduce_workspace:scripts/start_here.py`. The design of each stage is in
`PyAutoReduce:docs/design/hst_acs_pipeline.md`, with one page per other instrument beside it.

If a page here disagrees with the installed package, the package is right. Its maturity record is the last
word on what has been proven.
