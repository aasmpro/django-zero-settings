---
icon: lucide/history
description: Review Django Zero Settings release history, compatibility changes, and packaging and typing updates.
---

# Changelog

## 1.1.0

### Added

- Add a DeltaDocs documentation site and a dedicated GitHub Pages build and deployment workflow.

### Changed

- Link README documentation guides to the published site.
- Merge installation and the Polls walkthrough into one Quickstart, use Polls examples throughout, and move the compatibility matrix to Reference to remove duplicate setup instructions.
- Add the missing `override_settings` import so the uncached settings example can be copied independently.
- Clarify that only settings named in `import_strings` resolve dotted paths, and that resolved values can be any Python object.
- Move the changelog into the documentation site and update the release helper to generate entries without dates and preserve existing release notes.

## 1.0.2

### Added

- Add `scripts/release.py` to verify working changes, prepare version and changelog updates, and publish GitHub releases after validation.
- Add release helper safety tests and include release scripts in CI lint and formatting checks.
- Document release preparation, publishing requirements, logs, and recovery steps.

## 1.0.0

### Breaking changes

- The minimum supported versions are now Python 3.8 and Django 2.2.8, up from Python 3.5 and Django 2.0 in 0.1.13. Existing `ZeroSettings` calls behave the same on supported versions.

### Added

- Ship type annotations and a `py.typed` marker so type checkers can check `ZeroSettings` calls in downstream projects.
- Add [usage](../usage/quickstart.md) and [contributor](index.md) guides. The README shows how a reusable app defines defaults and how a Django project overrides them.

### Changed

- Move packaging to `pyproject.toml` and `uv_build`. Use uv to manage development dependencies and test environments in place of tox. Add Ruff for linting and formatting checks and ty for type checking.
- Streamline the regression suite and expand [CI coverage](../usage/compatibility.md) to 30 Python and Django combinations.
- Verify the wheel and source distribution in CI and publish those same artifacts to PyPI.

## 0.1.13

### Changed

- Documented support for Python 3.5 through 3.10 and Django 2.0 through 4.1.
