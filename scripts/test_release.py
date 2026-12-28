"""Safety tests use disposable Git repositories; GitHub is always mocked."""

from pathlib import Path
import tempfile
import threading
import io
import contextlib
import unittest
from unittest.mock import patch

import release


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / "repo"
        self.root.mkdir()
        self.run = release.Runner(self.base / "commands.log")
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.org")
        (self.root / "file").write_text("original\n")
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
        ), patch.object(release, "worker", side_effect=worker):
            with self.assertRaisesRegex(RuntimeError, "expected failure"):
                release.verify(before[2], self.root, self.base, self.base, False)
        self.assertEqual(len(finished), 3)
        release.assert_unchanged(self.root, self.run, before)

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

    def publish(self, runner=None):
        notes = self.base / "notes.md"
        notes.write_text("Notes")
        release.publish(
            self.root,
            runner or self.run,
            release.capture(self.root, self.run),
            "1.2.3",
            "main",
            "owner/repo",
            notes,
        )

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

    def fixtures(self):
        # Keep release scenarios independent of the version being verified.
        files = {
            "pyproject.toml": '[project]\nname = "django-zero-settings"\nversion = "1.0.1"\n',
            "uv.lock": (
                'version = 1\n\n[[package]]\nname = "django-zero-settings"\nversion = "1.0.1"\n'
                '\n[[package]]\nname = "django"\nversion = "4.2.8"\n'
            ),
            "zero_settings/__init__.py": "VERSION = VersionInfo(1, 0, 1)\n",
            "docs/contributing/changelog.md": (
                "# Changelog\n\n## 1.0.2 - 2000-01-01\n\nOld draft.\n\n"
                "## 0.1.13 - 1999-01-01\n\nHistorical notes.\n"
            ),
        }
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

        with patch.object(release, "__file__", str(self.root / "scripts/release.py")), patch.object(
            release, "remote_tags"
        ), patch.object(release, "verify", side_effect=checked), patch("sys.stdout"):
            self.assertEqual(release.main(["1.0.2"]), 0)
        self.assertEqual(original[:2], release.fingerprint(self.root, self.run)[:2])
        self.assertEqual((self.root / "file").read_text(), "original\n")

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
        notes = list((self.root / ".git/release-logs").glob("*/v1.0.2-notes.md"))
        self.assertEqual(len(notes), 1)
        self.assertEqual(notes[0].read_text(), "Old draft.\n")

    def test_stdin_closed(self):
        output = self.run.run(["sh", "-c", "read answer || echo closed"], self.root)
        self.assertEqual(output.strip(), "closed")


if __name__ == "__main__":
    unittest.main()
