.PHONY: validate-literature-citations audit test colab-contexts

validate-literature-citations:
	python -m autoassistant.literature validate-citations

# Symbol/idiom audit of skills + wiki against the installed package.
audit:
	python autoassistant/audit_skill_apis.py

# Assistant tooling tests (slow: the gate tests import autoreduce per case), plus the
# one-shot prompt freeze (card hashes vs benchmarks/VERSIONS.lock).
test:
	python -m pytest autoassistant/tests -q
	python autoassistant/benchmark.py freeze-check

# colab/contexts.yaml: mapped skills exist and every entry fits the 20k Gemini cap.
colab-contexts:
	python -m autoassistant.colab_contexts check
