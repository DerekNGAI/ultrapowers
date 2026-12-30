---
name: ultrapowers-review
description: Review finished work by its proof first and its code second, then turn every late catch into a check that stops it next time. Use when asked to review a plan page, PR, branch, or diff, to check whether a review comment is valid, and for /ultrapowers-review.
metadata:
  version: "3.1.1"
---

# Review

You show the user what was proven, what wasn't, and the few files worth their own eyes. A claim counts when a run backs it.

| You were given | Do |
| --- | --- |
| A `page.md` | Steps 7 to 9 for every pushed piece |
| A pull request, branch, or nothing (the current diff) | Make the missing proof first, then steps 7 to 9 |
| A review comment someone wrote | [Is this comment valid?](#is-this-comment-valid) |

Never edit code, post comments or merge on your own. Fixes go through `ultrapowers-build`.

## 7. Open the proof first

**Is it for this commit?** The proof has to belong to the pull request's current head: `<git common dir>/ultrapowers/passed/` has a file named after that commit's tree (`git rev-parse <commit>^{tree}`), and it says when `verify` passed and where the proof is. If it isn't there, check that commit out in a clean worktree and run `scripts/prove` from the `ultrapowers-build` skill. `prove` finds `verify` by itself: it is `.ultrapowers/verify`, or `<git common dir>/ultrapowers/verify` where the repository isn't the user's.

If `prove` asks for `look-back.md`, follow [steps 2 and 5](../ultrapowers-build/references/first-time.md#2-look-back). Save the history in the shared Git directory, retry `prove` and include the suggestions in your review.

**No proof**, as with a colleague's pull request: work out the three lines (must work, proof, must fail) from its description. Run the app on the base and on the head, each in its own worktree, and save before and after. Then follow [test it](references/test.md). With no way to run the app, say so at the top, because everything below it is then only reading.

Post this per piece, then the findings:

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

Only **Must fix** findings block review. A run must show that this change breaks an agreed requirement or causes a regression with material impact. Compare with the base when the cause is unclear. Report pre-existing issues, small things and unproven concerns once for information.

Review is done when each **Must fix** is fixed and verified or the user explicitly accepts it. Record accepted risks on the page or in the pull request's description. Required checks still have to pass before merge.

## 8. Merge one piece at a time

Give the order, and one command per piece.

- **Login, money or stored data**: the user reads that code and merges it.
- **Anything else** can merge once its checks pass. Merge it when the user says so.
- After each merge, bring the next piece up to date and run `prove` on it again.

## 9. Turn every late catch into a check

A late catch is a mistake found after Build called the work done. When fixing one through `ultrapowers-build`:

1. Say in one line why nothing caught it earlier.
2. Stop it with the first of these that works:
   1. Change the code so the mistake can't be written, such as one function everybody has to go through.
   2. A lint rule or a type.
   3. A test, or a check in `verify`.
   4. A written note in the repository's `AGENTS.md`. Last, because notes get skipped.
3. Run the new check on the old code. It has to fail there and pass on the fix.
4. Search for older copies of the same mistake and fix those too, in their own commit.

## Is this comment valid?

1. Turn the comment into something you can run, on the exact commit it is about.
2. Answer **Valid** or **Not valid** first, then the command and what it printed. If you can't run it, say **Not proven** and what is missing.
3. If it's valid: why we missed it, the fix, and the new check from step 9. Ask once before building them.
4. Write a short reply the user can send. Don't send it yourself.
