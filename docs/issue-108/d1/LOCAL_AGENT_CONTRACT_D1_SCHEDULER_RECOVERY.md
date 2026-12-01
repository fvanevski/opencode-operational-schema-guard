<<< LOCAL_AGENT_CONTRACT_BEGIN >>>
# Issue #108 D1 scheduler-race correction: post-merge host acceptance
HARNESS=Hermes
ROLE=external-host-supervisor
REPO=fvanevski/opencode-operational-schema-guard
PRIMARY_EXECUTION=Hermes host tools (not an interactive OpenCode lease holder)
MUTATION_SCOPE=audited native bootstrap hold transition; narrowly supported current-intent disposition if needed; one reversible exact-merged-source D1 controller-only promotion; normal curator reactivation and forward fixture qualification
SOURCE_AND_GITHUB_WRITES=forbidden
GRAPHITI_OV_SQLITE_LEDGER_REPLAY_OR_RESTORE=forbidden
OWNER_HISTORICAL_QUEUE_LOSS_ACCEPTANCE=authorized; not historical continuity proof
RECOVERY_HOLD_CLEARANCE=authorized only under A0.1 using existing reviewed native API and current-state admission
DIRECT_SQLITE_WRITES_OR_TRIGGER_BYPASS=forbidden
HOST_RECONCILER_SOURCE_REMEDIATION=not_authorized_by_this_contract
HOST_RECONCILER_TIMER_CONTAINMENT=bounded_reversible_stop_only_if_unsafe

## Preconditions
Proceed only after Central supplies an independently reviewed and merged exact main SHA, CI receipt and the reviewed controller Git blob. Verify those against fresh GitHub main. Do not deploy from a draft PR, working branch, mutable checkout or merely similar file content. The user-systemd OpenCode :49374 fence and :49375 private backend must be authenticated from current live sources, not a historical PID. Preserve the already recovered journal `idle`, existing canonical SH/EX lock identity, durable source/ledger and unrelated SQLite records, and all rollback material. Only the narrowly authorized native hold audit and any specifically admitted current-intent disposition in A0.1, followed by normal supported live processing, may change durable state. Preserve preimages and evidence; do not restore an old database. Curator .path/.timer were intentionally stopped with enablement preserved; do not rearm before source installation and health proof. The November 30 host session export is historical evidence, not current live attestation. The controller must still come exclusively from the merged `main@4f8ea3da31bd796ec042ee3119fa58ab9603321f` (Git blob `a63217c64e9a08657e1a7b2ad61ecb8fdfb20646`), whose push-to-main CI was `44796971175` (success); do not substitute any documentation-only staging commit or branch for this application identity. Authenticate all live host-state and version assertions again before applying them.

## A0. Owner-authorized forward recovery and host admission

**Governing owner decision (supersedes the historical-continuity campaign).** Historical queue/receipt continuity remains UNVERIFIED as a historical fact. The owner explicitly accepts loss of historical queued items and does not require their recovery, reconstruction or completion; the objective is normal forward operation and fixture functionality. Record `OV_QUEUE_HISTORICAL_CONTINUITY=LOSS_ACCEPTED_BY_OWNER`, not PASS. Do not execute the superseded `LOCAL_AGENT_CONTRACT_A1_QUEUE_CONTINUITY.md` or repeat the completed predeployment campaign. Preserve historical records that still exist, never replay missing/unknown work or recreate old session/generation identities. A missing past snapshot is no longer a deployment blocker; a presently active or unclassified operation that could interfere with new work still is. A0 forward admission is required before the hold is released or section B runs. The preflight is a current operational safety check, not a historical forensic campaign.

### A0.1 — Forward operational admission and authorized recovery-hold clearance

**Current evidence anchors (refresh, do not presume):** prior handback archive SHA-256 `50ccbb1bb5c45e225bca22796f50e2850959acd9221da5ad907bfd9f1d5f2136` reported pending=4, inflight=0, unknown=0, commit_attempts=0, memory_work=0, `recovery_hold=(held=1,owner=bootstrap,revision=0)`, and valid admission/temporal-validator contract. A database mtime is not its creation time. No historical restore is authorized. The prior monitor and scoped activation PASS remain accepted unless material drift is found.

1. **Authenticate the actual current gate, database and receipt contract.** Use the effective gate user unit and its Config, current backend system unit and loaded receipt integration, canonical SQLite path, native scheduler/worker/Graphiti status, canonical SH/EX lock and separate `queue.sqlite3.publication.lock`. Record actual file identities, effective unit/process, configured paths, schema, constraints, admission triggers and current hold/audit row. Use read-only consistent SQLite transactions and bounded nonsecret projections. Check SQLite quick/integrity check, actual admission_contract, temporal validator and source pins, current unresolved attempts/intent states and memory_work. Read the actual receipt/task store and current backend queue status with authorized read-only interfaces. In particular, do not use an admin receipt-by-request-key GET as a supposedly passive lookup if it can reconcile or mutate; use the actual read-only DB or read-only binding interface. Use the backend's current canonical scheduler/task/receipt surfaces to distinguish active, unsettled or unidentified remote work from terminal historical records. No exhaustive historical inventory is required. A currently active/unknown mutation, inability to establish present safe admission, or unexplained lock/source drift blocks release; mere absence of old queue records does not.

2. **Disposition of surviving work.** Inspect the actual current set, including the four previously reported diagnostic-session intents, without exposing captured content. Under the existing hold, determine whether each pending record is a normal source-qualified, privacy-compliant, correctly tenant-bound new intent with a fresh unique session/generation identity, no prior submitted/unknown attempt, no conflicting current backend binding/receipt/task, and no evidence of replay of a prior operation. Use positive current source/time and identity evidence where available, not a missing old DB row as proof of nonacceptance. Such safe pending items may remain queued and proceed through the ordinary worker after release; their completion is not a prerequisite to opening the hold. Do not manually retry, rekey, advance or manufacture generations, force commit, replay older session history or recover missing intents. Owner does not require completion of obsolete pending items. Only where an actual pending item satisfies **all** conditions of the installed reviewed `admission_hold.retire_untenanted_pending` interface (blank account/user, pending, no task, zero attempts/processed generation, no prior attempt for session, exact full preimage and independently established invalid binding/nonacceptance), Hermes may retire that specific invalid item using its existing owner/audited CAS and private SHA-256 evidence digest after claiming the hold. This is not authorization to call that function on valid tenanted items or to invent a general-purpose retirement helper. If a surviving item cannot safely follow normal admission and cannot be handled by an existing applicable supported mechanism, leave hold closed and return its precise blocking identity and reason; do not rewrite SQL or discard unknown work to get green. A safe current item is not a historical recovery requirement.

3. **Use the existing owner-only hold interface, not a new implementation.** Central independently inspected the historical reviewed source in `main@4f8ea3da31bd796ec042ee3119fa58ab9603321f:docs/issue-75/host-patches/20261102-integrated-oEAmIHhQ/SOURCE.diff` (blob `77b654148f79c7edc0aa968d9c7ef058f6c9bbf9`) and `SOURCE_PINS.json` (blob `89fe98cb465ff62d4526e542ade11316c2db6614`). The reference deployed `admission_hold.py` SHA-256 is `97cc0003bb39e9a770cf66d09e2b86fac1101e00915b900cdf55756257c43c1d`. Authenticate the actual installed owner-only module and the gate's actual imports/guard paths against this reviewed source and the current D1 gate source pins. If the module hash differs, inspect the full relevant diff and permit only a demonstrably equivalent reviewed hold/publication/retirement implementation with unchanged safety semantics; stop on an unreviewable or semantic deviation. The observed native `set_hold(path, owner, revision, held, reason)` takes the canonical publication fence exclusively, checks owner/revision, refuses bootstrap direct release, increments revision and writes the audit transaction. It does NOT itself prove remote quiescence or a valid queue. Do not equate its success with operational readiness. Preserve all admission triggers, guard paths, original lock files/inodes and owner/mode restrictions. No direct UPDATE/DELETE/INSERT against live databases; no disablement, bypass, custom repair transaction or hold expiry.

4. **Before live mutation:** keep curator path/timer stopped and journal idle, ensure no active EX/curator/coordinator or backend mutation that can conflict, and obtain a consistent current queue/receipt snapshot. Establish a short owner-controlled quiet boundary for the hold transition: no new intentional fixture/enqueue activity until verification; authenticate the actual canonical SH owner(s)/absence of EX and native background/foreground work. Do not stop a healthy gate/backend or release an existing SH lease just to claim the hold. The native publication fence is the serialization mechanism for the hold API; do not separately acquire that same fence and deadlock it. Preserve a private WAL-consistent SQLite preimage with native online backup or equivalent supported method, file ownership/mode and digest, and nonsecret baseline/audit projection. Backup is evidence/contingency only, never automatic restore. If needed, qualify the exact installed module once in a disposable SQLite fixture using its native initialize/set_hold/publication calls (not production data): default-closed, direct bootstrap release rejected, owner claim then release increments revision, stale revision/wrong owner rejected, active publication fence excludes transition, audit matches, triggers still deny claims/submission while held. Reuse earlier accepted source and deterministic regressions; no full repeat campaign.

5. **Authorized live transition:** use the actual gate interpreter (historically /usr/bin/python3, not the OpenViking uv-tool venv), explicit authenticated installed module import path, real database path from Config, and a unique persistent owner identifier (at least 16 characters, not bootstrap), e.g. `ghdev108-forward-<unique-run-id>`. Keep the owner ID and observed revision for later audited re-hold if needed. For a bootstrap row `(held=1, owner=bootstrap, revision=r)`, invoke exactly the existing native operation `r1 = admission_hold.set_hold(db_path, owner, r, True, "GHDEV #108 owner-authorized forward recovery; historical queue loss accepted; claim")`. For the historically reported revision 0, r1 must be 1; never hardcode the current revision. Re-read the singleton and audit: held=1, exact owner, r1, matching reason and revision. This claims ownership without allowing processing. Perform any eligible current-intent retirement from step 2 under the owned hold, with exact preimage/evidence; otherwise do not mutate intents. Re-read current queue, guards, receipts, pending identity dispositions and scheduler/lease evidence immediately before release. If all current preconditions remain true, call `r2 = admission_hold.set_hold(db_path, owner, r1, False, "GHDEV #108 owner-authorized forward recovery; current admission verified; no historical replay")`. Verify held=0, exact owner/r2 and both new audit rows, return value and absence of unrelated mutations at the transition. Do not assume a revision increment without readback. A second successful transition after rev0 yields rev2. If hold is already open with authenticated current audit provenance and readiness passes, no write is needed. If a non-bootstrap different owner holds the database, or CAS/fence fails, do not seize ownership, overwrite revision, blind retry or override a writer; return bounded evidence. A prior partial run with the same authenticated owner/revision and reason may resume only after fresh current checks; do not repeat completed claims. User authorizes this existing native owner claim/release and eligible narrow retirement, not deletion/reset of any database or receipt history, arbitrary SQL, or historical commit reconciliation. The host transition is not represented as already executed by Central.

6. **Forward-ready admission vs live terminal proof:** record `OV_QUEUE_FORWARD_ADMISSION=PASS` only when the current gate, queue, receipt/worker admission and hold readback are sound, current pending items have supported dispositions, no current unclassified operation obstructs future work, and A0.2/A0.3 pass. Ordinary SH-gated residence may legitimately defer a commit until a maintenance window; do not require pending work to drain before D1 if the required normal window depends on D1. Record `OV_QUEUE_FORWARD_OPERATIONAL_READINESS=PASS` only after a genuine new uniquely identified normal session/work item traverses ordinary allowed admission/commit and terminal receipt/release proof (see C). If this is already independently established under the current activation and post-clearance state, reuse that evidence; otherwise complete it in the same campaign using the normal lifecycle, not a forced drain or historical retry.

### A0.2 — Check-only reconciler continuity (already qualified within scope)

Use the prior accepted host handback and exact staged candidate blob `ff03eff1c762f5b106cf514bd70a15a4a91d2951`; verify current installed bytes/owner mode, effective check-only oneshot, active/enabled five-minute timer, unchanged gate runtime binding, pinned 43-file Git inventory and sidecars. One ordinary read-only check and effective-unit readback suffice if unchanged. The 11/11 isolated regressions and actual check-only installation are already accepted; do not rerun full qualification or repeat the destructive wipe test. `RECONCILER_CONCURRENCY_SAFETY=PASS_CHECK_ONLY` is sufficient for A0 when periodic check is nonmutating and cannot restart/replace the live gate. Offline activation candidate and its fixtures are not authorization for unattended repair. Preserve `UNATTENDED_SELF_REPAIR=DEFERRED_SAFETY`; do not reactivate the former auto-restart script or run stage/activate on live runtime. If a real drift is detected, stop unsafe timer behavior reversibly if needed and return the blocker; healthy runtime does not require gratuitous restart.

### A0.3 — OpenViking 0.5.6 activation continuity (already scoped accepted)

Reconfirm actual installed `openviking[bot]==0.5.6` in the backend's uv-tool interpreter, the backend **system** unit `openviking.service` and receipt override, gate **user** unit, configured receipt DB and routing :1933 -> :1934, receipt integration source/version window, `verify_activation(require_receipts=True)` (or authenticated loaded launcher evidence of that exact check) and authenticated MCP initialization. Preserve the accepted current host source pair; earlier 7/7 receipt tests, live initialization and prior PASS remain scoped evidence, not a terminal-commit proof. Do not reinstall or rerun broad compatibility tests on unchanged activation. Record `OV056_ACTIVATION_IDENTITY=PASS` if fresh evidence supports continuity; classify actual changed identities explicitly. No raw credentials/provider bodies.

**A0 decision:** `OV_QUEUE_HISTORICAL_CONTINUITY=LOSS_ACCEPTED_BY_OWNER`, `OV_QUEUE_FORWARD_ADMISSION=PASS`, `RECONCILER_CONCURRENCY_SAFETY=PASS_CHECK_ONLY` and `OV056_ACTIVATION_IDENTITY=PASS` are the entry criteria to sections A/B. Establish A0.2/A0.3 and the pre-release conditions of A0.1 before the live release call. If any necessary condition fails, retain the hold (claimed-but-held is safe), keep curator stopped, do not install/rearm the D1 controller, and return the precise current blocker. Do not demand a missing pre-loss snapshot. On a failure after release, stop new curator triggers without interrupting a running admitted operation, preserve the canonical fence/journal, and use the same owned revisioned native set_hold(..., True, reason) only after a safe publication boundary if containment is required. Do not restore a preimage over newer work or kill a worker to force the publication fence. If active/unknown state prevents safe re-hold, preserve evidence and escalate; no direct SQL, repeated recovery or manual journal reset.

## A. Read/prepare
- Inspect installed owner-only `~/.config/ghdev-108/window.json`, installed `~/.local/share/ghdev-108/idle_window.py`, canonical `openviking-agent-run`, `post-exit-drain.py`, front fence and user units. Record actual file modes, source SHA-256, systemd PIDs/invocation, journal state/attempt, shared and coordinator lock identities, active scheduler metric family/URL, and current Graphiti/OV unresolved states. Keep credentials private.
- Confirm live controller is the approved previous blob and live source contains no unexplained drift. Authenticate the new controller bytes by exact merged Git blob and compute its SHA-256 before staging.
- Run D1 focused Python tests in isolated scratch against exact reviewed merged code plus Node syntax/fence tests only where the changed implementation requires them. Reuse current exact-head trusted GitHub CI for repository-deterministic acceptance; do not waste a second local full-suite run.
- Prove the service is healthy, the front and private backend identities match, the journal is idle, there is no active curator EX or coordinator, and no native or background work will be interrupted by source-only installation. If any prerequisite fails, return BLOCKED rather than stopping a healthy service by guess.

## B. Controlled source-only promotion
- Preserve a byte-identical old controller and owner/mode metadata in private rollback. Promote only the reviewed merged `docs/issue-108/d1/idle_window.py` to the authenticated owner-local installed controller path through a same-filesystem atomic file replacement, preserving restrictive permissions. Verify installed bytes, blob/SHA-256 and any config `pinned_files` entries that actually govern this controller. Do not silently revise pins for unrelated sources or regenerate unrelated config.
- Do not restart the healthy shared front/backend solely to replace the separate curator controller if live inspection proves the controller is loaded fresh per timer/service invocation. If it is cached or if provenance cannot be proved, stop and return the exact current loader interface rather than improvising.
- Keep curator timer/path stopped until post-install identities and tests pass **and all revised A0 forward-admission criteria are satisfied**. Only then rearm via the existing user-systemd units and verify active/enabled state, with a reversible stop plan if the next cycle becomes unsafe.

## C. One bounded natural maintenance cycle
- Let the existing timer/path invoke the normal controller. Do not force a Graphiti approval, inject synthetic remote work, call a second drain, bypass EX, manipulate the scheduler, manually toggle SH/EX or replay an ambiguous submission.
- Capture naturally observed states and real UTC timestamps: `idle -> preparing -> stopping -> stopped -> (scheduler_deferred OR draining -> starting) -> idle`, noting that ordinary pre-stop quiet deferral can return directly from preparing to idle. A recognized post-stop `SchedulerBusy` must recover by ONE normal SH-gated service start, positive bounded backend readiness, and final fenced-ingress check before `idle`; it must never reopen while the backend is down.
- If a natural scheduler-busy interleaving occurs, identify the stage and verify no-EX or terminal-safe-EX provenance. If it does not, do not fabricate the race; focused deterministic regressions plus one ordinary safe host cycle are acceptable for the narrow fix, with race coverage classified as deterministic rather than live-observed.
- Test/observe one natural supported 0/4 outcome as available. For forward OV qualification, use one fresh uniquely identified genuine normal harness session/work item with ordinary nonsecret input and normal capture/enqueue, tenant/source/generation and privacy checks. Allow its commit to proceed only through the normal native gate and scheduler/SH/EX lifecycle; verify actual terminal receipt and release/readback, no duplicate/replay and current hold/queue health. Reuse qualifying new post-clearance work if already observed. Do not inject a synthetic Graphiti remote operation or approve a fact merely to manufacture a test. Use the same natural cycle and existing fixture/recall checks wherever applicable; repair only narrowly evidenced host fixture availability using existing approved paths, not substantive code or source redesign. Do not claim a new Graphiti terminal UUID unless an actually approved, positively source-qualified new fact reaches terminal same-group remote membership and index proof. If no qualifying normal operation becomes terminal within the bounded observation, report forward readiness PARTIAL/not_observed and actual queue/receipt status; do not force another drain. A demonstrated new unsafe or unknown outcome triggers containment; benign quiet deferral is not a failure. C4/C5 remain separately adjudicated.
- Re-read canonical SH/EX and coordinator ownership, front/backend health, scheduler, Graphiti :8766 group `development-knowledge`, OV :1933, live XDG SQLite/guard and preserved applied-turn ledger. Verify original provider route and absence of a direct private backend bypass.
- On an unsafe journal, unknown remote submission, unexplained source/lock drift, or failed backend readiness: preserve the fence and evidence; stop without retry/replay/manual journal reset.

## D. Sanitized handback and stop
Return one allowlisted .tar.gz with a SHA-256/size manifest and:
1. merged-main Git exact SHA/tree/controller blob, CI receipt and installed before/after bytes/modes;
2. journal/lock/service/config nonsecret identities and initial admission;
3. focused test commands/results;
4. controlled replacement and verified rollback identity;
5. timer/path rearm state and native maintenance cycle chronology;
6. gate/Graphiti/OV/SQLite/ledger preservation outside the explicitly authorized hold audit, eligible current-intent disposition and ordinary admitted work; actual mutation paths and final health;
7. specifically labeled live-observed versus deterministic scheduler-busy proof;
8. remaining #108 C4/C5 acceptance (new terminal UUID, same-group source/index, model-bound useful recall) without overstating historical controls;
9. owner historical-loss disposition (not continuity proof), current queue/receipt integrity and nonsecret per-pending-item dispositions, hold preimage/claim/release or no-op readback/audit and actual current unresolved-state proof, rollback/containment and fresh terminal forward-work evidence;
10. current check-only reconciler source/unit/pinned-tree identities, accepted regression provenance and actual timer readback; offline/unattended repair remains deferred;
11. OpenViking 0.5.6 installed package/extras, Python/receipt integration/gate/config/PID activation identities, scoped MCP readback and unverified terminal-operation limitations.
No private backups, raw provider bodies, secret values or Graphiti episode text in the archive.

RESULT=PASS|PARTIAL|BLOCKED
MERGED_MAIN_SHA=<40hex>
MERGED_CONTROLLER_BLOB=<40hex>
OV_QUEUE_HISTORICAL_CONTINUITY=LOSS_ACCEPTED_BY_OWNER
OV_QUEUE_FORWARD_ADMISSION=PASS|BLOCKED|UNVERIFIED|FAIL
OV_QUEUE_FORWARD_OPERATIONAL_READINESS=PASS|PARTIAL|BLOCKED|UNVERIFIED|FAIL
OV_QUEUE_CURRENT_PENDING_DISPOSITIONS=<current identities and ordinary/eligible retirement/blocked disposition>
OV_QUEUE_CURRENT_UNRESOLVED=<none positively established|actual identities|UNVERIFIED>
HOLD_NATIVE_SOURCE_SHA256=<64hex>
HOLD_INITIAL_CLAIM_FINAL=<actual held/owner/revision and audit readback; no-op or containment where applicable>
HOLD_BACKUP_AND_AUDIT=<private preimage digest and sanitized audit revisions>
FRESH_OV_WORK_TERMINAL=<new identity/generation and terminal receipt/release evidence|not_observed>
FIXTURE_FUNCTIONALITY=<observed supported checks and result>
RECONCILER_CONCURRENCY_SAFETY=PASS_CHECK_ONLY|BLOCKED|UNVERIFIED|FAIL
RECONCILER_CORRECTED_SOURCE=<reviewed source hash/identity or none>
RECONCILER_TESTS=<accepted prior qualification/current check or actual new tests>
RECONCILER_TIMER_INITIAL_AND_FINAL=<active/enabled readback>
UNATTENDED_SELF_REPAIR=DEFERRED_SAFETY
OV056_ACTIVATION_IDENTITY=PASS|BLOCKED|UNVERIFIED|FAIL
OV056_RUNTIME_AND_RECEIPT=<package/extras/interpreter/receipt/gate/config/PID identities>
BEFORE_INSTALLED_SHA256=<64hex>
AFTER_INSTALLED_SHA256=<64hex>
JOURNAL_INITIAL_AND_FINAL=<state/attempt pairs>
CURATOR_PATH_TIMER=<active/enabled readback>
NATURAL_CYCLE_OUTCOME=<actual typed result or not_observed>
SCHEDULER_BUSY_TEST=<deterministic PASS|FAIL>
SCHEDULER_BUSY_LIVE=<observed PASS|not_observed|FAIL>
UNCLASSIFIED_REMOTE=none|present|UNVERIFIED
BACKEND_FRONT_AND_SH=PASS|FAIL|UNVERIFIED
LIVE_MUTATION=<exact changed host paths>
ROLLBACK_RETAINED=yes|no
NEW_TERMINAL_GRAPHITI_UUID=<grounded UUID|none>
ISSUE108_C4_C5=PASS|PARTIAL|BLOCKED
EVIDENCE_ARCHIVE_PATH=<absolute>
EVIDENCE_ARCHIVE_SHA256=<64hex>
EVIDENCE_ARCHIVE_BYTES=<integer>
EVIDENCE_MANIFEST_PASS=yes|no

COMMAND_SHAPE_FRICTION:
  encountered=<yes|no>
  events:
    - scenario=<short key>
      requested_shape=<sanitized actual tool invocation>
      effective_shape=<actual effective command|same-as-requested|unknown>
      rewrite_provenance=<none|rtk_opencode_hook|shell_or_alias|other_harness_hook|unknown>
      event_kind=<pre_execution_rejection|execution_failure|successful_recovery|guard_annotation|harness_rewrite|runtime_misbinding|interface_discovery|other>
      execution_effect=<not_executed|executed_failed|executed_succeeded|recovered_after_retry|unknown>
      correction_or_annotation=<decisive bounded fact>
      replacement_shape=<successful corrected shape|none>
      recipe_reference=<GHDEV-10 key|none>
      resource_reference=<resource|none>
      contract_conflict=<yes|no|uncertain>
      durable_gap_candidate=<yes|no|uncertain>
  omitted_sensitive_values=<yes|no>
If no friction: encountered=no, events=[], omitted_sensitive_values=no.

Central owns independent final evidence acceptance, any PR/merge/issue close and parent #105 gate. The owner has authorized the conditional host hold transition and D1 deployment within this contract; no additional Central relay is required between successful admitted steps. Stop after the bounded campaign; no broad model cohort, historical reconstruction or new PR.
<<< LOCAL_AGENT_CONTRACT_END >>>
