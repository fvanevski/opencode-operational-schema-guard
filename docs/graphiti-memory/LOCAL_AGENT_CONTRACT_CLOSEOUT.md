<<< LOCAL_AGENT_CONTRACT_BEGIN >>>
# Graphiti integration — bounded operational closeout and backup-readiness audit

**COMPLETED historical contract; do not rerun.** Executed against `74040de19287a508ea1ae8e19e53cde9a04690db`. See [operator runbook](OPERATIONS.md) and [acceptance record](ACCEPTANCE.md) for the resulting scoped findings and separate backup-readiness limitations. Original instructions retained for provenance only; no standing host mutation authority.

LOCAL_AGENT_HARNESS=hermes
EXECUTION_MODE=HOST_SUPERVISOR
REPO_ID=fvanevski/opencode-operational-schema-guard
TRACKERS=105/106/107/108 closed; no reopening
APPLICATION_MAIN_SHA=4f8ea3da31bd796ec042ee3119fa58ab9603321f
APPLICATION_TREE=be6094c03bdd12c1402173ea0310cd8d67a3da46
DOC_BRANCH=docs/graphiti-operational-closeout
DOC_SHA=authenticate exact kickoff SHA
ACCEPTED_HOST_STAGING=29012dd5f67a5f16fb3b671928632f6fa2fc9fff
GITHUB_WRITES=forbidden
LIVE_SOURCE_CONFIG_UNITS_DATABASE_JOURNAL_POLICY_MUTATION=forbidden
NO_RESTART_OR_FORCED_DRAIN_OR_MODEL_COHORT=required
HOST_WRITES=private evidence inventory and authorized verified retention copies; reversible quarantine of verified disposable campaign residue only
RESULT_AUTHORITY=Central final documentation review; not a new acceptance gate

## Objective and safe scope

Make the already accepted operational deployment maintainable and recoverable. Read OPERATIONS.md and ACCEPTANCE.md in the exact docs branch kickoff commit, authenticate application main and the closed tracker statuses, and compare current actual host configuration against the documented accepted snapshot. Do not rerun previous tests, recover historical queued work, change a hold, bootstrap/reset a journal, force a maintenance window, modify source/config/service policy, regenerate OpenCode configuration, restart healthy services, or deploy from this docs branch. A detected substantive defect is evidence for Central, not an implicit new repair campaign. Normal autonomous work may continue throughout. Do not run new model work to verify a known accepted capability.

## 1. Fresh inventory and runbook corrections

Use a new collision-safe private scratch worktree at exact kickoff SHA (fetch current remote branch, verify full SHA, detach); no reset/clean of occupied checkout. Use actual native git/gh/systemd/DB/process readback. Reuse existing accepted evidence and the read-only commands in OPERATIONS.md. Record actual effective user/system unit names, fragment/drop-in paths, loaded source hashes, plugin/config source identities (including generated/base relationship), correct provider/Graphiti group/OV routes and actual interpreters; distinguish service lifecycle from idle oneshot, transient fence states and expected 503. Check current source pins and the actual check-only monitor invocation. Authenticate active native XDG SQLite from process fds, applied-turn ledger, gate queue/receipt authority, Graphiti backing datastore and ReviewStore/archive/index, journal and env locations, canonical lock ownership and observed health. Read nonsecret bounded projections only; never print env values or raw credentials. Record current binding vs documented snapshot and any needed exact runbook corrections. No new full qualification or provider captures. For a transitional state, take a bounded repeat snapshot; do not force restart, drain, or hold clearance.

## 2. Durable retention, not indiscriminate backup duplication

Identify an existing persistent owner-only evidence/rollback location outside any Hermes scratch/cache cleanup and verify effective mount, path, mode, retention policy, available space and no unexpected symlink. If none exists, create a new owner-only directory under the actual durable user data/state root (choose and record an explicit path, not another cache). Retain one verified copy of the accepted sanitized final archive (11091 B SHA-256 98250579688b942b8c330485928a43dcc907b393e7182f9d05dea8e5e6fdaec4), forward archive (16387 B SHA-256 3ee4aa74d85705b2dfa5664fd6e754d4ea709c5906e4d8f23a8faa41b6a0dbda), predeployment archive (8090 B SHA-256 50ccbb1bb5c45e225bca22796f50e2850959acd9221da5ad907bfd9f1d5f2136), and available earlier relevant accepted sanitized receipts, only after safe tar/manifest/digest/privacy checks. Known initial archive locations are in the prior private handbacks, including Hermes scratch. Locate only bounded known campaign paths, not broad home search. If missing, report MISSING and do not reconstruct; Central may supply the already attached archive if needed. Use collision-safe copies, restrictive modes, compare exact bytes/hashes after write; do not overwrite a different file or move/delete original rollback. Add a private local inventory of immutable Git source/acceptance links and actual retained rollback paths/digests, not copies of private credentials in shareable evidence. Preserve exact controller rollback (reported SHA-256 e7d327955f94a71a704baebbb32b946c233dab29016891f2ed332b990e874b4d) and known check-only reconciler rollback under gate private root if not already durably retained. Keep old unsafe script/unit as non-authoritative historical rollback, never reactivate. Prior private queue preimage is NOT a required restore candidate; if retained under established secure policy, inventory privately, do not duplicate/export it or infer permission to restore. Do not expand private source/provider capture retention. Do not delete known backups or source/evidence refs. Retain original staging branch/source identities.

## 3. Backup readiness and cleanup exposure

Read actual existing backup service/config/schedule/catalog and successful recent receipts, mount/subvolume boundaries and retention rules. Audit per authority: native OpenCode SQLite + applied-turn ledger; Graphiti source archive/ReviewStore/index + backing graph; OV data + receipt DB + gate queue/hold state; D1 journal; curator and service-password environments; generated/base config, units, runtime sources/pins and receipt integration. Distinguish secure credential/config coverage, source reproducibility, consistent SQLite/WAL/store backup, cross-store epoch consistency, last known successful backup and disposable restore proof. Do not assume a snapshot of /home covers /opt or any separate mount; inspect actual mapping. Do not create new backup policy/timer, install backup software, change permissions on live stores, snapshot indiscriminately, run destructive maintenance, or restore live data. If an existing approved native backup/verification route can be read-only inspected, record result. A bounded disposable readback of a known safe backup may be performed if supported and isolated, with no production restore, no sharing private backup bytes, no costly full backup campaign. Otherwise mark restore qualification not tested. No historical reconstruction. Identify concrete coverage gaps and recommended narrow remediation, not automatic speculative config changes.

Inspect only relevant configured cleanup mechanisms (e.g. existing tmpfiles, scratch retention, backup pruning, user/system maintenance units/scripts) and durable paths with realpath/mount checks. Report actual inclusion/exclusion and owner/mode, last known cleanup evidence if directly available. Do not claim root cause of Nov30 loss without positive evidence. No new broad forensic scan.

## 4. Bounded temporary residue inventory and housekeeping

Inspect known campaign-created worktrees, scratch directories and temporary relay/wrapper/config/test files. Reconfirm :18002 free, no residual timed wrapper/duplicate plugin or unmanaged server; if already clean, NOOP. Do not kill live/unknown processes. Authenticate Git worktree ownership/status and actual references (open fds, units/launchers/config, active process/workdirs, rollback/evidence dependency); never delete a Git ref/branch, normal checkout, owner content, unknown path, backup, private DB, ledger or durable state. Preserve exact accepted evidence/source rollback first. Only if positively verified disposable, unreferenced, user-owned and no uncommitted work, permit reversible move to private quarantine on same filesystem, or ordinary nonforced Git worktree removal for a campaign-created clean detached worktree whose exact commit remains reachable (record exact path/ref/status and safe recovery instructions). Do not use broad rm -rf, git clean/reset, force worktree removal, pkill -f, blanket cache purge, or delete active/unknown fixture. If uncertainty, retain and report. Do not run general disk cleanup. If unexpectedly active temporary observer or unsafe unit is discovered, return precise current blocker; no unapproved process/config repair.

## 5. Evidence and stop

One private sanitized archive, no raw backups, DBs, secrets, raw provider/source/command output or private configuration. Include:
- host-inventory.json: actual authoritative path/owner/mode/source hashes and service/route/lock health, docs comparison, observation UTC and command exits.
- retained-evidence.json: exact archived names, source/destination identity (redact private paths if sensitive), SHA-256/bytes, mode, retained/NOOP/MISSING and private rollback inventory receipt.
- backup-coverage.json: per-authority path class, actual backup scope/method/last success/consistency/restore qualification/retention/exclusions, unknowns and action recommendations. Distinguish verification from assumptions.
- cleanup-exposure.json: bounded configured maintenance mechanism findings and verified residue dispositions, exact changes and rollback/retained paths; no inferred historical cause.
- documentation-corrections.md: exact file/heading/current observation and proposed narrow factual correction; no GitHub writes.
- friction.txt: complete canonical schema below.
- manifest.json: per-payload exact SHA-256 and bytes, missing/omitted and privacy scope. Reopen allowlisted archive and independently recompute inventory and all payload hashes/sizes, safe regular files only; no duplicate/traversal/special paths. Record external digest/bytes. No claim of fresh host evidence if missing.

HANDOFF_RESULT=PASS|PARTIAL|BLOCKED (housekeeping scope only)
DOC_SHA=<40hex>
APPLICATION_MAIN_SHA=<40hex>
CURRENT_HEALTH=<observed scoped state>
INVENTORY=<PASS|PARTIAL>
EVIDENCE_AND_ROLLBACK_RETENTION=<PASS|PARTIAL|NOOP>
BACKUP_COVERAGE=<verified coverage/gaps; no live restore>
CLEANUP_EXPOSURE=<actual findings or unknown>
TEMPORARY_RESIDUE=<NOOP|quarantined|clean detached worktree removed|retained with reasons>
HOST_MUTATIONS=<exact authorized paths/actions; no live service/data changes>
DOC_CORRECTIONS=<bounded or none>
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
      correction_or_annotation=<bounded decisive fact>
      replacement_shape=<actual corrected shape or none>
      recipe_reference=<GHDEV-10 key|none>
      resource_reference=<resource or none>
      contract_conflict=<yes|no|uncertain>
      durable_gap_candidate=<yes|no|uncertain>
  omitted_sensitive_values=<yes|no>
If none: encountered=no, events=[], omitted_sensitive_values=no.

Use native tools for exact state, RTK only if evidence preserved, no separate model/Graphiti session. Short/batched probes avoid Hermes foreground timeout; use actual supported background task interface only if needed for bounded owner-local work. Stop after one campaign, return structured handback and attach archive to Central. Do not turn findings into another implementation campaign. Central owns factual documentation corrections and PR review/merge; no issue reopen or GitHub writes by Hermes.
<<< LOCAL_AGENT_CONTRACT_END >>>
