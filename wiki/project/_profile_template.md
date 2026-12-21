---
title: User profile
type: profile
last_touched: YYYY-MM-DD
---

# User profile

**Who** is working here. Copy this file to `wiki/project/profile.md` and fill in only what the user
has said. Add to it when they volunteer something durable; never guess. The science goal and the
data belong in `state.md`.

## Data-reduction background

One or two sentences. Examples:

- "Always been handed a finished image; has never reduced one."
- "Reduced ground-based data as a student, new to HST."
- "Uses drizzlepac directly; wants to know what PyAutoReduce does differently."

_unrecorded_

## PyAutoReduce background

- "Never used."
- "Ran the workspace start here script."
- "Regular user; reduces every new target with it."

_unrecorded_

## What the data is for

The kind of analysis their datasets usually feed, as far as it changes the reduction. Examples:

- "Fits galaxy light profiles, so sky level and PSF wings matter."
- "Strong lens modelling in autolens_assistant."

_unrecorded_

## Interaction mode

`teacher` (learn the workflow) or `assistant` (do the workflow). Leave unrecorded to let the
assistant infer it each time.

_unrecorded_

## Computing limits

Constraints, never secrets. No passwords, tokens or keys here.

- **Disk space for downloads:** a rough limit, and where the exposure cache should live.
- **Network:** anything that makes large downloads slow or metered.
- **Cluster:** its SSH alias if one is used, and whether the assistant may run commands there or
  only prepare them (the default).

_unrecorded_

## Updating this file

Bump `last_touched` on every change. If the user contradicts something recorded here, flag it before
overwriting. If it is older than about ten sessions, ask whether anything has changed.
