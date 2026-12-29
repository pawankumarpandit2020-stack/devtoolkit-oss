from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class RepositorySnapshot:
    """A bounded view of a repository's paths and selected text files."""

    name: str
    files: set[str]
    contents: dict[str, str] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    local_path: Path | None = None


@dataclass(frozen=True)
class Dependency:
    name: str
    requirement: str
    manifest: str


class ToolkitError(Exception):
    """Expected user-facing error."""
