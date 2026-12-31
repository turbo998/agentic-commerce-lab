# 截止日购物 Agent：商品预测、发货预览和调拨到店 ETA，不是同一种日期

[English](retail-agent-delivery-date-evidence-scope-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/delivery-date-evidence-scope/study.html) · [SVG](../reports/2026-12-31-commerce-selection/delivery-date-evidence-scope/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未 checkout、调拨、建履约单、赔偿或付款。KPI/时延：`null / not_measured`。

## 1. 执行选型结论

**业务问题**：顾客让 Agent 找到截止日前能到的商品。推荐购买前，必须识别日期对应的目的地、数量、订单与实际业务主体。

- **Shopify automated delivery dates** 基于履约历史预测顾客收货；**Shop Promise** product benefits 是另一个项目，不是日期别名。[1][2][3]
- **Amazon MCF getOffers** 用于 checkout 前逐商品消息；整单、planned shipments 和履约费用用 **getOrderPreview**，单商品 offer 不是全购物篮承诺。[5]
- **D365 Commerce transfer ETA preview** 估计到收货**门店/仓**，不是顾客门口；新 CSU API 允许 Employee/Application，不允许 anonymous/customer。[4]

选商户真实订单/履约路径，不把快速商品 badge、仓库日期或过期 offer 抄成无条件到货承诺。

**版本/动态**：D365 文档更新于 **2026-11-24**，明确 **preview**，总部/CSU/Store Commerce 需 **10.0.50+**；MCF 当前 **Fulfillment Outbound v2026-07-04**，seller-only，各操作有 region/role 范围。[4][6] 未核验 1 月 1 日同日发布或准确率实验。

## 2. 业务与架构师问答

### Q1：Shop Promise badge 证明某个具体到货日吗？

不是。当前 Shop Promise 分别评估 product benefits，Trusted delivery 看产品分类 order-to-first-carrier-scan；店仍 Active 时，某些产品可失去此 benefit，但仍有 returns benefit。[2]

Automated dates 是独立预测，Shop Promise paused/off 后仍可显示，没有 Trusted delivery 也可能有日期；online store 与 Shop app 的 date 设置独立。[1][2] Returns benefit 不能被 Agent 解读成快速送达。

Automated dates 需 Basic/Grow/Advanced/Plus 及符合 origin/destination/order；指南允许符合条件的 Europe-to-Europe，却排除跨 region，甚至 Australia-to-New-Zealand。这条日期路径排除 preorder、subscription、digital、try-before-you-buy。[1] 不能从更广 badge program 推定日期资格。

缺预测可回退 manual dates 或 fulfillment-time description；“one day”rate name 可能与真实日期冲突，Shopify 建议 generic names。[1] 当前日期证据与真实目的地比名字重要。

### Q2：Amazon MCF 单品 offer 能校验整个截止日购物篮吗？

官方明确 `getOffers` 优化 pre-checkout messaging。Postal code 与 approximate IP location 是不同证据；逐项读 offers/constraints，某 item offers 为空表示请求 tiers 均不能履约，按 `expiryTime` 刷新旧估计。[5]

整单 `getOrderPreview` 返回 `plannedShipments`，各 offer 有 `deliveryInterval`、`shipInterval`、`estimatedPrice` 和 constraints。**Ship interval** 是离开 fulfillment center，不是到顾客；不能拿一件最早日期代表全多商品篮子。[5]

这里是商户履约费用，不是顾客完整 retail-cart 应付总额。Preview 仍不同于建 fulfillment request，创建、processing、shipment、真实 delivery 是后续记录。须批准真实商户订单/service/cost，不能读到估计就自动建单。

这是 seller **Multi-Channel Fulfillment** inventory/API 路径，不是 Amazon Business buyer Ordering API accepted quantities。[6]

### Q3：顾客购物 Agent 可把 D365 transfer ETA 当到家日期吗？

不能。Preview 是 shipping-location ATP date 加配置的 warehouse-pair transport days，终点为门店；缺 transport days 无 ETA/不可建调拨，明确 **0** 才是 same-day transit，未知不能补零。[4]

数量也重要：不传 requested quantity，会取任意可用数量的最早日期。默认 ATP 今日到后 30 天，可要求最多 180 天，但仍受 Inventory Visibility 配置 horizon 限制；窗口里无日期不能捏造以后承诺。[4]

CSU API 只支持 **Employee/Application**。调拨仍需原权限、同法人仓、ship-date 足量库存和有效日期；跨公司可见不等于可跨公司调拨。Windows/web Store Commerce 支持，Android/iOS 仍普通 lookup。[4]

获准商户服务可帮店员找货，但与向顾客承诺最后一公里是另一动作；保留文档 UTC calendar date 含义，分别取得购买/调拨权。

## 3. 决策与截止日架构

```mermaid
flowchart TD
    A[Agent 被要求截止日前到货] --> B[准确商品 数量 目的地 截止日]
    B --> C{日期描述什么}
    C -->|Shopify prediction| D[核订单地区和真实 automated date]
    C -->|MCF item offer| E[刷新 expiry 后整单 shipment preview]
    C -->|D365 transfer ETA| F[到店日期与 employee/application 范围]
    D --> G[比较真实终点与完整所需范围]
    E --> G
    F --> G
    G --> H{当前证据足够}
    H -->|否| I[解释未知或获准替代]
    H -->|是| J[客户批准准确订单服务费用]
    J --> K[Native order 后 shipment/delivery 回执]
```

```mermaid
flowchart LR
    U[顾客截止日] --> A[购物 Agent 提案]
    A --> C[控制面<br/>客户 目的地 数量 截止日 购买权]
    C --> S[Shopify<br/>当前日期与产品 benefits 分开]
    C --> M[Seller MCF service<br/>单品 offer 后整单 preview]
    C --> D[获准 D365 店员服务<br/>到店调拨 ETA preview]
    S --> O[真实商户订单数据面]
    M --> O
    D --> T[获准门店调拨<br/>不是到家交付]
    T --> O
    O --> P[Payment Fulfillment Shipment Delivery]
    P --> R[截止日与异常对账]
```

```mermaid
sequenceDiagram
    participant U as 顾客
    participant A as 购物 Agent
    participant Q as 商户日期服务
    participant H as 获准商户
    participant O as Order/fulfillment
    U->>A: 截止日前要准确商品
    A->>Q: 读数量 目的地 范围 当前日期
    Q-->>A: Prediction 或 store ETA 或 shipment preview
    A->>Q: 刷新 expiry 并按支持整单核验
    A-->>U: 真实终点 限制与费用
    U-->>A: 批准准确购买或另选
    A->>H: 获准订单提案，不暴露高权凭据
    H->>O: 获准后 native purchase/fulfillment
    O-->>A: 订单及真实 shipment/delivery
    A-->>U: 当前结果与未决截止日风险
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Shopify automated dates/current benefits | 现有 Shopify 门店配送沟通 | Eligibility/fallback；badge 不等于到货日 | 支持套餐/地区；Shop Promise 为独立 US domestic 资格 | 套餐、日期订单集成、延误客服 |
| Amazon MCF offers/preview | Amazon 网络内 merchant inventory | 单品/IP 估计不同于整单 shipment/fee，需看 expiry | Seller-only v2026-07-04，Amazon Fulfillment role | MCF 服务、估计/preview、逐 shipment/异常 |
| D365 Commerce transfer ETA | 店员/获准 app 调货到店 | Preview、缺 transit、数量/horizon/role | 10.0.50+、Inventory Visibility/CDX、Windows/web | 现有许可服务、同步、店间调拨异常 |
| 自建跨系统购物 Agent | 截止日前比较真实商户路径 | 团队负责日期语义、新鲜度和真实终点 | 商户工具保留 native authority | 模型、适配器、状态及订单交付异常 |

Shop Promise 文档为 free program，不代表免邮、Shopify 替商户付退货或通用 delivery guarantee。[2][3] 未核验统一每单 `official_list_price` 或实际准时率。

## 5. 指标计划与可视化学习

测试：returns-only badge、无 automated date、错误地区、单品 offer 过期、shipment 窗口不同、ship/arrival 混淆、缺 transit/明确零、未传数量、customer 调 employee-only 工具。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 日期含义/终点/整单范围正确性 | `null` | `not_measured` |
| 准时交付、购买完成、P95 | `null` | `not_measured` |
| 通用截止日购物费 | 未核验 | 不是 `official_list_price` |
| 日期/路径案例和预算 | 架构示意 | `synthetic` |

`C_deadline = 模型建议 + 当前 estimate/preview + 商户审核 + native fulfillment + 延误异常`。平台资格阈值不是模型实测准确率。

[交互 H5](../reports/2026-12-31-commerce-selection/delivery-date-evidence-scope/study.html) · [SVG](../reports/2026-12-31-commerce-selection/delivery-date-evidence-scope/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/delivery-date-evidence-scope/index.html)。

## 6. 商业上线检查表

- [ ] 绑定准确商品数量、终点和顾客截止日。
- [ ] 分 product prediction/ship interval/delivery interval/store ETA。
- [ ] Shop Promise benefit 与 automated date 分开。
- [ ] 核 plan/order/region 与 fallback 文本。
- [ ] Returns benefit/rate name 不冒充到货保证。
- [ ] MCF 按 expiry 刷新并核整单。
- [ ] 读完 planned shipments、费用和 constraints。
- [ ] Seller MCF role 与 buyer identity 分开。
- [ ] 尊重 D365 preview/version/device/Employee-Application 范围。
- [ ] 缺 transit 与零分开，传准确数量。
- [ ] 跨公司可见不授权跨公司调拨。
- [ ] 真实订单/调拨批准，delivery 独立回执。

### 官方证据

1. [Shopify automated dates、地区、fallback 和商品消息](https://help.shopify.com/en/manual/fulfillment/setup/delivery-expectations/automated-delivery-dates.md)
2. [Shop Promise store/product benefits 与日期分离](https://help.shopify.com/en/manual/fulfillment/setup/shop-promise/eligibility.md)
3. [当前 Shop Promise program overview](https://help.shopify.com/en/manual/fulfillment/setup/shop-promise.md)
4. [D365 ATP/transfer ETA preview，11 月 24 日更新](https://learn.microsoft.com/en-us/dynamics365/commerce/inventory-lookup-atp-transfer)
5. [MCF 单品 offer、整单 preview 与实际履约](https://developer-docs.amazon.com/sp-api/docs/place-fulfillment-order)
6. [Fulfillment Outbound 当前版本、seller role/操作范围](https://developer-docs.amazon.com/sp-api/docs/fulfillment-outbound-api-v2020-07-01-use-case-guide)

AI 辅助综合。旧 Shop Promise legal URL 实读返回 410，未当现行 guarantee 证据；未独立实测时效、保证赔偿或生产 shipment。
