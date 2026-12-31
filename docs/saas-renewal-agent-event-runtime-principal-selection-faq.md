# 续约事件 Agent：事件里写着员工姓名，不等于工具以该员工身份执行

[English](saas-renewal-agent-event-runtime-principal-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/renewal-event-execution-principal/study.html) · [SVG](../reports/2026-12-31-commerce-selection/renewal-event-execution-principal/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。仅 `synthetic` 架构，未创建触发器、共享 Agent、身份授权、CRM 报价、订阅或支付。商业 KPI/时延均为 `null / not_measured`。

## 1. 执行选型结论

**业务流程**：系统发出合同到期事件，Agent 读取客户合同/CRM，建议续约报价，取得有权账户负责人批准，再把窄范围变更交给计费。不能把**事件主体、触发连接、运行/工具主体、人工审批人和计费顾客**合成一个身份。

具体平台差异：

- **Copilot Studio standard harness** 的事件连接器用 maker 凭据；payload 写某销售员姓名，不等于以此人运行。[1]
- **Microsoft Copilot harness** 有另一条用接收者连接的自主共享路径，且该共享功能明确为 **preview**，需个人完成配置。[2][3]
- **Foundry toolbox** 分离 Agent 到 toolbox、以及下游用户/服务身份；managed/agent identity 不自动等于用户委托。[4][5]
- **Agentforce Agent API** 以 `bypassUser` 明确选择 agent-assigned 或 token-associated user；即使 false，token 也可能代表集成用户，而非消息里所称员工。[6][7]

应先选支持的主体模型，再选低代码/专业代码界面；不能承诺普遍用户透传或默认自主续约权。

**动态与资格**：Microsoft Copilot trigger 指南元数据更新于 2026-12-29 UTC、sharing 指南为 12-21 UTC；引用的 Foundry toolbox 指南为 12-16 UTC。它们是文档更新，不是同日发布或生产准入测试。实际 harness、租户、渠道、许可、preview 与工具支持仍需核验。

## 2. 业务与架构师问答

### Q1：两份 Copilot Studio trigger 文档互相矛盾吗？

它们适用不同 harness。Standard 指南只允许 maker 认证触发连接；其 overview 说明需要交互用户认证的自主动作，不能在缺少该输入时继续。[1][8]

Microsoft Copilot harness 指南则区分 maker 凭据的 **Activate for myself** 与接收者自配凭据的 **Share with others**。独立 sharing 页面将自主共享标为 preview，要求所有依赖连接完成，并限制该 preview 的 workflow-as-tool 只能接受 end-user 凭据，不支持 maker-only workflow 凭据。[2][3]

续约准备要先判断是客户经理个人助手，还是集中运营服务；不能把 standard-harness 的办法直接搬到另一体验，更不能为消除 consent 中断而放大连接权限。

对话状态又是一层边界：Microsoft Copilot 当前指南将新 trigger 默认设为 **Same session**，每个这样配置的 trigger 有自己的对话。不同客户续约不能把残留会话记忆当商业记录，应适当采用支持的 new-chat 选项，并另建 tenant/account/renewal 操作账本。[2]

### Q2：Foundry Agent identity 或工具批准标志，能解决执行权吗？

不能。Foundry connection `authType` 决定下游看到 API key、project-managed identity、agent identity、完成 OAuth 的用户，还是登录 Entra 用户。OAuth passthrough 还需当前 caller context、下游 consent/权限和同租户条件。当前 hosted Agent Framework/LangGraph 集成负责传递上下文；硬编码 caller ID 或提示词邮箱不是委托。[4][5]

所引 OpenAPI 工具路径即使在 toolbox 内，也不支持 `oauth2` passthrough；需要自有 API 的逐用户 OAuth 时，文档给出的替代是支持的 remote MCP connection。`AgentOnBehalfOfUser` 又是独立 preview，不能假设每个路径支持所有认证模式。[4]

工具批准也不等于计费权。Hosted toolbox 指南说明 `require_approval=always` 是**运行时每次调用前必须执行**的元数据，MCP endpoint 本身不会据此阻断 `tools/call`；仅写提示词不能执行控制。[5] 即使有工具确认 UI，后端仍应保留续约商业门。

### Q3：Agentforce 的事件/会话身份，对续约意味着什么？

Agent API `bypassUser=true` 使用 Agent 指定用户，false 使用 API token 对应用户。Onboarding 示例的 client credentials 又配置了 Run As user；变量中加入账户负责人的邮箱，不会把集成 token 变为该负责人的权限。[6][7]

当前 Agent API 入门明确不支持 **Agentforce (Default)** 类型，需要已激活且合格 Agent 与 external-client-app 配置；不能认为所有活跃聊天 Agent 都可用此 API。[7]

Salesforce platform event 可经 Flow/Apex 调 Agent；发布成功只代表到达 Event Bus，不证明计费或其他订阅者已完成续约。事件可能 replay，因此订阅者需幂等并关联真实 renewal。[9]

所有路径中，Agent 只是建议账户条款；商业后端核验租户/账户/订阅、合同版本、报价有效期、金额/币种、生效时间和有权审批人。旧/重复事件、过期批准不能再造报价、改订阅或收款。

## 3. 决策与交易架构

```mermaid
flowchart TD
    A[合同到期事件] --> B{运营模型}
    B -->|个人或共享 Microsoft Agent| C[核验 harness 和接收者连接]
    B -->|集中服务| D[明确最小服务主体和记录范围]
    B -->|Foundry 逐用户流程| E[支持的连接和 caller-context 委托]
    B -->|Agentforce API| F[明确 token-user 或 agent-user]
    C --> G[读取范围内合同并建议续约]
    D --> G
    E --> G
    F --> G
    G --> H[有权人工批准具体报价]
    H --> I[独立计费操作与商业回执]
```

```mermaid
flowchart LR
    V[业务事件与记录引用] --> A[Agent 续约准备]
    A --> C[控制面<br/>Harness 主体 租户 账户 合同 批准]
    C --> M[Copilot Studio<br/>Maker 或接收者连接]
    C --> F[Foundry toolbox<br/>Agent 边界与下游身份]
    C --> S[Agentforce<br/>Session 主体 Flow 或 Apex]
    M --> D[数据面<br/>合同 CRM 报价 审批记录]
    F --> D
    S --> D
    D --> B[受控计费适配器]
    B --> R[已应用订阅 发票 支付回执]
    R --> L[续约账本与异常负责人]
    L --> C
```

```mermaid
sequenceDiagram
    participant E as 事件源
    participant A as 续约 Agent
    participant C as 商业控制
    participant R as 合同与 CRM
    participant U as 有权负责人
    participant B as 计费
    E->>C: 带原操作引用的合同事件
    C->>C: 去重并核验租户账户范围
    C->>A: 以明确主体执行有界准备
    A->>R: 读取获准合同与当前报价事实
    A-->>U: 续约建议与未决条件
    U->>C: 批准具体条款和日期
    C->>C: 重验当前批准与计费权
    C->>B: 一个关联的获准操作
    C->>B: 重读已应用变更 发票 支付结果
    C-->>U: 明确商业结果或待对账
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Copilot standard harness 加 CRM | 既有结构化内部流程；maker 范围事件 | Maker trigger 不是事件员工；需用户登录动作会中断自主运行 | D365/Power Platform 连接与策略；保留后端真实范围 | Trigger payload、Agent/flow 执行、连接器及复核 |
| Microsoft Copilot harness 自主共享 | 用户运营的多步骤续约准备 | Preview；接收者完成全部连接；workflow 凭据受限 | Harness/渠道/接收者配置与宿主环境用量 | Copilot Credits、逐用户连接支持、重复运行与商业复核 |
| Foundry 加 Agent Framework/LangGraph toolbox | 需明确 actor model 的专业代码多系统准备 | 两层认证；OpenAPI OAuth 限制；运行时批准执行 | 支持的 hosting 集成、逐工具连接与下游权限 | 模型、托管/工具调用、身份生命周期、持久状态和运营 |
| Agentforce 加 Flow/Apex/Agent API | 既有 Salesforce CRM/事件体系 | 明确 Agent/token 用户；publish 非下游完成；事件重复 | 已激活合格 Agent、外部应用与实际记录权限 | Agent/API/event 合同单位、CRM 集成、重放处理和财务复核 |
| 独立计费执行服务 | 资金/合同承诺所需边界 | 事件/提示词不能绕过报价、批准和当前状态校验 | 既有计费权与可审商业回执 | 适配器开发、对账、异常与收款运营 |

未核验数字厂商费或统一 USD/renewal；某平台成功工具调用，不是与“已付款续约”可比的分母。

## 5. 指标计划与可视化学习

计划案例：maker 与事件负责人不同、接收者缺连接、同 session 不同账户、委托缺上下文、Agentforce token-user 与 agent-user、事件 replay、批准后计费超时。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 正确主体/账户范围与批准绑定 | `null` | `not_measured` |
| 付款续约、准备时间、P95 | `null` | `not_measured` |
| 统一每续约平台价 | 未核验 | 不是 `official_list_price` |
| 事件/身份案例和预算 | 架构示意 | `synthetic` |

`C_renewal = trigger/runtime + 模型/工具 + 连接/身份运营 + 批准 + 计费对账`。事件收到、报价准备、报价获批、已应用变更、发票、已收款分别统计。

[交互 H5](../reports/2026-12-31-commerce-selection/renewal-event-execution-principal/study.html) · [SVG](../reports/2026-12-31-commerce-selection/renewal-event-execution-principal/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/renewal-event-execution-principal/index.html)。证据勾选不创建身份委托或资金权限。

## 6. 商业上线检查表

- [ ] 确认真实 harness、trigger connection 和下游工具主体。
- [ ] 区分事件主体、运行身份、审批人和计费顾客。
- [ ] 校验个人助手与集中服务的实际范围。
- [ ] 核验自主共享 preview 依赖及接收者配置。
- [ ] 不把共享会话记忆当续约账本。
- [ ] 使用支持的 Foundry caller-context/connection 组合及租户边界。
- [ ] 运行时执行工具批准，后端执行商业批准。
- [ ] 明确 Agentforce 用户模式，token 可能代表集成人员。
- [ ] 核验 Agent 类型/API 资格及事件 replay。
- [ ] 绑定当前报价/合同、金额、日期和有权审批人。
- [ ] 重放或再次扣费前对账原计费尝试。
- [ ] 已应用变更、发票/支付及客户通知分别核验。

### 官方证据

1. [Copilot standard-harness event trigger](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-trigger-event)
2. [Microsoft Copilot harness trigger 与运行上下文](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/authoring-add-event-trigger)
3. [Microsoft Copilot 自主共享，preview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/authoring-share-agent)
4. [Foundry toolbox 认证及工具限制](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/tool-authentication)
5. [Foundry hosted toolbox 上下文与运行时批准](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent)
6. [Agentforce 明确会话用户模式](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-api-examples.html)
7. [Agentforce Agent API 准入及类型限制](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-api-get-started.html)
8. [Copilot standard-harness event overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-triggers-about)
9. [Agentforce platform events 下游/重放边界](https://developer.salesforce.com/docs/ai/agentforce/guide/platform-events.html)

AI 辅助综合，未执行身份、审批或续约路径。上线需平台、身份和计费负责人核验实际部署；功能名称不构成商业委托。
