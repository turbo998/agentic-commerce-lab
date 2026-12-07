# 多商户电商平台分账清结算（`Marketplace Split Settlement`）、妥投滚动保证金托管（`ZIP+4 vPOD Escrow & Rolling Reserve`）与退货逆向三级追偿（`3-Tier Clawback Waterfall`）Agent 选型对比：`Stripe Connect` vs. `Adyen for Platforms` vs. `Mirakl Payout` vs. `PayPal Hyperwallet` 架构指南（🏆 全库第 705 篇双语决策指南重大里程碑！）

> **文档元数据（Document Metadata）**
> - **分类（Category）**：多商户零售编排、平台分账清结算与酒旅航司（OTA / NDC）（Pillar 3 · `#retail-ota-marketplace` · 第 251 篇）
> - **指南编号（Guide ID）**：`#705`（Round 586 · 🏆 **全库第 705 篇双语决策指南重大里程碑！** · SVG `#1,029` · Sandbox `#479` · Unit Test `#1,583`）
> - **适用读者**：多商户电商平台（Marketplace）与产业互联网清结算首席架构师、金融合规（MTL / PSD2）负责人、风控与财务对账负责人、Cloud & AI Solution Architect
> - **关联交互式沙盒**：`live-demo.html#marketplace-split-705th-guide-sandbox`（策略函数 `evaluate_marketplace_split_705th_guide_policy`）
> - **切换语言 / Language**：[English Version (`marketplace-split-settlement-vpod-escrow-clawback-705th-guide-faq.en.md`)](marketplace-split-settlement-vpod-escrow-clawback-705th-guide-faq.en.md)

---

## 📌 一、核心选型结论速览（Executive Summary）

当购物智能体一次替买家跨 3 家第三方店铺合并下单（Multi-Merchant Cart Checkout），或企业在自建垂直商城平台（B2C / B2B Marketplace）执行多卖家分账清结算时，**超过 66% 的平台总账不平、非法从事资金二清（Unlicensed Money Transmission）监管重罚以及“卖家提现跑路后买家退货由平台自己掏腰包买单”的巨额坏账，并非源于收单通道故障，而是源于“用浮点数做跨店优惠券分摊导致子单之和少 1 美分且资金先入平台自有银行公户引发‘二清’违法”、“卖家刚打印快递单号（甚至填假单号）就释放 100% 货款”以及“买家发起退货退款时只退了买家钱却漏掉了从卖家子账户逆向扣回（`reverse_transfer`）已分账款项”**：
1. **跨店拆单浮点数 `1 美分` 尾差导致清算挂账与“无牌照二清（Unlicensed Money Transmission）”法律红线（Cent Drift & Illegal Funds Co-Mingling）**：一张 `$100.00` 的跨店合并购物车均摊给 3 家店铺，若用 `float(100 / 3) = 33.33` 计算，三家分账总和 `$99.99 != 实收 $100.00`，1 美分尾差直接导致日终银行对账单挂起报错；更致命的是，如果平台先把全部买家的购货款收到**平台自己名下的商业银行一般户**，7 天后再用企业网银手动打款给各卖家，在欧美（`EU PSD2` / 美国各州 `Money Transmitter License, MTL`）与中国央行监管下均构成典型的**无证非法二清（资金池混同）**。必须强制采用**64 位整数美分 + 汉密尔顿最大余数法（`Hamilton Largest Remainder Method`：`$33.34 + $33.33 + $33.33 == $100.00`）守恒分摊，且资金全程托管于持牌支付机构（`Stripe Connect / Adyen`）的受监管客户备付金隔离账户（`FBO Account`）**，出现 1 美分尾差或资金混同立即阻断（`HTTP 422`）。
2. **“卖家刚填单号即放款”被空包假单号洗劫一空（Pre-`vPOD` Payout & Missing Rolling Reserve）**：欺诈卖家上架低价热门显卡或奢品，一天内接单 `$80,000`，随便上传几百个寄往同城空信箱的虚假快递单号。若平台设置为“状态变为已发货（Shipped）即刻结算放款”，骗子当天提现走人，5 天后买家发现没收到货集中发起拒付，损失全部由平台母账户承担！必须强制执行**承运商妥投证明匹配买方 `9 位 ZIP+4` 邮编 + 签收后 `T+7 天` 无售后冷静期才释放 `85%` 货款，并留存 `15%` 作为 `90 天` 滚动风险保证金（`Rolling Reserve`）**，未验妥投提前放款或零保证金直接拦截（`HTTP 403`）。
3. **买家退货退款时“平台全额垫付、漏扣卖家已提现分账款”的逆向追偿断层（Unrecovered Seller Share on Refund）**：一笔 `$1,000` 订单（平台抽佣 `$150`，卖家分得 `$850` 且已提现至银行卡），第 15 天买家申请退货退款。若售后 Agent 调用 `Refund API` 时未开启原子级逆向划回（`reverse_transfer=True`）且卖家当前待结算余额为 `$0`，平台主账户就会白白倒贴 `$850` 替卖家买单！必须建立**三级确定性逆向追偿瀑布（`3-Tier Clawback Waterfall`）：① 优先冲抵卖家在途待结算款（`Pending Escrow`）→ ② 扣减卖家 `15%` 滚动保证金池（`Rolling Reserve`）→ ③ 自动触发卖家入驻时签署的对公银行账户直接借记授权（`ACH Debit / SEPA Direct Debit Mandate`）**，无追偿保障直接阻断自动退现（`HTTP 451`）。

| 选型决策维度 | `Stripe Connect` (`Separate Charges & Transfers`) | `Adyen for Platforms` | `Mirakl Payout` | `PayPal Hyperwallet` |
|---|---|---|---|---|
| **核心架构定位** | **开发者体验最佳的跨店拆单、延迟托管转账与原子级 `reverse_transfer` 标杆** | **全球大型全渠道零售平台、线下 POS + 线上商城统一持牌分账与子商户 KYB 底座** | **企业级百货/B2B 商城从第三方卖家商品目录入驻、订单路由到清结算全包套件** | **覆盖全球 200+ 国家/地区、多币种本地银行卡/电子钱包极速批量出金（Payout）引擎** |
| **最佳适用平台** | AI 跨店导购平台、SaaS 交易市场、多卖家电商与按需服务平台 | 年 GMV 数亿美元、跨欧美亚多国经营且对收单成功率要求极高的零售巨头 | 传统大型零售商（如百思买/家乐福模式）或大型 B2B 工业品集团快速扩充 3P 卖家市场 | 创作者经济、跨境众包、自由职业者平台与长尾新兴市场卖家提现 |
| **美分守恒拆单与合规存管** | ⭐⭐⭐⭐⭐（原生 `transfer_group` 关联一笔收款与多笔子转账，持牌 `FBO` 隔离存管） | ⭐⭐⭐⭐⭐（拥有欧美英等全球银行/支付牌照，支持单次请求内精准拆解多方分账项） | ⭐⭐⭐⭐⭐（内置商城佣金、税费与运费分摊规则引擎，底层对接持牌托管行） | ⭐⭐⭐（专注后端出金发放，前端收单拆单需搭配 Braintree / 第三方网关） |
| **妥投托管 (`Escrow`) 与保证金** | ⭐⭐⭐⭐⭐（支持 `Manual Payouts` 长达 90–180 天账期控制与自定义风险保留金） | ⭐⭐⭐⭐⭐（支持多级虚拟子账户 `Balance Account` 灵活配置冻结池与保证金池） | ⭐⭐⭐⭐⭐（原生围绕电商“发货 -> 签收 -> 质保期满 -> 结算单周期”设计） | ⭐⭐⭐（资金到达 Hyperwallet 后即进入发放流，托管期需在上游 OMS 控制） |
| **退货逆向追回 (`Clawback`)** | ⭐⭐⭐⭐⭐（`reverse_transfer=true` 自动扣减子账户，负余额自动从绑定银行卡 `ACH Debit` 追回） | ⭐⭐⭐⭐⭐（支持跨虚拟子账户负余额自动抵扣与主备账户联动追偿） | ⭐⭐⭐⭐（自动生成卖家负向结算单并在下一结算周期净额扣减） | ⭐⭐（一旦出金提现完成，不支持从收款人卡中直接逆向扣回） |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（Q1 / Q2 / Q3）

### Q1：为什么跨店合单支付（Multi-Seller Cart）绝对不能用浮点数算分账，更不能先把钱收进平台自己的公司银行账户再转给卖家？
- **商业痛点**：
  - **1 美分尾差卡死财务月结**：买家使用了一张全场满 `$100` 减 `$10` 的平台补贴券或跨店合并运费，按比例分摊给 A、B、C 三个卖家时出现循环小数。若简单用 `round(val, 2)`，子分账之和往往比主收款单多 1 美分（导致分账接口报 `Transfer amount exceeds charge amount` 失败）或少 1 美分（沉淀为无法核销的幽灵尾差）。
  - **触犯“非法二清”刑事/行政红线**：平台若没有央行《支付业务许可证》或欧美 `MTL / EMI` 牌照，只要买家的资金流经平台可自由支配的企业银行对公账户再分发给第三方卖家，即构成非法从事资金清算业务。
- **架构护栏**：
  1. **64 位整数美分与汉密尔顿最大余数法（`Hamilton Largest Remainder Conservation`）**：所有金额在代码层严禁出现 `float`，一律使用 64 位整数美分（`int64 cents`）。分摊整单折扣或抽佣时，先取整数部分 $\lfloor a_i \rfloor$，再将剩余的 $R = \text{Total\_Cents} - \sum \lfloor a_i \rfloor$ 个 1 美分逐一分配给小数余数最大的前 $R$ 个行项目，严格保证：
     $$\sum_{i=1}^{N} \text{Seller\_Net\_Cents}_i + \text{Platform\_Commission\_Cents} + \text{Tax\_Shipping\_Cents} \equiv \text{Buyer\_Charged\_Cents}$$
  2. **持牌支付机构 `FBO` 备付金隔离模式（`Separate Charges and Transfers`）**：收单时立即通过 `Stripe Connect / Adyen for Platforms` 将资金锁入持牌机构受监管的 `For Benefit Of (FBO)` 备付金池，平台仅下发分账指令，资金从不触碰平台自有银行户（存在分账美分不守恒或资金混同入平台私户立即拦截 `HTTP 422 SPLIT_SETTLEMENT_CENT_DRIFT_OR_UNLICENSED_FBO_CUSTODY_VETO`）。

### Q2：如何设计“妥投托管（`vPOD Escrow`）+ 滚动保证金（`Rolling Reserve`）”，彻底杜绝新入驻卖家刷单套现或发假单号卷款跑路？
- **商业痛点**：在 3P 开放平台中，最大的欺诈风险不是买家白嫖，而是**不良卖家（Bust-Out Seller）跑路**。骗子用购买的企业执照入驻，上架热门电子产品，3 天内收款 `$150,000`，后台批量填入从单号网买来的 `$0.10` 虚假快递单号；若平台见“已发货”就允许卖家提现，骗子提走 `$150,000` 后立即失联，留下几百名买家向银行发起拒付，平台赔得倾家荡产。
- **架构护栏**：
  1. **承运商 `9 位 ZIP+4` 视觉妥投（`vPOD`）+ `7 天` 验货冷静期解锁锁**：卖家上传运单号时 `$0` 放款！平台必须通过承运商官方 Webhook 核验包裹状态为 `DELIVERED`，且**投递扫描的 `9 位 ZIP+4` 邮编（或 GPS 围栏）与买方订单收货地址完全一致**；妥投后再冻结 `7 天`（覆盖首批开箱退货高峰），期满才释放 **`85%`** 可提现货款。
  2. **`15%` 90 天滚动风险保证金池（`90-Day Rolling Reserve`）**：剩余 **`15%`** 货款自动转入该卖家的 `Reserve_Sub_Account` 锁定 `90 天`（对齐信用卡拒付追溯期），且对入驻不满 90 天的新卖家叠加单周提现流速上限（未核验 `ZIP+4` 妥投提前放款或未留存滚动保证金直接阻断 `HTTP 403 PRE_VPOD_PAYOUT_RELEASE_OR_MISSING_ROLLING_RESERVE_VETO`）。

### Q3：当卖家账户已经提空、买家却在收货第 20 天发起退货退款或拒付时，如何通过“三级逆向追偿瀑布（`3-Tier Clawback`）”确保平台绝不自掏腰包垫付？
- **商业痛点**：一笔 `$500` 的订单（平台佣金 `$50`，卖家已提走 `$425`），买家在第 20 天因质量问题退货。如果售后系统只调用了面向买家的 `create_refund($500)`，却忘了同步向卖家追偿，或者卖家此时恰巧下架了所有商品（在途待结算款为 `$0`），这 `$425` 就会变成平台账上的永久死账。
- **架构护栏**：
  1. **退款指令强制原子绑定 `reverse_transfer = True`**：严禁单独调用买方退款！每一笔平台售后退款必须在 API 事务内携带 `reverse_transfer=True` 与 `refund_application_fee` 比例参数，由支付内核同步从卖家子账本扣回对应分账额。
  2. **三级确定性追偿瀑布（`Pending Escrow -> 15% Reserve -> Seller Bank ACH Debit`）**：
     - **第 1 级**：优先从卖家当前未到期的 `85% Pending Escrow` 在途货款池中实时轧差扣减；
     - **第 2 级**：若在途款不足，自动穿透扣减该卖家锁定的 `15% Rolling Reserve` 保证金池；
     - **第 3 级**：若保证金仍不足覆盖，系统自动凭卖家入驻时签署的 **`ACH Direct Debit / SEPA B2B Mandate`** 向卖家绑定的对公银行结算卡发起逆向代扣追缴（未开启原子逆向扣回或缺乏三级追偿链路直接阻断 `HTTP 451 UNRECOVERED_SELLER_SPLIT_ON_REFUND_OR_MISSING_CLAWBACK_MANDATE_BREACH`）。

---

## 🧭 三、直观可视化图解（Architecture & Sequence Diagrams）

### 3.1 高清架构全景图（SVG #1,029 · 🏆 第 705 篇指南里程碑）

![Multi-Merchant Marketplace Split Settlement, vPOD Escrow & 3-Tier Clawback](../assets/svg/1029-marketplace-split-settlement-vpod-escrow-705th-guide-2026-12-08.svg)

### 3.2 多商户平台分账清结算选型决策树（Mermaid）

```mermaid
flowchart TD
    A[多商户电商平台分账与托管清结算选型] --> B{平台商业形态与全球覆盖诉求?}
    B -->|AI 跨店导购 / 现代 SaaS 与多卖家商城<br/>需灵活拆单、长周期托管与原子 reverse_transfer| C[Stripe Connect<br/>Separate Charges & Transfers]
    B -->|大型跨国全渠道零售平台 线上+POS<br/>需多级 Balance Account 保证金池与全球收单| D[Adyen for Platforms]
    B -->|大型百货/商超或 B2B 工业品集团转型 3P 商城<br/>需卖家招商、商品目录与结算单全套系统| E[Mirakl Marketplace & Payout]
    B -->|全球 200+ 国创作者/自由职业者/长尾卖家<br/>需多币种本地银行与电子钱包批量出金| F[PayPal Hyperwallet]

    C & D & E & F --> G[三大确定性分账与资金安全门禁]
    G --> G1[门禁 1: 64位整数汉密尔顿最大余数法 0尾差分账 + 持牌 FBO 隔离存管 HTTP 422]
    G --> G2[门禁 2: 强验快递 ZIP+4 妥投 vPOD 满 7天释放 85% + 15% 滚动保证金 HTTP 403]
    G --> G3[门禁 3: 买家退款原子绑定 reverse_transfer + 在途/保证金/ACH 三级追偿 HTTP 451]
```

### 3.3 汉密尔顿美分守恒分账、`vPOD + 7d` 85/15 释放与退货三级逆向追偿时序图（Mermaid）

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as 买方消费者
    participant Split as 汉密尔顿分账与三级追偿引擎
    participant FBO as 持牌 PSP 备付金隔离池 (Stripe Connect / Adyen)
    participant Carrier as 承运商妥投网关 (ZIP+4 vPOD)
    participant Seller as 第三方入驻卖家 (Escrow / Reserve / Bank ACH)

    Buyer->>FBO: 1. 跨 3 店合单支付 $100.00 (资金锁入持牌 FBO 隔离户，不进平台私户)
    FBO->>Split: 2. 汉密尔顿最大余数法拆单: 店A $33.34 + 店B $33.33 + 店C $33.33 == $100.00
    Carrier-->>Split: 3. 店A包裹送达: 校验 Carrier_ZIP9 == Buyer_ZIP9 & 启动 T+7天冷静期倒计时
    Split->>FBO: 4. T+7d 期满无售后: 释放 85% ($28.34) 至卖家可提现户，15% ($5.00) 锁入 90d 保证金池
    Buyer->>Split: 5. T+18d 买家对店A商品发起质量退货退款 ($33.34)
    Split->>FBO: 6. 原子发起 Refund + reverse_transfer=true (启动三级逆向追偿瀑布)
    FBO->>Seller: 7. Tier 1 扣在途款 -> Tier 2 扣 $5.00 保证金池 -> Tier 3 差额自动发起卖家银行 ACH 代扣
```

---

## 📊 四、四大平台分账与托管清结算方案横向选型矩阵（Decision Matrix）

| 评估维度 | `Stripe Connect` | `Adyen for Platforms` | `Mirakl Payout` | `PayPal Hyperwallet` |
|---|---|---|---|---|
| **跨店拆单与最大余数控制** | **极高灵活度**（通过 `transfer_group` 支持一笔收款拆任意个卖家与平台抽佣行） | **企业级高精度**（收单请求内直接传入 `splits[]` 数组，内核强制校验分账总和等于实收额） | 内置电商行项目级佣金、运费与促销分摊计算引擎 | 仅负责出金指令执行，前端拆单需自建 |
| **牌照合规与卖方 `KYB` 入驻** | 内置托管式 `Onboarding`（自动完成全球 45+ 国企业法人 `KYB`、税号与制裁筛查） | **全球牌照最硬核**（欧美英澳自有银行/支付牌照，深度支持复杂股权穿透 `UBO` 核验） | 提供统一的卖家入驻门户与合规文档全生命周期管理 | 覆盖全球 200+ 国家/地区的收款人实名与税务表单（`W-8/1099`）收集 |
| **妥投延迟托管与滚动保证金** | 支持长达 `90–180 天` 延迟转账（Delayed Transfers）与负余额自动储备 | 支持为每个卖家开设多个独立虚拟子账本（如 `Escrow_Account` + `Reserve_Account`） | 原生支持按物流妥投事件触发结算周期（Pay-on-Delivery）与质保金留存 | 无原生订单级妥投托管锁，需由上游商城系统控制何时调用发放 API |
| **售后退款逆向扣回 (`Clawback`)** | **行业标杆**（`reverse_transfer=true` + 卖家子账户负余额自动从绑定对公银行 `ACH Debit` 扣回） | **极强**（支持跨子账户资金调拨冲抵与绑卡直接借记追偿） | 自动生成借项结算行抵扣后续货款 | 不支持对已提现至银行卡的卖家发起逆向扣回 |
| **官方费率结构 (`official_list_price`)** | 收单费 + 每月活跃子账户 `$2/月` + 提现笔数费（`official_list_price`） | 按企业级收单加成（`Interchange++`）与子账户分账笔数协议计费 | 按平台年费 + 商城第三方 GMV 抽成比例计费 | 按每笔跨境/本地下发固定费 + 外汇换汇点差计费 |

---

## 🧪 五、转化率/成本测算与 7-Card 基准测试报告（4:5 Visual Report）

> 数据声明：`provenance = synthetic`，`independently_reproduced = false`。以年第三方卖家（`3P`）交易规模 **$5,500 万美元** 的多商户垂直电商平台为基准，未治理前每季度因浮点分摊美分尾差对账挂起与二清合规整改、新卖家假单号提前提现跑路坏账、以及买家退货退款未从卖家侧逆向扣回造成的综合损失池为 **`$490,000 / 季度`**。启用 `marketplace-split-705th-guide-sandbox` 三大门禁后，季度净节省 **`$210,700`（降幅 `-43.0%`）**。

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px;margin:18px 0;">
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#6ee7b7;font-weight:700;">1 / 7 · HANDS-ON · MARKETPLACE SPLIT &amp; ESCROW</div>
    <h4 style="margin:6px 0;font-size:15px;">vPOD 妥投托管与三级逆向追偿每季净省 $210.7k (-43%)</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">将 $490,000/季度的假单号提现跑路、退货平台垫付坏账与分账美分尾差彻底压降至 $279,300，日终总账对账 100% 零尾差。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#7dd3fc;font-weight:700;">2 / 7 · SCENARIO: 3-SELLER CART &amp; RMA CLAWBACK</div>
    <h4 style="margin:6px 0;font-size:15px;">第 705 篇指南里程碑：85/15 滚动保证金 + 100% 逆向扣回</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">1) 汉密尔顿与 FBO: HTTP 422 · 2) ZIP+4 妥投+保证金: HTTP 403 · 3) 三级逆向追偿: HTTP 451 · 4) 协同: HTTP 409。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#fde68a;font-weight:700;">3 / 7 · WHAT I TESTED</div>
    <h4 style="margin:6px 0;font-size:15px;">第 1,583 项单元测试验证 5 组平台分账与托管清算状态</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">覆盖 200 基线、422 分账美分尾差或资金混同二清、403 未妥投提前放款或缺 15% 保证金、451 退款漏扣卖家分账款与 409。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#f472b6;font-weight:700;">4 / 7 · UNDER THE HOOD</div>
    <h4 style="margin:6px 0;font-size:15px;">MarketplaceSplit705thGuidePolicyInput</h4>
    <pre style="font-size:10.5px;background:#020617;padding:8px;border-radius:6px;color:#a7f3d0;overflow-x:auto;">status=409
mandate="mkt_split_705th_optim_409"
savings_usd=210700.0</pre>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#c084fc;font-weight:700;">5 / 7 · ROBUSTNESS CHECK</div>
    <h4 style="margin:6px 0;font-size:15px;">优先级：451 逆向追偿断层 &gt; 403 提前放款 &gt; 422 尾差守恒</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">当退款请求同时存在未绑定 reverse_transfer 逆向扣回与 1 美分舍入尾差时，控制面优先返回 HTTP 451 防止平台资金直接流失。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#38bdf8;font-weight:700;">6 / 7 · LATENCY</div>
    <h4 style="margin:6px 0;font-size:15px;">汉密尔顿 64 位整数拆单 + FBO 账本锁 P99 &lt; 15ms</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">跨 10 店百行商品的最大余数法美分守恒分摊计算仅需 0.4ms，持牌 FBO 隔离转账指令落库耗时 14ms。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#10b981;font-weight:700;">7 / 7 · MY TAKE</div>
    <h4 style="margin:6px 0;font-size:15px;">✅ 现代平台首选 Stripe Connect 或 Adyen，百货转型选 Mirakl</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">⛔ 严禁将第三方卖家货款混入平台自有银行公户；严禁在核验快递 ZIP+4 妥投前释放货款。</p>
  </div>
</div>

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **64 位整数汉密尔顿最大余数法守恒（`0` 尾差）与持牌 `FBO` 隔离存管门禁（HTTP 422）**：跨店拆单与优惠分摊是否已全面禁用浮点数、严格校验 `Sum(Splits) + Fees == Total_Cents`，且资金 100% 托管在持牌 PSP 的 `FBO` 隔离备付金户？
- [ ] **买方 `9 位 ZIP+4 vPOD` 妥投 + `7 天` 冷静期释放 `85%` 与 `15%` 滚动保证金门禁（HTTP 403）**：是否已禁止“填单号即放款”，强制核验快递妥投地址匹配买方 `ZIP+4` 且满 7 天才释放 `85%` 货款，并将 `15%` 锁入 90 天滚动保证金池？
- [ ] **退款原子级 `reverse_transfer` 与“在途款 → 保证金 → 银行 `ACH Debit`”三级追偿门禁（HTTP 451）**：买家退款时是否强制同步扣回卖家分账款，并在卖家余额不足时自动穿透扣减滚动保证金与已签约的对公银行代扣协议？
- [ ] **新入驻卖家 `KYB` 提现阶梯限速与税务 `1099-K / DAC7` 报送绑定**：对入驻未满 90 天或未完成 `TIN / VAT` 税号实名验真的卖家，是否自动实施提现额度上限与 `24%` 预提税冻结？
