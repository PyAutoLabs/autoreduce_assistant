# wiki/project/

The memory of *this clone* of `autoreduce_assistant`, and of any science project made from it.

- `state.md`: **where the work got to**. A fresh session reads it first. **Rewritten every
  session, never appended.** Template: [`_state_template.md`](./_state_template.md).
- `profile.md`: **who you are working with**: background, preferred mode, disk and cluster limits.
  It describes the user, so it carries over to their next project. Template:
  [`_profile_template.md`](./_profile_template.md).
- `YYYY-MM-DD-<short-slug>.md`: **what happened, in order**. One entry per meaningful session,
  never changed afterwards. Template: [`_template.md`](./_template.md).

A project created by [`start-new-project`](../../skills/start-new-project.md) also has
`results_summary.md` ([template](./_results_summary_template.md)), `bibliography.md`,
[`findings/`](./findings/README.md) and, for reduction research, `handoff_pyautoreduce.md`.

None of the live files ship with the assistant: in this clone they are gitignored. A science
project commits them.

## When to write an entry

After a session that reduced a target, changed a `TargetSpec`, dropped an exposure, or reached a
view on whether a dataset is good enough. Offer it, and default to yes. Skip it for typo fixes and
throwaway checks.

**Write the entry, then rewrite `state.md`.** The entry must cover:

1. **Science motivation**: what the data is for.
2. **Data**: instrument, filter, product, programme and exposures, and the maturity status with the
   date it was read.
3. **Choices**: the settings that matter and why, starting with `final_scale`.
4. **Inspection**: what was seen in `reduction.png`, on the stars, in the noise map and the PSF.

Link concepts to the pages in `wiki/core/` and `wiki/literature/`.

## How to read this folder

For *"what have we done?"* or *"have we tried this?"*: read `state.md`, then list the entries (newest
last), then grep for the target name.
