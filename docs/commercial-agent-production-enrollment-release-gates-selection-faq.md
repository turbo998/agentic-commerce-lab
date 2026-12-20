# 商业 Agent 生产准入：连接器、商户结账与支付网络选型 FAQ

**语言**：中文 | [English](commercial-agent-production-enrollment-release-gates-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 7  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/launch/index.html)  
**口径**：官方资料、文档观测与 `synthetic` 上线案例；没有真实下单、卡网络认证或支付实测。

## ① 📌 核心选型结论速览

**能发现一个工具、登录一个平台或调用一个测试 API，都不能证明商业 Agent 已获准生产交易。** 上线需分别证明：调用者身份、下游权限、商户支持、购买授权、支付计划资格、订单与资金对账。

- **单商户消费购买**：优先保留已支持的商户结账与人工支付挑战。不要为“全自动”绕过商户要求。
- **内部采购辅助**：Copilot Studio + ERP 连接器适合复用员工与审批流程；连接器可访问数据不等于批准付款。
- **复杂交易编排**：Foundry + 专业代码可实现独立业务门禁；平台登录或项目管理权限不替代下游授权。[S1]
- **网络级 agentic payments**：SPT、Visa VIC、Mastercard Agent Pay 与企业卡方案分层评估，先核验参与方、地区、账户与生产资格，再评估体验和成本。

**能力与条款追踪**：本轮封存 8 个公开官方文档来源的窄范围初始观测，于 **2026-12-21 00:44 BJT** 完成，8 个来源均可读取。这个数字仅表示 **文档读取**，不是 8 个生产支付集成成功。后续当班监测只是其他独立专题的非阻塞输入；文本变化必须复核，不能自动当成新功能发布。

## ② 🎯 业务方与架构师 Q&A

### Q1：平台已登录，为什么采购 Agent 仍可能不能访问 ERP 或付款？

Foundry 官方把管理资源、调用 Agent endpoint 与 Agent 调用下游工具定义为三条独立权限边界；权限不自动跨越。[S1] Copilot Studio 连接器默认使用用户凭证，也可配置 maker-provided credentials，但仍需要目标服务、连接与环境治理。[S2]

为每个动作保存 **谁发起、代表谁、调用哪个业务系统、哪项批准、哪个操作 ID**。管理者可以配置 Agent，不意味着能以任意员工权限读取采购合同。业务批准只允许具体版本的采购，不是通用写权限。

### Q2：既然 SDK 和 MCP 工具公开，为什么不能直接接入全部卡网络？

Toolkit 是 API 包装或开发知识入口，不能替代商户收单、发卡或网络参与资格。PayPal 官方 Toolkit 列出订单、付款、发票与退款工具，但其配置和凭证仍决定实际动作。[S3]

Visa VIC 的生产准入涉及获批参与方、TAP/VTS/VPP、注册与认证等要求；直接 agent provider 与 agent enabler 的接入模型不同。[S4] Stripe 网络级 agentic tokens 当前为 private preview，并需要网络 enrollment；卖家范围 SPT 则有自己的商户 profile 和地域限制。[S5][S6]

不能把 Mastercard 的开发者文档 MCP 当作可直接扣款的 Agent Pay runtime。未取得公开完整接口与生产准入证据的方案，列为“待商务/技术核验”，不补造 endpoint、费率或认证完成时间。

### Q3：如何证明上线门禁有效，而不把文档阅读或单元测试当作生产验证？

使用分层证据包：

| 层级 | 可以证明什么 | 不能证明什么 |
|---|---|---|
| 官方文档与当班读取 | 特定时点的公开说明与文本指纹 | 本租户可用、商户支持、生产合同 |
| 离线单元/模拟 | 本地规则、状态机与错误处理 | 卡网络认证、真实资金终态 |
| 目标账户 sandbox | 特定测试身份与接口行为 | 所有生产地区、退款与拒付运营 |
| 已授权生产小流量 | 实际目标范围内的业务与资金路径 | 未测试商户、无限自主操作 |

真实灰度交易必须由有权人员批准，设明确商户、金额、数量和停止条件。对超时、拒绝、部分订单、退款待处理与人工挑战分别验收；测试收据要关联原订单/付款对象，不用“聊天回答成功”作为证据。

## ③ 🧭 可视化图解

选型树：缺少生产资格时降为辅助或人工交接，而不是假装执行成功。

```mermaid
flowchart TD
    A["商业 Agent 上线"] --> B{"商户/下游明确支持交易动作?"}
    B -->|否| C["仅辅助建议或人工交接"]
    B -->|是| D{"买方与企业批准已明确?"}
    D -->|否| C
    D -->|是| E{"账户/地区/支付计划生产准入?"}
    E -->|未核验| F["sandbox 或待商务核验"]
    E -->|已核验| G["受限生产灰度 + 订单/资金对账"]
```

端到端架构：工具发现不是准入控制。

```mermaid
flowchart LR
    I["调用者身份"] --> A["Agent 提案"]
    A --> D["下游权限与商户能力"]
    D --> Q["权威报价与购买确认"]
    Q --> E["企业预算 + 支付参与资格"]
    E --> O["幂等订单/资金操作"]
    O --> R["回读、对账与异常责任"]
    R --> H["人工停止与恢复"]
    S["文档/合同/测试证据包"] --> D
    S --> E
    S --> R
```

时序图：文档能力变化先评审，再改变生产开关。

```mermaid
sequenceDiagram
    participant Watch as 官方文档观测
    participant SA as 架构/商务负责人
    participant Policy as 生产门禁
    participant Runtime as 交易服务
    Watch-->>SA: 可读取状态或文本变化
    SA->>SA: 核验实际条款、账户与地区
    SA->>Policy: 批准指定范围与版本
    Policy->>Runtime: 仅开放批准动作
    Runtime-->>SA: 订单与资金的真实收据
    alt 未知或不满足门禁
        Policy->>Runtime: 停止新交易，保留回读/补偿
        Runtime-->>SA: 明确异常，不回报虚假成功
    end
```

## ④ 📊 生产接入决策矩阵

| 路径 | 适用场景 | 接入成本 | 生产安全边界 | 生态与资格 | 费率 / API 成本 |
|---|---|---|---|---|---|
| 商户原生 checkout | 单店买家辅助 | 相对较低 | 商户状态、用户确认与支付挑战 | 具体商户与买家会话 | 商户和 PSP 合同，未核验 |
| Copilot Studio + ERP | 企业员工采购/客服 | 许可、连接器与治理 | 用户权限、审批版本与下游动作独立 | 目标租户和连接器能力 | 许可 + 运行 + 人工，`not_measured` |
| Foundry + 专业代码 | 跨系统交易 Saga | 较高；自管账本与运维 | 三条身份边界、资金门禁和异常恢复 | 工具/协议/地区逐项确认 | 模型 + 工具 + 运维，`not_measured` |
| Stripe 卖家范围 SPT | 已接入卖家的授权 grant | 商户 profile + 支付集成 | 受限 grant 不是无限订单权限 | 国家、卖家与服务条款 [S6] | 合同确认，未核验 |
| Stripe agentic tokens / VIC | 网络级 agentic credential | enrollment、账户资格或直接网络集成 | 购买指令、挑战与凭证生命周期；revoke 不等于已返回凭证撤销 | Stripe private preview；VIC 有独立生产准入 [S4][S5] | 商务确认，未核验 |
| PayPal Toolkit | PayPal 商户 API 编排 | SDK、账户与业务集成 | 最小动作暴露 + 买方/企业批准 + 退款回读 | PayPal 账户与原交易支持 | 地区合同，未核验 |

Mastercard Agent Pay 与企业卡另有资格、商户覆盖和发卡计划；没有足够公开证据就保持待核验。接入成本包含认证、客户支持、运营与异常处理，不能只算几行 SDK。

## ⑤ 🧪 上线验证、成本与 7-Card

```text
生产就绪 = 身份 × 下游权限 × 商户支持 × 购买批准
           × 账户/地区资格 × 可核验订单/资金收据
这里的“×”表示全部必须满足，不是可计算的概率或评分
完整接入 TCO = 开发 + 资格/认证 + 平台与 API + 人工
              + 运维 + 对账 + 失败补偿
没有完整生产证据或成本账本：not_measured
```

本夜已有仓库离线检查通过，但 **离线通过不等于商用支付准入**。本轮文档观测只记录时点、状态和标准化文本指纹，不归档整篇厂商正文、不收集凭证、不调用支付或模型 API。

[七卡](../reports/2026-12-20-commerce-selection/launch/index.html)与 `source-observations.json` 区分文档观测、架构案例和未测生产结果。文本指纹一致不证明期间没有变化；读取失败保持 unknown，不记成“未变”。

## ⑥ 🛠️ 商业上线 Checklist

- [ ] 管理、运行调用与下游权限分别验证。
- [ ] 客户、员工、Agent 与商户身份不混用。
- [ ] 具体商户动作、地区、付款方式与账户资格已确认。
- [ ] 买方/企业批准绑定报价与采购版本。
- [ ] 公开 SDK/MCP 不被当作生产交易授权。
- [ ] Preview 与 sandbox 不被包装成生产验证。
- [ ] 真实灰度交易取得明确批准与金额/范围限制。
- [ ] 超时、部分成功、退款与挑战具备回读和人工处理。
- [ ] 文档变化需复核后才改变生产门禁。
- [ ] 运营、对账、支持与补偿费用纳入 TCO。

**官方来源与观测口径**

- [S1 Foundry identity/access boundaries](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/identity-access-overview)。
- [S2 Copilot Studio connectors](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-connectors)。
- [S3 PayPal 官方 Toolkit](https://github.com/paypal/agent-toolkit)。
- [S4 Visa VIC onboarding](https://developer.visa.com/docs/visa-intelligent-commerce)。
- [S5 Stripe agentic tokens](https://docs.stripe.com/agentic-commerce/concepts/agentic-tokens?locale=en-US)。
- [S6 Stripe shared payment tokens](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens.md?agent-seller=agent&locale=en-US)。
- 初始文档观测另含 Web IQ 定价与 Stripe retention rules；读取时点见本轮封存 JSON。后续监测不阻塞本轮提交。

AI 辅助研究；厂商原始内容适用其原条款。本报告不是法律意见、厂商认证或真实资金测试。
