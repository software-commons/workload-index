# Workload Index

Workload Index is intended to specify how much work, of what mix, must be handled under which conditions. It will make this knowledge independently usable by software researchers and practitioners, with the distinctions needed to interpret and compare it.

## Development status

This repository is in preparation for development. The descriptions and examples below describe intended scope; they do not assert that a dataset, implementation, research result, qualification process, or release exists.

## Purpose

Specify how much work, of what mix, must be handled under which conditions. This domain merits independent stewardship because its identities, evidence, revisions, and maintenance cadence differ from those of its neighbors. A completed index should let a reader identify the relevant subject, distinguish its variants and conditions, trace its evidence, and understand where the answer is unknown. Software Commons can reuse that reference across domains; engineers can use it to make decisions without conflating different meanings or contexts.

## Information coverage

The intended inventory includes: Reusable workload profiles for item counts, arrival patterns, peaks, concurrent users, payload sizes, data distributions, exception rates, seasonality, horizons and required service levels. Records should preserve stable identities and aliases, applicable classifications and relationships, source editions, version or time boundaries, historical changes, and conditions that affect interpretation. Where quantities or results are relevant, record their units, method, context and uncertainty rather than treating a bare value as universal. Expected evidence includes published workload definitions, test specifications and reviewed process models. Retain the distinction between synthetic and observed conditions.

## Examples

These are illustrative modeling examples, not qualified research findings:

- Two workloads of 12,000 invoices per month can have very different peak arrival rates.
- A monthly mean does not establish the burst rate or concurrent-user requirement for a capacity test.

## Scope and ownership boundaries

Profiles describe test conditions. Observation owns population estimates and measured workload distributions. Atlas can instantiate a private workload without minting a public identity. References to entities governed elsewhere should identify the owner and immutable release or revision; they do not transfer authority. Distinguish an external source citation from a cross-index data dependency.

## Dependencies

Required inputs apply to the named cross-index output at the proposed scope, not to all independent research. Conditional inputs become necessary for the specific assertion or question that activates them. An external source can be consulted without requiring a Commons release.

### Required upstream data

- [measurement-index](https://github.com/software-commons/measurement-index) — quantities, units and measurement rules.
- [task-index](https://github.com/software-commons/task-index) — unit of work.

### Conditional upstream data

- [context-index](https://github.com/software-commons/context-index) — population and organization context.
- [workflow-index](https://github.com/software-commons/workflow-index) — branch frequencies and repeated steps.

### Independent external evidence

Published workload definitions, test specifications and reviewed process models. Retain the distinction between synthetic and observed conditions.

### Direct downstream consumers

- [observation-index](https://github.com/software-commons/observation-index) — load and workload sample.
- [software-atlas](https://github.com/software-commons/software-atlas) — operating scale.

## Evidence and methodology

Future work should identify authoritative primary sources for each kind of claim, inspect exact editions and relevant passages, and record provenance, scope, conditions and reuse restrictions. Claims need stable identities and revisions, explicit evidence and independent verification; preserve conflicting evidence and distinguish unknown, untested and inapplicable from negative results. Explain discovery methods, coverage, exclusions and remaining gaps without implying completeness. Publish reproducible versioned outputs with immutable references and qualification evidence only when applicable gates have been satisfied.

The [index policy](https://github.com/software-commons/.github/blob/main/docs/INDEX_POLICY.md), [index repository standard](https://github.com/software-commons/.github/blob/main/docs/standards/INDEX_REPOSITORY_STANDARD.md), and [evidence standard](https://github.com/software-commons/.github/blob/main/docs/standards/EVIDENCE_STANDARD.md) govern future work. SCES adoption is required before substantive research. This charter does not claim those controls have already been implemented or passed.

## Relationship to Software Atlas

[Software Atlas](https://github.com/software-commons/software-atlas) is intended to use independently versioned knowledge to compare existing alternatives and evaluate opportunities for improvement. For example, two workloads of 12,000 invoices per month can have very different peak arrival rates. Atlas would combine the applicable evidence with a user's requirements and scenario, retaining uncertainty rather than treating this example as a finding.

## Related repositories

- [measurement-index](https://github.com/software-commons/measurement-index) — Make numerical and qualitative comparisons interpretable.
- [task-index](https://github.com/software-commons/task-index) — Identify the human outcome that must be achieved, independently of the current tool.
- [context-index](https://github.com/software-commons/context-index) — Describe who does the work and where evidence applies.
- [workflow-index](https://github.com/software-commons/workflow-index) — Represent how work gets done and which combinations of abilities can achieve it.
- [Software Commons governance](https://github.com/software-commons/.github) — shared mission, policies and standards.
