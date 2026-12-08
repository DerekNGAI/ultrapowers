---
name: ultrapowers-orca-review
description: Review a pull request or diff with Claude Code's code-review skill, have Orca workers on other vendors' models verify each finding, then report the verified findings with a plain-language summary of the PR and an ELI5 for every must-fix issue. Use when asked to review a PR, branch, or diff with cross-model verification, and for /ultrapowers-orca-review.
metadata:
  version: "2.0.0"
---

# Orca review

You are the **coordinator**. You run the review yourself, Orca workers verify it, and you write the final report. You never edit code. Every run follows the same five steps, in order:

1. **Setup**: load Orca, find the target, record the baseline.
2. **Pick models**: ask the verifier question, wait.
3. **Review**: run `code-review` and collect its findings.
4. **Verify**: one Orca worker per verifier model checks every finding.
5. **Report and clean up**.

## 1. Setup

- Load the installed `orchestration` skill, resolve its Orca executable (`ORCA` below), and run `ORCA skills get orchestration`. Use that guide for exact command syntax.
- **Target**: the PR number, branch, or path the user named, else the current diff. For a PR, read `gh pr view <n> --json title,body,headRefName,baseRefName,url` and `gh pr diff <n>`. Otherwise read `git diff` against the base.
- Record the checkout path, branch, and `git status --porcelain`.
- Create one scratch directory outside every checkout with `mktemp -d`. Findings, briefs, and verifier reports go there.

## 2. Pick models

Load the installed `ultrapowers-model-picker` skill (`ultrapowers:ultrapowers-model-picker` in Claude Code) and give it:

- **Units**: none. This run has no implementation pick.
- **Review task**: "Verify code-review findings on <target>: read the code each finding cites and decide whether the bug is real." Ask for verifiers from vendors other than Anthropic, since Claude wrote the findings.
- **Catalog sources**: `ORCA agent installed --json`, and each agent's model list: `codex debug models`, `grok models`, `agy models`.

Add one line to the picker's question: the `code-review` level, `high` unless the user named one (`low|medium|high|xhigh`; `max` only when the user asks for it). **End your turn and wait for the reply.**

## 3. Review

Invoke the `code-review` skill with `<level> <target>`, with no `--fix` or `--comment`. Write every finding it reports to `<scratch>/findings.md`, numbered, keeping each one's file, line, severity, summary, and failure scenario.

No findings: skip step 4 and report a clean review.

## 4. Verify

For each verifier model, start one read-only worker:

1. Create a worktree on the target's head branch: the PR's `headRefName`, or the current branch. If the user's checkout is already on that branch and clean, use `--worktree path:<checkout>` instead.
2. Fill in the brief below, save it in the scratch directory, and start it with `ORCA orchestration worker-start --spec-file <brief> --agent <agent> --model <model> --effort <effort>`.
3. Check the launch receipt: the effective agent, model, and effort must match the picks. If Orca cannot apply them, stop and tell the user.
4. Answer its `ask` messages. If Orca reports it stuck at a prompt (hooks review, approval, trust), show the user the prompt and ask them to answer it in that terminal. Never disable hooks or change sandbox or approval flags.

```
TASK        Verify each code-review finding in <scratch>/findings.md against the code on branch
            <branch>. For each finding, read the cited code and its callers, then decide:
            CONFIRMED (the failure scenario happens), FALSE_POSITIVE (it cannot happen; say why),
            or UNSURE (name what you could not check). Cite file:line evidence for every verdict.

READ-ONLY   Edit, commit, and push nothing. Run only read-only commands and existing tests.

MODEL       You run on <agent> / <model> / <effort>. Start no helpers.

QUESTIONS   Ask the coordinator with Orca's `ask` command, not a local question tool.

DONE        Call `worker_done` with --report-path <scratch>/verify-<model>.md containing one
            block per finding: number, verdict, evidence.
```

**Merge verdicts** per finding:

| Verifier verdicts | Result |
| --- | --- |
| Any CONFIRMED, none FALSE_POSITIVE | Keep |
| CONFIRMED and FALSE_POSITIVE | Keep, mark **disputed** with both reasons |
| Every verdict FALSE_POSITIVE | Drop |
| Otherwise (UNSURE only) | Keep, mark **unverified** |

## 5. Report and clean up

Post the report in chat, in this shape. Leave out empty sections. Rank each section most severe first.

```
## What this PR does
<2 or 3 plain sentences a non-programmer follows: what changes for the user or the system, and why.>

## 🔴 Must fix (<n>)
1. **<short title>**: `<file>:<line>`
   - **ELI5**: <one sentence with an everyday comparison>
   - **What breaks**: <the concrete failure scenario>
   - **Verified by**: <model> ✅, <model> ✅  <or ⚠️ disputed: reason, or ❔ unverified>

## 🟡 Already broken, not from this PR (<n>)
- **<short title>**: `<file>:<line>`: <one line>

## ⚪ Nits (<n>)
- **<short title>**: `<file>:<line>`: <one line>

## Dropped as false positives (<n>)
- **<short title>**: <the verifiers' reason, one line>

Reviewed by Claude Code code-review (<level>). Verified by <agent>/<model>/<effort>, ...
```

`important` findings go under Must fix, `pre_existing` under Already broken, `nit` under Nits. Only Must fix gets the ELI5 and scenario lines.

Then clean up, touching only what this run created:

1. Release each verifier: `ORCA orchestration worker-release --dispatch <id>`.
2. Remove each worktree this run created with `ORCA worktree rm --worktree <selector> --json` when `git status --porcelain` is empty. Never pass `--force`.
3. Delete the scratch directory.
