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

When an issue is required, find or prepare one describing the problem, scope and acceptance criteria. Obtain the required tracking reference before implementation. If creating it is outside scope, provide the draft and continue analysis. A required plan should state the approach, tradeoffs and verification steps. Use the existing issue or PR when possible.

Use a topic branch when required. Keep unrelated edits out of the change. If the project permits direct commits, first check the target branch and protection rules. Keep experiments isolated from released behavior.

## Implement and verify

- Prefer the smallest coherent change that meets the acceptance criteria. Preserve existing interfaces unless a deliberate break is within scope.
- With flexible compatibility, identify any break. With document, record it in user-facing documentation. With migration, include concrete before and after usage and transition steps. With preserve, retain the old contract or flag a conflict before changing it.
- Update affected examples, public documentation and configuration guidance. With `docs: always`, include a documentation update for every change.
- Targeted checks exercise the changed behavior. Regression checks add relevant surrounding suites and prevention of recurrence. Full checks include the complete project test and build gates. Use project commands from trusted documentation or CI. Report skipped, failing and unavailable checks separately.
- Inspect the final diff for unexpected files, sensitive data, missing cases and unrelated churn. A self-review cannot satisfy independent approval.

## Commit and integrate

A checkpoint may capture a broad but coherent experiment. Logical commits group related work by purpose. Atomic commits isolate one independently testable, reversible change. Stage only the intended content. Use the repository's message style, or `type(scope): summary` for conventional messages, with an explicit breaking-change marker when appropriate.

A PR should explain the outcome, link any tracking issue, summarize verification and call out risks or migration steps. For independent review, wait for an eligible reviewer other than the author to approve the current change. Check CI and outstanding review requests before merging.

Use the selected integration method. Squash combines the work into one commit. Rebase replays commits onto the base. A merge commit preserves branch history. Fast-forward only requires an ancestor relationship. If the host cannot perform the chosen method, report the conflict and leave the branch intact.

## Release only when requested

Find the current release, authoritative version source and existing release tooling. Check tags, changelog and artifact contents. Under SemVer, distinguish compatible fixes, compatible additions and incompatible changes. Inspect local rules for prereleases and 0.x. Under CalVer, follow the project's date format, time zone and same-period counter. For sequential versions, use the project's next available number. For Git-derived versions, use the configured derivation. For `none`, skip version updates.

Report the proposed version if the rule is ambiguous. Treat tagging, publishing and deploying as separate actions. Verify each completed action against the intended revision.
