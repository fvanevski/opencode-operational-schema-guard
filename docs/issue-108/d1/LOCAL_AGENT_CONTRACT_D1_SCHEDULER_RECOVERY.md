<<< LOCAL_AGENT_CONTRACT_BEGIN >>>
# Issue #108 D1 scheduler-race correction: post-merge host acceptance
HARNESS=Hermes
ROLE=external-host-supervisor
REPO=fvanevski/opencode-operational-schema-guard
PRIMARY_EXECUTION=Hermes host tools (not an interactive OpenCode lease holder)
MUTATION_SCOPE=one reversible exact-merged-source controller-only promotion plus normal curator reactivation
SOURCE_AND_GITHUB_WRITES=forbidden
GRAPHITI_OV_SQLITE_LEDGER_REPLAY_OR_RESTORE=forbidden
HOST_RECONCILER_SOURCE_REMEDIATION=not_authorized_by_this_contract
HOST_RECONCILER_TIMER_CONTAINMENT=bounded_reversible_stop_only_if_unsafe

## Preconditions
Proceed only after Central supplies an independently reviewed and merged exact main SHA, CI receipt and the reviewed controller Git blob. Verify those against fresh GitHub main. Do not deploy from a draft PR, working branch, mutable checkout or merely similar file content. The user-systemd OpenCode :49374 fence and :49375 private backend must be authenticated from current live sources, not a historical PID. Preserve the already recovered journal `idle`, existing canonical SH lock, the exact durable source/ledger/SQLite bytes, and all rollback material. Curator .path/.timer were intentionally stopped with enablement preserved; do not rearm before source installation and health proof. The November 30 host session export is historical evidence, not current live attestation. The controller must still come exclusively from the merged `main@4f8ea3da31bd796ec042ee3119fa58ab9603321f` (Git blob `a63217c64e9a08657e1a7b2ad61ecb8fdfb20646`), whose push-to-main CI was `44796971175` (success); do not substitute any documentation-only staging commit or branch for this application identity. Authenticate all live host-state and version assertions again before applying them.

## A0. Mandatory November 30 host-drift admission: all three gates must PASS
These checks precede section A's controller preparation and **every** section B promotion or curator .path/.timer reactivation. Record positive evidence and absence/unknown evidence separately. A failure or missing authoritative proof is `BLOCKED`, not inferred success from gate health, an empty newly created database, or the earlier full-wipe demonstration.

**A0.1 — OpenViking queue historical continuity (`OV_QUEUE_HISTORICAL_CONTINUITY`).** The November 30 session observed missing `~/.local/state/openviking-commit-gate/` and a newly created `queue.sqlite3` around 16:03 PST. Authenticate current service/queue/receipt paths and SQLite identity; identify the last trustworthy pre-loss state or coherent backup, if available, and the recovery window. Compare read-only canonical queue/receipt status, prior journals, and any applicable Graphiti remote terminal or unresolved identities, preserving each evidence class and original source/group. A new empty queue is **not** proof that outstanding attempts settled. PASS only when reliable, independently authenticated evidence establishes that no relevant previously unresolved/unknown mutation is unaccounted for, or establishes its already-terminal non-replay disposition. If pre-loss state cannot be reconciled or the result is ambiguous, report `BLOCKED` with the exact uncertainty and preserve current bytes. No SQLite restore/replacement, queue fabrication, at-most-once reclassification, Graphiti retry or EX drain may be used to manufacture continuity.

**A0.2 — Corrected runtime reconciler (`RECONCILER_CONCURRENCY_SAFETY`).** Inspect the effective `openviking-graphiti-runtime-check.{service,timer}` and `~/.local/share/openviking-commit-gate/reconcile-graphiti-runtime.sh`, current imported `graphiti-runtime/{phase2,phase3,phase4}`, `.pinned-commit`, `git/guard.git`, `.manifest.sha256`, `.identity.json`, and gate `graphiti_runtime_dir` binding. The November 30 export's reconciler removed/replaced live phase directories and restarted the gate without demonstrated SH/EX/active-gate coordination; its successful no-op and full-wipe checks do not satisfy this gate. Require a **separately reviewed and already installed** correction, its exact source/mode/rollback provenance, and deterministic tests proving: (a) no-op with clean authorized source; (b) complete source-plus-modes and no-extra-files equivalence against the pinned Git tree, not a self-generated manifest alone; (c) complete identity/manifest restoration after full-tree loss; (d) safe staging/atomic or rollback-safe switch with explicit failed-command propagation and no partial live source on failure; (e) safe deferral while active gate/commit/SH/EX or remote ownership is unresolved, without interrupting a live gate; and (f) healthy fresh gate import/MCP readback after a permitted recovery. Do not repeat a destructive production wipe. **This contract does not authorize Hermes to design/edit the reconciler or alter its safety semantics.** If the unsafe implementation remains, preserve the healthy gate, optionally stop **only the reconciliation timer** as reversible containment without disabling it or changing source, record its active/enabled status, and return `BLOCKED` for Central-owned correction; no curator rearm.

**A0.3 — OpenViking 0.5.6 activation (`OV056_ACTIVATION_IDENTITY`).** The session reported `openviking[bot]==0.5.6` and a locally widened receipt-integration compatibility range in `ov_receipt_integr/version.py`. Authenticate the actual installed package/version/extras and Python interpreter, receipt integration source/version window and dependency imports, the effective backend `openviking.service`, gate source/config/receipt DB path, loaded process epochs, and the `:1933` gate → `:1934` backend routing. Verify the current `verify_activation` result, read-only receipt/gate compatibility and authenticated MCP initialization, keeping all tokens and raw bodies private. Compare against the accepted predecessor activation and classify changed artifacts explicitly. PASS requires positive live configuration-and-loaded-runtime identity with no incompatible receipt/gate contract; 7/7 historical focused tests and an HTTP 200 alone remain **scoped provenance**, not full terminal commit acceptance. Do not reinstall, downgrade, reset, trigger remote writes or repeat a terminal Graphiti attempt to force PASS.

**A0 decision.** `OV_QUEUE_HISTORICAL_CONTINUITY=PASS`, `RECONCILER_CONCURRENCY_SAFETY=PASS` and `OV056_ACTIVATION_IDENTITY=PASS` are **all required** for section B and the first natural D1 cycle. If any is `BLOCKED`/`UNVERIFIED`/`FAIL`, leave curator .path/.timer stopped, do not install/rearm the D1 controller, do not disturb healthy gate/backend services, preserve reversible containment and return a sanitized bounded handback. A corrected reconciler requires independent approved source and deterministic qualification; this handoff grants no implementation authority for it.

## A. Read/prepare
- Inspect installed owner-only `~/.config/ghdev-108/window.json`, installed `~/.local/share/ghdev-108/idle_window.py`, canonical `openviking-agent-run`, `post-exit-drain.py`, front fence and user units. Record actual file modes, source SHA-256, systemd PIDs/invocation, journal state/attempt, shared and coordinator lock identities, active scheduler metric family/URL, and current Graphiti/OV unresolved states. Keep credentials private.
- Confirm live controller is the approved previous blob and live source contains no unexplained drift. Authenticate the new controller bytes by exact merged Git blob and compute its SHA-256 before staging.
- Run D1 focused Python tests in isolated scratch against exact reviewed merged code plus Node syntax/fence tests only where the changed implementation requires them. Reuse current exact-head trusted GitHub CI for repository-deterministic acceptance; do not waste a second local full-suite run.
- Prove the service is healthy, the front and private backend identities match, the journal is idle, there is no active curator EX or coordinator, and no native or background work will be interrupted by source-only installation. If any prerequisite fails, return BLOCKED rather than stopping a healthy service by guess.

## B. Controlled source-only promotion
- Preserve a byte-identical old controller and owner/mode metadata in private rollback. Promote only the reviewed merged `docs/issue-108/d1/idle_window.py` to the authenticated owner-local installed controller path through a same-filesystem atomic file replacement, preserving restrictive permissions. Verify installed bytes, blob/SHA-256 and any config `pinned_files` entries that actually govern this controller. Do not silently revise pins for unrelated sources or regenerate unrelated config.
- Do not restart the healthy shared front/backend solely to replace the separate curator controller if live inspection proves the controller is loaded fresh per timer/service invocation. If it is cached or if provenance cannot be proved, stop and return the exact current loader interface rather than improvising.
- Keep curator timer/path stopped until post-install identities and tests pass **and all A0 admission gates are PASS**. Only then rearm via the existing user-systemd units and verify active/enabled state, with a reversible stop plan if the next cycle becomes unsafe.

## C. One bounded natural maintenance cycle
- Let the existing timer/path invoke the normal controller. Do not force a Graphiti approval, inject synthetic remote work, call a second drain, bypass EX, manipulate the scheduler, manually toggle SH/EX or replay an ambiguous submission.
- Capture naturally observed states and real UTC timestamps: `idle -> preparing -> stopping -> stopped -> (scheduler_deferred OR draining -> starting) -> idle`, noting that ordinary pre-stop quiet deferral can return directly from preparing to idle. A recognized post-stop `SchedulerBusy` must recover by ONE normal SH-gated service start, positive bounded backend readiness, and final fenced-ingress check before `idle`; it must never reopen while the backend is down.
- If a natural scheduler-busy interleaving occurs, identify the stage and verify no-EX or terminal-safe-EX provenance. If it does not, do not fabricate the race; focused deterministic regressions plus one ordinary safe host cycle are acceptable for the narrow fix, with race coverage classified as deterministic rather than live-observed.
- Test/observe one natural supported 0/4 outcome as available; do not claim a new Graphiti terminal UUID unless an actually approved, positively source-qualified new fact reaches terminal same-group remote membership and index proof.
- Re-read canonical SH/EX and coordinator ownership, front/backend health, scheduler, Graphiti :8766 group `development-knowledge`, OV :1933, live XDG SQLite/guard and preserved applied-turn ledger. Verify original provider route and absence of a direct private backend bypass.
- On an unsafe journal, unknown remote submission, unexplained source/lock drift, or failed backend readiness: preserve the fence and evidence; stop without retry/replay/manual journal reset.

## D. Sanitized handback and stop
Return one allowlisted .tar.gz with a SHA-256/size manifest and:
1. merged-main Git exact SHA/tree/controller blob, CI receipt and installed before/after bytes/modes;
2. journal/lock/service/config nonsecret identities and initial admission;
3. focused test commands/results;
4. controlled replacement and verified rollback identity;
5. timer/path rearm state and native maintenance cycle chronology;
6. gate/Graphiti/OV/SQLite/ledger nonmutation and final health;
7. specifically labeled live-observed versus deterministic scheduler-busy proof;
8. remaining #108 C4/C5 acceptance (new terminal UUID, same-group source/index, model-bound useful recall) without overstating historical controls;
9. authenticated current-vs-pre-loss OpenViking queue/receipt continuity and any unresolved/unknown record identities (sanitized, no record bodies);
10. reconciler script/unit/pinned-tree hashes, approved correction provenance, deterministic concurrency/failure tests and actual timer containment/readback;
11. OpenViking 0.5.6 installed package/extras, Python/receipt integration/gate/config/PID activation identities, scoped MCP readback and unverified terminal-operation limitations.
No private backups, raw provider bodies, secret values or Graphiti episode text in the archive.

RESULT=PASS|PARTIAL|BLOCKED
MERGED_MAIN_SHA=<40hex>
MERGED_CONTROLLER_BLOB=<40hex>
OV_QUEUE_HISTORICAL_CONTINUITY=PASS|BLOCKED|UNVERIFIED|FAIL
OV_QUEUE_PRELOSS_AUTHORITY=<authenticated source/time or unavailable>
OV_QUEUE_UNRESOLVED_DISPOSITION=<positive non-replay proof or bounded unknown>
RECONCILER_CONCURRENCY_SAFETY=PASS|BLOCKED|UNVERIFIED|FAIL
RECONCILER_CORRECTED_SOURCE=<reviewed source hash/identity or none>
RECONCILER_TESTS=<deterministic tests and result or not_run>
RECONCILER_TIMER_INITIAL_AND_FINAL=<active/enabled readback>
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

Central owns independent acceptance, any PR/merge/issue close and parent #105 gate. Stop after the bounded campaign. No broad model cohort or new PR.
<<< LOCAL_AGENT_CONTRACT_END >>>
