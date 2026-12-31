#!/usr/bin/env python3
"""Run: python3 tests/test_guard.py"""
import json
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUARD = ROOT / "hooks/guard.py"
PROVE = ROOT / "skills/ultrapowers-build/scripts/prove"


def sh(command, cwd, **env):
    return subprocess.run(["bash", "-c", command], cwd=cwd, capture_output=True, text=True, env={**os.environ, **env})


class Case(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.top = Path(temp.name).resolve()
        self.repo = self.top / "app"
        self.conf = self.top / "guard.conf"
        self.git_env = {
            "GIT_CONFIG_GLOBAL": str(self.top / "gitconfig"), "GIT_CONFIG_NOSYSTEM": "1",
            "ULTRAPOWERS_GUARD_CONF": str(self.conf), "HOME": str(self.top),
        }
        (self.top / "gitconfig").write_text("[user]\nname=t\nemail=t@t\n[init]\ndefaultBranch=main\n[push]\ndefault=current\n")
        self.sh("git init -q --bare acme/app.git && git clone -q acme/app.git app 2>/dev/null", self.top)
        self.sh("mkdir .ultrapowers && printf '#!/bin/sh\\ntest ! -f broken\\n' > .ultrapowers/verify && chmod +x .ultrapowers/verify")
        self.sh("git add -A && git commit -qm one && git push -q origin main && git switch -qc feat && echo 1 > a && git add a && git commit -qm two")
        self.look_back = self.repo / ".git/ultrapowers/look-back.md"
        self.look_back.parent.mkdir()
        self.look_back.write_text("Nothing came back.\n")

    def sh(self, command, cwd=None):
        done = sh(command, cwd or self.repo, **self.git_env)
        self.assertEqual(done.returncode, 0, f"{command}\n{done.stdout}{done.stderr}")
        return done.stdout.strip()

    def prove(self, *args):
        return subprocess.run([PROVE, *args], cwd=self.repo, capture_output=True, text=True, env={**os.environ, **self.git_env})

    def guard(self, event):
        text = event if isinstance(event, str) else json.dumps(event)
        return subprocess.run([GUARD], input=text, cwd=self.top, capture_output=True, text=True, env={**os.environ, **self.git_env})

    def bash(self, command, cwd=None):
        return self.guard({"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(cwd or self.repo)})

    def blocks(self, command, says="", cwd=None):
        done = self.bash(command, cwd)
        self.assertEqual(done.returncode, 2, f"should block: {command}\n{done.stderr}")
        self.assertIn(says, done.stderr, command)

    def allows(self, command, cwd=None):
        done = self.bash(command, cwd)
        self.assertEqual((done.returncode, done.stderr), (0, ""), f"should allow: {command}")


class Push(Case):
    def test_blocked_until_verify_passes_on_that_commit(self):
        self.blocks("git push", "verify has not passed on commit " + self.sh("git rev-parse --short HEAD"))
        self.assertEqual(self.prove().returncode, 0)
        self.allows("git push")
        self.sh("git commit -q --amend -m reworded")
        self.allows("git push")
        self.sh("echo 2 > a && git commit -qam three")
        self.blocks("git push")

    def test_every_way_to_write_it(self):
        away = str(self.top)
        for command in [
            "git push origin feat", "git push -u origin HEAD", "git push origin feat:other", "git push origin HEAD:refs/heads/x",
            "git add -A && git commit -m 'x' && git push", "git status; git push", "git status\ngit push", "true | git push",
            "(git push)", "{ git push; }", "if true; then git push; fi", "echo $(git push)", 'echo "$(git push)"', 'echo "$(bash -c "git push origin HEAD")"', "echo `bash -c 'git push'`", 'echo "$(cd . && echo "$(git push)")"', "echo `git push`",
            "bash -c 'git push'", "bash -lc 'cd . && git push'", "eval 'git push'", "sudo git push", "timeout 60 git push",
            "GIT_SSH_COMMAND='ssh -i k' git push", "env A=1 git push", "/usr/bin/git push", "git -c a.b=c push",
            "git push --all", "git push origin --force-with-lease feat", "git push 2>&1 | tail -5", "git push -o ci.skip origin feat",
            "bash <<'EOF'\ngit push\nEOF", "git \\\n  push", "# note\ngit push", "git push # done", "git push --repo origin feat",
            "git tag v1 && git push --tags && git push", "git push &>log", "(git push)>log", "cat <(git push)", "git push origin @",
            "git commit -m '#12 fix' && git push", "git commit -m \"it's << here\"\ngit push", "f() { git push; }; f",
            "flock /tmp/lock git push", "git push --repo=origin feat", "git push origin feat; git status", "[ -f a ] && git push",
            "while ! git push; do sleep 1; done", "cat > n.md <<'END-OF-NOTE'\ntext\nEND-OF-NOTE\ngit push",
            "git commit -m $'it\\'s' && git push", 'OUT="$(git push 2>&1)"', "git commit -F - <<'EOF' && git push\nwhy\nEOF",
        ]:
            with self.subTest(command):
                self.blocks(command)
        for command in [f"cd {self.repo} && git push", f"git -C {self.repo} push", "cd app; git push", "git -C app push", "(cd app && git push)"]:
            with self.subTest(command):
                self.blocks(command, "verify has not passed", cwd=away)

    def test_what_is_not_a_push(self):
        for command in [
            "git status", "git log --grep push", "echo 'git push'", "git commit -m 'explain git push'", "git stash push", "ls",
            "cat > notes.md <<'EOF'\nthen run git push\nEOF", "git commit -F - <<EOF\nfix: git push\nEOF", "git push --dry-run", "git push -n",
            "gh pr create --body 'git push'", "grep -rn 'git push' .", "rg \"git push\" && ls", "# git push", "echo don't",
            "gh pr create --body 'Stops `git push` and $(git push)'", 'gh pr create --body "Stops \\`git push\\` early"', "echo '|' ; ls",
            "git commit -m \"$(cat <<'EOF'\ndocs: when `git push` is blocked, don't\ngit push\nEOF\n)\"", "ssh box 'cd app && git push'", "command -v git", "gh pr create -F - <<'END-OF-BODY'\nWhy:\ngit push\nEND-OF-BODY", "cat > release.sh <<'EOF'\ngit push\nEOF",
        ]:
            with self.subTest(command):
                self.allows(command)

    def test_commit_and_push_in_one_line(self):
        self.prove()
        self.allows("git push")
        self.allows("git branch --show-current && git fetch && git push origin feat")
        self.blocks("git add -A && git commit -m x && git push", "three separate commands")
        self.blocks("git branch new && git push origin new", "no commit called new yet")
        self.sh("git push -q origin feat")
        self.blocks("git commit -am x; git push", "three separate commands")
        self.blocks("git switch -c new && git push -u origin new", "three separate commands")
        self.sh("git rm -rq .ultrapowers && git commit -qm none")
        self.allows("git commit -am x; git push")

    def test_names_it_cannot_work_out(self):
        self.prove()
        for command in ["git push origin $(git branch --show-current)", 'git push -u origin "$(git branch --show-current)"',
                        "git push origin $BRANCH", "git push origin `git branch --show-current`", "git push origin 'refs/heads/*'"]:
            with self.subTest(command):
                self.blocks(command, "can't tell what this pushes")

    def test_nothing_new_to_prove(self):
        self.sh("git push -q origin feat")  # the user pushed it from their own terminal
        self.allows("git push origin feat")
        self.allows("git push origin --delete feat")
        self.allows("git push origin main")

    def test_only_where_verify_is_set_up(self):
        self.sh("git rm -rq .ultrapowers && git commit -qm none")
        self.allows("git push")
        hidden = self.repo / ".git/ultrapowers/verify"
        hidden.write_text("#!/bin/sh\n")
        hidden.chmod(0o755)
        self.blocks("git push")
        self.sh("git worktree add -q ../tree -b other && cd ../tree && echo 3 > b && git add b && git commit -qm b")
        self.blocks("git push", cwd=self.top / "tree")

    def test_main_is_never_forced_or_deleted(self):
        self.sh("git rm -rq .ultrapowers && git commit -qm none")
        for command in ["git push -f origin main", "git push origin +main", "git push --force-with-lease origin HEAD:main",
                        "git push -uf origin main", "git push origin :main", "git push origin -d main",
                        "git push -f origin refs/heads/main", "git push -f origin heads/main"]:
            with self.subTest(command):
                self.blocks(command, "agents do not force-push or delete main")
        self.allows("git push -f origin feat")
        self.sh("git switch -q main")
        self.blocks("git push -f", "agents do not force-push or delete main")
        self.blocks("git push -f origin @", "agents do not force-push or delete main")

    def test_unclear_repository_is_blocked(self):
        self.blocks("cd $SOMEWHERE && git push", "can't tell what this pushes")
        self.blocks("cd \"$(mktemp -d)\" && git push", "can't tell what this pushes")
        self.blocks("git push", "can't tell what this pushes", cwd=self.top)
        self.blocks("pushd . && popd && git push", "can't tell what this pushes")
        self.blocks(f"cd $NOPE; cd {self.repo} && git push", "verify has not passed")
        self.blocks("cd $PWD && git push", "verify has not passed")


class BreakerFinds(Case):
    """What another vendor's model got past the guard, or stopped by mistake, before 3.0.0."""

    def test_main_on_a_second_remote(self):
        self.sh("git init -q --bare ../acme/other.git && git remote add upstream ../acme/other.git && git switch -q main")
        self.blocks("git push -f upstream", "agents do not force-push or delete main")

    def test_mirror_can_delete_a_branch_it_does_not_have(self):
        self.prove()
        self.sh("git branch -D main")
        self.blocks("git push --mirror origin", "do not use --mirror or --prune")

    def test_refspec_from_the_config(self):
        self.prove()
        self.sh("git config remote.origin.push +HEAD:refs/heads/main")
        self.blocks("git push origin", "agents do not force-push or delete main")

    def test_scripts_fed_to_a_shell(self):
        for command in ["cat <<'EOF' | bash\ngit push\nEOF", "bash <<< 'git push'", "cat <<EOF\n$(git push)\nEOF", "sudo bash <<EOF\ngit push\nEOF", "time bash <<'EOF'\ngit push\nEOF",
                        "env A=1 bash -eu <<'EOF'\ngit push\nEOF", "if true; then bash <<'EOF'\ngit push\nEOF\nfi"]:
            with self.subTest(command):
                self.blocks(command)

    def test_another_repository_named_in_passing(self):
        self.sh("git init -q ../other && cd ../other && git commit -q --allow-empty -m x")
        other = self.top / "other"
        for command in [f"git --git-dir={self.repo}/.git push origin feat", f"git --git-dir {self.repo}/.git push origin feat",
                        f"GIT_DIR={self.repo}/.git git push origin feat", f"env -C {self.repo} git push origin feat"]:
            with self.subTest(command):
                self.blocks(command, cwd=other)

    def test_wrappers(self):
        self.blocks("/usr/bin/env git push")
        self.blocks("sudo -u dev git push")
        self.allows("time echo git push")

    def test_a_branch_moved_in_the_same_line(self):
        self.prove()
        self.sh("git switch -qc later && echo 9 > a && git commit -qam later")
        self.blocks("git branch -f feat later && git push origin feat", "three separate commands")
        self.sh("git init -q ../other && cd ../other && git commit -q --allow-empty -m x")
        self.allows(f"git -C {self.top}/other commit --allow-empty -m note && git push origin feat")

    def test_no_dry_run(self):
        self.blocks("git push -n --no-dry-run")

    def test_broken_event_over_two_lines(self):
        self.assertEqual(self.guard('{"tool_input": {"command": "git \\\n push').returncode, 2)
        self.assertEqual(self.guard('{"tool_input": {"command": "git \n push').returncode, 2)

    def test_paths_rule(self):
        self.conf.write_text("push acme/app main docs/*\npush acme/app feat docs/*\n")
        self.sh("mkdir docs && echo 1 > docs/café.txt && git add -A && git commit -qm docs")
        self.prove()
        self.blocks("git push origin feat:main", "docs/café.txt changed")
        self.sh("git push -q origin feat")
        self.blocks("git push -f origin main:feat", "docs/café.txt changed")

    def test_run_rule_for_gh_and_git(self):
        self.conf.write_text("run gh pr merge\nrun git rebase\n")
        self.blocks("gh pr merge 42 --admin", "the user's own list")
        self.allows("gh pr create --title 'gh pr merge is off limits'")
        self.allows("git commit --allow-empty -m 'no git rebase here'")

    def test_read_rule_for_every_spelling_of_path(self):
        self.conf.write_text(f"read {self.repo}/.env\n")
        done = self.guard({"toolCall": {"name": "read_file", "args": {"Path": f"{self.repo}/.env"}}})
        self.assertEqual(json.loads(done.stdout)["decision"], "deny")

    def test_heredocs_that_only_look_like_scripts(self):
        for command in ["cat > n.md <<'EOF'\nEOF is the delimiter\ngit push\nEOF", "cat > n.md <<'EOF'\n  EOF\ngit push\nEOF",
                        "gh pr create --title 'fix bash hook' --body-file - <<'EOF'\nThen run:\ngit push\nEOF", "cat > n <<-EOF\n\tgit push\n\tEOF"]:
            with self.subTest(command):
                self.allows(command)

    def test_proven_pushes_go_through(self):
        self.prove()
        self.sh("git tag v1 && git tag v2")
        self.allows(f"cd -- {self.repo} && git push origin feat", cwd=self.top)
        self.allows("git push origin tag v1 tag v2")

    def test_settings_that_change_where_a_push_goes(self):
        self.sh("git rm -rq .ultrapowers && git commit -qm none && git switch -q main")
        self.blocks("git push -f -oci.skip origin", "do not force-push or delete main")
        self.blocks("git push origin +:", "do not force-push or delete main")
        self.blocks("git push --prune --all origin", "do not use --mirror or --prune")
        self.blocks("git -c remote.origin.push=+HEAD:refs/heads/main push origin", "can't tell what this pushes")
        self.sh("git switch -q feat && git config push.default matching")
        self.blocks("git push -f", "do not force-push or delete main")

    def test_how_bash_reads_heredocs(self):
        for command in ["bash >/dev/null 2>&1 <<'EOF'\ngit push\nEOF", "cat <<EOF\ndon't $(git push)\nEOF", "cat > n <<'==='\nit's\n===\ngit push",
                        "bash -c \"$(cat <<'EOF'\ngit push\nEOF\n)\"", "cat <<'A' <<'B'\nit's\nA\nhi\nB\ngit push"]:
            with self.subTest(command):
                self.blocks(command, "verify has not passed")
        for command in ["cat > n.md <<'==='\ngit push\n===", "cat <<'A' <<'B'\nhello\nA\ngit push\nB", "cat <<EOF\n\\$(git push) it's\nEOF",
                        "bash -c 'echo ok' > 'git push log.txt'", "bash -c 'grep -rn \"git push\" .' <<'EOF'\nit's\nEOF",
                        "bash ./build.sh && cat > n.md <<'EOF'\ngit push\nEOF", "sh -n ./build.sh && git commit --allow-empty -F - <<'EOF'\nThen run:\ngit push\nEOF"]:
            with self.subTest(command):
                self.allows(command)

    def test_more_wrappers(self):
        for command in ["coproc git push", "function f { git push; }; f", "function f { eval \"$(cat <<'EOF'\ngit push\nEOF\n)\"; }; f",
                        "git --config-env user.name=HOME push origin feat", "bash -c $'cd .\\ngit push'", "bash -euoc pipefail 'git push'", "bash -s x <<'EOF'\ngit push\nEOF"]:
            with self.subTest(command):
                self.blocks(command, "verify has not passed")
        for command in ["timeout 60 echo git push", "env -u A echo git push", "xargs -n 1 echo git push"]:
            with self.subTest(command):
                self.allows(command)
        self.sh("git init -q ../other && cd ../other && git remote add origin ../acme/app.git && git commit -q --allow-empty -m x")
        self.blocks(f"builtin cd {self.repo} && git push", "verify has not passed", cwd=self.top / "other")
        self.blocks(f"time {{ cd {self.repo}; git push; }}", "verify has not passed", cwd=self.top / "other")
        self.blocks(f"export GIT_DIR={self.repo}/.git; git push origin feat", "can't tell what this pushes", cwd=self.top / "other")

    def test_more_ways_to_move_a_branch(self):
        self.prove()
        self.sh("git tag v1 && git branch later")
        self.allows("git push -oci.skip origin feat")
        self.blocks("git update-ref refs/heads/feat later && git push origin feat", "three separate commands")
        self.blocks("git tag -af v1 -m moved later && git push -f --tags", "three separate commands")

    def test_private_rules_around_options(self):
        self.sh("mkdir docs '../my dir' && echo 1 > docs/a.md && touch .env '../my dir/x.dump' && git add docs && git commit -qm docs && git push -q origin feat")
        self.conf.write_text(f"run gh pr merge\nrun git reset --hard\nread {self.repo}/.env\nread {self.top}/my dir/*.dump\npush acme/app feat docs/*\n")
        for command in ["gh -R acme/app pr merge 42", "timeout 30 gh -R acme/app pr merge 42", "bash -c 'cat' < .env", "git reset --hard HEAD~1", "find . -name .env -execdir cat {} +", "fd .env -x cat",
                        f"git -C {self.repo} show HEAD:.env", f'cat "{self.top}/my dir/"*.dump', "git push origin --delete feat"]:
            with self.subTest(command):
                self.blocks(command, "This one is the user's to run")

    def test_prove_with_odd_folders(self):
        done = self.prove("proof")
        self.assertEqual(done.returncode, 4)
        self.assertIn("outside", done.stderr)
        self.sh("rmdir proof 2>/dev/null; mkdir -p .git/ultrapowers && printf '#!/bin/sh\\n' > .git/ultrapowers/verify && chmod +x .git/ultrapowers/verify")
        self.sh("rm .ultrapowers/verify && ln -s /nonexistent .ultrapowers/verify && git add -A && git commit -qm link")
        self.assertEqual(self.prove().returncode, 3)


class PrivateRules(Case):
    def test_push(self):
        self.prove()
        self.conf.write_text("# mine\npush acme/app main\npush acme/app refs/tags/v*\n")
        self.blocks("git push origin HEAD:main", "agents do not push main to acme/app")
        self.sh("git tag v1")
        self.blocks("git push origin v1", "refs/tags/v1")
        self.blocks("git push --tags", "refs/tags/v1")
        self.blocks("git push origin tag v1", "refs/tags/v1")
        self.blocks("git push origin v1:v1", "refs/tags/v1")
        self.blocks("git push origin :v1", "refs/tags/v1")
        self.blocks("git push --follow-tags", "refs/tags/v1")
        self.allows("git push origin feat")

    def test_push_with_paths(self):
        self.prove()
        self.conf.write_text("push acme/* main db/* a\n")
        self.blocks("git push origin feat:main", "when a changed")
        self.conf.write_text("push Acme/* main db/*\n")
        self.allows("git push origin feat:main")
        self.blocks("git commit -am x && git push origin feat:main", "separate command")

    def test_read(self):
        (self.repo / ".env").write_text("SECRET=1")
        self.conf.write_text(f"read {self.repo}/.env\nread *.dump\n")
        for command in ["cat .env", "cat ./.env | grep S", "source .env", "grep S < .env", "cp .env /tmp/x", "cat .e*", f"cat {self.repo}/.env", "cd .. && head app/.env", "pg_restore /x/y.dump",
                        "git show HEAD:./.env", "dd if=.env", "docker run --env-file=.env x", "sudo cat .env", 'X="$(cat .env)"']:
            with self.subTest(command):
                self.blocks(command, "agents do not open")
        for command in ["ls .env", "cat .env.example", "echo hi", "echo .env >> .gitignore", "git commit -m 'read .env'",
                        "find /x -name '*.dump'", "find /x \\( -name '*.dump' -o -name b \\) -print", "find /x '(' -name '*.dump' ')'", "grep -rn x --exclude='*.dump' --exclude=.env .", "git commit -m 'remove old.dump'"]:
            with self.subTest(command):
                self.allows(command)
        self.blocks("find . -name .env -exec cat {} +", "agents do not open")
        read = {"tool_name": "Read", "tool_input": {"file_path": f"{self.repo}/.env"}, "cwd": str(self.repo)}
        self.assertEqual(self.guard(read).returncode, 2)

    def test_run(self):
        self.conf.write_text("run manage\\.py migrate.*prod\nrun prod.*manage\\.py migrate\n")
        self.blocks("DJANGO_SETTINGS_MODULE=shop.prod python manage.py migrate", "the user's own list")
        self.blocks("export DJANGO_SETTINGS_MODULE=shop.prod; python manage.py migrate", "the user's own list")
        self.blocks("python manage.py migrate --settings=prod", "the user's own list")
        self.blocks("ssh box 'python manage.py migrate --settings=prod'", "the user's own list")
        self.blocks("DJANGO_SETTINGS_MODULE=shop.prod\npython manage.py migrate", "the user's own list")
        self.allows("python manage.py migrate --settings=dev")
        self.allows("python manage.py migrate; ls; cat prod.md")
        self.allows("git commit -m 'docs: manage.py migrate on prod'")


class Agents(Case):
    def test_each_payload_gets_the_answer_its_agent_obeys(self):
        cwd = str(self.repo)
        codex = self.guard({"tool_name": "Bash", "tool_input": {"command": "git push"}, "cwd": cwd, "hook_event_name": "PreToolUse"})
        self.assertEqual((codex.returncode, codex.stdout), (2, ""))
        grok = self.guard({"toolName": "run_terminal_command", "toolInput": {"command": "git push"}, "cwd": cwd})
        self.assertEqual((grok.returncode, json.loads(grok.stdout)["decision"]), (2, "deny"))
        agy = {"hookEventName": "PreToolUse", "toolCall": {"name": "run_command", "args": {"CommandLine": "git push", "Cwd": cwd}}}
        done = self.guard(agy)
        self.assertEqual((done.returncode, json.loads(done.stdout)["decision"]), (0, "deny"))
        agy["toolCall"]["args"]["CommandLine"] = "git status"
        self.assertEqual((self.guard(agy).returncode, self.guard(agy).stdout), (0, ""))

    def test_session_line_stays_silent_for_antigravity(self):
        """Antigravity logs an error for plain text here. Claude Code and Codex read it."""
        command = json.loads((ROOT / "hooks/hooks.json").read_text())["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        ask = lambda event: subprocess.run(["sh", "-c", command], input=json.dumps(event), capture_output=True, text=True)
        startup = ask({"hook_event_name": "SessionStart"}).stdout
        for route in ("load the ultrapowers-build skill", "ultrapowers-plan", "ultrapowers-review",
                      "ultrapowers-build/references/routing.md"):
            self.assertIn(route, startup)
        silent = ask({"conversationId": "x", "workspacePaths": []})
        self.assertEqual((silent.returncode, silent.stdout), (0, ""))

    def test_a_broken_event_only_stops_pushes(self):
        self.assertEqual(self.guard("not json: git push").returncode, 2)
        self.assertEqual(self.guard("not json").returncode, 0)
        self.assertEqual(self.guard({"tool_name": "Bash", "tool_input": {"command": 7}}).returncode, 0)


class Stages(Case):
    def setUp(self):
        super().setUp()
        self.git_env["PATH"] = str(self.top) + os.pathsep + os.environ["PATH"]
        cli = self.top / "orca"
        cli.write_text('''#!/usr/bin/env python3
import json, sys
from pathlib import Path
root = Path(__file__).parent
args = sys.argv[1:]
with (root / "calls").open("a") as log:
    print(json.dumps(args), file=log)
if args[1] == "installed":
    result = {"agents": [{"id": "codex"}, {"id": "claude"}]}
elif args[1] == "models":
    result = {"models": [{"id": "chosen", "efforts": [{"value": "high"}]}]}
elif args[1] == "list":
    result = {"worktrees": [{"id": "shared", "hostId": "local", "isMainWorktree": False,
              "path": str(root / "child"), "identity": {"key": "owned"},
              "orchestrationProvenance": {"taskId": "task"}}]}
elif args[1] == "worker-start":
    if (root / "interrupted").exists():
        sys.exit("interrupted")
    result = {"runId": "r", "dispatchId": "d", "workspace": "shared", "agent": "codex"}
elif "--full" in args:
    provider = None if (root / "unknown").exists() else {"id": "codex", "model": "chosen"}
    if (root / "wrong").exists():
        provider = {"id": "codex", "model": "other"}
    if (root / "low").exists():
        provider["effort"] = "low"
    result = {"projection": None if (root / "no-projection").exists() else {"provider": provider}}
else:
    state = "released" if (root / "released").exists() else "retained"
    result = {"stage": "settled", "terminalState": state, "workspace": "shared",
              "dispatchId": "d", "taskId": "task", "runId": "r"}
    if "next" in args:
        result.update(dispatchId="next", followUpOf="d")
    elif (root / "handoff").exists():
        result.pop("terminalState")
        result["handedOnTo"] = "next"
print(json.dumps({"ok": True, "result": result}))
''')
        cli.chmod(0o755)
        self.run_dir = Path(self.invoke("start"))
        self.brief = self.run_dir / "proof/brief.md"
        self.brief.write_text("Inspect the local diff without editing.")
        self.options = self.run_dir / "proof/options.json"
        self.options.write_text(json.dumps({"request": {"review": {"model": "chosen", "effort": "high"}}}))

    def invoke(self, *args, code=0):
        result = subprocess.run([PROVE.with_name("run"), *args], cwd=self.repo, capture_output=True,
                                text=True, env={**os.environ, **self.git_env})
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout.strip()

    def test_fresh_launch_resume_and_shared_checkout(self):
        stage = ("read", "review", "codex", "current", self.brief, self.options)
        self.assertIn("chosen", self.invoke(self.run_dir, "preview", *stage))
        self.invoke(self.run_dir, "launch", *stage)
        self.invoke(self.run_dir, "launch", *stage, code=1)
        calls = [json.loads(line) for line in (self.top / "calls").read_text().splitlines()]
        launch, = [call for call in calls if call[1] == "worker-start"]
        self.assertNotIn("--terminal", launch)
        self.assertIn("--keep-open", launch)
        for flag, value in [("--agent", "codex"), ("--effort", "high"), ("--model", "chosen")]:
            self.assertEqual(launch[launch.index(flag) + 1], value)
        state = json.loads((self.run_dir / "stages.json").read_text())["read"]
        self.assertEqual(state["observed"]["model"], "chosen")
        self.assertEqual(state["receipt"]["dispatchId"], "d")
        self.invoke(self.run_dir, "finish", code=1)
        (self.top / "released").touch()
        self.invoke(self.run_dir, "finish")
        self.assertTrue(self.repo.exists())

    def test_followup_retains_scratch_and_unknown_model(self):
        (self.top / "unknown").touch()
        self.invoke(self.run_dir, "launch", "plan", "plan", "codex", "current", self.brief)
        (self.top / "handoff").touch()
        self.invoke(self.run_dir, "finish", code=1)
        self.invoke(self.run_dir, "follow", "plan", "next")
        self.assertIn("next", self.invoke(self.run_dir, "finish", code=1))
        state = json.loads((self.run_dir / "stages.json").read_text())["plan"]
        self.assertFalse(state["observed"])
        self.assertEqual(state["receipt"]["dispatchId"], "d")
        self.assertTrue((self.run_dir / "scratch").exists())
        (self.top / "released").touch()
        self.invoke(self.run_dir, "finish")

    def test_interrupted_launch_reconciles_without_repeating(self):
        (self.top / "interrupted").touch()
        args = (self.run_dir, "launch", "plan", "plan", "codex", "current", self.brief)
        self.invoke(*args, code=1)
        self.invoke(*args, code=1)
        self.assertIn("reconcile", self.invoke(self.run_dir, "finish", code=1))
        self.invoke(self.run_dir, "resume", "plan", "d")
        (self.run_dir / "proof/plan.md").write_text("Draft ready")
        self.invoke(self.run_dir, "report", "plan", "drafted", "HEAD")
        self.assertIn("drafted", self.invoke(self.run_dir, "resume", "plan"))
        self.assertEqual((self.top / "calls").read_text().count("worker-start"), 1)

    def test_approved_revision_required(self):
        page = self.top / "page.md"
        page.write_text("Approved: no\n")
        self.invoke(self.run_dir, "approve", page, code=1)
        page.write_text("Approved: no\nApproved: 2026-12-31\n")
        self.invoke(self.run_dir, "approve", page, code=1)
        page.write_text("Approved: 2026-12-31\n")
        self.invoke(self.run_dir, "approve", page)
        self.options.write_text(json.dumps({"approval": str(page)}))
        other_run = self.invoke("start")
        self.invoke(other_run, "preview", "piece", "build", "codex", "HEAD", self.brief, self.options)
        args = (self.run_dir, "launch", "piece", "build", "codex", "HEAD", self.brief, self.options)
        page.write_text("Approved: 2026-12-31\nchanged scope")
        self.invoke(*args, code=1)
        self.invoke(other_run, *args[1:], code=1)
        self.assertNotIn("worker-start", (self.top / "calls").read_text() if (self.top / "calls").exists() else "")

    def test_changed_preview_needs_new_preview(self):
        args = ("read", "review", "codex", "current", self.brief, self.options)
        self.invoke(self.run_dir, "preview", *args)
        self.options.write_text("{}")
        self.invoke(self.run_dir, "launch", *args, code=1)
        self.assertNotIn("worker-start", (self.top / "calls").read_text())
        self.invoke(self.run_dir, "preview", *args)
        self.invoke(self.run_dir, "launch", *args)

    def test_model_mismatch_survives_missing_observation(self):
        (self.top / "wrong").touch()
        self.invoke(self.run_dir, "launch", "read", "review", "codex", "current", self.brief, self.options, code=1)
        (self.top / "wrong").unlink()
        (self.top / "unknown").touch()
        self.invoke(self.run_dir, "resume", "read", code=1)

    def test_confirmed_nonstart_can_finish(self):
        (self.top / "interrupted").touch()
        self.invoke(self.run_dir, "launch", "plan", "plan", "codex", "current", self.brief, code=1)
        self.invoke(self.run_dir, "nonstart", "plan", "Orca confirmed no task or workspace was allocated")
        (self.run_dir / "proof/plan.md").write_text("outdated")
        self.invoke(self.run_dir, "report", "plan", "passed", "HEAD", code=1)
        self.invoke(self.run_dir, "finish")
        self.assertFalse((self.run_dir / "scratch").exists())

    def test_incomplete_registration_cannot_report_success(self):
        self.invoke(self.run_dir, "launch", "read", "review", "codex", "HEAD", self.brief, code=1)
        state = self.run_dir / "run.json"
        records = json.loads(state.read_text())
        records["read"] = {"path": str(self.repo), "dispatch": "d"}
        state.write_text(json.dumps(records))
        self.invoke(self.run_dir, "resume", "read", code=1)

    def test_resume_with_worker_commit_keeps_unpushed_work(self):
        (self.top / "interrupted").touch()
        self.invoke(self.run_dir, "launch", "build", "build", "codex", "HEAD", self.brief, code=1)
        self.sh("git worktree add -b worker ../child HEAD")
        self.sh("git commit --allow-empty -qm worker", self.top / "child")
        self.invoke(self.run_dir, "resume", "build", "d")
        (self.top / "released").touch()
        self.invoke(self.run_dir, "finish", code=1)
        self.assertTrue((self.top / "child").exists())
        entry = json.loads((self.run_dir / "run.json").read_text())["build"]
        self.assertEqual(entry["commit"], self.sh("git rev-parse HEAD"))

    def test_selected_approval_and_windows_line_endings(self):
        page = self.top / "page.md"
        page.write_bytes(b"Approved: 2026-12-31\r\n")
        self.invoke(self.run_dir, "approve", page)
        other = self.top / "other.md"
        other.write_text("Approved: 2026-12-30\n")
        self.invoke(self.invoke("start"), "approve", other)
        self.options.write_text(json.dumps({"approval": str(other)}))
        result = self.invoke(self.run_dir, "preview", "piece", "build", "codex", "HEAD", self.brief, self.options)
        self.assertEqual(json.loads(result)["inputs"]["approval"]["page"], str(other))

    def test_effort_mismatch_and_missing_provider(self):
        args = ("review", "codex", "current", self.brief, self.options)
        (self.top / "low").touch()
        self.invoke(self.run_dir, "launch", "wrong", *args, code=1)
        (self.top / "no-projection").touch()
        result = self.invoke(self.run_dir, "launch", "unknown", *args)
        self.assertEqual(json.loads(result)["observed"], {})

    def test_settings_are_checked_before_saving(self):
        path = self.top / ".config/ultrapowers/agents.json"
        new = self.top / "new.json"

        def save(content, code=0):
            new.write_text(content)
            return self.invoke(self.run_dir, "settings", "codex", new, code=code)

        shown = json.loads(self.invoke(self.run_dir, "settings", "codex"))
        self.assertIsNone(shown["saved"])
        self.assertEqual(shown["now"]["build"], {"agent": "codex"})
        self.assertEqual(shown["now"]["test"], {"agent": "claude"})
        self.assertFalse(path.exists(), "showing the settings must not create the file")

        self.assertEqual(json.loads(save("{}"))["saved"], {})
        good = {"review": {"agent": "claude", "model": "chosen", "effort": "high"}}
        shown = json.loads(save(json.dumps(good)))
        self.assertEqual((shown["saved"], shown["now"]["review"]), (good, good["review"]))
        self.assertEqual(shown["now"]["plan"], {"agent": "codex"})
        before = path.read_bytes()
        for bad in ('{"review": {"agent": "missing"}}', '{"reviewer": {"agent": "claude"}}', '{"plan": {"model": "chosen"}}',
                    '{"plan": {"agent": "claude", "model": "gone"}}', '{"plan": "claude"}', "[]", "null", "{"):
            with self.subTest(bad=bad):
                save(bad, code=1)
                self.assertEqual(path.read_bytes(), before)
        self.assertEqual([item.name for item in path.parent.iterdir()], ["agents.json"])

    def test_settings_show_a_tester_that_would_pause(self):
        new = self.top / "new.json"
        new.write_text('{"test": {"agent": "codex"}}')
        shown = json.loads(self.invoke(self.run_dir, "settings", "codex", new))
        self.assertEqual(shown["saved"], {"test": {"agent": "codex"}})
        self.assertIn("unavailable", shown["now"]["test"]["pauses"])

    def test_settings_repair_a_broken_file_and_keep_a_symlink(self):
        path = self.top / ".config/ultrapowers/agents.json"
        path.parent.mkdir(parents=True)
        real = self.top / "dotfiles.json"
        real.write_text("{broken")
        path.symlink_to(real)
        self.invoke(self.run_dir, "settings", "codex", code=1)
        new = self.top / "new.json"
        new.write_text('{"build": {"agent": "claude"}}')
        self.invoke(self.run_dir, "settings", "codex", new)
        self.assertTrue(path.is_symlink())
        self.assertEqual(json.loads(real.read_text()), {"build": {"agent": "claude"}})


class Cleanup(Case):
    def workflow(self, *args, content=None, code=0):
        result = subprocess.run([PROVE.with_name("run"), *args], cwd=self.repo,
                                input=content, text=True, capture_output=True,
                                env={**os.environ, **self.git_env})
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout.strip()

    def test_review_keeps_evidence_and_other_runs(self):
        run = Path(self.workflow("start"))
        other = self.workflow("start")
        separate = Path(self.workflow(other, "add", "head", "HEAD"))
        trees = []
        for name, ref in [("base", "main"), ("head", "HEAD"), ("tester", "HEAD")]:
            trees.append(Path(self.workflow(run, "add", name, ref)))
            self.workflow(run, "put", name, "test case", content="reproduce")
        self.workflow(run, "put", "scratch", "probe.sh", content="probe")
        (run / "proof/report").write_text("results")
        self.workflow(run, "finish")
        self.workflow(run, "finish")
        self.assertTrue(all(not tree.exists() for tree in trees))
        self.assertFalse((run / "scratch").exists())
        self.assertEqual((run / "proof/report").read_text(), "results")
        self.assertEqual((run / "proof/tester/test case").read_text(), "reproduce")
        self.assertTrue(separate.exists())
        self.workflow(other, "finish")

    def test_pause_and_retry_keep_uncertain_work(self):
        run = self.workflow("start")
        base = Path(self.workflow(run, "add", "base", "main"))
        head = Path(self.workflow(run, "add", "head", "HEAD"))
        self.workflow(run, "finish", "base")
        self.assertFalse(base.exists())
        self.assertTrue(head.exists())
        self.workflow(run, "put", "scratch", "brief", content="keep")
        self.workflow(run, "put", "head", "helper", content="keep")
        self.workflow(run, "put", "head", "probe", content="first")
        (head / "probe").write_text("edited")
        self.assertIn("probe", self.workflow(run, "finish", code=1))
        self.assertEqual((head / "probe").read_text(), "edited")
        self.assertTrue((head / "helper").exists())
        self.assertTrue((Path(run) / "scratch/brief").exists())
        (head / "probe").unlink()
        (self.repo / ".git/info/exclude").write_text("uploads/\n")
        (head / "uploads").mkdir()
        (head / "uploads/file").write_text("saved")
        self.assertIn("uploads", self.workflow(run, "finish", code=1))
        self.assertTrue((head / "uploads/file").exists())
        self.assertTrue((head / "helper").exists())
        (head / "uploads/file").unlink()
        self.sh("git commit -qm unique --allow-empty", head)
        self.assertIn("commit", self.workflow(run, "finish", code=1))
        self.assertTrue(head.exists())

    def test_replacement_and_staged_test_survive(self):
        run = self.workflow("start")
        tree = Path(self.workflow(run, "add", "head", "HEAD"))
        self.workflow(run, "put", "head", "probe", content="saved")
        self.sh("git add probe", tree)
        self.workflow(run, "finish", code=1)
        self.assertEqual((tree / "probe").read_text(), "saved")
        self.sh("git restore --staged probe", tree)
        (tree / "probe").unlink()
        self.sh(f'git worktree remove "{tree}"')
        self.sh(f'git worktree add --detach "{tree}" HEAD')
        self.workflow(run, "finish", code=1)
        self.assertTrue(tree.exists())
        self.workflow(run, "put", "head", "probe2", content="new", code=1)
        self.assertFalse((tree / "probe2").exists())

    def test_rejects_existing_files_and_paths_outside_checkout(self):
        run = self.workflow("start")
        tree = Path(self.workflow(run, "add", "setup", "HEAD"))
        (tree / "link").symlink_to(self.repo)
        for target in ("a", "link/other", "../other", ".git", self.repo / "other"):
            self.workflow(run, "put", "setup", target, content="new", code=1)
        self.assertFalse((Path(run) / "proof/setup/a").exists())
        self.assertFalse((self.repo / "other").exists())
        self.assertEqual((tree / "a").read_text(), "1\n")
        self.workflow(run, "finish", code=1)
        self.assertTrue((tree / "link").is_symlink())

    def test_hidden_edit_survives(self):
        run = self.workflow("start")
        tree = Path(self.workflow(run, "add", "base", "HEAD"))
        self.sh("git update-index --assume-unchanged a", tree)
        (tree / "a").write_text("mine")
        self.workflow(run, "finish", code=1)
        self.assertEqual((tree / "a").read_text(), "mine")

    def test_failed_hook_retains_partial_checkout(self):
        hook = self.repo / ".git/hooks/post-checkout"
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        run = self.workflow("start")
        self.workflow(run, "add", "head", "HEAD", code=1)
        self.assertIn("incomplete", self.workflow(run, "finish", code=1))
        self.assertTrue((Path(run) / "trees/head").exists())

    def test_relocated_checkout_is_reported(self):
        run = self.workflow("start")
        tree = self.workflow(run, "add", "base", "HEAD")
        self.sh(f'git worktree move "{tree}" ../moved')
        self.assertIn("moved", self.workflow(run, "finish", code=1))
        self.assertTrue((self.top / "moved").exists())


class Prove(Case):
    def test_setup_check_is_read_only_even_on_a_dirty_checkout(self):
        self.sh("touch stray")
        done = self.prove("--check-setup")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn(str(self.repo / ".ultrapowers/verify"), done.stdout)
        self.assertEqual(list(self.look_back.parent.iterdir()), [self.look_back])
        self.blocks("git push", "verify has not passed")

    def test_setup_detects_missing_broken_and_local_verifiers(self):
        self.sh("git rm -rq .ultrapowers && git commit -qm none")
        verify = self.look_back.parent / "verify"
        self.assertEqual(self.prove("--check-setup").returncode, 3)
        verify.touch()
        self.assertEqual(self.prove("--check-setup").returncode, 3)
        verify.chmod(0o755)
        self.assertEqual(self.prove("--check-setup").returncode, 3)
        self.assertEqual(self.prove().returncode, 3)
        verify.write_text("#!/bin/sh\nexit 1\n")
        self.assertEqual(self.prove("--check-setup").returncode, 0)
        self.assertEqual(self.prove().returncode, 1)

    def test_failed_rerun_revokes_pass_until_next_success(self):
        self.sh("printf '#!/bin/sh\ntest ! -f ../outage\n' > .ultrapowers/verify && git commit -qam verify")
        self.assertEqual(self.prove().returncode, 0)
        self.allows("git push")

        outage = self.top / "outage"
        outage.touch()
        self.assertEqual(self.prove().returncode, 1)
        self.blocks("git push", "verify has not passed")

        outage.unlink()
        self.assertEqual(self.prove().returncode, 0)
        self.allows("git push")

    def test_fail_dirty_missing(self):
        self.sh("touch broken && git add broken && git commit -qm broken")
        done = self.prove()
        self.assertEqual(done.returncode, 1)
        self.assertIn("verify FAILED", done.stderr)
        self.blocks("git push")
        self.sh("git rm -q broken && git commit -qm fixed && touch stray")
        done = self.prove()
        self.assertEqual(done.returncode, 4)
        self.assertIn("stray", done.stderr)
        self.sh("git config status.showUntrackedFiles no")
        self.assertEqual(self.prove().returncode, 4)
        self.sh("rm stray && git rm -rq .ultrapowers && git commit -qm none")
        self.assertEqual(self.prove().returncode, 3)

    def test_refuses_until_the_look_back_is_written(self):
        self.look_back.unlink()
        for content in (None, "", "  \n"):
            if content is not None:
                self.look_back.write_text(content)
            done = self.prove()
            self.assertEqual(done.returncode, 3)
            self.assertIn(str(self.look_back), done.stderr)
            self.assertIn("/ultrapowers-setup", done.stderr)
            self.assertEqual(self.prove("--check-setup").returncode, 3)
            self.blocks("git push", "verify has not passed")
        self.look_back.write_text("1. Shop filter forgotten: #4, #9, #17\n")
        self.assertEqual(self.prove().returncode, 0)
        self.allows("git push")

    def test_verify_that_edits_files_does_not_count(self):
        self.sh("printf '#!/bin/sh\\necho x >> a\\n' > .ultrapowers/verify && git commit -qam v")
        self.assertEqual(self.prove().returncode, 5)
        self.blocks("git push")

    def test_a_server_left_running_does_not_hang_it(self):
        self.sh("printf '#!/bin/sh\\nsleep 20 &\\necho ok\\n' > .ultrapowers/verify && git commit -qam v")
        started = time.monotonic()
        self.assertEqual(self.prove().returncode, 0)
        self.assertLess(time.monotonic() - started, 10)

    def test_proof_folder(self):
        self.sh("printf '#!/bin/sh\\necho seen > \"$PROOF_DIR/shot.txt\"\\n' > .ultrapowers/verify && git commit -qam v")
        self.assertEqual(self.prove("../proof here").returncode, 0)
        self.assertEqual((self.top / "proof here/shot.txt").read_text(), "seen\n")


if __name__ == "__main__":
    unittest.main()
