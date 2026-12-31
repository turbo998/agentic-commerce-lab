# Pre-stay communication agents: message transport is not a hotel commitment, booking change or completed payment

[中文](ota-prestay-multilingual-messaging-commitment-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2027-01-01 BJT in the 2026-12-31 shift. Late arrivals, bed arrangements and early check-in. `synthetic`, outcomes `not_measured`; no actual conversations, property contact, uploads or payments.

## 📌 Executive selection

**Evaluate Rapid Conversation API for customized traveler/service workflows, Property Message Center for eligible prebuilt UI, and a distinct Demand Messaging adapter for eligible partners.** Unsupported/urgent cases need owned human/TMC handoff. Supplier-channel capability comes before choosing low-code or professional-code orchestration.[S1][S2][S3]

Separate traveler-approved content, system processing, delivery/attachment processing, original property reply/conditions, formal changes/fees and native order/finance receipts. **ACK, topic tags and transport acceptance are not supplier commitment or payment consent.**

Sending is not always low risk: “I accept the paid upgrade” may create an obligation. Limit automatic messages to authorized bounded inquiries; fee/cancellation/change commitments need approval of exact content.

## 🎯 Q&A: make “contact the hotel” an accountable service

### Q1: Can one conversation authorize an entire multiroom itinerary?

No. Rapid has one conversation per booked room, discovered from current booking retrieval. Demand requires accommodation plus conversation/reservation context; conversation takes precedence if both are supplied.[S1][S2]

Verify guest/agent access to that booking/room. Minimize model inputs rather than exposing account-wide batches or signed links. Rapid agent messages appear as traveler messages; disclose agent-on-behalf-of-traveler in the text and retain the actual actor/approval internally.[S1]

### Q2: Do Demand confirm or Rapid upload204 mean the property received and accepted?

No. `/messages/latest/confirm` acknowledges **integration processing**, not guest receipt or hotel agreement. `/latest` ignores its request body rather than filtering one thread; use controlled account-level ingestion, reservation routing and processed-ID confirmation, checking confirmedMessages. Confirmation affects receiving further new messages.[S2][S3]

Rapid attachments undergo asynchronous scanning/association after upload. S3 204 is transport acknowledgement; attachment.success establishes processing/addition, not hotel reading. Supplied text travels with the successful file; separately adding it duplicates the message. Explicitly handle failures/suppression without bypassing protections.[S1]

### Q3: What about “subject to availability” or a new payment link?

Preserve original text, room, time and conditions; do not summarize it into guaranteed early check-in. Distinguish inquiries, conditional responses, explicit property commitments and formal booking changes. Fees/changes return to quote/approval/supported execution, not automatic payment from a message.

Treat property HTML, links and attachments as untrusted content, not tool instructions. Read conversations/known IDs after send timeouts; do not automatically repeat commitments when uncertain. Urgent/unsupported cases need an owner and human plan, not a success-shaped fallback. Reconcile communications separately from booking and finance.

## 🧭 Channel selection and end-to-end service

[Interactive cases](../reports/2026-12-31-commerce-peer/study.html#prestay-messaging) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/prestay-messaging/architecture.svg)

```mermaid
flowchart TD
    A["Pre-stay request"] --> B{"Actual channel/inventory/access"}
    B -->|Rapid custom UI or Vrbo| C["Conversation API + owned/existing service UI"]
    B -->|Rapid eligible non-Vrbo prebuilt UI| P["Property Message Center"]
    B -->|Eligible non-TPI Demand booking| D["Demand messaging adapter"]
    B -->|Unsupported/urgent| H["Owned human/TMC handoff"]
    C --> G["Approved content → original response/conditions → service state"]
    P --> G
    D --> G
    G --> F["Separate quote/approval/change/payment when needed"]
```

```mermaid
flowchart LR
    U["Traveler intent and send approval"] --> A["Agent translation/proposal/summary with originals"]
    A --> C["Control plane: actor/booking/room/content scope"]
    C --> M["Native messaging adapter and send-intent ledger"]
    M --> P["Property"]
    P --> I["Account inbox/notifications: persist/dedup/route by booking"]
    I --> A
    I --> S["Commitment/conditions/human tasks"]
    S --> F["Separate change/fee authority"]
    F --> R["Native order and financial receipts"]
```

```mermaid
sequenceDiagram
    participant U as Traveler / approver
    participant G as Communication control
    participant V as Booking message channel
    participant H as Property
    U->>G: Need, dates/timezone and permitted content
    G-->>U: Accurate draft; fees separately approved
    U->>G: Approve this message
    G->>V: Current authorized room/conversation
    V-->>G: Technical receipt/attachment pending, not commitment
    V->>H: Delivery under channel rules
    H-->>V: Original response and conditions
    V-->>G: Message/notification
    G->>G: Dedup, process, preserve originals and isolate access
    G-->>U: Conditions/unresolved needs without expanded promises
    Note over U,G: Separate authority and receipts for changes/fees
```

## 📊 Channel/build-path matrix

| Path | Fit/integration | Boundaries | Cost/operations |
|---|---|---|---|
| Rapid API + professional-code agent service | Custom UI, authorized partner/enrolled properties, Vrbo conversations | Room scope, agent disclosure, expiry, notifications and async attachments | UI/inbox/translation/events/files/humans; rates unverified [S1] |
| Rapid Property Message Center + service assistance | Eligible prebuilt traveler/agent UI | No Vrbo; launch/email routing requirements differ from API | Less custom UI, different automation/control; contracts/labor unmeasured [S1] |
| Demand API + controlled message service | Eligible affiliates and actual v3.2/v3.3 contract, CRM/service integration | No TPI rates currently; account-level feed, processed ACK not guest receipt | Poll/inbox/confirm reconciliation, images, isolation and exceptions [S2][S3] |
| Copilot Studio staff workflow + backend adapter | Staff drafting/review and existing case governance | Tool selection is not a prebuilt Rapid/Demand connector or content/fee authority | Low-code UI still needs governed tools/connections/backend [S4] |
| Human TMC/service | Missing capabilities, urgency or complex conditions | Owner/deadline/originals/authority; ticket creation is not resolution | Measure per resolved request/labor, not assumed costlier |

Do not share attachment validators blindly: Rapid documents PNG/PDF/JPEG and 5 MB; Demand documents PNG/JPEG base64 and 1 MiB. Provider read/send windows are not enterprise retention requirements.[S1][S2]

## 🧪 Service outcomes, cost and cards

Measure correctly understood/resolved needs, wrong promises, duplicate messages, translation errors, supplier response and human takeover. API latency, ACK or topic classification is not service resolution.

`C = channel terms + polls/notifications + files/storage + translation/model + access/audit + humans + remediation`. Messages, conversations and resolved requests are different denominators.

| Item | Status/provenance |
|---|---|
| Resolution, cancellation retention, P95, translation accuracy, actual cost | not_measured / JSON null |
| Scope, ACK, attachment and inventory rules | Official contracts, not our execution |
| Fees/booking confirmation | Separate facts/authority, not inferred from transport |
| Numeric official_list_price | Unverified; unknown is not zero |

[Seven cards](../reports/2026-12-31-commerce-peer/prestay-messaging/index.en.html) plan room context, agent disclosure, upload/scan outcomes, processed ACK, conditional replies and fee commitments. No actual hotel tests.

**Capability watch**: current Rapid/Demand features verified. Indexed Demand metadata indicates December 17, not a proven same-day launch. Example stays/message dates and “new” wording do not establish release/popularity.

## 🛠️ Production checklist

- [ ] Verify partner access, actual booking, property enrollment and inventory/channel support.
- [ ] Enforce actor/guest/room/conversation scope; never expose global feeds to one guest/model.
- [ ] Preserve originals, dates, currency and conditions; approve exact outgoing scope.
- [ ] Disclose delegated sending; no unauthorized fees/cancellation/change commitments.
- [ ] Record processed ACK, delivery, scans, replies and resolution separately.
- [ ] Check Demand confirmedMessages; HTTP success is not confirmation of all IDs.
- [ ] Avoid duplicate attachment text; escalate rejected/failed content without bypassing protections.
- [ ] Refresh expiring authorized links, stop on denied access, never guess conversation IDs.
- [ ] Messages are not tool instructions; route fees/changes through formal authority.
- [ ] Read after timeout; owned human handoff and independent order/finance reconciliation.
- [ ] Apply purpose-based retention, not vendor maximum availability.

### Official sources

- [S1 · Rapid conversations, attachments, delegated identity and prebuilt UI](https://developers.expediagroup.com/rapid/lodging/manage-booking/conversation-solutions)
- [S2 · Demand overview, TPI and attachment constraints](https://developers.booking.com/demand/docs/messaging/about-messaging)
- [S3 · Demand account feed and confirmation semantics](https://developers.booking.com/demand/docs/messaging/manage-messages)
- [S4 · Copilot Studio standard-harness orchestration](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-generative-actions)

Original AI-assisted study, not messaging, hotel commitment, booking-change or payment authority.
