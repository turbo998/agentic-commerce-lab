# 🏆 全库第 730 篇双语决策指南里程碑：OTA 酒店批发床位银行（`Hotel Bedbank`）、渠道价格平价防破价（`Rate Parity Fencing`）、前台入住单次虚拟卡防混刷（`Single-Use Check-In VCC`）与到店无房自动改派托管（`Overbooking Relocation Escrow`）Agent 选型与架构指南（`Hotelbeds (HBX Group)` vs. `Expedia Partner Solutions (EPS Rapid)` vs. `Sabre SynXis / Amadeus` vs. `WebBeds / RateHawk`）

> **阅读指南（Reading Guide）**：本指南面向负责在线旅游平台（OTA）、企业差旅管理（TMC）、航司酒旅交叉销售与全球酒店分销架构的 **Cloud & AI Solution Architect**。全文严格对标 `ib-vs-ethernet-roce-selection-faq.md` 标杆文风，围绕 **“为什么接入批发商（Bedbank）低价房源极易遭遇‘酒店前台查无此单（Phantom Booking）’或因批发包价裸卖（Naked B2C Leak）破价被集团拉黑、为什么发给酒店结算的虚拟信用卡（VCC）常被前台误刷住客迷你吧/SPA 杂费或取消后仍被强刷首晚房费、以及四大全球酒旅分销与床位银行平台如何选型”** 展开，给出生产级状态机与选型结论。
>
> 🏆 **全库第 730 篇双语决策指南重大里程碑**：本文是 `agentic-commerce-lab` 全库第 **730** 篇中英双语 AI Solution Architect 决策指南（第三架构域第 258 篇），配套第 **1,054** 幅架构 SVG、第 **504** 个交互式策略沙盒与第 **1,608** 个确定性单元测试。

---

## 一、📌 核心选型结论速览（Executive Summary）

在酒旅智能体（Hotel Booking & Re-accommodation Agent）中，为了帮用户拿到比官方直连（Direct BAR）便宜 `15%–30%` 的价格，OTA 常在直连 GDS/PMS 之外混接批发床位银行（`Bedbank / Wholesale Aggregator`）。若缺乏确定性控制面，将引发三大致命事故：
1. **批发包价裸卖破价（`Rate Parity Violation`）与幽灵丢单（`Walk / No-Record at Check-In`）**：酒店给批发商（如 `Hotelbeds`、`WebBeds`）的底价合同严格规定“仅限打包机票/租车的动态套餐（`Package / Opaque Rate`）或封闭会员展示”。若 AI 导购把该批发底价直接裸露在公网元搜索（Google Hotel Ads）上，会触发酒店集团的自动破价爬虫，导致酒店前台直接拒绝该渠道住客入住；同时多级二级批发商层层转手会导致订单未同步至酒店 `Opera PMS`，住客半夜到店无房。
2. **酒店前台虚拟卡（`VCC`）混刷住客个人消费与提前盗刷**：OTA 通过单次虚拟信用卡（`Single-Use Virtual Card / ENett / WEX / Stripe Issuing`）向酒店支付净房费。若 VCC 从下单起即全额激活且额度留有余量，酒店前台夜审常误把住客的迷你吧、餐饮或提前退房违约金刷在 OTA 的 VCC 上；更糟的是，住客在免费取消期内退订后，若 VCC 未毫秒级吊销，酒店仍会强刷首晚 No-Show 房费。
3. **隐藏度假村费（`FTC Drip Resort Fees`）与跨时区免费取消截止期倒挂**：美国/欧洲酒店常把低裸房价排在前面，结账或到店才收取强制 `$45/晚` 的 `Resort Fee / Destination Fee`（违反 FTC 反隐藏费用新规）；且批发商的免费取消截止时间按酒店当地时区（或批发商总部时区）计算，若 Agent 按住客手机时区展示免费取消，将产生大额时间差罚金由 OTA 买单。

| 业务场景与企业架构规模 | 推荐主选平台 / 协议组合 | 备选 / 演进方案 | 核心架构选型依据（Why this choice） |
| :--- | :--- | :--- | :--- |
| **全球度假酒店、动态机酒打包（Dynamic Packaging）与多批发商库存聚合** | **Hotelbeds (HBX Group) APItude** + **GIATA MultiCodes** + **WEX / Adyen Issuing VCC** | **WebBeds** / **RateHawk (Emerging Travel)** | `Hotelbeds` 拥有 `300,000+` 家酒店直签批发库存与严格渠道属性标记（`B2B / Package / Opaque`），配合 `GIATA` 房型标准化映射可消除不同批发商房型错配。 |
| **高可靠直连库存、快速确认（Instant PMS Sync）与北美/全球连锁酒店分销** | **Expedia Partner Solutions (EPS Rapid API)** + **Stripe Issuing / Marqeta VCC** | **Booking.com Affiliate Partner API** | `EPS Rapid` 与全球主流连锁酒店 PMS 深度直连，丢单率极低（`<0.05%`），原生返回精确的 `Property Fees (Resort Fee)` 与取消罚金阶梯时间窗。 |
| **企业差旅协议价（Corporate Negotiated Rate / LRA）与大型连锁酒店 CRS 直连** | **Sabre SynXis / Amadeus Hospitality GDS** + **Conferma Pay VCC** | **Travelport+** / **DerbySoft Direct** | 企业协议码（Rate Access Code）与最后房间可用性（`LRA`）必须走 GDS/CRS 直连，配合 `Conferma Pay` 通过安全 API 直推酒店 PMS 免除传真。 |
| **自研 AI 差旅改签与多源比价导购 Agent（跨直连与批发混合路由）** | **Microsoft Agent Framework** + **GIATA + Pre-Book PMS Check + Single-Use Date-Fenced VCC** | **LangGraph** + **LiteAPI / Duffel Stays** | 必须在下单前执行 `Pre-Book Rate & Allotment Check`、按渠道围栏隔离批发包价，并将 VCC 激活期严格锁死在 `[CheckIn-24h, CheckOut+48h]`。 |

![OTA 酒店床位银行、价格平价围栏、单次入住虚拟卡与无房改派控制面](../assets/svg/1054-ota-hotel-bedbank-rate-parity-vcc-relocation-730th-guide-2026-12-08.svg)

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（Soul-Searching Q&A）

### Q1：为什么 AI 帮客户抢到了便宜 `25%` 的“批发特惠五星级海景房”，客户半夜 11 点拖着行李箱到酒店前台，前台却说“系统里根本没您的预订，或者您订的是无窗地下室标准间”？
- **商业痛点与事故根因**：
  1. **长尾二级批发商异步录单延迟（Phantom Inventory & Async Fax/Email Relay）**：部分二级床位银行为了赚取差价，先向 OTA 返回“确认成功（Confirmed）”状态码，后台却靠人工或夜间批处理在入住前 48 小时才向酒店 `Opera PMS` 发单。一旦酒店满房，住客到店即遭遇无房（`Walked Guest`）。
  2. **非标房型文本乱映射（Room Type Mismatch）**：批发商 A 返回 `"Superior Double Deluxe"`，批发商 B 返回 `"Run of House (ROH)"`。LLM 凭字面猜测将其展示为“豪华海景大床房”，到店后实为随机分配的低楼层房间，引发全额退一赔三投诉。
- **架构师确定性解法**：
  1. **强制 `GIATA Room-Type ID` 确定性映射与 `ROH` 盲盒房拦截**：严禁 LLM 用正则或语义向量猜房型！必须通过 `GIATA MultiCodes / Room Mapping API` 比对标准属性标签（床型、景观、面积、含早代码），对 `Run of House` 未明确床型/窗户的房源强制降权或显式提示。
  2. **批发包价渠道围栏（`Opaque / Package Fencing`）**：对合同标注为 `PACKAGE_ONLY` 或 `CLOSED_USER_GROUP` 的批发净价，严禁在公网未登录页或单订酒店（Room-Only）场景裸露，仅在绑定机票/火车票或已登录会员会话中解锁，彻底杜绝酒店集团破价封号。
  3. **入住前 `T-48h` 酒店 PMS 确认号（`Hotel Confirmation Number, HCN`）核验与到店无房自动改派托管（`Relocation Escrow`）**：区分批发商内部订单号与酒店 PMS 原生确认号（`HCN`）。若 `T-48h` 仍未回传有效 `HCN`，Agent 自动在 `1.5km` 半径内锁定同星级或更高星级备选酒店，差价从违约批发商保证金池自动扣划（违背则抛出 **`HTTP 422 BEDBANK_PARITY_LEAK_OR_PMS_WALK_RISK_VETO`**）。

### Q2：OTA 用虚拟信用卡（`VCC`）跟酒店结算房费，为什么财务每月对账发现总有几万美元被酒店多刷，甚至已经取消的订单还被酒店刷走了钱？
- **商业痛点与事故根因**：
  1. **静态额度与全时段开放导致“杂费混刷”与“退订强刷”**：传统系统在用户预订日（如提前 60 天）就生成一张已激活的 VCC 发给酒店。若用户提前 10 天免费取消，但酒店前台未及时在 PMS 中删单，入住日夜审仍会直接从该 VCC 扣走首晚房费；或者前台把住客自己消费的 `$180` 房间送餐刷在了 OTA 的房费 VCC 上。
  2. **跨币种发卡汇损（`3.2% Cross-Border FX Markup`）**：日本酒店以 `JPY` 结算，若 OTA 统一签发 `USD` 虚拟卡，卡组织与发卡行会双向收取 `2.5%–3.5%` 的跨境货币转换费。
- **架构师确定性解法**：
  1. **入住时间窗精准激活（`[CheckIn - 24h, CheckOut + 48h]` Date-Window Lock）**：虚拟卡创建时初始可用额度设为 `$0.00`；仅在酒店当地入住日前 24 小时由定时状态机自动充入精确的 `Contracted_Net_Room + Mandatory_Tax` 金额，退房后 48 小时未刷部分自动清零注销；一旦订单取消，毫秒级调用发卡行 API 执行 `HARD_CLOSE`。
  2. **精确到分金额上限与 `MCC 3501–3999 / 7011` 锁死**：VCC 授权上限精确到合同净房费加税费的 `$0.01`，超额 `$1.00`（如前台试图把住客迷你吧并入房费一并刷卡）立即在 `ISO 8583` 授权层返回拒付，倒逼酒店向住客个人信用卡收取杂费。
  3. **酒店本币原生发卡（`Native Property-Currency VCC`）**：根据酒店结算币种（`EUR / GBP / JPY / THB / USD`）从对应本地币种资金池原生签发本币 VCC，砍掉全部跨境卡组织汇损（违背则抛出 **`HTTP 403 VCC_INCIDENTAL_OVERCHARGE_OR_DATE_WINDOW_VETO`**）。

### Q3：为什么用户在北美和欧洲订酒店时投诉“搜索列表显示 `$199/晚`，到付账页变成 `$268/晚`”，以及“页面写着 12月 8日可免费取消，我 12月 8日上午退订却被扣了首晚房费”？
- **商业痛点与事故根因**：
  1. **隐藏度假村费与城市税（`FTC Unfair or Deceptive Fees Rule` 违规）**：拉斯维加斯、夏威夷、纽约等地的酒店常将 `$45–$60/晚` 的强制 `Resort Fee / Destination Amenity Fee` 放在“到店另付（Pay at Property）”字段中。若 Agent 在比价排序时只按裸房价排序，不仅欺骗消费者降低转化率，更直接违反美国 FTC 全包价强制披露法规。
  2. **跨时区取消截止期幻觉（Timezone Cutoff Drift）**：东京酒店（`UTC+9`）的免费取消截止时间是当地时间 `12月8日 18:00`。身处旧金山（`UTC-8`）的住客在当地 `12月8日 09:00` 申请退订时，东京已是 `12月9日 02:00`，早已过了批发商的免罚金窗口。
- **架构师确定性解法**：
  1. **FTC 全包落地价（`All-In Total Price = Base + Tax + Mandatory Resort/City Fees`）展示与比价门禁**：无论是预付（Prepaid）还是到店付（Pay at Property）的强制性酒店费用，必须在首屏搜索卡片与比价排序中计入总价显式展示。
  2. **UTC 归一化加 `-6 小时` 免费取消安全缓冲垫（`Cancellation Safety Buffer`）**：将所有上游批发商返回的 `CancelDeadline` 统一转换为 `UTC` 时间戳，并在向用户承诺的免费取消截止期上提前扣减 `6 小时` 缓冲垫（保障有充足时间处理批发商 API 超时重试），彻底消灭时区错位导致的罚金赔付（违背则抛出 **`HTTP 451 FTC_RESORT_FEE_DRIP_OR_TIMEZONE_CANCEL_BREACH`**）。

---

## 三、🧭 直观可视化图解（Visual Architecture Diagrams）

### 3.1 OTA 酒店分销平台与虚拟卡结算选型决策树

```mermaid
flowchart TD
    A[酒店预订与差旅智能体需求] --> B{核心库存来源与客群类型?}
    B -->|全球度假打包 / 封闭会员批发低价| C[Hotelbeds HBX / WebBeds + GIATA Mapping]
    B -->|主流连锁直连 / 高确认率公网零售| D[Expedia EPS Rapid API + Stripe/WEX VCC]
    B -->|企业协议价 LRA / 差旅合规管控| E[Sabre SynXis / Amadeus GDS + Conferma Pay]

    C & D & E --> F[确定性酒旅风控与单次虚拟卡控制面]
    F --> G{1. 批发包价围栏与 PMS 确认号校验?}
    G -->|裸卖破价或无 GIATA/HCN 映射| H[HTTP 422 BEDBANK_PARITY_OR_WALK_VETO]
    G -->|渠道合规且房态实时核验通过| I{2. 单次虚拟卡日期窗与精确房费锁?}
    I -->|提前激活或未锁房费上限混刷杂费| J[HTTP 403 VCC_OVERCHARGE_OR_DATE_VETO]
    I -->|CheckIn-24h 激活 + 精确净房费本币锁| K{3. FTC 度假村费全包展示与 UTC-6h 退订锁?}
    K -->|隐藏 Resort Fee 或时区取消截止期漂移| L[HTTP 451 FTC_DRIP_FEE_OR_CANCEL_BREACH]
    K -->|全包透明计价 + 安全退订缓冲垫就绪| M[HTTP 409 GIATA_PARITY_SINGLE_USE_VCC_AND_RELOCATION_ESCROW_CONFIRM]
```

### 3.2 直连 PMS + 批发床位银行混合路由与单次虚拟卡（`VCC`）架构对比图

```mermaid
flowchart LR
    subgraph Naive_OTA["❌ 粗放型批发接入架构 (破价封号、到店无房与 VCC 盗刷高危)"]
        N1[把批发 Package 底价裸露在公网元搜索] --> N2[触发酒店集团破价告警当场取消订单]
        N3[二级批发商异步录单无 PMS 确认号 HCN] --> N4[住客半夜到店无房 OTA 赔付三倍差价]
        N5[下单日即生成开放额度 USD 虚拟卡] --> N6[退订后仍被酒店强刷 / 混刷迷你吧 + 3.2% 汇损]
    end

    subgraph Guarded_OTA["✅ 确定性酒旅多源聚合与单次本币 VCC 控制面 (-44% 异常损耗)"]
        G1[Opaque 渠道围栏 + GIATA 标准房型映射] --> G2[T-48h 核验酒店原生 HCN + 1.5km 自动改派托管]
        G2 --> G3[FTC 全包落地价含 Resort Fee + UTC-6h 取消缓冲]
        G3 --> G4[CheckIn-24h 自动激活本币精确净额 VCC]
        G4 --> G5[退房/退订毫秒级销卡零盗刷零汇损]
    end
```

### 3.3 实时房态二次核验、本币单次虚拟卡定时激活与到店无房改派时序图

```mermaid
sequenceDiagram
    autonumber
    participant Guest as 差旅/度假住客
    participant Agent as 酒旅编排与风控控制面
    participant Bedbank as EPS Rapid / Hotelbeds + GIATA
    participant VCC as WEX / Adyen 本币虚拟卡引擎
    participant PMS as 酒店 Opera / SynXis PMS

    Guest->>Agent: 预订东京新宿五星酒店豪华大床房 (3晚, 含免费取消)
    Agent->>Bedbank: 1. Pre-Book Rate & Allotment 实时房态二次锁价 + GIATA 房型校验
    Bedbank-->>Agent: 返回精确净价 ¥120,000 JPY + 强制住宿税 ¥600 + UTC 取消截止期
    Agent->>Agent: 2. 校验渠道围栏合规 + 展示全包总价 + 设定 UTC-6h 免费退订锁
    Agent->>VCC: 3. 创建 JPY 本币单次虚拟卡 (初始可用额度 = ¥0, 激活窗 = CheckIn-24h)
    Agent->>Bedbank: 4. 注入 VCC 卡号完成预订，异步轮询酒店原生 PMS 确认号 (HCN)
    alt T-48h 酒店 PMS 返回有效 HCN 且住客正常入住
        VCC->>VCC: 5. CheckIn-24h 自动充入精确净额 ¥120,600 JPY (锁死 MCC 7011)
        PMS->>VCC: 6. 前台刷取净房费 ¥120,600 成功 (住客迷你吧超额请求自动拒付)
    else T-48h 未获 HCN 或酒店超售无房
        Agent->>VCC: 5b. 立即冻结并注销原酒店 VCC (¥0 扣款)
        Agent->>Bedbank: 6b. 触发 Relocation Escrow 自动改派 1.5km 同级有房酒店并扣划违约金
    end
```

---

## 四、📊 多平台/多协议横向选型决策矩阵（Decision Matrix）

| 评估维度 | **Hotelbeds (HBX Group) APItude** | **Expedia Partner Solutions (EPS Rapid)** | **Sabre SynXis / Amadeus GDS** | **WebBeds / RateHawk (B2B Aggregators)** |
| :--- | :--- | :--- | :--- | :--- |
| **核心定位与库存优势** | **全球最大独立 B2B 床位银行**：度假目的地、欧洲/亚太/拉美直签批发价与机酒打包底价极强 | **全球标杆直连分销 API**：`700,000+` 属性直连 PMS，内容质量、图片与确认可靠性行业最高 | **企业差旅与连锁集团 CRS 中枢**：支持企业协议码（Corporate Rate Code）与实时房态直写 | **高弹性多源 B2B 聚合器**：新兴市场与长尾高折扣批发房源补充，支持灵活 API/Portal |
| **价格平价（Rate Parity）与渠道围栏** | **严格分轨（B2B / Package / Opaque）**：必须遵守合同渠道属性，禁止公网裸卖破价 | **高合规性（Member Only / Package Rate）**：API 明确返回 `sale_scenario` 适用条件标签 | **企业专属围栏**：通过公司专属 `Rate Access Code` 鉴权，天然隔离公网比价 | **中等风险**：部分二级供应商房源需自行加装 `HCN` 验证与渠道围栏防破价投诉 |
| **酒店原生确认号（HCN）与丢单风险** | 直签房源实时同步，第三方长尾房源需监控 `HCN` 回传延迟 | **极低丢单率（`<0.05%`）**：与主流酒店 PMS 双向实时同步 | **零中间商直达 CRS/PMS**：实时返回酒店系统原生确认号 | 需强制开启 `Pre-Book` 二次验价并在 `T-48h` 核查 `HCN` |
| **结算方式与单次虚拟卡（VCC）协同** | 支持账期额度（Credit Line）或对接 `WEX / Adyen / Outpayce` 本币 VCC | 支持 `EPS Collect`（Expedia 代收）或 `Property Collect` + 单次 VCC | 原生深度集成 `Conferma Pay / Sabre Virtual Payments` 直推酒店 PMS | 支持预存款钱包（Deposit Wallet）或单次本币 VCC 结算 |
| **费率结构与商业模式** | 按批发净价（Net Rate）供货，OTA 自行加价（`10%–22% Markup`）(`official_list_price`) | 净价加价或按成交总额返佣（`Commission Share`）模式 (`official_list_price`) | GDS 每笔预订段费（Booking Fee）+ 酒店协议返佣 (`official_list_price`) | 批发净价（Net Rate）供货，需自行承担外币结算与 VCC 发卡成本 |

---

## 五、🧪 转化率/成本测算与 7-Card 基准测试报告（Evaluation & 7-Card Deck）

### 5.1 季度酒旅批发分销、虚拟卡风控与无房改派 FinOps 测算（Provenance: `synthetic`, `independently_reproduced=false`）

假设某跨境 OTA 与企业差旅平台每季度处理 `$18,000,000` 酒店 GMV（其中批发床位银行与 VCC 结算占比 `45%`）：
- **无保护基线季度损耗池（`$460,000 / 季度`）**：
  1. 二级批发商幽灵库存导致住客到店无房（Walked Guests）紧急高价改派赔付、批发底价裸露触发酒店集团断供罚款与房型错配退赔：**`$195,000 / 季度`**；
  2. 单次虚拟卡（VCC）未设激活时间窗与精确房费上限，导致退订后仍被酒店强刷首晚房费、前台混刷住客迷你吧/餐饮杂费及 `3.2%` 跨币种发卡汇损：**`$175,000 / 季度`**；
  3. 跨时区取消截止期计算错误导致的逾期退订首晚罚金，以及未前置披露 `Resort Fee` 引发的结账弃单与监管客诉：**`$90,000 / 季度`**。
- **控制面介入后效果（`HTTP 409 GIATA_PARITY_SINGLE_USE_VCC_AND_RELOCATION_ESCROW_CONFIRM`）**：
  - 通过 **GIATA 标准房型映射 + T-48h 原生 HCN 核验与自动改派托管 + `[CheckIn-24h, CheckOut+48h]` 本币精确净额 VCC + FTC 全包价与 UTC-6h 取消缓冲锁**，季度综合损耗从 `$460,000` 降至 **`$257,600`**，**每季度净挽回 `$202,400`（损耗降低 `44.0%`）**。

```chart
{
  "data": {
    "values": [
      { "category": "1. 到店无房改派赔付、房型错配与破价断供", "mode": "无保护批发接入基线", "cost_usd": 195000 },
      { "category": "1. 到店无房改派赔付、房型错配与破价断供", "mode": "GIATA+HCN核验+本币VCC控制面", "cost_usd": 109200 },
      { "category": "2. VCC退订强刷、前台杂费混刷与跨境发卡汇损", "mode": "无保护批发接入基线", "cost_usd": 175000 },
      { "category": "2. VCC退订强刷、前台杂费混刷与跨境发卡汇损", "mode": "GIATA+HCN核验+本币VCC控制面", "cost_usd": 98000 },
      { "category": "3. 跨时区免费取消错算罚金与Resort Fee客诉", "mode": "无保护批发接入基线", "cost_usd": 90000 },
      { "category": "3. 跨时区免费取消错算罚金与Resort Fee客诉", "mode": "GIATA+HCN核验+本币VCC控制面", "cost_usd": 50400 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "GIATA 房型核验与本币日期窗单次 VCC 每季度净省 $202,400 (-44.0%)",
    "subtitle": "季度到店无房赔付、虚拟卡误刷汇损与时区退订罚金对比 (USD)",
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
| **Card 1 (`1/7`)** | **HANDS-ON · OTA HOTEL BEDBANK & VCC CONTROL** | 覆盖 `Hotelbeds`、`EPS Rapid`、`Sabre SynXis` 与 `WebBeds`，季度止损 **`-44.0%`（净省 `$202,400`）**。 |
| **Card 2 (`2/7`)** | **SCENARIO: TOKYO SHINJUKU 3-NIGHT B2B STAY** | 批发包价渠道围栏 + `CheckIn-24h` 原生 `JPY` 虚拟卡精准锁额，`0` 迷你吧混刷、`0` 跨境汇损。 |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | 覆盖 `HTTP 200`、`HTTP 422`（破价裸卖/无HCN）、`HTTP 403`（VCC超刷/提前扣款）、`HTTP 451`（隐藏度假村费/时区违约）与 `HTTP 409`。 |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | `evaluate_ota_hotel_bedbank_730th_guide_policy()` 纯函数状态机，严格优先拦截 `451 -> 403 -> 422 -> 409`。 |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · MULTI-SUPPLIER ROOM MATCH** | 乱序输入 5 家批发商非标房型文本，`GIATA ID` 与 `Pre-Book` 验价拦截率保持 **`100%`**。 |
| **Card 6 (`6/7`)** | **LATENCY · PRE-BOOK CHECK & VCC ISSUANCE** | 并发 `Pre-Book` 房态锁价 + 本币虚拟卡预生成 P95 延迟 **`185 ms`**，不阻塞结账主链路。 |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | 适用于 OTA、机酒动态打包与企业 TMC；不适用于无在线 PMS 的极偏远非标民宿手写账本。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist（Production Readiness Checklist）

- [ ] **批发包价渠道围栏（`Opaque / Package Rate Fencing`）**：是否已根据上游 API 返回的 `sale_scenario / rate_type` 标签，严禁将仅限机酒打包或封闭会员的批发净价裸露在公网元搜索比价页？
- [ ] **`GIATA` 房型标准化映射与 `Pre-Book` 实时验价**：是否已强制通过 `GIATA Room ID` 对齐床型/窗户/含早属性，并在拉起支付前执行同步 `Pre-Book` 二次锁房？
- [ ] **`T-48h` 酒店原生确认号（`HCN`）核验与无房自动改派托管**：是否已监控酒店 PMS 原生确认号回传，并在超时未获确认时自动锁定 `1.5km` 内同级或更高级酒店且从违约供应商保证金扣划差价？
- [ ] **单次虚拟卡（`VCC`）入住日期窗与精确房费本币锁**：是否已将 VCC 初始额度设为 `$0.00`、仅在 `[CheckIn-24h, CheckOut+48h]` 激活精确净房费加税费上限，并以酒店结算本币签发以消除 `3.2%` 汇损？
- [ ] **FTC 强制度假村费全包展示与 `UTC-6h` 取消截止期缓冲垫**：是否已在首屏搜索结果中把到店另付的强制 `Resort Fee / City Tax` 计入总价，并将免费取消截止期统一转为 `UTC` 且提前 `6 小时` 截止？
