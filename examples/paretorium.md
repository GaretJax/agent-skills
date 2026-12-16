# Applying the development skill to Paretorium

This example uses a [snapshot of Paretorium](https://github.com/GaretJax/paretorium/tree/e545cfa99dd53cebdca5f823e94140c5c11be55d). It illustrates a proposed configuration. The project has its own instructions.

## What to preserve

- **One purpose per change.** The [0.2.0 commit](https://github.com/GaretJax/paretorium/commit/2931bd1d3d50025e5271856c0206d2012e7e9d00) adds interactive diagrams, checks them in tests, updates examples and documentation, and records the release version. The [0.1.1 fix](https://github.com/GaretJax/paretorium/commit/c7fb04a541c7b5a2831f6a4c10a4218424fc9627) updates dependencies, the lockfile and notebook instructions together. Keep related work together even when it crosses directories.
- **A lightweight backlog.** The [project checklist](https://github.com/GaretJax/paretorium/blob/e545cfa99dd53cebdca5f823e94140c5c11be55d/todo.md) distinguishes active and parked items. Reuse an existing entry when relevant. A parked idea is outside the current task unless explicitly selected.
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

## Walk through a change

Suppose a maintainer requests a new diagram export format. Check the relevant backlog entry and define how a user will verify the output. Work on a topic branch. Include the implementation, tests, example and user-facing reference in the same logical change. Follow the [test instructions](https://github.com/GaretJax/paretorium/blob/e545cfa99dd53cebdca5f823e94140c5c11be55d/README.md#tests) and [documentation checks](https://github.com/GaretJax/paretorium/blob/e545cfa99dd53cebdca5f823e94140c5c11be55d/docs-deployment.md). Inspect downloadable examples for private data and unintended generated files.

For implementation alone, finish with the local changes, check results and a proposed PR summary. An authorized PR runs documentation checks. Before merging, account for the documentation deployment triggered by main. A green documentation build supplies no evidence that the full Python suite ran.

For a separately requested release, follow the [publishing guide](https://github.com/GaretJax/paretorium/blob/e545cfa99dd53cebdca5f823e94140c5c11be55d/publishing.md). Verify the project version and lockfile, the reviewed revision on main, and the matching annotated tag. Validate the artifacts before publishing. Verify the published distribution from a clean environment. Keep these project-specific steps out of other repositories' defaults.
