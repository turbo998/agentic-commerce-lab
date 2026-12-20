# B2B 应收 Agent：发票结清、真实收款与核销选型 FAQ

**语言**：中文 | [English](b2b-invoice-collections-cash-reconciliation-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 18  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/receivables/index.html)  
**口径**：官方状态与控制 + `synthetic` 分录；到账、DSO、自动匹配率、费用 `not_measured`。

## ① 📌 核心选型结论速览

**应收已结清，不代表新增现金已经到账。** 催收 Agent 可以解释、提出匹配和准备调整，但不能把一枚 `paid` 标签当作银行流水或自行免掉欠款。

- **Stripe Invoicing**：`paid_out_of_band` 不会扣款；credit note/credit balance 也能让 invoice 进入 paid。分别回读资金、分配和发票。[S1][S2]
- **PayPal Invoicing**：官方状态表区分 `PAID` 与外部记录的 `MARKED_AS_PAID`；Record External Payment 是记账，不是 PayPal capture。[S3]
- **Dynamics 365 Finance**：部分收款、cash discount、尾差和 full settlement 受参数与批准控制；结算可含非现金项。[S4]
- **Odoo 19.0**：登记付款不等于移动现金；outstanding accounts 与银行对账影响分录和 Amount Due。[S5]

**当前能力追踪**：本次 Stripe 文档明确 cash/credit/billing credits 区别与部分自动匹配限制；19.0 Odoo 付款文档不能直接用17/18旧教程替代。[S2][S5] 这些是状态/版本证据，不是已测催收效果。

## ② 🎯 业务方与架构师 Q&A

### Q1：财务后台显示 paid，为什么银行没有对应收入？

Stripe 的 paid 可以来自外部付款标记、credit balance、免收费/trial、credit note 清零等；`invoice.paid` 与关联 PaymentIntent 成功不是同一事件。[S1] 外部付款标记须有外部证据，不能再向客户扣一次。

建议分三层：**债务状态**（尚欠多少）、**真实资金事件**（何处收到多少）、**分配/调整**（哪些发票、抵扣、折扣或批准减免）。合法抵扣可以满足业务履约政策，但不是新增现金收入。

PayPal 状态定义本次取自官方搜索索引；直接抓取页面仅返回骨架，实施前须核验实际 API/version，不宣称本次已执行。[S3]

### Q2：少付一点就自动结清，能提高催收效率吗？

不能让模型自己决定差额上限或折扣。Dynamics 有部分付款折扣、尾差账户和 full settlement，取决于参数/业务同意。[S4] “完全结算”也可能包含折扣金额，不能据结清值报现金收入。

Stripe bank-transfer reconciliation 还考虑同币种整个 cash balance、引用和多个待收对象。自动部分 invoice reconciliation 需要配置与 invoice memo；Connect invoices 有独立限制。[S2] 未匹配资金不自动跨客户挪用；先查客户、币种、引用与权威余额。

### Q3：登记付款、银行对账与余款处置怎样闭环？

Odoo 19.0 明确：没有 outstanding accounts 时，付款登记不创建 journal entry、不更新 Amount Due；后续银行对账完成 Paid。[S5] 18.2 文档有特定 journal 配置直接 Paid 的例外，不能把旧例外当19.0通用保证，也不据此宣称功能删除。[S6]

Stripe 未分配现金应及时处理：aged funds 在75天后尝试退回，90天动作是转到商户 Stripe balance，不是又一次退款；新资金有自己的时间线。[S2] Agent 只提出归属/退款/人工方案，实际回读和批准后执行。

## ③ 🧭 可视化图解

按收款渠道与企业账本选方案。

```mermaid
flowchart TD
    A["B2B 应收自动化"] --> B{"权威来源"}
    B -->|Stripe付款与发票| C["Invoice + cash/payment + allocation"]
    B -->|PayPal与线下渠道| D["Hosted payment / external记录分开"]
    B -->|企业ERP| E["Dynamics/Odoo + 银行 + 批准调整"]
    C --> F["债务、现金和调整三层核对"]
    D --> F
    E --> F
    F --> G["匹配/催收提案，差额人工批准"]
```

财务控制不交给标签转换。

```mermaid
flowchart LR
    B["银行/PSP事件"] --> I["身份、币种与资金回读"]
    R["ERP/发票"] --> M["应收匹配服务"]
    I --> M
    M --> P["部分付款/余额/异常提案"]
    P --> H["财务权限与批准"]
    H --> A["幂等分配/调整"]
    A --> L["资金/债务/调整账本"]
    L --> C["催收与客户解释"]
```

防止重复流水变成重复收款或减免。

```mermaid
sequenceDiagram
    participant Event as 资金事件
    participant Match as 匹配服务
    participant Finance as 财务
    participant ERP
    Event->>Match: 原事件ID、客户、币种与金额
    Match->>Match: 去重与权威资金回读
    Match->>ERP: 查发票/已分配与批准调整
    ERP-->>Match: 尚欠金额和版本
    alt 差额或归属未知
        Match->>Finance: 提案与证据，不自动减免
        Finance-->>Match: 有权限的决定
    end
    Match->>ERP: 条件满足的幂等分配
    ERP-->>Match: 回读债务与实际分录
```

## ④ 📊 应收平台矩阵

| 路径 | 适用/生态 | 接入成本 | 风控与状态边界 | 费用/TCO |
|---|---|---|---|---|
| Stripe Invoicing + cash balance | Stripe账单/转账 | 事件、资金/credit区分、分配与例外 | Paid非现金证明；部分匹配有条件 | Invoicing、支付方式、退款等按当前地区报价；未测总费 |
| PayPal Invoicing + 外部账 | Hosted与线下并存 | 外部证据、状态映射与去重 | MARKED_AS_PAID/REFUNDED不是capture/refund | 实际PayPal交易与外部渠道分别核验，未测 |
| Copilot + Dynamics Finance | 已有企业财务 | 连接器/权限/参数/审核 | 部分settlement、折扣/尾差/减免须批准 | 平台/ERP、集成、人工与损失，未测 |
| Odoo 19.0 + bank reconciliation | 中型企业ERP | Journal/outstanding/provider配置 | 登记、分录、Due与对账不总同时变化 | 版本/部署/支付与运营报价，未测 |
| 专业代码 + 独立应收匹配服务 | 多渠道/ERP | 最大；持久分配账与控制 | 自主编排不等于核销权 | 模型/工具/事件/存储/人工，未测 |

这是控制与接入选择，不根据不同 paid 定义给平台匹配率排名。

## ⑤ 🧪 结清与现金算例

**合成同币种**：应收1000 = 真实分配收款900 + 批准折扣20 + 批准减免/核销80。账面结清1000，新增现金仍是900；减免的会计和法律效果按实际政策确认。

```text
尚欠 = 应收 - 已分配真实收款 - 合法抵扣 - 批准折扣/调整
过付款另入未分配余额，不能靠截成零隐藏
现金指标只取真实资金事件，并排除分配/重放重复计数
Provider已收、可用余额、商户银行payout分层展示
```

[七卡](../reports/2026-12-20-commerce-selection/receivables/index.html)封存合成分录，未执行任何真实核销/银行访问。TCO 计入平台、支付、人工、错配与批准减免损失；不能用“结清金额增加”替代现金或 DSO 改善。

## ⑥ 🛠️ 上线 Checklist

- [ ] 明确 invoice/debt、cash、allocation/adjustment 权威。
- [ ] 外部付款标记有独立真实证据且不再扣款。
- [ ] Cash balance、credit balance 与billing credits分开。
- [ ] 原资金事件去重，同客户同币种匹配。
- [ ] 部分匹配、Connect与journal配置独立验收。
- [ ] 折扣、尾差、full settlement、核销有分级权限。
- [ ] 未分配/过付款不被静默写成零余额。
- [ ] 银行流水、PSP余额与payout不混作同一到账。
- [ ] 发票合法抵扣可结清，但不是新增现金。
- [ ] 版本状态/页面索引证据不伪称API实测。
- [ ] 长期余款、失败退款与重新分配有人工闭环。
- [ ] 保留全部失败/争议与真实现金分母。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Stripe invoice lifecycle](https://docs.stripe.com/invoicing/overview?locale=en-GB) 与 [pay API](https://docs.stripe.com/api/invoices/pay?locale=en-GB)，当前页面版本 2026-12-16.endive。
- [S2 Bank-transfer reconciliation](https://docs.stripe.com/payments/customer-balance/reconciliation?locale=en-GB)。
- [S3 PayPal concepts](https://developer.paypal.com/invoicing/core-concepts/) 与 [reference](https://developer.paypal.com/invoicing/reference/)，本次状态定义采用官方索引，页面正文直取不足。
- [S4 Dynamics partial payments](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-receivable/customer-payments-partial-amount)，当前正文更新 2026-09-01。
- [S5 Odoo19.0 payments](https://www.odoo.com/documentation/19.0/applications/finance/accounting/payments.html)。
- [S6 Odoo18.2 payments](https://www.odoo.com/documentation/saas-18.2/applications/finance/accounting/payments.html)，旧版、特定配置证据。

AI 辅助架构研究，非会计/法律意见；未访问客户资金或账户。
