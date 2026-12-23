"""Packaging changes must stay separate from the frozen research inputs."""

import json
import unittest
from unittest.mock import patch

from followup import compare, freeze, publication


class PublicationTests(unittest.TestCase):
    def test_historical_manifest_and_public_changes_are_distinct(self):
        self.assertEqual(freeze.digest(freeze.MANIFEST), compare.PIN)
        self.assertEqual(publication.ORIGINAL_MANIFEST_SHA256, compare.PIN)
        historical = json.loads(freeze.MANIFEST.read_bytes())
        self.assertEqual(freeze.verify(), historical)
        changed = {
            path: freeze.digest(freeze.ROOT / path)
            for path, original in historical["sha256"].items()
            if freeze.digest(freeze.ROOT / path) != original
        }
        self.assertEqual(changed, publication.PUBLIC_SHA256)
        self.assertEqual(
            set(changed),
            {
                ".gitattributes",
                ".gitignore",
                "README.md",
                "PROGRAM/SOURCES.md",
                "followup/freeze.py",
            },
        )

    def test_no_substitution_for_frozen_scientific_inputs(self):
        with patch.dict(publication.PUBLIC_SHA256, {"data/calibration.json": "0" * 64}):
            with self.assertRaisesRegex(ValueError, "unexpected publication paths"):
                freeze.verify()

    def test_public_files_are_checked_instead_of_skipped(self):
        for path in publication.PUBLIC_SHA256.copy():
            with self.subTest(path=path), patch.dict(publication.PUBLIC_SHA256, {path: "0" * 64}):
                with self.assertRaisesRegex(ValueError, "changed after freeze"):
                    freeze.verify()
