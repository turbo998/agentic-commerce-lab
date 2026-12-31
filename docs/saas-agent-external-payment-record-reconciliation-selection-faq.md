# 发票 Agent：报告外部退款更新的是记录，不是顾客银行余额

[English](saas-agent-external-payment-record-reconciliation-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/external-payment-record-reconciliation/study.html) · [SVG](../reports/2026-12-31-commerce-selection/external-payment-record-reconciliation/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未操作处理商、发票、支付/退款记录、订阅或 credit note。商业指标均为 `null / not_measured`。

## 1. 执行选型结论

**业务决策**：SaaS 客户通过已签约本地处理商付款，订阅/发票却在另一系统；计费 Agent 需对账真实收款、提供方记录历史、发票分配与产品状态，避免重复扣款/退款。

Stripe 明确规定：自接第三方处理商 Billing 路径的退款**不能从 Stripe 发起**；必须在真实处理商退款，然后报告 Stripe 并关联适当会计 credit note。[1] `report_refund` 不是第二条支付轨道。

- **Stripe Payment Records**：记录含外部支付的 payment/attempt 历史，再给发票关联正确记录；不能将模型提取的“已付款”文字变成 guaranteed 终态。[1][2]
- **PayPal Invoicing**：区分托管页自动收款与手动记录外部收款/退款，概念指南包括 `MARKED_AS_PAID`、`MARKED_AS_REFUNDED`。[3]
- **既有处理商加会计适配器**：真实资金仍由处理商/银行流程承担；正常已验证回执可按既有策略同步，分配不清或差异转有责任的财务复核。

**有日期的动态**：Stripe **2025-10-29.clover** changelog 增加 PaymentRecord 发票关联和 credit-note 关联；当前示例使用 **2026-12-16.endive**，示例版本不冒充新发布日。[4][5] PaymentAttemptRecordEntry 明细仍为 **preview**。[2] 未核验到 1 月 1 日同日发布。

## 2. 业务与架构师问答

### Q1：Agent 标发票已付前应要求什么证据？

绑定真实商户、外部处理商引用、顾客/订阅、发票、金额/币种、真实时间与支付结果。顾客上传收据或成功 redirect 可辅助调查，但后端要取得提供方权威结果，并匹配真实义务。

Stripe PaymentRecord 含 attempts/lifecycle entries；可先报告 initiated，随后报告 guaranteed/failed/cancelled。同一支付重试应沿用原 PaymentRecord；own-processor 指南警告，每次 attempt 建新 record 会在发票产生多条支付，而非一份合并尝试历史。[1][2]

PayPal 概念指南区分外部记录与 hosted page 真实支付；两者即使都关闭余额，仍需保留来源。[3] 发票系统的 paid 状态不是独立证明报告应用确实见到资金。

### Q2：Stripe Billing 的 off-Stripe 路径，能替代真实处理商和服务吗？

不能。当前指南要求直接处理商集成，并分别限制 business countries 和 processor countries。例如 processor 列表含 CN，business 列表不含；处理商在支持市场运营，不代表任意商户地点都有资格。[1]

文档路径支持 Payment Element/custom checkout，**不支持 Stripe Checkout**；hosted invoice page 也不支持第三方付款发票。Off-Stripe dispute 不由 Stripe 管；恢复支持自定义 retry schedules/automations，但**不支持 Smart Retries 或 recovery emails**。[1] 不能把通用 Billing 功能清单直接平移。

指南还解释，reported external payment 旁出现 default PaymentIntent cancelled 是预期行为；客服 Agent 不能以为顾客未收款而重试该 cancelled 项。[1]

应明确关联并重读 invoice payment。对于 PaymentIntent attach，API 明确在 intent succeeded 后给发票入账，关联对象不是通用收款命令。[5] 报告或 `invoice.paid` 也不独立证明 pending subscription update 已应用。[1]

### Q3：如何处理部分退款，避免第二次出款？

真实处理商先执行获准退款，再将其真实 refund reference、金额/币种、时间报告到正确原 PaymentRecord；指南要求 refund reference 在该 record 内唯一。部分退款必须指定金额，不要省略而意外记录成全额。[1][6]

Credit-note 关联与退款本身分开。Stripe changelog 明确 credit note 是表示已通过第三方退还的款项；PayPal 也有与 PayPal 真实退款不同的手动 external refund records。[3][4]

写记录限制在获准 merchant/processor/invoice 范围；模型可建议匹配并解释差异，不能自行选终态、改真实时间、编外部 reference 来清余额。处理商结果未知先核对，再决定是否再次退款；记录写入不明先查原记录，再报告。

## 3. 决策与交易架构

```mermaid
flowchart TD
    A[Agent 对账 SaaS 发票] --> B{真实资金路径}
    B -->|原生处理商收款| C[读取实际支付结果]
    B -->|已签约外部处理商| D[核验外部回执和商户范围]
    C --> E[匹配金额 币种 发票与引用]
    D --> E
    E --> F{目标操作}
    F -->|记录外部收款| G[报告并关联支持的 payment record]
    F -->|应退款| H[真实处理商先退款]
    H --> I[报告退款并关联会计 credit note]
    G --> J[发票和产品已应用状态另核验]
    I --> J
```

```mermaid
flowchart LR
    U[顾客与商业约定] --> C[控制面<br/>商户 处理商 发票 范围 财务权限]
    C --> P[真实处理商<br/>收款或退款]
    P --> E[提供方资金证据]
    E --> A[Agent 建议对账匹配]
    A --> V[确定性匹配与异常]
    V --> S[Stripe<br/>PaymentRecord Attempt Invoice Credit note]
    V --> Y[PayPal Invoicing<br/>原生与外部记录]
    S --> L[数据面<br/>发票支付分配与会计]
    Y --> L
    L --> R[独立产品与收款策略]
    R --> C
```

```mermaid
sequenceDiagram
    participant F as 财务控制
    participant P as 真实处理商
    participant A as 对账 Agent
    participant C as 记录适配器
    participant I as 发票平台
    F->>P: 既有约定下获准资金动作
    P-->>F: 实际结果或未决状态
    A->>F: 建议发票引用匹配
    F->>F: 校验商户 金额 币种 结果
    F->>C: 仅记录支持且已验证事实
    C->>I: 报告原支付或退款
    C->>I: 支持时关联 invoice/credit-note
    C->>I: 重读原记录与会计结果
    C-->>F: 资金结果与记录写入结果分开
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Stripe Billing 加自有处理商 | 已签约外部支付与 Billing | 直接集成、国家/checkout 限制；不能由 Stripe 执行外部退款/dispute | 发票/尝试历史与生命周期；真实处理商仍负责资金 | 外部处理费加适用 Billing/Invoicing volume、集成与恢复 |
| Stripe PaymentRecord/Invoice attach | 统一原生/外部证据与会计 | 报告不是收款；合并 retry history；明细 entries preview | PaymentIntent 自动记录还有 Orchestration enabled 限定 | 记录/状态、匹配、credit-note 对账和复核 |
| PayPal Invoicing 原生/外部记录 | Hosted invoice 收款加手工外部跟踪 | Marked external 状态保留来源，API record 不是银行回执 | Merchant OAuth/partner context 与真实 invoice/payment | Invoicing/payment 合同、外部轨道和对账运营 |
| 受控 processor-to-ledger 适配器 | 多轨道或会计系统 | 团队负责商户范围匹配、稳定引用、未知结果 | 财务策略和真实提供方回执，不让 LLM 自建资金账本 | 模型、适配器、状态/审计、人工异常与运营 |

未核验数字 `official_list_price`。Off-Stripe 不等于免费 Billing，费用和金融本金分开核算。[1]

## 5. 指标计划与可视化学习

计划案例：外部支付 initiated、预期 default intent cancelled、同 record 新 attempt 与重复 record、错误商户/发票、部分外部退款、报告成功但缺处理商证据、paid invoice 但 pending update 未应用。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 正确分配 / 重复扣款退款 | `null` | `not_measured` |
| 已对账现金、异常时间、P95 | `null` | `not_measured` |
| 统一每记录/发票费 | 未核验 | 不是 `official_list_price` |
| 案例与运营预算 | 架构示意 | `synthetic` |

`C_reconciliation = 处理商集成 + Billing/Invoicing 范围 + 模型匹配 + 持久引用 + 财务异常`。真实资金、报告结果、发票分配、产品状态分别统计。

[交互 H5](../reports/2026-12-31-commerce-selection/external-payment-record-reconciliation/study.html) · [SVG](../reports/2026-12-31-commerce-selection/external-payment-record-reconciliation/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/external-payment-record-reconciliation/index.html)。

## 6. 商业上线检查表

- [ ] 绑定商户、处理商、发票/顾客和实际支付引用。
- [ ] 分别确认 business country、processor country 资格。
- [ ] 保留原生与 reported-external 来源。
- [ ] 不靠文本或 redirect 成功报告 guaranteed/refunded。
- [ ] 按文档在原 PaymentRecord 上记录真实重试。
- [ ] 正确解释预期 cancelled default intent。
- [ ] 遵守所选路径 Checkout/hosted page/recovery/dispute 限制。
- [ ] 真实外部处理商退款后再报告。
- [ ] 部分退款指定金额与原唯一 refund reference。
- [ ] Credit note/发票分配与资金迁移分开。
- [ ] 再次扣款/退款/报告前核验原未知操作。
- [ ] 订阅/产品应用状态不只看 invoice event。

### 官方证据

1. [Stripe 自有第三方处理商 Billing 及国家限制](https://docs.stripe.com/billing/subscriptions/third-party-payment-processing.md?process-payments-third-party=own-processor)
2. [Stripe Payment Records 与 preview entries](https://docs.stripe.com/payments/payment-records)
3. [PayPal Invoicing 原生/外部记录概念](https://developer.paypal.com/invoicing/core-concepts.md)
4. [Stripe 2025-10-29 invoice/credit-note record 支持](https://docs.stripe.com/changelog/clover/2025-10-29/invoicing-payment-records)
5. [Stripe Invoice attach_payment](https://docs.stripe.com/api/invoices/attach_payment)
6. [Stripe report_refund 合同](https://docs.stripe.com/api/payment-record/report-refund/report)

AI 辅助综合，未运行模型评估或金融 API；不研究顾客身份迁移、payout 转换或 saved-method 展示。实际生产路径须财务/支付及产品负责人核验。
