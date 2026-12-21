# PyAutoReduce Assistant: Literature Wiki

This sub-wiki holds what published papers say about reducing astronomical images. Read it at query time. Task steps are
in [`../../skills/`](../../skills/). The PyAutoReduce reference is in [`../core/`](../core/index.md).

## What this wiki can and cannot decide

The literature is background. A paper can explain a method or give an example. It cannot show that PyAutoReduce
supports a reduction. That comes only from PyAutoReduce's maturity record, `autoreduce/maturity.yaml`, which you can read
with `autoreduce.maturity(instrument=...)`. If a paper and the record point different ways, follow the record and say so.

## Layout

```
wiki/literature/
├── AGENTS.md      # this file: rules for using and extending the wiki
├── README.md      # short introduction
├── index.md       # routes a question to a page
├── log.md         # what was added and when (append only)
├── sources/       # one page per topic, one section per paper
├── entities/      # short pages on instruments and software
└── bibliography/  # the .bib, the alias map and their rules
```

There is no `concepts/` folder. PyAutoReduce concepts belong in [`../core/`](../core/index.md).

## Using it

1. Start at [`index.md`](./index.md) and open one matching page.
2. Read the paper's **Supports** and **Do not use for** lists before citing it.
3. Check its **Read** line. If it says "abstract only", don't claim detail beyond the bullets. Open the paper first.
4. Cite as `Author Year`, using a key in
   [`bibliography/autoreduce_literature.bib`](./bibliography/autoreduce_literature.bib). Never invent a citation.

## Adding a paper

1. Check title, authors, year and journal against arXiv, the DOI record or the journal page. Leave the paper out if you
   can't.
2. Add the `.bib` entry first. See [`bibliography/README.md`](./bibliography/README.md).
3. Add one section to the matching `sources/` page, with these fields: **Canonical BibTeX key**, **Reference**, **Read**,
   **Supports**, **Use when** and **Do not use for**. Give each field label its own line, and put only the key, in
   backticks, on the key line.
4. Base every **Supports** bullet on text you read, in your own words. Never record a local PDF path.
5. Update the entity pages if the paper changes them, and add a dated entry to [`log.md`](./log.md).
6. Run `python -m autoassistant.literature validate-citations` from the repo root.

A paper can appear on two source pages if it supports different claims. Use the same key both times. Use relative
Markdown links between pages.
