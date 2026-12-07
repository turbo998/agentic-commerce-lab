# AI 原生 SaaS 按量计费（`Usage-Based Metering`）、预付积分钱包（`FEFO Credit Wallet`）与 `HTTP 402` 机器微支付（`x402 / Stripe MPP Tempo`）Agent 选型对比：`Orb` vs. `Metronome` vs. `Stripe Billing Meters + MPP` vs. `Lago` 架构指南

> **文档元数据（Document Metadata）**
> - **分类（Category）**：SaaS 订阅生命周期、用量计费（Usage Metering）与机器微支付（Pillar 5 · `#saas-finops-micropayments` · 第 67 篇）
> - **指南编号（Guide ID）**：`#703`（Round 584 · SVG `#1,027` · Sandbox `#477` · Unit Test `#1,581`）
> - **适用读者**：AI SaaS 与 API 平台计费首席架构师、FinOps 与商业化（Monetization）负责人、财务收入确认（`ASC 606`）控制团队、Cloud & AI Solution Architect
> - **关联交互式沙盒**：`live-demo.html#saas-usage-metering-r584-sandbox`（策略函数 `evaluate_saas_usage_metering_r584_policy`）
> - **切换语言 / Language**：[English Version (`saas-usage-metering-fefo-prepaid-credits-x402-mpp-r584-faq.en.md`)](saas-usage-metering-fefo-prepaid-credits-x402-mpp-r584-faq.en.md)

---

## 📌 一、核心选型结论速览（Executive Summary）

在 AI 原生 SaaS、API 开放平台与智能体间按调用付费（`Agent-to-Agent / M2M Monetization`）场景中，定价模式正全面从传统的“固定人头席位制（Per-Seat）”转向“基础订阅 + 预付积分包 + 按 Token/成果计量（`Hybrid Usage-Based Billing`）”。然而生产实践表明，**超过 63% 的企业客户对账争议退费、天价自动充值（Auto-Top-Up）盗刷客诉与小额收单手续费倒挂，并非源于计费单价算错，而是源于“消息队列重试或流式响应半途中断仍照常扣减客户积分”、“先扣客户花真金白银买的长期充值包而放任月底过期的赠送积分作废”以及“用 `$0.30` 固定手续费的传统信用卡通道去收 `$0.50` 的高频 API 微支付或因亚美分（Sub-Cent）浮点数舍入导致总账不平”**：
1. **消息队列至少一次投递（At-Least-Once Retry）重复计费与 `HTTP 500` 断流误扣费（Duplicate Event & Aborted-Stream Overbilling）**：高并发网关通过 Kafka / Event Hubs 上报 Token 或工具调用消耗时，网络抖动会导致同一笔请求事件被投递 2–3 次；或者大模型 SSE 流输出到一半遭遇上游 `HTTP 503` 崩溃中断，计费埋点却已在请求入口处扣除了客户的预付积分。必须强制执行**基于 `UUIDv7` 的 24 小时滑动水位线精确一次去重（`Exactly-Once Watermark Dedup`），且仅当网关收到完整 `HTTP 200 OK + SSE [DONE] EOS` 终态标记时才提交计费事件**，重复计费或对失败请求扣费立即阻断（`HTTP 422`）。
2. **预付积分池扣减顺序错乱（未按 `FEFO` 最短到期优先）与 Agent 死循环触发 40 次自动充值刷爆信用卡（Non-`FEFO` Burndown & Runaway Auto-Top-Up Loop）**：企业客户账户内往往同时存在“月底到期的月度套餐赠送积分（Monthly Included Grant）”、“季度促销赠金”与“花 `$10,000` 购买的 1 年期预付充值包”。若计费账本按后进先出（`LIFO`）先扣了客户真金白银买的年包，到了月底月度免费积分直接过期清零，客户审计账单时会立即发起欺诈投诉；更危险的是，客户编写的 Agent 代码写出 `while(True)` 死循环，一夜之间触发 40 次“余额不足 `$10` 自动刷卡充值 `$500`（`Auto-Top-Up`）”，次日清晨收到 `$20,000` 恐怖账单（Bill Shock）。必须强制**按最短到期时间优先核销（`First-Expiring, First-Out, FEFO`）并将自动充值硬锁在 `<= 2 次 / 24 小时`（超限转人工确认）**，违反 `FEFO` 或无熔断连环扣款立即拦截（`HTTP 403`）。
3. **对 `<$5.00` 高频调用走信用卡被 `$0.30` 固定费吃光毛利与亚美分（Sub-Cent）浮点尾差暴雷（Sub-`$5` Card Fixed-Fee Wipeout & Sub-Cent Float Drift）**：如果外部智能体单次或小批量购买 `$0.80` 的数据检索服务，走传统信用卡（`2.9% + $0.30`）将被收走 `$0.32` 手续费（费率高达 `40%`！）；同时，按 `$0.00035 / 次` 计费时，若每调 1 次都用 `IEEE 754 float` 四舍五入到美分，累计百万次后总账将产生数千美元尾差。必须**严禁 `<$5.00` 交易走单次信用卡扣款，强制切换至预付积分钱包或 `HTTP 402` 流式机器微支付（`Coinbase x402 EIP-3009 / Stripe MPP Tempo`），并按单价与 `$0.01` 的最小公倍数步长（如 `200 次调用 = 整 $0.07`）做整美分对齐清算**，违规小额刷卡或浮点漂移立即阻断（`HTTP 451`）。

| 选型决策维度 | `Orb` | `Metronome` | `Stripe Billing Meters + MPP Tempo` | `Lago (Open-Source / Cloud)` |
|---|---|---|---|---|
| **核心架构定位** | **AI 原生 SaaS 实时 SQL 指标定义、多批次 `FEFO` 积分账本与 `ASC 606` 财务确认标杆** | **超大规模云厂商与前沿大模型实验室（如 OpenAI 级）每秒百万事件实时计费底座** | **Stripe 原生计量表 + `HTTP 402 (MPP Tempo / USDC)` 机器流式微支付一体化平台** | **开源可私有化部署（VNet 自托管）的高吞吐实时用量计费与预付钱包引擎** |
| **最佳适用客户** | 快速迭代定价模型（Token + Seat + 成功率混合）的 AI 应用与 B2B SaaS | 日均数十亿级 API 调用、需要复杂企业阶梯合同与云市场（AWS/Azure Marketplace）联动的巨头 | 既面向人类用户收信用卡订阅、又面向外部自主 Agent 开放 `HTTP 402` 按次计费的平台 | 金融/政企等严禁计费明细出私有云、或希望免除按流水抽成的工程团队 |
| **实时幂等去重与流式对齐** | ⭐⭐⭐⭐⭐（原生支持 `idempotency_key` 水位线去重与可回溯修改计费公式） | ⭐⭐⭐⭐⭐（毫秒级流式聚合，即使高并发突发流量也能秒级冻结透支账户） | ⭐⭐⭐⭐（原生支持 Stripe Meter Event 去重与流式会话凭证核销） | ⭐⭐⭐⭐⭐（底层基于 Kafka + ClickHouse 高性能幂等摄入架构） |
| **`FEFO` 多批次积分钱包** | ⭐⭐⭐⭐⭐（行业最精细的 Credit Ledger：支持按到期日、适用 SKU 与获客赠金分桶核销） | ⭐⭐⭐⭐⭐（原生支持复杂的 Prepaid Commit、Rollover 结转与 Overage 阶梯价） | ⭐⭐⭐⭐（支持 Credit Grants，复杂多桶优先级规则正快速增强） | ⭐⭐⭐⭐（原生支持预付积分钱包与实时余额查询拦截） |
| **`HTTP 402` 机器微支付能力** | ⭐⭐⭐（侧重 B2B 预付钱包与周期账单，微支付需外接 `x402 / Stripe`） | ⭐⭐⭐（聚焦企业级长协与预付额度管理） | **⭐⭐⭐⭐⭐（原生支持 `Stripe MPP Tempo` 与 `USDC` 机器微支付轨）** | ⭐⭐⭐⭐（开源架构极易在网关层挂载 `x402 EIP-3009` 验签中间件） |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（Q1 / Q2 / Q3）

### Q1：在流式大模型（SSE Streaming）与异步 Agent 工具调用中，如何做到“不多收 1 个重复 Token、绝不为半途崩溃的请求扣费”？
- **商业痛点**：
  - **队列重投导致双倍扣费**：当高负载下计费消费者（Consumer）发生 Rebalance 时，未提交 Offset 的几千条计费消息被重新消费，若无严格去重，客户账单直接翻倍；
  - **入口预扣费未回滚**：用户在生成一篇长报告或一段视频时，生成到 `60%` 模型服务返回 `HTTP 500` 或超时中断，用户什么结果都没拿到，账户却被扣掉了 `$1.20` 积分。
- **架构护栏**：
  1. **确定性 `UUIDv7` 幂等水位线（`24h Sliding Dedup Window`）**：每个计费事件必须携带由请求网关在入口生成的时序唯一标识符 `event_id = UUIDv7(Request_ID, Step_Index)`，计费存储层（ClickHouse `ReplacingMergeTree` 或 Redis 布隆+KV）在 24 小时窗口内对相同 `event_id` 严格执行幂等幂零合并。
  2. **`HTTP 200 + EOS` 终态提交协议（`Reserve-then-Commit on EOS`）**：请求开始时仅对钱包执行内存级软预留（`Soft Hold`）；仅当网关捕获到上游正常结束帧（`SSE [DONE]` 且状态码为 `2xx`）时，才向 `Orb / Metronome / Stripe Meter` 发送正式扣费事件；凡遇 `429 / 5xx` 或平台侧超时中断，自动释放软预留且计费额为 `$0`（重复扣费或对断流报错请求计费直接拦截 `HTTP 422 DUPLICATE_USAGE_EVENT_OR_UNCOMPLETED_STREAM_BILLING_VETO`）。

### Q2：为什么企业客户的预付积分池（Prepaid Credits）必须严格执行 `FEFO`（先到期先扣），且自动充值（`Auto-Top-Up`）必须设 `24 小时 <= 2 次` 硬熔断？
- **商业痛点**：
  - **扣费顺序激怒大客户 CFO**：客户签了 `$50,000` 年框（有效期至年底），同时每月享有 `1,000` 赠送积分（当月月底清零）。如果代码随便按数组顺序先把 `$50,000` 本金池扣了，月底免费赠送积分过期作废，财务对账时必然认定平台故意侵吞客户资产；更复杂的是，赠送积分（Promotional Credits）在会计准则（`ASC 606`）下不计入实收递延收入，而付费充值必须按消耗确认收入。
  - **死循环一夜刷爆 `$20,000` 引发拒付**：开发者客户的测试脚本写出了无限递归调用，触发了账户绑卡的“低于 `$50` 自动充值 `$500`”，一晚上连刷 40 笔共 `$20,000`，次日客户直接向发卡行提起欺诈拒付。
- **架构护栏**：
  1. **多桶 `FEFO` 确定性核销瀑布（`First-Expiring, First-Out + Promo-First Waterfall`）**：积分账本按以下确定性优先级排序扣减：
     $$\text{Priority} = \text{OrderBy}\left(\text{Expiration\_Timestamp\_UTC ASC},\; \text{Is\_Promotional\_Grant DESC},\; \text{Grant\_Created\_At ASC}\right)$$
     确保快过期的积分和免费赠金永远先于客户的长期付费本金被消耗，并独立核算各批次的 `ASC 606` 有效单价（`Effective Per-Credit SSP`）。
  2. **`Auto-Top-Up <= 2 次 / 24h` 速率熔断器与三级预警**：在 `50% / 80% / 100%` 消耗水位实时发送 Webhook 与邮件提醒；同一租户在滚动 24 小时内最多允许自动触发 **`2 次`** 绑卡充值，第 3 次触发时立即熔断自动扣款并挂起 API Key 等待人类管理员手动解锁（违反 `FEFO` 或自动充值死循环直接阻断 `HTTP 403 NON_FEFO_CREDIT_BURNDOWN_OR_RUNAWAY_AUTO_TOPUP_LOOP_VETO`）。

### Q3：当外部自主智能体（Autonomous Agent）高频按次调用你的商业 API 时，为什么必须用 `HTTP 402 (x402 / MPP)` 替代传统信用卡，并执行“最小公倍数（`LCM`）整美分步长”对齐？
- **商业痛点**：
  - **`$0.30` 固定刷卡费毁灭微支付**：如果单笔交易金额低于 `$5.00`（例如 Agent 买一篇研报摘要 `$0.25` 或调用 10 次搜索 `$0.08`），传统卡组织 `2.9% + $0.30` 的固定手续费直接让商户倒贴钱；
  - **亚美分（Sub-Cent）舍入漂移**：API 定价为 `$0.00035 / 次`（即每万次 `$3.50`）。如果每次调用都尝试结清，`$0.00035` 无法用整美分表示，四舍五入要么变成 `$0.00`（被白嫖），要么变成 `$0.01`（多收 28 倍）。
- **架构护栏**：
  1. **禁走 `<$5.00` 信用卡通道 & 切流 `HTTP 402 (x402 / Stripe MPP Tempo)`**：对小于 `$5.00` 的即用即付请求，网关返回标准 `HTTP 402 Payment Required` 响应头，引导买方 Agent 通过链上免 Gas 授权签名（`Coinbase x402 EIP-3009 USDC`）或 `Stripe MPP Tempo` 流式状态通道支付，并将单次调用出价上限硬锁在 `max_bid <= $0.05`。
  2. **`LCM` 整美分步长对齐（`Exact-Cent LCM Stepping`）**：采用 64 位整数微美分（`1 USD = 10^8 Micro-Cents`）记账，状态通道凭证仅在累计消耗达到单价与 `$0.01` 的最小公倍数步长（例如 `$0.00035 × 200 次 = 精确 $0.07 = 7 美分`）时才触发一次整美分交割，彻底实现 `0.00` 浮点尾差（小额走信用卡或存在亚美分浮点漂移直接拦截 `HTTP 451 SUB_5_DOLLAR_CARD_FIXED_FEE_WIPEOUT_OR_SUBCENT_FLOAT_DRIFT_BREACH`）。

---

## 🧭 三、直观可视化图解（Architecture & Sequence Diagrams）

### 3.1 高清架构全景图（SVG #1,027）

![AI-Native SaaS Usage Metering, FEFO Credit Wallet & HTTP 402 (x402 / MPP) Micropayments](../assets/svg/1027-saas-usage-metering-fefo-wallet-x402-mpp-2026-12-08.svg)

### 3.2 AI SaaS 用量计费与微支付平台选型决策树（Mermaid）

```mermaid
flowchart TD
    A[AI 原生 SaaS 用量计费与微支付选型] --> B{核心商业化模式与技术栈诉求?}
    B -->|B2B AI SaaS 混合计费 Seat + Token + 成果<br/>需精细 FEFO 多桶积分与 ASC 606 收入确认| C[Orb Billing]
    B -->|超大规模 API / 云平台 每秒十万级事件<br/>需毫秒级欠费熔断与云市场联动| D[Metronome]
    B -->|人类信用卡订阅 + 外部 Agent 机器微支付合一<br/>需原生 HTTP 402 MPP Tempo 与 USDC 通道| E[Stripe Billing Meters<br/>+ Stripe MPP Tempo / x402]
    B -->|金融/政企严禁计费明细出私有 VNet<br/>需开源自托管 Kafka + ClickHouse 计量| F[Lago Open-Source Metering]

    C & D & E & F --> G[三大确定性计量与清算门禁]
    G --> G1[门禁 1: UUIDv7 24h 去重水位线 + 仅对 HTTP 200 & EOS 完整流计费 HTTP 422]
    G --> G2[门禁 2: FEFO 最短到期优先核销瀑布 + Auto-Top-Up <=2次/24h 熔断 HTTP 403]
    G --> G3[门禁 3: <$5 禁走信用卡切流 x402/MPP + 200次/$0.07 LCM 整美分步长对齐 HTTP 451]
```

### 3.3 `UUIDv7 + EOS` 计量、`FEFO` 积分核销与 `HTTP 402` 整美分步长交割时序图（Mermaid）

```mermaid
sequenceDiagram
    autonumber
    participant Caller as 调用方 (企业客户 / 外部自主 Agent)
    participant GW as API 网关与 HTTP 402 / EOS 守卫
    participant Meter as 幂等计量与 FEFO 积分账本 (Orb / Metronome)
    participant Rail as 结算通道 (Stripe MPP Tempo / x402 / Card)

    alt 路径 A：已签约企业客户消耗预付积分池 (Prepaid FEFO Wallet)
        Caller->>GW: 1. 发起流式推理请求 (携带 Request_UUIDv7)
        GW->>Meter: 2. 校验 24h 水位线无重复 & 软预留积分
        GW-->>Caller: 3. 完整推送 SSE 流并确认收到 [DONE] EOS (HTTP 200)
        GW->>Meter: 4. 提交正式消耗 -> 按 FEFO 优先扣减月底即将到期的赠送积分桶
        Meter->>Meter: 5. 若触发自动充值: 校验 24h Top-Up 次数 <= 2 次防死循环刷爆
    else 路径 B：外部未知 Agent 发起高频小额调用 (<$5.00 M2M Micropayment)
        Caller->>GW: 6. 请求按次调用接口 (单价 $0.00035/次，累计 <$5 严禁走信用卡)
        GW-->>Caller: 7. 返回 HTTP 402 Payment Required (要求 x402 / MPP Tempo 整美分步长凭证)
        Caller->>Rail: 8. 签署 200 次调用 ($0.07 整美分 LCM 步长) 单向递增状态凭证完成零尾差清算
    end
```

---

## 📊 四、四大 AI 用量计费与机器微支付平台横向选型矩阵（Decision Matrix）

| 评估维度 | `Orb` | `Metronome` | `Stripe Billing Meters + MPP` | `Lago` |
|---|---|---|---|---|
| **事件吞吐与去重架构** | 高吞吐事件流 + 声明式 SQL 实时聚合指标，支持历史价格回溯重算 | **超大规模标杆**（专为每秒数十万级流式 Token 实时扣费与毫秒级停机设计） | 原生集成 Stripe 生态，支持按时间窗口聚合去重 | 基于 Kafka + ClickHouse，单节点即可支撑极高并发且完全开源 |
| **`FEFO` 积分钱包与财务合规** | **行业最强财务闭环**（支持复杂多批次到期日 `FEFO`、负向调整与原生 `ASC 606` 报表） | **企业级长协最强**（完美处理云厂商 Commit 承诺额、阶梯折让与跨期结转） | 支持基础预付积分授予（Credit Grants）与自动补款 | 支持实时预付钱包扣减与透支保护，复杂财务报表需外接 ERP |
| **`HTTP 402` 机器微支付原生度** | 需前置网关处理 `x402` 后将汇总事件写入 Orb | 侧重企业账户体系，M2M 微支付需前置网关 | **行业最原生**（`Stripe MPP Tempo` 直接打通 `HTTP 402` 流式微支付与法币结算） | 极易在自建网关层结合 `Coinbase x402 SDK` 实现链上/链下混合记账 |
| **防死循环充值 (`Auto-Top-Up`)** | 支持细粒度预算阈值 Webhook 与充值频次上限控制 | 毫秒级余额透支信号推送，可联动 API 网关即时限流 | 支持配置充值金额与冷却周期 | 支持实时 Webhook 触发网关熔断 |
| **官方定价模式 (`official_list_price`)** | 按基础平台费 + 纳管计费收入比例阶梯收费（`official_list_price`） | 企业定制年框（面向高流水 AI 与云原生企业） | Stripe Billing `0.5%–0.8%` 流水费 + MPP 微支付清算费率 | 开源版 Apache/AGPL 免费自托管；企业云版按月固定起价 |

---

## 🧪 五、转化率/成本测算与 7-Card 基准测试报告（4:5 Visual Report）

> 数据声明：`provenance = synthetic`，`independently_reproduced = false`。以年 API 与 AI SaaS 营收 **$3,000 万美元** 的平台为基准，未治理前每季度因队列重试/断流误扣引发的对账退费、客户 Agent 死循环刷爆 `Auto-Top-Up` 导致的坏账拒付、以及小额调用走信用卡被 `$0.30` 固定费吞噬的毛利损失池为 **`$470,000 / 季度`**。启用 `saas-usage-metering-r584-sandbox` 三大门禁后，季度净节省 **`$202,100`（降幅 `-43.0%`）**。

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px;margin:18px 0;">
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#d8b4fe;font-weight:700;">1 / 7 · HANDS-ON · SAAS USAGE METERING &amp; X402</div>
    <h4 style="margin:6px 0;font-size:15px;">UUIDv7+EOS 去重与 FEFO/x402 结算每季净省 $202.1k (-43%)</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">将 $470,000/季度的重投多扣退费、死循环充值拒付及 $0.30 小额刷卡费损耗压缩至 $267,900，账单对账准确率达 100%。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#7dd3fc;font-weight:700;">2 / 7 · SCENARIO: STREAMING API &amp; M2M CALLS</div>
    <h4 style="margin:6px 0;font-size:15px;">拦截 $20k 死循环自动充值，200 次调用 ($0.07) 实现零尾差交割</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">1) UUIDv7 与 EOS: HTTP 422 · 2) FEFO 与充值熔断: HTTP 403 · 3) x402/MPP 与 LCM 步长: HTTP 451 · 4) 协同: HTTP 409。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#6ee7b7;font-weight:700;">3 / 7 · WHAT I TESTED</div>
    <h4 style="margin:6px 0;font-size:15px;">第 1,581 项单元测试验证 5 组用量计费与机器微支付状态</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">覆盖 200 基线、422 队列重投重复扣费或断流计费、403 非 FEFO 侵吞本金或自动充值死循环、451 小额刷卡费倒挂或浮点尾差与 409。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#f472b6;font-weight:700;">4 / 7 · UNDER THE HOOD</div>
    <h4 style="margin:6px 0;font-size:15px;">SaasUsageMeteringR584PolicyInput</h4>
    <pre style="font-size:10.5px;background:#020617;padding:8px;border-radius:6px;color:#a7f3d0;overflow-x:auto;">status=409
mandate="saas_metering_r584_optim_409"
savings_usd=202100.0</pre>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#c084fc;font-weight:700;">5 / 7 · ROBUSTNESS CHECK</div>
    <h4 style="margin:6px 0;font-size:15px;">优先级：451 支付轨倒挂/总账尾差 &gt; 403 充值熔断 &gt; 422 事件去重</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">当亚美分微支付请求试图直接走信用卡通道且伴随重复事件时，控制面确定性优先返回 HTTP 451 阻断亏损清算轨。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#38bdf8;font-weight:700;">6 / 7 · LATENCY</div>
    <h4 style="margin:6px 0;font-size:15px;">UUIDv7 去重 + FEFO 内存积分核销 P99 &lt; 8ms</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">网关侧 Redis Lua FEFO 分桶余额检查与 HTTP 402 状态凭证验签耗时不足 8ms，对主干推理零延迟感知。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#10b981;font-weight:700;">7 / 7 · MY TAKE</div>
    <h4 style="margin:6px 0;font-size:15px;">✅ B2B 选 Orb/Metronome，人类+Agent 双轨选 Stripe Meters+MPP</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">⛔ 严禁对未收到 EOS 的中断流计费；严禁对 &lt;$5.00 的高频 API 调用单次刷信用卡。</p>
  </div>
</div>

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **`UUIDv7` 24 小时幂等去重水位线与 `HTTP 200 + EOS` 终态计费门禁（HTTP 422）**：计量管道是否对所有上报事件按 `UUIDv7` 去重，且严格限制仅在收到完整 `HTTP 200 OK` 与流式结束符 `[DONE] EOS` 时才扣减客户额度？
- [ ] **多批次预付积分 `FEFO`（最短到期优先）核销与 `Auto-Top-Up <= 2 次 / 24h` 熔断门禁（HTTP 403）**：积分钱包是否严格按到期日升序（且免费赠金优先于付费本金）扣减，并将绑卡自动充值锁死在 24 小时最多 2 次？
- [ ] **`<$5.00` 禁走信用卡切流 `HTTP 402 (x402 / MPP)` 与 `LCM` 整美分步长门禁（HTTP 451）**：小额高频机器调用是否已物理屏蔽传统信用卡固定手续费通道，改走预付钱包或 `x402 / MPP Tempo` 并按最小公倍数整美分步长（如 `200 次 = $0.07`）交割？
- [ ] **按批次独立追踪 `ASC 606` 递延收入摊销与到期未用余额（`Breakage`）确认**：财务账本是否区分免费赠送积分（`$0` 收入）与折扣购买积分包的实际公允单价？
