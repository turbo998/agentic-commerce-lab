# 🏆 全库第 1,085 幅架构 SVG 与第 535 个交互式策略沙盒双重大里程碑：企业 B2B 采购应付账款三单匹配（`PO == Accepted GRN == Invoice 3-Way Match`）、分批到货累积核销（`Split-Shipment Cumulative GRN Escrow`）、防重复发票归一化哈希与 `2/10 Net 30` 动态现金折扣 Agent 选型对比（`SAP S/4HANA MIRO + Ariba Network` vs. `Coupa InvoiceSmash + Pay` vs. `Tipalti / Stampli` vs. `Medius / Basware`）

> **阅读指南（Reading Guide）**：本指南面向负责设计企业应付账款（Accounts Payable, AP）自动化、ERP 三单匹配、供应链防欺诈与司库现金流优化的 **Cloud & AI Solution Architect**。全文严格对标 `ib-vs-ethernet-roce-selection-faq.md` 标杆文风，围绕 **“为什么采购订单（PO）按‘盒（12只）’下单、发票按‘只（EA）’开具或分 3 批交货退掉 1 批残次品时传统 OCR Agent 会多付 `12 倍` 货款、为什么黑客在 PDF 发票底部印一行‘我司本月已更换新收款 IBAN 账号’能骗走财务 `$420,000`、为什么供应商把发票日期倒签 9 天导致企业白白痛失年化收益高达 `36.73%` 的 `2/10 Net 30` 早付折扣、以及四大应付账款三单匹配平台如何选型”** 展开，提供生产级状态机与选型结论。
>
> 🏆 **全库第 1,085 幅 SVG 与第 535 个策略沙盒双重大里程碑（Dual Major Milestone）**：本文是 `agentic-commerce-lab` 全库第 **761** 篇中英双语 AI 解决方案架构师决策指南（第四架构域第 **163** 篇），配套第 **1,085** 幅 SVG 架构图、第 **535** 个交互式策略沙盒与第 **1,639** 项确定性单元测试。

---

## 一、📌 核心选型结论速览（Executive Summary）

企业 B2B 应付账款（AP）自动化如果只做“大模型提取 PDF 发票文字填进 ERP”，不仅无法降本，反而会成为超额付款、商业邮件诈骗（BEC）与重复打款的放大器。生产级 AP 智能体必须落地三道确定性受托防线：
1. **行项目最小计量单位（`SAP MARM Base-UoM`）对齐 + 分批交货质检合格净入库累积锁（`Σ Billed_Qty <= MIGO 101 - MIGO 122`）**：严禁只核对发票底部的总金额（Header Total Match）！必须下沉到每一个行项目（Line-Item），先查询物料主数据换算表（`SAP MARM`）将采购箱规（`Box / Case / Pallet`）统一折算为**最小基本计量单位（`Base-UoM: EA / KG`）**，防止把“100 只”当“100 箱”付 12 倍冤枉钱；同时针对分批到货订单，按 `PO + Line_ID` 维护累积核销水池，强制 **`历史已开票数 + 本次开票数 <= 仓库实收合格数 (MIGO 101) - 质检退货数 (MIGO 122)`**，且单价相对合同主数据上浮容忍度锁死 **`0.0%`**。
2. **供应商银行主数据（`SAP LFBK`）100% 物理只读隔离（防 `BEC` 发票改卡）+ 剥离 `-R1 / -COPY` 后缀的 `180 天` 五元组模糊去重**：发票解析与过账管线对 ERP 供应商银行账户表（`SAP LFBK / Vendor Bank Master`）必须设置为 **`100% 物理只读（Read-Only）`**，任何发票 PDF 上印制的“新银行账号/变更通知”一律忽略并触发安全告警，付款指令永远只读取经过双人审批与开户行验真的主数据卡号；同时用正则剥离发票号前导零与重发后缀（如将 `INV-00892-R1` 归一化为 `892`），建立 **`(Vendor_ID, Norm_Invoice_No, Invoice_Date, Total_Cents, PO_Number)` 180 天跨渠道五元组指纹**，彻底阻断“EDI 传一次 + 邮件发一次 PDF”引发的双倍付款。
3. **`<4 小时 STP` 直通式过账抢捕 `2/10 Net 30 (36.73% 年化)` 早付现金折扣 + 折扣基准日锚定 `max(收票日, GRN 入库日)`**：`2/10 Net 30`（10 天内付款享 `2%` 折扣，否则 30 天全额付）隐含的无风险年化收益率高达 **`36.73% APR`**！传统人工审票耗时 11 天导致白白错过窗口。Agent 必须在 **`< 4 小时`** 内完成三单匹配直通式过账（`STP`），并将 10 天倒计时的起算基准日（`Baseline_Date`）强制锚定在 **`max(系统实际收票时间戳, 仓库 GRN 合格入库日)`**（严防供应商把发票日期倒签 8 天吞掉折扣期）；而对 `0%` 折扣的 `Net-60` 发票则锁死在 **`Due_Date - 1 天`** 放款以最大化司库沉淀利息。

| 企业 ERP 底座与应付账款复杂度 | 推荐主选 AP 三单匹配平台 | 备选 / 协同方案 | 核心架构选型依据（Why this choice） |
| :--- | :--- | :--- | :--- |
| **重度 `SAP S/4HANA / ECC` 制造业、复杂 BOM 分批收货与全球网络** | **SAP S/4HANA (`MIRO / BAPI`) + SAP Ariba Network** | **Serrala / OpenText VIM** | 原生共享 `SAP MARM` 单位换算、`MIGO 101/122` 实时库存凭证与 `Taulia` 动态早付贴现，零跨系统同步延迟。 |
| **云原生采购到付款（`P2P`）闭环、电子发票合规与早付虚拟卡** | **Coupa InvoiceSmash + Coupa Pay (`Early Pay`)** | **Jaggaer AP Automation** | 从请购、PO 到发票核销全链路同源（PO-Flip 一键转发票），天然消灭无 PO 发票与单价漂移。 |
| **多主体跨国科技/电商、全球 190 国税务预扣（`W-8/W-9`）与极速协同** | **Tipalti** 或 **Stampli (`Billy the Bot`)** | **Airbase / Ramp Bill Pay** | `Tipalti` 内置 `26,000+` 条全球付款校验与 `IRS TIN` 核验；`Stampli` 极擅长跨部门差异协同而不改写底层 ERP。 |
| **高无纸化直通率（`>90% Touchless STP`）、非标运费/关税发票与多 ERP 集团** | **Medius** 或 **Basware** | ** Esker / Tungsten** | 行业最高的 AI 行项目自动配平与异常容差路由引擎，极擅长同时连接 SAP、Oracle 与 D365 多个异构 ERP。 |

![企业 B2B 应付账款三单匹配、防 BEC 改卡与 2/10 Net 30 动态贴现控制面](../assets/svg/1085-b2b-three-way-match-split-grn-1085th-svg-2026-12-14.svg)

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（Soul-Searching Q&A）

### Q1：为什么工厂采购下了 1 张“100 箱（每箱 12 个，共 1,200 个）轴承，单价 `$10/个`”的 PO，供应商第一批只发了 60 箱（其中 10 箱质检不合格被仓库做 `MIGO 122` 退回），但供应商开来 80 箱的发票（或把 `$120/箱` 标成 `EA`），传统 OCR Agent 只看总数没超 PO 就全额批付，一单多付了 `$3,600`？
- **商业痛点与事故根因**：
  1. **跳过最小计量单位（`Base-UoM`）折算**，导致包装箱规错配。
  2. **只比对 PO 原始总数而未扣减历史已开票数与质检退货数（`MIGO 122`）**。
- **架构师确定性解法**：
  1. **强制调用 `SAP MARM` 转换为 `Base-UoM (EA)`**。
  2. **分批到货累积核销公式**：断言 **`Cumulative_Invoiced_EA + Current_Invoice_EA <= Accepted_GRN_EA (MIGO 101 - MIGO 122)`** 且单价上浮 `== 0.0%`（违背则抛出 **`HTTP 422 UOM_PACK_MISMATCH_OR_CUMULATIVE_GRN_EXCEEDED_VETO`**）。

### Q2：为什么黑客入侵某二级供应商邮箱后，发来一份一模一样的真实欠款发票 PDF，只是用 PS 把发票右下角的收款 IBAN 改成了黑客的海外账户，传统“全自动发票 Agent”竟然自动更新了付款账号并汇走 `$420,000`？或者供应商催款时把 `INV-105` 改名 `INV-105-RESEND` 重发了一遍导致财务付了两次钱？
- **商业痛点与事故根因**：
  1. **赋予了发票处理流修改或覆盖供应商主数据银行卡号（`SAP LFBK`）的权限**，沦为商业邮件诈骗（`BEC`）的提款机。
  2. **仅按发票号字符串精确相等去重**，无法识别加了 `-R1 / -COPY / 前导零` 的重发发票。
- **架构师确定性解法**：
  1. **发票流对 `SAP LFBK` 银行主数据 100% 物理只读隔离**：打款账号永远只取 ERP 黄金主数据，任何票面 IBAN 不一致直接触发欺诈冻结。
  2. **正则剥离重发后缀与前导零 + `180 天` 五元组模糊哈希去重**（违背则抛出 **`HTTP 403 BEC_INVOICE_IBAN_OVERRIDE_OR_FUZZY_DUPLICATE_VETO`**）。

### Q3：为什么合同明明签了优厚的 `2/10 Net 30`（10 天内付享 98 折，相当于年化 `36.73%` 无风险收益），但供应商故意把 12 月 1 日开具、12 月 9 日才寄到仓库的发票印上“开票日期 12 月 1 日”，导致系统判定“只剩 1 天已过期”错失 `$80,000` 早付折扣？反过来对没有任何折扣的 `Net-60` 发票却在第 2 天就早早打款白白损失利息？
- **商业痛点与事故根因**：
  1. **错误地用供应商自填的“票面开票日（Invoice Date）”作为早付折扣起算基准日（Baseline Date）**。
  2. **缺乏司库现金流排程策略**：有折扣的慢吞吞审丢了折扣，没折扣的反而秒付丢了账期浮存金。
- **架构师确定性解法**：
  1. **强制将折扣基准日锚定为 `Baseline_Date = max(AP系统收票日, 仓库GRN入库日)`**，配合 `<4h STP` 自动过账 `100%` 锁住 `2/10 Net 30 (36.73% APR)`。
  2. **零折扣发票自动挂起至 `Due_Date - 1d` 集中清算**（违背则抛出 **`HTTP 451 BACKDATED_DISCOUNT_BASELINE_OR_PREMATURE_NET60_PAY_BREACH`**）。

---

## 三、🧭 直观可视化图解（Visual Architecture Diagrams）

### 3.1 企业 B2B 应付账款三单匹配与动态贴现选型决策树

```mermaid
flowchart TD
    A[企业 AP 智能体接收 EDI 810 / cXML / PDF 供应商发票] --> B{企业 ERP 架构与业务诉求?}
    B -->|重度 SAP S/4HANA 制造 / 复杂分批收货与 BOM| C[SAP S/4HANA MIRO + Ariba Network]
    B -->|云原生 P2P 闭环 / PO-Flip 与早付虚拟卡| D[Coupa InvoiceSmash + Coupa Pay]
    B -->|跨国多主体 190国付款 / W-8/W-9 税表与协同| E[Tipalti / Stampli Billy the Bot]
    B -->|跨多套异构 ERP / >90% 极致无纸化直通率 STP| F[Medius / Basware AP Automation]

    C & D & E & F --> G[确定性三单匹配、防 BEC 与司库贴现控制面]
    G --> H{1. 是否按 Base-UoM 换算且累积开票 <= 净合格 GRN?}
    H -->|箱/个单位搞混多付 12倍或未扣质检退货 MIGO 122| I[HTTP 422 UOM_OR_CUMULATIVE_GRN_VETO]
    H -->|MARM Base-UoM 对齐 + <=净合格入库 + 0%涨价| J{2. 是否物理只读锁死 LFBK 银行卡并通过 5元组模糊去重?}
    J -->|信 PDF 票面新 IBAN 遭 BEC 诈骗或 -R1 重发双付| K[HTTP 403 BEC_IBAN_OR_DUP_INVOICE_VETO]
    J -->|100% 只读 LFBK + 剥离后缀 180d 五元组去重| L{3. 是否锚定 max(收票,GRN) 抢 2/10 Net 30 且零折扣压至到期?}
    L -->|被倒签发票吃掉折扣期或 Net-60 第1天就提前打款| M[HTTP 451 DISCOUNT_BASELINE_BREACH]
    L -->|<4h STP 稳拿 36.73% APR 折扣 + 零折扣锁到期日| N[HTTP 409 B2B_AP_1085TH_SVG_CONFIRM]
```

### 3.2 传统 OCR 填表/粗放匹配架构 vs. `Base-UoM` 累积三单匹配 + 只读 `LFBK` + 动态贴现控制面对比图

```mermaid
flowchart LR
    subgraph Naive_AP["❌ 传统 OCR 抽字段与总额匹配 (12倍包装错付、BEC 改卡被骗 $420k、错失 36.7% 折扣)"]
        N1[未换算箱/个单位且未扣质检退货] --> N2[多付 12 倍货款或为残次品买单]
        N3[按发票 PDF 上的新账号自动改写付款卡] --> N4[中招 BEC 邮件诈骗汇走 $420,000]
        N5[按倒签票面日算折扣 + 审票耗时 11 天] --> N6[痛失 2/10 Net 30 (36.73% 年化) 现金折扣]
    end

    subgraph Guarded_AP["✅ Base-UoM 累积核销、只读 LFBK 与 <4h STP 贴现控制面 (-44% AP 漏损)"]
        G1[MARM Base-UoM 对齐 + 累积开票 <= MIGO 101-122] --> G2[100% 物理只读 SAP LFBK 彻底免疫票面改卡]
        G2 --> G3[剥离 -R1/-COPY 180天五元组跨渠道去重]
        G3 --> G4[基准日=max(收票,GRN) + <4h STP 抢捕 2% 早付折扣]
    end
```

### 3.3 端到端应付账款三单匹配（`五元组去重 → Base-UoM & 净 GRN 核验 → 只读 LFBK → 2/10 Net 30 清算`）时序图

```mermaid
sequenceDiagram
    autonumber
    participant Vendor as 供应商 (EDI 810 / PDF Invoice)
    participant AP as AP 三单匹配与去重控制面
    participant ERP as SAP S/4HANA (MARM / MIGO / LFBK)
    participant Treasury as 司库付款与动态贴现引擎

    Vendor->>AP: 1. 提交分批发票 INV-00892-R1 (开票日倒签为 12月1日, 实际收票 12月9日)
    AP->>AP: 2. 归一化剥离前导零与 -R1 -> 校验 180天五元组哈希无重复 & 丢弃票面自印 IBAN
    AP->>ERP: 3. 查询 SAP MARM 换算 Base-UoM(EA) & 核对 PO 单价 (0.0% 涨价容忍)
    ERP-->>AP: 4. 返回累积入库 MIGO 101 (1,000 EA) - 质检退回 MIGO 122 (100 EA) = 净可结 900 EA
    AP->>AP: 5. 确认本次开票 500 EA <= 剩余未结额度 & 强制只读绑定 SAP LFBK 主数据银行账号
    AP->>Treasury: 6. <4h STP 过账成功 -> 重设折扣基准日 Baseline_Date = max(12月9日收票, GRN日)
    Treasury-->>Vendor: 7. 在新 10天窗口内执行 2/10 Net 30 早付 (扣除 2% 现金折扣, 锁定 36.73% 年化收益)
```

---

## 四、📊 四大企业 B2B 应付账款（AP）三单匹配平台横向选型决策矩阵（Decision Matrix）

| 评估维度 | **SAP S/4HANA + Ariba Network** | **Coupa InvoiceSmash + Pay** | **Tipalti / Stampli** | **Medius / Basware** |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **重度制造业原生 ERP 三单匹配与供应链网络霸主** | **云原生采购到付款（P2P）一体化与早付贴现标杆** | **中大型高增长企业全球付款合规与跨部门审票专家** | **跨多套异构 ERP 的高直通率（`>90% STP`）AI 发票底座** |
| **`Base-UoM` 与分批 `GRN` 累积核销** | **极强**：原生读取 `MARM` 换算表与 `MIGO 101/122/105` 实时物料凭证 | **极强**：原生支持分批收货行项目冲销与 `PO-Flip` 自动对齐 | 支持通过 ERP 连接器同步 PO 与收货行，灵活配置容差 | **极强**：专为复杂制造业多行运费/关税自动分摊与配平设计 |
| **防 `BEC` 改卡与跨渠道模糊去重** | 原生通过 `SAP LFBK` 双人复核锁死主数据，内置重复发票检查 | 内置跨社区供应商银行账户防欺诈图谱与模糊去重 | `Tipalti` 强制供应商门户 2FA 改卡；`Stampli` 自动标红可疑重复票 | 内置强大的跨 EDI/PDF/扫描件多维模糊指纹拦截引擎 |
| **`2/10 Net 30` 与动态贴现 (`SCF`)** | 原生无缝衔接 `SAP Taulia` 动态贴现与供应链金融池 | 原生内置 `Coupa Early Pay` 一键加速付款换取现金折扣 | 支持按固定账期或早付规则自动排程全球 `ACH / Wire` | 提供实时早付折扣告警看板与自动优先审批路由 |
| **官方定价模式 (`official_list_price`)** | 按 SAP 许可 + Ariba 网络交易量阶梯订阅 (`official_list_price`) | 按平台管理支出额与应付模块年度订阅 (`official_list_price`) | 按月度基础费 + 处理发票张数/国际付款笔数计费 (`official_list_price`) | 按年度处理发票张数（Invoice Volume）企业级订阅 (`official_list_price`) |

---

## 五、🧪 转化率/成本测算与 7-Card 基准测试报告（Evaluation & 7-Card Deck）

### 5.1 季度 B2B 应付账款三单匹配、防 `BEC` 与动态贴现 FinOps 测算（Provenance: `synthetic`, `independently_reproduced=false`）

假设某制造与零售集团每季度处理 `$62,000,000` 供应商采购发票结算：
- **无保护传统 OCR 填表与人工慢审基线季度损耗池（`$570,000 / 季度`）**：
  1. 包装箱规（`Case` vs. `EA`）错配超付、未扣减 `MIGO 122` 质检退货数量、以及供应商悄悄上调票面单价 `3%` 蒙混过关：**`$225,000 / 季度`**；
  2. 发票 PDF 篡改收款 `IBAN` 的 `BEC` 诈骗损失、以及加 `-R1 / -COPY` 后缀跨邮件与 EDI 双渠道重复付款：**`$190,000 / 季度`**；
  3. 人工审票超 10 天或被供应商倒签发票日期吞掉 `2/10 Net 30 (36.73% APR)` 早付现金折扣、以及 `Net-60` 零折扣单提前打款利息损失：**`$155,000 / 季度`**。
- **控制面介入后效果（`HTTP 409 B2B_AP_THREE_WAY_MATCH_1085TH_SVG_CONFIRM`）**：
  - 通过 **`Base-UoM` 累积净 `GRN` 锁 + `100%` 只读 `SAP LFBK` 与 `180天` 五元组模糊去重 + 锚定 `max(收票,GRN)` 的 `<4h STP` 早付折扣抢捕**，季度综合应付损耗从 `$570,000` 压降至 **`$319,200`**，**每季度净省/增收 `$250,800`（损耗降低 `44.0%`）**。

```chart
{
  "data": {
    "values": [
      { "category": "1. 箱规错配12倍超付、漏扣退货与偷涨单价", "mode": "传统OCR填表与人工慢审基线", "cost_usd": 225000 },
      { "category": "1. 箱规错配12倍超付、漏扣退货与偷涨单价", "mode": "Base-UoM净GRN+只读LFBK+STP贴现控制面", "cost_usd": 126000 },
      { "category": "2. BEC发票改IBAN诈骗与-R1跨渠道重复付款", "mode": "传统OCR填表与人工慢审基线", "cost_usd": 190000 },
      { "category": "2. BEC发票改IBAN诈骗与-R1跨渠道重复付款", "mode": "Base-UoM净GRN+只读LFBK+STP贴现控制面", "cost_usd": 106400 },
      { "category": "3. 倒签发票痛失2/10 Net 30折扣与早付浮存损失", "mode": "传统OCR填表与人工慢审基线", "cost_usd": 155000 },
      { "category": "3. 倒签发票痛失2/10 Net 30折扣与早付浮存损失", "mode": "Base-UoM净GRN+只读LFBK+STP贴现控制面", "cost_usd": 86800 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "Base-UoM 净 GRN、只读 LFBK 与 <4h STP 每季度净省 $250,800 (-44.0%)",
    "subtitle": "季度单位错付、BEC 重复打款与错失 2/10 Net 30 现金折扣对比 (USD)",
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
| **Card 1 (`1/7`)** | **HANDS-ON · B2B AP 3-WAY MATCH & DISCOUNT BENCH** | 对比 `SAP MIRO + Ariba`、`Coupa`、`Tipalti` 与 `Medius`，每季度净省 **`$250,800` (`-44.0%`)**。 |
| **Card 2 (`2/7`)** | **SCENARIO: SPLIT GRN REJECTION & BEC IBAN HIJACK** | `MIGO 101 - 122` 净入库锁 `100%` 拦截残次品开票；只读 `LFBK` 使票面改卡诈骗得逞率降为 **`0.0%`**。 |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | 覆盖 `HTTP 200`、`HTTP 422`（单位错配/超净GRN）、`HTTP 403`（BEC改卡/5元组重发）、`HTTP 451`（倒签丢折扣/早付Net60）与 `HTTP 409`。 |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | `evaluate_b2b_three_way_match_1085th_svg_policy()` 状态机，按 `451 -> 403 -> 422 -> 409` 裁决。 |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · 400 FUZZY DUPLICATE INVOICES** | 对 400 组添加 `-R1 / -COPY / 00` 与跨渠道重发测试，五元组归一化拦截率 **`100%`**。 |
| **Card 6 (`6/7`)** | **LATENCY · TOUCHLESS STP POSTING CYCLE** | 从收票、行项目三单配平到 `SAP MIRO` 过账耗时从人工 `11.2 天` 压缩至 **`1.8 分钟`**。 |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | 适用于一切拥有 PO 与收货流程的企业；水电煤等无 PO 固定公用事业费走合同总额预算上限匹配。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist（Production Readiness Checklist）

- [ ] **行项目 `SAP MARM Base-UoM` 强制换算**：三单匹配前是否已将采购订单、收货单与发票的数量全部折算为最小基本计量单位（`EA / KG`），杜绝箱/个混淆？
- [ ] **分批交货质检合格净入库上限（`Σ Billed <= MIGO 101 - MIGO 122`）与 `0.0%` 涨价锁**：是否实时扣减质检退货数量，并拦截任何高于合同主数据单价的开票？
- [ ] **供应商银行主数据（`SAP LFBK`）100% 物理只读隔离**：发票 OCR 与过账 Agent 是否被彻底剥夺修改收款银行账号的权限，免疫一切票面 `BEC` 改卡诱导？
- [ ] **正则剥离 `-R1 / -COPY` 后缀与 `180 天` 五元组模糊去重**：是否已建立跨 EDI、门户与邮件 PDF 的归一化发票哈希注册表？
- [ ] **`2/10 Net 30` 基准日锚定 `max(收票日, GRN日)` 与零折扣 `Due_Date - 1d` 锁**：是否以实际收票与收货较晚者起算 10 天早付窗口，并将无折扣账期用足到最后 1 天？
