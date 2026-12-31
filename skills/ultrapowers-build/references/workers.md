# Workers

Only the original chat coordinates. Read `orca skills get orchestration`, or use `orca-ide`. Follow [Run cleanup](cleanup.md) from the first resource. RUN means the absolute path to the installed [helper](../scripts/run), `<run>` the result of `RUN start` in the target repository. Keep that path with the task.

## Start

1. Choose the [route](routing.md). Use the [planner](../../ultrapowers-plan/SKILL.md#planner-brief), [builder](#brief), [reviewer](../../ultrapowers-review/SKILL.md#7-open-the-proof-first) or [tester](../../ultrapowers-review/references/test.md) brief. Give each stage a unique name like `review-1`. Save `<run>/proof/<name>.brief` and require `worker_done --report-path <run>/proof/<name>.md`. Include absolute paths, scope limits, settled decisions and pinned inputs. Exclude chat history and unrelated reports. Workers never start workers.
2. Supply an optional JSON file. `page` and `request` each have the same form as personal settings. Copy only explicit choices from the approved page and current request. Include `builder` with the actual builder agent ID for testing your work. Include `approval` with the absolute approved page path for a planned build, even in a later run. Example:

```json
{"approval":"/path/to/page.md","page":{"build":{"agent":"codex"}},"request":{"review":{"agent":"claude"}},"builder":"codex"}
```

3. Use `RUN <run> preview <name> <role> <coordinator-agent> <ref> <brief> [options.json]`. Show the resolved choices before launching. Use `current` for read-only planning or inspecting a local diff in this chat's workspace. Use an exact commit for a new isolated checkout for Build, concurrent review or testing. Stack the next piece on the accepted previous commit. Keep local-only changes at the requested destination, checking for conflicts before applying a worker patch. Preserve the worker copy until transfer is verified.
4. Run the same command with `launch` in place of `preview`. This starts a fresh local Orca session, records the receipt and registers isolated checkouts. Compare requested and observed settings, workspace and commit. Report an absent provider model as unconfirmed. On an unavailable choice or mismatch, pause the affected stage and show options. Never silently switch agents. On success let Orca wake you.

## Approvals and recovery

- Relay open decisions here. On explicit approval, compare with the draft shown, date the page and run `RUN <run> approve <page>`. The helper checks its contents before a planned Build. For a previously dated page without a saved revision, verify the original approval against the page before recording it. A changed plan needs renewed approval. Keep impact-list approvals and publication limits in the brief.
- On interruption inspect `<run>/stages.json`. Run `RUN <run> resume <name>` to refresh the original dispatch. When the receipt is missing, match Orca's task, spec and workspace first, then append the confirmed dispatch ID to that command. If uncertain, retain it and report what needs checking. Follow Orca's recovery instructions on a failed start. Never launch a duplicate or infer success from a settled task.
- Only when Orca confirms that a failed start created neither a dispatch nor a workspace, record `RUN <run> nonstart <name> "<evidence>"`. This lets cleanup finish. Keep partial or uncertain allocations for inspection.
- Read the report and check its inputs, evidence and blockers before advancing. Record `RUN <run> report <name> <verdict> <tested-commit>`. For drafts or local diffs use the starting commit and label the limits. Reuse matching results. Keep follow-up reports separate. For a fix, question or retest, message the original dispatch. Record each new follow-up immediately with `RUN <run> follow <name> <dispatch-id>`. Release all sessions after their last use.

**Stuck at a prompt** (hooks, approval, trust): show the user the prompt and ask them to answer it in that terminal. Never turn off hooks or change sandbox or approval settings to get past it.

## Brief

```
TASK        <the piece in one paragraph: what works when it's done>

READ FIRST  <approved page and map or impact list if applicable>. <user scope and limits>.
            <path to ultrapowers-setup/references/protections.md>: where checks belong and how to report them.

FILES       <what this piece owns>. If you need others, ask first.

MUST WORK   <...>
PROOF       <...>
MUST FAIL   <...>

HOW         This brief is your whole workflow. Do not load ultrapowers-plan, ultrapowers-build or
            poteto-mode, and start no helpers. In your skills folder, read tdd/SKILL.md, and
            architect/SKILL.md if you need a new module.
            1. Write the test for the lines above. Watch it fail.
            2. Write the smallest change that passes.
            3. Run the real app and use the change like a person would. Save before and after to
               <proof folder>.
            4. Follow Protections. Make sure verify runs the check and update features.md. Ask the
               coordinator to handle any changes needed outside this worktree.
            5. If commits are allowed, commit (ultrapowers-commit-style), then run <path to prove>
               <proof folder>. Fix failures and prove again. For uncommitted work run the checks
               directly, save a patch including new files and describe the limits of the evidence.

WORKTREE    The one Orca made for you, on branch <branch>. Edit nothing outside it except the proof
            folder.

STOP        Do not push. Past about 400 changed lines, or when something needs a decision the page
            doesn't settle, stop and ask with Orca's `ask`.

DONE        `worker_done --report-path <proof folder>/<piece>.md` with: commit, the three lines and how each
            was shown, protection changes with paths and evidence, commands run and what they printed,
            what you could not check.
```

## Accept

Check the result against the three lines. For committed changes verify that `<git common dir>/ultrapowers/passed/` has the commit's tree (`git rev-parse <commit>^{tree}`). Send gaps back to the same worker. Run step 6 for risky and big changes, then apply the Build gate. Honor local-only, no-commit and commit-only limits.

## Clean up

Apply [Run cleanup](cleanup.md#at-every-exit) per finished piece. On a pause keep the checkout, worker and branches needed to resume the stack.
