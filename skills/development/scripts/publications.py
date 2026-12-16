"""Validate declared publication targets and preview events without running CI."""

# A branch update, a tag push and a published release are distinct events.
EVENTS = ("push", "tag", "release", "manual", "schedule")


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
    fields(rule, EVENTS + ("ref", "revisions"), path)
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
    return dict(rule)


def matches(rule, event, value, ref):
    if event not in rule:
        return False
    pattern = rule[event]
    if event in ("manual", "schedule"):
        return pattern == value and ("ref" not in rule or rule["ref"] == ref)
    return value.startswith(pattern[:-1]) if pattern.endswith("*") else value == pattern


def preview(targets, event, value, ref=None):
    """Return candidate effects. A match neither authorizes nor executes a job."""
    if event not in EVENTS:
        raise ValueError(f"unknown publication event {event}")
    nonempty(value, event)
    if event in ("manual", "schedule"):
        full_ref(ref, "--ref")
    elif ref is not None:
        raise ValueError("--ref applies only to --manual or --schedule")
    elif value.startswith("refs/") or "*" in value:
        raise ValueError("preview requires a concrete short branch or tag name")
    effects = {}
    for name, target in targets.items():
        matched = [r for r in target["triggers"] if matches(r, event, value, ref)]
        if matched:
            effects[name] = {**target, "triggers": matched}
            if target["action"] == "release":
                # Choose by matched event, even for a target with several triggers.
                effects[name]["release_notes"] = (
                    {"channel": "github-releases", "committed_changelog": False,
                     "bundle_in_artifact": "preferred"}
                    if event == "push" and value == "main" else {"channel": "project"}
                )
    result = {"event": event, "value": value, "ref": ref, "candidates": effects}
    if effects and event in ("push", "tag"):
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
        fields(target, ("action", "destination", "versioning", "triggers"), path)
        action = target.get("action")
        if action not in ("release", "deploy"):
            raise ValueError(f"{path}.action must be release or deploy")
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
