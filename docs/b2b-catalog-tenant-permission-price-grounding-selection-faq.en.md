# B2B catalog and contract-price agents: customer permission grounding

**Language**: English | [中文](b2b-catalog-tenant-permission-price-grounding-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round20  
[Catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Cards](../reports/2026-12-20-commerce-selection/catalog-access/index.en.html)  
**Evidence**: Official capabilities/recommended architecture; synthetic customers; disclosure/latency/conversion/TCO `not_measured`.

## ① 📌 Conclusions

**An application can query an index without every customer being allowed to read every contract price.** Scope evidence before generation; revalidate current ERP prices/eligibility before transactions.

- Foundry IQ/Azure native permissions fit supported delegated Entra/source models; related REST2026-10-01 is GA, labels have separate preview scope.[S1][S2]
- Application-managed filters fit custom customer identities, with trusted backend scopes, not prompt-selected strings.[S1][S2]
- Elastic document/field permissions use multi-role grants/unions; unrestricted roles can widen access.[S3]
- OpenSearch/Amazon require independent version/role/hosting checks; Dashboard tenants do not replace document permissions.[S4][S5]

**Capability watch**: GA REST is not SDK readiness; announced March8,2027 older-preview permission-mapping enforcement is future, not measured. OpenSearch latest write-block settings require deployed-version checks.[S1][S4]

## ② 🎯 Q&A

### Q1: Is “only show customerA's price” in a prompt sufficient?

No. Do not provide another customer's evidence then expect a prompt to revoke access. Trusted identity maps users to commercial scopes; retrieval/cache/citations/history preserve them.

Entra tid/oid is not automatically a SaaS customer entitlement. Search caller and delegated document subject differ; app/managed identity caller access does not imply supported document-subject access.[S2] Autonomous flows need authorized application-managed/isolation paths, not fabricated user identity.

### Q2: How do roles and revocation work?

Azure grants can authorize independently; removing ACL does not remove an independent RBAC grant. Indexed permissions, memberships/caches and refresh schedules are not one revocation SLA.[S2]

Elastic DLS combines roles with OR and field grants with union; adding a restrictive role cannot be assumed to tighten a broad grant.[S3] OpenSearch DLS/non-DLS combinations depend on dfm_empty_overrides_all; do not transplant defaults.[S4]

Test direct/citation/cache/role/revocation paths. On errors, reject explicitly, not unfiltered/elevated fallback.[S2]

### Q3: Do read permissions protect writes and purchases?

Not automatically. DLS primarily controls reads; separate writer/delete privileges. OpenSearch latest write blocking is not every hosted engine's guarantee.[S3][S4]

Trusted publishers/connectors establish permissions; arbitrary source fields/enrichment do not become grants by name. Every protected chunk retains metadata.[S1] Readable prices may be stale; ERP validates current customer/contract/price/stock/approval.

## ③ 🧭 Architecture

Choose identity/source paths.

```mermaid
flowchart TD
    A["B2B contract catalog"] --> B{"Identity/source"}
    B -->|Supported Entra/user/source| C["Native ACL/RBAC"]
    B -->|Custom commercial identity| D["Trusted application filters"]
    B -->|Enterprise search stack| E["Elastic/OpenSearch DLS/FLS"]
    C --> F["Scoped evidence/citations"]
    D --> F
    E --> F
    F --> G["Current ERP price/eligibility"]
```

Separate permissions, retrieval and transaction authority.

```mermaid
flowchart LR
    M["Authorized publisher"] --> I["Index/every chunk"]
    U["Verified user/customer"] --> P["Trusted contract scope"]
    P --> R["Engine/controlled query filtering"]
    I --> R
    R --> C["Scoped cache/citations"]
    C --> A["Commercial proposal"]
    A --> T["ERP current price/stock/approval"]
    T --> O["Idempotent transactions"]
```

Do not broaden queries after authorization errors.

```mermaid
sequenceDiagram
    participant Caller
    participant Identity
    participant Search
    participant Agent
    participant ERP
    Caller->>Identity: Authentication/commercial mapping
    Identity-->>Search: Supported user permissions/trusted filters
    Search->>Search: Permission/candidate filtering
    alt Unverified identity/permission
        Search-->>Caller: Explicit rejection, no elevation
    else Success
        Search-->>Agent: Readable evidence/scoped citations
        Agent->>ERP: Current customer/contract/price/stock
        ERP-->>Caller: Commercial proposal, no permission expansion
    end
```

## ④ 📊 Matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Azure native | Supported Entra/SharePoint/ADLS/Blob/push | Tokens/source/chunks | GA REST not SDK; caller not subject; grants | SKU/region/retrieval/embedding/governance |
| Azure app filters | Custom SaaS identity | Trusted auth/scope/all paths | String filtering, not native app-token evaluation | App/index/cache/review |
| Elastic | Existing enterprise search | Roles/fields/indices | Reads; role OR/union can widen | License/deployment/compute |
| OpenSearch plugin | Managed OSS engine | Mapping/exact IDs/version | DLS not default write barrier; role config | Hosting/backups/updates/operations |
| Amazon FGAC | AWS domains | Network/domain policy/mapping | IAM authentication/plugin authorization distinct | Engine/SKU/region/governance |
| Customer isolation | Sensitive/custom contracts | Resources/routing/management | Still needs auth/routing/write control | More storage/compute/operations |

All costs unmeasured; OSS licensing is not zero operations. Confirm actual SKU/license. Scores do not prove authorization.[S1]–[S5]

## ⑤ 🧪 Acceptance plan/cards

**Synthetic** same SKU: customerA price100/customerB price120; B only receives granted B evidence. Differences are not model-selected discounts; no actual queries.

```text
Plan identity/scope/direct/citation/cache/merged-role/revocation tests
TCO = search/license + embedding + permission/governance + app/operations
Disclosure/p95/conversion/cost: not_measured
Readable/relevant is not currently purchasable
```

[Cards](../reports/2026-12-20-commerce-selection/catalog-access/index.en.html) show planned semantics, not passed isolation/security certification.

## ⑥ 🛠️ Checklist

- [ ] Trusted user/customer/contract mapping.
- [ ] Separate caller/delegated subject/indexer identity.
- [ ] GA/preview/API/SDK/hosting versions verified.
- [ ] No fabricated user or elevated fallback.
- [ ] Authorized permission metadata publishers.
- [ ] Scoped chunks/citations/cache/history.
- [ ] Inspect all roles/alternative grants.
- [ ] Separate reads/writes/deletes/publication.
- [ ] Exact business IDs, not text tokenization.
- [ ] Explicit auditable failures.
- [ ] Refresh schedules not revocation SLAs.
- [ ] Revalidate ERP prices/stock/approval.

**Official sources, retrieved December21,2026 BJT**

- [S1 Overview](https://learn.microsoft.com/azure/search/search-document-level-access-overview).
- [S2 Query enforcement](https://learn.microsoft.com/azure/search/search-query-access-control-rbac-enforcement).
- [S3 Elastic](https://www.elastic.co/docs/deploy-manage/users-roles/cluster-or-deployment-auth/controlling-access-at-document-field-level).
- [S4 OpenSearch latest](https://docs.opensearch.org/latest/security/access-control/document-level-security/), not deployed version.
- [S5 Amazon](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/fgac.html).

**Medium evidence confidence**: multiple official sources, no deployed permission/license validation. Verify [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/) before commitments. AI-assisted architecture, no private customers.
