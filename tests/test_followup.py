import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from antikythera.__main__ import write_csv
from antikythera.eym import Hypothesis
from antikythera.solver import describe
from followup import compare, freeze
from followup.freeze import FROZEN, HERE, NAMES, ROOT


class FreezeTests(unittest.TestCase):
    def test_complete_calendars_reproduce_exactly(self):
        info, matrix = compare.predictions()
        self.assertEqual(len(matrix), 223 * 3)
        self.assertEqual(len(info["sha256"]), 32)
        self.assertEqual(info["frozen_utc"], "2026-12-23T03:50:06+00:00")
        grid = json.loads((ROOT / "analysis/grid.json").read_bytes())
        selected = grid["predictions_before_month_checks"]
        self.assertEqual(list(info["candidates"].values()), [r["hypothesis"] for r in selected])
        with tempfile.TemporaryDirectory(dir=ROOT) as temp:
            for d in (56, 58, 60, 62, 64, 66):
                m = Hypothesis(d)
                self.assertEqual(info["candidates"][f"D{d}"], describe(m))
                fresh = Path(temp) / f"D{d}.csv"
                write_csv(fresh, m)
                self.assertEqual(fresh.read_bytes(), (FROZEN / fresh.name).read_bytes())
        self.assertEqual(
            (FROZEN / "D66.csv").read_bytes(), (ROOT / "analysis/eym-223.csv").read_bytes()
        )

    def test_all_and_only_differences_were_frozen(self):
        _, matrix = compare.predictions()
        for month in range(1, 224):
            for name in NAMES:
                self.assertEqual(
                    matrix[month, "any"][name],
                    matrix[month, "lunar"][name] or matrix[month, "solar"][name],
                )
        expected = [
            [str(month), kind, *(str(int(answers[n])) for n in NAMES)]
            for (month, kind), answers in matrix.items()
            if len(set(answers.values())) > 1
        ]
        self.assertEqual(len(expected), 60)
        self.assertEqual(len({r[0] for r in expected}), 37)
        with (FROZEN / "splits.csv").open(encoding="utf-8", newline="") as inp:
            self.assertEqual(list(csv.reader(inp)), [["month", "question", *NAMES], *expected])

    def test_fail_closed_on_changed_manifest_or_file(self):
        with patch.object(compare, "PIN", "0" * 64), self.assertRaisesRegex(ValueError, "manifest"):
            compare.compare()
        original = freeze.digest

        def altered_digest(path):
            return "bad hash" if path.name == "D64.csv" else original(path)

        with (
            patch.object(freeze, "digest", altered_digest),
            self.assertRaisesRegex(ValueError, "changed after freeze.*D64"),
        ):
            compare.compare()


class PublicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = compare.compare()
        cls.by_month = {row["month"]: row for row in cls.report["readings"]}

    def test_published_counterexamples_and_sensitivity(self):
        expected = {
            "D56": [26, 79, 114, 120, 131, 178, 184],
            "D58": [79, 120, 131, 178],
            "D60": [79, 120, 131, 178],
            "D62": [79, 131, 178],
            "D64": [79, 178],
            "D66": [],
        }
        for name, months in expected.items():
            result = self.report["candidates"][name]
            for key, subset, size in [
                ("recheck", months, 7),
                ("known_only", [m for m in months if m != 184], 6),
            ]:
                ids = [f"IJ19-{m:03}-{'L' if m < 131 else 'S'}" for m in subset]
                self.assertEqual(result[key]["tested"], size)
                self.assertEqual(result[key]["counterexamples"], ids)
                self.assertEqual(result[key]["verdict"], "contradicted" if ids else "compatible")
        for month in (79, 178):
            r = self.by_month[month]
            self.assertIs(r["value"], True)
            self.assertEqual(r["conflicts"], list(NAMES[:-1]))
            self.assertEqual([n for n, val in r["predicted"].items() if val], ["D66"])
        self.assertEqual(self.by_month[184]["basis"], "strengthened")

    def test_context_never_becomes_independent_validation(self):
        row = self.by_month[61]
        self.assertEqual(row["track"], "context")
        self.assertEqual(row["predicted"], dict.fromkeys(NAMES, True))
        self.assertNotIn("declared_holdout", self.report)
        for c in self.report["candidates"].values():
            self.assertEqual(c["context"]["tested"], 1)
            self.assertEqual(c["context"]["counterexamples"], [])
            self.assertEqual(
                c["holdout"], {"tested": 0, "counterexamples": [], "verdict": "untested"}
            )

    def test_skips_in_both_directions(self):
        self.assertEqual(len(self.report["skipped"]), 7)
        for m in (8, 73, 78, 113, 149, 189, 213):
            row = self.by_month[m]
            self.assertEqual(row["track"], "skipped")
            self.assertIsNone(row["conflicts"])
            self.assertNotEqual(row["status"], "observed")
        self.assertEqual(self.by_month[149]["status"], "missing")
        self.assertEqual(self.by_month[213]["status"], "reconstructed")
        self.assertIs(self.by_month[213]["predicted"]["D66"], False)
        self.assertIs(self.by_month[213]["value"], True)
        for m in (73, 78, 113, 149, 189):
            self.assertIsNone(self.by_month[m]["value"])

    def test_review_rejects_ambiguous_input_or_relabeling(self):
        original = compare.REGISTER.read_bytes()
        for change in (
            {"status": "missing", "value": False},
            {"status": "reconstructed"},
            {"value": False, "absence_basis": "unsupported"},
            {"basis": "holdout"},
            {"history": " "},
            {"locator": ""},
            {"month": 79},
            {"id": "IJ19-079-L"},
        ):
            obj = json.loads(original)
            obj["readings"][0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                compare.register(json.dumps(obj))
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            compare.register(b'{"basis":"known","basis":"excluded"}')


class FollowupCliTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def simulated(self, **changes):
        row = dict(
            id="simulation",
            month=19,
            kind="solar",
            locator="unit test only",
            status="observed",
            value=True,
            note="simulated positive",
        )
        row.update(changes)
        content = dict(
            role="holdout",
            basis="simulation only",
            source="synthetic",
            reference="local test",
            readings=[row],
        )
        path = self.folder / "synthetic.json"
        path.write_text(json.dumps(content), encoding="utf-8")
        return path

    def test_external_set_cannot_repeat_fitted_or_screened_readings(self):
        for month, kind in [(13, "solar"), (79, "lunar"), (61, "lunar"), (8, "solar")]:
            with self.subTest(month=month), self.assertRaisesRegex(ValueError, "overlap|screened"):
                compare.compare(self.simulated(month=month, kind=kind))
        path = self.simulated()
        obj = json.loads(path.read_bytes())
        obj["source"] = "ij19"
        path.write_text(json.dumps(obj), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "screened source"):
            compare.compare(path)

    def test_external_input_cannot_change_the_calendars_or_rechecks(self):
        standard = compare.compare()
        simulated = compare.compare(self.simulated())
        lost = compare.compare(self.simulated(status="missing", value=None))
        self.assertEqual(simulated["readings"][:-1], standard["readings"])
        for name, candidate in simulated["candidates"].items():
            self.assertEqual(candidate["recheck"], standard["candidates"][name]["recheck"])
            self.assertEqual(lost["candidates"][name]["holdout"]["verdict"], "untested")
            expected = "compatible" if name in ("D56", "D58") else "contradicted"
            self.assertEqual(candidate["holdout"]["verdict"], expected)

    def test_byte_stable_report_and_overwrite_protection(self):
        dest = self.folder / "out.json"
        cmd = [sys.executable, "-B", "-m", "followup.compare", "--json", "--report", dest]
        first = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=20)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(first.stdout.encode(), (HERE / "results.json").read_bytes())
        second = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=20)
        self.assertEqual(second.returncode, 2)
        self.assertNotIn("Traceback", second.stderr)
        self.assertEqual(dest.read_bytes(), first.stdout.encode())
