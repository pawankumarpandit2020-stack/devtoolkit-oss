# Development

Use Python 3.11 or newer. From a clone, install in editable mode and run the test suite:

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
python -m compileall -q src tests
```

The runtime uses only the standard library. Tests mock GitHub's HTTP layer and do not need credentials or network access. The CI workflow also runs Ruff for lint checks.

When adding support for a manifest or GitHub endpoint, add deterministic fixture-based tests. Never execute package hooks, setup scripts, workflow files, or other repository content as part of analysis.
