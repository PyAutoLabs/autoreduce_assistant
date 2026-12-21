"""autoassistant: internal tooling for the PyAutoReduce Assistant.

The assistant's own maintenance tooling: the API check and code gate
(`audit_skill_apis.py`), its preflight helper (`refresh_api_docs.py`), the benchmark
harness (`benchmark.py`), the literature citation checks (`literature.py`), the notebook
converter (`to_notebook.py`), the Colab instruction map (`colab_contexts.py`), and their
tests. It is *not* user science code: a user's reduction scripts live in `scripts/`. See
the root `AGENTS.md` for the repo layout.
"""
