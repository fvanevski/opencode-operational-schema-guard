"""#118 gate-owned status, journal reservation and canonical SH handback.

No worker, claim, receipt lookup, or lock-file creation in this module.
The coordinator's temporary SH is never a substitute for the service's SH.
"""
from __future__ import annotations

from contextlib import contextmanager
import fcntl
import hashlib
import http.client
import json
import math
import os
from pathlib import Path
import socket
import stat
import subprocess
import time

SCHEMA = "ghdev118-maintenance-v1"
JOURNAL_SCHEMA = "ghdev-idle-window-v1"
STATES = {"idle", "preparing", "stopping", "stopped", "draining", "unsafe", "starting"}
LOADED_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


class ContractError(RuntimeError):
    pass


class Unavailable(ContractError):
    pass


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def identity(path, *, private=False):
    s = Path(path).lstat()
    if (not stat.S_ISREG(s.st_mode) or s.st_uid != os.getuid()
            or s.st_mode & (0o077 if private else 0o022)):
        raise ContractError("unsafe maintenance authority file")
    return [s.st_dev, s.st_ino]


def open_lease(path, expected=None):
    """Open the existing canonical inode; never create or replace a lease."""
    before = identity(path)
    if expected is not None and before != expected:
        raise ContractError("canonical lease identity changed")
    fd = os.open(path, os.O_RDWR | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        s = os.fstat(fd)
        if [s.st_dev, s.st_ino] != before or identity(path) != before:
            raise ContractError("canonical lease changed during open")
        return os.fdopen(fd, "r+")
    except BaseException:
        os.close(fd)
        raise


def journal_allows(path, *, reconcile=False):
    """Called by native gate only *after* acquiring its canonical EX."""
    if not path:
        return True  # unchanged non-coordinated installation
    if not Path(path).is_absolute():
        raise ContractError("maintenance journal path is not absolute")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC), "r") as f:
        s = os.fstat(f.fileno())
        if (not stat.S_ISREG(s.st_mode) or s.st_uid != os.getuid()
                or s.st_mode & 0o077 or s.st_size > 16384):
            raise ContractError("invalid maintenance journal identity")
        j = json.loads(f.read(16385))
    if (not isinstance(j, dict) or j.get("schema") != JOURNAL_SCHEMA
            or j.get("state") not in STATES or not isinstance(j.get("attempt"), str)
            or not j["attempt"]):
        raise ContractError("invalid maintenance journal")
    state, work = j["state"], j.get("work_class")
    if state == "idle":
        return True
    if state == "draining" and work == "ov":
        return True
    if state == "unsafe" or (state == "stopped" and work == "return"):
        return reconcile  # existing work only; no new claim
    return False  # reservation / preparing / stopping / starting / Graphiti


def next_ready(conn, now):
    # Same selection for native Worker and the maintenance projection.
    return conn.execute("""
        SELECT * FROM intents WHERE state='pending'
          AND requested_generation > processed_generation AND next_attempt_at <= ?
        ORDER BY first_requested_at, last_requested_at LIMIT 1
    """, (now,)).fetchone()


def _one(conn, sql):
    return conn.execute(sql).fetchone() is not None


def snapshot(conn, cfg, now):
    """One native DB snapshot. No row bodies or identity fields leave it.

    Safe release matches the installed admission_exec required-contract checks;
    the independent native startup gate remains authoritative. Due work is not
    a tenant-binding attestation: the native worker still verifies the backend.
    """
    contract = conn.execute("SELECT required FROM admission_contract WHERE version=1").fetchone()
    hold = conn.execute("SELECT held FROM recovery_hold WHERE singleton=1").fetchone()
    if contract is None or contract[0] != 1 or hold is None or hold[0] not in (0, 1):
        raise ContractError("missing sticky admission/hold authority")
    shared = _one(conn, "SELECT 1 FROM sqlite_master WHERE type='table' AND name='memory_work'")
    if cfg.graphiti_enabled and not shared:
        raise ContractError("missing shared work authority")
    unsafe = (_one(conn, "SELECT 1 FROM intents WHERE state IN ('unknown','inflight') LIMIT 1")
              or _one(conn, "SELECT 1 FROM commit_attempts WHERE resolved=0 LIMIT 1")
              or (shared and _one(conn, "SELECT 1 FROM memory_work WHERE status IN ('admitted','processing','blocked_reconcile') LIMIT 1")))
    if (_one(conn, "SELECT 1 FROM intents WHERE state IS NULL OR state NOT IN ('pending','inflight','unknown','complete','failed','dead') LIMIT 1")
            or _one(conn, "SELECT 1 FROM commit_attempts WHERE resolved IS NULL OR resolved NOT IN (0,1) OR submitted IS NULL OR submitted NOT IN (0,1) LIMIT 1")):
        raise ContractError("unrecognized queue/attempt state")
    if shared and _one(conn, "SELECT 1 FROM memory_work WHERE status IS NULL OR status NOT IN ('deferred_unverified','queued','admitted','processing','blocked_reconcile','completed','failed','cancelled') LIMIT 1"):
        raise ContractError("unrecognized shared work state")
    # Native complete/task_failed advance the terminal generation; enqueue,
    # backoff, an absent receipt, and a pre-submission retry do not. This is
    # a scheduling watermark only, not a receipt identity or release proof.
    if _one(conn, "SELECT 1 FROM intents WHERE last_terminal_generation IS NOT NULL "
                  "AND (typeof(last_terminal_generation)!='integer' OR last_terminal_generation<0) LIMIT 1"):
        raise ContractError("invalid native terminal generation")
    terminal_total = conn.execute("SELECT COALESCE(SUM(last_terminal_generation),0) FROM intents").fetchone()[0]
    row = next_ready(conn, now)
    head = None
    valid = False
    if row is not None:
        # Native _verified_claim_binding requires account, user_id, session_id;
        # actor_peer is an identity component but is allowed to be empty.
        valid = all(isinstance(row[k], str) and row[k] and row[k] == row[k].strip()
                    for k in ("account", "user_id", "session_id"))
        valid = bool(valid and isinstance(row["actor_peer"], str)
                     and type(row["requested_generation"]) is int and row["requested_generation"] > 0)
        head = hashlib.sha256(json.dumps([row[k] for k in (
            "account", "user_id", "actor_peer", "session_id", "requested_generation",
            "attempts", "next_attempt_at")], ensure_ascii=True, allow_nan=False).encode()).hexdigest()
    reason = ("unresolved" if unsafe else "disabled" if not (cfg.drain_enabled and cfg.receipts_enabled)
              else "held" if hold[0] else "not_due" if row is None else
              "invalid_tenant" if not valid else "due")
    return {"safe": not unsafe, "ready": reason == "due", "head": head, "reason": reason,
            "terminal_total": terminal_total}


def contract(cfg, gate_sha):
    if (not cfg.maintenance_journal or not Path(cfg.maintenance_journal).is_absolute()
            or cfg.listen_host != "127.0.0.1"):
        raise ContractError("coordinated gate requires local journal and listener")
    timings = {k: getattr(cfg, k) for k in ("quiet_grace_seconds", "inter_entry_grace_seconds",
        "poll_seconds", "request_timeout_seconds", "task_timeout_seconds", "retry_max_seconds")}
    if any(type(v) not in (int, float) or not math.isfinite(v) or v < 0 for v in timings.values()):
        raise ContractError("invalid native worker timings")
    if min(timings[k] for k in ("poll_seconds", "request_timeout_seconds", "task_timeout_seconds", "retry_max_seconds")) <= 0:
        raise ContractError("invalid native worker timeout")
    return {"schema": SCHEMA, "gate_sha256": gate_sha, "helper_sha256": LOADED_SHA256, "config_sha256": cfg.maintenance_config_sha256,
            "journal_sha256": hashlib.sha256(str(Path(cfg.maintenance_journal).resolve()).encode()).hexdigest(),
            "lock": identity(cfg.lock_file), "database": identity(cfg.database, private=True),
            "timings": timings, "drain": cfg.drain_enabled, "receipts": cfg.receipts_enabled,
            "graphiti": cfg.graphiti_enabled}


def observe_gate(worker, gate_sha):
    # Use the native gate's established WAL connection, not the diagnostic's
    # external read-only open (which deliberately forbids sidecar creation).
    before = contract(worker.cfg, gate_sha)
    if identity(worker.db.path, private=True) != before["database"]:
        raise ContractError("native worker database differs from config")
    with worker.db.connect() as conn:
        conn.execute("PRAGMA query_only=ON")
        conn.execute("BEGIN")
        result = snapshot(conn, worker.cfg, time.time())
    if contract(worker.cfg, gate_sha) != before:
        raise ContractError("native authority changed during observation")
    return {"contract": before, "pid": os.getpid(), **result}


def _managed_pid(unit):
    p = subprocess.run(["/usr/bin/systemctl", "--user", "show", unit,
                        "-p", "ActiveState", "-p", "MainPID"], capture_output=True,
                       text=True, check=False, timeout=8)
    data = dict(line.split("=", 1) for line in p.stdout.splitlines() if "=" in line)
    pid = data.get("MainPID", "")
    if p.returncode or data.get("ActiveState") != "active" or not pid.isdecimal() or int(pid) <= 0:
        raise Unavailable("managed gate PID unavailable")
    return int(pid)


def listener_owned(pid, port):
    # Exact IPv4 loopback listener owned by the systemd MainPID. A self-reported
    # PID or an HTTP response alone is not authentication of the local producer.
    address = socket.inet_aton("127.0.0.1")[::-1].hex().upper() + f":{port:04X}"
    lines = Path(f"/proc/{pid}/net/tcp").read_text().splitlines()[1:]
    inodes = {p[9] for line in lines if len(p := line.split()) > 9 and p[1] == address and p[3] == "0A"}
    if len(inodes) != 1:
        return False
    expected = "socket:[" + next(iter(inodes)) + "]"
    for fd in Path(f"/proc/{pid}/fd").iterdir():
        try:
            if os.readlink(fd) == expected:
                return True
        except FileNotFoundError:
            continue
    return False


def process_has_sh(pid, expected):
    """Prove a separate managed flock parent's READ lease on the actual inode."""
    try:
        infos = list(Path(f"/proc/{int(pid)}/fdinfo").iterdir())
    except FileNotFoundError:
        return False
    for info in infos:
        try:
            s = Path(f"/proc/{int(pid)}/fd/{info.name}").stat()
            if [s.st_dev, s.st_ino] != expected:
                continue
            for line in info.read_text().splitlines():
                p = line.split()
                if (len(p) == 9 and p[0] == "lock:" and p[2:5] == ["FLOCK", "ADVISORY", "READ"]
                        and p[5] == str(pid) and p[7:] == ["0", "EOF"]):
                    return True
        except FileNotFoundError:
            continue
    return False


class Client:
    Unavailable = Unavailable

    def __init__(self, cfg, gate_sha):
        self.cfg = cfg
        self.gate_sha = gate_sha
        self.expected = contract(cfg, gate_sha)
        t = self.expected["timings"]
        grace = max(t["quiet_grace_seconds"], t["inter_entry_grace_seconds"])
        self.opportunity = grace + 3*t["poll_seconds"] + t["request_timeout_seconds"] + 5
        self.handoff = t["task_timeout_seconds"] + 3*t["request_timeout_seconds"] + 2*grace + 3*t["poll_seconds"] + 5
        self.cooldown = t["retry_max_seconds"]

    def observe(self):
        if contract(self.cfg, self.gate_sha) != self.expected:
            raise ContractError("local gate contract identity changed")
        try:
            pid = _managed_pid("openviking-commit-gate.service")
            if not listener_owned(pid, self.cfg.listen_port):
                raise Unavailable("managed gate listener unavailable")
            conn = http.client.HTTPConnection("127.0.0.1", self.cfg.listen_port, timeout=5)
            try:
                conn.request("GET", "/__commit_gate/maintenance", headers={"Accept": "application/json"})
                r = conn.getresponse()
                if r.status != 200:
                    raise Unavailable("native maintenance observation unavailable")
                raw = r.read(16385)
                if len(raw) > 16384:
                    raise ContractError("oversized native maintenance projection")
                data = json.loads(raw)
            finally:
                conn.close()
            if _managed_pid("openviking-commit-gate.service") != pid or not listener_owned(pid, self.cfg.listen_port):
                raise Unavailable("managed gate identity changed during observation")
        except (OSError, subprocess.SubprocessError, http.client.HTTPException, ValueError) as exc:
            raise Unavailable("native maintenance observation unavailable") from exc
        if (contract(self.cfg, self.gate_sha) != self.expected or not isinstance(data, dict)
                or data.get("pid") != pid or data.get("contract") != self.expected):
            raise ContractError("native maintenance source/config contract mismatch")
        safe, ready, head, reason = (data.get(k) for k in ("safe", "ready", "head", "reason"))
        terminal_total = data.get("terminal_total")
        if (type(terminal_total) is not int or terminal_total < 0
                or type(safe) is not bool or type(ready) is not bool or (ready and (not safe or head is None))
                or ready != (reason == "due") or safe != (reason != "unresolved")
                or reason not in {"unresolved", "disabled", "held", "not_due", "invalid_tenant", "due"}
                or (head is not None and (not isinstance(head, str) or len(head) != 64
                    or any(ch not in "0123456789abcdef" for ch in head)))):
            raise ContractError("invalid native maintenance projection")
        return data

    @contextmanager
    def bridge(self):
        with open_lease(self.cfg.lock_file, self.expected["lock"]) as handle:
            try:
                fcntl.flock(handle.fileno(), fcntl.LOCK_SH | fcntl.LOCK_NB)
            except BlockingIOError:
                yield False
                return
            if identity(self.cfg.lock_file) != self.expected["lock"]:
                raise ContractError("canonical lease changed at SH acquisition")
            yield True  # close only our descriptor on exit

    def require_service_sh(self, pid):
        if (int(pid) == os.getpid() or identity(self.cfg.lock_file) != self.expected["lock"]
                or not process_has_sh(pid, self.expected["lock"])):
            raise ContractError("managed service independent SH not proven")

    def require_service_released(self, pid):
        if (identity(self.cfg.lock_file) != self.expected["lock"]
                or process_has_sh(pid, self.expected["lock"])):
            raise ContractError("stopped service SH release not proven")
