import unittest

from devtoolkit.licenses import detect_license
from devtoolkit.models import RepositorySnapshot
from devtoolkit.readme import generate_readme


class LicenseAndReadmeTests(unittest.TestCase):
    def test_license_detection_uses_file_text_and_disclaims_legal_advice(self):
        snapshot = RepositorySnapshot(
            "example",
            {"LICENSE"},
            {"LICENSE": "MIT License\nPermission is hereby granted, free of charge, to any person"},
        )
        result = detect_license(snapshot)
        self.assertEqual(result.detected, ["MIT"])
        self.assertIn("not legal advice", result.note)

    def test_unknown_license_file_is_reported_without_guessing(self):
        result = detect_license(RepositorySnapshot("example", {"LICENSE"}))
        self.assertEqual(result.files, ["LICENSE"])
        self.assertEqual(result.detected, [])

    def test_readme_templates_have_install_usage_and_contribution_sections(self):
        for project_type in ("generic", "python", "javascript", "cli", "library", "web-app"):
            with self.subTest(project_type=project_type):
                result = generate_readme(project_type, name="demo")
                self.assertIn("# demo", result)
                self.assertIn("## Installation", result)
                self.assertIn("## Usage", result)
                self.assertIn("## Contributing", result)

    def test_invalid_project_type_fails_clearly(self):
        with self.assertRaisesRegex(ValueError, "Unknown project type"):
            generate_readme("unknown")
