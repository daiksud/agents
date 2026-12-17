---
type: Policy
title: Change records
description: Current working information in files and self-contained design judgments in commits.
---

## Current working guidance

Repository documents contain the effective technologies, specifications, rules, responsibilities, editable boundaries, and procedures that a contributor joining today needs. Update the relevant topic in place. Do not add adoption narratives, superseded-policy sections, comparison histories, or introducing/revising PR footers.

Use [decision-recording](../../skills/decision-recording/SKILL.md) to choose the recording destination and intended reader. Code expresses behavior and structure through simple names, types, and composition. Tests express observable behavior and contracts. Why-not comments explain beside the code why a plausible alternative fails a current constraint; public API documentation serves API users.

## PR and commit records

PR descriptions start with the decision and overview without a heading. Follow with flat Background, Considerations, Impact, Validation, and References sections. Keep the opening and Validation; remove other sections when unnecessary or already covered. State the problem, actual change, resulting behavior, and the facts, constraints, alternatives, reasons, and trade-offs needed to understand the judgment. Do not invent comparisons to fill a section. Links may supplement this text but must not be necessary to understand it. Incorporate conclusions from discussion into the final body.

Every PR reports actual validation status. Execution remains discretionary unless required by the task or repository; `Not run` is valid for discretionary checks. Preserve required CI, agreed acceptance conditions, and the APM and independent-validation exclusions in [AGENTS.md](../../AGENTS.md).

Before creating or updating a PR, remove all HTML comments except the pair Devin Review adds around its badge. PR validation allows one `<!-- devin-review-badge-begin -->` followed by one `<!-- devin-review-badge-end -->`. It rejects every other comment opener, including those inside the badge, in code blocks, or in unclosed comments.

This repository uses English commit messages and PR titles/bodies. Preserve the final title/body verbatim in the commit created at merge, and verify the saved message. The repository's effective protections determine which permitted method is available; guidance for consumers does not apply live settings.

## Consumer adoption

The independent [decision-recording skill](../../skills/decision-recording/SKILL.md) provides a [PR template](../../skills/decision-recording/assets/pull_request_template.md) and [local instruction example](../../skills/decision-recording/assets/agents-decision-records.md). Accept equivalent arrangements and existing topical placement; no document directory or policy name is required.

To save the PR title and body, configure the message defaults for the enabled merge method and verify the generated commit. A request to adopt both squash and merge commits also covers their compatibility with branch rules. [Settings guide](../../skills/decision-recording/references/github-settings.md)

Use either skill's commitlint guide to adopt its bundled workflow and, when requested, configure the required check in the target repository. Both workflows pin Bun and commitlint, use standard configuration discovery, and fall back to the conventional default when no rules are configured. [decision-recording guide](../../skills/decision-recording/references/commitlint.md), [versioning guide](../../skills/versioning/references/commitlint.md)
