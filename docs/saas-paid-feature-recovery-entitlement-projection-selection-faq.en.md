# SaaS service agents: paid renewal but no premium feature? Diagnose authority before charging again

[中文](saas-paid-feature-recovery-entitlement-projection-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2027-01-01 BJT in the 2026-12-31 shift. Enterprise reporting/AI-feature recovery. `synthetic`, outcomes `not_measured`; no actual customer queries, grant/flag writes, subscriptions or charges.

## 📌 Executive selection

**Read evidence first; repair only an approved local projection when appropriate.** Finance/contract, native feature grants, application projection, tenant/user/seat rights and runtime flags differ. Paid invoices alone neither authorize every feature nor justify another charge.

Stripe-mapped subscription products can use native Entitlements as commercial feature authority, persisted/enforced by the app. LaunchDarkly supports context/segment experiences and runtime controls, not invoice verification or buyer approval.[S1]–[S4]

Use governed read tools from an existing Copilot Studio service workspace, or evaluate professional code for complex evidence/approval/projection workflows. **Models propose diagnoses, not arbitrary global grants, product edits or recharge fixes.**[S5][S6]

## 🎯 Q&A: turn payment evidence into correct recovery

### Q1: Does a missing feature in a webhook mean it was not purchased?

Not from a partial summary. Active-entitlement summaries contain at most 10 items; retrieve complete paginated active entitlements. Missing from the summary/first page is not absence.[S1][S2] Confirm the correct customer/contract/feature/environment and tenant, not email-only matching.

Native grants and invoice payments differ. Product-feature changes for existing subscriptions create active entitlements at the **next billing period**. Current inaccessibility can reflect effective-time/configuration differences, not failed payment or a cache refresh that is guaranteed to fix it.[S1]

### Q2: May an agent repair stale local access by giving permanent administrator rights?

No. Restrict recovery to the proven customer/tenant/feature projection, retaining native references, validity, approval and audit. Re-read before writing so old evidence cannot resurrect revoked access. No default administrator or all-organization premium access.

Changing contracts/plans/effective times is a separate commercial action requiring preview, authority and native financial/grant receipts. Do not edit global Product-feature mapping, create customers, resubscribe or recharge for a single support incident.

### Q3: Why can the LaunchDarkly UI show premium while the app serves basic?

SDK evaluation uses the **context supplied in that call**, not all attributes visible in the Contexts UI or synchronized from another instance. Missing plan/tenant attributes, wrong keys, initialization/evaluation errors or fallback can change experience; none proves nonpayment.[S4]

Runtime safety/rollout off does not revoke commercial ownership. Do not force flags on because a customer paid; involve service/release owners. Enforce paid API access server-side, not by hiding buttons. Validate SDK-specific cache/fallback behavior rather than universal grants during uncertainty.

## 🧭 Diagnosis, independent facts and bounded repair

[Interactive cases and scoped-repair preflight](../reports/2026-12-31-commerce-peer/study.html#paid-feature-recovery) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/paid-feature-recovery/architecture.svg)

```mermaid
flowchart TD
    A["Paid renewal, unavailable feature"] --> B["Verify actor/tenant and billing customer"]
    B --> C["Read contract/finance and full native grants"]
    C --> D{"Current target grant established?"}
    D -->|Unknown| U["Acquire evidence, no recharge/zero defaults"]
    D -->|No| P["Review mapping/effective time; commercial changes separately approved"]
    D -->|Yes| E["Read projection, seat/RBAC and runtime context"]
    E --> F{"Only projection missing, other controls allow?"}
    F -->|Yes, exact repair approved| R["Idempotent scoped repair proposal; revalidate before write"]
    F -->|No/flag intentionally off| H["Identity/runtime/service owner; no bypass"]
```

```mermaid
flowchart LR
    C["Stripe contract/invoice"] --> D["Read-only diagnosis service"]
    E["Full native feature grants"] --> D
    I["Tenant/seat/RBAC"] --> D
    F["LaunchDarkly context/flag/runtime policy"] --> D
    D --> A["Service agent: evidence and proposal"]
    A --> G["Control plane: exact scope/approval"]
    G --> P["Local projection repair"]
    P --> X["Server-side feature enforcement"]
    E --> X
    I --> X
    F --> X
```

```mermaid
sequenceDiagram
    participant U as User / service team
    participant G as Diagnosis / approval service
    participant B as Billing / Entitlements
    participant A as Application / runtime
    U->>G: Scoped tenant/feature incident
    G->>B: Read correct contract/finance and full grants
    B-->>G: Current facts and effective scope
    G->>A: Projection/user rights/flag context/errors
    A-->>G: Actual state, not UI labels
    G-->>U: Cause/gaps and minimum action
    U->>G: Authorized exact repair approval
    G->>B: Recheck current grant/contract
    G->>A: Idempotent audited local projection only
    A-->>G: Receipt and actual access verification
    Note over G,A: No global product edits, recharge or safety-flag bypass
```

## 📊 Build-path and authority matrix

| Combination | Fit | Integration/operations | Risk/cost boundary |
|---|---|---|---|
| Copilot Studio service UI + governed tools | Existing employee service/case/review workflow | Connections, customer/tenant mapping and read/repair tools | No assumed turnkey Entitlements repair connector; selection is not approval; capacity/backend terms unmeasured [S5] |
| Professional-code agent + native grants + approval/projector | Multitenant evidence graph and durable scoped recovery | Own inbox/pagination, consistency, idempotency and audit | LangGraph node resume can repeat pre-interrupt code; service verifies identities/scope [S6] |
| Custom commercial ledger + LaunchDarkly runtime | Enterprise contracts beyond native product mappings | Own effective-time/grant synchronization and trusted flag context | Targeting is not a payment ledger; synced segments depend on plan; no unproven global fallback access [S3][S4] |
| Human console + native read views | Low-volume/exceptions or no safe repair tools | Cross-check complete grants, contracts and runtime; restricted actions | Less automation still needs audit; measure resolved-case/labor cost |

Native Entitlements is not a complete SaaS role/seat/release system. These are combinations, not interchangeable agent/grant/flag products.

## 🧪 Recovery quality, retention and cost

Measure evidence-backed diagnosis, approved minimum repair, wrongful recharge/grants/revocations, recurrence and customer outcomes. **Closed tickets are not correct recovery.**

`C = service/agent platform + native reads/pagination + projection/events + flag/identity diagnosis + review/audit + exceptions/remediation`. Payer, tenant, user and evaluation context are different units.

| Item | Status/provenance |
|---|---|
| Correct recovery, retention lift, P95, cost per correct resolution | not_measured / JSON null |
| Ten-item summary, next-period changes, SDK context | Official contracts, not a customer experiment |
| Local preflight | Offline synthetic logic, not production authority |
| Numeric official_list_price | Unverified; unknown is not free |

[Seven cards](../reports/2026-12-31-commerce-peer/paid-feature-recovery/index.en.html) plan truncated summaries, effective dates, stale projections, flags, user scope and recharge overreach. No customer modification.

**Capability watch**: current Stripe/LaunchDarkly rules verified; indexed LaunchDarkly metadata December 14 does not establish first release or daily popularity. Example/document dates are not launch proof.

## 🛠️ Production checklist

- [ ] Verify actor, tenant, customer, contract and feature; start read-only.
- [ ] Complete pagination rather than granting/revoking from summary truncation.
- [ ] Check effective time; paid does not imply every current feature.
- [ ] Bound repair to proven grant/tenant/feature, revalidate and deduplicate.
- [ ] No global product edits, new customers/subscriptions or recharge fixes.
- [ ] Independently check seat/RBAC/runtime; service agents do not bypass safety flags.
- [ ] Verify trusted evaluation context, errors/fallback and cache policy.
- [ ] Authorized approval/audit and replay-safe side effects.
- [ ] Frontend learning controls are not backend authorization; no global write credentials for models.
- [ ] Distinguish diagnosis, pending approval, repaired projection and verified access.

### Official sources

- [S1 · Stripe native grants, summary limit and effective dates](https://docs.stripe.com/billing/entitlements?dashboard-or-api=api)
- [S2 · Active Entitlements pagination](https://docs.stripe.com/api/entitlements/active-entitlement/list)
- [S3 · LaunchDarkly entitlement flags and plan scope](https://launchdarkly.com/docs/guides/flags/entitlements)
- [S4 · Evaluation context, errors and fallback](https://launchdarkly.com/docs/sdk/features/evaluating)
- [S5 · Copilot Studio standard-harness orchestration](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-generative-actions)
- [S6 · LangGraph interrupts and repeated effects](https://docs.langchain.com/oss/python/langgraph/interrupts)

Original AI-assisted study, not actual access repair, privilege elevation, plan changes or charging authority.
