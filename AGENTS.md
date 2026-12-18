# Repository Instructions

## Skill authoring

Describe the intended outcome, adopted policies, constraints, and observable completion criteria. Leave implementation choices to the agent unless the sequence or method matters for correctness, safety, or the practice itself.

Keep each skill independently usable. Put essential decisions in `SKILL.md`, topic-specific guidance in bundled `references/`, and templates in `assets/`. Follow the [maintainer guidance](docs/maintainer-references.md#how-the-documentation-is-divided).

## Validation

For changes to `daiksud/agents`, do not perform the following checks or require them to complete an Issue or PR unless the user explicitly requests the specific check for that task.

- APM execution validation includes CLI `install` or `compile`, actual deployment for Codex or Copilot, and APM reference resolution.
- Independent validation includes additional validation through another agent, another execution context, or an independent simulated execution.

Ordinary PR review and required CI still apply. Static checks of Markdown, links, `apm.yml`, skill placement, and reference targets are allowed. Distinguish static review from execution and report unperformed checks as such.

## Owner decisions

Follow the [owner decision policy](docs/engineering-policies/review-automation.md#owner-decisions). If the owner requests human confirmation or a decision remains open outside the protected paths, include `Human-Decision: required` on its own line in a PR commit. Keep that marker when rewriting commits. Report the pending run to the owner. Never approve the `human-decision` environment on the owner's behalf or bypass a pending decision.

## Change records

Follow [decision-recording](skills/decision-recording/SKILL.md), the [local policy](docs/engineering-policies/change-records.md), and the [PR template](.github/pull_request_template.md). Keep repository documents current and record historical decisions in PRs and commits.

Write PR titles, bodies, and commit messages in English. Keep the opening decision and actual Validation status (`Not run` is valid for discretionary checks). Before creating or updating a PR, remove all HTML comments except the paired markers Devin Review adds around its badge. Honor the repository’s effective merge protections, preserve the final PR title and body verbatim in the merge or squash commit, and verify the saved message.
