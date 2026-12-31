"""Print or verify the exact offline worklist. No discovery or source input."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
DESIGN = "02357dd9c623fcb8f8f692c7e15ab22ba9c049261b6e2ff5694e232b982dd5f5"


def pinned(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError("plan bytes changed")
    return json.loads(raw)


def rehearsal(plan):
    """Symbolic slots only. Each letter is a different invented schedule."""
    keys = plan["census"]["controls"]
    equal = dict.fromkeys(keys, "same")
    slots = [
        ("A", "ordinary", equal), ("B", "ordinary", equal),
        ("C", "peak", equal), ("D", "peak", equal), ("E", "peak", equal),
        ("F", "peak", equal | {"monthly_total": "different"}),
        ("G", "ordinary", equal | {"service_objective_revision": None}),
        ("H", "peak", equal | {"service_objective_revision": None}),
        ("I", "ordinary", equal), ("J", "peak", equal),
    ]
    checks = dict.fromkeys(plan["schedule_checks"], True)
    exceptions = {"I": {"first-only-including-carry-in": None},
                  "J": {"uniform-utc-no-leap-seconds": False}}
    held = {}
    windows = []
    groups = {}
    missing = []
    for name, role, row in slots:
        answers = checks | exceptions.get(name, {})
        reasons = [q for q in checks if answers[q] is not True]
        if reasons:
            held[name] = reasons
            continue
        windows.extend([name, w["policy"]] for w in plan["windows"])
        key = tuple(row[field] for field in keys)
        if None in key:
            missing.append(name)
            continue
        group = groups.setdefault(key, {"ordinary": [], "peak": []})
        group[role].append(name)
    pairs = []
    for group in groups.values():
        pairs.extend(product(group["ordinary"], group["peak"]))
    matched = {name for pair in pairs for name in pair}
    return {"window_jobs": windows, "pairs": pairs, "unknown_control": missing,
            "withheld": held, "no_partner": sorted({n for n, _ in windows} - matched - set(missing))}


def worklist():
    plan = pinned(HERE / "design.json", DESIGN)
    old = pinned(HERE.parent / "discovery.json", plan["predecessor"]["discovery_sha256"])
    plan["design_sha256"] = DESIGN
    for field in ("question", "publication_cutoff_exclusive", "eligibility", "limits"):
        plan[field] = old[field]

    queries = old["source_hypotheses"] + plan["search"].pop("additional")
    routes = []
    for lane, rows in (("search", queries), ("fallback", queries),
                       ("catalog", plan["catalog"].pop("queries"))):
        for row in rows:
            role = row["role"]
            slot = {"lane": lane, **row, "status": "unexamined",
                    "positions": list(range(1, plan[lane]["positions_per_query"] + 1))}
            if lane == "fallback":
                slot["conditional_on"] = ["search", role]
            routes.append(slot)
    plan["routes"] = routes
    census = plan["census"]
    alias = census["control_alias"]
    census["controls"] = [alias.get(k, k) for k in old["selection"]["controls"]]
    census["binding"] = census["schedule"] + [census.pop("binding_add")]
    census["interval"] = census["binding"] + [census.pop("interval_add")]
    plan["invented_rehearsal"] = rehearsal(plan)
    return (json.dumps(plan, sort_keys=True, separators=(",", ":")) + "\n").encode()


def main(args):
    try:
        expected = worklist()
        if not args:
            sys.stdout.buffer.write(expected)
            return 0
        if args == ["--check"] and sys.stdin.buffer.read(len(expected) + 1) == expected:
            return 0
    except (OSError, ValueError):
        pass
    print("Invalid plan, worklist or arguments.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
