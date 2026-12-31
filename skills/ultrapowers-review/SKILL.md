---
name: ultrapowers-review
description: Review finished work by its proof first and its code second, then turn every late catch into a check that stops it next time. Use when asked to review a plan page, PR, branch, or diff, to check whether a review comment is valid, and for /ultrapowers-review.
metadata:
  version: "3.2.0"
---

# Review

You show the user what was proven, what wasn't, and the few files worth their own eyes. A claim counts when a run backs it.

| You were given | Do |
| --- | --- |
| A `page.md` | Steps 7 to 9 for every pushed piece |
| A pull request, branch, or nothing (the current diff) | Start at step 7 regardless of size |
| A review comment someone wrote | [Is this comment valid?](#is-this-comment-valid) |

Review locally. Never edit reviewed code. Posting, merging and fixing each need a separate request. Route fixes through `ultrapowers-build` with its size and risk checks.

For every review, including a single comment, follow [Run cleanup](../ultrapowers-build/references/cleanup.md) from the first temporary resource. Finish tester follow-ups and save commands, reports and reproductions in the run's proof folder outside the checkouts. Clean up and report removals and retained paths with reasons even on failure or a blocked merge. Never wait for a fix, push or merge.

## 7. Open the proof first

For Build's integrated review, inspect its current evidence and report the verdict. Use the checks required for that size. For a local diff include uncommitted changes in the review and label the limits of any commit-based proof.

**Before verification**, pin the base and head commit IDs. Take must work, proof and must fail from the page or PR description. Look up `git rev-parse <head>^{tree}` under `<git common dir>/ultrapowers/passed/` for the verification date and proof path. Inspect the evidence and record what's missing for this version, including the comparison and both checks.

**Standalone review with missing verification**. Run the Build skill's `scripts/prove <proof folder>` in a clean worktree on the pinned head. On exit 3, follow [Setup](../ultrapowers-setup/SKILL.md) for missing parts off the reviewed branch, retry on the exact head and include Setup's results.

For standalone review, fill gaps recorded at entry even after a fresh verification pass. Run any missing comparison on base and head in separate worktrees and save both outcomes. Follow [Test it](references/test.md) for the code review and independent app test. Reuse completed checks for this version. Report unavailable checks and reasons. If the app can't run, say so at the top.

Label results with both IDs. Recheck the PR before the verdict. If it moved, keep the old results under the tested IDs and repeat step 7 for the new pair before calling the verdict current.

Check each new or changed protection against the diff and [its required location and evidence](../ultrapowers-setup/references/protections.md). Report [protection changes](../ultrapowers-setup/references/protections.md#report-changes) with this proof per piece, then the findings:

```
## <Piece>: <what it does, in one plain sentence>
| | |
| --- | --- |
| **Must work** | <claim> ✅ <picture or test that shows it> |
| **Must fail** | <claim> ✅ <...> |
| **Two checks** | <who read the code and who used the app, how much they tried, what failed> |
| **Still a risk** | <what nobody could check, and what would happen if it's wrong> |
| **Read this code** | <file:lines, and why> |

### 🔴 Must fix (<n>)
1. **<title>**: `<file>:<line>`
   - **ELI5**: <one sentence with an everyday comparison>
   - **What goes wrong**: <who does what, and what happens>
   - **Run it**: `<command>` prints `<...>`, should print `<...>`

### 🟡 Already broken before this (<n>)
### ⚪ Small things (<n>)
### ❔ Not proven (<n>): <suspected, but no run shows it. Doesn't block.>
```

Leave out empty sections. **Read this code** names only code that handles login, money or stored data, and any change to `verify` itself or that weakens a test.

## Gate

Only **Must fix** findings block merge. A run must show that this change breaks an agreed requirement or causes a regression with material impact. Compare with the base when the cause is unclear. Report pre-existing issues, small things and unproven concerns once for information.

Finish Review with the findings. Merge stays blocked until each **Must fix** is fixed and verified or the user explicitly accepts it. Record accepted risks on the page or, with permission, in the pull request's description. Required checks still have to pass before merge.

## 8. Merge one piece at a time

Give the order, and one command per piece.

- **Login, money or stored data**: the user reads that code and merges it.
- **Anything else** can merge once its checks pass. Merge it when the user says so.
- After each merge, bring the next piece up to date and run `prove` on it again.

## 9. Turn every late catch into a check

A late catch is a mistake found after Build called the work done. When fixing one through `ultrapowers-build`:

1. Say in one line why nothing caught it earlier.
2. Use the strongest applicable [protection](../ultrapowers-setup/references/protections.md) in its native file.
3. Show the failing case on the old code and a pass on the fix. Report what changed, where it lives and the evidence. Label manual guidance explicitly.
4. Search for older copies of the same mistake and fix those too, in their own commit.

## Is this comment valid?

1. Turn the comment into something you can run, on the exact commit it is about.
2. Answer **Valid** or **Not valid** first, then the command and what it printed. If you can't run it, say **Not proven** and what is missing.
3. If it's valid: why we missed it, the fix, and the new check from step 9. Ask once before building them.
4. Write a short reply the user can send. Don't send it yourself.
