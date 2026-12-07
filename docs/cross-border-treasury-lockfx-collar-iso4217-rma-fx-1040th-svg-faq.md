# 🏆 全库第 1,040 张架构 SVG、第 490 个策略沙盒与第六域第 90 篇三重里程碑：多币种跨境财资（`Cross-Border Multi-Currency Treasury`）、`LockFX` 报价锁汇走廊（`±60 bps Collar`）、`ISO 4217` 零小数货币（`JPY / KRW`）百倍防错扣与退货历史汇率锚定 Agent 选型对比实战指南：`Airwallex / Wise Platform` vs. `Adyen Multi-Currency` vs. `Stripe Adaptive Pricing + FX Quotes` vs. `J.P. Morgan Kinexys / Citi FX Pulse` 横向选型与确定性控制面架构

> **语言切换 / Language**: **中文 (当前)** | **[English (`cross-border-treasury-lockfx-collar-iso4217-rma-fx-1040th-svg-faq.en.md`)](cross-border-treasury-lockfx-collar-iso4217-rma-fx-1040th-svg-faq.en.md)**  
> **端到端导航**: **[📚 SA 决策指南总目录（716 篇双语 FAQ）](index.md)** · **[🚀 交互式架构工作台（490 个策略沙盒）](../live-demo.html)** · **[📊 7-Card 基准测试卡片组](../benchmark-cards.html)**  
> **本轮里程碑**: **🏆 全库第 1,040 张架构 SVG、第 490 个交互式策略沙盒与第六域第 90 篇三重重大里程碑 · 第 597 轮研究 · 全库第 716 篇双语 SA 决策指南 · 第 1,594 项确定性单元测试**

![Cross-Border LockFX Collar, ISO 4217 & RMA FX Shield Control Plane](../assets/svg/1040-cross-border-treasury-lockfx-collar-iso4217-rma-fx-1040th-svg-2026-12-08.svg)

---

## 📌 一、核心选型结论速览（Executive Summary）

在跨境电商出海、全球 OTA 机酒预订与跨国 B2B 供应链结算中，支持 **本地货币展示与计价（`Local Currency Presentment, LCP`：向日本买家显示 `JPY`、向英国买家显示 `GBP`、向巴西买家显示 `BRL`）** 可将结账转化率拉升 **`14%–26%`**。然而，当 AI 导购、比价与财务结算 Agent 跨越 135+ 种货币执行实时报价、扣款与逆向退货时，若缺乏确定性的**锁汇走廊（`LockFX Collar`）、表驱动货币精度缩放与历史汇率锚定控制面**，将引爆三大致命跨境资金事故：
1. **报价至清算汇率滑点穿仓（`Quote-to-Settle FX Slippage`）与“退货汇率套利”空手套白狼（`RMA Spot-FX Arbitrage`）**：AI 导购用早间静态汇率向买家报出巴西雷亚尔（`BRL`）或日元（`JPY`）固定价，等到 12 小时后买方完成审批扣款时，现汇剧烈波动 `240 bps` 直接吃光整单毛利；更隐蔽的是，黑产买家趁本币贬值或升值窗口下单后在 14 天内申请全额退货——若逆向系统按**退货当天的实时现汇（`Current Spot Rate`）**而非**原下单捕获时刻的锁汇汇率（`Historical Capture FX Rate`）**折算退款，商户不仅倒贴往返两次 `2.5%` 换汇加点（合计 `-5.0%`），还会被外汇套利党薅空资金池；
2. **硬编码 `* 100` 引发 `JPY / KRW` 零小数货币百倍天价错扣（`ISO 4217 100x Overcharge Disaster`）**：程序员想当然地认为“所有货币最小单位都是乘以 100（美分）”，在代码里写死 `minor_units = round(price * 100)`；结果当日本买家购买一件 `¥15,000 JPY`（约 `$100 USD`）的外套时，Agent 向支付网关传了 `1500000`——由于日元在 `ISO 4217` 中是 **`0 位小数`（最小单位就是 1 日元）**，买家信用卡当场被刷走 **`¥1,500,000 JPY`（约 `$10,000 USD`，整整多扣 100 倍！）**，直接刷爆客户信用卡额度并触发收单行风控封户；反之在科威特第纳尔（`KWD`，`3 位小数`）上又会少收 10 倍；
3. **违反欧盟《跨境支付条例》（`EU CBPR2 Art. 3a`）隐瞒欧洲央行（`ECB`）汇率加点百分比，或漏填新兴市场央行国际收支申报码（`BoP Purpose Code`）导致千万货款冻结**：在欧洲结账做动态货币转换（`DCC`）时未向消费者显式披露相对于最新 `ECB` 基准汇率的百分比加价（`% Markup over ECB Rate`）；或向印度（`INR`）、巴西（`BRL`）、中国（`CNY`）供应商付款时，报文缺失强制要求的 `ISO 20022 Purpose Code`（如印度 `P0102`、巴西 `IOF` 税码），导致资金在中间行被无限期合规挂起。

| 业务场景与企业分层 | 首选跨境锁汇与多币种财资底座 | 备选/互补方案 | 核心架构选型依据（架构师一眼拍板） |
|---|---|---|---|
| **跨境电商与 B2B 平台高频锁汇 API（`1分钟–48小时 LockFX`）+ 60+ 国本地同名收付款** | **`Airwallex (空中云汇)` / `Wise Platform API`** | `OFX / Currencycloud (Visa)` | 提供毫秒级 `LockFX Quote API`（锁定确定性 `quote_id`，点差仅银行间中价 **`+20~45 bps`**，比传统支付网关默认的 `200~400 bps` 省 **`85%`**），并开立 60+ 币种本地多币种钱包，原币种收原币种付 **`0%` 换汇费**。 |
| **全球全渠道大型零售商（35+ 币种收单原币种直接入账 `Like-for-Like Settlement`）** | **`Adyen Multi-Currency` (`Like-for-Like Payout`)** | `Checkout.com Multi-Currency` | 保持收单币种与结算币种严格一致（欧元单直接进商户欧洲 `EUR IBAN`、日元单进 `JPY` 户），收单环节 **`0 bps` 强制换汇损耗**，由企业司库择机集中批处理换汇。 |
| **快速出海 D2C 独立站与全球 SaaS（零研发成本一键开启 135+ 币种本地计价）** | **`Stripe Adaptive Pricing` + `Stripe FX Quotes API (Preview)`** | `Paddle / FastSpring (MoR)` | `Adaptive Pricing` 由买家承担换汇点差（商户按本币 `100%` 零损到账）；针对 B2B 账单可使用 `Stripe FX Quotes API` 锁定长达 `24小时` 固定汇率并结合多币种余额池。 |
| **世界 500 强跨国集团司库、7×24 链上原子交割（`PvP`）与远期外汇对冲** | **`J.P. Morgan Kinexys` / `Citi FX Pulse (Auto-Hedging)`** | `Kantox (BNP Paribas) Dynamic Hedging` | 直连华尔街一级流动性池（点差低至 **`2–8 bps`**），根据 ERP 未结订单敞口自动执行微批量远期合约（`Micro-Forward Contracts`）动态对冲。 |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（The Tough Questions）

### Q1：买家早上让 AI 导购生成了一份 `¥1,500,000 JPY` 的日本服务器采购报价单，晚上批下来付款时日元汇率大跌了 2.5%。怎么保证报价和最终扣款之间绝对不发生汇率穿仓？而且买家退货时怎么防他利用汇率波动倒赚差价？
* **商业痛点与无保护敞口裸奔**：
  如果系统在展示价格时只是简单乘了一下免费汇率接口的数字，而没有在流动性提供商侧锁定远期/即期头寸令牌，一旦遇上央行议息夜汇率闪崩 `200–300 bps`，商户只能在“按旧汇率硬亏发货”和“临时通知客户涨价毁单”之间二选一。
* **架构师确定性解法（`Cryptographic LockFX Quote Token + ±60 bps Collar & Historical Capture FX RMA Anchor` · `HTTP 422`）**：
  1. **报价即锁汇：绑定带 `TTL` 与 `±60 bps` 保护走廊的 `quote_fx_id`**：当导购或 B2B 报价 Agent 生成外币价格时，同步调用 `Airwallex LockFX / Citi FX Pulse` 获取签名锁汇令牌 `quote_fx_id`（B2C 结账锁定 `300 秒` 免费期，B2B 报价锁定 `24 小时`），并将 `quoted_rate_mantissa` 写入 `AP2 Mandate`。若买家超时后回来支付且实时中价漂移超过 **`±60 bps（0.60%）`**，立即触发 `HTTP 422 UNHEDGED_QUOTE_FX_SLIPPAGE_OR_SPOT_RATE_RMA_ARBITRAGE_VETO` 强制刷新报价；
  2. **逆向退货强制锚定原交易历史捕获汇率（`Original Capture FX Pinning`）**：在逆向 RMA 退款状态机中，**严禁查询退货当日的实时汇率**！退款指令必须强制关联正向扣款时的 `original_charge_id` 与 `historical_captured_fx_rate`——买家当初实付了多少外币（如 `€100.00 EUR`）就原路退回 `€100.00 EUR`，且从商户欧元多币种原币余额池直接划拨（实现 **`0` 汇率差损与 `0` 往返双倍换汇费**）！

### Q2：为什么几乎每家做全球化的电商团队都踩过“把 15,000 日元扣成 150 万日元”或“把科威特第纳尔少收 10 倍”的惊天生产事故？架构上怎么一劳永逸根除？
* **商业痛点与 `ISO 4217` 精度异构性**：
  在 `Stripe / Adyen / Visa` 报文协议中，金额字段要求传入“最小货币单位整数（`Smallest Currency Unit Integer`）”。绝大多数欧美程序员习惯了 `USD / EUR / GBP / CNY` 的 `2 位小数`（`1 元 = 100 分`），在代码里随手写下 `int(price * 100)`。然而，`ISO 4217` 标准下全球货币分为三大指数阵营：
  - **`0 位小数`（指数 $e = 0$，无需乘 100！）**：`JPY`（日元）、`KRW`（韩元）、`VND`（越南盾）、`CLP`（智利比索）、`ISK`（冰岛克朗）；
  - **`2 位小数`（指数 $e = 2$，乘 $10^2 = 100$）**：`USD`、`EUR`、`GBP`、`CNY`、`CAD`、`AUD`、`SGD` 等；
  - **`3 位小数`（指数 $e = 3$，乘 $10^3 = 1000$！）**：`KWD`（科威特第纳尔）、`BHD`（巴林第纳尔）、`OMR`（阿曼里亚尔）、`JOD`（约旦第纳尔）、`TND`（突尼斯第纳尔）。
* **架构师确定性解法（`Table-Driven ISO 4217 Minor-Unit Exponent Serializer & USD Equivalent Sanity Fuse` · `HTTP 403`）**：
  1. **静态只读 `ISO 4217` 指数查表器（物理禁绝硬编码 `* 100`）**：在支付网关序列化层封装唯一合法的金额转换纯函数（通过 CI 静态 AST 扫描拦截业务代码中任何裸写的 `* 100`）：
     $$\text{Minor\_Unit\_Int}(\text{Amount},\; \text{CCY}) = \text{Round\_Half\_Even}\left(\text{Decimal}(\text{Amount}) \times 10^{\text{ISO4217\_EXPONENT}[\text{CCY}]}\right)$$
  2. **跨币种折合美元等价熔断器（`USD-Equivalent Deviation Breaker`）**：在调用收单行扣款前的最后 1 毫秒，控制面将即将发送的 `Minor_Unit_Int` 按 `ISO 4217` 反算回主单位并折算成美元，与购物车原始美元标价（`Catalog_Base_USD`）比对——一旦偏差超过 **`±5%`**（例如百倍错扣会导致偏差高达 `+9,900%`），立即触发 `HTTP 403 HARDCODED_100X_ISO4217_ZERO_DECIMAL_JPY_OVERCHARGE_VETO` 紧急断路！

### Q3：我们在欧洲网站给英国/瑞士游客提供“一键按本国货币结算（`DCC`）”，为什么被欧盟监管机构警告违反了 `CBPR2`？向印度和巴西子公及供应商打款为什么总被退回？
* **商业痛点与监管透明度及外汇管制**：
  1. 根据欧盟 **《跨境支付条例》（`Regulation (EU) 2021/1230, CBPR2 Article 3a`）**，任何在结账点提供货币转换（`DCC / Adaptive Pricing`）的商户或 PSP，**必须以相对于欧洲央行（`ECB`）最新公布欧元参考汇率的百分比加点（`% Mark-up over latest available ECB euro foreign exchange reference rate`）形式向付款人显式披露总换汇费用**，隐瞒加点属于违法；
  2. 巴西、印度、中国等外汇管制国家要求每一笔跨境收付款报文必须携带精确的**国际收支交易编码（`Balance of Payments / Purpose Code`）**与完税凭证号。
* **架构师确定性解法（`EU CBPR2 Art. 3a ECB Spread Badge + ISO 20022 Regulatory Reporting Injection` · `HTTP 451`）**：
  1. **宿主 `A2UI` 实时渲染 `ECB` 基准汇率加点百分比徽章**：每日自动同步欧洲央行官方 XML 汇率源；当欧洲消费者选择非本币结算时，支付确认卡片强制展示：`“执行汇率：1 EUR = 0.8540 GBP（含相对于欧洲央行 ECB 基准汇率 +0.45% 换汇服务费）”`，同时默认选中零换汇费的卡片本币；
  2. **表驱动新兴市场央行 `Purpose Code` 自动注入**：在生成 `ISO 20022 pain.001` 跨境付款指令时，按目的国与商品 `UNSPSC` 品类自动挂载法定 `<RgltryRptg>` 编码（如印度软件服务 `P0802`、货物贸易 `P0102`；巴西 `IOF` 税率代码），缺失任一合规披露或申报码即触发 `HTTP 451 UNDISCLOSED_EU_CBPR2_ECB_SPREAD_OR_MISSING_BOP_PURPOSE_CODE_BREACH` 拦截！

---

## 🧭 三、直观可视化图解（Visual Architecture & Flows）

### 3.1 跨境多币种财资、`LockFX` 锁汇与原币清结算选型决策树

```mermaid
flowchart TD
    A["🌍 企业建设全球多币种结账、锁汇 (LockFX)<br/>与跨境财资清结算架构"] --> B{"年跨境多币种流水规模与<br/>核心财务诉求?"}
    B -- "跨境电商 / B2B 平台 / 出海应用<br/>需毫秒级 LockFX API (20-45 bps) 与 60+ 本地账户" --> C["✅ 选型一: Airwallex (空中云汇) / Wise Platform<br/>300s-48h 确定性锁汇令牌 + 多币种原币收付自然对冲"]
    B -- "全球全渠道大型零售巨头 (35+ 主力币种)<br/>追求收单直接原币入账零换汇损耗" --> D["✅ 选型二: Adyen Multi-Currency (Like-for-Like)<br/>收单币种 1:1 直入本地银行账户 (0.00% FX Markup)"]
    B -- "敏捷出海 D2C 与 SaaS 独立站<br/>追求零代码开启 135+ 币种展示且商户零汇率风险" --> E["✅ 选型三: Stripe Adaptive Pricing + FX Quotes<br/>买家承担自适应换汇点差或 24h FX Quotes 锁价"]
    B -- "世界 500 强跨国集团司库 (年流水 >$500M)<br/>需 7x24 链上 PvP 交割与自动远期对冲" --> F["✅ 选型四: J.P. Morgan Kinexys / Citi FX Pulse<br/>2-8 bps 机构级银行间点差 + ERP 敞口自动远期对冲"]

    style C fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style D fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style E fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style F fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 `ISO 4217` 指数查表、`300s LockFX` 走廊与退货历史汇率锚定端到端架构图

```mermaid
flowchart LR
    subgraph Present ["1. 多币种合规报价层 (Host A2UI)"]
        P1["EU CBPR2 Art. 3a 披露框 (HTTP 451)<br/>展示相对于 ECB 基准汇率 +% 加点"]
        P2["ISO 4217 指数查表器 (HTTP 403)<br/>JPY(10^0) / USD(10^2) / KWD(10^3)"]
    end

    subgraph Control ["2. 确定性 LockFX 与防套利控制面"]
        C1["LockFX 锁汇令牌 (HTTP 422)<br/>300s/24h TTL + ±60 bps 波动走廊"]
        C2["美元等价偏差熔断器<br/>阻断 |Charged_USD - Base_USD| > 5%"]
        C3["逆向 RMA 历史汇率锁<br/>强制绑定 original_capture_fx_id"]
    end

    subgraph Treasury ["3. 多币种原币资金池与央行申报"]
        T1["60+ 币种 vIBAN 原币余额池<br/>原币退款 0% 往返汇损"]
        T2["ISO 20022 <RgltryRptg> 注入<br/>印度 P0102 / 巴西 IOF 合规秒过"]
    end

    P1 --> P2 --> C1 --> C2 --> C3
    C3 --> T1 --> T2

    style Control fill:#0f172a,stroke:#38bdf8,color:#f8fafc
```

### 3.3 日元 `ISO 4217` 零小数校验、`LockFX` 锁汇扣款与退货防汇率套利时序图

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as 日本/欧洲买家
    participant Gate as 跨境财资与 LockFX 控制面
    participant FX as Airwallex LockFX / ECB 汇率源
    participant PSP as 多币种收单与 vIBAN 资金池

    Buyer->>Gate: 1. 选购标价 $100.00 USD 的外套，请求以日元 (JPY) 或英镑 (GBP) 结账
    Gate->>FX: 2. 申请 300秒 LockFX 锁汇令牌 (quote_fx_id, Rate=150.00 JPY/USD, ±60 bps 走廊)
    FX-->>Gate: 3. 返回签名 quote_fx_id 及相对于 ECB 基准汇率的加点百分比 (+0.35%)
    Gate->>Gate: 4. 查 ISO 4217 表：识别 JPY 指数为 0 (Minor_Units = 15000, 严禁乘100变 150万! HTTP 403)
    Gate->>Buyer: 5. A2UI 渲染 ¥15,000 JPY 确认卡与 CBPR2 汇率加点披露徽章 (HTTP 451)
    Buyer->>Gate: 6. 在 300s TTL 内确认支付 (校验 quote_fx_id 未过期且滑点在走廊内, HTTP 422)
    Gate->>PSP: 7. 实扣 ¥15,000 JPY 直接存入商户东京 JPY vIBAN 余额池 (0% 换汇损耗, HTTP 409)
    Note over Buyer,PSP: 10天后日元剧烈波动至 140 JPY/USD，买家发起退货申请 (RMA)
    Buyer->>Gate: 8. 提交全额退货申请
    Gate->>PSP: 9. 严禁按当日 140 现汇重算套利！强制锚定原单 ¥15,000 JPY 从 JPY 余额池原币退回
```

---

## 📊 四、跨境多币种锁汇与财资清结算四大平台横向选型决策矩阵

| 评估维度 | `Airwallex` / `Wise Platform` | `Adyen Multi-Currency` | `Stripe Adaptive Pricing + FX Quotes` | `J.P. Morgan Kinexys` / `Citi FX Pulse` |
|---|---|---|---|---|
| **核心适用客群与定位** | 高频 API 锁汇、多币种本地账户与全球发卡/付款 | 大型全渠道零售商全球本地收单与原币入账 | 快速上线 135+ 币种展示的 D2C 与 SaaS | 超大型跨国集团司库与自动化外汇风险对冲 |
| **`LockFX` 锁汇时长与点差** | **支持 `1m / 15m / 24h / 48h` 锁汇，点差仅 `20–45 bps`** | 收单侧实时锁价，同名原币入账 `0 bps` 换汇费 | `FX Quotes API` 支持最长 `24h` 锁价（含时长费） | **机构级银行间点差（`2–8 bps`）+ 远期合约** |
| **`ISO 4217` 0/2/3 位精度保护** | API 显式传入主单位十进制字符串（如 `"15000.00"`）免除乘百错误 | 需严格按 Adyen `ISO 4217` 小数位表传整数（**必加表驱动封装！**） | 需按 Stripe Zero-Decimal 表传整数（**必加表驱动封装！**） | 原生遵循 `ISO 20022` 带显式小数点的货币结构 |
| **欧盟 `CBPR2` 与新兴市场申报** | 原生提供透明中价对比组件与全球 `Purpose Code` 校验库 | 原生支持欧洲 `CBPR2` 合规 `DCC` 披露与巴西/印度本地牌照 | 自动处理买家端本地汇率展示 | 覆盖全球 100+ 国央行级大额国际收支自动申报 |
| **官方参考费率 (`official_list_price`)** | 银行间汇率 **`+0.20%–0.45%`**（原币收付 `$0`） | 同币种结算 **`0.00% FX`**（异币转换 `+1.2%`） | 买家付 `2%–4%`（Adaptive）或商户付 `1%–2%` | 机构定制年费 + **`2–8 bps`** 极窄点差 |

---

## 🧪 五、防百倍错扣/锁汇省费测算与 7-Card 基准测试报告（4:5 Portrait 标准映射）

> **数据来源与诚实性声明（Provenance Disclosure）**：
> - 各平台官方挂牌外汇点差标注为 `official_list_price`；
> - 控制面拦截率与季度跨境汇损节省由 `lab/webiq_commerce_demo.py` 中的确定性算子 `evaluate_cross_border_treasury_1040th_svg_policy` 生成（默认季度未锁汇滑点穿仓与退货汇率套利、硬编码 `* 100` 引发 `JPY/KRW` 百倍错扣拒付罚款、以及违反欧盟 `CBPR2` 加点披露与漏填央行 `Purpose Code` 冻结风险池 `$480,000`），明确标注 `provenance = "synthetic"`、`independently_reproduced = False`。

```chart
{
  "data": {
    "values": [
      { "scenario": "1. 裸调现汇无锁价 + 硬编码 *100 + 退货按当日现汇", "category": "季度汇率滑点套利、日元百倍错扣与合规冻结损耗 ($K)", "value": 480.0 },
      { "scenario": "2. 仅用 PSP 默认 2.5% 换汇 (无 LockFX 走廊与历史退货锚定)", "category": "季度汇率滑点套利、日元百倍错扣与合规冻结损耗 ($K)", "value": 372.0 },
      { "scenario": "3. 300s LockFX 走廊 + ISO 4217 查表 + 原币历史退货 (HTTP 409)", "category": "季度汇率滑点套利、日元百倍错扣与合规冻结损耗 ($K)", "value": 273.6 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "LockFX 锁汇走廊 + ISO 4217 指数查表每季净省 $206.4K (-43%)",
    "subtitle": "Quarterly FX Slippage/Arbitrage, 100x JPY Bug & CBPR2/BoP Loss ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 视觉报告标准映射（`EvaluateCrossBorderTreasury1040thSvg`）

| 卡片编号 | 卡片标题（Headline-as-Finding） | 核心定量/架构结论 |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · CROSS-BORDER TREASURY & LOCKFX`)** | **300秒 LockFX 锁汇走廊 + ISO 4217 表驱动精度 + 退货历史汇率锚定将季度汇损压降 43%（净省 `$206,400`）** | 在 `$480,000` 季度风险池基准下，通过 `HTTP 422 / 403 / 451` 三级门禁将净成本锁定在 `$273,600`（`mandate_token = "treasury_fx_1040th_optim_409"`）。 |
| **Card 2 (`2 / 7` · `SCENARIO: ¥15,000 JPY & RMA FX SHIELD`)** | **100% 拦截把 `¥15,000 JPY` 错扣成 `¥1,500,000` 的百倍事故，并封死退货现汇套利** | 动作判定：`Confirm`（`HTTP 409`），按 `10^0` 精确传参 `15000` 并在退货时强制锚定原单 `capture_fx_id`。 |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 组确定性门禁全覆盖：基线 `200`、未锁汇滑点/退货套利 `422`、日元百倍错扣 `403`、漏 CBPR2/BoP 码 `451`、最优 `409`** | 单元测试 `test_cross_border_treasury_1040th_svg_selection` 100% 通过，零外部网络请求。 |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **输入契约 `CrossBorderTreasury1040thSvgPolicyInput` 与算子 `evaluate_cross_border_treasury_1040th_svg_policy`** | 严格按 `451 -> 403 -> 422 -> 409 -> 200` 优先级返回确定性 JSON 载荷。 |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **负数风险池自动归零保护与多维故障并发时的最高监管等级（`451 > 403 > 422`）抢占测试** | 任何缺失欧盟 `CBPR2 ECB` 加点披露或央行 `BoP Purpose Code` 的跨境付款即便开启锁汇仍 100% 触发 `HTTP 451` 阻断。 |
| **Card 6 (`6 / 7` · `LATENCY`)** | **本地内存级 `ISO 4217` 指数查表与美元等价偏差校验耗时 `< 0.12ms`** | 在发送收单报文前微秒级熔断任何数量级缩放错误。 |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: 跨境电商、全球 OTA、出海 SaaS 与多币种 B2B；`⛔ Not for`: 纯单一本币境内交易** | 明确标注 `provenance: "synthetic"` 与 `independently_reproduced: False`。 |

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **【`LockFX` 锁汇令牌与退货历史汇率锚定 (`HTTP 422`)】** 外币结账报价是否强制绑定带 `300s / 24h TTL` 与 `±60 bps` 走廊的 `quote_fx_id`，且逆向退货（`RMA`）是否物理禁止按当日现汇重算、100% 锚定原交易 `historical_capture_fx_id` 原币退回？
- [ ] **【表驱动 `ISO 4217` 0/2/3 位指数缩放与美元偏差熔断 (`HTTP 403`)】** 代码库是否已彻底清除硬编码 `* 100`，统一调用 `ISO 4217` 指数表（`JPY/KRW=10^0`、`USD/EUR=10^2`、`KWD/BHD=10^3`）并在扣款前校验折合美元偏差 `< ±5%`？
- [ ] **【欧盟 `CBPR2 Art. 3a` 欧洲央行加点披露与央行 `Purpose Code` (`HTTP 451`)】** 欧洲跨币种结账是否显式展示相对于最新 `ECB` 基准汇率的百分比加点，且向印度/巴西/中国等跨境打款是否强制注入法定 `ISO 20022 Purpose Code`？
- [ ] **【多币种 `vIBAN` 自然对冲（`Natural Netting`）优先】** 收到的欧元、英镑、日元、澳元货款是否优先留存在同名原币 `vIBAN` 账户直接用于支付当地物流、云服务与供应商账单，避免一收一付双重换汇？
- [ ] **【周末休市（`Weekend FX Gap`）点差自适应缓冲】** 在周五纽约收盘至周日惠灵顿开盘的全球外汇休市窗口内，报价引擎是否自动利用预购远期额度或切换至原币种结算，避开支付网关高达 `150–200 bps` 的周末防跳空附加点差？
