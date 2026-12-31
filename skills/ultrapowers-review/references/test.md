# Test it

Two checks, because each finds what the other misses: one agent **reads the code**, and an agent from **another vendor** than the builder **uses the app**. Do both before you report, even when the first one already found problems. An opinion doesn't count. A failing run does.

Follow [Run cleanup](../../ultrapowers-build/references/cleanup.md) for all temporary work. Give the tester the absolute cleanup instructions path, run directory and a distinct proof folder per piece and commit. Save both reports and reproductions before releasing the tester after its last follow-up or in-run retest.

1. **Read the code.** Run your own review command on the change and keep its findings as leads. Do this even when there is no tester. It must not fix or post anything.
   - Claude Code: the `code-review` skill with `high <branch>`, without `--fix` or `--comment`.
   - Codex: `codex review --base <base>`.
   - Grok: `/review --branch <branch>`. Never a pull request number, because then it posts to GitHub.
   - Antigravity has no such command. Its tester reads the code after testing the app.
2. **Use the app.** Start one tester as an Orca worker with the prompt below: the agent the user approved, or else the first of `antigravity`, `claude`, `grok` and `codex` that is installed and is neither the builder nor this chat's agent. Those are Orca's names for `--agent` (`orca agent installed --json`). It gets its own new worktree on the exact commit (`--worktree new-child --base-branch <branch>`), so it can write throwaway tests. [Workers](../../ultrapowers-build/references/workers.md) covers starting and stuck prompts.
3. **Wait for the independent report.** Keep review findings out of the first brief. Once the tester has submitted its report, send the same tester any leads to reproduce on that commit. In Antigravity, ask the tester now to run its own review command on `<base>...<branch>` and try to reproduce each finding. Keep the follow-up results in a separate report.
4. **Repeat every failure yourself**, the leads included, in a clean worktree on that commit. It fails for you too: it's a finding. It doesn't: list it under "Not proven", where it blocks nothing.
5. If fixes land during this run, send the same tester the new commit once. Whatever is still open after that goes under "Still a risk".

**When the purpose of the change is login, permissions or the guard itself:** put the filled-in prompt in your report and start the tester after the user's yes. Model vendors look twice at that kind of task, and it runs on the user's account. A feature that only has to respect permissions doesn't need this.

**The model refuses:** stop. Show the user the message and suggest another vendor. Never send it again, and never reword it to get past the refusal.

**No tester**, because of a refusal or because Orca isn't there: write "Not tested by another vendor" and the reason in the proof until one has run. There is no other reason to leave it out. Your own tries don't count as the tester. In Antigravity, read the change yourself then, so that somebody did.

```
TASK     Test a change to our own app before we merge it, and report where it goes wrong.
         The app is a throwaway copy on this machine, at commit <sha> of <branch>.
         It should do this:
         MUST WORK  <...>
         MUST FAIL  <...>

READ     <page.md, map.md if available>. Confirm HEAD matches <sha> before testing.
         Start and use the app the way <path to verify> does.
         Submit your own results before reading any reviews or running a code review.

TRY      Each one that applies, in the running app where you can:
         - unusual input: blank, zero, negative, very large, wrong type, odd characters
         - the same request twice, and two different ones at the same moment
         - records made before this change, or missing the new fields
         - stopping halfway: an error, a timeout, a retry
         - people who should not see or do this: logged out, another customer, a lower role
         - whatever the map says also reads or writes this data

RULES    Only a failing run counts. Use test data on this machine only, never a live service.
         Stay inside this app: no other systems or accounts, and don't look for passwords or keys.
         Follow <path to cleanup.md> for disposable files in run <run directory>. Create tests
         outside the checkout when possible. Otherwise record each new path and contents as written.
         Save reproductions in <proof folder>. Never edit reviewed code, commit or push. Start no helpers.

DONE     `worker_done --report-path <proof folder>/<test or follow-up>.md`. For each problem: the exact command,
         what it printed, what it should have printed, file:line. Then everything you tried that
         worked fine. "No problems found" is a good answer when the list shows what you tried.
```
