"""Run comparison examples in separate uv environments; downloads optional packages.

Run from the repository root with `./scripts/docs.py examples`.
Dependency pins record the versions reviewed in docs/comparisons/project-details.md.
"""

import argparse
import os
from pathlib import Path
import re
import subprocess
import tempfile
from textwrap import dedent


ROOT = Path(__file__).resolve().parents[2]
OVERVIEW = "docs/comparisons/index.md"
MIGRATION = "docs/comparisons/migration.md"
V2 = "docs/usage/migration-v2.md"
CASES = [
    ("overview", OVERVIEW, [0, 1, 2], [str(ROOT)]),
    ("migrated", MIGRATION, ["Read migrated settings", "Test migrated settings"], [str(ROOT)]),
    ("native", MIGRATION, ["Before: native Django"], []),
    ("appconf", MIGRATION, ["Before: django-appconf"], ["django-appconf==1.2.0"]),
    ("appsettings", MIGRATION, ["Before: django-app-settings"], ["django-app-settings==0.7.2"]),
    ("typed", MIGRATION, ["Before: typed-app-settings"], ["typed-app-settings==0.4"]),
    ("yaa", MIGRATION, ["Before: django-yaa-settings"], ["django-yaa-settings==1.1.0"]),
    (
        "pluggable",
        MIGRATION,
        ["Before: django-pluggableappsettings"],
        ["django-pluggableappsettings==2.1.0"],
    ),
    (
        "djappsettings",
        MIGRATION,
        ["Before: djappsettings defaults", "Before: djappsettings reads"],
        ["djappsettings==0.4.0"],
    ),
    (
        "drf",
        MIGRATION,
        ["Before: djangorestframework APISettings"],
        ["djangorestframework==3.18.3"],
    ),
    ("pydantic", MIGRATION, ["Before: Pydantic adapter"], ["pydantic==2.14.4"]),
    ("v1", V2, [0], ["django-zero-settings==1.1.0"]),
    ("v2", V2, [1], [str(ROOT)]),
]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, help="Use this local ZeroSettings wheel")
    args = parser.parse_args(argv)
    for name, source, indexes, packages in CASES:
        matches = re.findall(
            r"^[ \t]*```python([^\n]*)\n(.*?)^[ \t]*```", (ROOT / source).read_text(), re.S | re.M
        )
        blocks = [dedent(block) for _, block in matches]
        named = {
            title.group(1): dedent(block)
            for options, block in matches
            if (title := re.search(r'title="([^"]+)"', options))
        }

        def select(index):
            return blocks[index] if isinstance(index, int) else named[index]

        code = "\n".join(select(index) for index in indexes)
        if name == "yaa":
            code += "\nimport sys\nassert sys.modules[__name__].PAGE_SIZE == 10\n"
        temporary = ROOT / "temp"
        temporary.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=temporary) as directory:
            path = Path(directory) / "example.py"
            configure = "django_settings.configure()\n"
            if name == "migrated":
                app = Path(directory) / "polls"
                app.mkdir()
                (app / "__init__.py").write_text("")
                (app / "app_settings.py").write_text(select("ZeroSettings: polls/app_settings.py"))
                configure = (
                    select("Project settings")
                    + "\ndjango_settings.configure(POLLS__PAGE_SIZE=POLLS__PAGE_SIZE)\n"
                )
            if name == "overview":
                app = Path(directory) / "notifications"
                app.mkdir()
                (app / "__init__.py").write_text("")
                (app / "app_settings.py").write_text(blocks[0])
                configure = blocks[1] + "\ndjango_settings.configure(NOTIFICATIONS=NOTIFICATIONS)\n"
                code = (
                    blocks[2]
                    + """
import warnings
from django.core.exceptions import ImproperlyConfigured
from django.test import override_settings

try:
    Notifications(QUEUE_LIMIT=10)
except ValueError as error:
    assert "QUEUE_LIMIT" in str(error)
else:
    raise AssertionError("Expected the cross-setting check to reject a small queue")

with override_settings(NOTIFICATIONS={"BATCH_SIZE": 200}):
    assert config.BATCH_SIZE == 100
    assert Notifications().BATCH_SIZE == 200

with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    Notifications(OLD_BATCH_SIZE=10)
assert len(caught) == 1 and caught[0].category is FutureWarning
assert "3.0.0" in str(caught[0].message)

class NextRelease(Notifications):
    __version__ = "3.0.0"

try:
    NextRelease(OLD_BATCH_SIZE=10)
except ImproperlyConfigured as error:
    assert "removed in 3.0.0" in str(error)
else:
    raise AssertionError("Expected scheduled setting removal")
"""
                )
            if name == "djappsettings":
                app = Path(directory) / "polls"
                app.mkdir()
                (app / "__init__.py").write_text("")
                (app / "settings.py").write_text(select(indexes[0]))
                configure = "django_settings.configure(INSTALLED_APPS=['polls'])\n"
            path.write_text(
                "from django.conf import settings as django_settings\n" + configure + code
            )
            command = [
                "uv",
                "run",
                "--isolated",
                "--no-project",
                "--python",
                "3.12",
                "--with",
                "Django==6.1.3",
            ]
            for package in packages:
                if package == str(ROOT) and args.package:
                    package = str(args.package)
                command += ["--with", package]
            # Keep external settings modules from changing the example namespace.
            environment = dict(os.environ)
            environment.pop("DJANGO_SETTINGS_MODULE", None)
            for key in ("PYTHONPATH", "VIRTUAL_ENV", "UV_PROJECT_ENVIRONMENT"):
                environment.pop(key, None)
            subprocess.run(command + ["python", str(path)], env=environment, check=True)
        print(name + ": PASS", flush=True)


if __name__ == "__main__":
    main()
