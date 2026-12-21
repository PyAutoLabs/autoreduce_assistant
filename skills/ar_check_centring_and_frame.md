---
name: ar_check_centring_and_frame
description: Check that a dataset is centred on the lens light and that you know which way up it is, before modelling or comparing fits. Covers recentre="light", north-up mosaics, detector-frame exposures, and older datasets rotated by 90 degrees. Use when a lens is off centre, angles disagree between fits, or a FITS file won't load north up.
---

# Checking the centre and the frame

Two quiet mistakes cost a lot of modelling time. The lens isn't where the model assumes, or the image isn't the
way up you think. Both take a minute to check.

[Outputs and frames](../wiki/core/concepts/outputs_and_frames.md) has the background.

## If you may reduce again, check the maturity record

```python
import autoreduce

for row in autoreduce.maturity(instrument="hst_acs"):
    print(row.filter, row.product, "| stars:", row.bar1_stars.label, "| lensing:", row.bar2_lensing.label)
```

Fixing the centre can mean a new reduction. Say how far that kind is proven before you suggest one.

## Is the lens at the centre?

Lens models usually put the mask, the finer sampling and the prior on the light's centre at (0, 0). Check the
light itself, not just the coordinates you typed in.

```python
import json
from pathlib import Path

folder = Path("/absolute/path/to/output/my_target")
centring = json.loads((folder / "reduction.json").read_text()).get("centring", {})

print("Trusted:", centring.get("trusted"), centring.get("reason", ""))
print("Light to the cutout's centre:", centring.get("offset_arcsec"), "arcsec")
print("In pixels (y, x):", centring.get("offset_px_yx"))
print("Products made at:", centring.get("product_radec"))
```

Then open `reduction.png` and look. The measurement finds the brightest light within 0.5", and it can't tell a
lens from a brighter arc (`PyAutoReduce:docs/design/hst_acs_pipeline.md`).

If the offset is large, or your prior on the centre is tighter than the offset, choose one:

- **Move the model.** Centre the mask and priors on the measured position. Nothing is reduced again.
- **Move the products.** Set `recentre="light"` (Hubble and JWST) and reduce again:

```python
from autoreduce import TargetSpec

spec = TargetSpec(
    name="my_target_recentred",
    ra=217.517083,
    dec=41.099194,
    instrument="acs_wfc",
    filter_name="F814W",
    recentre="light",
)
```

If the measurement isn't trusted, `recentre="light"` leaves the products where they were and records why. Up to
half a pixel per axis remains either way.

## Which way up is it?

```python
import json
from pathlib import Path

folder = Path("/absolute/path/to/output/my_target")
frame = json.loads((folder / "reduction.json").read_text()).get("sky_frame", {})
print(frame.get("orientation"), "| conforms:", frame.get("conforms"))
```

| Data | Frame | Load with |
|---|---|---|
| Hubble or JWST mosaic | North up, east left | `orientation="wcs"` (the default) |
| Individual exposures | Detector frame | `orientation="native"`, a pixel scale per axis |
| Keck NIRC2 mosaic | Detector frame | `orientation="native"` |
| A PSF loaded on its own | Same rows as its data | `orientation="native"` |

If the default load refuses a file, don't force it. The refusal means the image isn't north up
(`PyAutoReduce:docs/design/fits_contract.md`).

## Older datasets: the 90-degree trap

SLACS datasets made before PyAutoReduce are rotated: on disk they are `np.rot90(north_up, 3)`, with a shift of
1 to 3 pixels (`PyAutoReduce:docs/design/fits_contract.md`). Stripped headers mean nothing warns you.

To find out, compare against a PyAutoReduce mosaic of the same lens in the same filter. Read both files the
same way, and cut them to the same square shape:

```python
import numpy as np


def quarter_turns(old, north_up):
    """The k for which `old` is `np.rot90(north_up, k)`, with the score of each k."""
    reference = np.fft.fft2(north_up - np.median(north_up))
    scores = []
    for k in range(4):
        candidate = np.rot90(old, -k)
        spectrum = reference * np.conj(np.fft.fft2(candidate - np.median(candidate)))
        scores.append(float(np.abs(np.fft.ifft2(spectrum)).max()))
    return int(np.argmax(scores)), scores
```

- **Check the winner is clear.** A round lens scores almost the same at every angle, so include an arc or a
  neighbour in the cutout. This test doesn't try mirrored images either.
- **Turn the array back** with `np.rot90(old, -k)`. That's safer than converting coordinates by hand, because
  the signs depend on how each file was loaded. Turn the noise map and PSF too, then confirm with a source
  whose position you know.
- **The legacy F160W image isn't a quarter turn.** It is flipped and at a free angle, so this test won't find
  it.

If shear angles or subhalo positions disagree between an old fit and a new one, check the frames before
anything else.

## What to check

- The light's offset, in arcseconds, and that you looked at the image.
- The frame of *every* file you load: data, noise map and PSF.
- Before comparing two fits, that both are in the same frame.

## Further reading

- [fits_contract.py](https://github.com/PyAutoLabs/autoreduce_workspace/blob/main/scripts/guides/fits_contract.py):
  frames and loading, with a check on a known source.
