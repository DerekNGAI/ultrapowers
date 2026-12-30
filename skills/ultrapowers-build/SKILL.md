---
name: ultrapowers-build
description: Load this before the first edit of any request that changes code, however small - implement, build, fix, refactor, rename, change - with or without an approved plan page, and for /ultrapowers-build. Builds the change and proves it works in the running app before it is pushed.
metadata:
  version: "3.2.0"
---

# Build

Work is done when `verify` passed on that exact commit. `verify` is one command per repository that runs its tests and its real app. A guard blocks the push until then.

If you are an Orca worker with a brief, follow the brief, not this skill. If the user names another workflow, such as poteto-mode, use that one. While Setup prepares its own files, follow Setup directly to avoid recursion.

Files written like `tdd/SKILL.md` are in your agent's skills folder: `~/.claude/skills`, `~/.codex/skills`, `~/.grok/skills` or `~/.gemini/config/skills`. Your skill tool hides some of them, so read the file. If one is missing, say so in one line and carry on.

## Size it first

| Size | When | What to do |
| --- | --- | --- |
| **Small** | One sentence says what done looks like, nobody else has to decide anything, and it doesn't touch login, money or stored data | Build it yourself now: step 5, then the gate. If it changes a screen, show a mock-up first and wait |
| **Small but risky** | Still one sentence, but it touches login, money or stored data | `ultrapowers-plan` step 1 first. Once the list is approved, steps 5 and 6, then the gate |
| **Big** | It needs several pieces, or someone else has to decide something | Needs a page with a date after `Approved:`. No page: run `ultrapowers-plan`. Then steps 4 to 6 and the gate |

Say the size and why in one line. The user's word overrides it.

**Before the first edit or worker dispatch in each target repository**, run [prove](scripts/prove) with `--check-setup`. Exit 0 means continue immediately. On exit 3, complete [ultrapowers-setup](../ultrapowers-setup/SKILL.md), repeat the check and resume this task. Resolve any other error first. Setup is mandatory for every size. Refresh happens only when the user invokes Setup.

## 4. Cut it into small pieces (big only)

- Each piece works on its own from screen to database and fits one pull request. Past about 400 changed lines, cut it again.
- Leave out every piece that waits for an open decision, and say which ones.
- Build in the page's order, each piece on top of the last. Two pieces may run at the same time only when they share no files.
- Give each piece a fresh Orca worker. [Workers](references/workers.md) has the brief, the start, and the clean-up.

## 5. Build one piece and run it

1. Write three lines before any code:
   - **Must work**: what someone can do afterwards.
   - **Proof**: the check or picture that shows it.
   - **Must fail**: what has to be refused or stay unchanged.
2. Write the test for them and watch it fail, following `tdd/SKILL.md`. A bug fix needs a test that fails on the old code. When only the look changes, before and after pictures do that job.
3. Write the smallest change that passes. If it needs a new module or crosses several, follow `architect/SKILL.md` first.
4. Run the real app and use the change the way a person would. Save before and after to the proof folder.
5. Follow [Protections](../ultrapowers-setup/references/protections.md) for tests and rules. Make sure `verify` runs the check and update the feature's line in `features.md`.
6. Commit with `ultrapowers-commit-style`, then run `scripts/prove <proof folder>` from this skill's folder. Fix what fails, commit, run it again.

The proof folder is `plans/<name>/proof/<piece>/` beside the page. Without a page, leave it out and `prove` picks one.

## 6. Test it with two checks (big, or risky)

Follow [test it](../ultrapowers-review/references/test.md). Every real failure becomes a failing test first, then a fix, then a commit and a new `prove`.

## Gate: push and show

- Commit, `prove` and push are three separate commands. The guard refuses them on one line, because it looks before the line runs.
- Push your own branch and open a pull request. Put the three lines, what the two checks found, and what could still go wrong in its description. Never merge it or turn on auto-merge. A narrower request, such as "commit only", wins.
- If the guard blocks you, do what its message says. Never look for a way around it. When it says a command is the user's to run, give them the command.
- **Big: stop after the first piece.** Post "Piece 1 works: ..." with before and after and how to try it, then end your turn. Build the rest after "looks right, continue".

Report what works now, the proof folder, the pull request, [protection changes](../ultrapowers-setup/references/protections.md#report-changes), anything you could not check and the next command `/ultrapowers-review <page or pull request>`. Include Setup's findings if it ran.
