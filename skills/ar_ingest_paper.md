---
name: ar_ingest_paper
description: Add a data-reduction paper (drizzling, PSFs, noise, detectors, calibration) to the literature record from a local PDF or public URL, with verified metadata and only the claims it supports. Writes to the project's own bibliography inside a science project, or to the shared literature wiki here. Not for editing wiki/core.
---

# Adding a paper

The aim is that a later session can cite the paper correctly without reading it again. Record what it supports,
and what it doesn't.

Read [the literature index](../wiki/literature/index.md) first, and follow the rules it points to.

## Ask

- *"Can you give me the PDF or a public link?"*
- *"Do you want claims recorded, or only the reference?"*

## Choose where it goes

- **In a science project** (a repository with its own `project.yaml`): `wiki/project/bibliography.md`. This is
  the default there.
- **In this assistant's repository**, or when the user asks to share it: `wiki/literature/`.

## Add it

1. **Look for it first.** Search `wiki/literature/bibliography/autoreduce_literature.bib` by DOI, arXiv number
   and title. If it's there, reuse its key.
2. **Get the metadata from an authoritative page:** the journal, ADS or arXiv. Leave a field out rather than
   guess it.
3. **Read the parts you will cite.** An abstract isn't enough for a number.
4. **Write a short entry** in the matching page under `wiki/literature/sources/`:

```markdown
## Author Year: short tag

**Canonical BibTeX key:** `AuthorYear`
**Reference:** DOI or arXiv number

**Supports:**
- A claim the paper makes, with its section or table.

**Use when:**
- When this is the right citation.

**Do not use for:**
- A similar claim it doesn't support.
```

5. **Link it** from the concept page it belongs to, and add a line to `wiki/literature/log.md` if there is one.

Don't save the PDF, its path on your computer, or a copied abstract.

## Papers don't set maturity

A published result says what others found with their own reduction. It doesn't show that PyAutoReduce's version
works. If the paper leads to a recommendation, check `autoreduce.maturity()` first and keep the two apart:
*"the paper drizzles this filter; our record says the mosaic failed"*. See
[the maturity record](../wiki/core/concepts/maturity_record.md).

Be careful when copying a paper's settings. Published reductions disagree about drop size and pixel scale
(`autoreduce_workspace:scripts/hst_acs/dials.py`).

## What to check

```bash
python -m autoassistant.literature validate-citations
```

- The command passes. It covers the shared wiki only, so check a project page by eye.
- Every claim is one you found in the paper.
- No local path is in any file.
