---
type: Reference
title: code-review sources and maintenance notes
description: Human-facing source mappings, adoption rationale, and retained checking history for code-review.
sources:
- id: github-instructions-code-review-generic-instructions-md
  resource: https://github.com/github/awesome-copilot/blob/main/instructions/code-review-generic.instructions.md
- id: fowler-beck-design-rules
  resource: https://martinfowler.com/bliki/BeckDesignRules.html
- id: fowler-yagni
  resource: https://martinfowler.com/bliki/Yagni.html
- id: change-record-agreement
  resource: https://github.com/daiksud/agents/issues/253
---

## Purpose and runtime documents

These notes map the guidance in [code-review](../../skills/code-review/SKILL.md) to its sources for maintainers.

### Source mapping

Source IDs are preserved from the original files, including aliases for the same URL.

| Runtime document or original catalog | Source IDs |
| --- | --- |
| [Review criteria](../../skills/code-review/references/review-guidance.md) | [^github-instructions-code-review-generic-instructions-md], [^fowler-beck-design-rules], [^fowler-yagni] |

## Sources and application policy

Referenced the quality perspectives, overall-to-detail investigation, and concrete constructive reporting in GitHub awesome-copilot's Generic Code Review Instructions.[^github-instructions-code-review-generic-instructions-md]

Martin Fowler's Beck Design Rules[^fowler-beck-design-rules] and Yagni[^fowler-yagni] inform the assessment of complexity against current requirements and actual maintenance work.

The skill uses P0–P3 as an example of rating impact when the project has no severity scale. Findings describe the reviewed scope. Approval and merge decisions remain with the responsible parties.

## Retained source annotations

These annotations preserve the original per-file attribution and checking details.

### references/review-guidance.md

- `github-instructions-code-review-generic-instructions-md`: [GitHub awesome-copilot Generic Code Review Instructions](https://github.com/github/awesome-copilot/blob/main/instructions/code-review-generic.instructions.md). Evidence for the reference scope and adoption decisions stated in the text.
- `fowler-beck-design-rules`: [Beck Design Rules](https://martinfowler.com/bliki/BeckDesignRules.html). Apply to design meeting current requirements, clear intent, and judging unnecessary elements.
- `fowler-yagni`: [Yagni](https://martinfowler.com/bliki/Yagni.html). Distinguish anticipation of hypothetical future features from currently necessary health.

[^github-instructions-code-review-generic-instructions-md]: [GitHub awesome-copilot Generic Code Review Instructions](https://github.com/github/awesome-copilot/blob/main/instructions/code-review-generic.instructions.md). Evidence for the reference scope and adoption decisions stated in the text.
[^fowler-beck-design-rules]: [Beck Design Rules](https://martinfowler.com/bliki/BeckDesignRules.html). Apply to design meeting current requirements, clear intent, and judging unnecessary elements.
[^fowler-yagni]: [Yagni](https://martinfowler.com/bliki/Yagni.html). Distinguish anticipation of hypothetical future features from currently necessary health.

## Change-record policy adoption

[PR record review](../../skills/code-review/references/review-guidance.md#prの記録を評価する) follows the agreement in [Issue #253](https://github.com/daiksud/agents/issues/253).[^change-record-agreement] The [change records policy](../engineering-policies/change-records.md) requires accurate validation status and distinguishes discretionary checks from required CI and agreed acceptance conditions.

[^change-record-agreement]: Owner-agreed change-record policy and implementation scope in Issue #253.
