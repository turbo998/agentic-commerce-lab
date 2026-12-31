# 购物 Agent：同一 variant 可代表不同购买意图，cart-line ID 还可能变化

[English](retail-agent-cart-line-intent-mutation-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/cart-line-intent-mutation/study.html) · [SVG](../reports/2026-12-31-commerce-selection/cart-line-intent-mutation/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未改 cart/customization/artwork/price/checkout 或付款。KPI/时延：`null / not_measured`。

## 1. 执行选型结论

**业务场景**：顾客加入两份同 variant、不同定制的商品，只要求修改其中一份；product/variant 并不能唯一标识目标购物车行。

- **Shopify Ajax** 可因 properties/price 将同 variant 拆多行；key 随属性/discount 变，variant-ID 更新可能只改首个匹配。[1]
- **Checkout UI Cart Lines 2026-10** 明确 line ID 不稳定，mutation 前重读。[2] 只限该 surface，不泛化 Shopify 所有 API。
- **BigCommerce Management Cart v3** 用 product_options+product_id 改 variant/modifier，不是只换 variant_id；支持 version conflict guard。[3][4]

选 surface-specific adapter，保逻辑意图、读真实结果；不统一“找SKU、覆写、删再加”。

**资格**：Shopify 为 current unversioned Ajax 与 pinned **Checkout UI2026-10**，BC **REST Managementv3**。实际 store/target/plan/write 另核，API页不证明全商户资格。未核验 1 月 1 日新发布或真实变更。

## 2. 业务与架构师问答

### Q1：Variant ID 为何不够定位？

Ajax 允许同 variant 不同 properties/price/context 成多行；update.js 匹配多个只改**第一个**，建议用 line key 确定目标。[1]

Key 会随行属性、折扣等变化，并非永久标识；数字行号也只是当前排列位置。应读取当前行和已确认的定制内容，不复用旧 key，也不任意选择。

Checkout UI pinned API 的 CartLine.id/bundlecomponent ID 也可变；applyCartLinesChange 前读 current lines。[2] Merchandise.id 不是 currentlineID，也不跨API乱套此警告。

建议controller本地保 buyer-intent reference，映射当前native lines；它是应用bookkeeping，不是厂商授权或替代productID。

### Q2：只发送改过的一个 personalization property 就行？

Ajax change.js 的 properties 是**整对象替换**，已有key/value会被擦；设值后也不能简单传空object清除。[1]

Adapter 应保留合法且不在本次修改范围内的字段，不让模型猜测完整对象；只改数量，不应丢失已确认的定制、上传引用或其他 app 必需的 metadata。

文件也独立：当前guide说明 item 可已加入，但 file-property upload 失败为null；重试前看cart/property，itemadded不等于artworkattached，再add可能重复。[1]

之后核准确目标/数量/options/properties/currentprice。CheckoutUI line total 不含 orderdiscount、tax、shipping，不能相加当最终应付。[2]

### Q3：BigCommerce 能照搬一个 generic update/replace 吗？

不能。V3用product_options并带product_id改options；换variant_id或传创建用option_selections不改选择，文档该options路径保lineID。[3][4]

适用时用native version做optimisticconcurrency，conflict重读意图，不盲覆盖；freshread不是跨平台原子性保证。[3]

看似无害的list_price是**价格override**，默认影响V3 productpromotion资格；只改quantity不要把读取price照发回去，也不让模型建custompricedline凑目标总额。[3]

删除也不同：Ajax零quantity可移除，BCupdate要求正数，移掉全部line会invalidates/deletes cart；支持options路径无需删再加。[1][3][4] 临时删最后一行可破坏原cart上下文。

Buyer/session与merchantcredential分开，按请求批准cart编辑；更新quote、checkout、已下order、payment各走真实支持流程。

## 3. 决策与 cart 完整性架构

```mermaid
flowchart TD
    A[Agent 只改一个定制商品] --> B[绑定 buyer cart 逻辑line意图]
    B --> C[读当前lines/version]
    C --> D{目标唯一}
    D -->|否| E[澄清，不取首个SKU匹配]
    D -->|是| F{真实API surface}
    F -->|ShopifyAjax| G[当前key/wholeproperties]
    F -->|CheckoutUI| H[当前unstableID/targetpermission]
    F -->|BigCommercev3| I[product_options/version，避免价格override]
    G --> J[获准窄mutation]
    H --> J
    I --> J
    J --> K[回读目标properties/asset/currenttotal]
    K --> L[Checkout/payment前确认真实条件]
```

```mermaid
flowchart LR
    U[顾客编辑意图] --> A[购物Agent提案]
    A --> C[控制面<br/>Buyer Cart Intendedline Allowedfields Priceauthority]
    C --> S[ShopifyAjax<br/>Mutablekey/propertyreplacement]
    C --> X[CheckoutUI2026-10<br/>Currentlines/allowedchanges]
    C --> B[BigCommercev3<br/>Options version typedupdates]
    S --> M[Cart数据面<br/>Actuallines Options Properties Assetevidence]
    X --> M
    B --> M
    M --> Q[真实orderprice/shipping/tax]
    Q --> P[独立buyer-approvedcheckout/payment]
```

```mermaid
sequenceDiagram
    participant U as 顾客
    participant A as ShoppingAgent
    participant G as Surfaceadapter
    participant C as Nativecart
    U->>A: 只改这个定制副本
    A->>G: 获批逻辑目标和fieldchange
    G->>C: 读currentlines/version
    C-->>G: 当前ID和真实customization
    G-->>A: 目标模糊则澄清
    G->>C: 仅支持获准窄变更
    C-->>G: 真实cart结果，ID可变
    G->>C: 核options/properties/assets/quote
    A-->>U: 实际结果及重大购买变化
    U-->>A: 必要时独立checkout批准
```

## 4. 平台与 surface 选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| ShopifyAjax | 现有online-store session | 同variant多line、mutablekey、propertyreplacement/assetfail | CurrentAjax、正确locale/session/store | 读取变更、定制核验、恢复 |
| CheckoutUI2026-10 | 符合资格embeddedcheckout | Unstableline/componentID、实际targetwrite | Extension/target/store资格另核 | Extension、currentreads、checkout异常 |
| BCManagementv3 | 获准servercartadapter | Optionsfields、version、priceoverride、lastline | 真storeAPI/channel/customer | 集成、并发、价格options对账 |
| 逻辑意图controller | 跨nativechanges保buyerintent | 团队负责ambiguity/mapping，不保证通用atomic | 商户API权威，不造SKU/price | 模型状态、safemapping、cartquote异常 |

未测通用 `official_list_price`、时延节省、误改下降；product、cartline、purchaseapproval分层。

## 5. 指标计划与可视化学习

计划案例：同variant不同props、discount变key、stalecheckoutID、props遗漏、itemadd/artworkmissing、variant-only无效、versionconflict、意外priceoverride、删lastline。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 准确line/保留customization | `null` | `not_measured` |
| 误改、重复add、cart恢复、P95 | `null` | `not_measured` |
| 通用每定制cartchange价 | 未核验 | 不是 `official_list_price` |
| Line/mutation案例预算 | 架构示意 | `synthetic` |

`C_edit = 模型意图 + freshlookup + allowedfield变更 + asset/options/price核验 + 异常恢复`。Cartedit成功不是paidorder。

[交互 H5](../reports/2026-12-31-commerce-selection/cart-line-intent-mutation/study.html) · [SVG](../reports/2026-12-31-commerce-selection/cart-line-intent-mutation/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/cart-line-intent-mutation/index.html)。

## 6. 商业上线检查表

- [ ] 绑定buyer/session/store/cart。
- [ ] 分logicalintent、variant、nativeID。
- [ ] Mutation前重读mutableID/key。
- [ ] 重复variant澄清，不挑首个。
- [ ] Wholeproperties替换时保留合法对象。
- [ ] Asset证据独立于itemadd。
- [ ] 用BCproduct_options/version。
- [ ] 不意外echo list_priceoverride。
- [ ] 尊重zero/remove/lastlinelifecycle。
- [ ] 核extensiontarget/store/write资格。
- [ ] 回读options/attributes/fullquote。
- [ ] Cartedit、orderchange、payment分开。

### 官方证据

1. [ShopifyAjax keys/props/artwork](https://shopify.dev/docs/api/ajax/reference/cart)
2. [CheckoutUI2026-10 identifier/cost](https://shopify.dev/docs/api/checkout-ui-extensions/2026-10/target-apis/checkout-apis/cart-lines-api)
3. [BCv3 typed/options/price/version](https://docs.bigcommerce.com/developer/api-reference/rest/admin/management/carts/items/update-cart-line-item)
4. [BC cartlab/lastline/options](https://docs.bigcommerce.com/developer/learn/courses/checkout-orders-rest-api/checkout-labs/lab-cart)

AI辅助综合，未真实cart/artwork访问；商户工程须核实际surface、权限与定价。
