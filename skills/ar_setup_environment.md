---
name: ar_setup_environment
description: Install and check PyAutoReduce (the package `autoreduce`), including the extras each telescope needs and the PyPI name trap. Use for a first install, when `import autoreduce` fails or imports the wrong package, or when a reduction stops on a missing dependency. Not for running a reduction.
---

# Setting up PyAutoReduce

**Never run `pip install autoreduce`.** That name on PyPI belongs to an unrelated project
(`PyAutoReduce:pyproject.toml`). Our distribution is called `pyautoreduce`, and it is not on PyPI yet
(`autoreduce_workspace:scripts/start_here.py`). Install it from GitHub. The package you import is
`autoreduce`.

## Ask

- *"Which telescope is your data from?"* It decides the extras.
- *"Do you want a new virtual environment, or an existing one?"* A new one is safer: the Hubble tools pin many
  packages.

You need Python 3.12 or later (`PyAutoReduce:pyproject.toml`).

## Install

For Hubble:

```bash
python -m venv .venv
source .venv/bin/activate
pip install "pyautoreduce[hst] @ git+https://github.com/PyAutoLabs/PyAutoReduce"
```

To change the code, or pin a commit, use a checkout:

```bash
git clone https://github.com/PyAutoLabs/PyAutoReduce
pip install -e "./PyAutoReduce[hst]"
```

| Extra | Adds | You need it for |
|---|---|---|
| `hst` | drizzlepac and its tools | Any Hubble reduction |
| `keck` | KOA archive access, drizzle | Keck NIRC2 |
| `frames` | deepCR | ACS and WFC3/UVIS individual exposures, or `cr_method="deepcr"` |
| `starred` | STARRED (GPL licence, uses JAX) | `psf_backend="starred"` |
| `psf` | psfr, stpsf | Model PSF tools |

Combine extras with commas, such as `[hst,frames]`. WFC3/IR exposures don't need `frames`. JWST needs STScI's
`jwst` package, and ALMA needs `casatools` and `casatasks`, both installed separately
(`autoreduce_workspace:scripts/start_here.py`).

To load the results, also install `autoarray` or `autolens`. Reading a maturity record or an existing dataset
needs no extras.

## Check it

```python
from importlib.metadata import version

import autoreduce

print("pyautoreduce", version("pyautoreduce"), "from", autoreduce.__file__)
for row in autoreduce.maturity():
    print(row.instrument, row.filter, row.product, "| stars:", row.bar1_stars.label)
```

- **`autoreduce` has no `maturity` or `TargetSpec`:** the wrong PyPI package is installed. Run
  `pip uninstall autoreduce`, then install as above.
- **`PackageNotFoundError` but the import works:** you are running from a source folder on `PYTHONPATH`. That
  is fine for development. Record the commit, because `autoreduce.__version__` won't identify the code.

Then run the assistant's own check:

```bash
python autoassistant/audit_skill_apis.py --check-version
```

## Know before the first reduction

- It needs network access and disk space. The first run can take minutes to hours
  (`autoreduce_workspace:README.md`).
- Looking up Hubble's calibration files is slow the first time. Quiet is not the same as stuck.
- `AUTOREDUCE_OFFLINE=1` stops the library PSF from being downloaded. Without a local copy the reduction
  stops and says so. `AUTOREDUCE_STDPSF_DIR` points at a folder that already has the files.
- If your home folder is read-only, set `MPLCONFIGDIR` to a writable one.

## What to check before you move on

- The import path is the PyAutoReduce you meant to use.
- The maturity record prints.
- The extra for the user's telescope is installed.

Next: [`ar_reduce_target`](./ar_reduce_target.md).
