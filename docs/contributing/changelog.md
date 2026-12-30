---
icon: lucide/history
description: Review Django Zero Settings release history, compatibility changes, and packaging and typing updates.
---

# Changelog

## 2.0.1

### Changed

- Include local comparison generation, comparison probes, migration examples, the strict docs build, and site validation in release verification. Documentation failures block publication before staging, commits, or tags.
- Read candidate comparison metadata from the built local wheel so unpublished versions can be evaluated before release. Record fresh observations while preserving historical evidence and dated PyPI metadata.
- Wait for the published commit's PyPI and GitHub Pages workflows, report failures and timeouts, and keep recovery logs under `temp/release-logs/`.
- Isolate installed-wheel typing checks from the checkout's source configuration and verify that type diagnostics resolve the installed package.

### Documentation

- Document the complete prepare, review, and publish workflow, including Ruff, tests, local comparisons, docs checks, and deployment monitoring.
- Clarify that feature assessments remain maintained review input and that a published-metadata refresh is optional after release.
- Update the Development guide with focused checks, full candidate verification, CI triggers, comparison reports, and temporary-file conventions.

## v2.0.0

### Breaking changes

- Replace the dictionary-based constructor with subclass declarations: uppercase values supply defaults and uppercase methods transform or validate settings. Methods without a value default declare required settings.
- Accept keyword-only `strict=True`, `lazy=False`, and setting overrides as constructor keywords. Remove v1 constructor options, cache controls, cache clearing, and precheck switches without a compatibility layer.
- Prepare all values once during construction by default, with opt-in lazy resolution on first access. New instances read current Django configuration; existing instances keep their resolved values.

### Added

- Derive UPPER_SNAKE_CASE namespaces from class names, with an inherited `__namespace__` override.
- Discover both namespace dictionaries and `NAMESPACE__SETTING` values. Precedence is constructor keywords, prefixed settings, dictionary values, then defaults; source dictionaries are never modified.
- Add `@ZeroSettings.resolve` and `@ZeroSettings.deprecated(message, fail=False)` with one-time import resolution and construction-time warnings and migration errors.
- Validate annotated class defaults and method inputs during strict resolution, including unions, optional values, literals, and nested containers. Report mismatches without printing configured values; skip annotation checks with `strict=False`.
- Resolve cross-setting dependencies, detect cycles, and preserve getter exceptions. Replace configuration errors with Django's `ImproperlyConfigured`.
- Add `lazy=True` to capture configuration during construction and resolve settings and dependencies on first access. Serialize first reads per instance, retry failures, and release pending state when resolution completes.
- Add strict SemVer `__version__` metadata as a class string or read-only property, captured once per instance. Schedule deprecations with `since` and `removed_in`; keep `fail=True` for immediate retirement. Evaluate phases at construction across strict/lazy modes and inherited declarations.
- Document caller-owned factory caching and testing with fresh instances inside Django overrides.
- Add an inheritance guide with examples for subclass defaults, declaration replacement, namespace selection, shared helpers, and multiple inheritance.

### Fixed

- Reject async generator setting methods and `__version__` property getters at class definition, alongside coroutine and generator declarations.
- Refresh getter error context when the same exception object is reused in a later resolution attempt. Preserve the original arguments and the failing dependency's name, including dependencies on other settings instances.
- Preserve existing release notes under `v`-prefixed changelog headings, including bracketed and dated forms, when preparing a release.

### Documentation

- Consolidate troubleshooting into the error reference, reduce repeated lifecycle and validation guidance, make the Polls view optional in the Quickstart, and update release examples to a version newer than the package's current version.
- Rename usage pages to `resolution.md`, `deprecation.md`, and `api-reference.md`; update links and generate redirects for the old URLs and the consolidated troubleshooting page.
- Clarify contributor checks, release preparation, publishing, failure recovery, and conditional trusted-publisher setup.

## v1.1.0

### Added

- Add a DeltaDocs documentation site and a dedicated GitHub Pages build and deployment workflow.

### Changed

- Link README documentation guides to the published site.
- Merge installation and the Polls walkthrough into one Quickstart, use Polls examples throughout, and move the compatibility matrix to Reference to remove duplicate setup instructions.
- Add the missing `override_settings` import so the uncached settings example can be copied independently.
- Clarify that only settings named in `import_strings` resolve dotted paths, and that resolved values can be any Python object.
- Move the changelog into the documentation site and update the release helper to generate entries without dates and preserve existing release notes.

## v1.0.2

### Added

- Add `scripts/release.py` to verify working changes, prepare version and changelog updates, and publish GitHub releases after validation.
- Add release helper safety tests and include release scripts in CI lint and formatting checks.
- Document release preparation, publishing requirements, logs, and recovery steps.

## v1.0.0

### Breaking changes

- The minimum supported versions are now Python 3.8 and Django 2.2.8, up from Python 3.5 and Django 2.0 in 0.1.13. Existing `ZeroSettings` calls behave the same on supported versions.

### Added

- Ship type annotations and a `py.typed` marker so type checkers can check `ZeroSettings` calls in downstream projects.
- Add [usage](../usage/quickstart.md) and [contributor](index.md) guides. The README shows how a reusable app defines defaults and how a Django project overrides them.

### Changed

- Move packaging to `pyproject.toml` and `uv_build`. Use uv to manage development dependencies and test environments in place of tox. Add Ruff for linting and formatting checks and ty for type checking.
- Streamline the regression suite and expand [CI coverage](../usage/compatibility.md) to 30 Python and Django combinations.
- Verify the wheel and source distribution in CI and publish those same artifacts to PyPI.

## v0.1.13

### Changed

- Documented support for Python 3.5 through 3.10 and Django 2.0 through 4.1.
