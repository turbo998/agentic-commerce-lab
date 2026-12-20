# 商业 Agent 平台：Copilot Credits、Flex Credits 与完整 TCO 选型 FAQ

**语言**：中文 | [English](commercial-agent-platform-credit-tco-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 16  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/platform-tco/index.html)  
**口径**：官方 meter/rate + `synthetic` 工作量；实际费用、交付速度与转化 `not_measured`。

## ① 📌 核心选型结论速览

**先把业务行为映射到真正 meter，再选平台；一个“对话”不等于一个 action、credit 或 model call。** 低代码入口、专业代码编排和原生商户/CRM 应用可以组合，交易权威仍在业务服务。

- **Copilot Studio + Dynamics**：适合现有员工/连接器流程，核验 harness、身份、触发方式与 Copilot Credits；不要把“有 M365 许可”理解成全部免费。[S1][S2]
- **Foundry + Semantic Kernel/LangGraph**：适合自定义状态、权限和 Saga；模型、工具、依赖资源与 hosted-session compute 分账。[S3]
- **Agentforce**：适合既有 CRM 业务，Flex Credits、Conversations 和 per-user 许可不同；$5 用户访问许可仍要求 Flex Credits，不是完整使用费。[S4]
- **Shopify Sidekick**：商户后台辅助与审核，不是所有消费者的跨商户付款 Agent。[S5]

**能力与计费追踪**：当前 Copilot 文档（2026-12 更新）区分标准 harness、reasoning premium tokens、agent flows 与许可内 usage。Foundry hosted cost 文档明确 portal 的 agent cost/cost control 不是完整 compute/tool 总费用控制。[S1][S2][S3]

## ② 🎯 业务方与架构师 Q&A

### Q1：为什么不能拿“每对话 $2”与“每百万 token”直接比较？

一次商业会话可能包含检索、规划、多次工具/模型调用、人工等待和后台流程。Agentforce $2 Conversations 是特定价格模式；标准 action 的 Flex Credits 计价是另一种路径。[S4]

Copilot 标准 harness 的 feature charges 与 reasoning premium 可同时发生，BYOM 有单独费用；agent flow 又有独立 meter。[S2] 按实际业务步骤预注册工作量、失败与重试，再核验合同，不把不同 meter 当等价工作。

### Q2：M365 许可、maker 免费和预付容量能否保证零成本？

不能。当前文档的许可内包含取决于 B2E 场景、用户身份、harness 与触发方式；自主/事件触发流程、CUA 和其他例外需独立核验。[S1][S2] Maker/trial access 不等于生产发布与无限运行，trial 文档也有限制。

容量包、年度 prepurchase、PAYG 和月度未用容量规则不同。此次部分公开价格页面含动态占位符，本篇不把 `$-`/`¤` 当零或已确认现金报价；当前货币价格需通过具体 SKU、许可指南和报价核验。

### Q3：用 Foundry 成本控制，为什么仍可能超出总预算？

Hosted-agent 费用包括每 session 分配的 compute、模型、工具和依赖资源；compute 包含运行与停止/挂起前的 idle 时间。[S3] 模型 cost tab/preview controls 不覆盖所有这些 meter。

业务预算另需控制并发 session、工具消费、检索和人工流程；预警不等于阻断，也不替代采购/付款批准。低代码、专业代码或原生 CRM 都不能凭平台身份扩大 ERP/PSP 权限。前端可以低代码，确定性交易服务持有报价、批准、幂等和对账。

## ③ 🧭 可视化图解

先按现有生态与交易复杂度选择构建路径。

```mermaid
flowchart TD
    A["商业 Agent 构建"] --> B{"主要业务与现有生态?"}
    B -->|M365/Dynamics员工流程| C["Copilot Studio + 受控业务服务"]
    B -->|自定义跨系统交易| D["Foundry + 专业代码 + 持久状态"]
    B -->|Salesforce CRM| E["Agentforce + 当前许可/meter"]
    B -->|Shopify商户后台| F["Sidekick + 商户审核"]
    C --> G["交易权威、资格和完整 TCO"]
    D --> G
    E --> G
    F --> G
```

平台 meter 与真实交易账本分开。

```mermaid
flowchart LR
    U["用户/员工意图"] --> A["平台入口与模型"]
    A --> T["检索/连接器/工具"]
    T --> P["报价、权限与批准服务"]
    P --> O["ERP/商户/PSP"]
    O --> R["订单与资金回读"]
    A --> B["平台/model meter"]
    T --> C["工具/资源/hosting meter"]
    B --> F["完整成本视图"]
    C --> F
    R --> F
```

许可判断与实际下游权限均需校验。

```mermaid
sequenceDiagram
    participant Entry as 平台入口
    participant Billing as 许可/meter
    participant Gate as 业务控制
    participant Tool as ERP/PSP工具
    Entry->>Billing: harness、身份、触发与工作量
    Billing-->>Entry: 适用计费，不推导交易权限
    Entry->>Gate: 结构化商业提案
    Gate->>Gate: 报价/批准/下游权限核验
    alt 不满足或未知
        Gate-->>Entry: 明确拒绝或人工
    else 条件满足
        Gate->>Tool: 有限幂等操作
        Tool-->>Gate: 原对象回读与实际状态
    end
```

## ④ 📊 平台与 meter 决策矩阵

| 路径 | 适用场景 | 接入成本 | 权限与运营边界 | 生态覆盖 | 官方计量 / 完整成本 |
|---|---|---|---|---|---|
| Copilot Studio + Dynamics | 员工流程与低代码入口 | 许可、harness、连接器与业务服务 | 许可内 usage 有条件；事件/autonomous/例外分开 | 支持的渠道、连接器与租户 | Credits；feature + reasoning/flow/BYOM 等核验；现金报价未完整确认 |
| Foundry + 专业代码 | 异构交易与复杂 Saga | 最大；状态、部署、工具与运维 | 三条身份边界；compute/tool 不是 model cap | 定制 ERP/CRM/PSP | 模型/工具/资源/session compute 独立，未测总费 |
| Agentforce Flex | 既有 CRM actions | CRM、许可、动作与数据治理 | Action、voice、conversation 和 user 许可不同 | Salesforce 与配置的外部动作 | 官方 $500/100K Flex Credits；标准 action 20 credits |
| Agentforce Conversations | 特定 customer-facing 模式 | 对话与合同定义 | 不按所有动作通用 $2；SKU/混用条件核验 | 具体 Agentforce 模式 | 官方 $2/conversation，非本次实际账单 |
| Shopify Sidekick | 商户运营辅助 | 现有商户生态与审核 | 商户上下文与资格；非通用买家 Agent | Shopify 后台/Flow/商户应用 | 计划与 usage limits；不报通用 per-token 价 |
| 混合前端 + 交易服务 | 兼顾交付与强控制 | 接入、持久状态与跨团队治理 | 平台只提案；业务服务核验资金与订单 | 已支持各生态组合 | 合同规定 meter + 业务运行/人工，去除重复计费项 |

这是构建与控制边界比较，不宣称专业代码自动更安全或低代码无法实现补偿。

## ⑤ 🧪 meter 算例、TCO 与 7-Card

**合成小计，不是同任务价格比较**：

Agentforce 公开 USD rate 标 `official_list_price`；工作量标 `synthetic`；实际完整费用仍为 `not_measured`。

| 假设工作量 | 官方 rate 输入 | 合成小计 |
|---|---|---:|
| 1 generative answer + 10K billed reasoning tokens | 2 credits + 10 credits/1K tokens | 102 Copilot Credits |
| 1 标准 Agentforce action | 20 Flex Credits × ($500/100K) | $0.10 |
| 1,000 标准 Agentforce actions | 同上 | $100 |

Copilot 算例仅含声明的 feature/token 项，其他 actions/flows 等另计；现金 rate 未完整核验。不将平台已包含的模型费用重复加一遍；BYOM/外部工具按实际合同另计。两种工作量不等价，不能据此宣布谁更便宜。

```text
完整 TCO = 合同规定的平台 meter + 外部模型/工具/检索
          + hosting/存储/监控 + 集成 + 人工 + 失败补偿
成本视图需覆盖所有资源与 provider invoice
没有完整 ledger 或有效订单分母：not_measured
```

[七卡](../reports/2026-12-20-commerce-selection/platform-tco/index.html)封存 meter 算例，不包含实际费用或平台速度排行榜。

## ⑥ 🛠️ 商业上线 Checklist

- [ ] 明确 harness、渠道、身份与事件触发方式。
- [ ] Maker/trial、许可内 usage 与生产运行分别核验。
- [ ] 业务行为映射到实际 credits/actions/tokens/flow meters。
- [ ] 预付包、prepurchase、PAYG 与合同条件分开。
- [ ] 动态价格占位符不被当作零或现金报价。
- [ ] BYOM、tool、compute、依赖资源与人工完整计费。
- [ ] 已包含模型/处理项不重复计算。
- [ ] 模型预算不被误当作总成本硬上限。
- [ ] 平台调用权限不替代报价、购买批准与 ERP/PSP 权限。
- [ ] 同任务/同输出/同渠道的失败与有效订单均入实验分母。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Copilot licensing](https://learn.microsoft.com/en-us/microsoft-copilot-studio/billing-licensing)，更新 2026-12-14。
- [S2 Copilot rates](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-messages-management)，更新 2026-12-04。
- [S3 Hosted-agent costs](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/manage-hosted-agent-costs)，更新 2026-12-06。
- [S4 Agentforce pricing](https://www.salesforce.com/agentforce/pricing/)，公开 USD 价；具体报价另核验。
- [S5 Sidekick](https://help.shopify.com/en/manual/ai-powered-tools/sidekick.md)。
- [Copilot public pricing](https://azure.microsoft.com/en-us/pricing/details/copilot-studio/)，本次现金 rate 页面含 `$-`。

**核验日期 2026-12-21；证据置信度中等**（具体官方页面，未验证账户合同）。承诺前核对 [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/)、许可指南和 SKU。AI 辅助研究，非实际账单或生产验收。
