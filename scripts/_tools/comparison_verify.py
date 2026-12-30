"""Probe comparison claims in isolated, pinned environments (downloads packages).

Run without arguments for every solution, or --solution ID inside an environment
containing that solution. These are focused observations, not compatibility suites.
"""

import argparse
from contextlib import contextmanager
import importlib.metadata
import json
import os
from pathlib import Path
import subprocess
import sys
import tomllib
import types
import warnings


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "docs/comparisons/comparison.json"


@contextmanager
def raises(exception):
    try:
        yield
    except exception:
        pass
    else:
        raise AssertionError("Expected " + exception.__name__)


def zero():
    from django.core.exceptions import ImproperlyConfigured
    from django.test import override_settings
    from zero_settings import ZeroSettings

    class Review(ZeroSettings):
        VALUE: int = 1

        @ZeroSettings.resolve
        def BACKEND(self, value="builtins.list"):
            return value

    original = Review(lazy=True)
    with override_settings(REVIEW={"VALUE": 2}, REVIEW__VALUE=3):
        changed = Review()
        assert changed.VALUE == 3 and Review(VALUE=4).VALUE == 4
    assert original.VALUE == 1 and changed.VALUE == 3
    with raises(ImproperlyConfigured):
        Review(VALUE="bad")
    assert Review(strict=False, VALUE="bad").VALUE == "bad"
    assert Review().BACKEND is list
    with raises(ImproperlyConfigured):
        type(
            "CallableReview",
            (ZeroSettings,),
            {
                "__annotations__": {"VALUE": __import__("typing").Callable},
                "VALUE": list,
            },
        )()


def appconf():
    from appconf import AppConf
    from django.conf import settings
    from django.test import override_settings

    class Review(AppConf):
        VALUE = 1

        class Meta:
            prefix = "REVIEW"

    original = Review()
    assert settings.REVIEW_VALUE == 1
    with override_settings(REVIEW_VALUE=2):
        assert settings.REVIEW_VALUE == 2 and original.VALUE == 1
    changed = Review(VALUE=3)
    assert changed.VALUE == 3 and settings.REVIEW_VALUE == 3


def appsettings():
    import appsettings as package
    from django.core.exceptions import ImproperlyConfigured
    from django.test import override_settings

    class Review(package.AppSettings):
        value = package.IntegerSetting(default=1)

        class Meta:
            setting_prefix = "REVIEW_"

    instance = Review()
    assert instance.value == 1
    with override_settings(REVIEW_VALUE=2):
        assert instance.value == 2
        with override_settings(REVIEW_VALUE=3):
            assert instance.value == 3
        assert instance.value == 2
    assert instance.value == 1
    with override_settings(REVIEW_VALUE="bad"):
        assert instance.value == "bad"  # Validation is an explicit check, not a read.
        with raises(ImproperlyConfigured):
            Review.check()

    class ImportReview(package.AppSettings):
        target = package.ObjectSetting(name="REVIEW_TARGET")

    with override_settings(REVIEW_TARGET=list):
        with raises(AttributeError):
            ImportReview().target
    with override_settings(REVIEW_TARGET="sys"):
        with raises(ValueError):
            ImportReview().target
    with override_settings(REVIEW_TARGET="comparison_missing_module.target"):
        try:
            ImportReview().target
        except ImportError as error:
            assert "REVIEW_TARGET" not in str(error)
        else:
            raise AssertionError("Expected import failure")


def typed():
    from django.test import override_settings
    from typed_app_settings import typed_settings_prefix

    @typed_settings_prefix("REVIEW")
    class Review:
        VALUE: int = 1

    original = Review()
    assert original.VALUE == 1
    with override_settings(REVIEW_VALUE="not-an-int"):
        assert original.VALUE == 1
        assert Review().VALUE == "not-an-int"
    with raises(AttributeError):
        original.VALUE = 2
    from types import ModuleType

    @typed_settings_prefix("REVIEW_MODULE")
    class ModuleReview:
        VALUE: ModuleType = sys

    with override_settings(REVIEW_MODULE_VALUE="xml.etree.ElementTree"):
        with raises(ModuleNotFoundError):
            ModuleReview().VALUE


def yaa():
    from django.test import override_settings
    from yaa_settings import AppSettings

    module = "comparison_yaa_settings"
    counts = []

    def computed(self, value):
        counts.append(1)
        return 2 if value is None else value

    type(
        "Review",
        (AppSettings,),
        {
            "__module__": module,
            "prefix": "REVIEW",
            "VALUE": 1,
            "COMPUTED": computed,
        },
    )
    instance = sys.modules[module]
    assert instance.COMPUTED == instance.COMPUTED == 2 and len(counts) == 2
    with override_settings(REVIEW_VALUE=3):
        assert instance.VALUE == 3
    assert instance.VALUE == 1


def pluggable():
    from django.test import override_settings
    from django_pluggableappsettings import AppSettings, ClassSetting, IntSetting, Setting
    from django_pluggableappsettings.test.utils import override_appsettings

    class Review(AppSettings):
        VALUE = IntSetting(1, settings_name="REVIEW_VALUE", aliases=["OLD_VALUE"])

    with override_settings(OLD_VALUE="2"):
        assert Review.VALUE == 2
    with override_settings(REVIEW_VALUE=3):
        assert Review.VALUE == 2  # Resolved class-level values do not refresh.
        with override_appsettings(Review, VALUE=4):
            assert Review.VALUE == 4
        assert Review.VALUE == 2
    assert isinstance(Review().VALUE, Setting)  # Resolution belongs to the class.

    class ImportReview(AppSettings):
        TARGET = ClassSetting("builtins.len")

    assert ImportReview.TARGET is len  # Located results are not rechecked as classes.


def djappsettings():
    from django.conf import settings
    from django.test import override_settings

    package = types.ModuleType("comparison_app")
    module = types.ModuleType("comparison_app.settings")
    module.REVIEW_VALUE = 1
    package.settings = module
    sys.modules[package.__name__] = package
    sys.modules[module.__name__] = module
    settings.INSTALLED_APPS = [package.__name__]
    from djappsettings import settings as instance

    assert instance.REVIEW_VALUE == 1
    with override_settings(REVIEW_VALUE=2):
        assert instance.REVIEW_VALUE == 2
    assert instance.REVIEW_VALUE == 1
    module.REVIEW_VALUE = 3
    assert instance.REVIEW_VALUE == 3


def drf():
    from django.test import override_settings
    from rest_framework.settings import APISettings, api_settings

    original = APISettings({"VALUE": 1}, {"VALUE": 0}, [])
    assert original.VALUE == 1
    original._user_settings["VALUE"] = 2
    assert original.VALUE == 1
    original.reload()
    # reload discards explicit inputs and returns to REST_FRAMEWORK.
    with override_settings(REST_FRAMEWORK={"VALUE": 3, "PAGE_SIZE": 7}):
        assert original.VALUE == 3 and api_settings.PAGE_SIZE == 7
        assert APISettings(defaults={"VALUE": 0}).VALUE == 3


def pydantic():
    from django.conf import settings
    from django.test import override_settings
    from pydantic import BaseModel, ConfigDict, Field, ImportString, ValidationError, computed_field

    class Review(BaseModel):
        model_config = ConfigDict(extra="forbid", validate_default=True)
        value: int = Field(default=1, deprecated="Use replacement")

        @computed_field
        @property
        def doubled(self) -> int:
            return self.value * 2

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", DeprecationWarning)
        assert Review(value="2").value == 2
    assert any("Use replacement" in str(w.message) for w in caught)
    with raises(ValidationError):
        Review.model_validate({"value": "2"}, strict=True)
    with raises(ValidationError):
        Review(unexpected=1)
    instance = Review(value=getattr(settings, "REVIEW_VALUE", 1))
    with override_settings(REVIEW_VALUE=3):
        assert instance.model_dump()["value"] == 1
        assert Review(value=settings.REVIEW_VALUE).model_dump()["value"] == 3
    assert Review.model_json_schema()["properties"]["value"]["deprecated"] is True
    with raises(ValidationError):
        type(
            "Invalid",
            (BaseModel,),
            {
                "__annotations__": {"value": int},
                "value": "bad",
                "model_config": ConfigDict(validate_default=True),
            },
        )()

    class Imports(BaseModel):
        target: ImportString[type]

    assert Imports(target="builtins.list").target is list
    with raises(ValidationError):
        Imports(target="builtins.len")


def django():
    from django.conf import settings
    from django.test import override_settings

    copied = getattr(settings, "REVIEW_VALUE", 1)
    with override_settings(REVIEW_VALUE=2):
        assert settings.REVIEW_VALUE == 2 and copied == 1
        with override_settings(REVIEW_VALUE=3):
            assert settings.REVIEW_VALUE == 3
        assert settings.REVIEW_VALUE == 2
    assert getattr(settings, "REVIEW_VALUE", 1) == 1


CHECKS = {
    fn.__name__: fn
    for fn in (
        zero,
        appconf,
        appsettings,
        typed,
        yaa,
        pluggable,
        djappsettings,
        drf,
        pydantic,
        django,
    )
}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--solution", choices=CHECKS)
    modes.add_argument("--zero-matrix", action="store_true", help="Run recorded ZeroSettings pairs")
    parser.add_argument("--package", type=Path, help="Use this local ZeroSettings wheel")
    parser.add_argument("--report", type=Path, help="Write successful observations as JSON")
    args = parser.parse_args(argv)
    data = json.loads(DATA.read_text())
    observations = []

    def execute(command, **kwargs):
        if not args.report:
            return subprocess.run(command, check=True, **kwargs)
        result = subprocess.run(command, capture_output=True, text=True, **kwargs)
        print(result.stdout, end="", flush=True)
        print(result.stderr, end="", file=sys.stderr, flush=True)
        result.check_returncode()
        for line in result.stdout.splitlines():
            if line.startswith("{"):
                observations.append(json.loads(line))
        return result

    def save():
        if args.report:
            if not observations:
                raise RuntimeError("No comparison observations were produced")
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_text(json.dumps(observations, indent=2) + "\n")

    if args.zero_matrix:
        version = next(s["version"] for s in data["solutions"] if s["id"] == "zero")
        current = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
        if current != version:
            parser.error("Refresh the evaluated ZeroSettings version before probing this checkout")
        if not args.package:
            subprocess.run(["uv", "build", "--no-sources"], cwd=ROOT, check=True)
        wheel = args.package or ROOT / "dist" / (
            "django_zero_settings-" + version + "-py3-none-any.whl"
        )
        environment = dict(os.environ, DJANGO_SETTINGS_MODULE="settings")
        for key in ("PYTHONPATH", "VIRTUAL_ENV", "UV_PROJECT_ENVIRONMENT"):
            environment.pop(key, None)
        for python, requirement in data["verification"]["django-zero-settings-matrix"]["pairs"]:
            print("Regression pair: " + python + " / " + requirement, flush=True)
            execute(
                [
                    "uv",
                    "run",
                    "--isolated",
                    "--no-project",
                    "--python",
                    python,
                    "--with",
                    str(wheel),
                    "--with",
                    requirement,
                    "python",
                    "-c",
                    "import sys, django, runpy, json, importlib.metadata; "
                    "runpy.run_path('check_installation.py', run_name='__main__'); "
                    "print(json.dumps({'solution': 'zero', 'result': 'passed', "
                    "'python': sys.version.split()[0], 'django': django.get_version(), "
                    "'version': importlib.metadata.version('django-zero-settings')}))",
                    "test",
                ],
                cwd=ROOT / "tests",
                env=environment,
            )
        save()
        return
    if args.solution:
        from django.conf import settings

        settings.configure(INSTALLED_APPS=[], SECRET_KEY="comparison-only")
        import django as framework

        framework.setup()
        solution = next(s for s in data["solutions"] if s["id"] == args.solution)
        distribution = solution["distribution"]
        actual = importlib.metadata.version(distribution)
        if actual != solution["version"]:
            parser.error("Installed version differs from the evaluated version: " + actual)
        CHECKS[args.solution]()
        files = importlib.metadata.files(distribution) or []
        markers = [str(p) for p in files if str(p).endswith("py.typed")]
        observation = {
            "solution": args.solution,
            "result": "passed",
            "py_typed": markers,
            "python": sys.version.split()[0],
            "django": framework.get_version(),
            "version": actual,
        }
        print(json.dumps(observation))
        observations.append(observation)
        save()
        return
    for solution in data["solutions"]:
        package = (
            str(args.package or ROOT)
            if solution["id"] == "zero"
            else (solution["distribution"] + "==" + solution["version"])
        )
        environment = dict(os.environ)
        environment.pop("DJANGO_SETTINGS_MODULE", None)
        for key in ("PYTHONPATH", "VIRTUAL_ENV", "UV_PROJECT_ENVIRONMENT"):
            environment.pop(key, None)
        execute(
            [
                "uv",
                "run",
                "--isolated",
                "--no-project",
                "--python",
                "3.12",
                "--with",
                "Django==6.1.3",
                "--with",
                package,
                "python",
                str(Path(__file__).resolve()),
                "--solution",
                solution["id"],
            ],
            env=environment,
        )
    save()


if __name__ == "__main__":
    main()
