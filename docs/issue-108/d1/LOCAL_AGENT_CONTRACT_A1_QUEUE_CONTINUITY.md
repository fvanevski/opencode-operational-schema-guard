<<< LOCAL_AGENT_CONTRACT_BEGIN >>>
# GHDEV #108: final bounded A1 queue-continuity reconciliation

**SUPERSEDED — DO NOT EXECUTE.** Owner accepts historical queued-item loss; historical continuity remains unverified and is no longer a recovery objective. This immutable historical campaign is retained for audit only. The current executable authority is `LOCAL_AGENT_CONTRACT_D1_SCHEDULER_RECOVERY.md` on the subsequently authenticated staging commit. Its forward admission and conditional native hold-release authorization supersede this document's read-only historical scope; never combine the two procedures.
HARNESS=Hermes (external host supervisor; not an interactive OpenCode lease holder)
REPO=fvanevski/opencode-operational-schema-guard
SOURCE_BRANCH=docs/108-d1-host-admission
SOURCE_PARENT_SHA=8e97f91f81cff84b50c67b16974e0ef6b82a7734
D1_PRODUCTION_MAIN_SHA=4f8ea3da31bd796ec042ee3119fa58ab9603321f
PRIMARY_SCOPE=read-only historical queue / receipt / process evidence and owner-disposition proposal
HOST_WRITES=forbidden
GITHUB_WRITES=forbidden
EX_GRAPHITI_OV_REPLAY_OR_RESTORE=forbidden
CURATOR_REARM_AND_D1_PROMOTION=forbidden
RECOVERY_HOLD_CLEARANCE=forbidden

## Objective and governing authority
Central accepts the prior host campaign as a bounded check-only reconciler installation and scoped OpenViking 0.5.6 activation. The original D1 host admission is NOT satisfied because A1 historical queue continuity is UNVERIFIED. Do not rerun 11/11 reconciler tests, move source, restart services, repromote units, or reopen broad OpenViking installation work. This is one evidence-only final A1 pass; it should terminate with a bounded PASS or explicitly UNVERIFIED/BLOCKED outcome. Never convert absence of a backup into a claimed negative proof.

## Source anchors to reconcile, not to presume authoritative current
(1) Previously supplied D1 host evidence generated 2026-11-20T18:15:00Z reported the gate's queue: complete=1946, dead=19, failed=12, pending=0, inflight=0, unknown=0. It separately reported historical unresolved_failures=14, failed_tasks=16 with mixed resolution, and generation_gap=102. These are a historical point-in-time snapshot, NOT a current gate status. The source was the user-supplied `ghdev108-d1-evidence.tar.gz` (03-remote-reconciliation.json); if original bytes are unavailable to Hermes, label this an operator-supplied prior evidence reference rather than reasserting its identities as live.
(2) The November 30 OpenCode session (session id `ses_dd119e890ffekJ4ZYHlV3dp05o`) recorded `~/.local/state/openviking-commit-gate/` absent around 16:00 PST. By ~16:05 PST it existed with `queue.sqlite3` size 81920 bytes; the gate was restarting and failing with a missing reviewed Graphiti runtime. Thus 16:26:48 PST is a subsequently reported SQLite **mtime**, NOT a proven database rebuild/birth time.
(3) The latest sanitized host admission archive `ghdev108-host-admission-20261201T010800Z.tar.gz` recorded current queue pending=4, inflight=0, unknown=0, commit_attempts=0, memory_work=0, and `recovery_hold.held=1 owner=bootstrap`. Earliest surviving pending `first_requested` is 16:12:00 PST. Current service and receipts are still live/mutable; reauthenticate now.

## A1. Focused no-write source/time reconstruction
1. Authenticate gate/backend executable/source/config identities, actual user-vs-system units, current clock/timezone, effective canonical gate SQLite path, actual backend commit-receipt database `/opt/openviking/data/_system/commit_receipts/commit_receipts.sqlite3`, immutable source readback, and caller authorization context. Do not disclose bearer/ROOT credentials, source session texts or provider bodies.
2. Establish the DB directory/file creation evidence separately from file modification: filesystem birth time if supported, inode/dev, mtime/ctime, first durable schema/intent/log observations. Explicitly note ctime is NOT creation time. Identify the systemd NAMESPACE outage start and end using bounded user journal excerpts and service invocation evidence. Search for last demonstrably successful gate worker/execution, not only listener startup. Distinguish backend :1934 and front/gate :1933 availability, and separately prove any EX/receipt commits.
3. Search ONLY plausible existing evidence sources for Nov 20 -> Nov 30: canonical journal and current/known backup paths; previously issued GHDEV/D1 evidence packets; canonical read-only gate status, queue, failures and unresolved surfaces; independent backend ReceiptBackend DB and read-only receipt identity surfaces; bounded systemd and backend logs. Do not do a broad recursive home scan, historic migration, data recovery by guess, or bulk text dump. Validate sources' creation times, provenance, scope and read authority.
4. Inspect current source/schema before querying SQLite. Use bounded `mode=ro` consistent read transactions (no schema initialization or ad hoc migration). Preserve receipt owner scope `(account,user_id,actor_peer,session_id)`, requested generation, outcome, terminality, `release_proven` and original timestamp where present. Use ROOT only for established authorized read-only receipt interfaces. Do not send a request that could trigger `recover`, `retry`, commit, archive creation, Graphiti work, model generation or hidden repair.
5. Construct a small interval ledger: last accepted Nov20 baseline; evidence of successful/failed gate operations up to the first proven service outage; any period without continuous logs; first restored DB; all current pending intents; current backend receipt statuses. Every claimed disposition must have an actual source identity and timestamp, not just an aggregate count. Known terminal failed/dead and historical unresolved_failure counts remain distinguished from potentially unknown remote side effects.

## A2. Classify uncertainty without replay
- For each relevant attempt or bounded source/time interval, classify: `TERMINAL_SAFE` (original authoritative terminal receipt and release provenance); `NOT_ATTEMPTED` (positive admissible evidence no EX/commit occurred); `PENDING_NOT_SUBMITTED` (positive gate-specific evidence); or `UNKNOWN/UNVERIFIED`. A 404, missing row, absence of a log line or an empty replacement DB alone proves none of these.
- For four currently pending intents, record nonsecret session/generation identities, creation evidence and the exact meaning of `recovery_hold=bootstrap`; distinguish an accepted enqueue from an actual downstream commit. Do NOT clear the hold, advance generations, retag failed intents or requeue work. Do not silently close out historic 14 unresolved failures.
- PASS A1 only if trustworthy independent evidence covers every possible in-flight/unknown mutation in the material continuity interval, including previously terminal dispositions, and the present queue remains fail-closed. Failure to prove continuity means `OV_QUEUE_HISTORICAL_CONTINUITY=UNVERIFIED` or `BLOCKED`. The recognized risk of permanent missing historical queue data does not authorize assuming that it is safe.
- If the records cannot resolve the gap, STOP this investigation rather than iterating into side campaigns. Return a two-option Central owner-decision brief: (i) maintain closed gate and defer D1, or (ii) propose a distinct forward-only, fenced new epoch with explicit acceptance of irrecoverable prior history, quarantined/never-replayed unknowns and an independently tested owner-disposition protocol. Option (ii) is a proposal only: its approval, architecture, data mutations and execution are NOT authorized here.

## Output: one compact sanitized evidence handback
Produce an allowlisted private tar.gz with: `timeline.json`, `sources.json`, `nonsecret-attempt-matrix.json`, `pending-and-hold.json`, `a1-decision.md`, `manifest.json`, `friction.txt`. Include exact source identities, temporal gaps, result provenance, relevant read-only commands/exit codes, observed omissions, digest/size manifest and actual archive checksum. No raw SQLite files, unredacted journals/session exports, receipt payloads, source episode texts, secrets, credential file paths with values, private backups, or GitHub artifacts. Do not upload to GitHub; attach the sanitized archive to Central.

HANDOFF_RESULT=PASS|PARTIAL|BLOCKED
OV_QUEUE_HISTORICAL_CONTINUITY=PASS|UNVERIFIED|BLOCKED|FAIL
LAST_KNOWN_AUTHENTICATED_SNAPSHOT=<source/time or unavailable>
QUEUE_DB_CREATION_EVIDENCE=<positive birth/source observation or unavailable>
TIMELINE_COVERAGE=<interval(s) and gaps>
PRIOR_TERMINAL_REMOTE_PROOF=<receipt/source bounded summary or unavailable>
UNKNOWN_REMOTE_OR_EX=<identified nonsecret scope or UNVERIFIED>
CURRENT_PENDING_INTENTS=<four identities/dispositions or changed state>
RECOVERY_HOLD=<observed owner/revision/state>
HOST_MUTATIONS=none
CURATOR_REARM=not_performed
D1_CONTROLLER_PROMOTION=not_performed
EVIDENCE_ARCHIVE_PATH=<absolute>
EVIDENCE_ARCHIVE_SHA256=<64hex>
EVIDENCE_ARCHIVE_BYTES=<integer>
EVIDENCE_MANIFEST_PASS=yes|no

COMMAND_SHAPE_FRICTION:
  encountered=<yes|no>
  events:
    - scenario=<short key>
      requested_shape=<sanitized actual invocation>
      effective_shape=<actual command or same-as-requested>
      rewrite_provenance=<none|rtk_opencode_hook|shell_or_alias|other_harness_hook|unknown>
      event_kind=<pre_execution_rejection|execution_failure|successful_recovery|guard_annotation|harness_rewrite|runtime_misbinding|interface_discovery|other>
      execution_effect=<not_executed|executed_failed|executed_succeeded|recovered_after_retry|unknown>
      correction_or_annotation=<bounded fact>
      replacement_shape=<corrected shape or none>
      recipe_reference=<GHDEV-10 key or none>
      resource_reference=<source or none>
      contract_conflict=<yes|no|uncertain>
      durable_gap_candidate=<yes|no|uncertain>
  omitted_sensitive_values=<yes|no>
If no friction: encountered=no, events=[], omitted_sensitive_values=no.

Stop on missing permissions rather than altering access controls. Central owns interpretation, any new-epoch policy/approval, D1 activation, issue #108 / parent #105 and all PR/merge decisions.
<<< LOCAL_AGENT_CONTRACT_END >>>
