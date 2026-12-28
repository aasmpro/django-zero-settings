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

The public `ZeroSettings` class lives in [zero_settings/settings.py](https://github.com/aasmpro/django-zero-settings/blob/master/zero_settings/settings.py). The wheel includes the package's annotations and [py.typed marker](https://github.com/aasmpro/django-zero-settings/blob/master/zero_settings/py.typed). The package metadata, build backend, and tool configuration live in [pyproject.toml](https://github.com/aasmpro/django-zero-settings/blob/master/pyproject.toml).

## Package structure

| Module | Responsibility |
| --- | --- |
| `settings.py` | Public API, construction order, eager/lazy resolution, dependencies, locking, imports, and warning emission. |
| `_declarations.py` | Namespace and setting descriptors, version providers, declaration validation, and inheritance. |
| `_configuration.py` | Capture Django dictionaries, prefixed settings, and keyword overrides; validate configured names. |
| `_deprecation.py` | Decorator validation, immutable policies, version phases, and ordered warning/retirement decisions. |
| `_exceptions.py` | Exception context scoped to each resolution chain, preserving dependency messages and original arguments across retries. |
| `_typing.py` | Annotation handling and runtime input checks. |
| `_versions.py` | SemVer parsing and comparison. |

Underscore-prefixed modules are internal. Keep warning emission in the constructor so `stacklevel=2` points to the caller. Declaration helpers use type-only references to `ZeroSettings` to avoid runtime import cycles. Keep resolution state and its lifecycle together in `settings.py`.

## Run the checks

```sh
uv run --locked ruff check zero_settings tests scripts
uv run --locked ruff format --check zero_settings tests scripts
uv run --locked ty check
uv run --locked python -m unittest discover -s scripts -v
```

To format the package, tests, and release scripts:

```sh
uv run --locked ruff format zero_settings tests scripts
```

Ruff and ty target Python 3.8. Use annotations that can also be evaluated on that version, such as `Optional[str]` for a string that may be `None`.

Release-helper safety tests use disposable Git repositories and mocked GitHub calls. They do not publish this repository.

## Run the Django tests

For a quick run during development, use the Django version installed by `uv sync`.

```sh
DJANGO_SETTINGS_MODULE=settings uv run --locked --directory tests python -m django test
```

The suite uses Django's `SimpleTestCase` and `override_settings`. Run from `tests/` so Django can find [settings.py](https://github.com/aasmpro/django-zero-settings/blob/master/tests/settings.py) and the dotted import fixtures in [utils.py](https://github.com/aasmpro/django-zero-settings/blob/master/tests/utils.py). Use a fresh settings dictionary for each override and construct a fresh settings instance inside each Django override. Existing instances retain their values. See the [package guide](../usage/testing.md) and the [test suite](https://github.com/aasmpro/django-zero-settings/blob/master/tests/test.py).

When changing behavior, add a test through `ZeroSettings` or the public package import. Use subtests for variants that exercise the same behavior, such as invalid constructor arguments or different import values.

## What CI runs

The [test workflow](https://github.com/aasmpro/django-zero-settings/blob/master/.github/workflows/tests.yml) runs lint, formatting, typing, and release-helper safety tests in one job. A separate job builds the distributions and checks the installed wheel's typing with valid and invalid constructor calls. Each Python matrix job installs that same wheel and runs the Django suite for its assigned series. CI smoke-tests the source archive on the oldest and newest Python versions.

The [compatibility matrix](../usage/compatibility.md) lists the tested pairs. CI uses a version range for each Django series so each run picks up its latest compatible patch. Keep the matrix and test workflow in sync when changing support.

## Build the documentation

From the repository root:

```sh
uv run --locked deltadocs build --strict
```

For a live preview, run `uv run --locked deltadocs serve` and stop it with Ctrl-C when finished. The separate [documentation workflow](https://github.com/aasmpro/django-zero-settings/blob/master/.github/workflows/deltadocs.yml) runs the strict build and deploys the primary branch to GitHub Pages.

The official DeltaDocs Agent Skill is installed in `.agents/skills/deltadocs/`.
Check it with `uv run --locked deltadocs skill status --json`.

Give each page a focused `description` in its front matter. Keep each topic in one guide and use short summaries with links elsewhere; preserve published URLs with redirect mappings in `deltadocs.toml` when renaming or consolidating pages. When adding a page, update navigation and the appropriate `plugins.llmstxt.sections` group in `deltadocs.toml` so readers and agents can find it. The build generates `llms.txt` and `llms-full.txt`; edit the source pages and configuration to update them.

Release history is maintained in the [changelog](changelog.md).

## Prepare a release

Follow the [release guide](releases.md) to check distributions, prepare release notes, and publish.
