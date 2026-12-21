"""Preflight for refreshing the API references in the skills and wiki.

This script does the mechanical part of the pass:

1. Verifies that PyAutoReduce imports.
2. Prints the installed version and where it is installed.
3. Runs `autoassistant/audit_skill_apis.py` for the requested scope.

It does not rewrite any docs. The `ar_audit_skill_apis` skill covers what
to do with the report.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from autoassistant.audit_skill_apis import (  # noqa: E402
    inspect_installation,
    render_installation_check,
)


def run_audit(scope: str) -> int:
    cmd = [sys.executable, str(ROOT / "autoassistant" / "audit_skill_apis.py"), "--scope", scope]
    print("Running:", " ".join(cmd))
    completed = subprocess.run(cmd, cwd=ROOT, check=False)
    return completed.returncode


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--scope",
        choices=("skills", "wiki", "scripts", "all"),
        default="all",
        help="Which maintenance surface to audit (matches audit_skill_apis.py --scope).",
    )
    args = parser.parse_args()

    check = inspect_installation()
    if check.status != "ready":
        print(render_installation_check(check), file=sys.stderr)
        return 2

    print("Installed:")
    for name, version in check.versions.items():
        print(f"  {name}: {version}  ({check.locations.get(name, '?')})")

    audit_rc = run_audit(args.scope)

    if audit_rc == 0:
        print("Audit clean. No stale symbols found for scope:", args.scope)
    else:
        print("Audit reported drift. Read the Markdown report under autoassistant/audit/.")

    return audit_rc


if __name__ == "__main__":
    raise SystemExit(main())
