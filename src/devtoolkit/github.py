import base64
import json
import logging
import re
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import HTTPRedirectHandler, Request, build_opener

from devtoolkit.models import RepositorySnapshot, ToolkitError

LOGGER = logging.getLogger(__name__)
API_ROOT = "https://api.github.com"
MAX_CONTENTS = 60
MAX_FILE_BYTES = 500_000
MAX_RESPONSE_BYTES = 20_000_000
DEPENDENCY_FILE = re.compile(
    r"(^|/)(pyproject\.toml|setup\.cfg|setup\.py|requirements[^/]*\.txt|"
    r"Pipfile(\.lock)?|poetry\.lock|uv\.lock|package\.json|package-lock\.json|"
    r"yarn\.lock|pnpm-lock\.yaml|Cargo\.toml|Cargo\.lock|go\.mod|go\.sum)$",
    re.IGNORECASE,
)


class _NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, new_url):
        return None


class GitHubClient:
    def __init__(self, token: str | None = None, timeout: float = 15) -> None:
        self.token = token
        self.timeout = timeout

    def _get_json(self, path: str) -> dict | list:
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "devtoolkit-oss",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        request = Request(f"{API_ROOT}{path}", headers=headers)
        try:
            opener = build_opener(_NoRedirectHandler())
            with opener.open(request, timeout=self.timeout) as response:
                remaining = response.headers.get("X-RateLimit-Remaining")
                if remaining is not None and remaining.isdigit() and int(remaining) < 10:
                    LOGGER.warning("GitHub API rate limit is low (%s requests remain).", remaining)
                body = response.read(MAX_RESPONSE_BYTES + 1)
                if len(body) > MAX_RESPONSE_BYTES:
                    raise ToolkitError("GitHub API response exceeded the 20 MB safety limit.")
                return json.loads(body)
        except HTTPError as exc:
            if exc.code == 404:
                raise ToolkitError(
                    "GitHub repository or file was not found (it may be private)."
                ) from exc
            if exc.code == 403 and exc.headers.get("X-RateLimit-Remaining") == "0":
                reset = exc.headers.get("X-RateLimit-Reset", "unknown")
                raise ToolkitError(
                    f"GitHub API rate limit exceeded; reset timestamp: {reset}."
                ) from exc
            if exc.code == 401:
                raise ToolkitError(
                    "GitHub rejected the token; check GITHUB_TOKEN or GH_TOKEN."
                ) from exc
            raise ToolkitError(f"GitHub API request failed with HTTP {exc.code}.") from exc
        except (URLError, TimeoutError) as exc:
            reason = exc.reason if isinstance(exc, URLError) else exc
            raise ToolkitError(f"Could not reach the GitHub API: {reason}") from exc
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise ToolkitError("GitHub API returned an invalid response.") from exc

    def snapshot(self, repository: str) -> RepositorySnapshot:
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
            raise ToolkitError(
                "Use a GitHub repository in owner/name format, for example octocat/hello-world."
            )
        owner, name = repository.split("/", 1)
        if owner in {".", ".."} or name in {".", ".."}:
            raise ToolkitError("GitHub owner and repository names cannot be dot path segments.")
        encoded_repo = f"{quote(owner, safe='')}/{quote(name, safe='')}"
        metadata = self._get_json(f"/repos/{encoded_repo}")
        if not isinstance(metadata, dict) or not isinstance(metadata.get("default_branch"), str):
            raise ToolkitError("GitHub returned incomplete repository metadata.")
        branch = quote(metadata["default_branch"], safe="")
        tree = self._get_json(f"/repos/{encoded_repo}/git/trees/{branch}?recursive=1")
        if not isinstance(tree, dict) or not isinstance(tree.get("tree"), list):
            raise ToolkitError("GitHub returned an invalid repository tree.")

        files = {
            item["path"]
            for item in tree["tree"]
            if isinstance(item, dict)
            and item.get("type") == "blob"
            and isinstance(item.get("path"), str)
            and item["path"]
            and not item["path"].startswith("/")
            and all(part not in {".", ".."} for part in item["path"].split("/"))
        }
        warnings = (
            ["GitHub's tree response was truncated; this inventory may be incomplete."]
            if tree.get("truncated")
            else []
        )
        targets = sorted(path for path in files if self._needs_content(path))
        if len(targets) > MAX_CONTENTS:
            warnings.append(f"Only the first {MAX_CONTENTS} selected files were fetched.")
            targets = targets[:MAX_CONTENTS]
        contents: dict[str, str] = {}
        for path in targets:
            try:
                item = self._get_json(
                    f"/repos/{encoded_repo}/contents/{quote(path, safe='/')}?ref={branch}"
                )
            except ToolkitError as exc:
                warnings.append(f"Could not read {path}: {exc}")
                continue
            if (
                not isinstance(item, dict)
                or item.get("encoding") != "base64"
                or not isinstance(item.get("content"), str)
            ):
                warnings.append(f"GitHub did not return base64 file content for {path}.")
                continue
            try:
                raw = base64.b64decode(item["content"], validate=False)
                if len(raw) > MAX_FILE_BYTES:
                    warnings.append(f"Skipped {path}: file is larger than {MAX_FILE_BYTES} bytes.")
                    continue
                contents[path] = raw.decode("utf-8", errors="replace")
            except (ValueError, UnicodeEncodeError):
                warnings.append(f"Could not decode {path} as text.")
        return RepositorySnapshot(repository, files, contents, warnings)

    @staticmethod
    def _needs_content(path: str) -> bool:
        name = path.rsplit("/", 1)[-1].lower()
        root_or_metadata = "/" not in path or path.startswith(".github/")
        return root_or_metadata and (
            name.startswith(("readme", "license", "copying", "contributing"))
            or DEPENDENCY_FILE.search(path) is not None
        )
