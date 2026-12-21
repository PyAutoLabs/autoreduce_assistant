# wiki/

Three separate sections, each answering a different question.

| Section | Question | Edited by |
|---|---|---|
| [`core/`](./core/index.md) | *What does PyAutoReduce do to the data, and why?* | A maintainer, checked against the repos in [`../sources.yaml`](../sources.yaml) |
| [`literature/`](./literature/index.md) | *What do the papers and instrument handbooks say?* | The user and agent, with [`ar_ingest_paper`](../skills/ar_ingest_paper.md) |
| [`project/`](./project/README.md) | *What did we do here, and why?* | Agent + user, every meaningful session |

## When to read which

- *"Why is the drizzled noise correlated?"* or *"what is in `reduction.json`?"* → `core/`.
- *"Who measured the WFC3 PSF, and how?"* → `literature/`.
- *"Have we already reduced this target?"* → `project/`; start with `state.md`.
- *"Is this reduction proven?"* → **none of them**. Read `autoreduce.maturity(...)` from the
  installed package, as `AGENTS.md` says. A wiki page explains what the bars mean; it never states
  the current status.

## When to write which

- **`core/`** is read-only in ordinary sessions.
- **`literature/`** has its own rules for sources and citation keys, in its own `AGENTS.md`. Never
  invent citation details.
- **`project/`** grows with the work. The entry template is
  [`project/_template.md`](./project/_template.md).

## Core page format

Each page starts with frontmatter naming what it was written against:

```yaml
---
title: <title>
sources:
  - project: PyAutoReduce
    paths: [autoreduce/noise/rms.py]
    pinned_commit: <commit>
last_updated: YYYY-MM-DD
---
```

`python autoassistant/audit_skill_apis.py --check-provenance` checks the commits and the page
contents. Cite code as `<Project>:<path>`.
