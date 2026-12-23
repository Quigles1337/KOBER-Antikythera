import csv
import json
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from math import prod
from pathlib import Path

from antikythera.eym import FREETH, hypotheses
from antikythera.gears import EXELIGMOS, SAROS, check_gears
from antikythera.solver import describe

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "analysis"


class GearTests(unittest.TestCase):
    def test_magnitudes_and_periods_are_exact(self):
        saros = prod(m.ratio for m in SAROS)
        step = prod(m.ratio for m in EXELIGMOS)
        self.assertIsInstance(saros, Fraction)
        self.assertIsInstance(step, Fraction)
        self.assertEqual(saros, Fraction(940, 4237))
        self.assertEqual(step, Fraction(1, 12))
        self.assertEqual(saros * step, Fraction(235, 12711))
        self.assertEqual(saros * Fraction(19, 235), Fraction(4, 223))
        self.assertEqual(saros * step * Fraction(19, 235), Fraction(1, 669))
        self.assertTrue(all(c["match"] for c in check_gears()["checks"]))

    def test_invalid_teeth(self):
        for value in (0, -1, True, 26.9):
            with self.assertRaises(ValueError):
                check_gears(value)


class CliTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def cli(self, *args, code=0):
        run = subprocess.run(
            [sys.executable, "-B", "-m", "antikythera", *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=45,
        )
        self.assertEqual(run.returncode, code, run.stderr + run.stdout)
        self.assertNotIn("Traceback", run.stderr)
        if code == 2:
            self.assertIn("error:", run.stderr)
        return run.stdout

    def test_reproducible_exports(self):
        path = self.folder / "cycle.csv"
        report = self.folder / "report.json"
        first = self.cli("analyze", "--json", "--csv", path, "--report", report)
        self.assertEqual(first, self.cli("analyze", "--json"))
        self.assertEqual(first, report.read_text(encoding="utf-8"))
        self.assertEqual(report.read_bytes(), (SAMPLES / "baseline.json").read_bytes())
        self.assertEqual(path.read_bytes(), (SAMPLES / "eym-223.csv").read_bytes())
        data = json.loads(first)
        self.assertEqual(data["reproduction"]["checks"], 35)
        self.assertEqual(data["reproduction"]["failures"], [])
        self.assertEqual(data["holdout"]["verdict"], "untested")
        with path.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([int(r["month"]) for r in rows], list(range(1, 224)))
        self.assertEqual(rows[77]["predicted_glyph"], "solar")
        self.assertEqual(rows[148]["predicted_glyph"], "both")
        self.assertEqual(
            [int(r["month"]) for r in rows if r["lunar_suppressed"] == "1"], [38, 126, 173]
        )
        self.assertEqual(sum(int(r["solar"]) for r in rows), 28)

    def test_alternatives_distinguish_reproduction_from_observations(self):
        raw = json.loads(self.cli("analyze", "--keep-consecutive", "--json", code=1))
        self.assertEqual(raw["calibration"]["verdict"], "compatible")
        self.assertEqual(raw["counts"]["glyphs"], 54)
        self.assertIn(
            {"id": "glyph[38]", "source": "F14 Fig. 6A", "expected": "none", "actual": "lunar"},
            raw["reproduction"]["failures"],
        )
        wide = json.loads(self.cli("analyze", "--solar-south", "20", "--json", code=1))
        self.assertEqual(wide["counts"]["solar"], 41)
        swap = self.cli("analyze", "--descending", "289", code=1)
        self.assertIn("F14-013-S", swap)
        self.assertIn("F14-137-S", swap)
        self.assertIn("Holdout readings   untested", swap)

    def test_same_totals_can_have_different_months(self):
        shifted = json.loads(self.cli("analyze", "--descending", "68", "--json", code=1))
        self.assertTrue(shifted["reproduction"]["matches_totals"])
        self.assertTrue(shifted["reproduction"]["failures"])

    def test_shifted_report_fails_reproduction_without_an_observed_conflict(self):
        output = self.cli("analyze", "--descending", "64", "--json", code=1)
        self.assertEqual(output.encode(), (SAMPLES / "shifted-64.json").read_bytes())
        shifted = json.loads(output)
        self.assertTrue(shifted["reproduction"]["matches_totals"])
        self.assertEqual(len(shifted["reproduction"]["failures"]), 30)
        self.assertEqual(shifted["calibration"]["verdict"], "compatible")
        self.assertEqual(shifted["holdout"]["verdict"], "untested")

    def test_grid_is_bounded_and_calibration_only(self):
        self.assertEqual(len(set(hypotheses())), 446 * 2 * 2)
        output = self.cli("solve", "--json")
        self.assertEqual(output.encode(), (SAMPLES / "grid.json").read_bytes())
        report = json.loads(output)
        self.assertEqual(report["tested"], 1784)
        self.assertEqual(report["matching_totals_alone"], 223)
        self.assertEqual(report["compatible_with_observations_alone"], 72)
        self.assertEqual(report["matching_totals_and_observations"], 6)
        fits = report["predictions_before_month_checks"]
        self.assertEqual([f["hypothesis"]["descending"] for f in fits], [56, 58, 60, 62, 64, 66])
        self.assertEqual(
            [(f["month_78"], f["month_149"]) for f in fits],
            [("both", "lunar")] * 5 + [("solar", "both")],
        )
        self.assertEqual(report["matching_all_calibration"], [describe(FREETH)])
        self.assertEqual(len(report["controls"]), 3)
        self.cli("solve", "--holdout", "anything", code=2)

    def test_wrong_gear_affects_absolute_rates_but_not_reduction(self):
        report = json.loads(self.cli("gears", "--m3", "26", "--json", code=1))
        checks = {c["id"]: c for c in report["checks"]}
        self.assertEqual(checks["saros_turns_in_223_months"]["actual"], "104/27")
        self.assertEqual(checks["exeligmos_turns_in_669_months"]["actual"], "26/27")
        self.assertEqual([k for k, v in checks.items() if v["match"]], ["exeligmos_per_saros_turn"])

    def test_holdout_is_separate_and_actionable(self):
        path = self.folder / "simulated.json"
        obj = dict(
            role="holdout",
            source="simulated",
            reference="CLI unit test",
            basis="simulated for tests",
            readings=[
                dict(
                    id="case1",
                    month=1,
                    kind="lunar",
                    status="observed",
                    value=True,
                    locator="simulated cell 1",
                    note="synthetic test",
                )
            ],
        )
        path.write_text(json.dumps(obj), encoding="utf-8")
        result = json.loads(self.cli("analyze", "--json", "--holdout", path, code=1))
        self.assertEqual(result["holdout"]["verdict"], "contradicted")
        self.assertEqual(result["holdout"]["counterexamples"], 1)
        self.assertEqual(result["calibration"]["counterexamples"], 0)
        self.assertEqual(result["reproduction"]["failures"], [])
        obj["readings"][0].update(status="missing", value=None)
        path.write_text(json.dumps(obj), encoding="utf-8")
        self.assertIn("Holdout readings   untested", self.cli("analyze", "--holdout", path))
        obj["readings"][0].update(value=False)
        path.write_text(json.dumps(obj), encoding="utf-8")
        self.cli("analyze", "--holdout", path, code=2)

    def test_invalid_arguments_and_input_files(self):
        for flag, value in (
            ("--months", "0"),
            ("--months", "224"),
            ("--m3", "-2"),
            ("--descending", "446"),
            ("--solar-south", "21"),
            ("--holdout", "data/calibration.json"),
        ):
            self.cli("analyze", flag, value, code=2)
        self.cli("analyze", "--holdout", self.folder / "no-file", code=2)
        path = self.folder / "existing"
        path.write_text("keep me", encoding="utf-8")
        self.cli("analyze", "--csv", path, code=2)
        self.assertEqual(path.read_text(encoding="utf-8"), "keep me")
        fresh = self.folder / "new"
        self.cli("analyze", "--csv", fresh, "--report", path, code=2)
        self.cli("analyze", "--csv", fresh, "--report", fresh, code=2)
        self.assertFalse(fresh.exists())
