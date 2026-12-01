#!/usr/bin/env python3
"""GHDEV #108: verify pinned gate runtime; stage and atomically activate offline.

Timer entrypoint is `check` ONLY. No periodic restart or source replacement.
`stage` constructs a complete candidate outside live runtime. `activate` requires
separate queue-continuity admission and an independently stopped gate; it holds
the canonical external SH/EX lease exclusively through one reversible switch.

This is an implementation candidate for host-specific integration review. It is
not an authorization to enable a production recovery/restart policy.
"""
from __future__ import annotations

import argparse
import ctypes
import errno
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import socket
import stat
import subprocess
import sys
import tempfile

DEFAULT_BASE = Path.home() / ".local/share/openviking-commit-gate"
PIN_PATH = "docs/issue-70"
PHASES = ("phase2", "phase3", "phase4")
META = frozenset((".pinned-commit", ".manifest.sha256", ".identity.json"))
SHA = re.compile(r"[0-9a-f]{40}\Z")
STAGE_NAME = re.compile(r"\.runtime-stage-[A-Za-z0-9_.-]+\Z")


class Unsafe(RuntimeError):
    pass


def run(*args: str) -> bytes:
    cp = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if cp.returncode:
        raise Unsafe(f"trusted local command failed ({Path(args[0]).name}, rc={cp.returncode})")
    return cp.stdout


def ensure_dir(path: Path) -> None:
    if path.is_symlink() or not path.is_dir():
        raise Unsafe(f"missing or unsafe directory: {path}")


def trusted_pin(base: Path) -> str:
    path = base / ".pinned-commit"
    if path.is_symlink() or not path.is_file():
        raise Unsafe("missing/unsafe canonical pin")
    raw = path.read_text().strip()
    if SHA.fullmatch(raw) is None:
        raise Unsafe("canonical pin is not a full SHA-1 commit ID")
    return raw


def git_expected(base: Path) -> tuple[str, str, dict[str, tuple[str, int, bytes]]]:
    mirror = base / "git/guard.git"
    ensure_dir(base)
    ensure_dir(base / "git")
    ensure_dir(mirror)
    pin = trusted_pin(base)
    if run("git", f"--git-dir={mirror}", "cat-file", "-t", pin).strip() != b"commit":
        raise Unsafe("pinned object is not a commit")
    tree = run("git", f"--git-dir={mirror}", "rev-parse", f"{pin}^{{tree}}").decode().strip()
    if not SHA.fullmatch(tree):
        raise Unsafe("invalid pinned tree identity")
    raw = run("git", f"--git-dir={mirror}", "ls-tree", "-rz", "--full-tree", pin,
              *(f"{PIN_PATH}/{name}" for name in PHASES))
    files: dict[str, tuple[str, int, bytes]] = {}
    for item in raw.split(b"\x00"):
        if not item:
            continue
        try:
            head, path = item.split(b"\t", 1)
            mode, typ, oid = head.decode("ascii").split(" ")
            fullpath = path.decode("utf-8")
        except (ValueError, UnicodeDecodeError) as exc:
            raise Unsafe("malformed Git tree inventory") from exc
        if typ != "blob" or mode not in ("100644", "100755") or not SHA.fullmatch(oid):
            raise Unsafe("unsupported pinned source object")
        if not fullpath.startswith(PIN_PATH + "/"):
            raise Unsafe("untrusted Git inventory prefix")
        relative = fullpath.removeprefix(PIN_PATH + "/")
        parts = Path(relative).parts
        if len(parts) < 2 or parts[0] not in PHASES or any(x in (".", "..") for x in parts):
            raise Unsafe("unexpected pinned source path")
        if relative in files:
            raise Unsafe("duplicate source path")
        blob = run("git", f"--git-dir={mirror}", "cat-file", "blob", oid)
        computed = hashlib.sha1(b"blob " + str(len(blob)).encode() + b"\x00" + blob).hexdigest()
        if computed != oid:
            raise Unsafe("Git source blob does not match pinned object identity")
        files[relative] = (oid, 0o755 if mode == "100755" else 0o644, blob)
    if len(files) != 43:  # currently pinned source's exact reviewed inventory
        raise Unsafe(f"unexpected pinned inventory count {len(files)}; re-review pin change")
    return pin, tree, files


def metadata(base: Path, pin: str, tree: str, files: dict) -> dict:
    return {
        "commit": pin,
        "tree": tree,
        "source_repo": "fvanevski/opencode-operational-schema-guard",
        "mirror": str(base / "git/guard.git"),
        "extraction": "git blob inventory from docs/issue-70/phase{2,3,4}",
        "runtime_dir": str(base / "graphiti-runtime/phase3"),
        "files": len(files),
        "manifest": str(base / "graphiti-runtime/.manifest.sha256"),
    }


def expected_meta(base: Path, pin: str, tree: str, files: dict) -> dict[str, bytes]:
    man = "".join(
        f"{hashlib.sha256(files[p][2]).hexdigest()}  {p}\n" for p in sorted(files)
    )
    ident = json.dumps(metadata(base, pin, tree, files), indent=2) + "\n"
    return {".pinned-commit": (pin + "\n").encode(),
            ".manifest.sha256": man.encode(), ".identity.json": ident.encode()}


def verify_tree(root: Path, base: Path, pin: str, tree: str, files: dict, *, allow_metadata_drift: bool = False) -> None:
    ensure_dir(root)
    expected = {**{p: (mode, data) for p, (_, mode, data) in files.items()},
                **{p: (0o644, data) for p, data in expected_meta(base, pin, tree, files).items()}}
    found: set[str] = set()
    expected_dirs = {name for name in PHASES}
    for rel in files:
        parts = Path(rel).parts
        expected_dirs.update(Path(*parts[:i]).as_posix() for i in range(1, len(parts)))
    for dirpath, dirs, names in os.walk(root, topdown=True, followlinks=False):
        parent = Path(dirpath)
        if parent.is_symlink():
            raise Unsafe("symlinked runtime directory")
        for directory in dirs:
            p = parent / directory
            rel_dir = p.relative_to(root).as_posix()
            if rel_dir not in expected_dirs or p.is_symlink() or not p.is_dir():
                raise Unsafe(f"unexpected/unsafe runtime subdirectory: {rel_dir}")
        for name in names:
            p = parent / name
            rel = p.relative_to(root).as_posix()
            found.add(rel)
            if rel not in expected:
                raise Unsafe(f"unexpected runtime entry: {rel}")
            st = p.lstat()
            mode, content = expected[rel]
            if not stat.S_ISREG(st.st_mode):
                raise Unsafe(f"unsafe runtime file type: {rel}")
            if allow_metadata_drift and rel in META:
                continue
            if (stat.S_IMODE(st.st_mode) & 0o777) != mode:
                raise Unsafe(f"runtime file mode mismatch: {rel}")
            if p.read_bytes() != content:
                raise Unsafe(f"runtime bytes mismatch: {rel}")
    required = set(expected) - (META if allow_metadata_drift else frozenset())
    if not required.issubset(found) or (not allow_metadata_drift and found != set(expected)):
        raise Unsafe("missing expected source or identity entry")
    for name in PHASES:
        ensure_dir(root / name)


def repair_metadata_only(base: Path, pin: str, tree: str, files: dict) -> None:
    """One-time repair of metadata sidecars, only when every imported Git byte matches.

    Never touch phase files, gate service, canonical lock, queue or backend.
    The caller must have independently proven that the running gate does not
    use these sidecars as mutable in-flight state.
    """
    root = base / "graphiti-runtime"
    verify_tree(root, base, pin, tree, files, allow_metadata_drift=True)
    for name, data in expected_meta(base, pin, tree, files).items():
        target = root / name
        if target.is_symlink() or (target.exists() and not target.is_file()):
            raise Unsafe(f"unsafe metadata target: {name}")
        fd, tmp = tempfile.mkstemp(prefix=".meta-candidate-", dir=root)
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
            os.chmod(tmp, 0o644)
            os.replace(tmp, target)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
    parent_fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(parent_fd)
    finally:
        os.close(parent_fd)
    verify_tree(root, base, pin, tree, files)


def write_stage(base: Path, pin: str, tree: str, files: dict) -> Path:
    ensure_dir(base)
    stage = Path(tempfile.mkdtemp(prefix=".runtime-stage-", dir=base))
    os.chmod(stage, 0o700)
    try:
        contents = {**{p: (mode, data) for p, (_, mode, data) in files.items()},
                    **{p: (0o644, data) for p, data in expected_meta(base, pin, tree, files).items()}}
        for rel, (mode, data) in contents.items():
            path = stage / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
            path.chmod(mode)
        verify_tree(stage, base, pin, tree, files)
        return stage
    except BaseException:
        shutil.rmtree(stage)
        raise


def unit_is_stopped() -> None:
    output = run("systemctl", "--user", "show", "openviking-commit-gate.service",
                 "--property=ActiveState", "--property=MainPID").decode()
    values = dict(line.split("=", 1) for line in output.splitlines() if "=" in line)
    if values.get("ActiveState") != "inactive" or values.get("MainPID") != "0":
        raise Unsafe("gate must be intentionally stopped, PID=0")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        if sock.connect_ex(("127.0.0.1", 1933)) == 0:
            raise Unsafe("gate listener 1933 still active")


def exchange(left: Path, right: Path) -> None:
    # Atomic exchange of two existing nonempty directories on Linux.
    # No delete-first or multi-rename fallback: unsupported filesystems fail closed.
    libc = ctypes.CDLL(None, use_errno=True)
    if not hasattr(libc, "renameat2"):
        raise Unsafe("renameat2 unavailable; no non-atomic fallback")
    libc.renameat2.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    libc.renameat2.restype = ctypes.c_int
    rc = libc.renameat2(-100, os.fsencode(left), -100, os.fsencode(right), 2)
    if rc:
        error = ctypes.get_errno()
        raise Unsafe(f"atomic exchange rejected: {errno.errorcode.get(error, 'UNKNOWN')}")


def activate(base: Path, stage: Path, pin: str, tree: str, files: dict) -> Path | None:
    if stage.parent != base or not STAGE_NAME.fullmatch(stage.name) or stage.is_symlink():
        raise Unsafe("stage must be a generated same-filesystem direct child")
    verify_tree(stage, base, pin, tree, files)
    unit_is_stopped()
    # Canonical gate SH/EX flock: independent session and worker admission.
    runtime_dir = Path(os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"))
    lockpath = runtime_dir / "openviking-agent.lock"
    if lockpath.is_symlink() or not lockpath.is_file():
        raise Unsafe("canonical lock file unavailable")
    with lockpath.open("r+b") as lock:
        try:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise Unsafe("canonical SH/EX lock occupied") from exc
        unit_is_stopped()
        pinned_now, tree_now, files_now = git_expected(base)
        if (pinned_now, tree_now, files_now) != (pin, tree, files):
            raise Unsafe("pinned mirror changed after staging")
        live = base / "graphiti-runtime"
        backup = None
        if live.exists() or live.is_symlink():
            if live.is_symlink() or not live.is_dir():
                raise Unsafe("unsafe existing live runtime")
            exchange(live, stage)
            backup = stage
        else:
            os.replace(stage, live)
        verify_tree(live, base, pin, tree, files)
        parent_fd = os.open(base, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(parent_fd)
        finally:
            os.close(parent_fd)
        # Gate remains intentionally offline; caller must perform post-start health
        # and keep backup. No implicit restart and no deletion of prior state.
        return backup


def cli(args: argparse.Namespace) -> int:
    base = args.base.resolve(strict=True)
    pin, tree, files = git_expected(base)
    runtime = base / "graphiti-runtime"
    if args.action == "check":
        verify_tree(runtime, base, pin, tree, files)
        print(f"PINNED_RUNTIME_OK commit={pin} tree={tree} count={len(files)}")
        return 0
    if args.action == "repair-meta":
        repair_metadata_only(base, pin, tree, files)
        print(f"PINNED_METADATA_REPAIRED commit={pin} tree={tree}; IMPORT_SOURCE_UNCHANGED")
        return 0
    if args.action == "stage":
        try:
            verify_tree(runtime, base, pin, tree, files)
        except Unsafe:
            pass
        else:
            print("PINNED_RUNTIME_OK no staging required")
            return 0
        stage = write_stage(base, pin, tree, files)
        print(f"STAGED_ONLY path={stage} commit={pin} tree={tree}; NOT_PROMOTED")
        return 0
    if args.action == "activate":
        if not args.stage or not args.offline_queue_continuity_accepted:
            raise Unsafe("explicit staged identity and independently accepted queue-continuity admission required")
        backup = activate(base, Path(args.stage).absolute(), pin, tree, files)
        print(f"ACTIVATED_OFFLINE commit={pin} backup={backup or 'none'}; GATE_NOT_STARTED")
        return 0
    raise AssertionError("unreachable")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("check", "repair-meta", "stage", "activate"))
    parser.add_argument("--base", type=Path, default=DEFAULT_BASE)
    parser.add_argument("--stage", type=Path)
    parser.add_argument("--offline-queue-continuity-accepted", action="store_true")
    args = parser.parse_args(argv)
    try:
        return cli(args)
    except (Unsafe, OSError, ValueError) as exc:
        print(f"PINNED_RUNTIME_BLOCKED: {exc}", file=sys.stderr)
        return 75


if __name__ == "__main__":
    raise SystemExit(main())
