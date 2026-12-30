# Repository instructions

- Develop with Python 3.12 and uv; install dependencies with `uv sync --locked`.
- Keep package code and annotations compatible with Python 3.8 and Django 2.2.8+.
- Package code lives in `zero_settings/`, Django tests in `tests/`, and tooling in `scripts/`.
- Treat underscore-prefixed modules as internal; cover behavior changes through `ZeroSettings` tests and docs.
- Read `docs/contributing/index.md` for development and `docs/contributing/releases.md` for releases.

## Validation

Run checks appropriate to the change from the repository root:

```sh
uv run --locked ruff check zero_settings tests scripts
uv run --locked ruff format --check zero_settings tests scripts
uv run --locked ty check
uv run --locked python -m unittest discover -s scripts/tests -t scripts
DJANGO_SETTINGS_MODULE=settings uv run --locked --directory tests python -m django test
```

- For docs, run `./scripts/docs.py comparison render --check`,
  `uv run --locked deltadocs build --strict`, then `./scripts/docs.py check`.
- Maintain comparison facts in `docs/comparisons/comparison.json`; regenerate with
  `./scripts/docs.py comparison render`. Preserve dated evidence and curated assessments.
- Use `./scripts/release.py` for complete verification; use the helper for version preparation and publication.

## Temporary files

Use the ignored repository-root `temp/` for scratch scripts, downloads, logs, intermediate outputs,
and reports; create it as needed. Keep maintained source, tests, and docs in their normal directories.
