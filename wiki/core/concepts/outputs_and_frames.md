---
title: Outputs and frames
sources:
  - project: PyAutoReduce
    paths:
      - docs/design/fits_contract.md
      - docs/design/hst_acs_pipeline.md
      - autoreduce/package/centring.py
    pinned_commit: d52ceda7bbc3b0e04877fe4a01ba906a2af21ada
  - project: autoreduce_workspace
    paths:
      - scripts/guides/output_contract.py
      - scripts/guides/fits_contract.py
    pinned_commit: b0e6a33d15c8c2e8ea7adb0417d1cc157542c04f
last_updated: 2026-12-21
content_sha256: 0b110ae8da6525c6e3f18eeea3e0069cfb1df619411033aac52e803da7ce6de7
---

# Outputs and frames

## What a reduction writes

Each target gets one folder. Two files are for you to open:

- `reduction.png`: the data, noise map, weight map, PSF and star tests on one sheet.
- `reduction.md`: how the dataset was made, starting with how far this kind of reduction is proven.

The rest is for code (`autoreduce_workspace:scripts/guides/output_contract.py`):

| File | Content |
|---|---|
| `data.fits` | The image. Electrons per second for Hubble and Keck, MJy/sr for JWST. |
| `noise_map.fits` | The noise in each pixel. |
| `psf.fits` | 21 x 21 PSF for a lens model. |
| `psf_full.fits` | 61 x 61 PSF with the wings, for bright point sources. |
| `weight.fits` | Exposure coverage. A model fit does not need it. |
| `reduction.json` | Every setting, measurement and software version. |
| `frames/` | The individual exposures, when `frame_products=True`. |

ALMA writes visibilities instead of an image.

**Bad pixels need no mask file.** Their data are 0 and their noise is 1e8, so a fit ignores them. In a mosaic
only isolated pixels may be handled this way, never more than 0.5% of the cutout and never within 1.5" of the
target. Anything worse stops the reduction (same guide).

## Which way up

**Mosaics are north up, east left**, with a full WCS (`PyAutoReduce:docs/design/fits_contract.md`).
PyAutoArray's default load, `orientation="wcs"`, reads them that way.

**Individual exposures keep the detector's frame.** They are rotated and may be flipped. The default load
refuses them on purpose. Load them with `orientation="native"`, and take a pixel scale *for each axis* from
`frames/manifest.json`. Angles from a model of them are not measured from north.

**Exposure pixels are not square.** Using one scale puts F160W positions out by up to 0.144" within 2.5" of
the lens. A scale per axis brings that down to 0.007". On ACS the pixels are also skewed, so a scale per axis
still leaves up to 0.119" (`PyAutoReduce:docs/design/fits_contract.md`). That is why F814W exposures can't be
modelled reliably yet.

**Two exceptions.** Keck NIRC2 mosaics and SDSS cutouts are not north up. The contract page explains both.

## Where the lens is

The cutout is centred on the RA and Dec you give, and modelling usually assumes the lens is at (0, 0).
Catalogue positions can be a few tenths of an arcsecond off the light
(`PyAutoReduce:autoreduce/package/centring.py`). Every reduction measures the light's centre, records it under
`centring`, and warns above 0.1" or one output pixel, whichever is larger. `recentre="light"` makes the
products at the measured centre. Up to half a pixel per axis remains, because the mosaic is not drizzled again
(`PyAutoReduce:docs/design/hst_acs_pipeline.md`).

## Older datasets are in other frames

Datasets made before PyAutoReduce are not in this frame, and their headers often don't say so
(`PyAutoReduce:docs/design/fits_contract.md`):

- **Legacy SLACS** images are `np.rot90(north_up, 3)` plus a shift of 1 to 3 pixels, comparing the arrays as
  stored on disk.
- **The legacy F160W** image is flipped and rotated by an angle that is not a multiple of 90 degrees.

So a fit to a legacy dataset and a fit to a new one give rotated shears and moved subhalo positions. That is
the frame, not a discovery.

## See also

- [`ar_read_dataset_record`](../../../skills/ar_read_dataset_record.md): read a dataset's record.
- [`ar_check_centring_and_frame`](../../../skills/ar_check_centring_and_frame.md): check both on real data.
