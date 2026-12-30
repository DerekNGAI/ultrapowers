# Break it

A model from **another vendor** than the builder tries to make the change fail. An opinion doesn't count. A failing run does.

1. **Collect leads.** In Claude Code, run the `code-review` skill with `high <target>`, without `--fix` or `--comment`. Its findings are leads, not verdicts. Other agents skip this.
2. **Start one breaker** as an Orca worker: the agent the user approved, or else the first of Antigravity (`agy`), Claude, Grok and Codex that is installed and is neither the builder nor this chat's agent. It gets its own new worktree on the exact commit (`--worktree new-child --base-branch <branch>`), so it can write throwaway tests. [Workers](../../ultrapowers-build/references/workers.md) covers starting, stuck prompts and clean-up.
3. **Run every claim yourself** in a clean worktree on that commit. It fails for you too: it's a finding. It doesn't: list it under "Not proven", where it blocks nothing.
4. After the fixes, send the same breaker the new commit once. Whatever is still open after that goes under "Still a risk".

**No breaker** because its model refused the task, or Orca isn't there: show the user the message and suggest another vendor. Don't reword the task to get past a refusal. Until one has run, write "Not tried by another vendor" in the proof. Your own attempts don't count as the breaker.

```
TASK        Make commit <sha> on <branch> fail. It is meant to do this:
            MUST WORK  <...>
            MUST FAIL  <...>

READ FIRST  <path to page.md, map.md>. Start and drive the app the way <path to verify> does.

ATTACKS     Try each one that applies, on the running app where you can:
            - bad input: blank, zero, negative, huge, wrong type, NaN, odd characters
            - the same request twice, and two different ones at the same moment
            - records made before this change, or missing the new fields
            - stopping halfway: an error, a timeout, a retry
            - the wrong person: logged out, another customer, a lower role
            - what the map says also reads or writes this data

LEADS       <code-review findings, or "none">. Prove or drop each one.

RULES       Only a failing run counts. Use local test data only, never a live service.
            Write throwaway tests freely, but do not fix, commit or push anything. Start no helpers.

DONE        `worker_done --report-path <scratch>/break-<piece>.md`. For each failure: the exact command,
            what it printed, what it should have printed, file:line. Then every attack you tried that
            did not work. "Nothing broke" is a good answer when the list shows what you tried.
```
