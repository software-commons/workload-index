"""Offline arithmetic for invented, complete UTC minute grids. No source ingestion."""

from calendar import monthrange
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


PLAN_SHA256 = "335e36235c8cbe8b05672ac975debb31091a25a6b07a11513f924508a1a82d55"
FIELDS = {"origin", "unit", "month", "resolution_seconds", "window_minutes",
          "declared_total", "dropped", "spans"}
LIMIT = 2**53 - 1
WIDTH = 15


def require(valid):
    if not valid:
        raise ValueError("invalid scenario")


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


def load(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def integer(n):
    return type(n) is int and 0 <= n <= LIMIT


def summarize(sums, step):
    values = sums[::step]
    best = max(values)
    start = values.index(best) * step
    return {"peak": best, "start": start, "end": start + WIDTH,
            "ties": values.count(best), "windows": len(values)}


def compare(counts):
    """Return maxima over every complete 15-minute window and its aligned subset."""
    sums = [sum(counts[:WIDTH])]
    for end in range(WIDTH, len(counts)):
        sums.append(sums[-1] - counts[end - WIDTH] + counts[end])
    aligned = summarize(sums, WIDTH)
    rolling = summarize(sums, 1)
    return {"aligned": aligned, "rolling": rolling, "gap": rolling["peak"] - aligned["peak"]}


def evaluate(case):
    require(type(case) is dict and set(case) == FIELDS)
    require(case["origin"] == "synthetic" and case["unit"] == "first-submission")
    month = case["month"]
    require(type(month) is str and re.fullmatch("[0-9]{4}-[0-9]{2}", month))
    year, number = map(int, month.split("-"))
    require(year >= 1 and 1 <= number <= 12)
    minutes = monthrange(year, number)[1] * 1440
    for key in ("declared_total", "dropped", "window_minutes", "resolution_seconds"):
        require(case[key] is None or integer(case[key]))
    spans = case["spans"]
    require(type(spans) is list and len(spans) <= minutes)
    for span in spans:
        require(type(span) is list and len(span) == 3)
        lo, hi, value = span
        require(integer(lo) and integer(hi) and lo < hi <= minutes)
        require(value is None or integer(value))

    reasons = []
    if case["resolution_seconds"] != 60:
        reasons.append("unsupported-resolution")
    if case["window_minutes"] != WIDTH:
        reasons.append("unsupported-window")
    if case["dropped"] is None:
        reasons.append("loss-unknown")
    elif case["dropped"]:
        reasons.append("dropped-submissions")
    if case["declared_total"] is None:
        reasons.append("total-unknown")

    counts = []
    cursor = 0
    for lo, hi, value in sorted(spans, key=lambda row: row[:2]):
        if lo > cursor:
            reasons.append("gap")
        if lo < cursor:
            reasons.append("overlap")
        if value is None:
            reasons.append("count-unknown")
        if not reasons:
            counts.extend([value] * (hi - lo))
        cursor = max(cursor, hi)
    if cursor < minutes:
        reasons.append("gap")
    if not reasons and sum(counts) != case["declared_total"]:
        reasons.append("total-conflict")
    if reasons:
        return {"status": "withheld", "reasons": sorted(set(reasons))}
    return {"status": "synthetic-only", "month": month, "unit": case["unit"],
            "resolution_seconds": 60, "window_minutes": WIDTH, "minutes": minutes,
            "total": sum(counts), **compare(counts)}


def examples():
    raw = Path(__file__).with_name("discovery.json").read_bytes()
    require(sha256(raw).hexdigest() == PLAN_SHA256)
    return load(raw)["examples"]


def main(args):
    try:
        if args == ["--synthetic"]:
            raw = sys.stdin.buffer.read(2097153)
            require(len(raw) <= 2097152)
            result = evaluate(load(raw))
            ok = result["status"] == "synthetic-only"
        else:
            require(not args)
            result = {name: evaluate(case) for name, case in examples().items()}
            ok = all(item["status"] == "synthetic-only" for item in result.values())
        code = 0 if ok else 1
    except (OSError, ValueError, RecursionError):
        result = {"status": "invalid", "reason": "check scenario, arguments or plan bytes"}
        code = 2
    output = json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n"
    sys.stdout.buffer.write(output.encode("utf-8"))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
