# Development policy, schema 1

Keep `.development.yaml` at the root of the project using the skill. Start small.

```yaml
schema: 1
profile: exploratory
```

Pick a profile based on the cost of a mistake, the number of people coordinating work and the stability promised to consumers. Change it deliberately in a separate, reviewable edit.

| Profile | Integration | Tracking and review | Verification |
| --- | --- | --- | --- |
| exploratory | Direct commits allowed, larger checkpoints | Optional issue, plan and PR. Self-review | Targeted |
| emerging | Topic branch, logical commits | PR and self-review | Regression |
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
| `branch` | `direct-allowed`, `topic` |
| `commits` | `checkpoint`, `logical`, `atomic` |
| `messages` | `inherit`, `conventional`, `free` |
| `merge` | `inherit`, `squash`, `rebase`, `merge-commit`, `ff-only` |
| `versioning` | `inherit`, `none`, `semver`, `calver`, `sequential`, `git` |
| `docs` | `affected`, `always` |

`inherit` means consult existing project tooling and history. If no convention exists, leave the choice open until needed. Select a merge method only when integrating branches. A direct commit does not require a merge.

### Action limits

`autonomy` maps `commit`, `push`, `issue` (creating or editing), `open-pr`, `merge`, `release` (including tags and publication) and `deploy` to these values.

- `explicit` (default) requires a direct request or existing explicit authorization for that action.
- `allowed` permits the action within delegated work, subject to actual authorization, host rules and other applicable instructions.
- `never` leaves that action to a maintainer.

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

An architectural change that also breaks an API requires a plan, independent approval, full tests and migration instructions. A routine fix keeps the emerging defaults. Unknown settings, duplicate keys and unsupported schema versions are errors. Omit `--change` to inspect the base policy only.
