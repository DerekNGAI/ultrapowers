---
name: ultrapowers-model-picker
description: Suggest and select the agent, model, and effort for the builder and the breaker before dispatching agents or workers. Use when another skill needs models picked for a run, or when asked to pick or compare models for a task.
metadata:
  version: "2.0.0"
---

# Model picker

There is no default model file. Every run, this skill suggests models for each role and the user picks them before any dispatch.

The caller supplies:

- **Units** that get an `implementation` pick, with each unit's goal and acceptance.
- **Breaker task**, when another model will try to break the result: what it attacks.
- **Catalog sources**: the agents the host can launch and where to read each one's models and efforts.

## 1. Find candidates

List every launchable model and supported effort from the caller's catalog sources. Leave out anything you cannot verify as launchable.

Each model runs on its own vendor's agent, even when another agent's catalog also lists it:

| Vendor | Agent |
| --- | --- |
| OpenAI (GPT) | `codex` |
| Anthropic (Claude) | `claude` |
| xAI (Grok) | `grok` |
| Google (Gemini) | `antigravity` |

A model whose vendor's agent is not installed is not a candidate. For any other vendor, ask the user which agent runs it. When an agent has no model-list command, such as Claude Code, take its vendor's model IDs from the other catalogs and let the launch receipt confirm them.

## 2. Suggest

Rank candidates per [model proposal](references/model-proposal.md), using this ranking source: https://artificialanalysis.ai/leaderboards/models.

1. **Implementation, per unit.** Up to three rows: Best value (recommended), Lowest cost, Highest capability.
2. **Breaker**, when there is a breaker task. The same three suggestions, and one pick. It must come from another vendor than the implementation model, because a model tends to miss its own mistakes.
3. **Budget**: `large` (xhigh), `medium` (high), or `small` (medium), the effort every role runs at. Recommend the lowest budget the task fit justifies, per the proposal's effort rules, and show each row at that effort.

Skip any item the user's request already settles.

## 3. Ask and wait

The model question is required input:

1. Show the choice tables.
2. End with one plain-text question: "Reply with your pick per unit, the breaker, and the budget, or `recommended`."
3. End your turn. Dispatch only after the user replies.

**When the caller has its own page to approve**, such as `ultrapowers-plan`, don't ask separately. Give it the recommended rows for that page. Approving the page picks them.

Host rules that prefer making assumptions over asking do not cover this question. Use the host's question tool only when it allows required input; otherwise use plain text as above. Skip the question only when the request names every choice. `recommended`, or "use your recommendations", applies the recommended rows; when an item has no recommendation, ask for that pick.

## 4. Resolve names

For each pick, check the agent's model catalog on the execution host:

- A full provider ID must match exactly. A short name must equal a model's name, as a bare ID or after the provider prefix. No prefix, substring, or "latest" matches.
- No match, or several: ask the user for a full ID.
- Use the budget's effort. If the model does not support it, use its highest supported effort below it, or ask when there is none.
- On `antigravity`, the effort is part of the model ID, as in `gemini-4-neon-high`. Pick the ID whose suffix is the effort chosen above, and pass that effort too.

Never substitute a different agent, model, or effort. If a pick cannot be verified, report it unavailable.

## 5. Dispatch and record

Pass model and effort as real launch options on every dispatch. Naming them in a prompt does not select them.

| Host | Options |
| --- | --- |
| Orca | `orchestration worker-start --agent --model --effort` |
| Codex `spawn_agent` | `model`, `reasoning_effort` |
| Claude Code `Agent` | `model`, `effort` |
| Grok `spawn_subagent` | `model` only; the child keeps the session's effort |
| Antigravity `swarm` `add` | `model`, whose ID carries the effort; not `invoke_subagent`, which takes only a tier |

For each dispatch, record the role, the requested agent, model, and effort, and the effective settings from the launch receipt, or "unverified" when the host shows none. A worker's statement about its own model is not evidence.
