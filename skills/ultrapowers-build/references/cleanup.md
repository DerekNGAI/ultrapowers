# Run cleanup

The coordinator owns cleanup, including when a review finds blockers. Use the installed [run](../scripts/run) script from the original checkout, outside disposable trees. Below, RUN means its absolute path. Use a separate run for each repository. Reuse it for nested Setup, Build and Review.

## Before creating temporary work

1. Run `RUN start` once. Keep its printed directory as `<run>` in the task or plan. It contains the resource list (`run.json`), scratch and proof. On resume use this exact directory. Review pending entries before doing more work. Never adopt a checkout by name or sweep old runs.
2. Save reports, commands, tested commit IDs and reproduction steps in `<run>/proof/` or the plan's proof folder. Give each attempt its own subfolder. Pass that path to `prove`. Keep the proof and plan through cleanup.
3. Give each resource a distinct short name such as `base`, `head` or `tester-1`. Record any app process and temporary data in `<run>/proof/resources.md` as you start them, with the owning checkout, launch receipt, exact stop command and status. Prefer a command that shuts down its own children and removes its own outputs on exit.

| Need | Command |
| --- | --- |
| Detached checkout for a comparison, reproduction or Setup | `RUN <run> add base <commit>` prints the new path. |
| New local Orca worker | [Launch](workers.md#start) records the receipt and registers each new checkout automatically. Shared checkouts stay outside removal. For a separately started new child only, use `RUN <run> add tester-1 <starting-commit> <dispatch-id>`. |
| Brief, probe script or scratch file | `RUN <run> put scratch brief.md < source` creates a new file and prints its path. Use flat filenames. |
| A test that must live inside a disposable checkout | After registration use `RUN <run> put tester-1 tests/probe.py < source`. Supply the contents on stdin. This creates the file exclusively and saves a proof copy. Use a fresh name for each revision. |

Use the script from a trusted installation. Keep probes outside the checkout when possible. Give workers the run path, resource name and proof folder. Wait for registration before creating files in a worker checkout. For missing receipts, unsupported hosts or ambiguous ownership, retain the resource and report its path and reason.

## At every exit

1. On success, failure or handled cancellation, save reports and finish follow-ups first. Stop only the processes you launched after checking their identities. Clean their known, unchanged outputs and mark them complete. Keep uncertain items and any checkout still in use. For deliberate Setup edits restore only your exact edits after checking the file against what you wrote.
2. For each finished Orca worker use `ORCA orchestration worker-release --environment local --dispatch <id> --json`. Confirm release in `worker-show`. Keep active or retained workers and any needed for a retest. A completed review needs no push. For Build, keep pending branches and commit-only work. Confirm the accepted commit was pushed and matches its upstream before retiring its worktree.
3. Run `RUN <run> finish` when everything is finished. On pause, partial failure or pending work, give only the names ready to remove, e.g. `RUN <run> finish base head`. Omit scratch until the last user of it is done. The script rechecks identity, files, Git status including ignored files, and worker release. It keeps uncertain resources and returns 1. Retry with the same directory after resolving the reason. Never force removal.
4. Check Git and Orca listings against the receipts. Only after removal, use `git branch -d` for a run-created local Build branch whose tip you verified was pushed and which no later piece needs. Report what cleared and each retained path and reason. Save the run path for recovery after interruption.
