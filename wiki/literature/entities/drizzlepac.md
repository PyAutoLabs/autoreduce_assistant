---
title: DrizzlePac and AstroDrizzle
type: entity
topics: [software, drizzle, hst]
status: drafted
---

# DrizzlePac and AstroDrizzle

DrizzlePac is STScI's software for aligning and combining HST images. AstroDrizzle is its main combination task. It
implements the drizzle method of `FruchterHook2002`. An earlier tool, MultiDrizzle, appears in papers such as
`Koekemoer2007`.

- **Handbook:** <https://hst-docs.stsci.edu/drizzpac> (`Anand2025`)
- **Main settings in the papers:** `pixfrac`, output pixel scale and kernel. See [drizzle](../sources/drizzle.md).
- **Main side effect:** noise shared between neighbouring pixels. See [correlated noise](../sources/correlated_noise.md),
  which also notes an error in an online handbook formula.

> **Background only.** These papers explain methods. They don't show that a reduction works in PyAutoReduce.
> PyAutoReduce's own maturity record (`autoreduce/maturity.yaml`) decides which reductions the assistant supports.
