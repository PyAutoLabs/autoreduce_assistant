---
name: ar_judge_psf
description: Judge whether a dataset's PSF is good enough to model with, using the star tests PyAutoReduce records (held-out stars, exposures against mosaic), and choose between the library, field-star and STARRED routes. Use for "is my PSF good?", residuals in a lens core, or a choice of psf_backend. Not for rebuilding a PSF from a lensed quasar.
---

# Judging a PSF

A PSF error leaves residuals where the lensing signal is: on the arcs and in the lens core. Test the PSF on
stars before you fit a lens with it. A star is a point of light, so if the PSF is right, only noise remains.

Read [PSF routes](../wiki/core/concepts/psf_routes.md) for the background.

## First, check the maturity record

```python
import autoreduce

for row in autoreduce.maturity(instrument="hst_acs", filter="F814W"):
    print(row.product, "| stars:", row.bar1_stars.label, "|", row.bar1_stars.note)
```

The stars bar is this question, already answered for some filters and products. If it has failed, changing the
PSF is unlikely to rescue the product. Don't suggest another reduction without saying what the record says.

## Read the star tests

```python
import json
from pathlib import Path

folder = Path("/absolute/path/to/output/my_target")
validation = json.loads((folder / "reduction.json").read_text()).get("validation", {})

heldout = validation.get("heldout_chi2", {})
if "summary" in heldout:
    summary = heldout["summary"]
    print("Really held out:", summary.get("held_out"), "|", summary.get("psf"))
    print("Bright held-out stars, reduced chi-squared:", summary["chi2_nu_bright_half"]["median"])
else:
    print("Held-out test:", heldout.get("skipped", "not recorded"))

common = validation.get("aliasing", {}).get("summary", {}).get("common", {})
if common.get("n_common"):
    print("Stars on both products:", common["n_common"])
    print(f"Exposures: {100 * common['exposures']['core_rms_frac']:.2f}% of peak")
    print(f"Mosaic:    {100 * common['drizzle']['core_rms_frac']:.2f}% of peak")
else:
    print("Exposure test:", common.get("skipped", "no star bright enough on both"))
```

If the exposure test was skipped, the reduction was run without `validate_exposures=True`. Offer to run it
again with that set. It reuses the downloaded exposures.

## What the results mean

| You see | It means | Do this |
|---|---|---|
| Exposures near 1%, mosaic similar | The PSF is sound on both | Go on |
| Exposures near 1%, mosaic much worse | The PSF model is fine. The mosaic, or its single PSF, is not | [`ar_choose_product`](./ar_choose_product.md) |
| Both bad | The PSF is wrong, or the "stars" are compact galaxies | Look at the stamps in `reduction.png` |
| Few or no stars | Not tested | Say so, and lean on the maturity record |

"Near 1%" is how the tested fields behave (`autoreduce_workspace:scripts/hst_wfc3_ir/start_here.py`). It isn't
a pass mark.

Be careful with four things:

- **Look at the stars.** Compact galaxies slip into star lists, and the PSF misses them badly. One bad source
  can set a small sample's median.
- **`held_out: false` is a weaker test.** The PSF had already seen those stars.
- **Compare chi-squared only on the same data and noise map.** Change either and the number changes for
  reasons that aren't the PSF. On a mosaic, a value under 1 isn't proof of a good fit
  ([why](../wiki/core/concepts/drizzled_noise.md)).
- **Don't compare `fwhm_pix` between routes.** Each measures the width differently.

## Choosing a route

For Hubble, leave `psf_backend` unset. You get the STScI library PSF, which beat the field-star PSF on
held-out stars in all three F814W fields tested (`PyAutoReduce:docs/maturity/psf_default_hst.md`).

- **`"epsf"`** builds a PSF from the field's stars. Use it as a comparison. Don't use it for WFC3/IR
  exposures, where it typically misses stars by more than half their peak
  (`autoreduce_workspace:scripts/hst_wfc3_ir/start_here.py`).
- **`"starred"`** suits well sampled, crowded or star-poor fields. It broadens undersampled PSFs
  (`autoreduce_workspace:scripts/hst_acs/psf.py`). Its quality varies from field to field, so test it on
  stars every time.
- **WFC3/UVIS** uses the library PSF by decision. No UVIS data were in the test. Say so.

To compare two routes, change only `psf_backend` and give each run its own `name`. Judge them on the same
held-out stars before you fit a lens. The star test is quick, and a lens fit is not.

## The PSF belongs to one place

A mosaic's PSF is made at the lens, and it is less accurate elsewhere. On F814W, bright stars across the field
are missed by about 2.7% of their peak. Treat lens-core residuals of that size as the PSF
(`autoreduce_workspace:scripts/hst_acs/start_here.py`).

If a science result matters, repeat the fit with a second PSF. In one lens, a change of PSF moved the mass
slope by about two sigma (`PyAutoReduce:docs/maturity/hst_acs_F814W_mosaic.md`).

## What to check

- You read the maturity row and the dataset's own star tests.
- You looked at the star stamps, not just the medians.
- You said how many stars the verdict rests on, and what wasn't tested.
- You kept "good on stars" apart from "good in a lens model".

## Further reading

- [psf.py](https://github.com/PyAutoLabs/autoreduce_workspace/blob/main/scripts/hst_acs/psf.py): how each PSF
  is made.
- [exposure_stars.py](https://github.com/PyAutoLabs/autoreduce_workspace/blob/main/scripts/hst_wfc3_ir/exposure_stars.py):
  a full star test, with the checks that each source is a star.
