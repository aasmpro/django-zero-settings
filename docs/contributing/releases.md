---
icon: lucide/rocket
description: Prepare and publish a release with local comparisons, package checks, documentation validation, and deployment monitoring.
---

# Releases

Run `./scripts/release.py` from the repository root for the complete package and documentation release workflow. The helper generates comparisons for the local candidate, runs package and docs checks, and can publish and monitor the release.

1. Finish code, tests, documentation, and curated comparison assessments. Commit and push user-facing changes if they should appear in generated release notes.
2. [Prepare the chosen version](#prepare-a-release). This runs all checks and applies the version, changelog, and generated comparison updates only after they pass.
3. Review `git diff`, including the changelog and comparison data.
4. [Publish the same version](#publish-a-release). The helper repeats verification, commits the candidate, pushes its tag, creates the GitHub Release, and waits for PyPI and Pages workflows.

No separate Ruff, comparison generation, test, or docs build commands are needed for a release. The commands in the [development guide](index.md) are useful for checking individual changes while you work; its [CI overview](index.md#what-ci-runs) explains which checks run on GitHub.

## Verify the working tree

Use Python 3.11+ to run the repository helper, with uv 0.13.12 on PATH. uv downloads missing Python runtimes and dependencies; all CI runtimes must be available on your platform.

```sh
./scripts/release.py
```

The helper verifies the complete package and documentation release candidate:

1. Builds a local wheel and source archive and updates the comparison's evaluated ZeroSettings version and artifact metadata from that wheel, including unpublished versions.
2. Runs focused comparison probes for all recorded alternatives, the recorded ZeroSettings regression pairs, and the documentation and migration examples. ZeroSettings checks use the built local wheel.
3. Records successful observations, regenerates comparison pages, runs the strict DeltaDocs build, and validates site links, redirects, discovery files, and version metadata.
4. Runs the full CI Django matrix against isolated copies of the candidate. Python 3.12 also runs Ruff lint, formatting checks, ty, maintenance safety tests, and installed-wheel typing checks.

Every check must pass before preparation applies changes or publication stages, commits, tags, or pushes anything. A docs failure blocks publication. Ruff reports formatting and lint errors; fix the source and rerun the helper. It does not silently rewrite source formatting.

Check-only and preparation allow any branch, staged and unstaged changes, nonignored untracked files, and deletions. The helper copies current working bytes into independent snapshots without changing your index. Check-only generates comparisons and builds docs inside its disposable snapshot, leaving maintained files unchanged. Each worker has its own environment, cache, distributions, and persistent log. All matrix workers finish even when another fails. HEAD, index, or source changes during verification stop the operation.

Add `-v` / `--verbose` for commands and detailed runtime-labeled output. Checks download missing Python runtimes, dependencies, and the pinned comparison alternatives. Local candidate generation does not fetch the candidate version from PyPI. For focused development commands, see [Development](index.md#run-the-checks). The same check-only helper is documented under [complete candidate verification](index.md#verify-the-complete-candidate).

## Prepare a release

<!-- release:prepare:start -->
Choose the next stable version; these examples use `2.0.2`:

```sh
./scripts/release.py 2.0.2
```
<!-- release:prepare:end -->

Stable `X.Y.Z` versions (optional `v` prefix) are accepted, without leading zeros. Lower versions and existing local or remote tags are rejected. The examples show the next patch version; if you have already prepared an untagged version, use that same version when preparing again or publishing. Preparation needs origin access to check remote tags but makes no GitHub API calls.

Only after every check passes does preparation update `pyproject.toml`, `uv.lock`, the exported `VERSION` tuple, `deltadocs.toml`, and `docs/contributing/changelog.md`. It also updates the Compatibility release snapshot, marked release commands, comparison JSON, and generated comparison pages. Preparation and publication examples use the next patch version. Dependency pins, historical API references, app-version examples, earlier evidence records, and dated PyPI observations remain unchanged.

Review the resulting changes before publishing:

```sh
git status --short
git diff
```

Preparation leaves the generated files in your working tree without staging or committing them. Check-only runs leave maintained files unchanged. Build outputs remain inside disposable snapshots; logs remain in `temp/release-logs/`.

### Release notes

Existing nonempty notes for the requested version are preserved and used for the GitHub release. The helper recognizes plain, bracketed, and `v`-prefixed version headings, including headings with dates, and writes the prepared heading as `## X.Y.Z`.

When no notes exist, the helper uses Git commit subjects through HEAD since the nearest reachable stable release tag older than the requested version. Mechanical `version:`, `chore(release):`, and `release:` commits are excluded. An empty range produces a short placeholder; no git-cliff installation is required.

Uncommitted changes are tested but do not appear in generated notes. Commit user-facing changes before preparing notes if they should be listed. Keep new release-note entries undated and preserve historical notes.

## Publish a release

Publishing requires GitHub CLI authentication (`gh auth login`), Git push credentials, repository write access and access to read workflow runs, an origin URL on github.com, and a configured Git commit identity. Configure [trusted publishing](#configure-trusted-publishing) if it is not already set up.

<!-- release:publish:start -->
```sh
./scripts/release.py 2.0.2 --publish
```
<!-- release:publish:end -->

`--publish` authorizes publication without another prompt and reruns preparation and verification. It requires origin's primary branch, HEAD synchronized with that branch, and no unfinished Git operation. Before checks it verifies remote access, tags, GitHub authentication, write permissions, and existing releases including drafts.

After verification the helper:

1. Stages **all nonignored changes** and, when needed, commits them with the exact message `version: VERSION`.
2. Checks raw index/commit bytes against the validated candidate, rejecting filter or hook changes.
3. Creates an annotated `vVERSION` tag and atomically pushes the branch and tag without force.
4. Creates a stable GitHub Release with `--verify-tag`.

The [published-release workflow](https://github.com/aasmpro/django-zero-settings/blob/master/.github/workflows/publish.yml) runs the shared test workflow, then uploads the same verified wheel and source archive to PyPI. The helper's push also triggers the separate DeltaDocs workflow, which rebuilds and deploys the primary branch to GitHub Pages. The helper waits for both workflows for the published commit and reports success only when both succeed. It prints the run URLs; approve any existing environment gates in GitHub when needed. Waiting times out after one hour. A failed or timed-out workflow leaves the published release intact for inspection and recovery.

### Configure trusted publishing

The publish workflow expects a PyPI trusted publisher for owner `aasmpro`, repository `django-zero-settings`, workflow filename `publish.yml`, and environment `pypi`. Keep these values synchronized with `.github/workflows/publish.yml` if the repository moves. GitHub's `pypi` environment protections continue to apply.

The documentation workflow uses the `github-pages` environment and a Pages artifact. Configure the repository's Pages source as GitHub Actions before deploying through this workflow.

## Local comparison evidence

Release preparation evaluates the local candidate even while PyPI still reports an older release. It reads Python requirements, Django dependencies, and license metadata from the built wheel. Successful probe and regression observations receive new evidence records; historical records and source references remain available unchanged. The comparison records the candidate wheel's SHA256 and intended release-tag URLs, without claiming that the tag or package has already been published.

Feature descriptions, strengths, limitations, and assessments remain maintained review input in `docs/comparisons/comparison.json`. Edit them alongside feature changes before running the helper. See [comparison maintenance](index.md#maintain-comparisons) for focused rendering, probe, and published-metadata commands. Automated probes establish only their documented assertions; they cannot discover every feature or replace a human review. The helper preserves the human `reviewed_on` date and states this distinction on the generated comparison page.

For example, preparing local 2.0.1 while PyPI still has 2.0.0 evaluates 2.0.1 and records its wheel hash and successful checks. The dated latest-published observation can still say 2.0.0.

The evaluated version and the latest published version are separate facts. Preparation updates the evaluated version to the local candidate while preserving dated PyPI release observations. After publication, optionally refresh those public metadata observations:

<!-- release:comparison:start -->
```sh
./scripts/docs.py comparison refresh --version 2.0.1
```
<!-- release:comparison:end -->

Review `temp/comparison.generated.json` before copying it into the maintained JSON. This optional PyPI refresh is not a prerequisite for releasing. Use `./scripts/docs.py comparison render` after accepting a standalone metadata update.

## Test a built distribution

For a focused artifact check outside the complete release workflow, build both the wheel and source archive under `temp/`. The following run installs the wheel with Python 3.12 and the latest Django 5.2 patch.

```sh
mkdir -p temp
artifact_dir=$(mktemp -d "$PWD/temp/distributions.XXXXXX")
uv build --no-sources --out-dir "$artifact_dir"
DJANGO_SETTINGS_MODULE=settings uv run --directory tests --isolated --no-project \
    --python 3.12 --with "$artifact_dir"/*.whl --with 'Django>=5.2,<5.3' \
    python check_installation.py test
```

The installation check confirms the imported module comes from the installed distribution. It also checks the version exports, dependency metadata, `py.typed` marker, and a settings lookup before it runs the Django suite. See [check_installation.py](https://github.com/aasmpro/django-zero-settings/blob/master/tests/check_installation.py).

To check that the source archive installs, substitute the archive for the wheel and run the installation check without the `test` argument. This example uses Python 3.8 and the final compatible Django 2.2 patch.

```sh
DJANGO_SETTINGS_MODULE=settings uv run --directory tests --isolated --no-project \
    --python 3.8 --with "$artifact_dir"/*.tar.gz --with 'Django>=2.2.8,<2.3' \
    python check_installation.py
```

## Recover from a failure

Full logs and release notes are kept under `temp/release-logs/<timestamp>/`, outside disposable snapshots. Failures report the stage and log path. The helper never resets changes, removes tags, or force-pushes. Failed publication can leave version edits, staging, a commit, or a tag locally; inspect them before continuing. A lost network response can mean a remote action already succeeded.

The failure output prints concrete recovery commands using the requested version and saved notes. First inspect `git status`, the release commit, `git ls-remote origin`, and `gh release view vVERSION --repo OWNER/REPO`.

| State | Recovery |
| --- | --- |
| Validated commit and tag exist locally but are absent remotely | Retry the printed atomic push. |
| Remote tag points to the validated commit and no GitHub Release exists | Retry the printed `gh release create ... --verify-tag --notes-file ...` command. |
| GitHub Release already exists | Inspect both printed workflow URLs. If a workflow failed, fix its cause and rerun it through GitHub Actions. If approval is pending, approve the existing environment gate. |
| Branch protection rejects publication | Resolve it through the repository's normal process. |

Do not rerun preparation against an already-created release tag, move tags, or overwrite concurrent remote work.
