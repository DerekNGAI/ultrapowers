#!/usr/bin/env python3
"""Stop an agent from pushing unproven work, or from doing what the user keeps for themselves.

Reads one PreToolUse event on stdin from Claude Code, Codex, Grok Build or Antigravity.
It catches honest mistakes. A script that pushes on its own still gets past it.

Private rules live in ~/.config/ultrapowers/guard.conf, because this repository is public:

    push <owner/repo> <branch or refs/tags/...> [<path> ...]   with paths: only when those files change
    read <path>
    run  <regular expression>                                  messages in git and gh commands don't count
"""
import fnmatch
import glob
import json
import os
import re
import shlex
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

PROVE = Path(__file__).resolve().parent.parent / "skills/ultrapowers-build/scripts/prove"
CONF = Path(os.environ.get("ULTRAPOWERS_GUARD_CONF", "~/.config/ultrapowers/guard.conf")).expanduser()

SHELLS = {"bash", "sh", "zsh", "dash"}
WRAPPERS = {"sudo", "env", "time", "timeout", "nohup", "exec", "command", "builtin", "coproc", "nice", "xargs", "setsid", "stdbuf", "flock", "watch", "ionice"}
KEYWORDS = {"then", "do", "else", "elif", "if", "while", "until", "!", "{", "function"}
MOVES_COMMITS = {"commit", "merge", "rebase", "cherry-pick", "revert", "am", "pull", "reset", "checkout", "switch", "update-ref"}
ONLY_NAMES = {"ls", "stat", "test", "[", "[[", "echo", "printf", "find", "fd", "du", "file"}  # these never open the files they name
ONLY_TALKS = {"echo", "printf", "grep", "rg"}  # these mention commands without running them

ASSIGNMENT = re.compile(r"[A-Za-z_]\w*=")
OPERATOR = re.compile(r"[ \t\r]+|\n|&>>?|<<<|<<-?|[<>]\(|<>|[<>]&|>>|>\||[<>]|[;&|]+|[()]")
BACKTICKS = re.compile(r"(?:\\.|[^`\\])*", re.S)
PLAIN = {  # characters with no special meaning: outside quotes, in each kind of quote, in a heredoc
    "": re.compile(r"[^\s\\'\"`$;&|()<>]+"),
    "'": re.compile(r"[^']+"),
    "$'": re.compile(r"[^'\\]+"),
    '"': re.compile(r'[^"\\`$]+'),
    "<<": re.compile(r"[^\\`$]+"),
}
MARK = "\ue000"  # stands where a $(...) was
UNKNOWN = re.compile(f"[$*{MARK}]")


class Blocked(Exception):
    pass


def reserved(what, command):
    return Blocked(
        f"Blocked: {what}. This one is the user's to run, so do not look for another way. "
        f"Show them the command:\n  {command.strip()}"
    )


def git(folder, *args):
    done = subprocess.run(["git", "-C", folder, *args], capture_output=True, text=True, timeout=10)
    return done.stdout.strip() if done.returncode == 0 else ""


def common_dir(folder):
    """The .git folder that all worktrees of a repository share, or "" when there is none."""
    return git(folder, "rev-parse", "--path-format=absolute", "--git-common-dir") if folder else ""


# --- reading a shell line ---


def lex(text, i=0, closer="", quote=""):
    """Split shell text into lines of [kind, value], up to its closer. Return them, and where that was.

    word: one word of a command.  file: what it reads from or writes to.  doc: text it is fed (<< or <<<).
    run: the inside of a $(...), which leaves a MARK in its word.  op: the end of a command.
    """
    lines, docs, kind, word, start, depth = [[]], [], "word", None, i, 0
    while i < len(text):
        char, after = text[i], text[i + 1 : i + 2]
        if char + after == "\\\n" and "'" not in quote:  # the line goes on
            i += 2
            continue
        if char == "#" and not quote and word is None:
            i = text.index("\n", i)
            continue
        operator = not quote and OPERATOR.match(text, i)
        if operator:
            operator = operator[0]
            if word is not None:
                value = "".join(word)
                if kind.startswith("<<"):
                    lines[-1].append(["doc", ""])
                    docs.append((lines[-1][-1], kind, value, text[start:i] != value))
                elif not (value.isdigit() and operator[0] in "<>"):  # the 2 in 2>&1
                    lines[-1].append([kind, value])
                kind, word = "word", None
            if operator == ")" and closer and not depth:
                return lines, i
            i += len(operator)
            if operator == "<<<":
                kind = "doc"
            elif operator.startswith("<<"):
                kind = operator
            elif operator[-1] != "(" and set(operator) & set("<>"):
                kind = "file"
            elif not operator.isspace():
                depth += (operator[-1] == "(") - (operator == ")")
                lines[-1].append(["op", operator[-1]])
            elif operator == "\n":
                for doc, arrows, name, quoted in docs:
                    end = re.compile(("^\t*" if arrows == "<<-" else "^") + re.escape(name) + r"(?=[\n)])", re.M).search(text, i)
                    if end:
                        doc[1], i = text[i : end.start()], end.end() + (text[end.end()] == "\n")
                        if not quoted:  # the shell still runs the $(...) in it
                            lines[-1] += lex(doc[1], quote="<<")[0][0]
                lines[-1].append(["op", "\n"])
                lines.append([])
                docs = []
            continue
        if word is None:
            word, start = [], i
        plain = PLAIN[quote].match(text, i)
        if plain:
            word.append(plain[0])
            i = plain.end()
        elif char == "\\":
            if quote == "$'":
                after = {"n": "\n", "t": "\t"}.get(after, after)
            elif quote and after not in '$`"\\':
                after = char + after
            word.append(after)
            i += 2
        elif quote and char == quote[-1]:
            quote = ""
            i += 1
        elif char == "`" or char + after == "$(":
            if char == "`":
                end = BACKTICKS.match(text, i + 1).end()
                inside = re.sub(r"\\([`$\\])", r"\1", text[i + 1 : end])
            else:
                end = lex(text, i + 2, ")")[1]
                inside = text[i + 2 : end]
            lines[-1].append(["run", inside])
            word.append(MARK)
            i = end + 1
        elif not quote and (char in "'\"" or char + after == "$'"):
            quote = char if char != "$" else "$'"
            i += len(quote)
        else:
            word.append(char)
            i += 1
    if closer or quote not in ("", "<<"):
        raise ValueError("a quote or bracket is never closed")
    return lines, i


def commands(text, cwd):
    """Yield (words, files, folder, text) for every simple command, following cd."""
    folders = [cwd]
    for line in lex(text + "\n")[0]:
        docs = [value for kind, value in line if kind == "doc"]
        now = defaultdict(list)
        for kind, value in line:
            if kind != "op":
                now[kind].append(value)
                continue
            yield from expand(now["word"], now["file"], now["run"], docs, folders)
            now.clear()
            if value == "(":
                folders.append(folders[-1])
            elif value == ")" and len(folders) > 1:
                folders.pop()


def expand(words, files, runs, docs, folders):
    """Look inside one command for the ones it runs. docs is all the text fed to anything on its line."""
    for script in runs:
        yield from commands(script, folders[-1])
    text, before = " ".join(words), words
    wrapped = False
    while words and (words[0] in KEYWORDS or ASSIGNMENT.match(words[0]) or os.path.basename(words[0]) in WRAPPERS or wrapped and words[0].startswith("-")):
        wrapped = wrapped or os.path.basename(words[0]) in WRAPPERS
        words = words[2 if words[0] == "function" else 1 :]
    inner = [i for i, word in enumerate(words) if os.path.basename(word) in SHELLS | ONLY_TALKS | {"git", "gh"}]
    if wrapped and inner:  # skips the 60 in timeout 60, the dev in sudo -u dev
        words = words[inner[0] :]
    dropped = before[: len(before) - len(words)]
    folder = None if any(word.startswith(("GIT_DIR=", "-C", "--chdir")) for word in dropped) else folders[-1]
    name = os.path.basename(words[0]) if words else ""
    if name in ("cd", "pushd", "popd"):
        targets = [word for word in words[1:] if word == "-" or not word.startswith("-")]
        folders[-1] = None if name == "popd" else enter(folder, targets[0] if targets else "~")
        return
    scripts = []
    if name in SHELLS:
        scripts = shell_scripts(words[1:], docs)
    elif name == "eval":
        scripts = [" ".join(words[1:])]
    if any(MARK in script for script in scripts):  # bash -c "$(cat <<'EOF' ...)"
        scripts = scripts + [value for script in runs for line in lex(script + "\n")[0] for kind, value in line if kind == "doc"]
    for script in scripts:
        yield from commands(script, folder)
    if scripts:  # its files still count
        words, text = words[:1], ""
    if text or files:
        yield words, files, folder, text


def shell_scripts(arguments, docs):
    """What a shell runs: the text after -c, or what it is fed. A script file stays out of sight."""
    letters, operand, rest = "", "", iter(arguments)
    for word in rest:
        if not word.startswith(("-", "+")):
            operand = word
            break
        if not word.startswith("--"):
            letters += word
            if "o" in word.lower():  # -eo pipefail
                next(rest, "")
    if "c" in letters:
        return [operand]
    return docs if "s" in letters or operand in ("", "/dev/stdin") else []


def enter(folder, target):
    """Return the folder after cd, or None when the line does not say."""
    target = os.path.expandvars(os.path.expanduser(target))
    if target == "-" or UNKNOWN.search(target) or not (folder or os.path.isabs(target)):
        return None
    return os.path.join(folder or "/", target)


def git_call(words, folder):
    """Split a git or gh command into its folder, subcommand and arguments."""
    i = 1
    while i < len(words) and words[i].startswith("-"):
        option, _, value = words[i].partition("=")
        if option in ("-C", "-c", "-R", "--repo", "--git-dir", "--work-tree", "--namespace", "--config-env") and not value:
            i += 1
            value = words[i] if i < len(words) else ""
        if option in ("-C", "--git-dir"):
            folder = enter(folder, value)
        elif option in ("-c", "--config-env") and value.lower().startswith(("push.", "remote.", "branch.", "url.")):
            folder = None  # it can change where a push goes
        i += 1
    return folder, words[i] if i < len(words) else "", words[i + 1 :]


# --- the rules ---


def check_push(folder, arguments, command, rules, moved):
    unclear = Blocked("Blocked: I can't tell what this pushes. Write the folder and the names out: git -C /full/path push origin my-branch")
    state = common_dir(folder)
    if not state:
        raise unclear
    flags, names, repo = set(), [], ""
    rest = iter(arguments)
    for word in rest:
        if word in ("-o", "--push-option", "--receive-pack", "--exec"):
            next(rest, None)
        elif word.startswith("--repo"):
            repo = word.partition("=")[2] or next(rest, "")
        elif word.startswith("--"):
            flags.add(word.split("=")[0])
        elif word.startswith("-") and not word.startswith("-o"):
            flags |= {{"f": "--force", "d": "--delete", "n": "--dry-run"}.get(letter, letter) for letter in word[1:]}
        elif not word.startswith("-"):
            names.append(word)
    if "--dry-run" in flags and "--no-dry-run" not in flags:
        return
    if flags & {"--mirror", "--prune"}:
        raise reserved("agents do not use --mirror or --prune, which delete branches on the other side", command)
    moved = "" in moved or state in moved

    branch = git(folder, "symbolic-ref", "--short", "-q", "HEAD")
    remote = names[0] if names else (
        repo or git(folder, "config", f"branch.{branch}.pushRemote") or git(folder, "config", "remote.pushDefault")
        or git(folder, "config", f"branch.{branch}.remote") or "origin")
    force = bool(flags & {"--force", "--force-with-lease"})
    specs = refspecs(folder, names[1:], flags, branch, remote)
    if any(UNKNOWN.search(name) for name in [remote, *specs]):
        raise unclear
    pushes = []  # (source, or "" for a delete; destination; forced)
    for spec in specs:
        source, colon, target = spec.lstrip("+").partition(":")
        target = target if colon else (branch if source in ("HEAD", "@") else source)
        source = "" if "--delete" in flags else source
        target = re.sub(r"^tags/", "refs/tags/", re.sub(r"^(refs/)?heads/", "", target))
        named = source or target
        if not target.startswith("refs/") and git(folder, "tag", "-l", named) and not git(folder, "branch", "--list", named):
            target = f"refs/tags/{target}"
        pushes.append((source, target, force or spec.startswith("+")))

    url = git(folder, "remote", "get-url", "--push", remote) or remote
    slug = "/".join(re.split(r"[/:]", url.rstrip("/").removesuffix(".git"))[-2:])
    for source, target, forced in pushes:
        if target in ("main", "master") and (forced or not source):
            raise reserved(f"agents do not force-push or delete {target}", command)
        for repo, ref, *paths in rules:
            if not (fnmatch.fnmatch(slug.lower(), repo.lower()) and fnmatch.fnmatch(target, ref)):
                continue
            about = ""
            if paths and source and moved:
                raise Blocked("Blocked: commit first, then push in a separate command, so I can see what changed.")
            if paths and source and git(folder, "rev-parse", "-q", "--verify", f"{remote}/{target}"):
                changed = git(folder, "diff", "--name-only", "-z", f"{remote}/{target}", source).split("\0")
                hits = [file for file in changed if any(fnmatch.fnmatch(file, path) for path in paths)]
                if not hits:
                    continue
                about = f" when {', '.join(hits[:3])} changed"
            raise reserved(f"agents do not push {target} to {slug}{about}", command)

    state = Path(state, "ultrapowers")
    for source, target, _ in pushes:
        if not source:
            continue
        commit = git(folder, "rev-parse", "--short", f"{source}^{{commit}}")
        has_verify = (state / "verify").exists() or git(folder, "rev-parse", "-q", "--verify", f"{commit or 'HEAD'}:.ultrapowers/verify")
        if not has_verify:
            continue
        if moved or not commit:
            what = "this line changes commits and pushes them" if moved else f"there is no commit called {source} yet"
            raise Blocked(f"Blocked: {what}, so verify can't have run on what gets pushed. Commit first, run {PROVE}, then push, as three separate commands.")
        if not git(folder, "rev-list", "-1", commit, "--not", f"--remotes={remote}"):
            continue  # the remote already has it
        if not (state / "passed" / git(folder, "rev-parse", f"{commit}^{{tree}}")).exists():
            raise Blocked(f"Blocked: verify has not passed on commit {commit}. With that commit checked out, run {PROVE} as its own command, fix what fails, then push again.")


def refspecs(folder, specs, flags, branch, remote):
    """Spell out what git push would send, including what it adds by default."""
    words = iter(specs)
    specs = [f"refs/tags/{next(words, '')}" if word == "tag" else word for word in words]
    if not specs and not flags & {"--tags", "--all", "--branches"}:
        usual = git(folder, "rev-parse", "--abbrev-ref", "@{push}")
        usual = usual.removeprefix(f"{remote}/") if usual.startswith(f"{remote}/") else branch
        matching = git(folder, "config", "push.default") == "matching"
        specs = git(folder, "config", "--get-all", f"remote.{remote}.push").split() or [":" if matching else f"HEAD:{usual}"]
    if flags & {"--all", "--branches"} or {":", "+:"} & set(specs):
        plus = "+" if "+:" in specs else ""
        heads = git(folder, "for-each-ref", "--format=%(refname)", "refs/heads").split()
        specs = [spec for spec in specs if spec not in (":", "+:")] + [plus + head for head in heads]
    if flags & {"--tags", "--follow-tags"}:
        specs += git(folder, "for-each-ref", "--format=%(refname)", "refs/tags").split()
    return specs


def check_read(word, folder, patterns):
    if not patterns or "\n" in word or word.startswith(("--exclude", "--ignore")):
        return
    for part in {word, *re.split(r"[:=]", word)}:  # HEAD:.env, --env-file=.env
        path = os.path.join(folder or "", os.path.expandvars(os.path.expanduser(part)))
        found = glob.glob(path) if re.search(r"[*?[]", part) else []
        if not re.search(r"\s", part) or os.path.exists(path):  # otherwise a sentence, not a file
            found.append(path)
        for file in found:
            if any(fnmatch.fnmatch(os.path.normpath(file), os.path.expanduser(pattern)) for pattern in patterns):
                raise reserved(f"agents do not open {os.path.basename(file)}", word)


def check(event):
    rules = {"push": [], "read": [], "run": []}
    for line in CONF.read_text().splitlines() if CONF.exists() else []:
        kind, _, value = line.strip().partition(" ")
        if kind in rules and value.strip():
            rules[kind].append(value.split() if kind == "push" else value.strip())

    call = event.get("toolCall")
    given = (call.get("args") if call else event.get("tool_input") or event.get("toolInput")) or {}
    folder = given.get("Cwd") or given.get("workdir") or event.get("cwd") or os.getcwd()
    os.environ["PWD"] = folder
    for key, value in given.items():
        if key.lower() in ("file_path", "target_file", "path", "absolutepath") and isinstance(value, str):
            check_read(value, folder, rules["read"])

    command = given.get("command") or given.get("CommandLine") or ""
    if isinstance(command, list):
        command = shlex.join(command)
    if "push" not in command and not (rules["read"] or rules["run"]):
        return
    moved, settings = set(), []
    for words, files, where, text in commands(command, folder):
        name = os.path.basename(words[0]) if words else ""
        if name in ("git", "gh"):
            where, verb, arguments = git_call(words, where)
            words = [name, verb, *arguments]
            text = " ".join(word for word in words if not re.search(r"\s", word))  # leaves out messages
        if name == "git" and verb == "push":
            elsewhere = any("GIT_DIR=" in setting for setting in settings)
            check_push(None if elsewhere else where, arguments, command, rules["push"], moved)
        elif name == "git" and (verb in MOVES_COMMITS or verb in ("branch", "tag") and re.search(r"(^| )(--force|-\w*[fMC]\w*)( |$)", text)):
            moved.add(common_dir(where))
        if name in ("", "export"):  # A=1 on its own line counts for the commands after it
            settings.append(text)
        elif name not in ONLY_TALKS and any(re.search(pattern, "; ".join([*settings, text])) for pattern in rules["run"]):
            raise reserved("this command is on the user's own list", command)
        runs_another = {"-exec", "-execdir", "-ok", "-okdir", "-x", "-X", "--exec", "--exec-batch"} & set(words)
        for word in files if name in ONLY_NAMES and not runs_another else words[1:] + files:
            check_read(word, where, rules["read"])


def main():
    raw, event = sys.stdin.read(), {}
    try:
        event = json.loads(raw)
        check(event)
    except Blocked as blocked:
        why = str(blocked)
    except Exception as problem:  # never let a broken guard wave a push through
        if not re.search(r"\bgit\b.*\bpush\b", raw.replace("\\n", " "), re.S):
            return 0
        why = f"Blocked: the guard could not read this push ({type(problem).__name__}: {problem}). Ask the user."
    else:
        return 0
    if "toolCall" in event or "toolName" in event:
        print(json.dumps({"decision": "deny", "reason": why}))
    if "toolCall" in event:
        return 0  # Antigravity treats any other exit code as a broken hook and lets the call through
    print(why, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
