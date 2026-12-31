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
| Stage preferences and model support are checked before launch | `choices` uses controlled Orca catalogs. |
| Setup shows stage agents, checks new choices and leaves the old file alone when one is wrong | `Stages` uses a local Orca stand-in. The question Setup asks is **not covered**. |
| Fresh sessions preserve approval revisions, receipts and active follow-ups across retries | `Stages` uses a local Orca stand-in. Check provider identity and the actual handoffs with live workers. |
| Claude Code accepts the plugin | `plugin` |
| Links between the README and the skills | `links` |
| What agents do with the text of the skills | **not covered**: it takes paid model runs, so try it by hand before a merge |
| Installing with magpie | **not covered** |
