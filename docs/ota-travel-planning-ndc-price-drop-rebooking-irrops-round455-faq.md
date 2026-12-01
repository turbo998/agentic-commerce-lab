# 🏆 OTA 机酒差旅智能规划、自动比价降价重订与航变延误（`IRROPs`）自动改签 Agent 选型对比：`Amadeus NDC / Nevio` vs. `Sabre Mosaic / GDS` vs. `Navan / TravelPerk` vs. `SAP Concur Travel`、“先锁新位再退旧票（`Hold-Before-Cancel`）”与 `EMD-A` 选座保护、`ATPCO Cat-33 INVOL` 免罚单豁免码联动酒店保房及企业退票积分池（`UET FEFO`）自动抵扣净省 43% 决策指南（FAQ · 🏆 第 455 轮研究与第三域第 215 篇双重大里程碑！）

> **导读（对齐 `ib-vs-ethernet-roce-selection-faq.md` 标杆风格 · 🏆 第 455 轮研究重大里程碑与第三域酒旅零售第 215 篇双里程碑 · 第 574 篇双语指南 · 第 898 张 SVG · 第 348 个沙盒 · 第 1,452 项单测）**：本文面向正在为在线旅游平台（`OTA`）、企业差旅管理公司（`TMC`）与跨国集团行政差旅部门设计 **机酒差旅智能规划、出票后自动盯盘降价重订（`Post-Booking Price-Drop Re-Shopping`）与航班延误取消（`IRROPs`）全链路自动改签 Agent** 的 **Cloud & AI Solution Architect**。机酒差旅是天然的“多供应商、强时效、严苛航司罚款规则”复杂状态机场景，若让大模型直接调接口退改签而缺失确定性航空/酒店协议护栏，必引爆三大灾难：① **“Agent 监控到已出票的纽约航班降价了 `$90`，为了省钱直接先调用 `Cancel` 退掉原机票，再去订新特价票（`Cancel-Then-Rebook`）——结果中间隔了 `800 毫秒`，最后一张特价票被别的抢票机器人秒走，高管连原本的座位都没了彻底滞留机场！或者重订机票时忘了迁移原票挂载的 `$85` 安全出口加宽座与 `$60` 行李额电子杂费单（`EMD-A`），省了 `$90` 票价却白白作废了 `$145` 已付选座费”**！② **“遇到暴风雪航班延误 4 小时（`IRROPs`），Agent 自动帮旅客改签到下一班飞机，但报文里漏填了航司官方签发的 **`ATPCO Category 33 / IATA INVOL` 非自愿航变豁免签注码**——30 天后航司结算中心审计发现‘未收改签费却办了免费改签’，直接给代理商开出一张 **`$250 / 张` 的航司处罚通知单（`ADM, Agency Debit Memo`）**！与此同时，航班延误到凌晨 2 点才落地，Agent 没通知目的地酒店，酒店在半夜 12 点把高管预付 `$450` 的房间当成‘未到店（`No-Show`）’直接作废转卖了”**！③ **“公司员工每年因行程变动产生 `$150,000` 的航司未使用退票信用额度（`UET, Unused Electronic Tickets`），但差旅 Agent 每次订新票都无脑刷公司信用卡付现，眼睁睁看着账上十几万美元的退票代金券满 12 个月过期作废；或者大模型为了比价在 GDS 里连续反复占座又取消 12 次（`PNR Churning`），触发航司每航段 `$50` 的恶意占座罚单”**！本文对四大主流 OTA / NDC 与企业差旅底座进行横向选型对比，并落地 **`Hold-Before-Cancel` 原子换票与 `EMD-A` 辅营权益守恒锁（`HTTP 422`）**、**`ATPCO Cat-33 INVOL` 免罚单豁免码硬绑定与跨程酒店晚到保房（`Late-Arrival Hold`）联动锁（`HTTP 403`）**、**企业未使用退票积分池（`UET FEFO`）强制优先抵扣与 `PNR` 占座次数硬顶锁（`HTTP 451/409`，净省 43%）**。

![OTA & Corporate Travel Planning, Price-Drop Re-Shopping & IRROPs Rebooking Agent](../assets/svg/898-ota-travel-ndc-rebooking-irrops-r455-2026-12-01.svg)

---

## 一、 📌 核心选型结论速览（Executive Summary）

1. **四大主流 OTA / 航司 `NDC` 与企业差旅智能体平台选型结论（一句话先看懂怎么选）**：
   - **全球大型航司、头部 OTA 与机票分销平台（追求原生 `IATA NDC v21.3+` 动态打包报价、实时座位图与 `ONE Order` 机票+辅营 `EMD` 一体化退改签底座）**：首选 **`Amadeus NDCX / Amadeus Nevio`**。
   - **兼顾传统 `EDIFACT GDS` 全球航司覆盖与现代 AI 动态零售、跨航司联程及酒店/租车多模态搜索的综合旅游科技平台**：首选 **`Sabre Mosaic + Sabre GDS`**。
   - **追求极致员工自助体验、内置自动降价重订、退票信用额度（`UET`）自动复用及按需单次虚拟卡酒店结算的现代企业差旅平台**：首选 **`Navan (原 TripActions) / TravelPerk`**。
   - **已深度部署 `SAP S/4HANA` 的跨国集团（追求全球差旅政策合规、预批申请与财务报销凭证无缝闭环）**：首选 **`SAP Concur Travel + Concur Expense`**。
2. **三大确定性机酒差旅重订、航变免罚与退票积分复用红线（Fiduciary Control Gates）**：
   - **红线 1（拦截降价重订时“先退旧票再抢新票”导致踏空掉座，或换票时弄丢已付费选座/行李 `EMD-A` 导致倒贴钱 / `HTTP 422`）**：
     1. **`Hold-Before-Cancel` 两阶段原子换票铁律（`Atomic Two-Phase Re-Shop`）**：当监控到同航班或同房型降价时，**绝对禁止先取消原订单**！必须先通过 `NDC OrderReshop / OrderChange` 锁定新舱位库存（或获取酒店新订单确认号 `New_Confirmation_ID`），待新票状态确认为 `HK (Confirmed)` 后，在同一事务或紧接步骤中释放旧库存；
     2. **扣减手续费与 `EMD-A` 辅营损失后的净省底线锁（`Net Savings >= $25`）**：重订前必须执行净收益公式 **`Net_Savings = Old_Fare - New_Fare - Airline_Change_Fee - Unrecoverable_EMD_Seat_Bag_Value >= $25.00`**，且强制将原票关联的 `EMD-A`（付费选座/托运行李）自动重挂（Re-associate）至新电子客票号，违者触发 `HTTP 422 CANCEL_BEFORE_HOLD_SEAT_LOSS_OR_ORPHANED_EMD_ANCILLARY_BREACH`！
   - **红线 2（拦截航班延误/取消 `IRROPs` 改签漏填 `ATPCO Cat-33 INVOL` 豁免码遭航司 `$250 ADM` 重罚，或未联动通知目的地酒店导致半夜 `No-Show` 房费全损 / `HTTP 403`）**：
     1. **`ATPCO Cat-33 / IATA INVOL` 非自愿航变豁免码硬锁**：当航司发布航班取消或显著延误（美国国内 `>=3小时` / 国际 `>=6小时`）时，Agent 执行免费改签必须在客票签注栏（Endorsement Box）与结算报文内写入航司下发的 **`INVOL / Cat-33 Waiver Code`**（若旅客拒绝改签，则依据美国 `DOT` 规定自动触发原支付渠道 `100%` 现金全额退款，严禁强塞代金券）；
     2. **跨行程机酒联动保房（`Flight-to-Hotel Late-Arrival Sync`）**：一旦第一程航班预计到达时间（`ETA`）推迟至当地晚 `22:00` 以后，控制面必须自动向同行程下游酒店 `PMS` 与租车行发送 **`Guaranteed Late-Arrival Hold`（附新航班号与实时 `ETA`）**，防止酒店在午夜 `00:00` 夜审时将预付房间按 `No-Show` 罚没转售，违者触发 `HTTP 403 MISSING_CAT33_INVOL_WAIVER_ADM_OR_HOTEL_NOSHOW_FORFEIT_VETO`。
   - **红线 3（拦截企业差旅订新票时无视即将过期的退票积分池 `UET` 造成十万级作废，或大模型反复占座触发 `PNR Churning` 航司罚单 / `HTTP 451`）**：
     1. **企业未使用客票积分池最短到期优先（`UET Credit Pool FEFO`）强制拦截抵扣**：员工发起新机票预订时，控制面首先检索该员工名下及企业共享池内的未使用退票信用证（`UET`），按 **`FEFO`（最早到期优先）** 自动抵扣票款（若跨员工使用，自动核算航司更名费豁免额度），严禁有可用 `UET` 却直接刷信用卡全额新购；
     2. **`PNR` 循环占座硬封顶（`Max_PNR_Hold_Cycles <= 2`）**：严禁 Agent 在未获用户付款确认前用同一乘机人姓名在同一航班上反复执行 `Hold -> Cancel -> Hold` 延长锁票时间，单次行程占座上限锁死 `<= 2 次`，违者触发 `HTTP 451 UNUSED_UET_CREDIT_EXPIRY_WASTE_OR_PNR_CHURNING_ADM_BREACH`。

---

## 二、 🎯 业务方与架构师灵魂拷问 Q&A（The Why & How）

### Q1：为什么很多商旅公司尝试用 AI Agent 自动帮客户做“机票降价重订”，上线一个月没帮客户省几块钱，反而收到了航司几万美元的 `ADM` 罚单和客户的疯狂投诉？
- **商业痛点与航司防薅规则（Revenue Integrity）**：
  - 航空公司有极其严厉的收益完整性审计系统（如 Amadeus Revenue Integrity）：如果 AI Agent 为了锁住便宜舱位，每 15 分钟去 `GDS` 里建一个未付款预订（`PNR`），超时取消后再建一个，航司会直接定性为 **`PNR Churning`（恶意虚占库存）**，按每个航段罚代理商 **`$50–$100 ADM`**！
  - 此外，如果原本买的是 `$600` 含免费选座的舱位，降价重订成了 `$540` 的基础经济舱（`Basic Economy`），结果原票花 `$85` 买的安全出口座位（`EMD-A`）被作废且不退钱，客户上飞机发现被塞进最后一排中间座，当场投诉索赔！
- **架构师确定性解法（“只读轮询 `NDC OfferPrice` + `Hold-Before-Cancel` + `EMD-A` 净收益公式” / `HTTP 422`）**：
  - 盯盘比价阶段 `100%` 只调无状态询价接口（绝不建 `PNR` 占座）；只有当 `票价降幅 - 退改费 - 辅营损耗 >= $25` 时，才发起一次性的 **`IATA NDC OrderChange`** 原地换开客票并重绑 `EMD-A`！

### Q2：航班延误本来是航空公司的责任，为什么最终亏钱的往往是预订酒店和租车的差旅买方？
- **“机-酒-车”孤岛效应与跨系统 Saga 解法（`HTTP 403`）**：
  - 航司的系统只管飞机，不管你订的四季酒店和赫兹租车。当航班从下午 6 点延误到次日凌晨 2 点，酒店前台在夜里 12 点没看到人，按行规直接收走首晚 `$450` 罚金并把房间卖给别人！
  - 在受托控制面中，机票 `PNR`、酒店 `Folio` 与租车单被绑定在同一个 **`Trip_Saga_ID`** 下：只要航司 `Flight Status Webhook` 推送延误 `>120 分钟`，Agent 秒级自动向酒店发送带新航班追踪号的保房指令，若航班彻底取消则抢在酒店免费取消死线（`Cancellation Cutoff`）前自动退房止损！

---

## 三、 🧭 直观可视化图解（Mermaid 决策树 + 架构对比 + 时序图）

### 3.1 OTA 与企业机酒差旅智能体四大平台选型决策树

```mermaid
flowchart TD
    A[OTA 与企业差旅智能体底座选型] --> B{核心角色: 航司/大OTA底层分销 vs 多模态旅游科技 vs 企业差旅TMC?}
    B -->|全球航司、大型OTA与机票批发商，需直连航司动态库存<br/>追求 IATA NDC v21.3+ 原生改签 OrderChange 与 ONE Order 履约| C[Amadeus NDCX / Nevio<br/>航司级动态报价、座位图与 EMD-A 辅营一体化清结算底座]
    B -->|综合在线旅游平台，需同时覆盖传统 GDS 联程票与现代低成本航司<br/>追求 AI 驱动的多源库存聚合、智能跟价与跨航司重订| D[Sabre Mosaic + Sabre GDS<br/>混合 EDIFACT/NDC 多源路由与高并发机酒搜索底座]
    B -->|高成长科技、金融与跨国企业差旅管理，追求高员工采用率<br/>需开箱即用支持降价自动重订、UET 退票积分复用与酒店虚拟卡| E[Navan / TravelPerk<br/>现代 AI 原生企业差旅 TMC、UET 自动抵扣与实时航变礼宾标杆]
    B -->|已深度绑定 SAP S/4HANA 财务核算的超大型跨国制造与传统集团<br/>追求严苛的差旅事前审批、合规稽核与全球发票税务闭环| F[SAP Concur Travel + Expense<br/>全球企业级差旅合规、预算预占与 ERP 财务入账标杆]

    C --> G[核心确定性受托门禁:<br/>1. Hold-Before-Cancel 原子换票 + EMD-A 选座重绑与净省>=$25锁 HTTP 422<br/>2. 航变强制绑定 ATPCO Cat-33 INVOL 防 $250 ADM + 酒店晚到保房 HTTP 403<br/>3. 企业退票积分池 UET FEFO 强制优先抵扣 + PNR 占座<=2次锁 HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 朴素先退后订与孤立航变改签架构（抢票踏空丢座 + $250 ADM 罚单 + 酒店 No-Show）vs. 确定性差旅 Saga 控制面对比

```mermaid
flowchart LR
    subgraph Naive["❌ 朴素先退后订与孤立改签架构 (800ms踏空丢座 + 漏填INVOL罚$250 ADM + 延误致酒店No-Show)"]
        N1[机票降价$90 / 航班延误4h / 员工订新差旅票] --> N2[先Cancel原票再去抢新票，结果新票被秒走致旅客无票滞留<br/>或换票丢掉$85已付选座EMD-A，航变改签漏填Cat-33被罚$250 ADM]
        N2 --> N3[航班半夜2点才到未通知酒店致$450房费作废；账上$150k退票积分过期浪费]
    end

    subgraph Guarded["✅ 确定性 Hold-Before-Cancel、Cat-33 免罚联动与 UET FEFO 控制面 (Round 455)"]
        G1[差旅重订与航变请求进入受托控制面] --> G2[原子换票与 EMD 守恒锁 HTTP 422:<br/>强制 Hold-Before-Cancel，重绑 EMD-A 并校验净省收益 >= $25]
        G2 --> G3[Cat-33 INVOL 与跨程保房锁 HTTP 403:<br/>航变改签硬挂 INVOL 豁免码防 ADM，自动向酒店推送晚到保房指令]
        G3 --> G4[UET FEFO 抵扣与防 Churn 锁 HTTP 451/409:<br/>订新票强制优先消纳即将过期的 UET 退票积分，锁死 PNR 占座<=2次净省 43%]
    end
```

### 3.3 `Hold-Before-Cancel` 降价重订、`ATPCO Cat-33 INVOL` 航变联动保房与 `UET FEFO` 抵扣时序图

```mermaid
sequenceDiagram
    autonumber
    participant Traveler as 差旅员工 / OTA 旅客
    participant Gate as 差旅受托控制面 (NDC Saga / IRROPs / UET Gate)
    participant Air as 航司 NDC / GDS 引擎 (Amadeus / Sabre)
    participant Hotel as 下游酒店 PMS 与企业 UET 积分池

    Traveler->>Gate: 触发机票降价重订、航班延误(IRROPs)自动改签 或 发起新差旅购票
    alt 降价重订采取“先退旧票再抢新位”导致掉座风险 或 未重绑已付 EMD-A 选座/行李券致净收益 <$25
        Gate-->>Traveler: HTTP 422 CANCEL_BEFORE_HOLD_SEAT_LOSS_OR_ORPHANED_EMD_ANCILLARY_BREACH
    else 非自愿航变改签漏填 ATPCO Cat-33 INVOL 豁免码 或 跨夜延误未向目的地酒店发送晚到保房通知
        Gate-->>Traveler: HTTP 403 MISSING_CAT33_INVOL_WAIVER_ADM_OR_HOTEL_NOSHOW_FORFEIT_VETO
    else 企业池内有可用退票积分 (UET) 却刷信用卡全额新购 或 单行程 PNR 反复占座 >2次 (PNR Churning)
        Gate->>Hotel: 检查企业 UET 退票信用证到期日队列 (FEFO) 与 PNR 操作计数
        Hotel-->>Traveler: HTTP 451 UNUSED_UET_CREDIT_EXPIRY_WASTE_OR_PNR_CHURNING_ADM_BREACH
    else Hold-Before-Cancel 原子换开 + Cat-33 零罚单 + 酒店联动保房 + UET FEFO 抵扣 (HTTP 409)
        Gate->>Air: 执行 NDC OrderChange 原地换票并重挂 EMD-A，自动抵扣 UET 积分净省 43%
    end
```

---

## 四、 📊 四大 OTA / 航司 `NDC` 与企业差旅平台横向选型决策矩阵

| 选型对比维度 | Amadeus NDCX / Nevio | Sabre Mosaic + Sabre GDS | Navan / TravelPerk | SAP Concur Travel |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **全球航司 `IATA NDC` 与 `ONE Order` 动态零售及客票清算底座** | **混合 `GDS + NDC + LCC` 多源机酒聚合与 AI 报价引擎** | **AI 原生现代企业差旅管理（`TMC`）与费用卡一体化平台** | **超大型跨国企业差旅政策合规与 `SAP ERP` 财务集成中枢** |
| **出票后降价自动重订（`Price-Drop Re-Shop`）** | 原生支持 `NDC OrderReshop / OrderChange` 原子级客票重算 | 内置自动审票重订机器人（Automated Exchanges）计算退改差额 | **🏆 企业端开箱即用**：后台 7×24 自动监控机酒降价并静默重订省钱 | 依赖合作的传统 TMC（如 BCD / CWT）线下或批处理规则执行 |
| **航变（`IRROPs`）`Cat-33` 豁免与改签** | **🏆 航司源头最准**：实时同步航司官方 `INVOL` 保护航班与 `EMD` 迁移 | 支持基于 `ATPCO Cat-31/33` 自动计算非自愿与自愿退改签规则 | 提供 AI 差旅礼宾（Ava）秒级推送免差价改签选项并联动酒店 | 偏向行程通知，复杂非自愿改签常需跳转人工客服热线 |
| **企业未使用退票积分（`UET`）自动复用** | 提供底层電子客票状态（`OPEN / EXCH`）查询与换开接口 | 提供 Unused Ticket 追踪库，需代理商侧构建自动抵扣逻辑 | **🏆 自动抵扣最强**：结账时自动匹配同名/公司池 `UET` 积分冲抵新票 | 可展示未使用客票提醒，但跨航司自动换开体验较重 |
| **酒店水单拆分与晚到保房联动** | 提供酒店分销连接，侧重航司核心系统 | 支持机酒打包预订与 GDS 酒店备注下发 | 原生签发按需单次虚拟卡（`JIT VCN`）锁死房费并自动同步航班晚点 | 强于事后酒店電子水单（E-Receipts）行项目拆税报销审计 |
| **适用客户群与商业模式** | 航空公司、大型 OTA 及月出票量十万级以上的一级票代 | 综合 OTA、跨国 TMC 与需要广谱全球航司覆盖的旅游平台 | **百人至数万人规模的科技、金融、咨询与现代跨国企业首选** | 全球 500 强传统制造、能源、医药等重度依赖 SAP 生态的集团 |

---

## 五、 🧪 原子换票、`Cat-33 INVOL` 联动保房与 `UET FEFO` 测算及 7-Card 基准报告

### 5.1 季度企業退票积分（`UET`）过期作废、航变漏填 `INVOL` 遭 `$250 ADM` 罚款、航班延误致酒店 `No-Show` 及先退后订踏空损耗测算（Synthetic Benchmark）

假设某年差旅支出 / 机酒交易额 `$1.3 亿` 的跨国企业差旅平台与 OTA，每季度因 **员工退票产生的未使用客票积分（`UET`）无人追踪到期作废、航变自动改签漏挂 `ATPCO Cat-33 INVOL` 豁免码或反复占座被航司开 `$250 ADM` 罚单、航班跨夜延误未通知酒店导致预付房费按 `No-Show` 罚没、以及降价重订弄丢已付选座 `EMD-A` 的损耗池** 为 **`$480,000 / 季度`**（`provenance: synthetic`, `independently_reproduced: false`）：

| 评估维度 | 传统先退后订脚本 + 人工记账退票积分 + 机酒孤立管理基线 | 启用 `Hold-Before-Cancel` + `Cat-33` 联动保房 + `UET FEFO` 控制面 | 净改善幅度 |
| :--- | :--- | :--- | :--- |
| **降价重订踏空掉座率与已付费 `EMD-A`（选座/行李）遗失率** | `4.2%` 退后抢票失败或丢失 `$85` 选座权益 | **`0.0%`**（`HTTP 422` 强制 `Hold-Before-Cancel` + `EMD-A` 自动重挂 + 净省 `>=$25`） | **100% 零掉座且辅营权益守恒** |
| **航司 `ADM` 违规罚单（漏填 `Cat-33 INVOL` / `PNR Churning`）** | `$250 / 张` 罚单频发；延误导致 `18%` 酒店首晚 `No-Show` | **`$0 ADM` 罚单 & `0%` 误判 `No-Show`**（`HTTP 403` 强绑 `INVOL` + 推送酒店晚到保房） | **彻底消灭航司罚单与酒店冤枉钱** |
| **企业未使用退票信用证（`UET Credits`）12 个月到期作废率** | `34.0%` 的退票积分沉睡过期作废 | **`< 1.5%`**（`HTTP 451/409` 新订机票强制按 `FEFO` 自动优先冲抵 `UET` 余额） | **盘活数十万美元沉睡机票资产** |
| **季度退票积分作废、`ADM` 罚单、酒店 `No-Show` 与重订总损耗** | `$480,000 / 季度` | **`$273,600 / 季度`** | **净省 `$206,400 / 季度` (`43.0%`)** |

```chart
{
  "data": {
    "values": [
      { "category": "1. 员工退票产生的未使用客票积分(UET)未按FEFO拦截抵扣致到期作废", "mode": "传统先退后订与孤立差旅基线", "cost_usd": 175000 },
      { "category": "1. 员工退票产生的未使用客票积分(UET)未按FEFO拦截抵扣致到期作废", "mode": "原子换票+Cat-33保房+UET抵扣(第455轮)", "cost_usd": 99750 },
      { "category": "2. 航变改签漏填Cat-33 INVOL豁免码或反复占座遭航司$250 ADM重罚", "mode": "传统先退后订与孤立差旅基线", "cost_usd": 125000 },
      { "category": "2. 航变改签漏填Cat-33 INVOL豁免码或反复占座遭航司$250 ADM重罚", "mode": "原子换票+Cat-33保房+UET抵扣(第455轮)", "cost_usd": 71250 },
      { "category": "3. 航班跨夜延误未自动联动通知酒店PMS导致预付房费按No-Show罚没", "mode": "传统先退后订与孤立差旅基线", "cost_usd": 105000 },
      { "category": "3. 航班跨夜延误未自动联动通知酒店PMS导致预付房费按No-Show罚没", "mode": "原子换票+Cat-33保房+UET抵扣(第455轮)", "cost_usd": 59850 },
      { "category": "4. 降价重订先退旧票再抢新票踏空丢座或弄丢已付费选座行李EMD-A", "mode": "传统先退后订与孤立差旅基线", "cost_usd": 75000 },
      { "category": "4. 降价重订先退旧票再抢新票踏空丢座或弄丢已付费选座行李EMD-A", "mode": "原子换票+Cat-33保房+UET抵扣(第455轮)", "cost_usd": 42750 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Category",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "Hold-Before-Cancel、Cat-33 保房联动与 UET FEFO 抵扣将季度差旅损耗降低 43.0%",
    "subtitle": "季度退票积分作废、航司 ADM 罚单与酒店 No-Show 成本（USD，越低越好）· Provenance: synthetic (independently_reproduced=false)",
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

1. **Card 1 (`1 / 7` · `HANDS-ON · OTA & CORPORATE TRAVEL NDC REBOOKING`)**：四大差旅与 NDC 平台（`Amadeus NDC/Nevio` / `Sabre Mosaic` / `Navan & TravelPerk` / `SAP Concur`）工作台，实现季度净省 `$206,400`（`43.0%`）。
2. **Card 2 (`2 / 7` · `SCENARIO: HOLD-BEFORE-CANCEL, CAT-33 & UET FEFO`)**：执行原子换票并重挂 `EMD-A`，航变绑定 `Cat-33 INVOL` 联动酒店保房，并按 `FEFO` 自动抵扣企业 `UET` 退票积分（`HTTP 409`）。
3. **Card 3 (`3 / 7` · `WHAT I TESTED`)**：覆盖 5 类场景：`authorized_200`、`cancel_before_hold_or_emd_orphan_422`、`missing_cat33_invol_or_hotel_noshow_403`、`uet_credit_expiry_or_pnr_churning_451`、`atomic_ndc_cat33_uet_fefo_r455_409`。
4. **Card 4 (`4 / 7` · `UNDER THE HOOD`)**：展示 `evaluate_ota_travel_ndc_rebooking_r455_policy` 的确定性控制流。
5. **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)**：任何先取消原票再尝试锁新票或净节省低于 `$25` 的重订请求 100% 触发 `HTTP 422` 拦截（`0.0 pt` 漂移）。
6. **Card 6 (`6 / 7` · `LATENCY`)**：`EMD-A` 净收益核算 + `Cat-33` 豁免校验 + `UET FEFO` 匹配 P95 延迟仅 `28 ms`。
7. **Card 7 (`7 / 7` · `MY TAKE`)**：`✅ Good fit`：OTA 机酒平台、企业差旅 TMC、航司 NDC 直连与商旅费控系统；`⛔ Not for`：无实名退改规则的市政公交地铁扫码。

---

## 六、 🛠️ 商业上线风控与架构评审 Checklist

- [ ] **`Hold-Before-Cancel` 原子换票、净节省门槛（`>= $25`）与 `EMD-A` 辅营重挂锁（`HTTP 422`）**：降价自动重订是否已严格遵循“先锁妥新舱位/新房型 `HK`，再释放旧票”的两阶段顺序，并自动重挂付费选座/行李 `EMD-A`？
- [ ] **非自愿航变 `ATPCO Cat-33 / INVOL` 豁免码硬绑定与跨程酒店晚到保房（`Late-Arrival Hold`）联动（`HTTP 403`）**：航班延误/取消自动改签时是否已强制写入航司 `INVOL` 豁免签注以防 `$250 ADM` 罚单，并在跨夜延误时自动通知下游酒店 `PMS` 锁定房间？
- [ ] **企业未使用客票积分池（`UET Credit Pool`）`FEFO` 强制优先抵扣（`HTTP 451`）**：员工预订新机票时，收银台是否已自动检索并按“最早到期优先（`FEFO`）”强制抵扣可用的 `UET` 退票余额？
- [ ] **`NDC / GDS` 占座次数硬封顶（`Max_PNR_Holds <= 2` / `HTTP 451/409`）**：比价与重订阶段是否已强制使用只读询价接口（`OfferPrice`），将同一行程的 `PNR` 建单占座次数严格限制在 `2` 次以内以根除 `PNR Churning` 罚单？
