# Enterprise SaaS seats: SCIM provisioning, licenses and billing authority

**Language**: English | [中文](enterprise-saas-seat-scim-billing-authority-selection-faq.md)  
**Shift**: December21,2026 · Round4  
[H5](../reports/2026-12-21-commerce-selection/seat-provision/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/seat-provision/index.en.html)

## ① 📌 Conclusions

**Created accounts, access, licenses, billable users and cash refunds differ.** SCIM success is not paid-seat procurement consent.

- Entra outbound scopes/mappings/target behavior need asynchronous result/error readback.[S1]
- Slack SCIM plans/admin roles and self-serve credits differ from enterprise contracts.[S2][S3]
- Atlassian directory/access/unique Guard counts differ.[S4][S5][S6]
- Stripe quantity/proration does not provision users; credits are not automatic refunds.[S7]

No actual users/directories/bills accessed; commercial outcomes `not_measured`.

## ② 🎯 Q&A

### Q1:12 SCIM requests with10 purchased seats: provision directly?

Check actual free/guest/committed/automatic-purchase policies. Synthetic cap10/request12 needs capacity/approval checks, not assumed universal12 billable users.

Entra matches target IDs; provisioning is separate from licensing/procurement.[S1] Track approved contract, assignments, vendor billable counts and invoices.

### Q2: Does removing one group revoke access/save money immediately?

No. Entra mappings/actions/scope/cycles/errors/quarantine matter; cycle frequency is not revocation SLA.[S1] Atlassian users may retain access through other groups.[S6] Slack deactivation is not permanent deletion and tokens have role/org boundaries.[S2]

Read financial outcomes, not API200 as cash savings.

### Q3: Can credits from deactivation/reduced quantities be reported as cash?

No. Slack Fair Billing applies specified website/self-serve plans; account credits offset future costs, not every enterprise contract. Invitation versus SCIM billing triggers require path-specific checks.[S3]

Guard Standard deduplicates unique eligible users; Premium differs.[S5] Stripe negative proration is not automatic refund, positive not necessarily immediate billing, and unpaid invoices can create credits for unpaid time.[S7]

## ③ 🧭 Architecture

IdP and SaaS billing are complementary layers.

```mermaid
flowchart TD
    A["Seat request"] --> B["Contract/procurement/capacity"]
    B --> C{"Target"}
    C -->|Supported Entra| D["SCIM client/target"]
    C -->|Slack/Atlassian| E["Native access/plan/billing"]
    C -->|Custom SaaS| F["Entitlements plus billing"]
    D --> G["Accounts/access/licenses/bills"]
    E --> G
    F --> G
```

Separate usage and authority ledgers.

```mermaid
flowchart LR
    R["Authorized actor/app scope"] --> A["Contract approval"]
    A --> P["Provision/deactivate"]
    P --> I["Actual target access"]
    I --> E["License/entitlement/capacity"]
    E --> B["Vendor billable counts"]
    B --> L["Cash/credit/proration/ERP"]
```

Deprovisioning and contract reduction differ.

```mermaid
sequenceDiagram
    participant Agent
    participant Approver
    participant Identity
    participant App
    participant Billing
    Agent->>Approver: Contract/scope/seat/cost proposal
    Approver-->>Identity: Corresponding authorization
    Identity->>App: Bounded provisioning/deactivation
    App-->>Identity: Actual target/failure
    Identity->>App: Other grants/entitlements readback
    App-->>Billing: Actual billable semantics
    Billing-->>Agent: Invoice/credit/cash, not guaranteed refund
```

## ④ 📊 Matrix

| Layer/path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Entra outbound | Multiple SaaS identities | Mapping/scope/matching/logs | Not license/procurement authority | IdP/connectors/operations |
| Slack | Existing eligible plans | Org/token/admin/idempotency | Deactivate not delete; self-serve not all contracts | Plans/credits/review |
| Atlassian/Guard | Existing apps | Org/directory/access/eligibility | Unique counts versus app seats; alternative groups | Guard/apps/periods |
| Custom/Stripe | Own per-seat SaaS | Identity/entitlements/quantity/events | Billing not SCIM; proration not cash | Hosting/tools/Stripe/review |
| Low-code front end | Requests/review | Connectors/scope/audit | UI approval not target result | Flows/integration/review |

All actual fees unmeasured; unlike architecture layers do not produce a cheapest-platform ranking.

## ⑤ 🧪 Seat/cost illustration

Synthetic100 Jira users,50 of the same users with Confluence: unique100, not150 under stated Guard conditions. Unknown actual exemptions/contracts do not become a100-user bill.

```text
Plan over-cap/matching/partial failure/alternative groups/deactivation-billing delays
TCO = IdP/apps/security licenses + integration/operations + approvals/unused seats
Credits/prorations/refunds separate; forecasts not cash
Actual success/revocation time/money/p95: not_measured
```

[H5](../reports/2026-12-21-commerce-selection/seat-provision/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/seat-provision/index.en.html) use declared scenarios only.

**Daily watch**: December3 official Entra roundup lists monthly capabilities, not a December21 launch or certification of every connector. Entra SCIM-server APIs are distinct from outbound provisioning.[S8]

## ⑥ 🛠️ Checklist

- [ ] Identity/access/license/bill/cash authorities.
- [ ] Contract/scope/plan/seat approval.
- [ ] Matched target IDs/idempotent retries.
- [ ] App-specific groups/guests/org boundaries.
- [ ] Admin token not purchase consent.
- [ ] Inspect alternative access grants.
- [ ] Explicit cycles/errors/quarantine handling.
- [ ] Deactivate/delete/cancel distinct.
- [ ] No duplicate Guard/app-user counts.
- [ ] Self-serve/enterprise/periods distinct.
- [ ] Preview/unpaid invoices/credit/cash checks.
- [ ] No private user data in reports/models.

**Official sources, accessed December22 BJT**

- [S1 Entra](https://learn.microsoft.com/entra/identity/app-provisioning/how-provisioning-works)
- [S2 Slack SCIM](https://docs.slack.dev/admins/scim-api/)
- [S3 Fair Billing](https://slack.com/help/articles/218915077-Slacks-Fair-Billing-Policy), indexed/direct redirect failed.
- [S4 Provisioning](https://support.atlassian.com/provisioning-users/docs/understand-user-provisioning/)
- [S5 Guard](https://support.atlassian.com/subscriptions-and-billing/docs/manage-your-bill-for-atlassian-guard-standard/)
- [S6 Access](https://support.atlassian.com/user-management/docs/remove-product-access-for-users/)
- [S7 Prorations](https://docs.stripe.com/billing/subscriptions/prorations?locale=en-GB)
- [S8 Roundup](https://techcommunity.microsoft.com/blog/microsoft-entra-blog/whats-new-in-microsoft-entra-december-2026/4556459), December3.

AI-assisted architecture, not actual access/license/refund acceptance.
