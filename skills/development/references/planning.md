# Work tracking and planning

Keep the backlog, implementation plan and public record distinct. An issue can describe the outcome, constraints and decisions without exposing private working notes.

## Choose the tracking record

Look for a matching issue, PR or local entry first. Match by outcome and acceptance criteria. Follow existing project conventions subject to the local-only rules below. When no convention exists, use the profile defaults.

| Profile | Follow-up work | Plan |
| --- | --- | --- |
| Exploratory or emerging | Local `todo.md` | Multi-step or high-risk changes |
| Established or maintenance | GitHub issue | Every change under the default policy |

- For local work, group entries by area. Use one checkable outcome per item. Keep deferred ideas under **Parked** with the condition for revisiting them. Never infer that a related request activates a parked item.
- For GitHub, search for an existing issue before creating one. Include the problem, scope, acceptance criteria and dependencies. When moving work from a local entry, replace it with a link once the issue exists. Keep progress in one place.
- A required issue takes priority for the current change, even when follow-ups normally stay local. If a real reference is required and creation is unauthorized, prepare the issue text, identify the missing reference and continue independent analysis. A draft cannot satisfy that requirement.
- With no profile or project convention, keep new notes local. Issue creation, edits and closure remain subject to authorization.

## Keep working files private

Never commit `todo.md` or implementation plans. Keep them out of PR attachments, issue bodies, published examples, build inputs and release archives.

1. Prefer an existing untracked local `todo.md` when it is safe to use. Check whether Git tracks the path before writing. For a new root file, ensure `/todo.md` is covered by a local exclusion first. Use `git rev-parse --git-path info/exclude` to locate the local exclude file. Preserve existing entries and verify with `git check-ignore -v -- todo.md`.
2. If the repository already tracks `todo.md`, read it for context and leave it intact. Ignoring a tracked file cannot protect edits. Store private follow-ups in a separate local `todo.md` outside the worktree, for example under the directory returned by `git rev-parse --git-path development`. Use this fallback too if a build copies the whole worktree or local exclusions are unavailable. Never untrack an existing file as a side effect.
3. Keep a short implementation plan in the working session. For continuity across sessions, save it privately outside the worktree with a task-specific name. If persistent local storage is unavailable, say so in the handoff.
4. Stage intended content selectively. Check the complete staged diff and outgoing commits for working notes. If another contributor already staged private material, preserve their work and isolate the change before committing. Never force-add an ignored file.

## Decide when to plan

Write a local plan before implementation whenever the project requires one, the work spans dependent steps, or a mistake would be costly to reverse. A data migration can be high risk even when it is a single edit. A mechanical rename across many files can still be one step.

State the desired result, dependencies, implementation sequence, verification and recovery where relevant. Revise the plan when scope changes. Routine single-step work can proceed with a clear acceptance check when policy permits.

## Put lasting details in the issue or PR

| Section | Include when useful |
| --- | --- |
| Specification | User-visible behavior, inputs and outputs, invariants, edge cases, errors and examples that establish acceptance |
| Architecture decision | Context, options considered, choice, rationale, consequences and whether the choice is proposed or accepted |

Keep each section in the relevant issue or PR and link to it from the other. Create a standalone specification or architecture decision record only on explicit request. Without an issue or PR, include the relevant details in the handoff. Do not create an extra tracking artifact solely to hold them. Continue updating ordinary user and API documentation when behavior changes.

## Close the loop

Compare verified behavior to each acceptance criterion. Check off local items when complete and leave unfulfilled criteria open. For issues, follow the project's closure rule and link the merged or released change when applicable. Distinguish implementation, merge and publication. If the external update is outside scope, report the proposed status locally.
