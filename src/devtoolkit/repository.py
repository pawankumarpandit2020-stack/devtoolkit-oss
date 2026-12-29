import os
from pathlib import Path

from devtoolkit.github import DEPENDENCY_FILE
from devtoolkit.models import RepositorySnapshot, ToolkitError

MAX_FILE_BYTES = 500_000


def local_snapshot(root: str | Path) -> RepositorySnapshot:
    path = Path(root).expanduser()
    if not path.exists():
        raise ToolkitError(f"Path does not exist: {path}")
    if not path.is_dir():
        raise ToolkitError(f"Expected a repository directory, received a file: {path}")
    path = path.resolve()
    files: set[str] = set()
    contents: dict[str, str] = {}
    warnings: list[str] = []
    selected_count = 0
    file_count = 0
    for current, dirs, filenames in os.walk(path, followlinks=False):
        dirs[:] = [
            directory
            for directory in dirs
            if directory
            not in {".git", ".venv", "venv", "node_modules", "__pycache__", "build", "dist"}
            and not (Path(current) / directory).is_symlink()
        ]
        for filename in filenames:
            file_count += 1
            if file_count > 100_000:
                warnings.append("Stopped local inventory after 100,000 files.")
                return RepositorySnapshot(str(path), files, contents, warnings, path)
            file_path = Path(current) / filename
            relative = file_path.relative_to(path).as_posix()
            if file_path.is_symlink():
                continue
            files.add(relative)
            name = filename.lower()
            selected = ("/" not in relative or relative.startswith(".github/")) and (
                name.startswith(("readme", "license", "copying", "contributing"))
                or DEPENDENCY_FILE.search(relative) is not None
            )
            if not selected or selected_count >= 200:
                continue
            try:
                if file_path.stat().st_size > MAX_FILE_BYTES:
                    warnings.append(
                        f"Skipped {relative}: file is larger than {MAX_FILE_BYTES} bytes."
                    )
                    continue
                contents[relative] = file_path.read_text(encoding="utf-8", errors="replace")
                selected_count += 1
            except OSError as exc:
                warnings.append(f"Could not read {relative}: {exc}")
    return RepositorySnapshot(str(path), files, contents, warnings, path)
