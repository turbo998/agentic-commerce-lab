# 跨境多语种售后：退货与原支付退款授权选型 FAQ

**语言**：中文 | [English](multilingual-returns-original-payment-authority-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 4  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/returns/index.html)  
**口径**：官方资料与 `synthetic` 售后案例；自动解决率、退款成功率与时延 `not_measured`。

## ① 📌 核心选型结论速览

**语言理解可以交给 Agent；订单归属、退货资格、退款额度与资金目的地必须由业务与支付系统决定。** 退货申请获准、包裹收到、库存恢复、退款提交和资金到账不是同一状态。

- **Shopify 托管订单**：优先让 Shopify 的订单/退款接口成为退款写入者，不在后台另行发起同一笔 Stripe/PayPal 退款。
- **自建电商 + 独立 PSP**：订单服务负责资格与金额，原 PSP 负责资金退款，CRM 只展示已核验状态与通知。
- **多品牌、跨境与复杂人工售后**：专业代码管理持久状态与异常；Copilot Studio / Agentforce 提供客服入口，但不自动拥有付款权限。
- **多语种政策**：保留原始条款、适用市场与版本；翻译用于解释，不能把某个国家或商户的退货期限推广为全球规则。

**近期能力与要求追踪**：Shopify Built for Shopify 对提供买家自助体验的退换货与订阅应用，要求自 **2026-12-01** 起使用 Customer Account API 认证。[S3] 这是特定资格计划要求，不是对所有 Shopify 应用的概括。另需注意 `refundCreate` 已要求幂等指令，而 `returnCreate` 的相关支持说明指向 **2027-01**；不能把未来版本能力当成当前能力。[S1][S2]

## ② 🎯 业务方与架构师 Q&A

### Q1：买家用中文说“退两件”，Agent 能直接退款吗？

先通过商户认证确认订单归属，再将自然语言映射到具体订单行、已履约数量、已退数量与原因。由受控政策服务计算资格和可退金额；歧义、赠品/组合促销、超额退款与特殊税费交人工。

订单金额保存原币种与最小货币单位；显示语言改变不改变货币身份。部分退款必须对齐商品行、优惠与税费分摊，不能把本地化显示字符串当作授权金额。业务库存和退款账本分别更新，不能因一句“收到货”同时完成两个系统。

### Q2：Shopify returnCreate 与 refundCreate 为什么不能混用？

`returnCreate` 创建 OPEN return，并假设客户退货申请已批准；它还建立 reverse fulfillment order。[S1] 调用它不是“等平台自动替我审批”，更不是“退款已完成”。

`refundCreate` 可处理商品、运费、税费和店铺积分等退款场景，并可在特定条件下允许超额退款。[S2] 本方案默认禁止超额，任何例外必须取得独立财务授权。是否恢复库存与资金退款要分别核验，避免退款与实物接收状态互相伪造。

Shopify App Store 退款要求强调原支付处理方；退款时发放 store credit 也须使用规定的平台 mutation。[S4] “原处理方”不等于任意银行卡；store credit 不等于原卡现金到账。

### Q3：PSP 返回退款对象，为什么还要后续回读？

Stripe 退款可能处于 pending、requires_action 或 failed。余额不足和银行处理可能改变结果；官方限制一般退款回到原付款方式。[S5] 不自动切换到买家在聊天里提供的新账户。真正需要替代退款方式的异常，按 PSP 指引和商户审核流程处理。

重复 webhook、客户端超时与争议事件必须关联到同一原交易及退款 ID。Stripe 明确提醒银行扣款类付款可能有退款与争议双重补偿风险。[S5] PayPal 的 idempotency 以支持的 API 和保存期限为边界，不能把 `PayPal-Request-Id` 当作永久全系统去重。[S6]

## ③ 🧭 可视化图解

选择资金写入者：先看原订单由谁托管。

```mermaid
flowchart TD
    A["多语种退货请求"] --> B["认证买家与订单归属"]
    B --> C{"订单/退款由 Shopify 托管?"}
    C -->|是| D["Shopify return / refund 生命周期"]
    C -->|否| E["自建订单资格服务 + 原 PSP 退款"]
    D --> F["CRM 展示已核验状态"]
    E --> F
    F --> G{"歧义、超额或异常?"}
    G -->|是| H["人工客服 / 财务审核"]
    G -->|否| I["明确区分退货、入库与退款终态"]
```

端到端架构：语言层不持有退款凭证。

```mermaid
flowchart LR
    U["买家消息 + 商户认证"] --> A["多语种 Agent"]
    A --> P["政策版本 + 订单资格"]
    P --> H["金额与例外审批"]
    H --> L["单一退款写入者 + 操作账本"]
    L --> S["Shopify 或原 PSP"]
    L --> W["仓库独立退货/入库"]
    S --> R["回读与退款对账"]
    W --> R
    R --> C["CRM 可审计通知"]
```

时序图：提交退款后保留处理中，不提前说到账。

```mermaid
sequenceDiagram
    actor Buyer as 买家
    participant Agent as 售后 Agent
    participant Order as 订单/政策服务
    participant Refund as 退款写入者
    participant PSP as 平台或原 PSP
    Buyer->>Agent: 多语种退货需求
    Agent->>Order: 认证订单与具体商品行
    Order-->>Buyer: 资格、金额、币种与退货条件
    Buyer->>Order: 确认当前方案
    Order->>Refund: 受控退款指令
    Refund->>PSP: 原交易上的幂等退款
    PSP-->>Refund: 退款 ID / pending
    Refund-->>Buyer: 已提交，尚未确认到账
    PSP->>Refund: 事件通知
    Refund->>PSP: 回读真实退款状态
    Refund-->>Buyer: 已核验终态或人工处理
```

## ④ 📊 平台与资金路径决策矩阵

| 路径 | 适用场景 | 接入成本 | 风控与安全边界 | 生态覆盖 | 费率 / API 成本 |
|---|---|---|---|---|---|
| Shopify 原生退货/退款 | Shopify 托管订单 | 较低至中等；精确生命周期 | return 不等于 refund；版本与幂等语义必须匹配 | Shopify 商户与支付处理方 | 套餐、原 PSP 与商户合同；未核验金额 |
| Stripe Refund API | 自建且原收款为 Stripe | 原交易映射、异步事件与回读 | 原付款方式；退款累计上限；失败与争议分流 | 原交易支持的付款方式 | 原处理费通常不返还；具体费用按合同 [S5] |
| PayPal Payments API / Toolkit | 原 PayPal capture | capture/refund ID 与去重 | Toolkit 不替代金额审批；按 API 支持幂等 | PayPal 原交易与账户范围 | 地域合同与退款条款，未核验 |
| Copilot Studio + Dynamics 365 | 内部客服与跨系统任务 | 连接器、许可证和治理 | 实际下游权限与退款审批独立 | 受支持连接器 | 许可证 + 流程 + 人工，`not_measured` |
| Salesforce Agentforce | Salesforce 服务流程 | CRM、动作与数据权限集成 | CRM 工单完成不等于 PSP 资金到账 | 既有 Salesforce 生态，动作资格另核验 | 商务合同 + 动作运行，未核验 |
| Foundry + 专业代码 | 多品牌、跨境与复杂补偿 | 较高；自管账本与适配 | 单写入者、版本政策、异步对账与异常恢复 | 自定义商户/ERP/PSP | 模型 + 工具 + 存储 + 运维，`not_measured` |

这是架构定位比较，不是声称每个 CRM 产品都原生支持每种 PSP 退款。对于平台托管订单，绕开平台另调原 PSP 可能导致重复退款或状态不一致。

## ⑤ 🧪 成本测算与 7-Card

```text
单售后完整成本 = 模型/翻译 + 订单查询 + 人工审核 + 逆向物流
               + 原交易未返还费用 + FX/税费处理 + 运营对账
安全自动解决率 = 无后续重复补偿且符合政策的已解决案件 / 合格售后案件
退款终态成功率与银行实际到账时间：分别测量
未知或 0 分母：未定义，不用 0 替代
```

实验按案件或买家随机化，保留多次联系、升级人工、争议与失败退款，不只统计“客服结束聊天”。衡量重复补偿、政策错误、客户再次联系与退款后毛利。没有客户和支付试验，本轮所有商业结果为 `not_measured`。

[七卡报告](../reports/2026-12-20-commerce-selection/returns/index.html)提供身份、原交易、金额与退款状态的计划验收；不复用任何厂商示例“成功率”作为实测。

## ⑥ 🛠️ 商业上线 Checklist

- [ ] 客户认证、订单归属与市场政策版本均已核验。
- [ ] 自然语言明确对应商品行、数量与原币种。
- [ ] 退货批准、包裹接收、恢复库存与退款分开记录。
- [ ] 平台托管退款只有一个写入者，不重复调用 PSP。
- [ ] 幂等支持按具体 mutation/API 版本核验。
- [ ] 超额退款、店铺积分和特殊税费有独立授权。
- [ ] pending / requires_action / failed 不显示“已到账”。
- [ ] 原支付退款目的地不可被聊天内容任意替换。
- [ ] 争议与退款相关联，避免双重补偿。
- [ ] 多语种解释不改变法律/政策范围，敏感数据最小化。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Shopify returnCreate，2026-10 文档](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/returnCreate)；其中 2027-01 能力为未来版本说明。
- [S2 Shopify refundCreate，2026-10 文档](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/refundCreate)；文档说明 2026-07 起要求幂等指令。
- [S3 Built for Shopify 身份认证要求](https://shopify.dev/changelog/posts/built-for-shopify-requirements-for-returns-and-exchanges-and-subscription-apps)；公告 2026-06-17，正文生效日 2026-12-01。
- [S4 Shopify 原支付处理方退款要求](https://shopify.dev/changelog/posts/process-refunds-only-through-the-original-payment-processor-requirement-update)；公告 2026-03-20，已发布应用正文生效日 2026-04-22。
- [S5 Stripe Refund and cancel payments](https://docs.stripe.com/refunds?locale=en-US)。
- [S6 PayPal idempotency](https://developer.paypal.com/reference/guidelines/idempotency/)；官方索引片段核验，直接页面正文未取得。
- [PayPal 官方 Agent Toolkit](https://github.com/paypal/agent-toolkit)。

AI 辅助研究；退货政策与地域法规仍需商户法务审查，不是法律意见或支付认证。
