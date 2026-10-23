from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
CLI = ROOT / "skills/superCoder/scripts/coder_recovery.py"
sys.path.insert(0, str(CLI.parent))
spec = importlib.util.spec_from_file_location("coder_recovery", CLI)
recovery = importlib.util.module_from_spec(spec)
spec.loader.exec_module(recovery)
import coder_state


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name) / "repo"
        self.project = self.repo / ".coder/demo"
        self.project.mkdir(parents=True)
        self.archive = Path(self.temp.name) / "archive"
        paragraph = "历史错误、回滚和审查仍需可追溯。" * 10
        for name in recovery.FILES:
            (self.project / name).write_text("---\nstage_epoch: 70\nstatus: ACCEPTED_LOCAL\n---\n"
                                            "# Old\n\n" + paragraph + "\n\nFAIL G001\n")
        (self.project / "product.txt").write_text("untouched")
        self.old = recovery.read_files(self.project)
        self.plan = {"schema_version": recovery.SCHEMA,
                     "expected_sha256": {n: recovery.sha(t) for n, t in self.old.items()},
                     "bodies": {n: "# Current\n\nA role-specific current entry.\n" for n in recovery.FILES}}
        self.plan["bodies"]["gates.md"] += "\n## Historical\n\n" + recovery.parts(self.old["gates.md"])[1]

    def test_apply_preserves_state_history_backup_and_other_files(self):
        before = recovery.inspect(self.old)
        self.assertGreater(before["repeated_bytes_lower_bound"], 0)
        result = recovery.apply(self.project, self.plan, self.archive)
        new = recovery.read_files(self.project)
        for name in recovery.FILES:
            self.assertEqual(recovery.parts(self.old[name])[0], recovery.parts(new[name])[0])
            self.assertEqual(self.old[name].encode(), (self.archive / name).read_bytes())
        self.assertIn("FAIL G001", new["gates.md"])
        self.assertLess(result["after"]["repeated_bytes_lower_bound"], before["repeated_bytes_lower_bound"])
        self.assertEqual("untouched", (self.project / "product.txt").read_text())
        self.assertFalse((self.project / recovery.JOURNAL).exists())
        self.assertFalse((self.project / ".state.lock").exists())

    def test_stale_source_rejects_without_any_write_or_archive(self):
        (self.project / "handoff.md").write_text("external update")
        current = recovery.read_files(self.project)
        with self.assertRaisesRegex(coder_state.StateError, "handoff.md"):
            recovery.apply(self.project, self.plan, self.archive)
        self.assertEqual(current, recovery.read_files(self.project))
        self.assertFalse(self.archive.exists())

    def test_history_loss_and_extra_paths_are_rejected(self):
        self.plan["bodies"]["gates.md"] = "# History removed\n"
        with self.assertRaises(coder_state.StateError) as err:
            recovery.apply(self.project, self.plan, self.archive)
        self.assertEqual("GATE_HISTORY_LOSS", err.exception.code)
        self.assertEqual(self.old, recovery.read_files(self.project))
        self.plan["bodies"]["../product.txt"] = "overwrite"
        with self.assertRaises(coder_state.StateError):
            recovery.apply(self.project, self.plan, self.archive)

    def test_machine_blocks_and_crlf_are_preserved(self):
        machine = '<!-- sc:state -->\n```json\n{"stage_epoch":70}\n```\n<!-- /sc:state -->'
        for name in recovery.FILES:
            text = self.old[name].replace("\n", "\r\n") + "\n" + machine + "\n"
            (self.project / name).write_bytes(text.encode())
        old = recovery.read_files(self.project)
        self.plan["expected_sha256"] = {n: recovery.sha(t) for n, t in old.items()}
        self.plan["bodies"]["gates.md"] = "# Current\n\n" + recovery.parts(old["gates.md"])[1]
        recovery.apply(self.project, self.plan, self.archive)
        new = recovery.read_files(self.project)
        for name in recovery.FILES:
            self.assertEqual(recovery.parts(old[name])[::2], recovery.parts(new[name])[::2])
        self.assertEqual(old["handoff.md"].encode(), (self.archive / "handoff.md").read_bytes())

    def test_plan_cannot_change_machine_state(self):
        self.plan["bodies"]["handoff.md"] += "<!-- sc:state -->"
        with self.assertRaises(coder_state.StateError):
            recovery.apply(self.project, self.plan, self.archive)
        self.assertFalse(self.archive.exists())

    def test_failure_rolls_back_own_partial_writes(self):
        real = recovery.atomic_write
        def fail(path, text):
            if path.name == "project-progress.md":
                raise OSError("controlled disk failure")
            return real(path, text)
        with patch.object(recovery, "atomic_write", side_effect=fail):
            with self.assertRaises(OSError):
                recovery.apply(self.project, self.plan, self.archive)
        self.assertEqual(self.old, recovery.read_files(self.project))
        self.assertFalse((self.project / recovery.JOURNAL).exists())

    def test_external_conflict_is_not_overwritten_and_blocks_state_resume(self):
        real = recovery.atomic_write
        def interfere(path, text):
            result = real(path, text)
            if path.name == "gates.md":
                (self.project / "handoff.md").write_text("external change")
            return result
        with patch.object(recovery, "atomic_write", side_effect=interfere):
            with self.assertRaises(coder_state.StateError):
                recovery.apply(self.project, self.plan, self.archive)
        self.assertEqual("external change", (self.project / "handoff.md").read_text())
        self.assertTrue((self.project / recovery.JOURNAL).exists())
        with self.assertRaises(coder_state.StateError) as err:
            coder_state.load(self.project)
        self.assertEqual("STATE_TRANSACTION_PENDING", err.exception.code)
        with self.assertRaises(coder_state.StateError):
            recovery.recover(self.project)
        self.assertEqual("external change", (self.project / "handoff.md").read_text())

    def test_interrupted_consolidation_recovers_without_migrating_legacy_state(self):
        new = recovery.proposed(self.old, self.plan)
        (self.project / recovery.JOURNAL).write_text(json.dumps({"schema_version": recovery.SCHEMA,
                                                                "old": self.old, "new": new}))
        (self.project / "gates.md").write_text(new["gates.md"])
        self.assertTrue(recovery.recover(self.project)["recovered"])
        self.assertEqual(new, recovery.read_files(self.project))
        self.assertNotIn("<!-- sc:state -->", (self.project / "handoff.md").read_text())

    def test_symlink_and_live_lock_refuse_writes(self):
        p = self.project / "handoff.md"
        p.unlink()
        outside = self.repo / "outside.md"
        outside.write_text("preserve")
        p.symlink_to(outside)
        with self.assertRaises(coder_state.StateError):
            recovery.apply(self.project, self.plan, self.archive)
        self.assertEqual("preserve", outside.read_text())
        p.unlink()
        p.write_text(self.old["handoff.md"])
        with coder_state.lock(self.project):
            with self.assertRaises(coder_state.StateError) as err:
                recovery.apply(self.project, self.plan, self.archive)
            self.assertEqual("STATE_LOCKED", err.exception.code)

    def test_cli_inspect_is_read_only_with_explicit_artifact_root(self):
        proc = subprocess.run([sys.executable, "-B", str(CLI), "inspect", "--repo", str(self.repo),
                               "--artifact-root", str(self.project.parent), "--project-id", "demo"],
                              text=True, capture_output=True)
        self.assertEqual(0, proc.returncode, proc.stdout + proc.stderr)
        self.assertEqual("PASS_STRUCTURAL_ONLY", json.loads(proc.stdout)["result"])
        self.assertEqual(self.old, recovery.read_files(self.project))


if __name__ == "__main__":
    unittest.main()
