"""Offline regression tests for evidence validation and deterministic generation."""

from copy import deepcopy
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from _tools import comparison_render as comparison
import docs as docs_cli


class ComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(comparison.DATA.read_text())

    def test_complete_dataset_and_deterministic_generation(self):
        comparison.validate(self.data)
        first = comparison.render(self.data)
        self.assertEqual(first, comparison.render(deepcopy(self.data)))
        details = "\n".join(page.get("details", "") for page in first.values())
        self.assertEqual(details.count('??? note "'), 9)
        self.assertEqual(details.count('<span id="feature-'), 144)
        self.assertEqual(details.count('<span id="assessment-'), 1421)
        expected = {
            "index": 0,
            "configuration": 70,
            "lifecycle": 32,
            "development": 23,
            "project-details": 19,
        }
        for slug, count in expected.items():
            self.assertEqual(first[slug].get("details", "").count('<span id="feature-'), count)
            original = comparison.PAGES[slug].read_text()
            self.assertEqual(comparison.update_page(original, first[slug]), original)
        for category in self.data["categories"]:
            self.assertIn('??? note "%s"' % category["title"], details)
            self.assertNotIn("### " + category["title"], details)
            for feature in category["features"]:
                self.assertEqual(details.count('<span id="feature-%s">' % feature["id"]), 1)

    def test_cross_page_evidence_and_verification_links(self):
        pages = comparison.render(self.data)
        for slug in ("configuration", "lifecycle", "development"):
            self.assertIn("(project-details.md#evidence-", pages[slug]["details"])
            self.assertIn("(project-details.md#verification-", pages[slug]["details"])
        self.assertIn("(#evidence-", pages["project-details"]["details"])
        self.assertNotIn("(project-details.md#", pages["project-details"]["references"])

    def test_highlights_follow_evidence_including_zerosettings_tradeoffs(self):
        highlights = comparison.render(self.data)["index"]["highlights"]
        self.assertIn("**django-zero-settings**", highlights)
        self.assertIn("**[❌ Unsupported](development.md#assessment-s02-zero)**", highlights)
        self.assertIn("(lifecycle.md#assessment-d10-zero)", highlights)
        self.assertIn("(configuration.md#assessment-t04-pydantic)", highlights)
        for solution in self.data["solutions"]:
            self.assertIn(solution["package"], highlights.splitlines()[0])
            for feature in comparison.HIGHLIGHT_FEATURES:
                self.assertIn("#assessment-%s-%s)" % (feature, solution["id"]), highlights)
        data = deepcopy(self.data)
        data["categories"][0]["features"][7]["assessments"]["zero"]["status"] = "not_verified"
        updated = comparison.render(data)["index"]["highlights"]
        self.assertIn("**[❔ Not verified](configuration.md#assessment-c08-zero)**", updated)
        self.assertNotIn("[✅ Native](configuration.md#assessment-c08-zero)", updated)

    def test_package_names_identify_citations_and_preserve_legacy_links(self):
        pages = comparison.render(self.data)
        references = pages["project-details"]["references"]
        all_pages = "\n".join(text for sections in pages.values() for text in sections.values())
        for solution in self.data["solutions"]:
            self.assertEqual(solution["short_name"], solution["package"])
            for source in solution["sources"]:
                self.assertTrue(source.startswith(solution["package"] + "-"))
        for key, source in self.data["sources"].items():
            self.assertIn('id="evidence-%s"' % key, references)
            self.assertIn("**%s:**" % key, references)
            for alias in source.get("aliases", []):
                self.assertIn('id="evidence-%s"' % alias, references)
                self.assertNotIn("[%s](" % alias, all_pages)
        zero = next(s for s in self.data["solutions"] if s["id"] == "zero")
        self.assertTrue(any("[%s]" % key in all_pages for key in zero["sources"]))
        self.assertIn("[django-app-settings-readme]", all_pages)

    def test_abbreviated_labels_and_unsafe_legacy_references_are_rejected(self):
        data = deepcopy(self.data)
        data["solutions"][0]["short_name"] = "zero"
        with self.assertRaisesRegex(ValueError, "label must use its package name"):
            comparison.validate(data)
        data = deepcopy(self.data)
        data["sources"]["django-zero-settings-code"]["aliases"] = ['bad"reference']
        with self.assertRaisesRegex(ValueError, "legacy reference"):
            comparison.validate(data)

    def test_metadata_keeps_values_uncertainty_and_evidence_without_badges(self):
        page = comparison.render(self.data)["project-details"]["details"]
        for feature in self.data["categories"][-1]["features"]:
            if feature.get("kind") != "metadata":
                continue
            start = page.index('<span id="feature-%s">' % feature["id"])
            end = page.find('<span id="feature-', start + 1)
            section = page[start:] if end == -1 else page[start:end]
            for badge in ("✅", "⚠️", "❌", "❔"):
                self.assertNotIn(badge, section)
            for solution, assessment in feature["assessments"].items():
                if solution == "django":
                    self.assertNotIn('id="assessment-%s-django"' % feature["id"], section)
                    continue
                self.assertIn('id="assessment-%s-%s"' % (feature["id"], solution), section)
                self.assertIn(comparison.escape(assessment["note"]), section)
                self.assertIn(
                    comparison.escape(comparison.assessment_label(feature, assessment)), section
                )
                for source in assessment["sources"]:
                    self.assertIn("(#evidence-%s)" % source, section)
        self.assertIn("| Not verified |", page)
        self.assertIn("| N/A |", page)
        license_note = self.data["categories"][-1]["features"][7]["assessments"]["zero"]["note"]
        self.assertEqual(page.count(comparison.escape(license_note)), 1)

    def test_unknown_feature_kind_is_rejected(self):
        data = deepcopy(self.data)
        data["categories"][0]["features"][0]["kind"] = "score"
        with self.assertRaisesRegex(ValueError, "feature kind"):
            comparison.validate(data)

    def test_metadata_requires_recorded_values_for_verified_claims(self):
        data = deepcopy(self.data)
        data["categories"][-1]["features"][0]["assessments"]["zero"].pop("value")
        with self.assertRaisesRegex(ValueError, "Missing metadata value"):
            comparison.validate(data)

    def test_unassigned_categories_are_rejected(self):
        data = deepcopy(self.data)
        data["categories"][0]["id"] = "unassigned"
        with self.assertRaisesRegex(ValueError, "category/page assignment"):
            comparison.validate(data)

    def test_incomplete_coverage_is_rejected(self):
        for mutate in (
            lambda d: d["solutions"].pop(),
            lambda d: d["categories"].pop(),
            lambda d: d["categories"][0]["features"].pop(),
            lambda d: d["categories"][0]["features"][0]["assessments"].pop("zero"),
        ):
            with self.subTest(mutation=mutate):
                data = deepcopy(self.data)
                mutate(data)
                with self.assertRaises(ValueError):
                    comparison.validate(data)

    def test_duplicate_feature_is_rejected(self):
        data = deepcopy(self.data)
        data["categories"][0]["features"][1]["id"] = data["categories"][0]["features"][0]["id"]
        with self.assertRaisesRegex(ValueError, "duplicate feature"):
            comparison.validate(data)

    def test_claims_require_evidence_for_the_evaluated_solution(self):
        for status in ("native", "partial", "unsupported"):
            for refs in ([], ["django-appconf-code"], ["missing-source"]):
                with self.subTest(status=status, refs=refs):
                    data = deepcopy(self.data)
                    cell = data["categories"][0]["features"][0]["assessments"]["zero"]
                    cell.update(status=status, sources=refs)
                    with self.assertRaises(ValueError):
                        comparison.validate(data)

    def test_unknown_status_missing_notes_definitions_and_tests_are_rejected(self):
        for field, value in (
            ("status", "probably"),
            ("note", " "),
            ("verification", ["not-a-test"]),
        ):
            with self.subTest(field=field):
                data = deepcopy(self.data)
                data["categories"][0]["features"][0]["assessments"]["zero"][field] = value
                with self.assertRaises(ValueError):
                    comparison.validate(data)
        data = deepcopy(self.data)
        data["categories"][0]["features"][0]["definition"] = ""
        with self.assertRaisesRegex(ValueError, "definition"):
            comparison.validate(data)

    def test_unverified_and_na_need_explanations_without_forced_negative_evidence(self):
        data = deepcopy(self.data)
        cell = data["categories"][0]["features"][0]["assessments"]["zero"]
        for status in ("not_verified", "na"):
            cell.update(status=status, note="Not established in this review.", sources=[])
            comparison.validate(data)
            self.assertIn(
                comparison.LABELS[status], comparison.render(data)["configuration"]["details"]
            )

    def test_markdown_and_html_text_is_escaped(self):
        text = comparison.escape("<img src=x> | [link](url) *bold* _name_ `code`\nnext")
        self.assertNotIn("<img", text)
        self.assertNotIn("|", text)
        self.assertNotIn("[link]", text)
        self.assertNotIn("*", text)
        self.assertNotIn("`", text)
        self.assertNotIn("\n", text)
        self.assertIn("&#124;", text)

    def test_marked_updates_preserve_handwritten_examples(self):
        source = "before\n```python\nassert 1 == 1\n```\n"
        sections = {
            name: "new" for name in ("overview", "details", "recommendations", "references")
        }
        for name in sections:
            source += "<!-- comparison:%s:start -->old<!-- comparison:%s:end -->\n" % (name, name)
        updated = comparison.update_page(source, sections)
        self.assertTrue(updated.startswith("before\n```python\nassert 1 == 1\n```\n"))
        self.assertNotIn("-->old<!--", updated)
        with self.assertRaisesRegex(ValueError, "markers"):
            comparison.update_page("no markers", comparison.render(self.data)["index"])

    def test_check_detects_stale_output_without_writing(self):
        temporary = comparison.ROOT / "temp"
        temporary.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=temporary) as directory:
            paths = {slug: Path(directory) / path.name for slug, path in comparison.PAGES.items()}
            for stale_slug in paths:
                with self.subTest(page=stale_slug):
                    for slug, path in paths.items():
                        source = comparison.PAGES[slug].read_text()
                        if slug == stale_slug:
                            marker = next(iter(comparison.render(self.data)[slug]))
                            source = source.replace(
                                "<!-- comparison:%s:start -->" % marker,
                                "<!-- comparison:%s:start -->STALE" % marker,
                                1,
                            )
                        path.write_text(source)
                    before = {slug: path.read_bytes() for slug, path in paths.items()}
                    with patch.object(comparison, "PAGES", paths), contextlib.redirect_stderr(
                        io.StringIO()
                    ):
                        self.assertEqual(docs_cli.main(["comparison", "render", "--check"]), 1)
                    self.assertEqual(
                        {slug: path.read_bytes() for slug, path in paths.items()}, before
                    )


if __name__ == "__main__":
    unittest.main()
