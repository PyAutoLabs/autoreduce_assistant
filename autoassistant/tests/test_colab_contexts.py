"""Pin `colab/contexts.yaml` and the stamping of a notebook with it.

Stdlib + PyYAML, fast: nothing is executed.
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path

from autoassistant import colab_contexts

NOTEBOOK_NAME = "autoreduce_workspace/notebooks/guides/noise_maps.ipynb"


def test_mapping_is_sound():
    assert colab_contexts.check() == []


def test_first_matching_entry_wins_and_the_rest_get_the_default():
    contexts = colab_contexts.load()
    label, skills = colab_contexts.match(contexts, NOTEBOOK_NAME)
    assert label == NOTEBOOK_NAME
    assert skills[0] == "ar_calibrate_noise"
    assert colab_contexts.match(contexts, "autoreduce_workspace/other.ipynb") == (
        "default",
        contexts["default"]["skills"],
    )


def test_only_general_skills_are_mapped():
    """A notebook outlives the record it was stamped beside, so no map entry may carry a
    skill for one instrument's reduction: its stars bar could change."""
    contexts = colab_contexts.load()
    entries = [contexts["default"], *contexts["contexts"]]
    instruments = ("ar_hst_", "ar_jwst_", "ar_keck_", "ar_alma_", "ar_survey")
    assert not [s for e in entries for s in e["skills"] if s.startswith(instruments)]


def test_context_id_matches_pyautohands():
    # PyAutoHands' build_util.gemini_context_id derives ids the same way: one id per project.
    assert colab_contexts.context_id("autoreduce") == str(
        uuid.uuid5(uuid.NAMESPACE_URL, "https://github.com/PyAutoLabs/colab-gemini/autoreduce")
    )


def test_apply_changes_metadata_only(tmp_path):
    notebook = {
        "cells": [{"cell_type": "markdown", "id": "cell-0", "metadata": {}, "source": ["Hi é"]}],
        "metadata": {"colab": {"provenance": []}, "kernelspec": {"name": "python3"}},
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    path = tmp_path / "x.ipynb"
    path.write_text(json.dumps(notebook, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    colab_contexts.apply(path, NOTEBOOK_NAME)
    colab_contexts.apply(path, NOTEBOOK_NAME)  # idempotent
    stamped = json.loads(path.read_text())
    assert stamped["cells"] == notebook["cells"]
    assert stamped["metadata"]["colab"]["provenance"] == []
    assert len(stamped["metadata"]["colab"]["aiContexts"]) == 1
    assert path.read_text().endswith("}\n") and "Hi é" in path.read_text()
