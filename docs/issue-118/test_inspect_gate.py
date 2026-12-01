"""Disposable fixture tests; never point these at live data."""
import contextlib
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import inspect_gate as p


class DiagnosticTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "queue.sqlite3"
        with contextlib.closing(sqlite3.connect(self.db)) as c:
            c.executescript("""
                CREATE TABLE intents(state,requested_generation,processed_generation,
                    next_attempt_at,account,user_id,actor_peer,session_id);
                CREATE TABLE commit_attempts(submitted,resolved);
                CREATE TABLE recovery_hold(singleton,held,revision);
                INSERT INTO recovery_hold VALUES(1,0,2);
                CREATE TABLE memory_work(status);
                CREATE TABLE failed_tasks(resolution_status);
                CREATE TABLE admission_contract(version,required);
                INSERT INTO admission_contract VALUES(1,1);
                INSERT INTO intents VALUES
                    ('pending',1,0,0,'a','u','peer','private-session'),
                    ('pending',1,0,0,'','u','peer','private-session-2'),
                    ('pending',2,1,999,'a','u','peer','future'),
                    ('unknown',1,0,0,'a','u','peer','uncertain'),
                    ('pending',1,1,0,'a','u','peer','settled');
                INSERT INTO commit_attempts VALUES(1,0),(0,0),(1,1);
                INSERT INTO memory_work VALUES('blocked_reconcile');
            """)
            c.commit()
        self.db.chmod(0o600)

    def test_diagnostic_not_authority_and_no_private_row_values(self):
        before = p.source_identity(self.db)
        result = p.snapshot(self.db, now=100)
        self.assertEqual(result["pending_due"], 2)
        self.assertEqual(result["pending_due_blank_tenant"], 1)
        self.assertEqual(result["pending_future"], 1)
        self.assertEqual(result["inflight_or_unknown"], 1)
        self.assertEqual(result["unresolved_attempts"], 2)
        self.assertEqual(result["unresolved_submitted_attempts"], 1)
        self.assertEqual(result["memory_work_states"], {"blocked_reconcile": 1})
        self.assertEqual(result["hold"], {"held": False, "revision": 2})
        self.assertNotIn("private-session", repr(result))
        self.assertIn("not_eligible_or_terminal_proof", result["interpretation"])
        self.assertEqual(before, p.source_identity(self.db))

    def test_missing_database_not_created(self):
        missing = self.db.with_name("absent.sqlite")
        with self.assertRaises(FileNotFoundError):
            p.snapshot(missing)
        self.assertFalse(missing.exists())

    def test_missing_hold_not_open(self):
        with contextlib.closing(sqlite3.connect(self.db)) as c:
            c.execute("DELETE FROM recovery_hold")
            c.commit()
        with self.assertRaisesRegex(ValueError, "hold singleton"):
            p.snapshot(self.db)

    def test_missing_schema_not_zero(self):
        with contextlib.closing(sqlite3.connect(self.db)) as c:
            c.execute("DROP TABLE commit_attempts")
            c.commit()
        with self.assertRaisesRegex(ValueError, "authority table"):
            p.snapshot(self.db)

    def test_symlink_and_public_mode_rejected(self):
        link = self.db.with_name("alias")
        link.symlink_to(self.db)
        with self.assertRaises(ValueError):
            p.snapshot(link)
        self.db.chmod(0o644)
        with self.assertRaises(ValueError):
            p.snapshot(self.db)

    def test_existing_wal_snapshot_and_no_wal_recreation(self):
        with contextlib.closing(sqlite3.connect(self.db)) as writer:
            self.assertEqual(writer.execute("PRAGMA journal_mode=WAL").fetchone()[0], "wal")
            writer.execute("INSERT INTO memory_work VALUES('queued')")
            writer.commit()
            for suffix in ("-wal", "-shm"):
                os.chmod(str(self.db) + suffix, 0o600)
            self.assertEqual(p.snapshot(self.db)["memory_work_states"]["queued"], 1)
        self.assertFalse(Path(str(self.db) + "-wal").exists())
        with self.assertRaises(FileNotFoundError):
            p.snapshot(self.db)
        self.assertFalse(Path(str(self.db) + "-wal").exists())

    def test_snapshot_failure_never_calls_gate_or_lock(self):
        lock = self.db.with_name("lock")
        lock.touch(mode=0o600)
        with patch.object(p, "snapshot", side_effect=ValueError("fixture")):
            self.assertEqual(p.main(["--database", str(self.db), "--lock", str(lock),
                                     "--source", str(self.db)]), 75)


if __name__ == "__main__":
    unittest.main()
