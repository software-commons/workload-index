"""Standalone approval workload checks. Task Index is optional."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from commons_engine import DataError
from examples import approval


class ApprovalTests(unittest.TestCase):
    def test_month_and_minute(self):
        schedules = approval.demonstrate()["schedules"]
        for minute, expected in enumerate((114, 90)):
            scenario = schedules[minute]
            streams = scenario["streams"]
            self.assertEqual(streams["initial"]["peak"], 90)
            self.assertEqual(streams["renewals"]["peak"], 24)
            self.assertEqual(streams["renewals"]["first_peak_minute"], minute)
            self.assertEqual(streams["all"]["count"], 13200)
            self.assertEqual(streams["all"]["peak"], expected)
            self.assertEqual(scenario["exceeded"], ["minute"] if minute == 0 else [])

    def test_inclusive_and_joint_limits(self):
        def results(monthly, minute):
            trial = approval.demonstrate(monthly=monthly, minute=minute)
            return [v["exceeded"] for v in trial["schedules"]]

        self.assertEqual(results(13200, 114), [[], []])
        self.assertEqual(results(13200, 113), [["minute"], []])
        self.assertEqual(results(13199, 90), [["month", "minute"], ["month"]])
        self.assertEqual(results(0, 0), [["month", "minute"]] * 2)

    def test_invalid(self):
        for limit in (-1, 2**53, True, 99.0, "12", None):
            with self.assertRaises(DataError):
                approval.demonstrate(minute=limit)
        with self.assertRaises(DataError):
            approval.demonstrate(stale=["unlisted"])
        with patch.object(approval, "VERSION", "1.2.1"), self.assertRaises(DataError):
            approval.demonstrate()

    def test_invoice_does_not_establish_requests(self):
        trial = approval.demonstrate()
        self.assertEqual(trial["origin"], "synthetic")
        self.assertEqual(trial["profile"], "withheld")
        answers = trial["invoice"]
        self.assertIs(answers["at-limit"]["answer"]["value"], True)
        self.assertIs(answers["changed-unit"]["answer"]["value"], False)
        self.assertEqual(answers["disputed-burst"]["answer"]["status"], "conflicting")
        self.assertEqual(answers, approval.demonstrate(monthly=0, minute=0)["invoice"])

    def test_missing_task(self):
        trial = approval.demonstrate()
        self.assertEqual(trial["documents"]["task"]["holds"], ["missing"])
        self.assertIsNone(trial["assumed_task_counts"])
        self.assertTrue(all(row["stream"] is None for row in trial["methods"].values()))
        self.assertTrue(all(v["answer"] is None for row in trial["attempts"]
                            for v in row["checks"].values()))

    def test_independent_holds(self):
        trial = approval.demonstrate(stale=["workload", "task"], withdrawn=["task", "workload"])
        self.assertEqual(trial["documents"]["task"]["holds"], ["stale", "withdrawn", "missing"])
        self.assertEqual(trial["documents"]["workload"]["holds"], ["stale", "withdrawn"])
        self.assertTrue(all(i["answer"] is None for i in trial["invoice"].values()))
        self.assertEqual(trial["schedules"], approval.demonstrate()["schedules"])

    def test_file_mismatch(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            path = root / "knowledge/knowledge.json"
            path.parent.mkdir()
            for content, reason in ((b"invalid", "different-document"),
                                    (b"x" * 2_100_001, "oversize")):
                path.write_bytes(content)
                report = approval.demonstrate(root, withdrawn=["task"])
                self.assertEqual(report["documents"]["task"]["holds"], ["withdrawn", reason])
                self.assertIsNone(report["assumed_task_counts"])
                self.assertTrue(report["invoice"]["at-limit"]["answer"]["value"])


if __name__ == "__main__":
    unittest.main()
