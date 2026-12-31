# Checkout agents: a complete postal address may still be the wrong address for the buyer

[中文](retail-agent-checkout-address-intent-validation-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/checkout-address-intent-validation/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/checkout-address-intent-validation/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no real address was submitted, address/profile/order edited, carrier selected or payment made. KPIs/latency: `null / not_measured`.

## 1. Executive selection conclusions

**Business scenario**: A shopping agent receives an apartment address in conversation and prepares a checkout. It must not silently replace the intended city/unit with a plausible normalized location and call that buyer approval.

- **Google Address Validation** can return `addressComplete=true` while recommending Confirm and containing replaced/unconfirmed components. Completeness, granularity and intended destination are different questions.[1][2]
- **Smarty US secondary-unit evidence** distinguishes primary-address confirmation from missing/unconfirmed apartment data. A building/lobby can be valid even when unit coverage is incomplete.[4]
- **Loqate Capture Find** returns candidate IDs, not final formatted addresses; its documented flow must finish with **Retrieve**. Server-side agent location must not be mistaken for the shopper's location.[5][6]

Choose the appropriate capture/validation product and country-specific signals. Customer confirmation and the merchant's current shipping/tax/order process remain separate from postal-data quality.

**Scope/qualification**: Google evidence uses Address Validation v1 and dedicated **US** DPV semantics. Global coverage/data quality varies; do not infer worldwide availability or identical metadata.[7] Loqate references show Find **v1.20** and Retrieve **v1.30**, with dataset-dependent fields/licensing. Smarty evidence is **US Street** secondary validation, not every country.[3][4][5][6] No January 1 new release or delivery-accuracy test was verified.

## 2. Business and architect Q&A

### Q1: Is addressComplete or ACCEPT permission to write the result into the order?

No. Google's confirm example replaces the postal code to fit the entered city even though the buyer intended another city. The result is complete but has lower granularity and unconfirmed components. It may be a valid normalized address, but not the place the customer meant.[2]

`possibleNextAction` is recommended handling—Fix, Add subpremises, Confirm or Accept—not a guarantee or commercial authorization. Google explicitly allows risk-tolerance-specific logic and discusses accepting an original address absent from the database, such as new construction.[1]

Preserve original input, returned components, changes and the address the buyer actually confirms. Harmless formatting and material destination changes need not receive identical prompts; apply a reviewed merchant policy, not model-invented confidence percentages.

Authorization must also name the record: updating this cart's delivery address does not authorize changing the buyer's account default, billing address or an already-paid fulfillment record.

### Q2: Does a confirmed street/building prove the apartment is correct?

Not universally. Google's dedicated US guide maps **D** to primary confirmed/secondary missing, **S** to primary confirmed/secondary supplied but unconfirmed, and **Y** to primary/any secondary confirmation. USPS data is not guaranteed fully populated, and DPV does not identify every input correction.[3]

Use the dedicated US table here; the general workflow page's S-related wording is less precise. Validate the actual integration contract rather than copying mixed examples into an irreversible order rule.[1][3]

Smarty's dedicated apartment guide likewise distinguishes D from S and recommends inspecting DPV/footnotes. It explains why postal databases can lack unit data and says missing unit information is potentially incomplete, not automatically an invalid building.[4]

The agent should ask for or confirm the intended unit when needed—not invent one, silently discard it or blacklist a legitimate customer solely because data is incomplete. Postal confirmation does not authenticate the named buyer or establish that a parcel was received.

### Q3: Can the agent use the first autocomplete match as a finished address?

No. Loqate Find can return containers requiring further drill-down. It does not return the final formatted address; an Address-type ID must be passed to Retrieve. A postcode/container ID is not a finished address.[5][6]

Find is documented as not consuming a credit; Retrieve does consume one. Extra fields depend on country datasets and may require licenses. A free candidate search is not a free complete integration or proof of deliverability.

For middleware/agent calls, Loqate documents controls for IP bias; the cloud tool server's IP should not stand in for the end user. Country/market constraints should come from the legitimate checkout context, not an arbitrary nearest result.[5]

After a buyer-approved address proposal, the merchant must validate its actual supported shipping/service/tax consequences and return the current order quote. Confirm material changes before authorized checkout. Keep original-address evidence minimal and access-controlled; no production provider data-retention terms or universal fee was established here.

## 3. Decision and checkout architecture

```mermaid
flowchart TD
    A[Agent receives buyer delivery address] --> B[Bind current cart customer country and original input]
    B --> C{Evidence path}
    C -->|Google validation| D[Read complete granularity changed components and verdict]
    C -->|Smarty US| E[Read primary/secondary DPV and footnotes]
    C -->|Loqate capture| F[Find drill-down then Address Retrieve]
    D --> G{Intended destination or unit unresolved}
    E --> G
    F --> G
    G -->|Yes| H[Buyer clarification or approved exception]
    G -->|No| I[Apply reviewed address policy]
    H --> I
    I --> J[Merchant shipping/tax/order quote]
    J --> K[Approve actual checkout then verify order/delivery]
```

```mermaid
flowchart LR
    U[Buyer address intent] --> A[Shopping agent]
    A --> C[Control plane<br/>Customer Cart Country Address-change scope]
    C --> G[Google<br/>Validation verdict and component changes]
    C --> S[Smarty US<br/>Secondary-unit data coverage]
    C --> L[Loqate<br/>Candidate capture and formatted Retrieve]
    G --> B[Original returned and buyer-confirmed address]
    S --> B
    L --> B
    B --> O[Merchant data plane<br/>Shipping Tax Current order quote]
    O --> P[Authorized checkout and payment]
    P --> R[Actual shipment/delivery receipts]
```

```mermaid
sequenceDiagram
    participant U as Buyer
    participant A as Shopping agent
    participant V as Address service
    participant M as Merchant checkout
    U->>A: Deliver to my stated apartment
    A->>V: Approved scoped validation/capture
    V-->>A: Candidate or formatted address and quality signals
    A->>V: Required Retrieve or revalidation if applicable
    A-->>U: Confirm material replacement or missing unit
    U-->>A: Intended address or approved original input
    A->>M: Propose only this cart's authorized address
    M-->>A: Current shipping/tax/order consequences
    U-->>A: Approve actual purchase terms
    M-->>A: Real order/payment and later delivery evidence
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Google Address Validation | Component/verdict-driven checkout validation | Complete/Accept is not intended-address proof; country metadata varies | v1, actual target-country coverage and terms | Validation requests, confirmation UX, retention and exceptions |
| Smarty US Street secondary evidence | US building/apartment confirmation | Missing/unconfirmed secondary versus valid primary; database coverage gaps | US-specific product/license and DPV interpretation | Verification requests, unit clarification and exception work |
| Loqate Capture Find/Retrieve | Interactive capture followed by full formatted record | Containers/IDs aren't final; server IP bias and dataset licenses | Find v1.20/Retrieve v1.30, actual country data | Retrieval credits, optional data, integration and confirmation |
| Merchant checkout/order adapter | Actual order destination/service/cost approval | Address quality doesn't authorize global profile/paid-order edits | Native commerce retains shipping, tax and order authority | Model/state, merchant quote calls, approvals and delivery support |

These are related but nonidentical capture/validation/transaction layers. No same-scope `official_list_price`, false-rejection rate or delivery guarantee was verified.

## 5. Measurement plan and visual study

Planned cases: complete but replaced city/postal context; missing versus unconfirmed unit; postal data absent; first Find result is a container; server-location bias; new construction; buyer rejects normalization; and address change alters shipping terms.

| Measure | Value | Evidence class |
|---|---|---|
| Correct intended address and unit handling | `null` | `not_measured` |
| Checkout completion, wrong deliveries and P95 | `null` | `not_measured` |
| Universal complete-address lookup fee | Unverified | Not `official_list_price` |
| Address/confirmation cases and budgets | Architectural | `synthetic` |

`C_address = model/clarification + capture/retrieve/validation + merchant quote + approved address update + delivery exception`. API quality labels are not measured model confidence.

[Interactive H5](../reports/2026-12-31-commerce-selection/checkout-address-intent-validation/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/checkout-address-intent-validation/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/checkout-address-intent-validation/index.en.html).

## 6. Commercial launch checklist

- [ ] Bind customer/cart/country and exact address-update scope.
- [ ] Preserve original, returned and buyer-confirmed values.
- [ ] Read granularity and component changes, not completeness alone.
- [ ] Treat verdict handling as reviewed policy, not guaranteed delivery.
- [ ] Use dedicated US DPV semantics and actual field availability.
- [ ] Missing unit data must not become an invented apartment.
- [ ] Keep incomplete primary/secondary evidence distinct from invalid identity.
- [ ] Loqate capture must finish with actual Address Retrieve.
- [ ] Configure middleware/IP/country context deliberately.
- [ ] Verify dataset/region/license/data-retention terms before rollout.
- [ ] Re-read merchant shipping/tax/order impact before purchase.
- [ ] Keep postal validation, buyer approval and delivery/payment receipts separate.

### Official evidence

1. [Google validation handling and risk-specific policy](https://developers.google.com/maps/documentation/address-validation/build-validation-logic)
2. [Google complete-but-replaced/unconfirmed address examples](https://developers.google.com/maps/documentation/address-validation/confirm-address-example)
3. [Google dedicated US DPV and incomplete USPS data](https://developers.google.com/maps/documentation/address-validation/handle-us-address)
4. [Smarty apartment/unit confirmation and database limits](https://www.smarty.com/docs/how-do-i-determine-if-a-suite-or-apartment-number-is-valid)
5. [Loqate Find candidates, containers and middleware context](https://docs.loqate.com/api-reference/address-capture/find)
6. [Loqate formatted Retrieve and dataset/credit requirements](https://docs.loqate.com/api-reference/address-capture/retrieve)
7. [Google country coverage, metadata and preview qualifications](https://developers.google.com/maps/documentation/address-validation/coverage)

AI-assisted synthesis. No real address or commercial API was tested; merchant operations and privacy owners must review actual coverage, policy and permitted data processing.
