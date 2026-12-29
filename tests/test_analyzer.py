import unittest

from devtoolkit.analyzer import analyze
from devtoolkit.models import RepositorySnapshot


class AnalyzeTests(unittest.TestCase):
    def test_missing_files_produce_actionable_suggestions(self):
        report = analyze(RepositorySnapshot("empty", set()))
        self.assertEqual(report.score, 0)
        self.assertEqual(len(report.suggestions), 5)
        self.assertIn("CONTRIBUTING.md", report.suggestions[2])

    def test_root_files_and_github_templates_are_detected_case_insensitively(self):
        snapshot = RepositorySnapshot(
            "example",
            {
                "README.MD",
                "LICENSE",
                "CONTRIBUTING.md",
                ".github/ISSUE_TEMPLATE/bug.yml",
                ".github/PULL_REQUEST_TEMPLATE.md",
            },
        )
        report = analyze(snapshot)
        self.assertTrue(all(report.checks.values()))
        self.assertEqual(report.score, 100)
        self.assertEqual(report.suggestions, [])

    def test_nested_readme_does_not_count_as_root_readme(self):
        report = analyze(RepositorySnapshot("example", {"docs/README.md"}))
        self.assertFalse(report.checks["README"])

    def test_legacy_issue_template_is_supported(self):
        report = analyze(RepositorySnapshot("example", {"ISSUE_TEMPLATE.md"}))
        self.assertTrue(report.checks["Issue templates"])
