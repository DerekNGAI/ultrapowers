# ultrapowers

Version 3.2.0. A way to build software with AI agents where "done" means a command proved it, not that an agent said so. It works in Claude Code, Codex, Grok Build and Antigravity.

## The flow

| | What happens | What you do |
| --- | --- | --- |
| **Setup** `/ultrapowers-setup` | Prepares verification once. Running the same command again refreshes the assessment | Choose which suggested protections to add, and which agents to use |
| **Plan** `/ultrapowers-plan <idea>` | Maps how it works today, puts a name on every decision, shows a mock-up, writes one page | Answer the decisions that are yours, then approve the page |
| **Build** `/ultrapowers-build <change or page>` | Tests and verifies each piece, reviews the evidence and reports a verdict in the same run. Opens a PR by default | Try the first piece of a big change before continuing, or authorize continuation up front |
| **Review** `/ultrapowers-review <page, PR or comment>` | Checks current evidence, fills gaps locally and reports findings. For a comment, reproduces the issue and drafts a reply | Request fixes, posting or merging separately |

Describe the job directly. The agent explains its [workflow choice](skills/ultrapowers-build/references/routing.md). Questions get answers, planning requests stop at the plan, and small fixes go straight to Build. You can limit work to local changes or a commit. Each run [cleans up](skills/ultrapowers-build/references/cleanup.md) its disposable resources and reports what it kept and why.

## Setup and refresh

Run [`/ultrapowers-setup`](skills/ultrapowers-setup/SKILL.md) independently or let Build run it automatically before the first edit. Setup is required once per clone, shared across worktrees. Build checks readiness on later tasks and skips the history scan.

Setup creates or reuses `verify`, one command that runs the repository's checks and its real app. The verifier and its coverage map, `features.md`, live in `.ultrapowers/` for your own repositories or inside the shared Git directory for other repositories. The history of recurring mistakes, `ultrapowers/look-back.md`, stays local. A fresh clone reuses a committed verifier.

Run the same command again whenever you want a fresh assessment. It compares current coverage and history with the previous findings, flags gaps and duplicate rules, and suggests up to five changes. You choose which suggestions to apply.

Setup, Build and Review report [protection changes](skills/ultrapowers-setup/references/protections.md) with the failure prevented, file and evidence. Regression tests belong in the test suite, type constraints in the owning definitions and lint rules in the linter. `verify` runs those tools. Written guidance in `AGENTS.md` is a last resort.

## `verify` and the guard

`prove` checks for a nonblank local record in the shared Git directory (`ultrapowers/look-back.md`), runs `verify` on a clean commit and records the pass. The guard is a hook that runs before every shell command an agent makes. It blocks:

- a push until `verify` passes in repositories that have it. Starting a rerun revokes the earlier pass for that Git tree
- a force-push to `main` or `master`, deleting them, or `git push` with `--mirror` or `--prune`, everywhere
- whatever you list in `~/.config/ultrapowers/guard.conf`:

```
push <owner/repo> <branch or refs/tags/...> [<path> ...]   with paths: only when those files change
read <path>
run  <regular expression>                                  messages in git and gh commands don't count
```

For example:

```
push acme/deploy main
push acme/shop refs/tags/*
push acme/shop main db/* billing/*
read ~/repos/shop/.env.production
run  manage\.py migrate.*--settings=production
```

It only affects agents. Pushes you make in your own terminal go through. It catches honest mistakes, not a determined agent: a script that pushes on its own, or a push hidden in rare shell syntax, gets past it. In a repository without a `verify`, ordinary pushes go through.

## The nine steps, and the skills they load

| Step | Loads |
| --- | --- |
| **Setup** before the first Build, or on request | `create-verification-skill` for a new verifier |
| **Plan** 1. Map how it works today | `blast-radius`, `why` |
| 2. Put a name on every decision | `grilling` |
| 3. Show it before building it | the prototype playbook in `poteto-mode` |
| **Build** 4. Cut it into small pieces | none, Orca starts one worker per piece |
| 5. Build one piece and run it | `tdd`, `architect` when it needs a new module, `ultrapowers-commit-style` |
| 6. Test it with two checks | a fresh reviewer and an independent app tester |
| **Review** 7. Open the proof first | none, or the same as step 6 when a pull request has no proof yet |
| 8. Merge one piece at a time | none |
| 9. Turn every late catch into a check | none |

Build includes step 7 for every size. Step 8 needs merge instructions. Step 9 applies when fixing a late catch.

## Who checks the work

Your original chat collects decisions, checks reports and handles publishing. Each major stage starts a fresh Orca session with its own brief. Ask for a particular agent or model in your message, for example “Plan with Claude, build with Codex and review with Claude. Keep it local.”

| Request | Sessions |
| --- | --- |
| Small fix | The current chat builds and checks it unless you explicitly delegate it. |
| Small change to login, money or stored data | Approve the impact list here. A builder, reviewer and tester each get a session. |
| Large change | One planner, then a fresh builder, reviewer and tester per approved piece. |
| Colleague's PR | A fresh reviewer. A tester fills missing independent app evidence. |
| One review comment | The current chat checks the claim and drafts a reply. |

## Stage settings

`/ultrapowers-setup` shows which agent does each stage and asks whether to change it. Run it again to change your choices. When Build runs Setup by itself, it skips this question. The choices apply to all your repositories and live in `~/.config/ultrapowers/agents.json`, which you can also edit by hand. An empty `{}` means you chose the defaults. For example:

```json
{
  "plan": {"agent": "claude"},
  "build": {"agent": "codex"},
  "review": {"agent": "claude"},
  "test": {"agent": "antigravity"}
}
```

Each role accepts `agent`, a provider `model` ID and optional `effort` with that model. Check supported IDs with `orca agent models --agent codex --json`. Your request takes priority over the approved page, then personal preferences, then defaults. Changing agent clears inherited model and effort. Changing model clears inherited effort. An omitted model uses the agent's own default. Unavailable choices pause that stage.

Plan, Build and Review default to your current agent type in separate sessions. The independent tester defaults to the first installed agent among Antigravity, Claude, Grok and Codex outside the builder and coordinator. It submits its own report before receiving review leads. The [coordinator](skills/ultrapowers-build/references/workers.md) records launch choices, provider observations, reports and approvals so it can resume interrupted work.

Findings block review only when a run shows the change breaks an agreed requirement or causes a consequential regression. Minor issues, existing bugs and unconfirmed concerns are informational. Required checks still have to pass before merge.

## Needs

- `git`, `python3`, and `gh` signed in
- [pstack](https://github.com/cursor/plugins), for `blast-radius`, `why`, `tdd`, `architect`, `create-verification-skill` and `poteto-mode`
- Matt Pocock's [`grilling`](https://github.com/mattpocock/skills)
- Local Orca for fresh sessions, including planning and PR review

## Install

All four agents, with magpie:

```sh
magpie library plugin import DerekNGAI/ultrapowers
```

Codex asks you to trust the hooks after every install or update. Until you do, they don't run there.

Claude Code only:

```text
/plugin install ultrapowers --marketplace DerekNGAI/ultrapowers
```

## Check a change to this repository

```sh
PROOF_DIR=$(mktemp -d) .ultrapowers/verify
```
