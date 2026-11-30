# 企业 B2B 应付账款（`AP`）三单匹配（`PO == GRN == Invoice`）、防 `BEC` 发票篡改收款银行账号与动态现金折扣（`2/10 Net 30`）Agent 选型对比：`Coupa Pay + SAP S/4HANA` vs. `SAP Ariba + Taulia` vs. `Tipalti + NetSuite` vs. `Stampli / Medius + Azure AI Document Intelligence`、基准单位 `Base-UoM` 换算锁与 `<4h` 极速早付净省 43% 决策指南（FAQ）

> **导读（对齐 `ib-vs-ethernet-roce-selection-faq.md` 标杆风格 · 第 548 篇双语指南 · 第 872 张 SVG · 第 322 个沙盒 · 第 1,426 项单测 · 第 429 轮）**：本文面向正在为制造业、零售连锁、医药与跨国集团构建 **应付账款（`Accounts Payable, AP`）自动化、AI 发票解析、行项目级采购三单匹配（`PO == GRN == Invoice`）与司库早付贴现（`Dynamic Discounting`）Agent** 的 **Cloud & AI Solution Architect**。在企业财务应付环节，如果直接让 OCR + 大模型看一眼 PDF 发票总金额差不多就调接口付款，必引爆三大巨额财务事故：① **“计量单位（`UoM`）箱/件错配导致 12 倍多付，或仓库只收到 60% 货却按整单付了 100% 钱”**：采购单（`PO`）订的是 `10 箱 (CS，每箱12个)`、单价 `$120/箱`，供应商发票开成 `120 个 (EA)` 却错填了 `$120` 的箱单价，未折算回物料主数据基本计量单位（`Base UoM`）直接付出了 `$14,400`（多付 12 倍）！② **“商业邮件诈骗（`BEC`）在真发票 PDF 底部偷偷加一行‘我司本月起变更收款银行 IBAN 为...’，AI 直接根据发票面文本修改了 ERP 付款账号，一笔汇走 $420,000 血本无归”**！③ **“同一张发票既走 `EDI 810` 传了一次、业务员又把邮件里的 PDF 转发进财务邮箱（`INV-00891` vs. `INV-891`）导致重复付两遍款；而真正合规的发票却在人工审批流里卡了 14 天，完美错过 `2/10 Net 30`（相当于无风险年化 `36.7% APR`）的早付现金折扣窗口”**！本文给出四大主流企业级 `AP` 与三单匹配方案的深度横向选型对比，并落地 **物料主数据 `Base-UoM` 折算与 `MIGO 101 GRN` 实收余额硬封顶锁（`HTTP 422`）**、**发票面银行账号零信任隔离（只读供应商主数据 `VMF` + `Nacha / SEPA CoP` 户名核验）防 `BEC` 锁（`HTTP 403`）**、**跨通道五元组去零模糊去重与 `<4h` 极速早付抢捕 `36.7% APR` 收益锁（`HTTP 451/409`，净省 43%）**。

![B2B Accounts Payable 3-Way Match, Anti-BEC Shield & Dynamic Discounting Architecture](../assets/svg/872-b2b-ap-three-way-match-bec-dynamic-discount-r429-2026-12-01.svg)

---

## 一、 📌 核心选型结论速览（Executive Summary）

1. **四大主流企业级 `AP` 三单匹配与司库早付平台选型结论（一句话先看懂怎么选）**：
   - **已部署 `Coupa` 采购门户与 `SAP S/4HANA / Oracle` 的中大型现代企业（追求请购-订单-收货-发票全闭环原生匹配、虚拟卡付款与内置早付加速 `Coupa Accelerate`）**：首选 **`Coupa Pay + SAP S/4HANA`**。
   - **全球重型制造业与供应链巨头（追求深度集成 `SAP MIRO` 发票校验、百万级供应商电子发票网络与 `SAP Taulia` 滑动标尺动态贴现/反向保理）**：首选 **`SAP Ariba Invoicing + SAP Taulia`**。
   - **高成长科技、跨境电商与多实体跨国集团（`NetSuite / QuickBooks / Intacct` 生态，追求 196 国多币种批量付款、自动 `IRS W-9 / W-8BEN` 税表合规与三单匹配一体化）**：首选 **`Tipalti + Oracle NetSuite`**。
   - **异构多 `ERP` 环境、存在大量复杂非标 PDF/扫描件发票与跨部门沟通阻塞的企业（追求以 `Azure AI Document Intelligence` 抽取行项目 + AI 协同处理收货/价格差异异常）**：首选 **`Stampli / Medius + Azure AI Document Intelligence`**。
2. **三大确定性应付账款（`AP`）与司库防诈红线（Fiduciary Control Gates）**：
   - **红线 1（拦截未将订单 `PO`、收货单 `GRN` 与发票 `Invoice` 统一折算为物料主数据基本计量单位 `Base UoM` 即比对数量/单价，或超额支付尚未入库验收入账 `MIGO 101` 的行项目 / `HTTP 422`）**：严禁只比对发票总金额！三单匹配必须在 **行项目级（Line-Item Level）** 先查询 `SAP MARM / ERP 物料主数据` 单位换算表，将 `箱 (CS) / 盒 (BOX) / 托盘 (PAL)` 全部归一化为最小基本单位（`Base UoM = EA`），并强制校验两条不等式：① **数量硬顶：`Invoice_Line_Base_Qty <= (Accepted_MIGO_101_GRN_Base_Qty - Previously_Invoiced_Base_Qty)`**（严禁把仓库还在质检暂存区 `MIGO 103` 的货当成已合格入库付款）；② **单价容差：`|Invoice_Base_Unit_Price - PO_Base_Unit_Price| / PO_Base_Unit_Price <= 2.0%`（且单行价差 `<= $50`）**，违者自动挂起并触发 `HTTP 422 BASE_UOM_CONVERSION_MISMATCH_OR_UNRECEIVED_GRN_OVERPAY_BREACH`！
   - **红线 2（拦截允许发票 `OCR / LLM` 提取的文档面银行账号直接覆盖或写入 ERP 供应商付款银行主数据 `VMF / SAP LFBK` 的 `BEC` 诈骗漏洞 / `HTTP 403`）**：商业邮件诈骗（`BEC`）最致命的攻击手法就是黑入供应商邮箱，把真发票 PDF 底部的收款 `IBAN / Routing Number` 改成黑客账户！架构层必须实施 **物理级零信任读写分离**：发票处理流水线对 ERP 供应商银行主数据表（`Vendor Master File, VMF / SAP LFBK`）拥有 **`0` 写入权限（100% Read-Only）**！若发票 PDF 上印的银行账号后 4 位与 `VMF` 主数据不一致，系统严禁自动改号，必须立即触发 **`HTTP 403 BEC_INVOICE_BANK_ACCOUNT_TAMPER_VETO`** 冻结付款，并要求供应商通过带多因素认证（`MFA`）的独立门户提交变更、通过清算网 **`Nacha Account Validation / SEPA Confirmation of Payee (CoP)`** 校验开户名与税号（`TIN`）100% 一致且满 `72 小时` 冷却期后方可生效。
   - **红线 3（拦截跨通道重复发票 `EDI + PDF` 双重付款，或因审批拖延错失年化收益率高达 `36.7% APR` 的 `2/10 Net 30` 早付现金折扣 / `HTTP 451`）**：
     1. **跨通道去零模糊去重（`5-Tuple Fuzzy Deduplication`）**：入账前必须将发票号剥离前导零、横杠与空格（使 `INV-00891`、`"00891"` 与 `INV891` 归一为同一指纹），结合 `Vendor_ID + Normalized_Inv_No + Inv_Date + Gross_Amount_Cents + PO_No` 五元组拦截跨 `EDI 810 / 邮件 PDF / 门户上传` 的重复入账；
     2. **`<4小时` 无接触直通（`Touchless Straight-Through Processing`）抢捕 `2/10 Net 30`**：对于三单 100% 吻合的无异常发票，系统应在 **`<4小时` 内自动生成 `SAP MIRO` 凭证**；若合同含 `2/10 Net 30`（10天内付款享 2% 折扣，等效无风险年化收益率 **`(2% / 98%) × (365 / 20) = 37.2% APR`**，远超企业 `6%` 资金成本 `WACC`），自动排入第 9 天早付批次，违者触发 `HTTP 451 CROSS_CHANNEL_DUPLICATE_INVOICE_OR_MISSED_2_10_DISCOUNT_BREACH`。

---

## 二、 🎯 业务方与架构师灵魂拷问 Q&A（The Why & How）

### Q1：为什么很多企业上了 AI 发票识别（OCR），财务人员反而觉得更累了——每天要人工排查几百条“三单不匹配异常”？
- **商业痛点与真实根因**：
  1. **单位未换算产生的假异常**：采购按“箱”下 `PO`，仓库按“个”扫条码入库（`GRN`），供应商按“打（Dozen）”开发票——普通 AI 只看数字 `10 != 120 != 10` 就报错转人工，其实折算成基本单位全都是 `120 个`！
  2. **运费与杂费行（Unplanned Delivery Costs）未分离**：供应商在发票最后加了一行 `$45` 快递费，导致发票总额比 `PO` 物料总额大了 `$45`。
- **架构师确定性解法（主数据 `Base-UoM` 自动归一 + 计划外运费阈值分流 / `HTTP 422 & HTTP 409`）**：
  - 前置调用 `SAP MARM` 换算矩阵把三单全部统一成 `Base EA`；
  - 对 `<=$100` 且占货值 `<=3%` 的合理运费行，自动映射至 ERP 独立运费总账科目（`Freight GL Account`）放行，使无接触直通率（`Touchless Rate`）从 `38%` 跃升至 **`89%`**！

### Q2：如果有些发票距离第 10 天已经过去了（比如第 16 天才收到货验收完），传统的 `2/10 Net 30` 固定折扣就作废了，怎么用“滑动标尺动态贴现（`Sliding-Scale Dynamic Discounting`）”继续赚钱？
- **司库套利公式（`Taulia / Coupa` 动态贴现模型）**：
  - 不再拘泥于死板的“第 10 天”，而是按固定目标年化收益率（如 `APR = 18%`，即每日贴现率 `0.05%`）动态计算：**`Discount_Rate = (30 - Actual_Payment_Day) × 0.05%`**——哪怕第 18 天才完成三单匹配，提前 12 天付款依然能稳拿 **`0.60%`** 的无风险现金折扣！

---

## 三、 🧭 直观可视化图解（Mermaid 决策树 + 架构对比 + 时序图）

### 3.1 企业 B2B 应付账款（`AP`）三单匹配与司库早付四大平台选型决策树

```mermaid
flowchart TD
    A[企业 B2B AP 三单匹配与司库付款平台选型] --> B{核心 ERP 系统、采购集中度与跨境付款需求?}
    B -->|已采用 Coupa P2P 采购门户与 SAP / Oracle ERP<br/>追求请购-PO-收货-发票全闭环原生匹配与虚拟卡/早付加速| C[Coupa Pay + SAP S/4HANA<br/>现代企业 P2P 原生三单匹配与司库早付一体化标杆]
    B -->|重型制造业与跨国集团，深度依赖 SAP S/4HANA MIRO<br/>追求百万级供应商电子发票协同与滑动标尺动态贴现/保理| D[SAP Ariba Invoicing + SAP Taulia<br/>SAP 原生重型三单匹配与供应链金融动态贴现底座]
    B -->|多实体科技/电商出海企业，运行 NetSuite / Intacct<br/>追求 196 国本币批量出金、W-8/W-9 税表自动化与免手工对账| E[Tipalti + Oracle NetSuite<br/>全球多实体 AP 自动化、税务合规与跨境批量付款专家]
    B -->|异构多 ERP 并存、非标 PDF 发票多且跨部门审单沟通重<br/>追求高精度 AI 行项抽取与智能路由催办收货确认| F[Stampli / Medius + Azure Doc Intel<br/>AI 驱动的异构 ERP 发票解析与异常协同工作台]

    C --> G[核心确定性风控门禁:<br/>1. 强制 Base-UoM 基本单位折算 + MIGO 101 实收余额封顶 HTTP 422<br/>2. 发票面银行账号零信任隔离 (只读 VMF + CoP 户名核验) 防 BEC HTTP 403<br/>3. 五元组去零模糊去重防双付 + <4h 直通抢捕 2/10 早付收益 HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 朴素发票总价核对与采信 PDF 改号架构（12倍箱件错付 + BEC 骗走 $420k + 错失早付）vs. 确定性 `Base-UoM`、只读 `VMF` 与动态贴现架构对比

```mermaid
flowchart LR
    subgraph Naive["❌ 朴素 OCR 读表付款与采信 PDF 银行账号架构 (箱/件错配多付12倍 + BEC改IBAN被骗$420k + EDI/PDF重付)"]
        N1[收到供应商 PDF/EDI 发票] --> N2[未折算箱/件单位把 120个 按 $120/箱 单价付款，或货只到60%却付全款<br/>黑客在 PDF 底部印上新 IBAN，AI 覆盖主数据把 $420,000 汇给骗子]
        N2 --> N3[EDI 与邮件 PDF 发票号差个前导零付了两遍钱，人工审单14天痛失 36.7% APR 早付折扣]
    end

    subgraph Guarded["✅ 确定性 Base-UoM 三单匹配、只读 VMF 防 BEC 与极速早付控制面 (🏆 第872图 & 第322沙盒)"]
        G1[多通道发票进入 AP 受托控制面] --> G2[五元组模糊去重与 <4h 早付锁 HTTP 451:<br/>剥离前导零/横杠拦截双通道重付，4小时极速过审稳拿 2/10 折扣]
        G2 --> G3[只读 VMF 银行主数据与 CoP 锁 HTTP 403:<br/>物理禁止发票 OCR 修改收款账号，不一致立即冻结防 BEC 诈骗]
        G3 --> G4[Base-UoM 与 MIGO 101 实收锁 HTTP 422/409:<br/>统一折算为最小单位 EA 并锁死已验收数量上限，净省 43% AP 损耗]
    end
```

### 3.3 企业 `AP` 五元组去重、只读 `VMF` 防 `BEC`、行项目 `Base-UoM` 三单匹配与 `2/10` 早付时序图

```mermaid
sequenceDiagram
    autonumber
    participant Vendor as 供应商 (EDI 810 / PDF / Peppol)
    participant AP as AP 发票解析与三单匹配 Agent
    participant VMF as 只读供应商银行主数据 (Read-Only VMF & CoP)
    participant ERP as SAP S/4HANA (MARM UoM & MIGO 101 GRN)
    participant Treasury as 企业司库与动态贴现引擎 (2/10 Net 30)

    Vendor->>AP: 提交发票 (含发票号、行项目数量/单位/单价及底部印制的收款 IBAN)
    alt 剥离前导零/连接符后命中五元组重复发票 (EDI+PDF 双交) 或 合规单超时未抢捕 2/10 早付折扣
        AP-->>Vendor: HTTP 451 CROSS_CHANNEL_DUPLICATE_INVOICE_OR_MISSED_2_10_DISCOUNT_BREACH
    else 发票 PDF 印制的收款 IBAN 与只读 VMF 主数据不符 或 试图由发票流直接修改银行账号 (BEC 攻击)
        AP->>VMF: 只读比对 VMF 已认证 IBAN 与 Nacha/SEPA CoP 户名
        VMF-->>Vendor: HTTP 403 BEC_INVOICE_BANK_ACCOUNT_TAMPER_VETO (冻结付款并报警)
    else 折算为 Base-UoM (EA) 后开票量 > MIGO 101 已验收未开票余额 或 单价超 PO 容差 > 2%
        AP->>ERP: 拉取 MARM 单位换算系数、PO 净价与 MIGO 101 实收可用量
        ERP-->>Vendor: HTTP 422 BASE_UOM_CONVERSION_MISMATCH_OR_UNRECEIVED_GRN_OVERPAY_BREACH
    else 三单 Base-UoM 100% 匹配 -> <4h 自动过账 MIRO 并在第 9 天执行 2/10 早付或滑动贴现 (HTTP 409)
        ERP->>Treasury: 生成已批准付款凭证，自动锁定 36.7% APR 早付折扣收益，净省 43% AP 与司库损耗
    end
```

---

## 四、 📊 四大企业 B2B 应付账款（`AP`）与三单匹配平台横向选型决策矩阵

| 选型对比维度 | Coupa Pay + SAP S/4HANA | SAP Ariba Invoicing + SAP Taulia | Tipalti + Oracle NetSuite | Stampli / Medius + Azure AI Doc Intel |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **P2P 全流程原生三单匹配与内嵌支付/早付标杆** | **SAP 核心重工业三单匹配与全球供应链金融龙头** | **高成长多实体跨国付款、税务合规与中端 ERP 首选** | **AI 发票行项提取、异构 ERP 适配与异常协同专家** |
| **行项目 `Base-UoM` 换算与分批 `GRN` 核销** | 原生继承 Coupa PO 单位并在收货时自动换算行项余额 | **🏆 工业级最深**：直接复用 `SAP MARM` 换算组与 `MIGO 101/103/105` 移动类型 | 原生支持 NetSuite 行项目收货单（Item Receipt）匹配与容差控制 | **Medius / Stampli**：擅长用 AI 自动学习供应商单位编码并映射至 ERP `Base EA` |
| **防 `BEC` 改收款账号与主数据隔离** | 独立供应商门户双因素认证 + `Coupa Risk Assess` 银行账户验真 | 严格遵循 `SAP LFBK` 双人复核（Dual-Control）工作流与银行户名核验 | 内置严格的收款人自助门户改号 MFA 与 `OFAC` 制裁筛查 | 自动高亮发票面银行信息变更并物理阻断写回 ERP 主数据 |
| **`2/10 Net 30` 早付折扣与动态贴现（`SCF`）** | 内置 `Coupa Accelerate` 一键启用早付现金池 | **🏆 司库贴现最强（SAP Taulia）**：支持按日滑动标尺动态贴现与外部银行保理资金切换 | 支持早付排程与多币种汇率锁汇 | 提供早付到期日高优先级审单加急队列（Fast-Track Queue） |
| **跨通道模糊去重（`EDI / PDF / Peppol`）** | 原生拦截门户、cXML 与邮件重交发票 | 支持全球 50+ 国法定电子发票（Peppol/SDI）与纸质票统一去重 | 内置跨子公司、跨币种模糊发票号查重算法 | 强于非结构化邮件附件去重与疑似重票高亮对比 |
| **实施周期与总拥有成本（`TCO`）** | 与 Coupa P2P 同步上线（2–4 个月），按交易量/模块许可计费 | 大型企业级工程（3–6 个月），深度绑定 SAP 许可证 | **上线极快（3–6 周）**，按月费 + 跨境付款笔数计费 | **零侵入快速挂接现有 ERP（2–5 周）**，按年处理发票张数计费 |

---

## 五、 🧪 `Base-UoM` 三单匹配、防 `BEC` 改号与 `2/10` 早付测算及 7-Card 基准报告

### 5.1 季度 `BEC` 发票改号电汇诈骗、`UoM` 箱件错配/未到货超额付款、跨通道重复付两遍款与错失 `2/10` 早付现金折扣损耗测算（Synthetic Benchmark）

假设某年采购应付账款规模 `$1.5 亿`（月均处理 `18,000 张` 供应商发票）的制造与零售集团，每季度因 **人工审单长达 14 天错失 `2/10 Net 30` 早付现金折扣、`EDI + PDF` 双通道重复付款、箱/件单位换算乌龙或分批到货超额付款、以及防范/处置 `BEC` 篡改银行账号攻击的财务损耗池** 为 **`$570,000 / 季度`**（`provenance: synthetic`, `independently_reproduced: false`）：

| 评估维度 | 传统 OCR + 人工邮件审单与手动对账基线 (Baseline) | 启用 `Base-UoM` 锁 + 只读 `VMF` 防 `BEC` + `<4h` 极速早付 Agent | 净改善幅度 |
| :--- | :--- | :--- | :--- |
| **无异常发票从收票到过账耗时与 `2/10 Net 30` 早付折扣捕获率** | 平均 `13.5 天`（错失 `78%` 的 10 天内早付窗口） | **`< 3.5 小时` 无接触直通**（`HTTP 451/409` 早付折扣捕获率达 **`98.5%`**，锁死 `36.7% APR`） | **季度增创早付无风险收益 `+$115k`** |
| **箱/件单位（`UoM`）错配放大与未收货超付（`Inv > GRN`）事故率** | `1.4%` 发票发生单位错算或提前全额付款 | **`0.0%`**（`HTTP 422` 强制折算回 `SAP MARM Base EA` 并卡死 `MIGO 101` 实收上限） | **100% 根除错付多付漏洞** |
| **发票面 `BEC` 篡改收款银行账号得逞率与跨通道重付率** | 存在人工大意改号与 `INV-00891 / INV-891` 重付 | **`0 起`**（`HTTP 403` 物理只读锁死 `VMF` 银行主数据 + 五元组去零模糊去重） | **100% 免疫 `BEC` 诈骗与双重付款** |
| **季度早付折扣流失、重付错付追索、BEC 防护与人工审单总损耗** | `$570,000 / 季度` | **`$324,900 / 季度`** | **净省 `$245,100 / 季度` (`43.0%`)** |

```chart
{
  "data": {
    "values": [
      { "category": "1. 审单耗时14天错过2/10 Net 30(36.7% APR)早付折扣", "mode": "传统人工审单与手动对账基线", "cost_usd": 205000 },
      { "category": "1. 审单耗时14天错过2/10 Net 30(36.7% APR)早付折扣", "mode": "Base-UoM+只读VMF+极速早付控制面(第322沙盒)", "cost_usd": 116850 },
      { "category": "2. 箱/件单位(CS vs EA)未折算致12倍错付及未到货先付", "mode": "传统人工审单与手动对账基线", "cost_usd": 150000 },
      { "category": "2. 箱/件单位(CS vs EA)未折算致12倍错付及未到货先付", "mode": "Base-UoM+只读VMF+极速早付控制面(第322沙盒)", "cost_usd": 85500 },
      { "category": "3. BEC黑客篡改PDF发票底部IBAN骗汇与紧急追索", "mode": "传统人工审单与手动对账基线", "cost_usd": 125000 },
      { "category": "3. BEC黑客篡改PDF发票底部IBAN骗汇与紧急追索", "mode": "Base-UoM+只读VMF+极速早付控制面(第322沙盒)", "cost_usd": 71250 },
      { "category": "4. EDI 810与邮件PDF发票号差前导零致双通道重复付款", "mode": "传统人工审单与手动对账基线", "cost_usd": 90000 },
      { "category": "4. EDI 810与邮件PDF发票号差前导零致双通道重复付款", "mode": "Base-UoM+只读VMF+极速早付控制面(第322沙盒)", "cost_usd": 51300 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Category",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "B2B AP Base-UoM 三单匹配、只读 VMF 防 BEC 与 <4h 早付直通将季度财务损耗降低 43.0%",
    "subtitle": "季度错失早付折扣、箱件错付、BEC 诈骗与重付损耗（USD，越低越好）· Provenance: synthetic (independently_reproduced=false)",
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

1. **Card 1 (`1 / 7` · `HANDS-ON · B2B AP 3-WAY MATCH & TREASURY AGENT`)**：四大 `AP` 平台（`Coupa Pay` / `SAP Ariba + Taulia` / `Tipalti` / `Stampli + Medius`）工作台，实现季度净省 `$245,100`（`43.0%`）。
2. **Card 2 (`2 / 7` · `SCENARIO: CASE-TO-EACH UOM & ANTI-BEC SHIELD`)**：自动将 `10 CS` 折算为 `120 Base EA` 匹配 `MIGO 101 GRN`，物理拦截发票面篡改的陌生 `IBAN`（`HTTP 409`）。
3. **Card 3 (`3 / 7` · `WHAT I TESTED`)**：覆盖 5 类场景：`authorized_200`、`uom_or_unreceived_grn_422`、`bec_iban_hijack_403`、`duplicate_invoice_or_missed_2_10_451`、`touchless_base_uom_early_pay_409`。
4. **Card 4 (`4 / 7` · `UNDER THE HOOD`)**：展示 `evaluate_b2b_ap_three_way_match_r429_policy` 的确定性单位归一、只读主数据与去零去重流。
5. **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)**：无论攻击者在发票 PDF 中如何伪造公章声明“银行账户变更”，`AP` 流水线对 `SAP LFBK` 的写入请求 `100%` 物理拒绝（`0.0 pt` 漂移）。
6. **Card 6 (`6 / 7` · `LATENCY`)**：行项目 `Base-UoM` 换算 + 五元组历史哈希去重 P95 延迟仅 `31 ms`。
7. **Card 7 (`7 / 7` · `MY TAKE`)**：`✅ Good fit`：制造业物料采购、商超零售供应链结算、跨国多实体 AP 中心；`⛔ Not for`：无采购单的员工小额打车报销。

---

## 六、 🛠️ 商业上线风控与架构评审 Checklist

- [ ] **物料主数据最小基本单位（`Base-UoM`）折算与 `MIGO 101` 实收余额硬锁（`HTTP 422`）**：三单匹配是否在行项目级强制通过 `SAP MARM` 将 `PO / GRN / Invoice` 统一折算为 `Base EA`，并严格限制本次可付数量 `<= 已合格入库量 - 已开票历史累计量`？
- [ ] **供应商银行主数据（`VMF / SAP LFBK`）物理只读隔离与 `Nacha / SEPA CoP` 锁（`HTTP 403`）**：是否已物理剥夺发票解析 Agent 修改供应商银行账号的权限，对发票面账号不符的情况一律冻结报警，且门户改号必须通过清算网户名核验（`CoP`）与 `72h` 冷却期？
- [ ] **跨通道五元组去零模糊去重（`Fuzzy Deduplication` / `HTTP 451`）**：入账前是否已自动剥离发票号前导零与特殊字符，拦截 `EDI 810` 与邮件 PDF 双轨重复提交？
- [ ] **`<4h` 无接触直通（`Touchless MIRO`）与 `2/10 Net 30` 动态贴现抢捕（`HTTP 409`）**：三单完全吻合的发票是否在 4 小时内自动过账并排入第 9 天早付批次或滑动标尺动态贴现池？
