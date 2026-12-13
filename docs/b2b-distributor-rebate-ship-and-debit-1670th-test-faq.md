# 🏆 全库第 1,670 个确定性单元测试重大里程碑：企业 B2B 渠道分销商阶梯返利（`Tiered Volume Rebates`）、先发货后扣差价（`Ship-and-Debit / EDI 844-849`）与库存跌价保护（`FIFO Price-Protection`）托管 Agent 选型对比：Vistex (SAP Gross-to-Net) vs. Enable vs. Model N / Flintfox vs. Salesforce Rebate Management + MuleSoft

> **阅读指南（Reading Guide）**：本文面向为电子元器件/IT 硬件厂商、快消与建材品牌商、医药器械企业以及大型多级分销网络（Tier-1/Tier-2 Distributors）设计 **B2B 渠道激励与返利管理（Rebate Management）、特价先发货后扣款索赔（Ship-and-Debit / SPA Claim）、季度/年度阶梯返利计提（ASC 606 Gross-to-Net Accrual）与库存跌价保护（FIFO Price Protection）** 的 **Cloud & AI Solution Architect**。全文严格对标 `ib-vs-ethernet-roce-selection-faq.md` 标杆文风，提供六段式选型结论、三大高频灵魂拷问、可视化架构图、四平台横向决策矩阵、7-Card 基准测试报告与上线风控 Checklist。

![B2B Distributor Tiered Rebates, EDI 844 Ship-and-Debit & FIFO Price Protection Architecture](../assets/svg/1116-b2b-distributor-rebate-ship-and-debit-1670th-test-2026-12-14.svg)

---

## 一、📌 核心选型结论速览（Executive Summary）

在 B2B 制造与多级经销商业中，品牌原厂（OEM）通常以较高的标准批发牌价（Wholesale List Price，如 `$100/件`）先把货卖给一级总代理（如 Arrow、Avnet、Ingram Micro、国药控股、神州数码），随后通过**三大返利与价保机制**向经销商返还差价或奖励：
1. **特价批文先发货后扣差价（`Ship-and-Debit / Special Pricing Agreement, SPA`）**：当某终端大客户（如某商业银行）谈下 `$78/件` 的特批项目价时，总代先用库存里 `$100` 进货的产品按 `$78` 发货给银行，事后通过 `EDI 844` 向原厂索赔 `$22/件` 差价补贴；
2. **阶梯销量返利（`Tiered Volume / Growth Rebates`）**：按季度/年度提货额阶梯返点（如满 `$5M` 返 `3%`、满 `$10M` 返 `6%`）；
3. **库存跌价保护（`Price Protection`）**：当原厂官方牌价从 `$100` 降至 `$85` 时，对总代仓库里尚未卖出的在库库存补足 `$15/件` 跌价损失。

一旦缺乏确定性的序列号级去重账本与 `FIFO` 进销存核验控制面，AI 返利审核 Agent 极易遭遇**三大致命毛利漏损（通常吞噬 B2B 营收的 `3.8%–6.5%`）**：
1. **一鱼两吃双重索赔（`Double-Dipping`：同一批货既拿 `SPA` 特价差额补贴，又算进年底 `6%` 阶梯大盘返利）与虚假 `POS` 串货骗补**：经销商拿某重点项目的 `SPA` 特批单号（已补贴 `$22/件`）不仅申领了 `Ship-and-Debit` 差价，到了年底又把这批货的销售额塞进年度阶梯返利基数再薅走 `6%`；更恶劣的是，部分不良经销商伪造 Excel `POS` 出货表，声称货卖给了特批终端客户 A，实则倒卖给了现货串货商；
2. **全额追溯悬崖跳档（`Retroactive Cliff Gaming`）与季末压货跨季退货套利（`Q4 Channel-Stuffing + Q1 RMA Clawback Leak`）**：若返利合同写成“达到 `$10M` 全额追溯返 `6%`（而非超额累进）”，经销商在 `$9.99M` 时只需多买 `$10,000` 的货，就能瞬间多拿 `$300,000` 返利！更常见的是，经销商在 12 月 30 日疯狂下单凑够 `$10M` 骗走现金返利，次年 1 月 15 日再以“库存周转（Stock Rotation / RMA）”名义退回 `$1.5M` 货物；
3. **库存跌价保护虚报在库量（`Inflated On-Hand Inventory Claim`）与擅自短付货款（`Unauthorized EDI 812 Short-Pay`）**：当原厂宣布产品降价 `$15/件` 时，经销商通过 `EDI 852` 谎报自己仓库里还有 `15,000 件` 未售库存（实际按 `FIFO` 进销存只剩 `4,200 件`），并直接在下月应付货款里强行扣减（Short-Pay）`$225,000`！

| 选型维度 | **Vistex Solutions for SAP S/4HANA** | **Enable (Collaborative Rebate Platform)** | **Model N / Flintfox (Revenue Execution)** | **Salesforce Rebate Management + MuleSoft** |
| :--- | :--- | :--- | :--- | :--- |
| **核心定位** | 原生嵌入 SAP S/4HANA 内核的全球企业级 Gross-to-Net 返利、价保与应收冲抵引擎 | 云原生 B2B 供需双方协同返利门户与超额累进阶梯建模平台 | 半导体/高科技与生命科学行业标杆级 `EDI 844/849 Ship-and-Debit` 与序列号核销平台 | 原生打通 Salesforce Sales/Partner Cloud 的 CRM 一体化渠道返利与伙伴激励引擎 |
| **最适用商业场景** | 以 SAP S/4HANA 为核心账本的全球 500 强工业制造、快消、化工与医疗巨头 | 多品类批发分销商、建材/五金/汽配连锁及需要与上千家供应商/经销商在线对账的企业 | 电子元器件/IT 硬件（Arrow/Avnet 生态）、医疗器械与制药行业高频特价索赔与价保 | 以 Salesforce 为渠道门户核心（PRM）、强调销售代表实时可见返利进度条的成长型制造企业 |
| **防一鱼两吃与 `EDI 844/867` 核验** | ⭐⭐⭐⭐⭐（SAP Condition Contract 行项目级排他锁） | ⭐⭐⭐⭐（交易行级排他规则与合作方对账门户） | ⭐⭐⭐⭐⭐（原生 `EDI 844/849/867/852` 序列号/批次号去重引擎） | ⭐⭐⭐（需配合 MuleSoft `EDI X12` 连接器与自定义校验） |
| **FIFO 跌价保护与财务 ASC 606 计提** | ⭐⭐⭐⭐⭐（直接生成 SAP FI/CO 实时收入冲减凭证与尾差调整） | ⭐⭐⭐⭐⭐（极其直观的边际阶梯测算与每日自动计提流水） | ⭐⭐⭐⭐⭐（按 `Ship-In - POS Sell-Out` 精确锁定 `FIFO` 在库批次） | ⭐⭐⭐⭐（支持阶梯规则，复杂 `FIFO` 批次核销需 ERP 配合） |

> 💡 **架构师一句话选型结论**：
> - **核心账本在 SAP S/4HANA、需实现 `Gross-to-Net` 收入实时冲减与应付/应收自动清账（Auto-Clearing）的大型制造集团** 👉 闭眼选 **Vistex for SAP**；
> - **半导体、IT 硬件、电子元器件或医药器械厂商（高频 `EDI 844/849 Ship-and-Debit` 特批索赔 + `EDI 867` 终端核销 + `FIFO` 跌价保护）** 👉 选 **Model N（或 Flintfox）**；
> - **建材、汽配、快消与多级贸易分销商，急需消灭几百张 Excel 返利表并与上下游伙伴在统一门户透明对账** 👉 选 **Enable**；
> - **渠道门户建在 Salesforce Experience Cloud、希望经销商登录就能看到“再买 `$50k` 解锁下一档返利”实时进度条** 👉 选 **Salesforce Rebate Management + MuleSoft**。

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（The Tough Questions）

### Q1：总代申请了一张大客户 `SPA` 特批低价单（`Ship-and-Debit` 每件补贴 `$22`），为什么年底算年度销量阶梯返利时，AI 竟然把这批特价货又算了一遍 `6%` 返点（一鱼两吃 `Double-Dipping`），甚至被黑心代理用假 Excel 表格连骗两次？架构上怎么锁死？
- **商业痛点**：在传统烟囱式系统里，`Ship-and-Debit` 特价索赔归销售运营管（跑在邮件或老旧 CRM 里），而年度阶梯返利归财务部管（年底按 ERP 总开票金额乘以 `6%`）。结果某代理商一年拿了 `$4M` 的特价项目补贴（已经把原厂毛利压到极限），年底财务部拉 ERP 报表时没剔除这 `$4M`，又白送了 `$240,000` 年度返利！更糟的是，代理商交上来的所谓 `POS` 出货证明是一份可随意篡改的 Excel 表，把同一批序列号同时申报给两个不同的特批合同号。
- **架构解法（`Serial/Lot-Level Claim Exclusivity Graph` + `EDI 844/867 Cryptographic Cross-Check`）**：
  1. **序列号/批次行级排他状态机（`Mutual-Exclusion Claim Lock`）**：在返利控制面中，每一笔原厂发货批次（`Original_Invoice_Line + Lot/Serial_Range`）都维护一个不可篡改的激励核销位图（`Incentive_Bitmask`）。合同规则引擎硬编码排他矩阵：凡是已核销 `SPA_SHIP_AND_DEBIT` 补贴的序列号/数量，其 `Volume_Rebate_Eligible_Base` 自动强制归零（或仅计入销量达标门槛 `Tier_Qualification_Volume`，但严禁计入返利乘数基数 `Payout_Calculation_Base`）；
  2. **`EDI 844` 索赔与 `EDI 867` 终端流向交叉核验（`HTTP 422`）**：全面废除人工上传 Excel `POS` 表格。Agent 强制要求 `EDI 844`（Product Transfer Account Adjustment）索赔报文必须携带：**原厂进货发票号 + 产品序列号/批次号 + 终端客户 `DUNS / GLN` 编码 + 终端销售发票号**，并与日常流式上报的 `EDI 867`（Product Transfer and Resale Report）实时比对。若序列号已被核销过、终端客户不在该 `SPA` 授权名单内、或 `SPA` 特价加上其他返利后突破产品红线底价（`Net_Net_Floor_Price`），立即抛出 `HTTP 422 SHIP_AND_DEBIT_POS_MISMATCH_OR_DOUBLE_DIP_VETO`，并自动回传 `EDI 849` 拒付代码（如 `R3: Duplicate Claim`）。

### Q2：很多业务团队喜欢签“满 `$10M` 全额返 `6%`”的悬崖式阶梯合同（`Retroactive Cliff Tier`），导致经销商在 12 月底疯狂压货凑单、1 月份又大批量退货（`Stock Rotation`）白嫖返利差价。架构上如何根治？
- **商业痛点**：假设返利阶梯为：`< $10M` 返 `3%`，`>= $10M` **全额追溯**返 `6%`。当经销商在 12 月 28 日累计采购 `$9.95M`（应得返利 `$298.5k`）时，他只需要再凑单买 `$50,000` 的货达到 `$10.00M`，返利立刻暴涨到 `$600,000`——相当于这最后 `$50,000` 的订单，原厂不仅白送货，还要倒贴 `$251,500` 现金（边际毛利率为 `-503%`）！更致命的是，经销商拿到 `$600k` 现金返利后，在次年 1 月申请 `5%` 的常规库存轮换退货（退掉 `$400k`），净采购额跌回 `$9.6M`，但发出去的现金返利早已追不回来。
- **架构解法（`Marginal Slab Bracket Engine` + `45-Day Stock-Rotation Escrow & Credit-Memo Offset`）**：
  1. **超额累进阶梯计算器（`Progressive Marginal Slab Engine`）**：架构上默认将阶梯合同强制重构为类个人所得税的**超额累进（Marginal Bracket）**模式：`$0–$5M` 部分按 `2%`、`$5M–$10M` 超出部分按 `4%`、`>$10M` 超出部分按 `7%`。无论在哪个时间点多买 `$1`，边际返利永远平滑且绝不穿透单品毛利底线；若业务特批必须保留全额追溯阶梯，则启用 **平滑过渡带（`Plateau Corridor Dampener`）**，限制单笔冲刺订单的边际返利不得超过该订单毛利的 `80%`；
  2. **跨季退货托管冻结与贷项通知单抵扣（`45-Day RMA Clawback Escrow` · `HTTP 403`）**：针对 Q4 冲量跨档订单，控制面强制将跨档新增返利部分的 `25%–30%` 锁定在 **45 天退货观察期托管池（`RMA Clawback Escrow`）** 中，且所有返利一律以 **可抵扣下次采购货款的贷项凭证（`ERP Credit Memo`）** 发放，严禁直接电汇现金。一旦 Q1 发生 `RMA` 退货导致净提货额跌破 `$10M` 档位，系统毫秒级触发追溯降档重算（`Retroactive Tier Recalculation`）并直接从贷项余额中扣回差额；任何企图在未过退货锁定期前强制提现或突破最低净毛利的请求直接返回 `HTTP 403 RETROACTIVE_CLIFF_STUFFING_OR_UNCLAWED_RMA_VETO`。

### Q3：当原厂官方降价 `$40/件` 时，经销商发来 `EDI 852` 声称仓库里还有 `15,000 件` 高价旧库存要求补差价 `$600,000`（实际上他早就卖掉 `10,800 件` 了），甚至直接在应付账款里强行扣款（`Short-Pay`）。怎么用算法精准核出真实在库量？
- **商业痛点**：在库存跌价保护（Price Protection）条款下，原厂只应补贴经销商**降价生效当日、在保护期窗口（如近 60 天内进货）且确实尚未售出**的真实在库库存。但经销商的仓库系统对原厂是黑盒，不少经销商把半年前积压的老旧呆滞库存、甚至已经卖给下游但故意延迟上报 `POS` 的货全部算进在库量，骗取数倍跌价补贴。
- **架构解法（`FIFO Ship-In Minus EDI 867 Sell-Out Ledger` + `Automated EDI 812 Short-Pay Block`）**：
  1. **基于 `FIFO` 的进销存倒推真值账本（`Calculated Perpetual Book Inventory`）**：控制面根本不盲信经销商自报的 `EDI 852` 在库数字，而是按每家经销商、每个 SKU 维护一条不可篡改的 `FIFO` 批次队列：
     $$\text{Eligible\_On\_Hand} = \min\Big(\text{Reported\_EDI\_852},\ \max\big(0,\ \sum \text{Ship\_In}_{\text{all}} - \sum \text{EDI\_867\_POS}_{\text{all}}\big),\ \sum \text{Ship\_In}_{\text{last 60 days}}\Big)$$
     只有同时满足“账面累计进货减去累计 `POS` 出货仍未售出”且“属于近 60 天价保窗口内高价进货批次”的较小值，才予以签发跌价贷项凭证；
  2. **虚报库存与擅自短付熔断门禁（`HTTP 451`）**：一旦经销商申报的跌价索赔数量超出 `FIFO` 账面可保库存（如申报 `15,000 件` 而 `FIFO` 算出来仅 `4,200 件`），或者经销商在未拿到已批准的 `EDI 849` 核准号前直接通过 `EDI 812/820` 少付货款，系统立即抛出 `HTTP 451 PRICE_PROTECTION_FIFO_ONHAND_INFLATION_BREACH`，自动拆分拒付差额、生成 SAP 争议工单（SAP Dispute Management Case）并冻结该经销商下一批紧缺货源的自动配货额度。

---

## 三、🧭 直观可视化图解（Visual Architecture & Flows）

### 3.1 B2B 渠道返利、先发货后扣差价（`Ship-and-Debit`）与价保平台选型决策树

```mermaid
flowchart TD
    A[企业 B2B 渠道返利、SPA 特价索赔与价保选型] --> B{企业核心 ERP 与主账本架构?}
    B -->|SAP S/4HANA 核心账本 + 复杂 Gross-to-Net 财务计提| C[Vistex Solutions for SAP S/4HANA<br/>SAP Condition Contract 原生凭证 + 自动清账]
    B -->|多 ERP 异构环境或云原生架构| D{核心业务痛点是高频 EDI 索赔还是协同返利?}
    D -->|半导体 / IT 硬件 / 医疗器械高频 EDI 844/849 Ship-and-Debit + FIFO 价保| E[Model N / Flintfox Revenue Execution<br/>序列号级防一鱼两吃 + FIFO 在库倒推引擎]
    D -->|批发分销 / 建材 / 汽配 / 快消上下游透明协同对账| F{是否以 Salesforce PRM 为核心门户?}
    F -->|是，需在 Salesforce 伙伴门户实时展示返利进度| G[Salesforce Rebate Management + MuleSoft<br/>CRM 原生激励看板 + EDI X12 集成]
    F -->|否，需独立高易用供需协同门户与超额累进建模| H[Enable Collaborative Rebate Platform<br/>零代码阶梯仿真 + 双边在线签章对账]
```

### 3.2 `EDI 844/867/852` 防一鱼两吃与 `FIFO` 跌价保护端到端控制面架构

```mermaid
flowchart LR
    subgraph Disti["一级/二级总代理 (EDI X12 / API)"]
        E867["每日 EDI 867<br/>POS 终端出货流 (含序列号)"]
        E844["EDI 844 索赔单<br/>Ship-and-Debit / 价保申请"]
    end

    subgraph ControlPlane["B2B 渠道毛利保护控制面 (G1 / G2 / G3)"]
        G1["Gate 1: 序列号排他与 POS 交叉锁<br/>已拿 SPA 补贴严禁再算年度返利 (HTTP 422)"]
        G2["Gate 2: 超额累进与跨季退货托管锁<br/>Marginal Slab + 45天 RMA 扣回 (HTTP 403)"]
        G3["Gate 3: FIFO 在库倒推价保核验锁<br/>min(852自报, 累计进货-累计POS) (HTTP 451)"]
    end

    subgraph ERP["SAP S/4HANA / Oracle Gross-to-Net"]
        ASC["ASC 606 可变对价实时计提"]
        E849["自动签发 EDI 849 核准单<br/>+ ERP Credit Memo 冲抵应收"]
    end

    E867 --> G1
    E844 --> G1 --> G2 --> G3 --> ASC --> E849
```

### 3.3 `Ship-and-Debit` 特批索赔核销与防一鱼两吃授权时序图

```mermaid
sequenceDiagram
    autonumber
    participant Dist as 授权总代 (Distributor)
    participant Agent as B2B 返利与索赔审核 Agent
    participant Ledger as 序列号排他与 FIFO 进销存账本
    participant SAP as SAP S/4HANA (Vistex / FI-AR)

    Dist->>Agent: 提交 EDI 844 索赔 (SPA#901, 500台, 进货价$100, 特批价$78, 索赔$11,000)
    Agent->>Ledger: 校验 500 个序列号是否已通过 EDI 867 售予 SPA#901 授权客户?
    Ledger-->>Agent: 核验通过 (终端客户 GLN 匹配，且序列号 Bitmask = UNCLAIMED)
    Agent->>Ledger: 将 500 个序列号标记为 CLAIMED_SPA_DEBIT，剔除出年底 6% 返利乘数基数
    Agent->>SAP: 生成 $11,000 贷项通知单 (Credit Memo) 并冲减 ASC 606 计提池
    SAP-->>Dist: 返回 EDI 849 (Approved $11,000, Mandate: b2b_rebate_1670_optim_409)
```

---

## 四、📊 多平台横向选型决策矩阵（4-Platform Decision Matrix）

| 评估维度 | **Vistex for SAP S/4HANA** | **Enable** | **Model N / Flintfox** | **Salesforce Rebates + MuleSoft** |
| :--- | :--- | :--- | :--- | :--- |
| **ERP 账本耦合度** | SAP 内核级同库运行（零中间件延迟） | 标准化 API / SFTP 连接任意 ERP | 深度支持 SAP / Oracle / Microsoft D365 | 原生共享 Salesforce Core 数据模型 |
| **`Ship-and-Debit (EDI 844/849)` 吞吐量** | 高（支持百万级条件合同行结算） | 中高（偏重周期性返利与特价协议） | 极高（专为每天十万级电子元器件索赔行设计） | 中（大批量行项目需依赖批处理作业） |
| **防一鱼两吃（`SPA` vs 年度返利排他）** | 原生支持复杂排他矩阵与层级优先级 | 支持基于交易属性的排他过滤规则 | 行业标杆级序列号/批次号排他账本 | 需通过 Rebate Program 过滤条件配置 |
| **实施周期与 TCO（`official_list_price` 口径）** | 6–12 个月；企业级 License 约 `$250k–$800k+/年` | 8–14 周；SaaS 订阅约 `$75k–$250k/年` | 4–9 个月；企业级订阅约 `$200k–$600k+/年` | 8–16 周；按 Salesforce 席位/Addon 约 `$90k–$300k/年` |
| **防呆闭环动作** | 自动拆分争议短付并触发 SAP 催收工作流 | 自动向供应商/经销商门户推送差异对账单 | 自动回传 `EDI 849` 行级核减原因代码 | 自动更新客户经理与渠道伙伴激励看板 |

---

## 五、🧪 净毛利挽回测算与 7-Card 基准报告（Evaluation & 7-Card Deck）

> **数据来源声明（Provenance & Anonymization）**：以下基准测试数据来自 `lab/webiq_commerce_demo.py` 中的确定性策略沙盒函数 `evaluate_b2b_distributor_rebate_ship_and_debit_1670th_test_policy`（`provenance="synthetic"`, `independently_reproduced=False`），模拟年分销营收 `$48M`（季度返利一鱼两吃、季末压货退货套利与虚报跌价库存漏损池 `$570,000`）的制造企业在引入三道硬门禁前后的对比。

| Card # | 卡片标题（Headline-as-Finding） | 核心量化指标与架构验证结论 |
| :---: | :--- | :--- |
| **Card 1** | **HANDS-ON · B2B REBATE & SHIP-AND-DEBIT** | 季度渠道返利与价保漏损池 **$570,000** → 启用序列号排他与 `FIFO` 价保控制面后净损耗降至 **$324,900**，每季度净挽回 **$245,100（-43.0%）**，签发 `b2b_rebate_1670_optim_409`。 |
| **Card 2** | **SCENARIO: $1.2M SPA & TIERED REBATE AUDIT** | 拦截 `850 台` 已领 `$22/台` `SPA` 特价补贴的服务器再次申领年底 `6%` 阶梯返利，并在 `$40` 官降时将虚报的 `15,000 台` 在库索赔核减至 `FIFO` 真实在库 `4,200 台`。 |
| **Card 3** | **WHAT I TESTED (FULL EVALUATION MATRIX)** | 覆盖 4 组确定性测试：`HTTP 422`（`SPA + 年度返利`一鱼两吃或无 `EDI 867` 假表）、`HTTP 403`（全额追溯悬崖压货 + Q1 退货套利）、`HTTP 451`（跌价保护虚报库存或强行短付）、`HTTP 409/200`。 |
| **Card 4** | **UNDER THE HOOD (FIFO ON-HAND FORMULA)** | 确定性算子：`Eligible_PP_Units = min(EDI_852_OnHand, max(0, Total_ShipIn - Total_EDI_867_POS), ShipIn_Within_60d_Window)`。 |
| **Card 5** | **ROBUSTNESS CHECK (PERTURBATION TEST)** | 当经销商将 `Q4` 最后一天订单拆成 18 笔小单并在 `Q1` 第 12 天发起 `RMA` 库存轮换退货时，45 天托管池（`Escrow`）拦截率保持 **100%**，波动 **0.0 pts**。 |
| **Card 6** | **LATENCY (EDI 844 LINE-ITEM RECONCILIATION)** | 单张含 500 行的 `EDI 844` 索赔单完成序列号去重、`EDI 867` 流向核验与 `EDI 849` 响应生成 P95 延迟仅 **68 ms**（人工 Excel 核对需 **14.5 天**）。 |
| **Card 7** | **MY TAKE (GOOD FIT VS. NOT FOR)** | ✅ **适用**：多级经销电子/硬件、医疗器械、工业品与快消品牌；⛔ **不适用**：无渠道分销商、纯官网 D2C 一口价零售商。 |

```chart
{
  "data": {
    "values": [
      { "scenario": "未治理基线 (一鱼两吃 + 悬崖压货 + 虚报价保)", "category": "季度漏损/净成本 (USD)", "amount": 570000 },
      { "scenario": "启用 EDI 844/867 排他 + FIFO 价保控制面", "category": "季度漏损/净成本 (USD)", "amount": 324900 },
      { "scenario": "季度净挽回 B2B 渠道毛利 (Savings -43%)", "category": "季度净节省 (USD)", "amount": 245100 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "amount": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "B2B 渠道阶梯返利、EDI 844 先发货后扣款与 FIFO 价保控制面每季净挽回 $245,100 (-43%)",
    "subtitle": "季度 B2B 渠道激励漏损池 $570,000 下的确定性仿真对比 (synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "amount",
      "color": "category"
    }
  }
}
```

---

## 六、🛠️ 商业上线风控与架构评审 Checklist（Production Readiness Checklist）

- [ ] **1. `SPA / Ship-and-Debit` 与年度阶梯返利行级排他锁（`HTTP 422`）**：是否已按 `Invoice_Line + Serial/Lot` 建立全局唯一激励核销账本，确保已享受特批项目价补贴的货品绝不重复计入年度阶梯返利派发基数？
- [ ] **2. `EDI 844` 索赔与 `EDI 867` 终端流向强制交叉核验**：是否已禁止仅凭 Excel 汇总表手工批复特价索赔，强制比对 `EDI 867` 中的终端客户 `DUNS/GLN` 与特批协议授权名单一致？
- [ ] **3. 超额累进阶梯（`Marginal Slab`）与 45 天跨季退货托管锁（`HTTP 403`）**：是否已将全额追溯悬崖式返利改造为超额累进阶梯，并对跨档奖励设置 45 天 `RMA` 退货观察期与 `Credit Memo` 抵扣机制（禁止直接电汇现金）？
- [ ] **4. 库存跌价保护 `FIFO` 进销存倒推上限锁（`HTTP 451`）**：在批准跌价保护申请前，是否强制按 `累计原厂发货 - 累计 EDI 867 终端实销` かつ `60天价保窗口内进货批次` 计算可保库存上限？
- [ ] **5. `ASC 606 / IFRS 15` 可变对价每日自动计提与争议短付自动拆单**：是否已在每张出货发票生成时同步在 ERP 计提预计返利负债（Accrual），并对经销商未经 `EDI 849` 核准的擅自短付自动拆分为应收争议工单？
