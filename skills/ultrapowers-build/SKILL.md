---
name: ultrapowers-build
description: Load this before the first edit of any request that changes code, however small - implement, build, fix, refactor, rename, change - with or without an approved plan page, and for /ultrapowers-build. Builds the change and proves it works in the running app before it is pushed.
metadata:
  version: "3.3.0"
---

# Build

Work is done when `verify` passed on that exact commit. `verify` is one command per repository that runs its tests and its real app. A guard blocks the push until then.

Follow [request routing](references/routing.md) first. Workers follow their brief. For Build, use [Run cleanup](references/cleanup.md) from the first temporary resource through completion, pause, failure or cancellation.

Files written like `tdd/SKILL.md` are in your agent's skills folder: `~/.claude/skills`, `~/.codex/skills`, `~/.grok/skills` or `~/.gemini/config/skills`. Your skill tool hides some of them, so read the file. If one is missing, say so in one line and carry on.

## Check setup

**Before the first edit or worker dispatch in each target repository**, run [prove](scripts/prove) with `--check-setup`. Exit 0 means continue immediately. On exit 3, complete [ultrapowers-setup](../ultrapowers-setup/SKILL.md), repeat the check and resume this task. Resolve any other error first. Setup is mandatory for every size. Refresh happens only when the user invokes Setup.

## 4. Cut it into small pieces (big only)

- Each piece works on its own from screen to database and fits one pull request. Past about 400 changed lines, cut it again.
- Leave out every piece that waits for an open decision, and say which ones.
- Build in the page's order, each piece on top of the last. After the first-piece gate, or with advance authorization, pieces may run in parallel only when they share no files.
- Give each piece a fresh Orca worker. [Workers](references/workers.md) has the brief, the start, and the clean-up.

## 5. Build one piece and run it

For big or risky work and explicitly delegated small changes, the coordinator uses [Workers](references/workers.md) for one fresh builder per piece. Give it the steps below within the requested scope. Review and Test are separate stages launched by the original coordinator. Keep other small changes inline.

1. Write three lines before any code:
   - **Must work**: what someone can do afterwards.
   - **Proof**: the check or picture that shows it.
   - **Must fail**: what has to be refused or stay unchanged.
2. Write the test for them and watch it fail, following `tdd/SKILL.md`. A bug fix needs a test that fails on the old code. When only the look changes, before and after pictures do that job.
3. Write the smallest change that passes. If it needs a new module or crosses several, follow `architect/SKILL.md` first.
4. Run the real app and use the change the way a person would. Save before and after to the proof folder.
5. Follow [Protections](../ultrapowers-setup/references/protections.md) for tests and rules. Make sure `verify` runs the check and update the feature's line in `features.md`.
6. When allowed, commit with `ultrapowers-commit-style`, then run `scripts/prove <proof folder>` from this skill's folder. Fix what fails, commit, run it again. If commits are excluded, run the checks directly and label the evidence as local.

Use a distinct proof folder per attempt under `plans/<name>/proof/<piece>/` beside the page or the run's proof directory without a page.

## 6. Test it with two checks (big, or risky)

Launch the [reviewer](../ultrapowers-review/SKILL.md#7-open-the-proof-first) and [independent tester](../ultrapowers-review/references/test.md) through Workers. Send confirmed failures to the builder for a failing test, fix and fresh verification. Respect the original commit limits.

## Gate: review the evidence and show the result

- For every piece, including small and local work, apply [Review](../ultrapowers-review/SKILL.md) step 7 to the current result. Reuse matching proof and completed checks. Require step 6 only for big or risky builds. Apply Review’s blocker threshold. Report missing checks and resolve blockers before calling the piece done.
- Commit, `prove` and push are three separate commands. The guard refuses them on one line, because it looks before the line runs.
- By default push your own branch and open a pull request. Respect local-only, commit-only and other limits throughout. Put the three lines, any check findings, and what could still go wrong in its description. Never merge it or turn on auto-merge.
- If the guard blocks you, do what its message says. Never look for a way around it. When it says a command is the user's to run, give them the command.

Report the verdict and supporting evidence now, with the tested commit, proof folder, PR if opened, [protection changes](../ultrapowers-setup/references/protections.md#report-changes), Setup findings, unchecked risks and cleanup results.

**Big:** Show before and after and how to try the first piece. Pause for feedback before building the rest unless the user already authorized continuation.
