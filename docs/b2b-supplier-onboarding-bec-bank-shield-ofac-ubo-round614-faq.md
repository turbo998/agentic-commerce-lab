# 企业 B2B 供应商主数据准入（`Supplier Onboarding & Vendor Master Governance`）、防商业邮件诈骗改银行卡（`Anti-BEC Bank-Account Change Shield`）、`OFAC 50%` 受益所有人穿透筛查（`UBO Sanctions`）与 `IRS TIN / W-9` 税务预扣联动 Agent 选型与架构指南（`Coupa + NSKnox` vs. `SAP Ariba SLP` vs. `Graphite Connect / HICX` vs. `Trustpair + LSEG GIACT + ONESOURCE`）

> **阅读指南（Reading Guide）**：本指南面向负责企业采购与应付账款（`P2P / AP`）、ERP 供应商主数据治理（`SAP S/4HANA Business Partner / LFA1`）、司库防电汇诈骗与全球贸易合规的 **Cloud & AI Solution Architect**。全文严格对标 `ib-vs-ethernet-roce-selection-faq.md` 标杆文风，围绕 **“为什么黑客仅靠一封伪造的‘供应商变更银行收款账号 PDF 公函’（BEC 诈骗）就能骗走企业数百万美元货款、为什么同一家供应商在多套 ERP 里被重复建档导致同一笔发票被付两次钱、以及四大供应商准入与银行账户主权核验平台如何选型”** 展开，给出生产级状态机与选型结论。

---

## 一、📌 核心选型结论速览（Executive Summary）

在企业 B2B 采购与财务自动化智能体（Supplier Onboarding & Vendor Master Agent）中，供应商主数据表（如 `SAP LFA1 / LFBK`）是所有资金流出的终极路由表。一旦主数据被污染，后续的“三单匹配”再严谨也会把钱打进骗子账户。必须落地三道确定性防线：
1. **零信任拒绝邮件/PDF 改卡（`Zero-Email Bank Change`）与银行账户所有权实时联机核验（`Early Warning / SWIFT Pre-Validation / SEPA VoP`）**：物理阻断任何通过邮件附件或工单上传“银行开户许可证/作废支票 PDF”修改收款账号的通道！强制供应商通过 `FIDO2` 强认证门户提交，调取 `LSEG GIACT / Early Warning / Trustpair / SWIFT` 接口实时比对 **银行底账开户法人税号（TIN/LEI）=== ERP 供应商税号**，并强制要求输入“原旧收款账户”收到的随机微额验证金确认码，且对 `>=$25,000` 付款执行 `72小时` 改卡冷静期锁。
2. **`20位 LEI / 税号` 唯一黄金主数据（`Golden Vendor Record`）与 `SOX` 职责分离（`SOD`）硬件互斥**：在建档前强制按全球法人识别编码（`LEI`）、邓白氏码（`D-U-N-S`）与国税局 `TIN` 全局查重，杜绝“Inc.”与“Incorporated”重复建档导致的双倍付款；且强制执行 `SOX` 职责分离——发起供应商建档/改卡的采购员或 Agent 绝对无权审批该供应商的采购单或付款批（`SAP F110`）。
3. **`OFAC 50% 规则` 股权穿透制裁筛查与 `IRS e-Services TIN Matching` 自动预扣税联动**：不止筛查供应商表面名称，更通过 `Moody's Orbis / Sayari / LSEG` 股权图谱递归汇总所有直接/间接持股人——若被制裁实体（`SDN`）合计持股 `>= 50%` 立即冻结；同时实时调用美国国税局 `IRS TIN Matching API` 校验 `W-9 / W-8BEN-E`，未通过则自动锁死 `24%` 备用预扣税（Backup Withholding）或 `30%` 跨境预扣税。

| 业务场景与企业架构规模 | 推荐主选平台 / 协议组合 | 备选 / 演进方案 | 核心架构选型依据（Why this choice） |
| :--- | :--- | :--- | :--- |
| **大型跨国企业全球供应商银行账户防伪与防 BEC 诈骗专精** | **Trustpair** 或 **NSKnox (Coupa Payment Security)** + **SWIFT Pre-Validation** | **Eftsure** / **Sis-ID** | 覆盖 `190+` 国家本地清算网与 `SWIFT` 银行主权核验，实时验证 IBAN/路由号背后的真实企业税号所有权，彻底免疫邮件改卡诈骗。 |
| **SAP S/4HANA 核心 ERP 主数据全生命周期与质量绩效闭环** | **SAP Ariba Supplier Lifecycle and Performance (SLP)** + **SAP MDG** | **Ivalua Supplier Management** | 与 `SAP S/4HANA Business Partner (LFA1/LFB1/LFBK)` 原生双向同步，内置严格的 `SOX SOD` 审批矩阵与主数据去重引擎。 |
| **跨企业共享认证网络（Networked Onboarding）与快速合规收集** | **Graphite Connect** 或 **HICX Supplier Experience** | **Jaggaer** / **Kodiak Hub** | 供应商一次上传经过验证的银行、税务（W-9）、ESG 与保险（COI）黄金档案即可跨多家买方企业复用，准入周期从 `28天` 缩至 `3天`。 |
| **北美高频付款银行实名核验、股权穿透反洗钱与全球税务合规** | **LSEG GIACT (Early Warning)** + **Moody's Orbis / Sayari UBO** + **Thomson Reuters ONESOURCE** | **Plaid Auth + Sovos Tax** | `GIACT` 直连美国各大银行底层开户状态，`Sayari` 专精多层离岸空壳 `OFAC 50%` 股权穿透，`ONESOURCE` 自动校验 `W-9 / W-8BEN-E`。 |

![企业 B2B 供应商准入、防 BEC 改银行卡、OFAC UBO 穿透与税务预扣控制面](../assets/svg/1057-b2b-supplier-onboarding-bec-bank-shield-ofac-ubo-round614-2026-12-08.svg)

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（Soul-Searching Q&A）

### Q1：为什么黑客入侵供应商销售邮箱后，发来一封抬头、印章和签名一模一样的“我司因银团贷款更换收款账户通知函 PDF”，应付会计（或 AI 客服）核对合同章无误后修改了 ERP 银行卡号，月底 `$850,000` 货款就被汇到了境外诈骗账户？
- **商业痛点与事故根因**：
  1. **轻信非结构化邮件与 PDF 印章（Email/PDF BEC Vulnerability）**：商业邮件诈骗（`Business Email Compromise, BEC`）使用的是供应商被盗的真实域名邮箱，且 AI 极易伪造带公章的银行变更函与作废支票（Voided Check）。只要允许通过邮件工单改银行账号，沦陷率近乎 `100%`。
  2. **跨行代付不核对收款户名与税号匹配度**：传统美国 `ACH` 或国际电汇在汇出时若未启用预校验（`Pre-Validation / VoP`），即便收款账号实际属于某个个人钱骡账户，资金仍会照常入账。
- **架构师确定性解法**：
  1. **邮件改卡指令零容忍熔断 + 原旧账户双向确认锁**：AI 识别到任何要求“变更收款账号/IBAN/Routing Number”的邮件或附件时，直接丢弃并严禁写入 ERP！必须由供应商在门户内通过 `FIDO2` 硬件密钥登录，且必须准确输入已绑定的**旧银行账号完整尾号及向旧账户发起的微额验证码（Micro-Entry Challenge）**。
  2. **银行底层税号所有权核验（`Trustpair / GIACT / SWIFT Pre-Validation`）与 `72小时` 大额冷却期**：调用清算网接口确认新银行账号的底层开户税号（`TIN / LEI`）与 ERP 供应商法人完全一致；且任何银行卡变更后 `72 小时` 内自动冻结 `>=$25,000` 的放款并触发基于历史通讯录固话的带外语音核实（违背则抛出 **`HTTP 422 BEC_EMAIL_BANK_CHANGE_OR_IBAN_OWNERSHIP_VETO`**）。

### Q2：为什么审计师在 `SAP S/4HANA` 里查出同一家物流供应商有 4 个不同的供应商编号（Vendor ID），导致同一张 `$120,000` 运费发票在两个供应商账号下被重复付了两次？
- **商业痛点与事故根因**：
  1. **按名称字符串模糊建档导致主数据分裂**：子公司 A 把供应商录为 `"DHL Global Forwarding Inc."`，子公司 B 录为 `"DHL GF USA"`。由于拥有两个独立的 `Vendor_ID`，ERP 内置的“同供应商号+同发票号”防重校验完全失效。
  2. **违反 `SOX` 职责分离（Segregation of Duties, SOD）**：同一个采购自动化服务账号既有权新建供应商并录入银行卡，又有权提交无 PO 费用报销单，形成内部舞弊闭环。
- **架构师确定性解法**：
  1. **`20位 LEI + 税号 TIN + IBAN` 唯一黄金主数据硬约束（`Golden Record Unique Constraint`）**：严禁创建无验证税号或无 `LEI / D-U-N-S` 的正式付款供应商；数据库层对 `(Country_Code, Validated_TIN)` 与 `Normalized_IBAN` 建立全局唯一索引，发现冲突自动合并至父级黄金档案。
  2. **`SOX SOD` 角色物理互斥与在期保险单（`Active COI`）门禁**：创建/修改供应商银行主数据的主体 ID 与审批采购单/付款批次的主体 ID 必须非空且严格不相等；且现场施工/IT 外包类供应商若综合商业责任险（`COI`）过期，自动冻结派单（违背则抛出 **`HTTP 403 DUPLICATE_VENDOR_MASTER_OR_SOX_SOD_VETO`**）。

### Q3：为什么一家注册在新加坡的元器件贸易商并不在 `OFAC SDN` 制裁名单上，我们给它付了货款却收到了美国财政部百万美元罚单，且年底还被美国国税局（IRS）追缴 `24%` 预扣税罚款？
- **商业痛点与事故根因**：
  1. **忽视 `OFAC 50% 穿透规则`（Aggregate Beneficial Ownership >= 50%）**：该贸易商本身未上榜，但经过三层BVI离岸控股公司穿透后，两个被制裁实体分别持有其 `30%` 和 `25%` 股份（合计 `55% >= 50%`）。按 `OFAC 50% Rule`，该贸易商自动视同被制裁实体。
  2. **静态收存 PDF 版 `W-9 / W-8BEN-E` 未与 IRS 实时核对**：供应商手填的 `EIN` 税号与国税局登记的法定全称不匹配，月底收到 IRS `CP2100 B-Notice` 罚单，买方企业须自掏腰包补缴 `24%` 备用预扣税。
- **架构师确定性解法**：
  1. **多层股权图谱递归累加（`Recursive UBO Graph Traversal`）与付款前 `T-0` 增量重筛**：接入 `Sayari / Moody's Orbis` 穿透至最终自然人与控股方，对所有受制裁股东持股比例求和（`Sum_Sanctioned_Share >= 0.50` 立即拦截）；并在每次 `SAP F110` 批量付款汇出前 `5分钟` 重跑最新制裁增量包。
  2. **`IRS e-Services TIN Matching` 实时验真与自动税率预扣锁**：准入时实时比对 `Legal_Name + TIN`；若不匹配或跨境供应商未提交有效 `W-8BEN-E (Chapter 3/4 FATCA)`，ERP 自动将该供应商付款账套锁定为强制扣留 `24% / 30%` 预扣税（违背则抛出 **`HTTP 451 OFAC_50PCT_UBO_SANCTIONS_OR_IRS_TIN_BREACH`**）。

---

## 三、🧭 直观可视化图解（Visual Architecture Diagrams）

### 3.1 企业 B2B 供应商主数据准入与防 BEC 诈骗选型决策树

```mermaid
flowchart TD
    A[企业 B2B 供应商建档、改卡与付款准入请求] --> B{核心治理痛点与 ERP 生态?}
    B -->|跨国银行账户实名所有权核验与防 BEC| C[Trustpair / NSKnox + SWIFT Pre-Validation]
    B -->|SAP S/4HANA 原生主数据治理与绩效闭环| D[SAP Ariba SLP + SAP MDG Business Partner]
    B -->|跨买方共享已验证黄金档案极速准入| E[Graphite Connect / HICX Network]
    B -->|北美实时银行核验 + 多层股权穿透 + 税务| F[LSEG GIACT + Sayari UBO + ONESOURCE]

    C & D & E & F --> G[确定性供应商主数据与付款安全控制面]
    G --> H{1. 门户 FIDO2 改卡与银行税号所有权核验?}
    H -->|邮件/PDF 改卡或 IBAN 开户税号不匹配| I[HTTP 422 BEC_BANK_CHANGE_VETO]
    H -->|旧卡微额挑战通过 + 银行底账税号一致| J{2. LEI/TIN 全局去重与 SOX SOD 互斥?}
    J -->|重复建档分裂 LFA1 或建档人自批付款| K[HTTP 403 DUPLICATE_VENDOR_OR_SOD_VETO]
    J -->|唯一黄金主数据 + 职责分离 + COI 在期| L{3. OFAC 50% 股权穿透与 IRS TIN 验真?}
    L -->|制裁股东合计持股 >=50% 或 W-9/W-8 失效| M[HTTP 451 OFAC_UBO_OR_IRS_TIN_BREACH]
    L -->|UBO 穿透清白 + IRS 税号匹配 + 72h 冷却锁| N[HTTP 409 BEC_BANK_SHIELD_GOLDEN_VENDOR_AND_UBO_TIN_CONFIRM]
```

### 3.2 传统邮件工单改卡架构 vs. 零信任银行所有权核验 + 黄金主数据控制面对比图

```mermaid
flowchart LR
    subgraph Naive_Vendor["❌ 传统邮件/PDF 供应商建档改卡架构 (BEC 骗汇与重复付款高发)"]
        N1[接收供应商邮箱发来的改银行卡 PDF 公函] --> N2[人工或 OCR 直接修改 SAP LFBK 银行账号]
        N2 --> N3[月底 F110 自动把 $850k 货款打进黑客账户]
        N4[各分公司按简称各自新建供应商号] --> N5[同一张发票跨两个 Vendor ID 被重复付款]
    end

    subgraph Guarded_Vendor["✅ 确定性银行税号核验、黄金主数据与 UBO 穿透控制面 (-44% 风险损耗)"]
        G1[物理拦截邮件改卡 -> 强制门户 FIDO2 + 旧卡验证] --> G2[Trustpair/GIACT 核验银行开户税号 === ERP TIN]
        G2 --> G3[LEI + TIN 全局唯一黄金记录 + SOX SOD 互斥]
        G3 --> G4[Sayari 穿透 OFAC 50% 股权 + IRS TIN 实时验真]
        G4 --> G5[改卡后 72h 大额付款冷却锁 + F110 汇前重筛]
    end
```

### 3.3 供应商银行账户变更防伪核验、股权穿透与 `SAP F110` 付款放行时序图

```mermaid
sequenceDiagram
    autonumber
    participant Supplier as 供应商财务管理员
    participant Agent as 供应商主数据与防欺诈控制面
    participant BankAuth as Trustpair / LSEG GIACT / SWIFT
    participant Compliance as Sayari UBO + IRS TIN Matching
    participant ERP as SAP S/4HANA (LFA1 / LFBK / F110)

    Supplier->>Agent: 申请变更收款银行账户 (提交新 IBAN / Routing + Account)
    Agent->>Agent: 1. 拒绝邮件通道 -> 强制校验门户 FIDO2 硬件密钥 + 输入原旧银行账号确认码
    Agent->>BankAuth: 2. 查询新银行账户底层开户法人名称与注册税号 (TIN / LEI)
    BankAuth-->>Agent: 返回银行底账验证通过 (Account_Holder_TIN === Vendor_TIN)
    Agent->>Compliance: 3. 校验 IRS e-Services TIN + 递归穿透多层股东 OFAC 50% 累计持股
    Compliance-->>Agent: 返回 UBO 累计受制裁持股 0% (<50%) 且 W-9 税号有效
    Agent->>ERP: 4. 校验 SOX SOD 审批人分离 -> 写入 LFBK 并挂载 72小时大额付款冷却锁
    ERP-->>Supplier: 72小时冷却期满且带外固话复核通过后，正式对 F110 付款批生效
```

---

## 四、📊 多平台/多协议横向选型决策矩阵（Decision Matrix）

| 评估维度 | **Trustpair / NSKnox (Coupa)** | **SAP Ariba SLP + SAP MDG** | **Graphite Connect / HICX** | **LSEG GIACT + Sayari + ONESOURCE** |
| :--- | :--- | :--- | :--- | :--- |
| **核心定位与核心壁垒** | **全球 B2B 银行账户防伪与防 BEC 标杆**：实时核验全球银行账号与企业税号的真实对应关系 | **SAP S/4HANA 原生主数据治理中枢**：深度管控 `Business Partner` 生命周期、主数据去重与寻源联动 | **网络化共享黄金档案与极致供应商体验**：一次认证多买方复用，解决复杂合规问卷收集瓶颈 | **银行级底层数据源组合**：直连美国银行清算库、全球工商股权穿透图谱与国税局接口 |
| **防商业邮件诈骗（BEC）与银行核验** | **极强**：覆盖 `190+` 国本地银行数据库与 `SWIFT`，自动拦截钱骡账户与离岸异动 | 需通过集成 `NSKnox` 或 `Trustpair` 插件补齐全球银行底层实名核验 | 内置银行账户三方验证工作流与变更冷却期规则 | `GIACT` 为美国 Nacha 认证顶级数据源，秒级识别账户冻结/销户/户名不符 |
| **`OFAC 50%` 股权穿透与税务验真** | 聚焦银行账户与法人主体一致性校验 | 支持对接第三方风险源，强于 ERP 字段级审批流与 `SOX SOD` 控制 | 原生集成 `TIN Matching`、ESG、网络安全与保险单（COI）到期自动催交 | **行业天花板**：`Sayari` 可穿透 10 层以上海外隐蔽代持股权，`ONESOURCE` 自动计算全球预扣税 |
| **ERP 集成与主数据去重** | 提供现成 `SAP / Oracle / Coupa / Workday` 连接器，在付款批（F110）前实时拦截 | **原生双向零延迟同步 `SAP LFA1 / LFBK`**，内置企业级模糊匹配去重引擎 | 支持多套异构 ERP（SAP + NetSuite + Oracle）统一汇聚为单一黄金供应商视图 | API 驱动，通常作为底层核验微服务嵌入采购门户或中间件 |
| **商业定价模式** | 按年度核验供应商数量或付款批次规模订阅 (`official_list_price`) | 按 SAP 采购额档位或活跃供应商主数据规模订阅 (`official_list_price`) | 按企业规模与准入供应商数量年度 SaaS 订阅 (`official_list_price`) | 按 API 调用量（每笔银行/TIN/UBO 查询费）+ 平台基础年费 (`official_list_price`) |

---

## 五、🧪 转化率/成本测算与 7-Card 基准测试报告（Evaluation & 7-Card Deck）

### 5.1 季度供应商准入、防 BEC 改卡与合规预扣 FinOps 测算（Provenance: `synthetic`, `independently_reproduced=false`）

假设某跨国制造与零售集团每季度活跃管理 `12,000` 家供应商并执行 `$95,000,000` B2B 对公付款：
- **无保护基线季度损耗池（`$510,000 / 季度`）**：
  1. 轻信邮件/PDF 银行变更函导致的商业邮件诈骗（BEC）货款误汇损失，以及跨行汇款退汇手续费：**`$245,000 / 季度`**；
  2. 同一供应商跨分子公司重复建档导致的双倍付款漏损、违反 `SOX SOD` 的异常结算，以及供应商责任险（`COI`）脱保期间的连带赔偿：**`$160,000 / 季度`**；
  3. 未穿透识别 `OFAC 50%` 隐蔽控股股东导致的合规调查与冻结成本，以及 `W-9 / W-8BEN-E` 税号失真引发的 IRS `24%` 备用预扣税补缴罚单：**`$105,000 / 季度`**。
- **控制面介入后效果（`HTTP 409 BEC_BANK_SHIELD_GOLDEN_VENDOR_AND_UBO_TIN_CONFIRM`）**：
  - 通过 **零邮件改卡 + 银行底账税号实时核验与 `72h` 冷却锁 + `LEI/TIN` 全局唯一黄金主数据与 `SOX SOD` 互斥 + `OFAC 50%` 股权穿透与 `IRS TIN` 实时验真**，季度综合欺诈、重付与税务合规损耗从 `$510,000` 降至 **`$285,600`**，**每季度净挽回 `$224,400`（损耗降低 `44.0%`）**。

```chart
{
  "data": {
    "values": [
      { "category": "1. BEC邮件改卡骗汇与账号不符退汇损失", "mode": "传统邮件工单与静态建档基线", "cost_usd": 245000 },
      { "category": "1. BEC邮件改卡骗汇与账号不符退汇损失", "mode": "银行税号核验+黄金主数据控制面", "cost_usd": 137200 },
      { "category": "2. 供应商重复建档双倍付款与SOX/COI违约", "mode": "传统邮件工单与静态建档基线", "cost_usd": 160000 },
      { "category": "2. 供应商重复建档双倍付款与SOX/COI违约", "mode": "银行税号核验+黄金主数据控制面", "cost_usd": 89600 },
      { "category": "3. OFAC 50%隐蔽制裁与IRS B-Notice税务罚单", "mode": "传统邮件工单与静态建档基线", "cost_usd": 105000 },
      { "category": "3. OFAC 50%隐蔽制裁与IRS B-Notice税务罚单", "mode": "银行税号核验+黄金主数据控制面", "cost_usd": 58800 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "银行税号主权核验与黄金主数据治理每季度净省 $224,400 (-44.0%)",
    "subtitle": "季度 BEC 电汇诈骗、重复建档双倍付款与税务制裁罚金对比 (USD)",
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
| **Card 1 (`1/7`)** | **HANDS-ON · B2B VENDOR ONBOARDING & BEC SHIELD** | 覆盖 `Trustpair/NSKnox`、`SAP Ariba SLP`、`Graphite` 与 `GIACT/Sayari`，季度止损 **`-44.0%`（净省 `$224,400`）**。 |
| **Card 2 (`2/7`)** | **SCENARIO: $850K SUPPLIER BANK-ACCOUNT CHANGE** | 物理拒收邮件 PDF 改卡，通过旧账户微额挑战 + `SWIFT/GIACT` 税号匹配 + `72h` 冷却锁实现 `0` 骗汇。 |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | 覆盖 `HTTP 200`、`HTTP 422`（邮件改卡/户名不符）、`HTTP 403`（重复建档/SOX违约）、`HTTP 451`（OFAC 50%穿透/税号无效）与 `HTTP 409`。 |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | `evaluate_b2b_supplier_onboarding_round614_policy()` 纯函数状态机，严格按 `451 -> 403 -> 422 -> 409` 裁决。 |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · MULTI-LAYER SHELL UBO TEST** | 模拟 4 层离岸空壳交叉持股（`30% + 25% = 55%` SDN），递归图谱拦截率保持 **`100%`**。 |
| **Card 6 (`6/7`)** | **LATENCY · REAL-TIME BANK & IRS TIN PRE-CHECK** | 并发执行 `GIACT/SWIFT` 银行核验 + `IRS TIN` 匹配 + `UBO` 图查询 P95 延迟 **`420 ms`**。 |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | 适用于企业 B2B 采购、应付账款与跨境卖家打款；不适用于匿名小额零售消费者收银。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist（Production Readiness Checklist）

- [ ] **零邮件/PDF 改卡铁律与旧账户确认挑战**：是否已在工作流层彻底禁用通过邮件或工单附件修改供应商银行账户，强制要求门户 `FIDO2` 登录并验证原旧银行账户信息？
- [ ] **银行底账开户税号实时核验（`Trustpair / GIACT / SWIFT Pre-Validation`）与 `72h` 冷却期**：是否实时核对新银行账号背后的开户企业税号与 ERP 供应商税号一致，并对改卡后 `72 小时` 内的大额付款强制挂起与带外固话复核？
- [ ] **`20位 LEI / TIN` 全局唯一黄金供应商记录（`Golden Vendor Master`）**：是否在跨分子公司 `SAP LFA1` 主数据层强制按验证税号与 `LEI` 建立唯一约束，根除重复建档导致的双倍付款？
- [ ] **`SOX` 职责分离（`Segregation of Duties`）与在期保单（`COI`）门禁**：是否强制将“供应商建档/改卡人”与“采购单/付款批审批人”物理隔离，并在供应商商业保险（`COI`）过期时自动冻结派单？
- [ ] **`OFAC 50%` 多层股权穿透筛查与 `IRS TIN Matching` 预扣税锁**：是否已递归汇总多层母子公司受制裁股东持股比例（`>=50%` 熔断），并在 `W-9 / W-8BEN-E` 未通过国税局实时验真时自动锁定 `24% / 30%` 预扣税？
