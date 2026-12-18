"""Publish a merge check for a PR without loading code from its branch."""

import json
import os
from pathlib import Path
import re
import subprocess
import sys

CONTROL_PATHS = {".github", "AGENTS.md", "CODEOWNERS", "docs/CODEOWNERS",
                 "apm.yml", "mise.toml", "mise.lock"}
CONTROL_DIRS = (".github/", "docs/engineering-policies/", "tests/")
REQUEST = re.compile(r"^Human-Decision:[ \t]*required[ \t]*$", re.I | re.M)


def needs_owner(pr, files, commits):
    # The files and commits endpoints can truncate even paginated results.
    if not files or not commits or len(files) != pr["changed_files"] or len(commits) != pr["commits"]:
        return True
    for change in files:
        if change.get("status") not in {"added", "modified", "removed", "renamed", "copied"}:
            return True
        paths = [change.get("filename")]
        if change.get("status") == "renamed" or "previous_filename" in change:
            paths.append(change.get("previous_filename"))
        if any(not path or path in CONTROL_PATHS or path.startswith(CONTROL_DIRS) for path in paths):
            return True
    for item in commits:
        message = item.get("commit", {}).get("message")
        if not isinstance(message, str) or REQUEST.search(message.replace("\r\n", "\n")):
            return True
    return False


def owner_approved(reviews, owner):
    return any(review["state"] == "approved" and review["user"]["login"] == owner
               and any(env["name"] == "human-decision" for env in review["environments"])
               for review in reviews)


def same_revision(expected, current):
    return (current["state"] == "open" and current["number"] == expected["number"]
            and current["head"]["sha"] == expected["head"]["sha"]
            and current["base"]["sha"] == expected["base"]["sha"]
            and current["base"]["ref"] == expected["base"]["ref"])


def api(path, method="GET", **fields):
    args = ["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/{path}", "--method", method]
    payload = None
    if fields:
        args += ["--input", "-"]
        payload = json.dumps(fields)
    result = subprocess.run(args, input=payload, capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


def pages(path):
    result = subprocess.run(["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/{path}?per_page=100",
                             "--paginate", "--slurp"], capture_output=True, text=True, check=True)
    return [item for page in json.loads(result.stdout) for item in page]


def classify():
    run = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())["workflow_run"]
    head = run["head_sha"]
    # A workflow_run event may have no pull_requests, including for same-repo PRs.
    matches = [pr["number"] for pr in pages(f"commits/{head}/pulls")
               if pr["state"] == "open" and pr["base"]["ref"] == "main"
               and pr["head"]["sha"] == head and pr["head"]["ref"] == run["head_branch"]
               and pr["head"]["repo"]["id"] == run["head_repository"]["id"]]
    if not matches:
        print("No open PR to main for this run.")
        return
    number, = matches
    path = f"pulls/{number}"
    pr = api(path)
    if pr["head"]["sha"] != head or pr["base"]["ref"] != "main":
        raise RuntimeError("PR moved before classification")
    required = needs_owner(pr, pages(f"{path}/files"), pages(f"{path}/commits"))
    if not same_revision(pr, api(path)):
        raise RuntimeError("PR moved during classification")

    url = f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    outcome = {"status": "in_progress"} if required else {"status": "completed", "conclusion": "success"}
    title = "Owner approval required" if required else "No protected changes"
    check = api("check-runs", "POST", name="risk-review", head_sha=head, details_url=url,
                output={"title": title, "summary": f"PR #{number} at {head}"}, **outcome)
    print(f"PR #{number} at {head}: {title}")
    if required:
        with open(os.environ["GITHUB_OUTPUT"], "a") as output:
            print(f"number={number}\nbase={pr['base']['sha']}\ncheck={check['id']}", file=output)


def confirm():
    run = os.environ["GITHUB_RUN_ID"]
    if not owner_approved(api(f"actions/runs/{run}/approvals"), os.environ["GITHUB_REPOSITORY_OWNER"]):
        raise RuntimeError("No owner decision on this run")
    number = int(os.environ["PR_NUMBER"])
    head = os.environ["REVIEW_HEAD"]
    expected = {"number": number, "base": {"ref": "main", "sha": os.environ["REVIEW_BASE"]},
                "head": {"sha": head}}
    if not same_revision(expected, api(f"pulls/{number}")):
        raise RuntimeError("PR moved while awaiting the owner")
    api(f"check-runs/{int(os.environ['CHECK_ID'])}", "PATCH", status="completed", conclusion="success",
        output={"title": "Owner approved", "summary": f"PR #{number} at {head} in run {run}"})


if __name__ == "__main__":
    {"classify": classify, "confirm": confirm}[sys.argv[1]]()
