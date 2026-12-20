# SaaS 续费挽留：优惠、暂停与续费授权选型 FAQ

**语言**：中文 | [English](saas-retention-renewal-authority-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 5  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/retention/index.html)  
**口径**：官方资料与 `synthetic` 订阅案例；留存提升、净收入与时延 `not_measured`。

## ① 📌 核心选型结论速览

**挽留推荐不等于续费同意，暂停收款不等于暂停服务，账单更新不等于权益已生效。** SaaS Agent 可以解释方案与匹配已批准优惠，但不应凭“用户有兴趣”撤销退订或延长付款授权。

- **标准 Stripe Billing 订阅**：优先利用 customer portal、已批准的 retention rules 和受控价格目录；保留清晰取消入口。[S1][S2]
- **CRM 驱动企业续约**：Copilot Studio + Dynamics 365 或 Agentforce 负责销售/客服流程；订阅系统仍拥有合同、账单与权益状态。
- **跨产品用量、企业合同和自定义权益**：专业代码管理批准、价格版本、变更与账单对账；不能依赖模型生成新的定价承诺。
- **优惠控制**：设置资格、预算、次数、期限与可叠加规则。营销模型提出方案，确定性优惠服务决定是否可用。

**近期能力追踪**：Stripe 官方 changelog 在 **2026-10-28** 记录 redesigned customer portal 的订阅暂停功能，可在 portal configuration 启用；现有集成不自动开启。[S3] 当前 pause subscription 文档要求 flexible billing mode；这与 `pause_collection` 的语义不同。[S4][S5] 不把这一功能称为当日发布。

## ② 🎯 业务方与架构师 Q&A

### Q1：“给我优惠看看”，能否自动保留订阅？

不能。用户选择优惠、降级或暂停，必须看见新的价格、期限、下次计费与权益变化，并明确接受。没有接受或流程失败，原取消意图保持有效；不得把问答、调查完成或点击推荐当作续费批准。

Stripe retention rules 按配置分支顺序匹配，可提供折扣、降级或暂停；specific-price rule 优先于 all-prices rule。[S2] 当前文档说明 retention rules 与原有 retention coupons 不能同时使用，开启前需迁移审查，不能在两条路径重复补贴。

### Q2：暂停收款、暂停订阅与月底取消有什么区别？

| 行为 | 服务与账单含义 | 架构动作 |
|---|---|---|
| `pause_collection` | 订阅仍 active，发票继续生成，收款暂停 [S4] | 核验 draft/uncollectible/void 选择；旧发票可能继续重试 |
| pause subscription | 暂停服务交付与新发票生成；有适用条件 [S5] | 按真实状态与权益事件停止服务；既有发票另处理 |
| `cancel_at_period_end` | 保留当前已付款周期，未来终止 [S6] | 保留到期权益；取消撤销需明确批准 |
| 立即取消 | 按实际取消、比例分摊与退款配置处理 [S6] | 不假定自动退款，也不假定旧订阅可原地恢复 |

这是 Billing 状态与应用权益的契约，不是仅更换聊天文案。暂停功能、发票行为和商户协议要按目标账户配置核验。

### Q3：为什么不能拿“发票已付”作为所有订阅升级的唯一证据？

Stripe pending updates 通常可以把支持的变更与生成发票的成功付款关联，但不是所有更新都会创建 pending update；取消标志或配置变更可立即生效。[S7]

当前官方文档还注明：暂停订阅的恢复尝试若使状态变为 active 或 past_due，匹配的 pending update 可能在付款未成功时应用。[S7] 因此不能宣称“pending update 永远保证先付款再变更”。应用在高价值权益开放前联合核验 **真实订阅版本、发票/付款结果、已批准方案与权益政策**，而非仅依赖回调的某个事件名。

比例分摊产生的负项不是自动现金退款，正项也不必立即收取。[S8] 展示报价与发票预计结果，实际回读后再确认到账、权益与下一次计费。

## ③ 🧭 可视化图解

决策树：先尊重取消意图，再讨论可选挽留。

```mermaid
flowchart TD
    A["取消或续约需求"] --> B["核验账户与订阅权限"]
    B --> C{"用户愿意查看替代方案?"}
    C -->|否| D["继续原取消流程"]
    C -->|是| E["资格与优惠预算校验"]
    E --> F["展示价格、期限、权益与计费变化"]
    F --> G{"明确接受?"}
    G -->|否| D
    G -->|是| H["受控变更 + 账单/权益回读"]
```

端到端架构：营销模型不拥有定价和订阅写权限。

```mermaid
flowchart LR
    U["用户需求"] --> A["Agent 解释与推荐"]
    A --> P["版本化价格目录 + 优惠政策"]
    P --> H["客户/合同审批"]
    H --> B["订阅变更账本"]
    B --> S["Stripe / 企业 Billing"]
    S --> E["权益服务"]
    S --> R["付款与发票对账"]
    E --> C["CRM 和客户通知"]
    R --> C
```

授权与变更时序：旧取消意图不因失败的优惠调用而丢失。

```mermaid
sequenceDiagram
    actor User as 客户
    participant Agent as 挽留 Agent
    participant Policy as 优惠/授权服务
    participant Billing
    participant Access as 权益服务
    User->>Agent: 取消订阅，愿意查看方案
    Agent->>Policy: 请求批准目录中的可用优惠
    Policy-->>User: 新价格、周期、权益与生效时间
    User->>Policy: 明确接受当前版本
    Policy->>Billing: 幂等变更
    alt 结果未知或未应用
        Policy->>Billing: 原订阅与发票回读
        Policy-->>User: 明确状态；不擅自撤销取消
    else 变更已核验
        Billing->>Access: 可验证订阅与权益事件
        Access->>Access: 按付款及权益政策生效
        Policy-->>User: 真实方案与下一次计费
    end
```

## ④ 📊 平台选型决策矩阵

| 方案 | 适用场景 | 接入成本 | 风控与安全性 | 生态覆盖 | 费率 / API 成本 |
|---|---|---|---|---|---|
| Stripe portal + retention rules | 标准 Billing 取消挽留 | 相对较低；配置与权益映射 | 明确接受、批准优惠、原取消路径；规则迁移审查 | Stripe 支持的订阅与 portal | Billing 与商户合同，未核验金额 |
| Copilot Studio + Dynamics 365 | 内部销售/客服、合同续约 | 连接器、许可与流程治理 | 客户权限、合同签字与 Billing 权限分开 | Microsoft 与受支持连接器 | 许可证 + 动作 + 人工，`not_measured` |
| Salesforce Agentforce | 既有 Salesforce 客户生命周期 | 复用 CRM；仍需账单适配 | 服务 Agent 可升级人工；动作与身份边界须按部署核验 [S9] | Salesforce 服务流程与已配置动作 | 商务合同与动作成本，未核验 |
| Foundry + LangGraph / Semantic Kernel | 跨 Billing、复杂用量与权益 | 较高；自管状态、规则与运维 | 独立优惠预算、版本批准、幂等与回读 | 企业 Billing / CRM 定制 | 模型 + 工具 + 运维，`not_measured` |
| Shopify 订阅生态 | Shopify 商户订阅商品 | 商户与订阅 App 集成 | 商户/订阅合同权威；适用 BFS 自助身份要求另核验 | 不等于企业 SaaS 全部账单能力 | 商户与 App 合同，未核验 |

没有实测平台留存率，也没有统一的“每次 Agent 动作价格”。报价必须区分模型 token、连接器运行、平台许可与人工运营。

## ⑤ 🧪 留存与成本测算、7-Card

```text
净留存贡献 = 实验组折扣后可比贡献 - 对照组折扣后可比贡献
             - Agent/人工/运营增量成本
合规接受率 = 明确接受且实际生效的方案 / 合格方案曝光
取消完成率 = 符合客户取消意图的实际终止 / 合格取消请求
观察窗口未结束或分母未知：not_measured，不预填 0
```

折扣已经体现在折扣后贡献中，不再重复扣减优惠成本；两组使用相同成本定义与观察窗口。

按客户账户随机化，避免一位客户在多个订阅上跨组污染。预注册观察窗口，报告折扣后的贡献、取消阻碍、再次取消、支付失败与客服升级，不只报告点击“保留”的比例。确认前的用户等待与 Billing 服务时延分别记录。

[七卡报告](../reports/2026-12-20-commerce-selection/retention/index.html)保留未测结果，提供取消、暂停、优惠及权益的计划验收。没有真实客户 A/B、Billing 凭证或生产续费试验。

## ⑥ 🛠️ 商业上线 Checklist

- [ ] 查看优惠、接受优惠、恢复续费是不同用户意图。
- [ ] 原取消流程在推荐失败或数据缺失时仍可完成。
- [ ] 价格、期限、下次计费与权益变化明确展示。
- [ ] 优惠资格、预算、次数与叠加规则确定性执行。
- [ ] retention rules 与旧 retention coupons 迁移有审查。
- [ ] 区分暂停收款、暂停订阅、到期取消和立即取消。
- [ ] pending update 的适用范围与恢复例外已处理。
- [ ] 发票、付款、订阅版本和权益状态分别回读。
- [ ] 负比例分摊不被误报为现金退款。
- [ ] 退订、营销偏好、权限和人工升级均可审计。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Stripe cancellation page](https://docs.stripe.com/customer-management/cancellation-page?locale=en-US)。
- [S2 Stripe retention rules](https://docs.stripe.com/billing/retention/rules?locale=en-US)。
- [S3 Stripe portal subscription pausing changelog，2026-10-28](https://docs.stripe.com/changelog/endive/2026-10-28/customer-portal-subscription-pausing)；本轮官方索引核验。
- [S4 Pause payment collection](https://docs.stripe.com/billing/subscriptions/pause-payment?locale=en-US)。
- [S5 Pause subscriptions](https://docs.stripe.com/billing/subscriptions/pause?locale=en-US)。
- [S6 Cancel subscriptions](https://docs.stripe.com/billing/subscriptions/cancel?locale=en-US)。
- [S7 Pending updates](https://docs.stripe.com/billing/subscriptions/pending-updates?locale=en-US)。
- [S8 Prorations](https://docs.stripe.com/billing/subscriptions/prorations?locale=en-US)。
- [S9 Salesforce Agentforce Service Agent](https://help.salesforce.com/s/articleView?id=service.service_agent_overview.htm&language=en_US&type=5)；本轮官方索引核验。

AI 辅助研究；非营销效果承诺、法律意见或生产验证。
