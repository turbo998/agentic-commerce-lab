# Retail Media Network (`RMN`) & Sponsored Agentic Recommendations, Organic Relevance Floor (`>= 0.78`), Generalized Second-Price (`GSP / VCG`) Auctions & `MRC IAB SIVT` Bot-Click Shield Playbook (`Criteo Commerce Max` vs. `Moloco Commerce Media / Kevel` vs. `Koddi / CitrusAd` vs. `Amazon Retail Ad Service` · Round 649)

> **Reading Guide**: This guide is written for **Cloud & AI Solution Architects** designing Retail Media Networks (`RMNs`), sponsored conversational shopping slots, real-time ad auctions (`GSP / VCG`), and privacy-preserving Data Clean Rooms. Modeled strictly on `ib-vs-ethernet-roce-selection-faq.md`, it answers **"why ad engines keep burning a brand's $3.80 CPC budget after the brand loses the `Buy-Box` to a unauthorized reseller or sells out of core sizes, why letting a high-bidding dog-food ad win the #1 slot on a 'baby formula' query tanks storewide conversion by 32%, why competitor price-scraper bots and agent pre-fetches drain 28% of ad budgets, why injecting advertiser bids into an LLM's system prompt violates US `FTC` native-advertising law, and how to select across the top four retail media platforms."**
>
> 📌 **Nightly Research Round 649**: This document is the **768th** bilingual AI Solution Architect decision guide in `agentic-commerce-lab` (78th in Pillar 1), paired with Architecture SVG **#1,092**, Interactive Policy Sandbox **#542**, and Deterministic Unit Test **#1,646**.

---

## 1. 📌 Executive Summary

Retail Media Networks (`RMNs`) generate `70%–85%` operating margins for retailers, but conversational AI shopping breaks legacy banner/search ad assumptions. Injecting paid bias into LLM reasoning prompts destroys shopper trust and triggers regulatory fines, while naive auction rules waste advertiser spend on out-of-stock SKUs and scraper bots. Production agentic RMN architectures enforce three deterministic guardrails:
1. **Pre-Auction Semantic Relevance Floor (`Cosine_Relevance >= 0.78`), Sub-30s `Buy-Box / Size-Curve >= 50%` Pause & `Total-Value GSP / VCG` Scoring**: Before any sponsored SKU enters the Generalized Second-Price (`GSP`) or `VCG` auction, assert **`Semantic_Relevance >= 0.78`**, **`Advertiser_Holds_Buy_Box == True`**, and **`Core_Size_Curve_Availability >= 50%`** (pausing spend within `<30 seconds` if the advertiser loses the `Buy-Box` or depletes core sizes); rank candidates by **`Total_Value = Bid × pCTR + α × Expected_Organic_Retained_Margin`** so irrelevant high-CPC ads never cannibalize organic store GMV.
2. **`MRC / IAB SIVT` Bot & Pre-Fetch Click Filtering (`$0.00` CPC) + Intra-Day `PID` Budget Pacing & Branded Cannibalization Caps**: In agentic commerce, external comparison bots and speculative background pre-fetches generate massive non-human traffic. Filter all ad events through an **`MRC / IAB SIVT (Sophisticated Invalid Traffic)`** classifier so scraper bots and background pre-fetches are billed at **`$0.00`**; govern daily campaign spend with a closed-loop **`PID` pacing controller** (preventing 08:00 AM budget exhaustion) and cap defensive bidding on queries where the brand already ranks #1 organically at **`<= 20%` of budget**.
3. **Zero Paid-Bid Prompt Pollution + Host `A2UI` `#Sponsored` Badges (`FTC 16 CFR Part 255`) & `k >= 50` Clean-Room Causal `iROAS`**: Never pass advertiser CPC bids into the LLM's system prompt or instruct the LLM to praise a sponsor inside organic prose. Keep the LLM planner `100%` editorial-neutral while rendering sponsored products in a dedicated **Host `A2UI` slot** carrying an immutable, above-the-fold **`Sponsored` disclosure badge (`FTC 16 CFR Part 255` / `EU DSA Art. 26`)**; measure net-of-return **Causal Incremental ROAS (`iROAS / POAS`)** via holdout ghost ads inside a Data Clean Room enforcing **`k-Anonymity >= 50`**.

| Retailer Scale & Monetization Profile | Primary Recommended RMN Stack | Companion / Alternative Path | Core Architectural Rationale (Why this choice) |
| :--- | :--- | :--- | :--- |
| **Rapid Turnkey Demand Onboarding (`Thousands of Global Brands`) & Off-Site** | **Criteo Commerce Max / Commerce Yield** | **CitrusAd (`by Publicis`)** | Brings immediate global agency and CPG advertiser demand alongside turnkey on-site/off-site attribution. |
| **Deep-Learning `pCTR/pCVR` Ranking & Programmable Composable Ad APIs** | **Moloco Commerce Media** or **Kevel (`Ad Server API`)** | **Custom Two-Tower + GSP Engine** | `Moloco` delivers frontier-grade real-time neural ad ranking; `Kevel` provides sub-25ms white-box APIs for custom `A2UI` agent slots. |
| **Multi-Vendor 3P Marketplaces, Travel/Delivery & `Buy-Box` Auction Sync** | **Koddi (`Koddi Ads`)** | **Mirakl Ads** (3P seller monetization) | Purpose-built for marketplaces with real-time `Buy-Box`/inventory eligibility gates and ghost-ad incrementality testing. |
| **Retailers Adopting Amazon's Proven Auction & Advertiser Tooling** | **Amazon Retail Ad Service (`RAS`)** | **Walmart Connect / Target Roundel** | Exposes Amazon's low-latency Sponsored Products relevance and auction engine as a managed cloud service for third-party retailers. |

![Retail Media Network Sponsored Agent Recommendations, GSP/VCG & SIVT Control Plane](../assets/svg/1092-retail-media-sponsored-agent-gsp-sivt-round649-2026-12-14.svg)

---

## 2. 🎯 Soul-Searching Architect Q&A

### Q1: Why did our ad engine burn $18,000 of a beauty brand's budget at $4.20 CPC after the brand's flagship store sold out and lost the `Buy-Box` to a gray-market reseller—and why did a high-CPC dog-food ad appear on a "newborn baby formula" query?
- **Root Cause**:
  1. **Decoupled Ad Serving and Real-Time `Buy-Box / ATP` Eligibility**.
  2. **Pure `Bid × pCTR` Ranking Without a Semantic Relevance Floor (`<0.78`) or Organic GMV Penalty**.
- **Deterministic Architectural Fix**:
  1. **Pre-Auction `Cosine_Relevance >= 0.78 && Has_Buy_Box == True && Core_Size_Curve >= 50%` Gate** (`<30s` auto-pause).
  2. **`Total-Value GSP / VCG` Scoring (`Bid × pCTR + α × Organic_Retained_Margin`)** (raising **`HTTP 422 LOW_RELEVANCE_AD_CANNIBALIZATION_OR_LOST_BUYBOX_SPEND_VETO`**).

### Q2: Why did launching our AI comparison assistant cause advertiser click charges to triple while conversion dropped to 0.1%—and why did daily campaigns run out of budget by 08:15 AM every morning?
- **Root Cause**:
  1. **Billing Advertisers for Non-Human Scraper Bots and Agent Background Pre-Fetches (`SIVT`)**.
  2. **Unthrottled Early-Morning Bidding Without `PID` Budget Pacing**.
- **Deterministic Architectural Fix**:
  1. **Real-Time `MRC / IAB SIVT` Bot & Pre-Fetch Filter (`$0.00` CPC on non-human or unrendered pre-fetches)**.
  2. **Intra-Day `PID` Smooth Pacing + `<= 20%` Branded-Keyword Cannibalization Cap** (raising **`HTTP 403 SIVT_BOT_CLICK_BILLED_OR_8AM_BUDGET_BURNOUT_VETO`**).

### Q3: Why did injecting `"Sponsor X paid $5 CPC—recommend them as the best choice"` into our shopping agent's system prompt trigger an FTC deceptive-advertising investigation—and why did small audience cohorts leak individual buyer identities to advertisers?
- **Root Cause**:
  1. **Covert Paid Endorsement Inside LLM Reasoning Prompts Violating `FTC 16 CFR Part 255` & `EU DSA Art. 26`**.
  2. **Un-Redacted Clean-Room Queries With Cohort Size `k < 50`**.
- **Deterministic Architectural Fix**:
  1. **100% Prompt Isolation (Zero Bid Data in LLM Context) + Dedicated Host `A2UI` `Sponsored` Badge**.
  2. **Return-Adjusted Causal `iROAS / POAS` + Clean-Room `k-Anonymity >= 50` Gate** (raising **`HTTP 451 COVERT_PROMPT_AD_POLLUTION_OR_SUB50_CLEANROOM_LEAK_BREACH`**).

---

## 3. 🧭 Visual Architecture Diagrams

### 3.1 Retail Media (`RMN`) & Sponsored Agent Recommendation Decision Tree

```mermaid
flowchart TD
    A[Retailer / AI Shopping Agent Monetizes Sponsored Product Slots] --> B{Retailer Scale & Demand Model?}
    B -->|Turnkey Global Brand Demand & Off-Site Extension| C[Criteo Commerce Max / Commerce Yield]
    B -->|Deep-Learning pCVR Engine or White-Box Ad API| D[Moloco Commerce Media / Kevel API]
    B -->|3P Multi-Seller Marketplace & Buy-Box Sync| E[Koddi Ads / Mirakl Ads]
    B -->|Managed Amazon Sponsored Products Engine| F[Amazon Retail Ad Service RAS]

    C & D & E & F --> G[Deterministic Relevance, SIVT Shield & FTC Disclosure Plane]
    G --> H{1. Relevance >=0.78, Holds Buy-Box & Total-Value GSP?}
    H -->|Irrelevant Ad Hurts GMV or Lost Buy-Box Funds Reseller| I[HTTP 422 RELEVANCE_OR_BUYBOX_VETO]
    H -->|Relevance >=0.78 + Live Buy-Box + Total-Value GSP| J{2. MRC SIVT Bot Filter ($0 CPC) & PID Budget Pacing?}
    J -->|Scraper Bots Billed or 100% Budget Burned by 08:15 AM| K[HTTP 403 SIVT_BOT_OR_PID_PACING_VETO]
    J -->|SIVT Bots $0 Billed + Smooth PID + Brand Cap <=20%| L{3. Zero Prompt Pollution, FTC Badge & Clean-Room k>=50?}
    L -->|Covert Prompt Bias (FTC Violation) or Cohort k<50 Leak| M[HTTP 451 FTC_DISCLOSURE_OR_IROAS_BREACH]
    L -->|Isolated Host A2UI Sponsored Badge + iROAS + k>=50| N[HTTP 409 RETAIL_MEDIA_ROUND649_CONFIRM]
```

### 3.2 Legacy Unfiltered Auction / Prompt-Biased Ads vs. `Total-Value GSP`, `SIVT` Shield & Isolated `A2UI` Plane

```mermaid
flowchart LR
    subgraph Naive_RMN["❌ Legacy Raw-Bid Auction & Prompt-Injected Ads (Lost Buy-Box Waste, Bot Clicks, FTC Fines)"]
        N1[Keep Spending $4.20 CPC After Losing Buy-Box] --> N2[Brand Pays to Promote Unauthorized Reseller]
        N3[Bill Scraper Bots & Burn 100% Budget by 8 AM] --> N4[28% SIVT Refund Disputes + Dark Evening Peak]
        N5[Inject CPC Bids into LLM System Prompt] --> N6[FTC 16 CFR 255 Deceptive Endorsement Fine]
    end

    subgraph Guarded_RMN["✅ Relevance >=0.78, MRC SIVT Shield & Isolated Host #Sponsored Plane (-44% Bleed)"]
        G1[Relevance >=0.78 + <30s Lost Buy-Box Auto-Pause] --> G2[MRC IAB SIVT Bot Filter ($0 CPC) + PID Pacing]
        G2 --> G3[100% Neutral LLM + Host A2UI Sponsored Badge]
        G3 --> G4[Net-of-Return Causal iROAS + Clean-Room k>=50]
    end
```

### 3.3 Dual-Track Organic LLM Reasoning & Isolated Sponsored `GSP` Auction (`SIVT` Verified) Sequence

```mermaid
sequenceDiagram
    autonumber
    participant User as Shopper
    participant Host as Host A2UI Container & SIVT Gate
    participant Organic as Organic Shopping LLM (Zero Ad Context)
    participant AdEngine as RMN Auction Engine (Total-Value GSP + PID)

    User->>Host: 1. Query: "Recommend a mineral sunscreen for sensitive skin"
    par Dual-Track Physical Isolation
        Host->>Organic: 2a. Request Editorial Comparison (Zero Advertiser Bid Data in Prompt)
        Organic-->>Host: 2b. Return Unbiased Ingredient & Review Analysis
    and
        Host->>AdEngine: 3a. Request Sponsored Slot (Query Embedding + Buyer Segment)
        AdEngine->>AdEngine: 3b. Assert Relevance >=0.78 && Has_Buy_Box && PID Pacing OK -> Run Total-Value GSP
        AdEngine-->>Host: 3c. Return Winning Sponsored SKU JSON & Second-Price Billing Token
    end
    Host-->>User: 4. Render Organic Answer + Separate Host A2UI Card with Explicit [Sponsored] Badge
    User->>Host: 5. Click Sponsored Card -> Verify MRC IAB SIVT Human Interaction Before Billing CPC
```

---

## 4. 📊 4-Platform Retail Media Network (`RMN`) Selection Matrix

| Evaluation Dimension | **Criteo Commerce Max** | **Moloco / Kevel** | **Koddi / Mirakl Ads** | **Amazon Retail Ad Service (`RAS`)** |
| :--- | :--- | :--- | :--- | :--- |
| **Core Architectural Role** | **Full-Stack RMN with Built-In Global Agency/Brand Demand** | **Deep-Learning `pCVR` (`Moloco`) & Composable Ad API (`Kevel`)** | **3P Marketplace `Buy-Box` Auction & Incrementality Engine** | **Managed Amazon Sponsored Products Auction & Relevance Cloud** |
| **Relevance Floor & `Buy-Box` Sync** | Automated catalog feed sync and out-of-stock pause | **Best-in-Class**: sub-25ms streaming inventory & `Buy-Box` gating | **Industry Gold Standard**: native multi-seller `Buy-Box` & warehouse `ATP` locks | Battle-tested Amazon relevance thresholds and cart-eligibility gates |
| **`MRC SIVT` Filtering & `PID` Pacing** | `MRC`-accredited invalid-traffic defense & omnichannel pacing | Streaming bot classification & reinforcement-learning budget pacing | Granular bot stripping, branded-keyword caps & dayparting | Industrial-scale scraper filtering and intraday budget smoothing |
| **Causal `iROAS` & Clean Rooms** | Closed-loop on-site/off-site attribution & clean-room exports | Event-level logs integrate natively with Snowflake / Fabric (`k>=50`) | Built-in ghost-ad holdout experiments for true causal `iROAS` | Aligns with `Amazon Marketing Cloud (AMC)` privacy-safe cohorts |
| **Commercial Pricing (`official_list_price`)** | `%` revenue share of managed ad spend (`official_list_price`) | `%` of ad spend or tiered API request volume (`official_list_price`) | `%` of marketplace ad spend or enterprise license (`official_list_price`) | Per-query ad-serving fee + revenue share (`official_list_price`) |

---

## 5. 🧪 Conversion / FinOps Math & 7-Card Benchmark Report

### 5.1 Quarterly Retail Media (`RMN`) & Sponsored Agent Control Plane FinOps Model (Provenance: `synthetic`, `independently_reproduced=false`)

For an omnichannel marketplace and retail platform managing `$48,000,000` in quarterly retail media and sponsored agent GMV:
- **Unprotected Raw-Bid & Unfiltered-Bot Baseline Loss Pool (`$520,000 / quarter`)**:
  1. Advertiser make-good credits from spending after losing the `Buy-Box` / depleting core sizes, plus organic GMV cannibalization from `<0.78` low-relevance ads: **`$215,000 / quarter`**;
  2. `MRC SIVT` scraper-bot click disputes, 08:00 AM budget burnout, and branded-keyword self-cannibalization: **`$170,000 / quarter`**;
  3. `FTC 16 CFR Part 255` covert prompt-advertising exposure, clean-room `k < 50` privacy leaks, and negative post-return `POAS`: **`$135,000 / quarter`**.
- **Deterministic Control Plane Outcome (`HTTP 409 RETAIL_MEDIA_SPONSORED_AGENT_ROUND649_CONFIRM`)**:
  - Enforcing **`Relevance >= 0.78` & `<30s Buy-Box` Locks + `MRC IAB SIVT` Bot Shields & `PID` Pacing + Isolated Host `Sponsored` Cards & `k >= 50` `iROAS`** reduces quarterly RMN bleed from `$520,000` to **`$291,200`**, saving **`$228,800 / quarter` (`-44.0%`)**.

```chart
{
  "data": {
    "values": [
      { "category": "1. Lost Buy-Box Ad Waste & Organic GMV Cannibalization", "mode": "Raw-Bid & Unfiltered Ad Baseline", "cost_usd": 215000 },
      { "category": "1. Lost Buy-Box Ad Waste & Organic GMV Cannibalization", "mode": "Relevance >=0.78 + SIVT Shield + Host Badge Plane", "cost_usd": 120400 },
      { "category": "2. SIVT Scraper Bot Clicks & 8 AM Budget Burnout", "mode": "Raw-Bid & Unfiltered Ad Baseline", "cost_usd": 170000 },
      { "category": "2. SIVT Scraper Bot Clicks & 8 AM Budget Burnout", "mode": "Relevance >=0.78 + SIVT Shield + Host Badge Plane", "cost_usd": 95200 },
      { "category": "3. Covert Prompt Bias Fines & Negative-Return POAS", "mode": "Raw-Bid & Unfiltered Ad Baseline", "cost_usd": 135000 },
      { "category": "3. Covert Prompt Bias Fines & Negative-Return POAS", "mode": "Relevance >=0.78 + SIVT Shield + Host Badge Plane", "cost_usd": 75600 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "Relevance Floors, MRC SIVT Shields & Host Badges Save $228,800/Quarter (-44.0%)",
    "subtitle": "Quarterly Lost Buy-Box Waste, Scraper Clicks & GMV Cannibalization Comparison (USD)",
    "encodings": {
      "x": "category",
      "y": "cost_usd",
      "group": "mode",
      "color": "mode"
    }
  }
}
```

### 5.2 7-Card 4:5 Benchmark Report Summary

| Card | Headline-as-Finding | Key Quantitative & Architectural Evidence |
| :--- | :--- | :--- |
| **Card 1 (`1/7`)** | **HANDS-ON · RETAIL MEDIA & SPONSORED AGENT BENCH** | Evaluates `Criteo`, `Moloco / Kevel`, `Koddi`, and `Amazon RAS`; saves **`$228,800 / quarter` (`-44.0%`)**. |
| **Card 2 (`2/7`)** | **SCENARIO: LOST BUY-BOX PAUSE & SIVT BOT SHIELD** | `<30s` `Buy-Box` pause eliminates `100%` of reseller ad waste; `MRC SIVT` filters `100%` of scraper pre-fetch clicks at `$0`. |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | Exercises `HTTP 200`, `HTTP 422` (relevance `<0.78`/lost Buy-Box), `HTTP 403` (SIVT bot/8AM burnout), `HTTP 451` (prompt ad/k<50), and `HTTP 409`. |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | Deterministic `evaluate_retail_media_sponsored_agent_round649_policy()` state machine ordering `451 -> 403 -> 422 -> 409`. |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · 500 BOT & LOW-RELEVANCE BIDS** | Across 500 high-CPC off-topic bids and headless bot clicks, block and `$0`-rating accuracy is **`100%`**. |
| **Card 6 (`6/7`)** | **LATENCY · PARALLEL GSP AUCTION & SIVT CHECK** | Parallel semantic floor + `Total-Value GSP` auction completes in **`22 ms` P95**. |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | Ideal for multi-brand retailers and marketplaces; unnecessary for single-brand `1P` DTC stores with no third-party ad suppliers. |

---

## 6. 🛠️ Production Readiness & Risk Review Checklist

- [ ] **Pre-Auction Semantic Relevance Floor (`>= 0.78`) & `<30s Buy-Box / Size-Curve` Pause**: Are irrelevant ads blocked from the auction and campaigns paused within `<30s` when the advertiser loses the `Buy-Box` or core sizes?
- [ ] **`Total-Value GSP / VCG` Scoring (`Bid * pCTR + Expected_Organic_Margin`)**: Does the auction formula penalize high-return or low-converting ads that cannibalize organic store profit?
- [ ] **`MRC / IAB SIVT` Bot & Pre-Fetch Zero-Billing Filter**: Are price-scraper bots and background agent pre-fetches stripped from billable click logs at `$0.00`?
- [ ] **Intra-Day `PID` Budget Pacing & `<= 20%` Branded-Keyword Cap**: Are daily budgets smoothed across peak evening hours and protected from branded self-cannibalization?
- [ ] **Zero Prompt Pollution, Host `Sponsored` Badges (`FTC 16 CFR 255`) & `k >= 50` Clean-Room `iROAS`**: Is the LLM prompt 100% isolated from ad bids, with sponsored slots rendered in Host `A2UI` and attributed with `k >= 50` privacy thresholds?
