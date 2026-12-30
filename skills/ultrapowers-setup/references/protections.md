# Protections

Use the first effective option below. Reuse the project's existing files and commands. Keep each kind in its own place. Consolidate checks for the same failure when one covers all cases.

| Protection | Where it belongs | How to prove it |
| --- | --- | --- |
| Code invariant | The production module that owns the behavior | Exercise every affected caller |
| Type constraint | The owning type or schema definition | Run the project's type checker or schema validation |
| Lint rule | The linter's rule module or configuration | Run the configured linter on a violating example |
| Regression test | The relevant test suite or test file | Show the runner discovers it and it fails on the old behavior |
| App check | The app's smoke or integration suite, invoked by `verify` | Exercise the running app and check the result |
| Written guidance | The nearest applicable `AGENTS.md`, only when automation is impractical | Label it as guidance and explain the manual check |

Keep test cases, types and lint rules in separate files. Use `verify` to run their native checks and `features.md` to map features to checks. Keep the history in the local `look-back.md`. Never copy rule implementations into those summaries.

## Verify placement

1. Inspect the actual diff and the files the tool loads. Check the test runner's collected tests, the type checker's included sources or the linter's active configuration as applicable.
2. Make `verify` fail when a required file is missing, when the runner skips the new check or when the same file holds different kinds of protection. Use the project's own discovery and configuration. Check the files defining the protections, since many tools scan overlapping sets of files.
3. Demonstrate the relevant failure with a controlled bad input and a pass on the corrected input. Fix misplaced or skipped checks before claiming success. In Review, show the failing command or flag missing evidence.

## Report changes

Compare the actual changes with the starting state, including local-only files. Include this table in the user report and any pull request when protections changed. Use repository-relative paths in shared reports and keep private findings local.

| Change | What it prevents | Kind and file | Evidence |
| --- | --- | --- | --- |
| Added, updated, replaced or removed | Concrete failure | Kind and `path:line` | Command and result, or manual guidance |

Identify what a replacement supersedes. Keep proposals under **Suggested**, separate from installed protections. If Setup or a refresh added nothing, say so. Do not claim that a proposed, skipped or unverified rule is enforced.
