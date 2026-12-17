"""Exercise the PR body check shipped in each standalone workflow."""

import os
from pathlib import Path
import subprocess
import textwrap
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = (
    ".github/workflows/ci-pr.yml",
    "skills/decision-recording/assets/commitlint.yml",
    "skills/versioning/assets/commitlint.yml",
)
BEGIN = "<!-- devin-review-badge-begin -->"
END = "<!-- devin-review-badge-end -->"
LINK = '<a href="https://app.devin.ai/review/owner/repo/pull/7">Devin Review</a>'
BADGE = f"{BEGIN}\n\n---\n\n{LINK}\n{END}"


def comment_check(workflow):
    source = (ROOT / workflow).read_text()
    step = source.split("PR_BODY: ${{ github.event.pull_request.body }}", 1)[1]
    script = step.split("\n      - ", 1)[0].split("run: |\n", 1)[1]
    return textwrap.dedent(script)


class PrBodyWorkflowTests(unittest.TestCase):
    def check_body(self, body, expected):
        for workflow in WORKFLOWS:
            with self.subTest(workflow=workflow, body=body):
                result = subprocess.run(
                    ["bash", "-eo", "pipefail", "-c", comment_check(workflow)],
                    env={**os.environ, "PR_BODY": body}, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)

    def test_plain_body_and_devin_review_badge_pass(self):
        self.check_body("Summary\n\n## Validation\n\nPassed.", 0)
        self.check_body(f"Summary\n\n{BADGE}", 0)
        self.check_body(f"{BEGIN}\r\n{LINK}{END}\r\nMore text", 0)

    def test_badge_does_not_hide_other_comments(self):
        self.check_body(f"<!-- instructions -->\n{BADGE}", 1)
        self.check_body(f"{BEGIN}\n<!-- hidden -->\n{END}", 1)
        self.check_body(f"{BADGE}\n<!-- unfinished", 1)
        self.check_body("```html\n<!-- example -->\n```", 1)

    def test_only_one_exact_ordered_pair_is_allowed(self):
        for body in (BEGIN, END, END + BEGIN, BEGIN + BADGE, BADGE + BADGE, "<!-- devin-review-badge-other -->"):
            self.check_body(body, 1)
