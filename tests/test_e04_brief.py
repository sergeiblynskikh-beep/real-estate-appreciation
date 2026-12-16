"""Synthetic checks for local reporting only."""
import json
from pathlib import Path
import tempfile
import unittest

from tools.e04_brief import brief, choose_run


class BriefTests(unittest.TestCase):
    def test_run_selection(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            with self.assertRaises(ValueError):
                choose_run(root)
            folder = root / "E04_diagnostics_first"
            folder.mkdir()
            self.assertEqual(choose_run(root), folder)
            (root / "E04_diagnostics_second").mkdir()
            with self.assertRaises(ValueError):
                choose_run(root)

    def test_missing_or_wrong_run(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            with self.assertRaises(FileNotFoundError):
                brief(folder)
            meta = {"experiment": "E04.1-4", "git_head": "a" * 40}
            (folder / "metadata_PRIVATE.json").write_text(json.dumps(meta), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Wrong stage"):
                brief(folder)
