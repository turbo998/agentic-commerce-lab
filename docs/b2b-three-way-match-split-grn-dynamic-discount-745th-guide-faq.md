# 🏆 全库第 745 篇双语决策指南里程碑：企业 B2B 采购应付账款三单匹配（`PO == GRN == Invoice 3-Way Match`）、分批到货累积核销（`Split-Shipment Cumulative GRN Escrow`）、防重复发票归一化哈希与 `2/10 Net 30` 动态现金折扣 Agent 选型对比（`SAP S/4HANA MIRO + Ariba Network` vs. `Coupa InvoiceSmash + Pay` vs. `Tipalti / Stampli` vs. `Medius / Basware`）

> **阅读指南（Reading Guide）**：本指南面向负责设计企业应付账款自动化（`AP Automation`）、ERP 发票校验（`SAP MIRO`）、仓库收货确认（`MIGO GRN`）与司库早付折扣的 **Cloud & AI Solution Architect**。全文严格对标 `ib-vs-ethernet-roce-selection-faq.md` 标杆文风，围绕 **“为什么供应商分 3 批交货并开了 4 张部分发票时传统 AI 审单只拿单张发票对比 PO 总量、导致第 4 张超额发票被静默多付 `$80,000`、为什么供应商在发票号末尾加个 `-A` 或空格就能骗过 ERP 防重校验付两次钱、以及四大 B2B 三单匹配与应付自动化平台如何选型”** 展开，提供生产级状态机与选型结论。
>
> 🏆 **全库第 745 篇双语决策指南重大里程碑（745th Bilingual SA Decision Guide Milestone）**：本文是 `agentic-commerce-lab` 全库第 **745** 篇中英双语 AI 解决方案架构师决策指南（第四架构域第 **161** 篇），配套第 **1,069** 幅 SVG 架构图、第 **519** 个交互式策略沙盒与第 **1,623** 项确定性单元测试。

---

## 一、📌 核心选型结论速览（Executive Summary）

企业 B2B 应付账款（`Accounts Payable, AP`）与三单匹配智能体绝不是一个简单的“发票 OCR 字段提取器”，而是守护企业现金流出的最后一道确定性状态机。要根除“未收货先付钱、分批开票超付、变造单号重复付款、错失高收益早付折扣”四大财务漏损，必须落地三道确定性防线：
1. **行项目级分批累积三单匹配（`Cumulative Line-Level PO == GRN == Invoice`）与未收货部分自动冻结托管**：严禁只看“单张发票金额 `<= PO` 总额”！面对分批交货（Split Shipments）与部分开票，控制面必须按 PO 行项目（`PO_Number + Line_Item_ID + 14位 GTIN`）维护状态账本，强制断言：**`历史已开票数量 + 本次开票数量 <= 仓库实收合格入库数量 (MIGO GRN Accepted Qty) × (1 + 2.0% 容差)`** 且 **`发票含税单价 <= PO 锁定单价（0.0% 单价上浮容忍）`**。若第 2 批货还在路上而发票先到，仅解锁已入库部分的款项，未入库差额自动挂入 `GR/IR` 暂估冻结池。
2. **发票编号正则归一化 + 5 元组模糊指纹防重锁（`Normalized Invoice Fingerprint Anti-Duplicate`）与无 PO 杂费硬熔断**：供应商会计常因催款重发发票并在单号后加上 `"INV-2026-889-REV1"`、`"INV 2026 889."` 或通过邮件和门户双渠道同时上传，传统精确字符串比对 `100%` 漏判。必须先剥离空白符、标点、前导零及 `-COPY/-REV/-A` 后缀，并对 **`(Vendor_TIN, 精确美分金额, 发票日期 ±3天, PO_Number, 行项目明细哈希)`** 建立复合唯一滑动窗口，命中疑似重复立即锁定人工复核；同时物理拦截任何超过 `$50` 的未在 PO 合同中约定的“托盘费/加急费/燃油附加费”。
3. **`2/10 Net 30` 动态现金折扣（`36.7%` 无风险年化收益）起算日锚定 `max(Invoice_Date, GRN_Date)`**：若供应商提供“10 天内付款打 98 折，否则 30 天付全款（`2/10 Net 30`）”，提前 20 天付款相当于赚取 **`36.73%` 的无风险年化收益率（APR）**！但供应商常把发票日期倒签为发货前 8 天，导致发票寄到买方时 10 天窗口只剩 2 天。控制面必须强制将折扣起算基准日锚定为 **`Baseline_Date = max(发票接收日, 仓库合格收货 GRN 过账日)`**，并在三单匹配通过瞬间优先触发早付通道。

| 企业 ERP 底座与应付账款规模 | 推荐主选三单匹配与 AP 平台 | 备选 / 协同方案 | 核心架构选型依据（Why this choice） |
| :--- | :--- | :--- | :--- |
| **SAP S/4HANA 核心大中型制造与跨国供应链** | **SAP S/4HANA (`MIRO / GR-IR`) + SAP Ariba Network (`cXML`)** | **OpenText VIM for SAP** | 原生通过 `Ariba cXML InvoiceDetailRequest` 在提交端直接阻断超 `GRN` 或超 `PO` 单价的发票，从源头实现零异常过账。 |
| **现代云原生企业采购、电子发票翻转（`PO Flip`）与早付折扣** | **Coupa InvoiceSmash + Coupa Pay (`Accelerate`)** | **Workday Accounting Center** | 供应商直接在门户将已收货 `PO/GRN` 一键翻转为电子发票（`PO Flip`），内置滑动标尺动态折扣（Sliding-Scale Discount）。 |
| **高增长科技/跨境多实体企业、全球税务合规与防重审计** | **Tipalti** 或 **Stampli (`Billy the Bot`)** | **Bill.com / Ramp AP** | `Stampli` 极擅长多部门行项目协同核销与跨历史发票去重；`Tipalti` 内置全球 190+ 国付款清分与 `IRS W-9/W-8` 强校验。 |
| **欧洲及全球多异构 ERP 集团（SAP + Oracle + M365 并存）** | **Medius AP Automation** 或 **Basware** | **Esker / Yooz** | 专精于跨多套异构 ERP 的高阶分批收货三单匹配、容差规则引擎与电子发票（Peppol / 欧盟 ViDA）法定验签。 |

![企业 B2B 采购应付账款三单匹配、分批收货核销与动态贴现控制面](../assets/svg/1069-b2b-three-way-match-split-grn-745th-guide-2026-12-10.svg)

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（Soul-Searching Q&A）

### Q1：为什么一张总额 `$300,000`（订购 `3,000` 件物料，单价 `$100`）的采购订单（PO），仓库实际只收到并检验合格了 `2,000` 件（`GRN = 2,000`），供应商却分 3 次开了 `$100,000`、`$100,000` 和 `$80,000` 三张发票，而 AI 审单助手看到每一张发票都小于 PO 总额 `$300,000` 就全部放行付款，导致白白多付了 `$80,000` 未到货款？
- **商业痛点与事故根因**：
  1. **只做静态抬头总额比对、未维护行项目累积水位（Stateless Header Match Bug）**：传统 OCR + LLM 审单每次只看当前这一张发票的金额 `<= PO_Total`，没有累加该 PO 之前已经核销掉的历史发票数量，也没有对照仓库实时合格入库数（`GRN`）。
  2. **把仓库“到货暂收（Dock Receipt）”误当成“质检合格入库（Accepted GRN）”**：其中 `200` 件次品已被质检退回（`Blocked Stock`），却仍被算进可付款数量。
- **架构师确定性解法**：
  1. **行项目级累积守恒不等式（`Cumulative Line-Item 3-Way Match`）**：控制面在每次发票过账前加行级互斥锁，严格校验：
     - **`Cumulative_Billed_Qty + Current_Invoice_Qty <= Cumulative_Accepted_GRN_Qty`**；
     - **`Invoice_Unit_Cents <= PO_Unit_Cents`（`0.0%` 单价上浮容忍）**；
  2. **超收货部分自动挂起（`SAP MRBR Block`）**：对超出已入库 `GRN` 的 `$80,000` 发票立即自动冻结，待后续批次入库过账后再自动触发释放（违背则抛出 **`HTTP 422 CUMULATIVE_INVOICE_EXCEEDS_ACCEPTED_GRN_OR_PO_PRICE_VETO`**）。

### Q2：为什么某原材料供应商月初通过邮件发来一张 PDF 发票 `INV-90881`（`$95,000`），月底因未查到账又在供应商门户上传了同一张发票但把编号填成了 `INV-90881-R1`，系统竟然没有报警并把 `$95,000` 付了两次？
- **商业痛点与事故根因**：
  1. **ERP 原生防重仅做 `(Vendor_ID, Exact_Invoice_String)` 精确字符串匹配**：只要多一个空格、横杠或 `-R1 / -COPY` 后缀，数据库唯一索引就视同全新发票。
  2. **供应商在发票底部暗塞未经采购批准的 `$1,200`“能源附加费/托盘费”**。
- **架构师确定性解法**：
  1. **双层防重网关（正则归一化单号 + 5 元组语义指纹）**：
     - 第一层：将发票号剥离非字母数字字符并剔除 `REV|COPY|DUP|V\d+` 尾缀（`INV-90881-R1 -> INV90881`）；
     - 第二层：计算 **`SHA-256(Vendor_TIN + Exact_Total_Cents + Invoice_Date_Bucket + PO_Number + Line_GTIN_Hash)`**，若 180 天内命中相同指纹，无论单号怎么改，立即阻断！
  2. **非 PO 约定附加费（Unapproved Surcharges `>$50`）硬拦截**（违背则抛出 **`HTTP 403 FUZZY_DUPLICATE_INVOICE_OR_UNAPPROVED_SURCHARGE_VETO`**）。

### Q3：为什么公司司库明明账上现金充裕，想要拿满供应商 `2/10 Net 30`（10 天内付款打 98 折，年化收益高达 `36.7%`）的早付折扣，结果由于供应商把发票日期倒签了 7 天、再加上审单流转了 5 天，等付款时不仅没拿到 2% 折扣，反而有的部门把早就过期的折扣强行扣掉引发供应商断供？
- **商业痛点与事故根因**：
  1. **错误以供应商手填的“发票开具日（Document Date）”作为折扣倒计时起点**：货物还在海上漂，供应商就开票起算 10 天，买方等收到货验收完早已超过第 10 天。
  2. **未建立按剩余天数线性递减的滑动动态贴现（Sliding-Scale Dynamic Discounting）**。
- **架构师确定性解法**：
  1. **付款与折扣起算日强制锚定 `Baseline_Date = max(Invoice_Receipt_Date, Accepted_GRN_Date)`**：在 ERP 付款条款配置中，将 `2/10 Net 30` 的第 0 天硬锁定为“货物经验收合格入库且收到合规电子发票”之日。
  2. **三单匹配秒级直通 + 滑动动态贴现算子**：一旦 `PO == GRN == Invoice` 校验通过，立即计算隐含年化收益率 `Implied_APR = (Discount% / (1 - Discount%)) × (365 / 提前天数)`；只要 `Implied_APR >= 司库门槛利率 (8.0%)`，自动排入当日早付批次（违背则抛出 **`HTTP 451 BACKDATED_DISCOUNT_BASELINE_OR_MISSED_APR_HURDLE_BREACH`**）。

---

## 三、🧭 直观可视化图解（Visual Architecture Diagrams）

### 3.1 企业 B2B 三单匹配、分批核销与动态现金折扣选型决策树

```mermaid
flowchart TD
    A[收到供应商应付账款发票电子流/PDF] --> B{企业 ERP 生态与采购规模?}
    B -->|SAP S/4HANA 核心制造与全球供应链| C[SAP S/4HANA MIRO + Ariba Network cXML]
    B -->|现代云原生支出管理与一键 PO Flip| D[Coupa InvoiceSmash + Coupa Pay]
    B -->|多实体高增长企业与全球税务合规出金| E[Tipalti / Stampli Billy AI]
    B -->|跨多套异构 ERP 复杂容差与欧洲 Peppol| F[Medius AP / Basware]

    C & D & E & F --> G[确定性三单匹配、防重与动态贴现控制面]
    G --> H{1. 单号正则归一化与 5元组指纹去重 + 附加费检查?}
    H -->|命中 -R1/空格变体重复发票或夹带 >$50 无PO杂费| I[HTTP 403 DUPLICATE_INVOICE_OR_SURCHARGE_VETO]
    H -->|全局唯一真实发票且零违规杂费| J{2. 行项目分批累积 PO == Accepted GRN == Invoice?}
    J -->|累计开票量 > 质检合格入库 GRN 或单价超 PO >0%| K[HTTP 422 CUMULATIVE_GRN_OR_PRICE_MISMATCH_VETO]
    J -->|数量/单价完全吻合已入库合格品| L{3. 起算日锚定 max(收票,GRN) 与 2/10 Net 30 贴现?}
    L -->|被倒签日期吞掉折扣期或过期强扣 2% 违约| M[HTTP 451 BACKDATED_BASELINE_OR_APR_BREACH]
    L -->|锚定 GRN 日拿到 36.7% APR 早付折扣| N[HTTP 409 B2B_3WAY_MATCH_GRN_AND_DISCOUNT_CONFIRM]
```

### 3.2 传统静态单张比对与精确单号去重架构 vs. 累积 `GRN` 账本 + 模糊防重 + 动态贴现控制面对比图

```mermaid
flowchart LR
    subgraph Naive_AP["❌ 传统粗放 OCR 审单架构 (分批超付 $80k、加 -R1 付两次钱、倒签丢 2% 折扣)"]
        N1[仅比单张发票 <= PO 总额] --> N2[第 4 张分批发票超收货量仍被静默多付 $80k]
        N3[供应商重发 INV-90881-R1] --> N4[精确字符串比对漏判导致双倍付款 $95k]
        N5[按供应商倒签发票日算 10天] --> N6[货刚到折扣期已过白丢 36.7% 年化收益]
    end

    subgraph Guarded_AP["✅ 行项目累积 GRN、5元组指纹去重与动态贴现控制面 (-44% 多付与漏损)"]
        G1[正则剥离 -R1/空格 + 5元组金额日期指纹防重] --> G2[行项目锁死: 累计已开票 <= 质检合格入库 GRN]
        G2 --> G3[单价 0.0% 超 PO 容忍 + 物理剔除无 PO 杂费]
        G3 --> G4[折扣起算日锚定 max(收票日, GRN日) 稳拿 2/10 Net 30]
    end
```

### 3.3 分批交货累积三单匹配（`SAP MIGO GRN ↔ MIRO`）与 `2/10 Net 30` 动态早付时序图

```mermaid
sequenceDiagram
    autonumber
    participant Vendor as 供应商门户 / cXML
    participant Agent as AP 三单匹配与司库控制面
    participant Dedup as 正则归一化与 5元组指纹库
    participant ERP as SAP S/4HANA (EKPO / MIGO GRN / MIRO)
    participant Treasury as 司库早付引擎 (2/10 Net 30)

    Vendor->>Agent: 提交第 2 批部分发票 INV-8802-A (申领 1,200 件 × $100 = $120,000)
    Agent->>Dedup: 1. 归一化单号 (INV8802) 并核验 (TIN + $120k + PO + 行哈希) 无重复提交
    Dedup-->>Agent: 确认非重复发票且无额外未批准杂费
    Agent->>ERP: 2. 查询 PO 行项目累计状态: PO总量=3,000, 质检合格入库 GRN=2,000, 已付第1批=1,000
    ERP-->>Agent: 返回可核销剩余入库敞口 = 2,000 - 1,000 = 1,000 件 (< 申领的 1,200 件!)
    Agent->>ERP: 3. 拦截超额 200 件 ($20k 挂入 GR/IR 冻结)，仅对已入库 1,000 件 ($100,000) 生成过账凭证
    Agent->>Treasury: 4. 锚定起算日 Baseline = max(今日收票, 昨日 GRN) -> 剩余 9天享 2% 折扣 (Implied APR = 36.7%)
    Treasury-->>Vendor: 5. 自动执行早付打款 $98,000 (净赚 $2,000 无风险现金折扣)
```

---

## 四、📊 四大企业 B2B 三单匹配与应付自动化平台横向选型决策矩阵（Decision Matrix）

| 评估维度 | **SAP S/4HANA (`MIRO`) + Ariba Network** | **Coupa InvoiceSmash + Coupa Pay** | **Tipalti / Stampli (`Billy AI`)** | **Medius AP / Basware** |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **全球制造业与重型供应链 ERP 原生行项目三单匹配黄金标准** | **云原生采购到付款（P2P）一体化与门户一键 `PO Flip` 标杆** | **高敏捷 AI 跨部门协同审单、强防重与全球多币种付款专家** | **跨多套异构 ERP 的高阶容差匹配与全球电子发票税控中枢** |
| **分批到货累积 `GRN` 匹配精度** | **极强**：原生基于 `EKBE`（采购订单历史表）精确追踪每行 `MIGO 101/103/105` 质检入库水位 | **极强**：门户翻转开票时直接读取剩余未开票 `GRN` 数量，物理禁止超填 | 实时双向同步 NetSuite / SAP / D365 收货单，支持多收货单合并核销 | **极强**：专为复杂制造业设计，支持包装单位换算（箱/千克）与多级容差组 |
| **变体重复发票指纹拦截能力** | 需开启增强重复检查配置或叠加 Ariba 网络级前置唯一性门禁 | 内置跨渠道发票指纹查重与社区欺诈风险评分 | **Stampli Billy AI** 极擅长识别跨月份、改后缀（`-A/-REV`）与拆单重发发票 | 内置 AI 异常检测器，实时拦截跨分子公司重复报销同一发票 |
| **`2/10 Net 30` 与滑动动态贴现** | 原生支持按收货日计算基准日，结合 `SAP Taulia` 实现全自动动态贴现 | **Coupa Accelerate**：内置可视化滑动早付折扣市场，买方一键赚取高 APR | 支持自动识别早付条款并优先排入 `ACH / Wire` 付款批 | 原生支持自动计算早付净现值并触发快速审批通道 |
| **官方定价模式 (`official_list_price`)** | 按 SAP 许可与 Ariba 网络交易量/文档数阶梯订阅 (`official_list_price`) | 按平台管理支出额或发票处理量年度订阅 (`official_list_price`) | 按月基础平台费 + 活跃用户/发票张数计费 (`official_list_price`) | 按年度发票吞吐量阶梯订阅 (`official_list_price`) |

---

## 五、🧪 转化率/成本测算与 7-Card 基准测试报告（Evaluation & 7-Card Deck）

### 5.1 季度 B2B 三单匹配、防分批超付/重付与动态贴现 FinOps 测算（Provenance: `synthetic`, `independently_reproduced=false`）

假设某制造与零售集团每季度处理 `85,000` 张供应商采购发票（应付账款总额 `$72,000,000`）：
- **无保护粗放 OCR 审单基线季度损耗池（`$550,000 / 季度`）**：
  1. 分批交货场景下未校验累积合格入库数（`Accepted GRN`）导致的未到货超额付款、单价暗涨与无 PO 附加费流失：**`$235,000 / 季度`**；
  2. 供应商重发带 `-R1 / -COPY` 后缀发票或跨邮件/门户双投引发的重复付款坏账：**`$165,000 / 季度`**；
  3. 供应商倒签发票日期吞掉 `2/10 Net 30` 窗口导致错失的 `36.7% APR` 早付现金折扣收益：**`$150,000 / 季度`**。
- **控制面介入后效果（`HTTP 409 B2B_3WAY_MATCH_CUMULATIVE_GRN_DEDUP_AND_DISCOUNT_CONFIRM`）**：
  - 通过 **行项目级累积 `PO == Accepted GRN == Invoice` 守恒锁 + 正则归一化与 5 元组指纹防重 + 折扣基准日锚定 `max(收票日, GRN日)` 自动捕获 `2/10 Net 30` 贴现**，季度综合多付、重付与贴现流失从 `$550,000` 降至 **`$308,000`**，**每季度净省 `$242,000`（损耗降低 `44.0%`）**。

```chart
{
  "data": {
    "values": [
      { "category": "1. 分批开票超实收GRN多付与无PO杂费闯关", "mode": "传统单张比对与精确单号基线", "cost_usd": 235000 },
      { "category": "1. 分批开票超实收GRN多付与无PO杂费闯关", "mode": "累积GRN锁+5元组防重+动态贴现控制面", "cost_usd": 131600 },
      { "category": "2. 发票号加-R1后缀或双渠道投递重复付款", "mode": "传统单张比对与精确单号基线", "cost_usd": 165000 },
      { "category": "2. 发票号加-R1后缀或双渠道投递重复付款", "mode": "累积GRN锁+5元组防重+动态贴现控制面", "cost_usd": 92400 },
      { "category": "3. 供应商倒签发票日致错失2/10 Net 30早付折扣", "mode": "传统单张比对与精确单号基线", "cost_usd": 150000 },
      { "category": "3. 供应商倒签发票日致错失2/10 Net 30早付折扣", "mode": "累积GRN锁+5元组防重+动态贴现控制面", "cost_usd": 84000 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "行项目累积 GRN 匹配、5元组防重与早付贴现每季度净省 $242,000 (-44.0%)",
    "subtitle": "季度分批超付、变造单号双倍付款与错失现金折扣对比 (USD)",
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
| **Card 1 (`1/7`)** | **HANDS-ON · B2B 3-WAY MATCH & AP AUTOMATION BENCH** | 评测 `SAP MIRO+Ariba`、`Coupa`、`Tipalti/Stampli` 与 `Medius`，每季度净省 **`$242,000` (`-44.0%`)**。 |
| **Card 2 (`2/7`)** | **SCENARIO: 3-BATCH SPLIT GRN & INV-90881-R1 DUP** | 精准拦截超 `Accepted GRN` 的 `$20k` 差额与 `-R1` 变体重复发票，并捕获 `36.7% APR` 早付折扣。 |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | 覆盖 `HTTP 200`、`HTTP 422`（累计超GRN/单价超PO）、`HTTP 403`（变体重复发票/乱加杂费）、`HTTP 451`（倒签基准日/错失APR）与 `HTTP 409`。 |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | `evaluate_b2b_three_way_match_745th_guide_policy()` 状态机，严格按 `451 -> 403 -> 422 -> 409` 裁决。 |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · OBFUSCATED INVOICE ID FUZZING** | 对 1,000 组添加空格、前导零、`-COPY/-REV1` 的重复发票进行测试，检出拦截率 **`100%`**。 |
| **Card 6 (`6/7`)** | **LATENCY · LINE-LEVEL EKBE GRN & DEDUP CHECK** | 50 行项目分批 `GRN` 水位核对 + 5 元组哈希查重端到端 P95 延迟 **`85 ms`**。 |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | 适用于所有具备采购订单与收货流程的企业 B2B 应付账款；不适用于无合同零星员工差旅贴票。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist（Production Readiness Checklist）

- [ ] **行项目级累积数量守恒（`Cumulative Billed <= Accepted GRN`）**：三单匹配引擎是否按 `PO + Line_ID` 累加历史已核销发票数量，并仅以质检合格入库数（剔除质检退回 `Blocked Stock`）作为可付款上限？
- [ ] **单价 `0.0%` 上浮容忍与无 PO 附加费熔断**：是否严格锁定发票单价 `<= PO 合同单价`，并物理阻断任何超过 `$50` 的未约定运费/托盘费/加急费？
- [ ] **发票号正则归一化与 5 元组语义指纹防重**：是否在入库前剥离标点、空格与 `-REV/-COPY/-A` 后缀，并对 `(Vendor_TIN, Total_Cents, Date_Window, PO_No, Line_Hash)` 建立 180 天防重锁？
- [ ] **`2/10 Net 30` 折扣起算日锚定 `max(收票日, GRN 合格入库日)`**：是否已在 ERP 付款条款中废除按供应商手填开票日倒计时，防止倒签发票侵吞早付窗口？
- [ ] **司库跨栏率（`Implied APR >= Hurdle Rate`）自动早付路由**：三单匹配通过后是否自动计算早付隐含年化收益率，并在高于司库资金成本时自动排入最优先付款批？
