---
title: The maturity record
sources:
  - project: PyAutoReduce
    paths:
      - autoreduce/maturity.yaml
      - autoreduce/maturity.py
      - docs/maturity/README.md
    pinned_commit: d52ceda7bbc3b0e04877fe4a01ba906a2af21ada
last_updated: 2026-12-21
content_sha256: 05f7185238ba5116c4618f11d77186c696d4fc5ea7a7fb156a9817ce7bbcbf28
---

# The maturity record

PyAutoReduce can reduce data from many instruments. Only some of those reductions have been shown to be good
enough for science. The maturity record says which. It is one file, `PyAutoReduce:autoreduce/maturity.yaml`,
and it ships with the package.

## Read it live

```python
import autoreduce

for row in autoreduce.maturity():
    print(row.instrument, row.filter, row.product,
          "| stars:", row.bar1_stars.label, "| lensing:", row.bar2_lensing.label)
```

Do this every time. Don't quote a status from memory or from a wiki page, including this one, because rows
change. `row.bar1_stars.note` and `row.bar1_stars.evidence` give the reason and a link.

## Rows and bars

A row is one instrument, one filter and one product. The product is `mosaic` (the exposures combined into one
image) or `exposures` (each exposure kept separate). Each row has two bars:

- **Stars** (`bar1_stars`): the reduction leaves small residuals on stars or other objects.
- **Lensing** (`bar2_lensing`): the dataset has been used successfully in PyAutoLens and passes lensing
  metrics.

A bar has one of four statuses (`PyAutoReduce:docs/maturity/README.md`):

| Status | What to tell the user |
|---|---|
| `passed` | It meets the bar, and a script in autoreduce_workspace reproduces the result. |
| `in_research` | There is evidence, but not enough yet. Say what is missing. |
| `failed` | It was tested and is not good enough. Don't recommend it for modelling. |
| `unresearched` | Nobody has checked it. The code runs, but the user must check the result. |

The two bars are separate. A pass on stars says nothing about lens models.

## Two traps

- **The names differ.** The record uses folder names such as `hst_acs`, while `TargetSpec` uses detector
  names such as `acs_wfc`. The map is `MATURITY_INSTRUMENT` in `PyAutoReduce:autoreduce/report/text.py`.
- **Some rows cover every filter.** Their filter is the word `any`, so asking for a specific filter returns an
  empty list. An empty list means "ask again by instrument", not "no problem". If there is still no row for
  the filter and product, call it unresearched.

## Who decides

A person decides every verdict, from the evidence (`PyAutoReduce:docs/maturity/README.md`). A good result in
one session is not a pass. Never tell a user that a row has passed because their own run looked good. Offer to
help them write up the evidence instead.

Each ruled row has a decision page, such as `PyAutoReduce:docs/maturity/hst_wfc3_ir_F160W_exposures.md`. It
gives the evidence and says what would move the row.

## How skills use it

A skill for one instrument, filter and product names the bar it needs in its frontmatter
(`requires_maturity`). It is published only while that bar has passed. General skills are always published,
and check the record as their first step.
