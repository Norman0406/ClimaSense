"""Exercise the real CLI in a disposable repository. No project state or agents required."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SKILLS = Path(__file__).resolve().parents[1]
SCRIPT = ".agents/skills/engineering-loop/loop.py"


class LoopTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "main"
        self.root.mkdir()
        self.path = self.root.parent / "climasense-engineering-rev-2.0/queue.json"
        for name in ["engineering-loop/loop.py", "preorder-check/resolve_main.py",
                     "review-fix/hold_queue.py"]:
            dest = self.root / ".agents/skills" / name
            dest.parent.mkdir(parents=True)
            shutil.copyfile(SKILLS / name, dest)
        (self.root / "report.md").write_text(
            "| ID | Disposition |\n|---|---|\n"
            "| A | Hold design |\n| B | Hold design |\n"
            "| C | Hold design |\n| D | Test on prototype |\n")
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=self.root, check=True)
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                        "-c", "commit.gpgSign=false", "commit", "--allow-empty", "-qm", "test"],
                       cwd=self.root, check=True)

    def cli(self, *args, code=0):
        result = subprocess.run([sys.executable, SCRIPT, *args], cwd=self.root,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout

    def test_group_budget_survives_restarts(self):
        self.cli("init", "report.md", "--group", "A", "B")
        for i in range(3):
            self.cli("set", "A", "begin", "baseline")
            self.assertIn("Finish in-flight verification", self.cli("status"))
            self.cli("set", "B", "begin", "duplicate", code=2)
            self.cli("set", "B", "ready", "evidence")
        self.assertIn("Continue engineering", self.cli("status"))
        self.cli("set", "A", "reopen", "changed evidence")
        self.cli("set", "B", "begin", "fourth", code=2)
        self.cli("set", "A", "external", "supplier data")
        self.cli("set", "C", "begin", "other work")
        self.cli("set", "C", "cleared", "verified")
        self.assertIn("Reassess blockers", self.cli("status"))
        self.assertEqual([w["rounds"] for w in json.loads(self.path.read_text())["work"]], [3, 1])

    def test_gate_returns_to_engineering(self):
        self.cli("init", "report.md")
        for key in "ABC":
            self.cli("set", key, "cleared", "verified")
        self.assertIn("Check eligibility", self.cli("status"))
        self.assertIn("Continue engineering", self.cli("add", "NEW", "--note", "gate finding"))
        self.cli("add", "A", "--note", "recurring", code=2)
        self.cli("set", "A", "reopen", "changed inputs")
        self.assertIn("A ready", self.cli("status"))

    def test_preserve_state(self):
        self.cli("init", "report.md", "--group", "A", "D", code=2)
        self.cli("init", "report.md", "--group", "A", "A", code=2)
        self.cli("init", "report.md")
        before = self.path.read_bytes()
        self.cli("init", "report.md", code=2)
        self.cli("set", "A", "cleared", " ", code=2)
        self.cli("set", "A", "go", "unsupported", code=2)
        self.assertEqual(before, self.path.read_bytes())


if __name__ == "__main__":
    unittest.main()
