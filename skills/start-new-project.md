---
name: start-new-project
description: Create and look after a standalone science project for data reduction. Use when the user says "start a new project", "set up a science project", "reduce my sample properly", "share this with collaborators", "continue a collaborator's project", "prepare this for public release", or wants to research a reduction that has not passed yet. Creates a separate git repo that refers back to this assistant for skills and wiki, then carries it through Create → Work → Collaborate → Publish. Not for reducing one target to try it out; use ar_reduce_target.
user-invocable: true
---

# Start New Project

> **`autoreduce_assistant` is the copilot; a science project is a separate repo.** You clone the
> assistant once. Each study gets its own repository, holding its targets, scripts, figures and a
> `wiki/project/` journal. For skills and reference pages it **refers back** to the assistant, so there
> is one copy of them. Trying out a single target can happen inside the assistant clone.

There are two kinds of project:

- **A sample project** reduces data for some other science. Name it for that science, for example
  `dwarf_galaxies_f160w`.
- **A reduction research project** asks whether a kind of reduction is good enough to trust. Name it
  `reduce_<instrument>_<filter>`, using the record's instrument name: `reduce_jwst_nircam_f150w`. See
  "Reduction research" below.

Match the user's request to a phase and do only that phase.

---

## Phase 1: Create

### 0. Look before you ask

Find what you can, read-only, and never store or print credentials: `git config user.name` and
`user.email`, `gh auth status`, and `wiki/project/profile.md`. Say what you found in one line so the
user can correct it. With several GitHub accounts, ask which.

### 1. Ask

- **Name.** Short, lower case, created *outside* this clone. Suggest one of the forms above.
- **Goal.** One or two sentences: what the data is for.
- **Targets.** Names and coordinates, instrument, filter and product. They can be added later.
- **Where downloads go.** Exposures are large. Agree a cache folder with enough space; it can sit
  outside the project.

### 2. Read the maturity record

For each instrument, filter and product, follow the maturity rule in the assistant's `AGENTS.md`. Tell
the user where each one stands before any of it is scaffolded, and write the answer and its date into
`state.md`. If a reduction has not passed, say what that means for their science: they can still
reduce the data, but they must test it on stars themselves, and must not describe it as validated.

### 3. Scaffold

Create the folder. **Do not copy the assistant.**

```
<PROJECT>/
  README.md                 # what it is and how to reproduce it (below)
  AGENTS.md                 # project context + refer-back (below)
  CLAUDE.md                 # one line: @AGENTS.md
  .claude/settings.json     # the code gate, through the assistant (below)
  project.yaml              # what this is and which assistant made it (below)
  activate.sh               # copied from the assistant
  requirements.txt          # pyautoreduce pinned to a commit (below)
  targets/<target>.yaml     # one TargetSpec per target
  scripts/                  # reduction scripts
  results/{figures,tables}/.gitkeep
  wiki/project/             # the templates and README, copied; plus state.md, profile.md,
                            #   results_summary.md, bibliography.md, findings/
  CITATION.cff  .gitignore  .gitattributes
```

`cache/` and `output/` appear when a reduction runs, and are gitignored.

**`targets/<target>.yaml`** is the `TargetSpec`, loaded with `TargetSpec.from_yaml`. It makes the FITS
files reproducible, so it is committed and they are not. Always include `final_scale`.

**`AGENTS.md`**:

```markdown
# <PROJECT>: science project

<GOAL>

This is a science project created with autoreduce_assistant. It holds what is needed to reproduce the
reductions, and refers back to the assistant for skills and reference pages.

## Session start

Read, in this order: `wiki/project/state.md`, the newest dated `wiki/project/` entry, then
`wiki/project/profile.md`. Say in one line where the project stands and what comes next.

## The assistant

Find the assistant clone: `$AUTOREDUCE_ASSISTANT`, then `../autoreduce_assistant`, then clone
`https://github.com/PyAutoLabs/autoreduce_assistant` into the gitignored `sources/`. Read its
`AGENTS.md` and follow it, above all the maturity rule and the safety rules. Use its `skills/` and
`wiki/`. If its commit differs from `assistant_ref.commit` in `project.yaml`, mention it once and offer
to update the record. Never block on it.

## Code gate

`.claude/settings.json` runs the assistant's check on PyAutoReduce code before it executes. Other
agents run it themselves:
`python <assistant>/autoassistant/audit_skill_apis.py --file <script.py>`.

## This project

- One reduction at a time against the shared cache.
- Nobody models a dataset until its `reduction.png` has been looked at.
- Every reduction gets a row in that day's journal entry.
- At the end of a session, write the entry and rewrite `wiki/project/state.md`.
```

**`README.md`**: the goal; how to install (`requirements.txt`) and run the scripts; that the exposures
come from public archives and are downloaded again on the first run; a "Data availability" section to
fill in at Publish; and "Continue this work", which says to clone the repo, open a coding agent in it
and start from `wiki/project/state.md`.

**`project.yaml`**:

```yaml
schema_version: 1
project: { slug: <slug>, title: <title>, owner: <name> }
kind: sample                       # sample | reduction_research
visibility_stage: private          # private | github_private | public
assistant_ref:                     # a record, not an enforced version
  repo: PyAutoLabs/autoreduce_assistant
  commit: <assistant commit at creation>
reductions:                        # the kinds of reduction used here
  - { instrument: <record name>, filter: <filter>, product: <mosaic|exposures> }
```

**`requirements.txt`**: `pyautoreduce` has no release yet, so pin the commit that is installed. Add the
instrument extra the project needs (see the assistant's `ar_setup_environment` skill). Never write
`autoreduce` here: that PyPI name is an unrelated project.

```
pyautoreduce[hst] @ git+https://github.com/PyAutoLabs/PyAutoReduce@<commit>
```

**`.claude/settings.json`** allows everything if no assistant clone is found:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "sh -c 'P=\"${CLAUDE_PROJECT_DIR:-.}\"; for d in \"$AUTOREDUCE_ASSISTANT\" \"$P/../autoreduce_assistant\" \"$P/sources/autoreduce_assistant\"; do [ -n \"$d\" ] && [ -f \"$d/.claude/hooks/validate_pyauto_code.py\" ] && exec python3 \"$d/.claude/hooks/validate_pyauto_code.py\"; done; exit 0'"
          }
        ]
      }
    ]
  }
}
```

**`wiki/project/`**: copy `README.md`, the five templates and `findings/README.md` from the assistant.
Make `state.md` (fill in the goal, targets and maturity status), `results_summary.md`, and `profile.md`
(copy the assistant clone's if it has one, since it describes the same person). Start `bibliography.md`
for papers specific to this project; general ones go in the assistant's literature wiki.

**`.gitignore`**:

```
cache/
output/
work/
sources/
scripts/scratch/
*.fits
*.fits.gz
.venv/
.env
*.key
__pycache__/
```

**`.gitattributes`**: `* text=auto eol=lf`, and `*.png binary`.

**Finish.** `git init`, stage by name, and commit `Scaffold science project <slug>`. Offer a **private**
GitHub repository (`gh repo create <owner>/<slug> --private --source=. --push`) and wait for a yes.

---

## Phase 2: Work

1. **Start with one target.** Reduce it with [`ar_reduce_target`](./ar_reduce_target.md), look at it with
   the user, and settle the settings. Then do the rest, one at a time.
2. **Keep the settings the same across a sample** unless there is a reason, and write the reason down.
3. **Record each reduction** in the day's entry (`wiki/project/_template.md`): the target, the command,
   the output folder, and the `pyautoreduce` version or commit.
4. **Rewrite `state.md`** at the end of the session.
5. **Copy the figures worth keeping** into `results/figures/`. The FITS files stay in `output/`.

Modelling belongs in its own project. Hand it the dataset folder, the maturity status, the pixel scale
and anything the inspection turned up. For strong lenses use
[`autolens_assistant`](https://github.com/PyAutoLabs/autolens_assistant).

---

## Reduction research

A `reduce_<instrument>_<filter>` project gathers the evidence that could move a row of PyAutoReduce's
maturity record. The project cannot move the row itself: a maintainer reviews the evidence and rules on
it in PyAutoReduce.

- **Set the question first.** Read the row's current `note` and `evidence`, and
  `PyAutoReduce:docs/maturity/README.md` for what the stars bar asks. Write down the test, and what
  would count as passing or failing, before reducing anything.
- **Test on stars, on more than one field.** Compare with the same stars on the other product.
- **Change one thing at a time**, and keep the results that did not work.
- **Never call the reduction supported** in the project, whatever the results show, until the record
  says so.

**The handoff file.** Keep `wiki/project/handoff_pyautoreduce.md`: everything PyAutoReduce would need, in
one place, readable without the rest of the project.

```markdown
# Handoff to PyAutoReduce: <instrument> <filter> <product>

updated: YYYY-MM-DD
row: <instrument> / <filter> / <product>
status in the record when read: <status, date>

## What we found
<Two or three sentences, with the numbers and how many stars and fields they rest on.>

## Evidence
<One line per result: the figure or table in this repo, and the script that makes it.>

## How to reproduce it
<Script, pyautoreduce commit, result.>

## Changes PyAutoReduce would need
<A setting's default, a fix, a new test. "None" is an answer.>

## What this does not show
<Limits: few fields, crowded stars, one epoch.>
```

When it is ready, open an issue on [PyAutoReduce](https://github.com/PyAutoLabs/PyAutoReduce/issues) with
the file's contents. Show the user the text and get a yes before posting.

---

## Phase 3: Collaborate

The repository is the thing you share. Push it to a private GitHub repo and add people there. A
collaborator clones it, opens their own agent inside it, and `AGENTS.md` does the rest. They download the
exposures again on their first run; if that is a problem, share the `output/` folder separately. For an
update to send round, use `state.md` and the key figures.

---

## Phase 4: Publish

Publishing makes the project the open companion to the paper. Check **every** item before it goes public:

- [ ] No FITS files, downloads, secrets or scratch files, in the history as well as now.
- [ ] No proprietary data: check the release date of every programme used.
- [ ] `LICENSE` chosen, and `CITATION.cff` correct. Cite the archives, programmes and software used.
- [ ] "Data availability" filled in: programme IDs, and where the reduced data can be found.
- [ ] Every target has its YAML file and a journal row, and `requirements.txt` pins `pyautoreduce`.
- [ ] The maturity status is stated honestly, with the date it was read.
- [ ] `results_summary.md` is current: `covers_through:` is not older than the newest entry.

Then, when the user says so:

```bash
git tag -a v1.0.0 -m "Paper release"
gh release create v1.0.0 --title "<paper> data & code" --notes-file wiki/project/results_summary.md
```

Put the reduced FITS files in an archive with a DOI, such as [Zenodo](https://zenodo.org), rather than in
the repository. Turn on Zenodo's GitHub link **before** tagging to get a DOI for the code.

---

## Example projects

None yet. Add a repository here, with one line on what it shows, when a good one exists.

## Further reading

- [`wiki/project/README.md`](../wiki/project/README.md): what each project file is for.
- [`ar_choose_product`](./ar_choose_product.md): mosaic or exposures.
- [About CITATION files](https://docs.github.com/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-citation-files).
