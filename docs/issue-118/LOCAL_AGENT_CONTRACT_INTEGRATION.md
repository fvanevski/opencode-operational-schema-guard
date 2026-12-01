# Local-agent contract — #118 cohesive activation and qualification

**COMPLETED historical contract — do not rerun.** The owner accepted the scoped deployment and empirical residuals; see [acceptance record](../graphiti-memory/ACCEPTANCE.md) and [current runbook](../graphiti-memory/OPERATIONS.md). Original instructions are preserved solely for provenance and provide no current mutation or activation authorization.


## Entry authorization

DO NOT EXECUTE until Central supplies the reviewed exact merged-main SHA, successful exact-main CI run and explicit activation authorization. Do not deploy a PR branch, an approximate base, or a mutable main ref. If the supplied SHA or source identities differ, stop and return the mismatch. Use the implementation document in that exact commit as authority. Issue #118 remains open until Central reviews this handback. No new PR or direct GitHub mutation by the local agent.

## Tasks

1. Authenticate clean detached worktree at supplied merged SHA; verify base gate source and unchanged siblings against IMPLEMENTATION_AND_ACTIVATION.md. Verify current installed D1 base, actual config, runtime pins, gate PID/listener, managed OpenCode MainPID and independent SH, lease inode, journal, timers/path and effective units. The last packet is a baseline, not current state. Preserve credentials. Do not create/open replacement lock files. A different executable/source contract or unresolved state is a stop condition, not permission to adapt production logic.
2. In private scratch, materialize the exact generated gate candidate using the committed build_gate_candidate.py (see --help for arguments). Copy only authenticated unchanged native siblings required by the fixture into the scratch candidate directory. Verify the generated SHA-256 and all candidate hashes. Run py_compile, repository CI-equivalent focused Python tests, including preexisting D1 tests, diagnostic, ov_maintenance and coordinated_cycle. Run test_native_gate_candidate.py with GH118_GATE_CANDIDATE set to that scratch candidate directory. Verify all 65 tests and raw failure output if any. No live DB in tests. No dependency changes or weakened tests.
3. Prepare exact reversible source/config copies with original hashes and permissions. Stage only generated openviking_commit_gate.py, ov_maintenance.py beside it, new D1 idle_window.py and the two configuration updates: worker.maintenance_journal in the real gate TOML points to the actual existing D1 journal; ov_coordination=true in the real D1 window JSON. Update D1 pinned_files for generated gate, helper, updated TOML, admission_exec, admission_hold, shared_work, receipt_protocol, schema, and existing D1 pin if present. Preserve all unrelated keys and pins. Validate syntax and intended semantic delta in scratch. Paths derive from authenticated live units/config, not guessed. Do not publish unredacted config or install a new worker/unit/scheduler.
4. Pause only existing curator timer/path at a safe quiescent boundary; allow any active window to finish, never terminate it. Confirm idle journal, managed SH still present, no unresolved/inflight attempts or active shared memory work, no active EX and native gate safe. With existing service SH maintained, atomically promote prepared files/config preserving ownership/modes. Restart only the gate once to load candidate (unless a safe rollback requires the original restart); keep OpenCode backend, front, OV backend, model/runtime and database unchanged. Verify managed gate healthy, native maintenance projection, loaded source/config, existing SH, controller startup checks and preserved native hold/receipt admission. Restore preexisting timer/path activity once validated. Do not manually force a production window or restart OpenCode merely to deploy.
5. Qualify through normal autonomous scheduler behavior. Observe legitimate OV due work and actual selected work class, native EX, claim/generation/terminal receipt identity (redacted), safe release, return reservation, coordinator bridge and separate restored managed SH, healthy backend/front, final idle journal and active scheduling. Establish a naturally occurring OV-only opportunity with both curator and native shared Graphiti work not actionable and native terminal progress; do not infer receipt from a changed due-head digest, terminal-generation watermark, count change or safe deferred outcome. A native Graphiti completion alone is not OV progress. If both classes actionable, capture mixed fairness and actual OV receipt separately; also preserve ordinary Graphiti behavior when naturally observable. Normal authenticated work is allowed if useful, but no synthetic production receipts, backlog manipulation, forced empty Graphiti queue, replay, hold release, model benchmark or artificial starvation. The agent itself may hold admission; let ordinary harness exit when needed and use a bounded read-only observation mechanism, not a new persistent scheduler. Stop observation once adequate evidence is obtained or after a bounded ordinary observation period appropriate to configured windows. If no pure OV interval occurs, report PARTIAL rather than inventing proof or looping indefinitely.
6. Return one manifest-verified private archive, full SHAs/hashes, commands/results, source/config semantic diff (redacted), rollback locations and validation, before/after unit/lock/journal/hold/receipt state, natural lifecycle observations, terminal classification, and remaining limits. Include exact candidate materialization and test outputs. Report both safety and liveness separately. No raw DB, credential, env or private payload export.

## Guardrails and escalation

Local authority covers scratch paths, fixture execution, reversible mechanical source/config integration explicitly above, the safe gate restart, restoration of original timer/path settings and read-only evidence. Resolve ordinary path/permission/config formatting issues within the stated invariant; no substantive code, architecture, schema, policy or admission edits. Stop on source drift, missing required contract, unknown outcome, unsafe journal, lost SH, failed native release, unexpected startup behavior, or failed tests. Preserve evidence and fence. Revert prepared or promoted source/config only when the same quiescent preconditions are positively re-established and no new unresolved outcome exists; do not blindly roll back a live active/unsafe window. Never reset journal, delete locks, alter hold or pending rows, force restart, bypass admission, or weaken checks. Escalate substantive failures to Central. Backup readiness and historical recovery are out of scope.

## Handback fields

HANDOFF_RESULT=PASS|PARTIAL|BLOCKED
MERGED_MAIN_SHA=
MERGED_CI_RUN=
ACTUAL_SOURCE_IDENTITIES=
CANDIDATE_BUILD=
TESTS=
ACTIVATION=
ROLLBACK=
NATIVE_ADMISSION_AND_RELEASE=
LIVE_OV_ONLY_PROGRESS=PROVEN|UNVERIFIED
MIXED_AND_GRAPHITI_OBSERVATIONS=
CURRENT_HEALTH=
HOST_MUTATIONS=
LIMITATIONS=
EVIDENCE_ARCHIVE_PATH=
EVIDENCE_ARCHIVE_SHA256=
EVIDENCE_ARCHIVE_BYTES=
EVIDENCE_MANIFEST_PASS=
EVIDENCE_PRIVACY_CHECK=

COMMAND_SHAPE_FRICTION:
encountered=yes|no
events:
  - scenario=
    requested_shape=
    effective_shape=
    rewrite_provenance=
    event_kind=
    execution_effect=
    correction_or_annotation=
    replacement_shape=
    recipe_reference=
    resource_reference=
    contract_conflict=
    durable_gap_candidate=
omitted_sensitive_values=yes|no
