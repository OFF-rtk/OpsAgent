"""Tests for move_card.py: which card moves, where, and when nothing may move.

Run: uv run --with pytest pytest .github/scripts
"""

import json

import pytest

import move_card
from move_card import ApiError, Ignore, Move, Problem

BOT = "OFF-rtk-bot"
DEVELOPER = "OFF-rtk"
REPO = "OFF-rtk/OpsAgent"


# --- Payloads: the parts of GitHub's webhook payloads that the script reads ---


def base_payload(action, sender):
    return {
        "action": action,
        "sender": {"login": sender},
        "repository": {"full_name": REPO, "default_branch": "main"},
    }


def comment_event(sender=DEVELOPER, labels=("needs-input",), number=7, on_pr=False):
    issue = {"number": number, "labels": [{"name": name} for name in labels]}
    if on_pr:
        issue["pull_request"] = {"url": "https://api.github.com/..."}
    return base_payload("created", sender) | {
        "issue": issue,
        "comment": {"body": "Use option A", "user": {"login": sender}},
    }


def pull_request(branch="7-some-work", body="Part of #7\n\n## What changed", **changes):
    return {
        "number": 12,
        "body": body,
        "merged": False,
        "head": {"ref": branch, "repo": {"full_name": REPO}},
        "base": {"ref": "main"},
    } | changes


def review_event(sender=DEVELOPER, state="changes_requested", **pr):
    return base_payload("submitted", sender) | {
        "review": {"state": state},
        "pull_request": pull_request(**pr),
    }


def closed_event(sender=DEVELOPER, merged=True, **pr):
    return base_payload("closed", sender) | {
        "pull_request": pull_request(merged=merged, **pr)
    }


# --- decide: the developer's three actions ---


def test_an_answer_on_a_needs_input_issue_goes_back_to_the_bot():
    assert move_card.decide("issue_comment", comment_event()) == Move(
        issue=7, status="In progress", assignee=BOT, answers_question=True
    )


def test_changes_requested_goes_back_to_the_bot():
    assert move_card.decide("pull_request_review", review_event()) == Move(
        issue=7, status="In progress", assignee=BOT, review_of=12
    )


def test_a_merged_pr_goes_to_production_verification_with_the_developer():
    assert move_card.decide("pull_request_target", closed_event()) == Move(
        issue=7, status="Production verification", assignee=DEVELOPER
    )


# --- decide: what must not move a card ---


@pytest.mark.parametrize("sender", ["a-stranger", BOT, "OFF-rtk-2", ""])
@pytest.mark.parametrize(
    ("event_name", "build"),
    [
        ("issue_comment", comment_event),
        ("pull_request_review", review_event),
        ("pull_request_target", closed_event),
    ],
)
def test_only_the_developer_moves_cards(event_name, build, sender):
    with pytest.raises(Ignore):
        move_card.decide(event_name, build(sender=sender))


@pytest.mark.parametrize(
    ("event_name", "event"),
    [
        ("issue_comment", comment_event(labels=("type:feature",))),
        ("issue_comment", comment_event(on_pr=True)),
        ("issue_comment", comment_event() | {"action": "edited"}),
        ("pull_request_review", review_event(state="approved")),
        ("pull_request_review", review_event(state="commented")),
        ("pull_request_review", review_event() | {"action": "dismissed"}),
        ("pull_request_target", closed_event(merged=False)),
        ("pull_request_target", closed_event(base={"ref": "another-branch"})),
        ("pull_request_target", closed_event() | {"action": "opened"}),
        ("push", base_payload("", DEVELOPER)),
    ],
    ids=[
        "comment without needs-input",
        "comment on a PR",
        "comment edited",
        "approved",
        "commented",
        "review dismissed",
        "closed without merging",
        "merged into another branch",
        "PR opened",
        "another event",
    ],
)
def test_other_events_are_ignored(event_name, event):
    with pytest.raises(Ignore):
        move_card.decide(event_name, event)


@pytest.mark.parametrize("head_repo", [{"full_name": "a-stranger/OpsAgent"}, None])
@pytest.mark.parametrize(
    ("event_name", "build"),
    [("pull_request_review", review_event), ("pull_request_target", closed_event)],
)
def test_a_pr_from_a_fork_cannot_name_one_of_our_issues(event_name, build, head_repo):
    head = {"ref": "7-some-work", "repo": head_repo}
    with pytest.raises(Ignore, match="fork"):
        move_card.decide(event_name, build(head=head))


# --- Which issue a PR belongs to ---


@pytest.mark.parametrize(
    "body",
    [
        "Part of #7",
        "Part of #7<!-- issue number -->\n\n## What changed",
        "Intro\r\n\r\npart of #7\r\nMore",
        "Part of #7\n\nPart of #7",
        "Part of #7\n\nThis is not part of #9, which comes later.",
    ],
)
def test_branch_and_description_agree(body):
    assert move_card.issue_of(pull_request(body=body)) == 7


@pytest.mark.parametrize(
    ("branch", "body", "message"),
    [
        ("some-work", "Part of #7", "branch"),
        ("7", "Part of #7", "branch"),
        ("0-some-work", "Part of #0", "branch"),
        ("claude/7-some-work", "Part of #7", "branch"),
        ("7-some-work", None, "Part of"),
        ("7-some-work", "", "Part of"),
        ("7-some-work", "Closes #7", "Part of"),
        ("7-some-work", "Part of #<!-- issue number -->", "Part of"),
        ("7-some-work", "Part of #8", "#8"),
        ("7-some-work", "Part of #70", "#70"),
        ("7-some-work", "Part of #7\nPart of #8", "#8"),
    ],
)
def test_no_guess_when_they_are_missing_or_disagree(branch, body, message):
    with pytest.raises(Problem, match=message):
        move_card.issue_of(pull_request(branch=branch, body=body))


def test_text_from_the_pr_is_never_repeated_in_the_message():
    """Actions reads '::command::' in a log, so untrusted text must stay out of it."""
    pr = pull_request(branch="x::add-mask::y", body="::error::Part of #7")
    with pytest.raises(Problem) as problem:
        move_card.issue_of(pr)
    assert "::" not in str(problem.value)


# --- apply: against a fake GitHub that keeps state, so tests check the result ---


class FakeGitHub:
    def __init__(self, labels=("type:feature", "needs-input"), state="open", **extra):
        self.issue = {
            "node_id": "ISSUE_7",
            "state": state,
            "labels": [{"name": name} for name in labels],
        } | extra
        self.pull_request = {"number": 12, "state": "open"}
        self.assignees = ["someone"]
        self.status = "Before"
        self.options = {"In progress": "opt-1", "Production verification": "opt-2"}
        self.writes = []
        self.fail_on = None
        self.refuse_status = None

    @property
    def labels(self):
        return [label["name"] for label in self.issue["labels"]]

    def __call__(self, method, path, body=None):
        if path == "/graphql":
            return self.graphql(body["query"], body["variables"])
        if path == f"/repos/{REPO}/pulls/12":
            assert method == "GET"
            return self.pull_request
        assert path.startswith(f"/repos/{REPO}/issues/7")
        if method == "GET":
            return self.issue
        self.write(method)
        if method == "PATCH":
            self.assignees = body["assignees"]
        elif method == "DELETE":
            assert path.endswith("/labels/needs-input")
            if "needs-input" not in self.labels:
                raise ApiError(404, "Label does not exist")
            self.issue["labels"] = [
                label for label in self.issue["labels"] if label["name"] != "needs-input"
            ]
        return {}

    def graphql(self, query, variables):
        if "addProjectV2ItemById" in query:
            assert variables == {"project": "BOARD", "issue": "ISSUE_7"}
            return {"data": {"addProjectV2ItemById": {"item": {"id": "CARD_7"}}}}
        if "updateProjectV2ItemFieldValue" in query:
            if self.refuse_status:  # GitHub sends this with status 200
                return {
                    "data": {"updateProjectV2ItemFieldValue": None},
                    "errors": [{"type": "FORBIDDEN", "message": self.refuse_status}],
                }
            self.write("STATUS")
            assert variables["card"] == "CARD_7" and variables["field"] == "STATUS"
            names = {option: name for name, option in self.options.items()}
            self.status = names[variables["option"]]
            return {"data": {}}
        assert variables == {"owner": "OFF-rtk", "number": 1}
        options = [{"id": id_, "name": name} for name, id_ in self.options.items()]
        field = {"id": "STATUS", "options": options}
        return {"data": {"user": {"projectV2": {"id": "BOARD", "field": field}}}}

    def write(self, name):
        if self.fail_on == name:
            raise ApiError(502, "Bad gateway")
        self.writes.append(name)


ANSWER = Move(issue=7, status="In progress", assignee=BOT, answers_question=True)
MERGED = Move(issue=7, status="Production verification", assignee=DEVELOPER)


def test_an_answer_moves_the_card_reassigns_and_removes_only_the_label():
    github = FakeGitHub()
    move_card.apply(ANSWER, REPO, github)
    assert github.status == "In progress"
    assert github.assignees == [BOT]
    assert github.labels == ["type:feature"]


def test_a_merge_moves_the_card_and_never_closes_the_issue():
    github = FakeGitHub(labels=("type:feature",))
    move_card.apply(MERGED, REPO, github)
    assert github.status == "Production verification"
    assert github.assignees == [DEVELOPER]
    assert github.issue["state"] == "open"


def test_a_second_comment_changes_nothing_once_the_question_is_answered():
    github = FakeGitHub(labels=("type:feature",))
    with pytest.raises(Ignore):
        move_card.apply(ANSWER, REPO, github)
    assert github.writes == []


@pytest.mark.parametrize("move", [ANSWER, MERGED])
def test_a_closed_issue_stays_in_done(move):
    github = FakeGitHub(state="closed")
    with pytest.raises(Problem, match="closed"):
        move_card.apply(move, REPO, github)
    assert github.writes == []


def test_a_number_that_is_a_pull_request_is_a_problem():
    github = FakeGitHub(pull_request={"url": "..."})
    with pytest.raises(Problem, match="pull request"):
        move_card.apply(MERGED, REPO, github)
    assert github.writes == []


def test_a_renamed_column_is_a_clear_problem():
    github = FakeGitHub()
    del github.options["In progress"]
    with pytest.raises(Problem, match="In progress"):
        move_card.apply(ANSWER, REPO, github)
    assert github.writes == []


@pytest.mark.parametrize("step", ["STATUS", "PATCH", "DELETE"])
def test_a_run_that_failed_halfway_can_be_run_again(step):
    """The label is what says 'not handled yet', so it has to go last."""
    github = FakeGitHub()
    github.fail_on = step
    with pytest.raises(ApiError):
        move_card.apply(ANSWER, REPO, github)
    github.fail_on = None
    move_card.apply(ANSWER, REPO, github)
    assert (github.status, github.assignees) == ("In progress", [BOT])
    assert "needs-input" not in github.labels


def test_two_comments_at_the_same_moment_do_not_fail():
    """Both runs see the label; the slower one finds it already removed."""
    github = FakeGitHub()
    original = github.write

    def other_run_removes_the_label_first(name):
        original(name)
        if name == "PATCH":
            github.issue["labels"] = []

    github.write = other_run_removes_the_label_first
    move_card.apply(ANSWER, REPO, github)
    assert github.status == "In progress"


# --- main: what the workflow run shows ---


def run_main(tmp_path, event_name, event, github, token="a-token"):
    path = tmp_path / "event.json"
    path.write_text(json.dumps(event), encoding="utf-8")
    env = {
        "GITHUB_EVENT_NAME": event_name,
        "GITHUB_EVENT_PATH": str(path),
        "PROJECT_TOKEN": token,
    }
    return move_card.main(env, connect=lambda _token: github)


def test_a_move_ends_green_and_says_what_it_did(tmp_path, capsys):
    assert run_main(tmp_path, "issue_comment", comment_event(), FakeGitHub()) == 0
    out = capsys.readouterr().out
    assert "#7" in out and "In progress" in out and BOT in out


def test_an_ignored_event_ends_green_without_needing_the_token(tmp_path, capsys):
    event = comment_event(sender="a-stranger")
    assert run_main(tmp_path, "issue_comment", event, FakeGitHub(), token="") == 0
    assert "No move" in capsys.readouterr().out


def test_a_problem_ends_red_with_an_error_message(tmp_path, capsys):
    github = FakeGitHub()
    event = closed_event(body="Part of #8")
    assert run_main(tmp_path, "pull_request_target", event, github) == 1
    assert capsys.readouterr().out.startswith("::error::")
    assert github.writes == []


def test_a_missing_token_is_a_clear_error(tmp_path, capsys):
    github = FakeGitHub()
    assert run_main(tmp_path, "issue_comment", comment_event(), github, token="") == 1
    assert "PROJECT_TOKEN" in capsys.readouterr().out


def test_a_failed_call_ends_red_with_the_reason(tmp_path, capsys):
    github = FakeGitHub()
    github.fail_on = "STATUS"
    assert run_main(tmp_path, "issue_comment", comment_event(), github) == 1
    assert "502" in capsys.readouterr().out


def test_an_error_inside_a_200_reply_ends_red_and_reports_no_move(tmp_path, capsys):
    github = FakeGitHub()
    github.refuse_status = "Resource not accessible"
    assert run_main(tmp_path, "issue_comment", comment_event(), github) == 1
    out = capsys.readouterr().out
    assert out.startswith("::error::") and "Resource not accessible" in out
    assert github.writes == []


def test_changes_requested_on_an_open_pr_moves_the_card(tmp_path):
    github = FakeGitHub(labels=("type:feature",))
    assert run_main(tmp_path, "pull_request_review", review_event(), github) == 0
    assert (github.status, github.assignees) == ("In progress", [BOT])


def test_an_old_changes_requested_run_does_not_move_the_card_back(tmp_path, capsys):
    """The event still says the PR is open; only GitHub knows that it was merged since."""
    github = FakeGitHub(labels=("type:feature",))
    github.pull_request["state"] = "closed"  # also what GitHub says for a merged PR
    event = review_event()
    assert run_main(tmp_path, "pull_request_review", event, github) == 0
    assert "No move" in capsys.readouterr().out
    assert github.writes == []


def test_a_merge_moves_the_card_although_its_pr_is_no_longer_open(tmp_path):
    github = FakeGitHub(labels=("type:feature",))
    github.pull_request["state"] = "closed"
    assert run_main(tmp_path, "pull_request_target", closed_event(), github) == 0
    assert (github.status, github.assignees) == ("Production verification", [DEVELOPER])
