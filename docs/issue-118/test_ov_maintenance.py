"""Disposable tests of #118's native observation and real lease contract."""
import fcntl
import json
import os
from pathlib import Path
import sqlite3
import signal
import subprocess
import tempfile
import time
from types import SimpleNamespace
import unittest

import ov_maintenance as m


class Projection(unittest.TestCase):
    def setUp(self):
        self.c = sqlite3.connect(":memory:")
        self.addCleanup(self.c.close)
        self.c.row_factory = sqlite3.Row
        self.cfg = SimpleNamespace(graphiti_enabled=True, drain_enabled=True, receipts_enabled=True)
        self.c.executescript("""
            CREATE TABLE intents(state,requested_generation,processed_generation,next_attempt_at,
              first_requested_at,last_requested_at,account,user_id,actor_peer,session_id,attempts,last_terminal_generation);
            CREATE TABLE commit_attempts(submitted,resolved);
            CREATE TABLE admission_contract(version,required);
            INSERT INTO admission_contract VALUES(1,1);
            CREATE TABLE recovery_hold(singleton,held);
            INSERT INTO recovery_hold VALUES(1,0);
            CREATE TABLE memory_work(status);
        """)

    def insert(self, state="pending", due=0, account="a", generation=1, peer=""):
        self.c.execute("INSERT INTO intents VALUES(?,?,0,?,1,1,?,'u',?,'private-session',0,NULL)",
                       (state, generation, due, account, peer))

    def test_due_identity_opaque_and_native_order(self):
        self.insert()
        x = m.snapshot(self.c, self.cfg, 100)
        self.assertTrue(x["safe"] and x["ready"])
        self.assertEqual(len(x["head"]), 64)
        self.assertNotIn("private-session", repr(x))
        self.assertEqual(m.next_ready(self.c, 100)["session_id"], "private-session")
        self.c.execute("UPDATE intents SET requested_generation=2")
        after = m.snapshot(self.c, self.cfg, 100)
        self.assertNotEqual(x["head"], after["head"])
        self.assertEqual(x["terminal_total"], after["terminal_total"])
        self.c.execute("UPDATE intents SET last_terminal_generation=1,processed_generation=1")
        self.assertEqual(m.snapshot(self.c, self.cfg, 100)["terminal_total"], 1)

    def test_no_due_held_disabled_invalid_tenant(self):
        self.insert(due=200)
        self.assertEqual(m.snapshot(self.c, self.cfg, 100)["reason"], "not_due")
        self.c.execute("UPDATE intents SET next_attempt_at=0")
        self.c.execute("UPDATE recovery_hold SET held=1")
        self.assertEqual(m.snapshot(self.c, self.cfg, 100)["reason"], "held")
        self.c.execute("UPDATE recovery_hold SET held=0")
        self.cfg.drain_enabled = False
        self.assertEqual(m.snapshot(self.c, self.cfg, 100)["reason"], "disabled")
        self.cfg.drain_enabled = True
        self.c.execute("UPDATE intents SET account='' ")
        self.assertEqual(m.snapshot(self.c, self.cfg, 100)["reason"], "invalid_tenant")

    def test_all_native_release_blockers(self):
        self.insert(state="unknown")
        self.assertFalse(m.snapshot(self.c, self.cfg, 100)["safe"])
        self.c.execute("UPDATE intents SET state='inflight'")
        self.assertFalse(m.snapshot(self.c, self.cfg, 100)["safe"])
        self.c.execute("UPDATE intents SET state='pending'")
        self.c.execute("INSERT INTO commit_attempts VALUES(1,0)")
        self.assertFalse(m.snapshot(self.c, self.cfg, 100)["safe"])
        self.c.execute("UPDATE commit_attempts SET resolved=1")
        for status in ("admitted", "processing", "blocked_reconcile"):
            self.c.execute("DELETE FROM memory_work")
            self.c.execute("INSERT INTO memory_work VALUES(?)", (status,))
            self.assertFalse(m.snapshot(self.c, self.cfg, 100)["safe"])
        self.c.execute("UPDATE memory_work SET status='completed'")
        self.assertTrue(m.snapshot(self.c, self.cfg, 100)["safe"])

    def test_missing_or_malformed_authority_not_safe(self):
        self.insert()
        for sql in ("UPDATE admission_contract SET required=0", "DELETE FROM recovery_hold",
                    "INSERT INTO memory_work VALUES('unrecognized')",
                    "INSERT INTO commit_attempts VALUES(2,1)",
                    "UPDATE intents SET last_terminal_generation=-1",
                    "UPDATE intents SET last_terminal_generation='bad'"):
            with self.subTest(sql=sql):
                self.c.execute("SAVEPOINT fixture")
                self.c.execute(sql)
                with self.assertRaises(m.ContractError):
                    m.snapshot(self.c, self.cfg, 100)
                self.c.execute("ROLLBACK TO fixture")
                self.c.execute("RELEASE fixture")


class Lease(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.lock = self.root / "lease"
        self.lock.touch(mode=0o600)
        self.j = self.root / "journal"

    def write(self, state, work=None):
        self.j.write_text(json.dumps({"schema":m.JOURNAL_SCHEMA,"state":state,"attempt":"fixture","work_class":work}))
        self.j.chmod(0o600)

    def test_reservation_policy(self):
        for state, work, normal, reconcile in (
            ("idle",None,True,True),("preparing","ov",False,False),
            ("stopping","ov",False,False),("stopped","ov",False,False),
            ("draining","graphiti",False,False),("draining","ov",True,True),
            ("stopped","return",False,True),("starting",None,False,False),
            ("unsafe",None,False,True)):
            with self.subTest(state=state,work=work):
                self.write(state,work)
                self.assertEqual(m.journal_allows(self.j),normal)
                self.assertEqual(m.journal_allows(self.j,reconcile=True),reconcile)
        self.j.unlink()
        with self.assertRaises(FileNotFoundError):m.journal_allows(self.j)

    def test_bridge_exclusion_and_identity(self):
        expected = m.identity(self.lock)
        with m.open_lease(self.lock, expected) as a, m.open_lease(self.lock, expected) as b:
            fcntl.flock(a.fileno(),fcntl.LOCK_SH|fcntl.LOCK_NB)
            fcntl.flock(b.fileno(),fcntl.LOCK_SH|fcntl.LOCK_NB)
            with m.open_lease(self.lock) as c:
                with self.assertRaises(BlockingIOError):fcntl.flock(c.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
            fcntl.flock(a.fileno(),fcntl.LOCK_UN)
            with m.open_lease(self.lock) as c:
                with self.assertRaises(BlockingIOError):fcntl.flock(c.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        self.lock.rename(self.root/"old")
        self.lock.touch(mode=0o600)
        with self.assertRaises(m.ContractError):m.open_lease(self.lock,expected)

    def test_managed_flock_parent_independent_sh(self):
        p = subprocess.Popen(["flock","-s","--close",str(self.lock),"sleep","10"],start_new_session=True)
        try:
            expected = m.identity(self.lock)
            deadline = time.monotonic()+3
            while time.monotonic()<deadline and not m.process_has_sh(p.pid,expected):time.sleep(.01)
            self.assertTrue(m.process_has_sh(p.pid,expected))
            with m.open_lease(self.lock,expected) as bridge:
                fcntl.flock(bridge.fileno(),fcntl.LOCK_SH|fcntl.LOCK_NB)
                self.assertTrue(m.process_has_sh(p.pid,expected))
            with m.open_lease(self.lock,expected) as other:
                with self.assertRaises(BlockingIOError):fcntl.flock(other.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        finally:
            os.killpg(p.pid,signal.SIGTERM);p.wait(timeout=3)
        self.assertFalse(m.process_has_sh(p.pid,expected))


if __name__=="__main__":unittest.main()
