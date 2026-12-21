---
title: Results summary
covers_through: YYYY-MM-DD
---

# <PROJECT_NAME>: results summary

What was reduced, how good it is, and which file backs each number. Write it so a collaborator or
referee can read it cold: the Publish phase uses it as the release notes.

`covers_through:` is the date of the most recent result included. If the newest journal entry is
later, this file is **stale**.

## Datasets

One row per target: target, instrument and filter, product, pixel scale, number of exposures, star
residual, status.

## How they were reduced

The settings shared by the sample and why they were chosen, the `pyautoreduce` commit, and the
maturity status of this kind of reduction with the date it was read.

## Quality checks

What was inspected and what it showed: stars, noise map, PSF, centring. Name the figure for each.

## Known problems

Targets that were dropped or need care, and what is not yet settled.
