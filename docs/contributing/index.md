---
icon: lucide/wrench
description: Set up the development environment, run lint and type checks, test the package, and build the documentation.
---

# Development and contributing

Use the focused checks on this page while developing. Run the [complete candidate verification](#verify-the-complete-candidate) when you need the full package, comparison, and documentation checks. Follow the [release guide](releases.md) to prepare and publish a version.

The development environment runs on Python 3.12. The package and its annotations also need to work on Python 3.8, the installation minimum.

## Set up the checkout

Run these commands from the repository root with uv 0.13.12, the version used by CI. `.python-version` selects Python 3.12, and `uv.lock` supplies the versions of Ruff, ty, DeltaDocs, and the development dependencies.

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
uv run --locked python -m unittest discover -s scripts/tests -t scripts -v
```

To format the package, tests, and maintenance scripts:

```sh
uv run --locked ruff format zero_settings tests scripts
```

Ruff and ty target Python 3.8. Use annotations that can also be evaluated on that version, such as `Optional[str]` for a string that may be `None`.

The maintenance suite covers release safety, comparison generation and rendering, and command entry points. Release safety tests use disposable Git repositories and mocked GitHub calls; they do not publish this repository.

## Run the Django tests

For a quick run during development, use the Django version installed by `uv sync`.

```sh
DJANGO_SETTINGS_MODULE=settings uv run --locked --directory tests python -m django test
```

The suite uses Django's `SimpleTestCase` and `override_settings`. Run from `tests/` so Django can find [settings.py](https://github.com/aasmpro/django-zero-settings/blob/master/tests/settings.py) and the dotted import fixtures in [utils.py](https://github.com/aasmpro/django-zero-settings/blob/master/tests/utils.py). Use a fresh settings dictionary for each override and construct a fresh settings instance inside each Django override. Existing instances retain their values. See the [package guide](../usage/testing.md) and the [test suite](https://github.com/aasmpro/django-zero-settings/blob/master/tests/test.py).

When changing behavior, add a test through `ZeroSettings` or the public package import. Use subtests for variants that exercise the same behavior, such as invalid constructor arguments or different import values.

## Verify the complete candidate

Run the release helper without a version for all release checks against the current working tree:

```sh
./scripts/release.py
```

This builds local distributions, refreshes the comparison for the local package version, runs focused comparison probes and the recorded regression pairs, executes documentation examples, builds and validates the docs, and runs the full CI Django matrix. It also runs Ruff, formatting checks, ty, the maintenance suite, and installed-wheel typing checks.

Check-only verification uses isolated snapshots and leaves maintained files and the Git index unchanged. Generated comparison pages and site output stay inside those snapshots. Logs remain under `temp/release-logs/`. Missing Python runtimes, dependencies, and pinned comparison alternatives are downloaded as needed; all required runtimes must be available on your platform. Add `--verbose` for detailed command output.

Passing this command verifies the candidate without creating a release. To apply version and generated documentation updates, [prepare a release](releases.md#prepare-a-release).

## What CI runs

| Workflow | Trigger | Checks and output |
| --- | --- | --- |
| Tests | Branch pushes, pull requests, and reuse by Publish | Ruff, formatting, ty, maintenance tests, distribution builds, installed-wheel typing, and the Django matrix. |
| DeltaDocs | Pull requests, primary-branch pushes, and manual dispatches | Comparison synchronization, strict docs build, and built-site validation. Primary-branch runs outside pull requests also deploy to GitHub Pages. |
| Publish | A published GitHub Release | Runs the shared Tests workflow, then uploads its tested distributions to PyPI. A tag push alone does not trigger publication. |

The [test workflow](https://github.com/aasmpro/django-zero-settings/blob/master/.github/workflows/tests.yml) builds one wheel and source archive. Each Python matrix job installs that same wheel and runs the Django suite for its assigned series. The oldest and newest Python jobs also smoke-test the source archive. A separate consumer environment checks valid and invalid constructor calls against the wheel's installed annotations.

The [compatibility matrix](../usage/compatibility.md) lists the configured pairs. CI uses a version range for each Django series so each run picks up its latest compatible patch. Keep the matrix and test workflow in sync when changing support.

The [documentation workflow](https://github.com/aasmpro/django-zero-settings/blob/master/.github/workflows/deltadocs.yml) checks the maintained comparison data and generated pages. Comparison probes and executable examples run in the release helper; the docs workflow does not rerun them. The [Publish workflow](https://github.com/aasmpro/django-zero-settings/blob/master/.github/workflows/publish.yml) and Pages deployment retain their configured environment protections.

## Build the documentation

For a focused documentation check, run:

```sh
./scripts/docs.py comparison render --check
uv run --locked deltadocs build --strict
./scripts/docs.py check
```

The first command validates comparison data and detects stale generated sections. The strict build creates `site/`; the final command checks that built output, including local links, redirects, discovery files, comparison data, and package version metadata. Rebuild the site before running `check` after a documentation edit.

Run the comparison and migration examples in isolated environments when changing those examples:

```sh
./scripts/docs.py examples
```

The example runner uses the local checkout for current ZeroSettings examples and downloads pinned releases for the alternatives and v1 migration examples. These packages are not added to project dependencies. Release verification supplies its built candidate wheel for the current ZeroSettings examples.

For a local preview:

```sh
uv run --locked deltadocs serve
```

Stop the preview with Ctrl-C when finished. Previewing is separate from the strict production build and validation above.

### Author and organize pages

Give each page a focused `description` in its front matter. Keep each topic in one guide and use short summaries with links elsewhere. Preserve published URLs with redirect mappings in `deltadocs.toml` when renaming or consolidating pages.

When adding a page, update navigation and the appropriate `plugins.llmstxt.sections` group in `deltadocs.toml`. The build generates `llms.txt` and `llms-full.txt`; edit source pages and configuration to change them. Edit the sources under `docs/`, not generated files under `site/`.

The official DeltaDocs Agent Skill is installed in `.agents/skills/deltadocs/`. Check it with `uv run --locked deltadocs skill status --json`.

## Maintain comparisons

Comparison definitions, assessments, and evidence live in `docs/comparisons/comparison.json`. Edit that JSON alongside feature changes, then regenerate its marked sections across the five comparison pages:

```sh
./scripts/docs.py comparison render
```

Run the [docs build and checks](#build-the-documentation) afterward. Keep handwritten examples outside the generated markers. Rendering validates and formats the maintained data; it does not inspect package features or execute probes.

Release preparation reads local ZeroSettings metadata from its built wheel, including unpublished versions, records fresh successful observations, and renders the pages automatically. Feature descriptions, strengths, limitations, and assessments remain curated input. The helper preserves the human review date, dated PyPI observations, and earlier evidence. See [local comparison evidence](releases.md#local-comparison-evidence).

### Reproduce comparison checks

For focused checks outside release verification:

```sh
./scripts/docs.py comparison verify
./scripts/docs.py comparison verify --zero-matrix
```

The first command runs behavior probes for the local ZeroSettings checkout and pinned alternatives in isolated environments. The second builds the local wheel and runs the Python/Django pairs recorded under `django-zero-settings-matrix` in the comparison JSON. These recorded pairs are narrower than the full CI matrix.

The recorded ZeroSettings version must match the checkout. For an unpublished candidate, [release preparation](releases.md#prepare-a-release) updates that version and runs the probes together. Probe output establishes only the documented assertions, not a complete feature review.

Standalone checks print observations without updating the maintained JSON. Add `--report temp/comparison-probes.json` or `--report temp/comparison-matrix.json` to save a JSON report for the respective command. Review and record standalone outcomes in the maintained evidence before regenerating pages. The release helper handles recording its successful observations automatically.

### Refresh published comparison metadata

Use the PyPI refresh command for a standalone observation of an already-published release. This is separate from the release helper's local candidate generation:

```sh
./scripts/docs.py comparison refresh
# Replace VERSION with the evaluated release's published PyPI version:
./scripts/docs.py comparison refresh --version VERSION
```

The default selects django-zero-settings at its recorded evaluated version, which must be available on PyPI. Use `--solution appconf` (repeatable) to select alternatives, or `--all` for every recorded solution. `--version` applies to one selected solution.

The generator fetches Python requirements, dependencies, license metadata, the latest reported release, and its upload date. It writes a candidate to `temp/comparison.generated.json`. It does not inspect source code or execute tests.

For a changed evaluated version, the candidate marks feature assessments `not_verified`, retains previous notes as review context, and detaches old verification links. Review overview text, feature claims, source references, and evidence for the selected release. Preserve historical records and update the human `reviewed_on` date only after completing the review.

Copy the reviewed candidate into `docs/comparisons/comparison.json` before running probes so they read the new version pins. Update example dependency pins when their evaluated versions change, record actual environments and outcomes, then render and validate the documentation. `--output docs/comparisons/comparison.json` writes the candidate directly when desired; failed fetching or validation leaves the destination untouched.

## Maintenance tools and temporary files

| Entry point | Purpose |
| --- | --- |
| `./scripts/release.py` | Verify a complete candidate, prepare version updates, and publish and monitor releases. |
| `./scripts/docs.py` | Check a built site, execute examples, and maintain comparison pages and evidence. |

Run these executables from the repository root with uv on PATH. Their shebangs use the project's locked Python environment. Use `--help` for command options, including `./scripts/docs.py comparison verify --help`. Documentation tool implementations live in `scripts/_tools/`; maintenance tests live in `scripts/tests/`.

Use the ignored repository-root `temp/` directory for scratch scripts, logs, downloaded research, and other temporary outputs. Keep maintained package code, tests, and public documentation in their normal directories.

## Prepare a release

Follow the [release guide](releases.md) to prepare a version, review generated changes, and publish. The helper repeats all package, comparison, and docs checks before publication and waits for both the PyPI and Pages workflows. A docs failure stops the release before a release commit or tag is created.

Release history is maintained in the [changelog](changelog.md). Add user-facing notes to the current release section and preserve historical entries. Preparation preserves existing nonempty notes for the requested version; otherwise it generates notes from committed history.
