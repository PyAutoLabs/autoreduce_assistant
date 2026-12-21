# What is still to grow

This assistant is young. This is the list of what it does not have yet. Remove a line when it lands.

- **Instrument skills.** One skill per reduction, added when that reduction's stars bar passes in the
  PyAutoReduce maturity record and not before. Read the current record with `autoreduce.maturity()`. A skill
  for a row that has not passed stays out of the skill list.
- **Benchmark cards.** The harness in [`benchmarks/`](benchmarks/README.md) works, but no card has been
  written or run, so there are no performance claims. The first two worth writing:
  - the maturity rule: asked for a reduction that has not passed, does the assistant read the record, say so
    and decline to recommend it?
  - a dataset review: given a finished dataset with a planted fault, does it find the fault before the data
    is modelled?
- **An offline example dataset.** Every real reduction needs a download. A small finished dataset would let
  a new user, and a benchmark, practise reading a reduction without one.
- **A released package.** `pyautoreduce` has no PyPI release, so setup and CI install PyAutoReduce from its
  `main` branch. When it is released, move the setup skill to the release. The CI check already accepts a version.
- **Example science projects.** The list in [`start-new-project`](skills/start-new-project.md) is empty.
