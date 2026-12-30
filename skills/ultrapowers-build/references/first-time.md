# First time in a repository

Goal: one command, `verify`, that fails when the app is broken and passes when it works.

## 1. Where it lives

Compare the owner in `git remote get-url origin` with `gh api user --jq .login`.

| Repository | Folder | Commit it? |
| --- | --- | --- |
| The user's own | `.ultrapowers/` | Yes, as its own commit |
| Anyone else's, such as work | `<git common dir>/ultrapowers/` | No. It must never show up in a pull request |

## 2. Write `verify`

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

## 3. Prove that it can fail

Put a mistake into the app on purpose, one per part: a wrong result, a page that doesn't load, a refused action that goes through. `verify` must fail each time and name the right check. Undo it, commit, and run `prove`. A check nobody has seen fail is not a check, so your report names each mistake and the check that caught it.

## 4. Look back

Read the `fix:` and revert commits, and the review comments on past pull requests (`gh api repos/{owner}/{repo}/pulls/comments --paginate`). Find mistakes that came back.

Suggest up to five rules, worst first. For each: the mistake, links to where it happened, and the strongest thing that stops it, in the order of [step 9](../../ultrapowers-review/SKILL.md#9-turn-every-late-catch-into-a-check). Show them together with the first working change. Add only the ones the user picks.
