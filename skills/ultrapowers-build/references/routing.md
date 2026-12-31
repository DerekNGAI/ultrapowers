# Choose the workflow

Workers follow their brief. Honor explicit commands, other named workflows and scope limits first. Setup handles its own edits. Ask one question only if ambiguity could lead to unintended edits or publishing.

Use the first matching row. Say which route you chose and why in one line. Size only implementation requests, including explicit Build. Respect the user's size choice.

| Request | Route |
| --- | --- |
| Planning only, design, spec or `/ultrapowers-plan` | [Plan](../../ultrapowers-plan/SKILL.md) only, even for a typo. Approval alone does not request implementation. |
| Review a page, PR, branch or diff, or check a review comment | [Review](../../ultrapowers-review/SKILL.md) directly at any size. Test locally and report findings. For a comment, reproduce and draft a reply. Fixes, posting and merging each need instruction. |
| Question or investigation | Inspect and answer. Leave files and worktrees in place. |
| **Big** — several pieces or someone else must decide | Run Plan steps 1–3 unless the current page has a date after `Approved:`. After approval run [Build](../SKILL.md) steps 4–6 and the gate per piece. |
| **Small but risky** — one clear outcome touching login, money or stored data | Run Plan step 1. Show the impact list and [who tests](../../ultrapowers-review/references/test.md), then wait for approval. Continue with Build steps 5–6 and the gate. |
| **Small** — one clear outcome with no such risks or decisions | Build it yourself. Run step 5 and the gate. |

For a screen change, show a mock-up and get approval before editing. Reuse approvals that cover the current scope.
