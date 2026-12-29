import json
import re
import tomllib
from pathlib import PurePosixPath

from devtoolkit.models import Dependency, RepositorySnapshot

REQ_LINE = re.compile(r"^\s*([A-Za-z0-9_.-]+)\s*(.*?)(?:\s+#.*)?$")
GO_REQUIRE = re.compile(r"^\s*([A-Za-z0-9./_-]+)\s+(v?[0-9][^\s]*)")
SUPPORTED = {
    "pyproject.toml",
    "setup.cfg",
    "setup.py",
    "requirements.txt",
    "pipfile",
    "package.json",
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "cargo.toml",
    "cargo.lock",
    "go.mod",
    "go.sum",
    "poetry.lock",
    "uv.lock",
}
PARSABLE = {"pyproject.toml", "package.json", "go.mod", "requirements.txt"}


def _requirements(contents: str, filename: str) -> list[Dependency]:
    result = []
    for line in contents.splitlines():
        value = line.strip()
        if not value or value.startswith(("#", "-")) or value.startswith(("http:", "https:")):
            continue
        match = REQ_LINE.match(value)
        if match:
            result.append(Dependency(match.group(1), match.group(2).strip(), filename))
    return result


def _from_pyproject(contents: str, filename: str) -> list[Dependency]:
    try:
        data = tomllib.loads(contents)
    except tomllib.TOMLDecodeError:
        return []
    project = data.get("project", {})
    if not isinstance(project, dict):
        return []
    declarations = project.get("dependencies", [])
    if not isinstance(declarations, list):
        declarations = []
    optional_dependencies = project.get("optional-dependencies", {})
    if isinstance(optional_dependencies, dict):
        for group in optional_dependencies.values():
            if isinstance(group, list):
                declarations.extend(group)
    return [
        Dependency(match.group(1), match.group(2).strip(), filename)
        for declaration in declarations
        if isinstance(declaration, str)
        if (match := REQ_LINE.match(declaration))
    ]


def _from_package_json(contents: str, filename: str) -> list[Dependency]:
    try:
        data = json.loads(contents)
    except json.JSONDecodeError:
        return []
    if not isinstance(data, dict):
        return []
    dependencies: list[Dependency] = []
    for section in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
        values = data.get(section, {})
        if isinstance(values, dict):
            dependencies.extend(
                Dependency(name, str(requirement), filename) for name, requirement in values.items()
            )
    return dependencies


def analyze_dependencies(snapshot: RepositorySnapshot) -> dict:
    manifests = sorted(
        path
        for path in snapshot.files
        if PurePosixPath(path).name.lower() in SUPPORTED
        or (
            PurePosixPath(path).name.lower().startswith("requirements-")
            and PurePosixPath(path).name.lower().endswith(".txt")
        )
    )
    dependencies: list[Dependency] = []
    for path in manifests:
        contents = snapshot.contents.get(path)
        if contents is None:
            continue
        filename = PurePosixPath(path).name.lower()
        if filename == "pyproject.toml":
            dependencies.extend(_from_pyproject(contents, path))
        elif filename == "requirements.txt" or (
            filename.startswith("requirements-") and filename.endswith(".txt")
        ):
            dependencies.extend(_requirements(contents, path))
        elif filename == "package.json":
            dependencies.extend(_from_package_json(contents, path))
        elif filename == "go.mod":
            for line in contents.splitlines():
                if match := GO_REQUIRE.match(line):
                    dependencies.append(Dependency(match.group(1), match.group(2), path))
    unique = {(dep.manifest, dep.name, dep.requirement): dep for dep in dependencies}
    entries = [
        {"name": dep.name, "requirement": dep.requirement, "manifest": dep.manifest}
        for dep in sorted(unique.values(), key=lambda item: (item.manifest, item.name.lower()))
    ]
    return {
        "manifests": manifests,
        "dependencies": entries,
        "count": len(entries),
        "freshness": (
            "Latest-version checks are not performed. This inventory reports declared constraints "
            "only; no package registry is queried."
        ),
        "warnings": [
            *snapshot.warnings,
            *snapshot.warnings,
            *(
                f"No content available for {path}; its dependencies could not be parsed."
                for path in manifests
                if path not in snapshot.contents
            ),
            *(
                f"{path} was detected but is not parsed yet."
                for path in manifests
                if path in snapshot.contents
                and PurePosixPath(path).name.lower() not in PARSABLE
                and not (
                    PurePosixPath(path).name.lower().startswith("requirements-")
                    and PurePosixPath(path).name.lower().endswith(".txt")
                )
            ),
        ],
    }
