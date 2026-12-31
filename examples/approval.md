# Do 12,000 invoices fit in 100 requests a minute?

A test designer allows 13,200 approval requests in a month and 100 in
each aligned minute. Try moving a single stream by one minute.

| Synthetic schedule | Initial requests | Renewals | Highest combined minute | Limits exceeded |
| --- | ---: | ---: | ---: | --- |
| Together | 12,000 | 1,200 | 114 | Minute |
| One minute apart | 12,000 | 1,200 | 90 | Neither |

The first schedule breaks the minute limit. Both reach the monthly limit
exactly. The two component peaks stay at 90 and 24. Adding the peaks only
gives the combined peak when a minute reaches both.

## Run locally

Use Python 3.12 with a trusted checkout of [Commons Engine 1.1.1][reader].
Run from the Workload Index root. In a POSIX shell, set `READER` to the
absolute path of the Engine checkout. The first run keeps Task questions
open. The schedules and invoice fixture still work.

~~~sh
set -eu
test "$(git -C "$READER" rev-parse HEAD)" = a86b40ced8a6c064b47033a14bcfcbd16f16a35f
export PYTHONPATH="$READER"
python -B examples/approval.py
python -B examples/approval.py --minute 90 --monthly 13199
python -B -m unittest discover -s tests -v
~~~

The second run exceeds both limits in the first schedule and only the
monthly limit in the second. Change either limit separately. Each accepts
a nonnegative integer through 9,007,199,254,740,991.

To see the Task methods, set `TASK` to a trusted, clean local checkout of
the [unpublished Task Index 1.0.2 candidate][task]. Keep `READER` and
`PYTHONPATH` as above.

~~~sh
test "$(git -C "$TASK" rev-parse HEAD)" = 8f86a7b9111d10138da4b0b1ce0c285843858295
python -B examples/approval.py --task "$TASK"
python -B examples/approval.py --task "$TASK" --json
python -B examples/approval.py --task "$TASK" --stale task
python -B examples/approval.py --task "$TASK" --withdraw workload
python -B tests/check_approval_peer.py "$TASK"
~~~

The example reads local files. It verifies the exact document bytes before
parsing. Inspect `documents` in the JSON for the raw digests, Engine
identities and any holds. The Workload file uses a different serialization
from its canonical Engine identity. A stale, withdrawn, missing or changed
Task document leaves `assumed_task_counts` null. Withdrawing the Workload
fixture leaves the Task example and independent arithmetic intact. These
flags simulate holds. Checking the bytes cannot establish current rights,
validity, authority or approval.

## Reconstruct the two streams

Use 43,200 consecutive minute buckets in an invented 30-day month. Count a
request once upon arrival. Give each of 12,000 invoices one initial request.
Put 90 requests in minute zero and ten per minute from 60 through 1,250
inclusive. Separately supply 24 renewal requests per minute for 50 minutes,
starting at minute zero or one. Other cells are zero. A renewal can concern
an older invoice. There is no pairing, lag, frequency estimate or retry
rule. Each bucket has the same origin and width across streams.

These assumptions are independent of the [first-submission exercise][peak],
which uses rolling and aligned 15-minute windows. The current example tests
aligned minute buckets only. No submission trace, observation, service
capacity or throughput measurement follows.

The pinned [invoice fixture][fixture] separately checks a capacity of
12,000 invoices per month and 90 invoices per 60 seconds. At that boundary
its answer is true. Replacing the invoice unit with request makes the
comparison false. A disputed burst leaves an explicit conflict. The CLI
request limits never change that invoice question.

## Identify the unit of work

Use the exact objective and method IDs in [the script](approval.py).
Follow `alternatives` from each objective, then inspect each method's unit
and object. The example assigns initial requests to the objective of
initiating approval. Under the renewal objective, a listed change and an
eligible nonapproved status illustrate two methods. Both concern one
renewed request. They share a single supplied stream of 1,200 arrivals.
No allocation to either method is known.

Each attempt row is a separate illustration under the [Task operation
contracts][operations]. Check eligibility, completion and assessment
individually. A ready route can lack proof of completion. A cancellation
can coexist with supplied completion evidence. A contradictory result
can still be reported in a cancelled attempt. The rows are neither counts
nor evidence of actual approvals. They never change either arrival series.

All cross-document assignments are hypothetical. The combined quantified
task profile remains withheld. There is no qualified Task binding or
Measurement input. Modeling a population or workflow frequencies would
also need the relevant Context or Workflow inputs. Keep the original
attribution and exclusions in the [Workload notice](../NOTICE),
[Task notice][task-notice] and [Engine notice][engine-notice].
No upstream data is bundled here.

[reader]: https://github.com/software-commons/commons-engine/tree/a86b40ced8a6c064b47033a14bcfcbd16f16a35f
[task]: https://github.com/software-commons/task-index/tree/8f86a7b9111d10138da4b0b1ce0c285843858295
[operations]: https://github.com/software-commons/task-index/blob/8f86a7b9111d10138da4b0b1ce0c285843858295/research/ti02/operations.md
[fixture]: ../fixtures/handle-peak/knowledge.json
[peak]: ../research/RESEARCH_TASK.md
[task-notice]: https://github.com/software-commons/task-index/blob/8f86a7b9111d10138da4b0b1ce0c285843858295/NOTICE
[engine-notice]: https://github.com/software-commons/commons-engine/blob/a86b40ced8a6c064b47033a14bcfcbd16f16a35f/NOTICE
