"""Exercise a copied skill through its public CLI, outside the collection."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "skills" / "development"


class ProjectWorkflowTest(unittest.TestCase):
    def setUp(self):
        root = TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.skill = Path(root.name) / "installed" / "development"
        shutil.copytree(SOURCE, self.skill, ignore=shutil.ignore_patterns("__pycache__"))
        self.project = Path(root.name) / "sample project"
        self.project.mkdir()
        self.config = self.project / ".development.yaml"

    def preview(self, *args):
        return subprocess.run(
            [sys.executable, str(self.skill / "scripts/resolve.py"), self.config.name, *args],
            cwd=self.project, capture_output=True, text=True, timeout=10,
        )

    def test_high_risk_push_in_an_exploratory_project(self):
        self.config.write_text("""\
schema: 1
profile: exploratory
publications:
  snapshots:
    action: release
    destination: internal registry
    triggers:
      - push: main
        revisions: each
""", encoding="utf-8")
        ordinary = self.preview("--change", "bugfix", "--push", "main")
        self.assertEqual(ordinary.returncode, 0, ordinary.stderr)
        self.assertEqual(json.loads(ordinary.stdout)["tests"], "targeted")

        result = self.preview("--change", "bugfix", "--high-risk", "--push", "main")
        self.assertEqual(result.returncode, 0, result.stderr)
        policy = json.loads(result.stdout)
        self.assertEqual(policy["tests"], "full")
        self.assertEqual(policy["plan"], "required")
        self.assertEqual(policy["branch"], "direct-allowed")
        self.assertIn("release", policy["kinds"])
        self.assertEqual(set(policy["publication_preview"]["candidates"]), {"snapshots"})
        self.assertEqual(list(self.project.iterdir()), [self.config])

    def test_bad_policy_produces_a_diagnostic_without_a_partial_preview(self):
        self.config.write_text("schema: 1\nprofile: exploratory\ntests: skipped\n",
                               encoding="utf-8")
        result = self.preview("--push", "main")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("project.tests", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
