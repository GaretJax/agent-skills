"""Print the effective development policy without touching Git or the network."""

import argparse
import json
from pathlib import Path

import yaml

import publications

PROFILES = Path(__file__).resolve().parents[1] / "references" / "profiles.yaml"
KINDS = ("editorial", "maintenance", "bugfix", "feature", "refactor",
         "architectural", "breaking", "experiment", "release")
ACTIONS = ("commit", "push", "issue", "open-pr", "merge", "release", "deploy")
# Ordered from least to most restrictive. Multiple matching rules take the maximum.
GATES = {
    "issue": ("optional", "required"),
    "plan": ("optional", "required"),
    "pr": ("optional", "required"),
    "review": ("self", "independent"),
    "tests": ("targeted", "regression", "full"),
    "compatibility": ("flexible", "document", "migration", "preserve"),
}
OPTIONS = {
    **GATES,
    "tracking": ("inherit", "local", "github"),
    "branch": ("direct-allowed", "topic"),
    "commits": ("checkpoint", "logical", "atomic"),
    "messages": ("inherit", "conventional", "free"),
    "merge": ("inherit", "squash", "rebase", "merge-commit", "ff-only"),
    "versioning": ("inherit", "none", "semver", "calver", "sequential", "git"),
    "docs": ("affected", "always"),
}


class UniqueLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or key in result:
                raise ValueError(f"duplicate or non-string key at {key_node.start_mark}")
            result[key] = self.construct_object(value_node, deep=deep)
        return result


def read(path):
    return yaml.load(Path(path).read_text(encoding="utf-8"), Loader=UniqueLoader)


def check(values, options, location):
    if not isinstance(values, dict):
        raise ValueError(f"{location} must be a mapping")
    for key, value in values.items():
        if key not in options:
            raise ValueError(f"unknown key {location}.{key}")
        if value not in options[key]:
            raise ValueError(f"{location}.{key} must be one of {options[key]}")


def resolve(config, kinds, *, multi_step=False, high_risk=False, new_library=False):
    data = read(PROFILES)
    if not isinstance(config, dict) or type(config.get("schema")) is not int or config["schema"] != 1:
        raise ValueError("expected a mapping with schema: 1")
    profile = config.get("profile")
    if not isinstance(profile, str) or profile not in data["profiles"]:
        raise ValueError(f"expected profile from {list(data['profiles'])}")
    reserved = {"schema", "profile", "autonomy", "changes", "publications"}
    overrides = {k: v for k, v in config.items() if k not in reserved}
    check(overrides, OPTIONS, "project")
    actions = config.get("autonomy", {})
    check(actions, dict.fromkeys(ACTIONS, ("allowed", "explicit", "never")), "autonomy")
    policy = {**data["defaults"], **data["profiles"][profile], **overrides}
    if policy["branch"] == "direct-allowed" and profile != "exploratory":
        raise ValueError("direct-allowed requires the exploratory profile")
    policy["autonomy"] = {**policy["autonomy"], **actions}
    policy["fallbacks"] = {
        key: value for key, value in data["fallbacks"].items()
        if policy[key] == "inherit"
    }
    if policy["tracking"] == "inherit":
        policy["fallbacks"]["tracking"] = data["tracking_fallbacks"][profile]
    # The caller establishes that this is a new versioned library. Never
    # infer that from maturity or replace an explicitly selected scheme.
    if new_library and policy["versioning"] in ("inherit", "semver"):
        policy["versioning"] = "semver"
        policy["initial_version"] = "0.1.0"
        policy["pre_1_breaking_bump"] = "minor"
    policy["publications"] = publications.validate(
        config.get("publications", {}), policy, OPTIONS["versioning"]
    )
    rules = config.get("changes", {})
    if not isinstance(rules, dict):
        raise ValueError("changes must be a mapping")
    for kind, rule in rules.items():
        if kind not in KINDS:
            raise ValueError(f"unknown change kind {kind}")
        check(rule, GATES, f"changes.{kind}")
    for kind in sorted(set(kinds)):
        if kind not in KINDS:
            raise ValueError(f"unknown change kind {kind}")
        for key, value in rules.get(kind, {}).items():
            policy[key] = max(policy[key], value, key=GATES[key].index)
    if multi_step or high_risk:
        policy["plan"] = "required"
    # Scope governs the final check. Keep the edit loop focused in every profile.
    if high_risk:
        policy["tests"] = "full"
    policy["plan_storage"] = "local"
    if policy["review"] == "independent":
        policy["pr"] = "required"
    if policy["pr"] == "required":
        policy["branch"] = "topic"
    return {"profile": profile, "kinds": sorted(set(kinds)), **policy}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--change", action="append", choices=KINDS, default=[])
    parser.add_argument("--multi-step", action="store_true",
                        help="The task has dependent implementation steps")
    parser.add_argument("--high-risk", action="store_true",
                        help="Require a local plan and full verification before integration")
    parser.add_argument("--new-library", action="store_true",
                        help="Initialize a versioned library with no existing version convention")
    events = parser.add_mutually_exclusive_group()
    for name in publications.EVENTS:
        label = "WORKFLOW" if name in ("manual", "schedule") else "NAME"
        events.add_argument("--" + name, metavar=label,
                            help=f"Preview declared effects of a {name} event")
    parser.add_argument("--ref", help="Full ref for a manual or scheduled workflow")
    parser.add_argument("--pr-kind", choices=publications.PR_KINDS,
                        help="Verified PR kind for --merge; omission keeps possible effects")
    args = parser.parse_args()
    if args.pr_kind is not None and args.merge is None:
        parser.error("--pr-kind requires --merge")
    try:
        config = read(args.config)
        flags = {"multi_step": args.multi_step, "high_risk": args.high_risk,
                 "new_library": args.new_library}
        policy = resolve(config, args.change, **flags)
        event = next((key for key in publications.EVENTS if getattr(args, key) is not None), None)
        if event:
            preview = publications.preview(
                policy["publications"], event, getattr(args, event), args.ref, args.pr_kind
            )
            if any(t["action"] == "release" for t in preview["candidates"].values()):
                policy = resolve(config, [*args.change, "release"], **flags)
            policy["publication_preview"] = preview
        elif args.ref is not None:
            parser.error("--ref requires --manual or --schedule")
        print(json.dumps(policy, indent=2))
    except (ValueError, OSError, yaml.YAMLError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
