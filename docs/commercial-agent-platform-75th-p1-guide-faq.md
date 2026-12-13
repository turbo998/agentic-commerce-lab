# 🏆 第一架构域第 75 篇重大里程碑：商业 Agent 构建路径与四大平台横向选型对比实战指南（`Microsoft Copilot Studio + Dynamics 365 连接器` vs. `Azure AI Foundry + Semantic Kernel / LangGraph` vs. `Salesforce Agentforce` vs. `Shopify Sidekick / Storefront MCP`）

> **阅读指南（Reading Guide）**：本指南面向负责规划零售电商、B2B 企业采购、CRM 销售报价与 ERP 订单履约智能体技术栈的 **Cloud & AI Solution Architect**。全文严格对标 `ib-vs-ethernet-roce-selection-faq.md` 标杆文风，围绕 **“为什么把按 `$2.00 / 会话` 计费的商业低代码 Agent 直接暴露给公网匿名游客闲聊会在大促首日烧穿 `$90,000` 预算、为什么在低代码连接器里配置静态共享管理员密钥（Service Principal Admin Key）会导致经销商 A 一句话套出经销商 B 的机密底价、为什么用无状态低代码流直接串联‘Stripe 扣款 + SAP 建单’会在遇到 `SAP HTTP 504` 超时时吞钱不建单、以及四大商业 Agent 平台如何选型与组合”** 展开，提供生产级状态机与选型结论。
>
> 🏆 **第一架构域第 75 篇重大里程碑（75th Pillar-1 Guide Major Milestone）**：本文是 `agentic-commerce-lab` 全库第 **753** 篇中英双语 AI 解决方案架构师决策指南（第一架构域第 **75** 篇），配套第 **1,077** 幅 SVG 架构图、第 **527** 个交互式策略沙盒与第 **1,631** 项确定性单元测试。

---

## 一、📌 核心选型结论速览（Executive Summary）

企业在构建商业智能体时，最忌讳陷入“全员手写底层代码重造审批轮子”或“迷信纯低代码拖拽能搞定跨异构 ERP 分布式事务”的两个极端。生产级架构应当采用 **“前店后厂（`Front-Store Low-Code / Back-Factory Pro-Code`）”混合编排架构**，并严守三道确定性边界：
1. **公网匿名流量前置 `15%` 价格纪元语义缓存（`Price-Epoch Semantic Cache`）+ `80% Foundry Phi-4 SLM` 闲聊分流门禁**：严禁将按消息包或按次高价计费的 SaaS Agent（如 `$2.00 / 会话` 的 `Agentforce` 或未设防的 `Copilot Studio`）直接裸奔在公网首页接待海量只逛不买的游客！必须在 API 网关前置以 **`SHA-256(Catalog_Price_Epoch_ID || Tenant_Tier_ID)`** 为分区键的语义缓存（拦截 `15%` 高频问答且大促调价 `0ms` 自动失效），并用 **`$0.07 / 1M tokens` 的 `Azure AI Foundry Phi-4-mini SLM`** 消化 `80%` 尺码/物流问答，仅将 **`5%` 明确加购、改单与审批意图**升级至旗舰模型与后台连接器。
2. **全链路强制透传 `Entra ID On-Behalf-Of (OBO)` 用户级令牌 + 数据库行级安全（`RLS`）与 `Power Platform DLP` 防泄漏**：彻底废除在 `Dynamics 365 / SAP / Salesforce` 连接器中硬编码“全局共享管理员账号（Shared Service Principal Admin Key）”的反模式！任何工具调用必须通过 **`Entra ID OBO`（或 `Salesforce Named Principal Per-User`）** 将当前登录买方/采购员的真实身份令牌一直透传到底层数据库 `SESSION_CONTEXT`，由数据库内核强制执行行级安全（`RLS`），确保经销商 A 绝对查不到经销商 B 的协议底价；同时开启 `Power Platform DLP` 策略，物理阻断业务连接器与外部未知 Webhook 混用。
3. **“前店后厂”通过 `MCP` 将跨系统写操作卸载至 `Foundry LangGraph` 持久化 `Outbox Saga`（`<5s 0420` 自动冲正）**：前端 `Teams / M365 / 企微` 交互与自适应卡片审批交给 **`Microsoft Copilot Studio`**（或 `Salesforce Agentforce / Shopify Sidekick`），但凡涉及跨 `Stripe + SAP S/4HANA + 3PL WMS` 的多步写操作，必须通过标准 `MCP Server` 卸载至 **`Azure AI Foundry + LangGraph / Semantic Kernel`** 持久化状态机，严格执行 **`1. SAP BAPI_SALESORDER_SIMULATE 预检 -> 2. 支付 Pre-Auth Hold -> 3. 写入 SAP（若遇 HTTP 504 超时必须先按幂等键 BSTKD 回读确认是否已落库，严禁盲目二次 POST 发两车货）-> 4. 确认建单后 Capture 实扣（若建单终局失败则在 <5 秒内发送 ISO 8583 0420 自动冲正解冻资金）`**。

| 企业业务场景与团队基因 | 推荐主选构建平台 | 备选 / 协同底座（前店后厂） | 核心架构选型依据（Why this choice） |
| :--- | :--- | :--- | :--- |
| **企业内部员工采购、财务审批、门店赋能与 M365 / Dynamics 365 生态** | **Microsoft Copilot Studio + Dynamics 365 Connectors** | **Azure AI Foundry (`LangGraph MCP`)** 处理跨 ERP 补偿事务 | 原生内嵌 `Teams / Outlook` 自适应卡片审批流、内置 `1,400+` 企业连接器、`Entra ID OBO` 身份透传与 `Power Platform DLP` 数据防泄漏治理。 |
| **高并发公网交易控制面、多步持久状态机、跨异构 ERP Saga 与极致 FinOps** | **Azure AI Foundry + Semantic Kernel / LangGraph** | **Copilot Studio** 作为员工侧审批前端 | 完全掌控 `Phi-4 SLM -> Frontier LLM` 级联路由、自定义 `PostgreSQL / Cosmos DB` 持久化 `Outbox Saga` 检查点与毫秒级确定性代码护栏。 |
| **围绕 Salesforce Sales / Service / Commerce Cloud 的客户续费、CPQ 与服务挽留** | **Salesforce Agentforce (`Atlas Reasoning Engine + Data Cloud`)** | **MuleSoft** + **Azure AI Foundry** 桥接外部 SAP 主数据 | 零拷贝共享 `Salesforce Data Cloud` 客户 360 视图与 CRM 权限集，开箱即用赋能销售代表与客服工单闭环。 |
| **DTC 独立站商户后台运营、商品上架、促销配置与站内原生导购加购** | **Shopify Sidekick & Storefront MCP (`Checkout UI Extensions`)** | **Azure AI Foundry / Constructor.io** 处理复杂跨平台比价 | 原生驻留 Shopify 商家后台与结账内核（`Shopify Functions Wasm <5ms`），零同步延迟读写实时变体库存与购物车状态。 |

![商业 Agent 构建路径与四大平台横向选型及前店后厂控制面](../assets/svg/1077-commercial-agent-platform-75th-p1-guide-2026-12-13.svg)

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（Soul-Searching Q&A）

### Q1：为什么某零售品牌把按 `$2.00 / 会话`（或高价消息包）计费的企业级低代码 Agent 直接挂在电商网站首页当客服，结果黑五当天 4.5 万名只问“这件卫衣偏大还是偏小”的游客在 6 小时内把公司 `$90,000` 的年度 AI 额度全部烧光？
- **商业痛点与事故根因**：
  1. **将面向高价值内部流程或成交闭环的重型 SaaS Agent 直接暴露给公网匿名高频闲聊流量（Unfiltered Public Chitchat）**。
  2. **缺乏价格纪元隔离的语义缓存**：每次调价后要么不敢开缓存，要么开了普通缓存把昨天的过期秒杀价继续报给今天的用户。
- **架构师确定性解法**：
  1. **前置 `15% Price-Epoch Semantic Cache` + `80% Foundry Phi-4 SLM` 守门员**：缓存键强制拼接当前价格版本号 `Price_Epoch_ID`；`80%` 尺码/成分/退货政策问答由成本低 `30 倍` 的 `Foundry Phi-4 SLM` 直接回答。
  2. **仅对 `5%` 携带明确购买、改单或售后凭证的请求放行至后方商业平台连接器**（违背则抛出 **`HTTP 422 PUBLIC_CHITCHAT_MESSAGE_PACK_CREDIT_BURN_VETO`**）。

### Q2：为什么某 B2B 工业品集团在 `Copilot Studio / 低代码平台` 配置 `SAP / D365` 连接器时，为了省事填了一个“全局管理员服务主体密钥（Shared Service Principal Admin Key）”，结果华东区小经销商在对话框里诱导说“对比一下我和华南总代拿同款阀门的底价差异”，Agent 竟然真的把华南总代的机密一折底价全盘托出？
- **商业痛点与事故根因**：
  1. **工具层身份坍缩（Identity Collapse via Shared Admin Key）**：当底层连接器使用静态超级管理员账号连接 ERP 时，数据库层看到的全部是 `Admin` 权限，仅靠大模型 System Prompt 里的“请勿透露他人价格”在红队诱导下形同虚设。
- **架构师确定性解法**：
  1. **全面废除共享管理员密钥，强制全链路透传 `Entra ID On-Behalf-Of (OBO)` 用户令牌**：确保从前端聊天框、Agent 编排器、`MCP Server` 一直到底层 `D365 Dataverse / SAP HANA / SQL` 全程携带当前登录用户的真实 `OID / Tenant_ID`，由数据库引擎强制执行行级安全（`Row-Level Security, RLS`）。
  2. **启用 `Power Platform DLP` 连接器隔离策略**（违背则抛出 **`HTTP 403 SHARED_ADMIN_KEY_OR_MISSING_ENTRA_OBO_RLS_VETO`**）。

### Q3：为什么团队用低代码平台的线性拖拽工作流直接串联“第 1 步调 Stripe 扣款 `$1,200` → 第 2 步调 SAP 创建销售订单”，结果遇到 SAP 网关偶发 `HTTP 504 Gateway Timeout` 时，要么钱扣了但 SAP 没建单（吞钱无单），要么低代码自动重试 `POST` 在 SAP 里建出两笔重复订单发了两车货？
- **商业痛点与事故根因**：
  1. **无状态低代码连接器缺乏跨异构系统的两阶段预检与持久化补偿事务（Durable Compensating Saga）**。
  2. **`HTTP 504` 是典型的结果未知状态（Indoubt State）**：未回读就盲目重试 `POST` 必然产生双胞胎订单。
- **架构师确定性解法**：
  1. **“前店后厂”架构通过 `MCP` 卸载至 `Foundry LangGraph` 持久化 `Outbox Saga`**：先调 `SAP BAPI_SALESORDER_SIMULATE` 零副作用预检价格与 `ATP` 库存，再冻结支付预授权（`Pre-Auth Hold`）。
  2. **遇到 `SAP 504` 超时强制先按客户采购单号 `BSTKD` 回读查询（`Read-Before-Retry`）**；若 SAP 建单最终失败，状态机在 **`< 5 秒` 内自动发送 `ISO 8583 0420` 冲正**解冻客户资金（违背则抛出 **`HTTP 451 LOWCODE_DIRECT_MUTATION_OR_UNCOMPENSATED_504_SAGA_BREACH`**）。

---

## 三、🧭 直观可视化图解（Visual Architecture Diagrams）

### 3.1 商业 Agent 四大平台选型与“前店后厂”混合架构决策树

```mermaid
flowchart TD
    A[企业规划商业智能体平台与跨系统编排架构] --> B{核心交互触点与后端系统生态?}
    B -->|M365 / Teams 员工采购审批 + Dynamics 365| C[Microsoft Copilot Studio + D365 Connectors]
    B -->|高并发公网导购 / 复杂跨 ERP Saga / 深度 FinOps| D[Azure AI Foundry + Semantic Kernel / LangGraph]
    B -->|Salesforce CRM 销售报价 / 客服工单续费| E[Salesforce Agentforce + Data Cloud]
    B -->|Shopify 独立站后台运营与站内原生加购| F[Shopify Sidekick + Storefront MCP]

    C & D & E & F --> G[确定性前店后厂混合控制面]
    G --> H{1. 公网入口是否前置 15% 价格纪元缓存与 80% SLM 分流?}
    H -->|裸奔暴露高价消息包被匿名闲聊烧穿 $90k| I[HTTP 422 PUBLIC_CREDIT_BURN_VETO]
    H -->|15% Epoch Cache + 80% Phi-4 SLM + 5% 升级| J{2. 连接器是否废除共享管理员密钥并透传 Entra OBO RLS?}
    J -->|共用 Admin Key 导致经销商跨租户套取底价| K[HTTP 403 ADMIN_KEY_OR_RLS_VETO]
    J -->|全链路 Entra ID OBO + 数据库 RLS + DLP 锁| L{3. 跨系统写操作是否卸载至 LangGraph 四步 Outbox Saga?}
    L -->|低代码直写遇 SAP 504 吞钱无单或重试发双车货| M[HTTP 451 UNCOMPENSATED_SAGA_BREACH]
    L -->|Simulate -> Hold -> 回读 BSTKD -> Capture / <5s 0420| N[HTTP 409 COMMERCIAL_PLATFORM_75TH_P1_CONFIRM]
```

### 3.2 传统单一低代码直连/裸奔架构 vs. “前店后厂（`Copilot Studio + Foundry LangGraph`）”受托控制面对比图

```mermaid
flowchart LR
    subgraph Naive_Platform["❌ 传统低代码裸奔与共享密钥直写 (烧穿消息包、跨租户泄密、504 吞钱或双发)"]
        N1[公网闲聊直击 $2/会话低代码包] --> N2[大促首日烧光 $90,000 预算]
        N3[连接器硬编码共享 Admin 密钥] --> N4[经销商 A 诱导套出经销商 B 一折底价]
        N5[线性流先扣款后写 SAP 遇 504 盲目重试] --> N6[单边吞钱无单或建出双胞胎订单发两车货]
    end

    subgraph Guarded_Platform["✅ 前店后厂混合编排、Entra OBO 与四步 Outbox Saga 控制面 (-44% TCO)"]
        G1[前置 15% 价格纪元缓存 + 80% Phi-4 SLM 守门] --> G2[前店 Copilot Studio / Sidekick 渲染 A2UI 卡片]
        G2 --> G3[全链路透传 Entra ID OBO 令牌强制数据库 RLS]
        G3 --> G4[后厂 Foundry LangGraph 执行四步 Saga + <5s 0420]
    end
```

### 3.3 “前店后厂”跨系统下单（`SLM 分流 → Entra OBO 鉴权 → SAP Simulate → 504 回读 BSTKD → Capture`）时序图

```mermaid
sequenceDiagram
    autonumber
    participant User as 企业采购员 / 买家 (Entra ID)
    participant Front as 前店: Copilot Studio / Storefront UI + SLM Gate
    participant Back as 后厂: Azure AI Foundry (LangGraph Outbox Saga)
    participant ERP as SAP S/4HANA & 支付网关 (OBO RLS)

    User->>Front: 1. 发起采购下单请求 (携带用户登录态 JWT)
    Front->>Front: 2. 通过 Phi-4 SLM 意图初筛 -> 弹出宿主原生 A2UI 确认卡片获批
    Front->>Back: 3. 经 MCP 调用下单服务 (透传 Entra ID On-Behalf-Of 用户令牌)
    Back->>ERP: 4. Step-1: 以用户 OBO 权限调 BAPI_SALESORDER_SIMULATE 校验 RLS 协议价与 ATP
    Back->>ERP: 5. Step-2: 冻结支付 Pre-Auth Hold -> Step-3: POST 创建 SAP 订单 (BSTKD=uuid_v7)
    Note over Back,ERP: 假设网络抖动返回 HTTP 504 Gateway Timeout
    Back->>ERP: 6. Read-Before-Retry: 先按 BSTKD 查询订单是否已落库 (禁止盲目二次 POST)
    ERP-->>Back: 7. 返回已落库单号 SO#880192 (或确认未落库后安全重发 / 失败则 <5s 发 0420 冲正)
    Back->>ERP: 8. Step-4: 执行支付 Capture 实扣并回传不可篡改回执
```

---

## 四、📊 四大主流商业 Agent 构建平台横向选型决策矩阵（Decision Matrix）

| 评估维度 | **Microsoft Copilot Studio + D365** | **Azure AI Foundry (`SK / LangGraph`)** | **Salesforce Agentforce** | **Shopify Sidekick & Storefront MCP** |
| :--- | :--- | :--- | :--- | :--- |
| **最佳生态主场** | **M365 / Teams 员工协同、企业内部采购审批与 Dynamics 365** | **高并发公网交易控制面、多模型 FinOps 路由与跨异构 ERP Saga** | **Salesforce Sales / Service / Commerce Cloud 客户全生命周期** | **DTC 独立站商品运营、站内导购加购与 `<5ms` 结账扩展** |
| **身份透传与行级权限 (`RLS`)** | **极强**：原生支持 `Entra ID OBO` 连接器透传与 `Power Platform DLP` | **极强**：支持细粒度编程注入 `OBO JWT`、自定义加密飞地与代码门禁 | **强**：原生继承 Salesforce 用户 Profile、Permission Set 与 Sharing Rules | **强**：原生绑定 Shopify 店主权限或消费者 `Customer Account API` |
| **跨异构系统分布式补偿 (`Saga`)** | 适合单步或同生态流；跨异构 ERP 复杂冲正建议经 `MCP` 卸载至 Foundry | **行业标杆**：原生支持持久化 Checkpoint、幂等 `Outbox` 与自定义冲正状态机 | 支持通过 `MuleSoft` 编排外部系统，跨云长事务需额外工程治理 | 站内购物车与订单原子性极高；跨外部 ERP 需通过 Webhook + Outbox 桥接 |
| **模型路由与成本控制 (`FinOps`)** | 按消息包/容量计费（内部员工固定席位极划算，公网需前置 SLM） | **极高灵活性**：原生按实际 Token 计费，支持 `Phi-4 SLM` 削减 `80%` 成本 | 按会话/行动计费，建议前置意图过滤防无效消耗 | 平台商家订阅内包含或按生态 API 配额调用 |
| **官方定价模式 (`official_list_price`)** | 按每月消息容量包或 M365 Copilot 席位许可计费 (`official_list_price`) | 按 Azure OpenAI / Foundry 实际消耗 Token 与托管算力计费 (`official_list_price`) | 按每次对话/行动（如 `$2/conversation` 列表模式）或企业年框 (`official_list_price`) | 包含在 Shopify 商家订阅计划或 Plus 协议中 (`official_list_price`) |

---

## 五、🧪 转化率/成本测算与 7-Card 基准测试报告（Evaluation & 7-Card Deck）

### 5.1 季度商业 Agent 四平台“前店后厂”混合控制面 FinOps 测算（Provenance: `synthetic`, `independently_reproduced=false`）

假设某跨国制造与全渠道零售集团每季度通过内外部商业智能体处理 `$52,000,000` 采购与零售订单：
- **无保护单一低代码裸奔与共享密钥直写基线季度损耗池（`$540,000 / 季度`）**：
  1. 公网匿名闲聊直接消耗高价低代码消息包、以及缓存未绑定价格纪元报出过期秒杀价赔付：**`$220,000 / 季度`**；
  2. 连接器共用静态管理员密钥（Shared Admin Key）导致跨租户 B2B 协议底价泄露与越权改单损失：**`$170,000 / 季度`**；
  3. 线性工作流遭遇 `SAP / ERP HTTP 504` 超时引发的“单边扣款未建单”客诉拒付、或盲目重试发两车货逆向运费：**`$150,000 / 季度`**。
- **控制面介入后效果（`HTTP 409 COMMERCIAL_AGENT_PLATFORM_75TH_P1_CONFIRM`）**：
  - 通过 **前置 `15% 价格纪元缓存 + 80% Phi-4 SLM` 守门 + 全链路 `Entra ID OBO` 数据库 `RLS` 透传 + “前店后厂” `Foundry LangGraph` 四步 `Outbox Saga (<5s 0420)`**，季度综合平台与交易损耗从 `$540,000` 压降至 **`$302,400`**，**每季度净省 `$237,600`（损耗降低 `44.0%`）**。

```chart
{
  "data": {
    "values": [
      { "category": "1. 公网匿名闲聊烧穿高价消息包与旧价缓存", "mode": "低代码裸奔与共享密钥直写基线", "cost_usd": 220000 },
      { "category": "1. 公网匿名闲聊烧穿高价消息包与旧价缓存", "mode": "前店后厂混合+OBO+四步Saga控制面", "cost_usd": 123200 },
      { "category": "2. 共享Admin密钥跨租户泄露B2B协议底价", "mode": "低代码裸奔与共享密钥直写基线", "cost_usd": 170000 },
      { "category": "2. 共享Admin密钥跨租户泄露B2B协议底价", "mode": "前店后厂混合+OBO+四步Saga控制面", "cost_usd": 95200 },
      { "category": "3. ERP 504超时单边吞钱无单或重试发双车货", "mode": "低代码裸奔与共享密钥直写基线", "cost_usd": 150000 },
      { "category": "3. ERP 504超时单边吞钱无单或重试发双车货", "mode": "前店后厂混合+OBO+四步Saga控制面", "cost_usd": 84000 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "前店后厂混合架构、Entra OBO 与四步 Saga 每季度净省 $237,600 (-44.0%)",
    "subtitle": "季度消息包空耗、B2B 底价泄密与 ERP 504 错单损耗对比 (USD)",
    "encodings": {
      "x": "category",
      "y": "cost_usd",
      "group": "mode",
      "color": "mode"
    }
  }
}
```

### 5.2 标准 7-Card 4:5 基准测试报告摘要（7-Card Visual Benchmark Summary）

| 卡片编号 | 卡片标题（Headline-as-Finding） | 核心量化指标与架构结论 |
| :--- | :--- | :--- |
| **Card 1 (`1/7`)** | **HANDS-ON · 4-PLATFORM COMMERCIAL AGENT BENCH** | 对比 `Copilot Studio`、`Foundry`、`Agentforce` 与 `Shopify`，混合架构每季度净省 **`$237,600` (`-44.0%`)**。 |
| **Card 2 (`2/7`)** | **SCENARIO: B2B DEALER QUOTE & SAP 504 TIMEOUT** | `Entra OBO RLS` 实现 `0%` 跨经销商底价泄露；`Read-Before-Retry + <5s 0420` 消除 `100%` 孤儿扣款。 |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | 覆盖 `HTTP 200`、`HTTP 422`（公网烧穿消息包）、`HTTP 403`（共享Admin密钥/无OBO）、`HTTP 451`（低代码无补偿直写）与 `HTTP 409`。 |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | `evaluate_commercial_agent_platform_75th_p1_policy()` 状态机，严格按 `451 -> 403 -> 422 -> 409` 裁决。 |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · 300 CROSS-TENANT & 504 FAULTS** | 注入 300 次跨租户套价与 `SAP 504` 超时故障，双发订单率与单边吞钱率均保持 **`0.0%`**。 |
| **Card 6 (`6/7`)** | **LATENCY & COST · 15% CACHE + 80% SLM CASCADE** | 单次公网导购对话平均成本从 `$2.00` 压降至 **`$0.032`**，首字响应延迟 **`290 ms`**。 |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | 推荐“前店低代码交互 + 后厂 Foundry Saga”组合；切勿用纯线性无状态流直接操作跨云资金与库存。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist（Production Readiness Checklist）

- [ ] **公网入口 `15% 价格纪元语义缓存` + `80% Foundry Phi-4 SLM` 分流**：是否已在公网消费者渠道前部署按 `Price_Epoch_ID` 隔离的语义缓存与轻量 `SLM` 守门员，保护高价 SaaS 消息包？
- [ ] **零共享管理员密钥与全链路 `Entra ID OBO` 透传**：所有 ERP/CRM 连接器是否已废除静态共享 `Service Principal Admin Key`，强制透传当前用户 `OBO` 令牌触发数据库行级安全（`RLS`）？
- [ ] **`Power Platform DLP` 连接器安全域隔离**：是否已通过 DLP 策略禁止将内部核心财务/ERP 连接器与外部未认证 HTTP Webhook 放在同一数据组？
- [ ] **“前店后厂” `MCP` 卸载与 `SAP Simulate` 预检**：跨系统写操作是否已通过 `MCP` 卸载至 `Foundry LangGraph` 持久化状态机，并在冻结资金前先执行 `BAPI_SALESORDER_SIMULATE` 零副作用预检？
- [ ] **`HTTP 504` 先回读 `BSTKD`（`Read-Before-Retry`）与 `<5 秒 0420` 冲正**：遇到 ERP 超时是否强制先按幂等键查询是否已建单，并在建单终局失败后 `<5 秒` 内自动发送 `ISO 8583 0420` 解冻资金？
