---
title: Project state
type: state
last_touched: YYYY-MM-DD
---

# Project state

The first thing a fresh session reads: where did we get to, and how do I resume? One screen.

**Rewritten every session, never appended.** Detail belongs in the dated journal entries. Copy this
file to `wiki/project/state.md`.

## Science goal

One or two sentences: what the data is for.

## Targets

One row per target: name, instrument and filter, product, and where it stands (planned, downloading,
reduced, inspected, accepted, dropped).

## Maturity status

What `autoreduce.maturity(...)` said for each kind of reduction in this project, and the date it was
read. Read it again before relying on it.

## Where we are now

Three to five bullets: what is settled and what the last session concluded. Name the output folder
behind each claim.

## In flight

One line per reduction running or awaiting inspection: its output folder, its cache folder (only one
reduction at a time may use it), and what it unblocks.

## Open, carried forward

Decisions and follow-ups not yet done, newest first.

## Traps: don't repeat

One line per mistake already diagnosed: an exposure with a satellite trail, a star too bright to use,
a wrong pixel scale.

## Journal index

One line per entry, newest first: `YYYY-MM-DD-<slug>.md` and what it settled.
