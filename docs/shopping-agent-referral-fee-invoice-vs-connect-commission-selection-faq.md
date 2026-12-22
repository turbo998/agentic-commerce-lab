# 导购 Agent 收推荐费：SPT 月结账单、Connect 抽佣，还是履约后确认佣金？

**语言**：中文 | [English](shopping-agent-referral-fee-invoice-vs-connect-commission-selection-faq.en.md)

**研究班次**：2026-12-22 · Round 1 · 官方资料访问：2026-12-22 BJT
[7-Card 架构准备度](../reports/2026-12-22-commerce-selection/referral-fees/index.html)

## ① 📌 核心选型结论速览

**买家付款、卖家销售收入、导购推荐费和推荐费回款是四笔不同的商业事实。** Stripe 当前 SPT 推荐费采用独立开票，不是从买家支付金额里直接抽走；买家退款或拒付也不会自动冲回推荐费。[S1]

| 业务诉求 | 优先路径 | 不可省略的边界 |
|---|---|---|
| Agent 为商户导流，双方不想建立 Connect 关系 | SPT referral fees，先申请私有预览 | 签发方和消耗方需准入；事先约定费率及承担费用的企业 |
| 已有 Connect 平台，按成交收平台服务费 | 按 charge 类型设计 application fee | Direct/destination/separate charges 的账务和责任不能混用 |
| 酒旅、长退货期商品，希望履约成立后才付佣 | 履约后确认的 affiliate action，例如 impact.com open-ended locking | 需要真实履约/取消回传和持续运营；不是支付授权或无限期托管 |

**本轮发现的当前能力，不伪称当日首发**：官方 SPT 文档已包含推荐费，明确为 **private preview**；页面未给出可核验的发布日。第三方时间线只能帮助发现资料，不能证明“12 月 22 日发布”、市场热度或已普遍可用。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：SPT 能给卖家用，是不是也确定了谁付推荐费？

不是。`seller profile` 约束谁可使用令牌；签发方指定的 `Customer` 或带 customer configuration 的 `Account` 才是账单对象。Stripe **不推断也不验证**该对象是否代表消耗令牌的账户。[S1]

因此控制面要维护经双方确认的“签发企业—卖家/平台—合同版本—付款企业”映射。不要把购物者自己的 Customer 误放进企业推荐费账单；不要把“API 接受参数”当成付款企业已签约。模型可以解释方案，不能自行修改收款协议、承担主体或费率。

签发端是 `referral_fee_details.referral_fee_percent`；接收端回读 granted token 的 `referral_fee_details.rate.percentage`。接收端**看不到账单 Customer/Account**，不能仅凭所见费率证明发票抬头正确。费率不符时不使用令牌，请签发方按正确协议重新签发。[S1]

### Q2：推荐费 0% 是否等于没有条款？买家全额退款后佣金会归零吗？

都不是。带推荐费条款时，即使百分比为 `0`，仍须指定且只指定一个账单对象；**带这些条款的 SPT 不能 resolve 成外部 Stripe 之外的处理凭证**。完全没有推荐费条款应省略整个 `referral_fee_details`，而不是拿 0% 模拟。[S1]

预览文档允许合同百分比 0–50、最多两位小数；这是字段范围，**不是 Stripe 统一收 50% 或推荐合同价**。每次 capture 分别按实际捕获金额计算并按币种最小单位舍入。后续买家 refund/dispute 不冲回该推荐费；当前预览不支持推荐费 reversal，约定返还要在该流程外另行处理。[S1]

商业上要在接入前决定：推荐费按捕获额、保留成交额还是履约额计？若合同要求退货自动退佣，而现有系统无独立赔付/对账能力，不应只因 SDK 容易调用就启用此预览。不要用重新扣买家或修改退款额来弥补企业间推荐费。

### Q3：Connect application fee 或 affiliate 平台能直接替换吗？

不能把三者当同一对象。Connect direct charge 的 PaymentIntent/Charge 位于 connected account；平台查询必须带正确账户上下文。Destination charge 的 application fee 是平台成交收入的一部分，并涉及平台支付 Stripe 费用；separate charges and transfers 又是另一种资金划分。[S2][S3]

对于本轮对比的 **destination charge**，买家退款、transfer reversal 和 application-fee refund 要明确安排，不能因为退了买家就推断平台抽佣也已退。Stripe 退款文档支持显式 `refund_application_fee`；需要遵守相应 transfer reversal 约束。[S4]

impact.com 的 open-ended locking 则控制 partner action 何时成为 locked/payable，适合预订后很久才履约的场景；官方强调人工运营负担，且最终会在 730 天锁定。它不是“订单已收款”、卡授权或无限期 escrow，更不自动保证你已传齐取消记录。[S5]

## ③ 🧭 直观可视化图解

**决策树：先确定收入合同，再选平台能力。**

```mermaid
flowchart TD
    A["导购/采购 Agent 收入设计"] --> B{"佣金须等履约和取消窗口吗?"}
    B -->|是| C["Affiliate action + 履约/取消回传"]
    B -->|否| D{"已有 Connect 平台交易关系?"}
    D -->|是| E["按 charge 类型设计 application fee"]
    D -->|否| F{"SPT 推荐费私有预览获准且合同可接受?"}
    F -->|是| G["独立推荐费账单 + 企业付款主体核验"]
    F -->|否| H["普通企业服务开票/暂不启用，不假定 GA"]
```

**端到端架构：推荐排序与企业收费协议分离。**

```mermaid
flowchart LR
    U["买家意图/购物预算"] --> A["Agent 商品检索与解释"]
    A --> Q["商户实时报价/库存/最终购物车"]
    Q --> P["买家确认与支付授权"]
    Contract["企业推荐合同/承担主体/费率版本"] --> Gate["确定性协议核验"]
    P --> Gate
    Gate --> Charge["原买家付款/capture"]
    Charge --> Sale["订单履约与买家退款台账"]
    Charge --> Fee["逐 capture 推荐费记录"]
    Fee --> Invoice["独立月结发票/实际回款"]
    Sale --> Reimburse["按合同另行审批企业补偿"]
    Invoice --> Reconcile["分账户对账，不与付款状态混同"]
    Reimburse --> Reconcile
```

**授权与下单时序：超时先回读，不重复成交或开补偿。**

```mermaid
sequenceDiagram
    participant Buyer as 买家
    participant Agent
    participant Gate as 商业控制面
    participant Issuer as SPT签发方
    participant Seller as 卖家/平台
    participant Billing as 推荐费账务
    Buyer->>Gate: 确认最终购物车和买家金额
    Gate->>Issuer: 已批企业费率/承担主体与受限付款提案
    Issuer-->>Seller: 带推荐费条款的SPT
    Seller->>Seller: 回读granted rate并核对合同
    alt 费率或承担主体未获确认
        Seller-->>Gate: 停止，要求正确条款/补充确认
    else 条件全部满足
        Seller->>Seller: 幂等建单/capture并回读原结果
        Seller-->>Billing: 原charge对应的referral_fee记录
        Billing->>Billing: 月度发票与实际收款分别核销
        Buyer->>Seller: 后续退款申请
        Seller-->>Billing: 买家退款不自动反转推荐费
        Billing->>Gate: 合同若要求返还，走独立审批/补偿
    end
```

图中矩形是应用角色/控制边界，不冒充厂商服务图标。

## ④ 📊 多平台/机制横向选型矩阵

| 机制 | 适用场景/生态 | 接入成本 | 风控与账务边界 | 费率/API 成本 |
|---|---|---|---|---|
| Stripe SPT referral fees | 获准预览的 Agent/marketplace，企业间推荐收入；无须 Connect 关系 | 双方准入、合同映射、issued/granted 两种视图、Fees API 和发票核销 | Captured amount 逐笔计费；预览无 reversal；带条款不可外部 resolve；发票状态非令牌状态 | 合同百分比；官方 0–50 是参数范围，非 list price；实际平台费 `not_measured` |
| Connect direct charge + application fee | 向商家提供店铺/垂直 SaaS 的现有平台 | Connected account 权限/可见性与账单集成 | 交易对象在 connected account；不同 charge 类型负余额与争议责任另核 | 按市场/定价模型询价，本研究未核统一单价 |
| Connect destination application fee | 平台收款后转给卖家的 marketplace | 平台风控/资金与关联退款设计 | 平台余额承担间接 charge 退款/争议；买家退款/反转 transfer/退 app fee 分别确认 | 平台 fee 非 Stripe processing fee；真实费率 `not_measured` |
| impact.com open-ended locking | 酒旅/长履约期 partner commission | Action/disposition/履约取消集成、运营持续维护 | Action 的 payable 条件，不是支付结算；有 730 天终限，非无限挂账 | 合同/平台报价未核；不补造金额 |

**架构建议**：给用户解释推荐依据时区分商品适配度与商业赞助关系；预算和扣款权限由独立控制面检查。高佣金不得自动放宽商品匹配、总价上限或退款权利。此为设计建议，不是声称上述产品内置了同一排序算法。

## ⑤ 🧪 商业成本测算与 7-Card 报告

以下是**合成算例 `synthetic`，非商户实测、非官方报价**：假设同一币种单笔 capture 100.00，合同推荐费 5%，则推荐费 5.00。买家后来退 40.00，当前 SPT 预览仍不会自动把推荐费改成 3.00；若合同按保留成交额计佣，需要单独核准 2.00 企业补偿。税、Stripe 处理费、坏账、汇率均未计入。

```text
SPT 推荐费应计 = sum(按币种规则 round(各次 captured_amount × 合同费率))
推荐费实际回款 = 对应发票的实际收款核销；不是 buyer payment succeeded
贡献毛利 = 保留销售毛利 - 处理费 - 应承担推荐费 - 获准补偿 - 售后/人工成本
转化率增量 = 处理组与对照组同口径有效订单率之差；需要真实实验
TCO = 接入/准入 + 合同/税务/账务 + 平台/API + 人工核验 + 补偿/坏账运营
conversion_lift_pct = null; p95_latency_ms = null; payment_success_pct = null
measurement_status = not_measured; independently_reproduced = false
```

不要用总 capture 一次性舍入替代逐 capture 计费，或把不同币种金额直接相加。`official_list_price` 仅用于经过核实的官方价目；本轮没有把协商百分比、参数上限或供应商示例标成官方统一售价。

[双语七卡](../reports/2026-12-22-commerce-selection/referral-fees/index.html)为架构准备度：原始费率不符、0% 条款、退款后推荐费保留等均为**计划验收案例**，未调用支付 API、未生成真实令牌/发票。无实测所以不画延迟或成功率柱图。

## ⑥ 🛠️ 商业上线风控与架构评审 Checklist

- [ ] 签发方及实际卖家/平台获准 private preview，不宣称 GA。
- [ ] 买家付款授权与企业推荐费合同分别确认。
- [ ] Seller profile 与实际付推荐费企业映射由业务签认。
- [ ] 不将买家 Customer 误当企业推荐费账单对象。
- [ ] Issued/granted 字段路径区分，接收端核实际费率。
- [ ] Granted token 不暴露账单对象的缺口有独立核验。
- [ ] 0% 条款不等于省略条款；外部 PSP 兼容性先验证。
- [ ] 逐 capture、最小货币单位及多币种分别对账。
- [ ] 买家退款、推荐费返还、application-fee refund 不混同。
- [ ] 退款不额外扣买家，不擅自缩减依法/依约应退金额。
- [ ] Fees API 所在账户按创建 PaymentIntent 的 credentials 核实。
- [ ] `incurred_by.id` 关联原 charge；`payable_invoice` 是发票号而非 API ID。
- [ ] 发票应计、扣款失败与实际回款分别处理。
- [ ] 重试、部分 capture、重复通知和未知结果不会重复下单/补偿。
- [ ] Affiliate 履约/取消回传、最终 locking 与运营责任已约定。
- [ ] 商业结果保持 `not_measured`，上线后另行做真实对照实验。

**官方来源**

- [S1 Stripe：SPT referral fees](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens/referral-fees)
- [S2 Stripe：Direct charges](https://docs.stripe.com/connect/direct-charges)
- [S3 Stripe：Application fees](https://docs.stripe.com/connect/marketplace/tasks/app-fees)
- [S4 Stripe：Marketplace refunds/disputes](https://docs.stripe.com/connect/marketplace/tasks/refunds-disputes)
- [S5 impact.com：Open-ended locking](https://help.impact.com/brand/what-would-you-like-to-learn-about/platform-features/actions-and-payouts/open-ended-locking-explained)

原创架构研究与合成算例；不含客户数据，无生产交易，不是法律、税务或投资意见；不代表厂商背书。
