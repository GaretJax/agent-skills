import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "development"
sys.path.insert(0, str(SKILL / "scripts"))
import resolve


def project(**kwargs):
    return {"schema": 1, "profile": "exploratory", **kwargs}


class DevelopmentTests(unittest.TestCase):
    def test_profiles(self):
        for profile, pr, review, tests in [
            ("exploratory", "optional", "self", "targeted"),
            ("emerging", "required", "self", "regression"),
            ("established", "required", "independent", "regression"),
            ("maintenance", "required", "independent", "full"),
        ]:
            with self.subTest(profile=profile):
                out = resolve.resolve(project(profile=profile), [])
                self.assertEqual((out["pr"], out["review"], out["tests"]), (pr, review, tests))
                self.assertTrue(all(v == "explicit" for v in out["autonomy"].values()))
                self.assertEqual(out["versioning"], "inherit")

    def test_multiple_kinds(self):
        config = project(changes={
            "breaking": {"tests": "full", "review": "independent"},
            "feature": {"tests": "regression", "plan": "required"},
        })
        out = resolve.resolve(config, ["feature", "breaking"])
        self.assertEqual(out, resolve.resolve(config, ["breaking", "feature", "feature"]))
        self.assertEqual(out["tests"], "full")
        self.assertEqual(out["plan"], "required")
        self.assertEqual(out["pr"], "required")
        self.assertEqual(out["branch"], "topic")
        self.assertEqual(resolve.resolve(config, [])["branch"], "direct-allowed")

    def test_rules_cannot_relax_project(self):
        config = project(profile="maintenance", changes={"editorial": {
            "tests": "targeted", "issue": "optional", "review": "self"}})
        out = resolve.resolve(config, ["editorial"])
        self.assertEqual(out["tests"], "full")
        self.assertEqual(out["issue"], "required")
        self.assertEqual(out["review"], "independent")

    def test_example_action_limits(self):
        out = resolve.resolve(resolve.read(SKILL / "assets/exploratory.yaml"), ["bugfix"])
        self.assertEqual(out["autonomy"]["commit"], "allowed")
        self.assertEqual(out["autonomy"]["push"], "explicit")
        self.assertEqual(out["merge"], "squash")
        self.assertEqual(out["pr"], "optional")

    def test_established_example(self):
        out = resolve.resolve(resolve.read(SKILL / "assets/established.yaml"), ["release"])
        self.assertEqual(out["versioning"], "calver")
        self.assertEqual(out["merge"], "rebase")
        self.assertEqual(out["tests"], "full")

    def test_invalid_configuration(self):
        for config in [None, {}, project(schema=True), project(schema=2),
                       project(profile="missing"), project(test="full"),
                       project(changes={"feature": {"tests": "skip"}}),
                       project(changes={"typo": {}}), project(autonomy={"push": True}),
                       project(autonomy={"force": "allowed"}), project(changes=[])]:
            with self.subTest(config=config), self.assertRaises(ValueError):
                resolve.resolve(config, [])

    def test_duplicate_keys(self):
        with TemporaryDirectory() as root:
            path = Path(root) / "policy.yaml"
            path.write_text("schema: 1\nprofile: established\nprofile: exploratory\n")
            with self.assertRaisesRegex(ValueError, "duplicate"):
                resolve.read(path)

    def test_cli_from_another_directory(self):
        with TemporaryDirectory() as root:
            result = subprocess.run(
                [sys.executable, str(SKILL / "scripts/resolve.py"),
                 str(SKILL / "assets/exploratory.yaml"), "--change", "architectural",
                 "--change", "breaking"], cwd=root, capture_output=True, check=True, text=True)
            policy = json.loads(result.stdout)
            self.assertEqual(policy["review"], "independent")
            self.assertEqual(policy["compatibility"], "document")
            self.assertEqual(policy["branch"], "topic")

    def test_git_fallbacks_preserve_inheritance(self):
        out = resolve.resolve(project(tracking="local"), [])
        self.assertEqual((out["messages"], out["merge"]), ("inherit", "inherit"))
        self.assertEqual(out["fallbacks"], {"messages": "conventional", "merge": "merge-commit"})
        plain = resolve.resolve(project(tracking="local", messages="free"), [])
        self.assertEqual(plain["fallbacks"], {"merge": "merge-commit"})
        explicit = resolve.resolve(project(tracking="local", messages="free", merge="squash"), [])
        self.assertEqual(explicit["fallbacks"], {})

    def test_direct_commits_only_in_exploratory_projects(self):
        for profile in ("emerging", "established", "maintenance"):
            with self.subTest(profile=profile), self.assertRaisesRegex(ValueError, "exploratory"):
                resolve.resolve(project(profile=profile, branch="direct-allowed",
                                        pr="optional", review="self"), ["editorial"])
        self.assertEqual(resolve.resolve(project(), ["editorial"])["branch"], "direct-allowed")
        self.assertEqual(resolve.resolve(project(pr="required"), [])["branch"], "topic")

    def test_tracking_fallbacks(self):
        for profile, tracker in (("exploratory", "local"), ("emerging", "local"),
                                 ("established", "github"), ("maintenance", "github")):
            with self.subTest(profile=profile):
                policy = resolve.resolve(project(profile=profile), [])
                self.assertEqual(policy["tracking"], "inherit")
                self.assertEqual(policy["fallbacks"]["tracking"], tracker)
                self.assertEqual(policy["plan_storage"], "local")

    def test_tracking_and_issue_requirements_are_independent(self):
        config = project(tracking="local", changes={"breaking": {"issue": "required"}})
        policy = resolve.resolve(config, ["breaking"])
        self.assertEqual(policy["issue"], "required")
        self.assertNotIn("tracking", policy["fallbacks"])
        self.assertEqual(policy["autonomy"]["issue"], "explicit")
        self.assertEqual(resolve.resolve(project(tracking="github"), [])["issue"], "optional")
        with self.assertRaises(ValueError):
            resolve.resolve(project(tracking="committed"), [])

    def test_planning_triggers(self):
        self.assertEqual(resolve.resolve(project(), ["bugfix"])["plan"], "optional")
        for flags in ({"multi_step": True}, {"high_risk": True},
                      {"multi_step": True, "high_risk": True}):
            policy = resolve.resolve(project(plan="optional"), ["bugfix"], **flags)
            self.assertEqual(policy["plan"], "required")
            self.assertEqual(policy["plan_storage"], "local")
        for profile in ("established", "maintenance"):
            self.assertEqual(resolve.resolve(project(profile=profile), [])["plan"], "required")

    def test_new_library_versioning_is_opt_in(self):
        for scheme in ("inherit", "semver"):
            config = project(versioning=scheme)
            new = resolve.resolve(config, [], new_library=True)
            self.assertEqual(new["versioning"], "semver")
            self.assertEqual(new["initial_version"], "0.1.0")
            self.assertEqual(new["pre_1_breaking_bump"], "minor")
            existing = resolve.resolve(config, [])
            self.assertNotIn("initial_version", existing)
            self.assertEqual(existing["versioning"], scheme)

    def test_new_library_keeps_explicit_schemes(self):
        for scheme in ("calver", "git", "sequential", "none"):
            out = resolve.resolve(project(versioning=scheme), [], new_library=True)
            self.assertEqual(out["versioning"], scheme)
            self.assertNotIn("initial_version", out)
