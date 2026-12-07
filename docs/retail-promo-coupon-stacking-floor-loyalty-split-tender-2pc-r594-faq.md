# 全渠道零售促销优惠券防叠加穿仓（`Anti-Coupon-Stacking Margin Floor`）、找券浏览器插件爆破防御与“会员积分 + 法币”混合支付两阶段事务（`Split-Tender 2PC Saga`）Agent 选型对比实战指南：`Talon.One / Voucherify` vs. `Shopify Functions Discount API` vs. `Salesforce Commerce Promotions + Antavo` vs. `SAP Omnichannel Promotion Pricing (OPP)` 横向选型与确定性控制面架构

> **语言切换 / Language**: **中文 (当前)** | **[English (`retail-promo-coupon-stacking-floor-loyalty-split-tender-2pc-r594-faq.en.md`)](retail-promo-coupon-stacking-floor-loyalty-split-tender-2pc-r594-faq.en.md)**  
> **端到端导航**: **[📚 SA 决策指南总目录（713 篇双语 FAQ）](index.md)** · **[🚀 交互式架构工作台（487 个策略沙盒）](../live-demo.html)** · **[📊 7-Card 基准测试卡片组](../benchmark-cards.html)**  
> **本轮里程碑**: **第 594 轮研究 · 全库第 713 篇双语 SA 决策指南（第三域第 253 篇）· 全库第 1,037 张架构 SVG · 第 487 个交互式策略沙盒 · 第 1,591 项确定性单元测试**

![Retail Promo Stacking Floor, Anti-Coupon-Scraper & Loyalty-Fiat Split-Tender 2PC Control Plane](../assets/svg/1037-retail-promo-coupon-stacking-floor-loyalty-split-tender-2pc-r594-2026-12-08.svg)

---

## 📌 一、核心选型结论速览（Executive Summary）

在大促峰值（黑五网一、双11、品牌周年庆）与日常 AI 导购促单中，**动态促销引擎（`Promotion Engine`）**与**会员积分混合支付（`Loyalty Points + Fiat Split-Tender`）**是提升客单价与复购率的核心抓手。然而，当客服 Agent 具备“发放安抚立减券”权限、导购 Agent 具备“自动凑单满减”能力时，若缺乏确定性的**单品成本底线（`SKU COGS Floor`）与两阶段混合支付锁（`2PC`）**，将引爆三大致命资损事故：
1. **多券叠加“零元购”穿仓（`Unbounded Coupon Stacking Glitch`）**：运营配置了“全场 7 折自动满减”，营销发了“VIP 75 折码”，而智能客服又被买家套话发了一张“无门槛 `$50` 致歉代金券”——三者在购物车无限叠加，把一件进货成本（`Landed COGS`）`$95`、原价 `$200` 的冲锋衣算成了 **`$8.00`**！一旦被羊毛党发到小红书/Reddit/TikTok，自动化抢购机器人在 12 分钟内即可搬空整座仓库；
2. **“积分 + 银行卡”混合支付非原子扣减导致“卡拒付、积分被吞”（`Split-Tender Points Stranding`）**：买家购买 `$100` 商品，使用 `5,000 积分（抵 $50）+ 信用卡支付 $50`。若系统先调用积分服务实扣 `5,000` 积分，随后调用 `Stripe` 扣 `$50` 银行卡时因余额不足或 `3DS2` 失败报错（`HTTP 402`），订单创建失败但买家账户里的 `5,000` 积分已蒸发，瞬间打爆客服电话；
3. **浏览器找券插件（`Honey / CapitalOne Shopping`）爆破内部员工/KOL 静态大额码与“骗积分秒退货”套现**：使用静态好记的字符串（如 `VIP40 / STAFF50`）作为专属折扣码，被找券插件共享给全网原本准备正价下单的自然流量买家，白白损耗 `18%` 毛利；或买家买 `$1,000` 商品立刻获得 `$100` 返利积分、下一秒用积分换购礼品卡提现后将原 `$1,000` 订单全额退货！

| 业务场景与企业分层 | 首选促销与积分交易底座 | 备选/互补方案 | 核心架构选型依据（架构师一眼拍板） |
|---|---|---|---|
| **MACH 可组合电商、多商户平台与全球超级 App（高定制互斥规则与托管积分账本）** | **`Talon.One / Voucherify`** | `Eagle Eye AIR` | 原生提供毫秒级活动互斥矩阵（`Campaign Exclusivity Stack`）、单品 `COGS` 破底熔断锁、单用户身份绑定动态加密券，以及支持 `Pending -> Active -> Redeemed` 三态托管的原子积分总账。 |
| **Shopify Plus 高并发品牌独立站（大促秒杀零外部网络 RTT 算价）** | **`Shopify Functions (Discount & Cart Transform API)`** | `Yotpo Loyalty + Shopify Plus` | 将促销叠加规则与 `SKU COGS` 保底公式编译为确定性 **`Rust / WebAssembly (Wasm)`** 模块，直接在 Shopify 结账内核以 **`< 5ms`** 执行，彻底杜绝外部促销 API 超时导致结账崩溃。 |
| **大型全渠道品牌（深度绑定 Salesforce Commerce Cloud 与多层级会员体系）** | **`Salesforce Commerce Promotions` + `Antavo Enterprise Loyalty`** | `Annex Cloud + SFCC` | 原生支持按 `Class (Order / Product / Shipping)` 严格限制每类最多命中 1 条促销，联动 `Antavo` 退货冷静期冻结积分池（`Escrow Pending Points`）。 |
| **超大型连锁商超、百货与便利店（线上 App 与线下 `3,000+` 门店 POS 收银机同价同促）** | **`SAP Omnichannel Promotion Pricing (OPP)`** | `GK Software OmniPOS` | 唯一能将同一套复杂组合促销（如“买第 2 件半价 + 会员日积分翻倍”）同步下发至数千家断网边缘 POS 收银机与云端 AI 导购的企业级引擎。 |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（The Tough Questions）

### Q1：大促期间往往有几十个部门同时配券（品类满减、新人券、直播间口令、客服补偿券）。怎么从底层数学上保证“无论运营怎么配错规则，任何一件商品的最终成交价绝对不会跌破进货成本价”？
* **商业痛点与多头配券失控**：
  在大促高压下，靠人工检查 200 条促销规则之间的两两互斥关系（$200 \times 199 / 2 = 19,900$ 种组合）必定百密一疏。尤其是当百分比折扣与固定金额立减券混用时，极易算出 `$0.01` 甚至负数价格。
* **架构师确定性解法（`Wasm Pre-Commit SKU COGS Floor + 3-Bucket Mutually Exclusive Class` · `HTTP 403`）**：
  1. **三级互斥桶（`Exclusivity Buckets`）与最优单券择一（`Best-Deal Selection`）**：将全站所有优惠强制归入三个正交桶：`[Bucket A: 单品级折扣]`、`[Bucket B: 整单满减/优惠码]`、`[Bucket C: 运费减免]`。每个桶在单笔订单中**最多允许生效 1 条**（自动为买家挑选减免金额最大的那 1 条，严禁同桶多码叠加），且客服补偿券标记为 `Non_Stackable = true`；
  2. **结账内核 `Wasm` 级单品到岸成本底线熔断器（`Hard SKU Landed-COGS Floor`）**：在生成最终 `UCP Checkout Hash` 前，运行独立于营销规则之外的硬性守恒算子：
     $$\forall i \in \text{Cart},\quad \text{Final\_Line\_Unit\_Price}_i \ge \text{SKU\_Landed\_COGS}_i \times (1 + \theta_{\text{min\_margin}})$$
     （除带有 CFO 数字签名的特定清仓批次 `Clearance_Override_Token` 外，默认 $\theta_{\text{min\_margin}} = 8\%$）。一旦任何促销叠加导致行项目折后单价击穿 `1.08 × COGS` 或整单总折扣率 `> 50%`，立即触发 `HTTP 403 UNBOUNDED_COUPON_STACKING_BELOW_SKU_COGS_FLOOR_VETO` 拦截并锁死该异常券码！

### Q2：买家结账时用了“会员积分 + 储值礼品卡 + 信用卡”三种支付方式组合（`Split-Tender`）。如果积分和礼品卡扣成功了，最后一步信用卡密码输错或余额不足失败了，怎么保证积分和礼品卡余额 100% 瞬间退回？
* **商业痛点与分布式扣款半死不活**：
  会员积分通常在 CRM/营销库，礼品卡在预付卡系统，信用卡在外部 PSP（Stripe/Adyen）。如果采用“先实扣积分 → 再实扣信用卡”的串行裸调用，一旦网络抖动或信用卡拒付，买家看着积分变成 `0` 却没买到东西，重拍一单又没积分可用，直接放弃购买。
* **架构师确定性解法（`Reserve-Points -> Auth-Fiat -> Atomic Commit/Release 2PC Saga` · `HTTP 422`）**：
  1. **严禁直接 `Deduct` 实扣，第一阶段统一执行带 `15m TTL` 的预冻结（`Phase-1 Escrow Reserve`）**：当买家点击支付时，协调器先向积分账本与礼品卡账本发起幂等冻结指令 `HoldPoints(order_id, pts=5000, ttl=900s)`——此时积分从 `Available` 移入 `Reserved_In_Checkout`，尚未核销；
  2. **第二阶段法币授权联动提交或 `<50ms` 同步释放**：接着调用 `Stripe / Adyen` 对剩余法币差额执行信用卡 `Authorize`：
     - **若法币授权成功**：协调器并发下发 `CommitPointsHold(order_id)` 与 `CaptureFiat(order_id)`；
     - **若法币授权被拒（`Card Declined`）或 `15分钟` 超时未完成 `3DS2`**：协调器在 `<50ms` 内同步执行补偿指令 `ReleasePointsHold(order_id)`，买家刷新购物车即刻看到 `5,000` 积分完好无损可换张银行卡继续支付（任何无两阶段预冻结的混合扣款直接触发 `HTTP 422 NON_ATOMIC_LOYALTY_FIAT_SPLIT_TENDER_POINTS_LOSS_VETO`）。

### Q3：Honey 等浏览器自动找券插件会在结账页自动遍历测试几百个网红/员工折扣码；还有黑产下单拿完返利积分立刻用掉然后退货。怎么彻底封堵这两大出血点？
* **商业痛点与公开静态码泛滥**：
  只要发行不绑定身份的静态短码（如 `SUMMER30`），10 分钟内就会被插件抓取并自动填进每一个原本愿意付全价的结账框里，变成全员普降。
* **架构师确定性解法（`Identity-Bound Cryptographic Coupon + 30-Day Return-Window Points Vesting` · `HTTP 451`）**：
  1. **全面废除大额静态公码，强制签发身份绑定单次加密券（`HMAC-Bound Single-Use Code`）与试探限流**：凡是折扣力度 `> 10%` 的专属优惠，严禁使用静态口令，一律通过 `Talon.One / Voucherify` 实时生成绑定唯一 `buyer_id / email_hash` 的单次加密令牌（他人或插件盗刷直接报身份不匹配），同时在网关层对优惠码输入框实施滑动窗口限流（`<= 3 次错误尝试 / 10 分钟`，阻断插件字典爆破）；
  2. **返利积分 `30 天` 退货期托管归属制（`Pending Points Vesting Escrow`）**：订单付款成功瞬间，赠送的积分仅记入 **`Pending_Points`（待归属冻结态，不可消费提现）**；唯有当承运商妥投且度过 `30 天` 法定无理由退货窗口未发生退货时，定时任务才将其转为 `Active_Spendable_Points`（若中途发生退货，直接从 `Pending_Points` 原地注销，实现 **`0%` 骗积分退货套现**，违规触发 `HTTP 451 LEAKED_STATIC_VIP_COUPON_SCRAPER_OR_UNVESTED_POINTS_CASH_OUT_BREACH`）。

---

## 🧭 三、直观可视化图解（Visual Architecture & Flows）

### 3.1 全渠道促销引擎与会员积分混合支付底座选型决策树

```mermaid
flowchart TD
    A["🎟️ 零售商建设全渠道促销防穿仓与会员积分混合支付架构"] --> B{"当前电商技术栈、<br/>门店规模与核心诉求?"}
    B -- "MACH 可组合架构 / 多商户平台 / 全球 App<br/>需复杂互斥矩阵与三态托管积分账本" --> C["✅ 选型一: Talon.One / Voucherify<br/>毫秒级活动互斥桶 + SKU COGS 底线锁 + Pending 积分"]
    B -- "Shopify Plus 独立站高并发大促秒杀<br/>需零外部网络延迟 (<5ms) 内核算价" --> D["✅ 选型二: Shopify Functions (Rust / Wasm)<br/>在结账内核直接运行 Wasm 折扣 AST 与成本熔断"]
    B -- "大型全渠道品牌已采用 Salesforce Commerce<br/>需多层级会员权益与退货积分回滚" --> E["✅ 选型三: Salesforce Promotions + Antavo<br/>原生 Order/Product/Shipping 互斥类 + 托管积分池"]
    B -- "3,000+ 实体门店连锁商超与百货<br/>需线上导购与线下断网 POS 收银机绝对同价" --> F["✅ 选型四: SAP Omnichannel Promo Pricing (OPP)<br/>云边一体促销规则同步 + 统一主数据算价"]

    style C fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style D fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style E fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style F fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 `Wasm` 成本底线熔断、防插件爆破与“积分 + 法币”两阶段事务架构图

```mermaid
flowchart LR
    subgraph Guard ["1. 边缘防爆破与身份验券层"]
        G1["优惠码试探限流 (<=3次/10m)<br/>阻断 Honey 插件字典遍历"]
        G2["身份绑定 HMAC 单次券 (HTTP 451)<br/>校验 Coupon.buyer_id == Session.user"]
    end

    subgraph Engine ["2. 确定性促销保底与 2PC 协调控制面"]
        E1["三桶互斥与 COGS 熔断 (HTTP 403)<br/>折后单价 >= 1.08 * Landed_COGS"]
        E2["混合支付 2PC 协调器 (HTTP 422)<br/>1. 冻结积分 -> 2. 授权法币 -> 3. 提交"]
        E3["30天积分归属托管锁<br/>妥投满 30天无退货才转 Active"]
    end

    subgraph Ledgers ["3. 积分总账与法币支付网关"]
        L1["会员积分与储值卡账本<br/>Available / Reserved / Pending"]
        L2["Stripe SPT / Adyen 法币网关<br/>失败 <50ms 触发积分自动解冻"]
    end

    G1 --> G2 --> E1 --> E2 --> E3
    E2 --> L1
    E2 --> L2

    style Engine fill:#0f172a,stroke:#ec4899,color:#f8fafc
```

### 3.3 促销成本底线校验、“积分+银行卡”两阶段提交与失败回滚时序图

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as 买家 / 导购 Agent
    participant Promo as Wasm 促销与 COGS 保底引擎
    participant Saga as Split-Tender 2PC 协调器
    participant Loyalty as 会员积分账本 (Talon.One / Antavo)
    participant PSP as 法币网关 (Stripe / Adyen)

    Buyer->>Promo: 1. 提交 $200 冲锋衣购物车并申请叠加促销码 + 5,000 积分 ($50)
    Promo->>Promo: 2. 校验 Coupon 身份绑定与频次限制 (HTTP 451 防插件盗刷)
    Promo->>Promo: 3. 执行三桶互斥并强校折后价 >= 1.08 * SKU_COGS ($102.60, HTTP 403 防穿仓)
    Promo->>Saga: 4. 锁定应付净额 $150 (其中 5,000 积分抵 $50 + 信用卡需付 $100)
    Saga->>Loyalty: 5. Phase 1: 预冻结 5,000 积分 (HoldPoints, TTL=15m, HTTP 422)
    Loyalty-->>Saga: 6. 返回积分冻结凭证 hold_pts_881
    Saga->>PSP: 7. Phase 2: 请求信用卡预授权 $100.00
    alt 信用卡余额不足或 3DS2 失败 (HTTP 402 Declined)
        PSP-->>Saga: 8a. 返回 Card_Declined
        Saga->>Loyalty: 8b. 立即执行 ReleasePointsHold(hold_pts_881) (<50ms 秒级退回积分!)
        Saga-->>Buyer: 8c. 提示更换银行卡，5,000 积分完好保留
    else 信用卡授权成功 (Authorized)
        PSP-->>Saga: 9a. 返回法币授权成功
        Saga->>Loyalty: 9b. 提交核销 5,000 积分，并将本单新赠积分记入 30天 Pending_Escrow (HTTP 409)
    end
```

---

## 📊 四、全渠道促销引擎与会员积分底座四大平台横向选型决策矩阵

| 评估维度 | `Talon.One / Voucherify` | `Shopify Functions` (`Rust / Wasm`) | `Salesforce Commerce` (`+ Antavo Loyalty`) | `SAP Omnichannel Promo Pricing (OPP)` |
|---|---|---|---|---|
| **核心适用客群** | MACH 可组合零售、多商户平台、出行/外卖 App | Shopify Plus 独立站与高并发潮牌秒杀 | 大型跨国消费品、奢侈品与复杂会员体系 | 拥有上千家实体门店的大型商超、百货 |
| **多券互斥与 `SKU COGS` 底线锁** | **原生支持细粒度活动优先级栈与单品成本底线** | **编译为 `<5ms` `Wasm` 字节码在结账内核强校验** | 原生 `Exclusivity (No / Class / Global)` 三级控制 | 基于 ERP 物料主数据成本价实时校验毛利 |
| **防找券插件爆破与身份绑券** | **原生支持百万级单次加密码生成与身份强绑定** | 结合 `Shopify Plus Checkout Extensions` 限流校验 | 支持客户分群（`Customer Groups`）专属私有码 | 支持会员卡号/动态二维码一码一核销 |
| **混合支付 `2PC` 与待归属积分** | **原生内置 `Pending -> Active` 托管积分账本** | 需结合 `GiftCard / Store Credit API` 编排 | `Antavo` 原生提供退货期冻结（`Holding Period`） | 与 `SAP CAR / S/4HANA` 财务总账强一致 |
| **官方参考成本 (`official_list_price`)** | 约 **`$1,500–$5,000+/月`**（按 API 调用阶梯） | **包含在 `Shopify Plus`（`$2,300+/月`）内** | 按 GMV 分成 + `Antavo` 年费（约 **`$60k+/年`**） | 企业级 `SAP S/4HANA & CAR` 许可 |

---

## 🧪 五、防穿仓/防吞分测算与 7-Card 基准测试报告（4:5 Portrait 标准映射）

> **数据来源与诚实性声明（Provenance Disclosure）**：
> - 各平台官方挂牌价格标注为 `official_list_price`；
> - 控制面拦截率与季度毛利保护收益由 `lab/webiq_commerce_demo.py` 中的确定性算子 `evaluate_retail_promo_loyalty_round594_policy` 生成（默认季度多券叠加击穿成本“零元购”穿仓损失、混合支付卡拒付吞没积分导致客诉流失、以及找券插件爆破内部静态码与骗积分退货套现风险池 `$470,000`），明确标注 `provenance = "synthetic"`、`independently_reproduced = False`。

```chart
{
  "data": {
    "values": [
      { "scenario": "1. 无 COGS 底线自由叠券 + 串行裸扣积分 + 静态公码", "category": "季度叠券穿仓、吞积分流失与插件盗刷损耗 ($K)", "value": 470.0 },
      { "scenario": "2. 仅设简单满减上限 (无 Wasm COGS 底线与 2PC 积分锁)", "category": "季度叠券穿仓、吞积分流失与插件盗刷损耗 ($K)", "value": 366.0 },
      { "scenario": "3. Wasm COGS 底线 + 混合支付 2PC + 30天待归属积分 (HTTP 409)", "category": "季度叠券穿仓、吞积分流失与插件盗刷损耗 ($K)", "value": 267.9 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "Wasm COGS 保底锁 + 混合支付 2PC 每季净省 $202.1K (-43%)",
    "subtitle": "Quarterly Promo Glitch Bleed, Stranded Points Churn & Coupon Scraping ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 视觉报告标准映射（`EvaluateRetailPromoLoyaltyRound594`）

| 卡片编号 | 卡片标题（Headline-as-Finding） | 核心定量/架构结论 |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · PROMO FLOOR & LOYALTY 2PC`)** | **Wasm 单品 COGS 底线熔断 + 积分法币 2PC 预冻结 + 30天待归属积分将季度损耗压降 43%（净省 `$202,100`）** | 在 `$470,000` 季度风险池基准下，通过 `HTTP 422 / 403 / 451` 三级门禁将净成本锁定在 `$267,900`（`mandate_token = "retail_promo_round594_optim_409"`）。 |
| **Card 2 (`2 / 7` · `SCENARIO: $200 JACKET GLITCH & SPLIT-TENDER`)** | **拦截 `$200` 冲锋衣叠券算成 `$8` 的穿仓事故，并在信用卡拒付 `<50ms` 内自动解冻 5,000 积分** | 动作判定：`Confirm`（`HTTP 409`），强制 `Net_Unit_Price >= 1.08 * SKU_COGS` 且赠送积分冻结 `30天` 防退货套现。 |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 组确定性门禁全覆盖：基线 `200`、非原子扣积分被吞 `422`、叠券击穿成本价 `403`、静态码被扒/积分秒退套现 `451`、最优 `409`** | 单元测试 `test_retail_promo_loyalty_round594_selection` 100% 通过，零外部网络请求。 |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **输入契约 `RetailPromoLoyaltyRound594PolicyInput` 与算子 `evaluate_retail_promo_loyalty_round594_policy`** | 严格按 `451 -> 403 -> 422 -> 409 -> 200` 优先级返回确定性 JSON 载荷。 |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **负数风险池自动归零保护与多维违规并发时的最高安全等级（`451 > 403 > 422`）抢占测试** | 任何静态大额码泄露或未归属积分提前套现行为即便开启 `2PC` 仍 100% 触发 `HTTP 451` 阻断。 |
| **Card 6 (`6 / 7` · `LATENCY`)** | **结账内核 `Rust / Wasm` 促销互斥与 `COGS` 底线校验耗时 `< 1.8ms`** | 大促零外部 API 超时风险，轻松支撑每秒万级并发下单。 |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: 全渠道品牌电商、大促凑单导购与会员积分商城；`⛔ Not for`: 无促销体系的纯固定协议价采购** | 明确标注 `provenance: "synthetic"` 与 `independently_reproduced: False`。 |

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **【单品 `Landed COGS` 成本底线熔断 (`HTTP 403`)】** 结账算价引擎是否在所有促销规则执行完毕后强制校验 `Final_Unit_Price >= 1.08 * SKU_Landed_COGS`，并限制单笔订单在“单品折扣 / 整单满减 / 运费券”三个互斥桶中每桶最多生效 1 条？
- [ ] **【“积分 + 法币”混合支付两阶段 `2PC` 锁 (`HTTP 422`)】** 混合支付时是否严禁先实扣积分，必须先执行 `HoldPoints(ttl=15m)` 预冻结、待法币信用卡 `Authorize` 成功后才原子 `Commit`（若法币拒付则在 `<50ms` 内自动解冻退还积分）？
- [ ] **【身份绑定单次加密码与防插件爆破限流 (`HTTP 451`)】** 凡折扣 `>10%` 的专属券码是否已全面停用静态短码，改为签发绑定唯一 `buyer_id` 的单次加密码，并对输码接口实施 `<= 3次失败 / 10分钟` 频控？
- [ ] **【返利积分 `30 天` 退货窗口冻结归属制】** 购物赠送的高价值返利积分是否先记入不可消费的 `Pending_Points` 冻结池，待妥投满 `30 天` 无退货后才自动解冻为可用积分？
- [ ] **【组合买赠（`BOGO`）部分退货按比例分摊扣回】** 当买家参与“买 A 送 B（或满 2 件立减 `$50`）”后单独退掉主商品 A 时，逆向退款引擎是否按行项目实付分摊比例自动扣回赠品 B 的优惠差额？
