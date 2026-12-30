#!/usr/bin/env -S uv run --locked python
"""Repository-local release helper. Requires Python 3.11+ and uv."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shlex
import stat
import subprocess
import tempfile
import time
import tomllib

from _tools import comparison_local

VERSION = re.compile(r"v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")
VERSION_FILES = (
    "pyproject.toml",
    "uv.lock",
    "zero_settings/__init__.py",
    "deltadocs.toml",
    "docs/contributing/changelog.md",
    "docs/usage/compatibility.md",
    "docs/contributing/releases.md",
)
COMPARISON_FILES = (
    "docs/comparisons/comparison.json",
    *(
        f"docs/comparisons/{name}.md"
        for name in ("index", "configuration", "lifecycle", "development", "project-details")
    ),
)


def version(value):
    match = VERSION.fullmatch(value)
    if not match:
        raise ValueError(f"Invalid stable semantic version: {value}")
    return tuple(map(int, match.groups()))


class Runner:
    def __init__(self, log, verbose=False, label="main"):
        self.log, self.verbose, self.label = log, verbose, label

    def run(self, args, cwd, *, env=None, ok=(0,)):
        args = list(map(str, args))
        with self.log.open("a") as log:
            log.write(f"[{self.label}] {shlex.join(args)}\n")
            log.flush()
            result = subprocess.run(
                args,
                cwd=cwd,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            output = result.stdout.decode(errors="replace")
            error = result.stderr.decode(errors="replace")
            log.write(output + error)
        if self.verbose:
            print(f"[{self.label}] {shlex.join(args)}\n{output}{error}", flush=True)
        if result.returncode not in ok:
            raise RuntimeError(f"{self.label}: {shlex.join(args)} failed; log: {self.log}")
        return output

    def git(self, root, *args):
        return self.run(["git", *args], root).strip()


def capture(root, run):
    """Raw working bytes and modes, including tracked deletions and new files."""
    names = run.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], root)
    files = {}
    for name in set(names.rstrip("\0").split("\0")) - {""}:
        path = root / name
        if path.is_symlink():
            files[name] = ("120000", os.fsencode(os.readlink(path)))
        elif path.is_file():
            files[name] = (
                "100755" if path.stat().st_mode & stat.S_IXUSR else "100644",
                path.read_bytes(),
            )
        elif path.exists():
            raise RuntimeError(f"Unsupported tracked path (submodule?): {name}")
    return files


def materialize(files, destination):
    destination.mkdir(parents=True, exist_ok=True)
    for name, (mode, content) in files.items():
        path = destination / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if mode == "120000":
            # External symlinks would defeat snapshot isolation.
            target = Path(os.fsdecode(content))
            if target.is_absolute() or not (path.parent / target).resolve().is_relative_to(
                destination.resolve()
            ):
                raise RuntimeError(f"Symlink escapes snapshot: {name}")
            path.symlink_to(target)
        else:
            path.write_bytes(content)
            path.chmod(0o755 if mode == "100755" else 0o644)


def fingerprint(root, run):
    index = Path(run.git(root, "rev-parse", "--git-path", "index"))
    if not index.is_absolute():
        index = root / index
    return run.git(root, "rev-parse", "HEAD"), index.read_bytes(), capture(root, run)


def assert_unchanged(root, run, original):
    if fingerprint(root, run) != original:
        raise RuntimeError(
            "HEAD, index, or source changed during verification; refusing to continue"
        )


def update_release_docs(candidate, requested):
    """Update explicitly managed references, preserving examples and dated evidence."""
    major, minor, patch = version(requested)
    following = f"{major}.{minor}.{patch + 1}"
    sections = {
        "docs/usage/compatibility.md": {"current": requested},
        "docs/contributing/releases.md": {
            "prepare": following,
            "publish": following,
            "comparison": requested,
        },
    }
    for filename, replacements in sections.items():
        path = candidate / filename
        text = path.read_text()
        for name, value in replacements.items():
            pattern = re.compile(
                rf"(<!-- release:{name}:start -->\n)(.*?)(<!-- release:{name}:end -->)",
                re.S,
            )
            if len(pattern.findall(text)) != 1:
                raise RuntimeError(f"Expected one release:{name} section in {filename}")
            match = pattern.search(text)
            content, count = re.subn(r"(?<![\d.])\d+\.\d+\.\d+(?!\d|\.\d)", value, match[2])
            if not count:
                raise RuntimeError(f"Expected a version in release:{name} section in {filename}")
            text = text[: match.start(2)] + content + text[match.end(2) :]
        path.write_text(text)


def prepare(root, candidate, requested, run):
    current = tomllib.loads((candidate / "pyproject.toml").read_text())["project"]["version"]
    if version(requested) < version(current):
        raise ValueError(f"Cannot lower {current} to {requested}")
    for filename in ("pyproject.toml", "uv.lock"):
        path = candidate / filename
        text = path.read_text()
        if filename == "pyproject.toml":
            pattern = r'(?m)^(version = )"[^"\n]+"'
            text, count = re.subn(pattern, rf'\g<1>"{requested}"', text, count=1)
        else:
            pattern = r'(\[\[package\]\]\nname = "django-zero-settings"\nversion = )"[^"\n]+"'
            text, count = re.subn(pattern, rf'\g<1>"{requested}"', text)
        if count != 1:
            raise RuntimeError(f"Expected exactly one package version in {filename}")
        path.write_text(text)
    path = candidate / "zero_settings/__init__.py"
    text, count = re.subn(
        r"VERSION = VersionInfo\(\d+, \d+, \d+\)",
        "VERSION = VersionInfo({})".format(", ".join(map(str, version(requested)))),
        path.read_text(),
    )
    if count != 1:
        raise RuntimeError("Expected one VERSION tuple")
    path.write_text(text)
    path = candidate / "deltadocs.toml"
    text, count = re.subn(
        r'(?m)^(\[extra\.software\]\n(?:[^\[\n]*\n)*?version = )"[^"\n]+"',
        rf'\g<1>"{requested}"',
        path.read_text(),
    )
    if count != 1:
        raise RuntimeError("Expected one extra.software.version in deltadocs.toml")
    path.write_text(text)
    update_release_docs(candidate, requested)
    tags = run.git(root, "tag", "--merged", "HEAD").splitlines()
    tags = [tag for tag in tags if VERSION.fullmatch(tag) and version(tag) < version(requested)]
    preceding = (
        min(tags, key=lambda tag: int(run.git(root, "rev-list", "--count", f"{tag}..HEAD")))
        if tags
        else None
    )
    history = run.git(root, "log", "--format=%s", f"{preceding}..HEAD" if preceding else "HEAD")
    subjects = [
        s
        for s in history.splitlines()
        if not re.match(r"(?:version:|chore\(release\):|release:)", s)
    ]
    notes = "\n".join(f"- {s}" for s in subjects) or "Release metadata update."
    heading = f"## {requested}\n\n{notes}\n\n"
    path = candidate / "docs/contributing/changelog.md"
    text = path.read_text()
    section = re.compile(
        rf"(?ms)^## \[?v?{re.escape(requested)}\]?(?=[\s-]|$)[^\n]*\n(.*?)(?=^## |\Z)"
    )
    existing = section.search(text)
    if existing and existing[1].strip():
        notes = existing[1].strip()
        heading = f"## {requested}\n\n{notes}\n\n"
    text = section.sub("", text)
    first = re.search(r"(?m)^## ", text)
    offset = first.start() if first else len(text.rstrip()) + 2
    if not first:
        text = text.rstrip() + "\n\n"
    path.write_text(text[:offset] + heading + text[offset:])
    return notes


def matrix(candidate):
    """Read the existing CI include matrix, failing closed on unknown structure."""
    text = (candidate / ".github/workflows/tests.yml").read_text()
    section = text.split("        include:\n", 1)[1].split("    env:\n", 1)[0]
    rows = []
    for block in section.split("          - python: ")[1:]:
        runtime = json.loads(block.splitlines()[0])
        requirements = re.findall(r'^              - "([^"]+)"$', block, re.M)
        source = re.search(r'^            source-django: "([^"]+)"$', block, re.M)
        if not requirements:
            raise RuntimeError("CI matrix has no Django requirements")
        rows.append((runtime, requirements, source[1] if source else None))
    if not rows:
        raise RuntimeError("Cannot read CI runtime matrix")
    return rows


def worker(files, base, logs, row, verbose):
    runtime, requirements, source = row
    root = base / runtime
    materialize(files, root)
    run = Runner(logs / f"python-{runtime}.log", verbose, runtime)
    env = dict(
        os.environ,
        UV_PROJECT_ENVIRONMENT=str(root / ".venv"),
        UV_CACHE_DIR=str(root / ".uv-cache"),
        DJANGO_SETTINGS_MODULE="settings",
    )
    env.pop("PYTHONPATH", None)
    env.pop("VIRTUAL_ENV", None)

    def command(args, cwd=root, ok=(0,)):
        return run.run(args, cwd, env=env, ok=ok)

    print(f"[Python {runtime}] verifying (log: {run.log})", flush=True)
    command(["uv", "build", "--python", runtime, "--no-sources"])
    wheel = next((root / "dist").glob("*.whl"))
    archive = next((root / "dist").glob("*.tar.gz"))
    failures = []
    for requirement in requirements:
        try:
            command(
                [
                    "uv",
                    "run",
                    "--isolated",
                    "--no-project",
                    "--python",
                    runtime,
                    "--with",
                    wheel,
                    "--with",
                    requirement,
                    "python",
                    "check_installation.py",
                    "test",
                ],
                root / "tests",
            )
        except RuntimeError as error:
            failures.append(str(error))
    if source:
        try:
            command(
                [
                    "uv",
                    "run",
                    "--isolated",
                    "--no-project",
                    "--python",
                    runtime,
                    "--with",
                    archive,
                    "--with",
                    source,
                    "python",
                    "check_installation.py",
                ],
                root / "tests",
            )
        except RuntimeError as error:
            failures.append(str(error))
    if runtime == "3.12":
        command(["uv", "sync", "--locked", "--python", runtime])
        for args in (
            ["ruff", "check", "zero_settings", "tests", "scripts"],
            ["ruff", "format", "--check", "zero_settings", "tests", "scripts"],
            ["ty", "check"],
            ["python", "-m", "unittest", "discover", "-s", "scripts/tests", "-t", "scripts"],
        ):
            command(["uv", "run", "--locked", *args])
        consumer = base / f"consumer-{runtime}"
        consumer.mkdir()
        # Stop ty's project discovery at the consumer, rather than inheriting
        # the checkout's source search paths through the repository-root temp/.
        (consumer / "pyproject.toml").write_text(
            '[project]\nname = "release-consumer"\nversion = "0.0.0"\n'
            'requires-python = ">=3.8"\n\n[tool.ty]\n'
        )
        command(["uv", "venv", "--python", runtime, consumer / ".venv"])
        command(["uv", "pip", "install", "--python", consumer / ".venv/bin/python", wheel])
        ty = root / ".venv/bin/ty"
        for name, value in (("valid", "True"), ("invalid", '"yes"')):
            (consumer / f"{name}.py").write_text(
                f"from zero_settings import ZeroSettings\nZeroSettings(strict={value}, lazy={value})\n"
            )
            output = command(
                [ty, "check", "--python", ".venv", "--python-version", "3.8", f"{name}.py"],
                consumer,
                (0,) if name == "valid" else (1,),
            )
            if name == "invalid" and "invalid-argument-type" not in output:
                raise RuntimeError("Expected installed wheel type diagnostic")
            if name == "invalid" and "/site-packages/zero_settings/" not in output.replace(
                "\\", "/"
            ):
                raise RuntimeError("Type diagnostic did not resolve the installed wheel")
    if failures:
        raise RuntimeError("\n".join(failures))
    print(f"[Python {runtime}] passed", flush=True)


def verify_comparison(candidate, logs, verbose):
    """Generate and validate the local comparison and final documentation snapshot."""
    run = Runner(logs / "comparison.log", verbose, "comparison")
    env = dict(
        os.environ,
        UV_PROJECT_ENVIRONMENT=str(candidate / ".venv"),
        UV_CACHE_DIR=str(candidate / ".uv-cache"),
    )
    for key in ("PYTHONPATH", "VIRTUAL_ENV", "DJANGO_SETTINGS_MODULE"):
        env.pop(key, None)

    def command(args):
        return run.run(args, candidate, env=env)

    print(f"[docs] generating local comparison and checking docs (log: {run.log})", flush=True)
    command(["uv", "sync", "--locked", "--python", "3.12"])
    command(["uv", "build", "--python", "3.12", "--no-sources"])
    wheel = next((candidate / "dist").glob("*.whl"))
    comparison_local.prepare(candidate, wheel)
    probes = candidate / "temp/comparison-probes.json"
    pairs = candidate / "temp/comparison-matrix.json"
    cli = ["uv", "run", "--locked", "python", "scripts/docs.py"]
    command([*cli, "comparison", "verify", "--package", wheel, "--report", probes])
    command([*cli, "comparison", "verify", "--zero-matrix", "--package", wheel, "--report", pairs])
    comparison_local.record(candidate, probes, pairs)
    command([*cli, "comparison", "render"])
    command([*cli, "comparison", "render", "--check"])
    command([*cli, "examples", "--package", wheel])
    command(["uv", "run", "--locked", "deltadocs", "build", "--strict"])
    command([*cli, "check"])
    print("[docs] comparison, examples, strict build and site checks passed", flush=True)
    return {
        name: (
            "100755" if (candidate / name).stat().st_mode & stat.S_IXUSR else "100644",
            (candidate / name).read_bytes(),
        )
        for name in COMPARISON_FILES
    }


def verify(files, candidate, temporary, logs, verbose):
    files.update(verify_comparison(candidate, logs, verbose) or {})
    failures = []
    rows = matrix(candidate)
    with ThreadPoolExecutor(max_workers=len(rows)) as pool:
        futures = [
            pool.submit(worker, files, temporary / "workers", logs, row, verbose) for row in rows
        ]
        for future in as_completed(futures):
            try:
                future.result()
            except Exception as error:
                failures.append(str(error))
    if failures:
        raise RuntimeError("Verification failed:\n" + "\n".join(failures))


def remote_tags(root, run, requested):
    refs = run.git(root, "ls-remote", "--tags", "origin")
    for line in refs.splitlines():
        tag = line.split("\t")[-1].removeprefix("refs/tags/").removesuffix("^{}")
        if VERSION.fullmatch(tag) and version(tag) == version(requested):
            raise RuntimeError(f"Remote tag collision: {tag}")


def preflight(root, run, requested):
    for operation in (
        "MERGE_HEAD",
        "CHERRY_PICK_HEAD",
        "REVERT_HEAD",
        "rebase-merge",
        "rebase-apply",
        "sequencer",
        "BISECT_LOG",
    ):
        path = Path(run.git(root, "rev-parse", "--git-path", operation))
        if (root / path).exists():
            raise RuntimeError(f"Unfinished Git operation: {operation}")
    remote = run.git(root, "ls-remote", "--symref", "origin", "HEAD")
    match = re.search(r"ref: refs/heads/(.+)\tHEAD", remote)
    if not match:
        raise RuntimeError("Cannot discover origin primary branch")
    branch = match[1]
    if run.git(root, "symbolic-ref", "--short", "HEAD") != branch:
        raise RuntimeError(f"Publication requires primary branch {branch}")
    remote_head = run.git(root, "ls-remote", "origin", f"refs/heads/{branch}").split()[0]
    if remote_head != run.git(root, "rev-parse", "HEAD"):
        raise RuntimeError("Local HEAD and origin primary branch must match")
    remote_tags(root, run, requested)
    url = run.git(root, "remote", "get-url", "origin")
    match = re.fullmatch(
        r"(?:https://github.com/|git@github.com:|ssh://git@github.com/)([^/]+/[^/]+?)(?:\.git)?",
        url,
    )
    if not match:
        raise RuntimeError("origin must identify a GitHub repository")
    repo = match[1]
    run.run(["gh", "auth", "status", "--hostname", "github.com"], root)
    info = json.loads(run.run(["gh", "api", f"repos/{repo}"], root))
    if not info.get("permissions", {}).get("push"):
        raise RuntimeError("GitHub repository write access required")
    releases = json.loads(
        run.run(["gh", "api", "--paginate", "--slurp", f"repos/{repo}/releases?per_page=100"], root)
    )
    for page in releases:
        for release in page:
            tag = release["tag_name"]
            if VERSION.fullmatch(tag) and version(tag) == version(requested):
                raise RuntimeError(f"GitHub release/draft already exists: {tag}")
    return branch, repo


def verify_tree(root, run, files, ref):
    entries = run.run(["git", "ls-tree", "-rz", ref], root)
    actual = {}
    for entry in entries.rstrip("\0").split("\0"):
        if not entry:
            continue
        metadata, name = entry.split("\t", 1)
        mode, kind, oid = metadata.split()
        expected = files.get(name)
        if kind != "blob" or expected is None:
            raise RuntimeError(f"Unexpected committed path: {name}")
        # hash-object without --path does not apply clean filters.
        temporary = root / "temp"
        temporary.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=temporary) as directory:
            path = Path(directory) / "blob"
            path.write_bytes(expected[1])
            wanted = run.git(root, "hash-object", "--no-filters", str(path))
        actual[name] = (mode, oid)
        if (mode, oid) != (expected[0], wanted):
            raise RuntimeError(f"Committed/index bytes differ from validated candidate: {name}")
    if set(actual) != set(files):
        raise RuntimeError("Committed/index paths differ from validated candidate")


def publish(root, run, files, requested, branch, repo, notes_path):
    tag = f"v{requested}"
    run.git(root, "add", "--all")
    verify_tree(root, run, files, run.git(root, "write-tree"))
    before = run.git(root, "rev-parse", "HEAD")
    if run.git(root, "write-tree") != run.git(root, "rev-parse", "HEAD^{tree}"):
        run.git(root, "commit", "-m", f"version: {requested}")
        if run.git(root, "log", "-1", "--format=%B") != f"version: {requested}":
            raise RuntimeError("Hook changed release commit message")
        if run.git(root, "rev-parse", "HEAD^") != before:
            raise RuntimeError("Unexpected release commit parent")
    verify_tree(root, run, files, "HEAD")
    if capture(root, run) != files or run.git(root, "write-tree") != run.git(
        root, "rev-parse", "HEAD^{tree}"
    ):
        raise RuntimeError("Hook or concurrent edit changed validated files/index")
    committed = run.git(root, "rev-parse", "HEAD")
    run.git(root, "tag", "-a", tag, "-m", tag, committed)
    if run.git(root, "rev-parse", "HEAD") != committed or capture(root, run) != files:
        raise RuntimeError("HEAD or source changed before push; commit and tag preserved")
    run.git(
        root,
        "push",
        "--atomic",
        "origin",
        f"{committed}:refs/heads/{branch}",
        f"refs/tags/{tag}:refs/tags/{tag}",
    )
    run.run(
        [
            "gh",
            "release",
            "create",
            tag,
            "--repo",
            repo,
            "--verify-tag",
            "--title",
            tag,
            "--notes-file",
            notes_path,
            "--latest",
        ],
        root,
    )
    return committed


def wait_for_publication(root, run, repo, revision, *, timeout=3600):
    """Observe both workflows for the exact published commit, without retrying writes."""
    pending = {"publish.yml": "release", "deltadocs.yml": "push"}
    deadline = time.monotonic() + timeout
    announced = set()
    while pending:
        for workflow, event in list(pending.items()):
            runs = json.loads(
                run.run(
                    [
                        "gh",
                        "run",
                        "list",
                        "--repo",
                        repo,
                        "--workflow",
                        workflow,
                        "--commit",
                        revision,
                        "--event",
                        event,
                        "--limit",
                        "20",
                        "--json",
                        "databaseId,status,conclusion,url,headSha,event",
                    ],
                    root,
                )
            )
            matches = [r for r in runs if r["headSha"] == revision and r["event"] == event]
            if not matches:
                continue
            observed = matches[0]
            if workflow not in announced:
                print(f"[publication] Waiting for {workflow}: {observed['url']}", flush=True)
                announced.add(workflow)
            if observed["status"] != "completed":
                continue
            if observed["conclusion"] != "success":
                raise RuntimeError(
                    f"{workflow} {observed['conclusion']}: {observed['url']}; "
                    "the release already exists. Inspect or rerun the workflow; do not recreate the tag."
                )
            print(f"[publication] {workflow} succeeded: {observed['url']}", flush=True)
            del pending[workflow]
        if pending:
            if time.monotonic() >= deadline:
                raise RuntimeError(
                    "Timed out waiting for " + ", ".join(pending) + "; release already exists. "
                    "Inspect GitHub Actions, including any pending environment approvals."
                )
            time.sleep(10)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", nargs="?")
    parser.add_argument("-p", "--publish", action="store_true")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args(argv)
    if args.publish and not args.version:
        parser.error("--publish requires VERSION")
    requested = None
    if args.version:
        try:
            requested = ".".join(map(str, version(args.version)))
        except ValueError as error:
            parser.error(str(error))
    root = Path(__file__).resolve().parents[1]
    logs = root / "temp" / "release-logs" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    logs.mkdir(parents=True)
    run = Runner(logs / "main.log", args.verbose)
    stage = "preflight"
    recovery = None
    print(f"[release] Logs: {logs}", flush=True)
    try:
        original = fingerprint(root, run)
        if requested:
            current = tomllib.loads((root / "pyproject.toml").read_text())["project"]["version"]
            if version(requested) < version(current):
                raise ValueError(f"Cannot lower {current} to {requested}")
            for tag in run.git(root, "tag").splitlines():
                if VERSION.fullmatch(tag) and version(tag) == version(requested):
                    raise RuntimeError(f"Local tag collision: {tag}")
            remote_tags(root, run, requested)
        publication = preflight(root, run, requested) if args.publish else None
        with tempfile.TemporaryDirectory(
            prefix="zero-settings-release-", dir=root / "temp"
        ) as directory:
            temporary = Path(directory)
            candidate = temporary / "candidate"
            materialize(original[2], candidate)
            stage = "candidate preparation"
            notes = prepare(root, candidate, requested, run) if requested else None
            files = dict(original[2])
            if requested:
                for name in VERSION_FILES:
                    files[name] = (files[name][0], (candidate / name).read_bytes())
                print(
                    "[notes] Only committed history through HEAD is included; working changes are tested but absent from notes.",
                    flush=True,
                )
            stage = "verification"
            verify(files, candidate, temporary, logs, args.verbose)
            assert_unchanged(root, run, original)
            if requested:
                stage = "apply candidate"
                # No Git index mutations in preparation mode.
                for name in (*VERSION_FILES, *COMPARISON_FILES):
                    (root / name).write_bytes(files[name][1])
            if publication:
                branch, repo = publication
                notes_path = logs / f"v{requested}-notes.md"
                notes_path.write_text(notes + "\n")
                recovery = (branch, repo, notes_path)
                stage = "publication preflight recheck"
                preflight(root, run, requested)
                if capture(root, run) != files:
                    raise RuntimeError("Source changed before publication")
                stage = "publication"
                revision = publish(root, run, files, requested, branch, repo, notes_path)
                stage = "publication workflows"
                wait_for_publication(root, run, repo, revision)
        print(
            f"[release] {'Published' if args.publish else 'Prepared' if requested else 'Verified'} successfully. Logs: {logs}"
        )
        return 0
    except (Exception, KeyboardInterrupt) as error:
        print(f"[release] FAILED at {stage}: {error}\n[release] Logs: {logs}")
        if recovery:
            branch, repo, notes_path = recovery
            tag = f"v{requested}"
            print(
                "Local commits/tags are preserved. Inspect local and remote state before retrying:\n"
                f"  git status --short\n  git log -1\n  git ls-remote origin refs/heads/{branch} refs/tags/{tag} 'refs/tags/{tag}^{{}}'\n"
                f"  gh release view {tag} --repo {repo}\n"
                "If the validated local commit/tag exist and are missing remotely:\n"
                f"  git push --atomic origin HEAD:refs/heads/{branch} refs/tags/{tag}:refs/tags/{tag}\n"
                "If the remote tag points to the validated commit and no release exists:\n"
                f"  gh release create {tag} --repo {repo} --verify-tag --title {tag} --notes-file {shlex.quote(str(notes_path))} --latest\n"
                "A lost response may mean the push or release succeeded. Inspect first; never move tags or force-push."
            )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
