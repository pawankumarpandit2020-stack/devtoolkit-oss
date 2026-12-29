import base64
import json
import unittest
from email.message import Message
from unittest.mock import patch
from urllib.error import HTTPError

from devtoolkit.github import GitHubClient
from devtoolkit.models import ToolkitError


class FakeResponse:
    def __init__(self, value):
        self.value = json.dumps(value).encode()
        self.headers = Message()
        self.headers["X-RateLimit-Remaining"] = "50"

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return None

    def read(self, size=-1):
        return self.value if size < 0 else self.value[:size]


class GitHubClientTests(unittest.TestCase):
    def test_authenticated_snapshot_reads_metadata_without_leaking_token(self):
        content = base64.b64encode(b"# readme").decode()
        responses = [
            FakeResponse({"default_branch": "main"}),
            FakeResponse(
                {
                    "truncated": False,
                    "tree": [{"path": "README.md", "type": "blob"}],
                }
            ),
            FakeResponse({"encoding": "base64", "content": content}),
        ]
        seen_requests = []

        def fake_open(request, timeout):
            seen_requests.append(request)
            self.assertEqual(timeout, 4)
            return responses.pop(0)

        with patch("devtoolkit.github.build_opener") as build_opener:
            build_opener.return_value.open.side_effect = fake_open
            snapshot = GitHubClient("test-token", 4).snapshot("octocat/hello-world")
        self.assertEqual(snapshot.contents["README.md"], "# readme")
        self.assertEqual(seen_requests[0].get_header("Authorization"), "Bearer test-token")
        self.assertNotIn("test-token", repr(snapshot))

    def test_repository_input_is_validated_before_network_request(self):
        with patch("devtoolkit.github.build_opener") as build_opener:
            with self.assertRaises(ToolkitError):
                GitHubClient().snapshot("https://example.com/owner/repo")
        build_opener.assert_not_called()

    def test_private_or_missing_repository_error_is_safe(self):
        error = HTTPError(
            "https://api.github.com/repos/a/b",
            404,
            "Not Found",
            Message(),
            None,
        )
        with patch("devtoolkit.github.build_opener") as build_opener:
            build_opener.return_value.open.side_effect = error
            with self.assertRaisesRegex(ToolkitError, "not found"):
                GitHubClient().snapshot("owner/repo")

    def test_redirect_handler_does_not_forward_authorization_headers(self):
        from devtoolkit.github import _NoRedirectHandler

        handler = _NoRedirectHandler()
        self.assertIsNone(
            handler.redirect_request(None, None, 302, "Found", {}, "https://evil.example/")
        )
