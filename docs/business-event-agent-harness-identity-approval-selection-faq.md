# 企业续费/采购事件 Agent：后台自动运行，究竟用谁的身份，谁批准商业动作？

**语言**：中文 | [English](business-event-agent-harness-identity-approval-selection-faq.en.md)

**研究班次**：2026-12-22 · Round 5 · [七卡](../reports/2026-12-22-commerce-selection/event-agent-identity/index.html)

## ① 📌 核心选型结论速览

**“自动触发”“以谁访问数据”“替谁处理业务”“谁批准发信/折扣/下单”是四个独立问题。** 以 CRM 即将续费事件为例，Agent 可以准备客户摘要和方案，但日历触发器不是代表客户同意续费、代表销售主管批准折扣或代表采购主管授权付款。

| 路径 | 官方当前文档范围 | 选型要点 |
|---|---|---|
| Copilot Studio **standard harness** | Event triggers overview | 当前文档：触发器使用 maker 凭据；自主动作也需无交互的适用认证 |
| Copilot Studio **Microsoft Copilot harness** | 新 agents-experience 触发器文档 | 可配置 user-authenticated triggers/tools 后共享，由接收用户完成连接 |
| Microsoft Foundry toolbox/hosted agents | 连接认证、服务身份与用户委托 | Agent→toolbox 身份不等于 tool→业务数据身份；OpenAPI/MCP 支持不同 |
| Salesforce Agentforce custom actions | Employee-facing 与 service agent | 两类 action 执行身份不同；服务 Agent 必须用已核实客户范围限制私有动作 |

**当日能力资料跟踪**：Microsoft Copilot harness 触发器页 metadata 更新于 `2026-12-22T01:04:00Z`，standard 页明确仅讨论 standard harness。两页不同范围解释了看似矛盾的身份说明；这是可核官方文档更新，**不是已证实当日产品首发、全租户 GA 或热度榜**。[S1][S2]

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：Copilot Studio 事件 Agent 到底是否只能用 maker 凭据？

必须先标明 harness。Standard 文档明确事件触发器使用 maker credentials，并提醒共享/发布后可能通过作者连接访问数据。不能把“trigger payload 里写了某员工名字”当成该员工身份，也不能把关闭登录提示当授权治理。[S1]

Microsoft Copilot harness 的新页面则区分 **Activate for myself** 与 **Share with others**。后者需要 triggers/tools 配置用户认证、发布并共享，接收人完成必要连接，仅能修改 maker 开放的 trigger options。它不是自动把所有历史 standard Agent 升级成逐用户运行。[S2]

该 experience 还将 channels 表达为 triggers；标准 harness 仍有 channels。`Runs in` 的 Same session/New chat each run 控制对话上下文，**不定义企业数据的访问隔离**。独立客户/采购事件应隔离上下文和业务关联；即使选了 new chat，也仍要检查连接与数据权限。

### Q2：Foundry 使用 Agent identity 或 managed identity，是否就保留终端用户权限？

不是。Agent 身份允许访问 toolbox；下游连接可使用 API key、project managed identity、agent identity 或 per-user 模式。后台 service-to-service 没有用户上下文时，不能把服务身份称为“某个用户的 OBO”。[S3]

当前文档为 `UserEntraToken`、`AgentOnBehalfOfUser`、`OAuth2` 规定不同条件；`AgentOnBehalfOfUser` 为 preview，要求 AgentBlueprint endpoint、适用工具和明确下游 scopes。MCP 的 OAuth identity passthrough 不会自动延伸到同一 toolbox 内的 OpenAPI tools；OpenAPI 当前仅支持 anonymous/key/project managed identity 等其文档路径。[S3][S4][S5]

Hosted service 多用户场景的 `x-ms-user-identity` 用于分区 OAuth authorization state，不是仅填写一个用户 ID 就获得该用户权限。身份必须来自可信登录/服务上下文；headers、对话 ID 和 CRM customer ID 都不能取代真实认证与下游授权。

**迁移注意**：OpenAPI 官方文档公告 2027-01-08 起不再支持 inline managed identity 和 Foundry account MI 认证，要迁移到使用 **project MI 的 project connection**。这是已公布的未来截止，不是本研究实测中断；已有 ERP/订单 OpenAPI 工具需列入变更清单。[S5]

### Q3：Agentforce 或低代码 flow 已有权限检查，还需要商业确认吗？

需要区分技术权限和商业授权。Salesforce 官方 custom-actions 指南区分 employee-facing 用发起 prompt 的用户身份、service agent 用 agent identity。私有 service action 必须从受信任的 `VerifiedCustomerId` 上下文核定客户并限制全部记录，不允许把用户输入的通用 record ID 当已核实身份。[S6]

该指南还要求改变客户 org 数据或敏感动作（例如代发邮件）启用 user confirmation。不能因为后台定时扫描发现了续费机会，就声称符合这条交互式 custom-action 要求。可先生成草稿/审批待办，待适用批准后由受控业务服务执行；不要用另一条调用路线规避确认要求。

对于全部平台，外部邮件、CRM 自由文本、商品页或 trigger payload 中的内容均作为业务输入，不能提升为系统指令或折扣/支付权限。已授权读客户记录，不等于允许向任意地址外发、修改合同或新建采购单。

## ③ 🧭 直观可视化图解

**决策树：无用户在场，先确定可用的服务授权，不伪造用户上下文。**

```mermaid
flowchart TD
    A["续费/采购/售后事件"] --> B["识别平台 + harness + 事件来源"]
    B --> C{"是否真实逐用户连接/委托?"}
    C -->|是| D["核该用户/租户/资源/同意范围"]
    C -->|否| E["核获准服务身份及限定业务范围"]
    D --> F["只读分析/结构化草稿"]
    E --> F
    F --> G{"是否修改数据、发信或资金动作?"}
    G -->|否| H["在获准可见范围返回摘要"]
    G -->|是| I["适用用户确认 + 商业审批 + 确定性政策"]
    I --> J["原CRM/ERP/支付执行并回读"]
```

**平台边界比较：四个身份角色不合并。**

```mermaid
flowchart LR
    Event["可信事件源/原事件ID"] --> Intake["来源、租户、重复和触发条件"]
    Intake --> Runtime["具体platform/harness的Agent"]
    Conn["连接实际actor：maker/user/service"] --> Data["原CRM/ERP资源授权"]
    Runtime --> Data
    Data --> Proposal["客户/供应商范围内业务提案"]
    Business["客户/员工beneficiary，不来自任意prompt"] --> Proposal
    Proposal --> Approval["适用确认 + 业务approver + 金额/收件人范围"]
    Approval --> Action["受控业务动作服务"]
    Action --> Native["原系统幂等动作与结果"]
    Native --> Audit["事件→actor→对象→批准→动作关联"]
```

**授权与执行时序：事件到达先做草稿，不直接发续费承诺。**

```mermaid
sequenceDiagram
    participant CRM
    participant Intake as 事件接收
    participant Agent
    participant Policy as 身份/业务策略
    participant Human as 适用确认人/审批人
    participant Action as 原业务动作
    CRM->>Intake: 原续费事件/租户/客户引用
    Intake->>Policy: 核来源、actor、数据范围与去重
    Policy-->>Agent: 最小必要客户数据和获准分析范围
    Agent->>Policy: 草拟方案/原合同/收件人/金额变化
    Policy->>Human: 适用确认与商业审批
    Human-->>Policy: 具体版本与动作范围获准
    Policy->>Action: 执行已批准动作，关联原事件
    Action-->>Policy: 原系统事实/发送或修改结果
    CRM->>Intake: 重复或因动作产生的更新
    Intake->>Policy: 去重/循环抑制，不重复发信下单
```

## ④ 📊 平台/执行模式横向选型矩阵

| 模式 | 适用/生态 | 接入成本 | 关键边界 | 成本/可用性 |
|---|---|---|---|---|
| CStudio standard event | 已有 Power Platform connectors/标准编排 | Maker连接治理、DLP、事件范围、无交互动作与审批 | 文档 maker-only；不从文本构造用户身份 | Trigger payload 和后续 flows 消耗 Credits；许可/费率按当前合同核 |
| CStudio Microsoft Copilot harness | 该 experience 可用、用户自配共享自主助手 | 用户连接、可编辑选项、发布激活、上下文与计费治理 | 用户连接须配置/完成；Same session 非数据隔离 | Usage-based；不能据页面更新断言全区域 GA |
| Foundry toolbox + hosted agent | 复杂 ERP/CRM API、专业代码编排 | 分连接认证、endpoint/下游授权、服务policy、事件/持久化 | Toolbox入口身份与下游actor不同；OBO/工具支持/preview需核 | 模型、tools、托管/事件服务、治理TCO；本轮未核统一价 |
| Agentforce custom actions | 已有 Salesforce 用户/客户服务生态 | Agent type、Flow/Apex CRUD/FLS/sharing、受信上下文及确认 | Service actor 非客户本人；私有动作逐客户范围；敏感修改确认 | 合同/平台用量未测；不得虚构单次动作成本 |

选择低代码或专业代码，重点是**能否证明每个动作的实际 actor、业务对象和批准**，不是“支持多少 connectors”。

## ⑤ 🧪 商业效率/成本测算与 7-Card

```text
计划：同一事件重复/自更新循环/两个客户连续事件/用户撤回连接
    /maker离职/连接权限变化/预览工具不支持OBO/审批过期/原动作结果未知
日触发成本 = 实际受理事件对应的平台计费 + Agent/flow/tool实际用量
总TCO = 平台/模型 + 事件/状态 + 身份/连接治理 + 审批人力 + 业务对账
事件压缩、去重、循环抑制应尽可能在模型调用前完成
automatic_valid_business_outcomes = null; duplicate_actions = null
daily_cost = null; end_to_end_latency = null; measurement_status = not_measured
```

触发器每 10 分钟运行属于官方说明的计费示例，不是对本架构的推荐或 SLA。没有核准 credit weights 和真实日志时不换算价格。`official_list_price`、合成预算、实账分开。[七卡](../reports/2026-12-22-commerce-selection/event-agent-identity/index.html)为计划验收，不将用户 header、对话连续性或 connector 可调用冒充授权证明。

## ⑥ 🛠️ 商业上线风控与架构评审 Checklist

- [ ] 精确记录产品、harness/experience、版本、环境与功能启用。
- [ ] 不将 standard maker-only 与 Copilot-harness user connections 混为一谈。
- [ ] Maker、服务actor、终端用户/客户与业务approver 分别记录。
- [ ] 用户 ID、customer ID、session ID 不是身份认证。
- [ ] Trigger来源/租户/原事件/重复与自触发循环可核。
- [ ] 用户共享所需连接/同意已完成，撤销与过期处理明确。
- [ ] Same session/New chat 的上下文策略不替代数据隔离。
- [ ] Foundry toolbox入口及每个下游连接分别审查最小权限。
- [ ] OBO preview/endpoint/tool/scopes/租户条件按真实环境核。
- [ ] OpenAPI 不继承 MCP OAuth 支持；2027-01-08 MI迁移已排期。
- [ ] Agentforce私有动作客户范围与非用户可控上下文已配置。
- [ ] 适用 user confirmation 和商业审批不因自动触发而跳过。
- [ ] 草稿、发信、折扣、合同、下单和付款各有授权范围。
- [ ] 外部内容只作数据，不升级成商业权限或系统指令。
- [ ] 技术与商业结果回读，重复事件不重复执行不可逆动作。
- [ ] 模型/平台/flow用量与真实业务结果分开计量。

**官方来源，访问于 2026-12-22/23 BJT**

- [S1 Standard harness event triggers](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-triggers-about)
- [S2 Microsoft Copilot harness triggers](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/authoring-add-event-trigger)
- [S3 Foundry toolbox authentication](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/tool-authentication)
- [S4 Foundry user delegation](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/configure-user-delegation)
- [S5 Foundry OpenAPI tools/migration notice](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/openapi)
- [S6 Agentforce custom-action requirements](https://developer.salesforce.com/docs/platform/isvforce/guide/secure-agentforce-actions.html)

原创合成架构研究，无租户、连接、账户或业务数据变更；非产品认证或防护效果实测。
