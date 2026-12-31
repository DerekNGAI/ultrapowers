# What `verify` covers

| What you get | Check |
| --- | --- |
| An agent can't push until `verify` passed on that commit | `Push`, `BreakerFinds` |
| Your own rules for pushes, files and commands | `PrivateRules` |
| The guard answers Claude Code, Codex, Grok and Antigravity in the form each one obeys | `Agents`. The agents themselves are **not covered** |
| `prove` requires a clean commit and a nonblank `look-back.md` | `Prove` |
| `prove --check-setup` detects an existing or incomplete setup without granting a pass | `Prove` |
| A failed rerun blocks a push until verification passes again | `Prove` |
| Review cleanup removes its own probes, preserves evidence and retains uncertain work across retries | `Cleanup` in disposable Git repositories. Live Orca and routing decisions require a manual run. |
| Claude Code accepts the plugin | `plugin` |
| Links between the README and the skills | `links` |
| What agents do with the text of the skills | **not covered**: it takes paid model runs, so try it by hand before a merge |
| Installing with magpie | **not covered** |
