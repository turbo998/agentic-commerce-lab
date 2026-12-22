# 跨境退款对账：买家币种、商户结算与平台汇兑余差选型

[English](cross-border-refund-presentment-settlement-remainder-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪度报告](../reports/2026-12-22-commerce-selection/refund-fx-reconciliation/index.html)

## ① 摘要：退回相同买家金额，不保证商户扣款相同

**先确认具体换汇产品和责任方，再解释退款。** Shopify 本币退款文档在需要换汇时使用当前汇率；Stripe Adaptive Pricing 说明以 integration currency 发起退款、按原交易汇率退回买家付款币种；Adyen for Platforms 所引换汇试点用 `Remainder` 指定 user/platform 承担余差。这是产品限定契约，不是通用“原汇率退款锁”。[S1–S8]

**合成案例**：跨境零售已结算后发生全额退款。支持看到买家币种退款金额相同，财务却看到结算币扣款不同；平台还需判断余差由谁承担。Agent 应解释并提出获准核对，不为保护商户汇损而少退，也不承诺退还发卡行费用。

本专题研究**presentment、integration、settlement 三种币种间退款会计及责任**，不是套保、远期/FX 报价或余额退款去向专题。未执行套保、转账、退款或客户账户操作。案例为 `synthetic`、`independently_reproduced=false`，商业 KPI 为 `null / not_measured`，不是模型 benchmark。

证据访问 **2026-12-23 BJT**，均为已读官方一手正文。Shopify/Stripe 为滚动指南；**Adyen 所引平台换汇功能明确为 pilot / limited availability**，不能泛化成 Adyen 全产品 GA，页面 metadata 也不当新首发日。主体、方式、币种、UI 和账户配置分别核验。

## ② Q1 / Q2 / Q3：确认币种角色和产品专属退款规则

### Q1：客户收到哪个金额，商户用哪个余额承担？

至少记录原 charge/presentment 金额币种、适用时 integration 金额币种、商户 settlement 金额币种、退款范围和原付款引用。客户银行卡/账户币种还可能是第四种。发卡行 FX/跨境费不由商户支付提供方控制；即使 presentment 金额相同，也不能证明客户账户币种账单完全相同。[S2][S3]

Shopify 明确原方式、原付款币种退款；需要换汇时用**当前汇率**，销售用手工汇率也如此。因此商户 payout 币成本可较原收入产生汇损/汇益。原换汇费和卡费不退，所引指南说明退款不再额外收换汇费；不能把此费则套给其他 PSP/产品。[S1][S2]

客户应退权益与商户汇损是不同记录，不能因 payout 币变动静默改小已批准退款。会计、退货条款、税以及独立补偿由责任团队审核。

### Q2：Stripe 是否全部原汇率退，或所有退款都是现汇？

**两种泛化都不成立。** Stripe Adaptive Pricing hosted-Checkout 指南明确商户以 **integration currency** 退款，Stripe 按**原交易汇率**退买家付款币种。`presentment_details` 与 Checkout Session / PaymentIntent 的集成金额分开；应保存映射，不能在所有集成中把 `amount_total` 改名为买家实付金额。[S4]

该条款不保证所有 Stripe 支付、所有集成或商户 integration→settlement 后续换汇。所引 hosted 指南排除 manual capture 及 Elements + Payment Intents，仍有地区/产品资格；integration 不是 settlement 币时仍可能收标准换汇费。不能编造额外退款保护期限：该页的 checkout 汇率保证与退款条款是不同约定。

Stripe Revenue Recognition 文档演示收款与退款汇率变化的汇损，是**会计例子**，不是所有退款执行契约。本研究不沿用例子数字或其中不一致币种标签；采用实际 balance transaction、报表和具体产品。会计例子和 Adaptive Pricing 例外都不能泛化到对方。[S5]

### Q3：Adyen 平台余差谁承担，什么证据才算入账？

所引 Adyen for Platforms 试点退款可按当前汇率加 markup 再换汇。买家 processing 币退款与 user settlement 币扣款可能出现余差；`Remainder` split 可记 user 或平台，未明确时文档称记入 liable balance account。**技术默认分配不等于业务有权让卖家承担损失**；必须核对平台/卖家协议和批准责任方。[S6][S7]

平台承担指南说明保留两币种原金额，将余差记平台 liable account。需已配置币种、已 capture、相应 account-holder capability、Checkout 集成和事件接收；不是每个商户账户通用功能。本文说明责任，不提供可执行退款 payload。

Adyen 会计报告区分 **transfer**（待定生命周期）与 **transaction**（已入余额账的资金移动），明确退款有新的 Transfer Id，不能用它直接关联原付款。应保留原付款/退款引用和应用关联，不假设捕获和退款可用同一 Transfer Id join。API/webhook 跟当前状态，Balance Platform Accounting Report 做每日已入账核对。平台余额已记账也不等于买家银行可见到账。[S8]

## ③ 三幅图：换汇决策、端到端核对与授权时序

使用逻辑责任框，不使用自创厂商图标；箭头是证据流，不保证跨系统原子结算。

### 退款换汇决策树

原支付产品决定币种契约；责任不明先暂停提案。

```mermaid
flowchart TD
    A["合成已批准退款请求"] --> B{"原支付产品和币种映射已核验？"}
    B -->|否| H["人工核对，不猜汇率承诺"]
    B -->|是| C{"具体产品是哪种？"}
    C -->|Shopify 本币退款| D["保留买家币种，需要时当前汇率"]
    C -->|Stripe Adaptive Pricing 合格流程| E["集成币退款，买家换汇按原率"]
    C -->|Adyen 平台换汇试点| F["核验试点和获准余差承担方"]
    C -->|其他或未知| H
    D --> G["批准买家金额、商户扣款口径和费用"]
    E --> G
    F --> G
    G --> I["原责任方单路退款，核对事件与已入账余额"]
```

### 端到端架构

买家权益、商户结算影响、平台/卖家分配分账但关联。

```mermaid
flowchart LR
    subgraph CP["控制面"]
        U["买家与支持"] --> A["Agent 解释"]
        A --> P["退款政策和业务批准"]
        T["提供方产品与责任协议登记"] --> P
    end
    subgraph DP["退款与会计数据面"]
        O["原订单与币种角色快照"] --> V["确定性退款校验"]
        P --> V
        V --> L["退款案件与唯一尝试"]
        L --> R["原支付责任方适配器"]
        R --> E["提供方状态事件与查询补偿"]
        E --> B["买家币种义务账"]
        E --> S["商户结算与费用账"]
        E --> F["平台/卖家余差账"]
        Q["提供方已入账报表"] --> S
        Q --> F
    end
    B --> N["证据化状态与财务例外"]
    S --> N
    F --> N
    N --> U
```

### 授权与退款/订单时序

发起退款、资金入账和买家可见收到分开。

```mermaid
sequenceDiagram
    participant C as 客户或支持
    participant A as Agent
    participant V as 退款与币种校验
    participant P as 业务财务批准
    participant R as 原支付责任方
    participant L as 订单与会计账本
    C->>A: 申请解释或获准补救
    A->>V: 订单、原产品和币种引用
    V->>L: 读取原支付和已退金额
    V->>P: 买家金额、汇率规则、费用和余差责任
    P-->>C: 说明退款范围，不承诺银行FX
    P->>L: 保存批准范围与唯一尝试
    P->>R: 只经原责任方提交
    R-->>L: 退款引用和当前状态
    R-->>L: 后续事件和已入账报表
    L->>L: 核对买家、结算、费用与余差
    L-->>C: 当前状态或获准例外
```

## ④ 对比矩阵：产品换汇与会计责任

| 路径/证据 | 适配场景 | 集成 | 风险/前提 | 生态边界 | 成本口径 |
|---|---|---|---|---|---|
| Shopify 本币退款 | Shopify 商户原付款售后 | 原订单/付款、买家币种和 payout 报告 | 需要时当前汇率，原费不退，手工销售汇率不锁退款 | 买家退回与商户结算汇损分开 | 原费保留和实际汇变；所引指南退款无新增换汇费 |
| Stripe Adaptive Pricing 合格 hosted 流程 | 使用该本币定价产品的商户 | 集成币与 presentment_details、合格 Checkout 和账户设置 | 不外推 manual capture、Payment Intents/Elements 或后续结算换汇 | 原率买家换汇是产品规则，不是通用套保 | 买家承担 Adaptive 费与标准费用分列；集成/结算不一致仍可能收费 |
| Stripe 通用会计证据 | 财务核对具体支付产品 FX | Balance transaction/报表与收入确认配置 | 会计例子不定义所有退款 API 执行汇率 | 确认收入、余额移动和买家收款分层 | 报表/会计资格及实际费用、汇损益 |
| Adyen 平台换汇试点 | 已获准且责任明确的平台 | 配置币种、capture、能力、Remainder 与报表 | 试点、现汇/markup、默认 liable 记账未必等于协议 | user 扣款、买家收款和平台余差分开 | 合同 markup、退款运营和责任分配，无已核验统一数值 |

同一付款只由原责任方退；Shopify 和底层 PSP 直退不是同一补救的两条并发尝试。未建立最便宜或普遍 FX 中性的路径。

## ⑤ 成本收益：保留币种维度，官方费用单列

[七卡报告](../reports/2026-12-22-commerce-selection/refund-fx-reconciliation/index.html)为合成架构，不是模型/商业 benchmark。`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。

- `Buyer_obligation_P = Approved_refund_in_presentment_currency - Confirmed_satisfied_refunds_P`；不同币种分别保留，不把未换算金额直接相加。
- 仅对简单**现汇情景**：`Refund_debit_S = R_P × x_refund(S/P) + Explicit_refund_cost_S`，`Historical_equivalent_S = R_P × x_payment(S/P)`。差额是情景 FX 影响，不是通用提供方公式；以实际入账为准，汇率已含 markup 不重计。
- `Net_unwind_cost_S = Booked_refund_debit_S - Allocated_original_net_receipt_S + Other_not_already_included_cost_S`。使用原**净**收入已含原费影响，不再加一次；部分退款分配由财务定义。
- `Platform_remainder_cost = Σ(Actual_remainder_booked_to_platform)`，按币种和明示正负号记。改由卖家承担是换付款人，不是损失消失，且需协议。
- `C_ops = Fixed_integration + Model_and_tool_operations + Review + Reporting + Reconciliation + Exceptions`；合成用量、官方价格、真实资金/银行记录分开。

**官方价目，非合成成绩**：所读 Shopify 页面按店铺国家列 Shopify Payments 销售换汇费：美国 **1.5%**，法国及其他 Shopify Payments 地区 **2%**，PayPal Wallet 另有条款。这是限定销售换汇标价，不是退款汇损，也非每店保证。所引 Stripe Adaptive Pricing 指南为选择本币的**买家承担 2–4%**，商户无直接新增 Adaptive 费；集成/结算币不同仍可能有标准换汇费。处理费和其他合同费另列；预算前核验当前主体/方式条款。未建立 Adyen 试点 markup 数值。[S2][S4]

不宣称已测退款节省、客户账户币种对等、时延或套保有效性。

## ⑥ 上线清单与官方来源

- [ ] 明确原支付责任方、具体换汇产品、主体和账户资格。
- [ ] Adyen 试点准入与普通 Adyen 支付可用性分开验证。
- [ ] 保存 presentment、integration、settlement 和客户账户币种角色。
- [ ] 提交前关联原 charge、refund 与已部分退金额。
- [ ] 按产品汇率规则，不泛化现汇或原率锁。
- [ ] 保存 Adaptive presentment_details，不给集成金额乱改语义。
- [ ] 买家退款权益与商户结算汇损分别确认。
- [ ] 无证据/授权不承诺发卡行 FX/跨境费补偿。
- [ ] 平台/卖家余差责任书面批准，不以默认代替权限。
- [ ] 退款用引用关联，不假设和 capture 共享 Transfer Id。
- [ ] 待定、余额已记账、提供方退款状态、银行可见到账分开。
- [ ] 避免原费、已含 markup 和净结算金额重复计费。
- [ ] 规划部分退款、汇变、同币、缺关联和迟到失败案例。
- [ ] 官方价目、合成用量、真实报表分开，未知仍为未知。

官方一手来源，访问 **2026-12-23 BJT**：

- **S1** [Shopify 本币退款](https://help.shopify.com/en/manual/international/pricing/refunds.md)：买家币种、当前换汇、原方式及原费保留。
- **S2** [Shopify 本币费用](https://help.shopify.com/en/manual/international/pricing/fees.md)：限定标价和发卡行自行收费。
- **S3** [Stripe 币种与角色](https://docs.stripe.com/currencies)：付款方式、presentment、integration、settlement 区别。
- **S4** [Stripe Adaptive Pricing hosted 变体](https://docs.stripe.com/payments/currencies/localize-prices/adaptive-pricing.md?payment-ui=stripe-hosted)：退款率、presentment、限制和单列费率。
- **S5** [Stripe Revenue Recognition FX 例子](https://docs.stripe.com/revenue-recognition/examples/currency)：会计演示，不是通用执行/价格承诺。
- **S6** [Adyen 平台退款换汇](https://docs.adyen.com/platforms/online-payments/currency-conversion/refunds.md)：pilot 限定、当前率/markup 和余差责任。
- **S7** [Adyen 平台承担余差](https://docs.adyen.com/platforms/online-payments/currency-conversion/refunds/your-platform)：liable account 与集成前提。
- **S8** [Adyen Balance Platform Accounting Report](https://docs.adyen.com/platforms/reports-and-fees/balance-platform-accounting-report)：待定/入账及退款新 Transfer Id。

AI 辅助原创综合，无来源案例批量转载或私有财务数据；财务、法律和产品承诺须人工审核。
