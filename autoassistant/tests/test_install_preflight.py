"""Regression tests for the PyAutoReduce installation preflight."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VALIDATOR = ROOT / "autoassistant" / "audit_skill_apis.py"
ENV = {
    **os.environ,
    "MPLCONFIGDIR": "/tmp/matplotlib",
}


def _run(*args: str, isolated: bool = False, env: dict[str, str] | None = None):
    command = [sys.executable]
    if isolated:
        command.append("-S")
    command.extend([str(VALIDATOR), *(args or ("--check-install",))])
    return subprocess.run(
        command,
        capture_output=True,
        text=True,
        env=env or ENV,
        timeout=180,
    )


def test_install_preflight_reports_ready_environment():
    process = _run()

    assert process.returncode == 0
    assert "[install] READY" in process.stdout
    assert f"python: {sys.executable}" in process.stdout
    assert "autoreduce:" in process.stdout
    assert "install type:" in process.stdout


def test_install_preflight_distinguishes_absent_stack():
    process = _run(isolated=True, env={**ENV, "PYTHONPATH": ""})

    assert process.returncode == 2
    assert "[install] NOT INSTALLED" in process.stderr
    assert "missing from this interpreter" in process.stderr
    assert "ar_setup_environment.md" in process.stderr


def test_install_preflight_distinguishes_broken_import(tmp_path):
    package_path = tmp_path / "autoreduce"
    package_path.mkdir()
    (package_path / "__init__.py").write_text(
        "raise RuntimeError('broken dependency')\n", encoding="utf-8"
    )

    process = _run(isolated=True, env={**ENV, "PYTHONPATH": str(tmp_path)})

    assert process.returncode == 3
    assert "[install] IMPORT FAILED" in process.stderr
    assert "autoreduce import failed: RuntimeError: broken dependency" in process.stderr
    assert "missing from this interpreter" not in process.stderr


def test_version_check_routes_absent_stack_to_install_preflight():
    process = _run("--check-version", isolated=True, env={**ENV, "PYTHONPATH": ""})

    assert process.returncode == 2
    assert "[install] NOT INSTALLED" in process.stderr
    assert "API DRIFT" not in process.stderr


def test_install_preflight_rejects_the_unrelated_pypi_project(tmp_path):
    """`pip install autoreduce` installs another project under our import name."""
    package_path = tmp_path / "autoreduce"
    package_path.mkdir()
    (package_path / "__init__.py").write_text("__version__ = '0.9'\n", encoding="utf-8")

    process = _run("--check-version", isolated=True, env={**ENV, "PYTHONPATH": str(tmp_path)})

    assert process.returncode == 3
    assert "this is not PyAutoReduce" in process.stderr
    assert "`pyautoreduce`" in process.stderr


def test_a_correct_install_needs_no_other_pyauto_package():
    """PyAutoReduce imports no modelling library, so none may be reported as missing."""
    process = _run()

    for package in ("autolens", "autogalaxy", "autofit", "autoarray", "autonerves"):
        assert package not in process.stdout
