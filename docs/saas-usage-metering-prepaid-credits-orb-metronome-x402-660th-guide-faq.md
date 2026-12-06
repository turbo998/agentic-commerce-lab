# 🏆 AI 原生 SaaS 按量计费（`Usage-Based Metering`）、预付积分池（`Prepaid Credit Wallet FEFO`）与 `HTTP 402` 机器微支付（`x402 / Stripe MPP Tempo`）Agent 选型对比：`Orb` vs. `Metronome` vs. `Stripe Billing Meters + MPP` vs. `Lago` 架构指南（🏆 全库第 660 篇双语决策指南重大里程碑！）

> **文档元数据（Document Metadata）**
> - **面向读者**：为大模型 API 平台、AI Agent SaaS、Serverless 云算力与数据 API 市场设计高并发 Token/调用量计量、预付充值钱包核销及亚美分（Sub-Cent）机器间微支付系统的 **Cloud & AI Solution Architect**
> - **核心场景**：消息队列（Kafka / Event Hubs）因网络抖动发生 `At-Least-Once` 投递重试，把客户同一次消耗 `40,000 Tokens` 的长文生成请求重复计费了 3 次，或者大模型流式输出（SSE）在吐到一半时因服务端 `502/504` 崩溃中断，计费系统却照收不误引发客户集体退费抗议；客户账户里既有月底即将过期的 `$200` 赠送额度（Promotional Grant），又有刚充值 1 年有效期的 `$1,000` 现金积分，系统错误地先扣掉了客户的现金充值包而让赠送包过期作废，或者客户侧 Agent 陷入死循环在半夜连续触发 40 次“余额不足自动充值 `$500`（`Auto-Top-Up`）”刷爆客户 `$20,000` 信用卡引发恶意拒付；以及按单次 `$0.00035` 调用费实时刷信用卡或逐笔四舍五入，导致 `$1.00` 的账单被收走 `$0.33`（`2.9% + $0.30`）通道费，或因逐笔抹零白白流失 `18%` 营收
> - **里程碑标记**：**🏆 全库第 660 篇双语 SA 选型决策指南重大里程碑（660th Bilingual SA Decision Guide Major Milestone · Round 541 · #660 · SVG #984 · Sandbox #434 · Test #1,538 · Pillar 5 #62）**
> - **双语版本**：[**中文 (当前)**](saas-usage-metering-prepaid-credits-orb-metronome-x402-660th-guide-faq.md) | [**English (`saas-usage-metering-prepaid-credits-orb-metronome-x402-660th-guide-faq.en.md`)**](saas-usage-metering-prepaid-credits-orb-metronome-x402-660th-guide-faq.en.md)

![AI 原生 SaaS 按量计费、FEFO 预付积分池与 HTTP 402 微支付架构图](../assets/svg/984-saas-usage-metering-prepaid-credits-x402-660th-guide-2026-12-07.svg)

---

## 一、📌 核心选型结论速览（Executive Summary）

在 AI 原生时代，企业软件定价已从“按固定人头（Seat-Based）”全面转向**“基础订阅 + 按 Token / 成功动作量计费（Hybrid Usage-Based / Outcome-Based Pricing）”**与**“机器对机器 `HTTP 402` 按次即时微支付”**。若直接拿传统的月度定时任务跑数据库 `COUNT(*)` 开账单，必然遭遇重试多扣、死循环刷爆卡与信用卡 `$0.30` 固定费倒挂。架构师必须建立三道确定性计量与微支付防线：
1. **基于 `UUIDv7` 的 24小时滑动水位线精确一次去重（`Exactly-Once Watermark Dedup`）+ 仅对收妥 `HTTP 200 OK & [DONE] EOS` 完整流计费**：计量管道（`Metering Pipeline`）必须强制要求每条事件携带确定性幂等键 **`event_id = UUIDv7(Tenant_ID + Request_ID + Step_Index)`**，在流处理层（Flink / ClickHouse / Redis）维护 24 小时滑动去重窗口；且严禁在请求刚进入网关时提前扣死费用——对于流式生成或异步工具调用，仅当响应流完整输出 **`HTTP 200 OK` 与结束符 `EOS ([DONE])`** 时才提交实扣（中途因服务端 `500/502/504` 中断的残次流自动释放预占额度，违者拦截 `HTTP 422`）；
2. **多批次预付积分池（`Prepaid Credit Wallet`）强制按最短到期优先（`FEFO: First-Expiring, First-Out`）扣减 + 自动充值（`Auto-Top-Up`）硬锁 `<= 2次 / 24小时` 熔断器**：当租户钱包同时存在促销赠金、月度包内额度与自费购买的预付积分时，扣费引擎必须严格按 **`Expiration_Timestamp ASC`（先到期先核销）** 顺序扣减，最大限度保障客户利益；同时对绑卡自动续充（`Auto-Top-Up`）设置刚性速率锁：**单租户每 24 小时最多自动触发 `2次` 充值**——一旦第 3 次触发，立即熔断扣卡并切换为只读告警，彻底杜绝客户侧失控 `while(true)` 死循环在一夜之间刷爆 `$20,000` 信用卡（违者拦截 `HTTP 403`）；
3. **`< $5.00` 机器间小额交易物理禁走传统信用卡轨：强制切流 `HTTP 402 (x402 / Stripe MPP Tempo)` 并执行 `200次调用 ($0.07) LCM` 整美分步长对齐**：传统信用卡每笔固定收取 `$0.30` 手续费，刷一笔 `$0.50` 的 API 调用将倒贴；凡单笔结算金额 **`< $5.00`** 的外部 Agent 按次调用，必须通过 **`HTTP 402 Payment Required`** 协议头引导至 **`x402 (L2 USDC)`** 或 **`Stripe Machine Payments Protocol (MPP Tempo)`** 流式微支付通道；且针对单价 `$0.00035/次` 的亚美分定价，严禁逐笔四舍五入，必须采用十进制高精度累加器或按最小公倍数 **`LCM = 200次调用 = $0.07`（精确 `7美分`）** 步长批量清算，实现 `0` 精度流失（违者拦截 `HTTP 451`）。

**架构师四大 AI 原生按量计费与微支付平台选型结论一步到位**：
- **高增长 AI SaaS 需将底层原始遥测事件与多变的价格表解耦（通过 SQL 动态改价回溯）、支持高精度预付积分池**：首选 **`Orb`**；
- **超大规模基础大模型实验室（Foundation Model Labs）、云厂商与每秒十万级 Token 事件实时余额归零截断**：首选 **`Metronome`**；
- **已全栈使用 Stripe、需将月度固定订阅与按量计费、以及 `Stripe MPP Tempo` 机器微支付原生合一**：首选 **`Stripe Billing Meters + Stripe MPP`**；
- **金融/政务客户要求计费引擎与预付账本 100% 开源可审计、私有云（VPC）本地化部署**：首选 **`Lago`**。

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（The "Why" & Architecture Redlines）

### Q1：昨天我们的云网关发生了 10 分钟网络闪断，结果今天早上收到 300 家企业客户投诉，说昨天失败报错的 API 调用不仅全被扣了费，甚至同一笔请求在账单里被重复收了 3 遍钱，怎么根治？
- **根因剖析**：业务 Worker 在重试时生成了新的随机 UUID，且在请求发起时（`Pre-Execution`）就直接写了扣费日志，未校验最终是否成功返回 `EOS`。
- **确定性架构红线（`HTTP 422 DUPLICATE_USAGE_EVENT_OR_ABORTED_504_STREAM_BILLING_BREACH`）**：
  1. **`UUIDv7` 确定性幂等水位线 + `HTTP 200 EOS` 后置实扣**：强制基于客户端 `X-Request-ID` 派生确定性 `UUIDv7` 去重；未收妥 `HTTP 200 + EOS` 完整结束标志的流一律返回 `HTTP 422` 严禁入账。

### Q2：客户账上明明有月底就要过期的 `$500` 活动赠金，为什么系统却先把客户刚花真金白银买的、明年才过期的 `$1,000` 充值包给扣光了？而且上周有个客户的测试脚本写了个死循环，半夜触发了 50 次自动充值把客户公司卡刷爆了，怎么防？
- **根因剖析**：① 积分池采用简单的 `FIFO`（先进先出）或单字段混存，未按到期日排序（`FEFO`）；② `Auto-Top-Up` 没有时间窗口频次上限。
- **确定性架构红线（`HTTP 403 NON_FEFO_CREDIT_DRAWDOWN_OR_RUNAWAY_AUTO_TOPUP_LOOP_VETO`）**：
  1. **多批次 `FEFO` 优先核销 + `<=2次/24h` 自动充值熔断**：扣减积分必须严格命中 `min(Expires_At)` 的活跃批次；24 小时内触发第 3 次 `Auto-Top-Up` 时立即返回 `HTTP 403` 阻断刷卡。

### Q3：我们开放了按次付费的外部 Agent 工具接口（每次调用 `$0.00035`），结果有的客户一天调 100 次共 `$0.035`，用 Stripe 信用卡扣款连 `$0.30` 手续费都不够付，怎么设计亚美分微支付？
- **根因剖析**：用为人类大额购物设计的传统信用卡轨去跑亚美分高频机器调用，且逐笔取整丢失了精度。
- **确定性架构红线（`HTTP 451 SUB5_DOLLAR_CREDIT_CARD_MDR_BLEED_OR_SUBCENT_ROUNDING_DRIFT`）**：
  1. **`<$5` 强制切流 `x402 / MPP Tempo` + `200次 ($0.07) LCM` 步长对齐**：低于 `$5.00` 的即时充值或机器调用物理禁走信用卡，强制返回 `HTTP 402` 走微支付轨，并以 `200次调用 = 7美分` 整美分步长结算（违者拦截 `HTTP 451`）。

---

## 三、🧭 直观可视化图解（Mermaid 选型决策树 + 计量与微支付控制面架构图 + `FEFO & x402` 时序图）

### 3.1 AI 原生按量计费与机器微支付平台选型决策树
```mermaid
flowchart TD
    A[AI 原生 SaaS 按量计费与机器微支付选型] --> B{事件吞吐规模、商业模式复杂度与部署要求?}
    B -->|AI SaaS 需频繁调整 Token/结果计费公式且不改埋点代码<br/>需高精度亚美分账本与多批次 FEFO 预付积分墙| C["Orb (SQL-Defined Metering & Credit Ledger)<br/>(原始事件与价格解耦 + 原生 FEFO 积分核销)"]
    B -->|超大规模大模型 API 平台与云基础设施 (10万+ EPS)<br/>需亚秒级实时余额耗尽熔断与复杂阶梯承诺合同| D["Metronome<br/>(超高吞吐流式聚合 + 实时余额归零网关截断)"]
    B -->|全栈基于 Stripe 的订阅 + 超额用量 + 外部 Agent 微支付<br/>需开箱即用支持 HTTP 402 (MPP Tempo) 流式付款| E["Stripe Billing Meters + Stripe MPP Tempo<br/>(订阅与用量合一 + 原生 HTTP 402 机器微支付轨)"]
    B -->|金融/政企私有化部署或追求开源可控架构<br/>需自托管高并发计量引擎与实时预付钱包| F["Lago (Open-Source Metering & Billing)<br/>(VPC 私有部署 + 实时预付积分池与多支付网关对接)"]
```

### 3.2 端到端 `UUIDv7` 精确一次计量、`FEFO` 积分池与 `x402 / MPP` 控制面架构图
```mermaid
flowchart LR
    subgraph UsageStream["高频 Token 流、预付充值与机器微调用"]
        U1["遥测流: Kafka 重试事件 + 504 中断流"]
        U2["预付池: 3天后过期赠金 vs 1年期充值包 + 自动续充"]
        U3["机器调用: $0.00035/次 外部 Agent 高频按次付费"]
    end

    subgraph ControlPlane["确定性按量计费、FEFO 钱包与 x402 受托控制面"]
        G1["Gate 1: UUIDv7 24h 去重与 HTTP 200 EOS 门禁<br/>精确一次计费 + 失败中断流零扣费 (HTTP 422)"]
        G2["Gate 2: FEFO 最短到期核销与 <=2次/24h 续充门禁<br/>优先扣快过期额度 + 防死循环刷爆卡 (HTTP 403)"]
        G3["Gate 3: <$5 禁刷卡切 x402 与 200次 ($0.07) LCM 门禁<br/>消灭 $0.30 固定卡费倒挂与亚美分精度流失 (HTTP 451)"]
    end

    subgraph RevenueOut["100% 账单零争议与零通道费倒挂"]
        R1[0 重复扣费投诉 + 0 死循环盗刷拒付 + -43% 计费与通道损耗]
    end

    U1 --> G1
    U2 --> G2
    U3 --> G3
    G1 & G2 & G3 -->|HTTP 409/200 亚美分精确账单| R1
```

### 3.3 `UUIDv7` 幂等计量、`FEFO` 扣减与 `HTTP 402 (x402 / MPP)` 200次步长微支付时序图
```mermaid
sequenceDiagram
    autonumber
    participant AGT as 客户应用 / 外部调用 Agent
    participant G as 计量与微支付受托控制面
    participant MTR as 计量与 FEFO 积分账本 (Orb / Metronome)
    participant MPP as Stripe MPP Tempo / x402 微支付轨

    AGT->>G: 1. 发起流式推理请求 (携带 X-Request-ID; 单价 $0.00035/次)
    G->>MTR: 2. 校验预付积分余额：若余额 > 0，锁定最短到期批次 (FEFO, 防 HTTP 403)
    Note over AGT,MTR: 3. 若为外部无预付 Agent 或小额即时补款 (<$5.00)，物理阻断刷信用卡 (防 HTTP 451)
    G-->>AGT: 4. 返回 HTTP 402 Payment Required (要求按 200次调用 = $0.07 LCM 步长签署 MPP/x402 凭证)
    AGT->>MPP: 5. 提交 $0.07 机器微支付凭证 (零 $0.30 固定卡费)
    G->>MTR: 6. 仅在流式输出完成 HTTP 200 + [DONE] EOS 后，按 UUIDv7 幂等提交扣减 (防 HTTP 422，返回 HTTP 409)
```

---

## 四、📊 四大 AI 原生按量计费与微支付平台横向选型决策矩阵

| 选型评估维度 | `Orb` | `Metronome` | `Stripe Billing Meters + MPP` | `Lago` |
| :--- | :--- | :--- | :--- | :--- |
| **最佳适用业务场景** | AI SaaS 混合计费（席位+Token+成功动作）与价格快速迭代 | 超大规模模型 API 厂商（OpenAI/Anthropic 级吞吐） | 已用 Stripe 收款、需快速上线按量计费与 `HTTP 402` 微支付 | 数据主权敏感型企业、私有化部署与高透明度计费 |
| **事件去重与亚美分（Sub-Cent）精度** | **行业标杆**（原生支持任意小数位精度与 SQL 级历史重算） | **行业标杆**（十万级 QPS 精确一次流式去重与实时聚合） | 强（Meters API 支持幂等键与高精度汇总） | **极强**（开源可定制 ClickHouse/Postgres 幂等表） |
| **多批次预付积分池（`FEFO Wallet`）** | **行业标杆**（原生支持多到期日 Credit Grant 自动按 `FEFO` 核销） | **行业标杆**（支持复杂企业 Commit 承诺金与赠送包优先级） | 支持 Credit Grants，复杂多级 `FEFO` 规则配置较轻量 | **极强**（内置实时预付钱包与自动充值阈值钩子） |
| **`HTTP 402` 机器微支付集成** | 可通过 Webhook 挂载外部 `x402 / MPP` 充值源 | 侧重企业级大额预付/后付账单 | **行业标杆**（原生推出 `Stripe MPP Tempo` 支持机器流式微付） | 可自由对接任意链上 `x402` 或本地支付网关 |
| **官方参考定价（`official_list_price`）** | 基础平台月费 + 出账营收比例分成 | 企业级年框（按事件吞吐量与管理 ARR 计费） | 出账金额的 `0.5%–0.7%` + 标准通道费 | 开源版免费 / 企业版按固定年费订阅（`0%` 营收抽成） |

---

## 五、🧪 `UUIDv7` 幂等计量、`FEFO` 钱包与 `x402` 步长微付测算（7-Card 报告摘要）

> **数据来源声明（Provenance Metadata）**：以下测算基于 `lab/webiq_commerce_demo.py` 中的确定性仿真函数 `evaluate_saas_metering_660th_guide_policy`（对应季度因队列重试重复计费与 `504` 中断流误扣引发退款、未按 `FEFO` 扣减导致客户赠金过期投诉与死循环触发 40 次 `Auto-Top-Up` 刷爆信用卡拒付、以及 `<$5` 微支付走信用卡被 `$0.30` 固定费吞噬与亚美分抹零流失风险池 `$470,000/季度`，`provenance: "synthetic"`, `independently_reproduced: false`；各平台费率标注为 `official_list_price`）。

| 卡片编号 | 7-Card 报告模块 | 关键量化发现与确定性门禁动作 |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | 在季度重试多扣、死循环刷爆卡与微支付 `$0.30` 固定卡费倒挂风险池 `$470,000` 场景下，启用 `UUIDv7` 去重 + `FEFO` 钱包 + `x402 200次 LCM` 后，净损耗降至 `$267,900`，**单季净省 `$202,100`（`-43.0%`）**。 |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | 拦截缺失 `UUIDv7` 去重或对 `504` 半截流计费（`HTTP 422`），否决违反 `FEFO` 先扣长期现金包或 24h 自动充值 `>2次`（`HTTP 403`），并阻断 `<$5` 刷信用卡或逐笔抹零（`HTTP 451`）。 |
| **Card 3** | `3/7 · WHAT I TESTED` | 验证 5 类确定性决策路径：`HTTP 200`（基线）、`HTTP 422`（队列重试未按 `UUIDv7` 去重或流输出未达 `HTTP 200 + EOS` 提前扣费拦截）、`HTTP 403`（未按 `FEFO` 最短到期优先核销积分或 `Auto-Top-Up > 2次/24h` 死循环盗刷否决）、`HTTP 451`（`<$5.00` 微支付走传统信用卡承担 `$0.30` 固定费或未按 `200次 ($0.07) LCM` 整美分步长结算拦截）、`HTTP 409`（全库第 660 篇双语决策指南里程碑确认）。 |
| **Card 4** | `4/7 · UNDER THE HOOD` | 展示 `SaasMetering660thGuidePolicyInput` 数据契约与 `FEFO / x402` 结算器。 |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | 在 100 组含 Kafka 5倍重放、失控 Agent 死循环调 API 与百万次 `$0.00035` 微调用测试中，多扣率与亚美分尾差均为 `0.0%`。 |
| **Card 6** | `6/7 · LATENCY` | `UUIDv7` 布隆/Redis 去重、`FEFO` 桶选择与 `LCM` 步长核验耗时 P95 `< 0.4ms`。 |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**：所有大模型 API、AI Agent 按结果计费与机器间 `HTTP 402` 商业调用；**Not for**：三年固定一口价的传统本地安装版软件。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist

- [ ] **计量管道强制校验 `UUIDv7` 24小时滑动幂等键，且仅在收妥 `HTTP 200 OK + [DONE] EOS` 完整流后落账**：杜绝网络重试双倍扣费与服务端崩溃照收钱（防 `HTTP 422`）。
- [ ] **多批次预付积分池严格按 `FEFO`（最短到期优先）核销，并将自动绑卡续充（`Auto-Top-Up`）硬锁在 `<= 2次 / 24小时`**：杜绝死循环脚本一夜刷爆客户 `$20,000` 信用卡（防 `HTTP 403`）。
- [ ] **单笔 `< $5.00` 的即时充值与机器调用物理禁走信用卡，强制切流 `HTTP 402 (x402 / Stripe MPP Tempo)` 并按 `200次调用 ($0.07) LCM` 整美分步长清算**：消灭 `$0.30` 固定卡费倒挂与亚美分精度流失（防 `HTTP 451`）。
