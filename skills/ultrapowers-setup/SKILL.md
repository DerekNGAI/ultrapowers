---
name: ultrapowers-setup
description: Set up repository verification before the first Build. Use /ultrapowers-setup again to reassess coverage, recurring mistakes and existing protections. Detect which operation is needed automatically.
metadata:
  version: "3.2.0"
---

# Setup

Follow [Run cleanup](../ultrapowers-build/references/cleanup.md). Reuse the calling Build or Review run, or start one for standalone Setup or Refresh. Clean up finished Setup work on success, failure, pause or abort. On pause, keep what you need to resume. Retry pending cleanup in the same run and report what you removed or kept and why.

Run [prove](../ultrapowers-build/scripts/prove) with `--check-setup` in the target checkout. This reads the same files as a real proof and never runs the app or grants a pass.

| Result | Action |
| --- | --- |
| Exit 3 | **Set up** only the missing or broken parts. Reuse an existing verifier. |
| Exit 0, user invoked Setup | **Refresh**. Read the previous findings and coverage first, then compare them with the repository today. |
| Exit 0, called by Build or Review | Return immediately. |

For any other error, report the cause. An explicit run takes no arguments. Setup owns its own files. Finish here before handing any product change back to Build. In Review, keep the exact head intact. If setup would require editing the reviewed checkout, report the missing setup to Build and stop before editing.

## 1. Locate the files

Use `git rev-parse --path-format=absolute --git-common-dir` for the shared Git directory. Prefer the checkout's `.ultrapowers/verify`, then `<git common dir>/ultrapowers/verify`. Repair an existing file in place. Inspect broken links before changing anything.

For a new verifier, compare the owner in `git remote get-url origin` with `gh api user --jq .login`. In the user's own repository, commit `.ultrapowers/verify` and `.ultrapowers/features.md` together. For other or unknown owners, keep both under `<git common dir>/ultrapowers/`. Keep private history there in `look-back.md` in all cases. A new clone with a working verifier needs only its missing local history.

## 2. Look back

If `look-back.md` is missing or blank, or this is a refresh, read fixes and reverts in Git history and past review comments (`gh api repos/{owner}/{repo}/pulls/comments --paginate`). Say which sources were unavailable. On refresh, inspect new history and reconsider older patterns against today's code, even when there are no new commits. Otherwise reuse the existing findings.

Keep one current summary in `look-back.md`. Record the date, commit, sources and up to five recurring problems, worst first. Link the examples and recommend the strongest [protection](references/protections.md) for each. Record when nothing recurred. Preserve prior decisions and evidence, combine duplicates and replace the summary atomically. Keep existing unrelated notes. If history is unavailable, record that gap instead of claiming a clean history.

## 3. Check coverage

For a missing verifier, follow [Write and test verify](references/verify.md). For an existing one, inspect `features.md` and identify any uncovered behavior. On refresh, compare today's features, CI, tests, types, lint and written rules with the baseline. Check [file placement and discovery](references/protections.md#verify-placement). Report new gaps, redundant checks, stale instructions, runtime changes and opportunities to replace several rules with one stronger check.

Propose changes to existing protections before applying them. Apply only the user's choices through Build. Keep old coverage until the replacement catches the old failure and passes on the fix. Ask before removing anything. A refresh with no new findings ends with a short result. Avoid empty commits and repeated proposals the user already declined unless the evidence changed.

## 4. Prove and report

Run [prove](../ultrapowers-build/scripts/prove) on the clean commit. Fix setup errors and retry. Surface an existing app failure with its command and log. A working setup can expose a broken app. Never grant a pass by weakening checks.

Report **Setup** or **Refresh**, the verifier location, whether it is shared or local, its size, what ran, the proof and remaining gaps. On refresh start with what changed since the previous run. Include [protection changes](references/protections.md#report-changes) and list up to five suggestions separately with links to the mistakes and the proposed files. Ask which suggestions to apply only if there are any. Optional suggestions never hold up the original task.
