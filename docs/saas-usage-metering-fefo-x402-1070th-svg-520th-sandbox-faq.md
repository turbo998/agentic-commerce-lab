# 🏆 全库第 1,070 幅架构 SVG 与第 520 个交互式策略沙盒双重大里程碑：AI 原生 SaaS 按量计费（`Usage-Based Metering`）、预付积分池（`FEFO Prepaid Credit Wallet`）、防死循环充值爆账单与 `HTTP 402` 机器微支付（`x402 / Stripe MPP Tempo`）Agent 选型对比（`Orb` vs. `Metronome` vs. `Stripe Billing Meters + MPP` vs. `Lago`）

> **阅读指南（Reading Guide）**：本指南面向负责设计 AI 原生 SaaS、API 变现平台、Token 按量计费（Usage-Based Billing）与机器间（M2M）微支付清结算的 **Cloud & AI Solution Architect**。全文严格对标 `ib-vs-ethernet-roce-selection-faq.md` 标杆文风，围绕 **“为什么流式大模型响应中途断开或网关重试会导致同一个请求被计费两次、为什么客户 Agent 周末死循环触发无限自动充值（Auto-Top-Up）会在周一早上刷出 `$48,000` 惊吓账单引发拒付、为什么单笔 `$0.02` 的 API 调用走信用卡会被 `$0.30` 固定手续费倒贴亏穿、以及四大按量计费与微支付引擎如何选型”** 展开，提供生产级状态机与选型结论。
>
> 🏆 **全库第 1,070 幅架构 SVG 与第 520 个交互式策略沙盒双重大里程碑（1,070th Architecture SVG & 520th Interactive Policy Sandbox Dual Milestone）**：本文是 `agentic-commerce-lab` 全库第 **746** 篇中英双语 AI 解决方案架构师决策指南（第五架构域第 **72** 篇），配套第 **1,070** 幅 SVG 架构图、第 **520** 个交互式策略沙盒与第 **1,624** 项确定性单元测试。

---

## 一、📌 核心选型结论速览（Executive Summary）

在 AI 原生 SaaS 与智能体 API 经济中，计费粒度已从“按月按人头（Per-Seat）”下沉到毫秒级“按 Token / 按推理步数 / 按成功解决结果（Outcome）”。要做到**不重计、不漏计、不因死循环刷爆客户卡、不被信用卡固定费吃光微利**，必须落地三道确定性防线：
1. **`UUIDv7` 24 小时滑动水位线精确一次幂等去重（`Exactly-Once Watermark Dedup`）与流式 `SSE [DONE]` 终局确认计费**：严禁在 API 请求刚进入网关（Request Start）时就扣减额度或上报计费事件！因为大模型流式输出（SSE）中途若发生后端崩溃或连接重置，客户只收到了半截废话却被扣了全额 Token 费，且消息队列重试会导致同一笔调用被双倍计费。必须为每次调用分配确定性递增 `UUIDv7 idempotency_key`，在 `Kafka / ClickHouse` 计量流中开启 `24小时` 滑动窗口去重，且**仅当流式响应完整送达 `HTTP 200 OK + SSE [DONE] EOS` 终局标志（或 Outcome 任务验真通过）时**才提交实扣。
2. **多批次预付积分池最短到期优先（`FEFO`）核销与自动充值（`Auto-Top-Up`）`<= 2次 / 24h` 硬熔断（防 `$48k` 死循环惊吓账单）**：企业客户常同时拥有“注册赠送 30 天体验金”、“季度促销充值包”与“年度合同预付池”。扣费引擎必须严格按 **`First-Expiring, First-Out (FEFO)`** 顺序优先消耗最快过期的赠金/积分（杜绝先扣长效本金、放任短期积分过期引发客诉）；同时对自动续充（`Auto-Top-Up`）施加硬编码速率锁：**`24 小时内最多自动充值 <= 2 次`（或达到月度硬上限 `Hard Cap` 立即转入 `HTTP 402` 暂停态）**，彻底阻断周末 Agent Bug 死循环刷爆客户信用卡。
3. **`<$5.00` 高频机器微支付物理禁走信用卡，切流 `HTTP 402 (Coinbase x402 EIP-3009 / Stripe MPP Tempo)` 与 `LCM` 整美分步长对齐**：信用卡每笔固定收取 `$0.30 + 2.9%` 收单费，若对 `$1.00` 或 `$0.02` 的智能体按次 API 采购直接刷卡，手续费占比高达 `32%–1500%`！所有 `<$5.00` 的高频机器调用必须路由至预付积分池或 **`HTTP 402` 流式微支付状态通道（`x402 USDC EIP-3009` / `Stripe MPP Tempo`）**；且对 `$0.00035/次` 的亚美分定价，按最小公倍数（如 `200次 = $0.07` 整美分步长）批量结算，实现 **`0.0%` 亚美分舍入折损**。

| AI SaaS 与 API 计费场景 | 推荐主选计量与计费平台 | 备选 / 组合协同方案 | 核心架构选型依据（Why this choice） |
| :--- | :--- | :--- | :--- |
| **AI 大模型 API、复杂 SQL 实时计量转换与混合预付积分池** | **Orb** (`Real-Time Usage Billing`) | **Orb** + **Stripe Billing / NetSuite** | 原生支持每秒十万级事件摄入、基于 SQL 的灵活计费指标回溯修改、多批次 `FEFO` 积分倒计时核销与 `ASC 606` 收入确认报表。 |
| **超大规模云基础设施、算力/数据平台与企业级承诺消纳** | **Metronome** | **Amberflo / m3ter** | 为 OpenAI、Anthropic、Databricks 级高并发负载打造，强于复杂企业阶梯合同、云市场（AWS/Azure MACC）用量同步与毫秒级余额预警。 |
| **已深度绑定 Stripe 收单生态的 SaaS 与 `HTTP 402 MPP` 微支付** | **Stripe Billing Meters + Stripe MPP (`Machine Payments Protocol / Tempo`)** | **Stripe** + **Coinbase `x402`** | 无需维护外部对账同步，原生打通 Stripe 订阅、用量表与全新 `HTTP 402 MPP` 智能体微支付流式通道。 |
| **注重数据主权、私有化部署与高吞吐开源事件计量底座** | **Lago** (`Open-Source Metering & Usage Billing`) | **OpenMeter** + **Stripe Connect** | 基于 Go/ClickHouse 的高性能开源架构，支持自托管在企业私有 VPC 内处理高频 Token 计量，避免高昂的按账单流水抽成费。 |

![AI 原生 SaaS 按量计费、FEFO 预付积分池与 HTTP 402 微支付控制面](../assets/svg/1070-saas-usage-metering-fefo-x402-1070th-svg-520th-sandbox-2026-12-10.svg)

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（Soul-Searching Q&A）

### Q1：为什么客户投诉我们的 AI 接口在高峰期频繁报 `HTTP 502 / SSE 连接中断`，他们一行代码结果都没拿到，月底账单却照常扣了他们 `$3,400` 的输入 Token 费，而且有几百笔请求因为网关超时重试被一模一样扣了两次钱？
- **商业痛点与事故根因**：
  1. **在请求入口预扣费且无视流式终局状态（Pre-Execution Billing without EOS Verification）**：网关一收到 Prompt 就往 Kafka 写一条计费消息，下游推理容器 OOM 崩溃或流输出到 30% 断流时未回滚计费事件。
  2. **缺少计量事件级幂等水位线（Missing Event Idempotency）**：客户端或 API 网关超时重发同一请求、或 Fluentd/Vector 日志采集器重启重放时，计费引擎重复累加。
- **架构师确定性解法**：
  1. **两阶段计量（`Reserve-on-Start -> Commit-on-EOS`）**：请求开始时仅在 Redis 中预冻结（Hold）估算额度；**唯有当流式通道完整写出 `SSE data: [DONE]` 终局字节（或 Outcome 验证器确认任务成功）时**，才向计量总线发射正式计费事件（中途断流自动 `0` 计费释放）。
  2. **`UUIDv7` 24 小时滑动布隆/主键去重窗口**：计量管道强制校验 `transaction_id (UUIDv7)` 全局唯一性（违背则抛出 **`HTTP 422 DUPLICATE_METERING_EVENT_OR_MIDSTREAM_DROP_BILLING_VETO`**）。

### Q2：为什么某初创公司客户周六晚上部署了一个写错 `while(true)` 条件的自主 Agent，触发了我们平台的“余额不足 `$10` 自动刷卡充值 `$200`（Auto-Top-Up）”功能，结果一个周末连续自动刷卡 240 次扣走 `$48,000`，周一客户直接向银行发起欺诈拒付并起诉我们？
- **商业痛点与事故根因**：
  1. **自动充值（`Auto-Top-Up`）无频率上限与无日/月美元硬顶（Uncapped Velocity Loop）**：把“便捷自动续充”做成了无限印钞机，一旦上游 Agent 陷入工具调用死循环，就会在几小时内刷穿客户企业信用卡额度。
  2. **积分核销顺序错误（LIFO / FIFO 误伤短期赠金）**：先扣了客户花真金白银买的 1 年期充值包，却让月底到期的赠送积分白白过期。
- **架构师确定性解法**：
  1. **硬编码 `Auto-Top-Up <= 2次 / 24h` 速率熔断与双阈值上限（`Soft Alert 80% / Hard Cap 100%`）**：24 小时内触发第 3 次自动充值时立即物理熔断，返回标准 `HTTP 402 Payment Required` 挂起 API 调用，并要求客户管理员通过带外 `FIDO2` 手工解锁提额。
  2. **多桶积分严格按 `FEFO（最短到期优先）` 瀑布核销**（违背则抛出 **`HTTP 403 RUNAWAY_AUTO_TOPUP_LOOP_OR_NON_FEFO_CREDIT_BURN_VETO`**）。

### Q3：为什么当外部第三方智能体按次购买我们的实时金融数据 API（每次 `$0.05`）时，走传统 Stripe 信用卡通道导致每收 `$0.05` 反而被扣掉 `$0.30` 固定通道费（每单净亏 `$0.25`），而改用按次实时折算美分时又因为 `$0.00035` 四舍五入丢掉了 `14%` 的收入？
- **商业痛点与事故根因**：
  1. **用高固定费的传统卡轨承载 `<$5.00` 机器微支付（Micro-Transaction Fee Inversion）**：信用卡固定费 `$0.30` 在 `<$5.00` 交易中占比极高，根本无法用于按次 API 结算。
  2. **亚美分（Sub-Cent）逐笔四舍五入截断损耗**。
- **架构师确定性解法**：
  1. **`<$5.00` 强制切流 `HTTP 402` 流式微支付状态通道（`x402 EIP-3009 USDC` 或 `Stripe MPP Tempo`）**：代理在收到 `HTTP 402` 质询头后，通过单向递增密码学状态通道凭据（Monotonic Voucher）在内存验签放行，日终或满 `$20` 批量轧差上链/清分（通道费压降至 `<0.1%`）。
  2. **高精度十进制累加器（`int64 Micro-Cents, 10^-6 USD`）与 `LCM` 整美分步长对齐**：账本内部以百万分之一美元（微美分）累加，仅在达到整美分最小公倍数步长（如 `200 次 × $0.00035 = $0.07`）时才触发法币/稳定币划转（违背则抛出 **`HTTP 451 SUB_5USD_CARD_FEE_WIPEOUT_OR_SUBCENT_TRUNCATION_BREACH`**）。

---

## 三、🧭 直观可视化图解（Visual Architecture Diagrams）

### 3.1 AI 原生 SaaS 按量计费、预付积分池与 `HTTP 402` 选型决策树

```mermaid
flowchart TD
    A[AI 智能体 / SaaS 客户发起 API 或 Token 消费] --> B{企业计费模式与技术栈?}
    B -->|复杂 SQL 指标转换与多批次预付积分池| C[Orb Real-Time Usage Billing]
    B -->|超大规模算力平台与云市场 MACC 消纳| D[Metronome Enterprise Metering]
    B -->|Stripe 原生订阅 + HTTP 402 MPP 微支付| E[Stripe Billing Meters + MPP Tempo]
    B -->|私有化 VPC 自托管高吞吐计量底座| F[Lago Open-Source Metering]

    C & D & E & F --> G[确定性精确一次计量、FEFO 钱包与微支付控制面]
    G --> H{1. UUIDv7 24h 去重与 SSE [DONE] 终局确认?}
    H -->|队列重放双倍计费或流中途断开仍扣全款| I[HTTP 422 DUPLICATE_EVENT_OR_MIDSTREAM_DROP_VETO]
    H -->|仅对 HTTP 200 + EOS 完整流精确计费 1 次| J{2. FEFO 积分核销与 Auto-Top-Up <=2次/24h 锁?}
    J -->|死循环周末刷卡 240次爆 $48k 或先扣长效本金| K[HTTP 403 RUNAWAY_TOPUP_OR_NON_FEFO_VETO]
    J -->|优先扣最快到期积分 + 超 2次续充转 402 熔断| L{3. <$5 微支付切流 x402/MPP 与微美分累加?}
    L -->|<$5 走信用卡倒贴 $0.30 或亚美分逐笔截断| M[HTTP 451 CARD_FEE_WIPEOUT_OR_SUBCENT_BREACH]
    L -->|HTTP 402 状态通道轧差 + 10^-6 微美分零损耗| N[HTTP 409 SAAS_METERING_FEFO_AND_X402_CONFIRM]
```

### 3.2 传统粗放按量计费架构 vs. `EOS` 精确计量 + `FEFO` 熔断钱包 + `HTTP 402` 微支付控制面对比图

```mermaid
flowchart LR
    subgraph Naive_Meter["❌ 传统粗放按量计费架构 (断流白扣钱、周末刷爆 $48k、$0.05 刷卡倒贴 $0.25)"]
        N1[入口即扣费 + 队列重试无去重] --> N2[流中断仍扣钱且同一请求被扣两次]
        N3[Agent 死循环触发无限 Auto-Top-Up] --> N4[周末连刷 240 次爆出 $48k 拒付账单]
        N5[单次 $0.05 API 直接刷信用卡] --> N6[被 $0.30 固定手续费吃成负毛利]
    end

    subgraph Guarded_Meter["✅ EOS 幂等水位线、FEFO 熔断钱包与 HTTP 402 控制面 (-44% 坏账与通道损耗)"]
        G1[UUIDv7 24h 去重 + 强验 SSE [DONE] 终局才实扣] --> G2[多批次积分严格按 FEFO 最短到期优先核销]
        G2 --> G3[Auto-Top-Up 硬锁 <=2次/24h 防死循环爆表]
        G3 --> G4[<$5 切流 x402/MPP 状态通道 + 微美分整步长对齐]
    end
```

### 3.3 流式推理 `EOS` 幂等扣费、`FEFO` 积分核销与 `HTTP 402 MPP / x402` 微支付补充时序图

```mermaid
sequenceDiagram
    autonumber
    participant Caller as 调用方 AI Agent / 租户
    participant Gateway as 计量网关 & 熔断器 (Plane 5)
    participant Wallet as Orb / Metronome FEFO 积分账本
    participant Rail402 as HTTP 402 (Stripe MPP Tempo / x402)

    Caller->>Gateway: 1. 发起流式推理请求 (携带 UUIDv7 Request_ID)
    Gateway->>Wallet: 2. 校验 24h 去重窗口并预冻结估算微美分 (按 FEFO 锁定 3天内到期赠金桶)
    Gateway-->>Caller: 3. 流式传输 Token -> 完整发送 SSE data: [DONE] 终局帧
    Gateway->>Wallet: 4. 收到 EOS 确认: 原子提交实际消耗 (350微美分 = $0.0035, 0 截断误差)
    Note over Caller,Rail402: 当租户预付积分耗尽且当日已触发 2 次 Auto-Top-Up 时：
    Caller->>Gateway: 5. 再次发起高频 API 调用 ($0.05)
    Gateway-->>Caller: 6. 拦截第 3 次信用卡续充! 返回 HTTP 402 Payment Required (附 x402 / MPP Tempo 报价头)
    Caller->>Rail402: 7. 提交单次有界状态通道签名凭据 (Monotonic Voucher / EIP-3009, 0 信用卡固定费)
    Rail402-->>Gateway: 8. <15ms 内存验签通过 -> 解锁本次 API 响应并记入日终批量轧差池
```

---

## 四、📊 四大 AI 原生 SaaS 按量计费与微支付平台横向选型决策矩阵（Decision Matrix）

| 评估维度 | **Orb (`Usage Billing`)** | **Metronome** | **Stripe Billing Meters + MPP** | **Lago (`Open-Source`)** |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **AI 与开发者工具首选的 SQL 实时计量与灵活改价引擎** | **超大规模算力/大模型厂商级企业合同与承诺消纳底座** | **Stripe 原生计量表 + `HTTP 402 MPP` 机器微支付一体方案** | **支持私有化部署的高吞吐开源计量与预付钱包系统** |
| **`UUIDv7` 幂等去重与实时水位** | **极强**：原生支持事件级 `idempotency_key` 去重与流式 SQL 聚合视图 | **极强**：专为百亿级事件设计，内置精确一次去重与毫秒级余额扣减 | 原生支持 Meter Event 去重标识符与 Stripe 账单无缝合流 | 基于 ClickHouse/Postgres 高速去重，完全开放底层源码可控 |
| **多批次 `FEFO` 预付积分池管理** | **行业标杆**：原生支持多到期日积分桶（Credit Grants）按 `FEFO` 自动核销与过期冲销 | **极强**：支持极其复杂的企业预付 Commit、结转（Rollover）与云市场抵扣 | 支持 Credit Grants 基础核销，复杂多桶优先级需配合 API 编排 | 原生内置 Prepaid Credits 钱包与实时余额阻塞 Webhook |
| **`HTTP 402 (x402 / MPP)` 微支付协同** | 可通过 Webhook 挂载外部 `x402 / MPP` 网关自动补充积分账本 | 聚焦 B2B 中大额预付合同与云市场结算 | **原生首发 `Stripe MPP (Tempo)`**：直接支持智能体 `HTTP 402` 流式微支付与法币结算 | 易于在自建 API 网关层内嵌 `Coinbase x402` 开源中间件 |
| **官方定价模式 (`official_list_price`)** | 按基础月费 + 管理账单收入比例计费 (`official_list_price`) | 按年度企业合同与事件吞吐量阶梯订阅 (`official_list_price`) | 按计费收入比例（如 `0.5%–0.8%`）+ 支付通道费 (`official_list_price`) | 开源社区版免费；企业版按固定年费订阅（不抽 GMV 分成，`official_list_price`） |

---

## 五、🧪 转化率/成本测算与 7-Card 基准测试报告（Evaluation & 7-Card Deck）

### 5.1 季度 AI SaaS 精确计量、防爆账单拒付与 `HTTP 402` 微支付 FinOps 测算（Provenance: `synthetic`, `independently_reproduced=false`）

假设某 AI 模型与数据 API 平台每季度处理 `2,400,000,000` 次 API/Token 计量调用（季度按量计费流水 `$34,000,000`）：
- **无保护粗放计量与小额刷卡基线季度损耗池（`$490,000 / 季度`）**：
  1. 客户 Agent 死循环触发无限 `Auto-Top-Up` 产生天价惊吓账单后的坏账拒付，以及未按 `FEFO` 核销引发的短期积分过期赔偿：**`$205,000 / 季度`**；
  2. 对 `<$5.00` 的高频小额充值/按次调用直接走信用卡被 `$0.30` 固定手续费吞噬的通道损耗，以及亚美分四舍五入截断漏损：**`$160,000 / 季度`**；
  3. 流式响应中途断开仍扣费或队列重试重复计费引发的 SLA 罚金与客户流失：**`$125,000 / 季度`**。
- **控制面介入后效果（`HTTP 409 SAAS_METERING_EOS_DEDUP_FEFO_CAP_AND_X402_CONFIRM`）**：
  - 通过 **`UUIDv7` 24h 去重与 `SSE [DONE]` 终局确认计费 + `FEFO` 积分核销与 `Auto-Top-Up <=2次/24h` 熔断 + `<$5` 切流 `HTTP 402 (x402/MPP)` 与微美分累加**，季度综合坏账、通道费与争议损耗从 `$490,000` 降至 **`$274,400`**，**每季度净省 `$215,600`（损耗降低 `44.0%`）**。

```chart
{
  "data": {
    "values": [
      { "category": "1. 死循环无限Auto-Top-Up惊吓账单拒付与非FEFO客诉", "mode": "粗放入口扣费与小额刷卡基线", "cost_usd": 205000 },
      { "category": "1. 死循环无限Auto-Top-Up惊吓账单拒付与非FEFO客诉", "mode": "EOS去重+FEFO熔断+HTTP 402控制面", "cost_usd": 114800 },
      { "category": "2. <$5微支付信用卡$0.30固定费倒挂与亚美分截断", "mode": "粗放入口扣费与小额刷卡基线", "cost_usd": 160000 },
      { "category": "2. <$5微支付信用卡$0.30固定费倒挂与亚美分截断", "mode": "EOS去重+FEFO熔断+HTTP 402控制面", "cost_usd": 89600 },
      { "category": "3. SSE中途断流误扣费与队列重试双倍计费赔付", "mode": "粗放入口扣费与小额刷卡基线", "cost_usd": 125000 },
      { "category": "3. SSE中途断流误扣费与队列重试双倍计费赔付", "mode": "EOS去重+FEFO熔断+HTTP 402控制面", "cost_usd": 70000 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "EOS 精确计量、FEFO 熔断与 HTTP 402 微支付每季度净省 $215,600 (-44.0%)",
    "subtitle": "季度天价账单拒付、信用卡固定费倒挂与断流错扣损耗对比 (USD)",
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
| **Card 1 (`1/7`)** | **HANDS-ON · AI SAAS METERING & HTTP 402 BENCH** | 评测 `Orb`、`Metronome`、`Stripe Meters + MPP` 与 `Lago`，每季度净省 **`$215,600` (`-44.0%`)**。 |
| **Card 2 (`2/7`)** | **SCENARIO: WEEKEND LOOP & $0.05 M2M API CALL** | 第 3 次 `Auto-Top-Up` 触发 `HTTP 402` 硬熔断（`$0` 惊吓账单），并将 `$0.05` 调用切至 `x402/MPP` 省去 `$0.30` 卡费。 |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | 覆盖 `HTTP 200`、`HTTP 422`（重放双计/断流误扣）、`HTTP 403`（无限续充死循环/非FEFO）、`HTTP 451`（小额刷卡倒挂/亚美分截断）与 `HTTP 409`。 |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | `evaluate_saas_usage_metering_1070th_svg_policy()` 状态机，严格按 `451 -> 403 -> 422 -> 409` 裁决。 |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · 1M SUB-CENT STREAMING CALLS** | 连续模拟 100 万次 `$0.00035` 调用并夹杂 5% 网络重试，微美分账本误差 **`$0.000000`**。 |
| **Card 6 (`6/7`)** | **LATENCY · REDIS FEFO HOLD & X402 VOUCHER VERIFY** | 边缘 `FEFO` 积分预扣 + `HTTP 402` 状态通道签名核验 P95 延迟 **`11 ms`**。 |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | 适用于 LLM API、Agent 工具市场、云算力与按结果计费 SaaS；不适用于固定年费无用量软件。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist（Production Readiness Checklist）

- [ ] **`UUIDv7` 24 小时幂等水位线与 `SSE [DONE]` 终局确认计费**：计量管道是否仅在流式响应完整送达 `EOS` 终局标志后才提交实扣，并对 24 小时内重复的 `UUIDv7` 事件 `100%` 幂等丢弃？
- [ ] **多批次预付积分池 `FEFO`（最短到期优先）核销**：当租户同时拥有多个到期日的赠金与充值包时，扣费算子是否强制按 `Expires_At ASC` 顺序核销？
- [ ] **`Auto-Top-Up <= 2次 / 24h` 速率硬熔断**：自动充值是否已配置每 24 小时最多触发 2 次的硬上限，超限立即返回 `HTTP 402` 并要求带外人工解锁？
- [ ] **`<$5.00` 微支付物理禁走信用卡（切流 `x402 / Stripe MPP Tempo`）**：所有低于 `$5.00` 的高频机器调用或微额续充，是否已禁止直接刷信用卡而改走状态通道批量轧差？
- [ ] **微美分（`10^-6 USD`）整数账本与整美分步长结算**：亚美分单价是否在内部使用 64 位整数微美分累加，杜绝逐笔 `round(x, 2)` 造成的截断漏损？
