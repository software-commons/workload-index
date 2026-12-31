"""Compare two synthetic approval schedules. Never count an observation as an arrival."""
import argparse
import sys
from pathlib import Path

from commons_engine import DataError, Engine, VERSION, digest, encode, parse


ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS = {
    "workload": ("fixtures/handle-peak/knowledge.json",
                 "726a2910ce5a63af845e4c499dbc15dd292b38e4d9a81afe2e1f763288260c1a"),
    "task": ("knowledge/knowledge.json",
             "37ba0116aaee665b7edef568686271b5404338b0d6cb65af06b1ce2208909723"),
}
INITIAL = "2bbdb821108043439c3ba590a6740fd7"
RENEW = "26c943a5cd304b07891f7fb324ec1e65"
ROUTES = {
    "initiate": (INITIAL, "57a902835f784a96b45e3dfd08385638"),
    "change": (RENEW, "0eb126f95f214adc8c1940d8ece9c0d8"),
    "rejection": (RENEW, "104672aa194445a7bfaba02fa64e7b5a"),
}
# Mapping assumption for this example. Both renewal methods share the same stream.
STREAMS = {(INITIAL, "one approval request"): "initial",
           (RENEW, "one renewed request"): "renewals"}
LIMIT = 2**53 - 1
NOTICE = ("Synthetic arrivals only. Combined profile withheld. No Measurement binding, "
          "observed demand, inferred renewal frequency or authority to act.")


def load(name, root, stale, withdrawn):
    filename, expected = DOCUMENTS[name]
    holds = []
    result = {"owner": f"software-commons/{name}-index", "path": filename,
              "expected": expected, "holds": holds}
    if name in stale:
        holds.append("stale")
    if name in withdrawn:
        holds.append("withdrawn")
    if root is None:
        holds.append("missing")
    else:
        try:
            with (root / filename).open("rb") as stream:
                raw = stream.read(2_100_001)
        except FileNotFoundError:
            holds.append("missing")
        except OSError:
            holds.append("unreadable")
        else:
            if len(raw) > 2_100_000:
                holds.append("oversize")
            else:
                result["supplied"] = digest(raw)
                if result["supplied"] != expected:
                    holds.append("different-document")
    if holds:
        return result, None
    reader = Engine(parse(raw))
    result["identity"] = reader.identity
    return result, reader


def _schedule(shift, monthly, minute):
    """Sum disjoint arrival streams bucket by bucket in an invented 30-day month."""
    initial = [0] * (30 * 24 * 60)
    initial[0] = 90
    initial[60:1251] = [10] * 1191
    renewals = [0] * len(initial)
    renewals[shift:shift + 50] = [24] * 50
    total = [a + b for a, b in zip(initial, renewals, strict=True)]
    values = {}
    for name, stream in (("initial", initial), ("renewals", renewals), ("all", total)):
        peak = max(stream)
        values[name] = {"count": sum(stream), "peak": peak,
                        "first_peak_minute": stream.index(peak)}
    failed = []
    if values["all"]["count"] > monthly:
        failed.append("month")
    if values["all"]["peak"] > minute:
        failed.append("minute")
    return {"shift_minutes": shift, "streams": values, "exceeded": failed}


def attempts():
    # Each tuple describes a fresh example. No observations transfer between rows.
    first = ["workflow in use", "status required"]
    changed = ["workflow in use", "workflow or manually approved", "invoice amount changed"]
    rejected = ["workflow in use", "rejected"]
    renewal = ["request resubmitted", "eligible nonapproved status observed"]
    yield "ready", "initiate", first, [], False
    yield "routed", "initiate", first + ["routed to approvers", "initiated status",
                                         "initiate action taken"], [], False
    yield "changed", "change", changed + ["request resubmitted", "qualifying change confirmed"], [], False
    yield "no-change-proof", "change", changed[:-1] + ["request resubmitted"], [], False
    yield "renewed", "rejection", rejected + renewal, [], False
    yield "cancelled", "rejection", rejected + renewal, [], True
    yield "failed-condition", "rejection", renewal, ["workflow in use"], False
    yield "disputed-result", "rejection", rejected + renewal, ["request resubmitted"], True


def check(reader, operation, **inputs):
    return {"inputs": inputs,
            "answer": None if reader is None else reader.run(operation, **inputs)}


def demonstrate(task=None, *, monthly=13200, minute=100, stale=(), withdrawn=()):
    if VERSION != "1.1.1":
        raise DataError("use Commons Engine 1.1.1")
    if not all(type(n) is int and 0 <= n <= LIMIT for n in (monthly, minute)):
        raise DataError("expected nonnegative exact integer limits")
    if not set(stale).union(withdrawn) <= DOCUMENTS.keys():
        raise DataError("unknown input")
    workload, fixture = load("workload", ROOT, stale, withdrawn)
    peer, reader = load("task", task, stale, withdrawn)
    invoice = {}
    for name, record, unit in (("at-limit", "premise", "invoice"),
                               ("changed-unit", "premise", "request"),
                               ("disputed-burst", "conflict", "invoice")):
        invoice[name] = check(fixture, "handle-peak", id=record, unit=unit,
                              monthly=12000, burst=90, seconds=60)
    alternatives = {goal: check(reader, "alternatives", id=goal) for goal in (INITIAL, RENEW)}
    methods = {}
    for route, (goal, method) in ROUTES.items():
        item = check(reader, "inspect", id=method)
        stream = None
        if reader is not None:
            found = alternatives[goal]["answer"]["value"]
            facts = item["answer"]["value"]["facts"]
            if not any(v["resolved"] and v["link"]["id"] == method for v in found):
                raise DataError("unexpected route")
            stream = STREAMS.get((goal, facts["unit"]["value"]))
            if stream is None or facts["object"]["value"] != "invoice":
                raise DataError("unexpected method unit or object")
        methods[route] = {"goal": goal, "inspect": item, "stream": stream}

    schedules = [_schedule(shift, monthly, minute) for shift in (0, 1)]
    # Each arrival goes to one objective. Never count it again for an alternative.
    by_goal = {}
    if reader is not None:
        for route, item in methods.items():
            stream = item["stream"]
            unit = item["inspect"]["answer"]["value"]["facts"]["unit"]["value"]
            goal = by_goal.setdefault(item["goal"], {
                "unit": unit, "stream": stream, "methods": [],
                "arrivals": [s["streams"][stream].copy() for s in schedules],
            })
            goal["methods"].append(route)

    rows = []
    for label, route, proved, failed, cancelled in attempts():
        request = {"id": ROUTES[route][1], "proved": proved, "failed": failed}
        checks = {op: check(reader, op, **request) for op in ("eligible", "complete")}
        checks["assess"] = check(reader, "assess", **request, cancelled=cancelled)
        rows.append({"example": label, "route": route, "checks": checks})

    return {"notice": NOTICE, "profile": "withheld", "origin": "synthetic",
            "documents": {"task": peer, "workload": workload}, "invoice": invoice,
            "alternatives": alternatives, "methods": methods, "attempts": rows,
            "request_limits": {"month": monthly, "minute": minute},
            "schedules": schedules, "assumed_task_counts": by_goal or None}


def display(report):
    print(report["notice"])
    for name, doc in report["documents"].items():
        if doc["holds"]:
            print(name, ", ".join(doc["holds"]))
    print("Invoice fixture")
    for name, result in report["invoice"].items():
        answer = result["answer"]
        print(name, "held" if answer is None else (answer["status"], answer["value"]))
    print("Request limits", report["request_limits"])
    for scenario in report["schedules"]:
        streams = scenario["streams"]
        print(f"Shift {scenario['shift_minutes']} min   ",
              f"{streams['initial']['count']} initial + {streams['renewals']['count']} renewals   ",
              f"peak {streams['all']['peak']}/min   exceeded",
              ", ".join(scenario["exceeded"]) or "none")
    if report["assumed_task_counts"]:
        print("Assumed counts by Task objective")
        for goal in report["assumed_task_counts"].values():
            first = goal["arrivals"][0]
            print(f"{goal['unit']}   {first['count']}/month   peak {first['peak']}/min   "
                  f"methods {', '.join(goal['methods'])}")
    else:
        print("Task units held. The numeric schedules still use invented inputs.")
    print(f"{'Example':<20} {'Method':<12} {'Stream':<10} {'Eligible?':<13} {'Completion':<13} Assessment")
    for row in report["attempts"]:
        def answer(op):
            output = row["checks"][op]["answer"]
            return "held" if output is None else output["value"]
        route = row["route"]
        stream = report["methods"][route]["stream"]
        print(f"{row['example']:<20} {route:<12} {stream or 'held':<10} "
              f"{answer('eligible'):<13} {answer('complete'):<13} {answer('assess')}")
    print("Count arrivals once. Never add the example attempts to the totals.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--task", type=Path, help="trusted local Task Index checkout")
    cli.add_argument("--monthly", type=int, default=13200, help="approval requests per month")
    cli.add_argument("--minute", type=int, default=100, help="approval requests per aligned minute")
    cli.add_argument("--stale", action="append", choices=DOCUMENTS, default=[])
    cli.add_argument("--withdraw", action="append", choices=DOCUMENTS, default=[])
    cli.add_argument("--json", action="store_true", help="include exact inputs, identities and traces")
    args = cli.parse_args()
    try:
        report = demonstrate(args.task, monthly=args.monthly, minute=args.minute,
                             stale=args.stale, withdrawn=args.withdraw)
    except DataError as exc:
        cli.exit(1, f"approval: {exc}\n")
    if args.json:
        sys.stdout.buffer.write(encode(report))
    else:
        display(report)


if __name__ == "__main__":
    main()
