"""Prepare comparison metadata and record checks for an unpublished local wheel.

Feature descriptions and assessments remain curated input. This module refreshes
artifact facts and executed observations, never the human review date or PyPI
publication observations. Earlier evidence records remain available unchanged.
"""

from datetime import datetime, timezone
from email.parser import BytesParser
import hashlib
import json
import re
import tomllib
from zipfile import ZipFile

from _tools.comparison_render import validate


def write(path, data):
    path.write_text(json.dumps(validate(data), indent=2, ensure_ascii=False) + "\n")


def prepare(root, wheel):
    path = root / "docs/comparisons/comparison.json"
    data = validate(json.loads(path.read_text()))
    with ZipFile(wheel) as archive:
        names = [name for name in archive.namelist() if name.endswith(".dist-info/METADATA")]
        if len(names) != 1:
            raise ValueError("Expected one wheel METADATA file")
        metadata = BytesParser().parsebytes(archive.read(names[0]))
    if metadata["Name"] != "django-zero-settings":
        raise ValueError("Expected a django-zero-settings wheel")
    version = metadata["Version"]
    requested = tomllib.loads((root / "pyproject.toml").read_text())["project"]["version"]
    if version != requested:
        raise ValueError("Built wheel version differs from the release candidate")
    digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
    suffix = "-candidate-" + re.sub(r"[^a-z0-9-]", "-", version.lower()) + "-" + digest[:12]
    repository = "https://github.com/aasmpro/django-zero-settings"
    targets = {
        "code": "tree/v" + version + "/zero_settings",
        "metadata": "blob/v" + version + "/pyproject.toml",
        "readme": "blob/v" + version + "/README.md",
        "current-docs": "tree/v" + version + "/docs",
        "repo": "tree/v" + version,
        "repo2": "blob/v" + version + "/.github/workflows/publish.yml",
        "repo3": "blob/v" + version + "/.github/workflows/tests.yml",
    }
    replacements = {}
    # Also recognize references made by a previous preparation of this version.
    for key, source in list(data["sources"].items()):
        if source["solution"] != "zero":
            continue
        base = key.split("-candidate-", 1)[0]
        kind = base.removeprefix("django-zero-settings-")
        if kind not in targets:
            continue
        identifier = base + suffix
        replacements[key] = identifier
        data["sources"][identifier] = {
            "solution": "zero",
            "title": "django-zero-settings local candidate " + kind,
            "url": repository + "/" + targets[kind],
            "revision": "Local candidate " + version + "; wheel SHA256 " + digest,
            "locator": (
                "Prepared from local working bytes, before publication. "
                "URL identifies the intended release tag. Feature assessments are curated; "
                "automated observations cover only their documented checks."
            ),
        }
    solution = next(s for s in data["solutions"] if s["id"] == "zero")
    previous = solution["version"]
    solution["version"] = version
    solution["sources"] = [replacements.get(key, key) for key in solution["sources"]]
    cells = {}
    for category in data["categories"]:
        for feature in category["features"]:
            cell = feature["assessments"]["zero"]
            cells[feature["id"]] = cell
            # Maintenance timestamps remain historical repository observations.
            if feature["id"] != "q19":
                cell["sources"] = [replacements.get(key, key) for key in cell["sources"]]
    source = "django-zero-settings-metadata" + suffix
    if source not in data["sources"]:
        raise ValueError("Missing ZeroSettings metadata source")
    requirements = metadata.get_all("Requires-Dist", [])
    django = [item for item in requirements if re.match(r"(?i)^django\b", item)]
    values = {
        "q01": metadata.get("Requires-Python"),
        "q03": "; ".join(django),
        "q07": "; ".join(requirements) or "None declared",
        "q08": metadata.get("License-Expression") or metadata.get("License"),
    }
    labels = {
        "q01": "Python requirement",
        "q03": "Django requirement",
        "q07": "Runtime dependencies",
        "q08": "License",
    }
    for key, value in values.items():
        cells[key] = {
            "status": "native" if value else "not_verified",
            "note": labels[key]
            + " read from the local candidate wheel's METADATA before publication.",
            "sources": [source],
            **({"value": value} if value else {}),
        }
    for category in data["categories"]:
        for feature in category["features"]:
            feature["assessments"]["zero"] = cells[feature["id"]]
    data["local_candidate"] = {
        "version": version,
        "wheel_sha256": digest,
        "assessment_basis": data.get("local_candidate", {}).get("assessment_basis", previous),
        "note": (
            "Evaluated against the local release candidate. Metadata and executed checks "
            "are refreshed automatically; feature descriptions and assessments remain "
            "maintained review input. The human review date and dated PyPI observations "
            "are preserved."
        ),
    }
    write(path, data)


def record(root, probe_report, matrix_report):
    path = root / "docs/comparisons/comparison.json"
    data = json.loads(path.read_text())
    probes = json.loads(probe_report.read_text())
    pairs = json.loads(matrix_report.read_text())
    expected = {s["id"] for s in data["solutions"]}
    if len(probes) != len(expected) or {p["solution"] for p in probes} != expected:
        raise ValueError("Missing or duplicate comparison probe observations")
    recorded_pairs = data["verification"]["django-zero-settings-matrix"]["pairs"]
    actual_pairs = [(p["python"], "Django==" + p["django"]) for p in pairs]
    if actual_pairs != [tuple(pair) for pair in recorded_pairs]:
        raise ValueError("Comparison matrix observations differ from the requested pairs")
    if any(p["result"] != "passed" for p in probes + pairs):
        raise ValueError("Unsuccessful comparison observation")
    if any(p["version"] != data["local_candidate"]["version"] for p in pairs):
        raise ValueError("Matrix wheel version differs from the release candidate")
    today = datetime.now(timezone.utc).date().isoformat()
    observed = hashlib.sha256(
        json.dumps({"probes": probes, "pairs": pairs}, sort_keys=True).encode()
    ).hexdigest()[:12]
    suffix = (
        "-candidate-" + data["local_candidate"]["wheel_sha256"][:12] + "-" + today + "-" + observed
    )
    replacements = {}
    for solution in data["solutions"]:
        probe = next(p for p in probes if p["solution"] == solution["id"])
        if probe["version"] != solution["version"]:
            raise ValueError("Probe version differs from the evaluated version")
        base = solution["package"] + "-probe"
        identifier = base + suffix
        for key in data["verification"]:
            if key == base or key.startswith(base + "-candidate-"):
                replacements[key] = identifier
        data["verification"][identifier] = {
            "result": "passed",
            "checked_on": today,
            "environment": "Python %s; Django %s; %s %s"
            % (probe["python"], probe["django"], solution["package"], probe["version"]),
            "command": "./scripts/release.py " + data["local_candidate"]["version"],
            "notes": "Focused comparison assertions and installed-file observations only.",
        }
    base = "django-zero-settings-matrix"
    identifier = base + suffix
    for key in data["verification"]:
        if key == base or key.startswith(base + "-candidate-"):
            replacements[key] = identifier
    data["verification"][identifier] = {
        "result": "passed",
        "checked_on": today,
        "environment": "Local %s wheel; %s recorded Python/Django pairs."
        % (data["local_candidate"]["version"], len(pairs)),
        "command": "./scripts/release.py " + data["local_candidate"]["version"],
        "notes": "Each recorded pair passed the installed-wheel regression suite.",
        "pairs": recorded_pairs,
    }
    cells = {
        feature["id"]: feature["assessments"]["zero"]
        for category in data["categories"]
        for feature in category["features"]
    }

    def numeric(value):
        return tuple(map(int, value.split(".")))

    for key, field in (("q02", "python"), ("q04", "django")):
        cells[key]["value"] = max((p[field] for p in pairs), key=numeric) + " (regressions)"
        cells[key]["note"] = (
            "Highest %s version actually observed in the recorded local wheel regression pairs."
            % ("Python" if field == "python" else "Django")
        )
    cells["q06"]["value"] = "%s representative pairs" % len(pairs)
    cells["q06"]["note"] = "Recorded pairs passed the local wheel regression suite."
    zero = next(p for p in probes if p["solution"] == "zero")
    cells["t19"]["status"] = "native" if zero["py_typed"] else "unsupported"
    cells["t19"]["note"] = "Installed local wheel py.typed markers: " + (
        ", ".join(zero["py_typed"]) or "none"
    )
    for category in data["categories"]:
        for feature in category["features"]:
            for solution, cell in feature["assessments"].items():
                if "verification" in cell:
                    cell["verification"] = [
                        replacements.get(key, key) for key in cell["verification"]
                    ]
                    if solution != "zero" and feature["id"] in ("q02", "q04"):
                        probe = next(p for p in probes if p["solution"] == solution)
                        field = "python" if feature["id"] == "q02" else "django"
                        cell["value"] = probe[field] + " (probe)"
    write(path, data)
