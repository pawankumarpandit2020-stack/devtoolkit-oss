from pathlib import Path

PROJECT_TYPES = {"generic", "python", "javascript", "cli", "library", "web-app"}


def generate_readme(
    project_type: str = "generic",
    name: str = "project-name",
    description: str = "A short description of this project.",
    installation: str | None = None,
    usage: str | None = None,
) -> str:
    if project_type not in PROJECT_TYPES:
        choices = ", ".join(sorted(PROJECT_TYPES))
        raise ValueError(f"Unknown project type {project_type!r}. Choose from: {choices}.")
    install = (
        installation
        or {
            "python": "python -m pip install .",
            "javascript": "npm install",
            "cli": "python -m pip install .",
            "library": "python -m pip install .",
            "web-app": "npm install",
            "generic": "See the project documentation for installation instructions.",
        }[project_type]
    )
    example = (
        usage
        or {
            "python": "import your_package\n\nprint(your_package.__version__)",
            "javascript": "import { example } from 'your-package';\n\nconsole.log(example());",
            "cli": "your-command --help",
            "library": "See the API documentation for a minimal usage example.",
            "web-app": "npm run dev",
            "generic": "Describe a minimal working example here.",
        }[project_type]
    )
    return f"""# {name}

{description}

## Features

- Describe the main capability and who it helps.
- Add a second key feature or link to detailed documentation.

## Requirements

List supported runtimes, platforms, and prerequisites.

## Installation

```sh
{install}
```

## Usage

```text
{example}
```

## Configuration

Document configuration options, defaults, and environment variables.

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) for setup, tests,
and pull request guidance.

## License

State the license and link to the repository's license file. Do not claim a license
until the project owner has selected and added one.
"""


def write_readme(content: str, output: str | None) -> None:
    if output:
        Path(output).write_text(content, encoding="utf-8")
    else:
        print(content, end="")
