# AI SaaS预付额度：Stripe Credits、Metronome和Orb能否直接当运行时硬限额？

**语言**：中文 | [English](ai-saas-prepaid-credits-runtime-spending-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 17  
[交互H5](../reports/2026-12-21-commerce-selection/saas-prepaid/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/saas-prepaid/index.html)

## ① 📌 核心选型结论速览

**计费余额、当前可用额度、发票抵扣、已收现金和运行时准入是不同账。** 预付/赠送credits可以支撑AI SaaS，但“余额告警到了再停”不自动等于零超支的并发硬闸。

| 需求 | 优先路径 | 验收边界 |
|---|---|---|
| Stripe既有metered subscription抵扣 | Stripe Billing credit grants | 当前只适用规定Meters用量；不是现金/客户发票余额/通用钱包 |
| 复杂企业commit/多产品额度与支付联动 | Metronome，必要时结合Stripe | access与invoice schedule、payment gate、scope/priority分别配置 |
| 以自定义credit currency驱动产品权限 | Orb prepaid ledger/alerts + 应用准入 | active blocks、事件乱序、摄取最终一致和本地执行控制 |
| 严格运行时成本约束 | 计费服务 + 经过验证的准入/预算预留设计 | 并发、在途成本、迟到用量与最终账单都需对账 |

没有真实充值、grant、订阅或调用；费用/超支率/时延/转化均 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：给客户100美元billing credits，就能抵扣席位费、税和任何发票吗？

不能。Stripe Billing credits与customer invoice balance、cash balance不同；当前credit grants适用通过Meters上报的metered subscription items，不适用licensed价格、一次性发票/费用或legacy Usage Records等列明分支。还要匹配币种、period_end/有效期及最终化时可用余额。[S1]

Credits在invoice finalization时抵扣；preview/draft上看到相同credit不代表每张未来发票都能用，先finalize的发票可能先消耗。优先级也不是永远“赠送先用”——按priority、到期等实际规则。[S1]

官方还明确不允许把这类billing credits做礼品卡、通用stored value、第三方付款或绑定数字钱包。[S1] 不要把SaaS计费工具误设计成支付账户。

### Q2：Metronome prepaid commit存在，是否就证明先收到了钱？Stripe和Metronome必须二选一吗？

不是。Metronome的access_schedule与invoice_schedule独立：可按时间先给额度并用Net terms开票，也可使用适用的payment-gated流程等支付成功才释放。当前文档还分别标记部分Checkout/payment-gated subscription路径为private/public preview，不能统一当GA。[S2]

Stripe官方把Metronome作为高级用量/credit/合同计费，与Stripe收款/税等组合。既有Stripe Subscriptions也可保留seat/flat billing，Metronome另处理usage，客户可能在同一Stripe Customer下收到分开的订阅和usage发票。[S3] 因而不是两家能力重复的简单替换。

每类usage应有明确rating/credit应用权威，别在两套账里各消耗/抵扣一次。充值、付款成功、额度可用、使用抵扣与退款恢复分别回读；企业获批Net terms和免费赠送也不是错误，关键是符合明确商业政策。

### Q3：余额耗尽webhook触发停用，为什么还可能误停或有少量超用？

Orb官方说明depleted/recovered webhook不保证顺序，收到后应查当前余额/当前active blocks，而不能直接按旧事件开关权限。实时余额反映的是**已摄取**用量；文档也明确最终一致可能带来停用前少量超用。[S4]

Stripe usage alerts在上报用量后评估，billing thresholds也可能略超阈值才出账；spend/low-credit alerts当前页还要求preview准入。[S5] Metronome的低余额/自动充值也需本产品检查entitlement，不能把账单/通知本身当原子准入。[S6][S7]

若业务承诺严格硬cap，就在执行昂贵模型/工具前有经验证的并发准入、在途预算与成本边界，完成后结算并与账单对账。不能仅靠过期缓存或异步告警承诺零超支；也不能在没有明确充值授权时自动给客户买更多credits。

## ③ 🧭 直观可视化图解

先决定商业额度与严格执行边界，再选计费引擎。

```mermaid
flowchart TD
    A["AI SaaS额度业务"] --> B{"主要计费需求"}
    B -->|Stripe计量订阅抵扣| S["Billing credit grants"]
    B -->|企业commit/多产品/支付门禁| M["Metronome + 适用收款系统"]
    B -->|自定义credits与产品权限| O["Orb ledger/active balances"]
    S --> C["scope/币种/有效期/实际用量与付款政策"]
    M --> C
    O --> C
    C --> H{"是否承诺严格运行时cap?"}
    H -->|是| G["独立验证并发准入/在途成本/对账"]
    H -->|否| E["明示容忍超用/告警与恢复政策"]
```

不要让模型自己解释余额后决定充值或放行。

```mermaid
flowchart LR
    U["客户计划/额度/充值授权"] --> P["商业政策与有效权益"]
    P --> G["运行时准入/在途预算"]
    G --> R["AI模型/付费工具执行"]
    R --> V["真实usage/价格版本/幂等事件"]
    V --> B["Stripe/Metronome/Orb计费权威"]
    B --> I["发票/credit抵扣"]
    I --> C["收款/退款原系统"]
    B --> G
    C --> P
    B --> A["告警/余额回读/对账与人工异常"]
```

旧depleted事件不能覆盖已成功充值后的当前状态。

```mermaid
sequenceDiagram
    participant Customer as 客户
    participant SaaS
    participant Billing
    participant Payment as 收款方
    Customer->>SaaS: 明确购买额度/适用自动充值授权
    SaaS->>Billing: 按批准合同/额度scope创建流程
    Billing->>Payment: 适用收款请求
    Payment-->>Billing: 原始付款状态
    Billing-->>SaaS: 余额/权益变化事件
    SaaS->>Billing: 回读当前active balance与scope
    SaaS->>SaaS: 按付款政策和运行时准入决定服务
    Billing-->>SaaS: 晚到的depleted/recovered
    SaaS->>Billing: 再查当前状态，不盲覆盖
    SaaS-->>Customer: 可用/待付款/待生效/不足分别呈现
```

## ④ 📊 多平台横向选型决策矩阵

| 路径 | 应用/生态 | 接入成本 | 关键风险/运维边界 | TCO |
|---|---|---|---|---|
| Stripe Billing credits | Stripe Meters计量订阅 | grant/适用price/余额/最终化/反向流程 | 非licensed/通用钱包；preview非预留；credit note不自动恢复grant | Billing/收款、用量上报、权益/准入与客服 |
| Metronome + 收款方 | 企业commit/多wallet/复杂rate card | schedule/payment gate/product scope/优先级/账单映射 | 先给额度不一定已付款；preview/单位/充值scope需核验 | 计费平台+收款税费+适配/运行/对账 |
| Orb prepaid | 自定义currency/试用/额度权益 | ledger entries/active blocks/alerts/产品状态 | 乱序/到期/未来block/最终一致；应用仍控制访问 | 平台/收款、事件、低延迟准入与异常 |
| 仅异步告警停用 | 可容忍有界超用的模型 | 实施较简单 | 不能不测就承诺硬cap/零超支 | 初始简单但超用、误停与客服成本未测 |

Stripe Credit Note不退回已抵的credit grant，需按批准政策另建grant；void invoice又有不同恢复/过期语义。[S1] 不把贷项、额度恢复与现金退款混成一个按钮。

## ⑤ 🧪 并发预算、成本与7-Card

**合成准入示例**：有效预算100 units，五个并发请求各需最多30 units、没有额外授信。

```text
都只读余额100然后执行：总上界150，不能据此承诺不超100
若经验证的准入系统逐笔预留：
最多先接纳3×30=90，第四/第五笔等待或明确拒绝
完成后按实际成本结算/释放，并处理迟到用量与价格版本
这是设计算术，不是已实现或实测的硬cap
```

```text
TCO = billing/rating + payment/tax + metering/ledger + admission/runtime
    + expiry/refund/reconciliation + support/overage risk
实际事件延迟、超支率、误停率、硬cap正确性、费用：not_measured
```

Orb教程的每credit价格/Pro月费、Metronome示例的换算率，都是**教程产品示例**，不是Orb或Metronome平台官方售价；本篇不挪用为 `official_list_price`。

[H5三场景](../reports/2026-12-21-commerce-selection/saas-prepaid/workbench.html)覆盖不适用席位费、按schedule先给额度、充值后晚到耗尽事件；[七卡](../reports/2026-12-21-commerce-selection/saas-prepaid/index.html)为准备度，不报虚构吞吐/省钱数字。

**当日能力跟踪**：现读文档区分Metronome定时释放与payment gating、部分preview；Stripe低credit/spend alert仍需preview，Orb明确提示最终一致超用。[S2][S4][S5] 不把“实时更新”宣传成原子硬cap或当日GA。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 定义计费currency/credits单位、价格版本及适用产品。
- [ ] 区分billing credits、invoice balance、cash与运行时预算。
- [ ] Stripe当前Meters/价格类型/period_end/币种等条件满足。
- [ ] Preview/draft余额不当每张发票的独立预留。
- [ ] Metronome access/invoice/payment gate与企业Net terms政策一致。
- [ ] 付费先到账、赠送、定时授信等分支不混淆。
- [ ] 每类usage/rating/credit应用有明确权威，不重复抵扣。
- [ ] 充值与自动充值有明确范围、上限和失败处理。
- [ ] 当前active blocks与未来/过期额度分开。
- [ ] 乱序/重复/迟到事件回读当前状态，不盲开停。
- [ ] 严格cap有真实并发/在途/成本上界验证，不靠单个告警。
- [ ] Credit Note、void、grant恢复和现金退款分别审批/对账。
- [ ] 明示可能的有界超用/误停与人工恢复责任。
- [ ] 真实grant/充值/模型成本/生产测试另行批准；本研究未做。

**官方来源，访问于2026-12-22 BJT**

- [S1 Stripe Billing credits](https://docs.stripe.com/billing/subscriptions/usage-based/billing-credits.md?locale=en-US)
- [S2 Metronome credits/commits/schedules](https://docs.metronome.com/guides/pricing-packaging/apply-credits-and-commits/create-a-pre-paid-commit)
- [S3 Stripe与Metronome集成](https://docs.stripe.com/billing/how-metronome-works-with-stripe.md?locale=en-US)
- [S4 Orb产品访问/最终一致](https://docs.withorb.com/self-serve/product-access)
- [S5 Stripe alerts/thresholds](https://docs.stripe.com/billing/subscriptions/usage-based/monitor.md?locale=en-US)
- [S6 Metronome预付模型](https://docs.metronome.com/guides/pricing-packaging/billing-model-guides/prepaid-credits)
- [S7 Metronome充值阈值](https://docs.metronome.com/guides/customers-billing/optimize-customer-experience/prepaid-balance-thresholds)

AI辅助方案研究，无真实客户/额度或支付操作；未绘制替代服务图标。
