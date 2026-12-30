"""Offline protocol checks for proposed, synthetic operation definitions."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from commons_engine import DataError, Engine, VERSION, encode, package_bytes, parse

ROOT = Path(__file__).resolve().parents[1]


class ContractTests(unittest.TestCase):
    def test_scope(self):
        adoption = parse((ROOT / "sces/adoption.json").read_bytes())
        self.assertEqual(VERSION, "1.1.1")
        self.assertEqual(adoption["mode"], "index")
        self.assertFalse((ROOT / "sces/publication.json").exists(),
                         "Replace the bootstrap check with protected publication validation before selection")
        names = set(adoption["predicates"]) - {"identity"}
        self.assertTrue(names)
        self.assertEqual(names, {p.name for p in (ROOT / "fixtures").iterdir() if p.is_dir()})
        for name in sorted(names):
            with self.subTest(name=name):
                self.check_profile(adoption["repository"].split("/")[1], name)

    def check_profile(self, repo, name):
        folder = ROOT / "fixtures" / name
        doc = parse((folder / "knowledge.json").read_bytes())
        cases = parse((folder / "cases.json").read_bytes())
        self.assertEqual(doc["dataset"], repo + "-fixture-" + name)
        self.assertEqual(set(doc["rules"]["operations"]), {name})
        source = json.dumps([doc["records"], doc["rules"]["operations"][name]],
                            sort_keys=True, separators=(",", ":")).encode()
        self.assertEqual(hashlib.sha256(source).hexdigest(), doc["source"])
        self.assertEqual({c["case"] for c in cases}, {"positive", "boundary", "negative", "conflict"})
        package = package_bytes(doc)
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "fixture.zip"
            path.write_bytes(package)
            reader = Engine.open(path, sha256=Engine(doc).identity["sha256"])
            self.assertEqual(package, package_bytes(parse(encode(doc))))
            with self.assertRaises(DataError):
                Engine.open(path, sha256="0" * 64)
            for case in cases:
                answer = reader.run(name, **case["inputs"])
                self.assertEqual(encode(answer["value"]), encode(case["expect"]["value"]))
                self.assertEqual(answer["status"], case["expect"]["status"])
                self.assertTrue(answer["trace"])
            first = next(c["inputs"] for c in cases if c["case"] == "positive")
            with self.assertRaises(DataError):
                reader.run(name, **first, extra=True)
            for state in ("withdrawn", "unknown", "insufficient"):
                changed = copy.deepcopy(doc)
                changed["evidence"]["premise"]["status"] = state
                result = Engine(changed).run(name, **first)
                self.assertIsNone(result["value"])
                self.assertEqual(result["status"], "unresolved")
                self.assertTrue(result["unknown"])
            # An unrelated disputed record must not contaminate an intact one.
            changed = copy.deepcopy(doc)
            changed["records"].reverse()
            self.assertTrue(Engine(changed).run(name, **first)["value"])


if __name__ == "__main__":
    unittest.main()
