#!/usr/bin/env python3
"""Bounded OpenCode/curator maintenance window for GHDEV #108.

The persistent service's own SH flock remains UNCHANGED. A separate loopback
ingress fence switches to fail-closed before native/scheduler quiescence checks,
then we stop the backend before the curator obtains canonical EX. The fence
remains closed through curation and backend restart.

A durable restart fence prevents service startup after interrupted/uncertain
maintenance. This is a reversible availability trade-off, not request-level
admission and not an excuse to cancel a busy native session.
"""
from __future__ import annotations

import argparse
import base64
from contextlib import contextmanager
import fcntl
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.request
import uuid

SCHEMA = "ghdev-idle-window-v1"
ALLOWED_STATES = {"idle", "preparing", "stopping", "stopped", "draining", "unsafe", "starting"}

class Blocked(RuntimeError):
    pass


class SchedulerBusy(Blocked):
    """Canonical model scheduler has active/waiting inference, not remote ambiguity."""
    pass


def _read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _read_config(path: Path):
    st=path.lstat()
    if not path.is_file() or path.is_symlink() or st.st_uid!=os.getuid() or st.st_mode & 0o077:
        raise Blocked("unsafe owner-only window configuration")
    return _read_json(path)


def _safe_journal(path: Path):
    try:
        s = path.lstat()
    except FileNotFoundError:
        return None
    if not path.is_file() or path.is_symlink() or s.st_uid != os.getuid() or s.st_mode & 0o077:
        raise Blocked("unsafe maintenance journal identity/permissions")
    obj = _read_json(path)
    if not isinstance(obj, dict) or obj.get("schema") != SCHEMA or obj.get("state") not in ALLOWED_STATES:
        raise Blocked("invalid maintenance journal: fail closed")
    if ("last_class" in obj and obj["last_class"] not in ("ov", "graphiti")):
        raise Blocked("invalid maintenance fairness metadata")
    if "ov_retry_at" in obj and (type(obj["ov_retry_at"]) not in (float, int)
            or not math.isfinite(obj["ov_retry_at"]) or obj["ov_retry_at"] < 0):
        raise Blocked("invalid maintenance retry metadata")
    return obj


def check_start(path: Path):
    journal = _safe_journal(path)
    if journal is None or journal["state"] not in ("idle", "starting"):
        raise Blocked("maintenance journal absent/active: service start denied")
    return True


def _write_journal(path: Path, state: str, attempt: str, reason: str, *, work_class=None, last_class=None, ov_retry_at=None):
    if state not in ALLOWED_STATES:
        raise ValueError("unknown journal state")
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    current = _safe_journal(path)
    if current is not None and current["state"] not in ALLOWED_STATES:
        raise Blocked("journal cannot be updated")
    record = {"schema":SCHEMA, "state":state, "attempt":attempt,
              "reason":reason, "time":time.time()}
    if current is not None:
        record.update({key:current[key] for key in ("last_class", "ov_retry_at") if key in current})
    if work_class is not None:
        if work_class not in ("ov", "graphiti", "return"):
            raise Blocked("invalid maintenance work class")
        record["work_class"] = work_class
    if last_class is not None:
        record["last_class"] = last_class
    if ov_retry_at is not None:
        record["ov_retry_at"] = ov_retry_at
    content = json.dumps(record, sort_keys=True, allow_nan=False) + "\n"
    tmp = path.with_name(path.name + "." + attempt + ".new")
    fd = os.open(tmp, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(content); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
        parent_fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try: os.fsync(parent_fd)
        finally: os.close(parent_fd)
    finally:
        if tmp.exists(): tmp.unlink()


@contextmanager
def _owner_lock(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        st = os.fstat(fd)
        if st.st_uid != os.getuid() or st.st_mode & 0o077:
            raise Blocked("unsafe coordinator lock")
        try: fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as e: raise Blocked("another maintenance coordinator active") from e
        yield
    finally:
        os.close(fd)


def _sha256(path: str):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _assert_identities(cfg):
    for path, expected in cfg["pinned_files"].items():
        if not Path(path).is_file() or _sha256(path) != expected:
            raise Blocked("source/config identity mismatch: " + path)


def _load_gate_source(source, name):
    """Load the pinned gate with its sibling receipt protocol on the import path.

    This mirrors the existing post-exit wrapper's import rule. Authentication
    of source identity is performed by the caller before this helper is used.
    """
    parent = str(Path(source).resolve(strict=True).parent)
    if parent not in sys.path:
        sys.path.insert(0, parent)
    spec = importlib.util.spec_from_file_location(name, source)
    if spec is None or spec.loader is None:
        raise Blocked("gate source unavailable")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _assert_config(cfg):
    required = ("journal", "coordinator_lock", "service_unit", "service_port", "service_url", "ingress_status_url",
                "status_argv", "drain_argv", "gate_source", "gate_config", "pinned_files")
    if any(k not in cfg for k in required): raise Blocked("missing coordinator configuration")
    if (cfg["service_unit"] != "opencode-serve.service" or
        cfg["service_url"] != "http://127.0.0.1:49375" or
        cfg["service_port"] != 49375 or
        cfg["ingress_status_url"] != "http://127.0.0.1:49374/__ghdev_ingress/status") :
        raise Blocked("unexpected shared-service identity")
    if not isinstance(cfg["pinned_files"],dict) or not cfg["pinned_files"]:
        raise Blocked("source pins required")
    if type(cfg.get("ov_coordination", False)) is not bool:
        raise Blocked("invalid coordinated maintenance opt-in")
    for key in ("status_argv", "drain_argv"):
        if not isinstance(cfg[key],list) or not cfg[key] or any(not isinstance(x,str) for x in cfg[key]):
            raise Blocked("invalid argv list")
    if (not Path(cfg["status_argv"][0]).is_absolute() or
        Path(cfg["status_argv"][0]).name not in ("node", "nodejs") or
        cfg["drain_argv"][0] != "/usr/bin/python3"):
        raise Blocked("unexpected tool argv")


def _run(argv, *, timeout=None):
    return subprocess.run(argv, check=False, capture_output=True, text=True, timeout=timeout)


class Host:
    def __init__(self, cfg): self.cfg = cfg
    def active(self):
        p = _run(["/usr/bin/systemctl", "--user", "show", self.cfg["service_unit"],
                  "--property=ActiveState", "--property=MainPID"], timeout=15)
        if p.returncode: raise Blocked("service state read unavailable")
        d = dict(x.strip().split("=",1) for x in p.stdout.splitlines() if "=" in x)
        return d.get("ActiveState"), d.get("MainPID")
    def status(self):
        p = _run(self.cfg["status_argv"], timeout=25)
        if p.returncode: raise Blocked("curator read-only status unavailable")
        try: data = json.loads(p.stdout)
        except (ValueError, TypeError) as e: raise Blocked("invalid curator status") from e
        if not isinstance(data,dict) or data.get("group")!="development-knowledge":
            raise Blocked("curator group mismatch")
        queue = data.get("queue",{}).get("counts",{})
        reviews = data.get("counts",{})
        if not isinstance(queue,dict) or not isinstance(reviews,dict): raise Blocked("invalid curation counts")
        for name,count in {**queue, **reviews}.items():
            if not isinstance(count,int) or count<0: raise Blocked("invalid curation count")
        # Only actionable known-local work starts a maintenance window. A
        # deferred/duplicate record is not permission to replay or retry it.
        return any(queue.get(k,0)>0 for k in ("new", "reserved")) or any(
            reviews.get(k,0)>0 for k in ("approved", "retry_authorized", "queued", "submission_unknown"))
    def ov_client(self):
        # Require actual pinned source/config and all local gate dependencies.
        source = Path(self.cfg["gate_source"]).resolve(strict=True)
        config = Path(self.cfg["gate_config"]).resolve(strict=True)
        required = {source, config, *(source.parent / name for name in (
            "ov_maintenance.py", "admission_exec.py", "admission_hold.py",
            "shared_work.py", "receipt_protocol.py", "memory-candidate-v1.schema.json"))}
        pins = {Path(path).resolve(strict=True): digest for path, digest in self.cfg["pinned_files"].items()}
        if not required <= pins.keys():
            raise Blocked("coordinated gate source/config pins incomplete")
        gate = _load_gate_source(str(source), "gh118_gate_reader")
        gate_cfg = gate.Config.load(str(config))
        helper = gate.ov_maintenance
        if (Path(helper.__file__).resolve() != source.parent / "ov_maintenance.py"
                or helper.LOADED_SHA256 != pins[source.parent / "ov_maintenance.py"]
                or gate.GATE_SOURCE_SHA256 != pins[source]
                or gate_cfg.maintenance_config_sha256 != pins[config]
                or not gate_cfg.maintenance_journal
                or Path(gate_cfg.maintenance_journal).resolve() != Path(self.cfg["journal"]).resolve()):
            raise Blocked("coordinated gate source or journal binding mismatch")
        return helper.Client(gate_cfg, pins[source])
    def ingress(self, *, expect_fenced):
        try:
            with urllib.request.urlopen(self.cfg["ingress_status_url"],timeout=5) as r:
                if r.status!=200: raise Blocked("ingress fence status HTTP non-200")
                body=json.loads(r.read(4096))
        except (OSError,ValueError,TimeoutError) as e:
            raise Blocked("ingress fence unavailable") from e
        if (not isinstance(body,dict) or body.get("schema")!="ghdev-ingress-fence-v1" or
            not isinstance(body.get("pid"),int) or body["pid"]<=0 or
            type(body.get("active")) is not int or body["active"]<0 or
            type(body.get("blocked")) is not bool):
            raise Blocked("ingress fence response invalid")
        if body["blocked"] != expect_fenced or body["active"]!=0:
            raise Blocked("inference ingress not quiescent/fenced")
        return body["pid"]
    def sessions_idle(self):
        # Stock OpenCode 2.3.0 exposes process-owned foreground drains here,
        # not on the legacy /session/status route (which serves SPA HTML).
        # Empty data => no owned active drain. It is not a durable-queue proof;
        # ingress fencing, the second quiet-grace read and gate/scheduler
        # checks remain separately mandatory before stopping the backend.
        password = os.environ.get("OPENCODE_PASSWORD", "")
        if not password: raise Blocked("service auth absent; session state unverifiable")
        token = base64.b64encode(("opencode:"+password).encode()).decode()
        req = urllib.request.Request(self.cfg["service_url"]+"/api/session/active",
                                     headers={"Authorization":"Basic "+token,
                                              "Accept":"application/json"})
        try:
            with urllib.request.urlopen(req, timeout=8) as r:
                if r.status != 200: raise Blocked("native activity HTTP non-200")
                body = json.loads(r.read(1024*1024))
        except (OSError, ValueError, TimeoutError) as e:
            raise Blocked("native activity unavailable") from e
        if not isinstance(body,dict) or not isinstance(body.get("data"),dict):
            raise Blocked("native activity shape invalid")
        for session_id,state in body["data"].items():
            if not isinstance(session_id,str) or not session_id or not isinstance(state,dict) or state.get("type") != "running":
                raise Blocked("native activity entry invalid")
        if body["data"]:
            raise Blocked("native foreground execution still active")
        # A session background transition removes its foreground drain while
        # a shell/subagent/image Job can keep executing. Model scheduler idle
        # does not prove such host-side work has finished. OpenCode v2.3.0
        # provides a process-scoped running-background-job inventory; require
        # an empty authenticated response before the backend can be stopped.
        # This endpoint is experimental: an unsupported/changed response
        # fails closed instead of silently treating background work as idle.
        jobs_req = urllib.request.Request(
            self.cfg["service_url"]+"/api/experimental/job?status=running",
            headers={"Authorization":"Basic "+token,"Accept":"application/json"})
        try:
            with urllib.request.urlopen(jobs_req, timeout=8) as r:
                if r.status != 200: raise Blocked("native background jobs HTTP non-200")
                jobs_body = json.loads(r.read(1024*1024))
        except (OSError, ValueError, TimeoutError) as e:
            raise Blocked("native background jobs unavailable") from e
        if not isinstance(jobs_body,dict) or not isinstance(jobs_body.get("data"),list):
            raise Blocked("native background jobs shape invalid")
        for job in jobs_body["data"]:
            if not isinstance(job,dict) or job.get("status")!="running":
                raise Blocked("native background job entry invalid")
        if jobs_body["data"]:
            raise Blocked("native background execution still active")
    def gate_idle(self):
        # Same class, state rules and metrics parser as the authenticated
        # existing EX gate/curator. This does NOT acquire/release EX.
        module = _load_gate_source(self.cfg["gate_source"], "gh108_gate_reader")
        from types import SimpleNamespace
        import sqlite3
        gate_cfg=module.Config.load(self.cfg["gate_config"])
        checker=object.__new__(module.Worker)
        checker.cfg=gate_cfg
        def ro_connection():
            from contextlib import contextmanager
            @contextmanager
            def opened():
                uri=Path(gate_cfg.database).resolve(strict=True).as_uri()+"?mode=ro"
                with sqlite3.connect(uri,uri=True,timeout=5) as conn:
                    conn.execute("PRAGMA query_only=ON")
                    yield conn
            return opened()
        checker.db=SimpleNamespace(connect=ro_connection)
        if checker._active_harness_processes(): raise Blocked("interactive harness present")
        if checker._unresolved_graphiti_from_existing_db(): raise Blocked("unresolved Graphiti gate state")
        running, waiting = checker._metrics()
        if running != 0 or waiting != 0: raise SchedulerBusy("inference scheduler busy")
    def stop(self):
        p=_run(["/usr/bin/systemctl","--user","stop",self.cfg["service_unit"]],timeout=45)
        if p.returncode: raise Blocked("service stop failed: " + str(p.returncode))
    def start(self):
        p=_run(["/usr/bin/systemctl","--user","start",self.cfg["service_unit"]],timeout=50)
        if p.returncode: raise Blocked("service restart failed: " + str(p.returncode))
    def listener_down(self):
        with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as sock:
            sock.settimeout(1)
            return sock.connect_ex(("127.0.0.1",int(self.cfg["service_port"]))) != 0
    def drain(self):
        # Canonical existing post-exit wrapper obtains/holds EX and decides
        # whether a remote result is terminal. Never reimplement its semantics.
        return subprocess.run(self.cfg["drain_argv"], check=False).returncode
    def listener_up(self):
        with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as sock:
            sock.settimeout(1)
            return sock.connect_ex(("127.0.0.1",int(self.cfg["service_port"]))) == 0

def wait_for_backend_ready(host, *, timeout_seconds=30.0, poll_seconds=0.25,
                           sleep=time.sleep, now=time.monotonic):
    """Wait for an already-started native backend to become actually available.

    systemctl start can succeed before OpenCode binds its private listener.
    Keep the maintenance journal in 'starting' until the service has a live,
    positive PID and the private listener accepts connections. Never start
    the service again here, release EX, or clear an uncertain journal.
    """
    deadline = now() + timeout_seconds
    while True:
        state, pid = host.active()
        if state == "failed":
            raise Blocked("backend service failed after terminal EX")
        if (state == "active" and isinstance(pid, str) and pid.isdecimal()
                and int(pid) > 0 and host.listener_up()):
            return pid
        if now() >= deadline:
            raise Blocked("backend did not become ready after terminal EX")
        sleep(poll_seconds)


def front_start_ready(cfg, *, timeout_seconds=8.0, sleep=time.sleep):
    """Refuse backend startup unless the real managed ingress fence is live.

    Wants/After starts the fence opportunistically, without propagating its
    subsequent process failure to existing native work. This synchronous
    ExecStartPre check is the independent, fail-closed startup authority.
    Give Type=exec proxy a bounded chance to bind after systemd exec.
    """
    journal=Path(cfg["journal"])
    check_start(journal)
    deadline=time.monotonic()+timeout_seconds
    last=None
    while True:
        # Never carry an earlier positive journal check across a retry.
        check_start(journal)
        current=_safe_journal(journal)
        try:
            p=_run(["/usr/bin/systemctl","--user","show",
                    "ghdev-ingress-fence.service",
                    "--property=ActiveState","--property=MainPID"],timeout=8)
            if p.returncode:
                raise Blocked("ingress fence unit state unavailable")
            fields=dict(s.split("=",1) for s in p.stdout.splitlines() if "=" in s)
            pid_text=fields.get("MainPID","")
            if fields.get("ActiveState")!="active" or not pid_text.isdecimal() or int(pid_text)<=0:
                raise Blocked("ingress fence unit inactive or PID unavailable")
            observed=Host(cfg).ingress(expect_fenced=current["state"]!="idle")
            if observed!=int(pid_text):
                raise Blocked("ingress fence PID differs from managed unit")
            return True
        except Blocked as exc:
            last=exc
        if time.monotonic()>=deadline:
            raise Blocked("ingress fence not healthy for backend startup") from last
        sleep(0.2)


def _restart_after_safe_boundary(host: Host, journal: Path, attempt: str,
                                 reason: str, *, sleep=time.sleep):
    """Reopen only after a proven no-EX or terminal-safe-EX boundary.

    Keep ingress fenced through a single normal SH-gated service start,
    bounded backend readiness, and a final fenced front check. Any failure
    propagates to run_cycle's fail-closed unsafe handler.
    """
    _write_journal(journal, "starting", attempt, reason)
    host.start()
    wait_for_backend_ready(host, sleep=sleep)
    host.ingress(expect_fenced=True)
    _write_journal(journal, "idle", attempt, "backend healthy after safe boundary")


def _choose_work(graphiti, observed, journal, wall):
    ov = observed["ready"] and wall() >= journal.get("ov_retry_at", 0)
    if graphiti and ov:
        return "graphiti" if journal.get("last_class") == "ov" else "ov"
    return "graphiti" if graphiti else "ov" if ov else None


def _terminal_progress(observed, baseline):
    total = observed["terminal_total"]
    if total < baseline:
        raise Blocked("native terminal-generation watermark regressed")
    return total > baseline


def _await_ov_opportunity(client, terminal_before, *, sleep, now):
    """Give native EX/grace/claim a bounded chance; no coordinator SH here.

    Queue-head changes caused by enqueue/coalescing are not progress.
    A native terminal-generation advance is a scheduling hint; the later
    SH-protected native release projection remains indispensable.
    """
    deadline = now() + client.opportunity
    while True:
        try:
            observed = client.observe()
        except client.Unavailable:
            pass
        else:
            if _terminal_progress(observed, terminal_before) or (observed["safe"] and not observed["ready"]):
                return
        remaining = deadline - now()
        if remaining <= 0:
            return
        sleep(min(1.0, remaining))


def _coordinated_return(cfg, host, client, journal, attempt, result, *, work=None,
                        terminal_before=None, sleep, now, wall):
    # Stop new native EX claims before handback, but leave existing receipt
    # reconciliation admitted. A tick that already acquired EX may finish.
    _write_journal(journal, "stopped", attempt, "native handback requested", work_class="return")
    deadline = now() + client.handoff
    while True:
        try:
            observed = client.observe()
        except client.Unavailable:
            observed = None
        if observed is not None and observed["safe"]:
            # Do not poll SH during an unresolved attempt: the native worker
            # needs EX for its own recovery grace. Recheck AFTER acquisition.
            with client.bridge() as acquired:
                if acquired:
                    try:
                        settled = client.observe()
                    except client.Unavailable:
                        settled = None
                    if settled is not None and settled["safe"]:
                        _assert_identities(cfg)
                        try:
                            host.gate_idle()
                        except SchedulerBusy:
                            # #116: only typed scheduler occupancy at an
                            # independently proven safe boundary may defer.
                            pass
                        metadata = {}
                        if work is not None:
                            metadata["last_class"] = work
                        if work == "ov":
                            if not _terminal_progress(settled, terminal_before):
                                result = "ov_window_deferred"
                                metadata["ov_retry_at"] = wall() + client.cooldown
                            else:
                                result = "ov_window_returned"
                                metadata["ov_retry_at"] = 0
                        _write_journal(journal, "starting", attempt, "native safe boundary under SH bridge", **metadata)
                        host.start()
                        pid = wait_for_backend_ready(host, sleep=sleep)
                        client.require_service_sh(pid)
                        _assert_identities(cfg)
                        if not client.observe()["safe"]:
                            raise Blocked("native release changed during backend restart")
                        host.ingress(expect_fenced=True)
                        _write_journal(journal, "idle", attempt, "backend healthy with independent SH", **metadata)
                        return result  # own bridge closes only AFTER independent service SH
        remaining = deadline - now()
        if remaining <= 0:
            raise Blocked("native safe SH handback not proven within bound")
        sleep(min(1.0, remaining))


def run_coordinated_cycle(cfg, host, *, sleep=time.sleep, now=time.monotonic, wall=time.time):
    """One fair work-class opportunity using the existing D1 journal and gate."""
    journal = Path(cfg["journal"])
    with _owner_lock(Path(cfg["coordinator_lock"])):
        check_start(journal)
        initial_journal = _safe_journal(journal)
        if initial_journal["state"] != "idle":
            raise Blocked("coordinated cycle requires an idle journal")
        _assert_identities(cfg)
        client = host.ov_client()
        observed = client.observe()
        if not observed["safe"]:
            raise Blocked("native unresolved state before maintenance")
        work = _choose_work(host.status(), observed, initial_journal, wall)
        if work is None:
            return "no_work"
        active, pid = host.active()
        if active != "active" or not pid or pid == "0":
            raise Blocked("shared service not active")
        client.require_service_sh(pid)
        host.ingress(expect_fenced=False)
        attempt = uuid.uuid4().hex
        _write_journal(journal, "preparing", attempt, "ingress fenced before quiescence", work_class=work)
        try:
            host.ingress(expect_fenced=True)
            host.sessions_idle(); host.gate_idle()
            sleep(float(cfg.get("quiet_seconds", 30)))
            host.ingress(expect_fenced=True)
            host.sessions_idle(); host.gate_idle()
            _assert_identities(cfg)
            observed = client.observe()
            if not observed["safe"]:
                raise Blocked("native unresolved state before stop")
            work = _choose_work(host.status(), observed, initial_journal, wall)
            if work is None:
                _write_journal(journal, "idle", attempt, "work settled before stop")
                return "work_settled"
            if host.active() != (active, pid):
                raise Blocked("managed service changed during quiescence")
            client.require_service_sh(pid)
            _write_journal(journal, "stopping", attempt, "service stop requested", work_class=work)
            host.stop()
            state, stopped_pid = host.active()
            if state != "inactive" or stopped_pid not in ("0", "") or not host.listener_down():
                raise Blocked("service stop not proven; EX forbidden")
            client.require_service_released(pid)
            _write_journal(journal, "stopped", attempt, "listener and process down", work_class=work)
            if not client.observe()["safe"]:
                raise Blocked("native unresolved state after stop")
            try:
                host.gate_idle()
            except SchedulerBusy:
                return _coordinated_return(cfg, host, client, journal, attempt, "scheduler_deferred",
                                           sleep=sleep, now=now, wall=wall)
            _write_journal(journal, "draining", attempt, "canonical work opportunity", work_class=work)
            if work == "graphiti":
                # Gate reserves this window for the existing canonical wrapper.
                result = host.drain()
                if result not in (0, 4):
                    raise Blocked("curator not terminal-safe; do not restart server")
                return _coordinated_return(cfg, host, client, journal, attempt,
                    "completed" if result == 0 else "safe_local_retry", work=work,
                    sleep=sleep, now=now, wall=wall)
            # The existing OV gate alone owns EX, claims and receipt processing.
            _await_ov_opportunity(client, observed["terminal_total"], sleep=sleep, now=now)
            return _coordinated_return(cfg, host, client, journal, attempt, "ov_window_returned",
                work=work, terminal_before=observed["terminal_total"], sleep=sleep, now=now, wall=wall)
        except BaseException as exc:
            state = _safe_journal(journal)["state"]
            if state == "preparing":
                _write_journal(journal, "idle", attempt, "preflight deferred; EX not attempted")
            elif state != "idle":
                _write_journal(journal, "unsafe", attempt, str(exc)[:200])
            raise


def run_cycle(cfg, host: Host, *, sleep=time.sleep):
    if cfg.get("ov_coordination") is True:
        return run_coordinated_cycle(cfg, host, sleep=sleep)
    journal=Path(cfg["journal"])
    coordinator=Path(cfg["coordinator_lock"])
    with _owner_lock(coordinator):
        check_start(journal)
        _assert_identities(cfg)
        if not host.status(): return "no_work"
        active,pid=host.active()
        if active!="active" or not pid or pid=="0": raise Blocked("shared service not active")
        # No inference ingress may be accepted AFTER this atomic write.
        # The proxy admits/records any concurrent earlier request in its
        # active count, which we wait to drain before service stop.
        host.ingress(expect_fenced=False)
        attempt=uuid.uuid4().hex
        _write_journal(journal,"preparing",attempt,"ingress fenced before quiescence")
        try:
            host.ingress(expect_fenced=True)
            host.sessions_idle(); host.gate_idle()
            sleep(float(cfg.get("quiet_seconds",30)))
            host.ingress(expect_fenced=True)
            host.sessions_idle(); host.gate_idle()
            if not host.status():
                _write_journal(journal,"idle",attempt,"work settled before stop")
                return "work_settled"
            _write_journal(journal,"stopping",attempt,"service stop requested")
            host.stop()
            state, stopped_pid=host.active()
            if state!="inactive" or stopped_pid not in ("0","") or not host.listener_down():
                raise Blocked("service stop not proven; EX forbidden")
            _write_journal(journal,"stopped",attempt,"listener and process down")
            # Confirm all inference-capable external workers settled before
            # releasing the original service SH and entering canonical EX.
            try:
                host.gate_idle()
            except SchedulerBusy:
                # The backend is stopped but the curator has NOT run; no
                # remote result exists to reconcile. Do not strand the
                # service merely because a separate model request arrived.
                _restart_after_safe_boundary(
                    host, journal, attempt, "scheduler busy before EX; no drain attempted", sleep=sleep)
                return "scheduler_deferred"
            _write_journal(journal,"draining",attempt,"canonical EX worker in progress")
            result=host.drain()
            if result not in (0,4):
                raise Blocked("curator not terminal-safe; do not restart server")
            try:
                host.gate_idle()  # reconcile/uncertainty checks precede scheduler metrics
            except SchedulerBusy:
                # The canonical drain has already returned a terminal-safe
                # 0/4; the scheduler becoming busy does not unclassify it.
                _restart_after_safe_boundary(
                    host, journal, attempt, "terminal EX; scheduler busy after drain", sleep=sleep)
                return "completed" if result==0 else "safe_local_retry"
            _restart_after_safe_boundary(
                host, journal, attempt, "canonical EX terminal; backend restart", sleep=sleep)
            return "completed" if result==0 else "safe_local_retry"
        except BaseException as exc:
            # Before stop is requested, source and native work are unchanged;
            # it is safe to reopen ingress after a failed preflight. Once we
            # request stop, failure/crash must retain the durable fence.
            state=_safe_journal(journal)["state"]
            if state=="preparing":
                _write_journal(journal,"idle",attempt,"preflight deferred; EX not attempted")
            elif state!="idle":
                _write_journal(journal,"unsafe",attempt,str(exc)[:200])
            raise


def bootstrap(cfg):
    """One-time initialization with a real canonical SH lock, never under EX.

    Requires operator preflight of the original listening service and source
    identities. No missing/corrupted journal can be silently reinitialized.
    """
    target=Path(cfg["journal"])
    if target.exists() or target.is_symlink(): raise Blocked("existing journal: bootstrap forbidden")
    _assert_identities(cfg)
    mod = _load_gate_source(cfg["gate_source"], "gh108_gate_config_init")
    gate=mod.Config.load(cfg["gate_config"])
    lock_path=Path(gate.lock_file)
    if not lock_path.is_file(): raise Blocked("canonical kernel lock unavailable")
    with lock_path.open("a+") as handle:
        try: fcntl.flock(handle,fcntl.LOCK_SH|fcntl.LOCK_NB)
        except BlockingIOError as exc: raise Blocked("EX admission active: cannot bootstrap") from exc
        # A parent/agent operator must have independently proved that this is
        # an initial migration while the original SH-gated server is healthy.
        _write_journal(target,"idle","bootstrap-"+uuid.uuid4().hex,
                       "initial source-authenticated SH-admitted install")
    return True


def main(argv=None):
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("run","check-start","bootstrap"))
    p.add_argument("--config",required=True)
    args=p.parse_args(argv)
    try:
        cfg=_read_config(Path(args.config)); _assert_config(cfg)
        if args.mode=="bootstrap":
            bootstrap(cfg); return 0
        if args.mode=="check-start":
            front_start_ready(cfg); return 0
        result=run_cycle(cfg,Host(cfg))
        print("GH108_IDLE_WINDOW="+result,flush=True)
        return 0
    except Blocked as e:
        print("GH108_IDLE_WINDOW_BLOCKED: "+str(e),file=sys.stderr,flush=True)
        return 75
    except Exception as e:
        print("GH108_IDLE_WINDOW_FAILED: "+type(e).__name__+": "+str(e)[:160],file=sys.stderr,flush=True)
        return 75

if __name__=="__main__": sys.exit(main())
