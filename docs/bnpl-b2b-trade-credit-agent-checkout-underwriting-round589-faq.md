# 智能体先享后付（`Consumer BNPL`）与企业 B2B 账期授信（`B2B Trade Credit Net-30/60`）结账编排、防连环透支（`Anti-Loan-Stacking`）与 `AOV / MDR` 毛利保护 Agent 选型对比实战指南：`Klarna / Affirm (via Stripe SPT)` vs. `PayPal Pay Later` vs. `Slope / Hokodo / Balance B2B Net-Terms` vs. `SAP Taulia / TreviPay` 横向选型与确定性控制面架构

> **语言切换 / Language**: **中文 (当前)** | **[English (`bnpl-b2b-trade-credit-agent-checkout-underwriting-round589-faq.en.md`)](bnpl-b2b-trade-credit-agent-checkout-underwriting-round589-faq.en.md)**  
> **端到端导航**: **[📚 SA 决策指南总目录（708 篇双语 FAQ）](index.md)** · **[🚀 交互式架构工作台（482 个策略沙盒）](../live-demo.html)** · **[📊 7-Card 基准测试卡片组](../benchmark-cards.html)**  
> **本轮里程碑**: **第 589 轮研究 · 全库第 708 篇双语 SA 决策指南（第二域第 82 篇）· 全库第 1,032 张架构 SVG · 第 482 个交互式策略沙盒 · 第 1,586 项确定性单元测试**

![Consumer BNPL & B2B Trade Credit Agent Checkout Control Plane](../assets/svg/1032-bnpl-b2b-trade-credit-agent-checkout-underwriting-round589-2026-12-08.svg)

---

## 📌 一、核心选型结论速览（Executive Summary）

在高客单价零售电商（3C 数码、家居、奢侈品、航旅）与企业 B2B 批发采购场景中，将**先享后付（`Buy Now, Pay Later, BNPL`）**与**企业账期授信（`B2B Trade Credit: Net-30 / Net-60 / Net-90`）**嵌入 AI 导购与采购 Agent 结账链路，可将平均客单价（`AOV`）拉升 **`22%–38%`**，购物车放弃率降低 **`19%`**。然而，若缺乏确定性的**毛利门槛与无追索权授信控制面**，直接让 Agent 在结账页全量开放免息分期或自营记账赊销，将引爆三大财务事故：
1. **多 Agent 并发借贷连环透支（`Multi-Agent Concurrent Loan Stacking`）与 B2B 自担坏账爆雷**：欺诈者或失控比价 Agent 在 `400ms` 内并发向 `Klarna / Affirm / Afterpay` 发起 8 笔 `$1,200` 分期申请，趁征信软查询（`Soft Pull`）尚未跨机构同步完成超额套现；或在 B2B 结账中商户未买断**无追索权保理（`Non-Recourse Factoring`）**便由 Agent 自动批出 `$50,000 Net-60` 赊销账期，买方破产导致商户 `100%` 坏账吞没；
2. **薄利标品被 `5.99%` BNPL 商户贴息费率（`MDR`）倒挂吞噬毛利（`Margin Inversion`）**：消费级 `0% APR Pay-in-4` 对商户收取高达 **`3.29%–5.99% + $0.30`** 的商户贴息费率（远高于普通信用卡的 `2.2%`）。若 Agent 对毛利率仅 `4.5%` 的笔记本电脑或 `$18` 的低客单日用品开放商户贴息免息分期，每卖出一单即净亏 `-1.8%`；
3. **企业员工无权越级签署公司负债（`Unauthorized Corporate KYB Binding`）、漏展 `Reg Z / TILA` 法定披露与部分退货分期未重算**：B2B 买方普通实习生在聊天框让 Agent 选择 `Net-60` 赊购 `$40,000` 工业耗材，未核验企业 `20位 LEI / EIN` 与法定代表/财务授权委托书（`PoA`），事后买方公司以“无权代理”拒付；或买家 4 期订单退掉其中 1 件商品，OMS 未同步重算剩余 3 期本金（`Partial RMA Re-Amortization`），导致第 2 期仍按原全额扣款引发监管投诉。

| 业务场景与企业分层 | 首选授信与分期底座 | 备选/互补方案 | 核心架构选型依据（架构师一眼拍板） |
|---|---|---|---|
| **全渠道 B2C 零售与高客单消费品（`$75–$15,000`，Pay-in-4 / 6–36 期）** | **`Klarna / Affirm` (经由 `Stripe SPT / Adyen` 统一编排)** | `Afterpay (Block)` | 商户在 `T+1 / T+2` 收到扣除 `MDR` 后的 **`100%` 无追索权现金**，逾期坏账风险 `100%` 由 `Klarna / Affirm` 承担；通过 `Stripe Shared Payment Tokens (SPT)` 一次集成即可按购物车毛利率动态切换“商户贴息 0% APR”与“买家付息（Interest-Bearing APR）”。 |
| **全球轻客单高频零售与免密一键分期（`$30–$1,500`，已有 PayPal 钱包客群）** | **`PayPal Pay Later` (`Pay in 4 / Pay Monthly`)** | `Apple Pay Later (Affirm)` | **费率套利杀手锏**：`PayPal Pay in 4` 直接包含在标准 PayPal 钱包收单费率（约 **`3.49% + $0.49`**）内，不额外加收高昂的独立 BNPL 贴息费，且全球 4 亿+ 活跃钱包用户无需二次填表即可一键授权。 |
| **B2B 电商平台、MRO 工业品与中大型批发采购（`$1,000–$250,000`，`Net-30 / 60 / 90`）** | **`Slope / Hokodo / Balance` (B2B Embedded Trade Credit)** | `Stripe Billing + Allianz Trade` | 提供毫秒级 API 企业 `KYB`（`DUNS / 20位 LEI / EIN + 开放银行流水`）实时授信，并在发货次日（`T+1`）向卖方垫付 **`100%` 无追索权货款**（保理费约 `2.1%–3.8% / 30天`），彻底消除卖方资产负债表上的应收账款（`AR`）坏账敞口。 |
| **跨国集团超大型供应链、经销商压货与 ERP 原生应收账款池（`>$250,000`）** | **`SAP Taulia / TreviPay`** | `C2FO + Coface / Atradius 信用险` | 深度直连 `SAP S/4HANA / Dynamics 365 F&O` 客户主数据与信用控制域（`Credit Control Area`），结合 `Allianz Trade / Coface` 贸易信用保险与 `SOFR + 利差` 供应链保理池，支撑百万美金级长账期授信。 |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（The Tough Questions）

### Q1：消费级免息分期（`0% APR BNPL`）商户贴息费率高达 `4.5%–5.99%`，为什么很多零售商上线 AI 导购推荐分期后 GMV 涨了 25%，月底算总账却发现净利润反而跌了？架构上怎么锁死毛利红线？
* **商业痛点与利润倒挂拆解**：
  许多电商团队把 `BNPL` 当成无差别的支付方式在所有商品详情页（PDP）和结账页全量高亮展示。当买家购买一台售价 `$1,000`、进销差毛利仅 `5%`（`$50`）的 3C 标品时，若 AI 导购主动引导买家使用 `0% APR` 4 期免息，平台需向 `BNPL` 机构支付 `5.99% + $0.30 = $60.20` 贴息费，单笔直接净亏 **`-$10.20`**！同理，对于 `$18` 的日用百货，固定费 `$0.30` 叠加分期客服与退货处理费也会击穿微利。
* **架构师确定性解法（`SKU-Level Gross-Margin × BNPL MDR Gate` · `HTTP 403`）**：
  1. **购物车加权毛利率与最低客单价双重门禁**：在 Agent 生成结账支付选项（`UCP Payment Methods`）前，确定性策略引擎实时从 PIM/ERP 读取购物车内各行项目的真实贡献毛利率（`Weighted_Contribution_Margin_Pct`）：
     $$\text{Allow\_Zero\_APR\_BNPL} \iff (\text{Cart\_AOV} \ge \$75.00) \land (\text{Weighted\_Margin\_Pct} \ge 2.2 \times \text{BNPL\_MDR\_Pct})$$
  2. **薄利商品自动降级为“买家付息分期（`Interest-Bearing Monthly Loans`）”或“零附加费 `PayPal Pay in 4 / ACH`”**：当购物车加权毛利率低于 `2.2x MDR`（如 `<11%`）但客单价较高（如 `$1,200` 电脑）时，策略面触发 `HTTP 403 LOW_MARGIN_SKU_BNPL_MDR_PROFIT_INVERSION_VETO` 隐藏商户贴息 0% 方案，自动切换为 **`Affirm / Klarna` 买家承担利息（`10%–30% APR`，商户 MDR 降至 `~1.5%–2.2%`）** 的 12/24 期方案，既保留分期转化率，又守住商户净毛利！

### Q2：在企业 B2B 采购场景中，买方采购 Agent 要求按 `Net-60`（收货后 60 天付款）下单 `$85,000` 原材料。我们作为卖方怎么防止买方超额赊购赖账、或者买方普通员工越权代表公司签下欠条？
* **商业痛点与法务坏账陷阱**：
  传统 B2B 赊销靠财务人工审 3 周纸质财报；而一旦在 AI 采购门户开启自动授信，面临两大死穴：一是**买方多部门 Agent 并发击穿授信额度**（信用额度剩 `$100k`，两个子公司 Agent 在同一秒各自下了一单 `$80k`）；二是**表见代理无效抗辩**——买方一名没有财务签字权的初级工程师在聊天框点击了 `Agree to Net-60 Terms`，60 天后买方总会计师拒付，理由是该员工无权为公司创设贸易债务。
* **架构师确定性解法（`Non-Recourse Factoring + LEI/PoA Corporate Officer Binding` · `HTTP 422 / HTTP 451`）**：
  1. **强制 `100%` 无追索权买断式保理（`Non-Recourse Trade Credit` · `HTTP 422`）**：严禁电商控制面在无外部信用保险或保理兜底的情况下自营发放 `>$5,000` 裸授信。下单前同步调用 `Slope / Hokodo / Balance` API，由授信方通过 `Plaid / Codat` 实时核验买方企业银行账户日均余额与应付账款周转天数（`DPO`），并输出**无追索权买断承诺号（`Non_Recourse_Guarantee_ID`）**——发货后 `T+1` 卖方即拿回 `100%` 货款（扣除 `~2.5%` 贴现息），逾期追偿与坏账核销 `100%` 剥离给保理商；同时对集团母子公司的共享授信池加分布式悲观锁（`SELECT ... FOR UPDATE`），拦截并发连环透支；
  2. **企业法定 `20位 LEI / EIN` 与 `Entra ID` 财务授权额度强绑定（`HTTP 451`）**：任何创设企业延期付款义务的 `Net-30/60` 订单，严禁普通采购员单方口头确认。控制面强制校验下单人 `Entra ID / OIDC` 令牌中的企业授权角色（`Corporate_Credit_Signatory_Limit >= Order_Total`），超限订单自动挂起并推送带外 `W3C FIDO2 / DocuSign` 电子签章给买方 CFO/财务总监，同时向消费者端强制弹出符合美国 **`CFPB Regulation Z (TILA)`** 标准的真实信贷成本披露框（含年化利率 `APR`、每期还款日、总还款额与逾期影响）。

### Q3：买家花 `$400` 分 4 期（每期 `$100`）买了 4 件衣服，付完首期 `$100` 后退掉了其中 1 件（价值 `$120`）。为什么很多系统会发生“钱退回给了买家银行卡、或者第 2 期还在扣 `$100`”的对账灾难？
* **商业痛点与逆向清结算错位**：
  在分期付款未结清前，买家实际上只付了 `$100`，剩下 `$300` 是 `Klarna / Affirm` 替买家垫付给商户的贷款本金。如果售后 Agent 像普通全款订单一样调用银行卡退款或发放现金提现，骗子只需“付 `$100` 首付 → 申请退货拿回 `$400` 现金 → 注销虚拟卡弃贷跑路”即可空手套白狼（`BNPL Refund Cash-Out Fraud`）；反之，如果退货只退了部分金额但未通知分期机构重算分期计划，买家下周仍被扣 `$100`，立刻向 `CFPB` 发起监管投诉。
* **架构师确定性解法（`Closed-Loop Loan Principal Reduction & Re-Amortization Saga`）**：
  1. **严禁跨轨退现，强制原路冲减未结清贷款本金（`Principal-First Reduction`）**：当订单带有活跃 `bnpl_loan_id` 时，逆向 RMA 状态机物理锁死向买家个人借记卡或钱包退现的通道，强制调用 `Stripe / Klarna / Affirm Adjustment API`；
  2. **未来期数自动重算（`Installment Re-Amortization`）**：`$400` 订单（已付首期 `$100`，剩余 3 期 × `$100 = $300` 未还）退货 `$120` 后，系统自动将未还本金从 `$300` 冲减至 `$180`，并将第 2、3、4 期每期应还金额实时重算为 **`$60.00 / 期`**（仅当退货累计金额超过全部未还本金 `$300` 时，超出部分的 `$20` 才原路退回买家首付卡），并在 `A2UI` 售后卡片向买家展示重算后的新还款日历。

---

## 🧭 三、直观可视化图解（Visual Architecture & Flows）

### 3.1 消费级 `BNPL` 与企业 `B2B Trade Credit` 选型决策树

```mermaid
flowchart TD
    A["🛍️ 买家或采购 Agent 发起分期 / 账期结账请求<br/>(Consumer BNPL or B2B Net-30/60)"] --> B{"交易主体是个人消费者 (B2C)<br/>还是企业法人采购 (B2B)?"}
    B -- "个人消费者 (B2C Retail / OTA)" --> C{"购物车客单价 (AOV) 与<br/>加权贡献毛利率水位?"}
    C -- "AOV < $75 或已有 PayPal 钱包<br/>($30–$1,500 轻客单)" --> D["✅ 选型一: PayPal Pay Later (Pay in 4)<br/>共享标准钱包费率 (~3.49%+$0.49) 零额外贴息"]
    C -- "AOV >= $75 且加权毛利率 >= 2.2x MDR<br/>(高毛利服饰 / 美妆 / 家居)" --> E["✅ 选型二A: Klarna / Affirm 0% APR 免息分期<br/>商户承担贴息转化率最高 + T+1 100% 无追索到账"]
    C -- "AOV >= $200 但毛利率 < 2.2x MDR<br/>(3C 数码 / 机票等薄利标品)" --> F["✅ 选型二B: Affirm / Klarna 买家付息长分期<br/>(Interest-Bearing 6–36 期, 商户 MDR 仅 ~1.8%)"]
    B -- "企业法人采购 (B2B Wholesale / SaaS)" --> G{"单笔采购规模与<br/>ERP 供应链集成深度?"}
    G -- "$1,000 – $250,000<br/>B2B 电商自助结账与敏捷批发" --> H["✅ 选型三: Slope / Hokodo / Balance API<br/>秒级 KYB 授信 + T+1 100% 无追索权买断垫资"]
    G -- "> $250,000 跨国集团大宗采购<br/>SAP S/4HANA / D365 深度直连" --> I["✅ 选型四: SAP Taulia / TreviPay + 信用险<br/>ERP 信用控制域锁额 + SOFR 供应链保理池"]

    style D fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style E fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style F fill:#065f46,stroke:#34d399,color:#ecfdf5
    style H fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style I fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 智能体毛利门禁、防连环借贷锁与逆向重算端到端架构图

```mermaid
flowchart LR
    subgraph Client ["1. 宿主声明式信贷披露层 (Host A2UI)"]
        U1["Reg Z / TILA 真实信贷披露框<br/>APR + 每期金额 + 逾期条款"]
        U2["B2B 法人授权核验<br/>20位 LEI + CFO Passkey 签名"]
    end

    subgraph Control ["2. 确定性毛利与风控控制面 (Control Plane)"]
        M1["SKU 加权毛利门禁 (HTTP 403)<br/>Margin >= 2.2x MDR & AOV >= $75"]
        M2["并发借贷互斥锁 (HTTP 422)<br/>Open-Banking 流水 + 无追索买断"]
        M3["部分退货本金重算器 (HTTP 451)<br/>先冲未还本金 -> 重算剩余期数"]
    end

    subgraph Rails ["3. 消费 BNPL 与 B2B 保理清结算网"]
        R1["Klarna / Affirm (via Stripe SPT)<br/>T+1 无追索权全额结算"]
        R2["PayPal Pay Later<br/>标准钱包费率内置 Pay-in-4"]
        R3["Slope / Hokodo / Balance<br/>B2B Net-30/60 无追索保理"]
    end

    U1 --> M1
    U2 --> M2
    M1 --> M2 --> M3
    M3 -- "B2C 高客单分期" --> R1
    M3 -- "B2C 轻客单钱包" --> R2
    M3 -- "B2B 账期采购" --> R3

    style Control fill:#0f172a,stroke:#10b981,color:#f8fafc
```

### 3.3 B2C/B2B 实时授信、无追索权放款与部分退货分期重算时序图

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as 买家 / B2B 采购员
    participant Gate as BNPL 与账期控制面
    participant Underwriter as Klarna / Affirm / Slope API
    participant Ledger as 商户 OMS & 应收总账

    Buyer->>Gate: 1. 提交 $1,200 购物车请求分期 / Net-60 结账
    Gate->>Gate: 2. 校验 Cart_AOV >= $75 且计算加权毛利率 (HTTP 403 门禁)
    alt 毛利率 < 2.2x MDR (如 5% 笔记本电脑)
        Gate->>Buyer: 3a. 隐藏商户贴息 0% 方案，切换为买家付息 APR 或 ACH
    else 毛利率充足 (>= 13%) 或切换买家付息
        Gate->>Underwriter: 3b. 发起实时软查询/KYB 核验并申请分布式借贷互斥锁 (HTTP 422)
        Underwriter-->>Gate: 4. 返回 100% 无追索权授信承诺号 + Reg Z / TILA 法定披露参数
        Gate->>Buyer: 5. 宿主 A2UI 渲染 TILA 还款表 / B2B 法人委托书并请求 Passkey 签名 (HTTP 451)
        Buyer->>Gate: 6. 完成硬件签名确认分期合约 (Mandate Signed)
        Gate->>Underwriter: 7. 锁定放款令牌，T+1 向商户全额划拨无追索权净额 (HTTP 409)
        Note over Buyer,Ledger: 10天后：买家发生 $300 部分退货 (Partial RMA)
        Buyer->>Gate: 8. 发起部分退货申请 ($300)
        Gate->>Underwriter: 9. 严禁直接退现，调用 Loan Adjustment 优先冲抵未还本金并重算剩余期数
        Underwriter-->>Buyer: 10. 推送更新后的剩余分期账单 (每期还款额自动下调)
    end
```

---

## 📊 四、消费 `BNPL` 与企业 `B2B Trade Credit` 四大路线横向选型决策矩阵

| 评估维度 | `Klarna / Affirm` (经由 `Stripe SPT / Adyen`) | `PayPal Pay Later` (`Pay in 4 / Monthly`) | `Slope / Hokodo / Balance` (B2B Net-Terms) | `SAP Taulia / TreviPay` (企业供应链金融) |
|---|---|---|---|---|
| **核心适用客群与额度区间** | B2C 零售、奢品、航旅（`$75 – $15,000`） | B2C 全球轻中客单零售（`$30 – $1,500`） | B2B 电商批发、SaaS 年付分期（`$1,000 – $250,000`） | 跨国大企业大宗直采与经销商授信（`$50,000 – $10M+`） |
| **商户回款时效与坏账追索权** | **`T+1 / T+2` 全额回款，100% 无追索权** | **实时到账 PayPal 商户余额，100% 无追索权** | **`T+1` 银行电汇全额垫付，100% 无追索权** | 可选无追索权保理或带信用险的自营资产池 |
| **实时风控与反连环借贷能力** | 实时征信软查询 + 开放银行流水 + 设备指纹互斥 | 基于 4 亿+ PayPal 历史交易图谱毫秒级秒批 | 秒级企业 `KYB (LEI/EIN)` + 实时企业网银现金流核验 | 基于 ERP 历史付款准时率（`DBT`）与邓白氏评级 |
| **薄利商品毛利保护机制** | 支持按 SKU 动态切换 **0% 商户贴息 vs. 买家付息 APR** | 标准钱包费率内置，无额外高额贴息倒挂风险 | 支持把账期贴现息动态加价为买方融资费（`Buyer Fee`） | 支持 `2/10 Net 30` 动态早付折扣与浮动利率传导 |
| **官方参考费率 (`official_list_price`)** | **`~3.29%–5.99% + $0.30`**（买家付息档可低至 `~1.8%`） | **`~3.49% + $0.49`**（含在标准 PayPal 收单费内） | **`~2.1%–3.8% / 30天账期`**（按买方风险分层） | 企业级年费 + **`SOFR + 150–300 bps`** |

---

## 🧪 五、转化率/毛利保护测算与 7-Card 基准测试报告（4:5 Portrait 标准映射）

> **数据来源与诚实性声明（Provenance Disclosure）**：
> - 各平台官方公开挂牌费率标注为 `official_list_price`；
> - 控制面策略拦截率与季度毛利保护收益基于 `lab/webiq_commerce_demo.py` 中的确定性算子 `evaluate_ecommerce_bnpl_trade_credit_round589_policy`（默认季度多 Agent 连环透支与 B2B 裸授信坏账、薄利标品免息贴息倒挂、以及无权代理拒付与退货套现风险池 `$470,000`），明确标注 `provenance = "synthetic"`、`independently_reproduced = False`。

```chart
{
  "data": {
    "values": [
      { "scenario": "1. 无毛利门禁全量开放 0% BNPL + B2B 自营裸授信", "category": "季度贴息倒挂、B2B 坏账与退货套现损耗 ($K)", "value": 470.0 },
      { "scenario": "2. 仅启用基础第三方 BNPL 插件 (无毛利路由与 KYB 签名)", "category": "季度贴息倒挂、B2B 坏账与退货套现损耗 ($K)", "value": 368.0 },
      { "scenario": "3. 2.2x 毛利路由 + T+1 无追索保理 + 本金优先重算 (HTTP 409)", "category": "季度贴息倒挂、B2B 坏账与退货套现损耗 ($K)", "value": 263.2 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "启用 2.2x 毛利门禁与 T+1 无追索权 B2B 保理后季度净省 $206.8K (-44%)",
    "subtitle": "Quarterly BNPL MDR Bleed, B2B Bad-Debt & RMA Cash-Out Loss ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 视觉报告标准映射（`EvaluateEcommerceBnplTradeCreditRound589`）

| 卡片编号 | 卡片标题（Headline-as-Finding） | 核心定量/架构结论 |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · AGENT BNPL & B2B NET-TERMS`)** | **2.2x 毛利动态路由 + T+1 无追索权 B2B 保理将季度贴息倒挂与坏账损耗压降 44%（净省 `$206,800`）** | 在 `$470,000` 季度风险池基准下，通过 `HTTP 422 / 403 / 451` 三级门禁将净成本锁定在 `$263,200`（`mandate_token = "bnpl_trade_credit_round589_optim_409"`）。 |
| **Card 2 (`2 / 7` · `SCENARIO: $1,200 LAPTOP & $45K B2B PO`)** | **拦截 4.5% 薄利电脑免息贴息倒挂，并强制 `$45k Net-60` 订单通过无追索保理与 CFO 签名** | 动作判定：`Confirm`（`HTTP 409`），薄利电脑自动切换买家付息分期，B2B 订单 `T+1` `100%` 无追索回款。 |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 组确定性门禁全覆盖：基线 `200`、连环透支/自担坏账 `422`、贴息毛利倒挂 `403`、无权 KYB/漏 TILA `451`、最优 `409`** | 单元测试 `test_ecommerce_bnpl_trade_credit_round589_selection` 100% 通过，零外部 API 依赖。 |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **输入契约 `EcommerceBnplTradeCreditRound589PolicyInput` 与算子 `evaluate_ecommerce_bnpl_trade_credit_round589_policy`** | 严格按 `451 -> 403 -> 422 -> 409 -> 200` 优先级返回确定性 JSON 载荷。 |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **负数风险池自动归零保护与多维违规并发时的最高监管等级（`451 > 403 > 422`）抢占测试** | 任何无权法人绑定或漏展 `Reg Z / TILA` 披露即便开启优化开关仍 100% 触发 `HTTP 451` 熔断。 |
| **Card 6 (`6 / 7` · `LATENCY`)** | **本地内存级毛利水位校验与分期路由耗时 `< 0.15ms`（远低于 `300ms` 外部征信软查询 RTT）** | 提前在本地拦截低毛利免息请求，避免无效发起外部保理 API 调用。 |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: 高客单零售、3C 分层分期与 B2B 敏捷批发；`⛔ Not for`: 烟草/博彩等禁贷品类** | 明确标注 `provenance: "synthetic"` 与 `independently_reproduced: False`。 |

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **【毛利红线门禁 (`HTTP 403`)】** 是否已在结账路由层配置确定性校验：仅当 `Cart_AOV >= $75` 且 `Weighted_Gross_Margin_Pct >= 2.2 * BNPL_MDR_Pct` 时才展示商户贴息 `0% APR` 方案，薄利 SKU 自动降级为买家付息分期或 `PayPal Pay in 4 / ACH`？
- [ ] **【防连环借贷与无追索保理锁 (`HTTP 422`)】** B2C 分期是否已启用跨会话并发借贷频率锁（同一买家 15 分钟内最多 1 笔待批申请）？B2B `Net-30/60` 账期是否已强制接入 `Slope / Hokodo / Balance` 等 `100%` 无追索权买断保理，杜绝商户自担坏账？
- [ ] **【法人授权与 `Reg Z / TILA` 强披露 (`HTTP 451`)】** B2B 赊购订单是否强制校验 `20位 LEI / EIN` 与下单人 `Entra ID` 财务签字权额度（超限强制 CFO 带外 `Passkey` 签名）？B2C 分期是否由宿主原生 `A2UI` 弹出标准 `TILA` 信贷成本披露框？
- [ ] **【部分退货本金优先冲减与重算】** 当带有未结清分期的订单发生部分退货（`Partial RMA`）时，OMS 是否已物理禁用直接向买家银行卡退现，强制调用 `Loan Adjustment API` 优先冲减剩余贷款本金并重算后续各期应还金额？
- [ ] **【发货后触发起息（`Capture-on-Shipment`）】** 预售或定制商品分期下单时，是否确保仅执行 `Authorize` 锁定额度，直至 WMS 回传真实物流揽收单号后才调用 `Capture` 正式起算买家还款日历？
