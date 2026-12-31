# Multi-agent renewal service: checkpoints persist conversations—who rejects stale approvals and duplicate commands?

[中文](saas-renewal-multi-agent-case-ledger-outbox-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Local reference experiment, 2027-01-01 BJT/2026-12-31 shift. Synthetic support/retention/human renewal case. Local SQL observations recorded; models, providers, workflow deployments and commercial metrics not_measured.

## 📌 Executive selection

**Separate workflow persistence, commercial command admission and provider outcomes.** Checkpoints/activities do not turn saved approval into permanent authority or commit atomically with ERP/payment.[S1][S2]

[Python+SQLite code](../reports/2026-12-31-commerce-peer/renewal-case-ledger/case_ledger.py) demonstrates scoped case/actor/operation/deadline approval, one active case mutation, transactional outbox, frozen-key recovery and dispatch revalidation.

**Observed locally: eight concurrent repair proposals, one admitted, seven STALE_CASE, one outbox row—not eight models or one real effect.** Seventeen checks and [sealed proof](../reports/2026-12-31-commerce-peer/renewal-case-ledger/functional-proof.json) rerun offline. Runtime databases remain in owned temporary directories.

## 🎯 Q&A: concurrent workflows and human takeover

### Q1: Are a checkpointer or activity wrapper enough for exactly-once?

No. LangGraph restores completed tasks but unfinished tasks can rerun. Temporal can retry an activity whose external effect completed before completion was reported. Actual callees/business keys enforce external idempotency.[S1][S2]

Bind thread, case, approval, command and provider resource separately. Models propose; authoritative adapters re-read. Do not replay a cached allow boolean or workflow timestamp as current commercial authority.

### Q2: What does the local code guarantee?

Within one writer transaction, read current case/approval and fresh clock, validate scope/version/policy, consume approval, reserve case and insert outbox. Admission advances N→N+1 and records that accepted revision; competing old-N proposals reject.

Dispatch rechecks current revision/owner/deadline/frozen payload. Unsent stale work is superseded; already-dispatched/unknown work is never fictionally cancelled by a case update.

Evidence defaults unknown, not granted. Paid renewals reject recharge; missing/denied marketing permission is not overridden by a support case. Fault injection checks rollback for both failed outbox insertion and failed case reservation.

### Q3: Can restart, expiry or human takeover justify a new key?

No. Claimed work is not automatically dispatched again, even if a process died before marking UNKNOWN. Same key/frozen request returns the original record; changed request rejects.

Observed UNKNOWN/reservation persists after handoff/reopen, and a fresh key rejects UNRESOLVED_COMMAND. Late preverified **fixture** readback records the original target without overwriting current human ownership, not new authority or real provider verification.

**Limits:** single-tenant, one renewal-incident/case control. Actors are labels; receipts are trusted synthetic inputs. No authentication, multi-tenant isolation, real provider readback, worker fencing or distributed transaction/exactly-once. Target deduplication is case-scoped; production financial intents require canonical provider/account/invoice coordination across cases and systems.

## 🧭 Workflow, case admission and provider ledgers

[Interactive sealed traces](../reports/2026-12-31-commerce-peer/study.html#renewal-case-ledger) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/renewal-case-ledger/architecture.svg)

```mermaid
flowchart TD
    A["Support/retention/human proposals"] --> B["Verified identity/native facts/current case"]
    B --> C{"Exact approval and policy?"}
    C -->|No/unknown/stale| H["Explicit rejection/evidence review"]
    C -->|Yes| T["Local transaction: approval + reservation + outbox"]
    T --> D{"Still valid at dispatch?"}
    D -->|Changed and unsent| S["Supersede, not an external rollback"]
    D -->|Valid| P["Native service with original semantic intent"]
    P -->|Unknown| U["Retain original intent/reservation and reconcile"]
    P -->|Verified original fact| R["Bind original receipt; business outcome separately"]
```

```mermaid
flowchart LR
    W["LangGraph / Temporal / flow<br>Persistence and retries"] --> C["Case-authority adapter"]
    C --> A["Controlled approvals/evidence projection"]
    C --> O["Transactional command/outbox"]
    O --> P["Provider / ERP / billing"]
    P --> R["Native readback/verification/idempotency"]
    R --> O
    H["Human changes case owner/version"] --> C
    O --> V["Truthful customer status"]
```

```mermaid
sequenceDiagram
    participant A as Automated proposal
    participant L as Case/command ledger
    participant H as Human owner
    participant P as Provider adapter
    A->>L: Approved command at current revision
    L-->>A: Original command ID, queued not effected
    L->>L: Revalidate at dispatch
    L-->>P: Local claim, native checks still required
    P--xL: Lost/unknown result
    H->>L: Take case ownership, retain active intent
    A->>L: Fresh-key retry
    L-->>A: UNRESOLVED_COMMAND
    P->>L: Verified original readback, fixture in this lab
    L->>L: Record original fact, preserve current human owner
```

Local locking cannot freeze downstream contracts; production requires native conditional checks, idempotency and recovery.

## 📊 Mechanism selection matrix

| Mechanism | Responsibility | Not automatic | Architecture/TCO |
|---|---|---|---|
| LangGraph tasks/checkpoints | Task results, threads and HITL | Unfinished work can rerun; no external atomic commit | Compose with authoritative backend [S1] |
| Temporal workflows/activities | Durable orchestration/retries/history | Observed completion differs from repeated execution; callee idempotency | Workers/service/operation, not retry-disable guarantees [S2] |
| Local SQLite reference | Case versions, approval/outbox atomicity and uncertainty | No real auth/multi-machine financial transaction/provider adapter | Offline standard-library teaching boundary |
| Existing ERP/CRM/control service | Production case/approval/semantic intent | LLM summaries or UI owner fields are not authority | Reuse real systems with tenant/time/version responsibility |
| Provider order/payment ledger | Real effects, financial state/idempotency | Cannot infer every application's approval policy | Access/integration/reconciliation outside local SQL |

Composable layers, not SQLite replacing an orchestrator or a workflow engine eliminating duplicate charges.

## 🧪 Reproducible local experiment and cost

Run from the repository or offline materialized tree, Python3.12 standard library only:

```powershell
python -B -m unittest discover -s reports\2026-12-31-commerce-peer\renewal-case-ledger -p test_case_ledger.py -q
python -B reports\2026-12-31-commerce-peer\renewal-case-ledger\case_ledger_demo.py --verify reports\2026-12-31-commerce-peer\renewal-case-ledger\functional-proof.json
```

Verification creates new owned temp databases, reruns checks and compares three source hashes and deterministic observations without changing historical proof. Fingerprints are integrity checks, not production signatures. New output requires a new path; overwrite is refused.

| Synthetic case | Observed local result |
|---|---|
| Eight parallel same-revision repair proposals | One admitted, seven stale, one outbox |
| Frozen same-key replay | Same command, one row |
| Handoff before dispatch | No dispatch, superseded, unsent reservation released |
| Unknown after dispatch/handoff/reopen | Original UNKNOWN/reservation retained, new key rejected |
| Late fixture receipt | Original target/current human owner preserved |
| Recharge a paid renewal | ALREADY_PAID, zero case outbox |

These are synthetic inputs with observed local functional results, not LLM accuracy/provider throughput. Checks cover expiry, wrong scope/receipts, unknown evidence, confirmed-target rekeys, post-claim process loss and transaction rollback.

Actual conversion/access/charges, P95, native effects and TCO remain not_measured/null; no numeric official_list_price. Include orchestrator, authority reads/locking, outbox/workers, native APIs/reconciliation and human recovery. One row does not establish zero orphan charges.

[Seven cards](../reports/2026-12-31-commerce-peer/renewal-case-ledger/index.en.html) use sealed counts; [H5](../reports/2026-12-31-commerce-peer/study.html#renewal-case-ledger) displays them without Python/SQL execution.

**Capability watch**: current replay/activity contracts. New delivery is a runnable experiment, not a claim of same-day framework release or real platform benchmark.

## 🛠️ Production checklist

- [ ] Bind workflow, case, approval, command and provider identities separately.
- [ ] Models propose; controlled identities/tenants/approvals/native facts authorize.
- [ ] Atomically consume approval, reserve case and insert outbox.
- [ ] Read fresh authority time after writer admission, not checkpoint time.
- [ ] Revalidate at dispatch, never a cached allow result.
- [ ] Supersede unsent work only; handoff does not cancel unknown effects.
- [ ] Same key/different request rejects; fresh keys cannot evade uncertainty.
- [ ] Coordinate canonical financial targets across cases/systems/provider accounts.
- [ ] Design provider idempotency/readback/verification and worker fencing.
- [ ] Fixture actors/receipts/local confirmation are not production proof.
- [ ] Local projections cannot atomically freeze downstream facts.
- [ ] Archive no runtime databases; measure commercial/performance results separately.

### Official sources

- [S1 · LangGraph task replay/idempotency](https://docs.langchain.com/oss/python/langgraph/functional-api)
- [S2 · Temporal activity retries/callee idempotency](https://docs.temporal.io/activity-definition)
- [S3 · Python sqlite3 transactions/context manager](https://docs.python.org/3/library/sqlite3.html)

Original AI-assisted offline reference, not a production authority/financial system, legal guarantee or payment.
