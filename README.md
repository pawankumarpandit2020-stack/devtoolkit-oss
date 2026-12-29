# DevToolkit OSS

**Practical repository health checks and project metadata from one safe, dependency-light CLI.**

DevToolkit OSS checks local folders or public GitHub repositories, highlights common documentation gaps, generates project-specific README files, identifies common licenses, and inventories dependency declarations. It reads repository files as data; it never runs project code, installs dependencies, or gives legal advice.

## Get started

Requires Python 3.11 or newer. Install from a checkout:

```console
git clone https://github.com/pawankumarpandit2020-stack/devtoolkit-oss.git
cd devtoolkit-oss
python -m pip install .
devtoolkit analyze .
```

Public GitHub repositories need no credentials:

```console
devtoolkit analyze pallets/flask
devtoolkit report pallets/flask --format json --output flask-health.json
```

For private repositories or higher GitHub API limits, set `GITHUB_TOKEN` (or `GH_TOKEN`) in your environment. The token is sent only in the GitHub API authorization header and is never included in reports or logs.

## Commands

| Command | Purpose |
| --- | --- |
| `devtoolkit analyze TARGET` | Check repository documentation and contribution files. |
| `devtoolkit report TARGET` | Produce the same health report as Markdown or JSON. |
| `devtoolkit readme` | Generate a README template for a project type. |
| `devtoolkit license TARGET` | Detect common license files and explain their general characteristics. |
| `devtoolkit dependencies TARGET` | Inventory supported manifests and declared dependencies without executing them. |

Use `devtoolkit --help` or `devtoolkit COMMAND --help` for options. Reports go to stdout unless `--output` is specified. `analyze` and `report` accept `--format markdown|json`.

### README example

```console
devtoolkit readme --type python --name cool-library \
  --description "A small example library" --output README.md
```

Supported project types: `generic`, `python`, `javascript`, `cli`, `library`, and `web-app`. Review generated content and replace placeholders before publishing.

## What the health report checks

- A root README and a recognizable root license file.
- `CONTRIBUTING.md`.
- Issue templates in `.github/ISSUE_TEMPLATE/` (or the legacy root template).
- Pull request templates in `.github/` (file or template directory).

Each missing item comes with a practical suggestion. The report is a lightweight checklist, not a quality score or security certification.

## Configuration and limits

The CLI works without configuration. Optional settings can be placed in `~/.config/devtoolkit/config.toml` or a path selected by `DEVTOOLKIT_CONFIG`:

```toml
[github]
timeout_seconds = 15

[reports]
default_format = "markdown"
```

Environment variables take precedence: `GITHUB_TOKEN` or `GH_TOKEN` for API authentication, `DEVTOOLKIT_TIMEOUT` for the HTTP timeout. See [limitations](docs/limitations.md) for rate limits, supported dependency formats, and scope.

## Development

```console
python -m unittest discover -s tests -v
python -m devtoolkit --help
```

The runtime uses only the Python standard library. See [contributing](CONTRIBUTING.md), [architecture](docs/architecture.md), and the [quick start](docs/quickstart.md).

## Project status and impact

This is a new project; no adoption, download, dependency, or activity metrics are claimed. Its intended niche is a small, auditable, offline-capable-by-default repository checklist that combines documentation health with safe metadata inspection, without asking users to install repository dependencies or grant write access. Community reach will be measured from verifiable GitHub and package-registry data after releases exist.

## License

Distributed under the MIT License. See [LICENSE](LICENSE). License identification is informational only and is not legal advice.
