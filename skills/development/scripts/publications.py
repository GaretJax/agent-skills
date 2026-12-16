"""Validate declared publication targets and preview events without running CI."""

# A merge can trigger both merge-specific jobs and jobs for the branch update.
EVENTS = ("push", "merge", "tag", "release", "manual", "schedule")
PR_KINDS = ("ordinary", "release")
NOTES = ("project", "continuous")


def nonempty(value, path):
    if not isinstance(value, str) or not value.strip() or value.strip() != value:
        raise ValueError(f"{path} must be a nonempty string without outer whitespace")
    return value


def fields(obj, allowed, path):
    if not isinstance(obj, dict):
        raise ValueError(f"{path} must be a mapping")
    for key in obj:
        if key not in allowed:
            raise ValueError(f"unknown key {path}.{key}")


def full_ref(value, path):
    value = nonempty(value, path)
    prefixes = ("refs/heads/", "refs/tags/")
    if not value.startswith(prefixes) or value.endswith("/") or any(c in value for c in " *?[]"):
        raise ValueError(f"{path} requires an exact refs/heads/... or refs/tags/... name")


def trigger(rule, path):
    fields(rule, EVENTS + ("ref", "revisions", "pr"), path)
    events = [key for key in EVENTS if key in rule]
    if len(events) != 1:
        raise ValueError(f"{path} must select exactly one event from {EVENTS}")
    event = events[0]
    value = nonempty(rule[event], f"{path}.{event}")
    if event in ("manual", "schedule"):
        if "ref" in rule:
            full_ref(rule["ref"], f"{path}.ref")
    elif "ref" in rule:
        raise ValueError(f"{path}.ref applies only to manual or scheduled runs")
    elif value.startswith("refs/"):
        raise ValueError(f"{path}.{event} requires a short branch or tag name")
    elif "*" in value[:-1] or any(c in value for c in "?[]"):
        raise ValueError(f"{path}.{event} supports only a single trailing *")
    if "revisions" in rule:
        if event != "push" or rule["revisions"] not in ("head", "each"):
            raise ValueError(f"{path}.revisions requires push and either head or each")
    if "pr" in rule and (event != "merge" or rule["pr"] not in PR_KINDS):
        raise ValueError(f"{path}.pr requires merge and one of {PR_KINDS}")
    return dict(rule)


def matches(rule, event, value, ref, pr_kind=None):
    # A merge updates its base branch, so include matching push rules too.
    if event == "merge" and "push" in rule:
        event = "push"
    if event not in rule:
        return False
    if pr_kind is not None and "pr" in rule and rule["pr"] != pr_kind:
        return False
    pattern = rule[event]
    if event in ("manual", "schedule"):
        return pattern == value and ("ref" not in rule or rule["ref"] == ref)
    return value.startswith(pattern[:-1]) if pattern.endswith("*") else value == pattern


def candidate(target, matched, value, pr_kind):
    effect = {**target, "triggers": matched}
    # An unknown PR kind must not hide a possible publication.
    matched_kinds = {r.get("pr") for r in matched}
    if pr_kind is None and None not in matched_kinds and matched_kinds != set(PR_KINDS):
        effect["conditional"] = True
    if target["action"] == "release":
        continuous = value == "main" and any("push" in r for r in matched)
        notes = target.get("notes", "continuous" if continuous else "project")
        effect["release_notes"] = (
            {"channel": "github-releases", "committed_changelog": False,
             "bundle_in_artifact": "preferred"}
            if notes == "continuous" else {"channel": "project"}
        )
    return effect


def preview(targets, event, value, ref=None, pr_kind=None):
    """Return candidate effects. A match neither authorizes nor executes a job."""
    if event not in EVENTS:
        raise ValueError(f"unknown publication event {event}")
    if pr_kind is not None and (event != "merge" or pr_kind not in PR_KINDS):
        raise ValueError(f"--pr-kind requires --merge and one of {PR_KINDS}")
    nonempty(value, event)
    if event in ("manual", "schedule"):
        full_ref(ref, "--ref")
    elif ref is not None:
        raise ValueError("--ref applies only to --manual or --schedule")
    elif value.startswith("refs/") or "*" in value:
        raise ValueError("preview requires a concrete short branch or tag name")
    effects = {}
    for name, target in targets.items():
        matched = [r for r in target["triggers"] if matches(r, event, value, ref, pr_kind)]
        if matched:
            effects[name] = candidate(target, matched, value, pr_kind)
    result = {"event": event, "value": value, "ref": ref, "candidates": effects}
    if event == "merge":
        result["pr_kind"] = pr_kind
    if effects and event in ("push", "merge", "tag"):
        # The agent handles conversation state. The resolver holds no grants.
        result["session_notice"] = "warn-before-first-or-changed-effect"
    return result


def validate(targets, policy, schemes):
    if not isinstance(targets, dict):
        raise ValueError("publications must be a mapping of target names")
    result = {}
    for name, target in targets.items():
        nonempty(name, "publication target")
        path = f"publications.{name}"
        fields(target, ("action", "destination", "versioning", "triggers", "notes"), path)
        action = target.get("action")
        if action not in ("release", "deploy"):
            raise ValueError(f"{path}.action must be release or deploy")
        if "notes" in target and (action != "release" or target["notes"] not in NOTES):
            raise ValueError(f"{path}.notes requires action: release and one of {NOTES}")
        nonempty(target.get("destination"), f"{path}.destination")
        version = target.get("versioning", "inherit")
        if version not in schemes:
            raise ValueError(f"{path}.versioning must be one of {schemes}")
        rules = target.get("triggers")
        if not isinstance(rules, list) or not rules:
            raise ValueError(f"{path}.triggers requires a nonempty list")
        result[name] = {
            **target,
            "versioning": policy["versioning"] if version == "inherit" else version,
            "triggers": [trigger(rule, f"{path}.triggers[{i}]") for i, rule in enumerate(rules)],
            "action_limit": policy["autonomy"][action],
        }
    return result
