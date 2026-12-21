# Scripts

This folder holds the reduction scripts you write with the assistant. A fresh clone ships none:
they are written for your targets. Use `scripts/scratch/` (gitignored) for throwaway checks.

Rules for every script here:

- Follow the **Generated script style** in [`skills/_style.md`](../skills/_style.md): a title and
  `__Contents__` docstring, then `"""__Section__"""` docstrings.
- One script per target or per sample. Name it for what it reduces, for example
  `reduce_ngc1234_f160w.py`.
- Pass `final_scale` explicitly, and absolute `cache_root` and `output_root` paths.
- State the reduction's maturity status and the date it was read in the opening docstring.
- Never import `autolens`, `autogalaxy` or `autofit`. Modelling goes in a separate script,
  outside this repository or in its own science project.
- A sample runs its targets in a loop, one at a time, so they can share the exposure cache.

Reduced datasets go to `output/<target>/`, downloads to `cache/`. Both are gitignored.

For something to adapt, see `autoreduce_workspace:scripts/` and the
[`ar_reduce_target`](../skills/ar_reduce_target.md) skill.
