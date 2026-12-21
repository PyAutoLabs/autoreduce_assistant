---
name: ar_reduce_target
description: Reduce archive exposures of one target (Hubble, JWST, Keck) into a dataset for lens or galaxy modelling, with TargetSpec and reduce_target. Checks how far that reduction is proven, writes a script in scripts/, and says what to inspect afterwards. Not for judging a dataset that already exists (ar_read_dataset_record).
---

# Reducing a target

You describe the target, make one call, and get a folder with an image, a noise map and a PSF. Those last two
decide whether a lens model can be trusted, so most of the work is checking them afterwards.

## First, check the maturity record

Before you suggest any settings, find out how far this kind of reduction is proven:

```python
import autoreduce

for row in autoreduce.maturity(instrument="hst_acs"):  # the record's name, not TargetSpec's
    print(row.filter, row.product, "| stars:", row.bar1_stars.label, "| lensing:", row.bar2_lensing.label)
    print("   ", row.bar1_stars.note)
```

Tell the user the status in plain words before you write a script. If the row has failed, don't recommend it
for modelling. If it is unresearched, say that nobody has checked it. The meanings and two naming traps are in
[the maturity record](../wiki/core/concepts/maturity_record.md).

If a published skill covers the user's instrument, filter and product, use that instead. See the
[index](./README.md).

## Ask

- *"What are the target's RA and Dec, instrument and filter?"*
- *"Do you know the proposal ID?"* Without one, every matching exposure at that position is used.
- *"Is this for modelling, or to look at?"* For modelling, settle the mosaic or exposures question first with
  [`ar_choose_product`](./ar_choose_product.md).

A first run downloads data and can take from ten minutes to an hour
(`autoreduce_workspace:scripts/start_here.py`). Ask before you start it.

## Write the script

Save this in `scripts/` and adapt it. It shows how the call works. It doesn't mean this reduction has
passed: the maturity record says that. The values are the ACS example in
`autoreduce_workspace:scripts/hst_acs/start_here.py`.

```python
"""
Reduce: SLACS J0008-0004 in HST ACS F814W
=========================================

Turn four archive exposures into a modelling dataset, and test the PSF on the field's own stars.

__Contents__

- **Target:** What to reduce, and the settings.
- **Reduce:** Download, align, combine, and make the noise map and PSF.
- **Checks:** The numbers to read first.
"""
from pathlib import Path

from autoreduce import TargetSpec, reduce_target

ROOT = Path(__file__).resolve().parents[1]

"""
__Target__

The output pixel scale is written out so the script says what was made. It is the ACS default.
`validate_exposures=True` tests the PSF on the exposures as well as the mosaic
(`PyAutoReduce:autoreduce/target.py`).
"""
spec = TargetSpec(
    name="slacs0008-0004",
    ra=2.012333,
    dec=-0.068944,
    instrument="acs_wfc",
    filter_name="F814W",
    proposal_ids=("10886",),
    final_scale=0.05,
    validate_exposures=True,
)

"""
__Reduce__

Both paths must be absolute. Downloads are kept in the cache, so a second run is faster.
"""
record = reduce_target(spec, cache_root=ROOT / "cache", output_root=ROOT / "output")

"""
__Checks__

Open `reduction.png` and `reduction.md` in the output folder, then read these.
"""
print("Written to:", ROOT / "output" / spec.name)
print("Exposures combined:", record["drizzle"]["n_exposures"])
print("Weight uniformity:", record["drizzle"]["weight_uniformity_cutout"])
print("Light centre:", record["centring"])
```

## Settings

Keep the defaults unless you have a reason you can state. Each default was chosen for lens modelling
(`PyAutoReduce:docs/design/hst_acs_pipeline.md`).

- **`instrument`** takes detector names: `acs_wfc`, `wfc3_ir`, `wfc3_uvis`, `nircam_sw`, `nircam_lw`,
  `nirc2_narrow`.
- **`final_scale`**: set it explicitly. `cutout_shape` counts output pixels, so the area on the sky changes
  with it.
- **`frame_products=True`** also packages each exposure. On ACS and WFC3/UVIS it needs the `frames` extra.
- **`psf_backend`, `cr_method`, `noise_calibration`**: leave unset.

`autoreduce_workspace:scripts/guides/target_spec.py` walks through every setting.

## Traps

- **Run one reduction at a time against a cache.** Drizzling changes the cached exposures' headers and flags.
  For parallel runs, give each its own `cache_root`.
- **Driving the stages yourself?** Call `configure_environment` from
  `PyAutoReduce:autoreduce/acquire/crds.py` before anything imports drizzlepac. Otherwise it can't find
  the calibration files. `reduce_target` does this for you.
- **An error is doing its job.** Too few stars, too little blank sky or a hole near the lens stops the run.
  Read the message, and don't work around it silently. The `work/` folder is kept when a run fails.

## What to check

1. The number of exposures is what you expected.
2. The report's warnings, read one by one, with [`ar_read_dataset_record`](./ar_read_dataset_record.md).
3. The PSF on stars, with [`ar_judge_psf`](./ar_judge_psf.md).
4. The noise map, with [`ar_calibrate_noise`](./ar_calibrate_noise.md).
5. The lens is at the centre, with [`ar_check_centring_and_frame`](./ar_check_centring_and_frame.md).

A clean run is not proof that the reduction is good enough. Repeat the maturity status when you hand over the
dataset.

## Further reading

- **Map of instruments:** [start_here.py](https://github.com/PyAutoLabs/autoreduce_workspace/blob/main/scripts/start_here.py).
- **One stage at a time:** [step_by_step.py](https://github.com/PyAutoLabs/autoreduce_workspace/blob/main/scripts/hst_acs/step_by_step.py).
