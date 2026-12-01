<<< LOCAL_AGENT_CONTRACT_BEGIN >>>
# GHDEV #108 — one bounded pre-D1 host-admission and safe-reconciler integration campaign

**COMPLETED / historical contract; do not rerun.** Prior handback accepted check-only monitor installation and scoped OV 0.5.6 activation. Historical queued-item loss is now owner-accepted. Continue only under the revised `LOCAL_AGENT_CONTRACT_D1_SCHEDULER_RECOVERY.md` at the subsequently authenticated staging commit; this earlier contract does not control hold release or D1 deployment.
HARNESS=Hermes external host supervisor (no interactive OpenCode inference lease)
REPO=fvanevski/opencode-operational-schema-guard
LOCAL_AGENT_PRIMARY=build-equivalent host integration/supervision
SOURCE_STAGING=docs/108-d1-host-admission at exact kickoff SHA; not a production deployment ref
PRODUCTION_D1_SOURCE=main@4f8ea3da31bd796ec042ee3119fa58ab9603321f
PRODUCTION_D1_CONTROLLER_BLOB=a63217c64e9a08657e1a7b2ad61ecb8fdfb20646
PR116_MERGED_MAIN_CI=44796971175 SUCCESS (repository-deterministic only)
TASK_SCOPE=host preflight + narrowly controlled reconciler replacement + read-only queue/OV056 corroboration
GITHUB_OR_D1_SOURCE_MUTATION=forbidden
GRAPHITI_OV_SQLITE_LEDGER_REPLAY_OR_RESTORE=forbidden
NO_D1_CURATOR_REARM_OR_EX_DRAIN=required

## Admission and preparation
1. Materialize staging source into a new private clean checkout. Fetch the exact remote selector for `docs/108-d1-host-admission`, prove fetched commit equals the **full kickoff SHA**, and prove only the staged paths are consumed. Do not reset, rebase, clean, overwrite or fast-forward an existing owner checkout. The staging documentation commit is NOT the deployed application commit. Authenticate the three staged packet files by Git object identity before using them:
   - `docs/issue-108/d1/host-reconciler/reconcile_graphiti_runtime.py`
   - `docs/issue-108/d1/host-reconciler/test_reconcile_graphiti_runtime.py`
   - `docs/issue-108/d1/HERMES_HOST_PREDEPLOYMENT_CONTRACT.md`
   Read the revised D1 admission contract at `docs/issue-108/d1/LOCAL_AGENT_CONTRACT_D1_SCHEDULER_RECOVERY.md` for downstream criteria only. DO NOT execute its D1 promotion cycle in this phase.
2. Work in a collision-safe private staging/evidence root; preserve unrelated host workspace files and currently healthy services. Record session/process identity, effective gate and reconciler service/timer unit bytes, ownership/modes, real source SHA-256, and current openviking gate/backend status. Use the actual host CLI/systemd interfaces; do not infer that stored November 30 PIDs remain live.
3. The historical 2026-11-30 reconciler reconstructed from the OpenCode export had SHA-256 `e18a988f5c68ba3bcd4dd4ec195a2dad781e660e92163e1b605293d124419f27`, and the originally written oneshot unit had SHA-256 `6ec975fc8d58e726aca61a09f4d54053050122e466e2bddd6a4e6dcbca81e49e`. These are diagnostic comparison anchors, not authority over current live drift. If the installed script or unit differs, inspect the complete bounded diff and stop on an unreviewable/semantically incompatible variant.

## A. Read-only durable queue and OpenViking 0.5.6 preflight
A1. Establish source and timestamp of the apparent missing/pre-loss `~/.local/state/openviking-commit-gate` and new `queue.sqlite3` around 2026-11-30 16:03 PST. Read current gate/receipt configuration, service and durable queue identities; inventory trusted earlier backups, journals and current canonical terminal/unknown receipts. Prefer canonical public read/status; where insufficient, use only read-only SQLite `mode=ro` with an explicitly inspected schema and bounded nonsecret projections. Never mutate DB, run legacy bootstrap, reset a journal, issue terminal/retry/commit or poll a possibly ambiguous remote operation. Compare pre-loss state only where actual source/time identity exists. An empty post-loss DB is not continuity proof. Return `OV_QUEUE_HISTORICAL_CONTINUITY=PASS|BLOCKED|UNVERIFIED|FAIL` with precise unresolved IDs/state and observations; no fabricated negative proof.
A2. Authenticate loaded OpenViking backend package `openviking[bot]==0.5.6` (actual package/version/extras/interpreter), gate `:1933`, backend `:1934`, receipt-integration `version.py` and `verify_activation` via current source, library and process identity, effective systemd unit configuration, safe read-only receipt interface, and authenticated MCP initialize. Do not display credential values or raw bodies. Mark historical 7/7 tests and earlier 200 as prior provenance; qualify installed configuration/process freshness with actual host evidence. Return `OV056_ACTIVATION_IDENTITY=PASS|BLOCKED|UNVERIFIED|FAIL`.

## B. Central candidate source qualification, no uncontrolled auto-repair
B1. Read the full staged Python candidate and tests. In an isolated scratch directory run `python3 -m py_compile reconcile_graphiti_runtime.py test_reconcile_graphiti_runtime.py` and `python3 -m unittest -v test_reconcile_graphiti_runtime.py` from the staged `host-reconciler/` workdir. Central previously ran 11/11 disposable fixture regressions; these do not prove current host compatibility. Run candidate `check --base /home/filip/.local/share/openviking-commit-gate` only after authenticating the real base/mirror/pin. It MUST be read-only and fail closed on missing/drifted bytes, modes, extras or metadata. The candidate binds to pinned 40-hex Git commit, exactly 43 reviewed phase2/3/4 files, canonical `.pinned-commit`, full Git blob source and `.identity.json`. No regeneration of trusted expected checksums from an untrusted live directory. If the 43 imported files match the pinned Git blobs but the prior full-tree restore omitted `.identity.json` or other metadata, the candidate `repair-meta` mode may atomically reconstruct only those three deterministic sidecars after authenticating their non-use as mutable active processing state. Run its focused disposable regressions first; record the exact metadata writes. No phase source bytes, gate restart or Graphiti operation is authorized.
B2. Resolve actual host gate/EX boundary: inspect `openviking_commit_gate.py`, `graphiti_runtime_bootstrap.py`, `admission_exec.py`, canonical `openviking-agent.lock`, current systemd unit, backlog and unknown-commit rule. The candidate `repair-meta` changes no imported phase source; `stage` creates a verified offline tree without changing the live tree; `activate` requires independently accepted queue continuity, an intentionally stopped gate with PID=0 and no :1933 listener, and a nonblocking EX flock. The atomic Linux `renameat2(RENAME_EXCHANGE)` path retains the previous tree without delete-first. It does NOT restart the gate. Explicit flag `--offline-queue-continuity-accepted` is not proof in itself; require the A1 positive evidence before any invocation. Do NOT call `activate` against the host in this campaign unless a separately accepted host promotion authorization is supplied. Never bypass protected SH/EX or fabricate absence of remote unknowns.
B3. Preserve the existing operator's desired unattended recovery objective as an **outstanding capability**, not an invented PASS. The safe initial timer route is an integrity **check-only** replacement: it returns an actionable failure on drift but cannot replace imported files or restart an active gate. Do not silently restore the previous unsafe five-minute auto-repair behavior. Automatic *promotion* needs an independently proven safe quiescence/queue-admission controller; if absent, record `UNATTENDED_SELF_REPAIR=DEFERRED_SAFETY` and do not implement it under this handoff. A bounded local adapter is permitted only when the actual host interfaces differ in strictly mechanical, source-preserving ways; substantive gate/restart authority changes return to Central with exact source evidence.

## C. Narrowly reversible host installation of check-only monitor
After B1 tests pass and `check` or the authorized metadata-only repair has produced a reliable current status, inspect the installed check timer/oneshot and verify it can be quiesced without interrupting a gate/EX operation. If so:
- Take byte-identical private rollback copies with owner/modes/hashes of the original `reconcile-graphiti-runtime.sh` and unit before mutation; do not delete them.
- Reversibly stop only `openviking-graphiti-runtime-check.timer` and wait for any check oneshot to finish. Do NOT stop/restart `openviking-commit-gate.service`, `openviking.service`, OpenCode, Graphiti or curator services.
- Install only the reviewed candidate at `~/.local/share/openviking-commit-gate/reconcile_graphiti_runtime.py` with restrictive ownership/mode; atomically replace only `~/.config/systemd/user/openviking-graphiti-runtime-check.service` to call `/usr/bin/python3 /home/filip/.local/share/openviking-commit-gate/reconcile_graphiti_runtime.py check --base /home/filip/.local/share/openviking-commit-gate` as its oneshot ExecStart. Retain the original `.timer` contents/schedule and old shell script as private rollback; do not edit `commit-gate.toml` or Graphiti source.
- `systemctl --user daemon-reload`; invoke one read-only oneshot check; prove accurate result against actual pinned Git inventory and that the gate PID/start epoch, SH/EX state and backend listener were not restarted or mutated. Check negative behavior using disposable fixture mirrors, not by corrupting/moving live source.
- Re-enable **only the previously active timer state** once it runs the qualified safe check-only unit; verify enabled/active readback. On failed unit, restore exact rollback unit/source state and leave the unsafe timer stopped rather than automatically reactivating the old destructive script.
- Do not rename/delete the live runtime tree, execute an offline `activate`, or claim this check-only timer restores missing files. The prior auto-repair promise is intentionally suspended pending separately approved fail-closed recovery semantics.

If another process is using this check timer or the exact reversible change cannot be isolated safely, stop with no host mutation and return the blocker. Do not broaden the campaign to other systemd units or production dependencies.

## D. Evidence matrix and handback
Return a single sanitized, private, self-contained archive, e.g. `ghdev108-host-admission-<UTC-run>.tar.gz`, with manifest entries (criterion, relative path, SHA-256, byte count, execution identity, evidence class and omission reason). No secrets, private backups, raw Graphiti episode texts, provider bodies, or raw queue contents. Validate archive inventory/manifest and return the *actual* archive SHA-256/byte size. Preserve private backups on host; deliver the sanitized archive to the operator for attaching to Central. Do not publish it to GitHub.

Required evidence:
| Criterion | Required artifact | Primary host evidence | Privacy |
|---|---|---|---|
| A1 queue continuity | `queue-continuity.json`, bounded `queue-provenance.txt` | actual read-only status/DB schema, source/time/receipt IDs and classified unknowns | sanitized-private |
| A2 OV056 activation | `ov056-activation.json` | nonsecret installed versions/config hashes/PID epochs, verify_activation result, authenticated MCP result type | sanitized-private |
| B1 exact source and tests | `source-and-tests.json`, `tests.txt` | fetched Git commit/file blobs, py_compile, unittest 11 cases, actual producer exits | public-safe |
| B2 safety analysis | `lock-and-safety.json` | effective systemd and flock identities, runtime import consumers, inactive-gate/EX negative test in disposable fixtures | sanitized-private |
| C installation/rollback | `monitor-promotion.json`, `units-redacted.diff` | before/after hashes, old service/timer state, actual systemctl commands/exits, gate PID unchanged | sanitized-private |
| All | `manifest.json`, `friction.txt`, archive digest outside archive | exact member inventory and command-shape friction | public-safe where sanitized |

When a required observation cannot be produced, include a concrete `omission_reason` and set its acceptance field `UNVERIFIED` or `BLOCKED`, not PASS. Include host-specific unit command diff and all actual writes, no guessed state. Record `HOST_MUTATION` as a complete bounded path list. Do not claim full #108 C4/C5 qualification.

HANDOFF_RESULT=PASS|PARTIAL|BLOCKED
STAGED_SOURCE_SHA=<full SHA from kickoff>
RECONCILER_SOURCE_BLOB=<actual staged blob>
OV_QUEUE_HISTORICAL_CONTINUITY=PASS|BLOCKED|UNVERIFIED|FAIL
OV056_ACTIVATION_IDENTITY=PASS|BLOCKED|UNVERIFIED|FAIL
RECONCILER_CHECK_ONLY=PASS|BLOCKED|UNVERIFIED|FAIL
RECONCILER_CONCURRENCY_SAFETY=PASS|PARTIAL|BLOCKED|UNVERIFIED
UNATTENDED_SELF_REPAIR=DEFERRED_SAFETY|QUALIFIED
CURATOR_REARM=not_performed
LIVE_D1_CONTROLLER_PROMOTION=not_performed
GATE_PID_BEFORE_AFTER=<actual nonsecret identities>
CHECK_TIMER_BEFORE_AFTER=<active/enabled readback>
HOST_MUTATION=<complete changed path list or none>
ROLLBACK_RETAINED=yes|no
EVIDENCE_ARCHIVE_PATH=<actual private file path>
EVIDENCE_ARCHIVE_SHA256=<actual archive digest>
EVIDENCE_ARCHIVE_BYTES=<actual bytes>
EVIDENCE_MANIFEST_PASS=yes|no

COMMAND_SHAPE_FRICTION:
  encountered=<yes|no>
  events:
    - scenario=<short key>
      requested_shape=<sanitized actual invocation>
      effective_shape=<actual effective shape|same-as-requested|unknown>
      rewrite_provenance=<none|rtk_opencode_hook|shell_or_alias|other_harness_hook|unknown>
      event_kind=<pre_execution_rejection|execution_failure|successful_recovery|guard_annotation|harness_rewrite|runtime_misbinding|interface_discovery|other>
      execution_effect=<not_executed|executed_failed|executed_succeeded|recovered_after_retry|unknown>
      correction_or_annotation=<bounded decisive fact>
      replacement_shape=<successful corrected shape|none>
      recipe_reference=<GHDEV-10 key|none>
      resource_reference=<resource|none>
      contract_conflict=<yes|no|uncertain>
      durable_gap_candidate=<yes|no|uncertain>
  omitted_sensitive_values=<yes|no>
If no friction: encountered=no, events=[], omitted_sensitive_values=no.

Central owns acceptance, subsequent full unattended-recovery design, D1 deployment, issue #108 and parent #105 closure. Do not create a PR, make GitHub writes, or replay any EX/Graphiti/OV operation. Return one consolidated handback, including partial outcomes where mandatory evidence remains unavailable.
<<< LOCAL_AGENT_CONTRACT_END >>>
