# 礼品退货 Agent：收礼人的退换权，不会转移购买人的付款权限

[English](retail-agent-gift-recipient-return-routing-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/gift-recipient-return-routing/study.html) · [SVG](../reports/2026-12-31-commerce-selection/gift-recipient-return-routing/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未创建礼品收据、RMA、邮件、礼品卡、换货或扣费。商业 KPI/时延均为 `null / not_measured`。

## 1. 执行选型结论

**业务决策**：收礼人希望让 AI Agent 换尺码，不想麻烦送礼人。需要分清原付款人、收礼人、可退礼物、通知目的地、信用受益人和可能的新换货支付。

具体选型边界：Loop 指南说明，商户使用 Shopify native exchange 时，**当前不能支持该 Loop gift-return 路径**，因为无法阻止原购买人收到通知。其收礼人只可选 store credit 或换货，不能退回原支付方式。[1] 不能扩大解释成“Shopify 完全不支持礼品退货”，这是特定集成路径限制。

- **Loop**：适合其已文档化的 gift receipt/QR 与人工 inquiry 路径，先核验原生换货兼容性及通知。[1]
- **ReturnGO**：所引 Gift Returns 只支持 **store credit/new gift card**，不是 Loop 相同换货选项；文档列明 Premium/Pro/Enterprise。[2]
- **AfterShip Returns**：支持 credit 或换货，但随电商平台变化；其表格对 BigCommerce、Salesforce Commerce Cloud 不列礼品 store credit，而支持换货。[3]

**动态说明**：ReturnGO 指南明确 Last Updated 为 **2026-06-14**；AfterShip 新平台 returns-page 指南日期为 **2026-11-16**，区分页面展示和退货策略执行。[4] 文档日期不冒充功能发布。未核验到 1 月 1 日同日发布。

## 2. 业务与架构师问答

### Q1：找到原订单后，Agent 可以把收礼人当原购买人吗？

不可以。原订单/付款人应与收礼人获准联系方式、地址和礼品 resolution 分开。用支持的收据/查询或商户协助流程确认礼物范围，不能为退一件礼物披露购买人整单或完整档案。

Loop 允许购买人为礼品收据选择商品，同单可给不同收礼人生成多张；没有订单信息时走 inquiry 等商户人工处理，不是已授权完成退货。[1] QR/收据链接是敏感工作流材料，不应发布到模型轨迹或当无限制订单管理权。

ReturnGO 在流程更新联系方式时可为收礼人创建店铺 customer record；AfterShip 将收礼人信息放 RMA，其指南限制只有 Admin/Manager 可编辑 recipient address。[2][3] 不能为了改通知目的地，偷偷把原购买人的全局 profile/email 换成收礼人。

### Q2：能保证购买人不知情吗？Credit 可以发到任意账户吗？

不能无条件承诺保密。需核对整条通知链：退货应用、电商平台、换货单、礼品卡提供方、营销集成。Loop 的 native-exchange 限制正是通知不兼容；其指南还警告 Loop notification 与 Klaviyo gift event flow 同开可能重复发送 inquiry 消息。[1]

AfterShip 指南将后续更新发收礼人，并在 Recipient 区保存地址/联系；credit 可由电商平台或配置的第三方 credit app 处理，应在该系统对账签发和投递。[3] Loop 的 store-credit automation 用 Shopify Gift Card API，因此“store credit”也不一定是原生 customer-account credit balance。[5]

绑定收礼人/受益人、商店、币种、金额、RMA 和 resolution。请求确认不是礼品卡已签发、邮件已送达或新订单已履约；礼品卡码和兑换链接不进入通用模型上下文。

### Q3：换货更贵，或所需尺码缺货，应该怎么办？

AfterShip 说明 upsell 差额由收礼人通过商户配置的 Shopify 或 Stripe checkout 支付。这是**收礼人新批准的付款**，不授权再次扣购买人的原卡；其 gift flow 不提供原路退款。[3]

Loop 说明 Automated Out of Stock 开启时，缺货礼品换货默认转 store credit，否则进入 Needs Review。应解释商户已配置结果，而非让 Agent 发明替代商品或 credit 策略。[1]

ReturnGO 所引礼品功能只暴露其支持的 credit/gift-card resolutions。[2] 平台普通退货有某功能，不证明 gift path 也有。原订单信息、收礼身份、resolution 资格或通知行为不明时，转有权商户复核，不调用广权支付/退款工具。

## 3. 决策与交易架构

```mermaid
flowchart TD
    A[收礼人要求退货或换尺码] --> B{礼品证据可用}
    B -->|收据或支持查询| C[核验礼物与收礼人范围]
    B -->|缺失| D[商户协助 inquiry]
    C --> E{实际平台与集成支持}
    D --> E
    E -->|Loop| F[核验 native-exchange 限制及 resolution]
    E -->|ReturnGO| G[合格 credit 或新 gift card]
    E -->|AfterShip| H[平台特定 credit 或换货]
    F --> I[确认受益人 通知与任何新付款]
    G --> I
    H --> I
    I --> J[执行获准 RMA 并核验独立回执]
```

```mermaid
flowchart LR
    U[收礼人] --> A[Agent 解释支持的结果]
    O[原订单和付款人] --> C[控制面<br/>礼物范围 收礼人 受益人 通知 同意]
    A --> C
    C --> L[Loop gift workflow]
    C --> R[ReturnGO gift policy]
    C --> S[AfterShip 平台特定礼品路径]
    L --> D[数据面<br/>RMA 收货 Credit 或换货单]
    R --> D
    S --> D
    D --> N[收礼人通知和签发证据]
    D --> P[差额需独立收礼人 checkout]
    N --> V[商业对账]
    P --> V
```

```mermaid
sequenceDiagram
    participant U as 收礼人
    participant A as Agent
    participant C as 商户控制
    participant R as 退货平台
    participant P as Credit 或 checkout
    U->>A: 换尺码或礼品额度
    A->>C: 礼品引用 所选商品与期望
    C->>R: 核验实际 gift workflow 和通知兼容
    R-->>C: 支持 resolution 或商户复核
    C-->>U: 收礼信息 费用 credit/换货和披露
    U->>C: 确认具体支持结果
    C->>R: 一个获准 gift RMA 操作
    R-->>C: RMA 及后续收货换货证据
    C->>P: 独立获准 credit 或收礼人 checkout
    C->>P: 重读签发或支付结果
    C-->>U: 请求 credit 付款与发货状态分开
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Loop gift returns/receipts | 既有 Loop；QR/所选礼物和人工 inquiry | 所引 Shopify native-exchange 不兼容；只支持收礼 credit/换货；OOS 策略 | 指南称 should available all plans；核验合同配置与通知 | Returns 合同、物流、credit 义务、换货履约和支持 |
| ReturnGO Gift Returns | 礼品 credit/gift-card 路径 | 不是换货等价路径；policy rule 需包含 gifts | 指南列 Premium/Pro/Enterprise；收礼记录/通知分开 | 套餐、RMA、credit/gift-card 操作与复核 |
| AfterShip gift path | 多电商平台，人工/自动路径 | 支持随平台变化；隐藏原路退款；upsell 需收礼人新 checkout | 指南列 Essentials/Premium/Enterprise；新平台设置不同 | 套餐、物流、credit 提供方、checkout 和通知 |
| 商户协助的受控 Agent | 无收据或受益人/隐私未决 | 人工验证礼物与实际能力，不擅扣购买人原卡 | 已签约退货/订单/credit 系统，不在模型内自建价值账本 | 模型/入口、有权复核、API/状态和异常 |

未核验数字 `official_list_price`。发出 credit 是义务/价值转移，不是已收收入或实测留存提升。

## 5. 指标计划与可视化学习

计划案例：同单多个礼物、缺原单信息、Loop 开启 native exchange、平台不支持 gift credit、换货缺货、重复通知、credit 签发结果未知后重试。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 正确收礼人/商品/受益人/通知路径 | `null` | `not_measured` |
| 礼品换货完成、实际留存、P95 | `null` | `not_measured` |
| 统一每礼品退货单价 | 未核验 | 不是 `official_list_price` |
| 礼品案例与运营预算 | 示意 | `synthetic` |

`C_gift = 模型/入口 + 退货平台 + 收礼核验 + 通知 + credit/换货对账 + 异常`。运费、差价、发出 credit 和软件运营分别展示。

[交互 H5](../reports/2026-12-31-commerce-selection/gift-recipient-return-routing/study.html) · [SVG](../reports/2026-12-31-commerce-selection/gift-recipient-return-routing/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/gift-recipient-return-routing/index.html)。

## 6. 商业上线检查表

- [ ] 原付款人、收礼人和 credit 受益人分别保存。
- [ ] 核验礼物范围，不披露无关订单/档案。
- [ ] 缺单信息 inquiry 走文档规定人工协助。
- [ ] 核验 returns/eCommerce/plan 实际兼容性。
- [ ] 承诺隐私前检查 Loop native-exchange 通知限制。
- [ ] 核验 gift-specific resolution，不借用普通功能承诺。
- [ ] RMA 收礼信息不替换购买人全局联系方式。
- [ ] 识别所有通知生产方，防重复 inquiry 消息。
- [ ] 绑定 credit 金额/币种/受益人，不把码放模型日志。
- [ ] Upsell 差额须收礼人批准 checkout。
- [ ] 执行前解释已配置缺货处理。
- [ ] 重试前对账原 RMA、credit/支付和换货回执。

### 官方证据

1. [Loop Gift Returns 与 Gift Receipts](https://help.loopreturns.com/en/articles/1911041)
2. [ReturnGO Gift Returns，2026-06-14 更新](https://support.returngo.ai/gift-returns)
3. [AfterShip gift resolutions/平台支持](https://support.aftership.com/en/returns/articles/15389151-enable-gift-returns-for-your-customers)
4. [AfterShip 新平台 returns page，11 月 16 日指南](https://support.aftership.com/en/platform/articles/18347520-set-up-your-returns-page)
5. [Loop Store Credit Automation 实现](https://help.loopreturns.com/en/articles/1910081)

AI 辅助综合，未真实测试礼品流程或通知投递。不归档来源截图、临时签名附件链接及个人作者署名。需退货、隐私、财务和支付负责人复核。
