# Workload Index review proposal

The [charter](README.md) defines the scope. This first adoption has no predecessor selection.
Require protection of main, observed SCES validation and Domain fixtures jobs and authenticated
review of gate changes before substantive research. Terms for original material remain open.
This proposal establishes no external facts or product qualification.

## Scientific review

Workload specifications, arrival traces and reviewed service-level definitions are the starting points. Check exact editions and corrections.
Scope predicates to the dimensions in [the manifest](sces/adoption.json).
Documented claims require official documentation. Limit normative claims to governing
text and reported claims to the original study. Derive results from exact qualified
premises. Retain failed and disputed cases and seek independent counterevidence.

Hold monthly count fixed while changing burst size. Compare peak windows, exception mixes and payload sizes. Separate synthetic demand from observed throughput.

## Proposed operations

- [handle-peak](fixtures/handle-peak/knowledge.json) — Capacity must cover both monthly items and the burst in the same duration and item unit. The conflict case disputes `burst`.
- [serve-mix](fixtures/serve-mix/knowledge.json) — Check simultaneous users, exception handling slots and inclusive payload limit. The conflict case disputes `exceptions`.
- [seasonal-surge](fixtures/seasonal-surge/knowledge.json) — Identify a surge within the designated half-open season at the fixed monthly volume. Compare counts over equal sampling intervals and reject peaks exceeding the total. The conflict case disputes `surge`.
- [substantiate-service-level](fixtures/substantiate-service-level/knowledge.json) — Require both the minimum throughput and a measured latency percentile for the specified load. Missing percentile evidence prevents confirmation and leaves latency open. The conflict case disputes `maximumMs`.
- [accept-observed-demand](fixtures/accept-observed-demand/knowledge.json) — Treat a demand count as observed only for an operational sample with a recorded source and a positive exposure in the specified window. A generator supplies a scenario. The conflict case disputes `origin`.

The supported state models a premise inside a synthetic fixture only.
Source is SHA-256 of the compact, sorted JSON array containing the records array
and the sole operation definition, without a trailing newline. Recheck each premise
on correction, new edition, dispute, expiry or withdrawal.

## External scope

- Context (C) for population and organization context.
- Measurement (R) for quantities, units and measurement rules.
- Task (R) for unit of work.
- Workflow (C) for branch frequencies and repeated steps.

R applies to the named combined output. C applies only when its condition is invoked.
Check the owner, edition, record revision, digest, rights, evidence and applicability
before using a peer. Missing or withdrawn premises withhold the dependent conclusion.

## Records and replay

Allocate opaque lowercase UUIDs without hyphens once. Use registry/entities/SHARD/ID.json
with the first two characters as SHARD. Retain prior IDs and directed changes.
Record leads in registry/candidates/, cutoffs and dispositions in registry/coverage/current.json
and immutable snapshots in registry/coverage/snapshots/. Store domain schemas in schemas/domain/,
plans in research/, SCES revisions in sces/records/ and permitted bytes in sces/artifacts/.

Use SCES at the [protected baseline](https://github.com/software-commons/.github/tree/ab26f278422772f2d9e5d4dd016407d14372a710)
and the [SCIRS standard](https://github.com/software-commons/.github/tree/6f4a00c43d0fa31469294469ce9df0bf785f534f).
Use Python 3.12 with pinned SCES requirements and Commons Engine 1.1.1 at
`a86b40ced8a6c064b47033a14bcfcbd16f16a35f`. With POLICY and STANDARD pointing to those checkouts
and BASE_SHA set to the trusted parent, run these commands in a POSIX shell.

```sh
python -I -B "$POLICY/tools/sces/validate.py" --repo . --base "$BASE_SHA" --repository software-commons/workload-index
python -B -m unittest discover -s tests -v
for p in fixtures/*/; do
  python -B "$STANDARD/tools/qualification/knowledge.py" "$p" "${p}cases.json" --fixture
done
```

For a real selection freeze the source in an earlier commit, bind the exact report to
the protected knowledge workflow and replace the bootstrap restriction with active
selection verification. Require separate research, independent review and release
authority. Keep prior reports and reader pins available for historical replay.
