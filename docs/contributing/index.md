---
icon: lucide/wrench
description: Set up the development environment, run lint and type checks, test the package, and build the documentation.
---

# Development and contributing

The development environment runs on Python 3.12. The package and its annotations also need to work on Python 3.8, the installation minimum.

## Set up the checkout

Run these commands from the repository root with uv installed. The lockfile supplies the versions of Ruff, ty, and the dependencies used in the development environment.

```sh
uv python install 3.12
uv sync --locked
```

The settings implementation lives in [zero_settings/settings.py](https://github.com/aasmpro/django-zero-settings/blob/master/zero_settings/settings.py). The wheel includes the types from that module and the [py.typed marker](https://github.com/aasmpro/django-zero-settings/blob/master/zero_settings/py.typed). The package metadata, build backend, and tool configuration live in [pyproject.toml](https://github.com/aasmpro/django-zero-settings/blob/master/pyproject.toml).

## Run the checks

```sh
uv run --locked ruff check zero_settings tests scripts
uv run --locked ruff format --check zero_settings tests scripts
uv run --locked ty check
```

To format the settings implementation and its tests, pass both paths to Ruff.

```sh
uv run --locked ruff format zero_settings/settings.py tests/test.py
```

Ruff and ty target Python 3.8. Use annotations that can also be evaluated on that version, such as `Optional[str]` for a string that may be `None`.

## Run the Django tests

For a quick run during development, use the Django version installed by `uv sync`.

```sh
DJANGO_SETTINGS_MODULE=settings uv run --locked --directory tests python -m django test
```

The suite uses Django's `SimpleTestCase` and `override_settings`. Run from `tests/` so Django can find [settings.py](https://github.com/aasmpro/django-zero-settings/blob/master/tests/settings.py) and the dotted import fixtures in [utils.py](https://github.com/aasmpro/django-zero-settings/blob/master/tests/utils.py). Use a fresh settings dictionary for each override and remember to clear the cache before reading a changed value from an existing instance. See the [package guide](../usage/testing.md#read-fresh-values-in-tests) and the [test suite](https://github.com/aasmpro/django-zero-settings/blob/master/tests/test.py).

When changing behavior, add a test through `ZeroSettings` or the public package import. Use subtests for variants that exercise the same behavior, such as invalid constructor arguments or different import values.

## What CI runs

GitHub Actions runs lint, formatting, and typing checks while it builds the release artifacts. Each Python job installs the same wheel and runs the Django suite for each series assigned to that job. CI checks the source archive on the oldest and newest Python versions and tests the wheel's typing with a valid and invalid constructor call. [Test workflow](https://github.com/aasmpro/django-zero-settings/blob/master/.github/workflows/tests.yml)

The [compatibility matrix](../usage/compatibility.md) lists the tested pairs. CI uses a version range for each Django series so each run picks up its latest compatible patch. Keep the matrix and test workflow in sync when changing support.

## Build the documentation

The development environment runs on Python 3.12. From the repository root:

```sh
uv sync --locked
uv run --locked deltadocs serve
uv run --locked deltadocs build --strict
```

The official DeltaDocs Agent Skill is installed in `.agents/skills/deltadocs/`.
Check it with `uv run --locked deltadocs skill status --json`.

Give each page a focused `description` in its front matter. When adding a page, update navigation and the appropriate `plugins.llmstxt.sections` group in `deltadocs.toml` so readers and agents can find it. The build generates `llms.txt` and `llms-full.txt`; edit the source pages and configuration to update them.

Release history is maintained in the [changelog](changelog.md).

## Prepare a release

Follow the [release guide](releases.md) to check distributions, prepare release notes, and publish.
