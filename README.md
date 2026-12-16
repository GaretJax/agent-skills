# Agent skills

A collection of reusable skills for coding agents. Each directory under [skills/](skills/) is self-contained. Copy the whole directory into your agent's skill search path, or point the agent at its `SKILL.md`.

## [Development](skills/development/SKILL.md)

Adapt the development workflow to the project and the change. A prototype can accept a broad checkpoint commit while still requiring a reviewed pull request for an architectural change. Versioning, merge strategy and agent permissions are independent choices.

Start with a project-root `.development.yaml` like this one.

```yaml
schema: 1
profile: exploratory
versioning: semver
changes:
  architectural:
    plan: required
    review: independent
```

Choose from `exploratory`, `emerging`, `established` and `maintenance`. See the [policy guide](skills/development/references/policy.md) for defaults and precedence, the [practices](skills/development/references/practices.md) for the workflow, and [examples](skills/development/assets/) for starting configurations.

Try a prompt such as “Use the development skill to plan a breaking API change. Explain what needs review and stop before editing.”

The [engineering principles](skills/development/references/principles.md) apply across all four profiles. The [Git workflow](skills/development/references/git.md) limits direct commits to exploratory projects. Where project conventions are absent, use Conventional Commits with optional scopes and preserve PR history with merge commits.

The [planning guide](skills/development/references/planning.md) keeps `todo.md` and implementation plans local. Established and maintenance projects default to GitHub issues. Keep specifications and design decisions in issues or PRs unless separate documents are requested.

See [Paretorium as a worked example](examples/paretorium.md) for a library with a lightweight backlog, documentation deployment and a separate package release process.

### Test the user journey

The [verification guide](skills/development/references/verification.md) favors fast end-to-end checks through the public interface. Add narrower tests when they catch a distinct risk. Coverage targets apply only when explicitly required by the project specification, such as `README.md` or `AGENTS.md`. Use `--high-risk` to require the full suite before integration, even for exploratory work.

For a focused check of this skill, run the following from the collection root after the environment setup below. The [end-to-end tests](tests/test_workflow_e2e.py) copy the skill to a temporary location and invoke its CLI from a separate project. They check both valid policy decisions and the diagnostics a user sees for invalid input.

```sh
.venv/bin/python -m unittest discover -s tests -p 'test_workflow_e2e.py' -v
```

### Preview the policy

Run these commands from this collection's root with Python 3.10 or later. The resolver reads YAML and prints JSON. It makes no repository changes.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r skills/development/scripts/requirements.txt
.venv/bin/python skills/development/scripts/resolve.py \
  skills/development/assets/exploratory.yaml \
  --change architectural --change breaking
```

Expect a topic branch, a plan, a pull request, independent review and documentation of the break. Omit both change flags to see the base policy. The output describes what the workflow requires. Agents still need authorization to perform actions.

### Preview automated publication

One repository can publish [snapshots for every commit, staging for the tip and stable packages on tags](skills/development/assets/continuous.yaml). Each target has its own destination, triggers and version scheme. Preview an event from this collection's root.

```sh
skill=skills/development
.venv/bin/python "$skill/scripts/resolve.py" "$skill/assets/continuous.yaml" --push main
.venv/bin/python "$skill/scripts/resolve.py" "$skill/assets/paretorium.yaml" --tag v0.2.0
.venv/bin/python "$skill/scripts/resolve.py" "$skill/assets/paretorium.yaml" --manual release.yml --ref refs/heads/main
```

The first preview selects snapshots and staging. The second selects PyPI. The third lists no publication because Paretorium's manual release workflow only builds and checks artifacts.

In a [release PR workflow](skills/development/assets/release-pr.yaml), an ordinary merge updates the docs, while merging the release PR also publishes the package and its release notes:

```sh
.venv/bin/python "$skill/scripts/resolve.py" "$skill/assets/release-pr.yaml" --merge main --pr-kind ordinary
.venv/bin/python "$skill/scripts/resolve.py" "$skill/assets/release-pr.yaml" --merge main --pr-kind release
```

Leave out `--pr-kind` if unverified; the preview includes possible PR-specific effects. The [release guide](skills/development/references/releases.md) explains what to verify against real CI before acting. These commands perform no network operations.

### Release defaults

- **Session approval.** Before the first publishing push or merge, the agent warns about downstream effects. You can authorize one operation or matching operations for this session. A new session starts fresh.
- **New versioned libraries.** Use `--new-library` when no convention exists. The default is SemVer starting at `0.1.0`. A breaking change before 1.0 increments the minor version.
- **Continuous releases from main.** Use GitHub Releases. Prefer generating the same notes into the artifact at build time. Keep changelogs for this stream out of Git.
- **Tagged releases and release PRs.** Choose the notes format and channel per project. A publishing release PR can review the changelog, then use those notes in the hosted release. Documentation deployments alone do not create package release notes.

### Contributing another skill

Use a Conventional Commit PR title, such as `docs(development): clarify release review`.
GitHub checks the title on PRs and uses it as the default merge commit subject.
Keep that subject when merging.

Add `skills/<name>/SKILL.md` with a name and description in YAML front matter. Keep its examples, references and scripts alongside it and link it here. Put tests in [tests/](tests/). Run the suite from the collection root.

```sh
.venv/bin/python -m unittest discover -s tests -v
```
