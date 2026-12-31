# 催收 Agent：Chargebee 坏账核销可将发票/分期标 Paid，却没有新增收款

[English](saas-agent-bad-debt-writeoff-cash-reconciliation-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/bad-debt-writeoff-cash-reconciliation/study.html) · [SVG](../reports/2026-12-31-commerce-selection/bad-debt-writeoff-cash-reconciliation/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未 write-off、改 credit allocation、催收、冲回、journal 或付款。KPI/时延：`null / not_measured`。

## 1. 执行选型结论

**业务场景**：SaaS 催收 Agent 按 finance policy 提议关闭确实难收应收，不能向顾客/看板谎称状态变化收到了钱。

- **Chargebee write-off** 将 invoice **Paid**，按剩余 amount_due 生成 **Write Off adjustment credit note**；关联 payment schedule/entries 也 Paid。[1]
- **Stripe uncollectible** 仍单独追踪坏账，之后可 Paid 或 Void，不等同 Chargebee reason-coded closure。[3]
- **Chargebee async** 需 selected-customer/support 启用，202 无结果 body，需 callback completion 与真实 invoice/credit。[4]

选财务批准的会计操作，保留 native reason/amount，再核现金。Accounting write-off 本身不证明法律债务豁免、客户退款或订阅取消。

**版本/资格**：Chargebee **API v2** 有明确 status/payment 约束，Stripe 为 **v1 invoice lifecycle**；async/RevRec 另需资格配置。[1][3][4][6] 未核验 1 月 1 日新政、生产核销或回款率。

## 2. 业务与架构师问答

### Q1：没收款，为何 Chargebee 显示 Paid？

Write-off 用 **adjustment credit note** 结余款，不是新成功 payment；设置 write_off_amount 来自 amount_due，建立 Write Off 调整并标 Paid，关联 schedule entries 同样 Paid。[1]

可能已有真实 partial payments；核销只处理**剩余 due**，不能说整票从未有现金。旧付款历史与 noncash closure 分开。

Dunning/cancellation 配置可在 retries 用尽后自动产生此结果，无新手动收款；KB 也区分 Subscription_Cancellation 与 Write Off reason。[2] 不把所有 Paid 或 adjustment 当 cash recovered。

操作需无 in-progress payments、status 为 payment_due/posted/not_paid；先读真实 linked-payment，pending collection 不是伪造已结状态的理由。[1]

### Q2：Stripe uncollectible 能统一映射成同一终态吗？

不能丢 native 含义。Stripe 用 uncollectible 跟踪难收金额，之后可 **Paid/Void**；Void 又是不同的 terminal/nonpayable state。[3]

会计处理、催收状态、剩余应收、真实付款分别记；对话说“核销”不够指定 provider 操作或法律释放。

冲回也独立批准。Chargebee remove-credit-note 是移除 **invoice allocation**，不是全局删除 credit-note object；增加 amount_due、减少相应 write_off_amount，Paid 可按 due date 变 Posted/Not paid。[5]

这不是撤销/退回历史银行付款。不因 allocation 冲回变状态就再扣、退款或改合同。

### Q3：可靠的核销完成回执是什么？

先绑定 billing site/customer/invoice、currency、remaining due、reason 和 finance approver；能读发票不等于可决定坏账。

Chargebee **opt-in async** 用相同 endpoint 加专用 headers，先回 **202 Accepted 空 body**，最终 async_response callback 给 success/failure；去重用 **chargebee-request-id**，不是普通 idempotency key。[4] 保留 correlation/native result，不能 callback 未到就新建财务操作。

完成后读真实 invoice、Write Off credit note/allocation、schedule、既有 payments。未知完成仍 unknown，不写 Paid；同步/异步按实际启用模式实现。

会计同步也不是自动证明。RevRec bad-debt expense 按 reason/GL mapping 配，仅支持 recorded-as-contracts invoices，指南将配置效果限定 **journal entries**，不是所有 revenue reports。[6] 财务核真实 journal，Agent 不编造统一会计分录或回款。

## 3. 决策与应收架构

```mermaid
flowchart TD
    A[Agent 提议坏账关闭] --> B[读 invoice due payments 和 finance policy]
    B --> C{Pending payment 或范围不明}
    C -->|是| D[先对账，不伪造结清]
    C -->|否| E[批准准确 invoice amount reason/native操作]
    E --> F{Provider operation}
    F -->|Chargebee write-off| G[Reason-coded adjustment 后 native Paid]
    F -->|Stripe uncollectible| H[坏账状态不等于 Paid/Void]
    G --> I[读真实完成 invoice credit payment]
    H --> I
    I --> J[会计 allocation 与实际现金分开]
    J --> K[核已配置 finance journals/reports]
```

```mermaid
flowchart LR
    U[催收人员] --> A[催收 Agent 提案]
    A --> C[控制面<br/>Site Customer Invoice Amount Reason Finance批准]
    C --> B[Chargebee v2<br/>Write-off allocation/可选async]
    C --> S[Stripe v1<br/>Uncollectible lifecycle]
    B --> R[应收数据面<br/>Native state Reason Adjustment Remaining due]
    S --> R
    R --> P[独立实际 payment history]
    R --> J[已配置 accounting/RevRec journals]
    P --> V[Cash recovery 与 noncash closure]
    J --> V
```

```mermaid
sequenceDiagram
    participant C as 催收人员
    participant A as Agent
    participant F as Finance owner
    participant B as Billing platform
    participant L as Accounting/cash records
    C->>A: 审难收发票
    A->>B: 读真实 due 和 pending/completed payments
    A->>F: 准确 native write-off/state/reason
    F-->>A: 批准有限会计操作
    A->>B: 支持且获准操作
    B-->>A: Native result 或仅 async acceptance
    B-->>A: 适用时 async completion
    A->>B: 读 invoice credit allocation schedule
    A->>L: 核真实现金和已配置 journal
    A-->>C: Noncash closure 与收款分开
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Chargebee write-off | 获批未付余款关闭 | Paid/schedule Paid 无新现金；pending payment 禁止 | API v2、finance 权、reason note | 合同、财务审、credit/allocation/payment |
| Stripe mark uncollectible | 追踪难收坏账 | 不同于 Void 终态，仍可后续 Paid | v1 lifecycle、原客户/票范围 | Billing 合同、状态原因、现金对账 |
| Chargebee opt-in async | 支持的后台财务操作 | 202 非完成，request-id 去重有别 | Selected customers/support、callback | Job/correlation、完成监控、异常 |
| Accounting/RevRec handoff | 按真实事实入账 | Reason/GL/report scope 不同 | 财务映射，RevRec 功能前提 | 集成、journal、冲回和审计 |

未核验通用 `official_list_price`、全企业统一会计处理、回款额或成功率。

## 5. 指标计划与可视化学习

计划案例：无新现金核销、既有 partialpayment、schedule、dunning 自动关闭、pending、202 后失败、callback丢失、allocation冲回、reason mapping缺失。

| 指标 | 值 | 证据类型 |
|---|---|---|
| Cash/noncash/reason 分类正确性 | `null` | `not_measured` |
| 获准核销、重复影响、P95 | `null` | `not_measured` |
| 通用 write-off/reversal 费 | 未核验 | 不是 `official_list_price` |
| 应收案例与预算 | 架构示意 | `synthetic` |

`C_collections = 模型审核 + finance批准 + native操作/完成 + credit/payment allocation + journal/cash对账`。没有真实 payment 证据，不把 Paid 数量当回款 KPI。

[交互 H5](../reports/2026-12-31-commerce-selection/bad-debt-writeoff-cash-reconciliation/study.html) · [SVG](../reports/2026-12-31-commerce-selection/bad-debt-writeoff-cash-reconciliation/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/bad-debt-writeoff-cash-reconciliation/index.html)。

## 6. 商业上线检查表

- [ ] 绑定真实 site/customer/invoice/currency。
- [ ] 既有付款与剩余应收分开。
- [ ] 核 status 与无 in-progress payment。
- [ ] 批准确 amount/reason/native 会计动作。
- [ ] Chargebee Paid/write-off 不等于现金。
- [ ] Schedule Paid 不当新 payment。
- [ ] 保留 Stripe uncollectible/Void/Paid 含义。
- [ ] 核真实同步或已启用 async。
- [ ] 保留 async correlation 与完成。
- [ ] 只冲获批 allocation，不虚构银行退款。
- [ ] 核 reason/GL/journal/report 范围。
- [ ] Write-off、法律豁免、退款、合同操作分开。

### 官方证据

1. [Chargebee v2 write-off/约束及 schedule 效果](https://apidocs.chargebee.com/docs/api/invoices/write-off-an-invoice)
2. [Chargebee 自动 Paid 无收款及 reason](https://www.chargebee.com/docs/billing/2.0/kb/billing/scheduled-activity-changed-the-invoice-status-from-payment-due-to-paid-without-payment-collection-why)
3. [Stripe uncollectible/void/paid lifecycle](https://docs.stripe.com/invoicing/overview?dashboard-or-api=api&locale=en-GB)
4. [Chargebee selected-customer async 完成与去重](https://apidocs.chargebee.com/docs/api/async_response/async-response-object)
5. [Chargebee allocation 移除/应收影响](https://apidocs.chargebee.com/docs/api/invoices/remove-credit-note-from-an-invoice)
6. [Chargebee RevRec bad-debt journal 范围](https://www.chargebee.com/docs/revrec/revenue-recognition/bad-debt-expense)

AI 辅助综合，非会计/法律建议；未复现真实财务分录/收款，finance owners 须批准处理并核原生记录。
