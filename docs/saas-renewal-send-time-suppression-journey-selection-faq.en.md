# SaaS renewal journeys: suppressing stale offers after renewal or opt-out

**Language**: English | [中文](saas-renewal-send-time-suppression-journey-selection-faq.md)  
**Shift**: December21,2026 · Round23  
[H5](../reports/2026-12-21-commerce-selection/renewal-journeys/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/renewal-journeys/index.en.html)

## ① 📌 Conclusions

**Entering a churn-risk segment does not establish future send eligibility.** Recheck target subscription/period/Billing facts, approved offers, consent and actual exit/queue behavior. Journeys do not directly authorize subscription changes or discounts.

| Platform | Fit | Gate |
|---|---|---|
| Customer Insights Journeys | Dataverse/Customer Insights | Entry exclusion versus runtime exit/contact-point pre-send consent |
| Braze Canvas | Events/channels/context matching | Exception/Delay/triggered steps and matching target subscription |
| MC Engagement Journey Builder | Salesforce/Data360 | Entry snapshot versus evaluated data; segment refresh not automatic exit |

No actual segments/messages/journeys/offers/subscription changes. Retention/conversion/latency/fees `not_measured`.

## ② 🎯 Q&A

### Q1: Do entry exclusion or setting End date to now stop all existing offers?

No. Microsoft distinguishes entry exclusion from runtime segment/event exits. End date stops new entrants while existing customers continue. Stop is different, and already sent emails can still deliver/open with later analytics changes.[S1]

Salesforce Trailhead similarly says existing journey members are not automatically removed by segment refresh. Journey Data is entry-time state; Contact Data is the evaluated data-extension value, still subject to upstream lag.[S2]

Renewal truth must match the target subscription/period. Any purchase does not renew every subscription. Test queue/cancellation contracts rather than promise asynchronous events retract delivered mail.

### Q2: Are all exits immediate? Are exit counts successful retention?

No. Microsoft documents event/segment exits; Salesforce removes matching contacts when leaving wait activities.[S1][S3]

Braze exception events immediately mark exit, but Delay completes before full exit with no subsequent advancement. Time-relative filters/triggered windows have different behavior.[S4] Distinguish durable completion events from “within the last hour” conditions that expire while waiting.

Braze conversions can count after exit while the conversion window remains open.[S4] Reconcile actual renewals/discounts/refunds per subscription, not treat exit/click/goal metrics as incremental retention or net cash.

### Q3: Does Customer Insights MCP authorize every segment, consent change and offer?

No. get_customer_segments returns Data segments only; no tool returns Journeys segment membership. check_consent evaluates a contact point/channel/purpose/topic, not consent updates.[S5]

create_journey is the server's only write tool and **not idempotent**: repeat calls create duplicate journeys. Confirm unknown results in authorized original systems before retrying. validate_email validates existing content without modifying it; it does not approve offers or prove sending.[S5]

Journeys stores consent per contact point, not Contact record, and checks purpose/topic/model before sending. Technical Will send is not a legal recommendation or discount permission.[S6] Churn predictions identify candidates; approved offer scope, current Billing and customer acceptance remain separate.

## ③ 🧭 Architecture

Select the data/channel ecosystem, then test runtime exits/sending.

```mermaid
flowchart TD
    A["SaaS renewal retention"] --> B{"Existing platform"}
    B --> C["Customer Insights Journeys"]
    B --> R["Braze Canvas"]
    B --> S["MC Engagement"]
    C --> V["Target subscription/period/Billing/offer"]
    R --> V
    S --> V
    V --> P["Current consent/purpose/frequency/eligibility"]
    P --> G{"Still eligible?"}
    G -->|Yes| M["Approved scoped proposal"]
    G -->|No/unknown| E["Explicit suppression/exit/review"]
```

Marketing snapshots are not financial truth.

```mermaid
flowchart LR
    Billing["Subscription/renewal/funds authority"] --> Events["Reliable target-period events"]
    CDP["CDP/prediction candidates"] --> Journey["Journey/waits/exits"]
    Events --> Journey
    Consent["Current contact-point consent/purpose"] --> Gate["Send/offer eligibility"]
    Journey --> Gate
    Offers["Approved catalog/budget/expiry"] --> Gate
    Gate --> Send["Actual send/cancel contract"]
    Send --> Customer["Customer acceptance"]
    Customer --> Quote["Current quote/contract"]
    Quote --> Billing
```

Old journey intent is not authority after renewal or opt-out.

```mermaid
sequenceDiagram
    participant Agent
    participant Journey
    participant Billing
    participant Consent
    participant Customer
    Agent->>Journey: Scoped approved candidate
    Journey->>Billing: Current target subscription/period
    Journey->>Consent: Current channel/purpose/topic
    alt Renewed or ineligible or unknown
        Journey->>Journey: Supported suppression/exit with reason
    else Eligible and approved offer
        Journey-->>Customer: Scoped proposal
        Customer->>Billing: Accept current renewal quote
        Billing-->>Journey: Original subscription/funds event
        Journey->>Journey: Match correct instance and exit
    end
```

## ④ 📊 Selection matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Customer Insights | Dataverse/CRM/journeys | Billing events/purposes/topics/exits/MCP | Exclude not exit/end not stop/Data versus Journeys tools | License/interactions/data/connectors/offers/operations |
| Braze | Event/channels/context | Entry-exit properties/steps/subscription | Marked versus full exit/queued steps/conversion windows | Users/messages/data/operations contracts |
| MC Engagement | Salesforce/Data360 | Extensions/evaluated data/waits/suppression | Segment removal not exit; current extension not zero-lag Billing | Contacts/messages/platform/data/integration |
| Shared business control | Multi-platform authority | Reliable events/instance keys/eligibility/consent | Cannot atomically retract every delivered message; failures visible | Engineering/state/reconciliation/recovery |

Actual purpose/models/requirements need organization review. Do not have the model relabel offers transactional/disabled to bypass consent.

## ⑤ 🧪 Retention plan, TCO and seven cards

```text
Plan:renewed/other subscription/queued after opt-out/stale snapshot
     /relative delay filters/reentry/unknown create result/expired offer
Instance key=business account+target subscription+renewal period+journey version
Blanket No re-entry must not permanently block later valid renewal periods
TCO=CDP/journey/messages+Billing/consent/offers+state/data updates
   +experiments/attribution/refund-discount reconciliation+support
Incremental retention/net revenue/wrong outreach/p95/fees:not_measured
```

Define actual renewal/net-cash-or-net-ARR and comparison windows before measuring. Current consent/create success is not permanent eligibility or retention. Suppress unverifiable promotional eligibility under approved policy with explicit reasons; non-promotional statutory/service notices follow their own policy.

[H5](../reports/2026-12-21-commerce-selection/renewal-journeys/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/renewal-journeys/index.en.html) cover snapshots, End date and non-idempotent creates. Readiness, not outcome benchmarks.

**Daily watch**: Current MCP scope/non-idempotent writing, Braze context/exit windows and Salesforce's live Help definition were verified. Tool access does not confer send/offer/consent-change authority. No same-day launch or retention measurement claimed.

## ⑥ 🛠️ Launch checklist

- [ ] Bind target subscription/period/current Billing authority.
- [ ] Entry predictions identify candidates, not permanent eligibility.
- [ ] Match completion events to the correct instance.
- [ ] Evaluate actual point/channel/purpose/topic consent.
- [ ] Models do not reclassify purpose/enforcement.
- [ ] Test exclude/exit/End date/Stop distinctly.
- [ ] Test Delay/trigger/wait/relative-window semantics.
- [ ] Disclose actual queue/cancel/residual-delivery behavior.
- [ ] Deduplicate period instances while allowing valid future cycles.
- [ ] Grant Data/Journeys/read/write MCP scopes separately.
- [ ] Reconcile unknown creates before duplicates.
- [ ] Email validation/Will send is not business/legal approval.
- [ ] Approve offers/budgets/expiry and customer Billing acceptance separately.
- [ ] Authorize actual customer/message/journey/offer trials separately.

**Official sources, accessed December22 BJT**

- [S1 Journey ends/exits](https://learn.microsoft.com/dynamics365/customer-insights/journeys/journey-end)
- [S2 Salesforce data semantics](https://trailhead.salesforce.com/content/learn/modules/data-clouddriven-interactions-in-marketing-cloud/integrate-data-cloud-and-marketing-cloud)
- [S3 Salesforce exit](https://help.salesforce.com/s/articleView?id=mktg.mc_jb_define_exit_criteria.htm&type=5), read live.
- [S4 Braze exit](https://www.braze.com/docs/user_guide/messaging/canvas/create_a_canvas/exit_criteria)
- [S5 MCP tools](https://learn.microsoft.com/dynamics365/customer-insights/journeys/mcp-server-tools-reference)
- [S6 Consent/send checks](https://learn.microsoft.com/dynamics365/customer-insights/journeys/real-time-marketing-email-text-consent)
- [S7 Matching event context](https://www.braze.com/docs/user_guide/messaging/canvas/ideas_and_strategies/matching_entry_and_exit_criteria)

AI-assisted research, no actual customers/marketing/finance or invented service icons.
