"""#118 coordinator lifecycle regressions; no host services or live data."""
from contextlib import contextmanager
from pathlib import Path
import sys
import tempfile
import unittest

# The installed controller remains in its original repository location.
d1 = Path(__file__).resolve().parent.parent / "issue-108/d1"
if d1.is_dir():sys.path.insert(0,str(d1))
import idle_window as m
from test_idle_window import FakeHost


class Clock:
    def __init__(self):self.t=100.0
    def now(self):return self.t
    def sleep(self,n):self.t+=n


class Client:
    class Unavailable(RuntimeError):pass
    def __init__(self, host, journal, *, ready=True, behavior="progress"):
        self.host=host;self.journal=journal;self.ready=ready;self.behavior=behavior
        self.opportunity=3;self.handoff=4;self.cooldown=15
        self.held=False;self.polls=0;self.bridges=0;self.terminal_total=0;self.head="head"
    def observe(self):
        j=m._safe_journal(self.journal)
        if j["state"]=="draining" and j.get("work_class")=="ov":
            self.polls+=1
            if self.behavior=="unknown":return {"safe":False,"ready":False,"head":None,"terminal_total":0}
            if self.behavior in ("progress","contended","race","progress_still_due"):
                self.terminal_total=1
                self.ready=self.behavior=="progress_still_due"
            if self.behavior=="churn":self.head=str(self.polls)
            if self.behavior=="not_due":self.ready=False
            if self.behavior=="regress":self.terminal_total=-1
        if j.get("work_class")=="return" and self.behavior=="unknown":
            return {"safe":False,"ready":False,"head":None,"terminal_total":0}
        if j.get("work_class")=="return" and self.behavior=="race" and self.held and self.bridges==1:
            return {"safe":False,"ready":False,"head":None,"terminal_total":self.terminal_total}
        return {"safe":True,"ready":self.ready,"head":self.head if self.ready else None,"terminal_total":self.terminal_total}
    @contextmanager
    def bridge(self):
        assert m._safe_journal(self.journal).get("work_class")=="return"
        self.bridges+=1
        self.held=not(self.behavior=="contended" and self.bridges==1)
        try:yield self.held
        finally:self.held=False
    def require_service_sh(self,pid):
        if pid=="12345":
            assert self.held,"backend restart not covered by SH bridge"
            if self.behavior=="no_sh":raise m.Blocked("missing independent SH")
    def require_service_released(self,pid):
        assert self.host.service=="inactive"


class Host(FakeHost):
    def __init__(self,journal,*,ov=True,behavior="progress",graphiti=False,fail=None,result=0):
        super().__init__(work=graphiti,fail=fail,result=result)
        self.client=Client(self,journal,ready=ov,behavior=behavior)
        self.journal=journal
    def ov_client(self):return self.client
    def start(self):
        assert self.client.held
        assert m._safe_journal(self.journal)["state"]=="starting"
        super().start()
    def drain(self):
        assert m._safe_journal(self.journal).get("work_class")=="graphiti"
        assert not self.client.held
        return super().drain()


class Coordinated(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        root=Path(self.temp.name);self.journal=root/"journal";self.clock=Clock()
        trusted=root/"source";trusted.write_text("fixture")
        self.cfg={"journal":str(self.journal),"coordinator_lock":str(root/"lock"),
            "pinned_files":{str(trusted):m._sha256(str(trusted))},"quiet_seconds":0,"ov_coordination":True}
        m._write_journal(self.journal,"idle","fixture","initial")
    def cycle(self,host):
        return m.run_coordinated_cycle(self.cfg,host,sleep=self.clock.sleep,now=self.clock.now,wall=self.clock.now)
    def state(self):return m._safe_journal(self.journal)
    def host(self,**kwargs):return Host(self.journal,**kwargs)
    def test_no_work(self):
        h=self.host(ov=False);self.assertEqual(self.cycle(h),"no_work");self.assertNotIn("stop",h.events)
    def test_ov_only_never_invokes_graphiti(self):
        h=self.host();self.assertEqual(self.cycle(h),"ov_window_returned")
        self.assertNotIn("drain",h.events);self.assertEqual(h.events.count("start"),1)
        self.assertEqual(self.state()["state"],"idle");self.assertEqual(self.state()["last_class"],"ov")
    def test_graphiti_only_and_terminal_retry(self):
        h=self.host(ov=False,graphiti=True,result=4)
        self.assertEqual(self.cycle(h),"safe_local_retry");self.assertEqual(h.events.count("drain"),1)
        self.assertEqual(self.state()["last_class"],"graphiti")
    def test_mixed_alternates_completed_opportunities(self):
        for work in ("ov","graphiti","ov"):
            h=self.host(graphiti=True);self.cycle(h)
            self.assertEqual(self.state()["last_class"],work)
            self.assertEqual(h.events.count("drain"),int(work=="graphiti"))
    def test_no_progress_cooldown_does_not_block_graphiti(self):
        h=self.host(behavior="none");self.assertEqual(self.cycle(h),"ov_window_deferred")
        self.assertGreater(self.state()["ov_retry_at"],self.clock.now())
        h=self.host();self.assertEqual(self.cycle(h),"no_work");self.assertNotIn("stop",h.events)
        h=self.host(graphiti=True);self.assertEqual(self.cycle(h),"completed")
        self.assertEqual(h.events.count("drain"),1)
    def test_due_head_churn_does_not_end_window_or_skip_cooldown(self):
        h=self.host(behavior="churn")
        self.assertEqual(self.cycle(h),"ov_window_deferred")
        self.assertGreaterEqual(h.client.polls,4)
        self.assertGreater(self.state()["ov_retry_at"],self.clock.now())
    def test_terminal_advance_with_same_due_head_returns_without_cooldown(self):
        h=self.host(behavior="progress_still_due")
        self.assertEqual(self.cycle(h),"ov_window_returned")
        self.assertEqual(h.client.polls,1)
        self.assertEqual(self.state()["ov_retry_at"],0)
    def test_not_due_without_terminal_progress_is_safe_deferral(self):
        h=self.host(behavior="not_due")
        self.assertEqual(self.cycle(h),"ov_window_deferred")
        self.assertGreater(self.state()["ov_retry_at"],self.clock.now())
    def test_regressed_terminal_watermark_fails_closed(self):
        h=self.host(behavior="regress")
        with self.assertRaisesRegex(m.Blocked,"watermark regressed"):self.cycle(h)
        self.assertEqual(self.state()["state"],"unsafe")
        self.assertNotIn("start",h.events)
    def test_unknown_does_not_poll_sh_or_restart(self):
        h=self.host(behavior="unknown")
        with self.assertRaisesRegex(m.Blocked,"handback not proven"):self.cycle(h)
        self.assertEqual(h.client.bridges,0);self.assertNotIn("start",h.events)
        self.assertEqual(self.state()["state"],"unsafe")
    def test_competing_ex_and_race_recheck(self):
        for behavior in ("contended","race"):
            with self.subTest(behavior=behavior):
                h=self.host(behavior=behavior);self.assertEqual(self.cycle(h),"ov_window_returned")
                self.assertGreaterEqual(h.client.bridges,2);self.assertEqual(h.events.count("start"),1)
    def test_pre_ex_typed_scheduler_defers_without_work(self):
        h=self.host(fail="pre_ex_scheduler_busy")
        self.assertEqual(self.cycle(h),"scheduler_deferred");self.assertEqual(h.client.polls,0)
        self.assertNotIn("last_class",self.state());self.assertNotIn("drain",h.events)
    def test_post_ex_typed_scheduler_preserved(self):
        h=self.host(ov=False,graphiti=True,fail="post_ex_scheduler_busy")
        self.assertEqual(self.cycle(h),"completed");self.assertEqual(h.events.count("start"),1)
    def test_unclassified_and_unknown_graphiti_fail_closed(self):
        for failure,result in (("post_stop_unclassified",0),("post_ex_unclassified",0),(None,3)):
            with self.subTest(failure=failure,result=result):
                h=self.host(ov=False,graphiti=True,fail=failure,result=result)
                with self.assertRaises(m.Blocked):self.cycle(h)
                self.assertEqual(self.state()["state"],"unsafe");self.assertNotIn("start",h.events)
                self.journal.unlink()  # fresh disposable subcase, including retry metadata
                m._write_journal(self.journal,"idle","fixture","test-only reset")
    def test_missing_independent_sh_and_restart_failure_never_reopen(self):
        for behavior,fail in (("no_sh",None),("progress","restart")):
            with self.subTest(behavior=behavior,fail=fail):
                h=self.host(behavior=behavior,fail=fail)
                with self.assertRaises(m.Blocked):self.cycle(h)
                self.assertEqual(self.state()["state"],"unsafe")
                self.assertEqual(h.events.count("start"),1)
                self.journal.unlink()  # fresh disposable subcase, including retry metadata
                m._write_journal(self.journal,"idle","fixture","test-only reset")


if __name__=="__main__":unittest.main()
