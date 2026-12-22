"""Tests for the board helper. A fake `gh` answers, so nothing reaches GitHub."""
import json

import pytest

import board

TOKEN = "gho_fake_token_for_tests"
STATUSES = ("Todo", "In progress", "Needs input", "Testing", "QA", "Production verification", "Done")


class FakeGh:
    """Stands in for board.run: records each call and answers like gh would."""

    def __init__(self, active="OFF-rtk", status="In progress", on_board=True, bot_login=True):
        self.calls, self.active, self.status = [], active, status
        self.on_board, self.bot_login = on_board, bot_login

    def __call__(self, args, token=None):
        self.calls.append((args, token))
        if args[:2] == ["auth", "status"]:
            accounts = [{"login": self.active, "active": True}, {"login": "OFF-rtk-bot", "active": False}]
            return json.dumps({"hosts": {"github.com": accounts}})
        if args[:2] == ["auth", "token"]:
            if not self.bot_login:
                raise board.BoardError("no oauth token found")
            return TOKEN + "\n"
        if args[:2] == ["project", "item-edit"]:
            return ""
        project = {"id": "PROJECT", "field": {
            "id": "FIELD", "options": [{"id": f"opt-{name}", "name": name} for name in STATUSES]}}
        if any("items(" in a for a in args):
            second = any("NEXT" in a for a in args)
            project["items"] = {
                "pageInfo": {"hasNextPage": not second, "endCursor": "NEXT"},
                "nodes": [self.card(4, "Todo")] if second else [self.card(3, self.status), self.card(1, "QA")]}
            return json.dumps({"data": {"user": {"projectV2": project}}})
        items = [{"id": "OTHER", "project": {"id": "ANOTHER-BOARD"}, "status": None}]
        if self.on_board:
            items.append({"id": "ITEM", "project": {"id": "PROJECT"}, "status": {"name": self.status}})
        return json.dumps({"data": {"user": {"projectV2": project},
                                    "repository": {"issue": {"projectItems": {"nodes": items}}}}})

    @staticmethod
    def card(number, status):
        return {"status": {"name": status}, "content": {
            "number": number, "title": f"Issue {number}", "assignees": {"nodes": [{"login": "OFF-rtk-bot"}]}}}


@pytest.fixture
def gh(monkeypatch):
    def install(**options):
        fake = FakeGh(**options)
        monkeypatch.setattr(board, "run", fake)
        return fake
    return install


def edits(fake):
    return [args for args, _ in fake.calls if args[:2] == ["project", "item-edit"]]


def test_move_edits_the_card_of_that_issue(gh, capsys):
    fake = gh()
    assert board.main(["move", "3", "QA"]) == 0
    [args] = edits(fake)
    assert args[2:] == ["--id", "ITEM", "--project-id", "PROJECT", "--field-id", "FIELD",
                        "--single-select-option-id", "opt-QA"]
    assert "In progress -> QA" in capsys.readouterr().out


def test_status_name_ignores_case(gh):
    fake = gh()
    assert board.main(["move", "3", "needs INPUT"]) == 0
    assert "opt-Needs input" in edits(fake)[0]


def test_unknown_status_moves_nothing_and_lists_the_real_ones(gh, capsys):
    fake = gh()
    assert board.main(["move", "3", "Finished"]) == 1
    assert not edits(fake)
    assert "Production verification" in capsys.readouterr().err


def test_issue_without_a_card_is_an_error(gh, capsys):
    fake = gh(on_board=False)
    assert board.main(["move", "3", "QA"]) == 1
    assert not edits(fake)
    assert "no card" in capsys.readouterr().err


def test_every_github_call_is_made_as_the_bot(gh):
    fake = gh()
    assert board.main(["move", "3", "QA"]) == 0 and board.main(["show"]) == 0
    assert all(token == TOKEN for args, token in fake.calls if args[0] != "auth")


@pytest.mark.parametrize("command", [["move", "3", "QA"], ["show"]])
def test_stops_when_off_rtk_is_not_the_active_account(gh, capsys, command):
    fake = gh(active="another-account")
    assert board.main(command) == 1
    assert [args[:2] for args, _ in fake.calls] == [["auth", "status"]]
    assert "active" in capsys.readouterr().err


def test_stops_when_the_bot_is_not_logged_in(gh):
    fake = gh(bot_login=False)
    assert board.main(["move", "3", "QA"]) == 1
    assert not edits(fake)


def test_show_groups_every_page_by_status(gh, capsys):
    gh()
    assert board.main(["show"]) == 0
    out = capsys.readouterr().out
    assert out.index("Todo") < out.index("#4") < out.index("In progress") < out.index("#3") < out.index("#1")
    assert "OFF-rtk-bot" in out


def test_the_token_is_never_printed(gh, capsys, monkeypatch):
    fake = gh()

    def failing(args, token=None):
        if args[:2] == ["project", "item-edit"]:
            raise board.BoardError(f"gh failed with {TOKEN}")
        return fake(args, token)

    monkeypatch.setattr(board, "run", failing)
    assert board.main(["move", "3", "QA"]) == 1
    captured = capsys.readouterr()
    assert TOKEN not in captured.out + captured.err


def test_a_token_in_the_environment_cannot_hide_the_active_account(monkeypatch):
    monkeypatch.setenv("GH_TOKEN", "someone-else")
    monkeypatch.setenv("GITHUB_TOKEN", "someone-else")
    assert not {"GH_TOKEN", "GITHUB_TOKEN"} & set(board.environment(None))
    assert board.environment(TOKEN)["GH_TOKEN"] == TOKEN


def test_show_counts_the_issues_of_each_status_and_skips_empty_ones(gh, capsys):
    gh()
    assert board.main(["show"]) == 0
    headings = [line for line in capsys.readouterr().out.splitlines() if not line.startswith(" ")]
    assert headings == ["Todo (1)", "In progress (1)", "QA (1)"]
