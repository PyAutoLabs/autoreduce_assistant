# skills/

Each skill is one Markdown file that teaches an agent, and through it the user, one data-reduction task with
PyAutoReduce. Skills say *how*. The [core wiki](../wiki/core/index.md) says *what* and *why*.

## Published skills

### Set up

- [`ar_setup_environment.md`](./ar_setup_environment.md): install PyAutoReduce from source, with the extras
  each telescope needs. Never `pip install autoreduce`.
- [`ar_audit_skill_apis.md`](./ar_audit_skill_apis.md): check that these skills still match the installed
  package.

### Reduce

- [`ar_choose_product.md`](./ar_choose_product.md): mosaic or individual exposures? Start here for "should I
  drizzle?".
- [`ar_reduce_target.md`](./ar_reduce_target.md): describe a target and reduce it.
- [`ar_hst_wfc3_ir_f160w_exposures.md`](./ar_hst_wfc3_ir_f160w_exposures.md): Hubble WFC3/IR F160W, as
  individual exposures. *Gated on the stars bar.*

### Check

- [`ar_read_dataset_record.md`](./ar_read_dataset_record.md): read how a dataset was made and what its warnings
  mean.
- [`ar_judge_psf.md`](./ar_judge_psf.md): test a PSF on stars, and choose a PSF route.
- [`ar_calibrate_noise.md`](./ar_calibrate_noise.md): check the noise map against blank sky.
- [`ar_check_centring_and_frame.md`](./ar_check_centring_and_frame.md): is the lens at the centre, and which way
  up is the image?

### Read and record

- [`ar_ingest_paper.md`](./ar_ingest_paper.md): add a paper to the literature record.
- [`start-new-project.md`](./start-new-project.md): start a separate science project.
- [`feedback.md`](./feedback.md): draft feedback for the maintainers. Nothing is posted for you.
- [`contribute-upstream.md`](./contribute-upstream.md): propose a change to this assistant.

### For authors

- [`_style.md`](./_style.md): the writing guide. Read it before you add or edit a skill.
- [`_bootstrap_skill.md`](./_bootstrap_skill.md): how to write a skill for a task that has none.

## How gating works

A skill for one instrument, filter and product names the maturity bar it needs in its frontmatter, and it is
published only while PyAutoReduce's maturity record says that bar has `passed`. A person decides each verdict.
The general skills are always published, and check the record first. See
[the maturity record](../wiki/core/concepts/maturity_record.md).

```yaml
requires_maturity: <instrument> <filter> <product> <bar>
maturity_record: PyAutoReduce:autoreduce/maturity.yaml
```

## Waiting on a ruling

- `ar_hst_acs_f814w_mosaic`: Hubble ACS F814W, as a mosaic. It is written but hidden, because the stars bar for
  that row is not yet passed. **Don't use it or offer it.** For F814W, use `ar_choose_product` and
  `ar_reduce_target`, and tell the user the status.

## Conventions

- Reduction skills are named `ar_<task>.md`. Project skills use plain names with hyphens. Files that start with
  `_` are for authors and are never published.
- Cite code and documents as `Project:path/from/its/root`, listed in [`../sources.yaml`](../sources.yaml).
- Quote numbers from a cited file, never from memory.
- After adding or renaming a skill, regenerate the discovery files from a PyAutoLabs workspace, and commit them
  with the skill:

```bash
bash "${PYAUTO_BRAIN:-organs/PyAutoBrain}/bin/install.sh" --write-project-discovery autoreduce_assistant
bash "${PYAUTO_BRAIN:-organs/PyAutoBrain}/bin/install.sh" --check-project-discovery autoreduce_assistant
```
