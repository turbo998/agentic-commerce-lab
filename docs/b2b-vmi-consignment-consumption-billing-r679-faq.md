# 企业 B2B 寄售库存与供应商管理库存（`VMI / Consignment Inventory`）、实际领用消耗自动开票（`EDI 852 Consumption-to-ERS Self-Billing`）、货权转移与 `ASC 606` 确收时点锁以及盘亏/临期报废共担 Agent 选型对比：SAP S/4HANA Consignment + Ariba SCC vs. E2open / Kinaxis VMI vs. SPS Commerce / TrueCommerce (Scan-Based Trading) vs. Tecsys / Terso RFID Medical Consignment（Round 679）

> **阅读指南（Reading Guide）**：本文面向为大型连锁商超（Scan-Based Trading, SBT）、三甲医院高值医用耗材（骨科植入物/心脏支架寄售柜）、3C 电子代工与快消零售供应链设计 **供应商管理库存（Vendor-Managed Inventory, VMI）、寄售库存领用结算（Consignment Fill-Up `KB` vs. Issue `KE`）、免发票自动评估收货结算（Evaluated Receipt Settlement, ERS）与静默领用盘亏追缴（Silent-Consumption Shrinkage True-Up）** 的 **Cloud & AI Solution Architect**。全文严格对标 `ib-vs-ethernet-roce-selection-faq.md` 标杆文风，提供六段式选型结论、三大高频灵魂拷问、可视化架构图、四平台横向决策矩阵、7-Card 基准测试报告与上线风控 Checklist。

![B2B VMI & Consignment Inventory, EDI 852 Consumption-to-ERS Billing & Shrinkage Split Architecture](../assets/svg/1122-b2b-vmi-consignment-consumption-billing-r679-2026-12-14.svg)

---

## 一、📌 核心选型结论速览（Executive Summary）

在零售大卖场（如 Walmart/Home Depot 扫码结算 `SBT`）、医院高值医疗器械（如强生/美敦力在手术室旁放置 `$3,500` 的心脏起搏器与骨科螺钉寄售智能柜）以及消费电子组装供应链中，**寄售与供应商管理库存（`VMI / Consignment`）**是实现“买方零资金占用、供应商零缺货断供”的黄金模式：**货先放在买方仓库或门店货架上，但物权（Legal Title）仍归供应商所有；只有当买方真正把货从寄售库位领出使用（或零售收银台扫码卖出）的那一秒，物权才瞬间转移并触发结算！**

然而，一旦缺乏严密的物权状态机与实时消耗感知控制面，买卖双方在运行 VMI 与寄售 Agent 时极易引爆**三大百万美元级财务与库存黑洞**：
1. **将“铺货入库单（`Consignment Fill-Up`）”错当成“普通采购单”提前开票确收，引发 `ASC 606` 提前虚增收入审计事故与三单匹配死锁**：供应商发货补满买方寄售仓时，货权并未转移。若供应商 ERP 错误开出 `EDI 810` 应收发票，不仅被买方 AP 系统拒付，还会因违反会计准则 `ASC 606-10-55-79`（寄售安排下未向最终客户转移控制权前严禁确认收入）导致财报重述；
2. **供应商为完成季末业绩向买方寄售仓恶意塞货（`Over-Max Bullwhip Stuffing`）或买方“只拿新批次、不管旧批次”导致临期报废扯皮**：供应商无视 `Min-Max` 协议上限把快过期的尾货全塞进买方仓库占满库容；或者买方仓库拣货员图省事总是拿放在最外面的最新批次，导致里面的旧批次在寄售仓放了 9 个月过期报废，双方为“谁该承担这 `$200,000` 过期损失”打官司；
3. **“先用后忘扫（`Silent Consumption / Ghost Inventory`）”导致账面显示寄售柜里还有 50 个支架、实际只剩 32 个（18 个被用掉却没给供应商结账）**：在医院急诊手术或繁忙仓库中，人员直接拿走寄售品使用却忘了在 ERP 里做 `201 K` 领用出库过账，导致供应商白白丢货、年底盘点爆发巨额“幽灵库存”坏账！

| 选型维度 | **SAP S/4HANA Consignment + Ariba SCC** | **E2open / Kinaxis Collaborative VMI** | **SPS Commerce / TrueCommerce (SBT / EDI 852)** | **Tecsys / Terso Solutions RFID Consignment** |
| :--- | :--- | :--- | :--- | :--- |
| **核心定位** | 原生支持特殊库存标识（`Special Stock K`）、四步寄售订单（`KB/KE/KA/KR`）与 `MRKO ERS` 自动自开发票的 ERP 核心底座 | AI 需求感知驱动的多级供应链 `Min/Max` 自动补货、在途平衡与呆滞预警平台 | 北美/全球商超零售“扫码即结算（Scan-Based Trading, SBT）”与 `EDI 852/867/861` 标准网络 | 医疗器械与高值耗材专用的 `UHF RFID` 智能寄售柜、手术病例联动核销与效期追踪系统 |
| **最适用商业场景** | 以 SAP 为主账本的跨国制造、医药、化工与大型零售集团，需严密管控物权转移与财务过账 | 快消（CPG）、消费电子、汽车配件等拥有数万 SKU、需动态预测安全库存水位（DoS）的品牌商 | 向 Walmart、Target、Home Depot、Lowe's 等大型连锁商超供货的消费品与园艺/五金供应商 | 心脏支架、人工关节、骨科植入物、牙科耗材及高单价实验室试剂寄售 |
| **防提前确收与 `ERS` 免发票自动结算** | ⭐⭐⭐⭐⭐（`MIGO 201 K` 领用瞬间生成寄售负债，通过 `MRKO` 周期性自动生成自开票结算单） | ⭐⭐⭐⭐（擅长补货计划编排，财务结算交由底层 ERP 执行） | ⭐⭐⭐⭐⭐（按商超 POS 每日 `EDI 852` 实销扫码数据自动生成应付结算流） | ⭐⭐⭐⭐⭐（关门后 3 秒内通过 `RFID` 差量自动识别被拿走的耗材并绑定患者手术单计费） |
| **防静默漏扫盘亏与效期（`FEFO`）管控** | ⭐⭐⭐⭐（支持批次管理 `FEFO` 与寄售盘点差异过账 `MI01 Special Stock K`） | ⭐⭐⭐⭐⭐（全网实时监控库龄 `Days-of-Supply` 并自动发起跨仓调拨防呆滞） | ⭐⭐⭐（依赖门店定期盘点与 POS 扫码准确率） | ⭐⭐⭐⭐⭐（物理门禁刷卡 + 每 15 分钟全柜 `RFID` 自动盘点，漏记率为 `0`） |

> 💡 **架构师一句话选型结论**：
> - **核心账本跑在 SAP S/4HANA，需要把“寄售铺货（`KB` 不进资产负债表）→ 领用转物权（`KE/201 K`）→ 免发票自动结算（`MRKO ERS`）”管得滴水不漏** 👉 闭眼选 **SAP S/4HANA Consignment + Ariba Supply Chain Collaboration (SCC)**；
> - **多级经销与快消/电子大盘，核心痛点是根据下游真实消耗用 AI 动态调整 `Min-Max` 补货上下限、消除牛鞭效应** 👉 选 **E2open 或 Kinaxis VMI**；
> - **消费品品牌进驻大型连锁商超（按收银台扫码实销结算 `Scan-Based Trading`）** 👉 选 **SPS Commerce（或 TrueCommerce）`EDI 852` 托管网络**；
> - **高值医疗器械/植入物或精密耗材放进医院科室寄售，必须根治“医生用完忘扫码、月底少了几十万货”** 👉 选 **Tecsys 或 Terso Solutions (`UHF RFID` 智能寄售柜)**。

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（The Tough Questions）

### Q1：供应商把 `$500,000` 的寄售商品发到了我方仓库，为什么财务系统绝对不能在收货时记入“存货资产”或让供应商开发票？在买方领用瞬间，如果商品的市场协议价相比两个月前铺货时降了 `$10`，到底按哪天的价格算钱？
- **商业痛点**：
  1. **货权未转移禁止确收（`ASC 606` 红线）**：在寄售（Consignment）模式下，货物虽然躺在买方仓库里，但法定所有权（Legal Title）仍属于供应商。如果收货时按普通 PO 记入买方存货并允许供应商开票，买方就丧失了寄售模式的零营运资金优势，而供应商则会因“提前确认未实现控制权转移的收入”被会计师事务所出具保留意见；
  2. **铺货日 vs 领用日价格分歧**：货物是 10 月份按 `$100/件` 铺货进仓的，11 月份双方签署了新年度降价协议（降至 `$90/件`），买方在 11 月 15 日领用出库时，供应商要求按 `$100` 结，买方只肯按 `$90` 结，对账瞬间卡死！
- **架构解法（`Special Stock K Off-Balance-Sheet Isolation` + `Withdrawal-Timestamp Price Pinning` + `ERS Self-Billing`）**：
  1. **表外特殊库存隔离与领用物权触发锁（`Title-Transfer Gate` · `HTTP 422`）**：在收货入库（`Consignment Fill-Up`）时，系统强制打上表外特殊库存标记（如 SAP `Special Stock Indicator = K`），**生成数量凭证但严禁生成会计借贷分录（`$0` 财务记账）**，并拦截任何针对铺货单直接发来的供应商 `EDI 810` 发票（返回 `HTTP 422 PREMATURE_CONSIGNMENT_FILLUP_INVOICE_OR_PRICE_MISMATCH_VETO`）；
  2. **锚定“实际领用时点（`Withdrawal Timestamp`）”寄售信息记录主数据与 `ERS` 自开发票**：只有当买方触发领用出库（`Goods Issue MIGO 201 K`）或零售收银台扫出 `POS Sale` 时，系统才在那一毫秒读取**领用当日生效的寄售合同阶梯价（`Consignment Info Record Active Price`）**，自动完成“物权转移 + 计提寄售应付账款”，并按周/月通过 **评估收货自动结算（`ERS / EDI 861`）** 由买方系统自动生成结算单打款给供应商，彻底消灭手工开发票与价格争议！

### Q2：把补货权交给供应商（`VMI`）后，供应商销售代表为了冲他自己的 Q4 业绩，往我们仓库狂塞了 6 个月都卖不完的货；或者买方定做了一批印有自己 Logo 的专属包材放在寄售仓里，结果半年不领用变成了呆滞废品，这笔账怎么算？
- **商业痛点**：没有硬性容量护栏的 VMI 很容易变成供应商的“垃圾倾倒场”；反过来，如果是买方要求供应商备货的定制品，买方后来改了产品设计不再领用，供应商就会背上全额呆滞死库存。
- **架构解法（`Dynamic DoS Min-Max Ceiling` + `FEFO Lot Lock` + `180-Day Drop-Dead Auto-Buyout`）**：
  1. **基于周转天数（`Days-of-Supply, DoS`）的动态 `Min-Max` 拒收门禁（`HTTP 403`）**：VMI 控制面每日根据过去 30 天真实 `EDI 852` 消耗速率动态计算每个 SKU 的合理水位（如 `Min = 7 天消耗量`，`Max = 28 天消耗量`）。当供应商发来 `EDI 856 ASN` 预发货通知时，若 `Current_VMI_OnHand + In_Transit + ASN_Qty > Max_Allowed_Cap` 或剩余保质期低于合同红线（如 `< 75%` 总效期），系统直接自动拒收该 `ASN` 并抛出 `HTTP 403 VMI_OVER_MAX_STUFFING_OR_FEFO_AGING_BYPASS_VETO`；
  2. **强制先到期先领用（`FEFO`）与 180 天超期自动买断条款（`Drop-Dead Auto-Settlement`）**：WMS 拣货指令强制锁死“必须先领用最早进仓/最早到期的寄售批次（`FEFO`）”；同时，智能合约内置 **`180 天最长期限买断时钟（Drop-Dead Clause）`**：凡在寄售仓存放满 180 天仍未领用的非标/约定商品，在到期日凌晨自动执行 `411 K`（寄售转自有库存）并触发 `ERS` 结算（或对供应商超量铺货造成的临期品自动生成退仓指令 `Consignment Return KA`）。

### Q3：在高值医疗耗材（如 `$3,500` 的人工骨关节或心脏导管）或零售门店寄售中，最怕“货被拿走用了，但没人扫码登记（`Silent Consumption`）”，等到半年后供应商来盘点发现少了 40 件，医院/商场死不认账！怎么实现 100% 零漏结？
- **商业痛点**：人工扫码登记在紧急手术或高强度理货中极易遗漏。如果半年才人工盘点一次，早就算不清到底是哪台手术用的、还是被内部员工偷走了。
- **架构解法（`UHF RFID Smart Cabinet / Hourly EDI 852 Reconciliation` + `Custodial Shrinkage Auto-Conversion`）**：
  1. **工牌门禁 + `UHF RFID` 智能寄售柜 15 分钟差量感知（`HTTP 451`）**：对高单价寄售品，部署内置高频/超高频 `RFID` 天线阵列的智能寄售柜（如 Terso / Tecsys）。医护或领料员刷工牌（绑定科室/手术排期单号）开门取走耗材并关门后，柜体在 **`3 秒内`** 自动完成全柜标签重扫，精准算出被取走的唯一序列号（`SGTIN-96 / UDI`），实时推送领用报文；
  2. **账实恒等式巡检与保管期盘亏自动转结算锁（`Custodial Shrinkage True-Up` · `HTTP 451`）**：控制面每 24 小时校验寄售账实恒等式：
     $$\text{Missing\_Units} = \big(\text{Opening\_VMI} + \text{Verified\_FillUp\_Receipts} - \text{Billed\_Withdrawals} - \text{Approved\_Returns}\big) - \text{Physical\_RFID\_or\_CycleCount}$$
     一旦发现实物少于账面应存量且超出合同免责损耗带（如 `> 0.2%`），系统立即触发 `HTTP 451 UNBILLED_SILENT_CONSUMPTION_OR_SHRINKAGE_BREACH`：暂停该库位的新增自动补货，并在 48 小时复核期后按合同保管责任条款将“不明原因缺失数量”自动转换为 `ERS` 应结领用单，实现 **`99.8%` 的寄售资金回收率**！

---

## 三、🧭 直观可视化图解（Visual Architecture & Flows）

### 3.1 企业 B2B 寄售库存与 `VMI` 协同平台选型决策树

```mermaid
flowchart TD
    A[企业 B2B 寄售库存与 VMI 自动补货选型] --> B{核心行业场景与结算触发方式?}
    B -->|医院高值医用耗材 / 骨科植入物 / 实验室高价试剂寄售| C[Tecsys / Terso Solutions RFID Consignment<br/>UHF RFID 智能柜 3秒感知领用 + 绑定手术单 UDI]
    B -->|大型连锁商超收银台扫码实销结算 Scan-Based Trading| D[SPS Commerce / TrueCommerce EDI 852/861<br/>每日 POS 扫码实销自动转应付结算单]
    B -->|制造业与大宗工业品 / 快消品 VMI 协同| E{核心诉求是 ERP 物权财务闭环还是多级需求预测?}
    E -->|SAP S/4HANA 核心账本: 严控 Special Stock K 与 MRKO 自开票| F[SAP S/4HANA Consignment + Ariba SCC<br/>铺货表外隔离 + 201 K 领用秒转负债 + ERS 自结算]
    E -->|跨国多级供应链: AI 动态调整 Min-Max 水位防牛鞭效应| G[E2open / Kinaxis Collaborative VMI<br/>实时 DoS 周转天数预测 + 跨仓平衡调拨]
```

### 3.2 寄售铺货表外隔离、`Min-Max` 防塞货与 `RFID` 静默领用追缴控制面架构

```mermaid
flowchart LR
    subgraph Inbound["供应商 VMI 补货 (EDI 856 ASN)"]
        ASN["请求补货入寄售仓<br/>物权仍归供应商"]
    end

    subgraph ControlPlane["B2B 寄售物权与消耗结算控制面 (G1 / G2 / G3)"]
        G2["Gate 2: 动态 Min-Max 与 FEFO 锁<br/>拒收超 28天 DoS 塞货 + 180d 超期自动买断 (HTTP 403)"]
        G1["Gate 1: 物权转移与领用计价锁<br/>拦截铺货开票 + 锚定领用当日合同价 (HTTP 422)"]
        G3["Gate 3: RFID 差量与盘亏自动转结算锁<br/>实物<账面超 0.2% 自动触发 ERS 补结 (HTTP 451)"]
    end

    subgraph Settlement["ERS 免发票自结算 (SAP MRKO / EDI 861)"]
        ERS["买方系统自动生成自开票凭证<br/>100% 账实相符 · 零三单匹配争议"]
    end

    ASN --> G2 --> G1 --> G3 --> ERS
```

### 3.3 从“表外铺货入仓（`$0` 记账）”到“实际领用瞬间 `ERS` 自动结算”时序图

```mermaid
sequenceDiagram
    autonumber
    participant Vendor as 供应商 (Vendor VMI Agent)
    participant Gate as 寄售物权与 Min-Max 控制面
    participant Cabinet as 买方寄售库位 / RFID 智能柜
    participant ERP as 买方 SAP S/4HANA (Special Stock K & MRKO)

    Vendor->>Gate: 发送 EDI 856 ASN 补货 200 件 (当前在库 50 件，Max 上限 300 件)
    Gate->>ERP: Gate 2 校验通过 (250 <= 300 Max)，执行 MIGO 101 K 收货 (仅加表外数量，财务分录 = $0)
    Note over Cabinet,ERP: 12 天后：车间/手术室刷卡从寄售柜领走 15 件 (FEFO 最早批次)
    Cabinet->>Gate: 上报 UHF RFID 领用事件 (15 件，序列号 UDI 已记录)
    Gate->>ERP: Gate 1 触发 MIGO 201 K 领用过账：物权正式转移，按当日生效合同价 $180/件计提 $2,700 负债
    ERP-->>Vendor: 周期运行 MRKO ERS，自动签发 EDI 861 自开票结算单并付款 $2,700 (Mandate: vmi_cons_r679_optim_409)
```

---

## 四、📊 四平台横向选型决策矩阵（4-Platform Decision Matrix）

| 评估维度 | **SAP S/4HANA + Ariba SCC** | **E2open / Kinaxis VMI** | **SPS Commerce / TrueCommerce** | **Tecsys / Terso RFID** |
| :--- | :--- | :--- | :--- | :--- |
| **表外物权隔离与 `ERS` 自动自开票** | **原生内核级**（`Special Stock K` + `MRKO` 免发票结算行业黄金标准） | 需将确认的消耗量回传至底层 ERP 执行财务过账 | 原生支持零售 `Scan-Based Trading (SBT)` 日结/周结 | 实时抓取领用事件并直推医院 ERP（Workday/Lawson/SAP）生成计费单 |
| **动态 `Min-Max` 补货预测精度** | 支持基于 MRP 与 Ariba 预测协同的规则补货 | **行业最高**（多级需求感知 AI 自动消峰填谷） | 提供零售门店级 POS 动销补货建议 | 基于医院手术排期表（OR Schedule）自动提前备货 |
| **防静默漏扫（`Silent Consumption`）** | 依赖扫码枪/条码纪律与周期盘点 | 提供异常库存波动告警 | 依赖商超收银台防损与盘点对账 | **物理终极方案**（关门 3 秒自动通过 `RFID` 算出谁拿了哪件货） |
| **效期（`FEFO`）与超期自动买断/退仓** | 原生批次管理支持自动将超期 `K` 库存转为自有或退回 | 强效期预警与跨区域调拨引擎 | 支持零售退货与季节性清退 | 实时监控每盒植入物剩余效期，临期前 60 天自动提醒厂商调换 |
| **实施周期与成本（`official_list_price` 口径）** | 3–6 个月；Ariba SCC 按交易额/供应商数订阅 | 4–8 个月；企业级订阅约 `$150k–$500k+/年` | 4–8 周；按零售伙伴连接数约 `$500–$3,000/月` | 6–12 周；智能 RFID 柜硬件租赁/采购（约 `$3k–$8k/柜`）+ 云端 SaaS |

---

## 五、🧪 寄售盘亏追缴与营运资金优化测算及 7-Card 基准报告（7-Card Deck）

> **数据来源声明（Provenance & Anonymization）**：以下指标来自 `lab/webiq_commerce_demo.py` 中的确定性策略沙盒函数 `evaluate_b2b_vmi_consignment_consumption_billing_r679_policy`（`provenance="synthetic"`, `independently_reproduced=False`），模拟年寄售吞吐量 `$55M` 的医疗器械与工业制造供应链（季度因静默领用未结账盘亏、供应商季末超量塞货临期报废与手工对账争议损耗池 `$550,000`）。

| Card # | 卡片标题（Headline-as-Finding） | 核心量化指标与架构验证结论 |
| :---: | :--- | :--- |
| **Card 1** | **HANDS-ON · B2B VMI & CONSIGNMENT ERS** | 季度寄售漏扫盘亏、超量塞货报废与对账损耗池 **$550,000** → 启用 `ERS` 物权锁、`Min-Max` 门禁与 `RFID` 差量核销后降至 **$308,000**，每季净省 **$242,000（-44.0%）**。 |
| **Card 2** | **SCENARIO: HOSPITAL RFID & SAP 201-K ERS** | 拦截针对铺货单提前开出的 `$80,000` 违规发票，拒收超出 `28天 DoS` 上限的季末塞货 `ASN`，并通过 `RFID` 智能柜抓出 `18 件` 漏扫心脏耗材完成自动补结。 |
| **Card 3** | **WHAT I TESTED (FULL EVALUATION MATRIX)** | 覆盖 4 组确定性测试：`HTTP 422`（铺货入仓即违规提前开票或计价错配）、`HTTP 403`（突破 `Max_DoS` 塞货或跳过 `FEFO` 致临期）、`HTTP 451`（静默领用未结账盘亏超 `0.2%`）、`HTTP 409/200`。 |
| **Card 4** | **UNDER THE HOOD (ERS & SHRINKAGE FORMULA)** | 确定性算子：`Unbilled_Shrinkage = (Opening_K + FillUp_101K - Issue_201K - Return_KA) - Physical_RFID_Count`。 |
| **Card 5** | **ROBUSTNESS CHECK (PERTURBATION TEST)** | 当同一寄售 SKU 在月内经历 3 次阶梯调价且发生跨批次退料（`MIGO 202 K`）时，基于领用时间戳的价格锚定与 `ERS` 冲销准确率达 **100%**（波动 **0.0 pts**）。 |
| **Card 6** | **LATENCY (RFID CABINET TO SAP MRKO ERS)** | 智能寄售柜关门后完成 `UHF RFID` 全柜差量比对并生成 `SAP 201 K` 领用凭证的端到端 P95 延迟仅 **1.4 秒**。 |
| **Card 7** | **MY TAKE (GOOD FIT VS. NOT FOR)** | ✅ **适用**：高值医疗耗材、商超扫码代销（SBT）、汽车/电子制造 VMI 仓；⛔ **不适用**：无固定合作关系的纯一次性现货散单交易。 |

```chart
{
  "data": {
    "values": [
      { "scenario": "未治理基线 (漏扫幽灵盘亏 + 季末塞货报废 + 对账死锁)", "category": "季度寄售与 VMI 损耗 (USD)", "amount": 550000 },
      { "scenario": "启用 201K/ERS 物权锁 + Min-Max门禁 + RFID差量追缴", "category": "季度寄售与 VMI 损耗 (USD)", "amount": 308000 },
      { "scenario": "季度净挽回漏结货款与临期报废损失 (-44%)", "category": "季度净节省 (USD)", "amount": 242000 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "amount": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "B2B 寄售库存 ERS 物权锁、Min-Max 防塞货与 RFID 差量追缴每季净省 $242,000 (-44%)",
    "subtitle": "季度 B2B VMI 与寄售库存盘亏及呆滞损耗池 $550,000 下的确定性仿真对比 (synthetic)",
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

- [ ] **1. 铺货表外特殊库存隔离（`Special Stock K`）与严禁提前开票锁（`HTTP 422`）**：是否已确保铺货入仓（`Fill-Up`）仅更新表外数量而不入资产负债表，且仅在实际领用（`201 K` / `POS Scan`）瞬间按当日生效合同价触发 `ERS` 自开票结算？
- [ ] **2. 基于 `EDI 852` 动销速率的动态 `Min-Max` 拒收门禁（`HTTP 403`）**：是否已在接收供应商 `EDI 856 ASN` 时强制校验补货后总库存不超过最大周转天数上限（如 `Max_DoS <= 28天`），防止季末恶意塞货？
- [ ] **3. 强制先到期先领用（`FEFO`）与 `180 天` 超期自动买断/退仓时钟（`HTTP 403`）**：是否已在 WMS 中锁死按最早效期批次领用，并对满 180 天未动用的定制寄售品自动触发 `411 K` 买断或退回供应商？
- [ ] **4. `UHF RFID` 智能柜 / 每日账实恒等式巡检与静默领用自动补结（`HTTP 451`）**：是否每日比对 `账面应存寄售量 vs 实物盘点量`，一旦缺失超出 `0.2%` 免责带即自动冻结补货并转为 `ERS` 应结账单？
- [ ] **5. 物权转移前火灾/盗窃保管险（`Bailee Insurance`）与序列号追踪**：是否在主协议与系统中明确买方仓库保管期间的物理灭失赔偿责任及每件高值耗材的 `UDI` 序列号归属？
