# pyauto-api-gate: skip — this file contains intentional stale-symbol fixtures.
"""Regression tests for the pre-execution PyAutoReduce API gate.

They pin the mistakes the gate exists for: a name that does not exist
(`from autoreduce import DrizzlePipeline`), a `TargetSpec` setting that does not exist
(`pixfraction=`), the unrelated PyPI project (`pip install autoreduce`), and a modelling
library imported into a reduction script. The current-correct calls must NOT be flagged.

Two layers are covered: the validator modes (`audit_skill_apis.py --code/--file`) and the
PreToolUse hook (`.claude/hooks/validate_pyauto_code.py`). Both shell out using
`sys.executable`, so the tests resolve symbols against the same install pytest runs under
(source `activate.sh` first).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
VALIDATOR = ROOT / "autoassistant" / "audit_skill_apis.py"
HOOK = ROOT / ".claude" / "hooks" / "validate_pyauto_code.py"

GOOD = (
    "from autoreduce import TargetSpec, reduce_target; "
    "spec = TargetSpec(name=target, ra=2.0, dec=0.1, final_scale=0.05)"
)
GOOD_DOTTED = "import autoreduce; rows = autoreduce.maturity(product=wanted)"
GOOD_SUBMODULE = "import autoreduce.noise.rms as rms"
# `autoreduce.maturity` is a function as an attribute and a module as an import path.
GOOD_REBOUND_MODULE = "from autoreduce.maturity import load_record"
STALE_NAME = "from autoreduce import DrizzlePipeline; DrizzlePipeline().run()"
STALE_DOTTED = "import autoreduce; autoreduce.reduce_lens(spec)"
STALE_MODULE = "import autoreduce.drizzle_pipeline"

IDIOM_MODELLING_IMPORT = "from autoreduce import TargetSpec; import autolens as al"
IDIOM_PIP = "pip install autoreduce"

# Keep the matplotlib cache writable in sandboxed/CI runs.
ENV = {
    **os.environ,
    "MPLCONFIGDIR": "/tmp/matplotlib",
}


def _run_validator(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(VALIDATOR), *args],
        capture_output=True, text=True, env=ENV, timeout=180,
    )


def _run_hook(command: str, *, env_extra: dict | None = None) -> subprocess.CompletedProcess:
    payload = {"tool_name": "Bash", "cwd": str(ROOT),
               "hook_event_name": "PreToolUse",
               "turn_id": "codex-turn", "tool_use_id": "codex-call",
               "tool_input": {"command": command}}
    return _run_hook_payload(payload, env_extra=env_extra)


def _run_hook_payload(payload, *, env_extra=None) -> subprocess.CompletedProcess:
    body = payload if isinstance(payload, str) else json.dumps(payload)
    return subprocess.run(
        [sys.executable, str(HOOK)],
        input=body, capture_output=True, text=True,
        env={**ENV, **(env_extra or {})}, timeout=180,
    )


def _decision(proc: subprocess.CompletedProcess) -> str | None:
    """Return the hook's permissionDecision, or None for a silent allow."""
    out = proc.stdout.strip()
    if not out:
        return None
    return json.loads(out)["hookSpecificOutput"]["permissionDecision"]


# --- validator (--code / --file) -------------------------------------------------------
def test_validator_passes_current_api():
    assert _run_validator("--code", GOOD).returncode == 0


def test_validator_passes_current_submodule_import():
    assert _run_validator("--code", GOOD_SUBMODULE).returncode == 0


def test_validator_passes_dotted_api():
    assert _run_validator("--code", GOOD_DOTTED).returncode == 0


def test_validator_passes_a_module_whose_name_the_package_rebinds():
    assert _run_validator("--code", GOOD_REBOUND_MODULE).returncode == 0


def test_validator_flags_stale_imported_name():
    proc = _run_validator("--code", STALE_NAME)
    assert proc.returncode == 2
    assert "DrizzlePipeline" in proc.stderr


def test_validator_flags_stale_dotted_name():
    proc = _run_validator("--code", STALE_DOTTED)
    assert proc.returncode == 2
    assert "autoreduce.reduce_lens" in proc.stderr


def test_validator_flags_stale_module():
    proc = _run_validator("--code", STALE_MODULE)
    assert proc.returncode == 2
    assert "drizzle_pipeline" in proc.stderr
    assert "no such module" in proc.stderr


def test_validator_file_mode(tmp_path):
    script = tmp_path / "stale.py"
    script.write_text(f"{STALE_NAME}\n", encoding="utf-8")
    assert _run_validator("--file", str(script)).returncode == 2
    assert _run_validator("--file", str(tmp_path / "missing.py")).returncode == 2


# --- hook ------------------------------------------------------------------------------
def test_hook_denies_stale_snippet():
    proc = _run_hook(f"{sys.executable} -c '{STALE_NAME}'")
    assert _decision(proc) == "deny"
    assert "DrizzlePipeline" in proc.stdout


def test_hook_denies_stale_module():
    proc = _run_hook(f'{sys.executable} -c "{STALE_MODULE}"')
    assert _decision(proc) == "deny"


def test_hook_allows_current_api():
    assert _decision(_run_hook(f"{sys.executable} -c '{GOOD}'")) is None


def test_hook_allows_non_pyauto_python():
    assert _decision(_run_hook(f"{sys.executable} -c 'import numpy as np; np.zeros(3)'")) is None


def test_hook_allows_non_python_command_without_import():
    # Pre-screen must short-circuit (no autoreduce import) — assert both allow and speed.
    proc = _run_hook("ls -la /tmp")
    assert _decision(proc) is None


@pytest.mark.parametrize("payload", ["not-json", "[]", '{"tool_input":7}'])
def test_codex_malformed_payload_fails_open_without_crashing(payload):
    proc = _run_hook_payload(payload)
    assert proc.returncode == 0
    assert proc.stdout == ""
    assert proc.stderr == ""


def test_codex_project_config_registers_the_shared_api_gate():
    config = json.loads((ROOT / ".codex" / "hooks.json").read_text())
    groups = config["hooks"]["PreToolUse"]
    bash = next(group for group in groups if group["matcher"] == "Bash")
    command = bash["hooks"][0]["command"]
    assert "git rev-parse --show-toplevel" in command
    assert ".claude/hooks/validate_pyauto_code.py" in command


def test_hook_allows_non_python_command_that_mentions_py_file(tmp_path):
    script = tmp_path / "mentions_stale_api.py"
    script.write_text(f"{STALE_NAME}\n", encoding="utf-8")

    proc = _run_hook(f"echo {script}")

    assert _decision(proc) is None


def test_hook_allows_grep_of_pyauto_file(tmp_path):
    script = tmp_path / "grep_target.py"
    script.write_text(
        "import autoreduce.noise.rms as rms\n"
        f"{STALE_NAME}\n",
        encoding="utf-8",
    )

    proc = _run_hook(f"grep -n autoreduce.noise {script}")

    assert _decision(proc) is None


def test_hook_allows_non_python_count_option_with_pyauto_pattern(tmp_path):
    script = tmp_path / "grep_count_target.py"
    script.write_text("autoreduce.reduce_lens\n", encoding="utf-8")

    proc = _run_hook(f"grep -c autoreduce.reduce_lens {script}")

    assert _decision(proc) is None


def test_hook_escape_hatch():
    proc = _run_hook(f"{sys.executable} -c '{STALE_NAME}'", env_extra={"PYAUTO_SKIP_API_GATE": "1"})
    assert _decision(proc) is None


def test_hook_escape_hatch_command_prefix():
    # The documented per-command form: the env var is a prefix on the command itself,
    # so it never reaches the hook's own environment — the hook must detect it in the
    # command text.
    proc = _run_hook(f"PYAUTO_SKIP_API_GATE=1 {sys.executable} -c '{STALE_NAME}'")
    assert _decision(proc) is None


def test_hook_validates_py_file_argument(tmp_path):
    good = tmp_path / "good.py"
    good.write_text(f"{GOOD}\n", encoding="utf-8")
    assert _decision(_run_hook(f"{sys.executable} {good}")) is None

    bad = tmp_path / "bad.py"
    bad.write_text(f"{STALE_NAME}\n", encoding="utf-8")
    assert _decision(_run_hook(f"{sys.executable} {bad}")) == "deny"


# --- the unrelated PyPI project ---------------------------------------------------------
@pytest.mark.parametrize(
    "command",
    [
        "pip install autoreduce",
        "pip install --upgrade 'autoreduce==0.9'",
        "python -m pip install numpy autoreduce[hst]",
        "source .venv/bin/activate && pip3 install autoreduce",
    ],
)
def test_hook_denies_installing_the_unrelated_project(command):
    proc = _run_hook(command)
    assert _decision(proc) == "deny"
    assert "pyautoreduce" in proc.stdout


@pytest.mark.parametrize(
    "command",
    [
        'pip install "pyautoreduce @ git+https://github.com/PyAutoLabs/PyAutoReduce"',
        "pip install pyautoreduce",
        'pip install "pyautoreduce[hst,frames]"',
        "pip install ./sources/PyAutoReduce",
        "pip install -e /src/autoreduce",
        "pip uninstall autoreduce",
        "grep -rn 'pip install autoreduce' skills",
    ],
)
def test_hook_allows_the_right_install_and_mentions(command):
    assert _decision(_run_hook(command)) is None


# --- idiom deny-list (validator --code / --lint-idioms) --------------------------------
def test_validator_flags_a_modelling_import_in_a_reduction_script():
    proc = _run_validator("--code", IDIOM_MODELLING_IMPORT)
    assert proc.returncode == 2
    assert "modelling-import-in-reduction" in proc.stderr
    assert "separate modelling script" in proc.stderr  # the replacement is surfaced


def test_validator_ignores_modelling_code_that_does_not_reduce():
    # A project's modelling scripts are not reduction scripts; the gate has no view on them.
    assert _run_validator("--code", "import autolens as al").returncode == 0


def test_hook_denies_a_modelling_import_in_a_reduction_script():
    proc = _run_hook(f'{sys.executable} -c "{IDIOM_MODELLING_IMPORT}"')
    assert _decision(proc) == "deny"
    assert "modelling-import-in-reduction" in proc.stdout


def _lint_page(tmp_path, body: str) -> subprocess.CompletedProcess:
    # A minimal tree (sources.yaml marks the root) with one wiki page.
    (tmp_path / "sources.yaml").write_text("projects: []\n", encoding="utf-8")
    page = tmp_path / "wiki" / "core" / "concepts" / "planted.md"
    page.parent.mkdir(parents=True)
    page.write_text(f"# Planted\n\n{body}\n", encoding="utf-8")
    return _run_validator("--lint-idioms", "--root", str(tmp_path))


def test_lint_idioms_flags_planted_doc(tmp_path):
    proc = _lint_page(tmp_path, f"```bash\n{IDIOM_PIP}\n```")
    assert proc.returncode == 1
    assert "planted.md" in proc.stderr
    assert "pip-install-unrelated-autoreduce" in proc.stderr


@pytest.mark.parametrize(
    "body",
    [
        '```bash\npip install "pyautoreduce @ git+https://github.com/PyAutoLabs/PyAutoReduce"\n```',
        "```bash\npip install -e ../autoreduce\n```",
        f"Never run `{IDIOM_PIP}`: that name belongs to another project.",
        # Showing the downstream load in a page is legitimate.
        "```python\nfrom autoreduce import reduce_target\n```\n\n```python\nimport autolens as al\n```",
    ],
)
def test_lint_idioms_clean_tree(tmp_path, body):
    assert _lint_page(tmp_path, body).returncode == 0


# --- broken-stack handling (import failure is an env problem, not symbol drift) --------
def _load_validator_module():
    import importlib.util

    spec = importlib.util.spec_from_file_location("audit_skill_apis_under_test", VALIDATOR)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # dataclasses resolve fields via sys.modules
    spec.loader.exec_module(mod)
    return mod


def test_validate_source_reports_broken_stack_once_not_stale():
    mod = _load_validator_module()
    wall = "RuntimeError('broken dependency" + " x" * 200 + "')"
    mod._module_cache["autoreduce"] = None
    mod._import_errors["autoreduce"] = wall

    n_stale, lines, import_failed = mod.validate_source(
        "autoreduce.TargetSpec; autoreduce.report; autoreduce.maturity"
    )

    assert n_stale == 0 and lines == []  # broken stack is never "stale symbols"
    assert list(import_failed) == ["autoreduce"]  # reported once, not per symbol
    assert len(import_failed["autoreduce"]) <= 201  # truncated, not the full wall


def test_validate_source_ignores_an_optional_package_that_is_not_installed():
    mod = _load_validator_module()
    mod._module_cache["autoarray"] = None
    mod._import_errors["autoarray"] = "ModuleNotFoundError('autoarray')"

    assert mod.validate_source("import autoarray as aa\naa.Imaging.from_fits") == (0, [], {})


def test_render_installation_check_groups_identical_errors():
    mod = _load_validator_module()
    check = mod.InstallationCheck(
        status="import_failed", python="py", prefix="env",
        versions={}, locations={}, missing=[],
        errors={name: "Boom: identical wall" for name in ("one", "two")},
        install_kind="unknown", cache_defaults={},
    )

    text = mod.render_installation_check(check)

    assert text.count("Boom: identical wall") == 1
    assert "one, two import failed" in text


# --- clause scoping (F5: python context must not leak across ; && || |) ---------
def test_hook_allows_grep_of_pyauto_file_after_a_python_clause(tmp_path):
    # The exact 2026-07-17 false positive: an earlier `python -c` clause
    # latched saw_python, so the grep clause's .py argument was scanned and
    # blocked. A pure grep of a source file must ALLOW regardless of a prior
    # python clause.
    script = tmp_path / "grep_after_python.py"
    script.write_text(f"{STALE_NAME}\n", encoding="utf-8")
    proc = _run_hook(f'{sys.executable} -c "import yaml" ; grep -c autoreduce {script}')
    assert _decision(proc) is None


def test_hook_denies_stale_python_c_in_a_later_clause():
    # Scoping must not hide real python-executed code that follows a separator.
    proc = _run_hook(f'echo start && {sys.executable} -c "{STALE_NAME}"')
    assert _decision(proc) == "deny"


def test_hook_allows_grep_piped_into_python(tmp_path):
    # grep <file.py> | python -c "..." — the .py belongs to grep's clause, not
    # python's, so it must not be scanned; the python snippet has no symbol.
    script = tmp_path / "piped.py"
    script.write_text(f"{STALE_NAME}\n", encoding="utf-8")
    proc = _run_hook(f'grep -n autoreduce {script} | {sys.executable} -c "import io"')
    assert _decision(proc) is None


# --- call-signature checks -------------------------------------------------------------
# Every symbol resolves, yet the call passes a setting the installed class does not take.
CALL_BAD_KWARG = (
    "from autoreduce import TargetSpec\n"
    'TargetSpec(name="t", ra=2.0, dec=0.1, pixfraction=0.8)'
)
CALL_GOOD_KWARGS = (
    "from autoreduce import TargetSpec\n"
    'TargetSpec(name="t", ra=2.0, dec=0.1, final_pixfrac=0.8)'
)
# Never judged: `**mapping` unpacking.
CALL_UNPACKED = 'from autoreduce import TargetSpec\nTargetSpec(name="t", **settings)'
CALL_DOTTED_BAD = 'import autoreduce\nautoreduce.maturity(band="F160W")'
CALL_ALIASED_BAD = 'from autoreduce import maturity as record\nrecord(band="F160W")'
CALL_TOO_MANY_POSITIONAL = (
    "import autoreduce\nautoreduce.maturity(" + ", ".join(["x"] * 60) + ")"
)


def test_validator_flags_unknown_keyword_argument():
    proc = _run_validator("--code", CALL_BAD_KWARG)
    assert proc.returncode == 2
    assert "STALE-CALL" in proc.stderr
    assert "pixfraction" in proc.stderr
    assert "accepts: name, ra, dec" in proc.stderr  # the accepted names are the hint


@pytest.mark.parametrize("code", [CALL_DOTTED_BAD, CALL_ALIASED_BAD])
def test_validator_checks_dotted_and_renamed_calls(code):
    proc = _run_validator("--code", code)
    assert proc.returncode == 2
    assert "`band`" in proc.stderr


def test_validator_passes_accepted_keyword_arguments():
    assert _run_validator("--code", CALL_GOOD_KWARGS).returncode == 0


def test_validator_does_not_judge_unpacking():
    assert _run_validator("--code", CALL_UNPACKED).returncode == 0


def test_validator_flags_too_many_positional_arguments():
    proc = _run_validator("--code", CALL_TOO_MANY_POSITIONAL)
    assert proc.returncode == 2
    assert "positional arguments given" in proc.stderr


def test_validator_checks_markdown_code_with_file_line_numbers(tmp_path):
    doc = tmp_path / "skill.md"
    doc.write_text(
        "# A skill\n\n```python\n" + CALL_BAD_KWARG + "\n```\n\n"
        "```bash\npython run.py --pixfraction=0.8\n```\n",
        encoding="utf-8",
    )
    proc = _run_validator("--file", str(doc))
    assert proc.returncode == 2
    assert "line 5" in proc.stderr  # the call sits on line 5 of the Markdown file
    assert proc.stderr.count("STALE-CALL") == 1  # the bash block is not Python


def test_validator_carries_imports_across_a_page_s_code_blocks(tmp_path):
    doc = tmp_path / "skill.md"
    doc.write_text(
        "```python\nfrom autoreduce import TargetSpec\n```\n\n"
        '```python\nspec = TargetSpec(name="t", ra=2.0, dec=0.1, pixfraction=0.8)\n```\n',
        encoding="utf-8",
    )
    proc = _run_validator("--file", str(doc))
    assert proc.returncode == 2
    assert "line 6" in proc.stderr


def test_hook_denies_unknown_keyword_argument():
    snippet = CALL_BAD_KWARG.replace("\n", "; ").replace('"', "'")
    assert _decision(_run_hook(f'{sys.executable} -c "{snippet}"')) == "deny"


# --- region opt-out + AGENTS.md scope ----------------------------------------------------
REGION_OFF = (
    "import autoreduce\n"
    "# pyauto-api-gate: off  (deliberate removed-API example)\n"
    "autoreduce.reduce_lens\n"
    "# pyauto-api-gate: on\n"
)


def test_gate_off_region_is_not_checked():
    assert _run_validator("--code", REGION_OFF).returncode == 0


def test_code_after_gate_on_is_checked_again():
    proc = _run_validator("--code", REGION_OFF + "autoreduce.reduce_lens\n")
    assert proc.returncode == 2
    assert "reduce_lens" in proc.stderr


def test_agents_md_is_in_scope_and_clean(tmp_path):
    """AGENTS.md is the most-copied file in the repo: `--scope instructions` (and so
    `--scope all`, which CI runs) audits it."""
    proc = _run_validator("--scope", "instructions", "--out", str(tmp_path / "r.md"))
    assert proc.returncode == 0, proc.stderr
    assert "scanned 1 files" in proc.stderr


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
