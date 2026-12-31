# 订阅续费：余额不适用可以走备选支付，余额支付失败却不能擅自改扣卡

[English](subscription-renewal-store-credit-consent-retry-selection-faq.en.md) · [七卡](../reports/2026-12-31-commerce-peer/subscription-store-credit-retry/index.html) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验：2026-12-31 BJT。面向零售订阅补货与客户挽留；原创 `synthetic` 案例，商业 KPI `not_measured`。不创建合同、余额、billing attempt 或真实扣款。

## 📌 核心选型结论速览

**“没有可用余额”与“尝试余额支付但失败”是两条不同分支。** Shopify 允许余额的合格续费先用店铺余额、再由备选支付方式补差；余额为零、币种账户不匹配或其他不适用条件时可按普通流程全额走备选方式。但 `STORE_CREDIT_PAYMENT_FAILED` 明确表示本次未取余额、也未扣备选支付方式；不可自行解释成“那就再扣一次卡”。[S1][S2]

`allowStoreCredit` 在 selling plan 与每个 contract 上独立存在且默认 false；修改 plan **不会改既有合同**。客户须明确同意未来续费用余额；Customer Account API 这里只读显示，不能把页面显示当更新已成功。[S1][S3]

此能力按 API `2027-01` 文档核验。商店是否开通、实际接口/回调版本、应用 scope 与当前错误码需实查；不因北京时间跨年或旧版本 generic error 推断资金终态。

## 🎯 Q&A：意愿、资金尝试与重试如何区分？

### Q1：发给客户一笔挽留店铺余额，是否所有订阅下期都会自动抵扣？

不会。授予余额与授权将余额用于未来订阅是两件事。每份合同保留独立设置；合约编辑的 cycle 还要同时满足 edited contract 与主 contract 的允许设置。仅 schedule edit 不产生 edited contract。[S1]

资格还依赖商店启用、合同币种的余额账户、余额、商品与支持的 backup method。指南列出 vaulted card（含 Apple Pay/Google Pay）、PayPal、Shop Pay；不支持的方式、gift-card line 或 fixed-plan line 等条件会令余额不适用。不要把“设置 true”渲染成“保证本期会消耗余额”。[S1]

### Q2：两个订阅抢同一余额导致失败，能否换幂等键快速再收？

先分清**重传同一次请求**与**失败后发起新 attempt**。超时/结果未知：保留原幂等键，回读原 attempt，不能新建键碰运气。确认原 attempt 已失败且符合重试授权后，才用新键发起新的 attempt；新尝试读取当下余额，仍可能失败。[S2][S4]

`subscriptionBillingAttemptCreate` 的成功响应可能只是 `PendingState`；按 state union 区分 pending、success、action-required 与 failed，不用“拿到ID”当已收款。记录 `contract + cycle + attempt` 与 key 映射；指定 cycle 时核对 `originTime`，不把另一周期误记作原周期补扣。[S4]

### Q3：客户撤回余额许可，为什么不应让Agent自动删除未来编辑？

官方关闭流程要求设置 false 并 commit；但有当前/未来 billing-cycle contract edits 时，更新可因 `CONTRACT_HAS_FUTURE_EDITS` 失败。指南说明删除这些编辑也会去掉 skip 和改期，必须事先记录并在更新后重施。[S1]

因此**撤回余额许可不等于批准取消跳过/改期**。Agent 应提出迁移计划，交给受权工作流保存、验证并恢复原定客户选择。没有可靠恢复路径就显式升级人工，不以静默清理换一次 API 成功。

## 🧭 图解：付款选择、控制面与尝试恢复

[交互式续费分支推演与预算计算](../reports/2026-12-31-commerce-peer/study.html#subscription-store-credit-retry) · [文字标识架构 SVG](../reports/2026-12-31-commerce-peer/subscription-store-credit-retry/architecture.svg)。未知输入不补零，页面不创建付款。

```mermaid
flowchart TD
    A["到期续费"] --> B{"真实合同允许余额且条件适用？"}
    B -->|不适用| C["按既有合同走backup全额"]
    B -->|适用| D["创建一次billing attempt"]
    D --> E{"真实attempt状态"}
    E -->|Pending / Action required| F["回读或客户完成挑战；不另扣"]
    E -->|Success| G["核原生订单与财务"]
    E -->|STORE_CREDIT_PAYMENT_FAILED| H["本次两轨均未扣；批准后才新attempt"]
    E -->|其他失败 / generic| I["按真实错误处置；不可套用无扣款保证"]
```

```mermaid
flowchart LR
    A["Agent：挽留提案与解释"] --> C["控制面：客户同意/合同版本/cycle/重试策略"]
    C --> P["Plan资格 + Contract独立设置"]
    C --> Q["Attempt账本：key / ID / state"]
    P --> S["Shopify续费编排"]
    Q --> S
    S --> B["店铺余额"]
    S --> M["受支持backup method"]
    S --> R["订单与财务回读"]
    R --> E["ERP/客服投影与异常队列"]
```

```mermaid
sequenceDiagram
    participant U as 客户
    participant C as 控制面
    participant S as Shopify
    U->>C: 明确选择未来续费使用余额
    C->>S: calculate → 核真实allowStoreCredit → commit
    C->>S: attempt(cycle, key-A)
    S-->>C: ID / pending，尚非成功
    Note over C,S: 超时重传沿用key-A，先查原attempt
    S-->>C: failed + STORE_CREDIT_PAYMENT_FAILED
    C->>C: 记录两轨未扣；校验重试政策及当前合同
    C->>S: 获准的新attempt(cycle, key-B)
    S-->>C: 新结果可能成功、挑战或再失败
    C->>S: 回读原生订单/财务，避免重复履约
```

## 📊 余额机制选型矩阵

| 机制 | 业务定位 / 生态 | 接入与运维 | 风控 / 账本边界 | 费率 / API 成本 |
|---|---|---|---|---|
| Shopify store credit + subscription | Shopify 零售订阅挽留与余额抵续费 | plan / contract / edited-cycle、客户许可与attempt监控 | 不适用与支付失败分开；失败保证仅限明确新码 | 数字费用未核，`not_measured`；别把余额面额当平台费用 |
| Shopify backup method only | 不允许或不适用余额的既有续费 | 保留合同既定支付路线与客户挑战 | 不能因余额失败由Agent绕开平台另扣；正常不适用才按原生规则 | 支付/平台合同及人工失败处理成本另计 |
| Stripe customer credit / invoice balance | Stripe 计费中的发票调整账本 | currency与balance transactions、invoice映射 | 不等于银行现金或billing credit grant；不映射Shopify允许字段 | 数字费用未核；贷项负债与实际收款、服务费分别记 |
| Stripe customer cash balance | 银行转账资金余额与发票支付 | 实际资金到账、币种与余额回读 | 表示收到的资金，不可用创建普通credit adjustment冒充充值 | 银行/平台/对账成本依合同；本轮未核数字价目 |

Stripe 两类余额区别依据 [S5]；它们不是 Shopify store credit API 的可互换适配器。本轮不比较未知全球可用性、手续费或承诺成功率。

## 🧪 留存、账本与成本测量

`C = 平台/应用 + 支付费用 + 余额负债管理 + 事件/幂等存储 + 人工例外 + 补偿处理`。余额发放面额属于经济成本/负债建模，不能与现金退款、支付费混在一个“API单价”里。评估挽留净收益应扣促销成本、退款与后续投诉，而非只看本期成功尝试数量。

| 指标 | 结果 / 口径 |
|---|---|
| 续费成功率、留存提升、P95、单次成功续费成本 | `not_measured` / JSON `null` |
| 同cycle重复扣款与重复履约 | `not_measured`；需平台沙盒和账本对照 |
| 已核实 `STORE_CREDIT_PAYMENT_FAILED` 的语义 | 官方保证；不是本项目故障注入结果 |
| 数字 `official_list_price` | 本轮未核验，不杜撰 |

[七卡](../reports/2026-12-31-commerce-peer/subscription-store-credit-retry/index.html)将“余额变更并发”“旧版本generic error”“撤回许可遇future edit”“同键重传/新键再尝试”列为待测项，不填虚构通过率或假定所有失败均未扣款。

**能力雷达**：2026-11-19 公告余额许可，2026-12-16 公告专门失败码；后者还明确旧版 `2026-04`–`2026-10` 为 `PROCESSING_ERROR`，更早为 `UNEXPECTED_ERROR`。[S2][S3] 未证明 12月31日新发布或热度第一。

## 🛠️ 上线风控 Checklist

- [ ] 将发余额、客户许可、合同设置与实际余额消耗作为不同记录。
- [ ] 修改plan后逐合同核验；读Customer Account只读值不冒称写成功。
- [ ] 核币种、backup支持、merchant设置与cycle编辑，不承诺一定抵扣。
- [ ] 新失败码只用于对应API/webhook版本；generic error不能推导两轨未扣。
- [ ] Pending/action-required不重开新扣款；同请求超时沿用原键并回读。
- [ ] 新attempt须原失败已确认、同cycle映射准确、重试获准且有限额/停止条件。
- [ ] 撤回许可时保存和恢复skip/改期；不擅自删除客户选择。
- [ ] 订单、余额交易、外部支付、ERP投影分别对账，重复事件不重复履约。
- [ ] 在获准测试店验证并发余额竞争与未知结果；未测不报成功率。

### 官方来源

- [S1 · Use store credit with subscriptions](https://shopify.dev/docs/apps/build/purchase-options/subscriptions/store-credit)
- [S2 · STORE_CREDIT_PAYMENT_FAILED，2026-12-16](https://shopify.dev/changelog/posts/new-store-credit-payment-failed-error-code-for-subscription-billing-attempts)
- [S3 · allowStoreCredit，2026-11-19](https://shopify.dev/changelog/posts/subscriptions-now-support-store-credit-with-allowstorecredit)
- [S4 · subscriptionBillingAttemptCreate，2027-01](https://shopify.dev/docs/api/admin-graphql/2027-01/mutations/subscriptionBillingAttemptCreate)
- [S5 · Stripe credit balance 与cash balance区别](https://docs.stripe.com/invoicing/customer/balance)

原创 AI 辅助架构研究；责任团队须复核真实商店权限、客户许可与会计处理。
