import unittest

from devtoolkit.dependencies import analyze_dependencies
from devtoolkit.models import RepositorySnapshot


class DependencyTests(unittest.TestCase):
    def test_python_and_javascript_declarations_are_parsed(self):
        snapshot = RepositorySnapshot(
            "example",
            {"pyproject.toml", "package.json"},
            {
                "pyproject.toml": (
                    '[project]\ndependencies = ["requests>=2.0", "attrs"]\n'
                    '[project.optional-dependencies]\ntest = ["pytest>=8"]\n'
                ),
                "package.json": (
                    '{"dependencies":{"react":"^18.0.0"},"devDependencies":{"vite":"~5.0.0"}}'
                ),
            },
        )
        result = analyze_dependencies(snapshot)
        self.assertEqual(result["count"], 5)
        self.assertEqual(
            {item["name"] for item in result["dependencies"]},
            {"requests", "attrs", "pytest", "react", "vite"},
        )
        self.assertIn("not performed", result["freshness"])

    def test_untrusted_or_invalid_manifest_content_is_not_executed(self):
        snapshot = RepositorySnapshot(
            "example",
            {"requirements.txt", "package.json", "setup.py"},
            {
                "requirements.txt": "# comment\n-e .\nrequests>=2\n",
                "package.json": "not json",
                "setup.py": "raise RuntimeError('must never be run')",
            },
        )
        result = analyze_dependencies(snapshot)
        self.assertEqual([item["name"] for item in result["dependencies"]], ["requests"])
        self.assertEqual(result["count"], 1)

    def test_lock_files_are_inventoried_without_claiming_registry_freshness(self):
        snapshot = RepositorySnapshot("example", {"uv.lock", "Cargo.lock"})
        result = analyze_dependencies(snapshot)
        self.assertEqual(result["manifests"], ["Cargo.lock", "uv.lock"])
        self.assertEqual(result["count"], 0)
        self.assertEqual(len(result["warnings"]), 2)

    def test_requirements_suffixes_are_detected_and_setup_code_is_not_parsed(self):
        snapshot = RepositorySnapshot(
            "example",
            {"requirements-dev.txt", "setup.py"},
            {
                "requirements-dev.txt": "pytest>=8\n",
                "setup.py": "install_requires=['not-a-real-parse']",
            },
        )
        result = analyze_dependencies(snapshot)
        self.assertEqual(result["manifests"], ["requirements-dev.txt", "setup.py"])
        self.assertEqual([item["name"] for item in result["dependencies"]], ["pytest"])
