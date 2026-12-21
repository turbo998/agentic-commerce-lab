# 零售BNPL结账Agent：可展示、融资批准、建单和商户收款如何分开？

**语言**：中文 | [English](retail-bnpl-approval-capture-consent-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 14  
[交互H5](../reports/2026-12-21-commerce-selection/bnpl-checkout/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/bnpl-checkout/index.html)

## ① 📌 核心选型结论速览

**BNPL不是Agent可以替客户默认选择的企业账期，也不是“按钮出现=已获贷=商户现金到账”。** 按商户/客户国家、币种、业务模型、一次性或后续扣款、客户真实批准及供应商原始交易状态选。

| 路径 | 优先考虑 | 明确限制 |
|---|---|---|
| Stripe上的Klarna | 已有Stripe零售结账与对账 | 当前文档B2C支持、B2B不支持；地区/产品/使用方式决定选项 |
| 直接Klarna Payments | 需自控KP会话/建单/售后，且已具备相应合同 | KP与Klarna Network等产品契约不能混用；建单重试须保持原请求 |
| PayPal Pay Later | 已有PayPal一次性结账及合格市场 | 商户/消费者资格分开；官方消息不能自行改写；Recurring不等同可用 |
| 企业采购账期/预算产品 | 真正B2B采购 | 另走获批企业产品与授权，不能伪装成B2C消费交易 |

本文是集成架构，不提供借贷建议、授信判断或批准保证。没有实际融资申请、真实消费者数据、支付或生产API；真实指标 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：导购觉得分期能提高转化，能替客户选“免息四期”吗？

不能。Stripe Klarna选项随客户地点、币种、金额与use case变化；部分融资可能计息、首期金额也不一定平均。商户通常不用等消费者分期还完才收款，但Stripe仍按适用payout schedule结算，不是即时现金保证。[S1]

客户在提供方界面看到适用条款并批准；Agent不能承诺额度、替客户接受融资条款或把所有选项都称免息。合法已授权的后续扣款可以存在，但必须满足该具体产品/商户的同意与资格，不是一次购物就永久授权。

Stripe当前Klarna集成明确不支持B2B。[S1] 这是该路径的业务模型边界，不代表我们替所有Klarna产品作全球结论；也不能把企业采购人改标消费者来强行启用。

### Q2：Klarna授权后建单超时，再换个merchant reference重试可以吗？

直接KP建单文档明确：相同authorization token只创建一个订单；**相同请求体重试返回同一order_id**；任何字段不同，包括merchant reference，可能收到409/BAD_VALUE而不返回原订单。[S2]

因此服务端先保存受保护的原始交易请求；未知结果按契约重试/对账，不能为了“唯一订单号”每次重试都生成新字段，更不能让客户再付一次。新授权、购物车修改和已存在订单是不同恢复分支。

KP该流程的authorization token有效期60分钟；授权后修改购买详情而未更新会话可失败。订单ID用于后续capture/refund，auto_capture是否允许取决于合同。[S2] 不把KP token、customer token、Network Session Token或Stripe对象互相替代，也不统一套一个过期时限。

### Q3：既然支持保存方式，是不是所有BNPL都支持订阅、离线扣款和延迟capture？

不是。Stripe当前Klarna文档列recurring支持，但off-session仍标private preview，具体选项按国家/use case/账户资格核验；设置 `setup_future_usage` 还可能改变可显示的计划。[S1][S3] 不能沿用旧教程“一律只能一次性”，也不能写“全部off-session已GA”。

PayPal当前Pay Later页面要求其规定的一次性集成，列明Reference Transaction/Recurring Payment集成不eligible；官方融资消息须完整使用官方代码，不自行改写成承诺。[S4] 一般PayPal Checkout的authorize/capture文档不是所有Pay Later产品都支持相同intent/时限的证据。[S5]

同理Stripe Klarna当前支持manual/partial capture，但不支持overcapture等列出的能力。[S1] 价格上涨或需要客户进一步操作时，应回到相应确认流程，不能把普通银行卡能力泛化到BNPL。

## ③ 🧭 直观可视化图解

先排业务资格与购买类型，不先按营销按钮选。

```mermaid
flowchart TD
    A["零售/企业结账"] --> B{"真实业务模型"}
    B -->|企业采购| C["获批B2B账期/预算方案"]
    B -->|消费者零售| D{"地区/币种/商户/购买类型"}
    D --> S["Stripe Klarna实际资格"]
    D --> K["直接KP合同/会话/订单"]
    D --> P["PayPal Pay Later资格与官方展示"]
    S --> V["客户查看真实条款并批准"]
    K --> V
    P --> V
    V --> R["原交易/订单/capture/结算分别回读"]
```

不要让模型既推荐商品，又成为贷款审批者或资金执行授权者。

```mermaid
flowchart LR
    U["客户购物车/预算与明确意图"] --> C["商户结账控制面"]
    C --> E["地区/产品/一次性或后续资格"]
    E --> F["提供方UI/真实条款/批准"]
    F --> A["原授权/订单状态"]
    A --> G["授权范围与履约/capture政策"]
    G --> T["唯一交易命令与对账"]
    T --> S["商户结算/退款/争议状态"]
    A --> L["Agent只解释允许的状态"]
```

超时不是第二次购买的授权。

```mermaid
sequenceDiagram
    participant Buyer as 客户
    participant Agent
    participant Gate as 商户控制面
    participant BNPL as 提供方
    Buyer->>BNPL: 查看条款并完成必要批准
    BNPL-->>Gate: 原授权上下文
    Gate->>Gate: 固定购物车/金额/受保护原请求
    Gate->>BNPL: 按契约建单
    alt 结果未知
        Gate->>BNPL: 同一原请求安全重试/查询
        BNPL-->>Gate: 同一订单或明确错误
    else 原订单成立
        BNPL-->>Gate: order/支付状态
    end
    Gate->>Gate: 按产品/合同决定capture与后续流程
    Gate-->>Agent: 订单/capture/结算分别呈现
    Agent-->>Buyer: 不宣称未获证实的批准或现金到账
```

## ④ 📊 多平台横向选型决策矩阵

| 方案 | 适用场景/生态 | 接入成本 | 关键风险/能力边界 | 费率/API成本 |
|---|---|---|---|---|
| Stripe Klarna | 已有Stripe的B2C商户 | Checkout/Elements、Klarna资格、订单/事件与对账 | 不支持B2B；recurring/preview/捕获能力逐项核验 | 地区/方式/处理/FX/退款争议等实际合同 |
| 直接Klarna Payments | 对KP流程需更多控制 | 会话/客户批准/受保护token/建单/OM售后 | 60分钟是该KP token规则；重试原body不变；auto capture按合同 | Klarna及收单/实施/售后合同，未核定统一价 |
| PayPal Pay Later | PayPal一次性结账与适用市场 | 官方动态消息/资格与原交易集成 | 消费者审批非商户集成资格；Recurring/RT限制 | 国家/产品/处理/跨境与合同 |
| 企业账期/预算方案 | B2B采购 | 企业授信/预算/ERP政策 | 与消费BNPL分开，不伪装业务模型 | 企业产品/信用/付款与运维成本 |

不把“商户提前获得应收/结算”写成没有任何退款、争议、欺诈或合同责任。具体商户保护与风险分担以适用合同为准。

## ⑤ 🧪 成本与转化验证计划、7-Card

```text
月TCO = BNPL/收单合同费用 + 集成/资格与官方展示维护
       + 对账/退款/争议/FX + 自有模型/运行 + 客服与异常
商户费率 ≠ 消费者利率/APR；不能把消费者还款期数当API费用
评估分母 = 合格且获真实客户批准的交易，而非按钮曝光或页面回跳
转化提升、批准率、capture/结算时延、实际费用：not_measured
```

计划场景：B2B误走B2C、资格随地区/购物车改变、KP原body重试与409、过期授权、manual/partial capture、需客户操作、合法后续扣款与产品不支持分支。不申请真实授信或在生产扣款。

[H5三场景](../reports/2026-12-21-commerce-selection/bnpl-checkout/workbench.html)与[七卡](../reports/2026-12-21-commerce-selection/bnpl-checkout/index.html)为架构准备度，不是批准率或借贷收益报告。

**当日能力跟踪**：本班现读文档而非搜索摘要：Stripe Klarna正文列overcapture不支持，不能采用索引中含糊的能力列表；同时区分recurring支持/off-session private preview和PayPal一次性限制。[S1][S3][S4] 未发现可证实的本班当日新发布，不制造热度或转化数字。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 真实B2C/B2B、国家、币种、商户及商品类别资格正确。
- [ ] 消费者选择/条款批准由相应提供方流程完成。
- [ ] 不承诺额度、免息、固定首期或必然批准。
- [ ] 一次性、保存方式、订阅与off-session产品资格分别核验。
- [ ] 官方融资消息不由模型改写成营销承诺。
- [ ] 购物车/金额/币种与批准上下文固定。
- [ ] token仅在安全交易服务保管，模型不接收原凭证。
- [ ] 产品/API及token类别不混用，不统一猜测TTL。
- [ ] 原请求先持久化；KP重试包含相同merchant references。
- [ ] 未知结果先原请求恢复/对账，不要求客户再付一次。
- [ ] capture/partial/overcapture/过期按该路径真实能力处理。
- [ ] 客户需进一步操作时明确交回，不绕过或假装完成。
- [ ] 批准、建单、capture、商户结算、退款与争议分别对账。
- [ ] 费用、消费者融资成本、风险责任与生产测试分开审批。

**官方来源，访问于2026-12-22 BJT**

- [S1 Stripe Klarna资格/能力/地区/状态](https://docs.stripe.com/payments/klarna.md?locale=en-US)
- [S2 KP一次性建单/重试/后续流程](https://docs.klarna.com/acquirer/klarna/web-payments/integrate-with-klarna-payments/integrate-via-sdk/step-3-create-an-order/)
- [S3 Stripe未来Klarna支付](https://docs.stripe.com/payments/klarna/set-up-future-payments.md?payment-ui=checkout&locale=en-US)
- [S4 PayPal Pay Later](https://developer.paypal.com/pay-later/overview.md)
- [S5 一般PayPal Checkout授权/capture](https://developer.paypal.com/v5/checkout/auth-capture.md)，不是所有Pay Later产品兼容性证明。

H5图标仅标识参考商品/履约ERP Supply Chain Management，不代表贷款或支付提供方。AI辅助架构研究，无消费者融资操作。
