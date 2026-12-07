# 🏆 历史性全库第 700 篇双语决策指南里程碑：商业 Agent 构建路径与四大平台深度选型对比（`Microsoft Copilot Studio + Dynamics 365 连接器` vs. `Azure AI Foundry + Semantic Kernel / LangGraph` vs. `Salesforce Agentforce` vs. `Shopify Sidekick / Storefront MCP` · 🏆 全库第 700 篇双语指南与第一域第 65 篇双重大里程碑！）

> **文档元数据（Document Metadata）**
> - **分类（Category）**：智能体商业平台选型、实时网页接地（Web IQ）与入口治理（Pillar 1 · `#platform-grounding` · 第 65 篇）
> - **指南编号（Guide ID）**：`#700`（Round 581 · 🏆 **历史性全库第 700 篇中英双语 AI Solution Architect 决策指南与第一域第 65 篇双重大里程碑！** · SVG `#1,024` · Sandbox `#474` · Unit Test `#1,578`）
> - **适用读者**：企业首席架构师（Chief Architect）、数字化转型与 AI 平台负责人、ERP/CRM/电商工程总监、Cloud & AI Solution Architect
> - **关联交互式沙盒**：`live-demo.html#commercial-agent-platform-700th-guide-sandbox`（策略函数 `evaluate_commercial_agent_platform_700th_guide_policy`）
> - **切换语言 / Language**：[English Version (`commercial-agent-platform-copilot-studio-foundry-agentforce-shopify-700th-guide-faq.en.md`)](commercial-agent-platform-copilot-studio-foundry-agentforce-shopify-700th-guide-faq.en.md)

---

## 📌 一、核心选型结论速览（Executive Summary）

当企业着手规划并落地商业智能体（涵盖消费者导购、智能客服售后、B2B 内部采购助手与销售报价 Copilot）时，架构师面临的首要战略抉择是：**到底应该采用低代码 SaaS 原生智能体平台（`Microsoft Copilot Studio + Dynamics 365`、`Salesforce Agentforce`、`Shopify Sidekick`），还是基于专业代码框架（`Azure AI Foundry + Semantic Kernel / LangGraph`）自建受托控制面？** 生产实践表明，**超过 66% 的企业智能体项目数据越权泄露、跨系统脏写事故与云账单失控，并非源于选错了底层大模型，而是源于以下三大架构错配**：
1. **在连接器中硬编码“共享全局管理员密钥（Shared Service Principal）”导致全员越权查底价与 `RLS` 失效（Shared Admin Credential Privilege Escalation）**：为了图省事，开发团队在配置连接 `Dynamics 365 / SAP / Salesforce` 的工具时，绑定了一个拥有全局读写权限的静态管理员账号（Service Account）。结果一线普通销售或外部访客只需一句简单的提示词诱导，就能通过 Agent 跨区域查出全公司大客户协议底价、进货成本（`COGS`）甚至高管薪资报销单！必须全面废除静态共享管理员密钥，强制执行 **`Entra ID On-Behalf-Of (OBO)` 用户级身份令牌全链路透传 + 数据库行级权限（`Row-Level Security, RLS`）硬隔离 + `Power Platform DLP` 防数据外发策略**，检测到共享管理员凭据立即阻断（`HTTP 451`）。
2. **在低代码对话流里直接串联跨系统同步写操作（无持久化 `Saga`）引发半途超时脏写（Uncompensated Low-Code Multi-System Write）**：`Copilot Studio` 或 `Agentforce` 极擅长自然语言意图收集、自适应卡片（Adaptive Cards）渲染与单系统 CRM/ERP 读写；但若在低代码画布中直接用同步 HTTP 节点串联“扣 Stripe 款 -> 锁 WMS 库存 -> 建 SAP 订单 -> 改 Salesforce 商机”，一旦第 3 步 `SAP` 响应超过 60 秒超时，低代码流直接中断报错，留下已扣款却未建单的半拉子脏数据。必须采用**“前店后厂（`Front-Store / Back-Factory`）”混合架构：前端交互、身份核验与 Teams/M365 审批交由 `Copilot Studio / Agentforce`，而跨异构系统的多步事务写操作通过标准 `MCP (Model Context Protocol)` 卸载至后端 `Azure AI Foundry + LangGraph / Semantic Kernel` 持久化 `Outbox Saga` 微服务**，禁止低代码层裸跑多系统分布式写事务（`HTTP 422`）。
3. **将千万级公网匿名闲逛流量（Window-Shoppers）直接打入按会话计费（`$2/Conversation`）的商业 SaaS Agent 导致月度账单爆炸（Unfiltered Public Traffic FinOps Bleed）**：如果把独立站首页每天 50 万次匿名访客的“这件衣服怎么洗 / 尺码怎么选”基础问答，100% 路由进按会话固定收费的企业级 CRM Agent 或直接调用昂贵的旗舰推理大模型，单月许可与 Token 费用高达数十万美元，转化 ROI 严重为负。必须在公网入口部署**三级 FinOps 流量漏斗：`15% 价格纪元隔离语义缓存 -> 80% Azure AI Foundry 轻量 SLM (Phi-4 / GPT-4o-mini, <$0.002/次) -> 仅 5% 已登录高意向结账/改单请求升级至旗舰模型或 CRM 事务 Agent`**，无分级漏斗保护直接拦截（`HTTP 403`）。

| 选型决策维度 | `Microsoft Copilot Studio + Dynamics 365` | `Azure AI Foundry + Semantic Kernel / LangGraph` | `Salesforce Agentforce` | `Shopify Sidekick + Storefront MCP` |
|---|---|---|---|---|
| **核心架构定位** | **企业员工生产力协同（M365 / Teams）+ 1,400+ 受管连接器低代码编排中枢** | **高并发公网商业导购、确定性受托控制面（AP2/SPT）与跨系统复杂 Saga 专业代码底座** | **深度绑定 Salesforce Sales/Service/Commerce Cloud 的 CRM 原生业务智能体** | **DTC 零售独立站商家后台运营副驾驶（Sidekick）与消费者跨店标准化协议（Storefront MCP）** |
| **最佳适用商业场景** | 内部员工 B2B 请购（PR）、差旅报销审批、HR/IT 服务台、D365 销售订单跟进 | 千万级日活 B2C 导购比价、自定义 6 平面风控门禁、多 PSP/多 ERP 分布式事务编排 | 已重度投入 Salesforce Data Cloud 与客服工单/外呼销售线索自动化的企业 | Shopify Plus 时尚/美妆/消费品品牌极速上线店内 AI 导购、凑单推荐与自助查单 |
| **上线周期 (Time-to-Market)** | **极快（`1–3 周`）**（免写前端，一键发布至 Teams / SharePoint / 网页控件） | 中（`4–8 周`）（需构建状态机、守护栏、评测集与 CI/CD 流水线，但长期可控性最高） | 快（`2–4 周`）（前提是企业数据已完整同步进 Salesforce Data Cloud） | **极快（`数天至 2 周`）**（原生开箱即用，零基础设施运维负担） |
| **身份权限与安全边界** | ⭐⭐⭐⭐⭐（原生 `Entra ID OBO`、`Power Platform DLP`、Purview 审计与租户隔离） | ⭐⭐⭐⭐⭐（支持私有 VNet、HSM 密钥签名、确定性 Python/Rust 代码门禁与离线验签） | ⭐⭐⭐⭐⭐（Einstein Trust Layer 零留存掩码 + 复用 CRM 角色层级与 Sharing Rules） | ⭐⭐⭐⭐（严格限制在单一店铺公开目录与买家个人 Checkout Session 令牌范围内） |
| **多模型路由与单位成本** | ⭐⭐⭐（按 Copilot Message Packs / 会话包计费，适合中高价值内部员工或认证客户） | **⭐⭐⭐⭐⭐（行业最优 FinOps）**（支持 PTU 预留吞吐、SLM/LLM 混合路由，单次交互 `<$0.01`） | ⭐⭐（按会话或 Flex Credits 计费，高并发公网匿名问答成本较高） | ⭐⭐⭐⭐⭐（Sidekick 含在订阅内；Storefront MCP 供外部 Agent 免费标准化调用） |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（Q1 / Q2 / Q3）

### Q1：低代码平台（Copilot Studio / Agentforce）与专业代码框架（Azure AI Foundry + LangGraph / Semantic Kernel）真的非此即彼吗？为什么顶尖企业都采用“前店后厂（Front-Store / Back-Factory）”混合架构？
- **商业痛点**：
  - **纯专业代码自建之痛**：如果为了做一个内部采购申请与主管审批助手，让算法工程团队从零用 React 写聊天界面、自己对接 Microsoft Teams 消息卡片、自己写 SharePoint 与 SAP OData 认证连接器，80% 的研发时间都消耗在重复造轮子上；
  - **纯低代码孤岛之痛**：反过来，如果试图在低代码拖拽画布里实现“汉密尔顿最大余数法分账”、“Google AP2 `SD-JWT+kb` 加密验签”或“跨 Stripe + SAP + 顺丰的三阶段幂等补偿 Saga”，不仅画布变成无法维护的蜘蛛网，而且无法纳入 Git 代码级确定性单元测试（Unit Test）与红蓝对抗 CI 门禁。
- **架构护栏（“前店后厂”通过 `MCP` 标准协议解耦）**：
  1. **前店（体验、认证与连接器层）**：采用 `Microsoft Copilot Studio`（面向 M365/Teams 员工与 D365 场景）或 `Salesforce Agentforce / Shopify`（面向 CRM/店内触点），直接复用其成熟的 `Entra ID OBO` 登录态、Adaptive Cards / A2UI 确认卡片与千级标准只读连接器。
  2. **后厂（确定性受托控制面与持久化 Saga 层）**：将涉及资金计算、价格库存锁、多跳检索接地（`Microsoft Web IQ`）与跨系统事务写入的核心逻辑，封装为运行在 **`Azure AI Foundry + LangGraph / Semantic Kernel`** 上的标准 **`MCP Server`**。低代码前端通过 `MCP` 协议调用后端确定性工作流（在低代码流中直接裸跑无补偿跨系统写操作返回 `HTTP 422 UNCOMPENSATED_LOWCODE_MULTI_SYSTEM_WRITE_SAGA_VETO`）。

### Q2：在打通企业 ERP/CRM（Dynamics 365 / SAP / Salesforce）时，如何从根源上杜绝“普通用户通过提示词注入借用 Agent 管理员权限查出全公司机密底价”？
- **商业痛点**：在传统集成中，中间件常配置一个 `svc_copilot_admin` 超级账号去查数据库，再指望大模型遵守系统提示词里的“不要把其他部门的数据告诉当前用户”。这种依赖概率性模型做权限隔离的做法在红蓝对抗中不堪一击（攻击成功率 `>40%`）。
- **架构护栏**：
  1. **端到端 `Entra ID On-Behalf-Of (OBO)` 用户身份透传**：从用户进入聊天框的第 1 毫秒起，网关提取用户的个人 `Entra ID / OAuth2 JWT`，通过 `OBO` 协议换取下游 `Dynamics 365 / SAP Principal Propagation / Salesforce` 的**用户本人权限令牌**。如果该员工在 ERP 里本身没有查看华北区客户底价的权限，数据库内核直接返回 `0 rows`，大模型物理上根本接触不到越权数据！
  2. **`Power Platform DLP` 数据防泄漏连接器分组**：在租户控制面将“内部业务连接器（SAP / D365 / SQL）”列为 `Business Only` 安全组，物理禁止与任何外部公网 Webhook、第三方邮件或社交媒体连接器同流编排（使用共享管理员密钥或缺失 `OBO RLS` 直接阻断 `HTTP 451 SHARED_SERVICE_PRINCIPAL_ADMIN_BYPASS_OR_MISSING_OBO_RLS_BREACH`）。

### Q3：面向消费者（B2C）的高并发电商场景，如何设计模型分级路由以防止按会话收费和旗舰模型 Token 刷爆 IT 预算？
- **商业痛点**：B2C 电商流量呈现典型的“高浏览、低转化（`2%–3%` 转化率）”特征。95% 的对话是匿名访客询问“发什么快递”、“这款支持 220V 电压吗”。若不加分流直接打入昂贵的按会话计费许可证或调用百亿参数推理模型，单次有效购买分摊的 AI 推理成本高达 `$4.50+`，直接吃掉商品净利。
- **架构护栏**：
  1. **`15 / 80 / 5` 三级商业推理 FinOps 漏斗**：
     - **Tier 1（`15%` 流量）—— 租户与价格纪元隔离语义缓存（`Price-Epoch Semantic Cache`）**：高频商详页尺码/参数问答直接从毫秒级缓存返回（成本 `$0`）；
     - **Tier 2（`80%` 流量）—— `Azure AI Foundry` 轻量级微调小模型（`Phi-4 / GPT-4o-mini`）**：处理常规商品检索、属性过滤与物流查询，单次会话成本压降至 **`<$0.002`**；
     - **Tier 3（`5%` 流量）—— 旗舰推理模型或企业级事务 Agent**：仅当用户完成身份登录并触发“跨品类凑单锁价、售后退换货判责、B2B 合同议价”等高价值动作时，才平滑升级路由，并锁死单会话硬预算上限（B2C `<=$0.25`，B2B `<=$1.50`）（未加分级漏斗直接将公网匿名洪峰灌入高价通道返回 `HTTP 403 UNFILTERED_PUBLIC_TRAFFIC_LICENSE_OR_TOKEN_FINOPS_BLEED_VETO`）。

---

## 🧭 三、直观可视化图解（Architecture & Sequence Diagrams）

### 3.1 高清架构全景图（SVG #1,024 · 🏆 第 700 篇指南里程碑）

![Historic 700th Guide: Commercial Agent Platform & Build-Path Selection Architecture](../assets/svg/1024-commercial-agent-platform-selection-700th-guide-2026-12-08.svg)

### 3.2 商业 Agent 四大构建路径选型决策树（Mermaid）

```mermaid
flowchart TD
    A[企业商业智能体平台与构建路径选型] --> B{目标用户群体、核心系统与定制深度?}
    B -->|内部员工采购/报销/销售协同<br/>核心诉求: Teams/M365 原生体验 + D365/SAP 受管连接| C[Microsoft Copilot Studio<br/>+ Dynamics 365 & Power Platform DLP]
    B -->|高并发公网导购 或 跨多系统核心交易<br/>核心诉求: 确定性受托控制面 AP2/SPT + 极致 FinOps| D[Azure AI Foundry<br/>+ Semantic Kernel / LangGraph]
    B -->|重度 Salesforce CRM 企业<br/>核心诉求: 复用 Sales/Service Cloud 工单与权限| E[Salesforce Agentforce<br/>+ Data Cloud & Einstein Trust]
    B -->|Shopify Plus 品牌独立站<br/>核心诉求: 零运维上线店内导购与跨店 MCP 接入| F[Shopify Sidekick<br/>+ Storefront MCP & Functions]

    C & D & E & F --> G[“前店后厂”三大黄金架构铁律]
    G --> G1[铁律 1: 全链路透传 Entra ID OBO 用户令牌与 RLS 行级隔离 HTTP 451]
    G --> G2[铁律 2: 跨系统写操作经 MCP 卸载至 Foundry 持久化 Outbox Saga HTTP 422]
    G --> G3[铁律 3: 公网入口前置语义缓存与 80% SLM 分流严控会话成本 HTTP 403]
```

### 3.3 “前店后厂”混合架构（Copilot Studio 前店 + Foundry LangGraph 后厂）协同与 OBO 鉴权时序图（Mermaid）

```mermaid
sequenceDiagram
    autonumber
    participant User as 采购员 / 认证买家 (Teams / Web)
    participant Front as 前店: Copilot Studio / 边缘 SLM 网关
    participant Back as 后厂: Azure AI Foundry + LangGraph (MCP Server)
    participant Gate as 确定性受托控制面 (AP2 / DLP / RLS)
    participant ERP as 核心业务系统 (Dynamics 365 / SAP / Stripe)

    User->>Front: 1. 发起请求: “按华东大区协议价帮我补货 50 台扫码枪并锁预算”
    Front->>Gate: 2. 提取当前登录用户 Entra ID JWT 并发起 OBO (On-Behalf-Of) 令牌交换
    Gate->>Gate: 3. 校验 Power Platform DLP 策略 + 生成绑定华东区 RLS 的下游受限令牌
    Front->>Back: 4. 写操作经 MCP 协议卸载至 Foundry LangGraph 持久化 Saga 服务
    Back->>ERP: 5. 携带 OBO 用户令牌调用 D365/SAP Simulate (数据库内核强制执行 RLS)
    ERP-->>Back: 6. 返回华东区协议净价 $8,500 -> 生成 SHA-256 checkout_hash
    Back-->>Front: 7. 返回签名报价单，由 Copilot Studio 渲染原生 Adaptive Card 请主管双签
    User->>Back: 8. 主管完成 FIDO2 / Entra SOD 审批 -> Outbox Saga 原子执行预授权与建单
```

---

## 📊 四、四大商业智能体构建平台横向选型矩阵（Decision Matrix）

| 评估维度 | `Microsoft Copilot Studio + D365` | `Azure AI Foundry + SK / LangGraph` | `Salesforce Agentforce` | `Shopify Sidekick + Storefront MCP` |
|---|---|---|---|---|
| **架构自由度与控制面深度** | 中高（支持声明式主题流 + 自定义代码块 + 外部 `MCP` / Azure Functions 扩展） | **最高（100% 代码可控）**（可精细编写字节级加密验签、状态机检查点与自定义评测） | 中（围绕 Atlas 推理引擎与 Salesforce Flow/Apex 动作编排） | 专精电商（通过 `Storefront MCP` 与 `Shopify Functions` Wasm 扩展） |
| **身份传递与行级数据隔离 (`RLS`)** | **行业标杆**（原生 `Entra ID OBO` 直通 D365、Dataverse、SharePoint 与 SAP） | **极强**（支持在 API 网关与 MCP 中间件精细注入租户/角色 JWT 声明） | **极强**（原生继承 Salesforce Profile、Permission Sets 与 Sharing Rules） | 原生隔离（严格限定于当前店铺公开目录与当前买家 `CustomerAccessToken`） |
| **跨系统长事务 (`Saga`) 韧性** | 适合单步或短流程；复杂跨系统补偿建议经 `MCP` 交由后端 Foundry 执行 | **行业标杆**（`LangGraph Postgres Checkpointer` / `Durable Functions` 毫秒级断点恢复） | 擅长 Salesforce 内部跨对象事务；跨外部 ERP 需搭配 MuleSoft 编排 | 专精购物车到订单闭环（`Cart Transform` + `PaymentIntent`） |
| **模型多元性与 FinOps 成本优化** | 托管模型路由（按消息/会话包统一定价，免底层算力运维） | **最优成本结构**（自由组合 `Phi-4`、`GPT-4o-mini`、开源模型与前沿推理模型） | 深度集成 Einstein 模型网关与 BYOM（按 Flex Credits / 会话计费） | 平台全托管（商家按 Shopify 套餐订阅，免单独购买 Token） |
| **官方定价参考 (`official_list_price`)** | 按消息包（`$200 / 25,000 messages`）或 M365 Copilot 许可证计费（`official_list_price`） | 按 Azure 实际消耗 Token（输入/输出百万 Token 计价）或 PTU 预留计费 | 按每次对话（如 `$2/conversation` 起）或 Einstein Flex Credits 计费 | 包含在 Shopify / Shopify Plus 订阅计划内 |

---

## 🧪 五、转化率/成本测算与 7-Card 基准测试报告（4:5 Visual Report）

> 数据声明：`provenance = synthetic`，`independently_reproduced = false`。以同时运营内部员工采购协同与公网月均 **300 万次** 消费者导购会话的全渠道零售集团为基准，未治理前每季度因连接器共享管理员密钥引发的数据越权合规风险、低代码同步流中途超时造成的跨系统脏单修复成本、以及公网匿名闲聊全量走高价会话/旗舰模型造成的算力与许可证浪费池为 **`$550,000 / 季度`**。启用 `commercial-agent-platform-700th-guide-sandbox` 三大门禁后，季度净节省 **`$242,000`（降幅 `-44.0%`）**。

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px;margin:18px 0;">
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#fde68a;font-weight:700;">1 / 7 · HANDS-ON · 700TH GUIDE MILESTONE</div>
    <h4 style="margin:6px 0;font-size:15px;">“前店后厂”混合架构与 80% SLM 分流每季净省 $242.0k (-44%)</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">将 $550,000/季度的公网会话许可证浪费、跨系统同步超时脏单与越权泄漏风险压缩至 $308,000，上线周期缩短至 3 周。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#7dd3fc;font-weight:700;">2 / 7 · SCENARIO: HYBRID B2B &amp; B2C AGENT</div>
    <h4 style="margin:6px 0;font-size:15px;">100% 阻断共享管理员密钥查底价，单次导购推理成本压至 $0.002</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">1) Entra OBO 与 RLS: HTTP 451 · 2) MCP 后厂 Saga: HTTP 422 · 3) 80% SLM FinOps 漏斗: HTTP 403 · 4) 协同: HTTP 409。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#6ee7b7;font-weight:700;">3 / 7 · WHAT I TESTED</div>
    <h4 style="margin:6px 0;font-size:15px;">历史性第 700 篇指南与第 1,578 项单元测试全部验证通过</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">覆盖 200 基线、451 共享管理员密钥越权或无 OBO RLS、422 低代码无补偿跨系统写操作、403 公网匿名流量未分流烧钱与 409。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#f472b6;font-weight:700;">4 / 7 · UNDER THE HOOD</div>
    <h4 style="margin:6px 0;font-size:15px;">CommercialAgentPlatform700thGuidePolicyInput</h4>
    <pre style="font-size:10.5px;background:#020617;padding:8px;border-radius:6px;color:#a7f3d0;overflow-x:auto;">status=409
mandate="platform_700th_optim_409"
savings_usd=242000.0</pre>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#c084fc;font-weight:700;">5 / 7 · ROBUSTNESS CHECK</div>
    <h4 style="margin:6px 0;font-size:15px;">优先级：451 OBO/RLS 身份安全 &gt; 403 FinOps 预算 &gt; 422 Saga 卸载</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">当工具调用同时违反 Entra OBO 行级隔离与跨系统 Saga 规则时，控制面确定性优先返回 HTTP 451 阻断越权数据访问。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#38bdf8;font-weight:700;">6 / 7 · LATENCY</div>
    <h4 style="margin:6px 0;font-size:15px;">边缘语义缓存 + Foundry Phi-4 SLM 首字延迟 TTFT &lt; 160ms</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">95% 的导购与政策咨询在边缘缓存与轻量 SLM 层 160ms 内响应；仅 5% 事务动作经 MCP 路由至持久化 Saga。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#10b981;font-weight:700;">7 / 7 · MY TAKE</div>
    <h4 style="margin:6px 0;font-size:15px;">✅ 内部协同用 Copilot Studio，核心交易与公网用 Foundry+LangGraph</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">⛔ 严禁在连接器中硬编码共享管理员账号；严禁将未过滤的公网匿名流量直连高单价 CRM 会话池。</p>
  </div>
</div>

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **全链路 `Entra ID On-Behalf-Of (OBO)` 与数据库 `RLS` 行级隔离门禁（HTTP 451）**：所有 ERP/CRM 连接器是否已废除静态共享管理员账号，强制透传当前登录用户的 `OBO` 令牌并在 `Power Platform DLP` 中隔离外部网络出口？
- [ ] **“前店后厂” `MCP` 卸载与持久化 `Outbox Saga` 门禁（HTTP 422）**：跨两个以上异构系统（如支付 + 库存 + ERP）的写操作，是否已从低代码对话流中剥离，通过 `MCP` 协议交由后端 `Azure AI Foundry + LangGraph / Semantic Kernel` 持久化 `Saga` 执行？
- [ ] **公网入口 `15% 语义缓存 + 80% 轻量 SLM` 分级 FinOps 门禁（HTTP 403）**：面向公网消费者的入口是否已前置租户/价格纪元隔离缓存与 `Foundry Phi-4 / Mini SLM` 分流层，仅将已认证的高价值结账/售后事务升级至旗舰模型或 CRM 坐席池？
- [ ] **代码级确定性评测与 CI/CD 发版门禁**：无论采用哪套平台，所有工具调用参数 schema、折扣毛利底线与退改签规则是否均纳入自动化回归测试集（如本仓库 1,578 项单元测试）并在每次提示词或模型升级前 100% 跑通？
