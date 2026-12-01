"""Isolated deterministic regressions; never touch the installed gate or remote Graphiti."""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import reconcile_graphiti_runtime as subject


def cmd(*args: str, cwd: Path | None = None) -> str:
    p = subprocess.run(args, cwd=cwd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.stdout.decode().strip()


class ReconcilerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.src = self.root / "source"
        self.src.mkdir()
        cmd("git", "init", "-q", str(self.src))
        cmd("git", "-C", str(self.src), "config", "user.name", "Fixture")
        cmd("git", "-C", str(self.src), "config", "user.email", "fixture@example.invalid")
        self.base = self.root / "service"
        (self.base / "git").mkdir(parents=True)
        for i in range(43):
            phase = subject.PHASES[i % 3]
            path = self.src / subject.PIN_PATH / phase / f"module_{i:03}.py"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"from __future__ import annotations\nVALUE = {i}\n")
            if i == 0:
                path.chmod(0o755)
        cmd("git", "-C", str(self.src), "add", ".")
        cmd("git", "-C", str(self.src), "commit", "-qm", "fixture pin")
        self.pin = cmd("git", "-C", str(self.src), "rev-parse", "HEAD")
        cmd("git", "clone", "--bare", "-q", str(self.src), str(self.base / "git/guard.git"))
        (self.base / ".pinned-commit").write_text(self.pin + "\n")
        self.pin_id, self.tree, self.files = subject.git_expected(self.base)
        self.stage = subject.write_stage(self.base, self.pin_id, self.tree, self.files)
        self.runtime = self.base / "graphiti-runtime"
        self.stage.rename(self.runtime)
        self.stage = None

    def expected(self):
        return subject.git_expected(self.base)

    def test_clean_pinned_source_and_metadata(self):
        subject.verify_tree(self.runtime, self.base, *self.expected())
        self.assertEqual(subject.cli(type("Args", (), {"action": "check", "base": self.base})()), 0)

    def test_unpinned_changes_detected_even_if_manifest_self_updated(self):
        path = self.runtime / "phase2/module_000.py"
        path.write_text("tampered\n")
        import hashlib
        manifest = self.runtime / ".manifest.sha256"
        manifest.write_text(manifest.read_text().replace(
            hashlib.sha256(self.files["phase2/module_000.py"][2]).hexdigest(),
            hashlib.sha256(b"tampered\n").hexdigest()))
        with self.assertRaisesRegex(subject.Unsafe, "bytes mismatch"):
            subject.verify_tree(self.runtime, self.base, *self.expected())

    def test_extra_file_and_directory_fail_closed(self):
        extra = self.runtime / "phase3/extraneous.py"
        extra.write_text("X")
        with self.assertRaisesRegex(subject.Unsafe, "unexpected runtime entry"):
            subject.verify_tree(self.runtime, self.base, *self.expected())
        extra.unlink()
        (self.runtime / "other").mkdir()
        with self.assertRaises(subject.Unsafe):
            subject.verify_tree(self.runtime, self.base, *self.expected())

    def test_missing_identity_metadata_can_be_repaired_without_source_edit(self):
        source = self.runtime / "phase2/module_000.py"
        before = source.read_bytes()
        (self.runtime / ".identity.json").unlink()
        with self.assertRaises(subject.Unsafe):
            subject.verify_tree(self.runtime, self.base, *self.expected())
        subject.repair_metadata_only(self.base, *self.expected())
        self.assertEqual(source.read_bytes(), before)
        subject.verify_tree(self.runtime, self.base, *self.expected())

    def test_metadata_repair_refuses_drifted_imports(self):
        (self.runtime / ".identity.json").unlink()
        (self.runtime / "phase3/module_001.py").write_text("altered import")
        with self.assertRaises(subject.Unsafe):
            subject.repair_metadata_only(self.base, *self.expected())
        self.assertFalse((self.runtime / ".identity.json").exists())

    def test_full_wipe_restages_all_metadata(self):
        import shutil
        shutil.rmtree(self.runtime)
        stage = subject.write_stage(self.base, *self.expected())
        subject.verify_tree(stage, self.base, *self.expected())
        self.assertTrue((stage / ".identity.json").is_file())
        self.assertTrue((stage / ".manifest.sha256").is_file())
        self.assertTrue((stage / ".pinned-commit").is_file())
        self.assertEqual(len(list(stage.glob("phase*/module_*"))), 43)

    def test_unsafe_active_gate_blocks_before_switch(self):
        staged = subject.write_stage(self.base, *self.expected())
        with patch.object(subject, "unit_is_stopped", side_effect=subject.Unsafe("active")):
            with self.assertRaisesRegex(subject.Unsafe, "active"):
                subject.activate(self.base, staged, *self.expected())
        self.assertTrue(self.runtime.is_dir())
        self.assertTrue(staged.is_dir())
        subject.verify_tree(self.runtime, self.base, *self.expected())

    def test_exclusive_canonical_lease_denial(self):
        staged = subject.write_stage(self.base, *self.expected())
        rundir = self.root / "run"
        rundir.mkdir()
        lockfile = rundir / "openviking-agent.lock"
        lockfile.touch()
        import fcntl
        with lockfile.open("rb+") as held:
            fcntl.flock(held.fileno(), fcntl.LOCK_SH | fcntl.LOCK_NB)
            with patch.dict(os.environ, {"XDG_RUNTIME_DIR": str(rundir)}), \
                 patch.object(subject, "unit_is_stopped"):
                with self.assertRaisesRegex(subject.Unsafe, "lock occupied"):
                    subject.activate(self.base, staged, *self.expected())
        subject.verify_tree(self.runtime, self.base, *self.expected())
        self.assertTrue(staged.is_dir())

    def test_atomically_exchange_and_retain_backup(self):
        staged = subject.write_stage(self.base, *self.expected())
        rundown = self.root / "run"
        rundown.mkdir()
        (rundown / "openviking-agent.lock").touch()
        # Corrupt old source so repaired source has a meaningful change.
        (self.runtime / "phase2/module_000.py").write_text("outdated\n")
        with patch.dict(os.environ, {"XDG_RUNTIME_DIR": str(rundown)}), \
             patch.object(subject, "unit_is_stopped"):
            backup = subject.activate(self.base, staged, *self.expected())
        self.assertEqual(backup, staged)
        self.assertEqual((staged / "phase2/module_000.py").read_text(), "outdated\n")
        subject.verify_tree(self.runtime, self.base, *self.expected())

    def test_failed_exchange_does_not_remove_old_runtime(self):
        staged = subject.write_stage(self.base, *self.expected())
        rundir = self.root / "run"
        rundir.mkdir()
        (rundir / "openviking-agent.lock").touch()
        with patch.dict(os.environ, {"XDG_RUNTIME_DIR": str(rundir)}), \
             patch.object(subject, "unit_is_stopped"), \
             patch.object(subject, "exchange", side_effect=subject.Unsafe("EXCHANGE_UNSUPPORTED")):
            with self.assertRaisesRegex(subject.Unsafe, "EXCHANGE_UNSUPPORTED"):
                subject.activate(self.base, staged, *self.expected())
        subject.verify_tree(self.runtime, self.base, *self.expected())
        subject.verify_tree(staged, self.base, *self.expected())

    def test_changed_mirror_or_pin_invalidates_staged_commit(self):
        staged = subject.write_stage(self.base, *self.expected())
        (self.base / ".pinned-commit").write_text("0" * 40 + "\n")
        with self.assertRaises(subject.Unsafe):
            subject.git_expected(self.base)
        self.assertTrue(staged.is_dir())


if __name__ == "__main__":
    unittest.main()
