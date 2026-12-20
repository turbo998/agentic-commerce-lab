# 零售支付争议：证据助手、退款协调与资金权限选型 FAQ

**语言**：中文 | [English](retail-payment-dispute-refund-evidence-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 13  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/fund-disputes/index.html)  
**口径**：官方资料 + `synthetic` 零售案件；胜诉率、重复补偿率、费用与时延 `not_measured`。

## ① 📌 核心选型结论速览

**证据汇编可以用 Agent；接受争议、提交不可修改的答复与发起退款是资金动作，必须独立授权。** 客服结束对话、客户声称撤诉和平台 Under review 都不等于案件终态。

- **Stripe 直接收款**：按具体 dispute ID、真实截止时间与已有退款状态处理；Smart Disputes 是辅助，不保证胜诉。[S1][S2]
- **PayPal 原交易**：按 lifecycle、allowed response options 与案件 deadline 选择动作，不照搬卡网络争议状态。[S3]
- **MoR 托管交易**：平台可能自行接受或反驳争议；自有 Agent 应协调并回读，不另行重复补偿。[S4]
- **证据原则**：只引用真实订单、履约、合同和客户沟通；缺证据明确标记，不能生成假的签收、使用记录或授权证明。

**能力追踪**：当前 Stripe 文档将 Smart Disputes 的可用性、证据准备与 auto-respond 开关分开；可用响应且开关启用时才按其流程提交。[S2] 当前 PayPal 官方索引说明发送消息未必解除等待卖家证据状态。[S3] 没有声称当日新发布或本商户已启用。

## ② 🎯 业务方与架构师 Q&A

### Q1：客户说已经撤诉，能否直接关闭案件或退钱？

不能仅信聊天文本。Stripe 官方说明即便客户声称撤回，若要追回资金仍需在期限内提交证据。[S1] 回读平台案件状态，并关联原付款、既有退款及争议金额。

同一付款可能有多个部分争议，每个 dispute ID 都需独立处理。[S5] 不能按 payment ID 粗暴去重掉不同案件，也不能为每个重复通知再退一次钱。

### Q2：退款 pending 时又发生争议，为什么不能再退一遍？

银行扣款类付款存在退款与争议双重补偿风险。Stripe 的 `charge_for_pending_refund_disputed` 表示退款等待中发生争议，其指引是处理争议而非重复退款。[S6]

资金账本按唯一真实事件记录退款、争议扣款与追回。重复 webhook 不重复记账；真实发生的两笔资金损失也不能因为属于同一付款而被隐藏。终态、费用与回收金额分开计量。

### Q3：AI 自动准备证据，是否可以自动发送或接受争议？

模型摘要必须核对订单、原始履约与发行方文件。Stripe 接受争议不可撤销，初始答复发送后不能补改；auto-respond 与选择 Smart Disputes 不是同一配置。[S1][S2] 有权人员或已明确批准的政策决定动作，模型置信度不能代替。

PayPal 接受 claim 会使案件以买家有利结果关闭并退款；可接受类型要查 allowed response options。[S3] 有些 API 方法为 limited release，不能仅凭文档出现就声明生产可调用。先保存草稿、审查缺项与截止时间，再执行被批准动作；未知提交结果先回读，不能盲目二次发送。

## ③ 🧭 可视化图解

先识别资金与案件责任系统。

```mermaid
flowchart TD
    A["零售争议/退款请求"] --> B{"原交易由谁负责?"}
    B -->|Stripe 直接收款| C["Stripe dispute + 原退款回读"]
    B -->|PayPal| D["PayPal lifecycle / allowed options"]
    B -->|MoR| E["平台资金与争议状态"]
    C --> F["真实证据与当前截止时间"]
    D --> F
    E --> F
    F --> G["有权批准 → 提交/接受/人工"]
```

证据层与资金动作分权。

```mermaid
flowchart LR
    O["订单/履约/合同/沟通原文"] --> A["Agent 汇编与缺项标记"]
    A --> V["事实与政策核验"]
    V --> H["资金动作批准"]
    H --> P["PSP/MoR 争议操作"]
    P --> R["原案件/付款/退款回读"]
    R --> L["唯一事件资金账本"]
    L --> C["CRM 可审计状态"]
```

提交未知时不制造第二次资金动作。

```mermaid
sequenceDiagram
    participant Agent as 证据 Agent
    participant Gate as 核验/批准服务
    participant PSP
    participant Ledger as 资金账本
    Agent->>PSP: 读取指定案件、截止时间及原退款
    Agent->>Gate: 真实证据引用与缺项
    Gate->>Gate: 审查事实、权限与动作
    Gate->>PSP: 已批准提交或接受
    alt 结果未知
        Gate->>PSP: 原 dispute ID 回读
        Gate-->>Ledger: 未知，不重复退款/提交
    else 平台终态已核验
        PSP-->>Ledger: 唯一扣款/退款/追回事件
        Ledger->>Ledger: 幂等记账，不隐藏真实损失
    end
```

## ④ 📊 平台与动作决策矩阵

| 路径 | 适用场景 | 接入成本 | 风控与不可逆边界 | 生态覆盖 | 费用 / API 成本 |
|---|---|---|---|---|---|
| Stripe 直接 Disputes API | 原 Stripe 交易 | 案件、证据与事件映射 | due_by、submission state、原退款；初始提交不可补改 | 具体原交易与 API 支持 | 案件/提交/工具费按合同，未核验金额 |
| Smart Disputes | 合格 Stripe 卡争议 | 配置与证据审核 | AI 数据仍需准确；auto-respond 单独控制；发行方裁决 | 实际资格与响应可用性 | 文档说明 win 才收该工具费；其他费用另核验 |
| PayPal Disputes | 原 PayPal 交易 | lifecycle 与 allowed options 适配 | 接受 claim 退款；消息不是完整证据；limited-release 方法分开 | 具体账号/案件/方法 | 合同与运营，`not_measured` |
| MoR 托管争议 | Managed Payments 等托管交易 | 平台协调与产品支持 | 平台可能主动操作；不重复补偿 | 具体 MoR 合同 | 争议收到/预防等费可能仍有，未核验 |
| CRM + Copilot Studio / Foundry | 案件解释、草稿与人工协作 | 平台、连接器与事实来源 | 不伪造证据，不自行扩大退款/提交权限 | 已支持 CRM/PSP/订单接口 | 平台 + 模型 + 人工 + 运维，未测 |

这里不使用客服自动解决率推导资金安全，也不把 AI 证据准备当作法律/网络裁决。

## ⑤ 🧪 成本与 7-Card

```text
单案件完整成本 = 争议/预防/提交工具费用 + 人工/模型/资料处理
               + 履约与真实资金损失 - 已核验资金追回
真实资金事件按唯一 ID 幂等；不同真实损失不因同一付款被抹掉
案件结果、退款终态、追回与客户再次联系分别记录
无完整数据或分母：not_measured，不把 Under review 算胜诉
```

按原因、平台、金额范围与既有退款分层，保留缺证据、人工、超时与失败案件。使用平台真实截止时间，不把文档中的典型天数当所有案件的固定 SLA。

[七卡](../reports/2026-12-20-commerce-selection/fund-disputes/index.html)提供草稿、资金批准与重复补偿的计划验收。没有真实客户资料、证据上传或争议操作。

## ⑥ 🛠️ 商业上线 Checklist

- [ ] 原付款、每个案件与既有退款正确关联。
- [ ] 不按 payment ID 隐藏多个合法部分争议。
- [ ] 截止时间与允许动作来自当前平台案件。
- [ ] 模型不制造签收、使用或授权证据。
- [ ] 摘要与原始订单/履约/发行方文件可核对。
- [ ] 接受、最终提交与退款有独立有权批准。
- [ ] 提交未知先回读，不盲目重复发送。
- [ ] pending refund 与 dispute 协调，防双重补偿。
- [ ] MoR 主动动作与自有程序不竞争；资金事件幂等记账。
- [ ] 胜诉、退款、追回与完整成本均按真实结果记录。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Stripe responding](https://docs.stripe.com/disputes/responding?locale=en-US)。
- [S2 Smart Disputes](https://docs.stripe.com/disputes/smart-disputes?locale=en-US)。
- [S3 PayPal Disputes](https://developer.paypal.com/api/disputes/)，本轮官方索引核验；直接页面正文未取得。
- [S4 Managed Payments disputes](https://docs.stripe.com/payments/managed-payments/how-it-works?locale=en-US)。
- [S5 Stripe Disputes API](https://docs.stripe.com/disputes/api?locale=en-US)。
- [S6 Stripe refunds](https://docs.stripe.com/refunds?locale=en-US)。

AI 辅助研究；具体案件需专业运营/法律审查，本报告不是胜诉保证或真实案件处理。
