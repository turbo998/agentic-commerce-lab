# SaaS 失败付款 Agent：重试、欠款与续费权威选型 FAQ

**语言**：中文 | [English](saas-failed-payment-recovery-renewal-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 29  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/dunning/index.html)  
**口径**：官方retry契约 + `synthetic`；实际Charge/recovery/续费/时延/TCO `not_measured`。

## ① 📌 核心选型结论速览

**安排重试不是执行Charge，预计挽回不是收款，也不产生新的续费同意。** Agent解释原因/引导官方付款更新；由明确的retry owner控制原invoice，避免平台与自建双重重试。

- **Stripe**：hard declines等不自动执行；attempt_count可能随未执行的计划增加。Subscription/customer默认method优先级不同。[S1]
- **PayPal**：具体Subscriptions retry/threshold/欠款规则不能与泛化intelligent-retry介绍强等价；本次正文不足，采用官方索引。[S2]
- **Paddle**：当前Payment Recovery只适用auto-collected；manual invoices不自动retry/pause/cancel。旧Retain设置与2026-12-11后流程有差异。[S3]
- **自建控制**：原付款/授权、customer cancellation、业务权益与欠款账分开，未知Charge先回读。

**当前能力追踪**：Paddle当前12月17日配置指南区分新旧Retain、sandbox/live能力和可配置window；不把旧固定30天或vendor recovery宣传当本次实测。[S3]

## ② 🎯 业务方与架构师 Q&A

### Q1：attempt_count=3，是否代表已经扣过3次？

不一定。Stripe hard decline时仍可安排retry并增加count，但只有检测到新payment method后才执行；未执行不创建新Charge。[S1] 合成3个计划计数、1个实际Charge不能当3次扣款或3个成功率样本。

Recovery指标以实际付款/退款/失败事件和原invoice为准。Agent不从计划、邮件点击、更新表单或预测分数生成收款事实。

### Q2：换了卡还失败，可以让Agent不断capture吗？

不要。Stripe重试按subscription default、source、customer default等优先级；只改customer default时可能仍试subscription的旧method。[S1] 硬拒绝、所需认证、India-issued等有独立约束，不能靠换工具绕过。

选一个retry owner，手工/Agent override须有权限与provider协调。付款详情由客户在官方界面更新；更新/认证结果、原invoice和实际payment状态分别核验。取消续费与合法旧欠款收取也要区分，不能自动创建新subscription抵消取消。

### Q3：Paddle manual invoice或取消的客户，可按同一dunning流程处理？

不能。Paddle manual subscriptions逾期后不运行该自动retry/pause/cancel；auto subscriptions才按配置恢复窗口处理。Window可1–30天，并最晚在下一billing date前一天结束；canceled subscriptions不能直接reinstated。[S3]

PayPal具体guide描述失败threshold、outstanding balance与cancel后停止重试，另可按支持方式处理余额；较新的泛化guide描述intelligent scheduling，不能据此假定具体产品的固定日程/次数已取消。[S2] 未核验实际版本前明确不确定性。

业务grace/entitlement由SaaS政策决定；past_due、暂停、取消和账户存储payment method不是同一状态。

## ③ 🧭 可视化图解

按collection模式与原provider选择。

```mermaid
flowchart TD
    A["SaaS付款失败"] --> B{"Collection/provider"}
    B -->|Stripe| C["Decline/method priority/原retry owner"]
    B -->|PayPal| D["具体subscription/threshold/余额"]
    B -->|Paddle自动| E["当前recovery window与outcome"]
    B -->|手工invoice| F["企业欠款/人工follow-up"]
    C --> G["原授权、取消、invoice与资金重验"]
    D --> G
    E --> G
    F --> G
```

计划、用户动作和资金分账。

```mermaid
flowchart LR
    I["原invoice/失败事件"] --> R["明确retry owner"]
    R --> P["计划/实际attempt区分"]
    P --> H["客户官方method/认证更新"]
    H --> G["原授权/取消/当前method核验"]
    G --> C["原payment实际Charge"]
    C --> L["资金/欠款/退款账"]
    L --> E["权益/grace/取消政策"]
```

未知或不能重试不直接扣款。

```mermaid
sequenceDiagram
    participant Agent
    participant Billing
    participant Customer
    participant Funds
    Agent->>Billing: 原invoice/失败/current retry状态
    Billing-->>Agent: Decline与method/权限/collection模式
    alt 缺method或需要客户动作
        Agent->>Customer: 官方更新/认证与原因
        Customer-->>Billing: 真实动作
    end
    Billing->>Billing: 取消/授权/重试资格重验
    alt 不可重试或结果未知
        Billing-->>Agent: 不额外Charge，回读/人工
    else 条件满足
        Billing->>Funds: 单一owner的幂等原支付重试
        Funds-->>Billing: 实际结果，不是schedule
    end
```

## ④ 📊 平台矩阵

| 路径 | 场景 | 接入成本 | 权限与状态边界 | TCO |
|---|---|---|---|---|
| Stripe Smart Retries | 支持付款方式/原invoice | Config、method层级、事件/原资金 | Hard declines、local methods/India/Connect各异；count非Charge | Billing/支付/退款/运行，未测 |
| PayPal Subscriptions | PayPal订阅/欠款 | 实际版本、threshold、余额与取消 | Indexed specific/general guide不强等价；欠款非新续费 | 商户/处理/人工，未测 |
| Paddle Payment Recovery | Auto-collected Billing | 新旧Retain、window/outcome、官方UI | Manual不适用；cancel不能直接恢复 | Paddle/Retain/运行/损失，未测 |
| 自建retry协调 | 多渠道/ERP | 最大；retry owner/幂等/账本 | 不并行双重charge，不绕认证/取消 | Tools/hosting/人工/补偿，未测 |
| Manual invoice follow-up | B2B手工收款 | 原invoice/催收/合法调整 | 不强套自动dunning或擅自改权益 | 人工/ERP/错账，未测 |

公开retry策略不是实测recovery率或通用最佳日程；不报价未核验的统一费用。

## ⑤ 🧪 指标与完整成本

**合成**：scheduled/count=3、actual Charges=1、successful collections未知。分母不能用计划count代替真实attempts，不将unknown写0。

```text
回收现金 = 原失败invoice关联的真实收款 - 相关实际退款/回退
增量贡献按可比cohort与费用/人工/损失测量，不只看预测
TCO = 平台/支付/运行 + 人工 + 有依据的错扣/退款/恢复成本
retry settings、consumer consent与权益政策各有权威
```

[七卡](../reports/2026-12-20-commerce-selection/dunning/index.html)没有实际新卡、订阅或付款。Paddle旧vendor百分比宣传不是本次测得数字。

## ⑥ 🛠️ 上线 Checklist

- [ ] 明确auto/manual collection与原provider。
- [ ] 原invoice、Charge与planned count分开。
- [ ] 单一retry owner、手工override有权限/协调。
- [ ] Method优先级与更新位置正确。
- [ ] 硬拒绝/认证/地区/方式不被绕过。
- [ ] 用户更新/表单不直接宣称收款。
- [ ] 取消新续费与合法旧欠款区分。
- [ ] Paddle新旧设置/window/manual边界核验。
- [ ] 版本/泛化营销介绍不当具体产品保证。
- [ ] 原payment未知先回读，不另扣。
- [ ] Entitlement/grace与资金/欠款分层。
- [ ] 未测recovery/转化/延迟/成本保持null。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Stripe retries](https://docs.stripe.com/billing/revenue-recovery/smart-retries?locale=en-GB)。
- [S2 PayPal specific](https://developer.paypal.com/subscriptions/payment-failure-retry/) 与 [general](https://developer.paypal.com/api/handle-payment-failures/)，官方索引、具体正文直取不足。
- [S3 Paddle configuration](https://developer.paddle.com/build/retain/configure-payment-recovery-dunning/)，当前新旧设置分开。

AI辅助商业架构研究，非真实扣款/续费/ROI承诺；合同与账户配置另核验。
