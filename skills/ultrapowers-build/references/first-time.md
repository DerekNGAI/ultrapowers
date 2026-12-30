# First time in a repository

Goal: `verify`, one command that fails when the app is broken and passes when it works, and up to five rules that stop old mistakes from being written again. Do only what is missing.

## 1. Where `verify` lives

Compare the owner in `git remote get-url origin` with `gh api user --jq .login`.

| Repository | Folder | Commit it? |
| --- | --- | --- |
| The user's own | `.ultrapowers/` | Yes, as its own commit |
| Anyone else's, such as work | `<git common dir>/ultrapowers/` | No. It must never show up in a pull request |

## 2. Look back

Read fixes and reverts in Git history and the review comments on past pull requests (`gh api repos/{owner}/{repo}/pulls/comments --paginate`). Find mistakes that came back. If a source is unavailable, say which history you could check.

Write up to five rules to `<git common dir>/ultrapowers/look-back.md`, worst first. For each: the mistake, links to every time it happened, and the strongest thing that stops it, in the order of [step 9](../../ultrapowers-review/SKILL.md#9-turn-every-late-catch-into-a-check). If nothing came back, write that. `prove` refuses to run without this file. Add only the rules the user picks.

## 3. Write `verify`

Use sections 1 and 2 of `create-verification-skill/SKILL.md` to find out how the app starts and how to drive it. Write one executable script instead of a skill. It has to:

- Run the checks the repository already has: build, lint, types, tests. Take them from its CI.
- Start the real app from empty data, then use its three to five main features the way a person would, and check the result each time.
- Save pictures and output to `$PROOF_DIR`, which `prove` sets.
- Print one line per check, and exit non-zero if any of them failed.
- Work in any worktree, and twice at the same time: free port, own temporary data folder.
- Stop everything it started, also when it fails. Leave `git status` empty.
- Never touch a live service, live data or real credentials.
- Finish fast. Run independent parts at the same time.

Beside it, write `features.md`: one line per feature a user sees, how to reach it, and which check covers it, or **not covered**.

If something can't run on this machine, such as a missing database or phone simulator, keep the rest and write it down as **not covered**. Never replace it with a fake that always passes. Repeat it under "could not check" in every report.

## 4. Prove that it can fail

Put a mistake into the app on purpose, one per part: a wrong result, a page that doesn't load, a refused action that goes through. `verify` must fail each time and name the right check. Undo it, commit, and run `prove`. A check nobody has seen fail is not a check.

## 5. Show the user

Read `look-back.md` again before reporting. End the first report with this block in plain words, even for an existing `verify`. Describe only checks you ran or have evidence for.

```
## How this repository stops mistakes

**`verify`** is one command that <runs the tests, then starts the real app and does what a user does: signs in, buys something, ...>. Agents can't push here until it passes. You still can.

- **Evidence**: <mistakes you tried and which checks caught them, or what you ran if reusing an existing script>
- **It doesn't check**: <everything that is not covered>
- **It lives in** <folder>, <size, and what takes the space if it's more than a few MB>. <It's committed. | It's only on this machine, so no pull request shows it.>

**Mistakes that keep coming back.** Which of these rules should I add?

| | What went wrong, and where | What would stop it |
| --- | --- | --- |
| 1 | <mistake>: <link>, <link> | <one function everybody goes through, a lint rule, a type, a test or a note> |
```

If nothing came back, say that in one line instead of the table.
