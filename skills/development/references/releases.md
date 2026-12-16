# Versioning, publication and deployment

A repository can deliver several outputs on different schedules. Identify the specific artifact, destination, revision and event before pushing, merging, tagging, publishing release notes or dispatching a workflow. Apply the same checks when the user only requests integration.

## Map the effects

Read the release guide, package metadata, existing tags, CI definitions and any hosting integrations. Check the definitions that apply to the proposed revision as well as the current configuration. Follow downstream jobs and workflows. Distinguish building a candidate, publishing an artifact and deploying it. Each can succeed or fail independently.

Use `publications` in the project policy to describe known effects. Every named target requires an `action` (`release` or `deploy`), a `destination` and a nonempty list of `triggers`. Optional `versioning` overrides the project scheme for this output. A branch can publish immutable snapshots while tags publish stable packages. See [continuous delivery](../assets/continuous.yaml) and [Paretorium](../assets/paretorium.yaml).

| Trigger entry | Preview arguments | Meaning |
| --- | --- | --- |
| `push: main` | `--push main` | Branch update, including the result of merging a PR |
| `tag: 'v*'` | `--tag v1.2.0` | Push of a tag, distinct from creating one locally |
| `release: 'v*'` | `--release v1.2.0` | Publication of a hosted release associated with the tag |
| `manual: docs.yml` | `--manual docs.yml --ref refs/heads/main` | Explicit invocation of a particular workflow |
| `schedule: nightly.yml` | `--schedule nightly.yml --ref refs/heads/main` | Scheduled run of a particular workflow |

A trigger contains one event. Any matching entry selects that target once. Check every matching target. For branch, tag and release names use an exact short name or one trailing `*` for a literal prefix. A prefix match alone cannot validate a version. For manual and scheduled runs, use the exact workflow identifier and optionally restrict it with `ref` set to a full Git ref. Always supply the full ref for these previews.

For branch pushes, specify `revisions: head` for the resulting tip or `revisions: each` for every newly introduced commit. If omitted, inspect the actual workflow. Given a three-commit push, check one output for the tip or three separate outputs respectively. For `each`, verify how the project handles merge commits, retries, cancellations and overlapping pushes. Identify each build by immutable revision or digest. A moving channel such as `latest` cannot prove which commits were published.

The offline resolver lists declared candidates in `publication_preview.candidates`. A candidate with `action: release` activates the project's release rules alongside the supplied change kinds. A deployment alone leaves those rules unchanged. The resolver never reads CI, runs jobs, enumerates commits or grants permission. An empty result can also mean missing configuration. Inspect path filters, job conditions, environment approvals and external integrations. When actual automation and policy disagree, explain the discrepancy and resolve the affected operation before triggering it.

## Check authorization before triggering automation

Check the initiating action and all candidate effects. An instruction to prepare a release permits local preparation only. For an authorized merge to `main`, consider the resulting push and any downstream deployments. For a tag push, check both tag and publication rules. Publishing a hosted release can itself start a second workflow.

Read each target's `action_limit` from the preview. Apply the corresponding release or deployment permission. A trigger declaration describes what happens and cannot grant authority. If a required effect exceeds the authorized scope, stop before the initiating action and report which output is affected. Prefer an authorized check-only route when available. Do not bypass an approval environment or disable a workflow to complete a push.

## Choose the version

Locate the last published artifact in the same channel and its source revision. Compare the public contract to that baseline. Check the authoritative version file or generator, lockfiles, tag convention and any independently versioned components. A commit prefix is a clue. Base the bump on the combined observable change.

| Scheme | Decision |
| --- | --- |
| `semver` | For stable versions, increment patch for compatible fixes, minor for compatible functionality or deprecation, and major for incompatible changes. Reset lower components. Apply the largest applicable bump once. |
| `calver` | Follow the existing calendar fields, time zone, padding and same-period counter. With a yearly, monthly and sequence convention, a second December build might be `2026.12.2`. Check the period boundary. |
| `sequential` | Use the project's authoritative allocator. Recheck availability before publication to avoid collisions with concurrent runs. |
| `git` | Use the project's revision or tag derivation. Check that the necessary history and tags are present and retain the full source SHA. |
| `none` | Skip version edits. Identify deployed content by source revision or artifact digest. |
| `inherit` | Follow existing tooling and project conventions. Surface ambiguity before publishing. |

Check prerelease identifiers, package-format constraints and channel rules. Keep prereleases off stable channels unless explicitly promoted. Respect `compatibility: preserve` even when a larger version number is available. Never silently graduate a project to 1.0.

For a new versioned project, choose a scheme and starting version with the maintainer before the first publication. In an existing 0.x series, inspect the project's compatibility rules. For example, a project that reserves pre-1.0 minor bumps for incompatible changes could move from `0.4.2` to `0.5.0` and document the migration. Never infer that policy from a leading zero alone.

## Prepare release notes

Use the project's established channel and format. Group changes by user impact since the previous public release. Highlight breaking changes and migration instructions first, then new behavior, fixes, compatibility constraints and known issues. Link supporting PRs where useful. Keep internal planning notes private.

When the project maintains `CHANGELOG.md`, update its unreleased section as changes land, then move the relevant entries under the version and release date during preparation. Reuse that text for hosted release notes. When it uses GitHub Releases alone, draft the notes there or locally before publication. If the project has no convention, provide the draft in the handoff and leave the publication channel undecided. Continuous snapshots can be identified by revision and comparison link without creating a public release for each build.

## Verify delivery

1. Verify the intended revision, target channel, required reviews and checks. Test the artifact that will be distributed. For tagged delivery, confirm that the exact tag matches the version and references the reviewed commit on the intended release line. Push only the intended tag.
2. Follow each triggered run through its build, approval, publication and deployment steps as applicable. Correlate the run with the exact revision. A queued or skipped job is not a successful delivery.
3. Verify the destination. For a package, check registry metadata and install the exact version in a clean environment when possible. For a service or site, verify the deployed revision and exercise the changed behavior.
4. Report each target, revision, version or digest, evidence and any unresolved step. On partial failure, inspect the destination before retrying. Retry only missing work when safe. Preserve published versions and tags. Follow the project's rollback or forward-fix procedure.
