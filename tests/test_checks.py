"""Plan selection and isolation for the local and hosted verification suites."""

from pathlib import Path
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory

from adfgvx import checks


class CheckPlanTests(unittest.TestCase):
    def test_prose_only_requires_an_unambiguous_allow_list(self):
        self.assertTrue(checks.documentation_only(["README.md", "pages/153.md", "docs/history.md"]))
        for path in ("data/messages.json", ".github/workflows/verify.yml", "experiments/x/README.md",
                     "docs/source-gap-audit.md", "docs/whole-material-coverage.md", "adfgvx/checks.py"):
            self.assertFalse(checks.documentation_only(["topics/open.md", path]))
        self.assertFalse(checks.documentation_only([]))
        self.assertFalse(checks.prose_change(""))
        with patch.object(checks.subprocess, "run") as probe:
            probe.return_value.returncode = 128
            self.assertFalse(checks.prose_change("0" * 40))

    def test_all_packages_have_one_primary_check(self):
        for extended in (False, True):
            plan = list(checks.commands("full", extended))
            self.assertEqual(len(plan), len(set(plan)))
            scripts = {p.relative_to(checks.ROOT).as_posix()
                       for p in (checks.ROOT / "experiments").glob("*/verify.py")}
            invoked = [cmd.split()[1] for cmd in plan if cmd.startswith("python experiments/")]
            for path in scripts:
                self.assertEqual(invoked.count(path), 1, path)
            self.assertEqual(any("--skip-assignment" in c for c in plan), not extended)
            self.assertTrue(set(checks.commands("core", extended)).issubset(plan))
            if extended:
                group = checks.families(plan)["p153_crib"]
                self.assertTrue(group[0].startswith("cc "))
                self.assertIn("--engine", group[1])

    def test_failed_group_stops_before_its_next_command(self):
        with TemporaryDirectory() as directory:
            marker = Path(directory) / "unexpected"
            failed = 'python -c "raise SystemExit(9)"'
            later = f"""python -c "open(r'{marker}', 'w').close()" """
            command, _, _ = checks.run_group([failed, later], Path(directory))
            self.assertEqual(command, failed)
            self.assertFalse(marker.exists())
