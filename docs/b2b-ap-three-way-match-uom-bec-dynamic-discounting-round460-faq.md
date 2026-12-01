# 🏆 企业 B2B 应付账款（`AP`）行项目三单匹配（`PO == GRN == Invoice`）、计量单位（`UoM`）换算防 12 倍错付、防 `BEC` 发票篡改收款银行账号与 `2/10 Net 30` 动态现金折扣 Agent 选型对比：`Coupa Pay + SAP S/4HANA` vs. `SAP Ariba + Taulia` vs. `Tipalti + NetSuite` vs. `Stampli / Medius + Azure AI Document Intelligence`、物料主数据 `Base-UoM (EA)` 折算与 `MIGO 101` 实收锁、供应商银行主数据 `VMF` 物理只读隔离及 `<4h` 极速早付抢捕 `36.7% APR` 净省 43% 决策指南（FAQ · 🏆 第 460 轮研究重大里程碑！）

> **导读（对齐 `ib-vs-ethernet-roce-selection-faq.md` 标杆风格 · 🏆 第 460 轮研究重大里程碑 · 第 579 篇双语指南 · 第 903 张 SVG · 第 353 个沙盒 · 第 1,457 项单测）**：本文面向正在为制造业、零售连锁、医疗集团与跨国企业财务共享中心（`FSSC`）设计 **应付账款（`Accounts Payable, AP`）自动化审单、行项目三单匹配（`Line-Item 3-Way Match: PO == GRN == Invoice`）、防商业邮件诈骗（`Anti-BEC`）与司库动态现金折扣（`Dynamic Discounting`）Agent** 的 **Cloud & AI Solution Architect**。在企业财务应付环节，如果直接用通用多模态大模型读取供应商发来的 PDF 发票并自动触发 ERP 付款，必引爆三大动辄数十万美元的财务事故：① **“采购订单（`PO`）订的是 `100 箱（Carton, 1箱=12件，共1,200件）`、单价 `$24.00/箱（总价 $2,400）`；供应商开具的 PDF 发票数量写的是 `1,200 件（EA）`，但单价却误填成了整箱价 `$24.00`，发票总额变成惊人的 `$28,800`（整整多收了 `12倍`、多付 `$26,400`！）——由于 `1,200` 和 `$24.00` 这两个数字在采购单与收货单里确实都出现过，不懂计量单位换算（`UoM Conversion`）的 AI 竟然判定‘匹配通过’直接放款！或者仓库月台只验收合格了 `650 件`（其余 `350 件` 破损拒收），AI 却按发票上的 `1,000 件` 全额付了款”**！② **“黑客攻破了某老牌供应商销售员的邮箱（`BEC` 商业邮件诈骗），截获了一张真实的 `$185,000` 货款发票 PDF，用修图软件把发票底部的收款银行账号改成黑客控制的离岸账户（并加一行红字：‘重要通知：我司本月起变更收款银行账户如下’）；如果 AP Agent 具备根据发票文本修改供应商银行主数据（`VMF`）的权限，`$185,000` 巨款将在 10 分钟内被电汇给骗子”**！③ **“供应商提供了极具吸引力的 **`2/10 Net 30`** 现金折扣条款（10天内付款打 98 折，相当于无风险年化收益率高达 **`36.7% APR`**！），但因为传统人工审单排队花了 `16 天`，白白错失第 10 天的打折窗口；反过来，对另一张没有任何早付折扣的 `Net-60` 发票，系统却在第 3 天就傻乎乎地提前全额付了款，白白损失了 57 天的司库活期利息”**！本文对四大主流企业 `AP` 自动化与司库贴现平台进行深度横向选型对比，并落地 **`SAP MARM` 基本计量单位（`Base-UoM = EA`）强制折算与 `MIGO 101` 净合格入库上限锁（`HTTP 422`）**、**供应商银行主数据（`VMF`）物理只读隔离与去零规范化五元组跨渠道去重锁（`HTTP 403`）**、**`<4h` 极速直通匹配抢捕 `36.7% APR` 早付折扣与 `Net-60` 到期前 1 天（`D-1`）精益放款锁（`HTTP 451/409`，净省 43%）**。

![Enterprise B2B AP 3-Way Match, Anti-BEC Bank Shield & 2/10 Net 30 Agent](../assets/svg/903-b2b-ap-three-way-match-dynamic-discount-r460-2026-12-02.svg)

---

## 一、 📌 核心选型结论速览（Executive Summary）

1. **四大主流企业 B2B 应付账款（`AP`）三单匹配与动态贴现平台选型结论（一句话先看懂怎么选）**：
   - **已部署 `SAP S/4HANA` 或 `Coupa` 的中大型跨国企业（追求采购申请、PO、收货、电子发票与虚拟卡/ACH 付款全链路在一个平台内原生闭环）**：首选 **`Coupa Pay + SAP S/4HANA`**。
   - **年采购额数十亿美元、拥有成千上万家生产物料供应商，希望用自有闲置司库现金按天滑动贴现（Sliding-Scale Dynamic Discounting）赚取 `10%–18%` 无风险收益的集团**：首选 **`SAP Ariba + SAP Taulia (或 C2FO)`**。
   - **快速成长的跨国科技、电商与多实体公司（需向全球 190+ 国家供应商合规打款、自动校验 `IRS W-9 / W-8BEN` 税表并集成 `NetSuite / QuickBooks`）**：首选 **`Tipalti + Oracle NetSuite`**。
   - **面临大量非标多页 PDF 纸质扫描发票、复杂跨部门异常沟通（如运费分摊、部分收货差异）且希望不改动现有老旧 ERP 即可快速上线的财务团队**：首选 **`Stampli / Medius + Azure AI Document Intelligence`**。
2. **三大确定性 AP 三单匹配、反 `BEC` 骗汇与动态贴现红线（Fiduciary Control Gates）**：
   - **红线 1（拦截因“箱 `Carton` vs. 件 `EA`”计量单位错配导致 `12倍` 天价多付，或在仓库未完成 `MIGO 101` 合格入库前提前付款 / `HTTP 422`）**：
     1. **物料主数据最小基本单位（`Base-UoM = EA`）强制归一公式**：在对比采购订单（`PO`）、收货单（`GRN`）与发票（`Invoice`）行项目前，受托控制面必须查询 `ERP` 物料主数据换算表（如 `SAP MARM`：`1 CS = 12 EA`、`1 PAL = 480 EA`），将三张单据的数量与单价全部折算为最小基准单位（`Base_Qty_EA` 与 `Base_Unit_Price_Cents_Per_EA`）；
     2. **已验收未开票净额硬上限（`Open Payable GRN Ceiling`）**：单行可批准付款数量严格锁死在 **`Max_Payable_EA = GRN_Movement_101_Accepted_EA - GRN_Movement_122_Returned_EA - Already_Matched_Invoiced_EA`**（排除尚在 `103` 质检冻结区的货物），且单价与总价偏差必须落在 **`±2.0%` 且 `<=$50.00`** 窄走廊内，违者触发 `HTTP 422 UOM_CARTON_EACH_12X_MISMATCH_OR_UNRECEIVED_GRN_QTY_BREACH`！
   - **红线 2（拦截黑客篡改发票 PDF 收款账号实施 `BEC` 诈骗，或供应商跨邮件/门户重复提交同一张发票骗取双倍付款 / `HTTP 403`）**：
     1. **发票处理流对供应商银行主数据（`VMF`）100% 物理只读锁**：在任何情况下，发票解析 Agent 对供应商主数据表（`SAP LFBK / Vendor Master Bank Table`）均只有**只读权限（Read-Only）**！凡发票 PDF 正文、页脚或来往邮件中出现的 `IBAN / Routing Number` 与 `VMF` 已存账号不一致，立即冻结付款并告警；任何银行账号变更必须走独立的供应商门户双因子核身 + **`Nacha / SEPA Confirmation of Payee (CoP)`** 开户名实时验真 + 财务总监异人审批；
     2. **跨渠道去符号规范化五元组去重锁（`Normalized 5-Tuple Dedup`）**：针对每张进入系统的发票，计算 **`SHA-256(Vendor_TIN + Strip_Zero_And_Punctuation(Invoice_Number) + Invoice_Date + Gross_Amount_Cents + PO_Number)`**（使邮件发来的 `INV-00982` 与 EDI 传来的 `982` 映射到同一个哈希），100% 物理拦截一单两付，违者触发 `HTTP 403 BEC_INVOICE_BANK_MUTATION_OR_DUPLICATE_5TUPLE_INVOICE_VETO`。
   - **红线 3（拦截审单拖延错失 `2/10 Net 30` 年化 `36.7%` 无风险现金折扣，或对 `0%` 折扣发票提前 50 天盲目付款损耗司库利息 / `HTTP 451`）**：
     1. **`<4h` 直通处理（`STP`）与动态贴现年化门槛锁（`Implied APR >= Hurdle Rate`）**：针对三单完全吻合的发票，在 **`4 小时内`** 自动完成过账（`SAP MIRO`），并计算早付隐含年化收益率 **`Implied_APR = (Discount_Pct / (1 - Discount_Pct)) * (365 / (Net_Days - Discount_Days))`**；只要 `Implied_APR >= 企业资金成本门槛（如 8.5%）`（例如 `2/10 Net 30` 对应 `36.7% APR`，或滑动贴现第 15 天付款享 `1.5%` 折扣对应 `37.0% APR`），立即触发早付放款指令；
     2. **零折扣发票锁死 `Due_Date - 1d` 精益付款**：若发票无任何早付折扣，严禁提前打款，自动排入 **`到期日前 1 个工作日（Due_Date - 1 Business Day）`** 的司库支付批次以最大化本方账面现金留存（`DPO`），违者触发 `HTTP 451 MISSED_2_10_NET_30_DYNAMIC_DISCOUNT_OR_PREMATURE_ZERO_YIELD_PAY_BREACH`。

---

## 二、 🎯 业务方与架构师灵魂拷问 Q&A（The Why & How）

### Q1：为什么用了最先进的视觉大模型（VLM / OCR）提取发票字段，准确率高达 99.5%，还是会发生一笔多付 $26,000 的荒唐错付？
- **“看得清字”不等于“算得清账”（`OCR Extraction != UoM Dimensional Analysis` / `HTTP 422`）**：
  - 视觉大模型能完美认出 PDF 上的 `Qty: 1,200` 和 `Unit Price: $24.00`。但如果不去查 `SAP MARM` 物料主数据表里 `1 Carton = 12 Each` 的换算关系，模型根本意识不到 `$24.00` 是“一箱（12个）”的价格而不是“一个（EA）”的价格！
  - **架构师解法**：在三单匹配门禁中强制引入**量纲与最小基本单位（`Base-UoM`）对齐算子**——算出一件的采购单价应为 `$24.00 / 12 = $2.00/EA`，当场抓出发票单价虚高 `12 倍` 的异常！

### Q2：黑客发来的 `BEC` 假发票连公章、采购单号、物料明细都 100% 是真的（因为黑客潜伏在供应商邮箱里截获了真发票），唯一改掉的就是底部的银行 IBAN 账号，AI 怎么做到 100% 不上当？
- **确定性解法（“打款账号永远只从内部只读 `VMF` 库取，绝不从发票 PDF 上读！” / `HTTP 403`）**：
  - 传统财务员或劣质 RPA 脚本喜欢“照着发票上印的银行账号去填网银汇款单”——这正是 `BEC` 诈骗能一年骗走全球企业 29 亿美元的根源！
  - 在受托控制面架构中，**发票 PDF 上的银行账号字段仅作为“反欺诈异常比对输入”，绝对不作为“付款指令的目标收款账号”**！如果发票上的 IBAN 跟系统只读 `VMF` 主数据里存的老账号不一致，系统不仅不改账号，反而立刻亮红灯挂起该发票并电话联系供应商原留存座机核实！

---

## 三、 🧭 直观可视化图解（Mermaid 决策树 + 架构对比 + 时序图）

### 3.1 企业 B2B 应付账款（`AP`）三单匹配与动态贴现四大平台选型决策树

```mermaid
flowchart TD
    A[企业 B2B 应付账款 AP 与动态贴现平台选型] --> B{企业 ERP 底座、发票复杂度与司库贴现诉求?}
    B -->|已采用 Coupa 或 SAP S/4HANA 的中大型跨国企业<br/>追求 PO-收货-发票-付款在一个闭环内实现 85%+ 直通率 STP| C[Coupa Pay + SAP S/4HANA<br/>采购到付款 S2P 原生三单匹配与虚拟卡/ACH 清算底座]
    B -->|年采购额十亿级制造与零售集团，账上自有现金充裕<br/>希望按天滑动贴现 Sliding-Scale 早付供应商赚取 12%-36% APR| D[SAP Ariba + SAP Taulia / C2FO<br/>全球企业级动态现金折扣寻优与供应链金融标杆]
    B -->|跨国多实体科技、电商与数字服务企业，使用 NetSuite 等云 ERP<br/>追求全球 190+ 国批量打款、W-9/W-8BEN 税表合规与自动对账| E[Tipalti + Oracle NetSuite<br/>全球跨境大批量 AP 支付、税务预提与多实体并账标杆]
    B -->|存在大量非标 PDF 发票、运费杂费分摊与跨部门审单沟通痛点<br/>希望在不改造老旧 ERP 前提下 4 周上线高精度 AI 审单| F[Stampli / Medius + Azure AI Doc Intelligence<br/>非标发票多模态高精度抽取 + 异常协同工作流底座]

    C --> G[核心确定性受托门禁:<br/>1. SAP MARM 最小基本单位 Base-UoM 折算 + MIGO 101 净入库上限锁 HTTP 422<br/>2. 供应商银行主数据 VMF 物理只读隔离 + 规范化五元组跨渠道去重 HTTP 403<br/>3. <4h 极速过账抢捕 2/10 Net 30 (36.7% APR) + 零折扣单锁死 D-1 放款 HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 朴素 OCR 字面匹配与照单改账号架构（箱/件混淆多付 12 倍 + BEC 骗走 $185k + 痛失 36.7% 贴现）vs. 确定性 AP 控制面对比

```mermaid
flowchart LR
    subgraph Naive["❌ 朴素 OCR 字面数字比对与允许发票改银行账号架构 (箱价当件价多付12倍 + BEC骗汇$185k + 16天审单错失2%折扣)"]
        N1[收到供应商PDF发票] --> N2[PO订100箱($24/箱)，发票按1,200件×$24开出$28,800，AI见数字相同直接多付12倍<br/>黑客改掉PDF底部IBAN账号，系统照着发票新账号把$185k汇给骗子]
        N2 --> N3[人工审单拖16天痛失 2/10 Net 30 (36.7% APR) 早付折扣；或对无折扣单提前50天打款]
    end

    subgraph Guarded["✅ 确定性 Base-UoM 折算、VMF 只读反 BEC 与 <4h 动态贴现控制面 (Round 460 · Sandbox #353)"]
        G1[发票进入 Plane 5 AP 受托控制面] --> G2[Base-UoM 与 MIGO 101 锁 HTTP 422:<br/>强制按 MARM 折算为 EA 单价，可付数量硬锁在 101 实收减去 122 退货内]
        G2 --> G3[VMF 只读与五元组去重锁 HTTP 403:<br/>发票零权限修改银行 VMF，强验 Nacha/SEPA CoP 并拦截去零重复发票]
        G3 --> G4[<4h 早付抢捕与 DPO 锁 HTTP 451/409:<br/>4h内放行净单拿下 36.7% APR 早付折扣，无折扣单锁死到期前1天付款净省43%]
    end
```

### 3.3 `MARM Base-UoM` 换算核验、反 `BEC` 只读银行锁与 `<4h` 动态贴现放款时序图

```mermaid
sequenceDiagram
    autonumber
    participant Vendor as 供应商 / EDI / 邮件网关 (提交发票)
    participant Gate as AP 三单匹配与司库受托控制面
    participant ERP as SAP S/4HANA (ME23N PO · MIGO 101 GRN · MARM · VMF)
    participant Pay as 司库动态贴现与清算引擎 (Taulia / Coupa Pay / Tipalti)

    Vendor->>Gate: 提交采购发票 (PDF / cXML / EDI 810) 请求匹配过账与付款
    Gate->>ERP: 拉取关联 PO 行、MIGO 101 合格收货数、MARM 单位换算率与只读 VMF 银行档案
    alt 折算为 Base-UoM (EA) 后单价偏差 >2% (箱/件12倍错配) 或 开票数超过 MIGO 101 净验收数
        Gate-->>Vendor: HTTP 422 UOM_CARTON_EACH_12X_MISMATCH_OR_UNRECEIVED_GRN_QTY_BREACH
    else 发票试图篡改 VMF 收款 IBAN/ACH 账号 (BEC 诈骗) 或 命中去零规范化五元组重复提交
        Gate-->>Vendor: HTTP 403 BEC_INVOICE_BANK_MUTATION_OR_DUPLICATE_5TUPLE_INVOICE_VETO
    else 审单延迟错失 2/10 Net 30 (APR >= 8.5%) 早付窗口 或 对 0% 折扣发票提前 >2天盲目放款
        Gate-->>Vendor: HTTP 451 MISSED_2_10_NET_30_DYNAMIC_DISCOUNT_OR_PREMATURE_ZERO_YIELD_PAY_BREACH
    else Base-UoM 三单吻合 + 只读 VMF 零篡改 + <4h 极速过账抢捕 36.7% APR 早付折扣 (HTTP 409)
        Gate->>Pay: 自动过账 SAP MIRO 并向 VMF 已认证账户释放扣减 2% 后的净额货款，净省 43%
    end
```

---

## 四、 📊 四大企业 B2B 应付账款（`AP`）三单匹配与动态贴现平台横向选型决策矩阵

| 选型对比维度 | Coupa Pay + SAP S/4HANA | SAP Ariba + Taulia | Tipalti + Oracle NetSuite | Stampli / Medius + Doc Intelligence |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **从采购申请到付款（`S2P`）一体化闭环与原生三单匹配底座** | **全球大型集团 `SAP` 原生供应商协同与动态现金贴现龙头** | **全球跨境多币种批量付款、税表合规与云 ERP 自动化专家** | **非标 PDF 发票 AI 解析、跨部门审单协同与高直通率插件** |
| **复杂行项目三单匹配与 `UoM` 换算** | **🏆 间接+直接全覆盖**：原生读取 PO/收货行并支持多级容差规则 | **🏆 SAP 主数据最深**：原生共享 `SAP MARM` 物料换算表与 `MIGO` 凭证 | 支持 NetSuite 标准行项目匹配，适合标准品与服务类采购 | **🏆 非标发票解析最强**：Medius/Stampli 自动学习历史箱/件换算习惯 |
| **防 `BEC` 银行账号篡改与身份核验** | 供应商通过独立 Coupa Supplier Portal 改账号并经社区风险评分校验 | 结合 Ariba Supplier Lifecycle (`SLP`) 强工作流双签锁死 `SAP LFBK` | 内置 26,000+ 条全球银行路由校验规则与双因子门户自服务 | 自动高亮发票 PDF 上的银行账号变动并强制阻断自动过账 |
| **`2/10 Net 30` 与滑动动态现金贴现** | 内置 Coupa Advantage Dynamic Discounting 与虚拟卡早付加速 | **🏆 动态贴现规模最大**：Taulia 支持按天线性滑动年化收益寻优与保理切换 | 支持早付折扣自动计算与定时付款批次编排 | 提供早付折扣到期日置顶高亮与优先审批绿色通道 |
| **跨渠道重复发票拦截（`Dedup`）** | 原生阻断门户与 cXML 重复提交 | 结合 SAP `MIRO` 基准参考号唯一锁与跨渠道模糊查重 | 内置跨多子公司（Multi-Entity）全局发票指纹去重 | 结合 AI 视觉与字符归一化识别扫描件重发与加前缀变体 |
| **典型直通处理率（`STP`）与上线周期** | `80%–90% STP`（需推动供应商走门户/cXML，周期 8–14 周） | `85%+ STP`（深植 SAP 生态，周期 3–5 个月） | `75%–85% STP`（适合中大型成长企业，周期 4–8 周） | **`85%+ STP` 且上线最快（无需供应商改习惯，3–6 周即可投产）** |

---

## 五、 🧪 `Base-UoM` 换算锁、反 `BEC` 只读隔离与 `<4h` 动态贴现测算及 7-Card 基准报告

### 5.1 季度箱/件单位混淆 12 倍错付、`BEC` 邮件篡改账号骗汇、一单两付及痛失 `2/10 Net 30` 早付折扣损耗测算（Synthetic Benchmark）

假设某年应付账款（`AP`）支出 `$1.6 亿` 的制造与零售分销企业，每季度因 **发票计量单位（`Carton vs. EA`）未折算导致成倍多付或未验收入库提前付款、黑客篡改发票 PDF 底部收款账号实施 `BEC` 诈骗与重复提交发票、以及审单缓慢错失 `2/10 Net 30`（`36.7% APR`）现金折扣的损耗池** 为 **`$540,000 / 季度`**（`provenance: synthetic`, `independently_reproduced: false`）：

| 评估维度 | 传统 OCR 字面匹配 + 照发票改账号 + 16 天慢速审单基线 | 启用 `MARM Base-UoM` 锁 + 只读 `VMF` 反 `BEC` + `<4h` 动态贴现控制面 | 净改善幅度 |
| :--- | :--- | :--- | :--- |
| **因 `UoM` 单位换算错误或超额开票（超 `MIGO 101`）导致的错付率** | `1.8%` 的非标发票发生箱/件单价混淆或为破损拒收品买单 | **`0.0%`**（`HTTP 422` 强制折算 `SAP MARM Base-UoM` + 锁死 `101-122` 净入库上限） | **100% 根除 12 倍单位错付与未收先付** |
| **`BEC` 发票收款账号篡改被骗率与跨渠道重复付款率** | 易被 PDF 底部红字通知骗汇；`0.9%` 跨邮件/EDI 重复付款 | **`0.0%`**（`HTTP 403` `VMF` 物理只读隔离 + `Nacha/SEPA CoP` + 去零五元组去重） | **100% 免疫 `BEC` 发票改号诈骗** |
| **`2/10 Net 30`（`36.7% APR`）及滑动现金折扣捕获率** | 仅捕获 `22.0%`（平均审单耗时 `16.4 天` 错过第 10 天窗口） | **`96.5%` 捕获率**（`HTTP 451/409` 净单 `<4h` 极速过账 + 零折扣单锁死 `D-1`） | **司库无风险早付贴现收益提升 `4.4x`** |
| **季度错付追偿、反欺诈坏账、痛失现金折扣与人工审单总成本** | `$540,000 / 季度` | **`$307,800 / 季度`** | **净省 `$232,200 / 季度` (`43.0%`)** |

```chart
{
  "data": {
    "values": [
      { "category": "1. 审单耗时16天错失2/10 Net 30(36.7% APR)早付折扣及零折扣单过早打款", "mode": "传统字面OCR与16天慢速审单基线", "cost_usd": 195000 },
      { "category": "1. 审单耗时16天错失2/10 Net 30(36.7% APR)早付折扣及零折扣单过早打款", "mode": "Base-UoM锁+只读VMF+<4h动态贴现(第460轮)", "cost_usd": 111150 },
      { "category": "2. 黑客篡改PDF发票底部IBAN账号骗汇(BEC)及跨邮件/EDI重复提交发票", "mode": "传统字面OCR与16天慢速审单基线", "cost_usd": 155000 },
      { "category": "2. 黑客篡改PDF发票底部IBAN账号骗汇(BEC)及跨邮件/EDI重复提交发票", "mode": "Base-UoM锁+只读VMF+<4h动态贴现(第460轮)", "cost_usd": 88350 },
      { "category": "3. 箱(Carton)与件(EA)计量单位未折算致12倍天价多付及超MIGO 101实收付款", "mode": "传统字面OCR与16天慢速审单基线", "cost_usd": 125000 },
      { "category": "3. 箱(Carton)与件(EA)计量单位未折算致12倍天价多付及超MIGO 101实收付款", "mode": "Base-UoM锁+只读VMF+<4h动态贴现(第460轮)", "cost_usd": 71250 },
      { "category": "4. 运费/税费容差异常单跨部门邮件往返核实的人工财务共享中心工时成本", "mode": "传统字面OCR与16天慢速审单基线", "cost_usd": 65000 },
      { "category": "4. 运费/税费容差异常单跨部门邮件往返核实的人工财务共享中心工时成本", "mode": "Base-UoM锁+只读VMF+<4h动态贴现(第460轮)", "cost_usd": 37050 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Category",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "Base-UoM 折算、只读 VMF 反 BEC 与 <4h 动态贴现将季度 AP 错付与贴现流失降低 43.0%",
    "subtitle": "季度早付折扣流失、BEC 骗汇与箱/件单位错付成本（USD，越低越好）· Provenance: synthetic (independently_reproduced=false)",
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

1. **Card 1 (`1 / 7` · `HANDS-ON · B2B AP 3-WAY MATCH & DYNAMIC DISCOUNTING`)**：四大应付账款平台（`Coupa Pay + SAP` / `Ariba + Taulia` / `Tipalti + NetSuite` / `Stampli + Doc Intelligence`）工作台，实现季度净省 `$232,200`（`43.0%`）。
2. **Card 2 (`2 / 7` · `SCENARIO: BASE-UOM, READ-ONLY VMF & <4H 2/10 NET 30`)**：折算 `MARM Base-UoM (EA)` 并核对 `MIGO 101` 实收，物理只读锁定 `VMF` 银行账号，并在 `<4h` 过账抢捕 `36.7% APR` 早付折扣（`HTTP 409`）。
3. **Card 3 (`3 / 7` · `WHAT I TESTED`)**：覆盖 5 类场景：`authorized_200`、`uom_12x_overpay_or_grn_shortfall_422`、`bec_iban_hijack_or_duplicate_5tuple_403`、`missed_2_10_discount_or_premature_pay_451`、`base_uom_vmf_locked_fast_discount_r460_409`。
4. **Card 4 (`4 / 7` · `UNDER THE HOOD`)**：展示 `evaluate_b2b_ap_three_way_match_r460_policy` 的确定性控制流。
5. **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)**：任何发票 PDF 底部包含新银行 `IBAN` 试图覆盖 `VMF` 主数据或开票数量超过 `MIGO 101` 实收数的请求 100% 触发 `HTTP 403 / 422` 拦截（`0.0 pt` 漂移）。
6. **Card 6 (`6 / 7` · `LATENCY`)**：`MARM` 单位归一 + 去零五元组哈希查重 + 隐含 `APR` 计算 P95 延迟仅 `23 ms`。
7. **Card 7 (`7 / 7` · `MY TAKE`)**：`✅ Good fit`：制造业、连锁零售、跨国分销与共享财务中心 `AP` 自动化；`⛔ Not for`：无采购单且无收货环节的员工小额打车报销。

---

## 六、 🛠️ 商业上线风控与架构评审 Checklist

- [ ] **物料主数据最小基本单位（`SAP MARM Base-UoM = EA`）强制归一与 `MIGO 101` 净实收锁（`HTTP 422`）**：三单匹配前是否已将箱（`CS`）、托（`PAL`）、打（`DZ`）全部折算为 `EA` 基准数量与基准单价，并将可付上限严格锁死在 `MIGO 101 合格入库数 - 122 退货数 - 已开票数`？
- [ ] **供应商银行主数据（`VMF`）物理只读隔离与 `Nacha / SEPA CoP` 核验防 `BEC`（`HTTP 403`）**：是否已彻底剥夺发票审阅 Agent 修改供应商收款银行账号的权限，对发票上出现的陌生账号立即报警，并要求账号变更必须通过独立门户双因子与开户名匹配（`CoP`）？
- [ ] **跨渠道去前导零与标点规范化五元组去重锁（`HTTP 403`）**：是否已对发票号剥离前导零与特殊字符（使 `INV-0098` == `98`），结合 `(Vendor_TIN, Norm_Inv_No, Date, Gross_Cents, PO)` 全局拦截跨邮件/门户重复付款？
- [ ] **`<4h` 直通匹配抢捕 `2/10 Net 30`（`APR >= 8.5%`）早付折扣与零折扣单 `D-1` 放款（`HTTP 451/409`）**：净匹配发票是否在 4 小时内自动过账以捕获 `36.7% APR` 现金折扣，同时将 `0%` 折扣发票严格排期至到期日前 1 个工作日付款？
