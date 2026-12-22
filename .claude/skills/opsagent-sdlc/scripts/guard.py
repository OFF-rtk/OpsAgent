"""PreToolUse guard for OpsAgent's agent sessions (core/constitution.md, Article X).

Claude Code passes each Bash or PowerShell call as JSON on stdin before running it. Exit code 2 blocks the call and
shows stderr to the agent; exit code 0 lets it through. hooks/hooks.json runs this file through guard.sh, which skips
Python for commands that no rule here covers. A new git rule needs a word in that filter too.

How it decides:
  1. `Shell` splits the text into commands, so text inside quotes, heredocs and comments is not taken for a command,
     and commands inside `$(...)`, `bash -c "..."` and the like are found.
  2. `check_git`, `check_gh` and `check_web` look at each git, gh or curl command.
  3. For gh, only known reads pass freely. Anything else counts as a write and must be made as OFF-rtk-bot.
  4. When the part that matters is hidden in a variable or a file, the command is blocked, not guessed.
  5. A command that uses the bot's login passes only if gh really has that login (`bot_signed_in`).

Limits: it reads command text. A script file, a gh alias or a deliberate disguise gets past it. It catches mistakes;
the required approval on `main` (D-084) is the real protection.
"""
import json
import os
import re
import sys

BOT = "OFF-rtk-bot"
LIVE = "\0"  # stands for a `$variable` or `$(command)` the shell fills in later, so the guard cannot know its text

RULES = {
    "merge": ("Agents never merge (CLAUDE.md, hard rules).",
              "Mark the PR ready, request OFF-rtk's review and move the card to QA. The developer merges."),
    "approve": ("Only the developer approves (D-084, D-085).",
                "Request OFF-rtk's review. To comment on a PR, use `gh pr review --comment` or `gh pr comment`."),
    "main": ("Nothing reaches `main` except a pull request (D-084).",
             "Push a feature branch and name it: "
             "git push git@github-offrtk-bot:OFF-rtk/OpsAgent.git HEAD:refs/heads/<issue>-<slug>"),
    "force": ("Pushed history is never rewritten (CLAUDE.md, hard rules).",
              "Add a new commit and push normally. If the branch has moved on, fetch it and merge it in."),
    "delete-branch": ("Agents do not delete pushed branches (sdlc.md, GitHub permissions).",
                      "Leave the branch, or give the developer the command to run."),
    "history": ("Pushed history is never rewritten (CLAUDE.md, hard rules). Pushes go to the bot's address, so git "
                "keeps no local record of which commits are already on GitHub: the guard treats all of them as pushed.",
                "Make a new commit, undo with `git revert`, or bring in changes with `git merge`."),
    "git-identity": ("Agents leave the git identity unchanged (sdlc.md, Identities). Worktrees share one config file, so "
                     "this would also change the developer's identity in the main folder.",
                     "Give the identity with the commit: git -c user.name=\"OFF-rtk-bot\" "
                     "-c user.email=\"371787375+OFF-rtk-bot@users.noreply.github.com\" commit ..."),
    "signed-out": ("Every GitHub write is made as OFF-rtk-bot (D-085). Without a login for the bot, gh ignores the empty "
                   "token and acts as the developer.",
                   "Stop and ask the developer to sign the bot in with `gh auth login`, then make OFF-rtk the active "
                   "account again with `gh auth switch --user OFF-rtk`."),
    "settings": ("Agents never change repository settings, visibility, protection, secrets or collaborators, and "
                 "never create repositories (CLAUDE.md, hard rules).",
                 "Give the developer the exact command or the settings page, and why it is needed."),
    "identity": ("Every GitHub write is made as OFF-rtk-bot, with no exceptions (D-085).",
                 "Bash: GH_TOKEN=$(gh auth token --user OFF-rtk-bot) gh ...  "
                 "PowerShell: $env:GH_TOKEN = gh auth token --user OFF-rtk-bot; gh ...  "
                 "Push: git push git@github-offrtk-bot:OFF-rtk/OpsAgent.git HEAD:refs/heads/<issue>-<slug>"),
    "unreadable": ("The guard must be able to read what a GitHub command does (constitution, Article X).",
                   "Write the subcommand, address, branch or query out in the command itself, not in a variable, "
                   "a function's \"$@\" or a file."),
}


class Block:
    def __init__(self, rule, what):
        self.rule, self.what = rule, what.replace(LIVE, "$")

    def __str__(self):
        why, instead = RULES[self.rule]
        return f"Blocked by the opsagent-sdlc guard: {self.what}\nRule: {why}\nInstead: {instead}"


# --- 1. Splitting command text into commands --------------------------------------------------------------------------

class Word:
    def __init__(self, text, raw):
        self.text, self.raw = text, raw  # raw keeps the quotes and `$(...)` as typed


class Command(list):
    """The words of one command, and the heredoc it is fed, if any."""
    stdin = ""


class Shell:
    """A small reader for Bash and PowerShell text. `commands` fills up with every command found, nested ones too."""

    def __init__(self, text, powershell):
        self.s, self.i, self.ps, self.commands = text.replace("\r\n", "\n"), 0, powershell, []
        self.escape = "`" if powershell else "\\"

    def read(self, closing=None):
        """Read commands up to the closing bracket, or to the end of the text."""
        s = self.s
        words, word, begin, skip, heredocs = Command(), None, 0, False, []

        def end_word():
            nonlocal word, skip
            if word is not None:
                if not skip:  # the target of a redirect is not an argument
                    words.append(Word(word, s[begin:self.i]))
                word, skip = None, False

        def end_command():
            nonlocal words, skip
            end_word()
            skip = False
            if words:
                self.commands.append(words)
            words = Command()

        while self.i < len(s):
            c, following = s[self.i], s[self.i + 1:self.i + 2]
            if word is None:
                begin = self.i
            if c == closing:
                end_command()
                self.i += 1
                return self.commands
            if c == self.escape:
                if following != "\n":  # escape + newline continues the line
                    word = (word or "") + following
                self.i += 2
            elif c == "\n":
                end_command()
                self.i += 1
                for heredoc in heredocs:
                    self.heredoc(*heredoc)
                heredocs = []
            elif c.isspace() or (self.ps and c == ","):  # PowerShell lists: 'pr','merge'
                end_word()
                self.i += 1
            elif c == "#" and word is None:
                self.i = (s.find("\n", self.i) + 1 or len(s) + 1) - 1
            elif self.ps and word is None and c == "@" and following in ("'", '"'):
                word = self.here_string(following)
            elif c in "'\"":
                word = (word or "") + self.quoted(c)
            elif c == "$" and following == "'" and not self.ps:
                self.i += 1
                word = (word or "") + self.quoted("'", escapes=True)
            elif c == "$":
                word = (word or "") + self.dollar()
            elif c == "`":
                word = (word or "") + self.backtick()
            elif c == "(" and self.ps:
                self.i += 1
                self.read(")")
                word = (word or "") + LIVE
            elif c == "(":
                end_command()
                self.i += 1
                self.read(")")
            elif c in ");|&" or (c in "{}" and (word is None or c == "}" and "{" not in word)):
                end_command()
                self.i += 1
            elif c in "<>":
                if word is not None and word.isdigit():  # the 2 of `2>file`
                    word = None
                end_word()
                heredoc = None if self.ps else re.compile(r"<<(-?)(?!<)[ \t]*(['\"\\]?)([\w.-]+)\2?").match(s, self.i)
                if heredoc:
                    heredocs.append((heredoc[3], not heredoc[2], words))
                    self.i = heredoc.end()
                else:
                    redirect = re.compile(r"[<>]+\|?(&[\d-]+)?&?").match(s, self.i)
                    skip = not redirect[1]
                    self.i = redirect.end()
            elif self.ps and c == "=" and not words and word and word[0] == LIVE:  # $x=value without spaces
                end_word()
                words.append(Word("=", "="))
                self.i += 1
            else:
                splat = self.ps and c == "@" and word is None  # `gh @arguments`
                word = (word or "") + (LIVE if splat else c)
                self.i += 1
        end_command()
        return self.commands

    def quoted(self, quote, escapes=False):
        self.i += 1
        out = ""
        while self.i < len(self.s):
            c, following = self.s[self.i], self.s[self.i + 1:self.i + 2]
            if c == quote and not (self.ps and following == quote):
                self.i += 1
                break
            if c == quote:  # PowerShell writes a quote inside quotes twice
                out += c
                self.i += 2
            elif c == self.escape and (escapes or quote == '"' and (self.ps or following in '$`"\\\n')):
                out += following.strip("\n")
                self.i += 2
            elif c == "$" and quote == '"':
                out += self.dollar()
            elif c == "`" and quote == '"':
                out += self.backtick()
            else:
                out += c
                self.i += 1
        return out

    def dollar(self):
        following = self.s[self.i + 1:self.i + 2]
        self.i += 1
        if following == "(":
            self.i += 1
            self.read(")")
        elif not re.match(r"[\w{@*#?!$-]", following):
            return "$"
        return LIVE

    def backtick(self):
        end = re.compile(r"(?:\\.|[^`\\])*", re.S).match(self.s, self.i + 1).end()
        self.commands += Shell(self.s[self.i + 1:end], self.ps).read()
        self.i = end + 1
        return LIVE

    def here_string(self, quote):
        end = self.s.find(f"\n{quote}@", self.i)
        end = len(self.s) if end < 0 else end
        body = self.s[self.i + 2:end]
        if quote == '"':
            self.substitutions(body)
        self.i = end + 3
        return body.replace("$", LIVE) if quote == '"' else body

    def heredoc(self, delimiter, live, command):
        end = re.compile(rf"^\t*{re.escape(delimiter)}$", re.M).search(self.s, self.i)
        if not end:  # not a heredoc after all, such as `1 << 2`: keep reading commands
            return
        command.stdin = self.s[self.i:end.start()]
        if live:
            self.substitutions(command.stdin)
        self.i = end.end()

    def substitutions(self, body):
        """Text the shell fills in is not a command, but a `$(...)` inside it runs."""
        inner = Shell(body, self.ps)
        while inner.i < len(body):
            if body[inner.i] == inner.escape:
                inner.i += 2
            elif body[inner.i] == "$":
                inner.dollar()
            elif body[inner.i] == "`":
                inner.backtick()
            else:
                inner.i += 1
        self.commands += inner.commands


# --- 2. Finding git, gh and curl, and who gh runs as -------------------------------------------------------------------

BOT_LOGIN = re.compile(rf"gh auth token (--user|-u)[ =]{BOT}", re.I)
BOT_TOKEN = re.compile(rf"[\"$(\s]*{BOT_LOGIN.pattern}( 2>/dev/null)?[\s)\"]*", re.I)
KEYWORDS = {"if", "then", "elif", "else", "while", "until", "do", "!", "time", "command", "exec", "builtin", "nohup",
            "sudo"}
LAUNCHERS = {"env", "xargs", "timeout", "nice", "stdbuf", "winpty", "find", "start", "start-process", "parallel"}
SHELLS = {"bash": False, "sh": False, "zsh": False, "dash": False, "gitbash": False, "eval": False, "cmd": False,
          "powershell": True, "pwsh": True, "iex": True, "invoke-expression": True}  # True: PowerShell text
WEB = {"curl", "wget", "invoke-restmethod", "irm", "invoke-webrequest", "iwr"}


def program(word):
    name = word.text.replace("\\", "/").rsplit("/", 1)[-1].lower()
    return re.sub(r"\.(exe|cmd|bat)$", "", name)


def is_bot(value):
    return bool(BOT_TOKEN.fullmatch(value))


def check(text, powershell=False, bot=False):
    """The Block for this command text, or None. `bot`: GH_TOKEN already holds the bot's login."""
    for words in Shell(text, powershell).read():
        block, bot = check_command(words, powershell, bot)
        if block:
            return block
    return None


def check_command(words, powershell, exported):
    """Returns (Block or None, whether GH_TOKEN is the bot's for the commands after this one)."""
    stdin, words, bot = words.stdin, list(words), exported
    if powershell and len(words) > 1 and words[1].text == "=":  # $x = command
        if words[0].text.lower() == LIVE + "env:gh_token":
            exported = is_bot(" ".join(w.raw for w in words[2:]))
        words = words[2:]
    while words:
        assignment = not powershell and re.match(r"(\w+)=", words[0].text)
        if assignment and assignment[1] == "GH_TOKEN":
            bot = is_bot(words[0].raw.partition("=")[2])
        elif not assignment and words[0].text.lower() not in KEYWORDS:
            break
        words = words[1:]
    if not words:
        return None, exported

    name, args = program(words[0]), [w.text for w in words[1:]]
    if name == "export":
        for word in words[1:]:
            if word.text.startswith("GH_TOKEN="):
                exported = is_bot(word.raw.partition("=")[2])
    elif name in ("unset", "remove-item") and re.search(r"\bGH_TOKEN\b", " ".join(args), re.I):
        exported = False
    elif name in LAUNCHERS:
        for n, word in enumerate(words[1:], 1):
            if word.text.startswith("GH_TOKEN="):
                bot = is_bot(word.raw.partition("=")[2])
            if program(word) in {"git", "gh", *SHELLS, *WEB}:
                return check_command(Command(words[n:]), powershell, bot)[0], exported
    elif name in SHELLS:
        start = next((n + 1 for n, a in enumerate(args) if re.fullmatch(r"-[a-z]*c|-c\w*|/[ck]", a, re.I)), 0)
        script = " ".join(args[start:]) + "\n" + stdin
        return check(script.replace(LIVE, "$"), SHELLS[name], bot), exported
    elif name == "git":
        return check_git(args), exported
    elif name == "gh":
        return check_gh(args, bot), exported
    elif name in WEB:
        return check_web(name, args), exported
    return None, exported


def split(args, valued=()):
    """Options and positional arguments. An option in `valued` takes the next word as its value."""
    options, positional, rest = [], [], iter(args)
    for arg in rest:
        if arg == "--":
            positional += rest
        elif arg.startswith("-") and len(arg) > 1:
            options.append(arg)
            if arg in valued:
                next(rest, None)
        else:
            positional.append(arg)
    return options, positional


def has(options, long, letter=None, valued_letters=" "):
    """Whether an option was given in full, shortened (`--forc`) or inside a group of letters (`-uf`)."""
    for option in options:
        if option.startswith("--"):
            name = option.partition("=")[0]
            if len(name) > 3 and long.startswith(name):
                return True
        elif letter and letter in re.split(f"[{valued_letters}]", option[1:])[0]:
            return True
    return False


# --- git --------------------------------------------------------------------------------------------------------------

def check_git(args):
    while args and args[0].startswith("-"):  # options before the subcommand
        args = args[2 if args[0] in ("-C", "-c", "--git-dir", "--work-tree", "--namespace") else 1:]
    if not args or {"--help", "-h"} & set(args):
        return None
    sub, args = args[0], args[1:]
    if LIVE in sub:
        return Block("unreadable", "git with its subcommand in a variable")
    if sub == "push":
        return check_push(args)
    if sub == "config":
        return check_config(args)

    rewrites = sub in ("filter-branch", "filter-repo")
    if sub == "commit":
        options, _ = split(args, ("-m", "-F", "-C", "-c", "-t", "--message", "--file", "--author", "--date"))
        rewrites = has(options, "--amend")
    elif sub == "rebase":
        rewrites = not {"--abort", "--quit"} & set(args)
    elif sub == "pull":
        rewrites = "--rebase=false" not in args and has(split(args)[0], "--rebase", "r")
    elif sub == "reset":
        before_paths = args[:args.index("--")] if "--" in args else args
        options, target = split(before_paths)
        moves = any(has(options, mode) for mode in ("--hard", "--soft", "--mixed", "--keep", "--merge"))
        rewrites = bool(target) and target[0] not in ("HEAD", "@") and (
            moves or bool(re.search(r"[~^]|@\{|^[0-9a-f]{7,40}$|^origin/", target[0])))
    return Block("history", f"git {sub}, which rewrites commits") if rewrites else None


def check_config(args):
    options, words = split(args, ("-f", "--file", "--blob", "--type", "--default", "--comment", "--value"))
    verbs = ("get", "set", "unset", "list", "edit", "remove-section", "rename-section")
    verb = words.pop(0) if words and words[0] in verbs else None
    if verb in verbs[-2:] or has(options, "--remove-section") or has(options, "--rename-section"):
        if "user" in [w.lower() for w in words]:  # the section that holds both the name and the email
            return Block("git-identity", "git config that removes or renames the user section")
        return None
    changes = verb in ("set", "unset") or has(options, "--unset") or has(options, "--unset-all") or (
        not verb and len(words) > 1 and not any(o.startswith("--get") for o in options))  # git config <name> <value>
    if changes and words and words[0].lower() in ("user.name", "user.email"):
        return Block("git-identity", f"git config that changes {words[0].lower()}")
    return None


def check_push(args):
    options, positional = split(args, ("-o", "--push-option", "--repo", "--receive-pack", "--exec"))
    remote, refs = (positional or [""])[0], positional[1:]
    if re.match(r"\.{0,2}/|[A-Za-z]:[\\/]|file:", remote):
        return None  # a repository on this computer, not GitHub
    if (any(o.startswith("--fo") and not o.startswith("--fol") for o in options) or has(options, "--mirror", "f", "o")
            or any(r.startswith("+") for r in refs)):
        return Block("force", "git push that overwrites pushed commits")
    if has(options, "--delete", "d", "o") or has(options, "--prune") or any(r.startswith(":") for r in refs):
        return Block("delete-branch", "git push that deletes a branch")
    targets = [re.sub(r"^(refs/)?heads/", "", r.rpartition(":")[2]) for r in refs]
    if has(options, "--all") or has(options, "--branches") or any(t == "main" or "*" in t for t in targets):
        return Block("main", "git push to main")
    if not re.match(r"(ssh://)?git@github-offrtk-bot[:/]", remote, re.I):
        return Block("identity", "git push that does not go through the bot's address")
    if any(LIVE in t for t in targets):
        return Block("unreadable", "git push with its branch in a variable")
    if not targets or {"HEAD", "@"} & set(targets):
        return Block("main", "git push that does not name its branch, so it could be main")
    return None


# --- gh ---------------------------------------------------------------------------------------------------------------

LOCAL_GROUPS = {"auth", "config", "alias", "extension", "ext", "completion", "help", "version", "status", "search",
                "browse", "co"}
READS = {"list", "ls", "view", "status", "diff", "checks", "checkout", "clone", "download", "watch", "verify",
         "verify-asset", "get", "check", "field-list", "item-list", "set-default"}


def check_gh(args, bot):
    options, positional = split(args, ("-R", "--repo"))
    if not positional or {"--help", "-h"} & set(options):
        return None
    group, sub, third = (positional + ["", ""])[:3]
    if group == "api":
        return check_api(args[args.index("api") + 1:], bot)
    if LIVE in group or (LIVE in sub and group not in LOCAL_GROUPS):
        return Block("unreadable", "gh with its subcommand in a variable")
    what = f"gh {group} {sub}".strip()
    if (group, sub) == ("pr", "merge"):
        return Block("merge", what)
    if (group, sub) == ("pr", "review") and has(options, "--approve", "a", "bFR"):
        return Block("approve", what + " --approve")
    if (group, sub) == ("pr", "update-branch") and has(options, "--rebase"):
        return Block("history", what + " --rebase")
    if group in LOCAL_GROUPS or not sub or sub in READS or (group == "repo" and third in ("list", "view")):
        return None
    if group in ("repo", "secret", "variable") or (group == "workflow" and sub in ("enable", "disable")):
        return Block("settings", what)
    return None if bot else Block("identity", what)


API_LONG = {"--method": "X", "--field": "F", "--raw-field": "f", "--input": "input", "--header": "H", "--jq": "q",
            "--template": "t", "--preview": "p", "--hostname": "host", "--cache": "cache"}
API_SETTINGS = {"branches", "collaborators", "invitations", "hooks", "keys", "rulesets", "environments", "pages",
                "topics", "vulnerability-alerts", "automated-security-fixes", "private-vulnerability-reporting",
                "interaction-limits", "transfer", "autolinks", "properties", "generate", "forks", "dependabot",
                "codespaces", "code-scanning", "immutable-releases"}
MAY_BE_VARIABLE = {"issues", "pulls", "comments", "reviews", "labels", "milestones", "runs", "jobs", "contents"}
GRAPHQL_RULES = [
    ("merge", r"mergePullRequest|enablePullRequestAutoMerge|enqueuePullRequest|mergeBranch"),
    ("approve", r"PullRequestReview\b[\s\S]*\bAPPROVE\b|\bAPPROVE\b[\s\S]*PullRequestReview\b"),
    ("main", r"createCommitOnBranch|(create|update|delete)Refs?\b"),
    ("settings", r"BranchProtectionRule|Ruleset|(create|clone|update|delete|archive|unarchive|transfer)\w*Repository"
                 r"|DeployKey|Environment\b"),
]


def check_api(args, bot):
    method, fields, from_file, endpoint = "", {}, False, ""
    rest = iter(args)
    for arg in rest:
        if arg.startswith("--"):
            name, given, value = arg.partition("=")
            key = API_LONG.get(name)
            value = value if given or not key else next(rest, "")
        elif arg.startswith("-") and len(arg) > 1:
            key = arg[1] if arg[1] in "XFfHqtp" else None
            value = arg[2:].lstrip("=") or (next(rest, "") if key else "")
        else:
            endpoint = endpoint or arg
            continue
        if key == "X":
            method = value.upper()
        elif key in ("F", "f"):
            name, _, content = value.partition("=")
            hidden = LIVE in content or (key == "F" and content.startswith("@"))
            fields[name] = LIVE if hidden else content
        from_file = from_file or key == "input"

    what = f"gh api {method or 'POST'} {endpoint}"
    if endpoint == "graphql":
        query = fields.get("query", LIVE)
        if from_file or query == LIVE:
            return Block("unreadable", "gh api graphql with its query in a variable or a file")
        if not re.search(r"\bmutation\b", query):
            return None
        everything = " ".join(fields.values())
        for rule, pattern in GRAPHQL_RULES:
            if re.search(pattern, everything):
                return Block(rule, "gh api graphql with a mutation that breaks this rule")
        return None if bot else Block("identity", "gh api graphql with a mutation")

    if (method or ("POST" if fields or from_file else "GET")) in ("GET", "HEAD"):
        return None
    parts = re.sub(r"^(https://api\.github\.com)?/|\?.*$", "", endpoint).strip("/").split("/")
    in_repo = parts[0] == "repos"
    path = parts[3:] if in_repo else parts
    tail = "/".join(path)
    if in_repo and (re.fullmatch(r"pulls/[^/]+/merge", tail) or path[:1] in (["merges"], ["merge-upstream"])):
        return Block("merge", what)
    if in_repo and re.fullmatch(r"pulls/[^/]+/reviews(/[^/]+/events)?", tail) and (
            from_file or fields.get("event") in ("APPROVE", LIVE)):
        return Block("approve", what)
    if LIVE in method or any(LIVE in part and before not in MAY_BE_VARIABLE for before, part in zip([""] + path, path)):
        return Block("unreadable", "gh api with part of its address in a variable")
    if not in_repo:
        if path[-1] == "repos":
            return Block("settings", what)
        return None if bot else Block("identity", what)
    if path[:2] == ["git", "refs"] and len(path) > 2:
        if tail == "git/refs/heads/main":
            return Block("main", what)
        if method == "DELETE":
            return Block("delete-branch", what)
        if from_file or fields.get("force", "false") != "false":
            return Block("force", what)
    if path[:1] == ["contents"] and (from_file or fields.get("branch", "main") in ("main", "refs/heads/main", LIVE)):
        return Block("main", what + " (without another branch, it commits to main)")
    if (not path or path[0] in API_SETTINGS or re.match(r"actions/(secrets|variables|permissions)", tail)
            or re.fullmatch(r"actions/workflows/[^/]+/(enable|disable)", tail)):
        return Block("settings", what)
    return None if bot else Block("identity", what)


def check_web(name, args):
    """Calls to GitHub's API without gh. They cannot be shown to be the bot's, so only reads pass."""
    if "api.github.com" not in " ".join(args).lower():
        return None
    for arg, following in zip(args, args[1:] + [""]):
        method = following if arg == "-X" or arg.lower() in ("--request", "--method", "-method") else ""
        method = method or (re.fullmatch(r"(?:-X|--request=|--method=)(\w+)", arg) or ["", ""])[1]
        sends = re.match(r"-d|-[FT]$|--(data|form|json|upload|post|body)|-(body|infile|form)$", arg)
        if sends or arg.lower() in ("-body", "-infile", "-form") or method.upper() not in ("", "GET", "HEAD"):
            return Block("identity", f"{name} that writes to api.github.com")
    return None


def bot_signed_in():
    """Whether gh has a login for the bot. This reads the saved login; it does not call GitHub."""
    import subprocess  # only needed here, and it slows the start of every other check
    env = {k: v for k, v in os.environ.items() if k.upper() not in ("GH_TOKEN", "GITHUB_TOKEN")}
    try:
        done = subprocess.run(["gh", "auth", "token", "--user", BOT], capture_output=True, text=True, timeout=10, env=env)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return done.returncode == 0 and bool(done.stdout.strip())


def main():
    try:
        call = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        command = call["tool_input"].get("command") or ""
        block = check(command, call["tool_name"] == "PowerShell")
        if not block and BOT_LOGIN.search(command) and not bot_signed_in():
            block = Block("signed-out", "a command as OFF-rtk-bot, which is not signed in to gh")
    except Exception as error:  # guard.sh only sends commands a rule may cover, so do not wave it through
        block = (f"Blocked by the opsagent-sdlc guard: it could not read this command ({type(error).__name__}).\n"
                 "Instead: write the command more simply. If that does not help, tell the developer.")
    if not block:
        return 0
    print(str(block).encode("ascii", "replace").decode(), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
