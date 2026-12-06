# 🏆 企业 B2B 应付账款（`AP`）行项目三单匹配（`PO == GRN == Invoice`）、计量单位（`Base-UoM`）换算防 12 倍错付、防 `BEC` 篡改收款银行账号与 `2/10 Net 30` 动态现金折扣 Agent 选型对比：`Coupa Pay + SAP S/4HANA` vs. `SAP Ariba + Taulia` vs. `Tipalti + NetSuite` vs. `Stampli / Medius + Azure AI Document Intelligence` 架构指南（🏆 全库第 980 张 SVG 与第 430 个策略沙盒双重大里程碑！）

> **文档元数据（Document Metadata）**
> - **面向读者**：为跨国制造、大型零售与集团财务共享中心（`FSSC`）设计应付账款自动化审单（`AP Automation`）、三单匹配（`3-Way Match`）、防商业邮件诈骗（`BEC`）与司库早付贴现编排的 **Cloud & AI Solution Architect**
> - **核心场景**：采购订单（`PO`）按“个（`EA`，`$10/个`）”订了 `100个`，供应商开来的发票按“箱（`CASE`，1箱=12个，`$120/箱`）”开了 `100箱`，AI 审单只看数量都是 `100` 就直接放行，导致公司多付 12 倍货款（`$12,000` vs `$1,000`），或漏扣了质检不合格已做退货出库（`SAP MIGO 122`）的 15 件次品；黑客入侵供应商邮箱发起商业邮件诈骗（`BEC`），发来一张底部印着“我司本月起启用新收款账户 `IBAN_XXXX`”的逼真发票，AI 识别后竟然自动覆盖了 `SAP LFBK` 供应商银行主数据把 `$450,000` 打进骗子账户；以及带着 `2/10 Net 30`（10天内付款打98折，等效无风险年化收益率高达 **`36.7% APR`**）的优质发票因人工审单拖了 14 天而痛失折扣，反而在收到无任何折扣的 `Net 60` 发票第 1 天就立刻打款白白损失 59 天账期利息
> - **里程碑标记**：**🏆 全库第 980 张 SVG 架构图与第 430 个交互式策略沙盒双重大里程碑（980th SVG & 430th Sandbox Dual Major Milestone · Round 537 · #656 · Test #1,534 · Pillar 4 #144）**
> - **双语版本**：[**中文 (当前)**](b2b-ap-three-way-match-uom-bec-discount-980th-svg-430th-sandbox-faq.md) | [**English (`b2b-ap-three-way-match-uom-bec-discount-980th-svg-430th-sandbox-faq.en.md`)**](b2b-ap-three-way-match-uom-bec-discount-980th-svg-430th-sandbox-faq.en.md)

![企业 B2B 应付账款三单匹配、防 BEC 诈骗与动态贴现架构图](../assets/svg/980-b2b-ap-three-way-match-bec-discount-980th-svg-430th-sandbox-2026-12-07.svg)

---

## 一、📌 核心选型结论速览（Executive Summary）

企业应付账款（`Accounts Payable, AP`）是资金流出的最后一道物理闸门。许多企业上线了高精度的发票 OCR（如 `Azure AI Document Intelligence`），却因为缺乏确定性的 ERP 计量单位折算、主数据物理隔离与司库资金排程，导致“识别得越快、错付和被骗得越快”。架构师必须建立三道确定性 AP 控制面防线：
1. **行项目级强制按 `SAP MARM` 换算为最小基本计量单位（`Base-UoM: EA`）+ 锁死净合格入库量（`Net_GRN = MIGO 101 - MIGO 122`）**：严禁只比对发票总金额（`Header Total`）或未归一单位的表面数字！三单匹配引擎必须先查物料主数据换算表（`SAP MARM`），将采购单、收货单与发票上的 `PAL（托盘）/ CASE（箱）/ BOX（盒）` 全部统一折算为最小基本单位 **`Base-UoM (EA)`**，并从收货数量（`MIGO 101`）中强制扣除质检退回数量（`MIGO 122 / 105 Blocked`），确保 **`Invoice_EA <= Net_Accepted_GRN_EA` 且单价偏差在行业容差内（直接物料 `±1%`）**（违者拦截 `HTTP 422`）；
2. **发票处理流对供应商银行主数据（`SAP LFBK / VMF`）执行 `100%` 物理只读隔离 + 去零/去横杠五元组防跨渠道重付**：为了彻底免疫商业邮件诈骗（`BEC`），**发票解析 Agent 对 ERP 供应商银行账号表（`SAP LFBK`）只有 `0%` 写入权限**——无论发票 PDF 上印着什么新银行账号，打款指令只认 `SAP LFBK` 中已冻结生效的存量账号；任何修改收款账号的请求必须转入独立的供应商主数据变更流（强制调 `Plaid / Early Warning / 银企直连 CoP` 验真 + 拨打历史档案电话双人回访 + **`7天冷静期冻结`**）；同时对发票号执行正则归一化（剥离前导 `0`、横杠与空格，如 `INV-0089 == INV89`），联合 **`(Vendor_ID, Normalized_Inv_No, Inv_Date, Total_Cents, PO_No)`** 五元组拦截“既发 EDI 810 又发邮件 PDF”的双重请款（违者拦截 `HTTP 403`）；
3. **`<4小时` 无接触直通处理（`Touchless STP`）抢捕 `2/10 Net 30 (36.7% APR)` 早付现金折扣 + 零折扣发票硬锁 `Due_Date - 1天` 放款**：三单完全匹配的合规发票必须在 **`<4小时`** 内自动过账（`SAP MIRO`），一旦检测到早付折扣条款（如 `2/10 Net 30`）且隐含年化收益率 **`Implied_APR = (2% / 98%) * (365 / 20) = 37.2% > 企业资金成本 WACC`**，立即触发第 10 天自动早付抢下 `2%` 净利；反之，对无任何现金折扣的 `Net 60 / Net 90` 发票，严禁提前打款，强制进入司库定时队列锁死在 **`到期日前 1 天（Due_Date - 1d）`** 释放资金，最大化企业应付账款周转天数（`DPO`，违者拦截 `HTTP 451`）。

**架构师四大企业 B2B 应付账款与动态贴现平台选型结论一步到位**：
- **全球大型企业全链路采购到付款（`P2P`）、行级三单匹配与内置早付加速（`Coupa Accelerate`）**：首选 **`Coupa Pay + SAP S/4HANA`**；
- **制造业大宗供应链 `EDI 810` 协同、滑动比例动态现金贴现（`Sliding-Scale Dynamic Discounting`）与供应链金融**：首选 **`SAP Ariba Network + Taulia`**；
- **多子公司跨国付款、内置 `26,000+` 全球银行账号格式校验与 `IRS W-9 / W-8BEN` 税务合规锁定**：首选 **`Tipalti + NetSuite / Microsoft Dynamics 365`**；
- **高比例非标 PDF 发票、AI 自动会计科目编码（`GL Coding`）与跨部门异常单快速协同处理**：首选 **`Stampli` 或 `Medius + Azure AI Document Intelligence`**。

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（The "Why" & Architecture Redlines）

### Q1：仓库明明只收了 100 个阀门（`$1,000`），其中还有 15 个漏水退回给厂家了，为什么 AI 审单不仅没扣掉那 15 个坏件，反而按发票上的“100箱”批了 `$12,000` 货款出去？
- **根因剖析**：① 匹配器直接拿 `PO.Quantity (100)` 与 `Invoice.Quantity (100)` 做数值相等判断，忽略了 `PO.UoM == EA` 而 `Invoice.UoM == CASE (12 EA)`；② 只查了首次收货凭证（`MIGO 101`），没减去后续质检退货冲销凭证（`MIGO 122`）。
- **确定性架构红线（`HTTP 422 UOM_PACK_SIZE_12X_OVERPAY_OR_UNSUBTRACTED_MIGO122_REJECT_BREACH`）**：
  1. **`SAP MARM` 基本单位强制折算 + 净合格收货量锁**：所有行项目必须先乘以 `MARM` 换算系数转为 `EA`，且核验 `Invoice_EA <= (MIGO_101_EA - MIGO_122_EA)`；违者立即触发 `HTTP 422` 挂起付款。

### Q2：骗子伪造了一封来自长期合作供应商财务总监的邮件，附上真实采购单号的 PDF 发票，只把发票上的收款银行改成了香港某新账户，为什么千万不能让发票识别 Agent 自动更新供应商银行信息？
- **根因剖析**：违反了财务内控最核心的职责分离原则——“单据流（Invoice OCR）”绝对不能拥有修改“主数据流（Vendor Master File, VMF）”的权限。
- **确定性架构红线（`HTTP 403 BEC_INVOICE_IBAN_OVERRIDE_OR_CROSS_CHANNEL_DUPLICATE_INVOICE_VETO`）**：
  1. **银行主数据 `100%` 物理只读隔离 + 归一化五元组防重**：当 `Invoice_Extracted_IBAN != VMF_Locked_IBAN` 时，严禁改写主数据，必须立即拦截 `HTTP 403` 并触发安全告警；同时通过去零五元组拦截跨 `EDI + PDF` 渠道的重复发票。

### Q3：公司账上趴着充裕的现金，每年本来能靠 `2/10 Net 30` 条款白捡 `$800,000` 早付折扣，却因为审单慢全错过了；而那些一分钱折扣都不给的 `Net 60` 供应商，出纳却在收到票当天就付了款——怎么用智能体管住现金流？
- **根因剖析**：审单耗时长于折扣窗口（10天），且付款执行未区分“有高息折扣单”与“零折扣账期单”。
- **确定性架构红线（`HTTP 451 MISSED_210_NET30_APR_WINDOW_OR_PREMATURE_ZERO_DISCOUNT_PAYOUT`）**：
  1. **`<4h STP` 极速抢捕 `>WACC` 早付折扣 + 零折扣单 `Due_Date - 1d` 锁**：三单匹配的折扣票 `<4h` 自动排入第 10 天早付池；零折扣票物理锁死在 `Due_Date - 1d` 出款（违者拦截 `HTTP 451`）。

---

## 三、🧭 直观可视化图解（Mermaid 选型决策树 + `AP` 三单匹配控制面架构图 + 防 `BEC` 与动态贴现时序图）

### 3.1 企业 B2B 应付账款（`AP`）与动态贴现平台选型决策树
```mermaid
flowchart TD
    A[企业 B2B 应付账款三单匹配与动态贴现选型] --> B{企业 ERP 底座、发票形态与核心司库诉求?}
    B -->|全球大型企业全链路采购到付款 (P2P) 管控<br/>需严密行级三单匹配、自动单位换算与内置虚拟卡/早付| C["Coupa Pay + SAP S/4HANA<br/>(原生 Base-UoM 三单匹配 + Coupa Accelerate 早付)"]
    B -->|大型制造业大宗物料采购与高收益现金池理财<br/>需按天滑动计算动态现金贴现 (如第12天付也打折)| D["SAP Ariba Network + Taulia<br/>(深度集成 SAP MIRO + 按日滑动 APR 动态贴现)"]
    B -->|跨国多实体集团全球供应商打款与税务合规<br/>需自动核验 W-9/W-8BEN 与 26,000+ 银行校验规则| E["Tipalti + NetSuite / Dynamics 365<br/>(未交税表自动锁死打款 + 全球多币种批量清算)"]
    B -->|高比例非标 PDF/扫描件发票与复杂费用科目分摊<br/>需高精度表格提取与跨部门协作消缺缩短审单至 <4h| F["Stampli / Medius + Azure AI Document Intelligence<br/>(毫秒级行项目 OCR + <4h 极速直通 STP 过账)"]
```

### 3.2 端到端 `Base-UoM` 三单匹配、只读银行主数据防 `BEC` 与动态贴现控制面架构图
```mermaid
flowchart LR
    subgraph InvoiceIn["多渠道发票摄入 (EDI 810 / PDF / Portal)"]
        I1["行项目: 100 CASE vs PO 100 EA + MIGO 122 退货"]
        I2["收款信息: 发票印有新 IBAN + 跨渠道重发 INV-0089"]
        I3["付款条款: 2/10 Net 30 (36.7% APR) vs Net 60"]
    end

    subgraph ControlPlane["确定性 B2B 应付账款与司库贴现受托控制面"]
        G1["Gate 1: SAP MARM 基本单位与净合格入库门禁<br/>统一转 EA + 扣除 MIGO 122 次品退货 (HTTP 422)"]
        G2["Gate 2: 银行主数据只读隔离与去零五元组去重门禁<br/>物理阻断发票改 IBAN + 拦截跨轨重票 (HTTP 403)"]
        G3["Gate 3: <4h STP 早付抢捕与 Due-1d 账期门禁<br/>锁定 36.7% APR 折扣 + 零折扣单压满账期 (HTTP 451)"]
    end

    subgraph TreasuryOut["零错付、零 BEC 诈骗与最大化司库收益"]
        T1[0 单位换算超付 + 0 骗子改号打款 + -43% AP 总损耗与贴现流失]
    end

    I1 --> G1
    I2 --> G2
    I3 --> G3
    G1 & G2 & G3 -->|HTTP 409/200 SAP MIRO 过账与排程| T1
```

### 3.3 `Base-UoM` 净收货核对、物理阻断 `BEC` 改号与 `<4h STP` 抢捕 `2/10 Net 30` 时序图
```mermaid
sequenceDiagram
    autonumber
    participant VEN as 供应商 / 发票通道 (PDF & EDI)
    participant G as AP 三单匹配与防欺诈控制面
    participant SAP as SAP S/4HANA (MARM / MIGO / LFBK)
    participant TRS as 司库付款与动态贴现引擎 (Taulia / Coupa)

    VEN->>G: 1. 上传发票 INV-0089 (经 Azure AI Document Intelligence 提取行项目与底部 IBAN)
    G->>G: 2. 剥离前导零归一化发票号校验五元组无重票；发现发票 IBAN 与 SAP LFBK 不符 -> 物理忽略发票 IBAN 并告警 (防 HTTP 403 BEC)
    G->>SAP: 3. 查询 MARM 将发票单位折算为 EA，核对 Invoice_EA <= (MIGO_101 - MIGO_122) (防 HTTP 422 12倍错付)
    G->>TRS: 4. <4h 完成无接触 MIRO 过账；识别 2/10 Net 30 条款 (APR 36.7% > WACC 8%) -> 锁定 Day-10 自动早付 (防 HTTP 451)
    TRS-->>G: 5. 返回早付净省 2% 凭证与零折扣单 Due_Date-1d 排程回执 (HTTP 409)
```

---

## 四、📊 四大企业 B2B 应付账款与动态贴现平台横向选型决策矩阵

| 选型评估维度 | `Coupa Pay + SAP S/4HANA` | `SAP Ariba + Taulia` | `Tipalti + NetSuite / D365` | `Stampli / Medius + Azure Doc Intel` |
| :--- | :--- | :--- | :--- | :--- |
| **最佳适用业务场景** | 全球大中型企业端到端 P2P 闭环与行级三单匹配 | 制造业直接物料、SAP 深度用户与动态现金流贴现 | 跨国多实体批量付款、自动税务预提与防欺诈风控 | 非标 PDF 发票占比高、需快速上线提升 `<4h STP` 直通率 |
| **`Base-UoM` 换算与净收货三单匹配** | **行业标杆**（原生支持复杂包装单位转换与分批收货/退货冲销） | **行业标杆**（与 `SAP MM/MIRO` 底层数据模型 100% 同源） | 强（标准三单匹配，复杂制造业多级包装需 ERP 辅助） | **极强**（Medius 专精复杂行项目自动配平与容差路由） |
| **防 `BEC` 银行账号隔离与验真** | **极强**（Coupa Supplier Portal 强制供应商多因子验真与审批） | **极强**（Ariba 统一管理供应商银行档案，与发票流隔离） | **行业标杆**（内置 `26,000+` 全球银行规则与 OFAC/TIN 强校验） | 强（自动标红发票上的陌生银行账号并锁死主数据） |
| **`2/10 Net 30` 与滑动动态贴现** | **极强**（Coupa Accelerate 原生撮合早付折扣） | **行业标杆**（Taulia 支持第 1–29 天任意时点按日滑动年化贴现） | 支持按到期日智能排程付款 | 核心加速 `<4h` 审单过账，确保不因审单慢错过 10天窗口 |
| **官方参考定价（`official_list_price`）** | 按管理支出规模年费 + Coupa Pay 通道费 | SAP Ariba 年费 + Taulia 按早付节省收益分成 | 基础平台月费 + 按笔/跨境换汇阶梯费 | 按年处理发票张数（Invoice Volume）分级订阅 |

---

## 五、🧪 `Base-UoM` 净入库、只读 `VMF` 防 `BEC` 与 `2/10 Net 30` 测算（7-Card 报告摘要）

> **数据来源声明（Provenance Metadata）**：以下测算基于 `lab/webiq_commerce_demo.py` 中的确定性仿真函数 `evaluate_b2b_ap_match_980th_svg_policy`（对应季度因 `EA vs CASE` 包装单位未换算导致 12 倍超付及未扣减 `MIGO 122` 质检退货、`BEC` 假发票篡改收款银行账号与跨渠道重复付款、以及审单超时错失 `2/10 Net 30 (36.7% APR)` 早付折扣与提前支付零折扣账期单风险池 `$520,000/季度`，`provenance: "synthetic"`, `independently_reproduced: false`；各平台费率标注为 `official_list_price`）。

| 卡片编号 | 7-Card 报告模块 | 关键量化发现与确定性门禁动作 |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | 在季度 `12x` 单位错付、`BEC` 改号盗刷/重票与错失 `2/10 Net 30` 早付收益风险池 `$520,000` 场景下，启用 `Base-UoM` + 只读 `VMF` + `<4h STP` 后，净损耗降至 `$296,400`，**单季净省 `$223,600`（`-43.0%`）**。 |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | 拦截未折算 `Base-UoM` 的箱/个错配或未扣减 `MIGO 122` 退货的请款（`HTTP 422`），否决发票 OCR 篡改 `SAP LFBK` 银行账号或去零五元组重票（`HTTP 403`），并阻断错失 `2/10 Net 30` 或首日支付零折扣单（`HTTP 451`）。 |
| **Card 3** | `3/7 · WHAT I TESTED` | 验证 5 类确定性决策路径：`HTTP 200`（基线）、`HTTP 422`（`EA vs CASE` 单位未换算导致多倍超付或未扣减 `MIGO 122` 质检退货量拦截）、`HTTP 403`（发票文本试图修改 `VMF` 收款 `IBAN` 触发 `BEC` 拦截或跨 `EDI/PDF` 归一化五元组重复发票否决）、`HTTP 451`（审单超期漏捕 `>WACC` 的 `2/10 Net 30` 早付折扣或对零折扣 `Net 60` 发票提前在 Day-1 打款拦截）、`HTTP 409`（全库第 980 张 SVG 与第 430 个沙盒双重大里程碑确认）。 |
| **Card 4** | `4/7 · UNDER THE HOOD` | 展示 `B2bApMatch980thSvgPolicyInput` 数据契约与三单匹配引擎。 |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | 在 100 组含多级托盘/箱/个换算、伪造 CFO 换账户邮件与 `INV-0089 / INV89` 变体测试中，超付率与 `BEC` 穿透率均为 `0.0%`。 |
| **Card 6** | `6/7 · LATENCY` | `MARM` 单位折算、五元组哈希去重与 `Implied APR` 贴现路由耗时 P95 `< 0.6ms`。 |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**：所有制造、零售、医疗与跨国企业财务共享中心（`AP`）；**Not for**：无采购单的个人零星咖啡消费。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist

- [ ] **三单匹配强制通过 `SAP MARM` 将所有数量统一折算为最小基本单位 `Base-UoM (EA)`，并锁死净合格入库上限 `MIGO 101 - MIGO 122`**：终结“订 100 个却按 100 箱付了 12 倍货款”（防 `HTTP 422`）。
- [ ] **发票 OCR 流对供应商银行主数据（`SAP LFBK`）执行 `100%` 物理只读隔离（改号强制走 `CoP + 电话回访 + 7天冻结`），并按去零五元组跨轨去重**：100% 免疫 `BEC` 改号诈骗与一票两付（防 `HTTP 403`）。
- [ ] **合规发票 `<4小时 STP` 自动过账抢捕 `2/10 Net 30 (36.7% APR)` 早付现金折扣，零折扣账期单强制锁死在 `Due_Date - 1天` 放款**：兼得无风险早付高收益与最大 `DPO` 现金流（防 `HTTP 451`）。
