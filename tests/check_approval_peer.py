"""Run explicitly with the pinned Task checkout as the sole argument."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from commons_engine import Engine, encode, parse


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples"))
import approval


class PeerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.full = approval.demonstrate(cls.task)
        cls.path = cls.task / "knowledge/knowledge.json"

    def test_cli_and_units(self):
        output = subprocess.check_output(
            [sys.executable, "-B", "examples/approval.py", "--task", self.task, "--json"],
            timeout=60, cwd=ROOT)
        self.assertEqual(parse(output), self.full)
        self.assertEqual(self.full["profile"], "withheld")
        self.assertEqual(self.full["documents"]["task"]["identity"]["edition"], "1.0.2")
        goals = self.full["assumed_task_counts"]
        self.assertEqual(set(goals), {approval.INITIAL, approval.RENEW})
        self.assertEqual(goals[approval.RENEW]["methods"], ["change", "rejection"])
        self.assertEqual(goals[approval.RENEW]["unit"], "one renewed request")
        self.assertEqual(goals[approval.INITIAL]["unit"], "one approval request")
        for i in (0, 1):
            self.assertEqual(goals[approval.INITIAL]["arrivals"][i]["count"], 12000)
            self.assertEqual(goals[approval.RENEW]["arrivals"][i]["count"], 1200)
            self.assertEqual(sum(g["arrivals"][i]["count"] for g in goals.values()), 13200)

    def test_each_call(self):
        def verify(reader, result, op):
            self.assertEqual(result["answer"], reader.run(op, **result["inputs"]))
            self.assertIsNone(result["answer"]["identity"]["approval"])

        invoice = Engine(parse((ROOT / "fixtures/handle-peak/knowledge.json").read_bytes()))
        for check in self.full["invoice"].values():
            verify(invoice, check, "handle-peak")
        task = Engine(parse(self.path.read_bytes()))
        for check in self.full["alternatives"].values():
            verify(task, check, "alternatives")
        for item in self.full["methods"].values():
            verify(task, item["inspect"], "inspect")
        for item in self.full["attempts"]:
            for op, check in item["checks"].items():
                verify(task, check, op)

    def test_observations_are_separate(self):
        outputs = {row["example"]: [row["checks"][op]["answer"]["value"]
                                     for op in ("eligible", "complete", "assess")]
                   for row in self.full["attempts"]}
        self.assertEqual(outputs, {
            "ready": ["eligible", "unknown", "unknown"],
            "routed": ["eligible", "complete", "complete"],
            "changed": ["eligible", "complete", "complete"],
            "no-change-proof": ["unknown", "unknown", "partial"],
            "renewed": ["eligible", "complete", "complete"],
            "cancelled": ["eligible", "complete", "cancelled"],
            "failed-condition": ["ineligible", "complete", "complete"],
            "disputed-result": ["eligible", "conflicting", "conflicting"],
        })

    def test_missing_changed_edition_stale_and_withdrawn(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            path = root / "knowledge/knowledge.json"
            path.parent.mkdir()
            altered = parse(self.path.read_bytes())
            altered["edition"] = "1.0.1"
            path.write_bytes(encode(altered))
            for options, reason in (({}, "missing"), ({"task": root}, "different-document"),
                                    ({"task": self.task, "stale": ["task"]}, "stale"),
                                    ({"task": self.task, "withdrawn": ["task"]}, "withdrawn")):
                trial = approval.demonstrate(**options)
                self.assertEqual(trial["documents"]["task"]["holds"], [reason])
                self.assertIsNone(trial["assumed_task_counts"])
                self.assertEqual(trial["attempts"], approval.demonstrate()["attempts"])
                for k in ("invoice", "schedules"):
                    self.assertEqual(trial[k], self.full[k])

    def test_hold_workload_fixture(self):
        trial = approval.demonstrate(self.task, withdrawn=["workload"])
        self.assertTrue(all(a["answer"] is None for a in trial["invoice"].values()))
        for k in ("methods", "attempts", "alternatives", "schedules", "assumed_task_counts"):
            self.assertEqual(trial[k], self.full[k])


if __name__ == "__main__":
    PeerTests.task = Path(sys.argv[1]).resolve()
    unittest.main(argv=sys.argv[:1])
