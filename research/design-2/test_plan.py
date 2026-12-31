"""Check the pre-source design and its symbolic rehearsal offline."""

import json
from pathlib import Path
import runpy
import subprocess
import sys
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).with_name("plan.py")
build = runpy.run_path(str(SCRIPT))["worklist"]
original = json.loads((SCRIPT.parent.parent / "discovery.json").read_bytes())
blank = build()
plan = json.loads(blank)


def run(*args, data=b""):
    return subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), *args],
                          input=data, capture_output=True, timeout=10)


class PlanTests(unittest.TestCase):
    def test_freeze(self):
        self.assertEqual(plan["stage"], "pre-source")
        self.assertEqual(plan["design"], 2)
        for field in ("task", "question", "limits", "eligibility", "publication_cutoff_exclusive"):
            self.assertEqual(plan[field], original[field])
        read = Path.read_bytes
        for name in ("design.json", "discovery.json"):
            def alter(path):
                return read(path) + (b" " if path.name == name else b"")
            with patch.object(Path, "read_bytes", alter), self.assertRaises(ValueError):
                build()

    def test_route_inventory(self):
        rows = plan["routes"]
        self.assertEqual([r["lane"] for r in rows], ["search"]*8 + ["fallback"]*8 + ["catalog"]*2)
        self.assertEqual([r["query"] for r in rows[:3]],
                         [r["query"] for r in original["source_hypotheses"]])
        self.assertEqual(len({r["query"] for r in rows[:8]}), 8)
        for row in rows:
            self.assertEqual(row["positions"], list(range(1, 21)))
            self.assertEqual(row["status"], "unexamined")
        for left, right in zip(rows[:8], rows[8:16]):
            self.assertEqual(right["conditional_on"], ["search", left["role"]])
            self.assertEqual(left["query"], right["query"])
        self.assertEqual([r["query"] for r in rows[-2:]], ["311", "street light"])
        self.assertEqual(plan["search"]["locale"], "en-US")
        for field in ("locale", "provider", "organic_rank"):
            self.assertIsNone(plan["fallback"][field])
        self.assertEqual(plan["fallback"]["trigger"], ["unavailable", "partial"])
        self.assertEqual(plan["route_outcomes"]["empty"], "retain-empty-route")
        for state in ("partial", "unavailable", "blocked", "truncated", "unexamined"):
            self.assertEqual(plan["route_outcomes"][state], "gap")

    def test_edition_stops(self):
        rule = plan["edition"]
        for reason in ("competing-edition-unknown", "finality-unproven", "cutoff-ambiguous",
                       "effective-period-unknown", "correction-precedence-unresolved"):
            self.assertIn(reason, rule["hold_if"])
        self.assertEqual(rule["later_correction"], "suspend-and-review")
        self.assertEqual(rule["incomplete_choice"], "withhold-without-substitution")

    def test_counts(self):
        census = plan["census"]
        controls = ["service_objective_revision" if k == "objective_revision" else k
                    for k in original["selection"]["controls"]]
        self.assertEqual(census["controls"], controls)
        self.assertEqual(census["binding"], census["schedule"] + ["service_objective_revision"])
        self.assertEqual(census["interval"], census["binding"] + ["interval"])
        self.assertTrue(set(original["selection"]["denominator"]) <= set(census["interval"]))
        self.assertEqual(plan["windows"], [
            dict(policy="aligned", width_minutes=15, step_minutes=15),
            dict(policy="rolling", width_minutes=15, step_minutes=1)])
        example = plan["invented_rehearsal"]
        self.assertEqual(example["pairs"], [[a, b] for a in "AB" for b in "CDE"])
        self.assertEqual(example["no_partner"], ["F"])
        self.assertEqual(example["unknown_control"], ["G", "H"])
        self.assertEqual(example["withheld"], {"I": ["first-only-including-carry-in"],
                                               "J": ["uniform-utc-no-leap-seconds"]})
        self.assertEqual(example["window_jobs"],
                         [[s, p] for s in "ABCDEFGH" for p in ("aligned", "rolling")])

    def test_cli_rejects_any_worklist_drift(self):
        self.assertEqual(run().stdout, blank)
        self.assertEqual(run("--check", data=blank).returncode, 0)
        rows = plan["routes"]
        invalid = [b"", blank[:-1], blank + b"x", b'{"task":0,' + blank[1:]]
        for edited in (rows[1:], [rows[0], *rows[:-1]], rows[::-1],
                       [rows[0] | {"query": "SENTINEL"}, *rows[1:]]):
            invalid.append(json.dumps(plan | {"routes": edited}, sort_keys=True,
                                      separators=(",", ":")).encode() + b"\n")
        for raw in invalid:
            proc = run("--check", data=raw)
            self.assertEqual((proc.returncode, proc.stdout), (2, b""))
            self.assertNotIn(b"SENTINEL", proc.stderr)
        self.assertEqual(run("--discover").returncode, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
