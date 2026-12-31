# Retail service SOPs: why is a shared skill neither live policy rollout nor refund authority?

[中文](retail-service-sop-agent-skills-snapshot-tool-authority-selection-faq.md) · [Seven cards](../reports/2026-12-31-commerce-peer/sop-skill-release/index.en.html) · [Interactive study](../reports/2026-12-31-commerce-peer/study.html#sop-skill-release)

> Public documentation reviewed 2027-01-01 BJT. Synthetic cross-border retail service architecture; commercial/model KPIs `not_measured`. No tenant skill creation, upload, sharing, execution, order or refund calls.

## 📌 Selection conclusions

**Reusing a returns skill distributes working methods, not a live global policy or permission to refund.** The reviewed Microsoft Copilot harness sharing documentation specifies a snapshot retaining a reference to its original. A newer version produces an update notification and the maker chooses adoption. An owner editing a shared skill must share it again to make the revision available to prior recipients. Do not extrapolate this to every release feature of another harness without verification.[S1][S2]

The business problem is inconsistent eligibility, shipping-fee commitments and compensation across storefronts—not merely a missing instruction file.

| Layer | Responsibility | Not equivalent to |
|---|---|---|
| SOP skill and release inventory | Task guidance, resources and validated adoption version | Current store policy, buyer consent or financial approval |
| Tools, flows and code skills | Current lookups and explicit business requests | Permission for this particular refund |
| Commerce backend | Identity, order/terms, amount/currency, approval, original-intent deduplication and receipts | The model saying it loaded a revision |

Choose Generative skills for procedural guidance, Customer Conversation Topic skills for explicit conditions/steps, tools/flows for external I/O, and existing standard-harness Azure Bot Service skills for hosted complex conversations. These are not interchangeable packages or comparable merely by counting “skills.”[S1][S3][S4]

Browse/share is explicitly preview and not production-intended in the reviewed documentation. Do not generalize that status to every skill feature or infer account-level GA elsewhere.[S2]

## 🎯 Business and architect Q&A

### Q1: Does a headquarters SOP edit update every overseas service agent?

No automatic synchronization guarantee is documented. Recipients retain snapshots. The owner re-shares the edited skill; opening an agent using an older version shows a notification, and its maker chooses the update.[S2]

Maintain an inventory from policy owner to shared revision, agent adoption, regression and deployment. Exercise market-specific fees, timezones, merchandise exceptions and languages. **Sharing is not fleet adoption, and old approval does not automatically cover changed terms.** This is a proposed release control, not a claimed native forced-upgrade API.

Revalidate approval for material changes to eligibility, money, target or consent—not indiscriminately for typographical edits. Keep current return terms in the authoritative business system rather than replacing them with static instructions.

### Q2: Does a responding agent prove its required SOP and resources loaded completely?

No. Official troubleshooting says a failed load-time check can skip the affected skill while loading the rest of the agent. Partially written supporting files can leave a skill loaded but behaving differently because referenced material is missing.[S2]

Validate package completeness, dependencies, configuration and scenarios before release. Missing evidence for a mandatory procedure should preserve safe read-only guidance or human review, not promote generic responses into an approved transaction path. Implement required-version/resource checks in release and backend controls; this study establishes no universal native `skill_loaded=true` attestation field.

Skills may include instructions, scripts and resources; “can never contain code” is inaccurate. Review tool connections, identity and transaction approval independently, without assuming sharing automatically copies or guarantees credentials.[S1][S4]

### Q3: How should Generative, Topic, flows and Azure Bot Service skills be selected?

Generative skills provide Markdown task guidance interpreted at runtime. Customer Conversation Topic skills define deterministic steps and conditions. Explicit topology helps confirmations and handoff, but **does not establish an exactly-once financial effect**.[S1]

Tools connect external APIs, MCP services and automated workflows. Standard-harness guidance recommends agent flows for simpler single-turn operations and Azure Bot Service skills for complex multi-turn hosted capabilities. “Single-turn” is conversational guidance, not a one-HTTP-request or atomic-transaction guarantee.[S3][S4]

Code skills have remote manifests, hosted endpoints and consumer authorization. The reviewed requirements specify a single-tenant skill app, registration in the signed-in user's Entra tenant and an allowed consuming agent; new skills should use Microsoft 365 Agents SDK. A technical caller allowlist is still not customer confirmation or refund-limit approval. Agent skills, code skills and plugin skills are distinct contexts, not name-compatible configurations.[S3]

## 🧭 Architecture diagrams

### Selection decision tree

```mermaid
flowchart TD
    A["Reusable retail service SOP"] --> B{"Primary gap"}
    B -->|"Procedure and exceptions"| C["Generative agent skill"]
    B -->|"Explicit steps and conditions"| D["Customer Conversation Topic skill"]
    B -->|"External I/O"| E["Tool / agent flow / backend API"]
    B -->|"Hosted standard multi-turn capability"| F["Azure Bot Service code skill"]
    C --> G["Adoption version and resource validation"]
    D --> G
    E --> H["Current business authority and native state"]
    F --> H
    G --> H
    H --> I{"Current target terms money approval complete"}
    I -->|"No or unknown"| J["Read-only service or human"]
    I -->|"Yes"| K["Governed original-intent execution and readback"]
```

### Release control versus business execution

```mermaid
flowchart LR
    subgraph Release["Proposed release control plane"]
        O["SOP owner"] --> S["Re-share revision"]
        S --> P["Snapshot and explicit adoption"]
        P --> T["Resources dependencies regression"]
    end
    subgraph Business["Business data and execution plane"]
        U["Customer order and request"] --> A["Agent proposal"]
        A --> R["Current policy and eligibility"]
        R --> C["Customer confirmation or human approval"]
        C --> G["Backend authority and original intent"]
        G --> X["Native order / refund system"]
        X --> Y["Original-reference readback and reconciliation"]
    end
    T --> A
    P -. "Not financial authority" .-> G
```

### Confirmation under a revised SOP

```mermaid
sequenceDiagram
    participant M as Release owner
    participant A as Service agent
    participant U as Customer / human
    participant B as Commerce backend
    participant N as Native system
    M->>A: Adopt validated revision and complete resources
    A->>B: Read original order and current policy
    B-->>A: Eligibility terms and original-intent state
    A->>U: Proposal and required fee / target confirmation
    U-->>B: Current scoped approval
    A->>B: Target-bound execution request
    B->>B: Recheck identity terms approval and duplicate intent
    alt Missing or inconsistent
        B-->>A: Reject execution / human review
    else Authorized
        B->>N: Controlled original-intent request
        N-->>B: Native result or uncertainty
        B-->>A: Known result; original-reference recovery if unknown
    end
```

[Scalable SVG](../reports/2026-12-31-commerce-peer/sop-skill-release/architecture.svg) uses product text labels, not invented service icons.

## 📊 Selection matrix

| Path | Fit and ecosystem | Integration/operation | Risk and release boundary | Price/API cost |
|---|---|---|---|---|
| Generative agent skill | Multilingual explanations, procedures and exceptions in applicable new harnesses | Content/resources/descriptions/regression | Explicit shared-snapshot adoption; no transaction authority | No numeric `official_list_price` verified |
| Customer Conversation Topic skill | Required questions, conditions and human branches | Low-code steps and channel tests | Deterministic flow is not an atomic refund/approval ledger | Verify actual runtime contract |
| Tools + agent flows/backend APIs | Current order/policy lookup and governed service execution | Connections, identity, idempotency, readback and operation | Technical access differs from per-case commercial approval | Platform/tool/external API meters separately |
| Azure Bot Service code skill | Hosted reusable complex conversations in standard | SDK, manifest, hosting, Entra and consumer validation | Tenant/allowlist compliance is not buyer approval | SDK choice does not make hosting/calls free |
| Existing professional-code/backend orchestration | Strong release control, complex exceptions and existing services | Own deployment, tests, monitoring and recovery | Implement version/policy/approval binding; no assumed package portability | Engineering/hosting/model/tool/human cost; unmeasured |

Do not rebuild a reliable financial core merely to adopt skills. Keep SOPs in guidance/proposals and reuse validated backend approvals, deduplication and reconciliation. Unlike the [runtime study](commerce-customer-conversation-harness-runtime-selection-faq.en.md), this topic addresses **procedure reuse, adoption and execution**.

## 🧪 Cost, outcomes and seven cards

`Monthly TCO = platform/model/tools + adoption/resource-regression labor + hosted-code operation + human exceptions/compensation`.

`Cost per genuinely resolved case = attributed monthly cost / cases confirmed by native business outcomes and human state`. Missing costs or valid denominators remain unknown. Chat completion, HTTP200 and skill activation are not resolved returns.

| Item | Status / denominator |
|---|---|
| Comparable resolution, incorrect commitments, conversion lift and P95 | `not_measured`; JSON `null`; no actual control group |
| Revision adoption coverage, incomplete resources and regression labor | Unmeasured; one successful share is not coverage |
| Actual refunds, duplicate effects, labor and charges | `not_measured`; no transactions |
| Official capability/limit descriptions | `documented`, not account-tested |
| Numeric official prices | Unverified here; never zero-filled or “free skills” |

The sharing documentation notes that using, building, testing and evaluating may consume Copilot Credits: do not budget only production chats.[S2] [Seven cards](../reports/2026-12-31-commerce-peer/sop-skill-release/index.en.html) preserve unknowns. The [study](../reports/2026-12-31-commerce-peer/study.html#sop-skill-release) switches six declared cases and computes only explicitly supplied same-currency monthly assumptions, not a transplanted search price.

**Capability watch:** verified shared snapshots/update/preview, incomplete resources and distinct skill contracts. First publication date and daily popularity were not established; page retrieval is not evidence of a same-day GA breakthrough.

## 🛠️ Production review checklist

- [ ] Define genuine case resolution and authoritative order/policy sources.
- [ ] Distinguish Generative, Topic, tools/flows and standard code skills.
- [ ] Do not treat sharing preview as a production distribution guarantee; use verified deployment routes and preserve preview scope.
- [ ] Track owner re-sharing, recipient adoption, deployment and regression separately.
- [ ] Check complete resources/dependencies; agent startup is insufficient.
- [ ] Keep high-impact execution closed when required-version/completeness evidence is unknown.
- [ ] Recheck current identity, terms, target, amount/currency and scoped approval in the backend.
- [ ] Do not turn a technical consumer allowlist into buyer consent or spending authority.
- [ ] Deduplicate original intents, recover uncertainty by original reference and reconcile native outcomes.
- [ ] Verify actual licensing/meters, including authoring, tests, evaluation and human exceptions.

### Official sources

- [S1 · Agent skills, Generative/Topic and component boundaries](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/skills-overview)
- [S2 · Snapshots, explicit adoption, preview and load failures](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/skills-manage)
- [S3 · Standard code skills, SDK, tenant and consumer registration](https://learn.microsoft.com/en-us/microsoft-copilot-studio/configuration-add-skills)
- [S4 · Tools and external orchestration](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/tools-overview)

Original AI-assisted architecture research. No private SOP/customer data; actual account capabilities, deployment, licensing and outcomes untested.
