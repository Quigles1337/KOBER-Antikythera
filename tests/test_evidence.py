"""All test-only readings below are synthetic, with no historical content."""

import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from antikythera.evidence import CALIBRATION, Reading, assess, load_readings
from antikythera.eym import FREETH, generate
from antikythera.solver import analyze, solve


class ReadingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=CALIBRATION.parents[1])
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "test.json"
        self.cal = load_readings(CALIBRATION)
        self.row = dict(
            id="test-only",
            month=2,
            kind="lunar",
            status="observed",
            value=True,
            locator="synthetic cell",
            note="unit test only",
        )

    def holdout(self, readings, **changes):
        payload = dict(
            role="holdout",
            source="SYNTHETIC",
            reference="unit test fixture",
            basis="simulated for tests",
            readings=readings,
        )
        payload.update(changes)
        self.path.write_text(json.dumps(payload), encoding="utf-8")
        return load_readings(self.path, calibration=self.cal)

    def test_only_explicit_observed_signs_are_scored(self):
        report = analyze(FREETH, self.cal)
        cal = report["calibration"]
        self.assertEqual((cal["tested"], cal["skipped"], cal["counterexamples"]), (4, 2, 0))
        self.assertEqual(
            {(r["month"], r["kind"]) for r in cal["readings"] if r["outcome"] == "match"},
            {(13, "solar"), (78, "solar"), (137, "lunar"), (137, "solar")},
        )
        self.assertEqual(report["holdout"]["verdict"], "untested")
        self.assertIsNone(report["holdout"]["source"])
        self.assertEqual(len(cal["sha256"]), 64)

    def test_missing_never_supplies_a_negative(self):
        for month in (1, 2):  # predicted lunar false and true respectively
            data = self.holdout([dict(self.row, month=month, status="missing", value=None)])
            result = assess(generate(), data)
            self.assertEqual(result["verdict"], "untested")
            self.assertEqual((result["counterexamples"], result["tested"]), (0, 0))
            self.assertEqual(result["readings"][0]["outcome"], "skipped")
            self.assertIsNone(result["readings"][0]["value"])
        for value in (False, True):
            with self.assertRaisesRegex(ValueError, "missing"):
                self.holdout([dict(self.row, status="missing", value=value)])

    def test_unscored_disagreements_cannot_falsify(self):
        for status in ("uncertain", "reconstructed"):
            data = self.holdout([dict(self.row, status=status, value=False)])
            result = assess(generate(), data)
            self.assertEqual(result["verdict"], "untested")
            self.assertEqual(result["skipped"], 1)
        self.assertEqual(assess(generate(), self.holdout([]))["verdict"], "untested")

    def test_readable_negative_and_positive_produce_traceable_counterexamples(self):
        data = self.holdout(
            [
                dict(self.row, value=False, absence_basis="synthetic fully legible blank"),
                dict(self.row, id="test-2", month=1),
                dict(self.row, id="test-3", month=8),
            ]
        )
        report = analyze(FREETH, self.cal, data)
        self.assertEqual(report["reproduction"]["failures"], [])
        self.assertEqual(report["calibration"]["verdict"], "compatible")
        holdout = report["holdout"]
        self.assertEqual(holdout["verdict"], "contradicted")
        self.assertEqual((holdout["tested"], holdout["counterexamples"]), (3, 2))
        self.assertEqual(holdout["source"], "SYNTHETIC")
        self.assertEqual(
            [r["outcome"] for r in holdout["readings"]],
            ["counterexample", "counterexample", "match"],
        )
        first = holdout["readings"][0]
        self.assertEqual(
            (first["locator"], first["value"], first["predicted"]), ("synthetic cell", False, True)
        )
        with self.assertRaisesRegex(ValueError, "calibration"):
            solve(data)
        with self.assertRaisesRegex(ValueError, "holdout"):
            analyze(FREETH, self.cal, self.cal)
        with self.assertRaisesRegex(ValueError, "calibration"):
            analyze(FREETH, data)

    def test_no_silent_conversion_or_lost_provenance(self):
        for bad in (
            {"month": 0},
            {"month": 224},
            {"month": True},
            {"month": 2.0},
            {"status": "assumed"},
            {"value": 0},
            {"value": "true"},
            {"value": None},
            {"value": False},
            {"locator": "  "},
            {"id": ""},
            {"kind": "glyph"},
            {"note": None},
            {"absence_basis": "unexpected"},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                Reading(**{**self.row, **bad})
        with self.assertRaises(ValueError):
            replace(self.cal.readings[0], status="missing")
        for bad in (
            {"basis": ""},
            {"source": " "},
            {"reference": None},
            {"role": "calibration"},
            {"extra": 1},
        ):
            with self.assertRaises(ValueError):
                self.holdout([self.row], **bad)

    def test_duplicate_keys_records_and_malformed_objects(self):
        self.path.write_text('{"value": true, "value": false}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            load_readings(self.path)
        for bad in (
            None,
            [None],
            [{}],
            [dict(self.row, typo=True)],
            [self.row, dict(self.row, month=1)],
            [self.row, dict(self.row, id="test-2")],
        ):
            with self.assertRaises(ValueError):
                self.holdout(bad)

    def test_reject_recycled_calibration(self):
        for key in ("source", "reference"):
            with self.assertRaisesRegex(ValueError, "reuses"):
                self.holdout([self.row], **{key: getattr(self.cal, key)})
        for row in (dict(self.row, id="F14-078-S"), dict(self.row, month=78, kind="solar")):
            with self.assertRaisesRegex(ValueError, "overlaps"):
                self.holdout([row])
        with self.assertRaisesRegex(ValueError, "role"):
            load_readings(CALIBRATION, calibration=self.cal)

    def test_new_evidence_can_challenge_a_reconstruction(self):
        held = self.holdout(
            [
                dict(
                    self.row,
                    month=149,
                    kind="solar",
                    value=False,
                    absence_basis="synthetic readable space",
                )
            ]
        )
        report = analyze(FREETH, self.cal, held)
        self.assertEqual(report["holdout"]["counterexamples"], 1)
        self.assertEqual(report["calibration"]["counterexamples"], 0)
