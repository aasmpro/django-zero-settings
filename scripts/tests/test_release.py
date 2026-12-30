"""Safety tests use disposable Git repositories; GitHub is always mocked."""

from pathlib import Path
import tempfile
import threading
import io
import contextlib
import json
import unittest
from unittest.mock import patch

import release


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        temporary = Path(__file__).resolve().parents[2] / "temp"
        temporary.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=temporary)
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "repo"
        self.root.mkdir()
        self.run = release.Runner(self.base / "commands.log")
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.org")
        (self.root / "file").write_text("original\n")
        (self.root / ".gitignore").write_text("/temp/\n")
        self.git("add", ".")
        self.git("commit", "-m", "feat: original")

    def git(self, *args):
        return self.run.git(self.root, *args)

    def remote(self):
        remote = self.base / "remote.git"
        self.run.run(["git", "init", "--bare", remote], self.base)
        self.git("remote", "add", "origin", str(remote))
        self.git("push", "origin", "main")
        return remote

    def test_versions(self):
        for value in ("1.2.3", "v0.0.0", "12.0.100"):
            release.version(value)
        for value in ("01.2.3", "1.2", "1.2.3rc1", "1.2.3+local", "1.2.3\n", "-1.0.0"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                release.version(value)

    def test_snapshot_isolation_and_source_change(self):
        (self.root / "file").write_text("staged")
        self.git("add", "file")
        (self.root / "file").write_text("unstaged")
        (self.root / "new").write_text("untracked")
        (self.root / ".gitignore").write_text("ignored\n")
        (self.root / "ignored").write_text("secret")
        original = release.fingerprint(self.root, self.run)
        snapshot = self.base / "snapshot"
        release.materialize(original[2], snapshot)
        self.assertEqual((snapshot / "file").read_text(), "unstaged")
        self.assertTrue((snapshot / "new").exists())
        self.assertFalse((snapshot / "ignored").exists())
        (snapshot / "file").write_text("changed")
        release.assert_unchanged(self.root, self.run, original)
        (self.root / "file").unlink()
        self.assertNotIn("file", release.capture(self.root, self.run))
        with self.assertRaisesRegex(RuntimeError, "changed"):
            release.assert_unchanged(self.root, self.run, original)

    def test_parallel_collects_failures(self):
        barrier = threading.Barrier(3, timeout=5)
        finished = []

        def worker(*args):
            barrier.wait()
            finished.append(args[3][0])
            raise RuntimeError("expected failure")

        before = release.fingerprint(self.root, self.run)
        with patch.object(
            release, "matrix", return_value=[("a", [], None), ("b", [], None), ("c", [], None)]
        ), patch.object(release, "worker", side_effect=worker), patch.object(
            release, "verify_comparison"
        ):
            with self.assertRaisesRegex(RuntimeError, "expected failure"):
                release.verify(before[2], self.root, self.base, self.base, False)
        self.assertEqual(len(finished), 3)
        release.assert_unchanged(self.root, self.run, before)

    def comparison_fixture(self, evaluated):
        self.fixtures()
        path = self.root / "docs/comparisons/comparison.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"solutions": [{"id": "zero", "version": evaluated}]}))

    def test_documentation_pipeline_uses_local_wheel_and_gates_all_steps(self):
        self.fixtures()
        for name in release.COMPARISON_FILES:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("generated")
        dist = self.root / "dist"
        dist.mkdir()
        wheel = dist / "candidate.whl"
        wheel.write_bytes(b"wheel")
        with patch.object(release.Runner, "run", return_value="") as command, patch.object(
            release.comparison_local, "prepare"
        ) as prepare, patch.object(release.comparison_local, "record") as record:
            generated = release.verify_comparison(self.root, self.base, False)
        prepare.assert_called_once_with(self.root, wheel)
        record.assert_called_once()
        commands = [list(map(str, call.args[0])) for call in command.call_args_list]
        self.assertIn("--report", commands[2])
        self.assertIn(str(wheel), commands[2])
        self.assertIn("--zero-matrix", commands[3])
        self.assertEqual(commands[-2][-3:], ["deltadocs", "build", "--strict"])
        self.assertEqual(commands[-1][-2:], ["scripts/docs.py", "check"])
        self.assertIn("examples", commands[-3])
        self.assertIn(str(wheel), commands[-3])
        self.assertEqual(set(generated), set(release.COMPARISON_FILES))
        for call in command.call_args_list:
            self.assertEqual(call.args[1], self.root)
            self.assertNotIn("PYTHONPATH", call.kwargs["env"])

    def test_docs_build_failure_prevents_matrix_and_source_mutation(self):
        self.fixtures()
        dist = self.root / "dist"
        dist.mkdir()
        (dist / "candidate.whl").write_bytes(b"wheel")
        original = release.fingerprint(self.root, self.run)

        def fail_build(args, *rest, **kwargs):
            if "deltadocs" in args:
                raise RuntimeError("strict docs build failed")
            return ""

        with patch.object(release.Runner, "run", side_effect=fail_build), patch.object(
            release.comparison_local, "prepare"
        ), patch.object(release.comparison_local, "record"), patch.object(
            release, "matrix"
        ) as matrix:
            with self.assertRaisesRegex(RuntimeError, "strict docs build failed"):
                release.verify(dict(original[2]), self.root, self.base, self.base, False)
        matrix.assert_not_called()
        release.assert_unchanged(self.root, self.run, original)

    def test_stale_comparison_stops_verification_before_matrix(self):
        original = release.fingerprint(self.root, self.run)
        with patch.object(
            release.Runner, "run", side_effect=RuntimeError("comparison is stale")
        ), patch.object(release, "matrix") as matrix:
            with self.assertRaisesRegex(RuntimeError, "comparison is stale"):
                release.verify(original[2], self.root, self.base, self.base, False)
        matrix.assert_not_called()
        release.assert_unchanged(self.root, self.run, original)

    def test_remote_collision(self):
        self.remote()
        self.git("tag", "1.2.3")
        self.git("push", "origin", "1.2.3")
        self.git("tag", "-d", "1.2.3")
        with self.assertRaisesRegex(RuntimeError, "Remote tag collision"):
            release.remote_tags(self.root, self.run, "1.2.3")

    def test_prepare_preserves_dependencies_history_and_replaces_section(self):
        self.fixtures()
        original_lock = (self.root / "uv.lock").read_text()
        notes = release.prepare(self.root, self.root, "1.0.2", self.run)
        self.assertEqual(notes, "Old draft.")
        release.prepare(self.root, self.root, "1.0.2", self.run)
        self.assertEqual(
            (self.root / "docs/contributing/changelog.md").read_text().count("## 1.0.2"), 1
        )
        self.assertIn("## 1.0.2\n", (self.root / "docs/contributing/changelog.md").read_text())
        self.assertIn("## 0.1.13", (self.root / "docs/contributing/changelog.md").read_text())
        self.assertEqual(
            original_lock.replace(
                'name = "django-zero-settings"\nversion = "1.0.1"',
                'name = "django-zero-settings"\nversion = "1.0.2"',
            ),
            (self.root / "uv.lock").read_text(),
        )
        with self.assertRaises(ValueError):
            release.prepare(self.root, self.root, "1.0.0", self.run)

    def test_prepare_preserves_notes_for_supported_changelog_headings(self):
        for heading in (
            "## 1.0.2",
            "## [1.0.2]",
            "## v1.0.2",
            "## [v1.0.2]",
            "## v1.0.2 - 2000-01-01",
            "## [v1.0.2] - 2000-01-01",
        ):
            with self.subTest(heading=heading):
                self.fixtures()
                path = self.root / "docs/contributing/changelog.md"
                notes = "### Added\n\n- Keep these curated notes."
                other_sections = (
                    "## v1.0.20\n\nOther version notes.\n\n"
                    "## 0.1.13 - 1999-01-01\n\nHistorical notes.\n"
                )
                path.write_text(f"# Changelog\n\n{heading}\n\n{notes}\n\n{other_sections}")

                self.assertEqual(release.prepare(self.root, self.root, "1.0.2", self.run), notes)
                prepared = path.read_text()
                self.assertEqual(
                    prepared, f"# Changelog\n\n## 1.0.2\n\n{notes}\n\n{other_sections}"
                )
                self.assertEqual(release.prepare(self.root, self.root, "1.0.2", self.run), notes)
                self.assertEqual(path.read_text(), prepared)

    def test_prepare_updates_documentation_version_and_preserves_configuration(self):
        self.fixtures()
        path = self.root / "deltadocs.toml"
        original = path.read_text()
        for requested in ("1.0.2", "1.0.2", "2.0.0"):
            with self.subTest(version=requested):
                release.prepare(self.root, self.root, requested, self.run)
                expected = original.replace(
                    '[extra.software]\nversion = "1.0.1"',
                    f'[extra.software]\nversion = "{requested}"',
                )
                self.assertEqual(path.read_text(), expected)
        self.assertIn("deltadocs.toml", release.VERSION_FILES)

    def test_prepare_updates_release_docs_and_preserves_historical_references(self):
        self.fixtures()
        repository = Path(__file__).resolve().parents[2]
        names = ("docs/usage/compatibility.md", "docs/contributing/releases.md")
        for name in names:
            (self.root / name).write_bytes((repository / name).read_bytes())
        history = "\nHistorical API: v2.0.0; app version: 2.4.0; evaluated: 2.0.0.\n"
        for name in names:
            with (self.root / name).open("a") as target:
                target.write(history)
        for requested, following in (("2.0.1", "2.0.2"), ("2.0.1", "2.0.2"), ("3.0.9", "3.0.10")):
            with self.subTest(version=requested):
                release.prepare(self.root, self.root, requested, self.run)
                compatibility = (self.root / names[0]).read_text()
                commands = (self.root / names[1]).read_text()
                self.assertIn(f"**{requested} class API**", compatibility)
                self.assertIn(
                    f"[v{requested} source](https://github.com/aasmpro/django-zero-settings/tree/v{requested})",
                    compatibility,
                )
                self.assertIn(f"examples use `{following}`", commands)
                self.assertIn(f"./scripts/release.py {following}\n", commands)
                self.assertIn(f"./scripts/release.py {following} --publish", commands)
                self.assertIn(f"scripts/docs.py comparison refresh --version {requested}", commands)
                for name in names:
                    self.assertTrue((self.root / name).read_text().endswith(history))
                    self.assertIn(name, release.VERSION_FILES)

    def test_release_docs_reject_missing_duplicate_or_empty_managed_sections(self):
        for name, section in (
            ("docs/usage/compatibility.md", "current"),
            ("docs/contributing/releases.md", "prepare"),
            ("docs/contributing/releases.md", "publish"),
            ("docs/contributing/releases.md", "comparison"),
        ):
            for failure in ("missing", "duplicate", "empty"):
                with self.subTest(section=section, failure=failure):
                    self.fixtures()
                    path = self.root / name
                    text = path.read_text()
                    start = f"<!-- release:{section}:start -->\n"
                    end = f"<!-- release:{section}:end -->"
                    if failure == "missing":
                        text = text.replace(start, "")
                    elif failure == "duplicate":
                        text += start + "1.0.1\n" + end
                    else:
                        before, rest = text.split(start)
                        _, after = rest.split(end)
                        text = before + start + "No version here.\n" + end + after
                    path.write_text(text)
                    with self.assertRaisesRegex(RuntimeError, f"release:{section}"):
                        release.update_release_docs(self.root, "1.0.2")

    def publish(self, runner=None):
        notes = self.base / "notes.md"
        notes.write_text("Notes")
        return release.publish(
            self.root,
            runner or self.run,
            release.capture(self.root, self.run),
            "1.2.3",
            "main",
            "owner/repo",
            notes,
        )

    def test_publication_returns_the_exact_pushed_commit(self):
        self.remote()
        real_run = self.run.run

        def mocked(args, cwd, **kwargs):
            if args[0] == "gh":
                return ""
            return real_run(args, cwd, **kwargs)

        with patch.object(self.run, "run", side_effect=mocked):
            revision = self.publish()
        self.assertEqual(revision, self.git("rev-parse", "v1.2.3^{}"))
        self.assertIn(revision, self.git("ls-remote", "origin", "main"))

    def test_clean_release_reuses_validated_head(self):
        remote = self.remote()
        hook = remote / "hooks/pre-receive"
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        before = self.git("rev-parse", "HEAD")
        with self.assertRaisesRegex(RuntimeError, "push --atomic"):
            self.publish()
        self.assertEqual(self.git("rev-parse", "HEAD"), before)
        self.assertEqual(self.git("rev-parse", "v1.2.3^{}"), before)

    def test_filter_stops_before_commit(self):
        self.git("config", "filter.alter.clean", "sed s/original/filtered/")
        (self.root / ".gitattributes").write_text("file filter=alter\n")
        before = self.git("rev-parse", "HEAD")
        with self.assertRaisesRegex(RuntimeError, "bytes differ"):
            self.publish()
        self.assertEqual(before, self.git("rev-parse", "HEAD"))
        self.assertFalse(self.git("tag"))

    def test_hook_edits_stop_before_tag(self):
        hook = self.root / ".git/hooks/pre-commit"
        hook.write_text("#!/bin/sh\necho changed > file\ngit add file\n")
        hook.chmod(0o755)
        (self.root / "new").write_text("new")
        with self.assertRaisesRegex(RuntimeError, "bytes differ"):
            self.publish()
        self.assertFalse(self.git("tag"))
        self.assertEqual(self.git("log", "-1", "--format=%s"), "version: 1.2.3")

    def test_rejected_atomic_push_preserves_tag_and_never_calls_github(self):
        remote = self.remote()
        hook = remote / "hooks/pre-receive"
        hook.write_text("#!/bin/sh\nexit 1\n")
        hook.chmod(0o755)
        (self.root / "new").write_text("new")
        with self.assertRaisesRegex(RuntimeError, "push --atomic"):
            self.publish()
        self.assertEqual(self.git("tag"), "v1.2.3")
        self.assertNotIn("refs/tags/v1.2.3", self.git("ls-remote", "origin"))

    def test_release_failure_occurs_after_push_and_preserves_state(self):
        self.remote()
        (self.root / "new").write_text("new")
        self.git("rm", "file")
        real_run = self.run.run
        calls = []

        def mocked(args, cwd, **kwargs):
            if args[0] == "gh":
                calls.append(args)
                self.assertIn("refs/tags/v1.2.3", self.git("ls-remote", "origin"))
                raise RuntimeError("lost GitHub response")
            return real_run(args, cwd, **kwargs)

        with patch.object(self.run, "run", side_effect=mocked):
            with self.assertRaisesRegex(RuntimeError, "lost GitHub response"):
                self.publish()
        self.assertEqual(len(calls), 1)
        self.assertIn("--verify-tag", calls[0])
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(self.git("cat-file", "-t", "v1.2.3"), "tag")

    def test_preflight_github_draft(self):
        class Fake:
            def git(_, root, *args):
                if args[:2] == ("rev-parse", "--git-path"):
                    return str(self.base / args[2])
                if args == ("ls-remote", "--symref", "origin", "HEAD"):
                    return "ref: refs/heads/main\tHEAD"
                if args[0] == "symbolic-ref":
                    return "main"
                if args[:2] == ("ls-remote", "--tags"):
                    return ""
                if args[0] == "ls-remote":
                    return "abc\trefs/heads/main"
                if args[0] == "remote":
                    return "git@github.com:owner/repo.git"
                return "abc"

            def run(_, args, root):
                if "--slurp" in args:
                    return '[[{"tag_name":"v1.2.3","draft":true}]]'
                return '{"permissions":{"push":true}}'

        with self.assertRaisesRegex(RuntimeError, "release/draft"):
            release.preflight(self.root, Fake(), "1.2.3")

    def test_publication_waits_for_both_exact_commit_workflows(self):
        calls = []

        def observed(args, root):
            workflow = args[args.index("--workflow") + 1]
            event = args[args.index("--event") + 1]
            calls.append(workflow)
            self.assertEqual(args[args.index("--commit") + 1], "released")
            record = {
                "headSha": "released",
                "event": event,
                "databaseId": 1,
                "status": "completed",
                "conclusion": "success",
                "url": "https://example/run",
            }
            if len(calls) <= 2:
                record["headSha"] = "unrelated"
            return json.dumps([record])

        with patch.object(self.run, "run", side_effect=observed), patch.object(
            release.time, "sleep"
        ) as sleep:
            release.wait_for_publication(self.root, self.run, "owner/repo", "released")
        self.assertEqual(calls, ["publish.yml", "deltadocs.yml"] * 2)
        sleep.assert_called_once_with(10)

    def test_failed_or_missing_workflow_is_not_success(self):
        for records, error in (
            ([], "Timed out"),
            (
                [
                    {
                        "headSha": "released",
                        "event": "release",
                        "status": "completed",
                        "conclusion": "failure",
                        "url": "https://example/run",
                    }
                ],
                "failure",
            ),
        ):
            with self.subTest(records=records), patch.object(
                self.run, "run", return_value=json.dumps(records)
            ), patch.object(release.time, "sleep") as sleep:
                with self.assertRaisesRegex(RuntimeError, error):
                    release.wait_for_publication(
                        self.root, self.run, "owner/repo", "released", timeout=0
                    )
                sleep.assert_not_called()

    def fixtures(self):
        # Keep release scenarios independent of the version being verified.
        files = {
            "pyproject.toml": '[project]\nname = "django-zero-settings"\nversion = "1.0.1"\n',
            "uv.lock": (
                'version = 1\n\n[[package]]\nname = "django-zero-settings"\nversion = "1.0.1"\n'
                '\n[[package]]\nname = "django"\nversion = "4.2.8"\n'
            ),
            "zero_settings/__init__.py": "VERSION = VersionInfo(1, 0, 1)\n",
            "deltadocs.toml": (
                '[project]\nname = "Docs"\n\n'
                '[extra.software]\nversion = "1.0.1"\n\n'
                '[extra.other]\nversion = "unchanged"\n'
            ),
            "docs/contributing/changelog.md": (
                "# Changelog\n\n## 1.0.2 - 2000-01-01\n\nOld draft.\n\n"
                "## 0.1.13 - 1999-01-01\n\nHistorical notes.\n"
            ),
            "docs/usage/compatibility.md": (
                "<!-- release:current:start -->\n"
                "Current 1.0.1; tag v1.0.1.\n<!-- release:current:end -->\n"
            ),
            "docs/contributing/releases.md": "".join(
                f"<!-- release:{name}:start -->\n1.0.1\n<!-- release:{name}:end -->\n"
                for name in ("prepare", "publish", "comparison")
            ),
        }
        for name in release.COMPARISON_FILES:
            files[name] = "comparison fixture\n"
        for name, content in files.items():
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content)

    def test_main_verification_failure_never_mutates_source_or_index(self):
        self.fixtures()
        original = release.fingerprint(self.root, self.run)
        with patch.object(release, "__file__", str(self.root / "scripts/release.py")), patch.object(
            release, "remote_tags"
        ), patch.object(
            release, "verify", side_effect=RuntimeError("verification rejected")
        ), patch("sys.stdout"):
            self.assertEqual(release.main(["1.0.2"]), 1)
        release.assert_unchanged(self.root, self.run, original)

    def test_main_preparation_applies_only_after_verification(self):
        self.fixtures()
        original = release.fingerprint(self.root, self.run)

        def checked(files, *args):
            release.assert_unchanged(self.root, self.run, original)
            self.assertIn(b'version = "1.0.2"', files["pyproject.toml"][1])
            self.assertIn(b'version = "1.0.2"', files["deltadocs.toml"][1])
            self.assertIn(b"Current 1.0.2; tag v1.0.2", files["docs/usage/compatibility.md"][1])
            self.assertIn(b"1.0.3", files["docs/contributing/releases.md"][1])
            for name in release.COMPARISON_FILES:
                files[name] = ("100644", b"verified generated comparison\n")

        with patch.object(release, "__file__", str(self.root / "scripts/release.py")), patch.object(
            release, "remote_tags"
        ), patch.object(release, "verify", side_effect=checked), patch("sys.stdout"):
            self.assertEqual(release.main(["1.0.2"]), 0)
        self.assertEqual(original[:2], release.fingerprint(self.root, self.run)[:2])
        self.assertEqual((self.root / "file").read_text(), "original\n")
        self.assertIn('version = "1.0.2"', (self.root / "deltadocs.toml").read_text())
        self.assertIn("Current 1.0.2", (self.root / "docs/usage/compatibility.md").read_text())
        self.assertIn("1.0.3", (self.root / "docs/contributing/releases.md").read_text())
        for name in release.COMPARISON_FILES:
            self.assertEqual((self.root / name).read_bytes(), b"verified generated comparison\n")

    def test_publish_verification_failure_never_commits_or_starts_workflows(self):
        self.fixtures()
        original = release.fingerprint(self.root, self.run)
        with patch.object(release, "__file__", str(self.root / "scripts/release.py")), patch.object(
            release, "remote_tags"
        ), patch.object(release, "preflight", return_value=("main", "owner/repo")), patch.object(
            release, "verify", side_effect=RuntimeError("docs failed")
        ), patch.object(release, "publish") as publish, patch.object(
            release, "wait_for_publication"
        ) as wait, patch("sys.stdout"):
            self.assertEqual(release.main(["1.0.2", "--publish"]), 1)
        publish.assert_not_called()
        wait.assert_not_called()
        release.assert_unchanged(self.root, self.run, original)

    def test_main_release_failure_saves_notes_and_recovery(self):
        self.fixtures()
        output = io.StringIO()
        with patch.object(release, "__file__", str(self.root / "scripts/release.py")), patch.object(
            release, "remote_tags"
        ), patch.object(release, "verify"), patch.object(
            release, "preflight", return_value=("main", "owner/repo")
        ), patch.object(
            release, "publish", side_effect=RuntimeError("lost response")
        ), contextlib.redirect_stdout(output):
            self.assertEqual(release.main(["1.0.2", "--publish"]), 1)
        self.assertIn("gh release view v1.0.2", output.getvalue())
        self.assertIn("git push --atomic", output.getvalue())
        self.assertIn("--verify-tag", output.getvalue())
        notes = list((self.root / "temp/release-logs").glob("*/v1.0.2-notes.md"))
        self.assertEqual(len(notes), 1)
        self.assertEqual(notes[0].read_text(), "Old draft.\n")

    def test_stdin_closed(self):
        output = self.run.run(["sh", "-c", "read answer || echo closed"], self.root)
        self.assertEqual(output.strip(), "closed")


if __name__ == "__main__":
    unittest.main()
