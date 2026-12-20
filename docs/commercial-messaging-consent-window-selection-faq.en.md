# Commercial messaging agents: consent, service windows and channel billing

**Language**: English | [中文](commercial-messaging-consent-window-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round 14  
[Nightly catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Seven cards](../reports/2026-12-20-commerce-selection/messaging-consent/index.en.html)  
**Evidence**: Official sources and `synthetic` cases; actual sends, conversion, costs and latency are `not_measured`.

## ① 📌 Selection conclusions

**Channel permission, consent/policy and cost are separate gates.** A WhatsApp window neither authorizes marketing nor makes every message free; CRM Will send is not legal/company approval.

- **Customer Insights – Journeys**: Govern contact points, purposes/topics and enforcement models; defaults are not legal advice.[S1]
- **Twilio/third-party AI**: Verify windows, templates, current Meta charges and BSP/model cost, not outdated free-message descriptions.[S2][S3]
- **Meta Business Agent**: Current pricing gives it a distinct category, not third-party Service pricing.[S3]
- **Marketing Cloud Next**: CRM Email Opt Out is not automatically the dedicated consent layer; verify synchronization/version.[S4]

**Capability/pricing watch**: Current Meta docs reflect **October 1, 2026** updates and a separate native-agent token rate. Twilio concepts still describe older Utility exemptions. Record the difference and verify current account/rate-card terms rather than assume zero.

## ② 🎯 Business and architect Q&A

### Q1: Does a SaaS subscription authorize every retention message?

No. Separate purchase, service, marketing and tracking purposes by channel. Dynamics consent is contact-point based, not merely a Contact record.[S1]

Purpose/topic and configured enforcement determine technical sends. Nonrestrictive/Disabled is not proof of required permission; agents cannot change policy for conversion. Avoid blindly applying marketing opt-out to required transaction notices; review applicable boundaries.

### Q2: What does the 24-hour WhatsApp window establish?

It starts/resets with the last platform-recorded inbound user message. Non-template responses are allowed inside; outside requires applicable templates.[S2][S3] Outbound messages or a user's claim do not replace platform timestamps.

It is not a cost guarantee. Current Meta categories separate Marketing, Utility, Authentication, Service and Meta Business Agent. Mixed promotion cannot be relabeled Utility to save fees. Approved templates do not establish consent or budget authority.

### Q3: How compare native Meta AI, third-party AI and CRM cost?

Meta Business Agent currently lists **$2/M input+output tokens**, excluding cache-token charges, for that native category.[S3] Third-party/human responses use different Service paths plus their own model/BSP/CRM costs. Do not attach this rate to all Foundry/WhatsApp bots.

Billing depends on actual Messaging account, category/market and applicable tiers or pricing mechanisms.[S3] Use delivered messages and account/category identifiers; attempts, phone number or user language are not one billing denominator.

Salesforce indexed guidance describes a dedicated consent layer without automatic standard Opt Out sync.[S4] Cross-system governance belongs in integration TCO.

## ③ 🧭 Visual architecture

Check purpose, consent, window and budget separately.

```mermaid
flowchart TD
    A["Message proposal"] --> B["Purpose/contact-point consent"]
    B --> C{"Company/channel permission?"}
    C -->|No/unknown| D["Do not send; gather facts/human"]
    C -->|Yes| E{"Inside WhatsApp window?"}
    E -->|No| F["Applicable approved template"]
    E -->|Yes| G["Supported non-template/template path"]
    F --> H["Current category/account/budget"]
    G --> H
    H --> I["Send and delivered/billing readback"]
```

Models do not own consent policy or channel qualification.

```mermaid
flowchart LR
    U["User intent/event"] --> A["Draft and purpose proposal"]
    A --> P["CRM consent/company policy"]
    P --> W["Window/template/account support"]
    W --> B["Category and cost budget"]
    B --> S["Channel/BSP send"]
    S --> D["Delivered and billing ledger"]
    D --> C["Auditable preferences/CRM state"]
```

Revalidate before sending, not old session permission.

```mermaid
sequenceDiagram
    participant Agent
    participant Consent
    participant Channel
    participant Sender
    participant Ledger
    Agent->>Consent: Purpose, contact-point reference and version
    Consent-->>Agent: Current permission or reject/unknown
    Agent->>Channel: Window/template/category checks
    Channel-->>Sender: Approved scope
    Sender->>Consent: Final pre-send check
    alt Consent/scope changed
        Sender-->>Agent: Block/human
    else Conditions satisfied
        Sender->>Channel: Bounded send
        Channel-->>Ledger: Actual delivered/billing identifiers
    end
```

## ④ 📊 Selection matrix

| Path | Fit | Integration effort | Consent/control boundary | Ecosystem | Billing / TCO |
|---|---|---|---|---|---|
| Customer Insights/Copilot | Enterprise lifecycle/staff | Licensing/contact points/flows | Purpose/topic/enforcement; not legal defaults | Supported email/SMS/custom/connectors | License + send + models/review, unmeasured |
| Twilio/custom agent | Multilingual service/marketing | BSP/templates/models/CRM | Window, template, consent and current Meta policy | Actual account/sender access | BSP + Meta + models/operations; unknown is not zero |
| Meta Business Agent | Native Meta service | Account/channel/business integration | Distinct category; not purchase/refund authority | Actual platform/account support | Official $2/M input+output tokens, not every bot |
| Marketing Cloud Next | Existing Salesforce marketing | Consent/CRM/channel sync | Standard Opt Out is not automatic consent sync | Configured product/version | License/channel/actions/operations, unmeasured |
| Foundry/custom code | Cross-system control | Highest; policy/states/ledgers | Drafting only; business services govern permission/cost | Configured CRM/BSP/channel APIs | Models/tools/channel/review, unmeasured |

Technical Will send and template approval do not replace company/legal review.

## ⑤ 🧪 Cost and seven cards

**Synthetic**: One delivered Meta Business Agent message with **20,000 input+output tokens** at $2/M gives **$0.04** for that category. Not observed tokens, an invoice or third-party AI cost; verify cache/category/account/contract rules.

One message incurs one Meta category charge. The native category includes its AI processing and delivery; do not add a Service charge or count the same native tokens again. Verify separate BSP, additional-model or other-service charges contractually.

```text
Message TCO = current channel-category fees + BSP/CRM + own model/orchestration
            + consent/template governance + review/failures
Track delivered, category, market, account and bill separately
Permission, marketing conversion and cost have separate acceptance
Missing real data: not_measured; an open window is not zero cost
```

The [seven cards](../reports/2026-12-20-commerce-selection/messaging-consent/index.en.html) seal the illustration and distinguish gates. No messages sent or CRM contacts read.

## ⑥ 🛠️ Launch checklist

- [ ] Separate purchase/service/marketing/tracking purpose.
- [ ] Use governed contact-point/purpose/topic consent.
- [ ] Technical sends differ from legal/company permission.
- [ ] Agents cannot change enforcement, opt-out or budgets.
- [ ] Use platform inbound timestamps.
- [ ] Revalidate templates/categories/account access.
- [ ] Never assume old exemptions or windows mean zero fees.
- [ ] Separate native Meta and third-party/BSP costs.
- [ ] Verify CRM/marketing consent synchronization.
- [ ] Include preferences, failures, delivered and bills in TCO.

**Official sources, retrieved December 21, 2026 BJT**

- [S1 Dynamics consent](https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/real-time-marketing-email-text-consent), updated October 13.
- [S2 Twilio concepts](https://www.twilio.com/docs/whatsapp/key-concepts), updated December 1; some fee descriptions differ from current Meta.
- [S3 Meta pricing](https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing.md/), October 1 updates; future cards are not current rates.
- [S4 Salesforce consent sync](https://help.salesforce.com/s/articleView?id=005386642&language=en_US&type=1), indexed official excerpt; direct Loading.

AI-assisted research; verify actual consent, policies, costs and applicable law.
