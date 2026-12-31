# Photo-shopping agents: why can an image-containing index still reject image queries?

[中文](retail-photo-query-caption-vs-multimodal-retrieval-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2027-01-01 BJT in the 2026-12-31 shift. Fashion/accessory/home discovery, focused on ingestion/query architecture rather than legacy crop/size-twin topics. `synthetic`, business `not_measured`; no actual images, vision models or product services used.

## 📌 Executive selection

**Images in a corpus do not establish image-query support.** Verbalization followed by text embeddings fits explanation/retrieval of image content. Customer photo similarity requires an actual compatible image-query encoder/vectorizer, or an explicitly lossy application caption→text proxy.

Foundry IQ (Azure AI Search) separates GenAI Prompt image descriptions/text retrieval and direct shared-space multimodal embeddings. Its quickstart requires corresponding AML/Azure Vision multimodal vectorizers for native image queries; some Azure Vision skill paths remain preview, not blanket GA.[S1][S2]

**Select the complete input→encoder→index→source-evidence path, not a “multimodal” label.** Nova supplies shared-space embedding components. Google Vision Product Search searches merchant product sets/reference images. Neither is automatically a complete commerce engine, public Lens search or checkout.[S3]–[S6]

## 🎯 Q&A: actual photo queries instead of a renamed caption search

### Q1: Why can results show pictures while customer photo upload fails?

Images may only be references attached to vectors generated from captions. GenAI Prompt itself does not provide an image-to-vector query vectorizer.[S1][S2]

Choose a compatible direct multimodal path or explicitly caption the query photo before matching text encoding. The latter adds model/privacy/latency considerations and can lose texture, pattern or constraints; it is not raw visual-match assurance.

Nor is “all captioned indexes reject image queries” universally true: a compatible multimodal encoder/vectorizer changes the configuration. Inspect actual fields/profiles/models.

### Q2: Do equal vector dimensions or separate image/text support permit arbitrary mixing?

No. Match compatible encoder/version, space, dimensions, purpose and processing. Changing representation can require re-embedding and separate validation, not padding/truncation/renaming.

Combined image+text queries need a documented method. AWS's retail sample separately embeds images/descriptions and constructs combined vectors in the application; it is an example, not universal joint-payload support or an optimal fusion rule.[S3][S4]

Retain source image, PIM ID, encoding version and retrieval origin. Direct vectors do not explain why results match; ground explanations in source/catalog facts without inferring material, authenticity or exact SKU from appearance.[S1]

### Q3: Which cloud path fits a retailer?

Azure enterprise retrieval/explanation can combine verbalization and direct fields with separate governance. A Bedrock/vector engineering team can use Nova as an encoding component while owning catalog linkage, query composition and commercial systems.

Google Vision Product Search uses owned, indexed product sets/reference images; queries specify one product category and can filter product labels. **It is not the same API as Vertex AI Search for commerce or public Google Lens search.**[S5][S6]

All paths return candidates, not guaranteed exact/buyable products. Continue through [variant/current-cart controls](retail-personal-shopping-variant-merchandising-gate-selection-faq.en.md), buyer approval and independent order/payment receipts.

## 🧭 Ingestion, query and commercial authority

[Query-path preflight](../reports/2026-12-31-commerce-peer/study.html#photo-query-path) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/photo-query-path/architecture.svg)

```mermaid
flowchart TD
    A["Explain image content or shop by photo?"] --> B{"Actual query modality?"}
    B -->|Text explanation/retrieval| T["Verbalization + text embeddings, retain source"]
    B -->|Native photo similarity| I["Direct multimodal + equivalent vectorizer / product search"]
    B -->|Photo converted to description| P["Explicit lossy caption→text proxy, extra model"]
    T --> C["Check actual profile, encoder, space and data scope"]
    I --> C
    P --> C
    C --> Q{"Input-path contract verified?<br>For image+text, verify combined method"}
    Q -->|Unknown| H["Clarify/validate, never silently discard the image"]
    Q -->|Known| R["Source/catalog evidence and candidates"]
    R --> S["Exact variant, current cart, buyer approval and receipts"]
```

```mermaid
flowchart LR
    P["Merchant PIM + authorized photos"] --> D["Description / text-encoder branch"]
    P --> E["Direct multimodal branch"]
    D --> X["Representations and source index"]
    E --> X
    U["Customer text/photo + consent"] --> Q["Query routing and compatible encoder"]
    Q --> X
    X --> R["Candidate catalog IDs / reference images"]
    R --> C["Exact variant / current price and stock"]
    C --> B["Buyer approval → governed checkout"]
    B --> L["Order and payment receipts"]
```

```mermaid
sequenceDiagram
    participant U as Shopper
    participant A as Agent / query adapter
    participant S as Retrieval / catalog
    participant C as Merchant cart / checkout
    U->>A: Photo and explicit text constraints, if any
    A->>A: Check image consent, representation, compatible query and combined support
    A->>S: Supported encoded query, not raw image forced into text API
    S-->>A: Candidates and image/catalog sources
    A-->>U: Distinguish similar from proven exact matches
    U->>A: Select exact product/options
    A->>C: Recheck current price/stock/cart
    C-->>U: Trusted total/terms and confirmation
    U->>C: Confirm and complete necessary payment
    C-->>A: Native order/payment evidence separately
```

## 📊 Platform/representation matrix

| Path | Fit/input boundary | Application responsibility | Cost/selection |
|---|---|---|---|
| Azure verbalization→text | Text retrieval/explanations; ingestion alone does not establish image queries | Matching text query or explicit caption proxy, sources and PIM truth | Per-image description + embeddings; query captioning adds generation [S1][S2] |
| Azure direct multimodal | Photo similarity with equivalent encoder/vectorizer | Sources, explanations, catalog facts; govern parallel fields | No description LLM is not free; embedding/search/storage and preview/region checks [S1][S2] |
| Nova + vector storage | Encoding component for custom crossmodal paths | Storage, catalog, query method, evidence and commercial backend | Encoding, storage/search, operation and re-embedding; sample not reproduced [S3][S4] |
| Vision API Product Search | Photo→owned indexed product set/reference images | Resources, categories/labels and current commercial facts | Prediction per images plus catalog storage, not HTTP-request count [S5]–[S7] |

No fastest/most accurate ranking without common data and actual trials.

## 🧪 Quality, representation loss and TCO

Measure acceptable candidates, false exact-match claims, lost constraints, no-results, downstream carts/returns and cost per verified outcome. A successful caption-text search does not validate customer-photo matching.

`C = changed/new product-image processing + optional description generation + catalog embeddings/re-embedding + photo query encoding or caption proxy + index/storage/prediction + live commercial reads + review/operation`.

| Data | Status/provenance |
|---|---|
| Actual retrieval, conversion, P95, false exact matches, usage and total bills | not_measured / JSON null |
| Google online prediction table | official_list_price per1000 images: monthly0–1000 free;1001–5,000,000 USD4.50;5,000,001–20,000,000 USD1.80 [S7] |
| Storage rate | Mixed hour/month/consumption-model presentation; no automatic flat monthly normalization [S7] |
| Azure/AWS numeric rates / cheapest ranking | Unverified / not provided |

[Price evidence](../reports/2026-12-31-commerce-peer/photo-query-path/price-evidence.json) retains units and the storage interpretation gap. HTTP batches, input images and returned candidates/detections are not interchangeable billing units.

[Seven cards](../reports/2026-12-31-commerce-peer/photo-query-path/index.en.html) and preflight illustrate two declared profiles: caption+**text-only** encoding and direct multimodal. Inputs are synthetic assumptions, not cloud/model validation; no uploads/embeddings, not exhaustive hybrid topologies.

**Capability watch**: current ingestion/query contracts; AWS sample is dated2026-01-09, not a newly launched feature on retrieval day. No hottest-today or account-enablement claim.

## 🛠️ Production checklist

- [ ] Distinguish text-to-image content, photo similarity and combined-input requirements.
- [ ] Verify actual representation, encoder/version/space/dimensions/purpose and vectorizer.
- [ ] Preserve caption-proxy identity/constraints, without lossless/exact-match guarantees.
- [ ] Validate the actual joint-input contract; do not universalize sample fusion.
- [ ] Retain source/PIM/encoding provenance, never invented bounding boxes/scores.
- [ ] Do not treat descriptions/similarity as product/material/authenticity or price/stock authority.
- [ ] Govern consent, retention/minimization and export; embeddings are not automatic anonymization.
- [ ] Distinguish Product Search, commerce search and public image search.
- [ ] Validate re-embedding/query compatibility and recoverable versions before migrations.
- [ ] Bill actual images/model/storage/prediction units, not arbitrary request/candidate counts.
- [ ] Separately control current variants/carts, buyer approval and financial receipts.
- [ ] Recheck preview/regions/prices and measure actual merchant quality/conversion.

### Official sources

- [S1 · Azure multimodal representation/query options](https://learn.microsoft.com/en-us/azure/search/multimodal-search-overview)
- [S2 · Quickstart and equivalent image-query vectorizer requirements](https://learn.microsoft.com/en-us/azure/search/search-get-started-portal-image-search)
- [S3 · Nova Multimodal Embeddings guide](https://docs.aws.amazon.com/nova/latest/userguide/nova-embeddings.html)
- [S4 · AWS retail sample, 2026-01-09](https://aws.amazon.com/blogs/machine-learning/crossmodal-search-with-amazon-nova-multimodal-embeddings/)
- [S5 · Google Product Search scope](https://docs.cloud.google.com/vision/product-search/docs)
- [S6 · Product-set image queries/categories/labels](https://docs.cloud.google.com/vision/product-search/docs/searching)
- [S7 · Product Search online pricing](https://cloud.google.com/vision/product-search/pricing)

> ⚠️ **Verified 2027-01-01.** Azure contract confidence High from two official documents; merchant configuration/results untested. Features/regions/prices change; recheck [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/) and corresponding vendors. Original AI-assisted study, no vision-model or commercial execution.
