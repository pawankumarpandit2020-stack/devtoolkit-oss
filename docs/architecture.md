# Architecture

The CLI (`devtoolkit.cli`) validates arguments, loads settings, selects a local snapshot or GitHub snapshot, and serializes results. Domain modules consume `RepositorySnapshot`, a set of repository-relative paths and a bounded map of selected text files.

- `repository.py` walks local directories without following symlinks.
- `github.py` reads repository metadata and a recursive Git tree through the GitHub REST API, then fetches only selected text files.
- `analyzer.py` checks root documentation and contribution templates.
- `licenses.py` identifies a small set of common licenses from filenames and text signatures.
- `dependencies.py` inventories manifest files and parses a subset of direct dependency declarations.
- `readme.py` generates editable Markdown templates.
- `report.py` emits JSON or Markdown health reports.

The tool does not clone or execute repositories, invoke package managers, or query dependency registries. GitHub calls are read-only and use optional environment-variable credentials. Expected user-facing failures are surfaced as concise CLI errors.
