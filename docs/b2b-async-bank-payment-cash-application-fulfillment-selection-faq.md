# 异步 B2B 银行支付：先确认款项分配，再释放履约

[English](b2b-async-bank-payment-cash-application-fulfillment-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪度报告](../reports/2026-12-22-commerce-selection/async-bank-fulfillment/index.html)

## ① 摘要：结账完成、收到资金、此单已付是三件事

**银行扣款授权、异步支付状态、款项分配、履约权限分别建模。** Shopify ACH B2B 处理期间仍是 payment-Pending；Stripe 延迟方式可能 Checkout 完成但支付尚未成功；Stripe 转账 cash balance 可以收到钱却尚未分配给目标发票。Agent 不能把任一事件翻译成无条件“已付、立即发货”。[S1–S5]

**合成案例**：普通办公/零售用品批发商。买家 ACH 下单后要求马上发货；另一买家一次转账支付多张账单，其中有旧欠款。支持应说明状态并走获准放货流程，不编造银行保证，不擅自分配现金。

本专题研究**订单级款项分配与履约释放**，不重复银行欺诈评分、即时支付返利、授信/保理或供应商换账户批准。未操作银行账户、支付、发票、发货。`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`，商业指标 `null`，非模型 benchmark。

证据访问 **2026-12-23 BJT**，均为滚动官方文档，不建立新首发/GA 日期。所引 Shopify ACH 要求美国店铺、USD、美国买家银行账户、试用结束且有有效订阅、完成 Shopify Payments 验证，以及**已履约订单超过 100 单**。不能将此商户资格复制给 Stripe；后者有不同商户地区矩阵，Canada 明确 private preview。实际主体/账户资格分别确认。[S1][S2]

## ② Q1 / Q2 / Q3：准确说出状态与放货批准人

### Q1：银行关联、mandate 或结账完成证明可用资金吗？

**不证明。** 账户验证是验证结果，mandate 是按条款扣款授权，均不证明收款成功、不可逆或有权发货。Shopify 说明已保存银行账户仍需客户必要批准，包括 draft order 扣款；Stripe 也要求授权和验证。敏感账户资料只进获准提供方流程，不进聊天。[S1][S2]

Shopify 说明 ACH 成败确认最多 **四个工作日**，完全处理前支付 Pending，之后 payout 另按商户时间表。Stripe ACH 同样延迟且非保证，有标准/符合条件的更快结算；这些是提供方时间描述，不是 Agent 时延实测、通用到账 SLA 或无后续争议证明。

Stripe Checkout 要在服务端读当前 Session / `payment_status`。履约指南将延迟支付的 `checkout.session.completed` 与 `async_payment_succeeded` / `async_payment_failed` 分开；同一幂等释放校验可能被多次并发触发，须读当前状态后只释放一次。只靠 success URL 不足，客户甚至可能从未访问。[S3]

### Q2：虚拟账户收到现金，为何新订单仍可能没付？

Stripe bank transfer 是客户向虚拟账户/cash balance **主动 push**，ACH Direct Debit 则为授权 **pull**。买家可多付、少付或批量付；收款不自动证明该订单已足额，也不能重复使用同一资金。[S4]

cash-balance reconciliation 文档规定先引用匹配，再按其他规则分组/分配；同币余额可含以前转账，后续步骤可能先付旧发票/PaymentIntent，而非最新购物车。部分付款依设置变化，Connect 发票另有限制。汇款备注或模型推断不能覆盖实际 allocation。[S5]

记录客户/法人、币种、入账交易、发票/PaymentIntent 分配及未付额。manual 模式需获准财务决策并刷新余额；切换手工分配是财务政策变化，不是 Agent 方便选项。缺引用、中间行扣费、错客户、不明批款、多付款转人工；不从不可信汇款文本复制账户并生成新付款指令。

### Q3：何时释放订单，后续退回/争议怎么办？

商户释放政策基于**当前支付证据和剩余风险接受**。等 succeeded 可减少 pending 暴露，但不保证无后续退回/争议。Pending 时发货是另行批准的授信/风险决定，模型信心、余额快照或客户承诺不授权放货。

分别追踪 `order`、`payment`、`cash_allocation`、`inventory_reservation`、`fulfillment_release`、`shipment`、`payout`。等待支付不自动锁库存或延长供应商报价；需定义预留到期、沟通、取消，以及库存/价格变化后的再批准。SaaS 权益也应使用明确释放政策，不简单订阅 Checkout-completed。

释放前失败则保留财务 hold，核对原尝试后给获准重试/其他付款选择。已发货后失败保留应收并升级催收，不能把已发货改成“未履约”抹掉暴露，也不能无权再扣已存账户。退款与争议协调以防双重返还。Stripe 说明 ACH 争议使 mandate 失效，最终 ACH 争议不能经网络申诉；迟到退回的授权查询是另一路径。Shopify 则有自己的证据/期限流程，不能把卡争议手册或某提供方流程通用化。[S1][S2]

## ③ 三幅图：放货决策、端到端架构与授权/订单时序

均为逻辑责任框，不是厂商图标；分支均有文字。

### 支付与履约决策树

先确定类型与分配，再应用获准放货政策。

```mermaid
flowchart TD
    A["合成B2B订单"] --> B{"扣款还是买家主动转账？"}
    B -->|Debit| C["核验mandate和当前异步状态"]
    B -->|Push| D["核验收款及实际发票分配"]
    C --> E{"此单付款证据充分有效？"}
    D --> E
    E -->|否或未知| H["财务hold与人工核对"]
    E -->|是| F{"剩余风险、库存与范围已批准放货？"}
    F -->|否或变化| H
    F -->|是| G["唯一履约释放"]
    G --> I["持续退回/争议及应收监控"]
```

### 端到端架构

支付真相、款项分配和履约权限为独立服务，以订单关联。

```mermaid
flowchart LR
    subgraph CP["控制面"]
        U["买家与运营"] --> A["Agent 解释状态"]
        A --> P["Mandate、政策与释放批准"]
    end
    subgraph DP["支付与订单数据面"]
        C["Checkout或发票"] --> O["订单与尝试账本"]
        B["银行扣款/转账提供方"] --> E["已验证事件与状态查询"]
        E --> L["支付与分配账本"]
        F["财务核对"] --> L
        L --> V["确定性释放校验"]
        P --> V
        S["库存预留与当前订单范围"] --> V
        V --> Q["唯一释放outbox"]
        Q --> W["仓库或权益服务"]
        W --> O
        E --> R["退回、争议与应收"]
    end
    O --> U
    R --> U
```

### 授权与订单时序

异步事件只触发重核，不是可独立执行的发货指令。

```mermaid
sequenceDiagram
    participant B as 买家
    participant A as Agent
    participant P as 政策批准服务
    participant X as 支付提供方
    participant L as 资金与订单账本
    participant F as 履约服务
    B->>A: 下单并选择银行付款
    A->>P: 当前订单与付款提案
    P-->>B: Mandate/付款条款和处理预期
    B->>X: 授权扣款或发起获准转账
    X-->>L: Checkout完成或收款证据
    L->>L: 记录待定，核验订单分配
    X-->>L: 后续成败及当前状态
    L->>P: 重核支付、分配、库存和风险
    alt 当前政策允许释放
        P->>F: 唯一获准释放
        F-->>L: 释放/发货证据
    else 待定、少付、不明或范围变化
        P-->>B: 解释hold及获准下一步
    end
    X-->>L: 可能后续退回/争议
    L-->>P: 保留应收，转人工例外
```

## ④ 对比矩阵：收款、分配和放货是不同集成选择

| 路径 | 适配场景 | 集成 | 风险/前提 | 生态边界 | 成本口径 |
|---|---|---|---|---|---|
| Shopify ACH B2B | 合格美国商户与美国账户/USD 买家 | Payments 资格、mandate、订单付款状态、履约hold | 非保证、Pending、退款争议可重叠 | Shopify 原订单支付，不是通用转账分配 | 处理条款、原费、失败/争议及支持 |
| Stripe ACH Direct Debit | 合格 Stripe 主体收美国银行款 | 验证/mandate、Intent/Checkout、延迟事件和去重 | 无manual capture；延迟/后续争议；地区不同于Shopify | Pull收款，不是即时保证或授信 | 方式/主体合同、验证、退回和对账 |
| Stripe 转账 cash balance | 买家push及批量B2B发票款 | 虚拟账户、客户/币种账、实际自动/手工分配 | 多/少付、错引用、旧资金、USD退回与国际wire限制 | 收到现金、已分配支付、payout分开 | 银行/跨境条款、中间费、财务劳动和退款 |
| 商户批准提前释放 | 既有信用政策允许先货后款 | 明确批准人、敞口和应收例外 | 商户承担风险，不是PSP保证或模型判断 | 叠加于收款之上的独立授信/履约决策 | 资金占用、预期损失、催收，需实际输入 |

未建立零退回银行路径或通用最快/最便宜路线；原付款未知时换方式不得形成重复付款。

## ⑤ 成本收益：不只看通道费，还算资金占用与核销

[七卡报告](../reports/2026-12-22-commerce-selection/async-bank-fulfillment/index.html)为合成架构：`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。没有测试支付、现金分配或发货。

- `C_collection = Fixed_contract + Σ(N_operation × p_operation) + Actual_failure_cost + Actual_dispute_cost + C_verification + C_reconciliation + C_support`，一单不等于一个银行动作或一笔费用。
- `Exposure_open = Released_goods_or_service_value - Confirmed_recoveries - Approved_adjustments`，按客户/币种及会计政策；迟到退回会重开风险，发货记录不能消除。
- `C_working_capital = Σ(Amount_funded × Annual_funding_rate × Days_funded / Day_count_basis)`，用财务批准利率、日基及真实资金占用，不编结算保证。
- `B_net = Verified_fee_savings + Verified_avoided_work - Incremental_collection_cost - Funding_cost - Verified_loss`，比较相同风险范围，费低不证明完整订单成本低。
- 买家提交、提供方确认、分配完成、释放、银行payout分测；官方“最多”不是实测p95。

**官方价目**：所读 Shopify ACH 页列失败扣款 **USD 4**，银行判定争议成立时 **USD 15**；处理费另按商户条款核验。这是厂商价目，不是合成失败次数或实测损失。本研究不引用 Stripe 数值方式/验证费；取得当前主体/用量合同并与合成假设分列。[S1]

## ⑥ 上线清单与官方来源

- [ ] 核验商户主体、地区、币种、计划与方式资格。
- [ ] 区分买家主动转账与mandate扣款。
- [ ] Mandate/验证不等于支付成功或履约批准。
- [ ] 使用托管/获准银行流程，账户资料不进模型。
- [ ] 读当前payment status，处理延迟成功/失败。
- [ ] 用成熟库验证事件、去重并处理并发。
- [ ] 按订单/支付范围幂等释放，不仅按event ID。
- [ ] 核对真实发票/Intent分配与剩余应收。
- [ ] 治理手工核销、多/少付、错引用与批款歧义。
- [ ] 库存预留期限独立于付款等待。
- [ ] 提前发货/开权益必须独立信用风险批准。
- [ ] 迟到退回/失败保留应收和客户义务。
- [ ] 退款争议协调，再扣款前核验mandate有效。
- [ ] 规划重复/缺失/迟到/乱序与少付/旧发票案例，未执行不写通过。

官方一手来源，访问 **2026-12-23 BJT**：

- **S1** [Shopify ACH B2B](https://help.shopify.com/en/manual/payments/shopify-payments/local-payment-methods/ach.md)：资格、Pending、mandate、时间和单列失败/争议费。
- **S2** [Stripe ACH Direct Debit](https://docs.stripe.com/payments/ach-direct-debit)：主体/预览限定、延迟非保证、授权和争议。
- **S3** [Stripe Checkout履约完整页](https://docs.stripe.com/checkout/fulfillment.md?ui=full-page)：当前状态校验、并发幂等与异步事件。
- **S4** [Stripe银行转账](https://docs.stripe.com/payments/bank-transfers)：push、现金余额、路径和退回/退款限定。
- **S5** [Stripe现金余额核销](https://docs.stripe.com/payments/customer-balance/reconciliation)：真实分配、自动/手工、部分付款及Connect限定。

AI辅助原创综合，无真实付款指令、客户资料或商业动作。财务、信用和履约政策须人工批准。
