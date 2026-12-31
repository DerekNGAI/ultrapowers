# Choose the workflow

Workers follow their brief and start no workers. Only the original coordinator handles user questions, records approvals, [starts workers](workers.md) and publishes within scope. Honor explicit commands, other named workflows and scope limits first. Setup handles its own edits. Ask one question only if ambiguity could lead to unintended edits or publishing.

Use the first matching row. Say which route you chose and why in one line. Size only implementation requests, including explicit Build. Respect the user's size choice.

| Request | Route |
| --- | --- |
| Planning only, design, spec or `/ultrapowers-plan` | [Plan](../../ultrapowers-plan/SKILL.md) with a fresh planner, even for a typo. Stop after planning. Approval alone does not request implementation. |
| Check a single review comment | Follow [Review](../../ultrapowers-review/SKILL.md#is-this-comment-valid) inline unless the user requests a fresh reviewer. Reproduce and draft a reply. Fixes, posting and merging each need instruction. |
| Review a page, PR, branch or diff | [Review](../../ultrapowers-review/SKILL.md) directly with a fresh reviewer at any size. Reuse current evidence, launch a tester only for gaps and report findings. Fixes, posting and merging each need instruction. |
| Question or investigation | Inspect and answer. Leave files and worktrees in place. |
| **Big** — several pieces or someone else must decide | Use a fresh planner for Plan steps 1–3 unless the dated approval covers this page revision. After approval run [Build](../SKILL.md) steps 4–6 and the gate with a fresh builder, reviewer and tester per ready piece. Pause after the first piece unless continuation was authorized. |
| **Small but risky** — one clear outcome touching login, money or stored data | Run Plan step 1 inline. Show the impact list and [who tests](../../ultrapowers-review/references/test.md), then wait for approval. Run Build steps 5–6 and the gate with a fresh builder, reviewer and separate tester. |
| **Small** — one clear outcome with no such risks or decisions | Run Build step 5 inline unless the user explicitly delegates it. In that case start one fresh builder for step 5. Run the gate here. |

For a screen change, show a mock-up and get approval before editing. Reuse approvals that cover the current scope.
