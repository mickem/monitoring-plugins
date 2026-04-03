# AGENTS Guide

This repository uses MkDocs to generate plugin pages.

## How generation works

- `mkdocs.yml` configures the `gen-files` plugin.
- The plugin runs `scripts/generate_plugin_docs.py` during MkDocs execution.
- Plugin ZIP files and `plugins_gallery/*.md` pages are generated as part of the docs build.

## Important

Do **not** run `scripts/generate_plugin_docs.py` directly in normal workflows.

Use MkDocs commands instead so generation runs in the correct build context:

```powershell
mkdocs serve
mkdocs build
```

## Typical local workflow

```powershell
python -m pip install mkdocs mkdocs-material mkdocs-gen-files mkdocs-section-index pyyaml
mkdocs serve
```

Then open the local MkDocs URL shown in the terminal.

## CI/CD expectation

In CI, documentation generation should happen via `mkdocs build`, which automatically triggers `scripts/generate_plugin_docs.py` through the MkDocs plugin pipeline.

