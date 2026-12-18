"""Check which PR changes can proceed without an owner's decision."""

import json
import os
import sys
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".github"))
from decision import classify, confirm, needs_owner, owner_approved, same_revision


class DecisionTests(unittest.TestCase):
    def setUp(self):
        self.pr = {"number": 13, "state": "open", "base": {"ref": "main", "sha": "a" * 40},
                   "head": {"sha": "b" * 40}, "changed_files": 1, "commits": 1}
        self.files = [{"filename": "skills/testing/SKILL.md", "status": "modified"}]
        self.commits = [{"commit": {"message": "docs: improve testing"}}]

    def test_ordinary_skill_and_document_changes_do_not_need_a_second_approval(self):
        for name in ("skills/github-repo/references/security.md", "README.md"):
            self.files[0]["filename"] = name
            self.assertFalse(needs_owner(self.pr, self.files, self.commits))

    def test_changes_to_controls_require_an_owner_even_if_renamed_or_deleted(self):
        for name in (".github/workflows/new.yml", ".github/workflows/actions.lock",
                     ".github/decision.py", ".github/CODEOWNERS", "AGENTS.md",
                     "docs/engineering-policies/review-automation.md", "mise.toml", "mise.lock",
                     "tests/test_workflow_behavior.sh", "apm.yml"):
            with self.subTest(path=name):
                self.assertTrue(needs_owner(self.pr, [{"filename": name, "status": "removed"}], self.commits))
                move = {"filename": "docs/example.md", "status": "renamed", "previous_filename": name}
                self.assertTrue(needs_owner(self.pr, [move], self.commits))

    def test_explicit_request_survives_a_followup_commit(self):
        self.pr["commits"] = 2
        self.commits.insert(0, {"commit": {"message": "docs: change contract\n\nHuman-Decision: required"}})
        self.assertTrue(needs_owner(self.pr, self.files, self.commits))

    def test_incomplete_or_invalid_evidence_cannot_clear_the_gate(self):
        self.assertTrue(needs_owner(self.pr, [], self.commits))
        self.assertTrue(needs_owner(self.pr, self.files, []))
        self.assertTrue(needs_owner(self.pr, [{"status": "renamed", "filename": "README.md"}], self.commits))
        self.assertTrue(needs_owner(self.pr, [{}], self.commits))
        self.assertTrue(needs_owner(self.pr, self.files, [{}]))

    def test_check_is_pending_only_for_protected_changes(self):
        self.pr["head"].update(ref="feature", repo={"id": 5})
        run = {"head_sha": self.pr["head"]["sha"], "head_repository": {"id": 5}, "head_branch": "feature"}
        with tempfile.TemporaryDirectory() as tmp:
            event = Path(tmp) / "event"
            event.write_text(json.dumps({"workflow_run": run}))
            for path, protected in (("README.md", False), (".github/decision.py", True)):
                output = Path(tmp) / "output"
                output.write_text("")
                self.files[0]["filename"] = path
                env = {"GITHUB_EVENT_PATH": str(event), "GITHUB_OUTPUT": str(output),
                       "GITHUB_SERVER_URL": "https://github.com", "GITHUB_REPOSITORY": "owner/repo",
                       "GITHUB_RUN_ID": "123"}
                with patch.dict(os.environ, env), patch("decision.pages", side_effect=[[self.pr], self.files, self.commits]), \
                        patch("decision.api", side_effect=[self.pr, self.pr, {"id": 321}]) as api:
                    classify()
                check = api.call_args.kwargs
                self.assertEqual(api.call_args.args, ("statuses/" + run["head_sha"], "POST"))
                self.assertEqual(check["context"], "risk-review")
                self.assertEqual(check["target_url"], "https://github.com/owner/repo/actions/runs/123")
                if protected:
                    self.assertEqual(check["state"], "pending")
                    self.assertNotIn("conclusion", check)
                    self.assertIn("number=13", output.read_text())
                else:
                    self.assertEqual(check["state"], "success")
                    self.assertEqual(output.read_text(), "")

    def test_only_the_reviewed_revision_can_finish_the_check(self):
        approvals = [{"state": "approved", "user": {"login": "owner"},
                      "environments": [{"name": "human-decision"}]}]
        env = {"GITHUB_RUN_ID": "123", "GITHUB_REPOSITORY_OWNER": "owner", "PR_NUMBER": "13",
               "REVIEW_HEAD": "b" * 40, "REVIEW_BASE": "a" * 40,
               "GITHUB_SERVER_URL": "https://github.com", "GITHUB_REPOSITORY": "owner/repo"}
        with patch.dict(os.environ, env):
            with patch("decision.api", side_effect=[approvals, self.pr, {}]) as api:
                confirm()
                self.assertEqual(api.call_args.args, ("statuses/" + "b" * 40, "POST"))
                self.assertEqual(api.call_args.kwargs["state"], "success")
            for evidence in ([[]], [approvals, {**self.pr, "state": "closed"}]):
                with patch("decision.api", side_effect=evidence) as api:
                    with self.assertRaises(RuntimeError):
                        confirm()
                    self.assertFalse(any("POST" in call.args for call in api.call_args_list))

    def test_decision_is_bound_to_the_open_pr_and_both_revisions(self):
        self.assertTrue(same_revision(self.pr, self.pr))
        for patch in ({"number": 42}, {"state": "closed"}, {"head": {"sha": "c" * 40}},
                      {"base": {"ref": "main", "sha": "d" * 40}},
                      {"base": {"ref": "another", "sha": "a" * 40}}):
            self.assertFalse(same_revision(self.pr, {**self.pr, **patch}))

    def test_only_owner_approval_for_the_protected_environment_counts(self):
        approval = {"state": "approved", "user": {"login": "owner"},
                    "environments": [{"name": "human-decision"}]}
        self.assertTrue(owner_approved([approval], "owner"))
        self.assertFalse(owner_approved([], "owner"))
        for patch in ({"state": "rejected"}, {"user": {"login": "github-actions[bot]"}},
                      {"environments": [{"name": "staging"}]}):
            self.assertFalse(owner_approved([{**approval, **patch}], "owner"))
