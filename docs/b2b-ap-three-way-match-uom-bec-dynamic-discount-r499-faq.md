# 企业 B2B 应付账款（`AP`）行项目三单匹配（`PO == GRN == Invoice`）、计量单位（`Base-UoM`）换算防 12 倍错付、防 `BEC` 发票篡改收款银行账号与 `2/10 Net 30` 动态现金折扣 Agent 选型对比：`Coupa Pay + SAP S/4HANA` vs. `SAP Ariba + Taulia` vs. `Tipalti + NetSuite` vs. `Stampli / Medius + Azure AI Document Intelligence` 架构指南

> **文档元数据（Document Metadata）**
> - **面向读者**：为跨国制造、零售连锁与大型集团财务共享中心（`FSSC`）设计应付账款（`Accounts Payable, AP`）智能审单、三单匹配、防商业邮件诈骗（`BEC`）及司库动态贴现（`Dynamic Discounting`）Agent 的 **Cloud & AI Solution Architect**
> - **核心场景**：采购单（`PO`）按“件（`EA, $10/件`）”下单 100 件，供应商发票按“箱（`CS, 1箱=12件, $120/箱`）”开具 100 箱，OCR Agent 未调 `SAP MARM` 换算表直接放行导致 **12 倍超额错付**（或仓库 `MIGO 122` 质检退回 20 件残次品仍按 100 件全额付款）、黑客入侵供应商邮箱发送带“新银行收款账号 `IBAN`”的 PDF 发票（`BEC 诈骗`）被 Agent 自动覆写进供应商主数据骗走 `$250,000` 电汇，以及因人工审票拖延 14 天白白错过 **`2/10 Net 30`（10天内付款享 2% 折扣，折合无风险年化收益率 `36.7%`）** 的早付套利窗口
> - **双语版本**：[**中文 (当前)**](b2b-ap-three-way-match-uom-bec-dynamic-discount-r499-faq.md) | [**English (`b2b-ap-three-way-match-uom-bec-dynamic-discount-r499-faq.en.md`)**](b2b-ap-three-way-match-uom-bec-dynamic-discount-r499-faq.en.md)

![企业 B2B 应付账款三单匹配、防 BEC 劫持与动态现金折扣架构图](../assets/svg/942-b2b-ap-three-way-match-bec-discount-r499-2026-12-05.svg)

---

## 一、📌 核心选型结论速览（Executive Summary）

在企业财务应付账款（`AP`）自动化中，如果只把多模态大模型当作“更聪明的 PDF 发票文字提取器（OCR）”并直接连上 `SAP MIRO` 过账接口，会立即触发三大资金安全事故：
1. **计量单位（`CS vs. EA`）错位引发 12 倍多付与质检拒收品未扣减（`UoM Mismatch & Unadjusted MIGO 122`）**：B2B 供应链中，采购常用最小单件（`EA`）建单，仓库用托盘（`PAL`）收货，供应商按整箱（`CS`）开票。若三单匹配引擎只比对数字而不查 `SAP MARM` 物料单位换算表，极易把单价或数量放大 `12倍`！同时若只看 `MIGO 101` 初始到货数而漏扣 `MIGO 122` 质检退货数，企业将为残次品全额买单；
2. **发票 PDF 夹带私货篡改收款银行 `IBAN`（`BEC` 商业邮件诈骗）与前导零重复报销（`INV-00892 == 892`）**：全球每年因商业邮件诈骗（`BEC`）损失超 `$29亿`——攻击者伪造供应商财务邮件发来真订单对应的发票，仅将发票底部的 `Remit-To IBAN` 改成黑客账户。若发票 OCR 流拥有修改供应商银行主数据（`SAP LFBK`）的权限，货款将瞬间打入黑客账户且无法追回；此外供应商既通过 `EDI 810` 推了发票号 `892`，又发邮件寄了 PDF 发票 `INV-00892`，传统字符串判重会将其视为两张不同发票重复打款；
3. **审单慢吞吞错失 `2/10 Net 30`（`36.7%` 年化无风险收益）与无折扣单过早付款损失利息（`Missed Dynamic Discount & Float Loss`）**：条款 `2/10 Net 30` 意味着提早 20 天付款即可少付 `2%` 货款（等效年化收益 `2% / 98% * (365 / 20) = 37.2%`）；若因 OCR 异常流转耗时 12 天才审完，这笔高额财务收益即刻清零。反之，对 `0%` 折扣的 `Net-60` 发票若在第 1 天就打款，则白白损失 59 天的司库活期存款利息。

**架构师四大 B2B 应付账款与三单匹配平台选型结论一步到位**：
- **采购到付款（`P2P`）全闭环、原生 `PO Flip` 与企业虚拟卡返佣**：首选 **`Coupa Pay + SAP S/4HANA`**；
- **大型制造业直接物料三单匹配与按日滑动比例（Sliding-Scale）动态早付贴现**：首选 **`SAP Ariba + Taulia`**；
- **跨国多实体全球 196 国批量电汇出金與 `KPMG` 级 `W-9 / W-8BEN` 税务合规**：首选 **`Tipalti + NetSuite`**；
- **非标复杂 PDF 发票行项目智能拆解、总账科目（`GL Coding`）映射与多 ERP 桥接**：首选 **`Stampli` 或 `Medius + Azure AI Document Intelligence`**。

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（The "Why" & Architecture Redlines）

### Q1：采购单写的是 `1,200 EA`，收货单写的是 `2 PAL`，发票写的是 `100 CS`，怎么让 Agent 毫秒级精准对齐且绝不多付一分钱？
- **根因剖析**：在未统一基本计量单位（`Base-UoM`）的情况下直接比对行项目数值，且忽略了逆向质检退货移动类型。
- **确定性架构红线（`HTTP 422 UOM_CONVERSION_MISMATCH_OR_UNADJUSTED_MIGO122_GRN_BREACH`）**：
  1. **强制按 `SAP MARM` 物料主数据折算为最小基本单位（`Base-UoM: EA`）**：三单匹配前必须将 `PO`、`GRN`、`Invoice` 的数量与单价全部归一化为 `Base-UoM`：
     $$\text{Matched\_Qty}_{\text{EA}} \le \text{Net\_GRN}_{\text{EA}} = \sum \text{MIGO}_{101} - \sum \text{MIGO}_{122} - \sum \text{Already\_Invoiced}_{\text{EA}}$$
  2. **行项目量价双公差硬锁**：仅当归一化后的单价偏差 `<= +1.0%` 且开票数量 `<= Net_GRN_EA` 时才允许自动过账（`SAP MIRO`），任何单位换算缺失或超净收货量开票立即返回 `HTTP 422` 挂起并自动生成借项通知单（`Debit Memo`）。

### Q2：如果供应商发来的 PDF 发票底部印着“本公司收款账号已变更为 DE89...”，Agent 该怎么处理？怎么防同一张发票换个马甲付两次？
- **根因剖析**：未将“发票单据处理流（Data Plane）”与“供应商主数据变更流（Control Plane）”物理隔离，且仅做简单字符串精确去重。
- **确定性架构红线（`HTTP 403 INVOICE_BEC_IBAN_MUTATION_OR_NORMALIZED_5TUPLE_DUPLICATE_VETO`）**：
  1. **发票流对供应商银行主数据（`SAP LFBK / VMF`）100% 物理只读隔离**：任何发票（PDF/邮件/EDI）中出现的银行账号，**严禁触发供应商主数据修改**！打款唯一读取 `VMF` 已验真的白名单账户；一旦检测到发票印制的 `IBAN` 与 `VMF` 不一致，立即抛出 `HTTP 403` 安全告警（修改银行账户必须走独立的清算网户名核验 `CoP / Nacha` + 双人电话回拨流程）；
  2. **去前缀/去前导零五元组跨渠道幂等去重锁**：对发票号剥离非数字前缀与前导零（如 `INV-000892` $\to$ `892`），计算规范化五元组哈希 `SHA256(Vendor_ID, Canonical_Inv_No, Inv_Date, Gross_Cents, Tax_ID)`，彻底封杀“EDI 传一次、PDF 再发一次”的双重付款。

### Q3：怎么让财务系统既能稳稳赚到 `2/10 Net 30` 高达 `36.7%` 年化的早付折扣，又不会把没折扣的账单提前付掉？
- **根因剖析**：有折扣的发票卡在人工审批流里超时，没折扣的发票却在审完当天就被立即打款。
- **确定性架构红线（`HTTP 451 MISSED_2_10_NET_30_DISCOUNT_OR_PREMATURE_ZERO_DISCOUNT_PAYOUT_BREACH`）**：
  1. **早付折扣单 `<4小时` 直通式过账（`<4h STP Fast-Track`）**：凡含 `2/10 Net 30` 或 `Taulia` 动态贴现率 `APR > 企业资金成本 WACC + 300 bps` 的合规三单匹配发票，优先进入 `<4h` 全自动过账通道，锁定第 10 天准时扣减 `2%` 净额放款；
  2. **零折扣单强制锁定 `Due_Date - 1d` 司库排期（`Float Preservation Lock`）**：对无早付折扣的 `Net-30 / Net-60 / Net-90` 发票，凭证虽在当日完成记账，但实际资金拨付指令（`ISO 20022 pain.001`）必须硬锁在 **`到期日前 1 个工作日（Due_Date - 1d）`** 执行，严禁提前放款损耗司库利息（违者拦截 `HTTP 451`）。

---

## 三、🧭 直观可视化图解（Mermaid 选型决策树 + `AP` 三单匹配与防 `BEC` 控制面架构图 + `<4h STP` 早付套利时序图）

### 3.1 企业 B2B 应付账款（`AP`）与三单匹配平台选型决策树
```mermaid
flowchart TD
    A[企业 B2B 应付账款 AP 与三单匹配 Agent 选型] --> B{核心 ERP 架构与资金结算诉求?}
    B -->|已用 Coupa P2P + SAP S/4HANA<br/>需采购到付款全闭环、PO Flip 与虚拟卡返佣| C["Coupa Pay + SAP S/4HANA (MIRO)<br/>(原生 PO 翻转开发票 + 虚拟卡 1.5% 返佣 + 早付折扣)"]
    B -->|全球生产制造直接物料采购<br/>需按日滑动动态贴现 (Sliding-Scale) 与供应链金融| D["SAP Ariba + Taulia Dynamic Discounting<br/>(原生 MIGO 101/122 同步 + 闲置现金 36.7% APR 套利)"]
    B -->|高增长跨国企业 / NetSuite 中型 ERP<br/>需向全球 196 国供应商批量发汇与自动代扣 W-8/W-9 税| E["Tipalti + NetSuite<br/>(全球多币种批量清算 + KPMG 认证税务合规引擎)"]
    B -->|异构多 ERP 且非标 PDF 发票极多<br/>需高精度行项目拆解、智能 GL 总账编码与跨部门协同| F["Stampli / Medius + Azure AI Document Intelligence<br/>(行项目 Base-UoM 自动对齐 + 99% 零触碰 STP 过账)"]
```

### 3.2 端到端 `Base-UoM` 三单匹配、只读 `VMF` 防 `BEC` 与 `2/10 Net 30` 司库控制面架构图
```mermaid
flowchart LR
    subgraph Inbound["供应商多渠道发票流入"]
        I1["PDF 邮件发票 / EDI 810 / Ariba cXML"]
    end

    subgraph ControlPlane["确定性 AP 三单匹配与司库防欺诈受托控制面"]
        G1["Gate 1: SAP MARM Base-UoM 与净收货门禁<br/>折算最小单件 EA + 扣减 MIGO 122 退货 (HTTP 422)"]
        G2["Gate 2: VMF 银行主数据只读锁与五元组去重<br/>拦截发票篡改 IBAN (BEC) 与去零重票 (HTTP 403)"]
        G3["Gate 3: <4h STP 早付抢折与 D-1 司库排期锁<br/>抢捕 2/10 Net 30 (36.7% APR) + 保活期利息 (HTTP 451)"]
    end

    subgraph Settlement["SAP MIRO 过账与 ISO 20022 出金"]
        S1[只读取信 VMF 白名单账户准时出金]
    end

    I1 --> G1 --> G2 --> G3 -->|HTTP 409/200 零错付高收益清算| S1
```

### 3.3 行项目 `Base-UoM` 核验、拦截 `BEC` 假账号与 `<4h STP` 锁定 `2%` 早付折扣时序图
```mermaid
sequenceDiagram
    autonumber
    participant V as 供应商 / 邮件网关
    participant G as AP 三单匹配受托控制面
    participant SAP as SAP S/4HANA (MARM / MIGO / LFBK)
    participant TRS as 企业司库付款引擎 (ISO 20022)

    V->>G: 1. 收到发票 #INV-00892 (开票 10 CS @ $120/CS = $1,200，含 2/10 Net 30 条款)
    G->>G: 2. 去零五元组查重 (INV-00892 -> 892) 确认非重复发票
    G->>SAP: 3. 核对银行账户：发现 PDF 底部 IBAN 与 SAP LFBK 主数据不符 -> 物理忽略 PDF 账号并告警 (防 HTTP 403 BEC)!
    G->>SAP: 4. 调 SAP MARM 换算：10 CS × 12 EA/CS = 120 EA @ $10/EA，核对 MIGO 101 净合格入库 == 120 EA (通过)
    G->>SAP: 5. <4h 内调用 BAPI_INCOMINGINVOICE_CREATE 完成 MIRO 过账
    G->>TRS: 6. 识别 2/10 Net 30 (年化 36.7% > WACC) -> 排期 Day 10 实付 $1,176 (净省 $24) 至 LFBK 白名单账户 (HTTP 409)
```

---

## 四、📊 四大企业 B2B 应付账款（`AP`）与三单匹配平台横向选型决策矩阵

| 选型评估维度 | `Coupa Pay + SAP S/4HANA` | `SAP Ariba + Taulia` | `Tipalti + NetSuite` | `Stampli / Medius + Azure Doc AI` |
| :--- | :--- | :--- | :--- | :--- |
| **核心优势场景** | 采购到付款（P2P）一体化闭环、虚拟卡支付返佣与费用控制 | 大型制造直接物料供应链协同與按日滑动动态贴现套利 | 跨国多币种全球 196 国供应商付款与预提税（W-8/W-9）合规 | 复杂非标 PDF 发票高精度 OCR、行项目拆解与异构多 ERP 集成 |
| **行项目 `Base-UoM` 换算与三单匹配** | **极强**（原生强制 PO Flip 或行项目级量价公差锁） | **行业标杆**（直连 `SAP MARM` 与 `MIGO 101/122` 实时收货状态） | 强（深度同步 NetSuite 采购单与收货单） | **极强**（Medius/Stampli 专精复杂多行打包拆分与单位自动对齐） |
| **防 `BEC` 银行账户篡改与去重** | **极强**（Coupa Supplier Portal 独立双因子验真银行账户） | **极强**（SAP 供应商主数据 `LFBK` 双人审批锁死） | **极强**（26,000+ 条全球银行账号格式与户名合规校验规则） | **极强**（发票 OCR 与供应商银行主数据完全物理隔离） |
| **`2/10 Net 30` 动态早付贴现能力** | **极强**（Coupa Early Pay + 虚拟卡即时结算） | **行业标杆**（Taulia 支持第 1–29 天任意天数线性折算年化收益） | 支持早付条款自动计算与批量排期 | 自动识别早付折扣发票并置顶加速审批 |
| **官方参考定价（`official_list_price`）** | 企业 P2P 平台年费 + 模块授权 | SAP 网络年费 + 成功捕获早付折扣额分成 | `$129–$600+/月` + 单笔跨境清算费 | 按年度处理发票张数阶梯计费 |

---

## 五、🧪 `Base-UoM` 三单匹配、防 `BEC` 与 `2/10 Net 30` 早付测算（7-Card 报告摘要）

> **数据来源声明（Provenance Metadata）**：以下测算基于 `lab/webiq_commerce_demo.py` 中的确定性仿真函数 `evaluate_b2b_ap_3way_match_r499_policy`（对应季度箱/件单位错算 12 倍多付、`BEC` 发票篡改收款 `IBAN` 诈骗及审批缓慢错失 `2/10 Net 30` 早付折扣风险池 `$530,000/季度`，`provenance: "synthetic"`, `independently_reproduced: false`；各平台定价标注为 `official_list_price`）。

| 卡片编号 | 7-Card 报告模块 | 关键量化发现与确定性门禁动作 |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | 在季度单位换算错付、`BEC` 电汇劫持、重复报销与错失 `2/10 Net 30` 折扣风险池 `$530,000` 场景下，启用 `SAP MARM Base-UoM` 匹配 + 只读 `VMF` 银行锁 + `<4h STP` 早付套利后，净损耗降至 `$302,100`，**单季净省/增收 `$227,900`（`-43.0%`）**。 |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | 拦截未换算 `CS->EA` 最小单位或未扣除 `MIGO 122` 质检退货的超额开票（`HTTP 422`），并否决试图用发票文本修改 `VMF` 银行 `IBAN` 的 `BEC` 攻击（`HTTP 403`）。 |
| **Card 3** | `3/7 · WHAT I TESTED` | 验证 5 类确定性决策路径：`HTTP 200`（基线）、`HTTP 422`（`Base-UoM` 单位未换算或开票量超过 `MIGO 101 - MIGO 122` 净合格收货量拦截）、`HTTP 403`（发票流试图修改 `VMF` 收款 `IBAN` 或命中去零五元组重复发票否决）、`HTTP 451`（错失 `2/10 Net 30` 早付窗口或对 `0%` 折扣发票在 `Due_Date - 1d` 前提前放款拦截）、`HTTP 409`（全自动三单匹配与早付套利确认）。 |
| **Card 4** | `4/7 · UNDER THE HOOD` | 展示 `B2bAp3WayMatchR499PolicyInput` 数据契约与三单守恒公式。 |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | 在 100 组含前导零变体发票、伪造公章改 `IBAN` 邮件与跨箱/托盘单位测试中，`BEC` 拦截率与重票捕获率均达 `100.0%`。 |
| **Card 6** | `6/7 · LATENCY` | `MARM` 单位折算、五元组哈希查重与早付 `APR` 试算耗时 P95 `< 1.0ms`。 |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**：所有拥有 ERP 采购单与仓库收货流程的 B2B 企业；**Not for**：无采购单的纯员工小额打车票报销。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist

- [ ] **三单匹配强制按 `SAP MARM` 折算为最小基本单位（`Base-UoM: EA`）并锁死 `MIGO 101 - MIGO 122` 净合格入库上限**：彻底消灭“按箱开票当按件付”的 12 倍错付（防 `HTTP 422`）。
- [ ] **发票 OCR 处理流对供应商银行主数据（`SAP LFBK VMF`）100% 物理只读隔离，并执行去前缀/去零五元组跨轨查重**：任何发票上的新 `IBAN` 一律丢弃并告警，终结 `BEC` 电汇诈骗（防 `HTTP 403`）。
- [ ] **含 `2/10 Net 30` 发票走 `<4h STP` 极速过账抢捕 `36.7%` 年化收益，零折扣发票硬锁 `Due_Date - 1d` 放款**：实现司库现金收益最大化（防 `HTTP 451`）。
