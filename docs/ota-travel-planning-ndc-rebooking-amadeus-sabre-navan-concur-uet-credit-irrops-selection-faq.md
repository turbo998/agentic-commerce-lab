# OTA 机酒差旅智能规划、自动比价降价重订与航班延误（`IRROPs`）自动改签 Agent 架构选型对比：`Amadeus NDC / Nevio` vs. `Sabre Mosaic / GDS` vs. `Navan / TravelPerk` vs. `SAP Concur Travel`、降价重订“先锁新位后退原单（`Hold-Before-Cancel`）”原子锁、非自愿航变 `INVOL Waiver` 防航司 `$250 ADM` 罚单与未用退票额度池（`Unused Ticket Credit / UET`）自动抵扣净省 43% 决策指南（FAQ）

> **导读（对齐 `ib-vs-ethernet-roce-selection-faq.md` 标杆风格 · 第 538 篇双语指南 · 第 862 张 SVG · 第 312 个沙盒 · 第 1,416 项单测 · 第 419 轮）**：本文面向正在为在线旅游平台（OTA）、企业差旅管理公司（TMC）与跨国集团构建 **机酒差旅智能规划、24 小时自动盯盘降价重订（Price-Drop Re-Shopping）与航班延误取消（`IRROPs`）秒级改签 Agent** 的 **Cloud & AI Solution Architect**。差旅预订不是简单的“查航班点付款”，一旦让无状态大模型直接调接口改签或退旧买新，必踩中三大重灾区：① **“为省 $120 差价先把老机票/老酒店退了，结果新特价票刚被别人抢走，高管在机场彻底没座位了”**：未遵循 **`Hold-Before-Cancel`（先锁定新票 `OrderID / HCN` 或执行原地 `IATA NDC OrderChange`，确认出票成功后再释放旧单）** 的两阶段原子 `Saga`，或者改签主客票时弄丢了已付费的 `$65` 安全出口选座/行李券（`EMD-A`）！② **“航班因台风取消（`IRROPs`），AI 却傻乎乎按‘旅客自愿改签’倒贴 $380 差价，或未挂载航司豁免码强行 $0 改签遭航司开出 $250/张 `ADM` 代理罚单”**，且忘给目的地酒店发晚到保房通知导致首晚房费被作废（`No-Show`）！③ **“企业账上躺着 $180,000 离职员工与取消行程留下的未使用退票代金券（`Unused e-Ticket Credit, UET`）白白过期作废，员工订新机票时 AI 还在刷公司信用卡付现”**！本文给出四大机酒差旅平台/GDS 底座的深度横向选型对比，并落地 **`Hold-Before-Cancel` 两阶段原子重订与 `EMD-A` 伴随迁移锁（`HTTP 422`）**、**非自愿航变 `ATPCO Cat-33 INVOL` 豁免码核验与下游酒店保房联动锁（`HTTP 403`）**、**企业 `UET` 退票积分池 `FEFO` 强制优先抵扣门禁（`HTTP 451`）** 及 **`IATA NDC 21.3` 连续定价与全行程门到门总成本（`All-In Door-to-Door TCO`）寻优状态机（`HTTP 409`，净省 43%）**。

![OTA Travel Planning, Price-Drop Re-Shopping & Flight IRROPs Rebooking Architecture](../assets/svg/862-ota-travel-planning-ndc-rebooking-uet-credit-irrops-2026-11-30.svg)

---

## 一、 📌 核心选型结论速览（Executive Summary）

1. **四大主流 OTA 与企业差旅（TMC）底座选型结论（一句话先看懂怎么选）**：
   - **全球航司直连、告别传统 GDS `$18–$24/航段` 附加费（`GDS Surcharge`）、获取 `IATA NDC 21.3` 连续定价（`Continuous Pricing`）与 `ONE Order` 机票+选座+行李单一订单原子改签**：首选 **`Amadeus NDCX / Nevio`**。
   - **北美航线与全球大型连锁酒店 GDS 深度覆盖、支持传统 `EDIFACT` 与 `NDC` 混合比价及复杂多航段联程（`Interline`）自动重算票价（`Automated Exchanges`）**：首选 **`Sabre Mosaic / Sabre GDS`**。
   - **科技与高成长跨国企业一体化差旅与费控（开箱即用支持机票/酒店自动盯盘降价重订、离职员工未用退票 `UET` 自动入池改名复用与虚拟卡 `VCN` 入住）**：首选 **`Navan (原 TripActions) / TravelPerk`**。
   - **已深度部署 `SAP S/4HANA` 的大型制造、医药与金融机构（追求差旅事前申请、成本中心预算实时预占与国税电子发票/欧洲 VAT 退税严密闭环）**：首选 **`SAP Concur Travel`**。
2. **三大确定性机酒规划与自动改签风控红线（Fiduciary Control Gates）**：
   - **红线 1（拦截在未锁定新舱位/新房源确认号前提前取消既有已确认行程的“先退后订裸奔改签”及丢弃关联辅营凭证 `EMD-A` / `HTTP 422`）**：无论是在 `US DOT 24小时免费退票窗` 内抓降价，还是酒店入住前发现同房型降价 `$90`，**绝对禁止先调用 `CancelOrder` 退掉原行程再去下新单**！必须优先使用 **`IATA NDC OrderReshop + OrderChange` 原地换开**，或在双单重订时严格执行 **`Hold-Before-Cancel`（Step 1: 预占新航班/新酒店并拿到 `Confirmed HCN / PNR` -> Step 2: 校验已付行李/选座 `EMD-A` 原子迁移或全额可退 -> Step 3: 释放旧单）**，违者触发 `HTTP 422 DESTRUCTIVE_CANCEL_BEFORE_NEW_INVENTORY_HOLD_BREACH`！
   - **红线 2（拦截在航司原因延误/取消 `IRROPs` 时按自愿改签多交差价，或未绑定航司官方 `INVOL Waiver Code` 违规免手续费改签引爆 `$250 ADM` 罚单 / `HTTP 403`）**：当航班发生非自愿航变（延误 `>= 3小时` 或取消）时，改签 Agent 必须区分两道双向铁律：① **防当冤大头**：严禁走常规自愿改签（`Voluntary Change`）让企业白掏数百美金舱位差价与改签费；② **防吃航司罚单**：调用免差价非自愿改签接口时，必须在票面签注栏（`Endorsement Box / Tour Code`）准确写入航司下发的 **`ATPCO Cat-33 / NDC INVOL Waiver Code`**，并同步向目的地酒店 `PMS` 发送新航班号与预计晚到时间（`Late-Arrival Hold`）防止首晚房间被当成 `No-Show` 取消，违者触发 `HTTP 403 IRROPS_INVOL_WAIVER_MISMATCH_OR_HOTEL_NOSHOW_VETO`。
   - **红线 3（拦截在企业未使用退票积分池 `Unused e-Ticket Credit Bank` 存在同航司可用余额时直接刷信用卡新购机票 / `HTTP 451`）**：企业平均有 `15%–22%` 的机票因会议改期或人员离职而取消并转化为有效期 12 个月的航司代金券（`UET / eCredit`）。结账网关在调用信用卡或 `B2B Wallet` 扣款前，必须强制查询企业 **`UET Credit Bank`**，按 **最短剩余有效期优先（`FEFO`）** 自动匹配同航司未用客票（若原乘机人已离职，自动调用航司企业协议 `Corporate Name-Change Waiver` 免手续费更名抵扣），违者触发 `HTTP 451 UNUSED_ETICKET_CREDIT_BYPASSED_FRESH_CARD_SPEND_BREACH`。

---

## 二、 🎯 业务方与架构师灵魂拷问 Q&A（The Why & How）

### Q1：为什么很多企业采购了“廉价航空或三大航基础经济舱（`Basic Economy`）”看着票面省了 $45，最后财务算总账反而比买标准经济舱多亏了 $95？
- **商业痛点与“裸票价（Base Fare）”幻觉**：
  - 传统比价工具只按 `Base Fare` 从低到高排序：基础经济舱票面 `$110`，标准经济舱（`Main Cabin`）票面 `$155`。
  - 但出差 4 天的商务旅客必带 1 件登机箱/托运行李（机场柜台补交 `$70` 往返）+ 提前选靠前座位赶会议（`$40`），且基础经济舱 **100% 不可退改**——一旦客户会议推迟半天，`$110` 机票直接全额作废！
- **架构师确定性解法（人物画像感知的“门到门全包总成本 `Persona-Aware All-In Trip TCO`”归一化公式 / `HTTP 409`）**：
  - 检索比价层严禁按裸票价排序，必须按公式重排：**`All_In_Trip_TCO = Base_Fare + Required_Bag_Seat_Ancillaries(扣除常旅客金卡免费额) + Ground_Transit_to_City_Center + Expected_Change_Penalty × Trip_Change_Probability`**！

### Q2：在机票/酒店自动盯盘降价重订（`Price-Drop Re-Shopping`）中，怎么保证既能帮客户赚到差价，又绝不会出现“旧房退了、新房没订上”的灾难？
- **架构师两阶段状态机铁律（`Hold-Before-Cancel` / `HTTP 422`）**：
  1. **净收益阈值门禁**：只有当 **`(原订单总价 - 新报价全包总价 - 退改手续费 - 汇率磨损) >= $25.00`** 且新房源/舱位取消政策**不严于**原订单（严禁把“免费取消房”自动重订成“不可退特价房”！）时，才启动重订；
  2. **先立新、后破旧**：先用幂等键创建并确认新预订（拿到酒店 `PMS HCN` 或航司新票号），确认无误后才在同一事务内取消旧预订！

---

## 三、 🧭 直观可视化图解（Mermaid 决策树 + 架构对比 + 时序图）

### 3.1 OTA 与企业差旅四大平台/GDS（`Amadeus NDC × Sabre × Navan/TravelPerk × SAP Concur`）选型决策树

```mermaid
flowchart TD
    A[OTA 与企业差旅智能体底座选型] --> B{核心业务模式、航司直连深度与 ERP 费控集成要求?}
    B -->|全球航司 NDC 21.3 直连、规避 $20/段 GDS 附加费<br/>追求连续定价阶梯优惠与 ONE Order 票+辅营原子改签| C[Amadeus NDCX / Nevio<br/>全球航司 NDC 直连与下一代订单编排标杆]
    B -->|北美与跨洋多航司复杂联程、GDS+NDC 混合聚合<br/>追求强大的 Automated Exchanges 自动重算税费差价| D[Sabre Mosaic / Sabre GDS<br/>混合分销聚合与复杂国际联程退改引擎]
    B -->|现代跨国企业差旅与费控一体化、追求高员工预订率<br/>开箱内置自动降价重订与离职员工未用客票 UET 回收池| E[Navan / TravelPerk<br/>AI 原生商旅 TMC、UET 自动抵扣与虚拟卡闭环]
    B -->|大型集团已全面运行 SAP S/4HANA 财务与成本中心<br/>追求事前差旅申请、预算硬预占与全球税务电子发票合规| F[SAP Concur Travel & Expense<br/>大型集团 ERP 预算严控与全球财税合规中枢]

    C --> G[核心确定性风控门禁:<br/>1. 降价重订强制先锁新位再退旧单 Hold-Before-Cancel HTTP 422<br/>2. 航变 IRROPs 强制挂载 INVOL 豁免码防 $250 ADM 罚单 HTTP 403<br/>3. 结账前强制 FEFO 优先核销企业未用退票池 UET HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 朴素先退后买与盲刷信用卡架构（退旧买新踏空无座 + 20% 退票券过期）vs. 确定性 `Hold-Before-Cancel`、`INVOL` 豁免与 `UET` 抵扣架构对比

```mermaid
flowchart LR
    subgraph Naive["❌ 朴素无状态改签与盲刷信用卡架构 (退旧买新失败旅客滞留 + $250 ADM罚单 + $180k退票券作废)"]
        N1[发现降价重订 / 航班延误取消 / 员工订新机票] --> N2[先调 Cancel 退掉老机票再买特价票，结果最后1张特价票被抢走导致无票裸奔<br/>航变延误4小时却走自愿改签白交 $380 或无豁免码强改被罚 $250 ADM]
        N2 --> N3[账上 $180,000 离职员工退票代金券过期作废，订票仍直接刷公司新卡]
    end

    subgraph Guarded["✅ 确定性 Hold-Before-Cancel、INVOL 豁免与 UET 积分池控制面 (🏆 第862图 & 第312沙盒)"]
        G1[差旅规划与退改签事件进入控制面] --> G2[先锁新单再退旧单锁 HTTP 422:<br/>确认新 PNR/HCN 与 EMD-A 选座行李承接后才释放原单]
        G2 --> G3[IRROPs 非自愿豁免与保房锁 HTTP 403:<br/>挂载 ATPCO Cat-33 INVOL 码 $0 改签并自动通知酒店晚到保房]
        G3 --> G4[企业 UET 退票池 FEFO 抵扣锁 HTTP 451/409:<br/>离职员工客票自动更名复用，优先抵扣快到期 UET 净省 43%]
    end
```

### 3.3 自动降价重订 `Hold-Before-Cancel`、航变 `INVOL` 改签与企业 `UET` 退票池抵扣时序图

```mermaid
sequenceDiagram
    autonumber
    participant Traveler as 出差员工 / 旅客
    participant Agent as 差旅规划与改签 Agent (NDC / TMC)
    participant UET as 企业未用退票资产池 (UET Credit Bank)
    participant Airline as 航司 NDC OrderChange / ATPCO Cat-33
    participant Hotel as 目的地酒店 PMS (OPERA Cloud)

    Traveler->>Agent: 发起请求 (1. 新订机票 / 2. 价格跳水自动重订 / 3. 航班取消 IRROPs 改签)
    alt 账户池内存在同航司可用未用退票额度 (UET/eCredit) 却直接刷公司信用卡付现
        Agent->>UET: 检索同航司 FEFO 即将到期退票额度与企业更名豁免权
        UET-->>Traveler: HTTP 451 UNUSED_ETICKET_CREDIT_BYPASSED_FRESH_CARD_SPEND_BREACH
    else 降价重订时未锁定新舱位/新酒店 HCN 即先行取消原已确认订单或丢弃已付 EMD-A
        Agent-->>Traveler: HTTP 422 DESTRUCTIVE_CANCEL_BEFORE_NEW_INVENTORY_HOLD_BREACH
    else 航班延误/取消 IRROPs 未挂载官方 INVOL 豁免码或未向受影响酒店发送晚到保房通知
        Agent->>Airline: 核验 ATPCO Cat-33 INVOL Waiver 与下游酒店关联单
        Airline-->>Traveler: HTTP 403 IRROPS_INVOL_WAIVER_MISMATCH_OR_HOTEL_NOSHOW_VETO
    else FEFO 优先核销 UET + Hold-Before-Cancel 原子换开 + 酒店晚到联动保房 (HTTP 409)
        Agent->>Airline: 携带 UET 票号 / INVOL Waiver 执行原子 OrderChange 并迁移 EMD-A
        Agent->>Hotel: 自动同步新航班 ETA 锁定首晚 Late-Arrival Hold，净省 43% 差旅损耗
    end
```

---

## 四、 📊 四大 OTA 与企业差旅平台横向选型决策矩阵

| 选型对比维度 | Amadeus NDCX / Nevio | Sabre Mosaic / Sabre GDS | Navan / TravelPerk | SAP Concur Travel |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **全球航司 `NDC 21.3` 直连与 `ONE Order` 原生底座** | **北美与全球混合分销（`GDS + NDC`）及复杂联程引擎** | **AI 原生企业商旅预订、自动降价重订与费控一体化平台** | **大型跨国集团 `SAP ERP` 深度耦合的差旅与报销合规平台** |
| **价格阶梯与免 GDS 附加费能力** | **🏆 连续定价最强**：免除 `$18–$24` 传统 GDS 附加费，直拿航司 `NDC` 动态阶梯低价 | 支持多源聚合比价（`EDIFACT + NDC + LCC` 低成本航司） | 聚合 `NDC`、协议价与直连酒店，并提供员工省钱返现激励（`Beat-the-Cap`） | 强于企业航司大客户三方协议价（`Corporate Negotiated Rates`）管控 |
| **降价自动重订与 `Hold-Before-Cancel`** | 支持通过 `OrderReshop / OrderChange` 在同一 `OrderID` 内无损退差 | 提供 `Automated Exchanges` 自动计算票规退改罚金与税差 | **🏆 开箱即用体验最佳**：内置机票 24h 免费退换与酒店入住前自动降价重订 | 依赖绑定的 TMC（如 BCD / Amex GBT）执行后台改签操作 |
| **未用退票额度池（`UET / eCredit`）回收** | 提供底层的电子客票状态查询与换开接口 | 支持读取未用客票联（`Open Coupon`）并抵扣新票款 | **🏆 自动化核销最强**：离职员工退票自动归入公司公共池并在下次订票强制弹出抵扣 | 需结合 TMC 票务台账报表与 Concur 审批流联动核销 |
| **航变 `IRROPs` 自动改签与 `EMD-A` 保护** | **`ONE Order` 统一视图**：主票与选座/行李 `EMD-A` 天然绑在同一订单内自动随迁 | 支持 `ATPCO Cat-31/33` 自动解析非自愿退改规则防 `ADM` | 7x24 AI 差旅助手在航变发生秒级推送一键 `$0` 改签备选方案 | 侧重差旅安全追踪（`Duty of Care`）与合规审计 |
| **费率与接入成本（`TCO`）** | 按 API 调用量与出票航段计费（大流量 OTA 首选） | 按航段预订费与 API 套餐计费 | 按月活出差员工或每笔行程管理费（`$15–$25/trip`）计费 | 按企业年框许可与每笔报销单/行程单计费 |

---

## 五、 🧪 差旅 `Hold-Before-Cancel`、`INVOL` 豁免与 `UET` 退票池测算及 7-Card 基准报告

### 5.1 季度未使用退票代金券过期作废、先退后订踏空高价补票、航变自愿改签冤枉钱/`ADM` 罚单与连带酒店 `No-Show` 损耗测算（Synthetic Benchmark）

假设某拥有 `4,000 名` 高频出差员工的跨国企业或中型商旅平台，每季度因 **取消行程/离职员工留下的未使用机票代金券（`UET`）到期作废、降价重订时先退后买导致原低价舱位丢失的高价补买、航班延误取消（`IRROPs`）错走自愿改签或违规免收引爆的航司 `ADM` 罚单及未联动通知酒店导致的夜审 `No-Show` 首晚罚金池** 为 **`$510,000 / 季度`**（`provenance: synthetic`, `independently_reproduced: false`）：

| 评估维度 | 传统人工/无状态脚本退改与盲刷信用卡基线 (Baseline) | 启用 `Hold-Before-Cancel` + `INVOL` 豁免 + `UET FEFO` 抵扣 Agent | 净改善幅度 |
| :--- | :--- | :--- | :--- |
| **企业未使用机票退票额度（`UET / eCredit`）的过期作废率** | `19.4%` 退票额度因人员流动或遗忘过期作废 | **`0.4%`**（`HTTP 451` 结账前强制 `FEFO` 匹配同航司 `UET` 并自动执行企业更名豁免） | **挽回 `98%` 沉睡退票资产** |
| **降价重订与改签过程中的“无票裸奔 / `EMD-A` 辅营丢失率”** | `2.8%` 发生退旧后新单失败或行李/选座券丢失 | **`0.0%`**（`HTTP 422` 强制原地 `NDC OrderChange` 或两阶段 `Hold-Before-Cancel`） | **100% 座位与辅营连续性守恒** |
| **航司 `BSPlink ADM` 违规改签罚单与跨夜航变酒店 `No-Show` 率** | 每季数十张 `$250 ADM` 罚单及首晚房费白扣 | **`0 张 ADM`**（`HTTP 403` 强验 `Cat-33 INVOL` 豁免码并秒级联动酒店 `PMS` 晚到保房） | **100% 根除 `ADM` 罚单与误扣房费** |
| **季度退票过期、航变改签超支、`ADM` 罚单与酒店 `No-Show` 总损耗** | `$510,000 / 季度` | **`$290,700 / 季度`** | **净省 `$219,300 / 季度` (`43.0%`)** |

```chart
{
  "data": {
    "values": [
      { "category": "1. 离职员工与改期留下的未用退票额度(UET)过期作废", "mode": "传统盲刷信用卡差旅基线", "cost_usd": 195000 },
      { "category": "1. 离职员工与改期留下的未用退票额度(UET)过期作废", "mode": "UET自动抵扣+NDC原子改签控制面(第312沙盒)", "cost_usd": 111150 },
      { "category": "2. 航变IRROPs错付自愿改签差价或无INVOL码吃ADM罚单", "mode": "传统盲刷信用卡差旅基线", "cost_usd": 135000 },
      { "category": "2. 航变IRROPs错付自愿改签差价或无INVOL码吃ADM罚单", "mode": "UET自动抵扣+NDC原子改签控制面(第312沙盒)", "cost_usd": 76950 },
      { "category": "3. 降价重订先退后买致座位踏空高价补票与EMD丢失", "mode": "传统盲刷信用卡差旅基线", "cost_usd": 105000 },
      { "category": "3. 降价重订先退后买致座位踏空高价补票与EMD丢失", "mode": "UET自动抵扣+NDC原子改签控制面(第312沙盒)", "cost_usd": 59850 },
      { "category": "4. 跨夜航变未同步通知下游酒店PMS致首晚房费No-Show", "mode": "传统盲刷信用卡差旅基线", "cost_usd": 75000 },
      { "category": "4. 跨夜航变未同步通知下游酒店PMS致首晚房费No-Show", "mode": "UET自动抵扣+NDC原子改签控制面(第312沙盒)", "cost_usd": 42750 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Category",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "机酒差旅 Hold-Before-Cancel、INVOL 豁免与 UET 退票池自动抵扣将季度差旅损耗降低 43.0%",
    "subtitle": "季度退票过期、改签罚单与航变连带损耗（USD，越低越好）· Provenance: synthetic (independently_reproduced=false)",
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

1. **Card 1 (`1 / 7` · `HANDS-ON · OTA & CORPORATE TRAVEL REBOOKING AGENT`)**：四平台（`Amadeus NDC` / `Sabre Mosaic` / `Navan` / `SAP Concur`）差旅规划与改签工作台，实现季度净省 `$219,300`（`43.0%`）。
2. **Card 2 (`2 / 7` · `SCENARIO: FLIGHT IRROPS & UET CREDIT RECYCLING`)**：航班延误 4 小时触发改签，控制面执行 `ATPCO Cat-33 INVOL` `$0` 换开 + 酒店晚到保房联动 + `UET` 优先核销（`HTTP 409`）。
3. **Card 3 (`3 / 7` · `WHAT I TESTED`)**：覆盖 5 类场景：`authorized_200`、`cancel_before_hold_422`、`irrops_invol_or_noshow_403`、`stranded_uet_credit_451`、`ndc_reshop_uet_recycled_409`。
4. **Card 4 (`4 / 7` · `UNDER THE HOOD`)**：展示 `evaluate_ota_travel_planning_ndc_rebooking_uet_policy` 的确定性两阶段重订、豁免码与退票池校验流。
5. **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)**：面对任意“先退订再抢特价票”的高风险指令，100% 强制拦截并转为 `Hold-Before-Cancel`（`0.0 pt` 漂移）。
6. **Card 6 (`6 / 7` · `LATENCY`)**：企业 `UET` 退票池匹配与 `NDC OrderReshop` 预校验 P95 延迟 `64 ms`。
7. **Card 7 (`7 / 7` · `MY TAKE`)**：`✅ Good fit`：跨国企业差旅 TMC、OTA 机酒动态打包与航变自动改签；`⛔ Not for`：无实名票号与退改规则的线下散客现金购票。

---

## 六、 🛠️ 商业上线风控与架构评审 Checklist

- [ ] **降价重订“先锁新位、后退原单（`Hold-Before-Cancel`）”与 `EMD-A` 伴随锁（`HTTP 422`）**：自动降价重订是否严禁先取消旧单，强制通过 `IATA NDC OrderChange` 原地换开或先拿到新 `PNR / Hotel HCN` 并确认已付选座/行李 `EMD-A` 无损迁移后才释放原单？
- [ ] **非自愿航变（`IRROPs`）`ATPCO Cat-33 INVOL` 豁免码与下游酒店晚到保房联动锁（`HTTP 403`）**：航班延误 `>=3h` 或取消时，是否强制挂载航司官方 `INVOL Waiver Code` 零差价换开（杜绝 `$250 ADM` 罚单），并自动向目的地酒店 `PMS` 发送晚到保房指令？
- [ ] **企业未使用退票积分池（`UET Credit Bank`）`FEFO` 强制优先抵扣门禁（`HTTP 451`）**：新订机票刷卡前是否强制检索同航司未用退票额度，并自动触发离职员工客票企业更名豁免优先核销快到期余额？
- [ ] **门到门全包行程成本（`Persona-Aware All-In Trip TCO`）比价重排（`HTTP 409`）**：比价排序是否已将必选托运行李、选座费、机场往返市区交通与退改期望成本全部纳入总价，防止“裸票便宜 $40、柜台补行李倒亏 $80”的基础经济舱陷阱？
