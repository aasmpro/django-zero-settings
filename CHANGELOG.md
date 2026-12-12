# Changelog

## 1.0.2 - 2026-12-12

No user-facing committed changes.

## 1.0.0

### Breaking changes

- The minimum supported versions are now Python 3.8 and Django 2.2.8, up from Python 3.5 and Django 2.0 in 0.1.13. Existing `ZeroSettings` calls behave the same on supported versions.

### Added

- Ship type annotations and a `py.typed` marker so type checkers can check `ZeroSettings` calls in downstream projects.
- Add [usage](docs/usage.md) and [contributor](docs/contributing.md) guides. The README shows how a reusable app defines defaults and how a Django project overrides them.

### Changed

- Move packaging to `pyproject.toml` and `uv_build`. Use uv to manage development dependencies and test environments in place of tox. Add Ruff for linting and formatting checks and ty for type checking.
- Streamline the regression suite and expand [CI coverage](docs/usage.md#compatibility) to 30 Python and Django combinations.
- Verify the wheel and source distribution in CI and publish those same artifacts to PyPI.

## 0.1.13

### Changed

- Documented support for Python 3.5 through 3.10 and Django 2.0 through 4.1.
