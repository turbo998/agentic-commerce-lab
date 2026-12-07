# 🏆 全库第 1,035 张架构 SVG 与第 485 个策略沙盒双重大里程碑：商业智能体全链路可观测性（`OpenTelemetry GenAI Semantic Conventions`）、支付卡与隐私流式脱敏（`PCI-DSS v4.0 PAN/CVV Redaction`）与 `GDPR Art. 17` 加密粉碎（`Crypto-Shredding`）Agent 选型对比实战指南：`Azure Monitor + Microsoft Purview` vs. `Langfuse + Skyflow / Presidio` vs. `Arize Phoenix + Datadog Sensitive Data Scanner` vs. `LangSmith + AWS Macie / KMS` 横向选型与确定性控制面架构

> **语言切换 / Language**: **中文 (当前)** | **[English (`agent-observability-otel-pci-redaction-gdpr-crypto-shredding-1035th-svg-faq.en.md`)](agent-observability-otel-pci-redaction-gdpr-crypto-shredding-1035th-svg-faq.en.md)**  
> **端到端导航**: **[📚 SA 决策指南总目录（711 篇双语 FAQ）](index.md)** · **[🚀 交互式架构工作台（485 个策略沙盒）](../live-demo.html)** · **[📊 7-Card 基准测试卡片组](../benchmark-cards.html)**  
> **本轮里程碑**: **🏆 全库第 1,035 张架构 SVG 与第 485 个交互式策略沙盒双重大里程碑 · 第 592 轮研究 · 全库第 711 篇双语 SA 决策指南（第六域第 89 篇）· 第 1,589 项确定性单元测试**

![Agent OTel, PCI Redaction & GDPR Crypto-Shredding Control Plane](../assets/svg/1035-agent-observability-otel-pci-redaction-gdpr-crypto-shredding-1035th-svg-2026-12-08.svg)

---

## 📌 一、核心选型结论速览（Executive Summary）

在零售电商、金融支付与企业 B2B 采购智能体投入生产后，工程与风控团队依赖 **`OpenTelemetry (OTel) GenAI Semantic Conventions`** 对每次多步推理、工具调用（`MCP Tool Calls`）与支付授权（`AP2 Mandates`）进行全链路追踪与离线评测。然而，若直接开启 observability SDK 的默认全量上报（`capture_content = true`），将在合规审计与云账单上引爆三大致命事故：
1. **明文银行卡号（`16位 PAN / CVV`）与身份隐私泄露至第三方 Trace 平台引发 `PCI-DSS v4.0` 全域污染（`CDE Scope Contamination`）**：老年买家或采购员常在聊天框直接输入“用我的卡 `4532-xxxx-xxxx-8899`，安全码 `731` 付款”或上传含身份证号/家庭住址的退货照片；若 OTel SDK 在进程外发前未在内存中物理剥离，明文卡号将写入 `LangSmith / Datadog / S3 / 评测数据集`，瞬间把整套日志与分析平台污染为受监管持卡人数据环境（`Cardholder Data Environment, CDE`），面临吊销收单资质与巨额罚款；
2. **`GDPR 第 17 条` 被遗忘权（`Right to Erasure / RTBF`）与税法/审计 `7 年` 不可篡改账本的死锁悖论**：欧盟买家行使 `GDPR Art. 17` 要求彻底删除其个人数据，但根据美国 `IRS / SOX` 与欧盟税法，历史交易金额、税率与发票号必须保留 `7–10 年` 且存储在不可变 `WORM (Write-Once-Read-Many)` 备份与 `Kafka / Parquet` 归档中——直接物理 `DELETE` 订单行会违反税法并破坏区块链/哈希链完整性，而不删又违反 `GDPR`；
3. **100% 全量上报 `64KB RAG` 提示词上下文导致可观测性账单反超大模型推理费（`Observability FinOps Explosion`）**：电商导购日均 500 万次匿名商品问答，每次 `RAG` 塞入 `64KB` 商品详情 JSON；若 100% 导出完整 `gen_ai.prompt` 载荷，每天产生 `320 GB` 日志流（按高端 APM 平台 `$2.30/GB` 计，仅日志摄入费就高达 **`$22,000/月`**）；反之若采用简单头部 `1%` 随机采样（`Head-Based Sampling`），又会把那 `0.1%` 发生 `$5,000` 支付失败或越权的工具调用轨迹漏采丢弃！

| 业务场景与企业分层 | 首选智能体可观测与隐私底座 | 备选/互补方案 | 核心架构选型依据（架构师一眼拍板） |
|---|---|---|---|
| **微软云企业级主力栈（`Azure AI Foundry` + `Copilot Studio` + `Dynamics 365`）** | **`Azure Monitor (App Insights OTel)` + `Microsoft Purview` + `Azure Key Vault HSM`** | `Defender for Cloud Apps` | 原生支持 `OTel GenAI` 语义规范，通过数据采集规则（`DCR Transformation`）在入库前剥离敏感信息，联动 `Purview` 敏感信息类型（`SIT`）分类与 `Key Vault Managed HSM` 实现单用户密钥销毁（`Crypto-Shredding`），且常规浏览日志可路由至 `$0.50/GB` `Basic Logs`。 |
| **数据主权严苛、金融/政企私有化 VPC 部署与开源高可控栈** | **`Langfuse (Self-Hosted ClickHouse)` + `Microsoft Presidio` + `Skyflow Privacy Vault`** | `OpenLIT + HashiCorp Vault` | 在 Agent 进程本地挂载轻量级 `Microsoft Presidio (ONNX)` + `Luhn` 校验器微秒级脱敏，将真实姓名/地址置换为 `Skyflow` 保格式多态令牌（`tok_pii_9f8a`），`ClickHouse` 高压缩列存将追踪成本压低 `85%`。 |
| **超大规模云原生 SRE 监控、微服务全链路 APM 与向量漂移诊断** | **`Arize Phoenix (OpenInference)` + `Datadog Observability Pipelines (SDS)`** | `Grafana Tempo + Loki` | `Datadog Sensitive Data Scanner (SDS)` 在边缘 Collector 层流式扫描并擦除 `PCI / PII / API Keys`，同时 `Arize Phoenix` 专注诊断电商检索与推荐 Embedding 分布漂移。 |
| **复杂 `LangGraph` 多智能体状态机调试与回归评测闭环** | **`LangSmith (Hybrid Self-Hosted Data Plane)` + `AWS Macie / KMS`** | `Braintrust + AWS KMS` | 采用混合云部署（Trace 数据不出企业自有 AWS VPC S3，仅元数据与评测聚合上云），结合 `AWS KMS` 信封加密（`Envelope Encryption`）实现一键合规遗忘。 |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（The Tough Questions）

### Q1：买家经常不按套路出牌，直接在对话框里发 16位信用卡号、CVV 或手机号。怎么从根源上保证任何一条流向 `Langfuse / Datadog / Azure Monitor` 的 OTel Span 里绝对不含明文卡号与密钥？
* **商业痛点与事后清洗失效**：
  很多团队以为“等日志写进 ElasticSearch / Log Analytics 后再跑定时脚本脱敏”就行。但在 `PCI-DSS v4.0 Req 3.3 / 3.4` 审计官眼中，**只要明文 `PAN` 或 `CVV/CVC` 离开内存落盘到任何未认证日志存储哪怕 1 毫秒，整个日志集群及其备份即刻被判定为泄露事故**，需全盘停机取证清洗！
* **架构师确定性解法（`In-Memory SpanProcessor Luhn/Regex + ONNX NER Vaulting` · `HTTP 451`）**：
  1. **进程内（`In-Process SpanProcessor`）导出前同步流式擦除**：在 Agent 运行时的 `OpenTelemetry SDK` 注册自定义 `BatchSpanProcessor` 拦截钩子（位于序列化发往网络之前）：
     - **第一层确定性毫秒级正则 + `Luhn` 模 10 校验**：在 `< 0.2ms` 内精准识别并物理抹除一切 `13–19位` 通过 `Luhn` 校验的银行卡号、`3–4位 CVV`、`SSN / 身份证号` 以及 `Authorization: Bearer / sk- / rk_` 密钥；
     - **第二层保格式隐私金库置换（`Format-Preserving Tokenization`）**：调用本地 `Presidio ONNX` 模型识别姓名、收货地址、邮箱，写入隔离的 `Skyflow / Purview Privacy Vault` 并替换为确定性伪令牌（如 `<PII_EMAIL_a83f>`），既让评测工程师能看懂上下文逻辑，又确保日志仓 **`0%` 明文 `PAN / PII` 落盘**（违规直接触发 `HTTP 451 RAW_PCI_PAN_CVV_OR_PII_EXPORTED_TO_OTEL_TRACE_SINK_BREACH`）。

### Q2：当一位欧洲买家发起 `GDPR Art. 17`“被遗忘权”删除请求时，我们的交易数据库、离线数仓 `Parquet` 分区、以及不可变 `WORM` 灾备磁带里全有他的历史记录。怎么在不破坏 7 年税务审计账本的前提下，在 50 毫秒内彻底抹掉他的个人身份？
* **商业痛点与不可变备份死结**：
  在分布式系统中，去重写过去 3 年每天生成的冷备份快照（`S3 Object Lock Governance/Compliance Mode`）在物理上是不可能的，且直接删掉数据库里的订单行会导致财务总账借贷不平、违反税法 `7 年` 留存规定。
* **架构师确定性解法（`PII/Ledger Structural Separation + Per-Subject KMS Envelope Crypto-Shredding` · `HTTP 422`）**：
  1. **账务字段与个人身份字段物理分离（`Ledger vs. Identity Split`）**：订单主表与税务账本仅存储匿名 `subject_uuid`、商品 `GTIN`、64位整数美分金额、税率与目的国邮编前缀（不含姓名、电话、门牌号），满足 `7 年` `IRS / VAT` 不可篡改审计；
  2. **按用户独立数据加密密钥（`Per-Subject DEK`）信封加密与一键加密粉碎（`Crypto-Shredding`）**：所有包含该用户 `PII` 的对话历史、收货地址与评测样本，均使用该用户专属的对称密钥 `DEK_subject_id`（`AES-256-GCM`）加密存储，而 `DEK_subject_id` 由托管在 `Azure Key Vault HSM / AWS KMS` 中的主密钥封装保管。当收到 `GDPR Art. 17` 删除指令并核验无未结清争议/法定冻结后，控制面仅需在 KMS 中**永久销毁 `DEK_subject_id`（耗时 `< 50ms`）**——瞬间，无论是生产库、ClickHouse 日志还是 3 年前的 `WORM` 冷备份磁带中的密文，全部永久蜕变为不可逆的随机白噪声，完美兼容 `GDPR` 与 `7年税法`！

### Q3：如果把每次 Agent 调用的完整 `RAG` 检索片段和工具 JSON 全量写进 Trace，日志费比 LLM Token 费还贵；但如果做 `1%` 随机采样，出了支付客诉又查不到日志。怎么兼顾全量排障与成本？
* **商业痛点与头部采样盲区**：
  传统的头部采样（`Head-Based Sampling`）在请求刚进来时就决定“采或不采”。一旦某笔占 `0.1%` 的高客单结账在最后一步调用 `Stripe / ERP` 时报了 `HTTP 500` 或触发了风控拦截，由于最初没命中 `1%` 采样，整条犯罪现场轨迹彻底丢失！
* **架构师确定性解法（`OTel Collector Tail-Based Sampling + RAG Chunk SHA-256 Reference Pointer` · `HTTP 403`）**：
  1. **基于业务结果的尾部采样（`Tail-Based Sampling`）**：在 `OpenTelemetry Collector` 层缓存同一 `trace_id` 的完整生命周期（`30秒窗口`），待请求结束时按确定性策略分流：
     - **`100%` 全量留存（高价值/异常流）**：凡涉及真实资金写操作（`Cart Checkout / AP2 Mandate / Payment / RMA Refund`）、状态码 `HTTP >= 400`、延迟超 `p99 (>3.5s)` 或触发安全护栏的 Trace，**`100%` 永久归档**；
     - **`2%` 抽样留存（高频只读流）**：占总量 `88%` 且正常返回的匿名商品问答与搜索浏览，仅按 `2%` 抽样写入热存，其余仅聚合为低成本 Prometheus 指标（`Metrics`）；
  2. **`RAG` 大文本指针化（`Content-Addressable Hash Reference`）**：严禁在每个 Span 里重复拷贝 `64KB` 商品知识库原文，仅记录 `chunk_id + sha256_content_hash`（`64 Bytes`），体积缩小 **`1,000x`**，将可观测性总成本直降 **`84%`**！

---

## 🧭 三、直观可视化图解（Visual Architecture & Flows）

### 3.1 商业智能体可观测性、隐私脱敏与合规遗忘底座选型决策树

```mermaid
flowchart TD
    A["🔍 企业建设商业智能体全链路可观测性 (OTel GenAI)<br/>与 PCI/GDPR 隐私合规底座"] --> B{"主力云生态、数据主权要求<br/>与核心观测场景?"}
    B -- "微软云企业栈 (Azure AI Foundry + Copilot Studio)<br/>需原生 Purview 合规与分级日志成本控制" --> C["✅ 选型一: Azure Monitor + Microsoft Purview + Key Vault<br/>DCR 入库前脱敏 + Basic Logs ($0.50/GB) + HSM 密钥粉碎"]
    B -- "严苛数据主权 / 金融政企私有化 VPC 部署<br/>需 100% 开源可控与保格式隐私金库" --> D["✅ 选型二: Langfuse (ClickHouse) + Presidio + Skyflow<br/>进程内 ONNX 微秒脱敏 + 列存高压缩比降本 85%"]
    B -- "超大规模云原生 SRE 与全栈微服务 APM<br/>需统一网关流式脱敏与向量漂移监控" --> E["✅ 选型三: Arize Phoenix + Datadog SDS Pipelines<br/>边缘 Collector 敏感数据扫描擦除 + OpenInference 诊断"]
    B -- "深度依赖 LangGraph 复杂状态机与评测集闭环<br/>需混合云数据不出自有 AWS VPC" --> F["✅ 选型四: LangSmith Hybrid + AWS Macie / KMS<br/>自有 S3 承载 Trace 载荷 + KMS 信封加密秒级遗忘"]

    style C fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style D fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style E fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style F fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 进程内 `PCI` 擦除、`OTel` 尾部采样与 `KMS` 加密粉碎端到端架构图

```mermaid
flowchart LR
    subgraph Runtime ["1. Agent 进程内内存脱敏层 (In-RAM)"]
        R1["Luhn 13-19位卡号 + CVV 擦除<br/>Bearer/API Key 零落盘 (HTTP 451)"]
        R2["Presidio ONNX + 隐私金库置换<br/>真实姓名/地址 -> tok_pii_9f8a"]
        R3["RAG 文本指针化压缩<br/>64KB 原文 -> 64B SHA-256 Hash"]
    end

    subgraph Collector ["2. OTel Collector 尾部采样与信封加密层"]
        C1["尾部采样器 (Tail Sampler · HTTP 403)<br/>100% 结账/报错 + 2% 正常浏览"]
        C2["Per-Subject 信封加密 (HTTP 422)<br/>使用用户专属 DEK_subject_id 加密"]
    end

    subgraph Storage ["3. 隔离存储与 GDPR 秒级粉碎执行层"]
        S1["HSM / KMS 密钥管理器<br/>RTBF 指令 -> 50ms 销毁 DEK_subject_id"]
        S2["7年不可篡改税务总账 (PostgreSQL)<br/>仅存匿名 UUID + 美分金额 + 税码"]
        S3["可观测与评测仓 (Langfuse / Monitor)<br/>0% PCI 污染 + 100% 密文可粉碎"]
    end

    R1 --> R2 --> R3 --> C1 --> C2
    C2 --> S1
    C2 --> S2
    C2 --> S3

    style Collector fill:#0f172a,stroke:#a855f7,color:#f8fafc
```

### 3.3 结账对话流式脱敏、尾部采样入库与 `GDPR Art. 17` 加密粉碎时序图

```mermaid
sequenceDiagram
    autonumber
    participant User as 买家 / 欧盟数据主体
    participant SDK as Agent 进程内 OTel Scrubber
    participant Vault as Skyflow / KMS 密钥与隐私金库
    participant Col as OTel Collector (尾部采样器)
    participant Sink as 审计账本 & Trace 存储 (WORM)

    User->>SDK: 1. 发送对话：“帮我下单，卡号 4532-0151-xxxx-8899，CVV 731，寄到柏林...”
    SDK->>SDK: 2. 内存级 Luhn 校验秒级抹除 PAN/CVV，RAG 文档转为 SHA-256 指针 (HTTP 451)
    SDK->>Vault: 3. 获取用户专属加密密钥 DEK_user_42 并将柏林地址置换为令牌 tok_addr_99
    SDK->>Col: 4. 导出已脱敏且经 DEK_user_42 信封加密的 OTel GenAI Span
    Col->>Col: 5. 尾部采样判定：含 Checkout 写操作 -> 100% 全量保留 (纯浏览则仅 2% 抽样, HTTP 403)
    Col->>Sink: 6. 写入 Trace 仓，同时税务账本仅记匿名 UUID 与含税美分金额 (HTTP 409)
    Note over User,Sink: 6个月后：用户行使 GDPR Art. 17 被遗忘权 (RTBF Request)
    User->>Vault: 7. 提交经过身份验证的 GDPR 删除请求
    Vault->>Vault: 8. 核验无未决拒付后，在 HSM 中永久销毁 DEK_user_42 (<50ms, HTTP 422)
    Vault-->>Sink: 9. 生产库与 WORM 冷备份中的历史 PII 密文瞬间永久不可解密，7年税务金额行完好保留！
```

---

## 📊 四、商业智能体可观测性（`OTel`）与隐私合规四大平台横向选型决策矩阵

| 评估维度 | `Azure Monitor` (`+ Microsoft Purview + Key Vault`) | `Langfuse` (`+ Microsoft Presidio + Skyflow`) | `Arize Phoenix` (`+ Datadog SDS Pipelines`) | `LangSmith Hybrid` (`+ AWS Macie / KMS`) |
|---|---|---|---|---|
| **核心适用客群与生态** | `Azure AI Foundry / Copilot Studio` 企业客户 | 开源自建、严苛数据主权与高性价比团队 | 云原生微服务 APM 与搜索推荐算法团队 | 重度使用 `LangGraph` 状态机与自动化评测团队 |
| **标准协议兼容性** | **原生遵循 `OTel GenAI Semantic Conventions`** | **原生 `OpenTelemetry` OTLP 接收与 `ClickHouse` 存储** | 基于 `OpenInference (OTel 扩展)` 标准 | 支持 `OTel` 导出与专属 SDK 双轨 |
| **边缘 `PCI / PII` 实时脱敏** | `DCR` KQL 流式转换 + `Purview SIT` 自动分类 | 进程内 `Presidio ONNX` + `Skyflow` 多态令牌化 | **`Datadog Observability Pipelines` 边缘流式擦除** | SDK 级匿名化回调 + `AWS Macie` 桶扫描 |
| **`GDPR` 加密粉碎与 `7年` 账本隔离** | `Azure Key Vault Managed HSM` 单用户密钥销毁 | `Skyflow Vault` 确定性记录销毁 + 外部 KMS | 依赖企业自建 KMS 信封加密层 | 支持 Hybrid 自有 VPC S3 桶按前缀/KMS 销毁 |
| **官方参考成本 (`official_list_price`)** | Analytics **`~$2.30/GB`**（`Basic Logs` 仅 **`~$0.50/GB`**） | 开源自托管免费；云版 **`$59–$199+/月`** | Datadog SDS **`~$0.30/GB`** 扫描费 + APM 费 | **`~$0.50 / 1,000 traces`**（短留存档 `$0.05/1k`） |

---

## 🧪 五、日志降本/合规免罚测算与 7-Card 基准测试报告（4:5 Portrait 标准映射）

> **数据来源与诚实性声明（Provenance Disclosure）**：
> - 各平台官方公开挂牌计费标准标注为 `official_list_price`；
> - 控制面拦截率与季度合规/FinOps 节省由 `lab/webiq_commerce_demo.py` 中的确定性算子 `evaluate_agent_observability_otel_1035th_svg_policy` 生成（默认季度明文 `PAN/CVV` 落盘触发 `PCI CDE` 污染整改、100% 全量导出 `64KB RAG` 导致日志云账单失控、以及 `GDPR Art. 17` 与 7年税法账本冲突罚款风险池 `$460,000`），明确标注 `provenance = "synthetic"`、`independently_reproduced = False`。

```chart
{
  "data": {
    "values": [
      { "scenario": "1. 100% 全量导出原始 Prompt + 明文 PAN/PII 落盘", "category": "季度 PCI 污染整改、日志账单爆炸与 GDPR 罚款风险 ($K)", "value": 460.0 },
      { "scenario": "2. 仅事后定时正则清洗 (无进程内 Luhn 擦除与尾部采样)", "category": "季度 PCI 污染整改、日志账单爆炸与 GDPR 罚款风险 ($K)", "value": 358.0 },
      { "scenario": "3. 内存 Luhn 擦除 + KMS 加密粉碎 + 尾部采样 (HTTP 409)", "category": "季度 PCI 污染整改、日志账单爆炸与 GDPR 罚款风险 ($K)", "value": 257.6 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "内存级 PCI 擦除 + KMS 加密粉碎 + 尾部采样每季净省 $202.4K (-44%)",
    "subtitle": "Quarterly PCI CDE Remediation, Log Ingestion Bloat & GDPR Fine Exposure ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 视觉报告标准映射（`EvaluateAgentObservabilityOtel1035thSvg`）

| 卡片编号 | 卡片标题（Headline-as-Finding） | 核心定量/架构结论 |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · AGENT OTEL, PCI & GDPR`)** | **进程内 Luhn/PII 擦除 + KMS 单用户密钥加密粉碎 + OTel 尾部采样将季度风险与日志成本压降 44%（净省 `$202,400`）** | 在 `$460,000` 季度风险池基准下，通过 `HTTP 422 / 403 / 451` 三级门禁将净成本锁定在 `$257,600`（`mandate_token = "agent_otel_1035th_optim_409"`）。 |
| **Card 2 (`2 / 7` · `SCENARIO: CHAT PAN LEAK & GDPR RTBF`)** | **在内存中微秒级剥离聊天框 16位卡号，并通过销毁 `DEK_user_42` 在 `<50ms` 内完成 WORM 备份遗忘** | 动作判定：`Confirm`（`HTTP 409`），实现 `0%` `PCI CDE` 污染、保留 7年税务金额行并削减 `84%` 日志体积。 |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 组确定性门禁全覆盖：基线 `200`、GDPR/税法死锁 `422`、全量日志账单爆炸 `403`、明文 PAN 落盘 `451`、最优 `409`** | 单元测试 `test_agent_observability_otel_1035th_svg_selection` 100% 通过，零外部网络请求。 |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **输入契约 `AgentObservabilityOtel1035thSvgPolicyInput` 与算子 `evaluate_agent_observability_otel_1035th_svg_policy`** | 严格按 `451 -> 403 -> 422 -> 409 -> 200` 优先级输出确定性 JSON 结果。 |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **负数风险池自动归零保护与多维故障并发时的最高红线（`451 > 403 > 422`）抢占测试** | 任何明文 `PAN/CVV` 逃逸至 OTel 导出器的行为即便开启尾部采样仍 100% 触发 `HTTP 451` 熔断。 |
| **Card 6 (`6 / 7` · `LATENCY`)** | **进程内 `Luhn` + 正则内存擦除耗时 `< 0.18ms`，KMS 单用户密钥销毁耗时 `< 50ms`** | 零阻塞主交易结账链路，彻底告别 TB 级冷备份重写。 |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: 全部生产级电商、金融支付与 B2B 采购 Agent；`⛔ Not for`: 无真实用户数据的纯离线沙箱** | 明确标注 `provenance: "synthetic"` 与 `independently_reproduced: False`。 |

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **【进程内导出前 `PAN / CVV / Key` 擦除 (`HTTP 451`)】** 是否已在 Agent 进程内 `OpenTelemetry SpanProcessor` 注册同步拦截器，在序列化发出网络前通过 `Luhn` 校验与 `ONNX NER` 物理剥离一切明文卡号、CVV、身份证号与 Bearer Token？
- [ ] **【`PII` 与税务账本分离 + `KMS` 加密粉碎 (`HTTP 422`)】** 是否已将个人身份信息（使用每用户独立 `DEK_subject_id` 信封加密）与 7年税务金额账本（仅含匿名 `UUID` 与美分金额）物理分离，确保 `GDPR Art. 17` 请求仅需销毁 `DEK_subject_id` 即可在 `WORM` 备份中生效？
- [ ] **【`OTel Collector` 尾部采样与 `RAG` 指针化 (`HTTP 403`)】** 是否已废除 `100%` 全量导出 `64KB RAG` 原文的做法，改为记录 `chunk_id + sha256_hash` 并执行尾部采样（`100%` 保留结账/支付/异常 Span，`2%` 抽样匿名浏览 Span）？
- [ ] **【评测集（`Golden Eval Dataset`）合成脱敏门禁】** 当把线上真实客诉 Trace 一键导入离线回归评测集时，是否强制校验所有属性已完成保格式伪令牌置换，严禁真实客户手机号或收货地址进入研发测试库？
- [ ] **【跨智能体 `W3C Trace Context` 与 `AP2 Mandate ID` 双向注入】** 分布式追踪 `traceparent` 是否已与支付授权令牌 `ap2_mandate_id`、ERP 幂等键 `idempotency_key` 双向绑定，确保任何一笔财务差错可在 `3秒` 内还原完整工具调用树？
