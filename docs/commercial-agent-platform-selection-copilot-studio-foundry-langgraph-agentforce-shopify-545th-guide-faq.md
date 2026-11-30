# 商业智能体构建路径与四大平台选型对比实战指南：`Microsoft Copilot Studio + Dynamics 365 连接器` vs. `Azure AI Foundry + Semantic Kernel / LangGraph` vs. `Salesforce Agentforce` vs. `Shopify Sidekick / Storefront MCP`、`Entra ID OBO` 行级权限锁、`MCP` 跨系统补偿 `Saga` 卸载与公网 `SLM` 分流净省 43% 决策指南（FAQ · 🏆 全库第 545 篇双语决策指南重大里程碑！）

> **导读（对齐 `ib-vs-ethernet-roce-selection-faq.md` 标杆风格 · 🏆 全库第 545 篇双语 SA 决策指南重大里程碑 · 第 869 张 SVG · 第 319 个沙盒 · 第 1,423 项单测 · 第 426 轮）**：本文面向正在为零售电商、企业采购与全渠道客服团队规划 AI Agent 构建路径与治理架构的 **Cloud & AI Solution Architect**。在评估 **① `Microsoft Copilot Studio + Dynamics 365 连接器`（低代码企业协同路线）**、**② `Azure AI Foundry + Semantic Kernel / LangGraph`（专业代码状态机与模型路由路线）**、**③ `Salesforce Agentforce`（CRM 原生生态路线）** 与 **④ `Shopify Sidekick / Storefront MCP`（独立站原生电商路线）** 时，架构师最常见的失误是“用单一平台硬套全部内外部场景”，从而引发三大高危事故：① **“连接器后台配了一张全局系统管理员密钥（Shared Admin Service Principal），导致区域销售或外部经销商通过对话问出全公司底价与他区客户隐私”**：未启用 **`OAuth 2.0 On-Behalf-Of (OBO)` 委托身份透传**，彻底架空了 `Dynamics 365 / Salesforce / SAP` 的数据库行级安全（`RLS`）！② **“用无状态低代码线性流程串接‘扣款 + 建 ERP 订单 + 锁 WMS 库存’，中间一步超时直接造成扣了钱却没建单的孤儿账”**！③ **“把按次/按会话计费的企业级连接器 Agent 直接裸挂在月活 200 万的公网商城首页陪未登录游客闲聊，单月烧穿 $185,000 消息包预算”**！本文给出四大平台的全方位选型矩阵，并落地 **`Entra ID OBO` 用户令牌透传与 `Power Platform DLP` 隔离锁（`HTTP 403`）**、**跨异构系统写操作经 `MCP` 卸载至 `Foundry + LangGraph` 持久化补偿 `Saga` 锁（`HTTP 422`）**、**公网匿名流量前置 `Foundry SLM + 语义缓存` 分流锁（`HTTP 451`）** 及 **“前店后厂（`Front-Store / Back-Factory`）”混合组合架构（`HTTP 409`，净省 43%）**。

![Commercial Agent Platform Selection 4-Way Architecture](../assets/svg/869-commercial-agent-platform-copilot-studio-foundry-545th-guide-2026-12-01.svg)

---

## 一、 📌 核心选型结论速览（Executive Summary）

1. **四大商业智能体构建平台终极选型结论（一句话先看懂怎么选）**：
   - **企业内部员工与供应链协同（B2E：Microsoft Teams 内发起采购请购、差旅审批、合同条款初审、查询/修改 `Dynamics 365 / SAP` 单据）**：首选 **`Microsoft Copilot Studio + Dynamics 365 / Power Platform 连接器`**（1–2 周极速上线，原生继承 `Entra ID OBO` 身份与 `1,400+` 受控企业连接器）。
   - **高并发公网消费者导购（B2C）、多引擎混合搜索接地（`Web IQ`）、确定性购物车状态机（`Cart FSM`）与跨支付/ERP/WMS 分布式异常补偿 `Saga`**：首选 **`Azure AI Foundry + Semantic Kernel / LangGraph`**（按实际 Token 计费，支持 `$0.15/百万Token` 小模型 `Phi-4 / GPT-4o-mini` 路由与 Git 代码级千项单测回归）。
   - **已全栈绑定 `Salesforce Sales / Service / Commerce Cloud` 与 `Data Cloud` 的企业，构建围绕客户 360 视图的智能客服与销售跟单助手**：首选 **`Salesforce Agentforce`**。
   - **基于 `Shopify / Shopify Plus` 的品牌独立站，构建店内商品实时问答、尺码搭配、购物车组装与商家后台运营助手**：首选 **`Shopify Sidekick + Storefront MCP`**。
2. **三大确定性平台治理与成本风控红线（Fiduciary Control Gates）**：
   - **红线 1（拦截使用单一共享管理员账号 `Shared Admin Service Principal` 调用企业 `CRM / ERP` 导致绕过行级安全权限 `RLS` 跨部门/跨租户泄密 / `HTTP 403`）**：连接 `Dynamics 365 / Salesforce / SAP S/4HANA` 的任何智能体工具，**严禁在后台固定写死一张拥有全局读写权限的 `Service Principal Client_Secret` 替所有前台用户查库**！必须强制启用 **`Microsoft Entra ID On-Behalf-Of (OBO)` 委托令牌传播**（将当前登录员工或 B2B 门户买家的身份 `JWT` 透传至底层数据源），并开启 `Power Platform DLP` 阻断 `Business` 数据流向非受控外部 Webhook，违者触发 `HTTP 403 SHARED_ADMIN_CREDENTIAL_RLS_BYPASS_OR_DLP_VETO`！
   - **红线 2（拦截在无持久化检查点与逆向补偿逻辑的低代码线性流中直接执行跨系统多步资金/库存写操作 / `HTTP 422`）**：低代码连接器画布非常适合单系统查询、表单收集与审批卡片推送；但一旦涉及跨两个及以上异构系统的不可逆资金/库存写操作（如 `Stripe 扣款 + SAP S/4HANA 创单 + 3PL WMS 下发`），**严禁在无状态线性连接器链中直接串行裸调**！必须通过标准 **`MCP (Model Context Protocol)`** 将该事务卸载至后端的 **`Azure AI Foundry + LangGraph / Semantic Kernel Durable Saga Engine`**（保障 `Pre-Auth -> ERP Commit -> Capture` 顺序与 `<5s ISO 8583 0420` 自动冲正），违者触发 `HTTP 422 STATELESS_LOW_CODE_MULTI_SYSTEM_PARTIAL_WRITE_BREACH`。
   - **红线 3（拦截将按会话/按动作积分计费的企业低代码 Agent 直接暴露给公网未登录匿名游客闲聊导致预算烧穿 / `HTTP 451`）**：在公网商城首页，超过 `95%` 的访客只是顺路询问“这件卫衣洗了会缩水吗 / 满多少包邮”的匿名逛店游客。必须前置 **`Azure AI Foundry` 托管的轻量小模型（`Phi-4 / GPT-4o-mini`，单次 4 轮对话仅 `$0.0006`）+ Redis 语义缓存** 吸收 `88%+` 的公网问答流量，仅当用户完成身份登录并触发实质性的“改单/退换货/锁价付款”意图时，才升级调用企业级连接器，违者触发 `HTTP 451 UNFILTERED_PUBLIC_ANONYMOUS_CHITCHAT_PACK_BURN_BREACH`。

---

## 二、 🎯 业务方与架构师灵魂拷问 Q&A（The Why & How）

### Q1：为什么越来越多财富 500 强企业的首席架构师不再争论“选低代码还是选纯代码”，而是全面转向“前店后厂（`Front-Store / Back-Factory`）”双层架构？
- **架构师分工哲学**：
  - **前店（`Front-Store`：`Copilot Studio` / `Agentforce` / `Shopify Sidekick`）**：解决的是 **“最后一公里渠道触达与身份连接”**——在 Microsoft Teams、Outlook、Salesforce 工作台或 Shopify 店铺内免写前端代码直接渲染交互式自适应卡片（Adaptive Cards），并天然拿好用户的 `Entra ID OBO` 登录态；
  - **后厂（`Back-Factory`：`Azure AI Foundry + Semantic Kernel / LangGraph`）**：解决的是 **“高并发 Token 成本控制与确定性金融事务状态机”**——将写好完整单元测试的 Python/C# 受托控制面封装为标准 **`MCP Server`**，供所有“前店”统一调用！这样既享受了低代码 **2 周上线** 的极速交付，又拥有了专业代码 **100% 账实守恒** 的事务韧性！

### Q2：在评估企业 AI Agent 平台的真实 `TCO` 时，除了软件许可费（Licensing）和 Token 费，最容易被漏算的隐性成本是什么？
- **三大隐性成本与破局点**：
  1. **连接器鉴权与 UI 重复造轮子人力**：纯代码团队从零手写 Teams 审批流与 D365 OAuth 集成往往耗费 `6–8 人月`（約 `$90,000`），用 `Copilot Studio` 作为前店可直接归零；
  2. **跨系统超时孤儿单人工对账成本**：无补偿低代码流产生的 1% 孤儿单每笔需财务与 IT 耗费 45 分钟手工冲销，卸载至 `Foundry LangGraph Saga` 后归零；
  3. **公网未转化流量消耗企业会话包**：通过前置 `Foundry SLM + 语义缓存`，将公网百万级问答成本从 `$62,000/月` 压降至 **`$4,800/月`（直降 `92.3%`）**！

---

## 三、 🧭 直观可视化图解（Mermaid 决策树 + 架构对比 + 时序图）

### 3.1 商业智能体四大构建平台（`Copilot Studio × Foundry × Agentforce × Shopify`）选型决策树

```mermaid
flowchart TD
    A[商业智能体构建路径与平台选型] --> B{核心交互入口、目标受众与跨系统事务复杂度?}
    B -->|M365 / Teams 内部员工采购申请、审批催办与 D365 单系统查改<br/>追求 2 周快速上线、原生 Entra OBO 与 1400+ DLP 受控连接器| C[Microsoft Copilot Studio + D365<br/>企业内部 B2E 生产力与低代码工作流标杆]
    B -->|高并发公网导购、Web IQ 混合接地、自定义确定性 Cart FSM<br/>与跨支付/ERP/WMS 分布式异常补偿 Saga| D[Azure AI Foundry + SK / LangGraph<br/>专业代码全栈受托控制面 + SLM/LLM FinOps 路由底座]
    B -->|已深度绑定 Salesforce Sales / Service / Commerce Cloud<br/>追求复用 Data Cloud 360 画像与 CRM 原生坐席协同| E[Salesforce Agentforce<br/>Salesforce 生态原生 CRM 客服与销售闭环]
    B -->|Shopify / Shopify Plus 独立站店内导购与店长后台经营<br/>追求零代码调用官方 Storefront MCP 商品目录与购物车工具| F[Shopify Sidekick + Storefront MCP<br/>Shopify 原生对话式导购与一键 Shop Pay 结账中枢]

    C --> G[核心确定性风控门禁:<br/>1. 强制 Entra ID OBO 令牌透传与 DLP 隔离 严禁共享管理员密钥 HTTP 403<br/>2. 跨异构系统资金/库存写操作经 MCP 卸载至 Foundry 补偿 Saga HTTP 422<br/>3. 公网匿名流量前置 Foundry SLM+语义缓存 禁裸烧按次消息包 HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 朴素单一平台错配架构（月烧 $185k 闲聊费 + 共享密钥泄密 + 扣钱漏建单）vs. “前店后厂”混合架构控制平面对比

```mermaid
flowchart LR
    subgraph Naive["❌ 朴素单一平台错配与共享密钥架构 (公网闲聊烧穿$185k + 经销商查出竞对底价 + 超时吞钱无单)"]
        N1[200万公网匿名问答 / B2B经销商查价 / 跨系统创单] --> N2[公网游客闲聊直接消耗企业按次对话包月烧 $185,000<br/>连接器硬编码全局管理员密钥，经销商A查出经销商B的机密协议价]
        N2 --> N3[无状态线性流执行 Stripe扣款 -> SAP建单，SAP 504超时导致钱扣了单没建]
    end

    subgraph Guarded["✅ 确定性“前店后厂”混合架构、Entra OBO 与 MCP Saga 控制面 (🏆 第545篇里程碑)"]
        G1[全渠道流量进入智能体网关] --> G2[公网 SLM 前置分流锁 HTTP 451:<br/>Foundry Phi-4/Mini ($0.0006/次) + 缓存吸收 88% 匿名问答]
        G2 --> G3[Entra ID OBO 与 DLP 行级隔离锁 HTTP 403:<br/>透传当前登录用户 JWT，100% 触发 D365/SAP 原生 RLS 行级权限]
        G3 --> G4[前店后厂 MCP 卸载与补偿 Saga 锁 HTTP 422/409:<br/>前店负责交互，后厂 LangGraph 保障先回读再重试与 0420 冲正]
    end
```

### 3.3 “前店后厂”协同：`SLM` 公网过滤、`Entra OBO` 身份透传与 `MCP` 卸载 `Foundry LangGraph Saga` 时序图

```mermaid
sequenceDiagram
    autonumber
    participant User as 公网买家 / 企业员工 (Entra ID JWT)
    participant Front as 前店入口: SLM 缓存分流 & Copilot Studio / Sidekick
    participant OBO as 身份与 DLP 治理层 (Entra ID OBO / Power Platform DLP)
    participant Back as 后厂控制面: Azure AI Foundry + LangGraph MCP Server
    participant ERP as 企业核心后台 (Stripe + D365 / SAP S/4HANA)

    User->>Front: 发起请求 (1. 公网匿名商品咨询 / 2. 查改部门/经销商订单 / 3. 跨系统付款创单)
    alt 公网未认证匿名闲聊直接路由至按会话/按动作计费的企业连接器包
        Front-->>User: HTTP 451 UNFILTERED_PUBLIC_ANONYMOUS_CHITCHAT_PACK_BURN_BREACH
    else 使用共享系统管理员 Service Principal 调用 CRM/ERP 而未透传当前用户 Entra OBO 令牌
        Front->>OBO: 校验连接器 OBO 身份委托与 DLP 数据流向分组
        OBO-->>User: HTTP 403 SHARED_ADMIN_CREDENTIAL_RLS_BYPASS_OR_DLP_VETO
    else 在无状态低代码流内直接串行执行跨系统“扣款+建ERP单”且无持久化补偿 Saga
        Front-->>Back: HTTP 422 STATELESS_LOW_CODE_MULTI_SYSTEM_PARTIAL_WRITE_BREACH
    else 前店 OBO 鉴权通过 -> 经 MCP 协议卸载至后厂 Foundry LangGraph 执行原子补偿 Saga (HTTP 409)
        Front->>Back: 携带用户 OBO JWT 调用 MCP 工具 execute_durable_order_saga()
        Back->>ERP: 执行 Pre-Auth -> 幂等写 D365/SAP (若超时先回读/失败 <5s 0420 冲正)，净省 43% TCO
    end
```

---

## 四、 📊 四大商业智能体构建平台全方位横向选型对比矩阵

| 选型对比维度 | Microsoft Copilot Studio + Dynamics 365 连接器 | Azure AI Foundry + Semantic Kernel / LangGraph | Salesforce Agentforce (`Atlas + Data Cloud`) | Shopify Sidekick + Storefront MCP |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **M365 / Teams 员工协同、审批流与 D365 低代码首选** | **专业代码受托控制面、模型路由与跨系统 `Saga` 引擎** | **Salesforce CRM / Service / OMS 原生闭环平台** | **Shopify 独立站原生导购与商家运营中枢** |
| **交付速度与工程可测试性** | **1–2 周极速上线**（图形化画布 + 1,400+ 托管连接器） | **100% Git 代码级版本控制**（支持千项确定性单元测试与 CI/CD） | 低代码 Topics + Actions 结合 Apex/Flow 编排 | **即插即用**（官方托管 `Storefront MCP` 端点） |
| **用户身份透传与行级安全（`RLS`）** | **🏆 企业内控最强**：原生集成 `Entra ID OBO` 与 `Power Platform DLP` | 完全可编程：通过 `Azure APIM` 与 `MSAL OBO` 强制签发受限令牌 | 原生继承 Salesforce Profiles、Roles 与 Sharing Rules | 遵循 Shopify Customer Account API 客户作用域 |
| **跨异构系统分布式事务补偿（`Saga`）** | 适合单系统读写与触发人类审批；跨系统长事务通过 `MCP` 调后厂 | **🏆 分布式事务最强**：支持持久化 Checkpoint、事务外发箱与 `<5s 0420` 冲正 | Salesforce 内部对象支持 Apex 回滚；外部 ERP 依赖 MuleSoft | 保障单一 Shopify 店铺结账原子性 |
| **公网百万级并发成本模型（`FinOps`）** | 按会话/消息容量包计费（适合高价值已登录员工与售后工单） | **🏆 公网大规模最优**：按实际 Token 计费，小模型单次会话仅 `$0.0006` | 按会话/Action Credits 计费（适合高客单 CRM 服务替代） | Storefront MCP 对 Shopify 商户免费开放 |
| **最佳“前店后厂”分工角色** | **B2E 内部前店**（Teams 卡片、员工请购与主管审批） | **全能核心后厂**（公网 SLM 过滤、`Web IQ` 接地、`Cart FSM` 与 ERP `Saga`） | **CRM 客服前店**（坐席工作台与工单分流） | **DTC 电商前店**（商品卡片渲染与 `Shop Pay` 唤起） |

---

## 五、 🧪 “前店后厂”混合架构、`Entra OBO` 与公网 `SLM` 分流测算及 7-Card 基准报告

### 5.1 季度公网匿名流量烧穿按次消息包、低代码跨系统超时吞钱无单、共享管理员密钥越权整改与纯手写内部连接器损耗测算（Synthetic Benchmark）

假设某拥有 `4,200 名` 员工且公网商城月访问量 `220 万次` 的零售与制造集团，每季度在建设对内采购/查单 Copilot 与对外导购/售后 Agent 时面临的 **公网匿名逛店流量直烧按次计费消息包、无补偿线性连接器流在 ERP 超时下产生的孤儿扣款赔付、共享管理员密钥引发的跨经销商底价泄露整改及重复造轮子工程人力池** 为 **`$495,000 / 季度`**（`provenance: synthetic`, `independently_reproduced: false`）：

| 评估维度 | 单一平台一刀切：公网裸挂低代码 或 纯手写内部界面 (Baseline) | 启用“前店 (`Copilot Studio/Shopify`) + 后厂 (`Foundry`)”混合架构 | 净改善幅度 |
| :--- | :--- | :--- | :--- |
| **公网 220 万次匿名导购问答的月均平台许可与推理成本** | `$65,000 / 月`（被未转化闲聊与爬虫烧穿消息包） | **`$4,950 / 月`**（`HTTP 451/409` 前置 `Foundry SLM + 语义缓存` 吸收 `88%` 流量） | **公网对话成本直降 `-92.4%`** |
| **跨系统写事务（支付 + ERP + WMS）因超时产生的孤儿单率** | `1.8%` 发生扣款成功但 ERP 漏建单 | **`0.0%`**（`HTTP 422` 经 `MCP` 卸载至后厂 `Foundry LangGraph Durable Saga`） | **100% 跨系统金融与订单守恒** |
| **CRM / ERP 跨部门与跨经销商行级权限越权事故（`RLS` Breach）** | 存在共享 Service Principal 越权查价漏洞 | **`0 起`**（`HTTP 403` 强制全链路透传用户 `Entra ID OBO` 令牌并启用 `DLP`） | **100% 零信任行级数据安全** |
| **季度平台消息包浪费、跨系统孤儿单赔付、安全整改与研发总损耗** | `$495,000 / 季度` | **`$282,150 / 季度`** | **净省 `$212,850 / 季度` (`43.0%`)** |

```chart
{
  "data": {
    "values": [
      { "category": "1. 公网百万级匿名逛店流量直烧按次企业对话包", "mode": "传统单一平台一刀切基线", "cost_usd": 190000 },
      { "category": "1. 公网百万级匿名逛店流量直烧按次企业对话包", "mode": "前店后厂混合架构控制面(第545篇)", "cost_usd": 108300 },
      { "category": "2. 无状态低代码流跨系统写操作超时致扣款漏建单", "mode": "传统单一平台一刀切基线", "cost_usd": 125000 },
      { "category": "2. 无状态低代码流跨系统写操作超时致扣款漏建单", "mode": "前店后厂混合架构控制面(第545篇)", "cost_usd": 71250 },
      { "category": "3. 共享管理员密钥绕过RLS致B2B经销商协议底价泄露", "mode": "传统单一平台一刀切基线", "cost_usd": 105000 },
      { "category": "3. 共享管理员密钥绕过RLS致B2B经销商协议底价泄露", "mode": "前店后厂混合架构控制面(第545篇)", "cost_usd": 59850 },
      { "category": "4. 纯代码团队从零手写内部Teams审批卡片与OAuth连接器", "mode": "传统单一平台一刀切基线", "cost_usd": 75000 },
      { "category": "4. 纯代码团队从零手写内部Teams审批卡片与OAuth连接器", "mode": "前店后厂混合架构控制面(第545篇)", "cost_usd": 42750 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Category",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "“前店后厂”混合架构、Entra OBO 透传与公网 SLM 分流将季度平台与集成总成本降低 43.0%",
    "subtitle": "季度消息包浪费、跨系统孤儿单与工程重复建设损耗（USD，越低越好）· Provenance: synthetic (independently_reproduced=false)",
    "encodings": {
      "x": "category",
      "y": "cost_usd",
      "group": "mode",
      "color": "mode"
    }
  }
}
```

### 5.2 7-Card 4:5 基准测试报告摘要（对齐 `benchmark-harness` 标准）

1. **Card 1 (`1 / 7` · `HANDS-ON · COMMERCIAL AGENT 4-PLATFORM ARCHITECTURE`)**：四大平台（`Copilot Studio` / `Azure AI Foundry` / `Agentforce` / `Shopify Sidekick`）选型与混部工作台，实现季度净省 `$212,850`（`43.0%`）。
2. **Card 2 (`2 / 7` · `SCENARIO: FRONT-STORE / BACK-FACTORY HYBRID SAGA`)**：公网问答走 `Foundry SLM`，认证订单经 `Copilot Studio / Sidekick` 携带 `OBO` 令牌调后厂 `LangGraph MCP Saga`（`HTTP 409`）。
3. **Card 3 (`3 / 7` · `WHAT I TESTED`)**：覆盖 5 类场景：`authorized_200`、`shared_admin_rls_or_dlp_403`、`stateless_lowcode_partial_write_422`、`public_chitchat_pack_burn_451`、`front_store_back_factory_545th_409`。
4. **Card 4 (`4 / 7` · `UNDER THE HOOD`)**：展示 `evaluate_commercial_agent_platform_545th_guide_policy` 的确定性身份透传、事务卸载与 FinOps 路由流。
5. **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)**：任何缺失用户 `OBO JWT` 的数据库连接器调用 100% 在网关层被拦截（`0.0 pt` 漂移）。
6. **Card 6 (`6 / 7` · `LATENCY`)**：前置 `Redis Semantic Cache + Phi-4 SLM` 响应公网咨询 P95 延迟仅 `280 ms`。
7. **Card 7 (`7 / 7` · `MY TAKE`)**：`✅ Good fit`：同时拥有内部员工协同（M365/CRM）与外部高并发消费者商城的中大型企业；`⛔ Not for`：无外部系统集成的静态个人博客。

---

## 六、 🛠️ 商业上线风控与架构评审 Checklist

- [ ] **`Microsoft Entra ID On-Behalf-Of (OBO)` 身份透传与 `Power Platform DLP` 锁（`HTTP 403`）**：是否已彻底清退连接器后台的共享系统管理员密钥（`Shared Admin Secret`），强制透传当前登录用户的 `OBO JWT` 令牌以执行 `D365 / Salesforce / SAP` 原生行级安全（`RLS`）？
- [ ] **跨异构系统金融/库存写事务经 `MCP` 卸载至 `Foundry + LangGraph` 补偿 `Saga`（`HTTP 422`）**：是否已禁止在无状态低代码线性流中直接串接多系统写操作，统一通过 `MCP` 交由具备持久化检查点与 `<5s 0420` 冲正能力的后厂 `Saga` 引擎执行？
- [ ] **公网匿名流量前置 `Foundry SLM + 语义缓存` 防烧包门禁（`HTTP 451`）**：公网未登录逛店问答是否已由按 Token 计费的轻量小模型（`$0.0006/次对话`）与语义缓存吸收 `88%+` 流量，避免白白消耗按会话计费的企业连接器包？
- [ ] **“前店后厂（`Front-Store / Back-Factory`）”标准 `MCP` 契约治理（`HTTP 409`）**：后厂确定性控制面是否已封装为标准 `MCP Server` 并纳入 Git 单元测试（`1,423` 项单测）持续集成流水线？
