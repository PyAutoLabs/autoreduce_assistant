---
name: ar_read_dataset_record
description: Read the record of a dataset made by PyAutoReduce (reduction.png, reduction.md, reduction.json) and explain how it was made, what its warnings mean and whether it is fit for modelling. Use when a user has a reduced folder, finds an old dataset, or asks "can I trust this data?". Not for running a reduction.
---

# Reading a dataset's record

Every dataset carries its own history. Read it before you model anything.

## First, check the maturity record

`reduction.md` opens with how far this kind of reduction was proven *when it was made*. Read the live record
too, because it may have moved:

```python
import autoreduce

for row in autoreduce.maturity(instrument="hst_wfc3_ir"):
    print(row.filter, row.product, "| stars:", row.bar1_stars.label, "| lensing:", row.bar2_lensing.label)
```

Match the product. The status in `reduction.md` is about the mosaic; the one in `frames/reduction.md` is about
the individual exposures. A frame report written before 2026-12-21 gives no status, so look up the `exposures`
row yourself. The two can have opposite verdicts: an F160W folder whose mosaic report says "failed" can hold
good individual exposures.

## Look first, then read

1. **`reduction.png`**: is the lens centred and undamaged? Do the star residuals look like noise? Does blank
   sky match the noise map?
2. **`reduction.md`**: read the maturity section, "At a glance", the settings that differ from the defaults,
   and every warning.
3. **`reduction.json`**: use it when you need a number.

If the first two are missing, make them without reducing again:

```python
import autoreduce

written = autoreduce.report("/absolute/path/to/output/my_target")
print(written)
```

This replaces any `reduction.png` and `reduction.md` already there.

## Print the numbers that matter

Older records lack some blocks, so read with `.get`:

```python
import json
from pathlib import Path

folder = Path("/absolute/path/to/output/my_target")
record = json.loads((folder / "reduction.json").read_text())

target = record.get("target", {})
drizzle = record.get("drizzle", {})
validation = record.get("validation", {})
summary = validation.get("aliasing", {}).get("summary", {})

print("Settings:", {key: target.get(key) for key in (
    "instrument", "filter_name", "final_scale", "final_pixfrac", "psf_backend", "cr_method", "noise_calibration")})
print("Scale chosen by:", record.get("final_scale_source"), "| PSF by:", record.get("psf_backend_source"))
print("Exposures:", drizzle.get("n_exposures"))
print("Coverage over the cutout:", drizzle.get("weight_uniformity_cutout"))
print("Coverage near the lens:", drizzle.get("local_weight_deficit"))
print("Centring:", record.get("centring"))
print("Noise:", {key: record.get("noise", {}).get(key) for key in ("mode", "background_scale")})
print("Pixels per FWHM:", validation.get("pixels_per_fwhm", {}).get("native"))
print("Stars, exposures against mosaic:", summary.get("common"))
print("Bad pixels:", record.get("bad_pixel_policy"))
print("Frame:", record.get("sky_frame", {}).get("orientation"), record.get("sky_frame", {}).get("conforms"))
print("Software:", record.get("software"))
```

## What each number tells you

- **`final_scale_source`** is `adapter` for the instrument's default and `user` for a choice. If it is missing,
  check the scale yourself.
- **`weight_uniformity_cutout`**: how even the coverage is. Above its limit of 0.2, raise `final_pixfrac`.
- **`local_weight_deficit`**: thin lines of coverage within 1.5" of the lens. When `acceptable` is false, a
  stripe with fewer exposures runs through the lens. The noise map already allows for it, so the dataset is
  usable, but tell the user. This happens in two of three SLACS F814W fields
  (`PyAutoReduce:docs/design/hst_acs_pipeline.md`).
- **`validation`**: go to [`ar_judge_psf`](./ar_judge_psf.md). "Skipped" means not tested, not passed.
- **`noise.mode`**: `ivm_times_r` marks an older map, about 23% too high on ACS. See
  [`ar_calibrate_noise`](./ar_calibrate_noise.md).
- **`software`**: the version and commit. A warning about uncommitted changes means the commit alone doesn't
  identify the code.

## No record at all

The dataset was made by other software. Its frame, noise recipe and PSF are all unknown. Use it as a
cross-check, not a reference, until you have tested each one. Start with
[`ar_check_centring_and_frame`](./ar_check_centring_and_frame.md).

## What to check

- You read the live maturity row for the right product.
- You explained every warning, or said you couldn't.
- You separated "tested and good" from "not tested".

What each file holds is in [outputs and frames](../wiki/core/concepts/outputs_and_frames.md). The full tour is
[output_contract.py](https://github.com/PyAutoLabs/autoreduce_workspace/blob/main/scripts/guides/output_contract.py).
