"""Original synthetic controls. Run as a file with Python 3.12 -I -B."""

from itertools import combinations_with_replacement
import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest


script = Path(__file__).with_name("peaks.py")
tool = runpy.run_path(str(script))
evaluate = tool["evaluate"]
examples = tool["examples"]()
steady = examples["steady"]


def direct(values, stride):
    starts = range(0, len(values) - 14, stride)
    totals = [(s, sum(values[s:s + 15])) for s in starts]
    peak = max(n for s, n in totals)
    winners = [s for s, n in totals if n == peak]
    return dict(peak=peak, start=winners[0], end=winners[0] + 15,
                ties=len(winners), windows=len(starts))


class DemandTests(unittest.TestCase):
    def test_plan_is_pre_source(self):
        plan = tool["load"](script.with_name("discovery.json").read_bytes())
        self.assertEqual(plan["stage"], "pre-source")
        self.assertEqual([r["role"] for r in plan["source_hypotheses"]],
                         ["suite", "annex", "challenge"])
        for row in plan["source_hypotheses"]:
            self.assertEqual(set(row), {"role", "query", "seek", "status"})
            self.assertEqual(row["status"], "unexamined")
        self.assertEqual(len(plan["limits"]), 9)
        self.assertEqual(set(plan["quantified_task_profile"]["required"]),
                         {"measurement-index", "task-index"})
        self.assertEqual(set(plan["quantified_task_profile"]["conditional"]),
                         {"context-index", "workflow-index"})

    def test_equal_monthly_totals(self):
        expected = {"steady": (15, 15), "inside": (40320, 40320),
                    "split": (20160, 40320), "separated": (20160, 20160)}
        self.assertEqual(set(examples), set(expected))
        for name, case in examples.items():
            out = evaluate(case)
            self.assertEqual((out["status"], out["total"]), ("synthetic-only", 40320))
            self.assertEqual((out["aligned"]["peak"], out["rolling"]["peak"]), expected[name])
            self.assertEqual(out["gap"], expected[name][1] - expected[name][0])
            self.assertEqual(evaluate(dict(case, spans=case["spans"][::-1])), out)
        self.assertEqual(evaluate(examples["split"])["rolling"],
                         dict(peak=40320, start=1, end=16, ties=14, windows=40306))

    def test_every_pair_of_pulse_positions(self):
        for left, right in combinations_with_replacement(range(45), 2):
            values = [0] * 45
            values[left] += 2
            values[right] += 3
            aligned, rolling = direct(values, 15), direct(values, 1)
            expected = dict(aligned=aligned, rolling=rolling,
                            gap=rolling["peak"] - aligned["peak"])
            self.assertEqual(tool["compare"](values), expected, (left, right))

    def test_calendar_and_final_window(self):
        for month, days in [("1900-02", 28), ("2000-02", 29), ("2025-04", 30), ("2025-05", 31)]:
            n = days * 1440
            spans = [[0, 1, 2], [1, n - 1, 0], [n - 1, n, 3]]
            out = evaluate(dict(steady, month=month, spans=spans, declared_total=5))
            for policy in ("aligned", "rolling"):
                self.assertEqual(out[policy]["peak"], 3)
                self.assertEqual(out[policy]["end"], n)
                self.assertEqual(out[policy]["ties"], 1)

    def test_complete_zero_and_largest_integer(self):
        out = evaluate(dict(steady, declared_total=0, spans=[[0, 40320, 0]]))
        self.assertEqual(out["rolling"], dict(peak=0, start=0, end=15, ties=40306, windows=40306))
        top = 2**53 - 1
        spans = [[0, 1, top], [1, 40320, 0]]
        self.assertEqual(evaluate(dict(steady, declared_total=top, spans=spans))["rolling"]["peak"], top)

    def test_incomplete_and_conflicting(self):
        for edits, reason in [
            (dict(spans=[]), "gap"),
            (dict(spans=[[0, 40319, 1]]), "gap"),
            (dict(spans=[[1, 40320, 1]]), "gap"),
            (dict(spans=[[0, 14, 1], [15, 40320, 1]]), "gap"),
            (dict(spans=[[0, 15, 1], [14, 40320, 1]]), "overlap"),
            (dict(spans=steady["spans"] * 2), "overlap"),
            (dict(spans=[[0, 40320, None]]), "count-unknown"),
            (dict(dropped=1), "dropped-submissions"),
            (dict(dropped=None), "loss-unknown"),
            (dict(declared_total=40319), "total-conflict"),
            (dict(declared_total=None), "total-unknown"),
            (dict(window_minutes=30), "unsupported-window"),
            (dict(resolution_seconds=300), "unsupported-resolution"),
        ]:
            self.assertEqual(evaluate(steady | edits), {"status": "withheld", "reasons": [reason]})
        out = evaluate(dict(steady, spans=[], dropped=1, declared_total=None))
        self.assertEqual(out["reasons"], ["dropped-submissions", "gap", "total-unknown"])

    def test_missing_fields_wrong_types_and_scope(self):
        for field in steady:
            with self.assertRaises(ValueError):
                evaluate({k: v for k, v in steady.items() if k != field})
        for edit in [dict(unit="batch"), dict(origin="observed"), dict(extra=1), dict(month="2025-13"),
                     dict(month="0000-01"), dict(month="2025-2"), dict(dropped=False),
                     dict(declared_total=40320.0), dict(resolution_seconds="60"), dict(window_minutes=True)]:
            with self.assertRaises(ValueError):
                evaluate(steady | edit)
        for bad in [[0, 40321, 0], [0, 0, 1], [1, 0, 1], [-1, 12, 3], [0, 1, -1],
                    [True, 12, 0], [0, 1, 2**53], [0, 1, 1.0], [0, 1], [0, 1, "1"]]:
            with self.assertRaises(ValueError):
                evaluate(dict(steady, spans=[bad]))

    def test_cli_status_and_no_input_echo(self):
        good = json.dumps(steady).encode()
        for raw, code, status in [
            (good, 0, "synthetic-only"),
            (json.dumps(dict(steady, dropped=None)).encode(), 1, "withheld"),
            (b'{"dropped":0,' + good[1:], 2, "invalid"),
            (b'{"unexpected":"SENTINEL"}', 2, "invalid"),
            (b'\xff', 2, "invalid"),
        ]:
            proc = subprocess.run([sys.executable, "-I", "-B", str(script), "--synthetic"],
                                  input=raw, capture_output=True)
            self.assertEqual(proc.returncode, code)
            self.assertEqual(json.loads(proc.stdout)["status"], status)
            self.assertNotIn(b"SENTINEL", proc.stdout)
            self.assertFalse(proc.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
