# Supplier agents: Power Pages login does not authorize bidding across legal entities

[中文](b2b-supplier-portal-preview-global-local-agent-access-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2026-12-31 BJT. Office supplies, software services and indirect procurement. `synthetic` cases, outcomes `not_measured`; no users invited, roles changed or bids submitted. This topic covers **Supplier Engagement identity/entity boundaries and migration selection**, not a repeat of buyer-side RFQ amendments.

## 📌 Executive selection

**Supplier Engagement is a layered Power Platform/Power Pages, Dataverse and SCM architecture, not a reskinned legacy portal.** Dataverse contacts/web roles and SCM external users/security roles/XDS jointly control access. A visible page is not permission for any vendor or legal entity.[S1][S2]

**Official documentation marks it preview and not for production; licensing remains under review.** The new portal lacks sealed bidding and public RFQs supported by legacy vendor collaboration. A modern UI or global view is not sufficient reason to replace production bidding.[S1][S3][S4]

For an RFQ-only supplier assistant, evaluate the local-scoped **Request for Quotation User** transactional role rather than Global Vendor Administrator. Primary-contact invitation defaults to the latter, and backend user-request approval is still required. An invitation email is not completed provisioning.[S2]

## 🎯 Q&A: which supplier, entity and person does the agent represent?

### Q1: Does qualified global-vendor status authorize bids to every company?

No. Separate qualification, vendor accounts, user access and RFQ invitations. A qualified global vendor must be released to selected legal entities to create local vendor accounts. A global record does not establish unlimited group-wide procurement eligibility.[S1]

Users have separate boundaries: global roles span entities linked to that vendor; local/transactional roles are restricted to specified entities with collaboration enabled. RFQ access is not invoice, payment or user-management authority. Do not mix global/local roles to fix missing data; the official guidance warns that mixing can cause inconsistent access.[S2]

### Q2: Does the same Entra identity or unique email transfer all legacy approvals?

No. Unique email supports contact mapping, followed by mapping to an SCM external user. SCM enforces transactional roles and XDS. An existing identity can be linked; **identity matching is not approval for global scope, local access or new roles**.[S2]

A proposed application authorization key binds `actor + global_vendor + legal_entity + local_vendor + transaction_role + rfq/reply + revision`. Models propose calls; backend services verify actual mappings and current rights. Do not use the installation/configuration service account as the daily supplier-agent identity.[S2][S4]

### Q3: Why are Done, Submitted and Awarded not downstream order authority?

In the new RFQ page, **Done** marks a line complete; Save as draft remains unsubmitted; Submit performs submission. **Awarded** means at least one awarded line, not the entire bid. Recall makes a submitted bid editable before expiry; Decline cannot be recalled to bid again.[S5]

Legacy collaboration has corresponding behavior, so **these are not presented as newly launched capabilities**.[S6] They are migration acceptance contracts: a cached Submitted view cannot override a recent recall, and a summary tile cannot establish every line's award. Buyer approval, PO generation and payment remain separate boundaries.

## 🧭 Entry-point, scope and submission diagrams

[Interactive access/state cases](../reports/2026-12-31-commerce-peer/study.html#supplier-portal-access) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/supplier-portal-access/architecture.svg)

```mermaid
flowchart TD
    A["Supplier collaboration selection"] --> B{"Production / sealed / public RFQs?"}
    B -->|Existing production requirements| C["Retain supported legacy collaboration; verify tenant conditions"]
    B -->|Isolated preview evaluation| D{"Global vendor lifecycle/cross-entity view needed?"}
    D -->|Yes| E["Power Pages Supplier Engagement pilot"]
    D -->|No| C
    E --> F["Qualification/release, then contact/entity/transaction roles"]
    C --> G["Verify supplier identity, RFQ and current reply"]
    F --> G
```

```mermaid
flowchart LR
    U["Supplier representative / agent proposal"] --> P["Power Pages authentication"]
    P --> D["Dataverse contact + web roles"]
    D --> S["SCM external user + roles + XDS"]
    V["Global vendor → qualified → local release"] --> S
    S --> A["Control plane: actor/vendor/entity/RFQ/revision"]
    A --> R["Native bid: draft/submitted/recalled/lines"]
    R --> B["Buyer evaluation and separate award/PO approval"]
```

```mermaid
sequenceDiagram
    participant V as Supplier representative
    participant A as Agent / authority service
    participant P as Portal and SCM
    participant B as Buyer
    V->>A: Prepare this RFQ for a specified entity
    A->>P: Read contact mapping, transaction role and vendor/entity
    P-->>A: Current invitation, reply and expiry
    A-->>V: Exact lines, prices/terms and submission action
    V->>A: Approve this revision's submission
    A->>P: Revalidate identity/expiry/revision, controlled Submit
    P-->>A: Native submission result; read back unknown outcomes
    Note over A,P: Recall and Decline are different actions
    B->>P: Line awards and independent purchase approval
    P-->>A: Awarded tile does not replace line results
```

The authorization key and normalized states are application recommendations, not an unverified universal vendor API.

## 📊 Three implementation paths

This is within-stack implementation selection, not a cross-vendor feature ranking.

| Path | Fit / ecosystem | Integration/operations | Risk / scope | Licensing/cost |
|---|---|---|---|---|
| Legacy SCM vendor collaboration | Existing document exchange, including required sealed/public RFQ support | Entity-specific vendors/contacts, SCM roles and workflows | Legacy UI is not permission for buyer privileges; verify local vendor access | Existing contracts and maintenance; numbers unverified |
| Supplier Engagement + Power Pages preview | Isolated global-vendor/lifecycle/cross-entity evaluation | Dataverse contacts/web roles, SCM external users/XDS, flows and synchronization | Preview not for production; no sealed/public RFQs; retain scope boundaries | Licensing under review, portal 30-day trial; not a free production license |
| Coexistence transition | Keep production legacy while evaluating a small pilot | Map party/global/local vendors and validate each identity/state path | Parallel entry points must not duplicate bids; one action authority | Extra dual-operation, mapping and exception effort; TCO unmeasured |

Sources [S1]–[S4]. Deployment also requires specific SCM/virtual-entity versions and service-account setup. Installing a Power Pages site alone does not establish a working RFQ backend.

## 🧪 Quality, cost and seven-card report

Measure invitation-to-**valid submission** time, correct-entity visibility, submission/expiry failures, line-award accuracy and manual entry. Login or page-load success is not procurement conversion or payment success.

`C = license/capacity terms + Dataverse/SCM integration/sync + identity/role operation + agent usage + transition + human exceptions`. With preview licensing unsettled, retain “vendor confirmation required.” Missing budget inputs remain unknown; a trial period does not imply zero-cost production.

| Item | Result / provenance |
|---|---|
| Valid submission rate, procurement-cycle improvement, P95, per-supplier TCO | `not_measured` / JSON `null` |
| Preview, role mappings, global/local vendors and entry-point differences | Official mechanisms, not execution results |
| 30-day portal trial | Official duration, not a numeric official_list_price |
| Commercial fees | No verified numeric official_list_price in this round |

[Seven cards](../reports/2026-12-31-commerce-peer/supplier-portal-access/index.en.html) plan entity switching, transactional roles, unapproved invitations, Recall/Decline and partial awards. No actual identity, role or bid writes.

**Capability watch**: newly examined architecture/preview constraints, not a claimed same-day release. Retrieved metadata is dated 2026-09-01; it does not establish a 2026-12-31 launch or popularity. Existing RFQ actions are explicitly not counted as new capabilities.

## 🛠️ Pilot and production review checklist

- [ ] Isolate preview from production; confirm licensing/support and sealed/public RFQ gaps.
- [ ] Separate prospect/qualified/released vendor, user access and RFQ invitation.
- [ ] Align contact/web roles with external user/security roles/XDS.
- [ ] Do not default an RFQ assistant to Global Admin or an installation service account.
- [ ] Do not mix global/local roles; verify actor, vendor, entity and transaction scope.
- [ ] Evidence invitation, request approval and actual provisioning separately.
- [ ] Preserve draft/Done/Submit, Recall/Decline and line-award distinctions.
- [ ] Deduplicate actions across both entry points; reject execution on unknown synchronized state.
- [ ] Measure migration/revocation in approved evaluation environments before production claims.

### Official sources

- [S1 · Supplier Engagement overview, preview](https://learn.microsoft.com/en-us/dynamics365/supply-chain/supplier-engagement/supplier-engagement-overview)
- [S2 · Portal users, role mappings and legal entities](https://learn.microsoft.com/en-us/dynamics365/supply-chain/supplier-engagement/supplier-engagement-portal-users)
- [S3 · Official comparison and unsupported sealed/public RFQs](https://learn.microsoft.com/en-us/dynamics365/supply-chain/supplier-engagement/supplier-engagement-comparison)
- [S4 · Deployment prerequisites and preview licensing](https://learn.microsoft.com/en-us/dynamics365/supply-chain/supplier-engagement/deploy-overview)
- [S5 · New-portal RFQ draft, submission, recall and partial award](https://learn.microsoft.com/en-us/dynamics365/supply-chain/supplier-engagement/supplier-engagement-portal-request-quotation)
- [S6 · Legacy collaboration from the vendor perspective](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/vendor-collaboration-work-customers-dynamics-365-operations)

Original AI-assisted architecture study, not production deployment, identity modification or procurement authorization.
