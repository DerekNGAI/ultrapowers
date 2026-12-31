---
name: ultrapowers-plan
description: Turn an idea or ticket into one page the user approves before any code is written. Maps how it works today, puts a name on every decision, and shows mock-ups. Use when asked to plan, design, scope, or spec a feature or a risky change, and for /ultrapowers-plan.
metadata:
  version: "3.3.0"
---

# Plan

Follow [request routing](../ultrapowers-build/references/routing.md). For a planning request, deliver the requested scope and stop, even after approval. For planning within Build, return to Build after the required approval. Write no product code here.

Files written like `why/SKILL.md` are in your agent's skills folder: `~/.claude/skills`, `~/.codex/skills`, `~/.grok/skills` or `~/.gemini/config/skills`. Your skill tool hides some of them, so read the file. If one is missing, say so in one line and carry on.

## Planner brief

The original coordinator uses [Workers](../ultrapowers-build/references/workers.md) to start a fresh planner for a planning request or a big change. Include this brief with the resolved stage choices. For an explicitly manual plan, follow the steps directly.

```
TASK   <requested outcome, limits, settled decisions and stage choices>
READ   <repository, relevant evidence, existing page and path to this skill>
DO     Follow only steps 1–3 within scope. Inspect the checkout read-only.
       Write only requested planning files in <folder>. Start no workers.
ASK    Send decision rounds through Orca ask to the coordinator and wait for answers.
DONE   Use worker_done --report-path <report> with artifact paths, open decisions,
       blocked pieces and unchecked facts. Leave approval to the coordinator.
```

## 1. Map how it works today

Follow `blast-radius/SKILL.md` for the change the user describes. Use `why/SKILL.md` for anything that looks odd, because it may be on purpose.

- List every place that reads or writes the same data, each with its `file:line`: screens, jobs, reports, exports, emails, admin tools, other repositories.
- A fact the plan leans on has to be run or cited. Otherwise mark it **not checked**.
- For a full page, save the map as `map.md` beside the page. Builders read it instead of searching again.

## 2. Put a name on every decision

Load `grilling` and question the idea. Then walk through every way it can fail: bad input, two people at once, old records, stopping halfway, the wrong person, undo.

- Look facts up yourself. Ask only for decisions.
- Give each question a recommended answer, so "yes" is enough. At most 5 questions a round, and never one that is already settled.
- The coordinator answers from settled decisions. For outstanding user decisions, post a round in the original chat and **end your turn**. Relay the answers to the planner. Proceed to step 3 once all user decisions are settled.
- Every decision belongs to someone: the user, their manager, operations, compliance. Only that person's answer closes it. When it isn't the user, don't wait for it: mark it open, and write the question so they can forward it as it is.

## 3. Show it before building it

1. Show the result, not a description of it: a mock-up for a screen, a sample for a document, worked numbers for a calculation. Include the awkward cases: longest name, zero, blank, largest amount, an old record. Follow `poteto-mode/playbooks/prototype.md`.
2. Show the resolved Plan, Build, Review and Test choices on the page without a separate question.
3. Write [the page](references/page.md).

## Gate

The original coordinator checks the draft and scope. For a full page, post what the page says in a few lines, its path, and one question: "Reply `approve`, or tell me what to change." **End your turn.**

- On approval, the coordinator dates `Approved:` and records that exact dated page revision with the run helper in [Workers](../ultrapowers-build/references/workers.md). For plan-only work, give the optional next command `/ultrapowers-build <path to page.md>`.
- A piece whose decision is still open stays out. Build can proceed on the others when requested.
- Check the revision against the page shown before dating it and against the recorded approval before resuming. If the page changed, set `Approved:` back to `no`, say what changed, and ask again.
