"""Moves a board card when the developer acts on GitHub (D-087).

Run by .github/workflows/board.yml. It reads the event GitHub saved for the run and handles three:

- the developer comments on a `needs-input` issue: In progress, assigned to the bot, label removed;
- the developer requests changes on a PR: the PR's issue to In progress, assigned to the bot;
- the developer merges a PR: the PR's issue to Production verification, assigned to the developer.

Agents move their own cards, and nothing here closes an issue.

The repository is public, so comments, PR descriptions and branch names can come from anyone. They
are only searched for an issue number. They are never run, and never printed, because Actions acts
on lines such as `::error::` that it finds in a log.
"""

import json
import os
import re
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass

DEVELOPER = "OFF-rtk"
BOT = "OFF-rtk-bot"
BOARD_OWNER = "OFF-rtk"
BOARD_NUMBER = 1
QUESTION_LABEL = "needs-input"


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
    review_of: int | None = None  # the reviewed PR's number


# --- Which move does this event ask for? No network here. ---


def decide(event_name, event):
    if event["sender"]["login"] != DEVELOPER:
        raise Ignore(f"only {DEVELOPER}'s actions move cards.")

    match (event_name, event["action"]):
        case ("issue_comment", "created"):
            issue = event["issue"]
            if "pull_request" in issue:
                raise Ignore("the comment is on a pull request, not on an issue.")
            if not has_question(issue):
                raise Ignore(f"the issue is not labelled {QUESTION_LABEL}.")
            return Move(issue["number"], "In progress", BOT, answers_question=True)

        case ("pull_request_review", "submitted"):
            if event["review"]["state"] != "changes_requested":
                raise Ignore("the review does not request changes.")
            refuse_fork(event)
            pull_request = event["pull_request"]
            return Move(
                issue_of(pull_request), "In progress", BOT, review_of=pull_request["number"]
            )

        case ("pull_request_target", "closed"):
            pull_request = event["pull_request"]
            if not pull_request["merged"]:
                raise Ignore("the pull request was closed without merging.")
            if pull_request["base"]["ref"] != event["repository"]["default_branch"]:
                raise Ignore("the pull request was not merged into the default branch.")
            refuse_fork(event)
            return Move(issue_of(pull_request), "Production verification", DEVELOPER)

    raise Ignore("this event does not move cards.")


def has_question(issue):
    return any(label["name"] == QUESTION_LABEL for label in issue["labels"])


def refuse_fork(event):
    """Our PRs come from branches in this repository. A stranger's fork may not name our issues."""
    head = event["pull_request"]["head"]["repo"]  # None when the fork was deleted
    if head is None or head["full_name"] != event["repository"]["full_name"]:
        raise Ignore("the pull request comes from a fork.")


def issue_of(pull_request):
    """The issue number, only when the branch name and the description name the same one."""
    branch = re.match(r"([1-9][0-9]{0,8})-.", pull_request["head"]["ref"])
    if not branch:
        raise Problem("the branch name does not start with '<issue number>-'. No card was moved.")
    number = int(branch[1])

    lines = re.findall(
        r"^[ \t]*Part of #([0-9]{1,9})(?![0-9])",
        pull_request["body"] or "",
        re.MULTILINE | re.IGNORECASE,
    )
    if not lines:
        raise Problem(
            f"the description has no 'Part of #{number}' line to confirm the branch name. "
            "No card was moved."
        )
    others = sorted({int(line) for line in lines} - {number})
    if others:
        named = ", ".join(f"#{other}" for other in others)
        raise Problem(
            f"the branch name says issue #{number} but the description says part of {named}. "
            "No card was moved."
        )
    return number


# --- Carry it out ---

BOARD_QUERY = """
query($owner: String!, $number: Int!) {
  user(login: $owner) {
    projectV2(number: $number) {
      id
      field(name: "Status") { ... on ProjectV2SingleSelectField { id options { id name } } }
    }
  }
}"""

# Returns the card that is already there when the issue is on the board.
FIND_CARD = """
mutation($project: ID!, $issue: ID!) {
  addProjectV2ItemById(input: {projectId: $project, contentId: $issue}) { item { id } }
}"""

SET_STATUS = """
mutation($project: ID!, $card: ID!, $field: ID!, $option: String!) {
  updateProjectV2ItemFieldValue(input: {
    projectId: $project, itemId: $card, fieldId: $field, value: {singleSelectOptionId: $option}
  }) { projectV2Item { id } }
}"""


def apply(move, repository, api):
    issue_path = f"/repos/{repository}/issues/{move.issue}"

    # The event is a snapshot, so ask how things are now. That stops a late or repeated run once
    # the PR is no longer open, the issue is closed or the question is answered. It does not stop
    # every one: an old review run still moves the card while its PR is open, for example in QA.
    if move.review_of is not None:
        pull_request = api("GET", f"/repos/{repository}/pulls/{move.review_of}")
        if pull_request["state"] != "open":  # a merged PR is "closed" too
            raise Ignore(f"pull request #{move.review_of} is no longer open.")
    issue = api("GET", issue_path)
    if "pull_request" in issue:
        raise Problem(f"#{move.issue} is a pull request, not an issue. No card was moved.")
    if issue["state"] == "closed":
        raise Problem(f"issue #{move.issue} is closed, so its card stays where it is.")
    if move.answers_question and not has_question(issue):
        raise Ignore(f"the question on issue #{move.issue} was already answered.")

    set_status(move, issue["node_id"], api)
    api("PATCH", issue_path, {"assignees": [move.assignee]})
    if move.answers_question:
        # Last on purpose: while the label is there, a run that failed halfway can be run again.
        try:
            api("DELETE", f"{issue_path}/labels/{QUESTION_LABEL}")
        except ApiError as error:
            if error.status != 404:  # 404: another run removed it a moment ago
                raise


def set_status(move, issue_id, api):
    board = graphql(api, BOARD_QUERY, owner=BOARD_OWNER, number=BOARD_NUMBER)["user"]["projectV2"]
    options = {option["name"]: option["id"] for option in board["field"]["options"]}
    if move.status not in options:
        raise Problem(f"the board has no '{move.status}' status. No card was moved.")

    added = graphql(api, FIND_CARD, project=board["id"], issue=issue_id)
    graphql(
        api,
        SET_STATUS,
        project=board["id"],
        card=added["addProjectV2ItemById"]["item"]["id"],
        field=board["field"]["id"],
        option=options[move.status],
    )


def graphql(api, query, **variables):
    answer = api("POST", "/graphql", {"query": query, "variables": variables})
    if answer.get("errors"):  # GraphQL reports errors inside a 200 answer
        raise Problem("GitHub refused: " + "; ".join(e["message"] for e in answer["errors"]))
    return answer["data"]


def connect_to_github(token):
    def api(method, path, body=None):
        request = urllib.request.Request(
            "https://api.github.com" + path,
            method=method,
            data=None if body is None else json.dumps(body).encode(),
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "Content-Type": "application/json",
                "User-Agent": "opsagent-board-automation",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            raise ApiError(error.code, error.reason) from error
        except OSError as error:  # no connection, or no answer in time
            raise Problem(f"could not reach GitHub: {error}") from error

    return api


def main(env, connect=connect_to_github):
    with open(env["GITHUB_EVENT_PATH"], encoding="utf-8") as file:
        event = json.load(file)
    try:
        move = decide(env["GITHUB_EVENT_NAME"], event)
        if not env.get("PROJECT_TOKEN"):
            raise Problem("the PROJECT_TOKEN secret is empty or missing. No card was moved.")
        apply(move, event["repository"]["full_name"], connect(env["PROJECT_TOKEN"]))
    except Ignore as reason:
        print(f"No move: {reason}")
        return 0
    except Problem as problem:
        # A red run is what makes GitHub notify the developer; a green one would hide this.
        print(f"::error::{problem}")
        return 1
    print(f"Issue #{move.issue}: {move.status}, assigned to {move.assignee}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(os.environ))
