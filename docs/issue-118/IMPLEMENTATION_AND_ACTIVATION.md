# GHDEV #118 — coordinated maintenance implementation and activation

Status: deployed and accepted within owner-approved operational scope. The original design and pre-activation test/source records below are preserved as provenance. See [final acceptance](../graphiti-memory/ACCEPTANCE.md#118-coordinated-maintenance--owner-approved-scoped-acceptance-2026-12-01-utc) and [current operations](../graphiti-memory/OPERATIONS.md) for actual activation, observed mixed-work qualification and explicit empirical residuals. The integration contract is completed, not standing deployment authority.
The source-admission handback archive SHA-256 is 829771d04ecc25dbb8831b2880329922e8ab1c3d4be7eaca9730a4f86fc3a0d0 (72029 bytes, 29 manifest payloads independently verified).

## Corrected invariant

With eligible native OV work and no Graphiti work, D1 must be able to yield the managed persistent OpenCode SH to the existing native gate. It must return only after native safe release and independent managed service SH acquisition. The OV gate is the only OV claim/receipt processor; the coordinator never claims a queue row or substitutes its own receipt semantics.

The new opt-in coordinator observes native gate state over a loopback endpoint authenticated against the managed listener, process identity, loaded source/config and canonical lease/database identities. The projection uses the gate's own connection and next-ready selection. It does not replace authoritative native tenant binding or startup admission. The due-head digest is an opaque queue identity only. The controller now uses the native terminal-generation sum as a bounded scheduling watermark, not a receipt or safe-release proof. Enqueue/coalescing, safe pre-submission deferral and Graphiti completion cannot count as OV progress. A regressed watermark fails closed.

The gate checks the coordinator reservation while holding EX. Graphiti windows reserve the existing Graphiti wrapper; OV windows allow native gate processing; return fences new claims while allowing reconciliation. D1 takes a temporary SH only for safe handback, rechecks native release after acquisition, then starts the service and proves its separate SH. Unsafe outcomes remain fenced. Mixed coordinator opportunities alternate through journal metadata. The native gate's pre-existing legacy shared-work arbitration remains intact within an OV opportunity; a native Graphiti completion alone neither ends the OV opportunity nor avoids cooldown. A real OV-only host proof must establish both curator and native shared Graphiti work are non-actionable. A no-progress OV window records cooldown without suppressing Graphiti work. Legacy mode is retained until explicit activation.

Bounds use configured native gate grace, request/task timeouts and retry settings; actual host values observed in the source packet are 30s quiet grace, 2s poll, 5s inter-entry, 180s request timeout, 3600s task timeout, 900s retry maximum. This yields nominal 221s opportunity and 4211s handback bounds, plus individual bounded observations/startup overhead. These are not availability SLAs. Unknown receipt or unavailable proof is never converted into success by timeout.

## Source identities

| File | SHA-256 |
|---|---|
| Authenticated installed gate base | c5d7f3f38a75c2dfb9a8e4366ae27b89015f4016d4cc8bbcaaca85401031d928 |
| Deterministically generated gate candidate | 6eaade063c44d0c04008f670b462e7f73aae29207b5d7fc343f92a6bebf26e4d |
| ov_maintenance.py | 468fa1aeb1806942834e4b8d0ca9758e5b77e8b87bff240af5473b2d46fe3e89 |
| D1 idle_window.py | e49f7f6f1086421c050c17f12db506b01962d9ae3387de05d29c43f0426d8e3c |
| build_gate_candidate.py | 863f434617c81feb9efe16e9e322cb02dfb6442b47cf48bba66c214b93b1230e |

Unchanged authenticated gate siblings: admission_exec.py 08fc29d1c89d14595826eb2601e832a9ff3f3566015162ea1a74625065c4af7f; admission_hold.py 97cc0003bb39e9a770cf66d09e2b86fac1101e00915b900cdf55756257c43c1d; shared_work.py 83147273abe8c9fb627fc36fc21d7ae892efdd9b9f382a17a1cd68bb609f07a6; receipt_protocol.py da95cd9cfe32c44f59ed4b4100b910b44ed4451336e636dcc2d316ba7ade33e1; memory-candidate-v1.schema.json b30bbe291ac02c477dc7f6febf40b943f8166a086169aa37c316611293fc9d7e.

Central executed 31 preexisting D1 regressions, 22 new projection/kernel-lock and coordinator regressions, 5 native gate tests against exact generated private-source candidate, and 7 existing diagnostic regressions, all passing. Native gate tests use disposable DBs, synthetic authenticated receipt transport and real local locks/listener, not production requests. GitHub CI adds public fixture tests; the private gate base is not published. Native integration is rerun during host activation from the authenticated base. No claim of live starvation or live corrected behavior before host qualification. Independent review remediated premature handback and omitted cooldown on due-head churn; tested regressions cover same-head terminal advance, no-progress churn, safe not-due deferral, regressed watermark and native mixed arbitration. Total focused tests: 65/65.

See LOCAL_AGENT_CONTRACT_INTEGRATION.md. The original source-admission contract is completed and must not be rerun. No backup, queue-history, model, runtime upgrade or other issue work is included.
