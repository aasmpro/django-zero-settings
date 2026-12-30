"""Validate comparison evidence and render its marked Markdown sections."""

import argparse
from datetime import date
import html
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "docs/comparisons/comparison.json"
COMPARISON_DIR = ROOT / "docs/comparisons"
PAGE_CATEGORIES = {
    "configuration": ("c", "t", "v", "i"),
    "lifecycle": ("l", "d"),
    "development": ("s", "e"),
    "project-details": ("q",),
}
PAGES = {
    slug: COMPARISON_DIR / ("index.md" if slug == "index" else slug + ".md")
    for slug in ("index", *PAGE_CATEGORIES)
}
CATEGORY_COUNTS = (22, 19, 18, 11, 19, 13, 9, 14, 19)
HIGHLIGHT_FEATURES = ("c08", "t04", "i01", "c10", "l17", "l12", "l13", "d08", "d10", "s02")
SOLUTION_IDS = (
    "zero",
    "appconf",
    "appsettings",
    "typed",
    "yaa",
    "pluggable",
    "djappsettings",
    "drf",
    "pydantic",
    "django",
)
LABELS = {
    "native": "✅ Native",
    "partial": "⚠️ Partial/manual",
    "unsupported": "❌ Unsupported",
    "not_verified": "❔ Not verified",
    "na": "N/A",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate_aliases(records):
    aliases = set()
    for record in records.values():
        for alias in record.get("aliases", []):
            require(
                re.fullmatch(r"[a-z][a-z0-9-]*", alias)
                and alias not in records
                and alias not in aliases,
                "Invalid or duplicate legacy reference: " + alias,
            )
            aliases.add(alias)


def validate(data):
    require(data.get("schema_version") == 1, "Unsupported comparison schema version")
    date.fromisoformat(data["reviewed_on"])
    solutions = data["solutions"]
    require(tuple(s["id"] for s in solutions) == SOLUTION_IDS, "Expected ten ordered solutions")
    packages = {s["id"]: s["package"] for s in solutions}
    require(len(set(packages.values())) == len(solutions), "Duplicate package names")
    sources = data["sources"]
    require(bool(sources), "Evidence sources are required")
    validate_aliases(sources)
    for key, source in sources.items():
        require(re.fullmatch(r"[a-z][a-z0-9-]*", key), "Invalid source identifier: " + key)
        require(source["solution"] in SOLUTION_IDS, "Unknown source solution: " + key)
        require(
            key.startswith(packages[source["solution"]] + "-"),
            "Evidence identifier must use its package name: " + key,
        )
        require(bool(source["title"].strip()), "Missing source title: " + key)
        url = urlsplit(source["url"])
        require(url.scheme == "https" and bool(url.netloc), "Expected HTTPS source URL: " + key)
        require(bool(source["revision"].strip()), "Missing source release/revision: " + key)
    for solution in solutions:
        require(
            re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", solution["package"]),
            "Expected normalized package name: " + solution["id"],
        )
        require(
            solution["short_name"] == solution["package"],
            "Comparison label must use its package name: " + solution["id"],
        )
        for field in ("name", "short_name", "version", "strengths", "limitations", "use_case"):
            require(bool(solution[field].strip()), "Missing solution " + field)
        require(
            set(solution["overview"]) == {"configuration", "validation", "resolution"},
            "Expected overview fields",
        )
        require(
            bool(solution["sources"]) and set(solution["sources"]) <= sources.keys(),
            "Unknown or missing solution evidence",
        )
    categories = data["categories"]
    require(len(categories) == len(CATEGORY_COUNTS), "Incomplete feature categories")
    assigned = [key for group in PAGE_CATEGORIES.values() for key in group]
    require([c["id"] for c in categories] == assigned, "Incomplete category/page assignment")
    ids = set()
    for category, count in zip(categories, CATEGORY_COUNTS):
        require(len(category["features"]) == count, "Incomplete category: " + category["title"])
        for feature in category["features"]:
            key = feature["id"]
            require(
                feature.get("kind", "capability") in ("capability", "metadata"),
                "Invalid feature kind: " + key,
            )
            require(
                re.fullmatch(r"[a-z][a-z0-9-]*", key) and key not in ids,
                "Invalid or duplicate feature: " + key,
            )
            ids.add(key)
            require(
                bool(feature["name"].strip()) and bool(feature["definition"].strip()),
                "Missing feature definition: " + key,
            )
            require(
                set(feature["assessments"]) == set(SOLUTION_IDS),
                "Incomplete solution coverage: " + key,
            )
            for solution, assessment in feature["assessments"].items():
                where = key + "/" + solution
                require(assessment["status"] in LABELS, "Invalid status: " + where)
                require(bool(assessment["note"].strip()), "Missing explanation: " + where)
                if feature.get("kind") == "metadata" and assessment["status"] not in (
                    "not_verified",
                    "na",
                ):
                    require(
                        bool(assessment.get("value", "").strip()),
                        "Missing metadata value: " + where,
                    )
                refs = assessment["sources"]
                require(set(refs) <= sources.keys(), "Unknown evidence: " + where)
                if assessment["status"] in ("native", "partial", "unsupported"):
                    require(bool(refs), "Evidence required for claim: " + where)
                    require(
                        any(sources[r]["solution"] == solution for r in refs),
                        "Claim needs evidence for the evaluated solution: " + where,
                    )
                tests = assessment.get("verification", [])
                for test in tests:
                    require(test in data["verification"], "Unknown verification: " + where)
    validate_aliases(data["verification"])
    for key, test in data["verification"].items():
        require(test["result"] in ("passed", "blocked"), "Invalid verification outcome: " + key)
        require(
            bool(test["command"]) and bool(test["environment"]) and bool(test["notes"]),
            "Incomplete verification: " + key,
        )
        date.fromisoformat(test["checked_on"])
    return data


def escape(value):
    """Keep text from becoming Markdown syntax or a table separator."""
    return (
        html.escape(str(value), quote=False)
        .replace("\\", "&#92;")
        .replace("|", "&#124;")
        .replace("\r", " ")
        .replace("\n", " ")
        .replace("[", "&#91;")
        .replace("]", "&#93;")
        .replace("*", "&#42;")
        .replace("_", "&#95;")
        .replace("`", "&#96;")
    )


def references(keys, *, local=False):
    prefix = "" if local else "project-details.md"
    return " ".join("[%s](%s#evidence-%s)" % (key, prefix, key) for key in keys)


def assessment_label(feature, assessment):
    if feature.get("kind") == "metadata":
        return assessment.get("value", "N/A" if assessment["status"] == "na" else "Not verified")
    return assessment.get("value", LABELS[assessment["status"]])


def render(data):
    solutions = data["solutions"]
    feature_pages = {
        feature["id"]: (feature, page)
        for page, categories in PAGE_CATEGORIES.items()
        for category in data["categories"]
        if category["id"] in categories
        for feature in category["features"]
    }
    headings = [
        "**%s**" % escape(s["short_name"]) if s["id"] == "zero" else escape(s["short_name"])
        for s in solutions
    ]
    highlights = [
        "| Capability | " + " | ".join(headings) + " |",
        "| --- | " + " | ".join("---" for _ in solutions) + " |",
    ]
    for key in HIGHLIGHT_FEATURES:
        feature, page = feature_pages[key]
        cells = ["[%s](%s.md#feature-%s)" % (escape(feature["name"]), page, key)]
        for solution in solutions:
            label = escape(assessment_label(feature, feature["assessments"][solution["id"]]))
            cell = "[%s](%s.md#assessment-%s-%s)" % (label, page, key, solution["id"])
            cells.append("**%s**" % cell if solution["id"] == "zero" else cell)
        highlights.append("| " + " | ".join(cells) + " |")
    overview = [
        "| Approach | Configuration | Validation | Resolution | When it fits |",
        "| --- | --- | --- | --- | --- |",
    ]
    for solution in solutions:
        source = data["sources"][solution["sources"][0]]["url"]
        if solution["id"] == "zero":
            source = "../usage/quickstart.md"
        cells = ["[%s](%s)" % (escape(solution["name"]), source)]
        if solution["id"] == "zero":
            cells[0] = "**%s**" % cells[0]
        cells += [
            escape(solution["overview"][key])
            for key in ("configuration", "validation", "resolution")
        ]
        cells += [escape(solution["use_case"])]
        overview.append("| " + " | ".join(cells) + " |")
    category_details = {}
    for category in data["categories"]:
        category_solutions = [s for s in solutions if category["id"] != "q" or s["id"] != "django"]
        local = category["id"] in PAGE_CATEGORIES["project-details"]
        reference_page = "" if local else "project-details.md"
        anchor = re.sub(r"[^a-z0-9]+", "-", category["title"].lower()).strip("-")
        details = [
            '<span id="%s"></span>' % anchor,
            "",
            '??? note "%s"' % escape(category["title"]),
            "",
            "    | Feature | "
            + " | ".join(
                "**%s**" % escape(s["short_name"]) if s["id"] == "zero" else escape(s["short_name"])
                for s in category_solutions
            )
            + " |",
            "    | --- | " + " | ".join("---" for _ in category_solutions) + " |",
        ]
        for feature in category["features"]:
            if feature.get("kind") == "metadata":
                continue
            cells = ["[%s](#feature-%s)" % (escape(feature["name"]), feature["id"])]
            for solution in category_solutions:
                assessment = feature["assessments"][solution["id"]]
                label = escape(assessment_label(feature, assessment))
                cells.append("[%s](#assessment-%s-%s)" % (label, feature["id"], solution["id"]))
            details.append("    | " + " | ".join(cells) + " |")
        details.append("")
        for feature in category["features"]:
            metadata = feature.get("kind") == "metadata"
            notes = {feature["assessments"][s["id"]]["note"] for s in category_solutions}
            shared_note = notes.pop() if metadata and len(notes) == 1 else None
            details += [
                '    <span id="feature-%s"></span>' % feature["id"],
                "",
                "    **%s.** %s" % (escape(feature["name"]), escape(feature["definition"])),
                "",
            ]
            if shared_note:
                details += ["    " + escape(shared_note), ""]
            if metadata:
                details += [
                    "    | Approach | Recorded value | Notes and evidence |",
                    "    | --- | --- | --- |",
                ]
            for solution in category_solutions:
                key = solution["id"]
                a = feature["assessments"][key]
                value = ": " + escape(a["value"]) if "value" in a else ""
                evidence = references(a["sources"], local=local)
                tests = " ".join(
                    "[test %s](%s#verification-%s)" % (t, reference_page, t)
                    for t in a.get("verification", [])
                )
                if metadata:
                    cells = [
                        '<span id="assessment-%s-%s"></span>%s'
                        % (feature["id"], key, escape(solution["short_name"])),
                        escape(assessment_label(feature, a)),
                        " ".join(
                            part
                            for part in ("" if shared_note else escape(a["note"]), evidence, tests)
                            if part
                        ),
                    ]
                    details.append("    | " + " | ".join(cells) + " |")
                    continue
                details.append(
                    '    - <span id="assessment-%s-%s"></span>**%s — %s%s.** %s %s %s'
                    % (
                        feature["id"],
                        key,
                        escape(solution["short_name"]),
                        LABELS[a["status"]],
                        value,
                        escape(a["note"]),
                        evidence,
                        tests,
                    )
                )
            details.append("")
        category_details[category["id"]] = "\n".join(details).rstrip()
    recommendations = [
        "## Strengths and limitations",
        "",
        "| Approach | Strengths | Limitations |",
        "| --- | --- | --- |",
    ]
    for solution in solutions:
        cells = [escape(solution[key]) for key in ("name", "strengths", "limitations")]
        if solution["id"] == "zero":
            cells[0] = "**%s**" % cells[0]
        recommendations.append("| " + " | ".join(cells) + " |")
    technical = [
        "Reviewed on **%s**. Versions and test observations are a dated snapshot."
        % data["reviewed_on"],
        "",
        "[Download the comparison data](comparison.json). Source distributions are "
        "linked with the inspected member paths; repository revisions and test "
        "observations are distinguished from release requirements.",
        "",
        "Declared compatibility, configured CI targets and observed passing tests "
        "are separate evidence. A focused probe does not establish a full support matrix.",
        "",
        "| Approach | Evaluated version | Evidence |",
        "| --- | --- | --- |",
    ]
    if data.get("local_candidate"):
        technical[0:0] = [escape(data["local_candidate"]["note"]), ""]
    for solution in solutions:
        technical += [
            "| %s | %s | %s |"
            % (
                escape(solution["name"]),
                escape(solution["version"]),
                references(solution["sources"], local=True),
            )
        ]
    technical += [
        "",
        '<span id="source-references"></span>',
        "",
        '??? note "Source references"',
        "",
    ]
    source_references = []
    for key, source in data["sources"].items():
        for alias in source.get("aliases", []):
            source_references += ['<span id="evidence-%s"></span>' % alias, ""]
        source_references += [
            '<span id="evidence-%s"></span>' % key,
            "",
            "- **%s:** [%s](%s), evaluated %s. %s"
            % (
                key,
                escape(source["title"]),
                source["url"],
                escape(source["revision"]),
                escape(source.get("locator", "")),
            ),
        ]
    technical += ["    " + line if line else "" for line in source_references]
    technical += [
        "",
        '<span id="verification-observations"></span>',
        "",
        '??? note "Verification observations"',
        "",
    ]
    verification_observations = []
    for key, test in data["verification"].items():
        for alias in test.get("aliases", []):
            verification_observations += ['<span id="verification-%s"></span>' % alias, ""]
        verification_observations += [
            '<span id="verification-%s"></span>' % key,
            "",
            "- **%s — %s (%s):** %s. %s Command: `%s`."
            % (
                key,
                test["result"],
                test["checked_on"],
                escape(test["environment"]),
                escape(test["notes"]),
                test["command"],
            ),
        ]
    technical += ["    " + line if line else "" for line in verification_observations]
    pages = {
        "index": {
            "highlights": "\n".join(highlights),
            "overview": '??? note "Compare all ten approaches"\n\n'
            + "\n".join("    " + line for line in overview),
            "recommendations": "\n".join(recommendations).rstrip(),
        }
    }
    for page, categories in PAGE_CATEGORIES.items():
        pages[page] = {"details": "\n\n".join(category_details[key] for key in categories)}
    pages["project-details"]["references"] = "\n".join(technical).rstrip()
    return pages


def update_page(source, sections):
    for name in sections:
        start = "<!-- comparison:%s:start -->" % name
        end = "<!-- comparison:%s:end -->" % name
        require(source.count(start) == source.count(end) == 1, "Missing/duplicate markers: " + name)
        pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
        source = pattern.sub(lambda match: start + "\n\n" + sections[name] + "\n\n" + end, source)
    return source


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate without writing files")
    args = parser.parse_args(argv)
    try:
        data = validate(json.loads(DATA.read_text()))
        rendered = render(data)
        updates = []
        for slug, path in PAGES.items():
            original = path.read_text()
            updated = update_page(original, rendered[slug])
            if args.check:
                require(
                    updated == original,
                    "Comparison page is stale: "
                    + path.name
                    + "; run ./scripts/docs.py comparison render",
                )
            elif updated != original:
                updates.append((path, updated))
        # Validate all page markers before writing any file.
        for path, updated in updates:
            path.write_text(updated)
        count = sum(len(category["features"]) for category in data["categories"])
        print(
            "Comparison: %s entries, %s solutions, %s assessments validated."
            % (count, len(data["solutions"]), format(count * len(data["solutions"]), ","))
        )
    except (ValueError, KeyError, TypeError) as error:
        print("Comparison error: " + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
