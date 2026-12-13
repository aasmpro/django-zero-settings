---
icon: lucide/rocket
description: Verify built distributions, prepare release notes, publish a GitHub release, and recover from publication failures.
---

# Releases

Build and check distributions before preparing a release.

## Test a built distribution

Build both the wheel and source archive in a temporary directory. The following run installs the wheel with Python 3.12 and the latest Django 5.2 patch.

```sh
artifact_dir=$(mktemp -d)
uv build --no-sources --out-dir "$artifact_dir"
DJANGO_SETTINGS_MODULE=settings uv run --directory tests --no-project \
    --python 3.12 --with "$artifact_dir"/*.whl --with 'Django>=5.2,<5.3' \
    python check_installation.py test
```

The installation check confirms the imported module comes from the installed distribution. It also checks the version exports, dependency metadata, `py.typed` marker, and a settings lookup before it runs the Django suite. See [check_installation.py](https://github.com/aasmpro/django-zero-settings/blob/master/tests/check_installation.py).

To check that the source archive installs, substitute the archive for the wheel and run the installation check without the `test` argument. This example uses Python 3.8 and the final compatible Django 2.2 patch.

```sh
DJANGO_SETTINGS_MODULE=settings uv run --directory tests --no-project \
    --python 3.8 --with "$artifact_dir"/*.tar.gz --with 'Django>=2.2.8,<2.3' \
    python check_installation.py
```

## Prepare a release

Use Python 3.11+ to run the repository helper, with uv 0.13.12 on PATH. Publishing also requires GitHub CLI (`gh auth login`), Git push credentials, repository write access, and an origin URL on github.com. Git must have a commit identity configured. uv downloads missing Python runtimes and dependencies; all CI runtimes must be available on your platform.

```sh
./scripts/release.py                 # verify the working tree
./scripts/release.py 1.0.2           # verify and apply version/changelog edits
./scripts/release.py 1.0.2 --publish # verify, commit, tag, push, publish GitHub Release
```

Add `-v` / `--verbose` for commands and detailed runtime-labeled output. Stable `X.Y.Z` versions (optional `v` prefix) are accepted, without leading zeros. Lower versions and existing local or remote tags are rejected; repeating the current version is allowed until its tag is used. Preparation needs origin access to check remote tags but makes no GitHub API calls. Check-only works offline once uv has the required dependencies and interpreters cached.

Check-only and preparation allow any branch, staged and unstaged changes, nonignored untracked files, and deletions. The helper copies current working bytes into independent snapshots; it does not change your index. Each runtime builds its own wheel and source archive and runs the existing CI Django matrix. Python 3.12 also runs lint, formatting, types, helper safety tests, and installed-wheel typing checks. Each worker has its own environment, cache, distributions, and persistent log. All workers finish even when another fails. HEAD, index, and source changes during verification stop the operation. Only after every check passes does preparation update `pyproject.toml`, `uv.lock`, the exported `VERSION` tuple, and `docs/contributing/changelog.md`. Dependency pins and historical examples remain unchanged.

Changelog notes use Git commit subjects through HEAD since the nearest reachable stable release tag, excluding mechanical `version:`, `chore(release):`, and `release:` commits. No git-cliff installation is required. An empty range produces a short placeholder. Existing notes for the requested version are preserved and used for the GitHub release. Notes are generated only when that version has no existing notes. Uncommitted changes are tested but do not appear in notes until committed; commit user-facing changes before preparing notes if they should be listed.

`--publish` authorizes publication without another prompt. It requires origin's primary branch, HEAD synchronized with that branch, and no unfinished Git operation. Before checks it verifies remote access, tags, GitHub authentication, write permissions, and existing releases including drafts. After verification it stages **all nonignored changes**, commits exactly `version: VERSION`, checks raw index/commit bytes against the candidate (rejecting filter or hook changes), creates an annotated `vVERSION` tag, and atomically pushes the branch and that tag without force. It then creates a stable GitHub Release with `--verify-tag`. The existing published-release workflow handles PyPI; no package upload or documentation deployment runs from this helper. Existing environment protections stay in place.

Full logs and release notes are kept under the Git common directory's `release-logs/<timestamp>/`, outside disposable snapshots. Failures report the stage and log path. The helper never resets changes, removes tags, or force-pushes. A failed publication can leave version edits, staging, a commit, or a tag locally. Inspect them before continuing. If a network response is lost, the remote action may already have succeeded.

The failure output prints concrete recovery commands using the requested version and saved notes. First inspect `git status`, the release commit, `git ls-remote origin`, and `gh release view vVERSION --repo OWNER/REPO`. If the validated commit and tag exist locally but are absent remotely, retry the printed atomic push. If the remote tag points to the validated commit and no GitHub Release exists, retry the printed `gh release create ... --verify-tag --notes-file ...` command. If the release already exists, inspect its workflow run rather than recreating it. Do not rerun preparation against an already-created release tag, move tags, or overwrite concurrent remote work. A rejected branch protection rule must be resolved through the repository's normal process.

Run helper safety tests separately with `uv run --locked python -m unittest discover -s scripts -v`. They use temporary Git repositories and mocked GitHub calls; they never publish this repository.

Publishing a GitHub release runs the shared test workflow, then uploads the same verified wheel and source archive to PyPI. The upload step requires OIDC trusted publishing and runs in the `pypi` GitHub environment. [Publish workflow](https://github.com/aasmpro/django-zero-settings/blob/master/.github/workflows/publish.yml)

Before the next release, add a GitHub trusted publisher in the project's [PyPI publishing settings](https://pypi.org/manage/project/django-zero-settings/settings/publishing/) with these exact values:

| Field | Value |
| --- | --- |
| Owner | `aasmpro` |
| Repository | `django-zero-settings` |
| Workflow filename | `publish.yml` |
| Environment | `pypi` |

Create the `pypi` environment in the repository's GitHub settings and configure required reviewers to approve releases. The workflow grants `id-token: write` only to the upload job; no stored PyPI credentials are needed. See [PyPI's trusted publishing setup](https://docs.pypi.org/trusted-publishers/adding-a-publisher/).

After the first successful trusted publish, delete the obsolete `PYPI_API_TOKEN` GitHub secret and revoke its token on PyPI. If the token is shared with other projects, migrate those projects before revoking it.

