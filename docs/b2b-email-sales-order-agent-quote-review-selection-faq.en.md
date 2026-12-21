# B2B email order agents: forwarded senders, quotes, delivery addresses and actual orders

**Language**: English | [中文](b2b-email-sales-order-agent-quote-review-selection-faq.md)  
**Shift**: December 21, 2026 · Round 29  
[H5](../reports/2026-12-21-commerce-selection/email-order-intake/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/email-order-intake/index.en.html)

## ① 📌 Conclusions

**Receiving a customer PO does not establish identity, reservations, an order or charge authority.** Bind sender/customer, variant/UoM, native quote/order, applicable review and actual fulfillment.

| Path | Fit | Boundary |
|---|---|---|
| BC Sales Order Agent | Existing BC/multiturn mailbox | Actual sender-contact match; quote first/configured order; outgoing review |
| SAP Public Edition extraction | PO file to sales order request | Extraction/completeness/simulation/create; company/sales area/ship-to |
| Odoo19 portal | Native quote acceptance | Not equivalent email AI; Sign & Pay not payment evidence |

No actual mail/attachments/agent activation/orders/payments. Conversion/accuracy/savings/p95/fees unmeasured.

## ② 🎯 Q&A

### Q1: Does a forwarded PO's customer name automatically select that customer's prices?

No. BC matches actual sender email against Contact E-Mail for security context, then filters documents to that customer/contact, not a company-name search.[S1]

Forwarded mail uses the forwarder's address. Unknown-contact paths differ: new contact, Use another contact once, or permanent email update. Authorized task-only linking handles forwarding without overwriting master data.[S1]

Extracted names/PO numbers are candidates, not procurement authority. Email mapping does not replace business delegation, payment or mail-channel controls.

### Q2: Does a quote or complete SAP request reserve stock and guarantee the delivery address?

No. BC always creates a quote first, even for an order request. Quotes do not affect planning/reservations/availability calculations/cash forecasts. Configuration may send it for confirmation or convert directly without the customer seeing the intermediate quote.[S1]

SAP Public Edition2608 separates extraction, completeness, simulation and creation. Simulation is point-in-time. Ship-to is not required by default; creating with an undetermined ship-to can produce a different destination from the PO.[S2]

Check required delivery addresses, company/sales area, variant/UoM and actual pricing/fulfillment. Do not claim reference gates are all enabled vendor defaults.

### Q3: Must every customer see a quote? Does credit exhaustion deactivate the agent?

No. BC document-review behavior is configured; the current overview requires designated review/approval of **all outgoing messages**. Preserve legitimate direct-to-order and B2B payment terms instead of inventing redundant customer approval.[S1]

Copilot Credits are charged by interaction complexity. Exhaustion stops new-email processing but leaves the agent active/scheduled; replenishment automatically processes backlog. It is not deactivation.[S1]

Odoo19 separately configures signatures/applicable online payment. Read actual quotation/order/payment results, not the Sign & Pay label.[S3] These paths cover different layers, not equivalent mailbox AI.

## ③ 🧭 Architecture

AI reading a PDF does not establish a completed sale.

```mermaid
flowchart TD
    A["B2B PO/email inquiry"] --> B{"Existing intake"}
    B --> C["BC mailbox agent"]
    B --> S["SAP extraction/request"]
    B --> O["Odoo quote portal"]
    C --> V["Customer/variant/UoM/address/price"]
    S --> V
    O --> V
    V --> R["Native quote/request/configured review"]
    R --> Order["Actual sales order"]
    Order --> D["Applicable fulfillment/separate funds"]
```

Names do not rewrite access; quotes do not reserve stock.

```mermaid
flowchart LR
    Mail["Original mail/attachment/actual sender"] --> Context["Native customer/contact/task"]
    Context --> Agent["Scoped extraction/clarification"]
    Catalog["Item/variant/UoM/availability/price"] --> Agent
    Agent --> Draft["Native quote/order request"]
    Draft --> Review["Customer/address/total/approval"]
    Review --> Native["Native order creation/conversion"]
    Native --> Fulfill["Actual fulfillment"]
    Native --> Pay["Separate payment terms/funds"]
    Credit["Credits/actual active state"] --> Queue["Backlog/recovery control"]
    Queue --> Agent
```

Use authorized one-time contact linking for forwarded mail.

```mermaid
sequenceDiagram
    participant Sender
    participant Agent
    participant BC
    participant Reviewer
    participant Customer
    Sender->>Agent: Forwarded customer PO
    Agent->>BC: Match actual sender email
    alt Unknown correct customer context
        BC-->>Reviewer: Unknown contact/supported choices
        Reviewer->>BC: Verified Use another contact once
    end
    Agent->>BC: Current products/quote/configured conversion
    BC-->>Reviewer: Original document/outgoing content
    Reviewer->>BC: Configured document review/all outgoing approval
    BC-->>Customer: Original quote/order, not fabricated payment
```

## ④ 📊 Selection matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| BC agent | BC/email/clarification | Mail/contacts/catalog/profile/roles/reviewer | Quote first/outgoing review/credit-resume backlog | Credits/product/data/review/operations |
| SAP2608 extraction | Customer PO/native sales area | Scope4X9/Document AI/company/request | Extraction not order; simulation temporary; verify ship-to | Product/extraction/configuration/review |
| Odoo19 | Native quote portal | Signature/payment/sales/fulfillment | Different layer, not mailbox AI; labels not actual payment | Product/portal/payment/integration |
| Custom/native ERP | Heterogeneous intake | Identity/candidates/tasks/revisions/approval | Does not replace native price/customer/order authority | Models/extraction/tools/state/recovery |

Costs unmeasured. SAP not requiring an additional BTP enterprise account is not proof the entire solution/usage is free.[S2] UX profiles and data permissions also differ.

## ⑤ 🧪 Intake/TCO plan and seven cards

```text
Plan:forwarded/unknown contact/task-only versus permanent email
     /quote as reservation/variant-UoM/address errors
     /changed simulation/backlog after recharge/duplicate PO/unknown order
Bind=company+actual customer/contact/task+external PO+quote/order revision
TCO=product/AI interactions-or-extraction+mail/data/roles+review
   +communication/native ERP/fulfillment/reconciliation
Accuracy/conversion/duplicates/savings/p95/fees:not_measured
```

External references aid correlation, not universal exactly-once guarantees. Reconcile native task/quote/order before duplicate conversion. Created orders are not shipment/payment receipts.

[H5](../reports/2026-12-21-commerce-selection/email-order-intake/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/email-order-intake/index.en.html) are synthetic readiness, no mailbox/ERP trials.

**Current watch**: Current BC sender/variant/configured order/backlog contracts, live SAP2608 and Odoo19 read. No release-date inference from page updates or attachment changes.

## ⑥ 🛠️ Launch checklist

- [ ] Bind actual sender/customer/contact/task and document scope.
- [ ] Company names are not security contexts.
- [ ] Authorized task-only forwarding, not permanent email overwrite.
- [ ] Verify variant/UoM/pricing/tax/delivery/address.
- [ ] Separate quotes/requests/simulation/orders/fulfillment.
- [ ] Quotes do not establish reservations.
- [ ] Verify SAP company/sales area/required ship-to.
- [ ] Honor configured reviews and all outgoing approval.
- [ ] Preserve legitimate direct-order/B2B payment terms.
- [ ] Separate UX profiles/data permissions/approval roles.
- [ ] Read actual portal signature/payment/order states.
- [ ] Exhausted credits are not deactivation; control resumed backlog.
- [ ] Reconcile duplicates/unknown conversions.
- [ ] Validation recovery must not change budget/customer authority.
- [ ] Authorize actual mail/customer/order/payment trials separately.

**Official sources, accessed December22 BJT**

- [S1 BC Sales Order Agent](https://learn.microsoft.com/en-us/dynamics365/business-central/sales-order-agent)
- [S2 SAP automatic extraction](https://help.sap.com/docs/SAP_S4HANA_CLOUD/a376cd9ea00d476b96f18dea1247e6a5/2dcf49a616b842b096e0a3cad4dac458.html?locale=en-US), read live at Public Edition2608.
- [S3 Odoo19 signature/payment](https://www.odoo.com/documentation/19.0/applications/sales/sales/sales_quotations/get_signature_to_validate.html)

AI-assisted architecture research, no actual mail/customer/order/funds actions or invented service icons.
