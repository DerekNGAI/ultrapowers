# Test it

The [reviewer](../SKILL.md#7-open-the-proof-first) reads the code. A separate tester from another vendor than the builder uses the app. Complete both checks even if one finds problems. Reuse matching reports for the pinned comparison.

**Coordinator only**

1. If independent app evidence is missing, use [Workers](../../ultrapowers-build/references/workers.md) to launch the selected tester in an isolated disposable worktree at the exact head. Include the checked snapshot for local changes or report the coverage gap. Apply the approval rule below first. Pass absolute paths and a distinct proof folder per piece and revision. Keep review findings out of the brief and tester inputs.
2. Read the independent report before sending any review leads to the same tester for reproduction. Save follow-up results separately.
3. Repeat every reported failure yourself in a clean worktree on that revision. Send commands and outcomes to the reviewer. Unreproduced leads go under “Not proven” and block nothing.
4. If fixes land during this run, send the same tester the new commit once. Report remaining gaps under “Still a risk”. Apply the Review gate to confirmed failures.
5. Follow [Run cleanup](../../ultrapowers-build/references/cleanup.md). Save reports and reproductions before releasing the tester after the last follow-up or in-run retest.

**When the purpose of the change is login, permissions or the guard itself:** put the filled-in prompt in your report and start the tester after the user's yes. Model vendors look twice at that kind of task, and it runs on the user's account. A feature that only has to respect permissions doesn't need this.

**The model refuses:** stop. Show the user the message and suggest another vendor. Never send it again, and never reword it to get past the refusal.

**No tester**. If Orca or the selected tester is unavailable, approval is pending or the model refuses, record “Not tested by another vendor” and why until one runs. Stop that stage and surface options to the user. Your own runs cannot replace the independent report.

```
TASK     Test a change to our own app locally, and report where it goes wrong.
         The app is a throwaway copy on this machine, at head <sha> of <branch> against base <base sha>.
         It should do this:
         MUST WORK  <...>
         MUST FAIL  <...>

READ     <page.md, map.md if available>. Confirm HEAD matches <sha> and check <snapshot if any>.
         Start and use the app the way <path to verify> does.
         Submit independent results before reading review leads. Leave code review to the reviewer.

TRY      Each one that applies, in the running app where you can:
         - unusual input: blank, zero, negative, very large, wrong type, odd characters
         - the same request twice, and two different ones at the same moment
         - records made before this change, or missing the new fields
         - stopping halfway: an error, a timeout, a retry
         - people who should not see or do this: logged out, another customer, a lower role
         - whatever the map says also reads or writes this data

RULES    Respect <local-only and other limits>. Only a failing run counts. Use test data on this machine only, never a live service.
         Stay inside this app: no other systems or accounts, and don't look for passwords or keys.
         Follow <path to cleanup.md> for disposable files in run <run directory>. Create tests
         outside the checkout when possible. Otherwise record each new path and contents as written.
         Save reproductions in <proof folder>. Never edit reviewed code, commit, push, post or merge. Start no helpers.

DONE     `worker_done --report-path <proof folder>/<test or follow-up>.md`. Include both IDs. For each problem: the exact command,
         what it printed, what it should have printed, file:line. Then everything you tried that
         worked fine. "No problems found" is a good answer when the list shows what you tried.
```
