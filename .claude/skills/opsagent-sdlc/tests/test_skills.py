"""Checks what a script can check in the skills: their shape, and that what they name and run is real.

Whether a skill's instructions are clear enough to follow is not checked here; a dry run shows that.
"""
import re
from pathlib import Path

import pytest

import guard

PLUGIN = Path(__file__).resolve().parent.parent
ROOT = PLUGIN.parents[2]
SKILLS = ["milestone", "plan", "sync", "start", "run", "ask", "fix", "verify"]
SECTIONS = ["Inputs", "Outputs", "Board moves", "Hard stops", "Steps"]
MAX_LINES = 110  # an agent reads the whole file every time

BOARD = re.search(r"## The board.*?\n## ", (ROOT / ".claude/sdlc.md").read_text(encoding="utf-8"), re.S)[0]
STATUSES = set(re.findall(r"^\| ([A-Z][\w ]+?) \|", BOARD, re.M)) - {"Status"}

PLACEHOLDERS = {"<N>": "4", "<PR>": "5", "<slug>": "short-name", "<id>": "123"}
WRITES = re.compile(r"\bgh (issue (create|edit|comment|close)|pr (create|edit|ready|comment|review)|label create"
                    r"|project item-add)|\bgit push\b")


def text_of(name):
    return (PLUGIN / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


def frontmatter(name):
    block = re.match(r"---\n(.*?)\n---\n", text_of(name), re.S)
    assert block, "no frontmatter at the top"
    return dict(line.split(": ", 1) for line in block[1].splitlines())


def section(name, heading):
    found = re.search(rf"^## {heading}\n(.*?)(?=^## |\Z)", text_of(name), re.S | re.M)
    return found[1].strip() if found else ""


def blocks(name, language):
    return re.findall(rf"^ *```{language}\n(.*?)^ *```", text_of(name), re.S | re.M)


def filled(command):
    for placeholder, value in PLACEHOLDERS.items():
        command = command.replace(placeholder, value)
    return re.sub(r"<[^<>\n]+>", "something", command)


def test_there_are_exactly_the_agreed_skills():
    assert sorted(p.parent.name for p in PLUGIN.glob("skills/*/SKILL.md")) == sorted(SKILLS)


def test_the_board_table_in_sdlc_md_was_found():
    assert {"Todo", "In progress", "Needs input", "Testing", "QA", "Production verification", "Done"} == STATUSES


@pytest.mark.parametrize("name", SKILLS)
def test_frontmatter_names_the_skill_and_says_when_to_use_it(name):
    fields = frontmatter(name)
    assert set(fields) == {"name", "description"}
    assert fields["name"] == name
    assert "Use when" in fields["description"]
    assert ": " not in fields["description"], "a colon and a space end a plain YAML value"
    assert len(fields["description"]) <= 600


@pytest.mark.parametrize("name", SKILLS)
@pytest.mark.parametrize("heading", SECTIONS)
def test_every_required_section_says_something(name, heading):
    assert section(name, heading), f"'## {heading}' is missing or empty"


@pytest.mark.parametrize("name", SKILLS)
def test_a_skill_stays_short(name):
    assert len(text_of(name).splitlines()) <= MAX_LINES


@pytest.mark.parametrize("name", SKILLS)
def test_a_skill_points_to_the_shared_rules(name):
    assert "core/constitution.md" in text_of(name)
    assert "sdlc.md" in text_of(name)


@pytest.mark.parametrize("name", SKILLS)
def test_every_file_a_skill_names_exists(name):
    text = text_of(name)
    paths = set(re.findall(r"(?<![\w/<>])(?:\.claude|\.github|docs|specs)/[\w./-]*[\w/](?![\w<*/-])", text))
    paths |= {f".claude/skills/opsagent-sdlc/{p}" for p in
              re.findall(r"(?<![\w/])(?:core|scripts|hooks)/[\w./-]*[\w/](?![\w<*/-])", text)}
    links = [link for link in re.findall(r"\]\(([^)#]+)", text) if "://" not in link]
    missing = [p for p in paths if not (ROOT / p).exists()]
    missing += [link for link in links if not (PLUGIN / "skills" / name / link).exists()]
    assert not missing


@pytest.mark.parametrize("name", SKILLS)
def test_every_skill_a_skill_names_exists(name):
    assert set(re.findall(r"/opsagent-sdlc:([\w-]+)", text_of(name))) <= set(SKILLS)


@pytest.mark.parametrize("name", SKILLS)
def test_every_card_move_names_a_real_status(name):
    assert set(re.findall(r'board\.py move \S+ "([^"]+)"', text_of(name))) <= STATUSES


@pytest.mark.parametrize("name", SKILLS)
def test_the_guard_allows_every_command_a_skill_gives(name):
    for block in blocks(name, "bash"):
        blocked = guard.check(filled(block))
        assert blocked is None, f"{block}\n{blocked}"


@pytest.mark.parametrize("name", SKILLS)
def test_a_block_that_uses_fetch_head_fetches_main_first(name):
    """Every fetch overwrites FETCH_HEAD, so one from an earlier block may point to another branch by now."""
    for block in blocks(name, "bash"):
        before, used, _ = block.partition("FETCH_HEAD")
        assert not used or re.search(r"^ *git fetch \S+ main$", before, re.M), block


@pytest.mark.parametrize("name", SKILLS)
def test_github_writes_appear_only_in_bash_blocks_where_the_guard_test_sees_them(name):
    prose = re.sub(r"^ *```bash\n.*?^ *```", "", text_of(name), flags=re.S | re.M)
    assert not WRITES.search(prose)


def test_run_names_every_check_that_must_pass_and_the_job_that_is_none():
    """`gh pr checks` lists the board's job too; read as a test, it would pass a PR that nothing tested."""
    def jobs(workflow):
        return re.findall(r"^    name: (.+?) *$", (ROOT / ".github/workflows" / workflow).read_text(encoding="utf-8"), re.M)
    [row] = [line for line in text_of("run").splitlines() if "`gh pr checks" in line]
    must_pass, _, rest = row.partition("Not a test")
    assert re.findall(r"\*\*(.+?)\*\*", must_pass) == jobs("ci.yml")
    assert [f"**{name}**" in rest for name in jobs("board.yml")] == [True]


@pytest.mark.parametrize("heading", ["Reading order", "How to QA it", "Decisions the agent made", "Checks run",
                                     "After the merge"])
def test_the_pr_template_has_the_parts_the_skills_fill_in(heading):
    template = (ROOT / ".github/pull_request_template.md").read_text(encoding="utf-8")
    assert f"\n## {heading}\n" in template


def test_nothing_is_created_on_github_before_the_plan_is_approved():
    assert "GH_TOKEN" not in text_of("milestone")  # every GitHub write carries it
    steps = section("plan", "Steps")
    order = ["Do they approve the plan?", "git show <branch>:specs/<NNN-name>/plan.md",
             "gh api repos/OFF-rtk/OpsAgent/milestones -f", "gh issue create"]
    found = [steps.find(part) for part in order]
    assert -1 not in found, dict(zip(order, found))
    assert found == sorted(found)


def test_a_plan_has_the_status_line_that_shows_the_approval():
    line = re.compile(r"^\*\*Status\*\*: ", re.M)
    assert line.search((PLUGIN / "core/templates/plan.md").read_text(encoding="utf-8"))
    assert "**Status**: approved by the developer, <date>" in text_of("plan")
    first_plan = (ROOT / "specs/001-working-method/plan.md").read_text(encoding="utf-8")
    assert re.search(r"^\*\*Status\*\*: approved by the developer, \d{4}-\d\d-\d\d", first_plan, re.M)


@pytest.mark.parametrize("name", ["sync", "start"])
def test_a_milestones_first_issue_can_start_before_its_plan_is_on_main(name):
    """Its PR is what puts the plan on `main`, so waiting for the plan there would block every milestone."""
    stops = " ".join(section(name, "Hard stops").split())
    rule = next(stop for stop in stops.split("- **") if "plan" in stop.partition("**")[0] and "`main`" in stop)
    assert "Only exception: the milestone's first issue" in rule
    assert "`**Status**: approved by the developer, <date>`" in rule
    assert "on the local branch the issue names" in rule
    assert any("git show <branch>:specs/<NNN-name>/plan.md" in block for block in blocks(name, "bash"))
