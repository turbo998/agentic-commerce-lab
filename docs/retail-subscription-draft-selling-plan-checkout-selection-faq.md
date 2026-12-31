# 订阅导购：草稿携带 selling plan，不等于可以后台完成订单

[English](retail-subscription-draft-selling-plan-checkout-selection-faq.en.md) · [七卡摘要](../reports/2026-12-31-commerce-peer/subscription-draft-checkout/index.html) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验：2026-12-31 BJT。面向日用品订阅补货、会员商品推荐与客服辅助转订阅。案例为 `synthetic`；商业效果为 `not_measured`；未调用商户、邮件或支付 API。本文是架构就绪度研究，不是模型 benchmark。

## 📌 核心选型结论速览

**已有 Shopify 商品、selling plans 与履约体系，优先保留 Shopify checkout；Agent 负责解释与提案，不把订阅草稿当作收款权限。** `2027-01` 增加 `DraftOrderLineItemInput.sellingPlanId`，但明确不支持对含 selling plan 行的草稿调用 `draftOrderComplete`：返回 user error，不创建订单。[S1]

这是“销售人员帮助买家准备订阅，再由买家复核付款”的能力，不是“任意订单都能静默转成周期扣款”。仅支持 recurring / prepaid 订阅；B2B 草稿、自定义行、selling-plan 行 price override、固定计费预售及先试后买不在该能力范围。[S1]

**跨年版本提醒**：本次读取的官方 release notes 仍标 `Release candidate`，写明 2027-01-01 稳定；单项公告另列 `effectiveAt=2027-01-01T12:00:00-05:00`。不能以北京时间跨过零点就宣称所有商店已可生产使用。固定 API 版本，读取真实商店能力与错误后再放量。[S1][S2]

## 🎯 Q&A：卖家能准备什么，买家必须确认什么？

### Q1：为什么“保存草稿成功”仍不能启动配送与续费？

草稿保存证明该请求被接受，不证明买家已同意周期、总价、预付范围、地址、取消条件或实际付款。推荐的应用状态是 `PROPOSED → CALCULATED → DRAFT_SAVED → CHECKOUT_SENT → CUSTOMER_CHECKOUT → VERIFIED`，不是 Shopify 官方状态枚举。

`draftOrderInvoiceSend` 发送含安全 checkout 链接的发票邮件，需 `write_draft_orders` 及相应用户权限。`invoiceSentAt` / `invoiceUrl` 证明交接，不证明已收款；重复发送本身也是需防重的业务副作用。[S3]

### Q2：模型认为商品“等价”，能把一次性购买改成订阅，或者改周期保住折扣吗？

不能。显示并绑定 `variantId`、`sellingPlanId`、数量、币种、首期与后续价格/周期及预付配送含义。修改这些内容后重新计算、回读 `sellingPlanApplication` 并向买家重新展示；价格和库存采用商业系统结果，不采用模型文字。

特别注意：Storefront 的 `price` 与 `perDeliveryPrice` 含义不同，预付多次配送时不能把每次配送价当本次总应付。促销承诺也不能通过不受支持的 line price override 绕过 selling-plan 规则。[S1][S4]

### Q3：无头店面或跨平台业务是否应该直接迁移到 Stripe？

无头界面不要求迁移计费权威：Shopify Storefront API 可查询 selling-plan allocations，并通过 cart workflow 添加订阅行。[S4] 若业务核心是独立 SaaS 的 recurring price 与服务权益，而非 Shopify 实物履约，则 Stripe Checkout + Billing 是另一种系统主权选择。[S5]

**不要双写两套周期合同**：在 Stripe 成功创建订阅，不等于 Shopify 有订阅合同/库存/履约单；在 Shopify 草稿保存 plan，也不等于 Stripe 已建订阅。跨平台采用显式映射、事件去重及例外队列，不假设产品 ID 或合同语义通用。

## 🧭 图解：选路、系统边界与买家交接

[交互式场景推演与缺失值预算计算器](../reports/2026-12-31-commerce-peer/study.html#subscription-draft-checkout) · [可独立查看的文字标识架构 SVG](../reports/2026-12-31-commerce-peer/subscription-draft-checkout/architecture.svg)。学习台输入是假设，不是官方价或实测数据。

下图是选型建议，不是平台自动路由承诺。

```mermaid
flowchart TD
    A["订阅导购提案"] --> B{"商业记录由谁权威管理？"}
    B -->|Shopify 实物订阅| C{"适合原生草稿约束？"}
    C -->|DTC variant + recurring/prepaid| D["Calculate / save draft → 买家 checkout"]
    C -->|B2B / custom line / 不支持计划| E["拒绝此路径；重选受支持商业流程"]
    B -->|Shopify 无头店面| F["Storefront allocations + cart → Shopify checkout"]
    B -->|独立 SaaS 计费| G["Stripe Checkout / Billing → 服务权益投影"]
```

```mermaid
flowchart LR
    U["买家 / 客服"] --> M["Agent：解释频次与提案"]
    M --> P["控制面：身份 / plan资格 / 提案版本 / 发信授权"]
    P --> D["Shopify Admin：计算与草稿"]
    P --> H["Shopify Storefront：商品与cart"]
    D --> C["Shopify checkout：买家复核付款"]
    H --> C
    C --> R["回读商业结果 + webhook inbox"]
    R --> F["履约 / 订阅服务 / 异常队列"]
    S["替代路径：Stripe Checkout / Billing"] --> T["独立订阅与权益账本"]
```

```mermaid
sequenceDiagram
    participant B as 买家
    participant A as Agent
    participant G as 业务控制面
    participant S as Shopify
    B->>A: 请求周期补货，尚未授权购买
    A->>G: variant、selling plan、数量与提案版本
    G->>S: calculate / create；读取plan应用及userErrors
    S-->>G: 草稿与计算结果；不是付款凭证
    G-->>B: 展示首期/后续条款，确认发信
    G->>S: draftOrderInvoiceSend（控制面防重）
    S-->>B: checkout链接
    B->>S: 在checkout复核并完成受支持流程
    S-->>G: 商业事件
    G->>S: 按真实ID回读订单/订阅/财务结果
    G-->>A: 经核实状态；未知结果进入对账
```

## 📊 多路径选型矩阵

| 路径 | 适用场景 / 生态 | 接入成本与运维 | 风控边界 | 费率 / API 成本 |
|---|---|---|---|---|
| Shopify Admin draft → checkout | 客服辅助的 DTC recurring / prepaid 商品订阅 | 复用商户目录；新增草稿资格、交接、防重发信与回读 | 不支持上述 B2B / custom / override；不能后台 complete | 数字价目未核验，`not_measured`；订阅 app 与支付合同单列 |
| Shopify Storefront cart → checkout | 自定义导购 UI，但保留 Shopify 商品/商业体系 | selling-plan scope、allocations、cart 生命周期与上下文治理 | 目录价不替代最终 checkout；周期、预付总额须可见 | 数字价目未核验，`not_measured`；不宣称无头必然更便宜 |
| Stripe Checkout + Billing | 独立 SaaS / recurring-price 服务 | 建立 products/prices、事件消费与服务权益同步 | 不自动获得 Shopify 实物订阅/库存语义；只认真实付款与合同事件 | 支付/Billing/Tax/运维分别计；数字费率本轮未核验 |

未比较的维度留空缺证，不将供应商的“integration effort”文档评分当作本项目工时测量，也不声称某路径具有统一全球费率。

## 🧪 转化率、成本与七卡报告

**首先衡量“看懂并正确订阅”，其次才是结账转化。** 建议以去重且符合资格的买家 checkout 为分母，分别记录草稿转 checkout、实际付款、周期误购投诉和取消；退款/争议要按观察窗口回补。模型回答成功率不是付款成功率。

`C_month = 平台/应用合同 + 支付与计费费用 + Agent用量 + 草稿/cart集成摊销 + 发信与事件运维 + 异常人工处理`。`cost_per_verified_order = C_month / 经核实订单数`，分母缺失或为零则不计算，不填 0。

| 指标 | 结果 | 证据属性 |
|---|---|---|
| 转化提升 / 付款成功率 / P95 时延 | `not_measured` / JSON `null` | 无生产或沙盒运行 |
| 周期/币种/预付条款误解率 | `not_measured` | 需人工标注样本与对照 cohort |
| 官方能力和不支持组合 | [S1]–[S5] | 官方文档；不是业务结果 |
| 费率 | `not_measured` | 本轮无已核实 `official_list_price` 数字 |

[七卡](../reports/2026-12-31-commerce-peer/subscription-draft-checkout/index.html)从同目录 `report.json` 生成。逆序推荐、修改周期、预付价展示及重复事件仅列为**待执行测试**；不绘制虚构概率条或延迟条。

**本轮能力追踪**：发现并核验 2026-10-28 草稿订阅公告与 2027-01 发布候选约束；未找到可证明“2026-12-31 当日首发/热度最高”的证据。抓取日不是发布日期。

## 🛠️ 上线风控与架构评审 Checklist

- [ ] 固定并核验目标 API 版本、商店功能、应用 scope 与实际用户权限。
- [ ] 区分 recurring / prepaid 与不受支持的 fixed-billing、B2B、自定义行和 price override。
- [ ] 首期总额、每次配送价、后续周期/调价与取消条件分别展示并版本化。
- [ ] 草稿保存、发信、checkout、订单、订阅与真实财务结果分别取证。
- [ ] 发信和事件有防重策略；未知结果先回读，不盲目另建草稿/订阅。
- [ ] Agent 不持有付款凭证，不因高置信推荐直接续费或变更合同。
- [ ] 修改 plan/数量/地址后重算与重确认；预付/多次配送不误报总价。
- [ ] 用商户批准的测试店执行错误组合、重复回调和失败恢复；未测不宣称通过。

### 官方来源

- [S1 · selling plans on draft orders，2026-10-28](https://shopify.dev/changelog/posts/add-selling-plans-to-draft-order-line-items-with-the-admin-graphql-api)
- [S2 · 2027-01 release notes](https://shopify.dev/changelog/release-notes/2027-01)
- [S3 · draftOrderInvoiceSend，固定 2027-01](https://shopify.dev/docs/api/admin-graphql/2027-01/mutations/draftOrderInvoiceSend)
- [S4 · Storefront subscription products、allocations 与 cart](https://shopify.dev/docs/storefronts/headless/building-with-the-storefront-api/products-collections/subscriptions)
- [S5 · Stripe hosted subscription Checkout](https://docs.stripe.com/payments/checkout/build-subscriptions.md?payment-ui=stripe-hosted&platform=web&ui=stripe-hosted)

原创架构综合，AI 辅助整理；生产产品、合规与合同判断须由责任团队复核。
