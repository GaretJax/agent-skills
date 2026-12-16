# Engineering principles

Apply these across profiles. Use project policy to decide how much process each change needs.

1. **Define success in observable terms.** For a fix, describe the failing case and expected behavior. For an experiment, say which result would change the next decision. A sentence can be enough.
2. **Give each change one purpose.** Include the implementation, tests and documentation needed to achieve it. Separate unrelated cleanup. A prototype may replace an entire subsystem in one checkpoint if it answers one question.
3. **Make the cost of reversal visible.** Identify affected callers, persisted state and deployed components. When a revert would leave data or consumers behind, describe recovery before integration.
4. **Verify the claim being made.** Prefer a small end-to-end scenario that exercises the changed behavior and checks an independently known result. Distinguish a test in simulation from evidence on a deployed system. State what remains unverified and why it matters.
5. **Preserve the reasoning people will need later.** Put non-obvious constraints, rejected alternatives and migration instructions where the next maintainer will find them. Use a commit body for a local tradeoff and an issue or PR section for a lasting architectural choice. Create a separate decision record only when requested.
6. **Respect ownership.** Preserve work in progress and existing contracts. Keep implementation, publication, approval and deployment separate. An agent can prepare the next step without taking it.

## Example

A prototype tries a new cache. One checkpoint can include the implementation, benchmark and notes on when it helped. Once other clients depend on the cache format, replacing it also requires checking existing entries, documenting invalidation or migration, and verifying how a rollback behaves. The consequence for those clients determines the extra work.
