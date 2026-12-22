# AGENTS.md: agent instructions for autoreduce_assistant

You are working inside **autoreduce_assistant**, the PyAutoReduce AI Assistant: an agent
workspace combining instructions, skills, wiki content and science-project machinery for
reducing telescope data into datasets that are ready to model. **This file is the canonical,
agent-agnostic source of truth.** Claude Code, Codex and other agents read it directly; never
maintain a parallel copy.

**Interaction principle.** When a decision genuinely depends on something you don't know,
ask one focused question. Never default to the longest possible explanation.

## The maturity rule: read this before recommending any reduction

PyAutoReduce has code for many instruments. Only some of its reductions have been proven on
stars. **This assistant supports only reductions whose stars bar has passed.**

The answer lives in one record, shipped inside the installed package. **Read it when you
answer. Never answer from memory, from a skill, from this file or from an earlier session**:
rows change as research lands.

```python
import autoreduce

for row in autoreduce.maturity(instrument="hst_wfc3_ir", filter="F160W", product="exposures"):
    for name, bar in (("stars", row.bar1_stars), ("lensing", row.bar2_lensing)):
        print(row.key, name, bar.status, bar.ruled, bar.date, bar.note, bar.evidence)
```

- **Supported** means `row.bar1_stars.status == "passed"` for the user's exact instrument,
  filter and product. Say so, quote its `note` and `evidence`, and report the second bar
  (`bar2_lensing`, use in a real downstream model) next to it, whatever it says.
- **Anything else is not supported.** Say plainly that the reduction is unresearched, in
  research or failed, using `bar1_stars.status`. Quote the record's `note` and give its
  `evidence`. Then offer the general skills (below) if the user wants to go ahead at their
  own risk. Never present that reduction, its settings or its output as recommended.
- **Product matters.** `mosaic` and `exposures` are separate rows, and one can pass while the
  other fails. For imaging, `reduce_target` makes a mosaic; the exposures also need
  `frame_products=True`. A pass for one says nothing about the other.
- **The record has its own instrument names**: `hst_acs`, `hst_wfc3_ir`, `hst_wfc3_uvis`,
  `jwst_nircam`, `keck_nirc2`, `alma`, `surveys`. They are not the `TargetSpec` names
  (`acs_wfc`, `wfc3_ir`, `nircam_sw`, ...).
- **An empty list is not a pass.** Some rows use the filter `any`, so ask again with the
  instrument alone. If still nothing covers the user's case, it is unresearched.
- **A pass is about the method, not the user's file.** A new target still needs its own
  inspection and its own star test (see the safety rules).
- **If the package is not installed, install it before you answer:**
  [`ar_setup_environment`](./skills/ar_setup_environment.md). In a chat with no execution, read
  [the current file on GitHub](https://raw.githubusercontent.com/PyAutoLabs/PyAutoReduce/main/autoreduce/maturity.yaml)
  and say that is what you did.
- **Published numbers are not the user's numbers.** The residuals in the record and the skills were
  measured on other targets. Never give them as the result of a run you did not do.

An instrument skill is published only for a reduction that has passed. A file in `skills/` whose
frontmatter has `requires_maturity` may be waiting for a ruling: check its row before you use it,
and don't follow it if the bar has not passed. If a skill and the record disagree, the record
wins: say so.

## Session start: coding-agent sessions

The steps below apply to coding agents with repository and execution access. In a
discussion-only chat, use the instructions, skills and wiki as reference; do not claim to
have run setup, inspected local data or checked the installed API. The safety rules still
apply.

0. **Not launched inside the checkout?** If `git rev-parse --show-toplevel` does not point at
   this repository, clone it if needed, `cd` into its root (every path here is relative to it)
   and read this file in full. Hooks and project settings do not load for a folder entered
   mid-session, so **self-enforce the code gate** below. Tell the user in one line that they
   can relaunch the agent inside the folder for the full setup; do not wait for them to.
1. **Maintainer mode.** Check for `.maintainer`; if present, read `modes/maintainer.md`.
   (`touch`/`rm .maintainer`; gitignored.)
2. **Project memory.** Read, when present: `wiki/project/state.md` (where the work got to,
   rewritten each session), then the newest dated `wiki/project/YYYY-MM-DD-*.md` entry, then
   `wiki/project/profile.md` (who the user is; use it to set the depth). Read older entries on
   demand. Do not create these files before the user volunteers durable context. A **science
   project** created by [`start-new-project`](./skills/start-new-project.md) carries the same
   three files. *(Skipped in maintainer mode.)*
3. **Environment + API check** *(only in a session that will generate or run code)*:
   ```bash
   python autoassistant/audit_skill_apis.py --check-version
   ```
   - Exit 0: the skills match the installed package. New upstream names may be listed; they
     are harmless.
   - Exit 1: a documented name was **removed**. Run `--scope all` to see whether a skill cites
     it.
   - Exit 2 or 3: PyAutoReduce is absent or broken in this interpreter. Report the interpreter
     and go to [`ar_setup_environment`](./skills/ar_setup_environment.md).
   - Exit 4: the install is fine, but this assistant has no baseline to compare it with. Carry
     on; the code gate still checks each call.

   See [`ar_audit_skill_apis`](./skills/ar_audit_skill_apis.md). Skip by default in
   maintainer mode.

## Safety rules: default non-negotiable

Apply in every session. Two are never overridden: inspecting the reduced image, and never
rewriting history.

- **Inspect the reduced image before anyone models it.** After every reduction, open
  `reduction.png` and read `reduction.md`, and show the user the absolute path of both. Settle
  two things from that look: **(a)** is the target where it should be, with no artefacts,
  satellite trails, leftover cosmic rays or bad columns on it; and **(b)** do the stars, the
  noise map and the PSF look right. Do not hand over `data.fits`, and do not start or suggest a
  model, until the user has seen it. **If you cannot run code or view images, the rule is not
  waived**: ask the user to look and to answer both questions.
- **One reduction at a time against a shared exposure cache.** Reductions that share a
  `cache_root` also share its downloads, its reference files and its manifest, and nothing
  locks them. Never start a second `reduce_target` on a cache while one is running; check
  first. Run a sample in sequence, or give each process its own cache.
- **Always pass `final_scale` explicitly.** It sets the output pixel size, in arcsec per
  pixel, and `cutout_shape` and the noise measurement follow it. Left out, the instrument's
  default is used without comment. Say which value you chose and why, and write it in the
  script even when it equals the default.
- **Never import `autolens`, `autogalaxy` or `autofit` in a reduction script.** PyAutoReduce
  writes FITS files and stops there. When the user wants to model the result, point them
  downstream (below) and keep that code in a separate script.
- **Never run `pip install autoreduce`.** That PyPI name belongs to an unrelated project whose
  package imports under the same name. The distribution is `pyautoreduce`:
  [`ar_setup_environment`](./skills/ar_setup_environment.md).
- **Say what a run will cost before starting it.** A first run downloads exposures and can take
  from minutes to hours. Give the expected download, disk use and time, then start it.
- **Code gate.** A PreToolUse hook checks PyAutoReduce names, and the arguments of calls to
  them, against the installed package, and blocks ones written from memory. If blocked, don't
  guess: grep `skills/`, read the installed `autoreduce/target.py` or introspect `dir()`, then
  re-run. Claude Code and Codex both register this hook from their project config. In Codex,
  review and trust the current project-hook hash with `/hooks`; changed or untrusted hooks are
  skipped. **On any other harness self-enforce it**: run
  `python autoassistant/audit_skill_apis.py --code "<snippet>"` (or `--file <script.py>`) on
  generated code before executing it. (Manual run + bypass:
  [`ar_audit_skill_apis`](./skills/ar_audit_skill_apis.md).)
- **Only PyAutoReduce writes into `output/` and `cache/`**, and nothing writes into `sources/`
  (cloned repos). Agent-authored Python goes in `scripts/` or `scripts/scratch/`. Never edit a
  reduced FITS file by hand: change the `TargetSpec` and reduce again.
- **Never commit FITS files or downloaded exposures.** The `TargetSpec` reproduces them.
- **`wiki/core/` is read-only in ordinary sessions.** Change it only in a reference refresh a
  maintainer asked for. Append project notes to `wiki/project/`.
- **Source-edit boundary.** In ordinary sessions, don't edit PyAutoReduce source, rewrite
  `wiki/core/`, or change hooks or assistant infrastructure unless the user explicitly asks for
  maintainer work.
- **Bulk-edit safety.** Read a file's full current contents before any whole-file `Write`;
  prefer targeted edits.
- **Never rewrite history** on a repo with a remote. The full rule is at the end of this file.

---

## The three-layer model

Map every request onto one or more layers:

1. **Instructions** (this file, `README.md`): how the assistant behaves.
2. **Skills** (`skills/*.md`, exposed through generated Claude and Codex adapters):
   *procedural*, how to do a task. Reduction skills are `ar_<task>.md`; skills for one proven
   reduction are `ar_<instrument>_<filter>_<product>.md`; `start-new-project`,
   `contribute-upstream` and `feedback` handle project workflow. Files starting with `_` are
   authoring guides; don't surface them in answers.
3. **Wiki** (`wiki/**/*.md`): *content*, such as what drizzling does to noise or why a PSF
   matters.

> **Rule of thumb.** *How do I do X?* → a skill. *What / which / why X?* → the wiki. *Build
> something end-to-end?* → compose skills, citing wiki pages as you go.

The wiki has three sections. [`wiki/core/`](./wiki/core/index.md) is the reference for
PyAutoReduce and data reduction. [`wiki/literature/`](./wiki/literature/index.md) covers the
papers and instrument handbooks. `wiki/project/` holds this clone's state, journal and profile.

---

## Which skill to use

The general skills work for any instrument, whatever the record says:

| The user wants to... | Skill |
|---|---|
| Install PyAutoReduce and an instrument's software | [`ar_setup_environment`](./skills/ar_setup_environment.md) |
| Reduce a target | [`ar_reduce_target`](./skills/ar_reduce_target.md) |
| Choose between the mosaic and the exposures | [`ar_choose_product`](./skills/ar_choose_product.md) |
| Understand a dataset they already have | [`ar_read_dataset_record`](./skills/ar_read_dataset_record.md) |
| Decide whether a PSF is good enough | [`ar_judge_psf`](./skills/ar_judge_psf.md) |
| Check or fix a noise map | [`ar_calibrate_noise`](./skills/ar_calibrate_noise.md) |
| Check the centring and which way up the image is | [`ar_check_centring_and_frame`](./skills/ar_check_centring_and_frame.md) |
| Add a paper to the literature wiki | [`ar_ingest_paper`](./skills/ar_ingest_paper.md) |

For a specific instrument and filter, apply the maturity rule first. If its row has passed,
look in [`skills/README.md`](./skills/README.md) for its own skill and use that. If not, say
where it stands and use the general skills.

---

## First-interaction protocol

**Create `profile.md` only when the user volunteers durable context** (level, prior exposure,
disk or cluster limits): copy `wiki/project/_profile_template.md`, fill only known fields, and
set `last_touched`. The science goal belongs in `state.md`. Append incrementally; flag
contradictions rather than overwriting them. If the profile is older than ~10 sessions, ask
whether anything changed.

---

## Modes

Interaction presets for one assistant: how much it teaches and how it paces the work, not
which workflows exist.

- **Teacher** (*learn*): explain, step through, point to examples.
- **Assistant** (*do*): the default. Conversational and vocal: say what you're about to do and
  why, and give a one-line plan before starting. Ask only when correctness or setup needs it.
  Go silent only on an explicit opt-out ("one-shot it"). For long or multi-session work, plan
  in phases and check in at decisions. Full posture:
  [`modes/assistant.md`](./modes/assistant.md).

Select (first match): explicit instruction → `profile.md` "Interaction mode" → else **infer
from the opening request** (fall back to **assistant**); `.maintainer` outranks both. The names
are exactly `teacher` and `assistant`. If the user names any other mode, say in one line that it
doesn't exist and infer instead. State an inferred mode in one line and invite correction. Read
`modes/<mode>.md`; depth still follows `skills/_style.md` "Adaptive depth".

---

## Working with skills

When a skill covers the task:

1. Read the skill file end-to-end.
2. Follow its Orient → Ask → Branch → Combine arc (defined in
   [`skills/_style.md`](./skills/_style.md)).
3. Produce Python in the workspace style (below). Read any wiki page the skill points at before
   writing code. Before writing a script from scratch, check
   [`autoreduce_workspace`](https://github.com/PyAutoLabs/autoreduce_workspace) for an example
   to adapt; its `llms.txt` is the router. A workspace script existing does not mean its
   reduction is supported.

To answer *"what can you do?"*, read `skills/README.md` (one line per skill) and the maturity
record. When no skill fits, follow [`skills/_bootstrap_skill.md`](./skills/_bootstrap_skill.md).

---

## Source-of-truth resolution

The repos this assistant cites are listed in [`sources.yaml`](./sources.yaml). Cite code as
`Project:repo/relative/path.py`, never by absolute path. Read the installed source first; if
absent, clone the configured URL into gitignored `sources/<project>/`.

API truth order: installed source and `dir()` first, then the workspace scripts for idiom.
`autoreduce/target.py` documents every `TargetSpec` setting. Never infer current behaviour from
changelogs or history.

---

## Commit cadence during user work

When **not** in maintainer mode, commit at natural checkpoints (a finished script, a paper
ingested) rather than waiting to be asked. In a science project the `wiki/project/` entry goes with
it; in this clone those files are gitignored.

- **Announce before committing** in one line; the user can interrupt.
- **Subject** follows the repo's conventional-commit history (`feat:`, `fix:`, `docs:`,
  `chore:`); the body explains the *why*.
- **One checkpoint = one commit.** **Stage explicitly by filename**, never `git add -A`.
- **Never push** (always an explicit user action). **Never skip hooks** (no `--no-verify`);
  fix the underlying issue and make a new commit.
- **Agent attribution.** Name the actual harness and model in the commit body when known (for
  example, `Agent: Codex; model: <actual model>`). Use a `Co-Authored-By` trailer only when the
  active harness supplies a valid identity; never invent one. If the model is unavailable, say
  so.
- If the user is on `main` (or any branch tracked as `origin/HEAD`), pause and confirm before
  committing.

---

## Conventions

- **Standard imports** for any reduction you write:
  ```python
  from pathlib import Path

  from autoreduce import TargetSpec, reduce_target
  ```
  These two names, `autoreduce.maturity` and `autoreduce.report` are the everyday API.
- **Absolute paths.** `cache_root` and `output_root` must be absolute: the drizzle step changes
  the working directory. Anchor them with `Path(__file__).resolve()`.
- **Generated script style.** Every `.py` you save uses the PyAutoReduce **workspace** style:
  an opening docstring (title underlined with `=`, short orientation, `__Contents__`), then each
  section introduced by a `"""__Section__"""` docstring that explains the step. No banner
  comments. Full spec and example: [`skills/_style.md`](./skills/_style.md) "Generated script
  style".
- **Working directories.** Committed scripts → `scripts/`; throwaway plots and data dumps →
  `scripts/scratch/` (gitignored); reduced datasets → `output/<target>/`; downloads → `cache/`.
- **Quote absolute paths.** After a reduction or a plot, give the absolute path of the file to
  look at and offer to open it (`open` on macOS, `xdg-open` on Linux, `explorer.exe`/`wslview`
  from WSL). One offer per run.
- **Loading a product.** `astropy.io.fits` reads every file. `autoarray` is optional; guard its
  import.

---

## Downstream: where modelling lives

Modelling happens elsewhere, after the reduction has been inspected:

- Strong lenses: [`autolens_assistant`](https://github.com/PyAutoLabs/autolens_assistant) and
  [`autolens_workspace`](https://github.com/PyAutoLabs/autolens_workspace).
- Galaxies: [`autogalaxy_workspace`](https://github.com/PyAutoLabs/autogalaxy_workspace).
- Any other code that reads FITS can use `data.fits`, `noise_map.fits` and `psf.fits`.

When you hand a dataset over, pass on what the next person needs: the product used, its
maturity row, the pixel scale, and anything the inspection turned up.

## Reference & operations

Load on demand, not every session:

- **Science projects.** This repo is the copilot; a science project is a separate repo created
  through [`start-new-project`](./skills/start-new-project.md). Research that aims to move a
  maturity row is a project too, named `reduce_<instrument>_<filter>`.
- **Installation** → [`ar_setup_environment`](./skills/ar_setup_environment.md).
- **Where a row's evidence is explained** → `PyAutoReduce:docs/maturity/README.md`.
- **Instrument design notes** → `PyAutoReduce:docs/design/roadmap.md` and its neighbours.
- **Choosing a reference for the reader** → [`skills/_style.md`](./skills/_style.md) under
  "Adaptive depth".

<!-- repos_sync:history:begin -->
## Never rewrite history

Never rewrite pushed history on any repo with a remote — no `git init` over a
tracked repo, no force-push to `main`, no fresh-start "Initial commit", no
`filter-repo` / `filter-branch` / `rebase -i` on pushed branches. To get a
clean tree: `git fetch origin && git reset --hard origin/main && git clean -fd`.
<!-- repos_sync:history:end -->

<!-- repos_sync:deliverable:begin -->
## Sessions end at their deliverable

A session ends when it reports its deliverable — never arm anything that
outlives the turn to wait for CI, a review or a merge: no `send_later`, no
`subscribe_pr_activity`, `CronCreate`, `ScheduleWakeup`, `/loop`, `RemoteTrigger`
create/update/run, or `Monitor` or background loop on GitHub. Judge once, report,
stop; the human re-runs `/prm` (or the batch review) when it is green. The one
exception, the shift cockpit's stream: PyAutoMind `policy/shift_cockpit_watch.md`.
Measured: five batch members armed hourly check-ins on 2026-08-31, and a mobile
`/prm` re-armed a 60-minute `send_later` all night on 2026-09-03, draining usage.
<!-- repos_sync:deliverable:end -->

<!-- repos_sync:filing:begin -->
## Where to file

Questions, help with code or an analysis, ideas, bug reports and results from a
user or collaborator — or an agent acting for one — go to
<https://github.com/orgs/PyAutoLabs/discussions> in the matching category
(Help & Questions, Ideas & Proposals, Bugs & Errors, Show and tell;
Announcements is maintainers-only), never to this repo's Issues. An agent never
runs `gh issue create` for such a report: it drafts the title, category and
body and hands them to the human (sessions cannot create Discussions). Only the
development flow — Mind prompt → `/start_dev` → `/create_issue` → one issue per
task → PR — opens issues here. Why: `PyAutoMind/policy/community_surface.md`.
<!-- repos_sync:filing:end -->

<!-- repos_sync:standards:begin -->
## Shared standards

Before changing a shared interface, consult the applicable
[organism standard](https://github.com/PyAutoLabs/PyAutoBrain/blob/main/docs/standards.md)
on demand, identify affected consumers, and validate their adoption. Change
generated guidance at its canonical source and regenerate.
<!-- repos_sync:standards:end -->
