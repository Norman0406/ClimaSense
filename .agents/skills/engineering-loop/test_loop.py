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
        self.cli("set", "A", "dead-end", "no further fix rounds")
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

    def test_external_evidence_and_stage(self):
        self.cli("init", "report.md", "--group", "A", "B")
        self.cli("set", "C", "cleared", "checked")
        review = self.root / "review.md"
        args = ["set", "A", "external", "joint evidence", "--methods", "drawing and tolerance model",
                "--alternative", "larger pad conflicts with adjacent clearance",
                "--delay", "controlled by inspection before power", "--review", str(review)]
        self.cli("set", "A", "external", "missing facts", code=2)
        self.cli(*args, "--stage", "power", code=2)
        review.write_text("Independent assessment of A and B")
        self.assertIn("Check eligibility", self.cli(*args, "--stage", "power"))
        review.write_text("Changed evidence")
        self.assertIn("Reopen missing", self.cli("status"))
        self.cli("set", "B", "reopen", "new evidence")
        manufacture = [*args, "--stage", "manufacture"]
        self.cli(*manufacture, code=2)
        self.cli(*manufacture, "--designs", str(review), code=2)
        designs = self.root / "comparison.md"
        designs.write_text(" ")
        self.cli(*manufacture, "--designs", str(designs), code=2)
        designs.write_text("Same-function socket fails case fit at board edge")
        self.assertIn("Reassess blockers", self.cli(*manufacture, "--designs", str(designs)))
        self.assertIn("A,B external", self.cli("reassess"))
        designs.unlink()
        self.assertIn("Reopen missing", self.cli("status"))

    def test_prior_comparisons(self):
        self.cli("init", "report.md")
        state = json.loads(self.path.read_text())
        for item, stage in zip(state["work"], ["manufacture", "power", "commissioning"]):
            old = dict(stage=stage, alternative="earlier study", review="report")
            item.update(status="external", rounds=2, assessment=old, assessments=[old])
        self.path.write_text(json.dumps(state))
        self.assertIn("Run reassess", self.cli("status"))
        self.cli("reassess")
        items = json.loads(self.path.read_text())["work"]
        self.assertEqual(items[0]["status"], "ready")
        self.assertEqual(items[0]["rounds"], 2)
        self.assertEqual(items[0]["assessments"], state["work"][0]["assessments"])
        self.assertEqual(items[1:], state["work"][1:])

    def test_legacy_resume(self):
        self.cli("init", "report.md")
        state = json.loads(self.path.read_text())
        state["work"][0].update(status="external", rounds=3)
        state["work"][1].update(status="cleared")
        self.path.write_text(json.dumps(state))
        self.cli("reassess")
        saved = self.path.read_bytes()
        self.cli("reassess")
        self.assertEqual(saved, self.path.read_bytes())
        self.cli("set", "A", "begin", "no budget", code=2)
        self.assertIn("B cleared", self.cli("status"))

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
