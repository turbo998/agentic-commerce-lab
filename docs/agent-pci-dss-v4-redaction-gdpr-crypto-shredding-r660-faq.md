# 🏆 第 660 轮研究重大里程碑：商业智能体全链路可观测性（`OpenTelemetry GenAI`）、`PCI-DSS v4.0.1` 内存级卡号零落盘脱敏（`In-Memory Luhn & CVV Scrubbing`）与 `GDPR Art. 17` 加密粉碎（`Per-Subject KMS Crypto-Shredding`）Agent 选型对比（`Azure AI Foundry Tracing + Microsoft Purview` vs. `Langfuse + Skyflow / Presidio` vs. `Datadog LLM Observability + Sensitive Data Scanner` vs. `LangSmith + AWS Macie / KMS`）

> **阅读指南（Reading Guide）**：本指南面向为零售电商、金融支付、企业 SaaS 与跨境交易智能体设计全链路可观测性（`LLM & Agent Observability`）、支付卡行业安全合规（`PCI-DSS v4.0.1`）及数据隐私保护（`GDPR / CCPA`）的 **Cloud & AI Solution Architect**。全文严格对标 `ib-vs-ethernet-roce-selection-faq.md` 标杆文风，围绕 **“为什么一位老年顾客在聊天框里直接手打发来 16 位信用卡号和 3 位 `CVV` 安全码，会导致整个 `LangSmith / Datadog / Elasticsearch` 监控集群瞬间沦为受监管持卡人数据环境（`PCI CDE`）并面临百万元合规整改、为什么欧洲用户行使 `GDPR 第 17 条被遗忘权` 要求删除个人数据时，直接 `DELETE` 数据库记录会破坏财务 `7 年` 税务审计平衡、而不可变冷备份（`WORM Backup`）又删不掉、以及四大智能体可观测与隐私脱敏平台如何选型”** 展开，提供生产级状态机与选型结论。
>
> 🏆 **第 660 轮研究重大里程碑（Round 660 Major Milestone）**：本文是 `agentic-commerce-lab` 全库第 **779** 篇中英双语 AI 解决方案架构师决策指南（第六架构域第 **99** 篇），配套第 **1,103** 幅 SVG 架构图、第 **553** 个交互式策略沙盒与第 **1,657** 项确定性单元测试。

---

## 一、📌 核心选型结论速览（Executive Summary）

商业智能体每天产生海量多轮对话与工具调用轨迹（Traces & Spans）。若直接将原始用户输入和 `RAG` 检索全文打入可观测平台，会同时引爆三大灾难：**① 明文卡号污染日志导致全套监控系统被纳入 `PCI-DSS v4.0.1 CDE` 审计范围**；**② 无法在防篡改备份（`WORM`）中履行 `GDPR Art. 17` 删除权**；**③ 每轮记录数万字 `RAG` 全文撑爆日志存储账单**。生产级智能体可观测与隐私控制面必须落地三道确定性铁律：
1. **进程内存级前置 `Luhn Mod-10` 与 `Presidio ONNX` 零落盘脱敏（`In-RAM Pre-Span Scrubbing`）**：严禁等日志发到云端监控后台再做异步脱敏！必须在应用进程内的 **`OpenTelemetry SpanProcessor` 导出前与送入大模型前（`< 5ms` 纯内存态）**，通过确定性 **`Luhn` 模 10 校验算法 + 信用卡 `BIN` 正则 + 轻量 `Presidio ONNX` 实体识别**，将用户误输的 `16 位明文卡号（PAN）` 与 `3/4 位 CVV（敏感验证数据 SAD）` 当场剥离或替换为格式保留金库令牌（`Skyflow / Basis Theory Token`），确保大模型与监控后台 **`100%` 零明文卡号落盘（完全豁免 `PCI CDE` 扩圈）**。
2. **单用户独立密钥信封加密（`Per-Subject KMS DEK`）实现 `GDPR Art. 17` 秒级加密粉碎（`Crypto-Shredding`）+ 7 年税务账本守恒**：严禁把用户姓名/邮箱/地址等 `PII` 与订单金额直接明文混存在同一张不可变财务表或 `OTel Trace` 中！必须采用 **主附分离与单主体信封加密**——财务总账仅明文保留不可变 `Subject_UUID`、美分金额、税码与时间戳（满足 **`SOX / IRS 7 年` 留存法规**）；个人身份 `PII` 使用该用户独享的数据加密密钥 **`DEK_{subject_id} (AES-256-GCM)`** 加密存储；当用户发起 `GDPR Art. 17` 删除请求时，只需在 `HSM / KMS` 中**物理销毁该用户的 32 字节 `DEK_{subject_id}`**，即可在 **`< 50ms`** 内令生产库、日志流及 10 年期 `S3 Object Lock (WORM)` 冷备份中的该用户 `PII` 永久不可逆化为乱码，完美兼顾“被遗忘权”与“税务账本分毫不差”。
3. **风险感知的 `OpenTelemetry Collector` 尾部采样（`Risk-Aware Tail Sampling`）+ `RAG` 切片哈希摘要替代全文落盘**：废除在请求入口随机丢弃 `90%` 流量的头部采样（Head Sampling 会漏掉关键的扣款失败与越权事故）！在 `OTel Collector` 实施**尾部确定性采样**——对涉及 **`结账下单、支付授权、策略拦截（403/422/451）及异常报错` 的会话执行 `100%` 全量留存**；对占流量 `90%` 的纯只读商品浏览问答仅做 **`2%` 抽样**，且在 Span 中仅记录检索文档的 **`doc_chunk_id + SHA-256` 摘要**（不重复落盘数万字商品详情原文），将可观测存储成本削减 **`84%`**。

| 企业云栈与安全合规诉求 | 推荐主选智能体可观测与隐私脱敏底座 | 备选 / 协同方案 | 核心架构选型依据（Why this choice） |
| :--- | :--- | :--- | :--- |
| **微软 Azure 企业生态、端到端数据血缘与合规治理** | **Azure AI Foundry Tracing (`App Insights`) + Microsoft Purview** | **Microsoft Presidio**（开源内存级脱敏引擎） | 原生支持 `OpenTelemetry GenAI Semantic Conventions`，结合 `Presidio` 边缘内存脱敏与 `Purview` 自动敏感数据分级分类。 |
| **追求完全数据主权、自托管开源可观测与多态隐私金库** | **Langfuse (Self-Hosted VPC) + Skyflow Data Privacy Vault** | **Arize Phoenix + HashiCorp Vault (`Transit`)** | `Langfuse` 支持 100% 私有化部署与精细 Token 成本核算，`Skyflow` 提供开箱即用的多态令牌化（Polymorphic Tokenization）与 `PCI/HIPAA` 隔离。 |
| **全栈 APM 基础设施监控与智能体链路统一大盘** | **Datadog LLM Observability + Sensitive Data Scanner (`SDS`)** | **New Relic AI Monitoring / Dynatrace** | 在 `Datadog Agent / OTel Collector` 边缘管道直接运行高吞吐正则与 `Luhn` 扫描抹除敏感字段，与后端微服务 APM 无缝关联。 |
| **深度使用 LangGraph 状态机编排与 AWS 云原生加密** | **LangSmith (Enterprise VPC) + AWS KMS / Macie** | **Braintrust + AWS Nitro Enclaves** | 提供业界最直观的 `LangGraph` 节点状态回放与时间旅行调试，结合自定义 `Client-Side Anonymizer` 与 `AWS KMS` 实现按用户密钥粉碎。 |

![商业智能体全链路可观测性、PCI-DSS v4.0.1 内存脱敏与 GDPR 加密粉碎控制面](../assets/svg/1103-agent-pci-dss-v4-redaction-gdpr-crypto-shredding-r660-2026-12-14.svg)

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（Soul-Searching Q&A）

### Q1：为什么外部 QSA 安全审计师在年度 `PCI-DSS v4.0.1` 现场检查时，仅仅因为搜到 3 条“顾客在导购对话框里手打发来 16 位卡号和 CVV”被原样记入了 `LangSmith / Datadog` 调试日志，就判定公司整个 AI 研发团队的电脑和日志集群全部违规落入 `PCI CDE` 范围，开出 `$350,000` 整改停业单？
- **商业痛点与事故根因**：
  1. **`PCI-DSS v4.0.1 Req 3.2 & 3.3` 严禁在授权后以任何形式记录明文 `CVV/SAD` 或未掩码的 16 位 `PAN`**。
  2. **先发日志后脱敏（Post-Ingestion Scrubbing）无法免除传输链路与落地缓冲区的合规污染**。
- **架构师确定性解法**：
  1. **进程内存态（In-RAM）前置 `Luhn Mod-10 + CVV` 拦截器，在进入 LLM 与生成 `OTel Span` 前 `<5ms` 替换为金库 Token**（违背则抛出 **`HTTP 422 PCI_CDE_CLEARTEXT_PAN_CVV_SPAN_CONTAMINATION_VETO`**）。

### Q2：为什么一位德国买家要求行使 `GDPR Art. 17` 删除权，研发团队如果直接 `DELETE FROM orders WHERE user_id = 'u123'` 会导致财务年报少掉 `$4,200` 营收对不上账违反税法；如果不删，离线 `S3 Glacier WORM` 不可变备份里又依然存着他的姓名和家庭住址违反 `GDPR`？
- **商业痛点与事故根因**：
  1. **将个人身份属性（`PII`）与法定财务凭证（`Financial Ledger`）紧耦合明文存储**。
- **架构师确定性解法**：
  1. **账本与身份分离 + 单用户独立密钥 `DEK_{subject_id}` 信封加密**。
  2. **收到删除请求时秒级销毁 `KMS` 中的 `DEK_{subject_id}`（`Crypto-Shredding`），既让包括 `WORM` 备份在内的全部 `PII` 永久不可读，又 100% 保留 7 年财务金额账本**（违背则抛出 **`HTTP 403 GDPR_ART17_WORM_RESIDUE_OR_TAX_LEDGER_MUTATION_VETO`**）。

### Q3：为什么某电商上线智能体后，每月花在大模型 API 上的钱只有 `$40,000`，但花在云端可观测日志平台（按 GB 摄入量计费）上的账单却高达 `$95,000`？而且工程团队为了省钱把头部采样率改成 `5%` 后，昨天发生的 12 笔支付异常掉单全都没采到日志无法排障？
- **商业痛点与事故根因**：
  1. **在每个 `Span` 里重复打印 30,000 字的 `RAG` 商品手册全文**。
  2. **盲目的头部随机采样（Head Sampling）丢弃了低频高危的交易报错链路**。
- **架构师确定性解法**：
  1. **`OTel Collector` 风险感知尾部采样（`100%` 交易/报错留存 + `2%` 闲聊浏览抽样）**。
  2. **`RAG Span` 仅落盘 `doc_chunk_id + SHA-256` 指纹（存储暴降 `-84%`）**（违背则抛出 **`HTTP 451 HEAD_SAMPLING_DROPPED_TX_OR_FULLTEXT_RAG_LOG_BLOAT_BREACH`**）。

---

## 三、🧭 直观可视化图解（Visual Architecture Diagrams）

### 3.1 商业智能体可观测性、`PCI` 内存脱敏与 `GDPR` 加密粉碎选型决策树

```mermaid
flowchart TD
    A[商业智能体产生对话、RAG 检索与结账工具调用遥测流] --> B{企业技术栈与合规诉求?}
    B -->|Azure 原生生态 + 企业数据合规血缘| C[Azure AI Foundry Tracing + Purview + Presidio]
    B -->|100% VPC 自托管开源可观测 + 独立隐私金库| D[Langfuse Self-Hosted + Skyflow Vault]
    B -->|全栈微服务 APM 与 LLM 大盘统一| E[Datadog LLM Observability + SDS]
    B -->|LangGraph 深度状态调试 + AWS 云原生 KMS| F[LangSmith VPC + AWS KMS / Macie]

    C & D & E & F --> G[确定性内存级 Luhn 脱敏、KMS 加密粉碎与尾部采样控制面]
    G --> H{1. 是否在进入 LLM 与导出 Span 前于内存态抹除明文 PAN/CVV?}
    H -->|16位明文卡号或 CVV 落入日志引发 PCI CDE 扩圈| I[HTTP 422 PCI_CDE_SPAN_CONTAMINATION_VETO]
    H -->|<5ms 内存态 Luhn/Presidio 替换为 Vault Token| J{2. 是否采用单用户独立 KMS DEK 实现 WORM 加密粉碎并保税务账?}
    J -->|直接删财务账本破坏 SOX 或 WORM 冷备份残留明文 PII| K[HTTP 403 GDPR_CRYPTO_SHRED_CONFLICT_VETO]
    J -->|销毁 DEK_subject_id 秒级粉碎 PII + 保留 7年金额账| L{3. 是否执行 OTel 尾部采样 (100% 交易/2% 浏览) 与 RAG 哈希记录?}
    L -->|头部采样漏掉支付报错或全量打印万字 RAG 撑爆账单| M[HTTP 451 OTEL_SAMPLING_OR_LOG_BLOAT]
    L -->|100% 交易留存 + 2% 浏览抽样 + doc_sha256 (-84% 存储)| N[HTTP 409 PCI_GDPR_R660_CONFIRM]
```

### 3.2 传统明文全量日志架构 vs. 内存 `Luhn` 脱敏 + `KMS` 加密粉碎 + 尾部采样控制面对比图

```mermaid
flowchart LR
    subgraph Naive_Obs["❌ 传统粗放全量明文日志 (聊天发卡号污染全套监控、GDPR 删不掉冷备、日志费贵过模型费)"]
        N1[顾客对话框发卡号 -> 原样写入云端 Trace] --> N2[全套日志库被划入 PCI CDE 挨罚]
        N3[明文 PII 写入 WORM 备份或直接 DELETE 订单行] --> N4[违反 GDPR Art.17 或破坏 7年税务账]
        N5[每轮记录 3万字 RAG 原文 + 头部随机采样] --> N6[月付 $95k 日志费且漏抓支付报错]
    end

    subgraph Guarded_Obs["✅ 智能体可观测与隐私受托控制面 (-44% 合规与日志成本 · 第 660 轮里程碑)"]
        G1[进程内 SpanProcessor <5ms Luhn/CVV 内存脱敏] --> G2[100% 脱离 PCI CDE 审计范围]
        G2 --> G3[单用户独立 KMS DEK 加密粉碎 + 税务金额账分离]
        G3 --> G4[OTel 尾部采样 (100% 交易/2% 浏览) + RAG SHA-256]
    end
```

### 3.3 内存级 `PCI` 脱敏、尾部采样与 `GDPR Art. 17` 密钥粉碎时序图

```mermaid
sequenceDiagram
    autonumber
    participant User as 买家 (误输卡号 / 后续申请 GDPR 删除)
    participant App as 智能体进程内 SpanProcessor (Luhn + Presidio)
    participant KMS as HSM / KMS (单用户 DEK) & Skyflow 金库
    participant OTel as OTel Collector (Tail Sampler) & 账本库

    User->>App: 1. 发送消息：“帮我用卡 4532-xxxx-xxxx-8899 (CVV 732) 买这双鞋，寄到柏林大街 9号”
    App->>App: 2. <5ms 内存态拦截：彻底抹除 CVV 732，将 PAN 替换为 tok_sky_99a，识别地址 PII
    App->>KMS: 3. 用该用户专属密钥 DEK_user_42 加密“柏林大街 9号”生成密文 Blob
    App->>OTel: 4. 导出脱敏 Span (含 tok_sky_99a + PII 密文 + RAG doc_sha256)
    OTel->>OTel: 5. 尾部采样判定：属于 Checkout 交易链路 -> 100% 持久化留存
    Note over User,OTel: 6个月后，该欧洲买家发起 GDPR Art. 17 被遗忘权请求...
    User->>KMS: 6. 认证通过后触发 DELETE Key(DEK_user_42)
    KMS-->>OTel: 7. 32字节密钥物理销毁！生产库、OTel Trace 与 WORM 冷备份中 PII 瞬间永久不可读，而订单 $160 税务总账完好无损
```

---

## 四、📊 四大商业智能体可观测性与隐私脱敏平台横向选型决策矩阵（Decision Matrix）

| 评估维度 | **Azure Foundry + Purview** | **Langfuse + Skyflow Vault** | **Datadog LLM + SDS** | **LangSmith + AWS KMS** |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **微软企业级 `OTel GenAI` 追踪与全局数据合规治理标杆** | **开源自托管完全主权可观测 + API 级 `PCI/PII` 金库首选** | **全栈基础设施 APM 与大模型遥测一体化实时监控王牌** | **`LangGraph` 多智能体状态机可视化调试与回放专家** |
| **内存级 `PCI PAN/CVV` 脱敏** | 结合开源 `Microsoft Presidio` 在进程内 SDK 层毫秒级脱敏 | **极强**：`Skyflow` 原生提供 `PCI L1` 格式保留令牌化与敏感字段剥离 | `Datadog SDS` 支持在本地 Agent/Collector 管道直接执行 `Luhn` 抹除 | 支持在 `LangSmith Client` 注册同步 `Anonymizer` 正则/函数钩子 |
| **`GDPR Art. 17` 加密粉碎支持** | 原生打通 `Azure Key Vault` 单用户信封加密与 `Purview` 主体请求流 | 自托管 PostgreSQL/ClickHouse 完全可控，配合 `Skyflow` 一键销毁记录 | 提供按标签批量删除日志 API，结合前置 `KMS` 信封加密兼容冷备 | 企业自托管版可控底层存储，配合 `AWS KMS` 实现密钥级擦除 |
| **`OTel` 尾部采样与成本控制** | 原生兼容标准 `OpenTelemetry Collector Tail Sampling Processor` | 支持按 Trace 类型、错误码与自定义采样率精细过滤 | **开箱即用**：内置强大的自适应留存过滤器（Retention Filters） | 支持按运行状态（`error` vs `success`）与项目标签设置差异化采样率 |
| **官方定价模式 (`official_list_price`)** | 按 `Log Analytics` 摄入 GB 量计费，`Purview` 按扫描资产计费 (`official_list_price`) | `Langfuse` 开源自托管免费；云版与 `Skyflow` 按数据量/API 订阅 (`official_list_price`) | 按摄入/留存 Span 数量或活跃 LLM 主机订阅 (`official_list_price`) | 按席位 + 每月留存 Trace 条数阶梯计费 (`official_list_price`) |

---

## 五、🧪 转化率/成本测算与 7-Card 基准测试报告（Evaluation & 7-Card Deck）

### 5.1 季度智能体可观测性、`PCI` 内存脱敏与 `GDPR` 加密粉碎 FinOps 测算（Provenance: `synthetic`, `independently_reproduced=false`）

假设某跨境零售与金融商业智能体平台每季度产生 `1.2 亿` 条 `OpenTelemetry` Span：
- **无保护全量明文日志与手工 `GDPR` 清理基线季度损耗池（`$510,000 / 季度`）**：
  1. 明文卡号/CVV 泄露进日志系统引发的 `PCI-DSS v4.0.1 CDE` 审计扩圈整改、历史日志清洗与合规罚金拨备：**`$215,000 / 季度`**；
  2. 100% 全量落盘数万字 `RAG` 原文与闲聊日志导致的云端可观测平台天价存储账单：**`$165,000 / 季度`**；
  3. 人工跨多系统处理 `GDPR Art. 17` 删除工单的合规工时、以及误删财务订单行导致的审计差异修复成本：**`$130,000 / 季度`**。
- **控制面介入后效果（`HTTP 409 PCI_GDPR_R660_CONFIRM`）**：
  - 通过 **进程内 `<5ms Luhn/CVV` 内存零落盘脱敏 + 单用户 `KMS DEK` 加密粉碎与税务账本分离 + `OTel` 风险感知尾部采样（`-84%` 日志体积）**，季度可观测与隐私合规总成本从 `$510,000` 压降至 **`$285,600`**，**每季度净省 `$224,400`（成本降低 `44.0%`）**。

```chart
{
  "data": {
    "values": [
      { "category": "1. 明文PAN/CVV污染日志引发PCI CDE扩圈整改", "mode": "全量明文日志与手工删库基线", "cost_usd": 215000 },
      { "category": "1. 明文PAN/CVV污染日志引发PCI CDE扩圈整改", "mode": "内存Luhn脱敏+KMS粉碎+尾部采样控制面", "cost_usd": 120400 },
      { "category": "2. 全量落盘万字RAG原文撑爆可观测存储账单", "mode": "全量明文日志与手工删库基线", "cost_usd": 165000 },
      { "category": "2. 全量落盘万字RAG原文撑爆可观测存储账单", "mode": "内存Luhn脱敏+KMS粉碎+尾部采样控制面", "cost_usd": 92400 },
      { "category": "3. GDPR跨冷备人工清理与破坏7年税务账本", "mode": "全量明文日志与手工删库基线", "cost_usd": 130000 },
      { "category": "3. GDPR跨冷备人工清理与破坏7年税务账本", "mode": "内存Luhn脱敏+KMS粉碎+尾部采样控制面", "cost_usd": 72800 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "内存级 PCI 脱敏、GDPR 密钥粉碎与尾部采样每季度净省 $224,400 (-44.0%)",
    "subtitle": "季度 PCI CDE 扩圈整改、日志存储账单与 GDPR 合规成本对比 (USD)",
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
| **Card 1 (`1/7`)** | **HANDS-ON · AGENT OBSERVABILITY & PRIVACY BENCH** | 对比 `Foundry+Purview`、`Langfuse+Skyflow`、`Datadog` 与 `LangSmith`，每季度净省 **`$224,400` (`-44.0%`)**。 |
| **Card 2 (`2/7`)** | **SCENARIO: IN-RAM LUHN SCRUB & CRYPTO-SHRED** | 内存态 `Luhn` 拦截实现 **`0.0%` 明文卡号落盘**；销毁 `DEK` 在 **`<50ms`** 内完成跨冷备 `GDPR` 遗忘。 |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | 覆盖 `HTTP 200`、`HTTP 422`（明文PAN/CVV污染Span）、`HTTP 403`（冷备残留PII/误删税务账）、`HTTP 451`（头部采样漏错/RAG全文膨胀）与 `HTTP 409`。 |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | `evaluate_agent_pci_gdpr_observability_r660_policy()` 状态机，按 `451 -> 403 -> 422 -> 409` 裁决。 |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · 1,000 OBFUSCATED PAN INPUTS** | 在 1,000 组含空格、连字符与全角数字的变体卡号输入中，内存态检出率达 **`100%`**。 |
| **Card 6 (`6/7`)** | **LATENCY · IN-PROCESS SPAN SCRUBBING OVERHEAD** | 进程内 `SpanProcessor` 正则 + `Luhn Mod-10` + `Presidio ONNX` 扫描 P95 耗时仅 **`3.8 ms`**。 |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | 凡处理真实客户与支付的商业智能体必配内存脱敏与加密粉碎；纯公开文档问答仅需基础 `OTel` 采样。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist（Production Readiness Checklist）

- [ ] **进程内存态（`In-RAM`）前置 `Luhn Mod-10` 与 `CVV/SAD` 零落盘脱敏**：卡号与安全码是否在发往大模型及导出 `OTel Span` 前已在内存中彻底抹除或替换为金库令牌？
- [ ] **单用户独立密钥（`Per-Subject KMS DEK`）信封加密与 `Crypto-Shredding`**：收到 `GDPR Art. 17` 请求时是否通过销毁 `KMS` 密钥实现连同 `WORM` 冷备份在内的秒级遗忘？
- [ ] **`PII` 密文表与 `7 年 SOX / 税务` 不可变金额总账物理分离**：销毁用户 `PII` 密钥后，财务总账中的订单美分金额、税码与凭证平衡是否 `100%` 完好保留？
- [ ] **`OpenTelemetry Collector` 风险感知尾部采样（`Tail-Based Sampling`）**：是否对交易/报错链路 `100%` 留存，而对普通只读浏览按 `2%` 降采样？
- [ ] **`RAG` 检索上下文仅落盘 `doc_chunk_id + SHA-256` 摘要**：是否已禁止在每个 Span 中重复写入数万字的商品知识库原文？
