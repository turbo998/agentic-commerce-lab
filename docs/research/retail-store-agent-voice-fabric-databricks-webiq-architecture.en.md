# Omnichannel Retail End-to-End AI Fusion Architecture & Decision FAQ (Store Agent × Voice × Web IQ × Microsoft Fabric × Azure Databricks × AP2)

> **Language / 语言**: [中文](./retail-store-agent-voice-fabric-databricks-webiq-architecture.md) | English (Current)  
> **Interactive Workbench**: [Open English H5 Workbench + 6 Recorded Clips](../../reports/retail-store-agent-fusion/index.en.html) · [打开中文工作台](../../reports/retail-store-agent-fusion/index.html)  
> **Reference Diagram**: [retail-store-agent-fusion-architecture.svg](../../assets/svg/retail-store-agent-fusion-architecture.svg)  
> **Offline-First Implementation**: [`lab/retail_store_agent_bridge.py`](../../lab/retail_store_agent_bridge.py) · Test Suite [`tests/test_retail_store_agent_bridge.py`](../../tests/test_retail_store_agent_bridge.py)

![Omnichannel Retail End-to-End AI Fusion Architecture](../../assets/svg/retail-store-agent-fusion-architecture.svg)

---

## 1. Executive Summary

Point-solution retail AI demos (shelf vision, voice assistants, web search, lakehouse analytics, or payment automation) routinely stall before production because of **blurred control-plane vs. data-plane boundaries**, **cross-organization data sovereignty conflicts**, and **unbounded autonomous write risk**.

This reference architecture and working workbench integrate six strictly separated planes into an auditable, offline-first omnichannel replenishment loop:

1. **Physical Store Perception & Verification Plane (Store Agent v1.7.0)**: Manages `demo-store-014` (10 shelves / 30 SKUs / 210 ESLs), evaluates 4 deterministic decision rules (`shelf_empty`, `stock_available`, `fresh_evidence`, `in_scope`), and enforces the post-refill invariant: **"A verified inspection is not a verified refill."**
2. **Hands-Free Voice Interaction Plane (GPT-Live-1 Voice Bridge)**: Connects through a 4-tool JSON bridge contract where all query tools enforce `read_only: true` and the proposal tool enforces `write_executed: false` with a deterministic `action_hash`—preventing voice misrecognition from directly committing ERP orders.
3. **External World Intelligence Plane (Microsoft Web IQ v3)**: Strictly bounded to `scope = "external_public_web_only"` (heatwave weather alerts, nearby stadium foot-traffic surge, public highway disruptions, public competitor retail pricing, and food-safety recall feeds)—**never accessing internal store, regional DC, or supplier warehouse inventory**. Untrusted snippets are scrubbed via `PROMPT_INJECTION_RE`, and active recalls immediately trip the **Google AP2 §7.4 Fiduciary Circuit Breaker**.
4. **Retailer Enterprise Data Warehouse (Microsoft Fabric)**: Ingests real-time store OOS telemetry in Eventhouse (KQL), evaluates Regional DC and 5-store transferability in OneLake, validates gross-margin guardrails via Fabric IQ Ontology, and consumes authorized supplier shares zero-copy through a **OneLake Shortcut** (`data_copied_bytes = 0`).
5. **Supplier Enterprise Data Warehouse (Azure Databricks)**: Retains supplier data inside the supplier's Lakehouse. **Unity Catalog RLS/CLS dynamic masking & tenant isolation** ensures `retailer_partner` sees only contracted ATP/FEFO/ETA and a masked dispatch contact—never supplier unit cost, gross margin, or competing retailer allocations. **AI/BI Genie** diagnoses the primary Kunshan cold-depot bottleneck (`17.3h` sorting delay) and allocates Jiaxing alternate depot ATP (`1,460` cases), recomputing ETA to `3.5h` around the Web IQ highway congestion alert.
6. **Execution, Settlement & Closure Plane (Agentic Commerce AP2 + B2B 3-Way Match)**: After human approval, delivery triggers `PO == GRN == Invoice` split-shipment partial capture (`18 / 20` cases delivered), BEC payout verification, `2/10 Net 30` dynamic discounting (`37.24%` implied APR), and final Store Agent `refill-1007` visual closure.

---

## 2. Architecture & Governance FAQ

### Q1: Why must Microsoft Web IQ NEVER query internal store or supplier warehouse inventory?

**Answer**: Web IQ is an external public-web grounding adapter (`external_public_web_only`). Mixing internal inventory into an external web surface violates enterprise sovereignty, expands prompt-injection blast radius, and conflates external environmental signals with authoritative ledger state.

- **Exact scope of Web IQ**: Answers *"What is happening in the public external world?"*—Shanghai Pudong `38.5°C` orange heatwave (`+38%` cold drink velocity), a `45,000`-attendee stadium concert `1.2 km` away (`2.4x` demand multiplier), G2 Jinghu Kunshan highway congestion (`+3.2h`), public competitor retail price benchmark (`¥4.20`), and SAMR public food-safety recall advisories.
- **Security guardrail**: Public web snippets are untrusted input and pass through `PROMPT_INJECTION_RE` (`lab/webiq_commerce_demo.py`) before reaching downstream orchestration.
- **Authoritative inventory ownership**: Retailer store and Regional DC stock belong strictly to **Microsoft Fabric**; supplier depot ATP/FEFO belongs strictly to **Azure Databricks**.

---

### Q2: How do Retailer Microsoft Fabric and Supplier Azure Databricks collaborate without copying sensitive data?

**Answer**: Use **Databricks Unity Catalog + Delta Sharing (Supplier publisher)** paired with **Microsoft Fabric OneLake Shortcuts (Retailer zero-copy consumer)**.

| Dimension | Legacy ETL / API Copy | Delta Sharing + OneLake Shortcut (Zero-Copy) |
| :--- | :--- | :--- |
| **Data Movement** | Scheduled bulk/delta replication with stale copies | **0 Bytes copied**; Retailer Fabric queries authorized views live |
| **Tenant & Secret Protection** | High risk of over-exposing internal tables in staging layers | **Unity Catalog RLS/CLS** enforced at source: `retailer_partner` never receives `supplier_unit_cost_cents`, `supplier_gross_margin_pct`, or `other_retailer_allocations` |
| **Audit & Revocation** | Fragmented across copies | Single source of truth with supplier-side audit logs and instant revocation |
| **AI Decision Velocity** | Manual cross-company spreadsheet reconciliation | Fabric IQ Ontology + Databricks AI/BI Genie compress modeled fulfillment ETA from 20.5h to 3.5h |

---

### Q3: Why can't the Voice Agent (`gpt-live-1-demo`) execute replenishment orders directly?

**Answer**: Real-time store audio is noisy and prone to ambiguous phrasing. Production retail control planes enforce **read/draft separation with deterministic action hashing**:

1. **Read-Only Discovery**: `inspect_store_shelf`, `query_external_retail_signals`, and `query_cross_org_inventory` always return `"read_only": true`.
2. **Draft-Only Proposal**: `draft_replenishment_proposal` binds the requested quantity to `scenario_revision` and a `sha256:` `action_hash`, enforcing `"approval_required": true` and `"write_executed": false`.
3. **Circuit Breaker Precedence**: When Web IQ detects an active food-safety recall, the proposal is deterministically rejected with `BLOCKED_BY_AP2_RECALL_BREAKER`, regardless of verbal urgency.

---

### Q4: What distinct failures do B2B 3-Way Match and Store Agent Post-Refill Verification prevent?

- **B2B 3-Way Match prevents financial leakage & backorder overbilling** (`lab/b2b_three_way_match_guard.py`):
  - On a `20`-case PO with an `18`-case Goods Receipt Note (GRN), only the delivered `18` cases (`34,920¢`) may be captured.
  - If an invoice attempts to bill all `20` cases or injects `+9%` unit-price drift, settlement is rejected (`approved_partial_capture_minor: 0`) with `UNFULFILLED_BACKORDER_CAPTURE_VIOLATION` and `THREE_WAY_MATCH_UNIT_PRICE_DRIFT`.
  - When verified and no recall breaker is active, `2/10 Net 30` dynamic discounting calculates `37.2449%` implied APR and recommends taking the early-payment discount.
- **Store Agent Verification prevents false shelf closure**:
  - Accepts only exact shelf/SKU/store/episode matches (`refill-1007`, `refill-1009`).
  - Rejects `wrong-shelf-refill-1007`, `early-refill-1005`, `older-refill-1000`, and `inspection-1007` (`INSPECTION_IS_NOT_REFILL`).

---

## 3. Control Plane & Data Sovereignty Matrix

| Plane | Owner | Core Component | Authoritative Data Scope | Write Capability | Governance Guardrail |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Physical Store** | Retailer | Store Agent v1.7.0 | Shelf vision, 210 ESLs, backroom stock, 9 events | Local store verification state | `fresh_evidence ≤ 900s`; inspection ≠ refill |
| **Voice Interface** | Retailer | GPT-Live-1 Voice Bridge | 4 shared read-only / draft-only tools | **No direct writes** | `read_only: true` / `write_executed: false` |
| **External World** | Public Web | Microsoft Web IQ v3 | Weather, local events, roads, public prices, recalls | **Read-only** | `external_public_web_only` + injection scrub + AP2 breaker |
| **Retailer DW** | Retailer | Microsoft Fabric | Eventhouse OOS stream, DC + 5-store stock, Ontology | Retailer Lakehouse | OneLake Shortcut 0B zero-copy consumer |
| **Supplier DW** | Supplier | Azure Databricks | Multi-depot ATP/FEFO, unit costs, rival quotas | Supplier Lakehouse | Unity Catalog RLS/CLS masking + Delta Sharing |
| **Settlement Gate** | Retailer Finance | AP2 + B2B 3-Way Match | Draft hash, PO/GRN/Invoice, early-pay APR | Post-human approval | AP2 §7.4 breaker + partial capture + BEC screen |

---

## 4. End-to-End Sequence Flow (Mermaid)

```mermaid
sequenceDiagram
    autonumber
    participant Store as Store Agent (Store 014)
    participant Voice as GPT-Live Voice Bridge
    participant WebIQ as Microsoft Web IQ (Public Web Only)
    participant Fabric as Retailer Microsoft Fabric
    participant DBX as Supplier Azure Databricks
    participant AP2 as AP2 & B2B 3-Way Match

    Store->>Voice: aisleA2 Sparkling Water OOS (backroom 0, age 240s)
    Voice->>Store: inspect_store_shelf (read_only=true)
    Voice->>WebIQ: query_external_retail_signals (external_public_web_only)
    WebIQ-->>Voice: 38.5°C + 45k Concert (2.4x) + G2 Jam + Recall (CLEAR/ACTIVE)

    alt Food-Safety Recall Active (RECALL_ACTIVE)
        WebIQ->>AP2: Trip Google AP2 §7.4 Fiduciary Circuit Breaker
        AP2-->>Voice: BLOCKED_BY_AP2_RECALL_BREAKER (write_executed=false)
    else Recall Clear (CLEAR)
        Store->>Fabric: Eventhouse KQL OOS Pulse
        Fabric->>Fabric: OneLake DC (48) + 5-Store Transfer (12) < 180 Surge Demand
        Fabric->>DBX: OneLake Shortcut Zero-Copy Delta Sharing (retailer_partner)
        Note over DBX: Unity Catalog RLS/CLS hides unit cost, margin & rival allocations
        DBX-->>Fabric: AI/BI Genie: Kunshan 17.3h delay -> Jiaxing 1,460 ATP (3.5h ETA)
        Voice->>AP2: draft_replenishment_proposal (20 cases, action_hash, write_executed=false)
        AP2->>AP2: Human approves -> GRN 18 cases -> PO==GRN==Invoice partial capture + 37.24% APR
        AP2->>Store: Verify refill-1007 (reject inspection-1007 / wrong-shelf-refill-1007)
    end
```

---

## 5. Shared Voice Tool Contract (`POST /api/retail-bridge/voice-tool`)

Start the local deterministic / optional live read-only bridge server:

```bash
python -m lab.retail_store_agent_bridge --host 127.0.0.1 --port 8788 --mode offline
# Optional: enable read-only live probe against Store Agent v1.7.0
python -m lab.retail_store_agent_bridge --host 127.0.0.1 --port 8788 --mode live
```

| Tool Name | Arguments | Required Contract Guarantees |
| :--- | :--- | :--- |
| `inspect_store_shelf` | `sku_or_shelf?`, `scenario?` | Returns `store_id`, `scenario_revision`, `decision_rules`, **`read_only: true`** |
| `query_external_retail_signals` | `location?`, `sku_name?`, `simulate_recall?` | Returns **`scope: "external_public_web_only"`**, `ap2_circuit_breaker_tripped`, `sources`, **`read_only: true`** |
| `query_cross_org_inventory` | `sku_id?`, `viewer_role?` | Returns `retailer_fabric` (Microsoft Fabric) & `supplier_databricks` (Delta Sharing + Unity Catalog masking state), **`read_only: true`** |
| `draft_replenishment_proposal` | `sku_id`, `quantity_cases`, `destination_store?`, `simulate_recall?` | Returns `DRAFT_PENDING_HUMAN_APPROVAL` or `BLOCKED_BY_AP2_RECALL_BREAKER`, `action_hash`, **`approval_required: true`**, **`write_executed: false`** |

---

## 6. Implementation & Verification Checklist

- [x] **Offline-First + Optional Read-Only Live Mode**: Runs deterministically with zero external credentials; `--mode live` issues read-only `GET` requests to Store Agent `/api/workspace` & `/api/retail/esl` without mutating public demo state.
- [x] **Web IQ External Boundary Enforced**: Pytest asserts `scope == "external_public_web_only"`, `PROMPT_INJECTION_RE` scrubbing, and AP2 §7.4 recall blocking.
- [x] **Unity Catalog Tenant Isolation Verified**: Pytest asserts `supplier_unit_cost_cents`, `supplier_gross_margin_pct`, and `other_retailer_allocations` are completely absent for `retailer_partner`.
- [x] **B2B 3-Way Match & Store Refill Gate**: Pytest covers overbill/price-drift rejection, wrong-shelf/early/older event rejection, and `INSPECTION_IS_NOT_REFILL`.
- [x] **Measured vs. Modeled Separation**: Workbench and API separate verified runtime values (`measured`) from scenario estimates (`modeled`).
- [x] **Bilingual H5 Workbench + 6 Offline H.264 MP4 Clips**: Strict CSP (`default-src 'none'`, zero external CDNs), embedding both the Overview Story Animation MP4 and Acts 1–5 recordings.
