from dataclasses import dataclass

from devtoolkit.models import RepositorySnapshot


@dataclass(frozen=True)
class HealthReport:
    repository: str
    checks: dict[str, bool]
    suggestions: list[str]
    warnings: list[str]

    @property
    def score(self) -> int:
        return round(sum(self.checks.values()) * 100 / len(self.checks)) if self.checks else 0

    def as_dict(self) -> dict:
        return {
            "repository": self.repository,
            "score": self.score,
            "checks": self.checks,
            "suggestions": self.suggestions,
            "warnings": self.warnings,
        }


def analyze(snapshot: RepositorySnapshot) -> HealthReport:
    paths = {path.lower() for path in snapshot.files}
    checks = {
        "README": any("/" not in path and path.startswith("readme") for path in paths),
        "LICENSE": any(
            "/" not in path and path.startswith(("license", "licence", "copying")) for path in paths
        ),
        "CONTRIBUTING.md": any(
            "/" not in path and path.startswith("contributing") for path in paths
        ),
        "Issue templates": any(
            path.startswith(".github/issue_template/") and not path.endswith("/") for path in paths
        )
        or ".github/issue_template.md" in paths
        or "issue_template.md" in paths,
        "Pull request template": any(
            path.startswith(".github/pull_request_template/") and not path.endswith("/")
            for path in paths
        )
        or ".github/pull_request_template.md" in paths,
    }
    suggestions = [
        suggestion
        for check, suggestion in (
            ("README", "Add a root README.md with a project overview, installation, and usage."),
            ("LICENSE", "Add a license file so users can understand the terms for reuse."),
            (
                "CONTRIBUTING.md",
                "Add CONTRIBUTING.md with setup, testing, and pull request guidance.",
            ),
            (
                "Issue templates",
                "Add GitHub issue templates to guide bug reports and feature requests.",
            ),
            (
                "Pull request template",
                "Add a pull request template with a concise review checklist.",
            ),
        )
        if not checks[check]
    ]
    return HealthReport(snapshot.name, checks, suggestions, list(snapshot.warnings))
