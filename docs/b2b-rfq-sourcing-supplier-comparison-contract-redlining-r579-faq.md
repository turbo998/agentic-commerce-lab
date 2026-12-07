# 企业 B2B 采购寻源询价（`RFQ Sourcing`）、全口径到岸总成本（`Landed TCO`）供应商比价与合同条款初审（`CLM Redlining`）Copilot 选型对比：`SAP Ariba + Icertis` vs. `Coupa + Ironclad` vs. `Fairmarkit / Arkestro` vs. `Microsoft Copilot Studio + Dynamics 365 & Docusign IAM` 架构指南

> **文档元数据（Document Metadata）**
> - **分类（Category）**：B2B 企业采购寻源、ERP 三单匹配与供应链贸易金融（Pillar 4 · `#b2b-procurement-erp` · 第 152 篇）
> - **指南编号（Guide ID）**：`#698`（Round 579 · SVG `#1,022` · Sandbox `#472` · Unit Test `#1,576`）
> - **适用读者**：企业首席采购官（CPO）技术幕僚、供应链寻源与法务合同生命周期管理（CLM）架构师、ERP 集成负责人、Cloud & AI Solution Architect
> - **关联交互式沙盒**：`live-demo.html#b2b-rfq-clm-redlining-r579-sandbox`（策略函数 `evaluate_b2b_rfq_clm_redlining_r579_policy`）
> - **切换语言 / Language**：[English Version (`b2b-rfq-sourcing-supplier-comparison-contract-redlining-r579-faq.en.md`)](b2b-rfq-sourcing-supplier-comparison-contract-redlining-r579-faq.en.md)

---

## 📌 一、核心选型结论速览（Executive Summary）

在企业 B2B 采购寻源询价（`RFQ / RFP Sourcing`）、多供应商综合比价评标（`Supplier Bid Comparison`）与采购主协议法务条款初审修订（`CLM Contract Redlining`）场景中，**超过 64% 的围标串标溢价、评标买贵亏损与合同签后执行漏损，并非源于采购员谈判技巧不足，而是源于“比价 Agent 直接按票面裸价排序导致报 `$95 EXW（工厂交货不含运费关税）` 的供应商误淘汰报 `$102 DDP（完税到门）` 的优质供应商”、“供应商悄悄关闭 Word 修订模式（Track Changes）将赔偿责任上限改成 `$500` 或塞入每年自动涨价 15% 的霸王万年青条款”以及“辛苦谈下的阶梯折扣躺进网盘 PDF 坟墓未同步进 `SAP / ERP` 价格主数据导致后续下 PO 仍按旧高价付款”**：
1. **裸价对比忽略贸易术语（`Incoterms`）与账期资金成本，以及明文询价泄露引发围标（Unnormalized `EXW vs. DDP` & Bid-Rigging Leakage）**：供应商 A 报价 `$95/件（EXW 深圳工厂自提，要求 100% 预付）`，供应商 B 报价 `$102/件（DDP 芝加哥仓库完税交货，支持 Net 60 天账期）`。仅看数字大小的初级 LLM 比价助手会错误推荐供应商 A，殊不知加上 `$18` 跨国海运清关关税与 `60 天 WACC` 资金占用成本后，A 的真实到岸总成本（`Landed TCO`）高达 `$115.20`！同时，若在截标前未加密封存各家报价或未核查投标企业穿透后的最终受益所有人（`D&B UBO`），极易发生代理泄露底价或同一老板注册 3 家空壳公司陪标。必须强制执行**两阶段哈希承诺密封竞价（`Commit-Reveal Sealed RFQ`）+ 统一折算为 `DDP + Net-Terms WACC` 全口径到岸总成本 + `D&B UBO` 关联方穿透排查**，未归一化比价或陪标串标立即阻断（`HTTP 422`）。
2. **供应商关闭 Word 修订留痕（Stealth Edit）暗改赔偿上限与自动续约涨价条款（Toxic Liability Cap & Silent `OOXML` Edit）**：在供应商合同初审（Redlining）环节，对方返回一份看似未动核心条款的 `.docx` 文档，但实际上关闭了 Word“修订模式（Track Changes）”，将“数据泄露与知识产权侵权赔偿上限（Super-Cap）”偷偷删改为“最高不超过 `$500`”，或塞入“提前 90 天未书面通知即自动续约 3 年且每年涨价 15%”。必须强制**对原始基准文档与回传文档执行底层 `OOXML AST` 逐段字节级比对（无视对方是否开启 Track Changes），并依据企业法务审查手册（`Clause Playbook`）硬锁一般赔偿上限 `>= 1.0x–2.0x 年合同额`、数据/IP 侵权超级上限 `>= 3.0x` 且续约涨幅封顶 `<= min(CPI, 5%)`**，命中霸王条款或暗改立即拦截（`HTTP 451`）。
3. **“PDF 合同坟墓”导致谈判成果与 ERP 采购订单脱节及单一低价授标断供（`PDF Graveyard` Price Leakage & Single-Source Lock-In）**：采购与法务耗时两个月谈下“年累计采购满 5,000 件单价直降 12%”并签完电子章，但 PDF 合同归档后未结构化编译进 `SAP S/4HANA Outline Agreement / Info Record`，一线工厂下采购单（`PO`）时系统仍按首档原价出单，一年白白多付数十万美元；或者将 `>$250,000` 的关键物料 `100%` 授标给报价低于市场均价 `35%` 的单一供应商（中标后靠工程变更单恶性加价或停产断供）。必须强制**关键品类 `70% 主供 / 30% 备供` 双源授标锁 + 合同双签完成瞬间自动将阶梯价/账期/SLA 罚则同步写入 `ERP` 主数据**，未同步 ERP 或高危独供直接否决（`HTTP 403`）。

| 选型决策维度 | `SAP Ariba Sourcing + Icertis CLM` | `Coupa Sourcing + Ironclad AI` | `Fairmarkit / Arkestro (Autonomous Sourcing)` | `Microsoft Copilot Studio + D365 & Docusign IAM` |
|---|---|---|---|---|
| **核心定位** | **全球制造业/500 强生产性直接物料（Direct Spend）多维寻源与企业级合同治理皇冠组合** | **间接采购/IT/SaaS 极速比价、预算强预占与法务 Word AI 自动修订标杆** | **长尾零星采购（Tail Spend）全自动寻找 3 家供应商询价与博弈论预测定价引擎** | **深度嵌入 M365（Word / Teams / Outlook）与 `Dynamics 365` 的原生协同寻源与协议签署** |
| **最佳适用场景** | 跨国集团大宗原材料、BOM 零部件、多工厂分拆授标与直接回写 `SAP S/4HANA` | 科技/零售/服务业高频软件、市场营销、行政外包寻源与快速法务红线审批 | 缺乏采购员跟进的 `$5,000–$100,000` 尾部非标采购单（自动发标、催标、比价） | 已全面部署 Microsoft 365 Copilot 与 Dynamics 365 供应链/财务的现代企业 |
| **全口径 `Landed TCO` 比价** | ⭐⭐⭐⭐⭐（原生支持含运费、关税、模具摊销、质量不良率与切换成本的组合优化评标） | ⭐⭐⭐⭐（`Coupa CSO` 支持复杂多属性评分与预算联动） | ⭐⭐⭐⭐（`Arkestro` 基于历史成交分布预测最优还价锚点） | ⭐⭐⭐⭐（可通过自定义连接器调用外部关税/物流 API 汇总至 Excel/D365） |
| **合同条款 AI 初审 (`Redlining`)** | ⭐⭐⭐⭐⭐（`Icertis ExploreAI` 原生支持多语种法务 Playbook 条款偏离度评分与自动降级替换） | ⭐⭐⭐⭐⭐（`Ironclad AI` 对 `.docx` 原生 Track Changes 自动修订体验行业顶尖） | ⭐⭐（聚焦询价与授标，复杂合同修订需交接下游 CLM） | ⭐⭐⭐⭐（在 Word 内直接通过 `Copilot + Docusign Navigator` 比对标准模板） |
| **合同签后自动写回 `ERP`** | ⭐⭐⭐⭐⭐（双签完成秒级生成 `SAP ME31K` 数量/价值合同与采购信息记录） | ⭐⭐⭐⭐⭐（签约自动更新 `Coupa` 目录锁价与应付账款三单匹配基准） | ⭐⭐⭐（生成推荐授标行并回写上游 ERP 采购申请 `PR -> PO`） | ⭐⭐⭐⭐⭐（原生打通 `Dataverse` 与 `Dynamics 365 Supply Chain` 贸易协议表） |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（Q1 / Q2 / Q3）

### Q1：为什么企业采购比价 Agent 绝对不能直接让大模型按供应商报价单上的“单价（Unit Price）”高低排座次？
- **商业痛点**：
  - **贸易术语（`Incoterms 2020`）口径陷阱**：海外供应商甲报 `$92.00 (EXW)`，国内或保税仓供应商乙报 `$104.00 (DDP)`。如果不把甲的报价加上工厂提货费、出口报关、国际海空运费、海运保险以及目的国 `15%` 进口关税，甲看似便宜 `$12`，实则到岸价高达 `$118`！
  - **账期利差与同人围标**：要求“发货前 100% 电汇预付”与允许“收货后 Net 60 天付款”，在企业年化资金成本（`WACC = 8.5%`）下相差近 `1.4%` 的隐性折现；更有不良供应商用亲属名义注册 3 家公司同时投标制造“充分竞争”假象。
- **架构护栏**：
  1. **`DDP + Net-Terms WACC` 全口径到岸总成本归一化公式**：比价引擎必须将所有投标强制转换为统一基准：
     $$\text{Landed\_TCO}_i = \text{Unit\_Price}_i + \text{Freight\_to\_Plant}_i + \text{Tariff}(\text{HTS}_{10}, \text{CoO}) - \text{Unit\_Price}_i \times \left(\frac{\text{Net\_Days}_i}{365} \times \text{WACC}\right) + \text{Quality\_Defect\_Penalty}_i$$
  2. **密封哈希承诺（`Commit-Reveal`）与 `D&B UBO` 穿透核查**：截标时间（`RFQ_Close_UTC`）前所有报价以 `SHA-256` 承诺封存，严禁向任何内部人员或竞争对手暴露在途底价；同时调用邓白氏（`D&B`）接口校验所有投标商的最终受益人（`UBO`）、注册地址与银行账号无交集（未归一化比价或命中关联围标直接拦截 `HTTP 422 UNNORMALIZED_INCOTERMS_TCO_OR_SEALED_BID_LEAKAGE_VETO`）。

### Q2：用大模型做采购合同初审（Contract Redlining）时，如何防止供应商“不开修订模式偷偷改字”以及放过致命的赔偿/自动续约陷阱？
- **商业痛点**：
  - **隐形篡改（Stealth Edits）**：供应商法务在返回合同时故意关闭 Word 的 `Track Changes`，把第 14 条里的 `"Supplier shall indemnify Buyer for third-party IP infringement"` 改成了 `"Buyer shall..."` 或删掉了 `"not"`。如果 AI 只读取 `.docx` 里的 `<w:ins>` / `<w:del>` 修订标签，就会完全漏掉这处未标红的致命篡改！
  - **三大毒丸条款（Poison Pills）**：① 将供应商违约赔偿责任上限锁死为“近 1 个月服务费（而非 `12–24 个月`）”；② 将数据泄露与知识产权侵权纳入普通免责上限；③ 埋入无通知提醒的自动续约（Evergreen）且每年不设上限涨价。
- **架构护栏**：
  1. **基于 `OOXML AST` 的全量语义与字符级双轨 Diff**：无视对方文档自带的修订标记，强制将回传文档与我方发出的最新基线版本执行段落级 Myers Diff 与条款分类对齐，自动将所有隐藏增删高亮还原为标准修订批注。
  2. **三级法务条款阶梯剧本（`Preferred -> Fallback A -> Escalate`）**：当检测到对方拒绝我方首选条款时，Agent 仅被授权从经法务部预签名的**标准退让条款库（Fallback Clause Library）**中挑选替换（严禁 LLM 自由发挥生造法律条文！），并对突破红线（一般赔偿 `<1.0x ACV`、无 IP/数据泄露超级上限或自动续约涨幅 `>5%`）的合同强制挂起转交人类法务总监审批（`HTTP 451 TOXIC_LIABILITY_CAP_EVERGREEN_RENEWAL_OR_STEALTH_DOCX_EDIT_BREACH`）。

### Q3：如何彻底消灭“合同签完锁进 PDF 坟墓、ERP 照常按高价下采购单”以及“低价独供被卡脖子”的架构断层？
- **商业痛点**：在许多大中型企业，CLM（合同系统）与 ERP（采购执行系统）是两座孤岛。谈好的阶梯降价（如第 1,001 件起打 88 折）和延迟交货罚则写死在 40 页的扫描版 PDF 里，ERP 里的 `Purchase Info Record` 却三年没更新；此外，若为了省 `3%` 账面成本把核心原料 `100%` 交给一家报出“低于成本 35% 恶意低价（Predatory Lowball）”的供应商，对方一旦断供或中途坐地起价，整条产线直接停摆。
- **架构护栏**：
  1. **关键支出 `70 / 30` 双源授标与反恶意低价熔断（`Dual-Source Allocation & Lowball Filter`）**：对年采购额 `>$250,000` 或单一瓶颈物料，组合优化求解器强制按 **`70% 主供应商 + 30% 备份供应商`** 分配份额；对偏离市场中位价超过 `-30%` 且无法提供原材料锁定证明的异常低价标自动触发财务健康度复核。
  2. **`CLM-to-ERP` 结构化合同主数据原子同步（`Automated Outline Agreement Compilation`）**：电子签章（`Docusign / Adobe Sign`）完成双签的同一事务内，自动提取结构化 JSON（SKU 映射、阶梯单价区间、起订量 `MOQ`、付款账期 `ZTERM`、生效起止日）直接创建或更新 `SAP ME31K / Coupa Contract` 主数据，未完成 ERP 同步严禁激活供应商下单权限（`HTTP 403 UNSYNCED_CLM_TO_ERP_PRICE_MASTER_OR_SINGLE_SOURCE_CONCENTRATION_VETO`）。

---

## 🧭 三、直观可视化图解（Architecture & Sequence Diagrams）

### 3.1 高清架构全景图（SVG #1,022）

![Enterprise B2B RFQ Sourcing, Landed-TCO Comparison & Contract Clause Redlining Copilot](../assets/svg/1022-b2b-rfq-sourcing-supplier-comparison-clm-redlining-2026-12-08.svg)

### 3.2 企业 B2B 寻源比价与合同初审平台选型决策树（Mermaid）

```mermaid
flowchart TD
    A[企业 B2B 寻源询价 RFQ 与合同 CLM 选型] --> B{核心采购品类与现有 ERP 底座?}
    B -->|全球生产性直接物料 Direct Spend + SAP S/4HANA<br/>需复杂组合优化评标与主协议双向同步| C[SAP Ariba Sourcing + Icertis CLM]
    B -->|间接采购 / IT SaaS / 专业服务<br/>需预算预占、直观比价与极速 Word AI 修订| D[Coupa Sourcing + Ironclad AI]
    B -->|海量 $5k-$100k 尾部非标采购 Tail Spend<br/>需 Agent 自动寻源凑齐 3 家报价| E[Fairmarkit / Arkestro Autonomous Sourcing]
    B -->|深度标准化于 Microsoft 365 + Dynamics 365<br/>需在 Teams / Word 内完成协同寻源与审单| F[Microsoft Copilot Studio + D365<br/>& Docusign IAM]

    C & D & E & F --> G[三大确定性寻源与法务门禁]
    G --> G1[门禁 1: Commit-Reveal 密封竞价 + DDP/WACC 全口径 TCO 归一化 HTTP 422]
    G --> G2[门禁 2: OOXML 全文比对防暗改 + 赔偿上限/自动续约法务红线锁 HTTP 451]
    G --> G3[门禁 3: 关键物料 70/30 双源授标 + 双签合同自动编译入 ERP 价目表 HTTP 403]
```

### 3.3 密封竞价 TCO 评标、OOXML 合同红线初审与 ERP 主数据同步时序图（Mermaid）

```mermaid
sequenceDiagram
    autonumber
    participant Vendors as 投标供应商 A / B / C
    participant RFQ as 密封竞价与 Landed-TCO 引擎
    participant CLM as 合同初审 Copilot (OOXML AST + Playbook)
    participant Legal as 企业采购总监 & 法务 (Entra ID)
    participant ERP as 企业 ERP (SAP S/4HANA ME31K / Coupa)

    Vendors->>RFQ: 1. 截标前提交加密报价哈希 Commit + D&B UBO 受益人声明
    RFQ->>RFQ: 2. 截标统一解密: 校验 UBO 无关联围标 + 将 EXW/FOB 统一折算为 DDP Net-60 TCO
    RFQ-->>Legal: 3. 生成 70% 主供(供应商B) / 30% 备供(供应商A) 最优组合授标建议
    Vendors->>CLM: 4. 供应商返回修改后的 MSA 主协议 .docx 文件
    CLM->>CLM: 5. 执行底层 OOXML 字节级 Diff: 揪出 1 处未开修订模式的隐蔽免责篡改
    CLM->>CLM: 6. 按法务 Playbook 自动回填 Fallback B 条款(锁死 2x 赔偿上限与 <=5% 续约涨幅)
    Legal->>CLM: 7. 审阅通过并完成 Docusign 双签
    CLM->>ERP: 8. 原子编译阶梯单价、MOQ 与账期写入 SAP Outline Agreement 主数据
```

---

## 📊 四、四大 B2B 寻源比价与合同初审平台横向选型矩阵（Decision Matrix）

| 评估维度 | `SAP Ariba + Icertis CLM` | `Coupa + Ironclad AI` | `Fairmarkit / Arkestro` | `Copilot Studio + D365 & Docusign` |
|---|---|---|---|---|
| **多维 `Landed TCO` 比价能力** | **行业最强**（支持上千行 BOM 展开、关税/运费/切换成本混合整数规划求解） | 强（支持直观的多轮竞价、总成本对比卡片与历史基准价提醒） | **尾部寻源最快**（自动向符合资质的推荐供应商发标并预测最优成交价） | 灵活（结合 Azure AI Foundry 与 Excel/Power BI 实现定制化 TCO 建模） |
| **防围标与供应商合规筛查** | 原生集成 `D&B`、制裁名单、ESG 评级与密封竞标锁 | 内置 `Coupa Risk Assess` 与跨企业供应商欺诈风险图谱 | 自动校验供应商资质证书有效期与历史履约准时率 | 可通过 MCP 连接器实时调取 `GLEIF LEI / D&B` 与内部黑名单库 |
| **合同 `.docx` AI 初审与防暗改** | **企业级最严密**（`Icertis` 条款库绑定全球多法域模板，强制版本哈希对比） | **法务交互最佳**（`Ironclad` 一键生成带标准 Track Changes 的红线修订稿） | 仅覆盖标准 PO 附加条款，不负责复杂主协议修订 | 在 Microsoft Word 侧边栏直接对比企业标准条款库并标出高风险偏离 |
| **签后自动同步 `ERP` 价格表** | **原生无缝**（双向直连 `SAP S/4HANA MM` 采购信息记录与框架协议） | **原生无缝**（签约即刻锁定 `Coupa` 请购目录单价与预算扣减） | 回写 ERP 采购申请单以生成单次或框架 PO | 原生写入 `Dynamics 365 Supply Chain` 贸易协议（Trade Agreements） |
| **官方定价模式 (`official_list_price`)** | 按平台年费 + 纳管采购支出（Spend Volume）阶梯计费（`official_list_price`） | 按模块平台年费 + 支出规模/合同量阶梯计费 | 按纳管尾部支出比例或年框订阅计费 | 按 Copilot Studio 消息包 + D365 许可证 + Docusign 信封数计费 |

---

## 🧪 五、转化率/成本测算与 7-Card 基准测试报告（4:5 Visual Report）

> 数据声明：`provenance = synthetic`，`independently_reproduced = false`。以年间接与直接采购支出 **$4,000 万美元** 的制造与零售企业为基准，未治理前每季度因 `EXW` 裸价误判与关联供应商陪标溢价、合同隐蔽免责/自动涨价条款损失、以及签后阶梯折扣未同步 ERP 导致按旧高价下 PO 造成的综合损失池为 **`$530,000 / 季度`**。启用 `b2b-rfq-clm-redlining-r579-sandbox` 三大门禁后，季度净节省 **`$227,900`（降幅 `-43.0%`）**，寻源与审单周期缩短 `68%`。

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px;margin:18px 0;">
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#fde68a;font-weight:700;">1 / 7 · HANDS-ON · B2B RFQ &amp; CLM REDLINING</div>
    <h4 style="margin:6px 0;font-size:15px;">到岸 TCO 比价与合同自动写回 ERP 每季净省 $227.9k (-43%)</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">将 $530,000/季度的 EXW 运费关税漏算、合同暗改免责陷阱与 PDF 坟墓价格脱节压缩至 $302,100，法务初审提速 72%。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#7dd3fc;font-weight:700;">2 / 7 · SCENARIO: 3-BID RFQ &amp; MSA REDLINE</div>
    <h4 style="margin:6px 0;font-size:15px;">识破 $95 EXW 假低价与未开修订模式的 $500 赔偿上限暗改</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">1) 密封 TCO 比价: HTTP 422 · 2) OOXML 防暗改与红线: HTTP 451 · 3) 70/30 授标与 ERP 同步: HTTP 403 · 4) 协同: HTTP 409。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#6ee7b7;font-weight:700;">3 / 7 · WHAT I TESTED</div>
    <h4 style="margin:6px 0;font-size:15px;">第 1,576 项单元测试验证 5 组 B2B 寻源与法务审单状态机</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">覆盖 200 基线、422 未归一化 EXW/FOB 或底价泄露、451 霸王赔偿上限或暗改 docx、403 未同步 ERP 价目表或高危独供与 409 协同。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#f472b6;font-weight:700;">4 / 7 · UNDER THE HOOD</div>
    <h4 style="margin:6px 0;font-size:15px;">B2bRfqClmRedliningR579PolicyInput</h4>
    <pre style="font-size:10.5px;background:#020617;padding:8px;border-radius:6px;color:#a7f3d0;overflow-x:auto;">status=409
mandate="b2b_rfq_clm_r579_optim_409"
savings_usd=227900.0</pre>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#c084fc;font-weight:700;">5 / 7 · ROBUSTNESS CHECK</div>
    <h4 style="margin:6px 0;font-size:15px;">优先级：451 法务毒丸/暗改 &gt; 403 ERP 价格脱节 &gt; 422 TCO 归一</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">当供应商合同同时包含未开启修订模式的隐蔽免责篡改与 EXW 运费未归一时，确定性优先返回 HTTP 451 触发法务合规阻断。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#38bdf8;font-weight:700;">6 / 7 · LATENCY</div>
    <h4 style="margin:6px 0;font-size:15px;">OOXML AST 全文 Diff + TCO 组合优化求解 P95 &lt; 310ms</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">50 页 Word 合同 OOXML 语法树逐段比对耗时 95ms，多供应商含税费/账期 WACC 的 TCO 求解耗时 210ms。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#10b981;font-weight:700;">7 / 7 · MY TAKE</div>
    <h4 style="margin:6px 0;font-size:15px;">✅ 直接物料选 Ariba+Icertis，间接采购选 Coupa+Ironclad</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">⛔ 严禁把 EXW 裸价与 DDP 到门价直接混排；严禁仅依赖 Word 修订标记而不做底层全文 Diff。</p>
  </div>
</div>

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **密封哈希竞价（`Commit-Reveal`）、`D&B UBO` 防围标与 `DDP + WACC` 全口径 `TCO` 门禁（HTTP 422）**：截标前是否对各供应商报价执行加密封存，核查投标方最终受益人（`UBO`）无交集，并将所有 `EXW / FOB / CIF` 报价统一折算为含关税、运费与账期资金成本的 `Landed TCO`？
- [ ] **`OOXML AST` 底层全文 Diff 防暗改与法务条款红线门禁（HTTP 451）**：合同初审是否强制对回传 `.docx` 与我方发出基线做字节级 Diff（捕获关闭 Track Changes 的隐蔽修改），并硬锁一般赔偿上限 `>=1.0x ACV`、数据/IP 侵权超级上限 `>=3.0x` 与自动续约涨幅 `<=5%`？
- [ ] **关键品类 `70/30` 双源授标与 `CLM-to-ERP` 价格主数据同步门禁（HTTP 403）**：`>$250k` 关键采购是否已限制单一供应商最大份额 `<=70%`，且合同双签完成时是否自动将阶梯单价、账期与违约金条款写入 `SAP / Coupa` 价格主数据？
- [ ] **禁用大模型自由生成法律条文（`Clause-Library-Only Redlining`）**：AI 修订合同时是否被严格限制只能从经企业总法律顾问（GC）审批入库的 `Fallback Clause` 标准条款池中选用替换文本，严禁自由续写未经验证的法律承诺？
