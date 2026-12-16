# Working on a change

## Classify the work

Use all applicable kinds. A feature that changes a public contract may also be architectural and breaking. Include a rule even if its consequences are inconvenient.

| Kind | Evidence to gather |
| --- | --- |
| editorial | Check spelling, rendering, links and the absence of behavioral changes. |
| maintenance | Identify dependency or tooling changes and check the affected build paths. |
| bugfix | Reproduce the failure and show the fixed behavior. Add a regression test where feasible. |
| feature | Define acceptance criteria and exercise the user-visible path and important failure cases. |
| refactor | Establish the behavior to preserve and compare before and after. |
| architectural | Record the decision, alternatives, consequences and boundaries affected. |
| breaking | Identify affected consumers, previous behavior and the transition path. |
| experiment | State the hypothesis and stopping condition. Capture findings and decide what to keep. |
| release | Check the candidate revision, changes since the previous release and reproducibility of the artifact. |

## Before editing

Apply [work tracking and planning](planning.md). Check existing commitments, define acceptance criteria and satisfy the applicable tracking and planning requirements before implementation.

Choose the branch using the [Git workflow](git.md). Check which pushes, merges and tags trigger external effects before deciding where to stop.

## Implement and verify

- Prefer the smallest coherent change that meets the acceptance criteria. Preserve existing interfaces unless a deliberate break is within scope.
- With flexible compatibility, identify any break. With document, record it in user-facing documentation. With migration, include concrete before and after usage and transition steps. With preserve, retain the old contract or flag a conflict before changing it.
- Update affected examples, public documentation and configuration guidance. With `docs: always`, include a documentation update for every change.
- Targeted checks exercise the changed behavior. Regression checks add relevant surrounding suites and prevention of recurrence. Full checks include the complete project test and build gates. Use project commands from trusted documentation or CI. Report skipped, failing and unavailable checks separately.
- Inspect the final diff for unexpected files, sensitive data, missing cases and unrelated churn. A self-review cannot satisfy independent approval.

## Commit and integrate

Follow the [Git workflow](git.md) for commit boundaries, message style, PR content and integration. For independent review, wait for an eligible reviewer other than the author to approve the current change.

## Account for automated publication

Use [versioning and delivery](releases.md) to identify each affected output, check the event and applicable permissions, select a version when needed and verify actual delivery. Include the release change kind for deliberate releases and apply the corresponding checks to any automatic release before triggering it.
