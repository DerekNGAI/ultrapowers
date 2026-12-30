# ultrapowers

Version 3.1.1. A way to build software with AI agents where "done" means a command proved it, not that an agent said so. It works in Claude Code, Codex, Grok Build and Antigravity.

## The flow

| | What happens | What you do |
| --- | --- | --- |
| **Plan** `/ultrapowers-plan <idea>` | Maps how it works today, puts a name on every decision, shows a mock-up, writes one page | Answer the decisions that are yours, then approve the page |
| **Build** `/ultrapowers-build <page>` | Builds one small piece at a time: a failing test, the code, a run of the real app. Then one agent reads the change, and another vendor's agent tests it in the running app | Look at the first working piece before the rest gets built |
| **Review** `/ultrapowers-review <page, PR or comment>` | Shows the proof first and the code second. Turns every late catch into a check | Read the proof, read the risky code, merge |

Small tasks skip the plan: ask for the change, and Build does it and proves it. Anything that touches login, money or stored data gets a list of what else it touches first.

## `verify` and the guard

`verify` is one command per repository that runs its tests and its real app. Build writes it the first time it works in a repository: in `.ultrapowers/`, committed, when the repository is yours, and inside `.git` when it isn't.

Build also reads past fixes and review comments once per clone, even if `verify` already exists. Its first report explains what `verify` checks, what it misses and where it lives. For recurring mistakes it suggests up to five rules, with links to the examples. You choose which rules to add.

`prove` checks for a nonblank local record in the shared Git directory (`ultrapowers/look-back.md`), runs `verify` on a clean commit and records the pass. One line at the start of every session tells the agent to load Build before it edits code. The guard is a hook that runs before every shell command an agent makes. It blocks:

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
| **Plan** 1. Map how it works today | `blast-radius`, `why` |
| 2. Put a name on every decision | `grilling` |
| 3. Show it before building it | the prototype playbook in `poteto-mode` |
| **Build** First change in a repository: look back at old mistakes, write `verify` | `create-verification-skill` |
| 4. Cut it into small pieces | none, Orca starts one worker per piece |
| 5. Build one piece and run it | `tdd`, `architect` when it needs a new module, `ultrapowers-commit-style` |
| 6. Test it with two checks | the agent's own review command, then Orca starts the tester |
| **Review** 7. Open the proof first | none, or the same as step 6 when a pull request has no proof yet |
| 8. Merge one piece at a time | none |
| 9. Turn every late catch into a check | none |

A small task runs 5, 7, 8 and 9. A small but risky one runs 1 and 5 to 9. A big one runs all nine.

## Who checks the work

The agent you talk to builds. Risky and big changes, and pull requests without proof, then get two checks, because each finds what the other misses:

| | You chat in Claude Code | In Antigravity | In Codex | In Grok |
| --- | --- | --- | --- | --- |
| Reads the code | Claude, `code-review` | Claude, `code-review` | Codex, `codex review` | Grok, `/review` |
| Uses the app, with [this prompt](skills/ultrapowers-review/references/test.md) | Antigravity | Claude | Antigravity | Antigravity |
| Repeats each failure, fixes the real ones | Claude | Antigravity | Codex | Grok |
| Reads the proof and merges | You | You | You | You |

The tester submits its own report before seeing the code review findings. It then tries to reproduce those findings on the same commit.

Findings block review only when a run shows the change breaks an agreed requirement or causes a consequential regression. Minor issues, existing bugs and unconfirmed concerns are informational. Required checks still have to pass before merge.

The tester is the first of Antigravity, Claude, Grok and Codex that is installed and didn't build it. Each agent runs on the model you set in it. Name another agent or model and that one is used.

## Needs

- `git`, `python3`, and `gh` signed in
- [pstack](https://github.com/cursor/plugins), for `blast-radius`, `why`, `tdd`, `architect`, `create-verification-skill` and `poteto-mode`
- Matt Pocock's [`grilling`](https://github.com/mattpocock/skills)
- Orca, for work that has several pieces or needs a tester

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
