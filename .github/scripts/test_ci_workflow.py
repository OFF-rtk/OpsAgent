"""Checks what a script can check in ci.yml: that a stranger's PR runs every check and finds no key (D-096).

Read as text, because these tests run without a YAML library.
"""
import re
from pathlib import Path

WORKFLOW = Path(__file__).resolve().parent.parent / "workflows/ci.yml"
CHECKS = ["Backend tests", "Style", "Types", "Module borders", "Working-method tests", "Committed keys"]


def workflow():
    return re.sub(r"(^| )#.*", "", WORKFLOW.read_text(encoding="utf-8"))


def test_every_check_is_a_job_of_its_own():
    jobs = workflow().partition("\njobs:\n")[2]
    assert re.findall(r"^    name: (.+?) *$", jobs, re.M) == CHECKS
    assert len(re.findall(r"^  [\w-]+:", jobs, re.M)) == len(CHECKS)


def test_it_runs_on_every_pr_and_on_main():
    triggers = re.search(r"^on:\n(.*?)^\S", workflow(), re.S | re.M)[1]
    assert [line.rstrip() for line in triggers.splitlines() if line.strip()] == [
        "  pull_request:", "  push:", "    branches: [main]"], "a filter would let some PRs through unchecked"


def test_it_can_only_read_and_holds_no_key():
    text = workflow()
    assert re.findall(r"^ *permissions:.*\n.*", text, re.M) == ["permissions:\n  contents: read"]
    assert "write" not in text
    assert "secrets" not in text
    assert text.count("persist-credentials: false") == text.count("actions/checkout@")


def test_nothing_from_outside_can_change_unnoticed():
    """A tag can be moved to other code; a commit or an image digest cannot."""
    uses = re.findall(r"uses: (\S+)", workflow())
    assert uses and all(re.fullmatch(r"[\w/-]+@[0-9a-f]{40}", action) for action in uses)
    assert re.search(r"gitleaks\S*@sha256:[0-9a-f]{64}", workflow())


def test_no_job_hides_a_failure():
    assert "continue-on-error" not in workflow()
    assert not re.search(r"\|\| *true", workflow())


def test_the_run_skill_tests_the_same_folders():
    skill = (WORKFLOW.parents[2] / ".claude/skills/opsagent-sdlc/skills/run/SKILL.md").read_text(encoding="utf-8")
    folders = re.search(r"pytest (\.claude/.+)$", workflow(), re.M)[1]
    assert f"uv run --with pytest pytest {folders}\n" in skill
