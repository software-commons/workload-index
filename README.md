# Workload Index

Workload Index is intended to specify how much work, of what mix, must be handled under which conditions. It will make this knowledge independently usable by software researchers and practitioners, with the distinctions needed to interpret and compare it.

## Development status

The [adopted review process](ADOPTION.md) includes executable, synthetic examples for handle-peak, serve-mix, seasonal-surge, substantiate-service-level, accept-observed-demand. The charter below describes intended coverage. Scientific review, qualification and distribution remain open.

[Count approval requests separately from invoices](examples/approval.md).
Hold the monthly totals fixed, move the renewals by one minute and see
whether the combined peak still fits. Inspect the Task methods that
distinguish an initial request from a renewal.

## Purpose

Specify how much work, of what mix, must be handled under which conditions. This domain merits independent stewardship because its identities, evidence, revisions, and maintenance cadence differ from those of its neighbors. A completed index should let a reader identify the relevant subject, distinguish its variants and conditions, trace its evidence, and understand where the answer is unknown.

## Information coverage

The intended inventory includes: Reusable workload profiles for item counts, arrival patterns, peaks, concurrent users, payload sizes, data distributions, exception rates, seasonality, horizons and required service levels. Records should preserve stable identities and aliases, applicable classifications and relationships, source editions, version or time boundaries, historical changes, and conditions that affect interpretation. Where quantities or results are relevant, record their units, method, context and uncertainty rather than treating a bare value as universal. Expected evidence includes published workload definitions, test specifications and reviewed process models. Retain the distinction between synthetic and observed conditions.

## Examples

These are illustrative modeling examples, not qualified research findings:

- Two workloads of 12,000 invoices per month can have very different peak arrival rates.
- A monthly mean does not establish the burst rate or concurrent-user requirement for a capacity test.

## Scope limits

Describe test conditions separately from population estimates, observed distributions and private scenarios.

[Software Commons knowledge architecture](https://github.com/software-commons/.github/blob/main/docs/KNOWLEDGE_ARCHITECTURE.md)

## Evidence and methodology

Future work should identify authoritative primary sources for each kind of claim, inspect exact editions and relevant passages, and record provenance, scope, conditions and reuse restrictions. Claims need stable identities and revisions, explicit evidence and independent verification; preserve conflicting evidence and distinguish unknown, untested and inapplicable from negative results. Explain discovery methods, coverage, exclusions and remaining gaps without implying completeness. Publish reproducible versioned outputs with immutable references and qualification evidence only when applicable gates have been satisfied.

The [index policy](https://github.com/software-commons/.github/blob/main/docs/INDEX_POLICY.md), [index repository standard](https://github.com/software-commons/.github/blob/main/docs/standards/INDEX_REPOSITORY_STANDARD.md), and [evidence standard](https://github.com/software-commons/.github/blob/main/docs/standards/EVIDENCE_STANDARD.md) govern future work. SCES adoption is required before substantive research. Verify the protected checks against each candidate before relying on them.

## License and attribution

For authorized original contributions, [Apache-2.0](LICENSE) covers code and tests. [CC BY 4.0](LICENSE-DATA) covers data and documentation. Credit Software Commons Workload Index contributors and retain individual credits. See [NOTICE](NOTICE) for attribution, exclusions and upstream terms. Existing grants and specific notices remain in effect.
