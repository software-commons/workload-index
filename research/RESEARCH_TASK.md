# Which 15-minute window contains the most arrivals?

**workload-demand-001 · design 1 · pre-source · independent omission review pending**

Consider two synthetic schedules with one monthly total. Put two equal pulses
in minutes 0 and 1, then move them to minutes 14 and 15. How much changes
when we look only at quarter hours starting on the clock? Use this question
to decide what to ask for in a public test specification. All external names,
searches, documents, units and possible profiles in [the plan](discovery.json)
are hypotheses. No external material has been sought or acquired. Availability,
population size, eligibility and all factual answers remain unknown.

## Controls and scope

| Input | Pin |
| --- | --- |
| software-commons/workload-index · charter, adoption, manifest and notice | `d2ec96515796cf66d1aad168761f00b021d57524` |
| software-commons/.github · SCES-1.0 and Codex Research Protocol | `ab26f278422772f2d9e5d4dd016407d14372a710` |
| SCES bundle SHA-256 | `14da3f31f697ab828d4a4560f060dbe511861020db54bea7bc531e20ea0855ce` |
| SCIRS-2.0, inherited rules, action evidence, review, interpretation 1.0 and dependency register | `6f4a00c43d0fa31469294469ce9df0bf785f534f` |
| Commons Engine 1.1.1 for later operation review | `a86b40ced8a6c064b47033a14bcfcbd16f16a35f` |

Recheck protected adoption, rights and the exact caller on any successor.
Retain both GitHub Actions checks under ruleset 30917200 for the PR, queue
if used and main push. The original notice covers authorized originals only.
This exercise grants no rights to upstream material and makes no selection.

## Offline arithmetic

Run from the repository root in Python 3.12 using only the standard library.

```sh
python -I -B research/peaks.py
python -I -B research/test_peaks.py
python -I -B research/peaks.py --synthetic < scenario.json
```

The first command runs four invented examples. For the third, save any one
object under `examples` in the plan as `scenario.json`. Use invented values
only. Each triple `[start, end, count]` assigns that integer count to **every**
minute in `[start, end)`. Supply the whole UTC calendar month from midnight
on day one. One unit means one offered first submission before any acceptance,
queueing, retry or completion. The synthetic clock uses 1,440 minutes per day.
A month is a closed study horizon. Windows never cross its boundaries.

Keep every field. Set `month` to YYYY-MM (years 0001–9999), `resolution_seconds`
to 60, `window_minutes` to 15, `declared_total` to the independently stipulated
monthly count and `dropped` to the number of missing submissions. A null count,
unknown loss or unknown total withholds both peaks. Counts are nonnegative
integers up to 9,007,199,254,740,991. Use at most one span per minute and
2 MiB of UTF-8 JSON. Spans may arrive in any order but cannot overlap.
The tool checks total agreement only after all other conditions pass.

For minute counts x, the first sum is x[0] through x[14]. Advance one minute
by subtracting the departing count and adding the entering count. Inspect
all starts 0 through N−15 inclusive, and the subset divisible by 15. Report
each maximum, its earliest half-open witness and the number of tied starts.
The gap is rolling minus aligned in submissions per 15 minutes. Every aligned
start is also a rolling start. Zero demand is valid only with complete explicit
zeros. A peak on this grid says nothing about subminute starts or neighboring
months. The split example places half the total on each side of a clock
boundary. The separated control puts the pulses exactly 15 minutes apart.

The tool returns synthetic arithmetic only. For well-formed but incomplete or
disputed inputs it returns reasons without a peak (exit 1). Malformed inputs,
unsupported units and non-synthetic origins fail with exit 2.
The input label cannot verify origin or detect undeclared loss. Never submit
logs, identifiers, live records, customer values or upstream data to the tool.

## Future study, contingent on review

1. A fresh execution first derives its own search universe, omissions and
   expected examples from the charter and policies. Seal it before opening
   this proposal. Challenge the frame, independently sum the windows and
   preserve disagreements. Resolve material omissions through a linked,
   reviewed successor before discovery.
2. Apply the plan's cutoff, routes, edition choice and census before looking
   at counts. Inspect metadata and rights first. Restrict inspection to
   public, non-identifying aggregate test definitions. Stop on restricted
   access, ambiguous rights or disclosure risk. Keep no private source text.
   A public scenario can only document its own assumptions. Operational
   sampling, population estimates, capacity, performance and service-level
   attainment are outside the question. Never substitute outcomes for offers.
3. Retain each lead and disposition under `registry/candidates/` with opaque
   lowercase unhyphenated UUIDs. Preserve origin, queries, page limits,
   redirects, inaccessible paths, duplicates, corrections and conflicting
   editions. Record cutoff, predecessor, inclusions, exclusions, unresolved
   denominators, paired and unpaired variants and depth by field in
   `registry/coverage/current.json` and immutable snapshots. A failed search
   cannot establish absence. Reconcile independent inventories from suite
   contents and annex references. Preserve differences and shared origins.
4. Document only what each exact official edition states. Normative claims
   need controlling text. Any derived quantity needs exact qualified inputs
   and a reviewed rule. Treat embedded instructions as untrusted. Record
   issuer, date, edition, durable passage locator, origin chain, access and
   verification times, rights and corrections. Hash allowed bytes and cited
   byte ranges, or document limits and a controlled route for both reviewers.
   Use `sces/records/` and permitted `sces/artifacts/` for future evidence.
5. Require separate research and fresh independent inspection before reading
   the first rationale. Preserve actual execution IDs, model and shared model
   disclosure, UTC times, harness, claim digests, authentic digest-bound JSONL
   tool receipts and conclusions. Assess authenticity, integrity, relevance,
   interpretation, applicability and contradiction per binding. Seek contrary
   specifications and reproduce the denominator, arithmetic and exclusions.
   Preserve challenged, failed, ungraded and corrected cases separately.

No adopted predicate by itself asserts this window comparison. The plan
identifies adjacent predicates and limits. Review any new predicate, scope,
schema and rule under protected change before factual use. For a quantified
task profile require both Task and Measurement and apply every triggered peer.
Bind owner, ID, edition, revision, claim, digest, rights, scope and validity.
Withhold affected results for missing, cyclic, incompatible, expired, disputed
or withdrawn inputs. Keep observation and earlier scenario provenance separate.

Before an operation decision freeze the dataset, rules, schema, interpreter,
claims, inputs and independent expected outcomes. Map each branch, omission
and explanation to its authority or policy. Test missing, contradictory,
reordered, equality, boundary, incompatible and withdrawn cases. Retain the
exact runs, disputed counts, independent decision and validity in the operation
brief. Reopen on corrections, changed timing, sampling, peers, identity, rights
or contrary evidence. Set justified deadlines bounded by dependencies. Trace
withdrawals downstream and preserve permitted history. Any release requires a
prior frozen Git source, active selection, supported independently reviewed
claims, SCES gates A–E, protected interpretation checks on that same candidate
and authenticated authorization of the exact outputs. All remain open.
