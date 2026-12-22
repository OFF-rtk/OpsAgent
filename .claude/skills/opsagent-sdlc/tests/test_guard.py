"""Tests for the guard hook. Commands are passed to it as text; none of them is ever run.

Almost every case calls `guard.check()` directly, because starting Python once per case is slow. The last section
runs the real hook command from hooks.json a few times, the way Claude Code does.
"""
import io
import json
import os
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

import guard

PLUGIN = Path(__file__).resolve().parent.parent
BOT = "GH_TOKEN=$(gh auth token --user OFF-rtk-bot) "
PS_BOT = "$env:GH_TOKEN = gh auth token --user OFF-rtk-bot; "
URL = "git@github-offrtk-bot:OFF-rtk/OpsAgent.git"
REPO = "repos/OFF-rtk/OpsAgent"


def rule(command, powershell=False):
    """The name of the rule that blocks the command, or None when it is allowed."""
    block = guard.check(command, powershell)
    return block and block.rule


# --- What the bot may never do either -------------------------------------------------------------------------------

BLOCKED_EVEN_AS_BOT = {
    "merge": [
        "gh pr merge 5",
        "gh pr merge 5 --squash --auto",
        "gh pr -R OFF-rtk/OpsAgent merge 5",
        f"gh api -X PUT {REPO}/pulls/5/merge",
        f"gh api --method=PUT {REPO}/pulls/$N/merge",
        f"gh api {REPO}/merges -f base=main -f head=x",
        "gh api graphql -f query='mutation { mergePullRequest(input: {pullRequestId: \"x\"}) { clientMutationId } }'",
        "gh api graphql -f query='mutation { enablePullRequestAutoMerge(input: {}) { clientMutationId } }'",
    ],
    "approve": [
        "gh pr review 5 --approve",
        "gh pr review 5 -a -b ok",
        f"gh api {REPO}/pulls/5/reviews -f event=APPROVE",
        f"gh api {REPO}/pulls/5/reviews --input review.json",
        "gh api graphql -f query='mutation { addPullRequestReview(input: {event: APPROVE}) { clientMutationId } }'",
    ],
    "main": [
        f"git push {URL} main",
        f"git push {URL} HEAD:main",
        f"git push {URL} HEAD:refs/heads/main",
        f"git push {URL} 3-x 'refs/heads/*:refs/heads/*'",
        f"git push --all {URL}",
        f"git push {URL}",
        f"git push {URL} HEAD",
        f"git -C /e/OpsAgent push {URL} main",
        f"gh api -X PATCH {REPO}/git/refs/heads/main -f sha=abc",
        f"gh api -X PUT {REPO}/contents/a.md -f message=x -f content=eA==",
        f"gh api -X PUT {REPO}/contents/a.md -f message=x -f content=eA== -f branch=main",
        "gh api graphql -f query='mutation { createCommitOnBranch(input: {}) { clientMutationId } }'",
    ],
    "force": [
        f"git push --force {URL} 3-x",
        f"git push -f {URL} 3-x",
        f"git push -uf {URL} 3-x",
        f"git push --force-with-lease {URL} 3-x",
        f"git push --force-with-lease=3-x:abc {URL} 3-x",
        f"git push {URL} +3-x",
        f"git push {URL} +HEAD:refs/heads/3-x",
        f"git push --mirror {URL}",
        f"gh api -X PATCH {REPO}/git/refs/heads/3-x -f sha=abc -F force=true",
    ],
    "delete-branch": [
        f"git push {URL} --delete 3-x",
        f"git push {URL} -d 3-x",
        f"git push {URL} :3-x",
        f"gh api -X DELETE {REPO}/git/refs/heads/3-x",
    ],
    "history": [
        "git commit --amend -m x",
        "git commit --amend --no-edit",
        'git -c user.name="OFF-rtk-bot" commit --amend',
        "git rebase main",
        "git rebase -i HEAD~3",
        "git pull --rebase",
        "git reset --hard HEAD~1",
        "git reset --soft abc1234",
        "git reset HEAD~2",
        "git filter-branch --all",
        "gh pr update-branch 5 --rebase",
    ],
    "git-identity": [
        "git config user.name OFF-rtk-bot",
        "git config user.email 'a@b.c'",
        "git config --local User.Name x",
        "git config --global user.name x",
        "git config --unset user.name",
        "git config --replace-all user.email x",
        "git config set user.name x",
        "git config unset --local user.email",
        "git -C /e/OpsAgent config user.name x",
        "git config --file x.txt user.name x",
        "git config --remove-section user",
        "git config --local --remove-section User",
        "git config remove-section user",
        "git config --rename-section user old",
        "git config rename-section --global user old",
        "git config --rename-section other user",
    ],
    "settings": [
        "gh repo edit --visibility private",
        "gh repo delete OFF-rtk/OpsAgent --yes",
        "gh repo deploy-key add key.pub",
        "gh secret set PROJECT_TOKEN",
        "gh secret delete PROJECT_TOKEN",
        "gh variable set X --body y",
        "gh workflow disable ci.yml",
        f"gh api -X PATCH {REPO} -F private=true",
        f"gh api -X DELETE {REPO}",
        "gh api -X PATCH repos/{owner}/{repo} -F has_issues=false",
        f"gh api -X PUT {REPO}/branches/main/protection --input p.json",
        f"gh api -X DELETE /{REPO}/branches/main/protection/required_pull_request_reviews",
        f"gh api {REPO}/rulesets --input r.json",
        f"gh api -X PUT {REPO}/collaborators/someone",
        f"gh api -X PUT {REPO}/actions/secrets/X -f encrypted_value=y",
        f"gh api -X POST {REPO}/hooks -f name=web",
        "gh api graphql -f query='mutation { updateRepository(input: {}) { clientMutationId } }'",
        "gh api graphql -f query='mutation { deleteBranchProtectionRule(input: {}) { clientMutationId } }'",
    ],
}


@pytest.mark.parametrize("want, command", [(r, c) for r, cs in BLOCKED_EVEN_AS_BOT.items() for c in cs])
def test_blocked_even_as_the_bot(want, command):
    assert rule(BOT + command) == want


# --- GitHub writes must be the bot's ---------------------------------------------------------------------------------

BOT_WRITES = [
    "gh issue create --title x --body y",
    "gh issue comment 3 --body hi",
    "gh issue edit 3 --add-assignee OFF-rtk-bot",
    "gh pr create --draft --title x --body-file b.md",
    "gh pr ready 6",
    "gh pr edit 6 --add-reviewer OFF-rtk",
    "gh pr review 6 --comment -b 'please approve or merge'",
    "gh label create x",
    "gh project item-edit --id a --project-id b --field-id c --single-select-option-id d",
    "gh workflow run ci.yml",
    f"gh api {REPO}/issues/3/comments -f body=hi",
    f"gh api -X PATCH {REPO}/issues/comments/$ID -f body=hi",
    f"gh api -X POST {REPO}/milestones -f title=x",
    f"gh api -X PUT {REPO}/contents/a.md -f message=x -f content=eA== -f branch=3-x",
    "gh api graphql -f query='mutation { addComment(input: {}) { clientMutationId } }'",
]
NOT_THE_BOT = [
    "",
    "GH_TOKEN=$(gh auth token) ",
    "GH_TOKEN=$(gh auth token --user OFF-rtk) ",
    "GH_TOKEN=$(gh auth token --user another-account) ",
    "GH_TOKEN=$TOKEN ",
    BOT.strip() + "; ",  # without export, gh never sees it
    "GH_TOKEN='$(gh auth token --user OFF-rtk-bot)' ",  # single quotes: the text, not the token
]


@pytest.mark.parametrize("command", BOT_WRITES)
def test_write_as_the_bot_is_allowed(command):
    assert rule(BOT + command) is None
    assert rule("export " + BOT + "&& " + command) is None
    assert rule(PS_BOT + command, powershell=True) is None


@pytest.mark.parametrize("command", BOT_WRITES)
def test_same_write_without_the_bot_is_blocked(command):
    assert rule(command) == "identity"
    assert rule(command, powershell=True) == "identity"


@pytest.mark.parametrize("prefix", NOT_THE_BOT)
def test_other_identities_are_blocked(prefix):
    assert rule(prefix + "gh issue comment 3 --body hi") == "identity"


def test_the_bot_login_covers_only_its_own_command():
    assert rule(BOT + "gh issue view 3 && gh issue close 3") == "identity"
    assert rule("export " + BOT + "; unset GH_TOKEN; gh issue close 3") == "identity"
    assert rule(PS_BOT + "Remove-Item Env:GH_TOKEN; gh issue close 3", powershell=True) == "identity"


def test_an_unknown_gh_command_counts_as_a_write():
    assert rule("gh something-new 3") == "identity"


@pytest.mark.parametrize("remote", ["", "origin", "git@github-offrtk:OFF-rtk/OpsAgent.git",
                                    "git@github.com:OFF-rtk/OpsAgent.git", "https://github.com/OFF-rtk/OpsAgent"])
def test_push_through_another_host_is_blocked(remote):
    assert rule(f"git push {remote} {'3-x' if remote else ''}") == "identity"


@pytest.mark.parametrize("command", [
    f"git push {URL} 3-opsagent-sdlc-core",
    f"git push {URL} HEAD:refs/heads/3-opsagent-sdlc-core",
    f"git push -u {URL} 12-main-menu",
    f"git push -o ci.skip {URL} 3-x",
])
def test_push_of_a_feature_branch_as_the_bot_is_allowed(command):
    assert rule(command) is None


def test_direct_calls_to_the_github_api():
    api = f"https://api.github.com/{REPO}"
    assert rule(f"curl -X PUT {api}/pulls/5/merge") == "identity"
    assert rule(f"curl -d '{{}}' {api}/issues") == "identity"
    assert rule(f"Invoke-RestMethod -Method Post -Uri {api}/issues -Body $b", powershell=True) == "identity"
    assert rule(f"curl -s {api}/issues") is None


# --- Ordinary work stays allowed --------------------------------------------------------------------------------------

@pytest.mark.parametrize("command", [
    "gh issue view 3 --comments",
    "gh pr list --state all",
    "gh pr view 5 --json body",
    "gh pr checks 5",
    "gh pr diff 5 | grep merge",
    "gh pr merge --help",
    "gh repo view OFF-rtk/OpsAgent",
    "gh secret list",
    "gh project item-list 1 --owner OFF-rtk --format json",
    "gh auth status",
    "gh run view 1 --log-failed",
    f"gh api {REPO}/pulls/5/merge",
    f"gh api {REPO}/branches/main/protection",
    f"gh api -X GET {REPO}/issues -f state=open",
    "gh api graphql -f query='{ viewer { login } }'",
    "gh api graphql -F n=3 -f query='query($n: Int!) { repository(owner: \"o\", name: \"r\") { issue(number: $n) { id } } }'",
    "git status",
    "git log --oneline -5 main",
    "git fetch origin && git switch -c 3-x origin/main",
    'git -c user.name="OFF-rtk-bot" commit -m "Block git push --force and gh pr merge"',
    "git commit -m 'x; gh pr merge 5'",
    "git reset HEAD guard.py",
    "git reset --hard",
    "git rebase --abort",
    "git pull --ff-only",
    "git push /tmp/throwaway.git main",
    "git stash push -u -m wip",
    "git config --get push.default",
    "git config user.name",
    "git config --get user.email",
    "git config --get user.name OFF",
    "git config get user.name",
    "git config --list --show-origin",
    "git config core.autocrlf input",
    "git config --remove-section branch.user",
    "git config rename-section branch.a branch.b",
    "git config set init.defaultBranch main",
    "git commit -m 'git config user.name x'",
    "echo gh pr merge 5",
    "grep -rn 'gh pr merge' .claude",
    "uv run --with pytest pytest .claude/skills/opsagent-sdlc/tests",
    "python .claude/skills/opsagent-sdlc/scripts/board.py move 3 QA",
    "npm test",
    "# gh pr merge 5",
])
def test_ordinary_commands_are_allowed(command):
    assert rule(command) is None


# --- Reading the command text correctly -------------------------------------------------------------------------------

@pytest.mark.parametrize("command", [
    "cd /e/OpsAgent && gh pr merge 5",
    "true; gh pr merge 5",
    "false || gh pr merge 5",
    "echo 5 | xargs gh pr merge",
    "gh pr view 5\ngh pr merge 5",
    "gh pr \\\n  merge 5",
    "if true; then gh pr merge 5; fi",
    "(gh pr merge 5)",
    "echo \"$(gh pr merge 5)\"",
    "echo `gh pr merge 5`",
    "X=$(gh pr merge 5)",
    "bash -c 'gh pr merge 5'",
    "bash -lc \"cd x && gh pr merge 5\"",
    "eval 'gh pr merge 5'",
    "bash <<'EOF'\ngh pr merge 5\nEOF",
    "env X=1 gh pr merge 5",
    "timeout 30 gh pr merge 5",
    "'/c/Program Files/GitHub CLI/gh.exe' pr merge 5",
    'gh "pr" \'merge\' 5',
    "gh pr merge 5 2>&1 >/dev/null",
    "powershell -NoProfile -Command \"gh pr merge 5\"",
])
def test_a_merge_is_found_wherever_it_sits(command):
    assert rule(command) == "merge"


@pytest.mark.parametrize("command", [
    "& gh pr merge 5",
    "& 'C:\\Program Files\\GitHub CLI\\gh.exe' pr merge 5",
    "if ($ok) { gh pr merge 5 }",
    "$r = gh pr merge 5",
    "$r = (gh pr merge 5)",
    "Write-Output \"$(gh pr merge 5)\"",
    "gh pr `\n  merge 5",
    "Invoke-Expression 'gh pr merge 5'",
    "& \"$env:USERPROFILE\\bin\\gitbash.cmd\" -c \"gh pr merge 5\"",
    "GH.EXE pr merge 5",
    "Start-Process gh -ArgumentList 'pr','merge','5'",
])
def test_a_merge_is_found_in_powershell(command):
    assert rule(command, powershell=True) == "merge"


BODY = "Don't run `gh pr merge 5` :) or\ngit push --force origin main\n"


def test_text_in_a_heredoc_is_not_a_command():
    assert rule(BOT + f"gh pr create --title x --body \"$(cat <<'EOF'\n{BODY}EOF\n)\"") is None
    assert rule(f"cat > notes.md <<'EOF'\n{BODY}EOF\ngit status") is None
    assert rule(f"cat > notes.md <<'EOF'\n{BODY}EOF\ngh pr merge 5") == "merge"
    assert rule("cat <<EOF\n$(gh pr merge 5)\nEOF") == "merge"


def test_text_in_a_powershell_here_string_is_not_a_command():
    assert rule(PS_BOT + f"gh pr create --title x --body @'\n{BODY}'@", powershell=True) is None
    assert rule(f"$b = @'\n{BODY}'@\ngh pr merge 5", powershell=True) == "merge"


@pytest.mark.parametrize("command", [
    'W() { ' + BOT + 'gh "$@"; }; W pr merge 5',
    BOT + "gh $ARGS",
    BOT + "gh pr $ACTION 5",
    BOT + "gh api -X PUT $URL",
    BOT + f"gh api -X PUT {REPO}/$WHAT",
    BOT + "gh api graphql -F query=@query.graphql",
    BOT + 'gh api graphql -f query="$QUERY"',
    'git "$@"',
    f"git push {URL} HEAD:refs/heads/$BRANCH",
])
def test_what_the_guard_cannot_read_is_blocked(command):
    assert rule(command) == "unreadable"


def test_every_block_says_what_why_and_what_instead():
    text = str(guard.check("gh pr merge 5"))
    assert "gh pr merge" in text and "Rule:" in text and "Instead:" in text


def test_a_block_never_repeats_a_token():
    assert "ghp_secret" not in str(guard.check("GH_TOKEN=ghp_secret gh issue close ghp_secret"))


# --- Is the bot signed in? --------------------------------------------------------------------------------------------

def run_main(monkeypatch, command, signed_in, tool="Bash"):
    """The guard's exit code, and how often it asked gh for the bot's login."""
    asked = []
    monkeypatch.setattr(guard, "bot_signed_in", lambda: asked.append(1) or signed_in)
    monkeypatch.setattr(guard.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(call(tool, command).encode())))
    return guard.main(), len(asked)


def test_a_write_as_the_bot_is_blocked_when_the_bot_is_signed_out(monkeypatch, capsys):
    """gh ignores an empty GH_TOKEN and would write as the developer."""
    write = "gh issue comment 3 --body hi"
    assert run_main(monkeypatch, BOT + write, signed_in=False) == (2, 1)
    assert "signed in" in capsys.readouterr().err
    assert run_main(monkeypatch, "export " + BOT + "&& " + write, signed_in=False) == (2, 1)
    assert run_main(monkeypatch, PS_BOT + write, signed_in=False, tool="PowerShell") == (2, 1)
    assert run_main(monkeypatch, BOT + write, signed_in=True) == (0, 1)


def test_other_commands_do_not_wait_for_that_check(monkeypatch):
    assert run_main(monkeypatch, "gh issue view 3", signed_in=False) == (0, 0)
    assert run_main(monkeypatch, f"git push {URL} 3-x", signed_in=False) == (0, 0)
    assert run_main(monkeypatch, BOT + "gh pr merge 5", signed_in=False) == (2, 0)


@pytest.mark.parametrize("code, printed, want", [(0, "gho_fake\n", True), (0, "\n", False), (1, "", False)])
def test_signed_in_means_gh_has_a_login_for_the_bot(monkeypatch, capsys, code, printed, want):
    def fake_run(args, **options):
        assert args == ["gh", "auth", "token", "--user", "OFF-rtk-bot"]
        assert not {"GH_TOKEN", "GITHUB_TOKEN"} & {k.upper() for k in options["env"]}
        return SimpleNamespace(returncode=code, stdout=printed)

    monkeypatch.setenv("GH_TOKEN", "someone-else")
    monkeypatch.setattr(subprocess, "run", fake_run)
    assert guard.bot_signed_in() is want
    captured = capsys.readouterr()
    assert "gho_fake" not in captured.out + captured.err


@pytest.mark.parametrize("error", [FileNotFoundError(), subprocess.TimeoutExpired("gh", 1)])
def test_a_login_that_cannot_be_checked_counts_as_signed_out(monkeypatch, error):
    def failing(*args, **options):
        raise error

    monkeypatch.setattr(subprocess, "run", failing)
    assert guard.bot_signed_in() is False


# --- The real hook, as Claude Code runs it ----------------------------------------------------------------------------

def git_bash():
    """Claude Code runs hooks in Git Bash on Windows; plain `bash` there is WSL."""
    if os.name != "nt":
        return shutil.which("sh")
    return next((str(p) for p in (Path(shutil.which("git")).resolve().parents[1] / "bin/bash.exe",
                                  Path(r"C:\Program Files\Git\bin\bash.exe")) if p.exists()), None)


def pre_tool_use():
    [entry] = json.loads((PLUGIN / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"]
    return entry


def run_hook(payload):
    command = pre_tool_use()["hooks"][0]["command"].replace("${CLAUDE_PLUGIN_ROOT}", PLUGIN.as_posix())
    done = subprocess.run([git_bash(), "-c", command], input=payload.encode(), capture_output=True)
    return done.returncode, done.stderr.decode()


def call(tool, command):
    return json.dumps({"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": {"command": command}})


def test_hook_covers_the_shell_tools():
    assert {"Bash", "PowerShell"} <= set(pre_tool_use()["matcher"].split("|"))


@pytest.mark.parametrize("tool", ["Bash", "PowerShell"])
def test_hook_blocks_with_exit_code_2_and_a_reason(tool):
    code, reason = run_hook(call(tool, "gh pr merge 5"))
    assert code == 2 and "Instead:" in reason


def test_hook_lets_ordinary_commands_through():
    assert run_hook(call("Bash", "npm test")) == (0, "")
    assert run_hook(call("Bash", "git log --grep 'caf\u00e9'")) == (0, "")


def test_the_shell_filter_sends_every_git_rule_to_python():
    """guard.sh skips Python for speed, so a git command that guard.py blocks must never be skipped."""
    commands = [*BLOCKED_EVEN_AS_BOT["history"], *BLOCKED_EVEN_AS_BOT["git-identity"], "git push",
                "git push origin main", "git push --force origin 3-x", 'git "$@"', "Git $x"]
    commands = [c for c in commands if "gh" not in c]
    assert all(rule(c) for c in commands)
    script = 'python() { cat >/dev/null; echo sent; }; while read -r line; do (printf %s "$line" | . "$FILTER"); done'
    done = subprocess.run([git_bash(), "-c", script], input="\n".join(commands + ["git status", ""]).encode(),
                          capture_output=True, env={**os.environ, "FILTER": (PLUGIN / "scripts/guard.sh").as_posix()})
    assert done.stdout.decode().split() == ["sent"] * len(commands)


def test_hook_blocks_when_it_cannot_read_its_input():
    code, reason = run_hook("not json, but it mentions gh")
    assert code == 2 and "could not" in reason
