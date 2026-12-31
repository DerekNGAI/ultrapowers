# Write and test verify

Use sections 1 and 2 of `create-verification-skill/SKILL.md` to find out how the app starts and how to drive it. Write one executable script instead of a skill. It has to:

- Run the checks the repository already has: build, lint, types, tests. Take them from its CI.
- Start the real app from empty data, then use its three to five main features the way a person would, and check the result each time.
- Save pictures and output to `$PROOF_DIR`, which `prove` sets.
- Print one line per check, and exit non-zero if any of them failed.
- Work in any worktree, and twice at the same time: free port, own temporary data folder.
- Stop processes it started even on failure. Leave the checkout as it found it.
- Never touch a live service, live data or real credentials.
- Finish fast. Run independent parts at the same time.

Beside it, write `features.md`: one line per feature a user sees, how to reach it, and which check covers it, or **not covered**.

If something can't run on this machine, such as a missing database or phone simulator, keep the rest and write it down as **not covered**. Never replace it with a fake that always passes. Repeat it under "could not check" in every report.

Keep checks in their [native files](protections.md). Follow [Run cleanup](../../ultrapowers-build/references/cleanup.md) in Setup's run. Record the disposable worktree, test data and each deliberate edit as you create them.

Introduce a mistake in each part, such as a wrong result, a page that fails to load or an action that should be refused. Give each `verify` attempt its own `PROOF_DIR` outside the worktree. Each mistake must fail the right check. Confirm the corrected version passes. Save proof even on failure and keep the worktree if any change is uncertain.

Commit only the intended setup files for a shared verifier, then return to Setup for the clean proof.
