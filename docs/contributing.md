# Development and contributing

The development environment runs on Python 3.12. The package and its annotations also need to work on Python 3.8, the installation minimum.

## Set up the checkout

Run these commands from the repository root with uv installed. The lockfile supplies the versions of Ruff, ty, and the dependencies used in the development environment.

```sh
uv python install 3.12
uv sync --locked
```

The settings implementation lives in [zero_settings/settings.py](../zero_settings/settings.py). The wheel includes the types from that module and the [py.typed marker](../zero_settings/py.typed). The package metadata, build backend, and tool configuration live in [pyproject.toml](../pyproject.toml).

## Run the checks

```sh
uv run --locked ruff check zero_settings tests
uv run --locked ruff format --check zero_settings tests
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

The suite uses Django's `SimpleTestCase` and `override_settings`. Run from `tests/` so Django can find [settings.py](../tests/settings.py) and the dotted import fixtures in [utils.py](../tests/utils.py). Use a fresh settings dictionary for each override and remember to clear the cache before reading a changed value from an existing instance. See the [package guide](usage.md#read-fresh-values-in-tests) and the [test suite](../tests/test.py).

When changing behavior, add a test through `ZeroSettings` or the public package import. Use subtests for variants that exercise the same behavior, such as invalid constructor arguments or different import values.

## Test a built distribution

Build both the wheel and source archive in a temporary directory. The following run installs the wheel with Python 3.12 and the latest Django 5.2 patch.

```sh
artifact_dir=$(mktemp -d)
uv build --no-sources --out-dir "$artifact_dir"
DJANGO_SETTINGS_MODULE=settings uv run --directory tests --no-project \
    --python 3.12 --with "$artifact_dir"/*.whl --with 'Django>=5.2,<5.3' \
    python check_installation.py test
```

The installation check confirms the imported module comes from the installed distribution. It also checks the version exports, dependency metadata, `py.typed` marker, and a settings lookup before it runs the Django suite. See [check_installation.py](../tests/check_installation.py).

To check that the source archive installs, substitute the archive for the wheel and run the installation check without the `test` argument. This example uses Python 3.8 and the final compatible Django 2.2 patch.

```sh
DJANGO_SETTINGS_MODULE=settings uv run --directory tests --no-project \
    --python 3.8 --with "$artifact_dir"/*.tar.gz --with 'Django>=2.2.8,<2.3' \
    python check_installation.py
```

## What CI runs

GitHub Actions runs lint, formatting, and typing checks while it builds the release artifacts. Each Python job installs the same wheel and runs the Django suite for each series assigned to that job. CI checks the source archive on the oldest and newest Python versions and tests the wheel's typing with a valid and invalid constructor call. [Test workflow](../.github/workflows/tests.yml)

The [compatibility matrix](usage.md#compatibility) lists the tested pairs. CI uses a version range for each Django series so each run picks up its latest compatible patch. Keep the matrix and test workflow in sync when changing support.

## Prepare a release

Update the version in [pyproject.toml](../pyproject.toml) and the `VERSION` tuple in [zero_settings/__init__.py](../zero_settings/__init__.py). The package derives `__version__` from that tuple. Run `uv lock` after the version change and include the updated lockfile.

After building the distributions, you can rehearse the upload with the artifacts from the previous section.

```sh
uv publish --dry-run --trusted-publishing never "$artifact_dir"/*.whl "$artifact_dir"/*.tar.gz
```

Publishing a GitHub release runs the shared test workflow, then uploads the same verified wheel and source archive to PyPI. The upload step requires OIDC trusted publishing and runs in the `pypi` GitHub environment. [Publish workflow](../.github/workflows/publish.yml)

Before the next release, add a GitHub trusted publisher in the project's [PyPI publishing settings](https://pypi.org/manage/project/django-zero-settings/settings/publishing/) with these exact values:

| Field | Value |
| --- | --- |
| Owner | `aasmpro` |
| Repository | `django-zero-settings` |
| Workflow filename | `publish.yml` |
| Environment | `pypi` |

Create the `pypi` environment in the repository's GitHub settings and configure required reviewers to approve releases. The workflow grants `id-token: write` only to the upload job; no stored PyPI credentials are needed. See [PyPI's trusted publishing setup](https://docs.pypi.org/trusted-publishers/adding-a-publisher/).

After the first successful trusted publish, delete the obsolete `PYPI_API_TOKEN` GitHub secret and revoke its token on PyPI. If the token is shared with other projects, migrate those projects before revoking it.
