# 零售复购 Agent：能展示已存支付方式，不等于可以代客扣款

[English](retail-agent-saved-method-redisplay-charge-consent-selection-faq.en.md) · [本班目录](research/2026-12-31-commercial-agent-selection-index.md) · [交互学习](../reports/2026-12-31-commerce-selection/saved-method-display/study.html) · [架构SVG](../reports/2026-12-31-commerce-selection/saved-method-display/architecture.svg)

> 核验：2027-01-01 BJT，归属12月31日夜班。`synthetic` 学习案例，未查询真实顾客、支付方式或资金状态；商业效果、模型能力和API时延 `not_measured`。不研究Accounts v2迁移或Global Payouts凭证转换。

## 1. 📌 核心选型结论速览

**业务痛点**：回头客向AI导购说“还用上次的卡”。系统找到了一个已存PaymentMethod，就直接扣款；或者因为默认UI没显示旧卡，客服让后台批量把所有 `allow_redisplay` 改为 `always`。这混淆了顾客归属、保存同意、可展示性、交易批准和支付结果。

**结论**：通过商户核验身份后，在受控原生checkout展示符合政策的选项，由顾客完成适用的确认/认证。模型可以解释和提案，但不接触支付凭证，不把“曾存过卡”当未来任意订单的扣款授权。

- **Stripe Checkout Sessions + Payment Element**：按该组合的官方指南处理保存/展示。默认只重显 `allow_redisplay=always`；旧集成留下的 `unspecified` 不默认显示，不等于支付对象不存在或顾客已授新同意。[S1][S2]
- **Adyen**：token须与正确shopperReference及merchant scope关联，保存同意、one-click与merchant-initiated的交易类型分开。默认token只在一个merchant account内使用；跨商户Token Groups要单独启用。[A1]
- **不展示已存方式的商户checkout**：在身份、同意或产品兼容性未知时是明确的回退路径，不是让模型索取卡号或复用另一个顾客/商户的凭证。

**能力雷达**：本轮核验现行Stripe/Adyen官方集成指南，未确认2026-12-31当日新增发布，不把跨到BJT新年或文档读取时点当能力GA。

## 2. 🎯 业务方与架构师 Q&A

### Q1：支付方式已关联Customer，为什么原生UI不显示？

Stripe PaymentMethod的 `customer` 是保存关联；`allow_redisplay` 则决定checkout展示资格，取值 `always`、`limited` 或默认 `unspecified`。`limited` 可表示只在特定订阅上下文展示。[S2]

Checkout Sessions + Payment Element默认仅显示 `always`。若指定 `allow_redisplay_filters`，它会覆盖默认过滤，因此不能以为加了一个过滤值就自动保留原本的always集合。[S1] 这是产品展示行为，不是顾客身份验证或本次资金批准。

后台不应为“让旧卡出现”而无依据地批量升为always。官方要求已有适当保存/重显同意才更新相应设置；同意证据不足时，引导原生流程重新收集或使用新的支付方式。[S1][S3]

### Q2：勾选保存、SetupIntent成功、说“用上次的”，分别授权什么？

保存同意应明确实际用途。Stripe指出，只能按条款中约定用途使用已存方式；若用于off-session等场景，需记录具体付款范围、频率/时点、金额计算与取消约定。[S3][S4] SetupIntent用于设置未来支付，不是已经付款；以后仍可能需要顾客认证。[S4]

本题的商户控制建议：将当前顾客/商户、具体购物车/订单、金额/币种及付款方式选择绑定到一次业务批准；顾客改变金额或目的地时重新核验。不要把聊天里模糊的“上次那张”映射到不确定对象，更不要把payment-method ID或client secret作为模型可自由组合的执行参数。

Adyen区分shopper-initiated one-click、subscription和unscheduled card-on-file；已存token不是通用无限委托。[A3] 获取token或展示选项，不等于本次授权成功、已capture或已settle。

### Q3：顾客从“Saved”删除方式，是否只是隐藏一行UI？

不能一概这么说。Stripe指南提醒：若该方式同时用于持续订阅，从Payment Element的Saved区移除也会将它从订阅中移除；应通过相应 `payment_method_remove` 配置或显示订阅依赖的账户管理页处理。[S1] 不把删除支付方式误说成所有订阅合同都已取消。

Adyen token生命周期webhook可报告创建、更新、禁用，商户应用应更新其顾客选项投影。[A2] 停止未来展示、停止某种委托与已发起付款的处理是不同事项。付款超时先查询原PSP操作和商户订单回执，不因为选项消失而自动换卡重扣。

## 3. 🧭 端到端架构图解

```mermaid
flowchart TD
    A[复购顾客说用上次支付方式] --> B{商户和顾客身份已核验吗}
    B -->|否| C[安全登录或新支付流程]
    B -->|是| D{该集成的保存和展示同意有效吗}
    D -->|未知或不满足| E[原生checkout重新选择或收集同意]
    D -->|满足| F[展示当前顾客范围内的合格选项]
    F --> G[确认本次订单和金额]
    G --> H[PSP所需认证及交易执行]
    H --> I[独立付款和订单回执]
```

```mermaid
flowchart LR
    U[顾客意图] --> A[Agent解释和提案]
    A --> C[商户控制面<br/>顾客映射 同意 用途 当前订单批准]
    C --> S[Stripe Customer及redisplay政策]
    C --> D[Adyen shopper与merchant token范围]
    S --> K[受控checkout UI]
    D --> K
    K --> P[PSP交易及所需认证]
    P --> R[数据面<br/>支付状态 订单 事件 原始操作关联]
    R --> C
    R --> H[异常人工处理]
```

```mermaid
sequenceDiagram
    participant U as 顾客
    participant A as Agent
    participant C as 商户服务
    participant K as 原生支付UI
    participant P as PSP
    U->>A: 复购意图
    A->>C: 订单提案 不带支付凭证
    C->>C: 核验商户顾客范围和同意
    C->>K: 创建受控当前checkout
    K-->>U: 展示合格方式与本次金额
    U->>K: 选择 确认及必要认证
    K->>P: 提交本次付款
    P-->>C: PSP回执或待认证/未知结果
    C->>P: 必要时回读原操作
    C-->>A: 独立业务结果与待办
    A-->>U: 解释状态，不推断资金成功
```

## 4. 📊 执行路径选型矩阵

| 路径 | 场景/接入成本 | 关键门禁与可靠性 | 生态与局限 | TCO单位 |
|---|---|---|---|---|
| Stripe Checkout Sessions + Elements | 已用Stripe；创建正确Customer范围的Session并设置保存/展示策略 | 同意、allow_redisplay与当前支付批准分开；检查订阅删除依赖 | 本文不是PaymentIntents UI集成迁移指南；Link与商户保存不是同一存储范围 | 平台/支付产品、模型、商户服务、客服与失败恢复分别计量 |
| Adyen Sessions/Advanced + tokens | 已有Adyen；保存token与shopper关联、订阅生命周期事件 | merchant/account范围、当前用途与交易类型；支持方法逐项验收 | Sessions建token不等于能单靠Sessions执行所有off-session付款；one-click钱包限制按产品核验 | 交易/产品合同、集成、状态事件和人工分别询价 |
| 商户checkout新收集/选择 | 缺顾客身份、同意或方式兼容性证据 | 不展示或复用未知凭证；仍需本次金额确认 | 增加交互摩擦但避免模型索取敏感支付数据 | 原生checkout、顾客交互、人工协助；不是“零成本” |

Adyen文档明确：存储的Apple Pay/Google Pay/Samsung Pay token不能据此用于one-click，订阅或unscheduled用途另有其产品支持规则。[A3] 不把某一种钱包的储存能力推广成任意用法。

此表比较商业集成责任，不比较token数学安全性，也不宣称跨PSP可直接搬用凭证。本轮未核验统一 `official_list_price` 或端到端成本优势。

## 5. 🧪 效果、预算与七卡学习报告

对同类合格复购请求，分别测量身份匹配、展示资格、顾客选择、必要认证、付款授权/结算和订单完成；不要把“卡已显示”当复购转化。

`C_repeat = 模型/平台 + checkout/PSP + 顾客同意处理 + 状态/事件 + 认证/失败人工`。

交互页只用显式输入的synthetic数量及每单预算计算；缺项保持 `not_measured`。没有自动选择顾客卡、实际扣款或保存凭证。金额采用分单位验证，拒绝超精度/unsafe输入。

| 项目 | 值 | 等级 |
|---|---|---|
| 转化提升、付款成功、P95 | `null` | `not_measured` |
| 跨方案每单统一美元价 | 未核验 | 非 `official_list_price` |
| 展示/同意/执行场景 | 合成推演 | `synthetic`，非真实支付或模型评测 |

[业务交互H5](../reports/2026-12-31-commerce-selection/saved-method-display/study.html) · [SVG](../reports/2026-12-31-commerce-selection/saved-method-display/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/saved-method-display/index.html)。无封存模型测试数据，不绘制概率或性能条。

## 6. 🛠️ 商业上线Checklist

- [ ] 核验商户、Customer/shopper与当前会话映射，不按末位信息猜身份。
- [ ] 明确使用Checkout Sessions或PaymentIntents、Sessions或Advanced，不能混用参数语义。
- [ ] 保存用途、展示政策与本次付款批准分别记录。
- [ ] 同意不足不批量改always；过滤覆盖行为通过实际UI验收。
- [ ] 只向受控PSP UI传必要信息，不把client secret/支付token交给模型。
- [ ] 变更金额/币种/订单范围后重新确认，必要认证不跳过。
- [ ] 核验Adyen merchant scope、Token Groups启用状态及钱包用途限制。
- [ ] 删除方式前展示订阅依赖，不承诺删除等于取消全部合同。
- [ ] 处理token更新/禁用与本地投影；已开始交易另查原操作。
- [ ] 独立核对授权、capture/结算和订单；未知结果不换卡盲重扣。

### 官方来源

- [S1 Stripe：Checkout Sessions保存与重新展示](https://docs.stripe.com/payments/checkout/save-customer-payment-methods)
- [S2 Stripe：PaymentMethod对象](https://docs.stripe.com/api/payment_methods/object)
- [S3 Stripe：Checkout Sessions支付中保存，Elements变体](https://docs.stripe.com/payments/checkout/save-during-payment?ui=elements)
- [S4 Stripe：SetupIntent保存未来支付](https://docs.stripe.com/payments/save-and-reuse)
- [A1 Adyen tokenization与shopper/merchant范围](https://docs.adyen.com/online-payments/tokenization/)
- [A2 Adyen创建token及生命周期](https://docs.adyen.com/online-payments/tokenization/create-tokens)
- [A3 Adyen token付款类型与限制](https://docs.adyen.com/online-payments/tokenization/make-token-payments)

AI-assisted synthesis. 官方指南已读取；实际PSP账户/支付未执行。商户、支付与隐私责任人需联合审核，不把UI配置说明当法律或网络合规保证。
