"""Verify installed artifacts and optionally run a Django management command."""

import sys
from importlib.metadata import distribution
from pathlib import Path
from typing import get_type_hints

import zero_settings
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
    assert get_type_hints(ZeroSettings.__init__)["use_cache"] is bool
    assert ZeroSettings("APP", {"TOKEN": "default"}).TOKEN == "default"

    if len(sys.argv) > 1:
        execute_from_command_line(["django", *sys.argv[1:]])


if __name__ == "__main__":
    main()
