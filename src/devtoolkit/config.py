import os
import tomllib
from dataclasses import dataclass
from pathlib import Path

from devtoolkit.models import ToolkitError


@dataclass(frozen=True)
class Settings:
    github_token: str | None = None
    timeout_seconds: float = 15
    default_format: str = "markdown"

    @classmethod
    def load(cls) -> "Settings":
        config_path = os.environ.get("DEVTOOLKIT_CONFIG")
        if config_path:
            path = Path(config_path).expanduser()
        else:
            path = Path.home() / ".config" / "devtoolkit" / "config.toml"

        data: dict = {}
        if path.exists():
            try:
                data = tomllib.loads(path.read_text(encoding="utf-8"))
            except (OSError, tomllib.TOMLDecodeError) as exc:
                raise ToolkitError(f"Cannot read configuration file {path}: {exc}") from exc

        github = data.get("github", {})
        reports = data.get("reports", {})
        if not isinstance(github, dict) or not isinstance(reports, dict):
            raise ToolkitError("Configuration sections [github] and [reports] must be TOML tables.")
        timeout = os.environ.get("DEVTOOLKIT_TIMEOUT", github.get("timeout_seconds", 15))
        try:
            timeout_seconds = float(timeout)
        except (TypeError, ValueError) as exc:
            raise ToolkitError("DEVTOOLKIT_TIMEOUT must be a positive number.") from exc
        if not 0 < timeout_seconds <= 120:
            raise ToolkitError("GitHub timeout must be greater than 0 and at most 120 seconds.")

        default_format = reports.get("default_format", "markdown")
        if not isinstance(default_format, str) or default_format not in {"markdown", "json"}:
            raise ToolkitError("reports.default_format must be 'markdown' or 'json'.")
        return cls(
            github_token=os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN"),
            timeout_seconds=timeout_seconds,
            default_format=default_format,
        )
