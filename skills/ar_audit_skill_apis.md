---
name: ar_audit_skill_apis
description: Check that the PyAutoReduce code, file citations and links in this assistant's skills and wiki are still true for the installed package. Use after upgrading PyAutoReduce, before publishing an edited skill, or when a documented call fails. Not for checking a dataset.
---

# Auditing the documented API

Skills and wiki pages make claims about a package that keeps changing. This skill checks them. Run everything
from the root of this repository, with PyAutoReduce importable. If it isn't, start with
[`ar_setup_environment`](./ar_setup_environment.md).

## The checks

```bash
python autoassistant/audit_skill_apis.py --check-install     # does the package import, and from where?
python autoassistant/audit_skill_apis.py --check-version     # has a public name been removed?
python autoassistant/audit_skill_apis.py --scope all         # does every cited name exist?
python autoassistant/audit_skill_apis.py --check-citations   # does every Project:path file exist?
```

Check code you have just written before you run it:

```bash
python autoassistant/audit_skill_apis.py --file scripts/my_reduction.py
```

## Check a call by hand

Don't guess a name or a keyword. Ask the installed package:

```python
import dataclasses
import inspect

import autoreduce

print(inspect.signature(autoreduce.reduce_target))
for field in dataclasses.fields(autoreduce.TargetSpec):
    print(field.name, "=", field.default)
```

`autoreduce.maturity` and `autoreduce.report` are functions that share a name with a module. To reach the
module's helpers, import them by name:

```python
from autoreduce.maturity import load_record
from autoreduce.report.text import MATURITY_INSTRUMENT
```

## When a check fails

- **A cited name is gone.** The page is wrong. Read the source, fix the page, and run the check again.
- **Names were removed but none is cited.** Say which in the commit message, then refresh the baseline with
  `--write-baseline`.
- **Never refresh the baseline just to clear a failure.** That hides a real break.

## What the audit can't see

- **Numbers.** Open the cited file and compare. They change when the evidence is rerun.
- **Maturity.** Statuses change without any change to the API. Read `autoreduce.maturity()`, and compare each
  gated skill's `requires_maturity` line with the live row.

## What to check at the end

- All four commands exit cleanly.
- Every number you touched still matches its source.
- No page states a maturity status as if it were permanent.
