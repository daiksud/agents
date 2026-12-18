---
type: Policy
title: Review automation and merge protection
description: Bind Codex approval to the reviewed HEAD and leave merge eligibility to Rulesets.
---

## Current choice and applicability

This repository's [Codex approval workflow](../../.github/workflows/approve-codex-review.yml) submits an approval when all of these conditions hold:

1. Codex has reacted with 👍 on the PR.
2. The latest Codex Review Summary shows Code Review and Security Review as Completed.
3. Both full reviewed SHAs match the current PR HEAD.
4. This PR has no `github-actions[bot]` review in `APPROVED` or `DISMISSED` state for that full SHA.

GitHub's `user.login` identifies the Codex account. The latest Summary is selected by comment ID, and its Markdown status cells determine completion. After both signals are present, the workflow reads HEAD once and compares it with both full `commit_sha` fields in `codex-review-state:v1`. Missing, malformed or ambiguous commit metadata withholds approval. It submits the verified SHA as `commit_id` and requires the approval response to confirm that commit. Base, timestamps, receipts, finding flags, earlier requests and requested changes are not additional conditions.

Summary creation/edits and completed `ci-pr` runs trigger evaluation. CI success is a merge-protection concern. A Summary can update before its reaction appears, so the workflow waits with six retries at 30-second intervals. Each attempt reads Summary and reaction once, and reads HEAD only when both signals are present; it does not reread the signals before submission. A thumbs-up alone is not an `issue_comment` trigger; after polling ends, a later Summary or `ci-pr` completion event is needed. Per-PR concurrency serializes jobs. Before POST, the workflow reads all pages of this PR's review history once. Existing automatic approvals count without a body marker. A dismissed approval is never restored for the same HEAD, even after another Codex review. Another HEAD, PR or reviewer has separate history; nonapproval states do not suppress approval. History-read failures fail the run without approving.

## Owner decisions

The [decision workflow](../../.github/workflows/risk-review.yml) reports a separate `risk-review` commit status on the pull request's head. It runs after a successful `ci-pr` run for a same-repository PR targeting `main`. It uses the policy from the default branch and reads PR metadata through the API. It never checks out or executes the proposed changes.

The [policy](../../.github/decision.py) requires the repository owner's decision for changes to:

- Workflows, dependency locks, repository controls and review automation under `.github/`.
- `AGENTS.md`, `CODEOWNERS`, `docs/CODEOWNERS` and `docs/engineering-policies/`.
- The package manifest `apm.yml`, the CI toolchain files `mise.toml` and `mise.lock`, and the workflow tests under `tests/`.

Renames include both paths. Incomplete file or commit listings require owner review. To flag a decision outside these paths, include the following line in any commit in the PR. Keep the marker when rewriting history. Adding it in a new commit invalidates checks on the old head.

```text
Human-Decision: required
```

For an ordinary change the check succeeds automatically. For a flagged change, open the check's **Details** and use **Review deployments** for the `human-decision` environment. Inspect the PR number and head SHA in the job name. Only the repository owner may authorize the job. The owner can decide on their own PR. Agents must never submit this approval. No deployment or release takes place.

For a flagged change, the status stays pending until the workflow confirms the owner's approval for that run and the same open PR, base and head. A rejection, missing approval or failed lookup cannot produce success. If a run is interrupted, rerun PR CI for the current revision. Commit statuses survive PR edits and are shared across PRs with the same head, so put any new decision on a new commit.

This control assumes only the trusted owner can publish workflows in this repository. GitHub Actions shares a publisher identity across workflows. Restricting the required status to that app cannot authenticate an individual workflow. Before granting branch write access to another contributor or automation, move the publisher to a dedicated GitHub App whose credentials are inaccessible to PR jobs and require its identity on the ruleset.

## Ruleset responsibility

Check the [default Ruleset](https://github.com/daiksud/agents/rules/22615823) and the rules effective on the target branch for required approvals, Code Owner review, stale approval dismissal, resolved review threads, base synchronization, required checks, code scanning and code quality. Account for any applicable bypass permissions when assessing enforcement. The [PR workflow](../../.github/workflows/ci-pr.yml) reports `pass` independently of reviews and CodeQL. Require `risk-review` from GitHub Actions separately so that bot approval cannot substitute for a pending decision. Installing this package leaves the receiving repository's settings unchanged.

GitHub's [stale approval rule](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches#require-pull-request-reviews-before-merging) concerns the approved diff and merge-base changes, not every SHA change in isolation. [Strict required checks](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets#require-status-checks-to-pass-before-merging) require base synchronization before merging; they do not prove which diff Codex reviewed.

## Rationale and trade-offs

Full-SHA equality prevents a retained review for another commit from approving the current HEAD. Receipt validation, finding flags, base tracking and request-cycle bookkeeping remain outside this workflow. API failures are reported as failures; a successful run can withhold approval when evidence is absent or the reviewed SHAs differ.

Completed same-HEAD results and an existing thumbs-up remain reusable after a base change when this HEAD has no automatic approval history, including when other metadata or earlier comments describe findings. A newly issued approval therefore does not prove which diff was reviewed. Verification and POST are separate operations. A later push cannot retarget the submitted `commit_id`, but the HEAD can change between these operations. There is no extra reread if the Summary or reaction changes after its read. Checking review history does not reserve the approval against other writers. The workflow does not withdraw approvals or bypass merge protection.

## Review, integration and recovery

Follow [GitHub XP](../../skills/github-xp/SKILL.md) within the requested scope. Monitoring alone is read-only. When responsible for integration, address outstanding findings even after approval, honor the branch protections, and ensure any required human decision precedes the merge. Automatic approval alone does not establish that a person accepted a risk.

Use the [change-record policy](change-records.md) and [PR template](../../.github/pull_request_template.md) to keep the decision, reasons and actual validation status current. Preserve the final PR title and body verbatim in the merge or squash commit and verify the saved message.

Follow [integration and recovery](../../skills/github-xp/references/integration-and-recovery.md) to check CI on the actual mainline commit. If CI fails, prioritize recovery and pause dependent integration. Report the failed run and the recovery result separately. A revert can restore mainline health while leaving the requested change outstanding.
