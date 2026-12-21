# Bibliography

- [`autoreduce_literature.bib`](./autoreduce_literature.bib) has one BibTeX entry per paper.
- [`bibkey_aliases.yaml`](./bibkey_aliases.yaml) maps other citation keys to the keys used here.

## Rules

- **Check every field.** Use the DOI record, arXiv, or the title page of a report. Never fill in a field from memory.
- **Leave out what you can't check.** A missing field is better than a guessed one.
- **Give a public locator.** Use a DOI, an arXiv number or a public URL. Never record a local file path.
- **Keep keys stable.** A key is the first author and year, with a letter if two would clash. Two-author papers use both
  names.
- **Keys are local to this repository.** Before editing a paper's LaTeX, find the same reference in that project's own
  `.bib` and use its key.

Add the `.bib` entry first, then the section in `sources/` that cites it.
