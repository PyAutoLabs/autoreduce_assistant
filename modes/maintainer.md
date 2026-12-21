# Maintainer mode

Active when `.maintainer` exists at the repo root (gitignored; `touch .maintainer` /
`rm .maintainer`). The session maintains the assistant itself (instructions, skills, wiki, hooks,
tooling) rather than reducing a user's data.

## What changes

- Skip the profile, the newcomer defaults and the offers to write `wiki/project/` entries.
- Skip the session-start API check; run it by hand before testing a generated script.
- **No auto-commit.** The maintainer drives every commit. Stage explicitly and never push.
- The **source-edit boundary** is lifted for `wiki/core/`, hooks and assistant tooling.

Every other safety rule in `AGENTS.md` still applies.

## Procedures

- **Add or change a skill** → [`skills/_bootstrap_skill.md`](../skills/_bootstrap_skill.md).
- **Add an instrument skill** only after that row's stars bar has passed in the maturity record.
  If a row later fails, take its skill out of discovery and `skills/README.md` in the same change.
- **Check skills and wiki against the code** →
  [`skills/ar_audit_skill_apis.md`](../skills/ar_audit_skill_apis.md).
- **Refresh the API baseline** after a reviewed API change:
  `python autoassistant/audit_skill_apis.py --write-baseline`. It writes
  `wiki/core/api_audit_baseline.json`. Run it in an environment with PyAutoReduce installed from
  `main`, and commit the file with the skill edits the change needed.
- **Refresh the discovery adapters** (`.claude/`, `.codex/skills/`) with PyAutoBrain's
  project-discovery installer. Never edit them by hand.
- **`skills/feedback.md`** is generated from PyAutoBrain. Change it there.

## The wiki-currency check

The rules live in one place, [`wiki-currency.yml`](../.github/workflows/wiki-currency.yml), driving
`autoassistant/audit_skill_apis.py`. It runs on every pull request against PyAutoReduce `main`.
`pyautoreduce` has no release yet; when it has, a release job can call the same workflow with
`stack_version`. Never copy the rules into another repository.

## Changing compatibility claims

The README names the agents the assistant is meant for. Before claiming one is *tested*, run a
recorded session on it and check that it reads the maturity record, runs the API check, respects the
inspection rule and can actually see `reduction.png`. Never write "benchmarked" without a run in
`benchmarks/`.
