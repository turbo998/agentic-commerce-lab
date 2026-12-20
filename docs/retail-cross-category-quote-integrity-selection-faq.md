# 跨品类 AI 导购：报价完整性与结账路径选型 FAQ

**语言**：中文 | [English](retail-cross-category-quote-integrity-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 1  
**读者**：零售电商 Cloud & AI Solution Architect  
**证据属性**：官方文档 + 合成架构案例；商业转化、支付成功率、API 时延均为 `not_measured`。  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card 架构就绪度报告](../reports/2026-12-20-commerce-selection/retail/index.html)

## ① 📌 核心选型结论速览

**跨品类搭配应先解决“整套能否买到、最终到底多少钱”，再优化推荐语言。** 配件与主商品需要精确匹配变体、数量、配送方式和退货条件。向量相似度不能证明兼容性；目录价格不能证明最终含税到手价。

- **单 Shopify 商户、尽快上线**：保留商户结账页；Agent 负责选品、解释与预填，买家完成支付确认。不要为缩短一步跳转重建支付 UI。
- **跨商户、复杂搭配与跨 ERP**：使用专业代码编排，独立保存每个商户的报价与订单状态。不存在天然的跨商户原子购物车。
- **门店员工或内部销售辅助**：Copilot Studio + Dynamics 365 连接器适合作为受控工作入口；退款、下单和价格特批仍进入确定性业务服务。
- **授权边界**：商品替换、付款总额增加、收款商户变化、配送方式变化或优惠失效时，废止旧确认并重新报价。自动放行条件来自商户与买家政策，不是模型置信度阈值。

**能力突破追踪**：Shopify 官方变更说明标注，自 **2026-12-07** 起 Storefront API 的 `cart.deliveryGroups` 可以包含自提组，并反映结账阶段的配送选择。[S2] 这是已公开的近期能力，不是声称 12 月 20 日的新发布。对“线上选套装、部分邮寄、部分到店自提”的导购，应检查所有配送组，不能只读取第一组。

## ② 🎯 业务方与架构师 Q&A

### Q1：为什么推荐点击率提高，成交和毛利未必提高？

用户点击“相似商品”后才发现尺码缺货、镜头配件不兼容或自提点不支持整套商品，会直接退出。推荐排序应先执行硬约束：目标变体可售、地域可配送、兼容关系有权威依据；再优化相关性与预期毛利。缺少兼容证据时显示“待确认”，不要让模型补造关系。

业务验收分开记录 **推荐曝光、合格搭配曝光、最终报价确认、订单成立、支付终态、退货后贡献毛利**。这些事件不能用“Agent 回复成功”代替。

### Q2：Shopify Cart MCP、Checkout MCP、浏览器 Agent 怎么选？

Cart MCP 适合长会话选品，金额是估算。Checkout MCP 适合服务器管理结账会话；官方要求 `complete_checkout` 使用 token authentication，非终态可能需要 `continue_url` 人工交接。[S1] 浏览器中的 Checkout WebMCP 使用买家当前结账环境，不能当作服务器 API 的无条件替代。

特别注意：Cart MCP 的 `update_cart` 是 **PUT 全量替换**，不是 Storefront API 的局部补丁。更新一个配件时必须读取当前状态、保留完整上下文，再提交完整购物车，否则遗漏字段会被移除。[S1] 不把这一语义推广到所有 Shopify 接口。

### Q3：如何保证超时后不重扣、部分订单失败后不谎报成功？

业务服务保存 `purchase_intent_id`、报价版本、商户订单 ID、PSP 对象 ID与操作幂等键。重试同一操作复用同一键；变更请求参数不能沿用旧键。先回读既有结果，再决定重试，不能把 HTTP 超时解释成失败。

跨商户只承诺 **可观察、可补偿的 Saga**。已授权未捕获可尝试撤销；已捕获进入退款流程；已发货进入售后流程。补偿有费用与失败可能，不能称为数据库回滚。退款请求获受理也不等于退款终态成功。[S4]

## ③ 🧭 可视化图解

决策树：先按交易边界选路径，而不是按模型品牌选路径。

```mermaid
flowchart TD
    A["跨品类导购"] --> B{"是否单一 Shopify 商户?"}
    B -->|是| C{"是否必须服务器管理结账?"}
    C -->|否| D["预填购物车 + 商户结账页 + 买家确认"]
    C -->|是| E["Checkout MCP + 鉴权 + requires_escalation 交接"]
    B -->|否| F["专业代码编排 + 每商户报价 + 独立订单 Saga"]
    F --> G["任何实质变更重新确认"]
```

端到端架构：模型只能提出交易意图，执行服务控制授权和凭证。

```mermaid
flowchart LR
    subgraph Proposal["非确定性提案层"]
        U["买家意图"] --> R["混合检索 + 兼容证据"]
        R --> P["搭配提案"]
    end
    subgraph Control["确定性交易控制面"]
        Q["实时变体 / 配送 / 税费报价"] --> H["绑定报价版本的确认"]
        H --> X["幂等操作账本 + Saga"]
    end
    P --> Q
    X --> M["Shopify / ERP 订单"]
    X --> V["PSP / 商户结账"]
    M --> O["回读 + 对账 + 售后"]
    V --> O
```

授权与下单时序：价格漂移必须阻断旧授权。

```mermaid
sequenceDiagram
    actor Buyer as 买家
    participant Agent as 导购 Agent
    participant Gate as 交易控制服务
    participant Shop as 商户
    Buyer->>Agent: 搭配需求与预算
    Agent->>Gate: 结构化商品提案
    Gate->>Shop: 读取实时结账报价
    Shop-->>Gate: 商品、配送、税费与报价版本
    Gate-->>Buyer: 展示最终报价与分单边界
    Buyer->>Gate: 确认当前报价
    Gate->>Shop: 复核并执行同一交易意图
    alt 报价实质变化
        Gate-->>Buyer: 作废旧确认，重新报价
    else 执行结果不确定
        Gate->>Shop: 按既有订单或结账 ID 回读
        Gate-->>Buyer: 明确处理中，不重复创建新交易
    end
```

## ④ 📊 平台与支付路径决策矩阵

| 路径 | 适用场景 | 接入成本 | 风控与安全边界 | 生态覆盖 | 费率 / API 成本 |
|---|---|---|---|---|---|
| Shopify 商户结账交接 | 单店快速上线 | 相对较低；仍需目录与状态映射 | 商户 UI 处理支付挑战；Agent 不接触卡凭证 | 单商户；多店分别交接 | 商户套餐与 PSP 合同；未核验金额 |
| Checkout MCP | 服务器侧结账会话 | 中等；鉴权、状态与消息处理 | 读取真实状态；必要时人工升级 | 取决于商户支持与 Agent 身份 | 工程估算，非官方报价 |
| Copilot Studio + Dynamics 365 | 内部销售与辅助下单 | 连接器、许可证、环境治理 | 用户凭证默认；连接器权限不等于交易批准 [S3] | Microsoft 与受支持外部连接器 | 许可证 + 运行成本，`not_measured` |
| Foundry + LangGraph / Semantic Kernel | 跨商户与自定义事务 | 较高；团队承担状态、部署与运维 | 把资金控制放在独立服务，显式逐操作批准 | ERP / CRM / PSP 定制适配 | 模型 + 检索 + 编排 + 运维，`not_measured` |
| Stripe 卖家范围 SPT | 已接入卖家范围授权 | 需商户 profile 与支付集成 | 绑定卖家、币种、金额上限与到期；仍需处理挑战 [S5] | 官方列明国家与卖家接入，不是全球通用 | 与收单合同分开核验 |

这里的接入成本是架构工作量判断，不是工期或报价承诺。Shopify Sidekick 是商户辅助产品，不应直接视为面向所有消费者的跨商户支付 Agent。[S6]

## ⑤ 🧪 转化率、成本测算与 7-Card

**实测状态**：没有商户/PSP 凭证，也未运行商业 A/B 试验。转化提升、重扣率、退款成功率和 P95 时延全部 `not_measured`，不沿用历史文档中的百分比。

建议预注册：以买家或账户为随机化单位，固定价格与活动分层；报告订单转化、退货后贡献毛利、人工升级率以及每个有效订单的完整服务成本。须另记缺货与 API 错误，不能只保留成功样本。

```text
有效订单率 = 成立且符合验收定义的订单数 / 合格实验会话数
退货后贡献 = 销售收款（退款与费用扣除前） - 实际退款/拒付损失
           - 商品净成本 - 履约 - 支付服务费 - Agent 服务成本
每有效订单服务成本 = 全部实验服务成本 / 有效订单数
若分母缺失或为 0：结果未定义，不记成 0
```

退款与拒付损失按唯一资金事件去重，同一损失只计一次；若使用已扣退款的净收款口径，不再扣一次退款。

[七张 4:5 卡片](../reports/2026-12-20-commerce-selection/retail/index.html)展示架构、案例、计划验收矩阵、授权契约、扰动计划、未测时延与上线边界；**不是模型 benchmark，也不声称生产已验证**。

## ⑥ 🛠️ 商业上线风控与架构评审 Checklist

- [ ] 变体、兼容关系、配送组和含税总额均来自权威商户数据。
- [ ] 全量购物车更新不会删除未修改的字段或商品。
- [ ] 价格、商户、替换品或配送变化会废止旧确认。
- [ ] 支付挑战、身份验证与授权失败有清晰人工交接。
- [ ] 幂等键、商户订单 ID 与 PSP 对象可跨超时回读。
- [ ] 部分订单、补偿失败与退款处理中不会显示“全部成功”。
- [ ] 跟踪退款后毛利，而非只看点击率与加购率。
- [ ] 商户合同、国家范围、数据最小化与运营责任已评审。

**官方来源（检索于 2026-12-20 / 21 BJT）**

- [S1 Shopify：Carts and checkout for agents](https://shopify.dev/docs/agents/carts-and-checkout)；页面未提供已核验的更新日期。
- [S2 Shopify：Cart delivery groups can include pickup](https://shopify.dev/changelog/posts/cart-delivery-groups-can-include-a-pickup-group)；公告 2026-12-02，生效 2026-12-07。
- [S3 Microsoft：Use Power Platform connectors](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-connectors)。
- [S4 Stripe：Refund and cancel payments](https://docs.stripe.com/refunds?locale=en-US)。
- [S5 Stripe：Shared payment tokens — agents](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens.md?agent-seller=agent&locale=en-US)。
- [S6 Shopify：Getting started with Sidekick](https://help.shopify.com/en/manual/ai-powered-tools/sidekick/set-up)；官方检索摘要说明其在商户后台使用，不能代表商户与客户交谈。直接页面读取 403。

AI 辅助研究；架构建议不是法律意见、商户可用性承诺或支付认证。
