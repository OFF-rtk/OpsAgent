"""Reads the OpsAgent board and moves an issue's card, always as OFF-rtk-bot (sdlc.md, The board and Identities).

  python .claude/skills/opsagent-sdlc/scripts/board.py show
  python .claude/skills/opsagent-sdlc/scripts/board.py move 3 "In progress"

It looks ids up by name on every run, so a renamed or recreated column gives an error instead of a wrong move.
"""
import argparse
import json
import os
import subprocess
import sys

DEVELOPER, BOT = "OFF-rtk", "OFF-rtk-bot"
REPO, BOARD = "OpsAgent", 1

STATUS_FIELD = 'id field(name: "Status") { ... on ProjectV2SingleSelectField { id options { id name } } }'
CARD_STATUS = 'status: fieldValueByName(name: "Status") { ... on ProjectV2ItemFieldSingleSelectValue { name } }'
FIND_CARD = f"""query($owner: String!, $repo: String!, $board: Int!, $issue: Int!) {{
  user(login: $owner) {{ projectV2(number: $board) {{ {STATUS_FIELD} }} }}
  repository(owner: $owner, name: $repo) {{ issue(number: $issue) {{
    projectItems(first: 20) {{ nodes {{ id project {{ id }} {CARD_STATUS} }} }} }} }}
}}"""
LIST_CARDS = f"""query($owner: String!, $board: Int!, $cursor: String) {{
  user(login: $owner) {{ projectV2(number: $board) {{ {STATUS_FIELD}
    items(first: 100, after: $cursor) {{
      pageInfo {{ hasNextPage endCursor }}
      nodes {{ {CARD_STATUS} content {{ ... on Issue {{ number title assignees(first: 5) {{ nodes {{ login }} }} }} }} }}
    }} }} }}
}}"""


class BoardError(Exception):
    pass


def environment(token):
    """gh's environment: with the given token, or with none, so that gh shows the account that is really active."""
    env = {k: v for k, v in os.environ.items() if k not in ("GH_TOKEN", "GITHUB_TOKEN")}
    return {**env, "GH_TOKEN": token} if token else env


def run(args, token=None):
    try:
        done = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8", timeout=60,
                              env=environment(token))
    except (OSError, subprocess.TimeoutExpired) as error:
        raise BoardError(f"gh did not run: {type(error).__name__}") from None
    if done.returncode:
        raise BoardError(done.stderr.strip() or f"gh {args[0]} failed")
    return done.stdout


def bot_token():
    """The bot's login, after checking that the developer's own account is the active one."""
    accounts = json.loads(run(["auth", "status", "--json", "hosts"]))["hosts"].get("github.com", [])
    active = next((a["login"] for a in accounts if a["active"]), "nobody")
    if active != DEVELOPER:
        raise BoardError(f"the active gh account is {active}, not {DEVELOPER}. Stop and ask the developer to switch it.")
    token = run(["auth", "token", "--user", BOT]).strip()
    if not token:  # gh ignores an empty GH_TOKEN and would quietly write as the developer
        raise BoardError(f"no gh login for {BOT}")
    return token


def query(token, text, **variables):
    args = ["api", "graphql", "-f", f"query={text}"]
    for name, value in variables.items():
        args += ["-F" if isinstance(value, int) else "-f", f"{name}={value}"]
    return json.loads(run(args, token))["data"]


def move(token, issue, wanted):
    data = query(token, FIND_CARD, owner=DEVELOPER, repo=REPO, board=BOARD, issue=issue)
    board = data["user"]["projectV2"]
    options = {o["name"].lower(): o for o in board["field"]["options"]}
    option = options.get(wanted.lower())
    if not option:
        raise BoardError(f"no status '{wanted}'. The board has: " + ", ".join(o["name"] for o in options.values()))
    cards = data["repository"]["issue"]["projectItems"]["nodes"]
    card = next((c for c in cards if c["project"]["id"] == board["id"]), None)
    if not card:
        raise BoardError(f"issue {issue} has no card on the board")
    run(["project", "item-edit", "--id", card["id"], "--project-id", board["id"], "--field-id", board["field"]["id"],
         "--single-select-option-id", option["id"]], token)
    before = (card["status"] or {}).get("name", "no status")
    print(f"Issue {issue}: {before} -> {option['name']}")


def show(token):
    cards, page = [], {"endCursor": None, "hasNextPage": True}
    while page["hasNextPage"]:
        cursor = {"cursor": page["endCursor"]} if page["endCursor"] else {}
        board = query(token, LIST_CARDS, owner=DEVELOPER, board=BOARD, **cursor)["user"]["projectV2"]
        cards += board["items"]["nodes"]
        page = board["items"]["pageInfo"]
    for status in [o["name"] for o in board["field"]["options"]] + ["no status"]:
        here = [c["content"] for c in cards if (c["status"] or {}).get("name", "no status") == status and c["content"]]
        if here:
            print(f"{status} ({len(here)})")
        for issue in here:
            people = ", ".join(a["login"] for a in issue["assignees"]["nodes"]) or "nobody"
            print(f"  #{issue['number']} {issue['title']} ({people})")


def main(argv):
    parser = argparse.ArgumentParser(description="Read the OpsAgent board or move a card, as OFF-rtk-bot.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("show", help="list every card by status")
    mover = commands.add_parser("move", help="move an issue's card")
    mover.add_argument("issue", type=int)
    mover.add_argument("status", help='for example "In progress"')
    args = parser.parse_args(argv)

    token = ""
    try:
        token = bot_token()
        move(token, args.issue, args.status) if args.command == "move" else show(token)
    except BoardError as error:
        message = str(error).replace(token, "[token]") if token else str(error)
        print(f"Board: {message}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
