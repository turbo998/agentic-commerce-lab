# 企业 B2B 应付账款（`Accounts Payable`）行项目三单匹配（`PO == GRN == Invoice`）、最小计量单位（`Base-UoM`）对齐、防 `BEC` 篡改银行账号与 `2/10 Net 30` 动态早付贴现 Agent 选型对比：`Coupa Pay + SAP S/4HANA` vs. `SAP Ariba + Taulia` vs. `Tipalti + NetSuite` vs. `Stampli / Medius + Azure AI Document Intelligence` 架构指南（🏆 全库第 1,025 张架构 SVG 与第 475 个策略沙盒双重重大里程碑！）

> **文档元数据（Document Metadata）**
> - **分类（Category）**：B2B 企业采购寻源、ERP 三单匹配与供应链贸易金融（Pillar 4 · `#b2b-procurement-erp` · 第 153 篇）
> - **指南编号（Guide ID）**：`#701`（Round 582 · 🏆 **全库第 1,025 张高清架构 SVG 与第 475 个交互式策略沙盒双重重大里程碑！** · Unit Test `#1,579`）
> - **适用读者**：企业财务共享中心（SSC）与应付账款（AP）架构师、集团司库（Treasury）负责人、SAP / ERP 集成架构师、Cloud & AI Solution Architect
> - **关联交互式沙盒**：`live-demo.html#b2b-ap-1025th-svg-sandbox`（策略函数 `evaluate_b2b_ap_1025th_svg_policy`）
> - **切换语言 / Language**：[English Version (`b2b-ap-three-way-match-uom-bec-discount-1025th-svg-faq.en.md`)](b2b-ap-three-way-match-uom-bec-discount-1025th-svg-faq.en.md)

---

## 📌 一、核心选型结论速览（Executive Summary）

在企业 B2B 采购到付款（`Procure-to-Pay, P2P`）的最后一公里——应付账款发票核销与对公放款（`AP 3-Way Match & Disbursement`）场景中，**超过 65% 的巨额错付、商业邮件诈骗（`BEC`）资金被盗与早付现金折扣流失，并非源于 OCR 文字识别准确率不够高，而是源于“采购单按箱（Case=12件）定价、供应商发票按件（Each）开具数量却套用箱单价导致 12 倍错付”、“审单 Agent 轻信发票 PDF 上的‘我司银行账号已变更’红章自动修改供应商银行主数据”以及“人工走完 14 天审批流错过 `2/10 Net 30`（折合年化无风险收益 `36.7%`）10 天早付折扣窗口，或反过来把无折扣的 `Net 60` 发票在第 2 天就提前付掉白白损失账期利息”**：
1. **包装计量单位（`Case vs. Each UoM`）错位引发 12 倍超额付款与漏扣质检退货（`MIGO 122`）（Base-UoM Multiplication & Net-GRN Trap）**：采购订单（`PO`）订购 `100 箱（Case，每箱 12 个，箱单价 $120/Case，总价 $12,000）`；仓库收货后，供应商开具电子或 PDF 发票写着“数量：`1,200 个（EA）`”，但单价栏误填或恶意填成了 `$120`（总额 `$144,000`）！如果三单匹配 Agent 未先调用物料主数据换算表（`SAP MARM`）将 `PO / GRN / Invoice` 全部统一折算为**最小基本计量单位（`Base-UoM = EA`）**，或只核对了入库单（`MIGO 101`）却未扣减当场质检退回的残次品（`MIGO 122 Return to Vendor`），就会直接酿成 12 倍错付或为残次品买单。必须强制执行**行项目级 `Base-UoM` 归一化与净合格入库量锁（`Invoice_EA <= MIGO_101_EA - MIGO_122_EA`）**，超量或单价超公差立即拦截（`HTTP 422`）。
2. **商业邮件妥协（`BEC`）伪造发票篡改收款 `IBAN` 与跨通道前导零重复付款（PDF Bank-Change Hijack & Leading-Zero Double Pay）**：黑客入侵供应商邮箱后，拦截真实发票并将 PDF 底部的收款银行账号（`IBAN / Routing Number`）替换为洗钱账户，甚至盖上逼真的“财务专用章：自本月起请汇入新账户”。若发票解析 Agent 具备修改 `SAP LFBK（供应商银行主数据表）` 或单次付款收款账号的权限，数百万美元货款将瞬间汇入黑客账户且无法追回；此外，同一张发票通过 `EDI 810` 传了一次 `0004582`，销售又通过邮件发了一次 PDF `INV-4582`，未做前导零清洗极易付两次钱。必须强制**发票处理流对供应商银行主数据 `100%` 物理只读隔离（任何收款账号付款必须完全匹配已验真的 `Vendor Master IBAN`）+ 规范化五元组去重**，发现发票收款账号偏离主数据或重复提交立即阻断（`HTTP 451`）。
3. **审批拖延痛失 `2/10 Net 30`（`36.7% APR`）早付贴现与无折扣单提前付款资金损耗（Missed Dynamic Discount & Premature Float Loss）**：合同约定 `2/10 Net 30`（10 天内付款享 `2%` 现金折扣，否则 30 天全额付款——相当于提前 20 天付款赚取 **`36.7%` 无风险年化收益率**，远高于企业 `6%–8% WACC`）。传统流程因等待人工逐级签字耗费 14 天，白白错失全部早付折扣；相反，对于没有任何早付折扣的 `Net 60` 发票，粗糙的自动化脚本一审过就立刻在 Day 2 打款，白白损失 58 天账期浮存金收益。必须实施**双轨司库资金调度：含早付折扣且年化收益 `> WACC + 300 bps` 的三单匹配合格票走 `<4 小时 STP` 直通车在第 9 天自动放款；零折扣发票严格锁死在 `Due_Date - 1 个工作日` 放款并先行冲抵未结借项单（`Debit Memo`）**，错失早付窗口或提前乱付无折扣单立即告警拦截（`HTTP 403`）。

| 选型决策维度 | `Coupa Pay + SAP S/4HANA` | `SAP Ariba + Taulia` | `Tipalti + NetSuite` | `Stampli / Medius + Azure AI Document Intelligence` |
|---|---|---|---|---|
| **核心定位** | **B2B 事前采购申请（`PO`）到事后三单匹配与虚拟卡/批量放款端到端闭环标杆** | **全球 500 强 `SAP` 原生深度集成 + `Taulia` 动态早付贴现与供应链金融王牌** | **高增长跨国企业多实体全球大批量放款、预提税（`W-8/W-9`）与自动换汇引擎** | **复杂非标多页 PDF 发票多模态解析、自动 `Base-UoM` 换算与跨部门审单协同专家** |
| **最佳适用客户** | 希望将请购、合同、收货与发票核销统一在单一现代云平台的制造与零售企业 | 核心账务完全运行在 `SAP S/4HANA (MM/FI)` 且年采购额数亿美元的大型跨国集团 | 拥有数十家海外分子公司、数千名全球供应商且用 `NetSuite / 中型 ERP` 的企业 | 存在大量复杂多行物料发票、运费杂费分摊与异常差异协同确认的传统与现代企业 |
| **行级三单匹配与 `UoM` 换算** | ⭐⭐⭐⭐⭐（原生支持行级数量/单价/税差公差矩阵与分批收货累计核销） | ⭐⭐⭐⭐⭐（原生同步 `SAP MIGO 101/122` 与 `MARM` 计量单位换算表过账 `MIRO`） | ⭐⭐⭐⭐（内置 PO 接收单匹配，适合标准贸易与服务采购） | ⭐⭐⭐⭐⭐（`Medius / Stampli Billy AI` 极擅长将非标供应商包装单位自动映射至 ERP `EA`） |
| **防 `BEC` 改号与防重付** | ⭐⭐⭐⭐⭐（`Coupa Spend Guard` 跨全网企业识别异常收款账号与重复发票指纹） | ⭐⭐⭐⭐⭐（严格锁定 `SAP LFBK` 主数据，供应商改号必须走独立门户双因素认证） | ⭐⭐⭐⭐⭐（内置 `OFAC` 制裁筛查、银行账户实名所有权核验与去零查重） | ⭐⭐⭐⭐⭐（物理隔离发票 OCR 与供应商银行主数据修改工作流，强制异人复核） |
| **早付贴现 (`2/10 Net 30`)** | ⭐⭐⭐⭐⭐（`Coupa Early Pay` 自动识别高收益折扣票并优先加速过账放款） | ⭐⭐⭐⭐⭐（`Taulia` 行业第一梯队动态贴现算法，支持按司库现金池水位滑动折现） | ⭐⭐⭐⭐（支持按条款设置自动早付批次与到期日精准排程） | ⭐⭐⭐⭐（对含早付条款发票自动置顶标红并在 `<4h` 内完成无差异直通 `STP`） |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（Q1 / Q2 / Q3）

### Q1：为什么 B2B 发票三单匹配（`PO == GRN == Invoice`）绝对不能只比对“发票总金额 <= PO 总金额”，必须下沉到行项目 `Base-UoM` 与净收货量（`Net GRN`）？
- **商业痛点**：
  - **场景 A（分批交货顶格偷开票）**：一张 `$100,000` 的年度框架 PO 分 5 批交货，首批刚交了 `$20,000` 货物，供应商财务误开了一张 `$80,000` 的发票。如果只看“发票总额 `$80k <= PO 总额 $100k`”，系统竟直接放行付款，导致为尚未生产的 `$60k` 空气买单！
  - **场景 B（箱/个 `UoM` 错位 12 倍暴雷与漏扣退货）**：PO 上写 `10 箱（Case，1 箱=12 个）`，仓库收货员扫码入库 `120 个（EA）`，发票开来 `120` 乘以“箱单价”却没转换单位；或者仓库收了 100 件但当场发现 15 件破损做了 `SAP MIGO 122` 质检退回，发票仍按 100 件全额收款。
- **架构护栏**：
  1. **`SAP MARM` 最小基本计量单位（`Base-UoM`）强制归约**：匹配引擎在比对前，必须将 PO、收货单与发票上的所有数量统一乘上转换系数归约为最小单位 `EA`，并将单价归约为每 `EA` 单价。
  2. **行项目级累计净收货守恒公式（`Line-Item Cumulative Net-GRN Invariant`）**：每一行发票必须满足：
     $$\text{Invoice\_Qty\_EA}_i + \text{Previously\_Invoiced\_EA}_i \le \text{GRN\_Accepted\_101\_EA}_i - \text{GRN\_Returned\_122\_EA}_i$$
     且单价偏差在企业容忍带（如 `±1.0%` 且绝对值 `<=$50`）以内，方可触发直通式过账（`STP`）（违反 `Base-UoM` 或超出净收货量直接阻断 `HTTP 422 BASE_UOM_CONVERSION_MISMATCH_OR_UNRECEIVED_NET_GRN_OVERBILL_VETO`）。

### Q2：黑客发来一张像素级还原的供应商真发票，仅仅把底部的收款银行账号（`IBAN`）改成了骗子账户，架构上如何做到 `100%` 免疫？
- **商业痛点**：这是全球财务部门损失最惨重的 **商业邮件妥协（`Business Email Compromise, BEC`）** 攻击。传统 RPA 或初级 AI Agent 在提取发票 PDF 上的 `Remit-To IBAN` 时，发现与 ERP 里的旧账号不一致，竟然自动触发“更新供应商银行账号”接口，或者在生成付款指令（`ISO 20022 pain.001`）时直接采信了发票 PDF 上的收款账号！
- **架构护栏**：
  1. **发票流与供应商银行主数据（`SAP LFBK / Vendor Master`）物理只读隔离**：这是铁律——**任何发票处理 Agent 或 OCR 管道对供应商银行账户表拥有 `0%` 写权限**！付款指令的收款 `IBAN / Routing Number` 必须 `100%` 从 ERP 已锁定的供应商主数据只读读取，完全忽略发票 PDF 上印着的任何新银行账号。
  2. **偏离即冻结 + 规范化五元组跨轨防重（`Canonical 5-Tuple Deduplication`）**：一旦检测到发票 OCR 提取出的 `IBAN` 与 `SAP LFBK` 主数据不一致，立即冻结该发票并触发法务/安全告警（供应商若真换银行，必须登录独立供应商门户完成 `Plaid / GIACT / 欧盟 VoP` 实名账户核验 + 双人电话回拨确认）；同时对发票号剥离前导零与特殊字符（`INV-00452 -> 452`），按 `(Vendor_Tax_ID, Normalized_Inv_No, Inv_Date, Total_Cents, Currency)` 全局查重（命中 `BEC` 改号或重复发票直接拦截 `HTTP 451 BEC_REMIT_IBAN_MISMATCH_OR_CANONICAL_DUPLICATE_INVOICE_BREACH`）。

### Q3：如何把应付账款 Agent 变成企业的“无风险利润中心”，精准赚取 `2/10 Net 30` 的 `36.7%` 年化收益并守住账期现金流？
- **商业痛点**：
  - **算不清账的审批流**：`2/10 Net 30` 意味着只要比到期日（第 30 天）提前 20 天（在第 10 天前）付款，就能直接少付 `2%` 货款，隐含无风险年化收益率高达：
    $$\text{Implied APR} = \frac{2\%}{1 - 2\%} \times \frac{365}{30 - 10} = 37.24\%$$
    但由于发票在各部门流转审批花了 15 天，等过账时早付窗口已过；
  - **过早付款损失利息**：反过来，对于无任何折扣的 `Net 60` 发票，审单通过当天就直接打款，等于无偿放弃了两个月的货币市场基金收益。
- **架构护栏**：
  1. **早付折扣票 `<4 小时 STP` 绿色快车道**：一旦识别到发票或合同含 `2/10 Net 30`（或动态贴现 `APR >= WACC + 350 bps`）且三单匹配在公差内，自动免除冗余人工流转，4 小时内完成 `SAP MIRO` 过账并排入 `Invoice_Date + 9d` 早付批次。
  2. **零折扣票 `Due_Date - 1d` 锁死与未结借项单（`Debit Memo`）先行轧差**：无早付折扣的发票过账后自动设置付款基准日锁，严格在到期日前 1 个银行工作日执行划款，并在放款前自动检索并扣减该供应商名下所有未结的退货索赔/返利借项单（错失高收益早付窗口或提前乱付无折扣单返回 `HTTP 403 MISSED_HIGH_APR_EARLY_PAY_DISCOUNT_OR_PREMATURE_NET_TERMS_FLOAT_LOSS_VETO`）。

---

## 🧭 三、直观可视化图解（Architecture & Sequence Diagrams）

### 3.1 高清架构全景图（SVG #1,025 · 🏆 第 1,025 张 SVG 与第 475 个沙盒双里程碑）

![Enterprise B2B AP 3-Way Match, Base-UoM Normalization, Anti-BEC Shield & 2/10 Net 30](../assets/svg/1025-b2b-ap-three-way-match-bec-discount-475th-sandbox-2026-12-08.svg)

### 3.2 企业 B2B 应付账款三单匹配与司库放款平台选型决策树（Mermaid）

```mermaid
flowchart TD
    A[企业 B2B 应付账款 AP 三单匹配与放款选型] --> B{核心 ERP 架构与全球放款复杂度?}
    B -->|追求事前请购 PO 到事后发票/虚拟卡全闭环<br/>需跨企反欺诈图谱与自动早付| C[Coupa Pay + SAP S/4HANA]
    B -->|重度 SAP S/4HANA 制造与零售巨头<br/>需原生 MIGO/MIRO 集成与 Taulia 动态贴现| D[SAP Ariba + Taulia]
    B -->|多海外分子公司 + NetSuite / 中型 ERP<br/>需全球 190 国批量放款与 W-8/W-9 税务合规| E[Tipalti + NetSuite]
    B -->|复杂多行物料发票与非标包装单位转换<br/>需极高直通率 STP 与跨部门审单协同| F[Stampli / Medius<br/>+ Azure AI Document Intelligence]

    C & D & E & F --> G[三大确定性财务与司库门禁]
    G --> G1[门禁 1: SAP MARM 最小单位 Base-UoM 归约与净收货量 MIGO 101-122 核验 HTTP 422]
    G --> G2[门禁 2: 供应商银行表 LFBK 物理只读防 BEC 改号 + 去零五元组查重 HTTP 451]
    G --> G3[门禁 3: <4h STP 抢捕 2/10 Net 30 (36.7% APR) 折扣 + 零折扣单锁到期日放款 HTTP 403]
```

### 3.3 行级 `Base-UoM` 三单匹配、`BEC` 银行账号拦截与动态早付贴现时序图（Mermaid）

```mermaid
sequenceDiagram
    autonumber
    participant Vendor as 供应商 (EDI 810 / PDF 发票)
    participant OCR as 多模态提取与五元组去重网关
    participant Match as 行级 Base-UoM 三单匹配引擎
    participant SAP as SAP S/4HANA (MIGO / MARM / LFBK 只读)
    participant Treasury as 司库动态贴现与放款调度器 (Taulia / Coupa Pay)

    Vendor->>OCR: 1. 上传发票 INV-00452 (开具 1,200 EA，底部印有收款 IBAN)
    OCR->>OCR: 2. 剥离前导零校验五元组无重报 + 核对发票 IBAN == SAP LFBK 只读主数据
    OCR->>Match: 3. 银行账号一致，进入行项目三单匹配
    Match->>SAP: 4. 读取 PO(100 Case) × MARM(12 EA/Case) = 1,200 EA & 净入库(101-122)=1,200 EA
    SAP-->>Match: 5. 校验 EA 单价无 12倍错位且总差额在 ±1% 公差内 -> <4h 自动过账 MIRO
    Match->>Treasury: 6. 移交已核销应付凭证并检查付款条件 (2/10 Net 30 vs. Net 60)
    Treasury->>Treasury: 7. 识别含 2/10 Net 30 (36.7% APR > WACC) & 先行扣减未结 RMA 借项单
    Treasury-->>Vendor: 8. 排入 Day-9 早付批次自动划款，稳赚 2% 无风险现金折扣
```

---

## 📊 四、四大企业 B2B 应付账款与三单匹配平台横向选型矩阵（Decision Matrix）

| 评估维度 | `Coupa Pay + SAP S/4HANA` | `SAP Ariba + Taulia` | `Tipalti + NetSuite` | `Stampli / Medius + Azure AI` |
|---|---|---|---|---|
| **行级三单匹配与 `UoM` 换算** | **极强**（事前 PO 结构化程度高，支持多维数量/金额/运费公差配置） | **SAP 原生深度最高**（直接共享 `SAP MM` 物料换算系数与收货移动类型） | 强（适合标准化商品与服务 PO 核销） | **异构发票最强**（专精跨 ERP 非标行项目拆分、包装换算与总账科目推荐） |
| **防 `BEC` 改号与防欺诈能力** | 内置 `Coupa Spend Guard` 跨全网供应商收款账户信誉比对 | 严格遵循 `SAP LFBK` 双人复核工作流与 Ariba Network 数字签名 | 原生集成银行账户实名核验、税号校验与全球洗钱制裁名单拦截 | 发票审阅流与供应商主数据维护流严格分离，异常 IBAN 自动高亮报警 |
| **`2/10 Net 30` 动态早付贴现** | **原生内置**（`Coupa Early Pay` 一键加速早付票并匹配企业资金池） | **行业霸主**（`Taulia` 支持精确到天的滑动折扣率计算与多银行保理切换） | 支持按付款条款自动设置早付批次 | 高优先级路由早付发票，确保在 10 天窗口期内完成过账 |
| **多币种批量放款与税务合规** | 支持虚拟卡（VCN）、ACH、电汇与跨境付款合一 | 深度对接企业银企直连（`ISO 20022 pain.001`）与 SAP BCM | **跨国发放标杆**（内置经 KPMG 认证的美国 IRS `W-8 / W-9 / 1099` 预提税引擎） | 专注审单与 ERP 过账，实际资金划拨通常交由 ERP 银企直连或支付网关执行 |
| **官方定价模式 (`official_list_price`)** | 按平台模块年费 + 支出规模/交易量阶梯计费（`official_list_price`） | 按 Ariba 文档交易量 + Taulia 早付折扣收益分成计费 | 按月度基础平台费 + 付款笔数/外汇点差计费 | 按年处理发票张数（Invoice Volume）阶梯订阅计费 |

---

## 🧪 五、转化率/成本测算与 7-Card 基准测试报告（4:5 Visual Report）

> 数据声明：`provenance = synthetic`，`independently_reproduced = false`。以年应付账款（`AP`）结算规模 **$6,000 万美元** 的制造与零售企业为基准，未治理前每季度因 `Case vs. Each` 单位换算错付及漏扣退货、发票 `BEC` 改号与跨通道重付风险、以及人工审单过慢错失 `2/10 Net 30` 早付折扣造成的综合损失池为 **`$500,000 / 季度`**。启用 `b2b-ap-1025th-svg-sandbox` 三大门禁后，季度净节省并增厚司库收益 **`$215,000`（降幅 `-43.0%`）**。

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px;margin:18px 0;">
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#7dd3fc;font-weight:700;">1 / 7 · HANDS-ON · B2B AP 3-WAY MATCH</div>
    <h4 style="margin:6px 0;font-size:15px;">Base-UoM 归约与 2/10 Net 30 早付每季净省 $215.0k (-43%)</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">将 $500,000/季度的包装单位 12 倍错付、BEC 篡改收款号风险与错失的 36.7% 年化早付折扣压缩至 $285,000，直通率达 89%。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#6ee7b7;font-weight:700;">2 / 7 · SCENARIO: 1,200 EA INVOICE &amp; BEC PDF</div>
    <h4 style="margin:6px 0;font-size:15px;">第 1,025 张 SVG 与第 475 个沙盒里程碑：100% 免疫 PDF 改号</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">1) Base-UoM 与净入库: HTTP 422 · 2) LFBK 只读防 BEC: HTTP 451 · 3) 早付贴现与到期日锁: HTTP 403 · 4) 协同: HTTP 409。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#fde68a;font-weight:700;">3 / 7 · WHAT I TESTED</div>
    <h4 style="margin:6px 0;font-size:15px;">第 1,579 项单元测试验证 5 组应付账款三单匹配状态机</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">覆盖 200 基线、422 箱/个单位错付或未扣减退货、451 BEC 篡改 IBAN 或去零重付、403 错失 2/10 折扣或过早付无折单与 409。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#f472b6;font-weight:700;">4 / 7 · UNDER THE HOOD</div>
    <h4 style="margin:6px 0;font-size:15px;">B2bAp1025thSvgPolicyInput 契约</h4>
    <pre style="font-size:10.5px;background:#020617;padding:8px;border-radius:6px;color:#a7f3d0;overflow-x:auto;">status=409
mandate="b2b_ap_1025th_optim_409"
savings_usd=215000.0</pre>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#c084fc;font-weight:700;">5 / 7 · ROBUSTNESS CHECK</div>
    <h4 style="margin:6px 0;font-size:15px;">优先级：451 BEC 银行欺诈/重付 &gt; 403 司库贴现 &gt; 422 数量公差</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">当发票同时存在收款 IBAN 偏离主数据与 2% 数量尾差时，控制面确定性优先返回 HTTP 451 触发反电诈安全冻结。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#38bdf8;font-weight:700;">6 / 7 · LATENCY</div>
    <h4 style="margin:6px 0;font-size:15px;">多模态行级提取 + MARM/MIGO 三单核验 P95 &lt; 280ms</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">五元组去重与 LFBK 银行账号核对耗时 6ms，100 行发票 Base-UoM 归约与净入库比对耗时 270ms。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#10b981;font-weight:700;">7 / 7 · MY TAKE</div>
    <h4 style="margin:6px 0;font-size:15px;">✅ SAP 集团选 Ariba+Taulia 或 Coupa，全球多主体选 Tipalti</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">⛔ 严禁允许发票 OCR 管道修改供应商银行主数据；严禁不折算最小计量单位直接对账。</p>
  </div>
</div>

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **行项目 `SAP MARM Base-UoM` 归约与净收货量（`MIGO 101 - MIGO 122`）门禁（HTTP 422）**：三单匹配是否已将 PO、收货单与发票全部统一折算为最小基本单位（`EA`），并严格扣减质检拒收退货量与历史已开票累计量？
- [ ] **供应商银行主数据（`SAP LFBK`）物理只读隔离与去零五元组查重门禁（HTTP 451）**：发票解析流是否已 `100%` 剥夺修改收款银行账号的权限（任何发票印制的陌生 `IBAN` 立即拦截报警），并对发票号剥离前导零执行跨通道（`EDI + PDF`）全局去重？
- [ ] **`<4h STP` 抢捕 `2/10 Net 30` 早付折扣与零折扣单 `Due_Date - 1d` 锁死门禁（HTTP 403）**：含高年化收益早付折扣的合格发票是否在 4 小时内自动过账并在折扣窗口内放款，而无折扣发票是否严格锁死在到期日前 1 个工作日放款？
- [ ] **放款前未结借项单（`RMA / Rebate Debit Memo`）自动轧差净额结算**：在生成银行付款批次前，是否自动检索并先行扣减该供应商名下尚未结清的退货扣款与返利借项单？
