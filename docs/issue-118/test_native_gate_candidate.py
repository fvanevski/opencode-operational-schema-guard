"""Run only against the exact scratch gate built from the authenticated host base.

The caller supplies GH118_GATE_CANDIDATE (new private scratch directory with
candidate gate, helper and unchanged sibling dependencies). No live paths.
"""
import dataclasses
import fcntl
import hashlib
import http.client
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

root = Path(os.environ["GH118_GATE_CANDIDATE"]).resolve(strict=True)
if not (root / "openviking_commit_gate.py").is_file():
    raise RuntimeError("missing exact scratch gate candidate")
sys.path.insert(0, str(root))
import openviking_commit_gate as gate
import ov_maintenance as m
import admission_hold


class Native(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)
        self.lease = self.path / "lease"; self.lease.touch(mode=0o600)
        self.journal = self.path / "journal"
        self.write("idle")
        config = self.path / "config.toml"
        config.write_text(f'''[gate]
listen_host = "127.0.0.1"
listen_port = 0
lock_file = "{self.lease}"
database = "{self.path / 'queue.sqlite3'}"
[worker]
receipts_enabled = true
drain_enabled = true
quiet_grace_seconds = 0
inter_entry_grace_seconds = 0
maintenance_journal = "{self.journal}"
''')
        self.cfg = gate.Config.load(str(config))
        self.assertEqual(self.cfg.maintenance_config_sha256,hashlib.sha256(config.read_bytes()).hexdigest())
        self.db = gate.QueueDB(self.cfg.database)
        self.worker = gate.Worker(self.cfg,self.db,threading.Event())
        owner = "fixture-operator-0001"
        r=admission_hold.set_hold(self.db.path,owner,0,True,"fixture claim")
        admission_hold.set_hold(self.db.path,owner,r,False,"fixture release")
        self.scope = {"account":"a","user_id":"u","actor_peer":"","session_id":"disposable-session"}
        self.db.enqueue({k:v for k,v in self.scope.items() if k!="session_id"},self.scope["session_id"],0,{},"fixture")
    def write(self,state,work=None):
        self.journal.write_text(json.dumps({"schema":m.JOURNAL_SCHEMA,"state":state,"attempt":"fixture","work_class":work}))
        self.journal.chmod(0o600)
    def observation(self):return m.observe_gate(self.worker,gate.GATE_SOURCE_SHA256)
    def test_actual_native_due_and_reservation(self):
        self.assertTrue(self.observation()["ready"])
        for state,work in (("stopping","ov"),("draining","graphiti"),("stopped","return")):
            self.write(state,work); self.assertIsNone(self.worker._try_exclusive_lock())
        with self.worker._try_exclusive_lock(reconcile=True):pass
        self.write("draining","ov")
        with self.worker._try_exclusive_lock():pass
        with m.open_lease(self.lease) as sh:
            fcntl.flock(sh.fileno(),fcntl.LOCK_SH|fcntl.LOCK_NB)
            self.assertIsNone(self.worker._try_exclusive_lock())
    def test_native_receipt_terminal_and_return(self):
        self.write("draining","ov")
        def receipt(method,url,**kwargs):
            self.assertEqual(method,"POST")
            envelope=kwargs["body"]
            key=gate.request_key(envelope["scope"],envelope["generation"])
            self.assertTrue(url.endswith(key))
            # Native worker must own EX through receipt processing.
            with m.open_lease(self.lease) as sh:
                with self.assertRaises(BlockingIOError):fcntl.flock(sh.fileno(),fcntl.LOCK_SH|fcntl.LOCK_NB)
            self.write("stopped","return")  # coordinator requests handback while EX active
            self.assertFalse(self.observation()["safe"])
            return 200,{"result":{"protocol":"openviking-commit-receipt-v1","request_key":key,
                "scope_json":json.dumps(envelope["scope"],sort_keys=True,separators=(",",":")),
                "body_digest":envelope["body_digest"],"state":"terminal","task_id":None,
                "outcome":"skipped","release_proven":1}}
        with patch.object(self.worker,"_active_harness_processes",return_value=[]), \
             patch.object(self.worker,"_metrics",return_value=(0,0)), \
             patch.object(self.worker,"_verified_claim_binding",return_value=True), \
             patch.object(self.worker,"_auth_headers",return_value={}), \
             patch.object(gate,"json_request",side_effect=receipt) as transport:
            self.assertFalse(self.worker.tick()) # canonical quiet initialization
            self.assertTrue(self.worker.tick())
            self.assertEqual(transport.call_count,1)
            self.assertTrue(self.observation()["safe"])
            self.assertEqual(self.observation()["terminal_total"],1)
            self.assertIsNone(self.db.next_ready())
            self.assertEqual(self.db.list_rows()[0]["last_terminal_outcome"],"skipped")
            self.db.enqueue({k:v for k,v in self.scope.items() if k!="session_id"},"second-disposable",0,{},"fixture")
            self.assertTrue(self.observation()["ready"])
            self.assertFalse(self.worker.tick());self.assertEqual(transport.call_count,1)
            self.assertEqual(self.db.next_ready()["session_id"],"second-disposable")
    def test_native_mixed_arbitration_is_not_ov_terminal_progress(self):
        # Exercise the existing shared queue and actual native arbitration.
        # A legacy Graphiti claim is not an OV terminal generation advance.
        from shared_work import SharedWorkQueue
        self.worker.shared = SharedWorkQueue(self.db)
        self.worker.cfg = dataclasses.replace(self.cfg, graphiti_enabled=True)
        class Adapter:
            def submit(self, candidate):return candidate["key"]
            def poll(self, key):return {"backend_identity":key,"status":"completed","persisted":True}
        self.worker.graphiti_adapter = Adapter()
        self.worker._last_class = "OPENVIKING_SESSION_COMMIT"
        with self.db.connect() as conn:
            conn.execute("""INSERT INTO memory_work(work_key,work_class,source_event_id,source_session_id,
                destination_scope,logical_digest,candidate_json,status,created_at,updated_at)
                VALUES('fixture-graph','GRAPHITI_EPISODE_INGEST','fixture-event','fixture-session',
                'fixture-scope','fixture-digest','{"key":"fixture-graph"}','queued',1,1)""")
        self.write("draining","ov")
        def receipt(method,url,**kwargs):
            self.assertEqual(method,"POST")
            envelope=kwargs["body"]
            key=gate.request_key(envelope["scope"],envelope["generation"])
            return 200,{"result":{"protocol":"openviking-commit-receipt-v1","request_key":key,
                "scope_json":json.dumps(envelope["scope"],sort_keys=True,separators=(",",":")),
                "body_digest":envelope["body_digest"],"state":"terminal","task_id":None,
                "outcome":"skipped","release_proven":1}}
        with patch.object(self.worker,"_active_harness_processes",return_value=[]), \
             patch.object(self.worker,"_metrics",return_value=(0,0)), \
             patch.object(self.worker,"_verified_claim_binding",return_value=True), \
             patch.object(self.worker,"_auth_headers",return_value={}), \
             patch.object(gate,"json_request",side_effect=receipt) as transport:
            self.assertFalse(self.worker.tick())
            self.assertTrue(self.worker.tick())
            self.assertEqual(transport.call_count,0)
            with self.db.connect() as conn:
                self.assertEqual(conn.execute("SELECT status FROM memory_work WHERE work_key='fixture-graph'").fetchone()[0],"completed")
            self.assertEqual(self.observation()["terminal_total"],0)
            self.assertTrue(self.observation()["ready"])
            self.assertFalse(self.worker.tick())
            self.assertTrue(self.worker.tick())
            self.assertEqual(transport.call_count,1)
            self.assertEqual(self.observation()["terminal_total"],1)
            self.assertTrue(self.observation()["safe"])

    def test_native_unknown_never_safe(self):
        with self.worker._try_exclusive_lock():
            row=self.db.claim(self.db.next_ready())
            attempt=self.db.attempt(row)
            with self.db.connect() as conn:
                conn.execute("UPDATE commit_attempts SET submitted=1 WHERE request_key=?",(attempt["request_key"],))
            self.db.mark_unknown(row)
        self.write("stopped","return")
        self.assertFalse(self.observation()["safe"])
        self.assertIsNone(self.worker._try_exclusive_lock())
        with self.worker._try_exclusive_lock(reconcile=True):pass
        def receipt(method,url,**kwargs):
            self.assertEqual(method,"GET")
            self.assertTrue(url.endswith(attempt["request_key"]))
            with m.open_lease(self.lease) as sh:
                with self.assertRaises(BlockingIOError):fcntl.flock(sh.fileno(),fcntl.LOCK_SH|fcntl.LOCK_NB)
            return 200,{"result":{"protocol":"openviking-commit-receipt-v1","request_key":attempt["request_key"],
                "scope_json":json.dumps(self.scope,sort_keys=True,separators=(",",":")),
                "body_digest":attempt["body_digest"],"state":"terminal","task_id":None,
                "outcome":"skipped","release_proven":1}}
        with patch.object(self.worker,"_active_harness_processes",return_value=[]), \
             patch.object(self.worker,"_receipt_recovery_admitted",return_value=False), \
             patch.object(self.worker,"_auth_headers",return_value={}), \
             patch.object(gate,"json_request",side_effect=receipt) as transport:
            self.worker.tick()
            self.assertEqual(transport.call_count,1)
            self.assertTrue(self.observation()["safe"])
    def test_native_http_identity_and_contract(self):
        server=gate.GateServer(self.cfg,self.db,self.worker)
        self.addCleanup(server.server_close)
        self.worker.cfg=dataclasses.replace(self.cfg,listen_port=server.server_port)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        def stop():server.shutdown();thread.join(timeout=3)
        self.addCleanup(stop)
        self.assertTrue(m.listener_owned(os.getpid(),server.server_port))
        c=m.Client(self.worker.cfg,gate.GATE_SOURCE_SHA256)
        with patch.object(m,"_managed_pid",return_value=os.getpid()):
            result=c.observe();self.assertTrue(result["ready"])
            self.assertNotIn("disposable-session",repr(result))
            with self.assertRaises(m.ContractError):m.Client(self.worker.cfg,"0"*64).observe()


if __name__=="__main__":unittest.main()
