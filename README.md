# ultrapowers

Version 3.0.0. A way to build software with AI agents where "done" means a command proved it, not that an agent said so. It works in Claude Code, Codex, Grok Build and Antigravity.

## The flow

| | What happens | What you do |
| --- | --- | --- |
| **Plan** `/ultrapowers-plan <idea>` | Maps how it works today, puts a name on every decision, shows a mock-up, writes one page | Answer the decisions that are yours, then approve the page |
| **Build** `/ultrapowers-build <page>` | Builds one small piece at a time: a failing test, the code, a run of the real app. Then another vendor's model tries to break it | Look at the first working piece before the rest gets built |
| **Review** `/ultrapowers-review <page, PR or comment>` | Shows the proof first and the code second. Turns every late catch into a check | Read the proof, read the risky code, merge |

Small tasks skip the plan: ask for the change, and Build does it and proves it. Anything that touches login, money or stored data gets a list of what else it touches first.

## `verify` and the guard

`verify` is one command per repository that runs its tests and its real app. Build writes it the first time it works in a repository: in `.ultrapowers/`, committed, when the repository is yours, and inside `.git` when it isn't.

`prove` runs `verify` on a clean commit and records the pass. One line at the start of every session tells the agent to load Build before it edits code. The guard is a hook that runs before every shell command an agent makes. It blocks:

- a push, until `verify` passed on that commit, in repositories that have a `verify`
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

## Skills

- `ultrapowers-plan`, `ultrapowers-build`, `ultrapowers-review`: the flow above.
- `ultrapowers-model-picker`: suggests who builds and who tries to break it (best value, lowest cost, highest capability) from current rankings and prices. There is no default model file.
- `ultrapowers-commit-style`: atomic commits with [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) messages.

## Needs

- `git`, `python3`, and `gh` signed in
- [pstack](https://github.com/cursor/plugins)'s `blast-radius`, `why`, `architect`, `tdd`, `create-verification-skill` and `poteto-mode` (for its prototype playbook), and Matt Pocock's `grilling`, installed as skills
- Orca with its `orchestration` skill, for work that has several pieces or needs a breaker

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
python3 tests/test_guard.py
claude plugin validate .
```

Model-picker changes can be replayed against the fictional [scenarios](skills/ultrapowers-model-picker/tests/model-proposal-cases.json): give an evaluator only the inputs, then compare its choices with the checks.
