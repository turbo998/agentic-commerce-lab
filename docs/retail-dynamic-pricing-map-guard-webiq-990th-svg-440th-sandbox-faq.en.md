# 🏆 Retail Dynamic Repricing, Competitor Price-Match Grounding (`Microsoft Web IQ`) & Brand `MAP` Guardrail Guide: `Competera / PROS` vs. `Intelligence Node / Prisync + Web IQ` vs. `Feedvisor` vs. `Shopify Plus` (🏆 990th SVG, 440th Sandbox & 240th Pillar-3 Guide Triple Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing algorithmic dynamic repricing, automated Price-Match Guarantee verification (`Microsoft Web IQ`), Brand Minimum Advertised Price (`MAP`) enforcement, and `EU Omnibus Directive Art. 6a` strikethrough-price compliance
> - **Core Scenario**: Two competing repricing bots undercut each other by `$0.01` every minute in an algorithmic death spiral—driving an `$899` Sony TV below the manufacturer's **`$799 Brand MAP` floor** and costing the retailer its authorized dealer status and `$500,000` in annual vendor rebates; a shopper uses Chrome DevTools (`F12`) to edit a competitor's webpage DOM from `$999` to `$599` and uploads a screenshot to claim a `$400` price-match refund—or claims a price match against their pre-coupon `$1,000` list price after already using a `$150` promo code (`$850` net paid vs. competitor's `$920`); and a merchant raises a product's price from `$100` to `$150` for 48 hours before Black Friday to advertise `"Was $150, Now $110 (-27%)"`, violating **`EU Omnibus Directive Art. 6a`** (`4%` global turnover fine)
> - **Milestone Badge**: **🏆 990th Architecture SVG, 440th Interactive Policy Sandbox & 240th Pillar-3 Guide Triple Major Milestone (Round 547 · #666 · Test #1,544)**
> - **Bilingual Edition**: [**English (Current)**](retail-dynamic-pricing-map-guard-webiq-990th-svg-440th-sandbox-faq.en.md) | [**中文版 (`retail-dynamic-pricing-map-guard-webiq-990th-svg-440th-sandbox-faq.md`)**](retail-dynamic-pricing-map-guard-webiq-990th-svg-440th-sandbox-faq.md)

![Retail Dynamic Repricing, Web IQ Price-Match & Brand MAP Architecture](../assets/svg/990-retail-dynamic-pricing-map-webiq-990th-svg-440th-sandbox-2026-12-07.svg)

---

## 1. 📌 Executive Summary

Automated dynamic repricing and Price-Match Guarantees mutate live SKU selling prices and issue direct cash credits. Without deterministic control-plane guardrails, repricing agents trigger **algorithmic death spirals, Brand `MAP` dealer terminations, `F12` screenshot spoofing, and `EU Omnibus` false-discount fines**. Solution Architects must enforce three deterministic pricing invariants:
1. **4-Factor Competitor Offer Qualification (`14-Digit GTIN + Authorized 1P Seller + Live In-Stock + Landed Shipping Price`) + Hard Floor `New_Price >= max(Landed_COGS * 1.12, Brand_MAP)`**: Never match unauthorized gray-market liquidators, refurbished listings, out-of-stock bait pages, or low item prices padded with `$90` shipping! Qualify competitor offers on all four factors, match against **total landed price (`Item + Standard Shipping`)**, and enforce a non-negotiable floor of **`max(Landed_COGS * 1.12, Contractual_Brand_MAP)`**—automatically restoring prices to target margin the moment a competing listing goes out of stock (blocking violations with `HTTP 422`);
2. **Zero-Screenshot-Trust Server-Side `Microsoft Web IQ /v3/browse` Grounding + Post-Coupon `Net-Paid` Delta Calculation**: Never trust buyer-uploaded screenshots (`F12` DOM edits take 5 seconds)! Require every price-match claim to pass server-side **`Microsoft Web IQ /v3/browse`** live extraction (`liveCrawlSucceeded == true` + verified `Schema.org/Offer`); compute the price-match refund strictly against the buyer's **post-coupon net amount paid**: **`Price_Match_Delta = max(0, Buyer_Post_Coupon_Net_Paid - Verified_Competitor_Landed_Price)`** (preventing buyers who paid `$850` after a `$150` coupon on a `$1,000` item from claiming a `$80` refund against a `$920` competitor listing, blocking violations with `HTTP 403`);
3. **Immutable `EU Omnibus Directive Art. 6a` 30-Day Rolling Lowest-Price Anchor + `<= 8%` Daily Markdown Velocity Breaker**: Under **`EU Omnibus Directive Art. 6a`** and US `FTC` deceptive-pricing rules, any advertised strikethrough reference price (`"Was $X, Now $Y"`) must equal or be lower than the **lowest price charged in the preceding 30 days (`Rolling_30d_Min_Price`)**; simultaneously cap automated daily markdowns at **`<= 8% per 24 hours`** per SKU to halt bot-vs-bot death spirals (blocking violations with `HTTP 451`).

**Architect's 4-Platform Retail Dynamic Repricing & Price-Match Selection Summary**:
- **Large omnichannel retailers (`100k+ SKUs`) needing cross-SKU price elasticity, KVI pricing & strict `Brand MAP` locks**: Choose **`Competera`** or **`PROS`**;
- **Real-time `14-Digit GTIN` competitor intelligence & server-side `Microsoft Web IQ` price-match verification**: Choose **`Intelligence Node` or `Prisync + Microsoft Web IQ`**;
- **Amazon / Walmart 3P marketplace sellers optimizing `Buy Box` share & raising prices when rivals stock out**: Choose **`Feedvisor`**;
- **D2C brands managing regional/VIP price books & automated 30-day `EU Omnibus` reference-price ledgers**: Choose **`Shopify Plus Catalogs & Price Lists`**.

---

## 2. 🎯 Business & Architect Critical Q&A (The "Why" & Architecture Redlines)

### Q1: How did our repricing bot drop a `$899` flagship TV to `$620` overnight and get our authorized dealer account suspended by the brand manufacturer?
- **Root Cause**: Matching an unauthorized liquidator's bait listing in a bot-vs-bot loop without enforcing the manufacturer's contractual `Brand_MAP` floor.
- **Deterministic Architectural Redline (`HTTP 422 BRAND_MAP_OR_COGS_FLOOR_BREACH_OR_UNAUTHORIZED_GRAY_MATCH`)**:
  1. **4-Factor Offer Gate & `max(COGS*1.12, Brand_MAP)` Lock**: Ignore non-whitelisted or out-of-stock sellers and block any price update below `max(Landed_COGS * 1.12, Brand_MAP)` (`HTTP 422`).

### Q2: How do we stop buyers from submitting `F12`-edited screenshots—or double-dipping by claiming a price match off the pre-coupon list price after already applying a `$150` discount code?
- **Root Cause**: Accepting client-rendered image uploads as proof and calculating refunds from `Gross_List_Price` instead of `Post_Coupon_Net_Paid`.
- **Deterministic Architectural Redline (`HTTP 403 CLIENT_SCREENSHOT_TRUST_WITHOUT_WEBIQ_OR_PRE_COUPON_GROSS_DELTA_VETO`)**:
  1. **Server-Side `Web IQ /v3/browse` Verification & Net-Paid Delta**: Require live server-side crawl verification of the competitor URL and assert `Delta = max(0, Buyer_Net_Paid - Competitor_Landed_Price) > 0` (`HTTP 403`).

### Q3: Why did European regulators fine a retailer for advertising `"Was €200, Black Friday Price €130"` when the item had briefly sold for `€125` two weeks earlier?
- **Root Cause**: Violating **`EU Omnibus Directive Art. 6a`**, which mandates that any promotional strikethrough anchor price must be the lowest price offered within the prior 30 days (`€125`).
- **Deterministic Architectural Redline (`HTTP 451 EU_OMNIBUS_30D_LOWEST_ANCHOR_BREACH_OR_DAILY_DROP_SPIRAL`)**:
  1. **Immutable 30-Day Lowest-Price Ledger & `<=8%` Daily Velocity Cap**: Block any strikethrough reference price exceeding `Rolling_30d_Min_Price` and halt automated markdowns exceeding `8%` per 24h (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Decision Tree + Repricing Plane + Sequence)

### 3.1 4-Platform Retail Dynamic Repricing & Price-Match Selection Decision Tree
```mermaid
flowchart TD
    A[Retail Dynamic Repricing & Price-Match Agent Selection] --> B{Retail Channel, Catalog Scale & Primary Pricing Objective?}
    B -->|Omnichannel Grocery, Electronics & 100k+ SKU Retail<br/>Requires cross-SKU elasticity, KVI rules & Brand MAP locks| C["Competera / PROS<br/>(Deep-Learning Elasticity + Hard Brand MAP Guardrails)"]
    B -->|Real-Time Competitor GTIN Monitoring & Price-Match Claims<br/>Requires 1P seller whitelists & live /v3/browse verification| D["Intelligence Node / Prisync + Microsoft Web IQ<br/>(Authorized 1P GTIN Tracking + Zero-Screenshot Grounding)"]
    B -->|Amazon / Walmart 3P Marketplace Buy-Box Optimization<br/>Requires instant price recovery when competitors stock out| E["Feedvisor<br/>(Real-Time Buy-Box ML + Competitor-OOS Margin Recovery)"]
    B -->|D2C Storefront Multi-Region Price Books & EU Compliance<br/>Requires automated 30-day lowest strikethrough price ledger| F["Shopify Plus Price Lists + Omnibus Ledger<br/>(Regional/VIP Catalogs + 30-Day Rolling Min Anchor)"]
```

### 3.2 End-to-End 4-Factor Offer Filter, `Brand MAP` Floor, `Web IQ` & `EU Omnibus` Control Plane
```mermaid
flowchart LR
    subgraph PriceEvents["Algorithmic Repricing, Price-Match Claim & Promo Display"]
        E1["Auto-Reprice: Rival Undercut / Bot Death Spiral"]
        E2["Price-Match: Buyer F12 Screenshot / Coupon Double-Dip"]
        E3["Promo Banner: Sold at €125 14d Ago, Shows 'Was €200 Now €130'"]
    end

    subgraph ControlPlane["Deterministic Dynamic Pricing & MAP Control Plane"]
        G1["Gate 1: 4-Factor Offer & Brand MAP Floor Gate<br/>Verify 1P InStock + lock >=max(COGS*1.12, MAP) (HTTP 422)"]
        G2["Gate 2: Zero-Screenshot Web IQ & Net-Paid Gate<br/>Live crawl URL + refund from Post_Coupon_Net (HTTP 403)"]
        G3["Gate 3: EU Omnibus 30d Min & <=8% Velocity Gate<br/>Pin strikethrough to 30d low + cap daily drop (HTTP 451)"]
    end

    subgraph MarginResult["Protected Brand MAP, Zero Fake Claims & 100% EU Compliance"]
        M1[0 MAP Violations + 0 F12 Spoof Payouts + -43% Margin Bleed]
    end

    E1 --> G1
    E2 --> G2
    E3 --> G3
    G1 & G2 & G3 -->|HTTP 409/200 Verified Price & Payout| M1
```

### 3.3 Server-Side `Web IQ /v3/browse` Price-Match Verification, Net-Paid Delta & `MAP` Sequence
```mermaid
sequenceDiagram
    autonumber
    participant BUY as Shopper / Repricing Scheduler
    participant G as Dynamic Pricing & MAP Control Plane
    participant WIQ as Microsoft Web IQ (/v3/browse Live Verifier)
    participant Cat as Price Catalog & 30-Day Omnibus Ledger

    BUY->>G: 1. Submit price-match claim or reprice trigger (GTIN-14: 00887276451209, Claimed Rival = $780)
    G->>WIQ: 2. Ignore client screenshot; invoke server-side /v3/browse on whitelisted 1P URL (anti-HTTP 403 F12 spoof)
    WIQ-->>G: 3. Confirm liveCrawlSucceeded=true, exact GTIN-14, New & InStock, Landed_Price = $810
    G->>G: 4. Compare against Buyer_Post_Coupon_Net_Paid ($900 List - $100 Coupon = $800 <= $810) -> reject double-dip (anti-HTTP 403)
    G->>Cat: 5. For catalog reprice: enforce New_Price >= max(COGS*1.12, Brand_MAP $799) (anti-HTTP 422) & 30d Omnibus anchor (anti-HTTP 451 -> HTTP 409)
```

---

## 4. 📊 4-Platform Retail Dynamic Repricing & Price-Match Comparison Matrix

| Evaluation Dimension | `Competera / PROS` | `Intelligence Node / Prisync + Web IQ` | `Feedvisor` | `Shopify Plus Price Lists` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Retail Sweet Spot** | Omnichannel grocery, electronics & `100k+ SKU` catalogs | Live competitor `GTIN` tracking & price-match verification | Amazon / Walmart 3P marketplace `Buy Box` share | D2C multi-currency price books & EU promo compliance |
| **`Brand MAP` & `COGS` Hard Floors** | **Best-in-Class** (multi-constraint margin, MAP & ending rules) | **Very Strong** (automated `MAP` violation monitoring & filters) | **Very Strong** (hard SKU floor/ceiling boundaries) | Rule-based catalog floors & discount caps |
| **Zero-Screenshot Price-Match Proof** | Batch/near-real-time elasticity focus | **Best-in-Class** (exact `GTIN` feed paired with `Web IQ /v3/browse`) | Marketplace repricing focus | Integrates with `Web IQ` control plane via API |
| **`EU Omnibus` 30-Day Lowest Anchor** | **Very Strong** (auditable historical price ledger & promo checks) | Tracks historical competitor & own price time series | Dynamic non-strikethrough marketplace pricing | **Very Strong** (tracks 30-day rolling low `Compare-at-Price`) |
| **Official Reference Pricing (`official_list_price`)** | Annual revenue-band enterprise subscription | Per-SKU monitoring tier + `Web IQ` browse calls | Base SaaS fee + % of managed marketplace GMV | Bundled in `Shopify Plus` (`$2,300+/mo`) |

---

## 5. 🧪 4-Factor `MAP` Floor, `Web IQ` Net-Delta & `EU Omnibus` Evaluation (7-Card Summary)

> **Provenance Metadata**: Metrics below are produced by the deterministic evaluator `evaluate_dynamic_pricing_990th_svg_policy` in `lab/webiq_commerce_demo.py` (modeling a `$510,000/quarter` exposure pool across `Brand MAP` breach penalties / gray-market death spirals, `F12` screenshot fraud / pre-coupon double-dip refunds, and `EU Omnibus Art. 6a` false-strikethrough fines; `provenance: "synthetic"`, `independently_reproduced: false`; platform pricing labeled `official_list_price`).

| Card ID | 7-Card Module | Key Quantitative Finding & Deterministic Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$510,000` quarterly `MAP` breach, `F12` screenshot fraud, and `EU Omnibus` fine pool, enabling the 4-Factor `MAP` Floor + Zero-Screenshot `Web IQ` + 30-Day Omnibus Ledger reduces net cost to `$290,700`, **saving `$219,300/quarter` (`-43.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks repricing below `max(COGS*1.12, Brand_MAP)` or matching gray/OOS sellers (`HTTP 422`), vetoes client screenshots or pre-coupon delta math (`HTTP 403`), and halts `>30d-min` strikethroughs or `>8%` daily drops (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (`Brand MAP / COGS*1.12` floor breach or unauthorized/OOS match), `HTTP 403` (client screenshot trust without `Web IQ` or pre-coupon gross delta refund), `HTTP 451` (`EU Omnibus Art. 6a` 30-day lowest anchor breach or `>8%` daily drop spiral), and `HTTP 409` (990th SVG, 440th sandbox & 240th Pillar-3 guide triple milestone confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Displays the `DynamicPricing990thSvgPolicyInput` contract and pricing validator. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | Across 100 `$0.01` bot undercuts, `F12`-edited screenshots, and pre-holiday price hikes, `MAP` breaches and spoofed payouts remain `0.0%`. |
| **Card 6** | `6/7 · LATENCY` | `Brand MAP` floor lookup, net-paid delta calculation, and 30-day rolling-min check execute in P95 `< 0.5ms`. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: Consumer electronics, appliances, omnichannel retail, and Price-Match Guarantees; **Not for**: Fixed-tariff regulated utilities. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Qualify competitor offers on 4 factors (`14-Digit GTIN + Authorized 1P + In-Stock + Landed Shipping`) and lock `New_Price >= max(Landed_COGS * 1.12, Brand_MAP)`**: Prevent algorithmic death spirals and manufacturer dealer termination (preventing `HTTP 422`).
- [ ] **Ban client-screenshot trust in Price-Match Guarantees; require server-side `Microsoft Web IQ /v3/browse` verification and calculate deltas from `Post_Coupon_Net_Paid`**: Eliminate `F12` DOM spoofing and coupon double-dipping (preventing `HTTP 403`).
- [ ] **Anchor all promotional strikethrough prices to an immutable `30-Day Rolling Minimum Price Ledger` (`EU Omnibus Art. 6a`) and cap daily automated drops at `<= 8%`**: Eliminate deceptive-pricing regulatory fines (preventing `HTTP 451`).
