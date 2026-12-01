#!/usr/bin/env python3
"""GHDEV #118: diagnostic-only source/queue snapshot. Never a maintenance command.

No gate import, worker construction, receipt request, live flock acquisition,
config execution, database initialization or mutation. Counts are observations,
not admission/terminal authority. Use the actual authenticated installed paths.
"""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import stat
import sys
import time


def identity(path, *, private=False):
    p = Path(path)
    s = p.lstat()
    if not stat.S_ISREG(s.st_mode) or s.st_uid != os.getuid():
        raise ValueError("expected regular owner-owned file")
    if private and s.st_mode & 0o077:
        raise ValueError("expected private file")
    return {"path": str(p.resolve(strict=True)), "device": s.st_dev,
            "inode": s.st_ino, "uid": s.st_uid,
            "mode": format(stat.S_IMODE(s.st_mode), "04o"), "bytes": s.st_size,
            "mtime_ns": str(s.st_mtime_ns)}


def source_identity(path):
    before = identity(path)
    with open(path, "rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    after = identity(path)
    if before != after:
        raise RuntimeError("source changed during observation")
    return {**after, "sha256": digest}


def _count(conn, sql, params=()):
    return conn.execute(sql, params).fetchone()[0]


def snapshot(database, *, now=None):
    db = Path(database)
    before = identity(db, private=True)
    # A WAL-mode observation must not opportunistically recreate missing
    # auxiliary files. Require existing sidecars before opening in that mode.
    with db.open("rb") as f:
        header = f.read(100)
    if len(header) != 100 or header[:16] != b"SQLite format 3\x00":
        raise ValueError("not an existing SQLite database")
    if header[18:20] == b"\x02\x02":
        identity(str(db) + "-wal", private=True)
        identity(str(db) + "-shm", private=True)
    now = time.time() if now is None else now
    uri = db.resolve(strict=True).as_uri() + "?mode=ro"
    with contextlib.closing(sqlite3.connect(uri, uri=True, timeout=3)) as c:
        c.execute("PRAGMA query_only=ON")
        c.execute("BEGIN")
        schema = c.execute(
            "SELECT type,name,tbl_name,sql FROM sqlite_schema "
            "WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name"
        ).fetchall()
        tables = {r[1] for r in schema if r[0] == "table"}
        required = {"intents", "commit_attempts", "recovery_hold"}
        if not required <= tables:
            raise ValueError("required authority table absent")
        # Strictly diagnostic. No row bodies, tenant/session identifiers,
        # request keys, owner names, audit reasons or error text are exported.
        hold = c.execute(
            "SELECT singleton,held,revision FROM recovery_hold"
        ).fetchall()
        if (len(hold) != 1 or hold[0][0] != 1 or hold[0][1] not in (0, 1)
                or type(hold[0][2]) is not int or hold[0][2] < 0):
            raise ValueError("invalid hold singleton")
        result = {
            "observed_at_unix": now,
            "schema_objects": [
                {"type": t, "name": n, "table": table,
                 "ddl_sha256": hashlib.sha256((sql or "").encode()).hexdigest()}
                for t, n, table, sql in schema],
            "hold": {"held": bool(hold[0][1]), "revision": hold[0][2]},
            "intent_states": dict(c.execute(
                "SELECT state,count(*) FROM intents GROUP BY state")),
            "pending_due": _count(c, "SELECT count(*) FROM intents WHERE "
                "state='pending' AND requested_generation>processed_generation "
                "AND next_attempt_at<=?", (now,)),
            "pending_future": _count(c, "SELECT count(*) FROM intents WHERE "
                "state='pending' AND requested_generation>processed_generation "
                "AND next_attempt_at>?", (now,)),
            "pending_due_blank_tenant": _count(c, "SELECT count(*) FROM intents "
                "WHERE state='pending' AND requested_generation>processed_generation "
                "AND next_attempt_at<=? AND (trim(account)='' OR trim(user_id)='' "
                "OR trim(actor_peer)='')", (now,)),
            "inflight_or_unknown": _count(c, "SELECT count(*) FROM intents "
                "WHERE state IN ('inflight','unknown')"),
            "unresolved_attempts": _count(c, "SELECT count(*) FROM commit_attempts "
                "WHERE resolved=0"),
            "unresolved_submitted_attempts": _count(c,
                "SELECT count(*) FROM commit_attempts WHERE resolved=0 AND submitted=1"),
            "attempt_flag_counts": [
                {"submitted": submitted, "resolved": resolved, "count": count}
                for submitted, resolved, count in c.execute(
                    "SELECT submitted,resolved,count(*) FROM commit_attempts "
                    "GROUP BY submitted,resolved")],
            "memory_work_states": dict(c.execute(
                "SELECT status,count(*) FROM memory_work GROUP BY status"
            )) if "memory_work" in tables else None,
            "failed_task_states": dict(c.execute(
                "SELECT resolution_status,count(*) FROM failed_tasks "
                "GROUP BY resolution_status"
            )) if "failed_tasks" in tables else None,
            "admission_contract": [
                {"version": version, "required": required}
                for version, required in c.execute(
                    "SELECT version,required FROM admission_contract ORDER BY version")
            ] if "admission_contract" in tables else None,
        }
        c.rollback()
    after = identity(db, private=True)
    if (before["device"], before["inode"]) != (after["device"], after["inode"]):
        raise RuntimeError("database identity changed during observation")
    result["database"] = after
    result["interpretation"] = "diagnostic_only_not_eligible_or_terminal_proof"
    return result


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database", required=True)
    p.add_argument("--lock", required=True, help="existing canonical lease; stat only")
    p.add_argument("--source", action="append", required=True,
                   help="actual installed source file, repeat per file")
    args = p.parse_args(argv)
    try:
        data = {"schema": "ghdev118-diagnostic-v1",
                "sources": [source_identity(x) for x in args.source],
                "lock": identity(args.lock),
                "queue": snapshot(args.database)}
        print(json.dumps(data, indent=2, sort_keys=True, allow_nan=False))
    except (OSError, ValueError, RuntimeError, sqlite3.Error) as exc:
        print("GH118_DIAGNOSTIC_UNAVAILABLE: " + type(exc).__name__, file=sys.stderr)
        return 75
    return 0


if __name__ == "__main__":
    sys.exit(main())
