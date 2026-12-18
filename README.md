---
type: Guide
title: daiksud/agents
description: Installation and use of shared Skills through APM.
sources:
  - id: github-token-events
    resource: https://docs.github.com/en/actions/concepts/security/github_token
  - id: skill-independence
    resource: https://github.com/daiksud/agents/issues/285
  - id: apm-install
    resource: https://microsoft.github.io/apm/reference/cli/install/
  - id: apm-virtual-packages
    resource: https://microsoft.github.io/apm/consumer/install-packages/
---

This repository shares task-specific [Skills](skills/) through APM.

## Artifact language

The installable Skills use Japanese. Follow the target repository's language conventions for produced artifacts.

## Maintainer references

[Maintainer references](docs/maintainer-references.md) index existing source and maintenance material. Current authoring guidance and its sources are bundled with [documentation](skills/documentation/SKILL.md). Ordinary tasks use each skill's own references.

## Prerequisites

Choose the APM targets for your environment. The [installation examples](#installation) use Codex and GitHub Copilot. Keep each skill's bundled references and assets with its `SKILL.md`.

## Choose a skill

The skills below are installable through APM. Each is independently usable without installing the others.[^skill-independence]

| Task | Skill |
| --- | --- |
| Maintain user and contributor documentation and trace requirements to code and tests | [documentation](skills/documentation/SKILL.md) |
| Assess development practices, architecture, team dependencies, or the impact of AI on delivery, quality, and cost | [engineering-assessment](skills/engineering-assessment/SKILL.md) |
| Use Extreme Programming practices individually or with a team | [extreme-programming](skills/extreme-programming/SKILL.md) |
| Manage feature requirements, tasks, and incremental integration on GitHub using XP | [github-xp](skills/github-xp/SKILL.md) |
| Design tests for observable behavior, assess fault detection, reproduce regressions, and diagnose flaky tests | [testing](skills/testing/SKILL.md) |
| Review a change for regressions, security risks, and obstacles to maintenance without modifying it | [code-review](skills/code-review/SKILL.md) |
| Assess or restrict a coding agent’s access to data, tools, and external services | [agent-security](skills/agent-security/SKILL.md) |
| Write and review PRs and commits that explain decisions and the evidence behind them | [decision-recording](skills/decision-recording/SKILL.md) |
| Design delivery pipelines, artifact security checks, and post-deployment verification | [continuous-delivery](skills/continuous-delivery/SKILL.md) |
| Configure Conventional Commits, Semantic Versioning, and automatic version calculation | [versioning](skills/versioning/SKILL.md) |
| Set up commitlint and optionally require its check | [decision-recording](skills/decision-recording/SKILL.md) or [versioning](skills/versioning/SKILL.md) |
| Assess or configure GitHub repository settings, agent permissions, approvals, and supporting `.github` files | [github-repo](skills/github-repo/SKILL.md) |

Use [engineering-assessment](skills/engineering-assessment/SKILL.md) to explain where work stalls and which improvement is worth trying. Its [AI impact example](skills/engineering-assessment/references/ai-impact.md) compares elapsed time, human effort, defects, and cost across similar changes. An assessment alone leaves the repository, Issues, and settings unchanged.

XP starts behavior changes with a failing test, prioritizes recovery when shared builds or tests fail, and recommends human pair programming (two people agreeing on prompts and reviewing results together, with AI as a shared tool) while allowing solo developers to proceed independently.

GitHub XP tracks features and tasks in linked Issues. Development normally continues through auto-merge and [CI verification on each merged commit](skills/github-xp/references/integration-and-recovery.md#マージ後のciを確認する). A change that needs a human decision must wait for that decision before merging, even if automated reviews pass. CI failures pause development and downstream integration until recovery succeeds. Monitoring alone is read-only, even on failure. When asked only to open a [stacked PR](skills/github-xp/references/stacked-prs.md), leave auto-merge and queue settings on other PRs untouched.

Follow the target repository’s documentation conventions and existing documents. The [placement guide](skills/documentation/references/placement.md) sets defaults for new layouts, including [one Markdown with Gherkin file per feature](skills/documentation/references/writing.md#利用者に提供する機能の振る舞いを書く). Its directory README rules apply when organizing repository navigation.

The [continuous-delivery guide](skills/continuous-delivery/references/workflow-design.md) covers deployment of each main push, reuse of verified artifacts, and manually initiated releases with versions calculated automatically from commit history. The [versioning rules](skills/versioning/references/semantic-versioning.md) include [examples for checking the calculated version](skills/versioning/references/semantic-versioning.md#採番の検証例). Requests for commit conventions and linting alone stay within that scope.

[^skill-independence]: [Independent skill guidance and versioning responsibilities](https://github.com/daiksud/agents/issues/285).

## Temporarily archived skills

APM discovers installable skills under `skills/`. The following bundles remain under `archived-skills/` for later refinement and are excluded from installation.

| Task | Archived skill |
| --- | --- |
| Clarify domain rules, examples, and acceptance conditions | [behavior-specification](archived-skills/behavior-specification/SKILL.md) |
| Estimate work in relative story points | [estimate-story-points](archived-skills/estimate-story-points/SKILL.md) |
| Record plans, Issues, and work-item decisions | [issue-management](archived-skills/issue-management/SKILL.md) |
| Implement behavior and contracts | [software-development](archived-skills/software-development/SKILL.md) |
| Consult archived authoring and structured-specification guidance | [document-authoring](archived-skills/document-authoring/SKILL.md) |
| Deliver approved changes through PRs, review, CI, and main verification | [change-delivery](archived-skills/change-delivery/SKILL.md) |

Use [documentation](skills/documentation/SKILL.md) for current documentation work. The archived `document-authoring` bundle remains available as reference material and is excluded from package installation.

## Installation

[yomiyasu](https://github.com/nanaism/yomiyasu/tree/main/skills/yomiyasu) is an optional, separately installed skill for refining Japanese prose.

```bash
apm install --global --target codex,copilot daiksud/agents
```

To install only [github-repo](skills/github-repo/SKILL.md), specify its skill directory. Its bundled references and assets provide the guidance for repository settings and supporting configuration.[^apm-install][^apm-virtual-packages]

```bash
apm install --global --target codex,copilot daiksud/agents/skills/github-repo
```

[^apm-install]: [APM command reference](https://microsoft.github.io/apm/reference/cli/install/) documents global installation and explicit targets.
[^apm-virtual-packages]: [APM package installation](https://microsoft.github.io/apm/consumer/install-packages/) documents skill subdirectory references. See the [source mapping](docs/skill-sources/github-repo.md#standalone-installation) for the documentation-check scope.

## Skills and GitHub protection settings

Each repository manages its own rulesets and required checks. Installing a skill leaves those settings unchanged.

[github-repo](skills/github-repo/SKILL.md) compares effective settings and repository files with personal MUST, SHOULD, and MAY criteria. Diagnosis is read-only. Apply only authorized changes and verify the resulting settings. File changes follow the target repository’s delivery rules.

This repository requires `pass` and `risk-review` on PRs to `main`. [PR validation](.github/workflows/ci-pr.yml) follows `draft → commit-stage → ready → acceptance-stage → pass`. It checks the PR body, verifies the workflow lockfile, runs workflow tests and Markdown lint, marks the PR ready, and checks local links including frontmatter. Creation, new commits, reopening, and PR edits trigger validation. Each stage requires its predecessor to succeed. Failed, cancelled, or unexpectedly skipped validation prevents `pass` from succeeding. Fork and Dependabot PRs follow the same state transitions. A denied transition fails the run. [Main-push validation](.github/workflows/ci.yml) runs the workflow tests and Markdown lint.

The [Owner decisions ruleset](https://github.com/daiksud/agents/rules/29863961) requires the `risk-review` status from GitHub Actions. The [decision policy](docs/engineering-policies/review-automation.md#owner-decisions) covers repository automation, policies, ownership, the package manifest and CI inputs. To request the same protection for another PR, include `Human-Decision: required` on its own line in a commit message. The status links to the run where the owner can approve the `human-decision` environment. Ordinary changes clear this check automatically.

When changing workflow dependencies, regenerate [the lockfile](.github/workflows/actions.lock) with `gh actions-lock`, review the resolved identities and revisions, and commit it with the workflows. PR CI runs `gh actions-lock --verify`. The [workflow lock policy](https://github.com/daiksud/agents/settings/actions/rules/35494) covers files under `.github/workflows/`. Full-length SHA enforcement also remains enabled.

The PR workflow reports `pass` independently of reviews and CodeQL. The [default ruleset](https://github.com/daiksud/agents/rules/22615823) requires `pass` and defines the approval, code scanning and code quality requirements for merging. See [AGENTS.md](AGENTS.md) for repository-specific validation and change-record requirements.

## Codex approval automation

[The approval workflow](.github/workflows/approve-codex-review.yml) approves when Codex has reacted with 👍, the latest Codex Review Summary shows both Code Review and Security Review as Completed, and both full reviewed SHAs match the current PR HEAD. It reads the visible status cells and the Summary's full `commit_sha` fields, and identifies Codex by its GitHub login. Finding flags, receipts, timestamps, base and prior requests are not extra conditions. Before POST, it checks all pages of this PR's review history; an existing `github-actions[bot]` review in `APPROVED` or `DISMISSED` state for the same full SHA suppresses another approval, without requiring a body marker.

Summary creation/edits and completed `ci-pr` runs trigger evaluation, regardless of the CI run's conclusion. If the reaction has not arrived, it retries every 30 seconds, at most six times. Once both signals are present, it reads HEAD once and submits that verified SHA as `commit_id`; it does not reread Summary or reaction before submission. Per-PR concurrency serializes runs. Same-HEAD rereviews do not restore a dismissed automatic approval; another HEAD or PR has its own history. The history check and POST are not an atomic reservation against other writers. [Review automation responsibilities](docs/engineering-policies/review-automation.md) records the policy and its limits.

The approval workflow has no `workflow_call` entry point. CI owns its Draft/Ready operations directly in `ci-pr.yml`. Each PR has workflow-level concurrency with `cancel-in-progress: true`, without HEAD/base checks, coordination with approval, or recovery to Draft after a failure. Cancellation is not an atomic latest-HEAD guarantee. Failed acceptance leaves the PR Ready but the required `pass` check unsuccessful. CI contains no review-wait loop and does not merge PRs. GitHub suppresses most workflow events caused by `GITHUB_TOKEN`, so CI changes Draft/Ready directly rather than relying on a later Ready event.[^github-token-events]

[^github-token-events]: GitHub documents the workflow event suppression rules for repository `GITHUB_TOKEN` operations.

## Decision records and current guidance

[decision-recording](skills/decision-recording/SKILL.md) covers current guidance in documents, decisions in PRs and commits, implementation constraints in comments, behavior in code, and observable contracts in tests. The [PR template](skills/decision-recording/assets/pull_request_template.md), [local instruction example](skills/decision-recording/assets/agents-decision-records.md), and [GitHub settings guide](skills/decision-recording/references/github-settings.md) can be used independently.

In this repository, follow the [local policy](docs/engineering-policies/change-records.md) and [PR template](.github/pull_request_template.md). Keep the opening decision and validation status. Remove all HTML comments except the paired markers Devin Review adds around its badge. Preserve the final PR title and body in the commit created at merge. `Not run` applies to discretionary checks. Required CI and the exclusions in [AGENTS.md](AGENTS.md) still apply.

The [decision-recording](skills/decision-recording/references/commitlint.md) and [versioning](skills/versioning/references/commitlint.md) guides each bundle the same PR workflow. Both check the PR commits and the combined title and body unless the target repository explicitly specifies a different scope. A separate step enforces the same HTML comment rule, including the Devin Review badge exception. If the check is required with a merge queue, report the required check for both PRs and merge groups.
