---
name: _bootstrap_skill
description: Meta-skill the agent runs when a user wants a data-reduction capability that no existing skill covers. Walks through confirming scope, checking the maturity record, reading the source, drafting the skill in house style, adding any missing wiki page and registering it. Use only when a genuinely new skill is needed, not for a variant an existing skill already handles.
---

# Writing a new skill

Use this when the user wants something no skill covers. The result is:

- a new `skills/ar_<name>.md`, written against [`_style.md`](./_style.md);
- an entry in `skills/README.md` and the generated Claude and Codex adapters;
- a wiki page, if the concept has none;
- a script in `scripts/` that shows the skill working on the user's data.

## Step 1: confirm the scope

Restate the capability and agree it with the user. One task per skill; propose a split if there are
two. Settle the instrument, filter and product, the user's depth, and what data you can test on.

## Step 2: check it is allowed

**A skill for one reduction (`ar_<instrument>_<filter>_<product>`) needs a passed stars bar.** Read the
record:

```python
import autoreduce

for row in autoreduce.maturity(instrument="hst_wfc3_ir", filter="F160W", product="exposures"):
    print(row.key, row.bar1_stars.status, row.bar1_stars.note)
```

If it has not passed, stop. Tell the user where it stands and use the general skills. If they want to
help it pass, that is a research project: see "Reduction research" in
[`start-new-project`](./start-new-project.md).

A general skill (a check, a plot, a way of reading the outputs) needs no row, but must not imply that
an unproven reduction is supported.

## Step 3: read the source

Read the installed package:

```bash
python -c "import autoreduce, pathlib; print(pathlib.Path(autoreduce.__file__).parent)"
```

If it is not installed, clone the repo named in [`../sources.yaml`](../sources.yaml) into the
gitignored `sources/` folder. Where to look in PyAutoReduce:

| For | Read |
|---|---|
| Settings | `autoreduce/target.py` |
| What an instrument supports | `autoreduce/instruments/` |
| The order of the steps | `autoreduce/pipeline.py` |
| PSF, noise | `autoreduce/psf/`, `autoreduce/noise/` |
| Why it was designed this way | `docs/design/`, `docs/maturity/` |

Then look for a workspace script that already does it (`autoreduce_workspace:llms.txt` is the router).
Prefer the documented API. If the skill needs something private, say so to the user: the right fix may
be a change to PyAutoReduce.

## Step 4: find or draft the wiki page

Link the page that explains the concept. If there is none, draft it in the format in
[`../wiki/README.md`](../wiki/README.md). In an ordinary session `wiki/core/` is read-only, so ask the
user before adding to it.

## Step 5: write it

Follow `_style.md`. The `name:` matches the filename. Recipes are complete and runnable, with
`final_scale` explicit.

## Step 6: test it

Check the names, then run the user's script:

```bash
python autoassistant/audit_skill_apis.py --file skills/ar_<name>.md
python autoassistant/audit_skill_apis.py --file scripts/<script>.py
python scripts/<script>.py
```

If the script downloads exposures, agree the cost first. Don't ship a skill whose recipe has not run;
if you could not run it, say so.

## Step 7: register it

Add one line to [`skills/README.md`](./README.md). Then regenerate the adapters from a PyAutoLabs
workspace that has PyAutoBrain:

```bash
bash "$PYAUTO_BRAIN/bin/install.sh" --write-project-discovery autoreduce_assistant
bash "$PYAUTO_BRAIN/bin/install.sh" --check-project-discovery autoreduce_assistant
```

Without PyAutoBrain, leave the adapters alone and say in the pull request that they need
regenerating. The skill still works when read directly.

## Step 8: report

Give the skill's name and path, the script and figure paths, any new wiki page, and what to do next.
To share the skill, use [`contribute-upstream`](./contribute-upstream.md).

## When not to write one

- An existing skill nearly covers it: extend that one.
- The user only wants a workspace script run: help them run it.
- You cannot read the source it depends on: say so.
