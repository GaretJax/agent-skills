# Development policy, schema 1

Keep `.development.yaml` at the root of the project using the skill. Start small.

```yaml
schema: 1
profile: exploratory
```

Pick a profile based on the cost of a mistake, the number of people coordinating work and the stability promised to consumers. Change it deliberately in a separate, reviewable edit.

| Profile | Integration | Tracking and review | Verification |
| --- | --- | --- | --- |
| exploratory | Direct commits allowed, larger checkpoints | Local backlog, optional issue and PR. Self-review | Targeted |
| emerging | Topic branch, logical commits | Local backlog, PR and self-review | Regression |
| established | Topic branch, atomic commits | Issue, plan, PR and independent approval | Regression |
| maintenance | As established, preserve compatibility | As established | Full suite |

## Resolution

1. Read [defaults and the selected profile](profiles.yaml). Apply explicit top-level project settings over them. Merge `autonomy` by action.
2. For every applicable change kind, take the strictest value in each row below across the resulting project policy and matching rules. Read options left to right in increasing order. A rule can raise a requirement. A weaker rule has no effect.
3. Independent review implies a required PR. A required PR implies a topic branch. Host protections and binding contributor requirements still apply.
4. Apply action limits separately. A requirement to open a PR can therefore result in a prepared PR description and a pending action.

| Setting accepted under `changes.<kind>` or at project level | Ordered options |
| --- | --- |
| `issue`, `plan`, `pr` | `optional`, `required` |
| `review` | `self`, `independent` |
| `tests` | `targeted`, `regression`, `full` |
| `compatibility` | `flexible`, `document`, `migration`, `preserve` |

| Project-only setting | Options |
| --- | --- |
| `tracking` | `inherit`, `local`, `github` |
| `branch` | `direct-allowed`, `topic` |
| `commits` | `checkpoint`, `logical`, `atomic` |
| `messages` | `inherit`, `conventional`, `free` |
| `merge` | `inherit`, `squash`, `rebase`, `merge-commit`, `ff-only` |
| `versioning` | `inherit`, `none`, `semver`, `calver`, `sequential`, `git` |
| `docs` | `affected`, `always` |

### Verification

`tests` sets the minimum scope before integration. Prefer a small, deterministic end-to-end test of the user journey during iteration, regardless of profile. Apply the strictest scope across matching changes. Use `--high-risk` to require `full` verification before integration in any profile. A multi-step task alone requires planning without raising test scope. See [testing and verification](verification.md).

### Tracking and plans

`tracking` selects where to record follow-up work. With `inherit`, respect the project's tracker and consult `fallbacks.tracking` only when there is no convention. Exploratory and emerging profiles default to local `todo.md`. Established and maintenance profiles default to GitHub issues. An `issue: required` rule independently requires a real issue for the current change.

Use `--multi-step` or `--high-risk` when applicable. Either raises `plan` to `required` in any profile. A required plan stays local, even when the project requires a public issue. The resolver reports `plan_storage: local` and never writes a plan. Keep `todo.md` local too. Put specifications and decisions in an issue or PR unless the maintainer explicitly requests separate documents. See [work tracking and planning](planning.md).

### Git defaults

Only `exploratory` permits `direct-allowed`. Other profiles reject that override, including for editorial changes. A required PR or independent review still forces a topic branch in an exploratory project.

For `inherit`, check contributor instructions, tooling and consistent recent project history. The resolver is offline. Its output includes `fallbacks` only for inherited settings with defaults. Apply these when the repository supplies no convention.

- `messages` falls back to `conventional` with optional scope. Select `free` to use plain descriptive subjects.
- `merge` falls back to `merge-commit` to preserve branch history and the integration boundary. A linear history by itself does not establish a squash or rebase convention.
- Resolve `versioning` from project evidence. For new versioned libraries without a convention, pass `--new-library` for SemVer starting at `0.1.0` and minor bumps for pre-1.0 breaking changes.

An explicit strategy takes precedence over a fallback. If the host prohibits the selected method, report the conflict. A direct commit does not require a merge. See the [Git workflow](git.md) for examples.

### Publication targets

An optional top-level `publications` mapping describes the effects of branch pushes, PR merges, tag pushes, published releases, manual runs and schedules. Each target selects its own triggers and can override the project's version scheme. Release targets can also choose the notes policy. Omission leaves the effects unknown. See [versioning and delivery](releases.md) for the event syntax and verification procedure.

### Action limits

`autonomy` maps `commit`, `push`, `issue` (creating or editing), `open-pr`, `merge`, `release` (including tags and publication) and `deploy` to these values.

- `explicit` (default) requires a direct request or existing explicit authorization for that action.
- `allowed` permits the action within delegated work, subject to actual authorization, host rules and other applicable instructions.
- `never` leaves that action to a maintainer.

Warn before the first push or merge with publication effects in every session. The user can explicitly authorize matching actions and effects for the rest of the session. Recheck scope and use [the session rules](releases.md#check-authorization-before-triggering-automation) before acting. The resolver never stores permissions.

Permission for one action does not imply permission for another. A release request never implies deployment unless explicitly included. No value authorizes rewriting shared history or bypassing required review.

### Example

```yaml
schema: 1
profile: emerging
merge: squash
versioning: semver
changes:
  architectural:
    review: independent
    plan: required
  breaking:
    tests: full
    compatibility: migration
```

An architectural change that also breaks an API requires a plan, independent approval, full tests and migration instructions. A routine fix keeps the emerging defaults. Unknown settings, duplicate keys and unsupported schema versions are errors. Omit change and risk flags to inspect the base policy only.
