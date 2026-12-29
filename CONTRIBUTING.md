# Contributing

Thanks for helping make DevToolkit OSS useful. Small, focused pull requests and clear bug reports are welcome. New contributors can start with issues labeled **good first issue**; see the [issue tracker](https://github.com/pawankumarpandit2020-stack/devtoolkit-oss/issues).

## Development setup

1. Install Python 3.11 or newer and clone the repository.
2. From the repository root, run `python -m pip install -e .`.
3. Run the tests with `python -m unittest discover -s tests -v`.
4. Try the CLI with `python -m devtoolkit --help`.

There are no runtime dependencies outside the standard library. GitHub API tests use mocks and do not require a token or network access.

## Pull requests

- Keep changes focused and explain the user-visible behavior.
- Add or update tests for behavior changes; do not make tests depend on live GitHub.
- Update relevant documentation and changelog entries.
- Never add credentials, private repository data, or generated artifacts.
- Ensure `python -m unittest discover -s tests -v` and `python -m compileall -q src tests` pass.

### Pull request checklist

- [ ] The change is scoped and documented.
- [ ] Tests cover the changed behavior and pass locally.
- [ ] No repository content is executed or secrets exposed.
- [ ] Compatibility with Python 3.11+ is maintained.

## Reporting issues

Use the bug report or feature request templates. Include the command, expected behavior, actual behavior, and a minimal reproducible example. Remove tokens and private data from logs before posting. For security reports, follow [SECURITY.md](SECURITY.md), not a public issue.

By participating, contributors agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).
