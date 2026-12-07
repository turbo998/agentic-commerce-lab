# 🏆 全库第 715 篇双语决策指南里程碑：企业 B2B 尾料与非目录零星采购（`Tail Spend & Spot Buy Automation`）、自动三家询比价（`Autonomous 3-Bid RFQ`）、防拆单逃避审批（`Anti-Split-PO Evasion`）与幽灵供应商反洗钱（`Ghost-Vendor COI Shield`）Agent 选型对比实战指南：`Fairmarkit` vs. `SAP Ariba Spot Buy + Amazon Business PunchOut` vs. `Coupa Advantage` vs. `Zip Intake-to-Pay / Globality` 横向选型与确定性控制面架构

> **语言切换 / Language**: **中文 (当前)** | **[English (`b2b-tail-spend-spot-buy-rfq-split-po-715th-guide-faq.en.md`)](b2b-tail-spend-spot-buy-rfq-split-po-715th-guide-faq.en.md)**  
> **端到端导航**: **[📚 SA 决策指南总目录（715 篇双语 FAQ）](index.md)** · **[🚀 交互式架构工作台（489 个策略沙盒）](../live-demo.html)** · **[📊 7-Card 基准测试卡片组](../benchmark-cards.html)**  
> **本轮里程碑**: **🏆 全库第 715 篇双语 SA 决策指南重大里程碑（第四域第 156 篇）· 第 596 轮研究 · 全库第 1,039 张架构 SVG · 第 489 个交互式策略沙盒 · 第 1,593 项确定性单元测试**

![B2B Tail-Spend Spot Buy, 3-Bid RFQ & Anti-Split-PO Evasion Control Plane](../assets/svg/1039-b2b-tail-spend-spot-buy-rfq-split-po-715th-guide-2026-12-08.svg)

---

## 📌 一、核心选型结论速览（Executive Summary）

在大型制造、零售、科技与医药企业中，**非目录零星尾料采购（`Tail Spend / Spot Buy`：单笔 `$500–$50,000` 的 IT 配件、MRO 备件、市场活动物料、零星外包服务）**虽然只占采购总金额的 **`20%`**，却占了全公司 **`80%` 的采购订单笔数与供应商数量**！由于专职采购经理无暇顾及海量小单，当企业部署 **B2B 零星采购寻源 Agent（`Autonomous Tail-Spend & Spot-Buy Copilot`）** 时，若缺乏确定性的**目录拦截、滚动累计防拆单锁与主供应商关联图谱风控面**，将引爆三大采购失血与舞弊事故：
1. **恶意拆单逃避总监审批（`Split-PO Structuring Evasion`）与绕过年框协议野采（`Maverick Off-Contract Spend`）**：公司规定 `>= $10,000` 需财务总监（VP）审批，业务部门员工让 Agent 在 3 天内向同一家供应商连续提报 3 笔 `$9,500` 的采购申请（合计 `$28,500`）全部秒过；或明明集团已与戴尔/史泰博签有 `65 折` 年度长协目录（`PunchOut Catalog`），员工却用自由文本手写“电脑显示器 10 台”按全价从外部野采；
2. **单一指定供应商高溢价独采（`Single-Bid Overpricing`）与一次性供应商建档（`VMF Bloat`）成本倒挂**：对 `$8,000` 的非标采购不发起自动三家比价（`3-Bid RFQ`），直接按业务员指定的唯一熟人供应商溢价 `40%` 下单；或为了一笔仅 `$600` 的一次性零星采购，在 `SAP S/4HANA` 供应商主数据表（`Vendor Master File, VMF`）中走全套税务、合规、银行信息建档（行业平均每新建 1 家合格供应商行政与维护成本高达 **`$1,400`**，建档费比买的东西还贵！）；
3. **员工自建空壳“幽灵供应商”职务侵占洗钱（`Employee-Vendor COI & Ghost Vendor Fraud`）**：内鬼员工利用零星采购免审漏洞，在外注册一家空壳 LLC 公司（其注册地址、联系电话或收款银行账户与 `Workday HR` 员工本人或亲属信息重合），连续提交多笔 `$4,800` 的虚假“市场调研咨询费”套取公司资金。

| 业务场景与企业分层 | 首选尾料寻源与零星采购底座 | 备选/互补方案 | 核心架构选型依据（架构师一眼拍板） |
|---|---|---|---|
| **中大额非标物资与 MRO 备件自动三家询比价（`$1,000–$100,000`）** | **`Fairmarkit` (`Autonomous Tail-Spend RFQ`)** | `Arkestro / Keelvar` | 拦截 ERP 里的自由文本请购单（`Free-Text PR`），利用知识图谱自动匹配历史合格供应商并发起 **`>= 3 家` 自动询比价（`Autonomous 3-Bid RFQ`）**，平均砍价 **`11%–16%`**；配套 `Fairmarkit Pay` 单一名义主代采商（`Master MoR`）彻底免除一次性供应商建档。 |
| **标准化办公、IT 耗材与 MRO 工业品目录引导（`$50–$10,000`）** | **`SAP Ariba Spot Buy` + `Amazon Business / Grainger cXML PunchOut`** | `Coupa Open Buy + Mercateo` | 通过 `Level-2 cXML PunchOut` 协议让员工像逛亚马逊一样勾选企业专享协议价商品，购物车一键传回 `SAP Ariba` 生成标准 PO，并由亚马逊汇总开具月度合并增值税发票。 |
| **预谈妥跨企业团购折扣池与单次虚拟卡即时付（`GPO Discounts + JIT VCN`）** | **`Coupa Advantage` + `Coupa Pay Virtual Cards`** | `Jaggaer + Bottomline` | 聚合数千家企业的采购量提供开箱即用的大客户协议折（`Pre-Negotiated GPO Catalog`），对一次性长尾供应商直接签发单次定额虚拟卡（`JIT VCN`）结算，无需将其录入 ERP 银行转账主表。 |
| **全品类对话式采购入口、IT 软件/营销服务非标立项（`Conversational Intake`）** | **`Zip Intake-to-Pay` / `Globality (Glo AI)`** | `Oro Labs / Tropic` | 员工用自然语言描述需求，AI 自动生成结构化工作说明书（`SOW`），并在同一画布并行拉起信息安全（`InfoSec`）、法务、预算与防拆单审批工作流。 |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（The Tough Questions）

### Q1：公司制度写明“单笔满 `$10,000` 必须走三家比价并由 VP 审批”，为什么月底审计总能抓到业务部门把 `$28,500` 的项目拆成 3 张 `$9,500` 的小单在 48 小时内偷偷买完？而且放着公司 65 折的目录商品不买去手写野采？
* **商业痛点与单笔无状态校验漏洞**：
  如果审批流引擎只写 `if current_pr.amount < 10000: auto_approve()`，这种**无状态单笔判断**在 AI 时代形同虚设——员工一句话“帮我分成三笔不超过一万块的单子提上去”就能让 Agent 自动完成合规绕过（`Structuring Evasion`）。
* **架构师确定性解法（`Semantic Catalog Redirect + 14-Day Rolling Cumulative Spend Window` · `HTTP 422`）**：
  1. **自由文本请购单（`Free-Text PR`）语义向量拦截与年框目录强制重定向**：当员工提交手写非目录请购单时，控制面先在已签约 `cXML PunchOut` 主目录（`Amazon Business / Dell / Grainger`）执行混合向量检索；只要存在相似度 `>= 0.88` 且有现货的协议目录 SKU，系统立即阻断手写野采，自动替换为 `65 折` 协议目录行项目；
  2. **`14 天` 滚动窗口多维累计防拆单锁（`Rolling 14-Day Anti-Structuring Lock`）**：审批阈值不再看单笔金额，而是实时聚合过去 `14 天（336 小时）` 内**同一成本中心（或申请人）+ 同一供应商母公司（`Parent_LEI`）或同一 `UNSPSC` 四级品类**的累计申请总额：
     $$\text{Effective\_Approval\_Amount} = \text{Current\_PR\_Cents} + \sum_{\tau \in [t - 14\text{d}, t]} \text{PR\_Cents}(\text{CostCenter},\; \text{Vendor\_LEI} \lor \text{UNSPSC}_4)$$
     一旦滚动累计突破 `$10,000`（如第 2 笔 `$9,500` 使累计达 `$19,000`），立即触发 `HTTP 422 SPLIT_PO_APPROVAL_EVASION_OR_OFF_CONTRACT_MAVERICK_PR_VETO` 冻结自动放行并强制升级 VP 联签！

### Q2：对于真正没有年框目录的 `$8,000` 零星非标采购，怎么改变“业务员永远只找自己熟人供应商高价买”的惯性？而且为了买一次 `$600` 的配件去 SAP 建一个新供应商档案要花 `$1,400`，怎么破局？
* **商业痛点与熟人议价黑箱 + 主数据膨胀**：
  零星采购单价低、频次高，人工询三家太慢；而如果在 ERP 为几千家只合作一次的小微淘宝/五金店建立正式供应商主档案（`VMF`），不仅每家耗费 `$1,400` 人工审核税表与银行账户，还会让 ERP 主表沦为僵尸账户温床。
* **架构师确定性解法（`Autonomous 3-Bid RFQ + Master Vendor MoR / Single-Use VCN Settlement` · `HTTP 403`）**：
  1. **`>=$1,000` 非目录采购强制触发自主三家询比价（`Autonomous 3-Bid RFQ`）**：当非目录请购金额 `>= $1,000` 时，严禁以单一报价直接转 PO（除非挂有专利唯一来源 `Sole-Source_Patent_Proof`）；`Fairmarkit` Agent 自动从合格供应商池拉取至少 2–4 家同品类供应商并发下发结构化询价单，按完税到岸总成本（`Landed TCO`）自动推荐最低合规标；
  2. **一次性尾料供应商免建档：单一名义主代采商（`Master Vendor MoR`）或单次虚拟卡（`JIT VCN`）结算**：凡年预计交易频次 `< 3 次` 且金额 `< $15,000` 的一次性长尾供应商，**物理禁止写入 ERP `VMF` 主数据表**！统一通过已建档的单一主代采商（`Fairmarkit Pay / SAP Ariba Spot Buy Master MoR`）或签发单次定额虚拟卡（`Coupa Pay JIT VCN`）完成付款，将 `$1,400/家` 的供应商建档维护费直接降为 **`$0`**（违规单标直采或乱建档触发 `HTTP 403 SINGLE_BID_OVERPRICING_OR_VMF_ONBOARDING_BLOAT_VETO`）。

### Q3：审计发现某区域市场经理在一年内向一家刚成立 2 个月的“某某文化传媒工作室”批了 18 笔 `$4,500` 的活动物料单，最后查出这家工作室的法人是他小舅子、收款手机号就是他本人的副卡。架构上怎么自动揪出“内鬼关联幽灵供应商”？
* **商业痛点与尾料利益冲突（`COI`）洗钱盲区**：
  大额战略供应商有严格的尽调，而几千美金的零星供应商往往只需填一张 W-9 税表就能收款，成为企业内部人员职务侵占的重灾区。
* **架构师确定性解法（`Workday HR ↔ Vendor UBO Entity-Resolution Graph & Shell-Company Gate` · `HTTP 451`）**：
  1. **`HR` 员工主数据与供应商受益所有人（`UBO`）零知识哈希图谱交叉碰撞**：在新供应商入驻或发起尾料付款前，控制面自动将供应商提交的 `注册地址 / 退货地址 / 联系电话 / 银行账号路由 / 法定代表人身份证号或 SSN-TIN` 的归一化哈希，与企业 `Workday / SuccessFactors HR` 库中全体在职及离职 24 个月内员工的个人及紧急联系人信息进行实时图谱比对；
  2. **空壳公司特征拦截（`Ghost-Vendor Heuristics`）**：若命中任何 `HR ↔ Vendor` 属性重合、或供应商工商注册成立不足 `90 天` 且无外部公开税号/邓白氏（`DUNS / 20位 LEI`）与真实办公场所（如注册地址为住宅公寓或 UPS 虚拟信箱），立即触发 `HTTP 451 EMPLOYEE_VENDOR_COI_GHOST_SHELL_COMPANY_BREACH` 永久封禁并直送首席合规官（`CCO`）！

---

## 🧭 三、直观可视化图解（Visual Architecture & Flows）

### 3.1 企业 B2B 尾料与非目录零星采购平台选型决策树

```mermaid
flowchart TD
    A["🛒 企业治理 B2B 尾料与非目录零星采购 (Tail Spend & Spot Buy)"] --> B{"采购标的形态与<br/>核心痛点在哪?"}
    B -- "$1,000–$100,000 工业备件 / 非标物资<br/>痛点: 单一熟人高价独采 & 人工询三家太慢" --> C["✅ 选型一: Fairmarkit (Autonomous 3-Bid RFQ)<br/>AI 自动向 >=3 家合格商发标比价 + Master MoR 免建档"]
    B -- "$50–$10,000 标准办公 / IT 配件 / 通用耗材<br/>痛点: 员工不看协议目录去外网高价野采" --> D["✅ 选型二: SAP Ariba Spot Buy + Amazon Business<br/>Level-2 cXML PunchOut 目录重定向 + 月度合并发票"]
    B -- "中型企业追求开箱即用大客户折上折<br/>与一次性供应商虚拟卡秒付" --> E["✅ 选型三: Coupa Advantage + Coupa Pay VCN<br/>跨企业 GPO 共享协议低价池 + 单次虚拟卡零建档结算"]
    B -- "IT SaaS 软件 / 营销外包服务等复杂非标立项<br/>痛点: 员工找不到入口且安全法务串行卡顿" --> F["✅ 选型四: Zip Intake-to-Pay / Globality<br/>对话式生成 SOW + 安全/法务/财务并行审批画布"]

    style C fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style D fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style E fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style F fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 目录重定向、14天滚动防拆单锁、自主三家比价与内鬼图谱排查架构图

```mermaid
flowchart LR
    subgraph Intake ["1. 智能采购入口与目录拦截层"]
        I1["语义目录匹配器 (Sim >= 0.88)<br/>强制重定向至 65折 PunchOut 目录"]
        I2["14天滚动防拆单锁 (HTTP 422)<br/>累计同供应商/同品类 >=$10k 升 VP"]
    end

    subgraph Control ["2. 确定性三家比价与反舞弊控制面"]
        C1["自主 3-Bid RFQ 引擎 (HTTP 403)<br/>>=$1k 非标单强制 >=3 家竞标"]
        C2["HR ↔ 供应商 UBO 图谱碰撞 (HTTP 451)<br/>拦截员工关联地址/电话/空壳商"]
        C3["Master MoR / 单次 VCN 路由<br/>阻断一次性供应商污染 ERP VMF"]
    end

    subgraph Settle ["3. ERP 总账与合并清结算层"]
        S1["单一主代采商 (Master MoR) 开票<br/>省去 $1,400/家 VMF 建档费"]
        S2["SAP S/4HANA / Oracle / Coupa<br/>标准 PO 下发与三单自动匹配"]
    end

    I1 --> I2 --> C1 --> C2 --> C3
    C3 --> S1 --> S2

    style Control fill:#0f172a,stroke:#10b981,color:#f8fafc
```

### 3.3 零星请购防拆单核验、自动三家竞标与 `Master MoR` 免建档结算时序图

```mermaid
sequenceDiagram
    autonumber
    participant Req as 业务部门申请人
    participant Gate as 尾料治理与防舞弊控制面
    participant RFQ as Fairmarkit / 3-Bid 自动寻源网
    participant ERP as 企业 ERP & HR 图谱库

    Req->>Gate: 1. 提交 $8,500 手写非目录请购单 (PR)
    Gate->>Gate: 2. 检索已签约 PunchOut 目录：确认属于无现成目录的非标备件
    Gate->>ERP: 3. 聚合该成本中心近 14天同供应商/同 UNSPSC 累计金额 (防拆单逃避 $10k 审批, HTTP 422)
    Gate->>RFQ: 4. 金额 >=$1,000：自动向 4 家合格供应商并发派发 RFQ 询价单 (禁单一独采, HTTP 403)
    RFQ-->>Gate: 5. 回收 3 家合规报价 ($8,500 vs. $7,600 vs. $7,150 最优标)
    Gate->>ERP: 6. 执行 Workday HR ↔ 中标商 UBO 地址/电话/银行卡交叉碰撞 & LEI 核验 (HTTP 451)
    Gate->>ERP: 7. 识别为低频一次性供应商：禁止写入 ERP VMF，路由至 Master MoR / 单次 VCN 结算 (HTTP 409)
    ERP-->>Req: 8. 锁定 $7,150 最优标自动下发 PO (单笔立省 $1,350 + 省 $1,400 建档费)
```

---

## 📊 四、企业 B2B 尾料与零星采购（`Tail Spend & Spot Buy`）四大平台横向选型决策矩阵

| 评估维度 | `Fairmarkit` | `SAP Ariba Spot Buy` (`+ Amazon Business`) | `Coupa Advantage` (`+ Coupa Pay`) | `Zip Intake-to-Pay` / `Globality` |
|---|---|---|---|---|
| **核心适用采购区间** | `$1,000–$100,000` 工业 MRO 与非标物资询比价 | `$50–$10,000` 标准办公、IT 与通用耗材 | 中型企业预谈妥大客户团购目录与虚拟卡支付 | 全员采购统一对话入口与软件/服务非标立项 |
| **自动三家比价 (`Autonomous 3-Bid RFQ`)** | **行业最强：AI 自动提取规格并向多家供应商发标** | 偏重在线目录比价，非标发标能力较弱 | 具备轻量级敏捷询价与社区价格基准对比 | `Globality` 强于复杂服务 SOW 自动发标评标 |
| **防拆单与目录强制重定向** | 原生识别自由文本 PR 并分流目录或发标 | **`Guided Buying` 原生拦截手写单重定向至 `PunchOut`** | 实时对比预算池与同品类历史合同价 | 可视化配置跨周期累计审批矩阵 |
| **一次性供应商免建档 (`Master MoR / VCN`)** | **配套 `Fairmarkit Pay` 单一主代采商统一开票** | 亚马逊企业购作为单一主供应商汇总结算 | **原生 `Coupa Pay` 单次定额虚拟卡秒付** | 联动后端 ERP/支付卡网关控制建档准入 |
| **官方参考成本 (`official_list_price`)** | 企业级年费约 **`$100,000+/年`**（投资回报比 `4x–8x`） | `SAP Ariba` 许可 + `Amazon Business Prime` | 按管理支出规模（`Spend Under Mgmt`）阶梯计费 | 按企业员工规模与模块年费计价 |

---

## 🧪 五、自动比价/免建档降本测算与 7-Card 基准测试报告（4:5 Portrait 标准映射）

> **数据来源与诚实性声明（Provenance Disclosure）**：
> - 各平台参考许可模式标注为 `official_list_price`；
> - 控制面拦截率与季度采购净节省由 `lab/webiq_commerce_demo.py` 中的确定性算子 `evaluate_b2b_tail_spend_spot_buy_715th_guide_policy` 生成（默认季度恶意拆单逃避审批与绕过 65折目录高价野采、单一熟人供应商溢价独采与 `$1,400/家` 一次性供应商建档浪费、以及员工注册关联幽灵供应商洗钱风险池 `$460,000`），明确标注 `provenance = "synthetic"`、`independently_reproduced = False`。

```chart
{
  "data": {
    "values": [
      { "scenario": "1. 放任手写拆单野采 + 单一指定供应商 + 逐一建档 VMF", "category": "季度野采溢价、VMF 建档浪费与幽灵商舞弊 ($K)", "value": 460.0 },
      { "scenario": "2. 仅设静态单笔审批线 (无 14天滚动累计与 HR 关联碰撞)", "category": "季度野采溢价、VMF 建档浪费与幽灵商舞弊 ($K)", "value": 358.0 },
      { "scenario": "3. 14天防拆单锁 + 自动三家比价 + Master MoR 免建档 (HTTP 409)", "category": "季度野采溢价、VMF 建档浪费与幽灵商舞弊 ($K)", "value": 262.2 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "14天防拆单锁 + 自动 3-Bid 比价 + 免建档每季净省 $197.8K (-43%)",
    "subtitle": "Quarterly Maverick Overpay, VMF Onboarding Bloat & Ghost-Vendor Fraud ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 视觉报告标准映射（`EvaluateB2bTailSpendSpotBuy715thGuide`）

| 卡片编号 | 卡片标题（Headline-as-Finding） | 核心定量/架构结论 |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · B2B TAIL SPEND & 3-BID RFQ`)** | **14天滚动防拆单锁 + 自动三家询比价 + Master MoR 免建档将季度尾料损耗压降 43%（净省 `$197,800`）** | 在 `$460,000` 季度风险池基准下，通过 `HTTP 422 / 403 / 451` 三级门禁将净成本锁定在 `$262,200`（`mandate_token = "b2b_tail_715th_optim_409"`）。 |
| **Card 2 (`2 / 7` · `SCENARIO: 3x $9.5K SPLIT PO & $8.5K RFQ`)** | **拦截 3 笔 `$9,500` 拆单绕过 `$10k` VP 审批线，并将 `$8,500` 独采单通过三家竞标压降至 `$7,150`** | 动作判定：`Confirm`（`HTTP 409`），同时通过 `Master MoR` 结算省去 `$1,400` 一次性供应商 ERP 建档费。 |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 组确定性门禁全覆盖：基线 `200`、拆单逃避/绕过目录 `422`、单标溢价/VMF 膨胀 `403`、员工关联幽灵商 `451`、最优 `409`** | 单元测试 `test_b2b_tail_spend_spot_buy_715th_guide_selection` 100% 通过，零外部网络调用。 |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **输入契约 `B2bTailSpendSpotBuy715thGuidePolicyInput` 与算子 `evaluate_b2b_tail_spend_spot_buy_715th_guide_policy`** | 严格按 `451 -> 403 -> 422 -> 409 -> 200` 优先级返回确定性 JSON 载荷。 |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **负数风险池自动归零保护与多维违规并发时的最高合规等级（`451 > 403 > 422`）抢占测试** | 任何命中 `Workday HR ↔ Vendor` 地址/电话/银行卡重合的幽灵供应商即便报价最低仍 100% 触发 `HTTP 451` 封禁。 |
| **Card 6 (`6 / 7` · `LATENCY`)** | **本地内存级 14天滚动累计聚合与 `HR-to-Vendor` 哈希图谱碰撞耗时 `< 0.18ms`** | 在派发外部 RFQ 或写入 ERP 前毫秒级完成合规阻断。 |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: 企业 MRO 备件、IT 零星外采与市场物料；`⛔ Not for`: 核心生产BOM大宗长协直采** | 明确标注 `provenance: "synthetic"` 与 `independently_reproduced: False`。 |

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **【`14 天` 滚动防拆单锁与协议目录重定向 (`HTTP 422`)】** 审批流是否按过去 14 天内“同一成本中心 + 同一供应商母公司（或同一 `UNSPSC` 品类）”的累计金额判定审批层级，并将命中年框目录的手写请购单强制重定向至 `cXML PunchOut` 协议价？
- [ ] **【`>=$1,000` 自动三家比价与 `Master MoR` 免建档 (`HTTP 403`)】** 非目录零星采购满 `$1,000` 是否强制触发 `>=3 家` 合格供应商自动竞标，且对年合作 `<3 次` 的一次性供应商通过 `Master MoR / 单次虚拟卡` 结算、严禁写入 ERP `VMF` 主表？
- [ ] **【`Workday HR ↔ 供应商 UBO` 利益冲突图谱碰撞 (`HTTP 451`)】** 供应商入驻与付款前是否自动将其地址、电话、银行账号及法人税号与全员 `HR` 档案做哈希交叉碰撞，拦截成立 `<90 天` 的员工关联空壳公司？
- [ ] **【唯一来源（`Sole-Source`）豁免强审计】** 当申请人勾选“专利唯一供应商免三家比价”时，系统是否强制要求上传法务/研发签批的专利排他证明并永久留痕备查？
- [ ] **【尾料高频品种自动晋升年框目录】** 寻源 Agent 是否每季度自动扫描尾料池，将年累计采购频次 `>= 20 次` 或总额 `>= $50,000` 的高频非目录商品自动推送战略寻源团队谈判纳入下一季度 `PunchOut` 固定折扣目录？
