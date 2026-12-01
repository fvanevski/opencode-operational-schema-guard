# Graphiti / OpenViking integration — operator runbook

**Status:** accepted operational baseline, 2026-12-01 UTC; #105–#108 completed. This document describes the qualified deployment, not a generic installation recipe, a guarantee of present host health, or permission to mutate durable state. The [acceptance record](ACCEPTANCE.md) is the provenance and limitations index. Read current effective units, installed files/config, GitHub source and service state before any operational change. Historical design and deployment contracts are not current executable recovery instructions.

## Topology and authority

The final host receipt qualified OpenCode v2.4.3 with the installed V10 guard, OpenViking 0.5.6 with bot extras and receipt integration, and the ordinary Graphiti development-knowledge workflow. Root repository V9 and installed V10 are distinct; never substitute one for the other. The accepted application source anchor is `main@4f8ea3da31bd796ec042ee3119fa58ab9603321f`; documentation updates do not deploy new application code.

| Role | Accepted binding (loopback unless otherwise configured) | Operator rule |
| --- | --- | --- |
| Native OpenCode client | front 49374, normal authenticated shim | No direct inference-capable private backend route. |
| Ingress fence | user `ghdev-ingress-fence.service`, 49374 | Journal-controlled admission; tracks HTTP/SSE/WebSocket activity; diagnostic status is not an alternate client API. |
| Native server | user `opencode-serve.service`, private 49375 | Managed foreground server under original shim, canonical SH lease, V10 guard; do not spawn an unmanaged second server. |
| Provider | actual configured LiteLLM bridge `http://127.0.0.1:8002/v1` at final receipt | Verify real model/provider route; no temporary relay or duplicate timed plugin in production. |
| Graphiti | `http://127.0.0.1:8766/mcp`, group `development-knowledge` | Read-only model-facing tool policy; source-qualified recall; post-exit curator owns mutations. The default graph name is not the group ID. |
| OV commit gate | user `openviking-commit-gate.service`, 1933 | Normal client ingress, tenant binding, revisioned hold, queue and canonical EX; never bypass to backend for a commit. |
| OV backend | system `openviking.service` with receipt override, private 1934 | UV-tool Python with qualified package/extras and receipt integration; service-private receipt database. |
| Curation | user `ghdev-curator-prod.path`, `.timer`, `.service` | Existing autonomous maintenance coordinator and admitted post-exit drain. |
| Runtime integrity monitor | user `openviking-graphiti-runtime-check.timer` and `.service` | Five-minute check-only timer at qualification. No unattended runtime replacement or gate restart. |

Read actual unit fragments/drop-ins, process identity, effective config and listener ownership. Do not rely on a historical PID or infer healthy admission from an open TCP socket. The authoritative native database is the populated SQLite opened by the actual server (historical XDG_DATA_HOME path under /opt), not an empty guessed file in another XDG tree.

## Routine read-only inspection

Use normal owner credentials and the native systemd/CLI interfaces. These observed unit names are examples bound to the accepted topology; resolve any renamed unit from effective current state. Use selective properties instead of printing full environments, command lines or secret-bearing configs.

```sh
systemctl --user show ghdev-ingress-fence.service opencode-serve.service openviking-commit-gate.service ghdev-curator-prod.service ghdev-curator-prod.timer ghdev-curator-prod.path openviking-graphiti-runtime-check.service openviking-graphiti-runtime-check.timer -p Id -p ActiveState -p SubState -p Result -p MainPID -p InvocationID -p FragmentPath -p DropInPaths
systemctl show openviking.service -p Id -p ActiveState -p SubState -p Result -p MainPID -p InvocationID -p FragmentPath -p DropInPaths
systemctl --user is-enabled ghdev-curator-prod.timer ghdev-curator-prod.path openviking-graphiti-runtime-check.timer
ss -ltn
```

A oneshot service being inactive between successful timer wakes is normal. A snapshot can coincide with an ordinary maintenance window. Use a bounded repeat observation rather than restart on a single transitional state. Read the owner-only effective window config, journal and scoped gate/curator status privately; report sanitized fields. Read actual native foreground session and background-job state, canonical gate and provider scheduler state, ingress active count, actual SH/EX and coordinator lock ownership; absence of a filename or an unheld publication lock is not a proof of global quiescence. Never acquire/release another process's lock as a health probe.

For native OpenCode, use an installed supported command with the actual working directory, authenticated shim and positional message (not invented `--prompt`). The shared service requires the correct password binding, historically `OPENCODE_PASSWORD` from its owner-only service-password environment file. Discover the effective path from the authenticated launcher/unit; do not guess, print, copy into a command argument, or use ambient mismatched credentials. Only load a trusted owner-controlled file according to the actual supported launcher; do not source arbitrary unit environment text as shell code. An authentication rejection is not evidence of an unhealthy backend; a transient 503 during a fenced maintenance window is expected. Do not create inference work for routine housekeeping.

For streamable HTTP MCP, authenticate actual endpoint/transport and credentials; observed initialize required `Content-Type: application/json`, `Accept: application/json, text/event-stream` and the admitted Bearer credential at OV gate. Preserve any returned `Mcp-Session-Id` HTTP response header where the actual server is stateful. Inspect JSON/SSE envelopes structurally. A plain unauthenticated GET, HTTP 406, empty default graph or truncated list is not a negative membership proof. Avoid direct privileged backend lookup interfaces that can reconcile/mutate state; use explicitly read-only routes or consistent read-only DB projections. Never include a credential in a public transcript.

## Normal D1 lifecycle

The existing managed server holds canonical SH for its lifetime. To permit EX work, the coordinator quiesces the server without bypassing that lease. The [D1 design history](../issue-108/d1/D1_ARCHITECTURE_AND_DEPLOYMENT.md) details source corrections.

1. With authenticated current pins and ordinary actionable work, publish durable `preparing`; ingress stops admitting new work and returns 503.
2. Wait for admitted foreground responses, native active sessions, background jobs and scheduler quiet grace. The installed API shapes were `GET /api/session/active` with authenticated JSON data and `GET /api/experimental/job?status=running` with authenticated empty array when settled. Unsupported/malformed status blocks stop; re-check installed compatibility on upgrade. Long-lived SSE/WebSocket clients may defer maintenance. Never force disconnect merely to make a test pass.
3. Persist `stopping`, stop the managed backend normally, positively verify absence of process/listener, release SH through normal process exit. Persist `stopped`. Run only the canonical admitted post-exit drain, which obtains EX and holds through remote terminal reconciliation; gate and curator serialize on that lease.
4. After terminal-safe drain 0 or 4, verified fresh gate readiness and canonical return semantics, persist `starting`, start the managed backend once and await positive listener/process readiness with ingress still blocked; reopen `idle` only after readiness and fence check. Exit 4 is a safe local-retry outcome only with actual canonical terminal/no-unknown proof; it is not arbitrary command success. The merged controller handles classified scheduler contention before EX or after a terminal-safe result, not unclassified errors. Do not manually run a second drain.
5. Pre-stop quiet deferrals and safe scheduler deferrals are expected. Missing, malformed, unsafe or unclassifiable journal/remote state is fail-closed. An idle snapshot alone is not retrospective safety proof.

The `Wants`/ordering + actual `check-start` fence verification intentionally avoids coupling healthy backend lifetime to a transient proxy crash. Do not replace it with `Requires`/`BindsTo` as a troubleshooting shortcut. Explicit rollback stops backend before fence only under the authorized safe boundary.

## Recovery and upgrade boundary

| Observation | Safe response |
| --- | --- |
| Missing/corrupt state or journal, unknown attempt, failed readiness | Preserve journal, locks, source and receipts; identify affected managed unit, actual attempt, remote terminal status and admission; stop new curator triggers only if necessary and safe, never interrupt admitted work. Obtain bounded operator/Central recovery decision. No direct journal edit, re-bootstrap, blind start/replay, or restore. |
| OV gate held | Inspect actual canonical hold owner/revision/audit and present unsettled operations. Only the authenticated native owner/revisioned API under its publication fence may change a hold after a separately authorized current-state admission. The historical owner claim/release is not a reusable authorization. No direct SQL, arbitrary ownership seizure, trigger bypass or expiry. |
| OV backend package/receipt mismatch | Authenticate actual backend interpreter (historically UV-tool venv; gate service uses a separate system Python), package extras, actual launcher and `verify_activation(require_receipts=True)` contract. Receipt overlay/source compatibility is separate from import/version or MCP initialize success. Preserve source and DB; qualify candidate with existing tests/isolated fixtures before a reviewed upgrade. Never casually reinstall/downgrade, drop receipts, or print environment values. |
| Graphiti missing/ambiguous remote membership | Read actual MCP group, namespace, terminal identity, persisted ReviewStore record and index. Existing nonfull 1000-result group-list authority remains; at full bound or malformed response fail closed. A targeted read-only equivalent would require separate source/host qualification. No replay, physical delete or cached membership shortcut. |
| Runtime check fails | Record actual pin, inventory/hash/mode/sidecar drift and timer behavior. Check-only is nonmutating. Do not reactivate old destructive auto-restart script or use staged offline activation flags. A real corrective installation needs a separately reviewed quiescence/recovery plan. |
| Ordinary source/config upgrade | Fresh exact Git source/tree/CI and installed identity; preserve owner-only rollback and durable source/ledger state. Verify candidate in isolated scratch; inspect actual effective V2 guard/permissions and loaded source/route after a quiescent reversible promotion. No broad generator invocation or root V9 substitution. |

The historical one-time controller bootstrap is **initial installation only**, not an instruction to recover a subsequently missing journal. The 2026-11-30/12-01 recovery's historical gap was accepted for operational closure, not retrospectively authorized as a repeatable recovery method.

## Installed source, configuration and state inventory

Use the [immutable D1 files](https://github.com/fvanevski/opencode-operational-schema-guard/tree/4f8ea3da31bd796ec042ee3119fa58ab9603321f/docs/issue-108/d1) and authenticated installed targets. At qualification the controller/fence lived under `~/.local/share/ghdev-108/`, with owner-only `~/.config/ghdev-108/window.json`; unit/drop-in targets are in the design history. Current effective pins, not the example file, govern actual installed source. Keep D1 controller source hash separately even if it is not a config pin.

- V10 patch and test under `docs/issue-108/v10-guard/` are host-base-specific. Accepted deployed SHA-256 `a18edc96f7c5d1d32493d47d4e387a46a3e7aca20727c4f5b9b3130291fd764d`; controller Git blob `a63217c64e9a08657e1a7b2ad61ecb8fdfb20646`, SHA-256 `8ffe0e2c30cb363b6487363b16beffde2cfc1bc63a862ac57f4ced91fbfaea8c`. Source-only promotion is not a blanket configuration migration.
- Current check-only monitor source is retained on [immutable staging commit 8e97f91](https://github.com/fvanevski/opencode-operational-schema-guard/blob/8e97f91f81cff84b50c67b16974e0ef6b82a7734/docs/issue-108/d1/host-reconciler/reconcile_graphiti_runtime.py), blob `ff03eff1c762f5b106cf514bd70a15a4a91d2951`, SHA-256 `8b6bfe7043e70e12653181abd1ec6ab8c8253a686c96464b4e2ace80afc6c182`, installed under the gate data root as `reconcile_graphiti_runtime.py`. The associated isolated test source is in the same commit. Keep `docs/108-d1-host-admission` reachable; it is not application deployment authority. The accepted effective oneshot invokes `check --base <authenticated gate data root>` only. No unattended self-repair authorization.
- Graphiti runtime tree and pins, gate source and configuration, receipt integration, curator env, effective native plugin registrations, shared service-password environment and generated/base config need protected inventory. Generated OpenCode config at final observation had SHA-256 `b2113146ebd6606e287ce2516a757ebbc2029c1f1683eb815936f11e2a008ed0`. Existing generated-only policy/base drift is a future maintenance hazard: authenticate guard and effective model rules before any regeneration, not a new closeout migration. Do not change pins to bless drift.
- Gate queue normally under `~/.local/state/openviking-commit-gate/`; journal and `curator.env` under `~/.local/state/ghdev-graphiti/`. Verify actual effective XDG paths and permissions, not just this historical layout. The OV backend receipt database is under the actual configured data root (historically `/opt/openviking/data/_system/commit_receipts/commit_receipts.sqlite3`). ReviewStore/source archive/episode index, Graphiti backing datastore, populated native SQLite/applied-turn ledger and OV durable data are distinct authorities, not interchangeable backups.

## Backup readiness and evidence retention

Store final sanitized acceptance archives and exact source/rollback identity receipts outside scratch/cache cleanup, in a private persistent owner-controlled directory. Retain verified source/config/unit rollback bytes needed for recovery and keep old unsafe scripts explicitly historical/non-executable. Do not store raw provider bodies, secrets or raw DB preimages in repository evidence; private backups follow the existing secure backup policy, not a new ad hoc archive of credentials.

Audit actual backup system coverage, successful timestamps and restore compatibility for each authority above, including the curated source/archive/index and backing graph, native source/ledger, OV backend/receipts/gate state, journal, curator env, service/config and pins. Use actual native SQLite online backup or supported consistent store snapshot where existing authorized backup procedure calls for it; never copy only the DB file while WAL is active. Confirm cross-store consistency boundaries and distinguish source-only rollback from data rollback. Check existing cleanup/retention exclusions, mount/symlink/XDG ownership and permissions. A backup is not permission to replace a live store or resurrect old queued items. Missing history is not a new repair target. Do not claim backup or restore qualification from file presence or a copied live DB. A disposable readback/restore inspection may qualify a known backup, never run production restore as housekeeping. Do not assume snapshots cover separate mounts.

Actual backup coverage, retention location and cleanup policy require host confirmation. The [bounded housekeeping contract](LOCAL_AGENT_CONTRACT_CLOSEOUT.md) supplies that readback without repeating acceptance or restarting services.

## Capacity and limitations

Current source/index scan bound 4096 and group enumeration bound 1000 are availability constraints; a full result is not authorization. Default final selection at most five facts/1400 characters and observed hook p95 threshold 300 ms; V10 per-workspace applied-turn capacity 4096, no ledger pruning/reset. These are distinct limits, not a single global cap. The accepted 10-observation p95 was 189.260 ms, not a universal latency guarantee. See [acceptance](ACCEPTANCE.md) for historical metrics, unverified comparative outcomes, and exact scope. Future changes respond to demonstrated regression or separately scoped opportunity, not reconstruction of accepted missing historical records.
