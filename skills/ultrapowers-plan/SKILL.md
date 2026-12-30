---
name: ultrapowers-plan
description: Turn an idea or ticket into one page the user approves before any code is written. Maps how it works today, puts a name on every decision, and shows mock-ups. Use when asked to plan, design, scope, or spec a feature or a risky change, and for /ultrapowers-plan.
metadata:
  version: "3.0.0"
---

# Plan

You turn an idea into **one page the user can approve**. You write no product code. `ultrapowers-build` comes next, then `ultrapowers-review`.

Files written like `why/SKILL.md` are in your agent's skills folder: `~/.claude/skills`, `~/.codex/skills`, `~/.grok/skills` or `~/.gemini/config/skills`. Your skill tool hides some of them, so read the file. If one is missing, say so in one line and carry on.

## Size it first

| Size | When | What to do |
| --- | --- | --- |
| **Small** | One sentence says what done looks like, nobody else has to decide anything, and it doesn't touch login, money or stored data | No plan. Go straight to `ultrapowers-build` |
| **Small but risky** | Still one sentence, but it touches login, money or stored data | Step 1 only. Post the list of what else it touches and [who will try to break it](../ultrapowers-review/references/break.md), then end your turn. Approving the list starts `ultrapowers-build` |
| **Big** | It needs several pieces, or someone else has to decide something | All three steps |

Say the size and why in one line. The user's word overrides it.

## 1. Map how it works today

Follow `blast-radius/SKILL.md` for the change the user describes. Use `why/SKILL.md` for anything that looks odd, because it may be on purpose.

- List every place that reads or writes the same data, each with its `file:line`: screens, jobs, reports, exports, emails, admin tools, other repositories.
- A fact the plan leans on has to be run or cited. Otherwise mark it **not checked**.
- Save the map as `map.md` beside the page. Builders read it instead of searching again.

## 2. Put a name on every decision

Load `grilling` and question the idea. Then walk through every way it can fail: bad input, two people at once, old records, stopping halfway, the wrong person, undo.

- Look facts up yourself. Ask only for decisions.
- Give each question a recommended answer, so "yes" is enough. At most 5 questions a round, and never one that is already settled.
- Post a round, then **end your turn**. Go on to step 3 once the user has answered everything that is theirs to decide.
- Every decision belongs to someone: the user, their manager, operations, compliance. Only that person's answer closes it. When it isn't the user, don't wait for it: mark it open, and write the question so they can forward it as it is.

## 3. Show it before building it

1. Show the result, not a description of it: a mock-up for a screen, a sample for a document, worked numbers for a calculation. Include the awkward cases: longest name, zero, blank, largest amount, an old record. Follow `poteto-mode/playbooks/prototype.md`.
2. Put who builds and who tries to break it on the page, as a row and not a separate question. This chat's agent builds. [Break it](../ultrapowers-review/references/break.md) says who breaks.
3. Write [the page](references/page.md).

## Gate

Building starts when the page is approved. Post what the page says in a few lines, its path, and one question: "Reply `approve`, or tell me what to change." **End your turn.**

- On approval, write the date after `Approved:` and give the next command: `/ultrapowers-build <path to page.md>`, in a fresh session so this chat isn't paid for again.
- A piece whose decision is still open stays out. The others can start.
- If anything on the page changes later, set `Approved:` back to `no`, say what changed, and ask again.
