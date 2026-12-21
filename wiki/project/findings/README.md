# wiki/project/findings/

One file per **finding**: a dated, one-sentence claim, the evidence behind it, and what it changed.
The journal records what was done; a finding records what was *learned*, in a sentence a
collaborator can read without the journal.

Name a file `YYYY-MM-DD-<short-slug>.md` and copy it from
[`../_finding_template.md`](../_finding_template.md):

| Field | Required | What it holds |
|---|---|---|
| `date` | yes | When the finding was reached. |
| `claim` | yes | One sentence. |
| `status` | yes | `draft`, `confirmed` or `retracted`. |
| `drafted_by` | yes | `agent` or `human`. |
| `confirmed` | when confirmed | The date the user confirmed it. |
| `evidence` | no | A list of `target: <output folder>` or `figure: <PNG path inside the project>`. |
| `changed` | no | One sentence on what it changed. |

- **An agent may draft a finding.** It stays `status: draft` and the user is told it is a draft.
- **Only the user confirms one**, in their own words. Then set `status: confirmed` and the date.
- **A wrong finding is retracted, not deleted.** Set `status: retracted` and say why.

A finding is not a maturity verdict. Whether a kind of reduction has passed is recorded in
PyAutoReduce, after review; see [`start-new-project`](../../../skills/start-new-project.md) for how
to hand evidence over.
