import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from devtoolkit.cli import build_parser, run
from devtoolkit.config import Settings
from devtoolkit.models import ToolkitError


class CliConfigTests(unittest.TestCase):
    def test_help_parser_accepts_report_and_json_output_options(self):
        args = build_parser().parse_args(["report", "owner/repo", "--format", "json"])
        self.assertEqual(args.command, "report")
        self.assertEqual(args.format, "json")

    def test_config_timeout_must_be_bounded_and_positive(self):
        with patch.dict(os.environ, {"DEVTOOLKIT_TIMEOUT": "0"}):
            with self.assertRaisesRegex(ToolkitError, "at most 120"):
                Settings.load()

    def test_config_file_supports_default_format(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "config.toml"
            config.write_text('[reports]\ndefault_format = "json"\n', encoding="utf-8")
            with patch.dict(os.environ, {"DEVTOOLKIT_CONFIG": str(config)}, clear=True):
                self.assertEqual(Settings.load().default_format, "json")

    def test_config_sections_must_be_tables(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "config.toml"
            config.write_text('github = "invalid"\n', encoding="utf-8")
            with patch.dict(os.environ, {"DEVTOOLKIT_CONFIG": str(config)}, clear=True):
                with self.assertRaisesRegex(ToolkitError, "must be TOML tables"):
                    Settings.load()

    def test_readme_command_writes_to_requested_file(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "README.md"
            args = build_parser().parse_args(
                ["readme", "--name", "sample", "--output", str(target)]
            )
            run(args)
            self.assertIn("# sample", target.read_text(encoding="utf-8"))
