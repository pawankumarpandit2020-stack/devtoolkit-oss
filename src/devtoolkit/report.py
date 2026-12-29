import json

from devtoolkit.analyzer import HealthReport


def markdown(report: HealthReport) -> str:
    lines = [
        f"# Repository health: {report.repository}",
        "",
        (
            f"**Checklist: {report.score}% "
            f"({sum(report.checks.values())}/{len(report.checks)} checks present)**"
        ),
        "",
        "## Checks",
        "",
        "| Check | Result |",
        "| --- | --- |",
    ]
    lines.extend(
        f"| {name} | {'Present' if passed else 'Missing'} |"
        for name, passed in report.checks.items()
    )
    lines.extend(["", "## Suggestions", ""])
    lines.extend(f"- {item}" for item in report.suggestions)
    if not report.suggestions:
        lines.append("- No checklist gaps found.")
    if report.warnings:
        lines.extend(["", "## Warnings", ""])
        lines.extend(f"- {warning}" for warning in report.warnings)
    lines.extend(
        ["", "_This is a documentation checklist, not a security or quality certification._", ""]
    )
    return "\n".join(lines)


def render_report(report: HealthReport, output_format: str) -> str:
    content = (
        json.dumps(report.as_dict(), indent=2, ensure_ascii=False) + "\n"
        if output_format == "json"
        else markdown(report)
    )
    return content
