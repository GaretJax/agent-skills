# Versioning, publication and deployment

A repository can deliver several outputs on different schedules. Identify the specific artifact, destination, revision and event before pushing, merging, tagging, publishing release notes or dispatching a workflow. Apply the same checks when the user only requests integration.

## Map the effects

Read the release guide, package metadata, existing tags, CI definitions and any hosting integrations. Check the definitions that apply to the proposed revision as well as the current configuration. Follow downstream jobs and workflows. Distinguish building a candidate, publishing an artifact and deploying it. Each can succeed or fail independently.

Use `publications` in the project policy to describe known effects. Every named target requires an `action` (`release` or `deploy`), a `destination` and a nonempty list of `triggers`. Optional `versioning` overrides the project scheme for this output. A release target can declare `notes: project` to use the project's chosen source, such as a reviewed changelog, or `notes: continuous` to use the continuous release notes guidance below. Without `notes`, a matching `push` rule for `main` uses the continuous guidance; other triggers leave the choice to the project. See [continuous delivery](../assets/continuous.yaml), [Paretorium](../assets/paretorium.yaml) and the [release PR policy](../assets/release-pr.yaml).

| Trigger entry | Preview arguments | Meaning |
| --- | --- | --- |
| `push: main` | `--push main` | Branch update. A merge preview also checks matching push rules. |
| `merge: main` with `pr: release` | `--merge main --pr-kind release` | Merge of a release PR into `main`. Use `pr: ordinary` to match non-release PRs, or omit `pr` to match all PRs. |
| `tag: 'v*'` | `--tag v1.2.0` | Push of a tag, distinct from creating one locally |
| `release: 'v*'` | `--release v1.2.0` | Publication of a hosted release associated with the tag |
| `manual: docs.yml` | `--manual docs.yml --ref refs/heads/main` | Explicit invocation of a particular workflow |
| `schedule: nightly.yml` | `--schedule nightly.yml --ref refs/heads/main` | Scheduled run of a particular workflow |

A trigger contains one event. Any matching entry selects that target once. Check every matching target. For branch, tag and release names use an exact short name or one trailing `*` for a literal prefix. A prefix match alone cannot validate a version. For manual and scheduled runs, use the exact workflow identifier and optionally restrict it with `ref` set to a full Git ref. Always supply the full ref for these previews.

Use `--merge` when evaluating a PR merge, regardless of whether CI starts on the merge event or on the resulting branch update. It checks merge rules and push rules for the base branch; `--push` alone does not check merge rules. Use `--pr-kind release` or `--pr-kind ordinary` only after verifying how the actual workflow classifies the PR. If unsure, leave it out: the preview includes PR-specific effects and marks candidates that depend on the missing classification with `conditional: true`. A possible release still activates release rules until you verify that it cannot run. This selector describes effects; it neither evaluates CI conditions nor grants permission.

For branch pushes, specify `revisions: head` for the resulting tip or `revisions: each` for every newly introduced commit. If omitted, inspect the actual workflow. Given a three-commit push, check one output for the tip or three separate outputs respectively. For `each`, verify how the project handles merge commits, retries, cancellations and overlapping pushes. Identify each build by immutable revision or digest. A moving channel such as `latest` cannot prove which commits were published.

The offline resolver lists declared candidates in `publication_preview.candidates`. A candidate with `action: release` activates the project's release rules alongside the supplied change kinds. A deployment alone leaves those rules unchanged. The resolver never reads CI, runs jobs, enumerates commits or grants permission. An empty result can also mean missing configuration. Inspect path filters, job conditions, environment approvals and external integrations. When actual automation and policy disagree, explain the discrepancy and resolve the affected operation before triggering it.

## Check authorization before triggering automation

### Before the first publishing push or merge in a session

1. Check the initiating action and every downstream effect. For a merge, include effects specific to the PR and effects of the resulting branch update. For a tag push, include any triggered release. Read each target's `action_limit` and verify the actual workflows. The preview's `session_notice` is a reminder. The resolver cannot know who authorized what.
2. **Warn before acting.** Name the repository, ref, affected artifacts or sites, destinations, and whether publication covers each commit or only the tip. Give this warning on the first affected action of every session, including when the push itself is already authorized. Skip the warning for a verified build-only action.
3. If current authorization already covers the action and identified effects, proceed after the warning. Otherwise ask once, offering approval for this operation or for matching operations throughout the current session. Wait for a decision before triggering the effect. A warning or silence grants no permission.

> Pushing to `example/library:main` publishes a snapshot for each new commit and deploys the tip to staging. Should I push once, or may I make further pushes with these same effects for the rest of this session?

### Subsequent actions

- Keep an explicit session grant in conversation context only. Match the repository, operations authorized, branch or ref scope, destinations, outputs and publication behavior. Recheck the effective workflows on each action. For a covered operation, proceed without asking again. A one-time approval ends after that operation.
- Warn again before a new or changed effect, including a new destination or a switch from tip-only to per-commit publication. Get authorization for anything outside the grant. A grant for pushes to `main` does not cover a tag push, a manual release or a merge unless expressly included.
- Honor revocation immediately. Discard session grants at session end. Never save them to policy files, local state or long-term memory. A grant cannot override `never`, host protections or required reviews.
- If a required effect exceeds the authorized scope, stop before the initiating action and offer a check-only route if available. Never disable a workflow to complete a push.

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

### New libraries

For a **new versioned library without an existing convention**, use SemVer starting at `0.1.0`. Pass `--new-library` when initializing the library. The resolver returns the initial version and pre-1.0 breaking-change rule. It preserves explicit alternative schemes and per-target overrides. Omit this flag for ongoing releases. Never reset an existing library to its initial version.

For libraries following this convention, increment the minor component for pre-1.0 breaking changes, reset the patch component and document the migration. A breaking change from `0.4.2` produces `0.5.0`. A compatible fix produces `0.4.3`. Follow existing project rules where defined.

## Prepare release notes

Choose the channel by **how the particular release is delivered and reviewed**, not just by the CI event name. A repository can continuously publish snapshots and also publish stable releases from tags or release PRs. A deployment alone, such as updating a documentation site, requires no package release notes.

### Continuous releases from the main branch

- Use GitHub Releases as the public record. Never maintain or commit a changelog for this stream. Do not delete a changelog belonging to a separate tagged or release-PR stream.
- Generate user-facing notes from the changes since the previous published revision in the same channel. For per-commit delivery, use consecutive release boundaries. For tip-only delivery, cover the full interval since the last delivered tip. Match each set of notes to an immutable version and revision.
- Prefer generating the notes before packaging and embedding that same text in the artifact when the format permits. Use a temporary build directory. Inspect the built package for the notes and publish the same text to GitHub Releases. Keep generated files out of Git.
- Check whether creating a release or its tag triggers another publication. Use the project's existing automation, verify the exact source revision, and prevent recursive publication or duplicate releases. If automation is missing, propose the change or prepare the notes within scope. Publishing a GitHub Release requires authorization.

### Tagged releases

Let the project choose. Inspect the merge strategy, release tooling and documentation workflow. A reviewed changelog may suit projects that publish versioned documentation. A project with curated PR titles may generate hosted notes at tag time. Reuse the project's chosen source and avoid duplicating manual work. If no choice is documented, provide a draft and leave the channel undecided. Apply the same project-specific approach to scheduled or manual releases unless they implement an established continuous or tagged workflow.

### Release PRs that publish on merge

Opening or updating a release PR can be preparation only. If merging it triggers a release, the merge is the publishing action, even if a bot later creates the tag or GitHub Release. Declare the merge and its downstream outputs, not a tag-push trigger unless pushing the tag actually starts another workflow. An ordinary merge authorization does not cover merging a publishing release PR.

Verify that the workflow distinguishes the release PR from ordinary changes, takes the version and notes that were reviewed, and builds from the exact merged revision rather than the current branch tip. Use that revision for all downstream jobs. The PR can review a changelog or another notes source; reuse the reviewed notes for the hosted release. Verify the outcome if creating the tag, publishing the package, or publishing the hosted notes can fail independently.

For all channels, lead with breaking changes and migration instructions, then cover user-visible features, fixes, compatibility constraints and known issues. Include helpful links and exclude private working notes.

## Verify delivery

1. Verify the intended revision, target channel, required reviews and checks. Test the artifact that will be distributed. For tagged delivery, confirm that the exact tag matches the version and references the reviewed commit on the intended release line. If a tag push initiates publication, push only the intended tag.
2. Follow each triggered run through its build, approval, publication and deployment steps as applicable. Correlate the run with the exact revision. A queued or skipped job is not a successful delivery.
3. Verify the destination. For a package, check registry metadata and install the exact version in a clean environment when possible. For a service or site, verify the deployed revision and exercise the changed behavior.
4. Report each target, revision, version or digest, evidence and any unresolved step. On partial failure, inspect the destination before retrying. Retry only missing work when safe. Preserve published versions and tags. Follow the project's rollback or forward-fix procedure.
