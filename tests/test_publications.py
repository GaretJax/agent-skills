import json
from pathlib import Path
import subprocess
import sys
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "development"
sys.path.insert(0, str(SKILL / "scripts"))
import publications
import resolve


def policy(asset):
    return resolve.resolve(resolve.read(SKILL / "assets" / asset), [])


def candidates(targets, *args):
    return publications.preview(targets, *args)["candidates"]


class PublicationTests(unittest.TestCase):
    def test_paretorium(self):
        targets = policy("paretorium.yaml")["publications"]
        self.assertEqual(set(candidates(targets, "push", "main")), {"docs"})
        self.assertEqual(set(candidates(targets, "tag", "v0.2.0")), {"package"})
        self.assertFalse(candidates(targets, "push", "v0.2.0"))
        self.assertFalse(candidates(targets, "tag", "main"))
        self.assertFalse(candidates(targets, "tag", "other"))
        self.assertFalse(candidates(targets, "release", "v0.2.0"))

    def test_manual_workflow_and_ref(self):
        targets = policy("paretorium.yaml")["publications"]
        self.assertEqual(set(candidates(targets, "manual", "docs.yml", "refs/heads/main")), {"docs"})
        for workflow, ref in [("docs.yml", "refs/tags/main"), ("docs.yml", "refs/heads/test"),
                              ("release.yml", "refs/heads/main")]:
            self.assertFalse(candidates(targets, "manual", workflow, ref))

    def test_parallel_outputs_and_version_schemes(self):
        targets = policy("continuous.yaml")["publications"]
        outputs = candidates(targets, "push", "main")
        self.assertEqual(set(outputs), {"snapshots", "preview"})
        self.assertEqual(outputs["snapshots"]["triggers"][0]["revisions"], "each")
        self.assertEqual(outputs["preview"]["triggers"][0]["revisions"], "head")
        self.assertEqual(outputs["snapshots"]["versioning"], "git")
        self.assertEqual(targets["stable"]["versioning"], "semver")
        self.assertFalse(candidates(targets, "push", "main-fix"))

    def test_scheduled_and_release_events(self):
        cfg = resolve.read(SKILL / "assets/continuous.yaml")
        cfg["publications"]["stable"]["triggers"] = [
            {"release": "v*"}, {"schedule": "daily.yml", "ref": "refs/heads/main"}
        ]
        targets = resolve.resolve(cfg, [])["publications"]
        self.assertFalse(candidates(targets, "tag", "v1.0.0"))
        self.assertIn("stable", candidates(targets, "release", "v1.0.0"))
        self.assertIn("stable", candidates(targets, "schedule", "daily.yml", "refs/heads/main"))

    def test_invalid_trigger_configurations(self):
        for trigger in [{}, {"push": "main", "tag": "v*"}, {"tag": "v*", "revisions": "each"},
                        {"push": "main", "revisions": "all"}, {"manual": "job", "ref": "main"},
                        {"tag": "v**"}, {"push": "refs/heads/main"}, {"push": True},
                        {"branch": "main"}, {"push": "main", "run": "command"},
                        {"push": "main", "pr": "release"}, {"merge": "main", "pr": True},
                        {"merge": "main", "pr": "unknown"}, {"merge": "main", "ref": "refs/heads/main"},
                        {"merge": "main", "revisions": "head"}]:
            cfg = resolve.read(SKILL / "assets/paretorium.yaml")
            cfg["publications"]["docs"]["triggers"] = [trigger]
            with self.subTest(trigger=trigger), self.assertRaises(ValueError):
                resolve.resolve(cfg, [])

    def test_preview_input(self):
        for args in [("manual", "docs.yml"), ("tag", "v*"), ("push", "main", "refs/tags/v1")]:
            with self.assertRaises(ValueError):
                candidates({}, *args)

    def test_cli_preview(self):
        result = subprocess.run(
            [sys.executable, str(SKILL / "scripts/resolve.py"),
             str(SKILL / "assets/paretorium.yaml"), "--tag", "v0.2.0"],
            check=True, text=True, capture_output=True)
        data = json.loads(result.stdout)
        self.assertEqual(set(data["publication_preview"]["candidates"]), {"package"})
        self.assertEqual(data["autonomy"]["release"], "explicit")
        self.assertIn("release", data["kinds"])
        self.assertEqual(data["tests"], "full")

    def test_invalid_targets(self):
        for edit in [{"action": "push"}, {"destination": ""}, {"versioning": "latest"},
                     {"triggers": []}, {"command": "publish"}, {"action_limit": "allowed"},
                     {"notes": "unknown"}, {"action": "deploy", "notes": "project"}]:
            cfg = resolve.read(SKILL / "assets/paretorium.yaml")
            cfg["publications"]["docs"].update(edit)
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                resolve.resolve(cfg, [])

    def test_multiple_matches_do_not_duplicate_the_target(self):
        cfg = resolve.read(SKILL / "assets/continuous.yaml")
        cfg["publications"]["stable"]["triggers"].append({"tag": "v1*"})
        targets = resolve.resolve(cfg, [])["publications"]
        effects = candidates(targets, "tag", "v1.2.3")
        self.assertEqual(list(effects), ["stable"])
        self.assertEqual(len(effects["stable"]["triggers"]), 2)

    def test_undeclared_publications_do_not_infer_targets(self):
        policy = resolve.resolve({"schema": 1, "profile": "established"}, [])
        self.assertEqual(candidates(policy["publications"], "push", "main"), {})

    def test_release_notes_follow_event_even_on_one_target(self):
        config = resolve.read(SKILL / "assets/continuous.yaml")
        config["publications"]["stable"]["triggers"].append({"push": "main"})
        targets = resolve.resolve(config, [])["publications"]
        outputs = candidates(targets, "push", "main")
        for name in ("snapshots", "stable"):
            self.assertEqual(outputs[name]["release_notes"], {
                "channel": "github-releases", "committed_changelog": False,
                "bundle_in_artifact": "preferred",
            })
        self.assertNotIn("release_notes", outputs["preview"])
        tagged = candidates(targets, "tag", "v0.2.0")
        self.assertEqual(tagged["stable"]["release_notes"], {"channel": "project"})
        self.assertNotIn("release_notes", targets["stable"])

    def test_notes_override_for_branch_updates(self):
        config = resolve.read(SKILL / "assets/continuous.yaml")
        config["publications"]["snapshots"]["notes"] = "project"
        targets = resolve.resolve(config, [])["publications"]
        for event in ("push", "merge"):
            with self.subTest(event=event):
                snapshot = candidates(targets, event, "main")["snapshots"]
                self.assertEqual(snapshot["release_notes"], {"channel": "project"})

    def test_unconditional_match_is_not_marked_conditional(self):
        config = resolve.read(SKILL / "assets/continuous.yaml")
        config["publications"]["snapshots"]["triggers"].append({"merge": "main", "pr": "release"})
        targets = resolve.resolve(config, [])["publications"]
        snapshot = candidates(targets, "merge", "main")["snapshots"]
        self.assertEqual(len(snapshot["triggers"]), 2)
        self.assertNotIn("conditional", snapshot)
        self.assertFalse(snapshot["release_notes"]["committed_changelog"])

    def test_merge_rules_for_both_kinds_are_not_conditional(self):
        config = resolve.read(SKILL / "assets/release-pr.yaml")
        config["publications"]["package"]["triggers"].append({"merge": "main", "pr": "ordinary"})
        targets = resolve.resolve(config, [])["publications"]
        package = candidates(targets, "merge", "main")["package"]
        self.assertEqual(len(package["triggers"]), 2)
        self.assertNotIn("conditional", package)

    def test_merge_rule_without_pr_matches_either_kind(self):
        config = resolve.read(SKILL / "assets/release-pr.yaml")
        del config["publications"]["package"]["triggers"][0]["pr"]
        del config["publications"]["package"]["notes"]
        targets = resolve.resolve(config, [])["publications"]
        for kind in ("ordinary", "release", None):
            with self.subTest(kind=kind):
                package = candidates(targets, "merge", "main", None, kind)["package"]
                self.assertNotIn("conditional", package)
                self.assertEqual(package["release_notes"], {"channel": "project"})

    def test_session_notice_is_stateless_and_does_not_grant_permission(self):
        targets = policy("paretorium.yaml")["publications"]
        for event, ref in [("push", "main"), ("tag", "v0.2.0")]:
            preview = publications.preview(targets, event, ref)
            self.assertEqual(preview["session_notice"], "warn-before-first-or-changed-effect")
            self.assertEqual(preview, publications.preview(targets, event, ref))
            for target in preview["candidates"].values():
                self.assertEqual(target["action_limit"], "explicit")
        self.assertNotIn("session_notice", publications.preview(targets, "push", "topic"))

    def test_session_authorization_cannot_come_from_policy(self):
        cfg = resolve.read(SKILL / "assets/continuous.yaml")
        cfg["publications"]["snapshots"]["session_authorized"] = True
        with self.assertRaisesRegex(ValueError, "session_authorized"):
            resolve.resolve(cfg, [])

    def test_cli_new_library_keeps_target_overrides(self):
        result = subprocess.run(
            [sys.executable, str(SKILL / "scripts/resolve.py"),
             str(SKILL / "assets/paretorium.yaml"), "--new-library", "--tag", "v0.1.0"],
            check=True, text=True, capture_output=True)
        data = json.loads(result.stdout)
        self.assertEqual(data["initial_version"], "0.1.0")
        self.assertEqual(data["publications"]["docs"]["versioning"], "git")
        self.assertEqual(data["publication_preview"]["candidates"]["package"]["versioning"], "semver")

    def test_other_branches_leave_notes_to_the_project(self):
        cfg = resolve.read(SKILL / "assets/continuous.yaml")
        cfg["publications"]["stable"]["triggers"].append({"push": "release/*"})
        targets = resolve.resolve(cfg, [])["publications"]
        candidate = candidates(targets, "push", "release/1.x")["stable"]
        self.assertEqual(candidate["release_notes"], {"channel": "project"})
