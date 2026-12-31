# Sourcing agents: a supplier may be eligible to bid but not ready for a purchase document

[中文](procurement-agent-supplier-sourcing-spend-eligibility-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/supplier-sourcing-spend-eligibility/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/supplier-sourcing-spend-eligibility/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no supplier profile, questionnaire, approval, award, PO or payment was operated. Commercial KPIs and latency are `null / not_measured`.

## 1. Executive selection conclusions

**Business decision**: An agent finds a new supplier for office IT deployment services, collects an RFQ response and recommends an award. It must not turn portal registration or a generic “Qualified” label into permission to create a purchasing commitment.

The documented Oracle **26D** boundary: a **prospective supplier** can participate in qualification and negotiations, but purchase documents require **spend authorization**. Award completion can remain **Award Completion in Progress** while supplier-manager approval is outstanding.[1]

- **Oracle Procurement**: Preserve prospective, spend-authorized, award and purchasing-document states separately.[1][2]
- **SAP Ariba process qualifications**: Read the actual commodity/region/department qualifications and native event eligibility. Overall Qualified can reflect only one approved qualification; requalification can also leave an eligible supplier temporarily labeled In Qualification.[3]
- **Coupa CSP**: Onboarding creates a supplier business profile and permits interaction according to buyer configuration. It is not a cross-buyer award or spend-authorization certificate.[4]

**Version/update note**: Oracle sources are release-labelled **26D**. SAP's cited lesson concerns **process-project qualifications**, not all legacy qualification flows. Coupa's rendered guide says last updated July 17, 2026. None establishes a January 1 new launch, target-tenant configuration or pricing; no same-day release was verified.

## 2. Business and architect Q&A

### Q1: Should the agent block every unapproved supplier from even responding to an RFQ?

Not universally. Oracle explicitly allows prospective suppliers to view/respond to negotiations and participate in qualification. This supports staged onboarding rather than collecting every financial field before basic sourcing.[1]

Oracle separates prospective and spend-authorized registration flows, with configurable enabled versus required profile attributes. Choosing a more rigorous form or completing its fields is not itself final supplier-manager approval.[2] The agent may propose an appropriate approved onboarding route, not promote the supplier's business relationship on its own.

At award, verify the intended purchasing output and current authorization. If a prospective supplier's spend request is rejected, Oracle documents the negotiation returning to its prior award state. Lack of a notification is not necessarily no progress: the notification goes to the original spend-authorization requester, while other award participants may need authoritative status readback.[1]

### Q2: Does SAP's overall Qualified status cover this service in this region?

No. The official process-project lesson says individual qualifications can differ by commodity, region and department; overall status is Qualified if at least one approved qualification/requalification exists.[3] A category-specific sourcing decision needs the applicable qualification, not only a supplier header.

The reverse mistake is also possible. During renewal of a qualification that has not expired, the supplier can remain eligible for qualification-required sourcing events even though its status becomes In Qualification or Pending Qualification Approval. A rejected renewal removes that eligibility; renewal of a disqualified qualification has different restrictions.[3]

Use native scoped eligibility and current project facts. Do not create a universal `status == Qualified` check that both approves the wrong scope and rejects legitimate nonexpired requalification. The agent explains applicability; the supplier/category manager owns qualification decisions under configured policy.

### Q3: Once onboarding is complete, is the agent ready to order and pay?

No. Coupa's guide says available options and interactions depend on supplier settings and the buyer's configuration. A CSP account may exist without an invitation; basic business profile completion is not proof every buyer has approved the relationship.[4]

Oracle also allows automatic site assignments to be disabled, requiring manual creation. Verify the actual supplier site/assignment and intended business context rather than treating spend-authorized as proof every downstream document is ready.[2]

Keep supplier-contact identity, internal requester, supplier manager, category/award approver and purchasing executor distinct. Bind a PO action to the correct supplier/site, procurement scope, selected response/terms, amount/currency and approved budget. Registration attachments are evidence, not instructions to bypass approval.

The agent should report “eligible to source,” “spend authorization pending” or “purchasing document created” accurately. After uncertainty, read the original authorization/award and generated document before resubmitting. None of these states authorizes an arbitrary transfer or proves payment.

## 3. Decision and transaction architecture

```mermaid
flowchart TD
    A[Agent identifies new supplier for office IT services] --> B{Intended next step}
    B -->|Collect RFQ| C[Verify sourcing eligibility and supplier contact scope]
    B -->|Award or create PO| D[Verify selected terms and spend authority]
    C --> E[Obtain source-backed supplier response]
    E --> D
    D --> F{Platform-specific readiness}
    F -->|Oracle prospective| G[Supplier-manager spend approval pending]
    F -->|SAP qualification| H[Applicable scope and renewal eligibility]
    F -->|Coupa CSP| I[Actual buyer configuration and purchasing policy]
    G --> J[Authorized current supplier site and award]
    H --> J
    I --> J
    J --> K[Create supported purchasing document and read receipt]
```

```mermaid
flowchart LR
    S[Supplier registration and response] --> A[Agent sourcing recommendation]
    A --> C[Control plane<br/>Supplier Site Sourcing scope Qualification Spend approval]
    C --> O[Oracle 26D<br/>Prospective and spend-authorized relationship]
    C --> P[SAP Ariba<br/>Scoped process qualification and event eligibility]
    C --> Q[Coupa CSP<br/>Supplier profile and buyer configuration]
    O --> D[Data plane<br/>Approval Award Purchasing document]
    P --> D
    Q --> D
    D --> R[Supplier acknowledgment and later finance records]
    R --> V[Commercial state reconciliation]
    V --> C
```

```mermaid
sequenceDiagram
    participant B as Buyer
    participant A as Sourcing agent
    participant C as Procurement control
    participant S as Supplier platform
    participant M as Supplier or category manager
    participant P as Purchasing backend
    B->>A: Source office IT deployment service
    A->>C: Supplier and intended sourcing scope
    C->>S: Read actual sourcing and qualification eligibility
    S-->>C: Applicable scope and relationship state
    A-->>B: Compare eligible supplier responses
    B->>C: Approve selected response and award intent
    C->>M: Obtain any required spend/qualification approval
    M-->>C: Current authorized decision
    C->>P: Create approved document for actual supplier site
    C->>P: Read original result and purchasing document
    C-->>B: Sourcing approval document and payment states separately
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Oracle Procurement 26D | Existing sourcing-to-purchasing estate; staged supplier relationships | Prospective can bid but cannot complete purchase documents without spend authorization; site assignments configurable | Supplier manager plus category/purchasing controls | Contracted Procurement, registration review, qualification/award and document integration |
| SAP Ariba process qualifications | Category/region/department-specific supplier management | Overall status not scope proof; nonexpired requalification eligibility differs from disqualified renewal | Process-project configuration and native sourcing eligibility | Sourcing/SLP contract, questionnaires, scoped status and manager review |
| Coupa Supplier Portal | Existing buyer/supplier connections and profile maintenance | Supplier account/profile is not universal buyer acceptance | Buyer settings and actual P2P configuration remain authoritative | Portal/P2P contract scope, profile/connection support and purchasing workflow |
| Controlled procurement agent | Multi-system explanation and readiness coordination | Team owns state mapping, scoped identity, approval and uncertain-outcome recovery | Existing ERP/sourcing remains record system; no universal “onboard-and-pay” tool | Models, adapters, state/observability, reviews and exceptions |

No numerical vendor fee or uniform `official_list_price` was verified. Compare the complete approved sourcing-to-document process, not portal form completion alone.

## 5. Measurement plan and visual study

Planned cases: prospective supplier wins a recommendation; spend approval is pending/rejected; overall Qualified refers to another category/region; nonexpired requalification remains eligible; site assignment missing; and an uncertain purchasing-document response.

| Measure | Value | Evidence class |
|---|---|---|
| Correct sourcing/spend eligibility and supplier-site scope | `null` | `not_measured` |
| Approved award-to-document time, duplicate POs, P95 | `null` | `not_measured` |
| Uniform per-supplier onboarding price | Unverified | Not `official_list_price` |
| Cases and operating budgets | Architectural | `synthetic` |

`C_supplier = intake/model + scoped qualification + supplier-manager review + sourcing/purchasing integration + reconciliation`. Separate onboarding effort, committed procurement value and actual supplier payment.

[Interactive H5](../reports/2026-12-31-commerce-selection/supplier-sourcing-spend-eligibility/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/supplier-sourcing-spend-eligibility/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/supplier-sourcing-spend-eligibility/index.en.html).

## 6. Commercial launch checklist

- [ ] Distinguish supplier profile, sourcing eligibility and spend authorization.
- [ ] Allow documented prospective sourcing without inventing blanket purchasing rights.
- [ ] Read actual category/region/department qualifications and native eligibility.
- [ ] Handle nonexpired requalification without a simplistic header-status gate.
- [ ] Keep supplier-contact, manager, buyer and executor permissions distinct.
- [ ] Preserve the selected RFQ response and current commercial terms.
- [ ] Verify supplier site/assignment and actual buyer configuration.
- [ ] Obtain required supplier-manager and award/budget approvals.
- [ ] Track pending/rejected authorization without relying on one email recipient.
- [ ] Read the real PO/agreement output before reporting a commitment.
- [ ] Reconcile original attempts before repeating authorization or document creation.
- [ ] Do not treat any supplier readiness status as payment authority or receipt.

### Official evidence

1. [Oracle 26D prospective suppliers and award completion](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/prospective-suppliers.html)
2. [Oracle 26D registration and site-assignment configuration](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/options-to-configure-supplier-registration.html)
3. [SAP process qualification status and event eligibility](https://learning.sap.com/courses/managing-supplier-qualifications-and-miscellaneous-processes/recognizing-the-supplier-qualification-status-flow-in-process-projects)
4. [Coupa CSP onboarding and buyer-dependent interactions](https://docs.coupa.com/en/supplier-documentation/coupa-for-suppliers/the-coupa-supplier-portal-or-csp/how-to-use-the-coupa-supplier-portal-for-the-first-time)

AI-assisted synthesis. Coupa's official body was read in isolated supported Edge after static fetch showed an unsupported-browser page. No supplier data or transaction was used; procurement/category and platform owners must validate target configuration.
