#!/usr/bin/env python3
"""Materialize the exact #118 native gate candidate in NEW scratch only."""
import argparse
import hashlib
from pathlib import Path

BASE = "c5d7f3f38a75c2dfb9a8e4366ae27b89015f4016d4cc8bbcaaca85401031d928"


def transform(raw):
    if hashlib.sha256(raw).hexdigest() != BASE:
        raise ValueError("native gate base SHA-256 mismatch")
    s = raw.decode("utf-8")

    def replace(old, new):
        nonlocal s
        if s.count(old) != 1:
            raise ValueError("nonunique native gate patch anchor")
        s = s.replace(old, new, 1)

    replace("import admission_hold\n", "import admission_hold\nimport ov_maintenance\n\nGATE_SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()\n")
    replace("    graphiti_production_approved: bool = False\n", "    graphiti_production_approved: bool = False\n    maintenance_journal: str = \"\"\n    maintenance_config_sha256: str = \"\"\n")
    replace('            raw = tomllib.load(handle)\n', '            config_bytes = handle.read()\n        raw = tomllib.loads(config_bytes.decode("utf-8"))\n')
    replace('            graphiti_production_approved=(worker.get("graphiti_production_approved") is True),\n', '''            graphiti_production_approved=(worker.get("graphiti_production_approved") is True),
            maintenance_journal=_expanded(str(worker.get("maintenance_journal", ""))),
            maintenance_config_sha256=hashlib.sha256(config_bytes).hexdigest(),
''')
    replace('''            return conn.execute(
                """
                SELECT * FROM intents
                WHERE state='pending'
                  AND requested_generation > processed_generation
                  AND next_attempt_at <= ?
                ORDER BY first_requested_at, last_requested_at
                LIMIT 1
                """,
                (now,),
            ).fetchone()
''', '''            return ov_maintenance.next_ready(conn, now)
''')
    replace('''            handle = self._try_exclusive_lock()
            if handle is None:
                self._recovery_quiet_since=None
''', '''            handle = self._try_exclusive_lock(reconcile=True)
            if handle is None:
                self._recovery_quiet_since=None
''')
    replace('''                handle = self._try_exclusive_lock()
                if handle is not None:
                    try:
                        receipt = self.graphiti_adapter.poll''', '''                handle = self._try_exclusive_lock(reconcile=True)
                if handle is not None:
                    try:
                        receipt = self.graphiti_adapter.poll''')
    replace('''        lock_handle = self._try_exclusive_lock()
        if lock_handle is None:
''', '''        lock_handle = self._try_exclusive_lock(reconcile=inflight is not None)
        if lock_handle is None:
''')
    replace('''    def _try_exclusive_lock(self):
        path = Path(self.cfg.lock_file)
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        handle = open(path, "a+", encoding="utf-8")
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            return handle
        except BlockingIOError:
            handle.close()
            return None
''', '''    def _try_exclusive_lock(self, *, reconcile=False):
        path = Path(self.cfg.lock_file)
        if self.cfg.maintenance_journal:
            handle = ov_maintenance.open_lease(path)
        else:
            path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            handle = open(path, "a+", encoding="utf-8")
        try:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            if self.cfg.maintenance_journal:
                st = os.fstat(handle.fileno())
                if ov_maintenance.identity(path) != [st.st_dev, st.st_ino]:
                    raise ov_maintenance.ContractError("canonical EX inode changed")
                if not ov_maintenance.journal_allows(self.cfg.maintenance_journal, reconcile=reconcile):
                    handle.close()
                    return None
            return handle
        except BlockingIOError:
            handle.close()
            return None
        except BaseException:
            handle.close()
            raise
''')
    replace('''        if path == "/__commit_gate/health":
''', '''        if path == "/__commit_gate/maintenance":
            worker = self.server.worker
            if (worker is None or not worker.cfg.maintenance_journal
                    or worker.cfg.listen_host != "127.0.0.1" or self.client_address[0] != "127.0.0.1"):
                self._json(404, {"status": "unavailable"})
                return
            try:
                projection = ov_maintenance.observe_gate(worker, GATE_SOURCE_SHA256)
            except Exception:
                # Do not expose queue rows, credentials or exception payloads.
                self._json(503, {"status": "unavailable"})
                return
            self._json(200, projection)
            return
        if path == "/__commit_gate/health":
''')
    return s.encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()
    base = Path(args.base)
    candidate = transform(base.read_bytes())
    helper = Path(__file__).with_name("ov_maintenance.py").read_bytes()
    out = Path(args.output_dir)
    out.mkdir(mode=0o700, parents=False, exist_ok=False)
    for name, data in (("openviking_commit_gate.py", candidate), ("ov_maintenance.py", helper)):
        (out / name).write_bytes(data)
        (out / name).chmod(0o600)
        print(hashlib.sha256(data).hexdigest(), name)


if __name__ == "__main__":
    main()
