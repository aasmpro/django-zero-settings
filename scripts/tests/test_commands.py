"""Exercise the maintenance entry points and isolated probe launcher."""

from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

from _tools import comparison_verify
import docs


ROOT = Path(__file__).resolve().parents[2]


class CommandTests(unittest.TestCase):
    def test_executable_help_including_subcommand_options(self):
        for command, options in (
            (("release.py", "--help"), "--publish"),
            (("docs.py", "--help"), "examples"),
            (("docs.py", "comparison", "--help"), "refresh"),
            (("docs.py", "comparison", "render", "--help"), "--check"),
            (("docs.py", "comparison", "refresh", "--help"), "--output"),
            (("docs.py", "comparison", "verify", "--help"), "--zero-matrix"),
        ):
            with self.subTest(command=command):
                result = subprocess.run(
                    [str(ROOT / "scripts" / command[0]), *command[1:]],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(options, result.stdout)

    def test_verify_launches_pinned_environments_with_relocated_probe(self):
        with patch.object(comparison_verify.subprocess, "run") as run:
            docs.main(["comparison", "verify"])
        self.assertEqual(run.call_count, len(comparison_verify.CHECKS))
        for call in run.call_args_list:
            command = call.args[0]
            self.assertIn("--no-project", command)
            self.assertIn("--isolated", command)
            self.assertEqual(command[-3], str(ROOT / "scripts/_tools/comparison_verify.py"))
            self.assertTrue(Path(command[-3]).is_file())
            self.assertEqual(command[-2], "--solution")
            self.assertIn(command[-1], comparison_verify.CHECKS)
            self.assertNotIn("DJANGO_SETTINGS_MODULE", call.kwargs["env"])


if __name__ == "__main__":
    unittest.main()
