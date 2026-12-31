# 同叫Copilot Studio：客户语音/网页客服和采购文件Agent，应该选同一种运行框架吗？

[English](commerce-customer-conversation-harness-runtime-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验2027-01-01 BJT，归2026-12-31夜班。面向零售售后、SaaS客服与企业采购应用的runtime选型，不把产品名当统一能力/费率。`synthetic` / 业务 `not_measured`；未创建agent、连真实知识源/电话或验证租户开通。

## 📌 核心选型结论速览

**先看任务、渠道/身份和运行框架（harness），不是只看“低代码还是专业代码”。** 当前文档区分Microsoft Copilot、Customer Conversation与standard三种harness；模型负责生成/推理，harness决定上下文、工具调度、流程和使用计量。[S1]

客户voice/chat与各specialist升级路径优先评估Customer Conversation（该类agent称Customer Assist Agent）；长任务、大文件/多输出与动态协作评估Microsoft Copilot；有成熟渠道/明确topic与稳定动作的轻流程，保留/评估standard。**不是所有新需求都必须迁移，也不是所有外部入口只能用Customer Conversation**。[S1]–[S3]

关键商业约束：Customer Conversation **Voice不支持end-user sign-in**，需要end-user credentials的knowledge source只适用于Chat。不能因为有caller authentication工具就假设得到私有知识源的用户委托权限。[S2]

## 🎯 Q&A：怎样按真实客户旅程选，而不是按“更新、更强”换平台？

### Q1：官网客服、电话查订单和后台采购分析，都能套同一个agent配置吗？

不应直接套。Customer Conversation面向自然voice/chat及专门sub-agents，各自可有升级人工路径；primary instructions才可单独写Voice/Chat指导。Voice的end-user credential限制会直接影响客户合同/订单/私有知识访问，需选择已批准的受控lookup、secure Chat或人工路径，不自动换全局service principal兜底。[S2]

Microsoft Copilot harness适合更长的跨工具、文件与多输出任务，原生支持创建/编辑Word、Excel、PowerPoint、PDF、skills/memory与任务sandbox。官方也允许内部或外部发布，所以“外部客户”不是唯一选择条件；sandbox也不等ERP/支付授权或跨系统原子性。[S1]

Standard仍可用tools、agent flows、重试与一定动态编排。比较表的“不是focus”不应翻译成所有能力一律不支持；简单稳定查单/路由可能更适合保留现有实现。[S3]

### Q2：把billing/RMA specialist做sub-agent，和连一个Foundry agent有什么差别？

Customer Conversation sub-agent与primary共享configuration、deployment和ALM；connected agent保持独立configuration/ALM，可被多个orchestration复用。更新/发布边界和回归责任不同，不能只因都叫agent就认为同步升级或共享同一身份/商业case。[S2]

给跨agent服务保留稳定case/原意图引用、明确工具/数据scope与实际owner。重试、记忆、skill或delegation不会取代[商业命令准入与未知恢复](saas-renewal-multi-agent-case-ledger-outbox-selection-faq.md)；多specialist同时想改合同/款/权益，仍需真实后端协调。

Customer Conversation有预建Escalate工具，可面向Teams Phone、email或Customer Engagement真人路径；这不是把standard的Transfer/Direct Line代码原样搬过去。每个升级路径核实际队列和接待事实，不把email转接当live接待。[S2]

### Q3：迁移后能套standard费率、免费测试规则，并保证更省/更快吗？

不能。Customer Conversation文档明确building/testing/evaluating也可能消耗Copilot Credits；各harness对应billing不同，不能把[standard推理计算器/USL条件](saas-service-agent-reasoning-credits-license-context-selection-faq.md)一概迁移。[S1][S2]

S3建议从任务重量、上下文、工具、channels与治理出发；更大runtime也可能过度处理简单需求，增加消费/延迟，实际是否改善必须测。迁移是重新架构核心journey，不是把每个topic逐个机械复制。

官方资料还有粒度差异：S3把reasoning models归为Microsoft Copilot harness exclusive，而S4又明确列standard推理计量与例子。本轮[保留该scope差异](../reports/2026-12-31-commerce-peer/customer-runtime-selection/capability-evidence.json)，不据此宣布所有推理模型只有某runtime、standard绝无推理或当前租户已可用。

## 🧭 图解：业务旅程→runtime→身份/工具→真实结果

[交互式runtime选型案例](../reports/2026-12-31-commerce-peer/study.html#customer-runtime-selection) · [文字标识架构SVG](../reports/2026-12-31-commerce-peer/customer-runtime-selection/architecture.svg)

```mermaid
flowchart TD
    A["零售/SaaS客服或企业采购需求"] --> B{"核心journey？"}
    B -->|客户voice/chat与人工升级| C["评估Customer Conversation"]
    B -->|长任务/大文件/多输出| M["评估Microsoft Copilot harness"]
    B -->|短且明确/已有成熟渠道| S["评估或保留standard"]
    C --> V{"Voice要end-user credential知识？"}
    V -->|是| H["当前不支持该sign-in路径；批准的lookup/Chat/人工"]
    V -->|否/Chat适用| G["核实际identity/data/tool/channel"]
    M --> G
    S --> G
    G --> R["按harness核billing/治理与真实journey回归"]
    R --> P["受控商业后端与回执，非模型自报成功"]
```

```mermaid
flowchart LR
    U["客户Chat / Voice / 采购员工"] --> R["任务与runtime选择"]
    R --> C["Customer Assist primary"]
    C --> S["Sub-agents：共同deployment/ALM"]
    C --> X["Connected agents：独立ALM"]
    R --> M["Microsoft Copilot / standard路径"]
    S --> A["真实数据/工具/商业authority适配器"]
    X --> A
    M --> A
    A --> E["ERP/CRM/订单/支付原状态"]
    E --> F["真实结果与人工恢复"]
```

```mermaid
sequenceDiagram
    participant O as 架构/业务owner
    participant A as Runtime/agent
    participant B as 知识与商业后端
    O->>A: 明确journey、渠道、身份、数据与批准范围
    A->>A: 核适用harness/能力，不按产品名继承全部功能
    A->>B: 当前渠道支持的身份与最小scope请求
    alt Voice缺必需end-user sign-in路径
        A-->>O: 说明能力缺口，选择受批Chat/lookup/人工
    else 实际路径满足
        B-->>A: 有据数据/受控动作结果
        A-->>O: 回归核心journey与异常/人工路径
    end
    A-->>O: 核本harness真实消费/部署结果，不报未经测量收益
```

## 📊 Runtime/实现路径矩阵

| 路径 | 应用适配 | 必核边界 | 迁移/TCO |
|---|---|---|---|
| Customer Conversation | 网站/电话客服、专门sub-agent升级路径 | Voice无end-user sign-in；Chat私有源凭据适用性、实际Escalate目标 | Building/test/eval可能计费；渠道/客服/知识治理另核 [S2] |
| Microsoft Copilot harness | 多步骤推理、文件/多输出、动态协作 | 内/外发布均需验证具体channels；sandbox/skills不授商业权限 | 复杂能力有价值才选；不能先验报比standard便宜 [S1][S3] |
| Standard | 已验证渠道、明确topic/稳定工具与轻流程 | 仍能flows/tools/一定推理；新runtime缺口需实测 | 不因“旧”而强制迁移；按专属licensing计量 [S3][S4] |
| Connected pro-code服务 | 现有专业后端/独立agent复用 | 独立ALM、身份/工具权限、case/版本与原生结果 | 接口/运行/模型/运维仍在，不是免费共享执行 |

选择runtime与选择模型、发布渠道、真实数据身份和财务控制是不同决策，不应以一张平面功能勾选表替代。

## 🧪 验收、版本边界与成本

用同一商业journey比较正确解决、数据scope、人工实际接待、文件/变更保真、未决恢复与成本。保持成功定义一致：生成RMA建议、真实创建、退款/付款完成分别取证。

`C = 创建/测试/评估/运行消费 + 模型/工具/知识 + 渠道/客服 + 集成/ALM + 回归/人工恢复`。不能只测成功聊天文本或把standard的单位费用套到其他harness。

| 数据 | 状态 / 属性 |
|---|---|
| 当前商户/租户channels、模型picker、身份/消费验证 | 未执行 / `not_measured` |
| 真实解决/转化、P95、错误访问、成本/节省 | `not_measured` / JSON `null` |
| 原生harness/sub-agent/Voice限制 | 官方正文，非本账号开通或SLA证明 |
| Numeric official_list_price / 最佳runtime排名 | 本轮未核 / 不输出 |

[七卡](../reports/2026-12-31-commerce-peer/customer-runtime-selection/index.html)与学习页分六类scope误推，不调用真实agent或创建电话。公共文档能力描述不自动等当前账号GA/地区/许可覆盖。

**能力雷达**：跟踪当前三runtime、Customer Assist的Voice/Chat身份差异和sub-agent/connected ALM；不把页面日期当首次发布，reasoning说明差异仍待具体模型/租户核验。未证当日最热。

## 🛠️ 上线评审 Checklist

- [ ] 从具体客户/采购journey、任务重量与渠道选harness，不只按内外部。
- [ ] 不把standard“not a focus”当绝对禁止或把新runtime当默认必迁移。
- [ ] Voice的end-user sign-in缺口真实处理，不切全局凭据绕权限。
- [ ] Caller authentication、knowledge委托、tool scope与业务批准分别核。
- [ ] Primary Voice/Chat指导及specialist升级路径按实际配置验证。
- [ ] Sub-agent共享ALM与connected独立ALM分开管理/回归。
- [ ] Case/原意图/工具幂等不由memory或动态orchestration替代。
- [ ] Standard的handoff代码/credit公式不机械迁移。
- [ ] 创建/测试/评估/运行成本全生命周期核，native免费条件不泛化。
- [ ] Sandbox是runtime能力，不是ERP/支付授权或外部原子事务。
- [ ] 官方资料scope差异保留，实际model/harness/channel在授权账号验证。
- [ ] 核心journey与真实异常/接待/后端结果通过，才算迁移完成。

### 官方来源

- [S1 · Copilot Studio三种harness概览](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [S2 · Customer Assist/Customer Conversation概览](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview-customer-conversation)
- [S3 · 选型/迁移与任务重量比较](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/choose-harness)
- [S4 · Standard-harness推理meter示例与范围](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-messages-management)

原创 AI 辅助研究，非实际部署、电话、访问授权或厂商性能证明。
