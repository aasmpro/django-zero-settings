"""Offline regression tests for comparison metadata generation."""

from copy import deepcopy
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import URLError

from _tools import comparison_refresh as generator
import docs as docs_cli


class GenerateComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(generator.DATA.read_text())

    def metadata(self, distribution, version=None):
        return {
            "info": {
                "version": version or "2.1.0",
                "requires_python": ">=3.10",
                "requires_dist": ["Django>=4.2", 'example; extra == "test"'],
                "license_expression": "MIT",
            },
            "urls": [
                {"upload_time_iso_8601": "2026-12-30T12:00:00Z"},
                {"upload_time_iso_8601": "2026-12-29T12:00:00Z"},
            ],
        }

    def generate(self, **kwargs):
        return generator.refresh(
            self.data, ["zero"], observed_on="2026-12-30", fetch=self.metadata, **kwargs
        )

    def cells(self, data, solution="zero"):
        return {
            feature["id"]: feature["assessments"][solution]
            for category in data["categories"]
            for feature in category["features"]
        }

    def test_metadata_refresh_preserves_review_and_other_solutions(self):
        original = deepcopy(self.data)
        result = self.generate()
        cells = self.cells(result)
        self.assertEqual(self.data, original)
        self.assertEqual(result["reviewed_on"], original["reviewed_on"])
        self.assertEqual(result["verification"], original["verification"])
        self.assertEqual(cells["c01"], self.cells(original)["c01"])
        self.assertEqual(self.cells(result, "appconf"), self.cells(original, "appconf"))
        self.assertEqual(cells["q01"]["value"], ">=3.10")
        self.assertEqual(cells["q07"]["value"], 'Django>=4.2; example; extra == "test"')
        self.assertEqual(cells["q08"]["value"], "MIT")
        self.assertEqual(cells["q09"]["value"], "2.1.0")
        self.assertEqual(cells["q10"]["value"], "2026-12-29")
        self.assertTrue(result["scope"].startswith("144 features"))
        self.assertEqual(result, self.generate())

    def test_new_release_detaches_prior_verification_and_sources(self):
        result = self.generate(version="2.1.0")
        cells = self.cells(result)
        self.assertEqual(result["solutions"][0]["version"], "2.1.0")
        self.assertIn("Not reviewed", result["solutions"][0]["strengths"])
        for key, cell in cells.items():
            if key not in ("q01", "q07", "q08", "q09", "q10"):
                self.assertEqual(cell["status"], "not_verified", key)
                self.assertNotIn("verification", cell, key)
                self.assertNotIn("value", cell, key)
        self.assertEqual(cells["q01"]["sources"], ["django-zero-settings-metadata-2-1-0"])
        self.assertEqual(
            result["sources"]["django-zero-settings-code"],
            self.data["sources"]["django-zero-settings-code"],
        )
        self.assertEqual(result["verification"], self.data["verification"])
        generator.validate(result)

    def test_missing_metadata_is_unverified(self):
        def missing(distribution, version=None):
            return {"info": {"version": version or "2.1.0"}, "urls": []}

        result = generator.refresh(self.data, ["zero"], fetch=missing)
        for key in ("q01", "q08", "q10"):
            self.assertEqual(self.cells(result)[key]["status"], "not_verified")
            self.assertNotIn("value", self.cells(result)[key])

    def test_all_solutions_refresh_without_changing_evaluated_versions(self):
        result = generator.refresh(
            self.data, generator.SOLUTION_IDS, fetch=self.metadata, observed_on="2026-12-30"
        )
        for before, after in zip(self.data["solutions"], result["solutions"]):
            self.assertEqual(before["version"], after["version"])
            self.assertEqual(self.cells(result, after["id"])["q09"]["value"], "2.1.0")

    def test_unexpected_release_version_is_rejected(self):
        def incorrect(distribution, version=None):
            return self.metadata(distribution, "0.0.0")

        with self.assertRaisesRegex(ValueError, "unexpected version"):
            generator.refresh(self.data, ["zero"], fetch=incorrect)

    def test_cli_writes_valid_candidate_and_leaves_output_intact_on_failure(self):
        directory = generator.ROOT / "temp"
        directory.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=directory) as temporary:
            output = Path(temporary) / "candidate.json"
            with patch.object(
                generator, "fetch_metadata", side_effect=self.metadata
            ), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(
                    docs_cli.main(["comparison", "refresh", "--output", str(output)]), 0
                )
            generator.validate(json.loads(output.read_text()))
            before = output.read_bytes()
            with patch.object(
                generator, "fetch_metadata", side_effect=URLError("offline")
            ), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(
                    docs_cli.main(["comparison", "refresh", "--output", str(output)]), 1
                )
            self.assertEqual(output.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
