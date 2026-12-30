# Workers

You coordinate and the workers write the code. Run `orca skills get orchestration` for exact syntax, or `orca-ide` where there is no `orca`. `ORCA` below is the one that answered.

## Start

1. Note each checkout's path, branch and `git status --porcelain`. Make a scratch folder with `mktemp -d` for the briefs.
2. Fill in the brief below, one file per piece. The worker sees nothing else, so give paths, not "as discussed".
3. Start it in a new worktree, with the builder from the page: `ORCA orchestration worker-start --spec-file <brief> --worktree new-child --name <piece> --agent <agent>`. It runs on the model that agent is set to. Add `--model <id>` and `--effort <level>` only when the user named them. From the second piece on, add `--base-branch <the last piece's branch>`. When the piece belongs to another repository than this chat's, add `--repo <selector>` (`ORCA repo list --json`). If Orca doesn't know that repository, ask the user to add it.
4. Check in the receipt that the worktree is of the right repository, and that the agent is the one on the page. Then end your turn. Orca wakes you.

Answer a worker's question from the page or the map. Ask the user only what those don't settle.

**Stuck at a prompt** (hooks, approval, trust): show the user the prompt and ask them to answer it in that terminal. Never turn off hooks or change sandbox or approval settings to get past it.

## Brief

```
TASK        <the piece in one paragraph: what works when it's done>

READ FIRST  <path to page.md>: approved behaviour. <path to map.md>: every place that touches this data.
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
            5. Commit (ultrapowers-commit-style), then run <path to prove> <proof folder>.
               Fix what fails, commit, run it again.

WORKTREE    The one Orca made for you, on branch <branch>. Edit nothing outside it except the proof
            folder.

STOP        Do not push. Past about 400 changed lines, or when something needs a decision the page
            doesn't settle, stop and ask with Orca's `ask`.

DONE        `worker_done --report-path <scratch>/<piece>.md` with: commit, the three lines and how each
            was shown, protection changes with paths and evidence, commands run and what they printed,
            what you could not check.
```

## Accept

Read the diff and the proof against the three lines yourself, and check that `<git common dir>/ultrapowers/passed/` has the commit's tree (`git rev-parse <commit>^{tree}`). Send gaps back to the same worker. Then step 6 of the skill, fixes included, and only then push and open the pull request.

## Clean up

When every piece is pushed and nothing waits for the user, and only for what this run created:

1. Release workers that are still open: `ORCA orchestration worker-release --dispatch <id>`.
2. Remove each worktree whose `git status --porcelain` is empty: `ORCA worktree rm --worktree <selector> --json`. Never `--force`. Keep the others and say why.
3. Delete a removed worktree's local branch once it is pushed: `git branch -d`, never `-D`.
4. Delete the scratch folder. Keep the plan folder.
