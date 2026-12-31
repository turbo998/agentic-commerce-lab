# 数字商品售后 Agent：重发原链接与新增下载额度，是不同操作

[English](retail-agent-digital-delivery-resend-permission-scope-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/digital-delivery-resend-permission-scope/study.html) · [SVG](../reports/2026-12-31-commerce-selection/digital-delivery-resend-permission-scope/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未开客户链接、发信、重建权限、改文件、履约或动资金。KPI/时延：`null / not_measured`。

## 1. 执行选型结论

**业务场景**：顾客买了数字指南/设计素材，要求售后重发。Agent 要区分**原链接重发、新额度、权限重建、全目录更新、外部内容访问**。

- **Shopify 当前 Digital Products**：原 resend 保留 links/count，update email/new share link 新开 count；variant access limit 改动影响过去及未来销售。[1]
- **WooCommerce** regenerate 会先删除原 permissions **及 download logs/counts**，再建新权，不是只读重试。[2]
- **Adobe Commerce** 可在 Pending 或 Invoiced 开下载、配置 shareability/login；链接可用不证明已收现金。[3]

选原店铺支持的交付权限路径，批准真实效果；不为单客 ticket 扩全局权、抹交付历史或再收一份钱。

**版本/资格**：Shopify 当前文档称 Digital Products，免费 app 不等于外部内容全权；Woo 文档分 **11.1** UI 隐藏与 **11.2** link validation，需核部署/plugins；Adobe 指南更新 **2026-08-20**。[1][2][3] 未核验 1 月 1 日新发布或真实下载。

## 2. 业务与架构师问答

### Q1：叫 resend/copy 的操作，都是无害重复吗？

不是。Shopify original resend 是**相同 links**，旧次数仍计；new share link 不绑定特定 customer/order、不失效、自有 allowance；update email 也有新 count。[1] Connector 不应统一成一种 resend 权限。

Limit 按 delivered link，不按 customer 全局；variant 内文件共用 count，linked assets 各有 count。改 variant limit 对**过去未来全部销售**生效，改 delivery method 只对之后 paid orders。[1]

外部 hosted link 的 sign-in/sharing 由 provider 管；Shopify 不监测终点，目标被删/转私有也可消耗一次 open。Agent 不应反复点击买方链接当中性验证，应读适当 metadata、请求获准核验。

商户批准补额度可以合法合理，但需单独范围/收件人/渠道授权，不是 copy button 或 global limit 的意外副作用。

### Q2：Fulfillment/payment 状态就证明顾客可用吗？

需按真实配置。Shopify merchant-managed location 可支付后自动发送，app-managed fulfillment location 即使 variant automatic 也可能等服务商 fulfillment；manual delivery 与 Thank-you/Order-status 展示又不同。[1]

Woo 可配置付款后 Processing 即开，或等 Complete；virtual+downloadable 与仅 downloadable 的 completion 不同，Downloads require login 不适用于 guest purchases。[2]

Adobe 允许 Pending/Invoiced 作开下载状态，并设 Shareable/account login；sample 和 purchased download 不同。[3] 不能把数字货当已发实物、guest 一律无权或 asset 可用当付款回执。

客服身份绑定正确 store/order/variant 及合法买家/获准接收人；重发已核订单邮件权，不包括改 customer email、送新内容、退款或更新所有买家资产。

### Q3：何时才重建权限或改文件？

先看真实记录。Woo **11.1** permissions box 默认隐藏是 UI，不是撤权；**11.2** 会校验不合格式 order/email，anonymized order 也不因 regenerate 就恢复。[2]

重建丢原 permissions/logs/counts，需明确批准恢复，并按 retention policy 保留必要商业证据，不能首选自动 refresh。Billing email 不匹配也须合法身份纠正，不从聊天文本直接覆盖。

目录改动范围也有别：Woo 改现有 download row 会更新 past links，但保留 expiry/count；加新 download 通常只给新购买者。Shopify 旧链接可能继续原文件/URL，同名文件替换和 send update 各有效果。[1][2] 不假设删 asset 就撤以前访问，也不把新文件当所有旧买家已购。

Linked content 的订单链接停用不管理 provider 全部权限；只用获准 native/provider 动作并核结果。Access correction、内容许可、订单、退款/付款权分别留证。

## 3. 决策与数字交付架构

```mermaid
flowchart TD
    A[Agent 被要求重发数字购买] --> B[绑定 store order variant buyer purchased asset]
    B --> C[读真实 permission count delivery/provider]
    C --> D{实际需要操作}
    D -->|邮件遗失| E[获准原 resend，保留 count]
    D -->|额外次数| F[独立 scoped grant 批准]
    D -->|权限损坏| G[审核重建影响与保留证据]
    D -->|Asset/provider 问题| H[获准内容版本/provider纠正]
    E --> I[仅支持且获准操作]
    F --> I
    G --> I
    H --> I
    I --> J[读 access/delivery，不只 email receipt]
    J --> K[Order 和 money 仍分开]
```

```mermaid
flowchart LR
    U[买家售后请求] --> A[数字商品 Agent]
    A --> C[控制面<br/>Store Order Buyer Asset License Action批准]
    C --> S[Shopify Digital Products<br/>原 resend 与新 allowance]
    C --> W[WooCommerce<br/>Order permissions/重建影响]
    C --> D[Adobe Commerce<br/>Enable-download status/shareability]
    S --> P[数字交付数据面<br/>真实资产权限与剩余额度]
    W --> P
    D --> P
    P --> H[如使用，外部 content provider]
    P --> R[交付 count/history evidence]
    H --> R
    R --> F[独立 order/refund/payment 对账]
```

```mermaid
sequenceDiagram
    participant U as 买家
    participant A as 售后 Agent
    participant S as Store delivery service
    participant M as 商户 owner
    participant P as Content provider
    U->>A: 重发我已购内容
    A->>S: 读真实 order asset permission count
    S-->>A: 原重发或需 repair/grant
    A->>M: 准确动作及 allowance/history/content 影响
    M-->>A: 批准允许操作
    A->>S: 仅支持 scoped action
    S-->>A: 真实 delivery/permission
    A->>P: 必要时获准 provider-status 核验
    A-->>U: 当前访问结果，不冒充新付款退款
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Shopify Digital Products | 现有店文件/支持的 hosted links | Resend/count、variant-wide edits、provider 另管 | 免费 app 文档；实际 location/provider 配置 | 店计划、交付客服、合法存储和例外 |
| Woo downloadable products | Native order-based 数字权限 | Regenerate 丢 logs/counts，版本/asset row 差异 | 商户真实 Woo/plugins/hosting/order 权 | Hosting/plugins、历史权限审核、交付 |
| Adobe downloadable type | Samples/purchased links/配置访问 | Pending/Invoiced/shareability 有别，不证明现金 | 实际 catalog/checkout/download 配置 | Commerce 部署、账户交付、例外 |
| Agent 加受控 delivery adapter | 准确分类 resend/grant/rebuild/update | 团队负责身份/动作范围与保历史恢复 | 建议 semantic adapter，非通用 vendor API | 模型、order 读取、批准、交付对账 |

未核验通用 `official_list_price`、恢复率、delivery SLA；免费 app 不使存储/客服/外部课程访问免费。

## 5. 指标计划与可视化学习

计划案例：原 resend 次数耗尽、新 share/update allowance、global limit edit、provider error 扣次数、app-managed location、hidden box、regenerate、anonymized order、旧 row/新 file。

| 指标 | 值 | 证据类型 |
|---|---|---|
| Resend/grant/rebuild/update 分类正确性 | `null` | `not_measured` |
| 获准交付恢复、审计保留、P95 | `null` | `not_measured` |
| 通用每 resend 费用 | 未核验 | 不是 `official_list_price` |
| 数字交付案例与预算 | 架构示意 | `synthetic` |

`C_support = 模型分类 + 范围内 order/permission读取 + 批准 + native/provider恢复 + delivery/history对账`。Link open/email send 不证明已购内容真的可用。

[交互 H5](../reports/2026-12-31-commerce-selection/digital-delivery-resend-permission-scope/study.html) · [SVG](../reports/2026-12-31-commerce-selection/digital-delivery-resend-permission-scope/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/digital-delivery-resend-permission-scope/index.html)。

## 6. 商业上线检查表

- [ ] 绑定 store/order/variant 与合法买家接收人。
- [ ] Purchased asset 与 sample/global update 分开。
- [ ] 批准前分原 resend 与新 allowance。
- [ ] 保留 per-link/file grouping 和剩余次数。
- [ ] 不为单客未批例外改 global variant limit。
- [ ] 不自动开链接消耗顾客 allowance。
- [ ] 核真实 location/provider 依赖。
- [ ] 尊重 guest/login 和 download-enabling 配置。
- [ ] Regenerate 当影响历史的变更。
- [ ] 保留 mismatched/anonymized order 身份/retention 规则。
- [ ] 以真实买家范围批准 file-version/provider 改动。
- [ ] Delivery、order、真实资金各自回读。

### 官方证据

1. [Shopify Digital Products resend/allowance/assets/provider](https://help.shopify.com/en/manual/products/digital-service-product/digital-downloads.md)
2. [Woo 权限、版本与文件更新](https://woocommerce.com/document/digital-downloadable-product-handling/)
3. [Adobe downloadable/configured delivery，8 月 20 日更新](https://experienceleague.adobe.com/en/docs/commerce-admin/catalog/products/types/product-create-downloadable)

AI 辅助综合，未访问真实内容/私有下载链接；store/content owners 须核实际权限与合法交付权。
