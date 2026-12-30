"""Local candidate evidence must describe the artifact actually checked."""

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from _tools import comparison_local as local
from _tools.comparison_render import DATA


class LocalComparisonTests(unittest.TestCase):
    def setUp(self):
        temporary = DATA.parents[2] / "temp"
        temporary.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=temporary)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / "docs/comparisons/comparison.json"
        self.path.parent.mkdir(parents=True)
        self.original = json.loads(DATA.read_text())
        self.path.write_text(json.dumps(self.original))
        (self.root / "pyproject.toml").write_text('[project]\nversion = "99.0.0"\n')
        self.wheel = self.root / "candidate.whl"
        with ZipFile(self.wheel, "w") as archive:
            archive.writestr(
                "django_zero_settings-99.0.0.dist-info/METADATA",
                "Metadata-Version: 2.4\nName: django-zero-settings\nVersion: 99.0.0\n"
                "Requires-Python: >=3.8\nRequires-Dist: Django>=2.2.8\n"
                "License-Expression: MIT\n\n",
            )

    def read(self):
        return json.loads(self.path.read_text())

    def cells(self, data, solution="zero"):
        return {
            feature["id"]: feature["assessments"][solution]
            for category in data["categories"]
            for feature in category["features"]
        }

    def reports(self):
        data = self.read()
        probes = [
            {
                "solution": s["id"],
                "version": s["version"],
                "result": "passed",
                "python": "3.12.16",
                "django": "6.1.3",
                "py_typed": ["zero_settings/py.typed"],
            }
            for s in data["solutions"]
        ]
        pairs = [
            {
                "solution": "zero",
                "result": "passed",
                "version": "99.0.0",
                "python": python,
                "django": django.split("==")[1],
            }
            for python, django in data["verification"]["django-zero-settings-matrix"]["pairs"]
        ]
        return probes, pairs

    def record(self, probes, pairs):
        probe_path, matrix_path = self.root / "probes.json", self.root / "matrix.json"
        probe_path.write_text(json.dumps(probes))
        matrix_path.write_text(json.dumps(pairs))
        local.record(self.root, probe_path, matrix_path)

    def test_prepare_reads_unpublished_wheel_and_preserves_history_and_curated_input(self):
        local.prepare(self.root, self.wheel)
        data = self.read()
        self.assertEqual(data["solutions"][0]["version"], "99.0.0")
        self.assertEqual(data["solutions"][1:], self.original["solutions"][1:])
        self.assertEqual(data["reviewed_on"], self.original["reviewed_on"])
        self.assertEqual(data["verification"], self.original["verification"])
        for key, source in self.original["sources"].items():
            self.assertEqual(data["sources"][key], source)
        cells, old = self.cells(data), self.cells(self.original)
        for key in ("q09", "q10", "q19"):
            self.assertEqual(cells[key], old[key])
        self.assertEqual(cells["q07"]["value"], "Django>=2.2.8")
        self.assertEqual(cells["c01"]["note"], old["c01"]["note"])
        self.assertNotEqual(cells["c01"]["sources"], old["c01"]["sources"])
        local.prepare(self.root, self.wheel)
        self.assertEqual(self.read(), data)

    def test_wrong_wheel_version_leaves_dataset_untouched(self):
        (self.root / "pyproject.toml").write_text('[project]\nversion = "99.0.1"\n')
        before = self.path.read_bytes()
        with self.assertRaisesRegex(ValueError, "wheel version"):
            local.prepare(self.root, self.wheel)
        self.assertEqual(self.path.read_bytes(), before)

    def test_record_links_only_actual_successful_results_and_preserves_earlier_records(self):
        local.prepare(self.root, self.wheel)
        prepared = self.read()
        self.record(*self.reports())
        data = self.read()
        for key, record in self.original["verification"].items():
            self.assertEqual(data["verification"][key], record)
        cells = self.cells(data)
        key = cells["q06"]["verification"][0]
        self.assertIn("Local 99.0.0 wheel", data["verification"][key]["environment"])
        self.assertNotEqual(key, "django-zero-settings-matrix")
        self.assertEqual(data["reviewed_on"], prepared["reviewed_on"])
        self.assertIn("local wheel", cells["t19"]["note"])
        self.record(*self.reports())
        self.assertEqual(data, self.read())

    def test_incomplete_failed_or_wrong_version_results_do_not_write(self):
        local.prepare(self.root, self.wheel)
        probes, pairs = self.reports()
        wrong = deepcopy(probes)
        wrong[0]["version"] = "0.0.0"
        failed = deepcopy(pairs)
        failed[0]["result"] = "blocked"
        for p, m in ((probes[:-1], pairs), (probes, pairs[:-1]), (wrong, pairs), (probes, failed)):
            with self.subTest(probes=p[0], matrix=m[0]):
                before = self.path.read_bytes()
                with self.assertRaises(ValueError):
                    self.record(p, m)
                self.assertEqual(self.path.read_bytes(), before)

    def test_changed_observation_preserves_same_day_candidate_history(self):
        local.prepare(self.root, self.wheel)
        probes, pairs = self.reports()
        self.record(probes, pairs)
        previous = self.read()
        probes[0]["python"] = "3.12.17"
        self.record(probes, pairs)
        current = self.read()
        for key, record in previous["verification"].items():
            self.assertEqual(current["verification"][key], record)
        self.assertGreater(len(current["verification"]), len(previous["verification"]))


if __name__ == "__main__":
    unittest.main()
