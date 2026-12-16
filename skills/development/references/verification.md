# Testing and verification

Start with the shortest end-to-end (E2E) scenario that could prove the change wrong. Exercise the public entry point and inspect the result a consumer actually uses. Keep real components in the path whenever practical.

## Choose evidence before writing tests

1. State the outcome and the most consequential way it could fail. For a fix, reproduce the failure on the previous revision when practical. Rule out missing dependencies and broken fixtures as causes of the failure.
2. Search for an existing scenario that already crosses the relevant boundary. Run or extend it first. If it already detects the failure, reuse it. Keep a durable regression case when the defect could recur.
3. Choose a small example with an independently known answer. Derive it from a requirement, a hand calculation, a trusted fixture or an invariant. Avoid computing expected results with the implementation under test.
4. Exercise the changed behavior and assert the observable outcome. For failure paths, also check what must remain unchanged. Run the same scenario after the fix and inspect the result.

| Product | Representative end-to-end check |
| --- | --- |
| CLI | Run the real executable in a temporary project. Parse its output and inspect written files, diagnostics and exit status. |
| Library | Use a consumer's public imports and a tiny known input. For packaging changes, install the built distribution into a clean environment and run outside the checkout. |
| Service | Send a request through the public API, then read the persisted result through another request. Include an invalid request that must leave state intact. |
| Web application | Complete a user task through the UI and confirm the result after reload. Use stable accessible selectors. |
| Distributed system | Send a known input through the actual services and transport in an isolated environment. Verify the consumer's result, including behavior after a restart or disconnect when relevant. |

## Spend test time where it changes the evidence

- Use tiny representative inputs, deterministic seeds, isolated temporary state and bounded waits for observable conditions. Replace fixed sleeps with readiness checks. Capture the failing input, seed, logs and output needed to reproduce a failure.
- Keep setup outside the path under test when possible. Reuse expensive immutable fixtures and isolate mutable state. Measure slow scenarios before splitting them. Keep the fastest discriminating cases in the edit loop.
- Use real adapters, serialization and storage when those are part of the claim. Isolate paid, destructive or unavailable external systems at their boundary. State which part was simulated. A simulator run establishes behavior in that simulator.
- Use a focused integration test for a protocol or persistence boundary when reproducing the failure through the whole system is impractical. Verify the contract on both sides.
- Add a unit or property test for a specific remaining risk, such as numerical edge cases, invalid state transitions or rare faults that are expensive to induce. A table of boundary values can complement one realistic journey. Avoid generating a test per function, asserting private call sequences or repeating the same assertions at every layer.
- A passing retry is evidence of instability. Preserve the original failure and diagnose it. Never weaken an assertion or regenerate expected output merely to make the suite green.

## Scale the final check to the consequences

Run the relevant end-to-end scenario as you iterate. The resolved `tests` value specifies the minimum breadth before integration, including a direct update of the default branch. Check the final revision. Reuse trustworthy CI evidence for the same revision, artifact, environment and scope.

| Scope | Default profiles | Evidence before integration |
| --- | --- | --- |
| `targeted` | Exploratory | Exercise the changed outcome and the most relevant failure case. A disposable experiment can use a reproducible command and observed result. For editorial changes check the rendered output and links. |
| `regression` | Emerging, established | Add affected neighboring journeys, public contracts and relevant integration checks. Preserve a repeatable case for a reproducible defect. |
| `full` | Maintenance | Include the project's complete test suite, build and required CI checks. For packaging changes exercise the built artifact as a consumer. |

Treat criticality separately from maturity. Use `--high-risk` for changes where a wrong result, outage or lost state would be costly to reverse. This raises the final scope to `full` even in a prototype. Include a relevant failure and recovery scenario. For example, interrupt a migration on disposable data, resume it and check record counts and values. A full suite without that scenario can leave the most important claim untested.

Check effects before invoking CI or external systems. Use an isolated environment for integration checks. Never publish or deploy solely to exercise a test. If a required check is unavailable, run independent checks, report the missing evidence and leave the affected integration pending.

## Evaluate coverage and report results

Map each important outcome to the scenario that demonstrates it. Include failure handling, recovery and known regressions where relevant. Look for blind spots such as two exporters agreeing on the same incorrect number. Prioritize gaps where a failure would matter most.

Check `README.md`, the applicable `AGENTS.md` files and any project specification they reference. **Coverage targets are optional unless the project specification explicitly requires one.** No profile or risk level introduces a percentage requirement. A coverage badge, historical result or aspirational goal alone creates no gate.

When a target is mandatory, use the specified metric, scope and threshold. For example, a minimum for changed lines applies only to changed lines. Report the requirement, its source and the measured result. If CI enforces a different rule, report the discrepancy and respect required checks. Never invent a threshold or add tests solely to raise a number.

Report what you exercised, the observed result and any remaining gap. Include the command or CI run when useful. Distinguish passed, failed, skipped and unavailable checks. For a bug fix, include the before and after behavior. When runtime matters, measure elapsed time using the same setup and identify the slowest stage.
