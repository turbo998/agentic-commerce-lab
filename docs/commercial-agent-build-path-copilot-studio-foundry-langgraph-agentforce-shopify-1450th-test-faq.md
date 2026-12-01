# 🏆 商业 Agent 构建路径与四大平台横向选型对比实战指南：`Microsoft Copilot Studio + Dynamics 365` vs. `Azure AI Foundry + Semantic Kernel / LangGraph` vs. `Salesforce Agentforce` vs. `Shopify Sidekick / Storefront MCP`、`Entra ID OBO` 权限透传、“前店后厂”跨 ERP 补偿 `Saga` 与公网 `SLM` 分流净省 43% 决策指南（FAQ · 🏆 全库第 1,450 项确定性单元测试重大里程碑！）

> **导读（对齐 `ib-vs-ethernet-roce-selection-faq.md` 标杆风格 · 🏆 全库第 1,450 项确定性单元测试重大里程碑 · 第 572 篇双语指南 · 第 896 张 SVG · 第 346 个沙盒 · 第 453 轮）**：本文面向正在为大型零售集团、跨国制造业、金融服务与 SaaS 企业规划 **商业智能体技术底座与构建路径（`Commercial Agent Build-Path & Platform Selection`）** 的 **Cloud & AI Solution Architect**。在企业落地导购、客服退换货、B2B 寻源比价与报价转订单（`Quote-to-Order`）智能体时，架构师最常被 CIO/CTO 问到的核心问题是：“我们到底该用 `Microsoft Copilot Studio` 低代码配出来，还是用 `Azure AI Foundry + Semantic Kernel / LangGraph` 纯代码定制，亦或直接买 `Salesforce Agentforce` / `Shopify Sidekick`？”若选型错配或缺失受托控制面护栏，必引发三大代价高昂的架构事故：① **“为了快速打通 `Dynamics 365 / SAP / Salesforce`，实施团队在低代码连接器或 MCP Server 里配置了一个全局共享的‘系统管理员服务主体（`Shared Admin Service Principal`）’密钥——结果外部二级经销商或普通销售员在聊天窗里随口问一句‘咱们给某大客户批的最低底价和返点是多少？’，Agent 直接绕过 CRM 行级权限（`RLS`）把公司核心底价机密全盘托出”**！② **“在低代码画布里用同步串联节点直接写‘第1步扣 Stripe 信用卡 `$4,800` → 第2步锁 WMS 库存 → 第3步调 SAP BAPI 建销售订单’；结果第3步遇到 SAP 网关 `15秒` 超时（`HTTP 504`），低代码流程直接报错中断，既没有自动发起支付冲正，重试时也没先查订单是否已落库——导致买家被白扣 `$4,800` 却查无此单，或重试建出两笔重复订单发走两车货”**！③ **“把按会话/按动作高价计费的企业级连接器（如 `$2.00 / 次对话` 或前沿推理模型）直接裸露在公网电商首页迎客，海量不买东西的匿名游客和爬虫每天上来闲聊‘讲个笑话/今天穿什么颜色显白’，一个季度白白烧掉 `$180,000` 许可证预算，转化率却不足 `0.3%`”**！本文对四大主流商业 Agent 构建路径进行深度横向选型对比，并落地 **`Entra ID OBO` 用户身份透传与 `Power Platform DLP` 隔离锁（`HTTP 422`）**、**“前店后厂（`Front-Store / Back-Factory`）”跨系统写操作经 `MCP` 卸载至 `Foundry LangGraph` 持久化补偿 `Saga` 锁（`HTTP 403`）**、**公网匿名流量前置 `语义缓存 + Foundry SLM` 门卫分流 `80%` 闲聊锁（`HTTP 451/409`，净省 43%）**。

![Commercial Agent Build-Path & 4-Platform Orchestration Selection Matrix](../assets/svg/896-commercial-agent-platform-build-path-1450th-test-2026-12-01.svg)

---

## 一、 📌 核心选型结论速览（Executive Summary）

1. **四大主流商业 Agent 构建路径与平台选型结论（一句话先看懂怎么选）**：
   - **企业内部员工采购申请、财务报销审核、销售内勤协同与 Microsoft 365 / Teams / Dynamics 365 深度集成（追求 2–4 周极速上线、原生复用 Entra ID 身份治理与 1,400+ 企业连接器）**：首选 **`Microsoft Copilot Studio + Dynamics 365 连接器`**。
   - **高并发面向外部消费者的全网比价导购、跨多异构系统（`SAP + Stripe + 3PL WMS`）长事务状态机、确定性受托控制面护栏与极致 Token FinOps 路由**：首选 **`Azure AI Foundry + Semantic Kernel / LangGraph 专业代码定制`**。
   - **重度依赖 Salesforce Sales / Service / Commerce Cloud 的企业，围绕 CRM 客户 360 视图开展商机跟进、续约挽留与工单自动处理**：首选 **`Salesforce Agentforce (Atlas Reasoning Engine + Data Cloud)`**。
   - **品牌 DTC 独立站商家内部运营自动化（智能建品、促销配置、店铺报表分析）及基于官方商品目录的站内标准化导购加购**：首选 **`Shopify Sidekick + Shopify Storefront MCP`**。
2. **三大确定性商业平台治理、跨系统事务与成本控制红线（Fiduciary Control Gates）**：
   - **红线 1（拦截低代码连接器/MCP 使用共享管理员密钥 `Shared Service Principal` 导致跨租户/跨角色越权泄密底价 / `HTTP 422`）**：
     1. **强制端到端用户身份透传（`Microsoft Entra ID On-Behalf-Of / OBO`）**：无论前端是 Copilot Studio、Teams 还是自研 Web，调用后端 `Dynamics 365`、`SAP S/4HANA`、`Salesforce` 或企业数据湖时，**严禁使用静态共享高权限 API Key**！必须携带当前登录用户的 `Entra ID OBO JWT`（或 Salesforce Per-User OAuth 令牌），由底层数据库/ERP 强制执行行级安全策略（`Row-Level Security, RLS`）与字段级脱敏；
     2. **`Power Platform DLP` 数据防泄漏连接器围栏**：在生产环境租户策略中，将业务数据连接器（Business Data Only）与外部公网 Webhook / 社交连接器物理隔离，100% 阻断大模型将内部采购价表外发至第三方公网接口，违者触发 `HTTP 422 SHARED_ADMIN_SERVICE_PRINCIPAL_OR_RLS_BYPASS_LEAK_BREACH`！
   - **红线 2（拦截在低代码对话流中直接同步串联跨 ERP/PSP/WMS 多系统写操作导致超时脏写、吞钱无单或重复发货 / `HTTP 403`）**：
     1. **“前店后厂（`Front-Store / Back-Factory`）”职责切分铁律**：低代码平台（`Copilot Studio / Agentforce`）作为**“前店”**，专职负责多渠道交互（Teams/Web/WhatsApp）、意图收集、卡片渲染（Adaptive Cards）与只读查询；
     2. **跨系统资金与库存写操作 100% 经 `MCP` 卸载至“后厂” `Azure AI Foundry + LangGraph` 持久化 `Saga` 引擎**：凡涉及“扣款 + 锁库 + 建 ERP 订单”的跨系统写事务，必须通过标准 `Model Context Protocol (MCP)` 移交至具备持久化检查点（Checkpointer）与事务外发箱（`Transactional Outbox`）的专业代码控制面，严格执行 **`预模拟 (Simulate) -> 预授权 (Pre-Auth) -> 先回读 BSTKD 再落库 -> 实扣 (Capture) / 失败 <5s 0420 自动冲正`**，严禁低代码画布裸调多系统写接口，违者触发 `HTTP 403 LOW_CODE_SYNC_MULTI_ERP_DIRTY_WRITE_OR_MISSING_SAGA_VETO`。
   - **红线 3（拦截将按会话/按动作计费的昂贵企业级 Agent 裸露在公网被匿名游客闲聊烧穿预算 / `HTTP 451`）**：
     1. **公网流量前置 `语义缓存 + Foundry SLM (Phi-4 / GPT-4o-mini)` 守门员架构**：针对面向C端海量匿名流量的电商导购与客服场景，在 API 网关层前置语义缓存与轻量级小模型（`SLM`，单轮成本 `<$0.0004`），原地消化 **`80%`** 的尺码换算、快递政策问答与闲聊；
     2. **高意向/已登录触发升级（`Intent-Gated Escalation`）**：仅当识别到明确交易动作（如“查询个人实名订单、发起退换货 RMA、组合加购锁价、B2B 客户登录询价”）时，才路由至后端的企业级连接器（`Copilot Studio / Agentforce / 前沿大模型`），违者触发 `HTTP 451 PUBLIC_ANONYMOUS_CHAT_MESSAGE_PACK_BURN_BREACH`。

---

## 二、 🎯 业务方与架构师灵魂拷问 Q&A（The Why & How）

### Q1：业务部门觉得“低代码拖拖拽拽三天就能上线”，研发团队觉得“低代码一旦遇到复杂异常就是维护噩梦，必须全用 LangGraph/Semantic Kernel 手写”，架构师该如何拍板？
- **“二选一”是伪命题，“前店后厂（`Hybrid Front-Store / Back-Factory`）”才是大型企业的最优解（`HTTP 409`）**：
  - 如果全部纯代码手写：研发团队要花 3 个月去重新造轮子写 Teams/网页聊天窗插件、写 SSO 登录、写审批催办卡片；
  - 如果全部塞进低代码画布：当一个节点需要校验 `AP2 SD-JWT` 签名、做 `Hamilton` 最大余数分账、或者处理 `SAP BAPI 504` 超时补偿时，低代码里几百个嵌套 `If-Else` 分支会让整个系统彻底不可测试、无法做 Git 版本回滚！
  - **最佳实践**：用 **`Copilot Studio`** 做员工/客户交互层与 Entra ID 登录入口（3天上线 UI），把核心的**受托控制面（价格验真、支付令牌派生、ERP 幂等 Saga）封装为标准 `MCP Server` 部署在 `Azure AI Foundry`** 上供低代码调用——既拿到了低代码的敏捷交付，又守住了金融级代码的确定性！

### Q2：在算总账（TCO）时，按会话计费（如 Copilot Studio / Agentforce）与按 Token 计费（Azure AI Foundry）的成本盈亏平衡点（Break-Even Point）在哪里？
- **FinOps 定量拐点公式**：
  - **内部高价值低频场景（如 2,000 名采购员/销售员审批詢价，日均 5,000 次会话，每次联动 4 个 D365/M365 系统）**：若纯自研维护 4 套企业连接器与权限同步，研发运维人力远超许可证费，此时 **`Copilot Studio`（含 M365 Copilot 许可证复用）TCO 最低**；
  - **公网高频 C 端导购场景（日均 500,000 次访客对话，92% 只逛不买）**：若直接按次消耗企业会话包，月成本将突破 `$150,000`；采用 **`Foundry SLM + 语义缓存` 拦截前 `80%` 浅层问答，仅将后 `20%` 高转化会话交由交易 Agent 处理**，可直接砍掉 **65%–78% 的平台运行账单**！

---

## 三、 🧭 直观可视化图解（Mermaid 决策树 + 架构对比 + 时序图）

### 3.1 商业 Agent 构建路径与四大平台选型决策树

```mermaid
flowchart TD
    A[商业 Agent 构建路径与平台选型] --> B{核心用户群、系统生态绑定度与事务复杂度?}
    B -->|企业内部员工协同、采购申请、IT/HR/财务服务台<br/>深度绑定 M365 / Teams / Dynamics 365 且追求极速交付| C[Microsoft Copilot Studio + D365 连接器<br/>Entra ID OBO 权限治理、Adaptive Cards 审批与 MCP 扩展底座]
    B -->|跨商户比价、复杂多步推理、自定义受托控制面与公网高并发导购<br/>需对接异构 ERP/支付网关并精细控制 SLM/LLM Token 成本| D[Azure AI Foundry + Semantic Kernel / LangGraph<br/>专业代码状态机、持久化补偿 Saga 与模型分级路由底座]
    B -->|业务全流程运行在 Salesforce Sales / Service / Commerce Cloud 内<br/>围绕 CRM 客户 360 档案开展销售跟进与售后工单处理| E[Salesforce Agentforce<br/>Atlas 推理引擎 + Salesforce Data Cloud 零拷贝 CRM 原生智能体]
    B -->|品牌独立站运行在 Shopify / Shopify Plus 生态内<br/>聚焦商家后台日常运营自动化与站内标准化商品目录导购| F[Shopify Sidekick + Storefront MCP<br/>Shopify 原生商家助手与标准化购物车/目录工具接口]

    C --> G[核心确定性受托门禁:<br/>1. 强制 Entra ID OBO 用户身份透传 + Power Platform DLP 锁 HTTP 422<br/>2. 前店后厂：跨系统写事务经 MCP 卸载至 Foundry LangGraph Saga HTTP 403<br/>3. 公网流量前置语义缓存 + Foundry SLM 过滤 80% 匿名闲聊 HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 朴素低代码裸连管理员密钥与公网直通架构（越权泄密底价 + 超时吞钱无单 + 闲聊烧穿会话包）vs. “前店后厂”混合受托架构对比

```mermaid
flowchart LR
    subgraph Naive["❌ 朴素共享管理员连接器与低代码同步多写架构 (越权查底价 + 504超时扣钱漏建单 + 匿名闲聊烧穿$180k)"]
        N1[公网游客闲聊 / 外部经销商查价 / 跨系统下单] --> N2[连接器配死管理员API Key，外部经销商一句话套出全公司底价机密<br/>低代码同步扣款后遇SAP 504超时中断，买家被扣$4,800却无订单]
        N2 --> N3[公网匿名羊毛党与爬虫直连企业按次计费Agent，每季白烧$180k消息包]
    end

    subgraph Guarded["✅ “前店后厂” Entra OBO、Foundry LangGraph Saga 与 SLM 门卫架构 (Round 453 · Test #1,450)"]
        G1[用户请求进入边缘 API 与身份门卫层] --> G2[SLM 门卫与缓存分流锁 HTTP 451:<br/>80%公网匿名尺码/FAQ问答由缓存+Phi-4 SLM消化，高意向才升档]
        G2 --> G3[Entra OBO 行级权限锁 HTTP 422:<br/>全链路透传用户 OBO JWT 与 DLP 围栏，严禁共享管理员密钥越权]
        G3 --> G4[MCP 持久化 Saga 卸载锁 HTTP 403/409:<br/>跨 ERP/支付写操作经 MCP 交由 Foundry LangGraph 幂等执行净省 43%]
    end
```

### 3.3 公网 `SLM` 分流、`Entra ID OBO` 身份透传与 `MCP -> Foundry LangGraph` 跨 ERP 幂等 `Saga` 时序图

```mermaid
sequenceDiagram
    autonumber
    participant User as 买家 / 经销商 / 内部员工
    participant Edge as 边缘 SLM 门卫与语义缓存 (Foundry Phi-4 / Cache)
    participant Front as 前店交互层 (Copilot Studio / Agentforce / Sidekick)
    participant Back as 后厂受托控制面 (Azure AI Foundry + LangGraph MCP Saga)
    participant ERP as 企业核心系统 (D365 / SAP S/4HANA / Stripe)

    User->>Edge: 发起商品咨询、B2B 合同底价查询或跨系统下单请求
    alt 公网匿名低意向闲聊/通用 FAQ 直接路由至高价企业按次计费会话包
        Edge-->>User: HTTP 451 PUBLIC_ANONYMOUS_CHAT_MESSAGE_PACK_BURN_BREACH (由 SLM 原地低成本响应)
    else 连接器使用共享 System Admin 密钥调用 ERP/CRM 或 违反 Power Platform DLP 围栏
        Front->>Back: 校验调用方 Entra ID OBO 用户令牌与租户 RLS 范围
        Back-->>User: HTTP 422 SHARED_ADMIN_SERVICE_PRINCIPAL_OR_RLS_BYPASS_LEAK_BREACH
    else 在低代码流中同步串联 (扣款+锁库+建SAP单) 且缺失 Transactional Outbox 与 0420 补偿 Saga
        Front-->>User: HTTP 403 LOW_CODE_SYNC_MULTI_ERP_DIRTY_WRITE_OR_MISSING_SAGA_VETO
    else 80% SLM 前置分流 + Entra OBO 透传 + MCP 卸载至 Foundry 持久化 Saga (HTTP 409)
        Front->>Back: 经标准 MCP 提交带 OBO JWT 与 Idempotency-Key 的订单提案
        Back->>ERP: 执行 Simulate -> Pre-Auth -> BSTKD 回读落库 -> Capture，净省 43% 平台与脏写成本
    end
```

---

## 四、 📊 商业 Agent 构建路径与四大平台横向选型决策矩阵

| 选型对比维度 | Microsoft Copilot Studio + D365 | Azure AI Foundry + SK / LangGraph | Salesforce Agentforce | Shopify Sidekick + Storefront MCP |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **企业级低代码对话编排、M365/Teams 原生协同与连接器治理底座** | **专业代码级多智能体状态机、自定义受托控制面与混合模型训练/路由平台** | **Salesforce CRM 原生客户销售、服务与营销智能体平台** | **Shopify 独立站商家运营 Copilot 与标准化店面导购接口** |
| **最适业务场景** | 内部员工采购申请（PR）、B2B 销售内勤、D365 订单查询与跨部门审批流 | 复杂跨商户比价、高并发 C 端导购、跨 `SAP+PSP+WMS` 分布式补偿 `Saga` | 已深度使用 Salesforce 的商机推进、SDR 外呼、客服工单与续费挽留 | 品牌独立站商品上架、库存预警报表、店内标准目录推荐与一键加购 |
| **身份权限与安全合规** | **🏆 企业级最强**：原生 `Entra ID OBO` 透传 + `Power Platform DLP` + Purview 审计 | 完全自主可控：支持私有 VNet、HSM 签名验签、自定义 `AP2` 熔断器与零外部依赖 | 原生继承 Salesforce Profile / Permission Sets 与 Einstein Trust Layer | 遵循 Shopify App OAuth 作用域与 Checkout Extensibility 沙盒边界 |
| **跨系统长事务（`Saga`）与代码可控性** | 画布适合轻量编排；**复杂跨系统写事务需通过 `MCP` 挂载 Foundry 后端** | **🏆 确定性最高**：原生支持 LangGraph 持久化 Checkpointer、幂等外发箱与单元测试 | 依托 Flow / Apex 扩展动作；跨非 Salesforce 异构 ERP 事务需外部中间件 | 局限于单店 Shopify 订单/购物车生命周期，不支持跨外部 ERP 复杂编排 |
| **模型选择自由度与 FinOps** | 内置精选模型，亦可挂载 Azure AI Foundry 自定义模型与 MCP 服务 | **🏆 自由度最高**：支持 1,800+ 模型（OpenAI / Phi-4 / Llama / DeepSeek）分级路由 | 深度绑定 Salesforce Atlas 引擎与托管模型栈 | 平台全托管黑盒模型（商家无需配置底层 LLM，但也无法自定义路由） |
| **计费模式与成本拐点** | 按消息/会话包或 M365 Copilot 许可计费（适合高价值员工与已认证客户） | **按实际消耗 Token 与计算资源计费**（配合 `SLM` 极适合海量公网高并发流量） | 按对话/动作（约 `$2/次对话` 或 Flex Credits）计费，需严防公网低价值闲聊消耗 | 包含在 Shopify 商家订阅计划内（Storefront API 按请求配额限流） |

---

## 五、 🧪 “前店后厂”混合架构、`Entra OBO` 与 `SLM` 分流测算及 7-Card 基准报告

### 5.1 季度公网匿名流量烧穿按次消息包、低代码跨 ERP 超时脏写赔付及共享密钥越权泄密损耗测算（Synthetic Benchmark）

假设某拥有 `8,000` 名员工且日均接待 `30 万` 公网电商访客的跨国零售与制造集团，每季度因 **将按会话计费的企业级 Agent 直接暴露给公网匿名访客烧穿许可证包、低代码同步调用 `Stripe + SAP` 遇网络超时导致扣款无单/双倍发货、以及共享管理员密钥越权泄露 B2B 合同底价的损耗池** 为 **`$540,000 / 季度`**（`provenance: synthetic`, `independently_reproduced: false`）：

| 评估维度 | 传统单一路线（全低代码裸连公网 + 共享管理员密钥 + 同步多写）基线 | 启用“前店后厂（`Copilot Studio + Foundry LangGraph MCP`）”+ `Entra OBO` + `SLM` 门卫 | 净改善幅度 |
| :--- | :--- | :--- | :--- |
| **B2B 合同底价越权泄露与 `RLS` 绕过事故率** | `2.1%`（共享 `Service Principal` 绕过行级权限被套话） | **`0.0%`**（`HTTP 422` 强制全链路 `Entra ID OBO` 透传 + `Power Platform DLP`） | **100% 根除越权查价与数据外泄** |
| **跨系统下单（`PSP + WMS + ERP`）超时孤儿单与双扣率** | `1.9%`（低代码遇 `504` 超时中断无回滚，或盲目重试发两车货） | **`0.0%`**（`HTTP 403` 经 `MCP` 卸载至 `Foundry LangGraph` 持久化 `Saga`） | **100% 账实一致与 `<5s` 自动冲正** |
| **公网单次咨询平均平台/推理成本** | `$0.45–$2.00 / 会话`（匿名闲聊直通企业级消息包） | **`$0.0038 / 会话`**（`HTTP 451/409` 前置 `语义缓存 + Phi-4 SLM` 拦截 `80%` 闲聊） | **公网会话与 Token 成本锐减 `82%`** |
| **季度平台许可证损耗、跨系统脏写客诉赔付与研发维护总成本** | `$540,000 / 季度` | **`$307,800 / 季度`** | **净省 `$232,200 / 季度` (`43.0%`)** |

```chart
{
  "data": {
    "values": [
      { "category": "1. 公网匿名游客与爬虫直连高价企业会话包闲聊烧穿季度预算", "mode": "传统单一低代码裸连与共享密钥基线", "cost_usd": 210000 },
      { "category": "1. 公网匿名游客与爬虫直连高价企业会话包闲聊烧穿季度预算", "mode": "前店后厂MCP+Entra OBO+SLM门卫(第453轮)", "cost_usd": 119700 },
      { "category": "2. 低代码同步串联扣款与SAP建单遇504超时致扣钱无单或发两车货", "mode": "传统单一低代码裸连与共享密钥基线", "cost_usd": 155000 },
      { "category": "2. 低代码同步串联扣款与SAP建单遇504超时致扣钱无单或发两车货", "mode": "前店后厂MCP+Entra OBO+SLM门卫(第453轮)", "cost_usd": 88350 },
      { "category": "3. 连接器配置共享管理员密钥被外部经销商套出B2B底价机密", "mode": "传统单一低代码裸连与共享密钥基线", "cost_usd": 110000 },
      { "category": "3. 连接器配置共享管理员密钥被外部经销商套出B2B底价机密", "mode": "前店后厂MCP+Entra OBO+SLM门卫(第453轮)", "cost_usd": 62700 },
      { "category": "4. 重复造轮子手写全部UI卡片或维护几百个低代码If-Else分支成本", "mode": "传统单一低代码裸连与共享密钥基线", "cost_usd": 65000 },
      { "category": "4. 重复造轮子手写全部UI卡片或维护几百个低代码If-Else分支成本", "mode": "前店后厂MCP+Entra OBO+SLM门卫(第453轮)", "cost_usd": 37050 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Category",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "“前店后厂”混合架构、Entra ID OBO 透传与边缘 SLM 分流将季度平台与事务损耗降低 43.0%",
    "subtitle": "季度许可证消耗、跨系统超时脏写与越权泄密成本（USD，越低越好）· Provenance: synthetic (independently_reproduced=false)",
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

1. **Card 1 (`1 / 7` · `HANDS-ON · 4-PLATFORM AGENT BUILD-PATH SELECTION`)**：四大平台（`Copilot Studio + D365` / `Azure AI Foundry + LangGraph` / `Salesforce Agentforce` / `Shopify Sidekick + MCP`）选型工作台，实现季度净省 `$232,200`（`43.0%`）。
2. **Card 2 (`2 / 7` · `SCENARIO: ENTRA OBO, MCP SAGA & SLM FRONT DOOR`)**：透传 `Entra ID OBO` 行级权限，经 `MCP` 将跨 ERP 写事务卸载至 `Foundry LangGraph Saga`，并由前置 `SLM` 拦截 `80%` 公网匿名问答（`HTTP 409`）。
3. **Card 3 (`3 / 7` · `WHAT I TESTED`)**：覆盖 5 类场景：`authorized_200`、`shared_admin_key_or_rls_bypass_422`、`lowcode_sync_dirty_write_or_missing_saga_403`、`public_anonymous_message_pack_burn_451`、`hybrid_obo_mcp_saga_slm_gated_1450th_409`。
4. **Card 4 (`4 / 7` · `UNDER THE HOOD`)**：展示 `evaluate_commercial_agent_platform_1450th_policy` 的确定性控制流。
5. **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)**：任何使用静态共享管理员 `Service Principal` 查询 B2B 客户合同价格表的请求 100% 触发 `HTTP 422` 拦截（`0.0 pt` 漂移）。
6. **Card 6 (`6 / 7` · `LATENCY`)**：`Entra OBO` 令牌交换 + `SLM` 意图分类 + `MCP Outbox` 幂等锁 P95 延迟仅 `27 ms`。
7. **Card 7 (`7 / 7` · `MY TAKE`)**：`✅ Good fit`：M365/D365 企业协同、跨 ERP 订单自动化、全渠道零售导购与 CRM 客服；`⛔ Not for`：无任何后端权限或事务需求的一次性静态网页。

---

## 六、 🛠️ 商业上线风控与架构评审 Checklist

- [ ] **`Microsoft Entra ID OBO` 用户身份全链路透传与 `Power Platform DLP` 隔离（`HTTP 422`）**：所有连接器与 `MCP` 工具调用是否已废除共享管理员密钥，强制透传当前登录用户的 `OBO JWT` 并由底层 `D365 / SAP / Salesforce` 执行行级权限（`RLS`）？
- [ ] **“前店后厂（`Front-Store / Back-Factory`）”跨系统写事务经 `MCP` 卸载至 `Foundry LangGraph Saga`（`HTTP 403`）**：凡涉及“扣款 + 锁库 + 建 ERP 订单”的多系统写操作，是否已禁止在低代码画布中同步裸调，统一通过 `MCP` 交由具备 `Transactional Outbox` 与 `<5s 0420` 冲正能力的 `LangGraph` 状态机执行？
- [ ] **公网匿名流量前置 `语义缓存 + Foundry SLM (Phi-4 / GPT-4o-mini)` 守门员（`HTTP 451/409`）**：面向公网 C 端的入口是否已配置 `SLM + 语义缓存` 原地消化 `80%` 尺码/FAQ 咨询，仅在验证高购买意向或用户登录后才路由至按次计费的企业级 Agent？
- [ ] **离线确定性单元测试与 CI/CD 版本门禁（`1,450+` 单测覆盖）**：核心价格核验、折扣审批与异常补偿逻辑是否已抽离为可独立运行 `unittest` 的代码模块，杜绝把关键财务规则埋藏在不可测试的图形画布分支中？
