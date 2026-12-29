import argparse
import json
import logging
import sys
from pathlib import Path

from devtoolkit.analyzer import analyze
from devtoolkit.config import Settings
from devtoolkit.dependencies import analyze_dependencies
from devtoolkit.github import GitHubClient
from devtoolkit.licenses import detect_license
from devtoolkit.models import ToolkitError
from devtoolkit.readme import PROJECT_TYPES, generate_readme
from devtoolkit.report import render_report
from devtoolkit.repository import local_snapshot


def _target_snapshot(target: str, settings: Settings):
    path = Path(target).expanduser()
    if path.exists() or target.startswith((".", "~", "/")) or "/" not in target:
        return local_snapshot(path)
    return GitHubClient(settings.github_token, settings.timeout_seconds).snapshot(target)


def _add_output_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--format", choices=("markdown", "json"), help="Output format.")
    parser.add_argument("--output", "-o", help="Write output to a file instead of stdout.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="devtoolkit",
        description="Safe repository health and metadata tools for local folders and GitHub.",
        epilog="Examples: devtoolkit analyze . | devtoolkit report owner/repo --format json",
    )
    parser.add_argument("--verbose", action="store_true", help="Show warning and diagnostic logs.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    for command, help_text in (
        ("analyze", "Check repository documentation and contribution files."),
        ("report", "Generate a repository health report."),
        ("license", "Identify common license files and their general characteristics."),
        ("dependencies", "Inventory dependency declarations without running project code."),
    ):
        command_parser = subparsers.add_parser(command, help=help_text, description=help_text)
        command_parser.add_argument("target", help="A local directory or GitHub owner/name.")
        _add_output_options(command_parser)

    readme = subparsers.add_parser("readme", help="Generate a professional README template.")
    readme.add_argument(
        "--type", choices=sorted(PROJECT_TYPES), default="generic", dest="project_type"
    )
    readme.add_argument("--name", default="project-name", help="Project name.")
    readme.add_argument("--description", default="A short description of this project.")
    readme.add_argument("--installation", help="Override the suggested installation command.")
    readme.add_argument("--usage", help="Override the suggested usage example.")
    readme.add_argument("--output", "-o", help="Write the generated README to a file.")
    return parser


def _format_data(data: dict, output_format: str) -> str:
    if output_format == "json":
        return json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if "detected" in data:
        lines = ["# License report", ""]
        lines.append(f"Files: {', '.join(data['files']) if data['files'] else 'none found'}")
        lines.extend(["", "## Identification", ""])
        if data["detected"]:
            for name in data["detected"]:
                lines.append(f"- **{name}:** {data['characteristics'][name]}")
        else:
            lines.append("No common license type was identified.")
        if data["warnings"]:
            lines.extend(["", "## Warnings", ""])
            lines.extend(f"- {warning}" for warning in data["warnings"])
        lines.extend(["", f"> {data['note']}", ""])
        return "\n".join(lines)
    lines = ["# Dependency inventory", ""]
    lines.append(
        f"Manifests: {', '.join(data['manifests']) if data['manifests'] else 'none found'}"
    )
    lines.append(f"Declared dependencies parsed: {data['count']}")
    lines.extend(["", "## Declarations", ""])
    if data["dependencies"]:
        lines.extend(
            f"- `{item['name']}` `{item['requirement'] or '(no version constraint)'}` "
            f"— `{item['manifest']}`"
            for item in data["dependencies"]
        )
    else:
        lines.append("No declarations parsed.")
    lines.extend(["", data["freshness"]])
    if data["warnings"]:
        lines.extend(["", "## Warnings", ""])
        lines.extend(f"- {warning}" for warning in data["warnings"])
    return "\n".join(lines) + "\n"


def _write(content: str, output: str | None) -> None:
    if output:
        try:
            Path(output).expanduser().write_text(content, encoding="utf-8")
        except OSError as exc:
            raise ToolkitError(f"Could not write {output}: {exc}") from exc
    else:
        sys.stdout.write(content)


def run(args: argparse.Namespace) -> int:
    if args.command == "readme":
        content = generate_readme(
            args.project_type, args.name, args.description, args.installation, args.usage
        )
        _write(content, args.output)
        return 0

    settings = Settings.load()
    snapshot = _target_snapshot(args.target, settings)
    if args.command in {"analyze", "report"}:
        report = analyze(snapshot)
        output_format = args.format or settings.default_format
        _write(render_report(report, output_format), args.output)
    elif args.command == "license":
        data = detect_license(snapshot).as_dict()
        output_format = args.format or settings.default_format
        _write(_format_data(data, output_format), args.output)
    else:
        data = analyze_dependencies(snapshot)
        output_format = args.format or settings.default_format
        _write(_format_data(data, output_format), args.output)
    return 0


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(levelname)s: %(message)s",
    )
    try:
        raise SystemExit(run(args))
    except ToolkitError as exc:
        parser.exit(2, f"devtoolkit: error: {exc}\n")
    except ValueError as exc:
        parser.exit(2, f"devtoolkit: error: {exc}\n")


if __name__ == "__main__":
    main()
