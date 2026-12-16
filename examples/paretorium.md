# Applying the development skill to Paretorium

This example uses a [snapshot of Paretorium](https://github.com/GaretJax/paretorium/tree/e545cfa99dd53cebdca5f823e94140c5c11be55d). It illustrates a proposed configuration. The project has its own instructions.

## What to preserve

- **One purpose per change.** The [0.2.0 commit](https://github.com/GaretJax/paretorium/commit/2931bd1d3d50025e5271856c0206d2012e7e9d00) adds interactive diagrams, checks them in tests, updates examples and documentation, and records the release version. The [0.1.1 fix](https://github.com/GaretJax/paretorium/commit/c7fb04a541c7b5a2831f6a4c10a4218424fc9627) updates dependencies, the lockfile and notebook instructions together. Keep related work together even when it crosses directories.
- **A lightweight backlog.** The [project checklist](https://github.com/GaretJax/paretorium/blob/e545cfa99dd53cebdca5f823e94140c5c11be55d/todo.md) distinguishes active and parked items. Read the tracked file as context. Keep new private entries in a separate local `todo.md` outside the worktree. Never commit checklist edits. A parked idea is outside the current task unless explicitly selected.
- **Existing message style.** Recent subjects use plain imperative language. Follow that convention here. A new project without a style would use `feat(visualization): add interactive model diagrams`.
- **Separate checks from publication.** The [documentation workflow](https://github.com/GaretJax/paretorium/blob/e545cfa99dd53cebdca5f823e94140c5c11be55d/.github/workflows/docs.yml) checks PRs and deploys successful builds on main. The [release workflow](https://github.com/GaretJax/paretorium/blob/e545cfa99dd53cebdca5f823e94140c5c11be55d/.github/workflows/release.yml) builds on manual dispatch and publishes on a qualifying tag push.

## Suggested policy for ongoing library development

```yaml
schema: 1
profile: emerging
changes:
  breaking:
    compatibility: migration
    review: independent
  release:
    tests: full
```

This proposal adds a topic branch and PR for each change while keeping issues optional. It inherits the existing subject style and release process. With no established PR merge strategy, use a merge commit. The linear commit history alone cannot tell us how to merge a future PR.

## Preview publication separately for each output

The [complete example](../skills/development/assets/paretorium.yaml) adds the effects of the two workflows in this snapshot. These are candidate outcomes subject to workflow checks.

| Event | Documentation | Python package |
| --- | --- | --- |
| Pull request | Check build | No publication |
| Push to `main` | Check and deploy the tip | No publication |
| Manual `docs.yml` on `main` | Check and deploy | No publication |
| Manual `release.yml` on `main` | No deployment | Test and build only |
| Push of `v0.2.0` | No deployment | Eligible to publish after validation |

For a tag push, verify that the revision belongs to `main` and the tag matches `v` followed by the exact version in `pyproject.toml`. A `v*` prefix alone is insufficient.

## Walk through a change

Suppose a maintainer requests a new diagram export format. Check the relevant backlog entry and define how a user will verify the output. Work on a topic branch. Include the implementation, tests, example and user-facing reference in the same logical change. Follow the [test instructions](https://github.com/GaretJax/paretorium/blob/e545cfa99dd53cebdca5f823e94140c5c11be55d/README.md#tests) and [documentation checks](https://github.com/GaretJax/paretorium/blob/e545cfa99dd53cebdca5f823e94140c5c11be55d/docs-deployment.md). Inspect downloadable examples for private data and unintended generated files.

For implementation alone, finish with the local changes, check results and a proposed PR summary. An authorized PR runs documentation checks. Before the first merge of the session, warn that the main branch deploys documentation. If the maintainer authorizes further merges with that same effect for this session, proceed without repeated prompts. This permission excludes publishing to PyPI. The tagged package follows the project’s release note convention. A green documentation build supplies no evidence that the full Python suite ran.

For a separately requested release, follow the [publishing guide](https://github.com/GaretJax/paretorium/blob/e545cfa99dd53cebdca5f823e94140c5c11be55d/publishing.md). Verify the project version and lockfile, the reviewed revision on main, and the matching annotated tag. Validate the artifacts before publishing. Verify the published distribution from a clean environment. Keep these project-specific steps out of other repositories' defaults.

## Decide how much planning a task needs

The [backlog](https://github.com/GaretJax/paretorium/blob/e545cfa99dd53cebdca5f823e94140c5c11be55d/todo.md) provides three useful examples. These are proposed ways to handle the work if selected.

### Progress reporting

Keep the existing checklist item. One acceptance test can make the constraint concrete. Run the same small CLI study with and without progress reporting, capture standard output and standard error separately, and verify that the machine-readable result remains parseable and equivalent. Progress messages should stay off standard output.

### Parallel evaluation

Write down what a caller can rely on before selecting a worker implementation. Given the same study and seed, compare serial and parallel runs for paired draws and result ordering. Verify the serial streaming path remains available. Decide how a worker failure should be reported.

This change has dependent steps, so pass `--multi-step` to the resolver and keep the implementation plan local. Capture the reproducibility contract in the PR. If the design introduces a lasting requirement that every model be serializable, explain the alternatives and consequences in that same PR. A separate decision document requires an explicit request.

### Matched-design shift chart

Leave this item parked unless selected. A request to improve an adjacent plot does not activate it.

## Test what the consumer sees

Two small end-to-end tests in this snapshot provide complementary evidence.

- [A study outside the checkout](https://github.com/GaretJax/paretorium/blob/e545cfa99dd53cebdca5f823e94140c5c11be55d/tests/test_framework.py) creates a study in a temporary directory, invokes the CLI for validation and evaluation, and parses the JSON. A square of side 3 must yield mean area 9 with the expected units. That known answer detects an error shared by every exporter.
- [CSV and JSON interchange](https://github.com/GaretJax/paretorium/blob/e545cfa99dd53cebdca5f823e94140c5c11be55d/tests/test_interchange.py) runs the same study twice with three samples and seed 42. It compares design IDs, feasibility rates, Pareto membership and other fields across representations. This detects inconsistencies between exporters. Agreement alone cannot establish that the underlying computation is correct.

For the proposed progress reporting change, extend the existing CLI scenario. Run the same tiny seeded input with progress enabled and disabled. Parse standard output, compare the substantive results and verify that progress reaches standard error when requested. This exercises the real argument parser, evaluation and output streams. A mock asserting that a logging helper was called could miss a corrupted JSON stream.

For release verification, exercise the built wheel in a clean environment as described in the [release workflow](https://github.com/GaretJax/paretorium/blob/e545cfa99dd53cebdca5f823e94140c5c11be55d/.github/workflows/release.yml). A successful source-tree test cannot establish that the package contains everything the consumer needs.
