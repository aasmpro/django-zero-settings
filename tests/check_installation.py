"""Verify installed artifacts and optionally run a Django management command."""

import sys
from importlib.metadata import distribution
from pathlib import Path
from typing import get_type_hints

import zero_settings
from django.core.exceptions import ImproperlyConfigured
from django.core.management import execute_from_command_line
from zero_settings import VERSION, ZeroSettings, __version__


def main():
    package = distribution("django-zero-settings")
    module_path = Path(zero_settings.__file__).resolve()
    installed_path = Path(package.locate_file("zero_settings/__init__.py")).resolve()

    assert module_path == installed_path, "Expected installed package, imported {}".format(
        module_path
    )
    assert module_path.with_name("py.typed").is_file()
    assert package.version == __version__ == ".".join(map(str, VERSION))
    assert package.metadata["Requires-Python"] == ">=3.8"
    assert package.requires == ["django>=2.2.8"]
    assert get_type_hints(ZeroSettings.__init__)["strict"] is bool
    assert get_type_hints(ZeroSettings.__init__)["lazy"] is bool

    class App(ZeroSettings):
        TOKEN: str = "default"

    assert App().TOKEN == "default"
    assert App(TOKEN="override").TOKEN == "override"
    try:
        App(TOKEN=1)
    except ImproperlyConfigured:
        pass
    else:
        raise AssertionError("Expected annotated setting input validation")
    assert App(strict=False, TOKEN=1).TOKEN == 1
    lazy = App(lazy=True, TOKEN=1)
    try:
        _ = lazy.TOKEN
    except ImproperlyConfigured:
        pass
    else:
        raise AssertionError("Expected lazy annotated input validation on first access")
    assert App(lazy=True, TOKEN="lazy").TOKEN == "lazy"

    class Scheduled(ZeroSettings):
        __version__ = "3.0.0"

        @ZeroSettings.deprecated("Use TOKEN instead.", since="2.0.0", removed_in="3.0.0")
        def OLD_TOKEN(self, value=None):
            raise AssertionError("Retired setting was evaluated")

    assert Scheduled(lazy=True).__version__ == "3.0.0"
    try:
        Scheduled(strict=False, lazy=True, OLD_TOKEN="old")
    except ImproperlyConfigured:
        pass
    else:
        raise AssertionError("Expected scheduled setting removal")

    class PropertyVersion(ZeroSettings):
        @property
        def __version__(self) -> str:
            return "2.4.0+build.7"

    assert PropertyVersion(lazy=True).__version__ == "2.4.0+build.7"

    if len(sys.argv) > 1:
        execute_from_command_line(["django", *sys.argv[1:]])


if __name__ == "__main__":
    main()
