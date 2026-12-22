"""Moves a board card when the developer acts on GitHub (D-087). Not written yet: tests first."""

from dataclasses import dataclass


class Ignore(Exception):
    """This event is not one that moves a card."""


class Problem(Exception):
    """A card should probably move, but the script cannot tell which one or cannot do it."""


class ApiError(Problem):
    def __init__(self, status, message):
        super().__init__(f"GitHub answered {status}: {message}")
        self.status = status


@dataclass(frozen=True)
class Move:
    issue: int
    status: str
    assignee: str
    answers_question: bool = False


def decide(event_name, event):
    raise NotImplementedError


def issue_of(pull_request):
    raise NotImplementedError


def apply(move, repository, api):
    raise NotImplementedError


def main(env, connect):
    raise NotImplementedError
