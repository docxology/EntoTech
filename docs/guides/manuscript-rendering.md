# Manuscript rendering

Manuscript sources live in `docs/manuscript/`:

- `config.yaml` — working metadata (`paper.title`, `paper.version`, `authors`, `files`)
- `references.bib` — bibliography
- sections listed in `files`
- `figures/` — figure assets or registry

Both renderers check the working metadata against the
[reviewed report configuration](../releases/v0.1.0/config.yaml). Only the
development and publication fields differ. The report supplies the title
page and DOI. See [versioning](versioning-and-releases.md) for the distinction.

Validate the ordered, nonempty section files, then check the assembled
manuscript for unresolved expressions. The source files contain deliberate
variables and link to a generated companion. Run the
[verification sequence](../verification.md) to resolve them before reading
the offline Markdown, HTML or PDF.
