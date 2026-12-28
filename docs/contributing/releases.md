---
icon: lucide/rocket
description: Verify built distributions, prepare release notes, publish a GitHub release, and recover from publication failures.
---

# Releases

Use the release helper to verify the working tree, prepare release notes, and publish. The artifact checks below are useful for testing one built distribution separately.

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

## Verify the working tree

Use Python 3.11+ to run the repository helper, with uv 0.13.12 on PATH. uv downloads missing Python runtimes and dependencies; all CI runtimes must be available on your platform.

```sh
./scripts/release.py
```

This runs the full CI Django matrix against isolated copies of the current working tree. Each runtime builds its own wheel and source archive. Python 3.12 also runs lint, formatting, types, release-helper safety tests, and installed-wheel typing checks. The documentation build is separate; run `uv run --locked deltadocs build --strict` when changing docs.

Check-only and preparation allow any branch, staged and unstaged changes, nonignored untracked files, and deletions. The helper copies current working bytes into independent snapshots without changing your index. Each worker has its own environment, cache, distributions, and persistent log. All workers finish even when another fails. HEAD, index, or source changes during verification stop the operation.

Add `-v` / `--verbose` for commands and detailed runtime-labeled output. Check-only works offline once uv has the required dependencies and interpreters cached. For the faster development checks, see [Development](index.md#run-the-checks).

## Prepare a release

Choose the next stable version; these examples use `2.0.1`:

```sh
./scripts/release.py 2.0.1
```

Stable `X.Y.Z` versions (optional `v` prefix) are accepted, without leading zeros. Lower versions and existing local or remote tags are rejected; repeating the current version is allowed until its tag is used. Preparation needs origin access to check remote tags but makes no GitHub API calls.

Only after every check passes does preparation update `pyproject.toml`, `uv.lock`, the exported `VERSION` tuple, and `docs/contributing/changelog.md`. Dependency pins and historical examples remain unchanged.

### Release notes

Existing nonempty notes for the requested version are preserved and used for the GitHub release. The helper recognizes plain, bracketed, and `v`-prefixed version headings, including headings with dates, and writes the prepared heading as `## X.Y.Z`.

When no notes exist, the helper uses Git commit subjects through HEAD since the nearest reachable stable release tag older than the requested version. Mechanical `version:`, `chore(release):`, and `release:` commits are excluded. An empty range produces a short placeholder; no git-cliff installation is required.

Uncommitted changes are tested but do not appear in generated notes. Commit user-facing changes before preparing notes if they should be listed. Keep new release-note entries undated and preserve historical notes.

## Publish a release

Publishing requires GitHub CLI authentication (`gh auth login`), Git push credentials, repository write access, an origin URL on github.com, and a configured Git commit identity. Configure [trusted publishing](#configure-trusted-publishing) if it is not already set up.

```sh
./scripts/release.py 2.0.1 --publish
```

`--publish` authorizes publication without another prompt and reruns preparation and verification. It requires origin's primary branch, HEAD synchronized with that branch, and no unfinished Git operation. Before checks it verifies remote access, tags, GitHub authentication, write permissions, and existing releases including drafts.

After verification the helper:

1. Stages **all nonignored changes** and, when needed, commits them with the exact message `version: VERSION`.
2. Checks raw index/commit bytes against the validated candidate, rejecting filter or hook changes.
3. Creates an annotated `vVERSION` tag and atomically pushes the branch and tag without force.
4. Creates a stable GitHub Release with `--verify-tag`.

The [published-release workflow](https://github.com/aasmpro/django-zero-settings/blob/master/.github/workflows/publish.yml) runs the shared test workflow, then uploads the same verified wheel and source archive to PyPI. The helper itself does not upload packages or deploy documentation. Existing environment protections stay in place.

## Recover from a failure

Full logs and release notes are kept under the Git common directory's `release-logs/<timestamp>/`, outside disposable snapshots. Failures report the stage and log path. The helper never resets changes, removes tags, or force-pushes. Failed publication can leave version edits, staging, a commit, or a tag locally; inspect them before continuing. A lost network response can mean a remote action already succeeded.

The failure output prints concrete recovery commands using the requested version and saved notes. First inspect `git status`, the release commit, `git ls-remote origin`, and `gh release view vVERSION --repo OWNER/REPO`.

| State | Recovery |
| --- | --- |
| Validated commit and tag exist locally but are absent remotely | Retry the printed atomic push. |
| Remote tag points to the validated commit and no GitHub Release exists | Retry the printed `gh release create ... --verify-tag --notes-file ...` command. |
| GitHub Release already exists | Inspect its workflow run. |
| Branch protection rejects publication | Resolve it through the repository's normal process. |

Do not rerun preparation against an already-created release tag, move tags, or overwrite concurrent remote work.

## Configure trusted publishing

The upload workflow uses OIDC trusted publishing in the `pypi` GitHub environment. If the trusted publisher is not already configured, add it in the project's [PyPI publishing settings](https://pypi.org/manage/project/django-zero-settings/settings/publishing/) with these values:

| Field | Value |
| --- | --- |
| Owner | `aasmpro` |
| Repository | `django-zero-settings` |
| Workflow filename | `publish.yml` |
| Environment | `pypi` |

If the `pypi` GitHub environment does not exist, create it in the repository's settings. Configure required reviewers there to approve releases. The workflow grants `id-token: write` only to the upload job; no stored PyPI credentials are needed. See [PyPI's trusted publishing setup](https://docs.pypi.org/trusted-publishers/adding-a-publisher/).

If an obsolete `PYPI_API_TOKEN` GitHub secret remains after a successful trusted publish, delete it and revoke its token on PyPI. If the token is shared with other projects, migrate those projects before revoking it.
