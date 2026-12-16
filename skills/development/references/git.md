# Git workflow

Resolve the project's branch, commit, message, review and merge settings separately. Apply branch protections and action limits throughout.

## Choose a branch before editing

1. Inspect the current branch, upstream, worktree, staging area and intended base. Check for an existing issue or PR for this task. A maintenance fix may target a release branch.
2. Reuse an existing task branch when its scope and base match. Do not switch away from unrelated work or silently carry it into the change. If work overlaps, isolate the task in a clean worktree when practical.
3. Use a topic branch unless the project is explicitly exploratory, direct commits are permitted, and neither a PR nor independent approval is required. Confirm the target before committing directly. Keep speculative work on a topic branch if it would disrupt the shared base.
4. Follow the repository's naming rules. With no naming convention, use a short descriptive slug, for example `fix/42-empty-export` for issue 42 or `docs/install-example` without an issue. Never invent a tracking reference.

Revisit the decision when scope grows. If a direct change grows into a reviewed API change, move the work to a topic branch before committing. If it already has local commits, preserve them on a topic branch and avoid publishing the default branch. If changes are already published, report the divergence and agree on a follow-up. Never reset a shared branch to simulate an earlier review.

## Check what a push will trigger

Use [the publication preview](releases.md#map-the-effects) and read the workflows for the intended branch, event and tag pattern. Record the triggers that matter to this task. A push to the default branch can deploy a site. A version tag push or a release PR merge can publish a package. Use a merge preview for PR merges so branch-update effects are included too. Manual dispatch may build artifacts without publishing them.

Warn before the first publishing push or merge each session. Follow [the session rules](releases.md#check-authorization-before-triggering-automation) and reuse explicit approval for matching operations without another prompt. If publication is outside scope, leave the change local or on an authorized topic branch. When publishing a release, verify the exact reviewed revision. If the tag push starts the release, push only its intended tag. Check each triggered job separately before claiming success.

## Decide what belongs together

| Mode | Commit boundary | Example |
| --- | --- | --- |
| `checkpoint` | One recoverable milestone in an experiment. Larger diffs are fine. | Compare two export formats with a working prototype and sample output. |
| `logical` | One understandable purpose, including its tests and docs. | Add a CSV writer, then expose it through the CLI. |
| `atomic` | One independently verifiable and reversible change. Keep every retained commit usable. | Add a backwards-compatible writer with tests, migrate callers, then remove obsolete code when permitted. |

Keep a bug fix and its regression test together when separating them would leave a failing revision. Split a preparatory refactor if reviewers can verify behavior is unchanged. A single-file edit may contain unrelated changes. A multi-file change may be atomic.

Inspect staged and unstaged diffs separately. Stage only the intended paths or hunks. Exclude local `todo.md` files and implementation plans from every commit, including checkpoints. See [private working files](planning.md#keep-working-files-private). Check the complete proposed commit, including previously staged content. Leave other people's staged work intact. If isolation is unclear, prepare a patch or stop before committing. Respect hooks and signing requirements.

## Write the durable message

Honor an explicit style or the project's established convention. Otherwise use Conventional Commits with an optional scope. Use an imperative subject describing the effect. Add a body when the reason, evidence or compatibility impact would be hard to recover from the diff. Reference real issues and use closing keywords only if the change fully resolves them.

| Style | Example |
| --- | --- |
| Plain | `Keep CSV headers when an export has no rows` |
| Conventional | `fix(export): keep CSV headers when an export has no rows` |
| Breaking | `feat(api)!: return an iterator from export_rows` |

For `conventional`, select the type by user-visible intent. Prefer `fix` for a correction, `feat` for new behavior and `refactor` for a behavior-preserving change. Use a scope when it identifies a stable component. For an incompatible change, include a migration note such as `BREAKING CHANGE: Wrap export_rows() in list() when indexed access is required.` Follow any stricter repository rules.

## Prepare the PR

Explain the problem, outcome, verification and any compatibility or recovery concerns. Link relevant issues. Inspect both the cumulative diff against the intended base and the individual commits that would survive integration. Split unrelated work before deciding how to integrate it.

When the project uses Conventional Commits, give the PR a conventional title as well. On GitHub, prefer using the PR title as the default merge commit subject instead of the generated `Merge pull request #…` subject. Check the final subject when merging. If release automation creates PRs, give those PRs a conventional title too, for example `chore(release): v1.2.3` for a bookkeeping-only release PR.

## Integrate

Apply the configured method or established convention. Otherwise create a merge commit, even when a fast-forward is possible. Preserve the branch topology and the commits as reviewed. This choice says nothing about retaining the remote branch name. Do not silently squash checkpoints.

| Method | Check before integration |
| --- | --- |
| `squash` | The PR forms one coherent change. Prepare a final message covering the whole outcome and preserve important attribution and breaking-change notes. |
| `rebase` | Every retained commit belongs on the target branch. Check order, dependencies and behavior against the current base. |
| `merge-commit` | Both the branch history and its integration boundary should remain visible. Verify the combined result. |
| `ff-only` | The current target tip is an ancestor of the proposed head. If they have diverged, stop and explain why fast-forwarding is impossible. |

Confirm the target and reviewed head are still current, required checks succeeded and applicable approvals are valid. Use the project's merge queue when required. A rebase integration policy gives no permission to force-push a contributor's branch. If the chosen method is unavailable, leave the branch intact and report the constraint.

After integration, verify the result on the target. For squash and rebase, check the recorded integration result and resulting content because commit IDs can change. Report the resulting revision or PR link. Leave branch cleanup to the project's policy.
