<<< LOCAL_AGENT_CONTRACT_BEGIN >>>
# #118 — consolidated source/host admission evidence and diagnostic qualification

**COMPLETED historical contract — do not rerun.** The owner accepted the scoped deployment and empirical residuals; see [acceptance record](../graphiti-memory/ACCEPTANCE.md) and [current runbook](../graphiti-memory/OPERATIONS.md). Original instructions are preserved solely for provenance and provide no current mutation or activation authorization.

LOCAL_AGENT_HARNESS=hermes
EXECUTION_MODE=HOST_SUPERVISOR
PRIMARY_ROLE=read-only host evidence + disposable diagnostic tests
REPO_ID=fvanevski/opencode-operational-schema-guard
ISSUE_NUMBER=118
BASE_MAIN_SHA=17564c7f327a958607b973aa8e9f4faae5e64abc
BASE_TREE=01da930c6c95e836a4c8b8149cf944043a4fa978
BRANCH=issue/118
TARGET_SHA=authenticate exact kickoff SHA
PARENT_GATE=none
PRODUCTION_IMPLEMENTATION=Central-owned; not yet staged because complete installed gate contract unavailable
GITHUB_WRITES=forbidden
LOCAL_SOURCE_EDITS=forbidden except disposable fixture files required by tests
HOST_MUTATIONS=private scratch, sanitized evidence copies only
LIVE_SERVICE_CONFIG_DATA_LOCK_MUTATION=forbidden
NO_RECOVERY_REPLAY_OR_FORCED_MAINTENANCE=required
EVIDENCE_DELIVERY=one sanitized private tar.gz attached to Central; no GitHub upload
RESULT_AUTHORITY=Central independent design/implementation adjudication

## Mission

Complete all host-bound prerequisites in ONE coherent slice. Read CENTRAL_DESIGN.md and the complete contract from the exact branch commit. Confirm actual native gate lifecycle and obtain complete inspectable source inputs for Central's production implementation. Reuse recent #108/#117 host receipts where unchanged; no repeated health/backup/model/recall campaigns. The source-confirmed missing initiation predicate is not proof of sustained starvation. If existing admitted independent OV progress is already positively established, return the no-change case. If live state is healthy but evidence is insufficient, complete the source/runtime collection, not an artificial production reproduction.

## A. Authenticate source and runtime

Use a new owner-only scratch location outside an occupied checkout. Native git fetch origin issue/118, verify fetched exact full SHA from kickoff, create detached worktree at that SHA (verify clean and git rev-parse HEAD); authenticate remote main and issue #118. Do not use a moving ref as source. If main has advanced, report delta and stop only if source/contract changed materially; no merge/rebase/reset. Reuse installed source comparison from closeout for D1 a63217c... and check-only monitor; refresh actual effective source and service identities. Verify current unit invocation/epoch, managed front/private backend, gate/receipt service, actual worker interpreter, canonical shared lock path and device/inode, coordinator journal, actual native SH owner chain, current hold/revision, actual scheduler/quiet grace and timers. Source path examples are historical; authenticate effective config, launcher and process-open files. No raw environments, credential-bearing argv, or secrets in handback. Do not open an inference session, acquire the live EX/SH lock as a probe, mutate any lock, start/stop/restart healthy services, pause triggers or force a maintenance window.

## B. Return exact complete implementation inputs (critical)

The historical gate excerpts and SOURCE.diff are insufficient to implement against the actual current runtime. Return the complete current relevant installed source, in private sanitized source files with path/mode/size/SHA-256 and current loaded process/source association:
- Actual gate Python main (Config, QueueDB, Worker, handler/status routes, entrypoint and worker loop), admission_hold, shared_work, receipt_protocol, admission_exec, actual shim and any directly imported local module needed to interpret those paths. Include complete functions/classes and dependencies, not selected snippets of uncertain completeness. Authenticate current gate source against accepted pins, note any actual drift and identify immutable source origin if available. Include current D1 installed controller and native launcher/fence/readiness/curator wrapper identity; if exact repo bytes match, cite full SHA/blob/path rather than duplicating known source. Do not return stock package tree, model weights or unrelated dependencies. 
- Exact native read-only status surfaces and payload shape, actual eligibility/next-ready selection including hold, tenant, time/backoff, failed/unknown/inflight, submitted/resolved and terminal release semantics. Include actual native schema DDL for the relevant tables/triggers (no table contents), version, gate status projection fields and any sidecar publication semantics. Provide the complete implementation of actual receipt/unknown reconciliation and normal terminal release; distinguish read-only receipt projection from mutating lookup.
- Exact native canonical flock acquisition/release code and actual service SH admission/start path (shim/admission_exec, relevant systemd fragment/drop-ins, coordinator check-start, service startup/ready evidence). Prove which process holds which independent open-file-description lease, whether a temporary coordinator SH can coexist with the service's normal SH, how competing EX attempts are handled, and whether the backend start can block indefinitely. Do not test by contending with production. Include actual configured worker tick/poll interval, quiet grace, drain enablement, lock flags, receipt/HTTP timeout and retry/backoff/recovery values as nonsecret scalar fields, timer/path schedule, gate worker status/health and how native status changes at claim/processing/terminal/deferral. Include actual source/config pin dependencies and relevant trigger source. Do not export raw TOML/env/password/token/authorization headers or service secret values.
- Review all copied source for secrets/private payloads. Complete ordinary program code is authorized for private Central evidence. If redaction required, record original SHA-256, sanitized SHA-256, exact redacted line span/reason; do not silently rewrite code or omit needed methods. If a secret-bearing section prevents safe extraction, provide the exact bounded blocker and nonsecret behavior. Do not upload host source or archive to repository.

## C. Central diagnostic tests and live read-only observation

From detached exact worktree:
```sh
cd docs/issue-118
python3 -m py_compile inspect_gate.py test_inspect_gate.py
python3 -m unittest -v test_inspect_gate
```
Use actual system Python compatible with installed gate. Tests are disposable; never set live fixture paths. Capture actual command exits and results. No production edits if test fails; report exact traceback and source. This diagnostic is not an admission authority. If fixture tests pass, set DATABASE, LEASE, GATE_SOURCE, HOLD_SOURCE, SHARED_SOURCE, ADMISSION_SOURCE to the authenticated actual paths (resolve actual targets, do not guess from historical paths) and use:
```sh
python3 inspect_gate.py --database "$DATABASE" --lock "$LEASE" --source "$GATE_SOURCE" --source "$HOLD_SOURCE" --source "$SHARED_SOURCE" --source "$ADMISSION_SOURCE" > "$PRIVATE_EVIDENCE/queue-observation.json"
```
Add repeated --source flags for other actual local source dependencies. PRIVATE_EVIDENCE is owner-only. If missing sidecars, permissions, schema/hold mismatch, source drift or diagnostic failure, preserve result as unavailable; use actual existing explicitly read-only native status/consistent projection where safe, without creating state or modifying permissions. Do not use immutable=1 against active WAL. No raw rows, raw database, receipt lookup that can reconcile, Worker construction/build_runtime or import executing live code. The script's state counts are diagnostic only. Verify actual source rules, including any semantic difference from historical SQL; record it rather than change the script. Independently inspect canonical native status/logs and read-only snapshots for bounded cohort progression. Use short/batched commands; no expensive scan or long foreground wait.

## D. Decide baseline independent-progress status without manipulating work

Inspect existing bounded native service/curator/gate logs and current actual work population. Try to identify naturally occurring OV-only intervals with Graphiti non-actionable, managed OpenCode remaining SH-held or safely yielded, actual gate eligibility, trigger and receipt terminal outcome. Bind evidence to observed timestamps, service epoch, queue identity and original tenant/generation/request key with safe pseudonym or digest; export nonsecret IDs only where needed. No current real eligible OV-only interval is not proof of no starvation. Do not clear Graphiti backlog, generate synthetic remote work, retire/rekey pending items, force hold changes or stop service to manufacture a trace. The active Hermes harness itself may cause expected preflight deferral; distinguish it from controller no_work and actual gate shared_lease_active. If an ordinary existing independent maintenance route is discovered, authenticate source and existing positive native lifecycle/lock evidence; return EXISTING_INDEPENDENT_ROUTE_PROVEN only on positive proof. If source confirms conditional lack of trigger and no alternate route, return CONDITIONAL_GAP_CONFIRMED even if no live starvation window is available; a production reproduction is not mandatory for this first source slice. If contract unavailable, classify UNKNOWN with exact blocker; still return all safe evidence. No new acceptance test or live mutation.

## E. Deliver comprehensive implementation handback once

Return one owner-only sanitized allowlisted tar.gz, including:
- source-inventory.json, complete sanitized source files from B, source-origin/loaded-identity and redaction map; actual relevant schema DDL and config/launcher/status contract projection.
- queue-observation.json or actual failure receipt plus existing safe native observation; gate/receipt/lease/journal/trigger chronology and current runtime identity; code-to-observation mapping for eligible versus held/deferred/unknown.
- diagnostic-tests.txt, actual native command/exits, evidence-backed conclusion on current independent route and necessary interface changes; **do not design or implement production semantic code locally**. Identify actual gate facilities Central can reuse and exact missing pieces; do not choose architecture, thresholds, state machine or weaken any invariant.
- friction.txt with canonical block, manifest.json with SHA-256 and exact bytes for every regular payload except itself, omitted/missing reason. Reopen archive; verify member names/path safety/no duplicates/symlinks/hardlinks/special files, recompute all payload hashes/bytes, external SHA-256/size and privacy inspection. Keep private archive outside automatic scratch prune until Central adjudicates. No raw DB, private source conversation, raw provider payloads, secrets or private backups. 
Complete independent safe tasks even when one observation unavailable. Mechanical diagnostic command/path corrections and disposable fixture setup within these boundaries allowed; no code patch or new PR. Central owns substantive source implementation, test design, independent review, merge and later exact-main activation; no historical recovery or backup remediation.

HANDOFF_RESULT=PASS|PARTIAL|BLOCKED
MAIN_SHA=<40hex>
TARGET_SHA=<40hex>
CURRENT_GATE_SOURCE_CONTRACT=complete|partial|unavailable
SOURCE_IDENTITY=<actual hashes/loaded association and drift>
GATE_ELIGIBILITY_TERMINAL_CONTRACT=<exact source refs/status>
NATIVE_LEASE_RESTART_CONTRACT=<actual source refs/observations>
DIAGNOSTIC_TESTS=<actual exit and count>
READ_ONLY_QUEUE_PROJECTION=<actual observation or typed unavailable>
INDEPENDENT_OV_ROUTE=EXISTING_INDEPENDENT_ROUTE_PROVEN|CONDITIONAL_GAP_CONFIRMED|UNKNOWN
LIVE_OV_ONLY_STARVATION=observed|not_observed|UNVERIFIED
CURRENT_HEALTH=<actual scoped readback>
HOST_MUTATIONS=<private scratch/evidence only>
SOURCE_MISSING_OR_REDACTED=<exact files/sections/reasons>
EVIDENCE_ARCHIVE_PATH=<absolute private path>
EVIDENCE_ARCHIVE_SHA256=<64hex>
EVIDENCE_ARCHIVE_BYTES=<integer>
EVIDENCE_MANIFEST_PASS=yes|no
EVIDENCE_PRIVACY_CHECK=PASS|BLOCKED

COMMAND_SHAPE_FRICTION:
  encountered=<yes|no>
  events:
    - scenario=<short key>
      requested_shape=<sanitized actual invocation>
      effective_shape=<actual effective shape|same-as-requested|unknown>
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
If none: encountered=no, events=[], omitted_sensitive_values=no.

Native tools authoritative. RTK only for routine output if evidence preserved; Serena/Probe targeted source extraction only where useful, OpenViking historical context not live authority. Stop after complete one packet. No GitHub writes, no live source/config/data changes, no new implementation decisions delegated.
<<< LOCAL_AGENT_CONTRACT_END >>>
