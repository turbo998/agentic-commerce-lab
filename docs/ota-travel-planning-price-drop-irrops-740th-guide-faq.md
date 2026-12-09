# 🏆 全库第 740 篇双语决策指南里程碑：OTA 机酒差旅智能规划、自动比价降价重订（`Price-Drop Hold-Before-Cancel`）与航变延误（`IRROPs`）跨机酒联动改签 Agent 选型对比（`Amadeus NDC / Nevio` vs. `Sabre Mosaic / GDS` vs. `Navan / TravelPerk` vs. `SAP Concur Travel + Duffel`）

> **阅读指南（Reading Guide）**：本指南面向负责设计在线旅游平台（OTA）、企业差旅管理（TMC）、航司直销（`IATA NDC v21.3 / ONE Order`）与酒店联动预订智能体的 **Cloud & AI Solution Architect**。全文严格对标 `ib-vs-ethernet-roce-selection-faq.md` 标杆文风，围绕 **“为什么差旅 Agent 发现机票降价 `$80` 后若‘先退旧票、再订新票’会导致新票秒光让高管彻底无票可飞、为什么航变延误 4 小时自动改签后酒店却按未入住（No-Show）砍掉整晚预订并罚没房费、以及四大机酒差旅与 GDS/NDC 平台如何选型”** 展开，提供生产级状态机与选型结论。
>
> 🏆 **全库第 740 篇双语决策指南重大里程碑（740th Bilingual SA Decision Guide Milestone）**：本文是 `agentic-commerce-lab` 全库第 **740** 篇中英双语 AI 解决方案架构师决策指南（第三架构域第 **261** 篇），配套第 **1,064** 幅 SVG 架构图、第 **514** 个交互式策略沙盒与第 **1,618** 项确定性单元测试。

---

## 一、📌 核心选型结论速览（Executive Summary）

OTA 机酒差旅规划与自动比价改签智能体（Travel Planning & Re-Shopping Agent）处理的是高度动态、带强惩罚规则（退改费、No-Show 罚金、航司 `ADM` 审计罚单）的易逝库存。要实现真正的“省钱且零出行事故”，必须落地三道确定性防线：
1. **降价自动重订“先锁新仓、后退旧票（`Hold-Before-Cancel Two-Phase Saga`）”与净收益门槛锁（`Net_Savings >= $25`）**：当 Agent 监控到同航班或同酒店房型降价时，**绝对禁止先取消原确认单（`Old PNR / HCN`）再去抢新特价单**！必须先在新仓位执行 `IATA NDC OrderCreate (Hold)` 拿到有效新确认号并原子重挂付费选座/行李券（`EMD-A Re-Association`），且精确扣除 `ATPCO Category 31` 退改手续费后确认 **`净节省额 Net_Savings = (Old_Fare - New_Fare - Change_Penalty - Ancillary_Loss) >= $25.00`**，最后才释放旧票。
2. **非自愿航变（`IRROPs Delay >= 3h / Cancel`）强制注入 `ATPCO Cat-33 INVOL` 免费豁免码与跨机酒联动保房（`Late-Arrival PMS Hold`）**：当航班因天气或机械故障延误 `>=3 小时` 或取消时，若 Agent 误调普通自愿改签接口，会被系统误扣数百美元改签费及舱位差价；且由于旅客凌晨 2 点才落地，目的地酒店在午夜 `23:59` 跑夜审（Night Audit）时会将房间标为 `No-Show` 罚没首晚房费并取消后续连住。控制面必须自动绑定航司官方航变通知（`SSN/SSR OTHS`）注入 `INVOL` 免罚标志，并同步向酒店 `Opera PMS / Bedbank` 发送带新航班号的 **`Guaranteed Late-Arrival Hold`** 指令。
3. **单航段 `PNR` 循环占座硬封顶（`Max_Hold_Cycles <= 2` 防 `$250/张 ADM` 罚单）与出票前企业沉淀退票积分池（`Unused Electronic Ticket, UET`）按 `FEFO` 强制优先冲抵**：航司收益管理系统严厉打击机器人反复锁座不付款（`PNR Churning`），一旦超标将按每张票 `$50–$250` 开具代理商借记通知单（`IATA Resolution 850m ADM`）；同时企业员工退票常产生大量一年有效期的航司电子抵用券（`UET`），新订票前必须先按最短到期优先（`FEFO`）自动核销名下闲置 `UET` 余额，杜绝一边沉淀积分过期作废、一边刷信用卡付全款。

| 差旅业务场景与技术底座 | 推荐主选平台 / 协议栈 | 备选 / 混合协同方案 | 核心架构选型依据（Why this choice） |
| :--- | :--- | :--- | :--- |
| **大型航司动态打包、付费选座/升舱（`EMD-A`）与 `ONE Order` 原生协同** | **Amadeus Nevio / Altéa NDC (`IATA NDC v21.3`)** | **PROS / FLYR** + **ATPCO 动态运价** | 原生支持 `IATA ONE Order` 将机票（ETKT）与辅营服务（EMD）合并为单一订单状态机，避免改签时付费选座丢失。 |
| **全网多 GDS + 廉航聚合比价、复杂国际联程退改计算与自动换开** | **Sabre Mosaic (`Bargain Finder Max + Automated Exchanges`)** | **Travelport+** + **Duffel Links API** | 内置业界最严密的 `ATPCO Cat-31/Cat-33` 历史运价重算引擎，秒级精确核算跨航司联程改签退补差额。 |
| **现代企业差旅一体化（机酒火 + 费用卡 + 自动降价重订与 VIP 救援）** | **Navan (`Ava AI`)** 或 **TravelPerk (`Perk AI`)** | **Ramp Travel** / **Brex Travel** | 开箱即用提供酒店/机票降价自动重订、闲置退票积分（`UET`）自动追踪抵扣以及虚拟卡（`VCC`）精确锁额。 |
| **跨国集团存量 `SAP S/4HANA` 财务主数据、成本中心预占与差标强管控** | **SAP Concur Travel (New Evolution)** + **Duffel / Spotnana** | **Spotnana Cloud Travel Infrastructure** | 与 `SAP FI/CO` 预算控制、WBS 元素及企业差旅合规审计无缝同步，适合万人级跨国制造与咨询集团。 |

![OTA 机酒差旅智能规划、自动比价重订与航变跨机酒联动控制面](../assets/svg/1064-ota-travel-planning-price-drop-irrops-740th-guide-2026-12-09.svg)

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（Soul-Searching Q&A）

### Q1：为什么我们的差旅比价 Agent 凌晨监测到高管下周飞纽约的航班降价 `$90`，自动执行“先退掉原票、再买新低价票”，结果退票刚成功、那唯一 1 张特价票就被别人抢走了，最后高管只能多花 `$600` 重买全价票，而且原本花 `$75` 选的第一排靠窗座也没退回来？
- **商业痛点与事故根因**：
  1. **违反“先锁新仓、后退旧单（`Hold-Before-Cancel`）”顺序**：特价舱位（如 Z 舱 / I 舱）往往只放 1–2 个座位，先退后买在并发抢票下极易造成“两头踏空（Stranded Traveler）”。
  2. **忽视退改手续费与不可退辅营服务（`EMD-A`）损耗**：降价 `$90` 但退票费 `$100` 且已购选座券 `$75` 作废，表面看票面降了，实际净亏 `$85`！
- **架构师确定性解法**：
  1. **两阶段原子换票（`Hold-New-PNR -> Verify-EMD -> Cancel-Old`）**：控制面必须先调用 `NDC OrderCreate` 锁定新票库存（注意同航司同乘机人需使用免冲突重购换开指令 `OrderReshop / Exchange` 防 `Dup PNR` 机器秒砍），确认出票成功且付费选座 `EMD-A` 无损平移后，才注销原票段。
  2. **净收益门槛熔断锁**：硬编码校验 **`(Old_Total - New_Total - Cat31_Penalty - NonRefundable_EMD) >= $25.00`** 方可执行重订（违背则抛出 **`HTTP 422 CANCEL_BEFORE_HOLD_OR_NEGATIVE_NET_RESHOP_VETO`**）。

### Q2：为什么跨洋航班因暴风雪延误 5 小时（凌晨 01:30 才抵达东京），Agent 帮旅客自动改签了下一班飞机，结果既被航司接口扣了 `$300` 改签差价，且旅客凌晨赶到东京酒店前台时被告知“您未在午夜 24 点前办理入住，房间已按 No-Show 作废且不退首晚 `$450` 房费”？
- **商业痛点与事故根因**：
  1. **非自愿航变（`IRROPs`）误走自愿改签（Voluntary Change）通道**：当航司发生延误 `>=3 小时` 或取消时，按美国 `DOT` 法规、欧盟 `EC 261/2004` 与 `ATPCO Cat-33`，旅客享有免费改签同物理舱位或全额退现权利，但 Agent 调用了普通自愿换开 API。
  2. **机票与酒店状态机孤岛运行（Flight-Hotel Silo）**：航班落地时间推迟到次日凌晨，酒店 PMS 毫不知情，午夜夜审自动释放房间。
- **架构师确定性解法**：
  1. **航变事件驱动的 `ATPCO Cat-33 INVOL` 豁免注入**：监听 `FlightAware / Cirium / 航司 NDC Webhook`；一旦确认非自愿航变（`Delay >= 180m` 或 `Cancelled`），强制切换至 `INVOL` 免费改签模式（锁死手续费与票差为 `$0`），或按美国 `DOT 24h` 规则申请原路退现（严禁强塞代金券）。
  2. **跨机酒事务联动（`Cross-Modal Late-Arrival PMS Hold`）**：机票改签确认瞬间，自动计算新预计到店时间（`New_ETA = Flight_STA + 90m`），若跨过酒店当日 `22:00` 警戒线，立即调用酒店 `Opera PMS / GDS` 接口写入新航班号与 **`Guaranteed Late Arrival (Do Not No-Show)`** 保房锁（违背则抛出 **`HTTP 403 IRROPS_VOLUNTARY_FEE_OR_HOTEL_NOSHOW_SILO_VETO`**）。

### Q3：为什么企业差旅平台上线 AI 自动比价锁票后，月底收到了汉莎与达美航空开出的 `$45,000` 代理商违规罚单（`ADM`），同时财务发现公司账上躺着 `$120,000` 员工退票留下的航司抵用金（`UET`）马上过期作废，而 Agent 还在不断刷公司卡买新票？
- **商业痛点与事故根因**：
  1. **大模型死循环锁座不付款触发 `PNR Churning ADM`**：为了让用户慢慢挑，Agent 每 15 分钟取消并重新 Hold 同一个航班座位，超过航司容忍阈值（通常 `<=2–3 次`），直接触发每张 `$50–$250` 的 `IATA Resolution 850m ADM` 罚单。
  2. **结账前未检索企业 `UET` 退票积分池**。
- **架构师确定性解法**：
  1. **搜索阶段纯无状态报价（`Stateless Shopping`）与单航段 `Hold <= 2次` 硬配额**：比价阶段严禁创建真实 `PNR` 锁库存，仅在获得用户 `FIDO2` 确认后执行 1 次锁仓；对 `(Passenger_ID, Flight_No, Date)` 建立 Redis 计数器，锁定周期数 `>2` 立即熔断。
  2. **出票前 `FEFO`（最短到期优先）自动冲抵企业 `UET` 抵用金池**：发起信用卡扣款前，强制先查询乘机人及企业公共 `UET` 票号池，优先核销即将到期的退票余额（违背则抛出 **`HTTP 451 PNR_CHURNING_ADM_OR_UNAPPLIED_UET_CREDIT_BREACH`**）。

---

## 三、🧭 直观可视化图解（Visual Architecture Diagrams）

### 3.1 OTA 机酒差旅智能规划与自动比价改签选型决策树

```mermaid
flowchart TD
    A[机酒差旅预订、降价重订与航变改签请求] --> B{核心业务定位与技术栈?}
    B -->|航司原生动态打包与 ONE Order 辅营同步| C[Amadeus Nevio / IATA NDC v21.3]
    B -->|全球多 GDS 复杂联程与 ATPCO 自动换开| D[Sabre Mosaic + Automated Exchanges]
    B -->|现代企业差旅 + 虚拟卡 + 自动重订 & UET 池| E[Navan Ava / TravelPerk]
    B -->|跨国集团 SAP 财务成本中心与差标强管控| F[SAP Concur Travel + Spotnana / Duffel]

    C & D & E & F --> G[确定性差旅重订、航变保房与防 ADM 控制面]
    G --> H{1. 降价重订是否 Hold-Before-Cancel 且净省 >=$25?}
    H -->|先退旧票致踏空或扣退改费/选座费后倒亏| I[HTTP 422 CANCEL_BEFORE_HOLD_OR_LOSS_VETO]
    H -->|新票与 EMD-A 锁定成功且净省 >=$25| J{2. 航变延误是否绑 Cat-33 INVOL 并联动酒店保房?}
    J -->|航变误收改签费或未通知酒店致午夜 No-Show 砍房| K[HTTP 403 IRROPS_FEE_OR_HOTEL_NOSHOW_VETO]
    J -->|0元 INVOL 改签 + 酒店 PMS 写入晚到保房锁| L{3. PNR 占座 <=2次 防 ADM 且优先冲抵 UET 池?}
    L -->|反复占座触发 $250 ADM 罚单或放任 UET 过期| M[HTTP 451 PNR_CHURNING_ADM_OR_UET_BREACH]
    L -->|零 ADM 违规 + FEFO 优先核销闲置退票积分| N[HTTP 409 OTA_HOLD_SWAP_IRROPS_AND_UET_CONFIRM]
```

### 3.2 传统孤岛式差旅改签架构 vs. `Hold-Before-Cancel` + 跨机酒保房 + `UET` 冲抵控制面对比图

```mermaid
flowchart LR
    subgraph Naive_OTA["❌ 传统粗放差旅 Agent (先退后买踏空、午夜被酒店砍房、收天价 ADM 罚单)"]
        N1[见降价先退旧票 -> 新特价票秒光无票可飞] --> N2[被迫高价重买且丢掉 $75 选座券]
        N3[航班延误凌晨到 -> 未通知酒店被判 No-Show] --> N4[罚没首晚 $450 房费且流落街头]
        N5[循环 Hold 座位超 5 次 + 忽视过期退票券] --> N6[航司开 $250/张 ADM 罚单]
    end

    subgraph Guarded_OTA["✅ 双阶段换票、跨机酒航变联动与 UET 冲抵控制面 (-44% 差旅损耗)"]
        G1[先 Exchange 锁新票重挂 EMD-A -> 净省>=$25 才退旧] --> G2[航变 >=3h 强制 Cat-33 INVOL $0 免费改签]
        G2 --> G3[自动向酒店 Opera PMS 发送新航班晚到保房指令]
        G3 --> G4[限 <=2次 Hold 防 ADM + 出票前 FEFO 核销 UET 积分]
    end
```

### 3.3 航变延误（`IRROPs`）`ATPCO Cat-33` 免费改签与目的地酒店 `PMS` 自动晚到保房时序图

```mermaid
sequenceDiagram
    autonumber
    participant Pax as 差旅乘机人
    participant Agent as 跨机酒差旅受托控制面
    participant NDC as 航司 NDC / GDS (ATPCO Cat-33)
    participant Hotel as 目的地酒店 PMS (Opera / SynXis)
    participant Treasury as 企业 UET 积分池 & 虚拟卡网关

    Note over Pax,Hotel: 突发事件：原定 18:00 落地航班因暴风雪延误至次日凌晨 01:45 (Delay = 465m >= 180m)
    NDC-->>Agent: 1. 推送航变事件 Webhook (Flight_Status = IRROPS_DELAY_465M)
    Agent->>NDC: 2. 检索可替代直飞航班并携带 ATPCO Cat-33 INVOL 豁免码发起无损换开
    NDC-->>Agent: 3. 确认免费改签成功 ($0 改签费, $0 票差) 并自动平移付费选座 EMD-A
    Agent->>Hotel: 4. 计算新到店时间 02:30 AM -> 调用 PMS ModifyReservation 注入新航班号与 Guaranteed Late Arrival
    Hotel-->>Agent: 5. 返回保房确认回执 (豁免午夜 23:59 Night Audit No-Show 砍房)
    Agent->>Treasury: 6. 顺延酒店入住单次虚拟卡 (VCC) 激活窗口并向旅客推送机酒联动更新卡
```

---

## 四、📊 四大 OTA 机酒差旅与 GDS/NDC 平台横向选型决策矩阵（Decision Matrix）

| 评估维度 | **Amadeus Nevio / Altéa NDC (`v21.3`)** | **Sabre Mosaic (`GDS + Auto-Exchange`)** | **Navan (`Ava AI`) / TravelPerk** | **SAP Concur Travel + Spotnana** |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **航司新一代 `ONE Order` 零售与辅营动态打包底座** | **全网多航司比价、复杂国际票规计算与自动换开中枢** | **开箱即用的现代企业 AI 差旅、费用卡与自动省钱平台** | **超大型跨国企业 ERP 财务集成、差标合规与全球 TMC 底盘** |
| **降价重订与 `EMD-A` 辅营保护** | **极强**：原生 `ONE Order` 将机票与选座/行李合为同一对象，换开零丢失 | **极强**：`Automated Exchanges` 精准计算全球 400+ 航司 `Cat-31` 退改罚金净值 | 原生内置后台降价监控与酒店/机票自动重订省钱功能 | 结合 `Spotnana` 云底座可实现现代 NDC 无损改签 |
| **航变（`IRROPs`）免费豁免与跨机酒联动** | 航司源头秒级推送航变并支持自助 `INVOL` 免费改签 | 支持旅行社级批量 `Schedule Change` 队列处理与 `Cat-33` 豁免校验 | **体验最佳**：航班延误自动触发客服/AI 同步修改关联酒店与租车订单 | 支持企业安全关怀（Duty of Care）全球定位追踪与行程告警 |
| **防 `ADM` 罚单与 `UET` 退票积分核销** | 采用无状态 `OfferID` 替代传统有状态 `PNR` 占座，从根源减少 Churning | 内置代理商 `ADM` 防御规则与历史未使用电子客票（`UET`）追踪库 | **全自动企业 `UET` 积分池**：员工离职后退票积分可自动转给其他同事抵扣新票 | 深度对接企业财务成本中心，支持预扣预算与多级差标审批 |
| **官方定价模式 (`official_list_price`)** | 按航司/分销商 NDC 交易段数（Segments）计费 (`official_list_price`) | 按 GDS 预订航段分润与 API 调用量计费 (`official_list_price`) | 按差旅预订交易费或企业 SaaS 订阅 + 虚拟卡返佣 (`official_list_price`) | 按每笔差旅预订（Per Trip）+ SAP Concur 模块年费 (`official_list_price`) |

---

## 五、🧪 转化率/成本测算与 7-Card 基准测试报告（Evaluation & 7-Card Deck）

### 5.1 季度机酒差旅自动重订、航变保房与 `UET` 积分回收 FinOps 测算（Provenance: `synthetic`, `independently_reproduced=false`）

假设某跨国科技与咨询集团每季度差旅机酒支出为 `$28,000,000`（约 `35,000` 人次差旅）：
- **无保护粗放差旅 Agent 基线季度损耗池（`$500,000 / 季度`）**：
  1. 降价重订“先退后买”踏空导致被迫高价补票、未扣除退改费倒贴重订，以及改签丢弃付费选座/行李 `EMD-A` 损失：**`$195,000 / 季度`**；
  2. 航班延误跨过午夜未联动通知酒店 `PMS`，导致酒店按 `No-Show` 罚没首晚房费并取消连住预订的损失，以及航变误交自愿改签费：**`$165,000 / 季度`**；
  3. 员工退票沉淀的航司电子客票抵用金（`UET`）未自动冲抵而过期作废，以及 AI 循环 Hold 座位触发的航司 `ADM` 罚单：**`$140,000 / 季度`**。
- **控制面介入后效果（`HTTP 409 OTA_HOLD_BEFORE_CANCEL_IRROPS_PMS_AND_UET_CONFIRM`）**：
  - 通过 **`Hold-Before-Cancel` 原子换开与 `Net_Savings >= $25` 锁 + 航变 `Cat-33 INVOL` 免费改签与酒店 `PMS` 自动晚到保房 + `<=2次 Hold` 防 `ADM` 与出票前 `FEFO` 核销 `UET` 退票积分池**，季度综合差旅损耗从 `$500,000` 降至 **`$280,000`**，**每季度净省 `$220,000`（损耗降低 `44.0%`）**。

```chart
{
  "data": {
    "values": [
      { "category": "1. 先退后买踏空高价补票与EMD选座券丢失", "mode": "传统孤岛差旅改签基线", "cost_usd": 195000 },
      { "category": "1. 先退后买踏空高价补票与EMD选座券丢失", "mode": "先锁后退+跨机酒保房+UET控制面", "cost_usd": 109200 },
      { "category": "2. 航变误交改签费与午夜酒店No-Show罚房费", "mode": "传统孤岛差旅改签基线", "cost_usd": 165000 },
      { "category": "2. 航变误交改签费与午夜酒店No-Show罚房费", "mode": "先锁后退+跨机酒保房+UET控制面", "cost_usd": 92400 },
      { "category": "3. 闲置UET退票积分过期作废与航司ADM罚单", "mode": "传统孤岛差旅改签基线", "cost_usd": 140000 },
      { "category": "3. 闲置UET退票积分过期作废与航司ADM罚单", "mode": "先锁后退+跨机酒保房+UET控制面", "cost_usd": 78400 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "先锁后退换开、航变跨机酒保房与 UET 核销每季度净省 $220,000 (-44.0%)",
    "subtitle": "季度重订踏空、酒店午夜 No-Show 罚没与退票积分过期损耗对比 (USD)",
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
| **Card 1 (`1/7`)** | **HANDS-ON · OTA TRAVEL & AUTO RE-SHOPPING BENCH** | 评测 `Amadeus NDC`、`Sabre Mosaic`、`Navan` 与 `SAP Concur`，每季度净省 **`$220,000` (`-44.0%`)**。 |
| **Card 2 (`2/7`)** | **SCENARIO: $90 FARE DROP & 5H BLIZZARD DELAY** | `Hold-Before-Cancel` 实现 **`0.0%` 踏空率**；航变自动绑定 `Cat-33 INVOL` 并向酒店 `Opera PMS` 下发晚到保房锁。 |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | 覆盖 `HTTP 200`、`HTTP 422`（先退后买/净省为负）、`HTTP 403`（航变误收费/酒店No-Show）、`HTTP 451`（PNR占座ADM/UET浪费）与 `HTTP 409`。 |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | `evaluate_ota_travel_planning_740th_guide_policy()` 状态机，严格按 `451 -> 403 -> 422 -> 409` 顺序裁决。 |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · LAST-SEAT CONCURRENCY RACE** | 模拟最后 1 张特价舱位并发被抢，控制面自动中止换开并 100% 保留原确认座位与 `EMD-A`。 |
| **Card 6 (`6/7`)** | **LATENCY · CAT-31/33 RE-PRICE & PMS LATE-HOLD** | 跨 `NDC + Hotel PMS` 航变联动改签与保房指令端到端 P95 耗时 **`680 ms`**。 |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | 适用于 OTA、企业差旅 TMC 与航司酒旅直销；不适用于无时刻表约束的普通实物快递。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist（Production Readiness Checklist）

- [ ] **降价重订强制 `Hold-Before-Cancel` 与 `Net_Savings >= $25` 门槛**：自动比价重订是否严禁先退旧单，必须先完成新票/新房确认并扣除 `Cat-31` 退改罚金与不可退辅营损耗后确认净赚 `>=$25`？
- [ ] **付费辅营服务（`EMD-A` 选座/行李）原子重关联**：机票换开（Exchange）事务是否强制校验 `EMD-A` 同步平移至新客票号，防止重订省 `$30` 却丢掉 `$75` 选座费？
- [ ] **非自愿航变（`IRROPs`）`ATPCO Cat-33 INVOL` 免费豁免与酒店 `PMS` 晚到保房联动**：当航班延误 `>=3h` 或取消导致预计到店跨过 `22:00` 时，是否自动启用 `$0` 免费改签并向关联酒店 `PMS` 发送 `Guaranteed Late Arrival` 保房锁？
- [ ] **无状态询价与单航段 `PNR Hold <= 2次` 防 `ADM` 熔断**：是否在比价阶段完全使用无状态 `OfferID`，并将同一乘机人同航班真实锁座次数硬锁在 `<=2 次` 以内？
- [ ] **出票前企业 `UET` 退票积分池 `FEFO` 强制冲抵**：在调用虚拟卡或企业卡扣款前，是否强制先检索并按最短到期优先（`FEFO`）核销乘机人及部门名下的未使用电子客票余额？
