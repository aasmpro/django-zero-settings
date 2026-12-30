"""Generate a reviewable comparison JSON from the existing dataset and PyPI metadata.

Defaults to django-zero-settings at its recorded version. Use --version for a new
release, --solution to select alternatives, or --all for every recorded solution.
Output defaults to temp/comparison.generated.json; inspect it before publishing.
Requires Python 3.8+ and the standard library only. Does not execute package code.
"""

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
from urllib.error import URLError
from urllib.parse import quote
from urllib.request import urlopen

from _tools.comparison_render import DATA, ROOT, SOLUTION_IDS, validate


def fetch_metadata(distribution, version=None):
    path = quote(distribution, safe="")
    if version is not None:
        path += "/" + quote(version, safe="")
    with urlopen("https://pypi.org/pypi/" + path + "/json", timeout=30) as response:
        return json.load(response)


def metadata_cell(value, source, note):
    if not value:
        note = "Not reported by PyPI. " + note
    cell = {"status": "native" if value else "not_verified", "note": note, "sources": [source]}
    if value:
        cell["value"] = value
    return cell


def refresh(data, selected, version=None, observed_on=None, fetch=None):
    """Return a validated copy; never carry verified claims to a different release."""
    validate(data)
    fetch = fetch or fetch_metadata
    result = deepcopy(data)
    observed_on = observed_on or datetime.now(timezone.utc).date().isoformat()
    for solution in result["solutions"]:
        if solution["id"] not in selected:
            continue
        package = solution["package"]
        old_version = solution["version"]
        evaluated_version = version or old_version
        release = fetch(solution["distribution"], evaluated_version)
        latest = fetch(solution["distribution"])
        info = release["info"]
        if info["version"] != evaluated_version:
            raise ValueError("PyPI returned an unexpected version for " + package)
        changed = evaluated_version != old_version
        metadata_source = package + "-metadata"
        latest_source = package + "-latest"
        if changed:
            # Retain historical sources and observations, but detach their claims.
            # New source IDs prevent an old observation from citing a new artifact.
            suffix = "-" + re.sub(r"[^a-z0-9-]", "-", evaluated_version.lower())
            metadata_source += suffix
            solution["version"] = evaluated_version
            solution["sources"] = [metadata_source]
            for key in solution["overview"]:
                solution["overview"][key] = "Not reviewed for " + evaluated_version + "."
            for key in ("strengths", "limitations", "use_case"):
                solution[key] = "Not reviewed for " + evaluated_version + "."
            for category in result["categories"]:
                for feature in category["features"]:
                    cell = feature["assessments"][solution["id"]]
                    feature["assessments"][solution["id"]] = {
                        "status": "not_verified",
                        "note": "Requires review for %s. Previous %s assessment (%s): %s"
                        % (evaluated_version, old_version, cell["status"], cell["note"]),
                        "sources": cell["sources"],
                    }
        metadata_aliases = result["sources"].get(metadata_source, {}).get("aliases")
        result["sources"][metadata_source] = {
            "solution": solution["id"],
            "title": package + " release metadata",
            "url": "https://pypi.org/pypi/%s/%s/json"
            % (quote(solution["distribution"], safe=""), quote(evaluated_version, safe="")),
            "revision": evaluated_version,
            "locator": "PyPI info metadata observed %s; source code was not inspected."
            % observed_on,
        }
        if metadata_aliases:
            result["sources"][metadata_source]["aliases"] = metadata_aliases
        # Latest observations are dated separately from the human review date.
        latest_info = latest["info"]
        latest_version = latest_info["version"]
        latest_aliases = result["sources"].get(latest_source, {}).get("aliases")
        result["sources"][latest_source] = {
            "solution": solution["id"],
            "title": package + " latest PyPI metadata observation",
            "url": "https://pypi.org/pypi/%s/json" % quote(solution["distribution"], safe=""),
            "revision": "observed %s; reported %s" % (observed_on, latest_version),
            "locator": "Live endpoint can change after observation; values are a dated snapshot.",
        }
        if latest_aliases:
            result["sources"][latest_source]["aliases"] = latest_aliases
        dates = [
            artifact["upload_time_iso_8601"][:10]
            for artifact in latest.get("urls", [])
            if artifact.get("upload_time_iso_8601")
        ]
        license_value = info.get("license_expression") or info.get("license")
        values = {
            "q01": (
                info.get("requires_python"),
                metadata_source,
                "PyPI declared Python constraint; not an observed support matrix.",
            ),
            "q07": (
                "; ".join(info.get("requires_dist") or []) or "None declared",
                metadata_source,
                "PyPI declared requirements, including extras and markers.",
            ),
            "q08": (
                license_value,
                metadata_source,
                "PyPI license metadata; consult the release license text for full terms.",
            ),
            "q09": (
                latest_version,
                latest_source,
                "Latest version reported by PyPI on %s; separate from the evaluated version."
                % observed_on,
            ),
            "q10": (
                min(dates) if dates else None,
                latest_source,
                "Earliest artifact upload date for the reported release, UTC.",
            ),
        }
        for category in result["categories"]:
            for feature in category["features"]:
                if feature["id"] in values:
                    value, source, note = values[feature["id"]]
                    feature["assessments"][solution["id"]] = metadata_cell(value, source, note)
    count = sum(len(category["features"]) for category in result["categories"])
    result["scope"] = re.sub(r"^\d+ features", "%s features" % count, result["scope"])
    return validate(result)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--solution", action="append", choices=SOLUTION_IDS)
    selection.add_argument("--all", action="store_true", help="Refresh all recorded solutions")
    parser.add_argument("--version", help="Evaluate this release (one solution only)")
    parser.add_argument("--input", type=Path, default=DATA, help="Existing curated dataset")
    parser.add_argument("--output", type=Path, default=ROOT / "temp/comparison.generated.json")
    args = parser.parse_args(argv)
    selected = SOLUTION_IDS if args.all else (args.solution or ["zero"])
    if args.version and len(set(selected)) != 1:
        parser.error("--version requires exactly one solution")
    try:
        data = json.loads(args.input.read_text())
        generated = refresh(data, selected, version=args.version)
        # Fetch and validate everything before touching the destination.
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(generated, indent=2, ensure_ascii=False) + "\n")
    except (OSError, URLError, ValueError, KeyError, TypeError) as error:
        print("Comparison generation error: " + str(error), file=sys.stderr)
        return 1
    print("Generated " + str(args.output))
    print("Review changed assessments and evidence, then render the comparison pages.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
