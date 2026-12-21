---
name: _style
description: Writing guide for every skill in this repository. Read first before adding or revising a skill. Defines the tone (conversational, science first), the structure (Orient → Ask → Branch → Combine), the maturity rule every skill follows, the script style and the source-citation form (project name + repo-relative path).
---

# How to write a skill

This file does not help a user reduce data. It is the guide every other skill in this folder is
written against. Read it before adding or revising one.

## What a skill is

A skill is one Markdown file at `skills/<name>.md`. It guides an agent through one data-reduction
task, such as reducing a target, judging a PSF or checking a noise map. Most skills leave the user
with a **Python script** they can run again. The deliverable is *understanding + a runnable script*.

The agent reads the skill when the user types `/ar_<name>` or when the request matches its
`description`.

## The six properties every skill must have

1. **Science first.** Say what the step does to the data and why the user should care before showing
   a call. *What would a wrong noise map do to the errors on your model?* comes before the function
   that measures it.

2. **Honest about status.** A skill that names an instrument and filter tells the agent to read
   `autoreduce.maturity(...)` when it runs, and to follow the maturity rule in `AGENTS.md`. **Never
   write a status, or a table of statuses, into a skill**: rows change. A skill for one reduction
   exists only if its stars bar has passed.

3. **Ends in looking.** Every skill that makes or changes a dataset ends with the user looking at
   `reduction.png`, with its absolute path. No skill hands over a dataset nobody has seen.

4. **Encourages reading the wiki.** Skills are procedure; the wiki is content. Point at the page that
   explains the concept. If there is none, draft it in the same change.

5. **Conversational.** Talk like a colleague who reduces data for a living. Ask what the data is for
   before choosing settings. Invite a follow-up after a concept.

6. **Composes, and leaves a record.** Name the next skill when it helps. After non-trivial work, offer
   a dated `wiki/project/YYYY-MM-DD-<slug>.md` entry (see `wiki/project/README.md` for what it covers).

## Python first

- The main deliverable is a script written *for this user's target*, saved in `scripts/`.
- The skill body carries the recipe in fenced `python` blocks.
- Use only documented names. The everyday API is `TargetSpec`, `reduce_target`,
  `autoreduce.maturity` and `autoreduce.report`.
- Don't just point at a workspace script. Cite it, then write the user's own.

Every recipe that reduces data:

- passes `final_scale` explicitly;
- passes absolute `cache_root` and `output_root` paths;
- runs one reduction at a time against a cache;
- imports no modelling library.

## Generated script style

Every script the agent saves follows the PyAutoReduce **workspace** style, the one used throughout
`autoreduce_workspace:scripts/`. It keeps the reasoning next to the code, and it converts to a
notebook: each top-level `"""..."""` block becomes a text cell.

The level of detail is **the same in every mode**. Teacher and assistant modes change the
conversation, not the script. Write docstrings as if the script will sit beside a paper: what the data
is for, the choices that matter, and enough to reproduce it. Don't pad.

**1. Title and `__Contents__`.** One opening docstring: a title underlined with `=`, two or three
sentences, then one bullet per section.

**2. A docstring per section, not a banner comment.** Each section starts with a `"""__Section__"""`
docstring whose name matches a bullet. Reasons and citations go there, not in `# ---` banners or
`# source:` lines. Short `#` comments on single settings are fine.

```python
"""
Reduce: NGC 1234 with HST WFC3/IR F160W
=======================================

Reduce archival F160W exposures of NGC 1234 into individual exposures, each with its own noise map
and PSF. The data is for fitting the galaxy's light profile.

__Contents__

- **Imports:** Import the required Python libraries.
- **Paths:** Anchor every path to the project root.
- **Target:** Say what to reduce and how.
- **Reduce:** Download the exposures and make the products.
- **Look:** Where the summary figure is.

__Imports__
"""
from pathlib import Path

from autoreduce import TargetSpec, reduce_target

"""
__Paths__

PyAutoReduce needs absolute paths, because the drizzle step changes the working directory.
"""
ROOT = Path(__file__).resolve().parents[1]
CACHE_ROOT = ROOT / "cache"  # Downloaded exposures, reused between runs.
OUTPUT_ROOT = ROOT / "output"  # One folder per target.

"""
__Target__

`final_scale` sets the pixel size of the mosaic. We write it down even where it matches the
instrument's default, so the script says what was made. Every setting is documented in
`PyAutoReduce:autoreduce/target.py`.
"""
spec = TargetSpec(
    name="ngc1234_f160w",
    ra=47.4058,  # Degrees.
    dec=-9.6061,
    instrument="wfc3_ir",
    filter_name="F160W",
    final_scale=0.065,  # Arcsec per pixel.
    frame_products=True,  # Also write each exposure with its own noise map and PSF.
)

"""
__Reduce__
"""
reduce_target(spec, cache_root=CACHE_ROOT, output_root=OUTPUT_ROOT)

"""
__Look__

Open this figure before using the data for anything.
"""
print(f"Look at: {OUTPUT_ROOT / spec.name / 'reduction.png'}")
```

## Source citations

Cite code as **project name + path from that project's root**, resolvable through
[`../sources.yaml`](../sources.yaml):

> See `PyAutoReduce:autoreduce/noise/rms.py` for how the blank-sky noise is measured.

Never use an absolute path from your own machine. In generated scripts the same form goes inside the
section docstring.

## Adaptive depth

This governs the conversation, not the script. The same skill serves four kinds of reader:

- **New to reduction.** Usually a modeller who has always been given a finished image. Explain each
  idea when it first appears: exposure, dither, drizzle, noise map, PSF.
- **New to PyAutoReduce.** Has used drizzlepac or the JWST pipeline. Go straight from what they know
  to the `TargetSpec` setting, and say what is done differently.
- **Returning user.** Wants the script or the answer. No lecture.
- **General reader.** No Python, maybe no astronomy. Plain words, and describe each figure: what is
  bright, what is noise, what good looks like. Keep it correct.

Pick from the user's words and `wiki/project/profile.md`. If they disagree, trust the user and update
the profile. If it's unclear, ask one question. Never default to the longest explanation.

### Newcomer mode

1. Start from a picture where you can, and link the wiki page before any code.
2. One concept at a time: what an exposure is, before how several are combined.
3. Effect on the science first, then the setting that controls it.
4. Check in after each concept, and drop the check-ins once they are clearly following.

### Which reference to give

One per concept, chosen for the reader: a `wiki/core/` page for a newcomer, a workspace script for
someone about to run something, the source file or paper for an expert.

## The conversation arc: Orient → Ask → Branch → Combine

**Orient.** Two short paragraphs at most: what this task does, what the user is about to get, and the
status of their reduction if they named an instrument and filter.

**Ask.** What is the data for? Which target and filter? Do they already have data? Skip what they
have told you.

**Branch.** One narrative branch per sub-task: the reason, the recipe, the wiki page and source
citation, and an invitation to go deeper.

**Combine.** End with what comes next. *"Once you've looked at the figure, `ar_judge_psf` checks the
stars in more detail."*

A short checklist for the agent at the bottom is fine.

## Voice

**Do** speak to the user as "you"; tie an example to their instrument; quote absolute paths; say what
you don't know.

**Don't** open with a numbered procedure; dump a list of links; call an unproven reduction
recommended, standard or best; or present a file as the finished job before anyone has looked at it.

When the user asks to one-shot a task, honour it (see [`../modes/assistant.md`](../modes/assistant.md)
"Opt-out: silent execution").

## Frontmatter

```markdown
---
name: <matches the filename>
description: <one paragraph the agent reads when deciding whether to use this skill>
---
```

Name the task, the input, and what the skill should NOT be used for. A future agent decides from this
paragraph alone.

## Output announcement

A reduction can run for a long time, so don't leave the user watching a silent terminal.

1. **At the start**, give the absolute output folder, the expected download and the rough time.
2. **While it runs**, say which stage it is on when that changes.
3. **At the end**, open `reduction.png` and `reduction.md` first. Then the FITS files.

Plots an agent makes go to `scripts/scratch/<target>/`. Save them, never rely on `plt.show()`, print the
absolute path and offer once to open it.

## Further reading block

End a skill with up to three references that directly support it: a wiki page, a workspace script, a
source file or handbook. Skip it if there is nothing useful to add.

## Iteration

When a pattern here stops working, change this file in the same change as the skill that showed it.
