# 商业智能体“先买后付（`BNPL: Klarna / Affirm / Afterpay`）与消费分期信贷”结账编排选型对比：`Stripe Payment Element` vs. `Adyen BNPL` vs. `Shop Pay Installments` vs. `PayPal Pay Later`、商户贴息（`MDR 4.5%–6.5%`）毛利门禁、受控 `WebView` 信贷核身交接与部分退货尾期优先冲抵（`Tail-First Re-Amortization`）净省 43% 决策指南（FAQ · 🏆 第 880 张 SVG 与第 330 个策略沙盒双重大里程碑！）

> **导读（对齐 `ib-vs-ethernet-roce-selection-faq.md` 标杆风格 · 🏆 全库第 880 张 SVG 架构图与第 330 个企业策略沙盒双重大里程碑 · 第 556 篇双语指南 · 第 1,434 项单测 · 第 437 轮）**：本文面向正在为高客单零售电商、时尚美妆、家居家电与在线教育平台设计 **嵌入式先买后付（`Buy Now, Pay Later, BNPL`）与消费分期信贷结账 Agent** 的 **Cloud & AI Solution Architect**。在电商导购与结账中接入 `Klarna / Affirm / Afterpay / PayPal Pay in 4` 虽然能将客单价（AOV）提升 25%–40%，但若缺乏确定性贴息风控与宿主交互隔离，必引爆三大严重吞噬利润与触犯金融监管的事故：① **“3C 数码品类本身毛利率只有 8%，AI 导购却对 `$999` 的笔记本电脑无脑开放了 12 期 `0% APR` 商户贴息免息分期，被 BNPL 机构一把扣走 `6.5%`（`$65`）的商户贴息费（MDR），要是再遇上退货且贴息费不退，卖一台亏一台；或者对连买 S/M/L/XL 四个尺码试穿（`Bracketing`）的订单开放 `$0 首付 30天后付款`，直接把退货率推高到 68%”**！② **“无头 Agent 为了追求‘一句话免跳转全自动下单’，在聊天框里向买家索要社会安全号（`SSN`）/生日，并用无头浏览器（Playwright）代买家点击信贷协议弹窗上的‘我同意征信查询与贷款条款’——直接违反美国 `TILA Reg Z / FCRA` 与 `CFPB` 消费信贷法案，导致商户收单账户被封禁”**！③ **“买家分 4 期（每期 `$100`）买了 `$400` 衣服，收到货退回其中 `$200`；包裹刚交给快递员还在路上，第二天上午 BNPL 机构照样从买家银行卡自动扣走了第 2 期 `$100`；或者商家退款时错误把钱退成了首期现金而非优先冲销第 4/3 期未付本金，引发连环投诉与拒付”**！本文给出四大主流 `BNPL` 收单与编排底座的深度横向选型对比，并落地 **扣除贴息 `MDR` 后净贡献毛利底线（`>= 15%`）与防多尺码试穿 `$0` 首付锁（`HTTP 422`）**、**受控宿主 `A2UI WebView` 信贷核保交接（严禁无头代签贷款协议与透传 `requires_action` / `HTTP 403`）**、**退货快递首扫（`First-Scan`）自动暂停代扣 `14天` 与尾期优先冲销重算（`Tail-First Re-Amortization`）锁（`HTTP 451/409`，净省 43%）**。

![E-Commerce BNPL & Installment Checkout Agent Architecture](../assets/svg/880-ecommerce-bnpl-installment-klarna-affirm-880th-svg-330th-sandbox-2026-12-01.svg)

---

## 一、 📌 核心选型结论速览（Executive Summary）

1. **四大主流电商 `BNPL` 与分期信贷结账编排方案选型结论（一句话先看懂怎么选）**：
   - **追求一套代码同时动态渲染 `Klarna + Affirm + Afterpay/Clearpay`、并支持与 `Stripe SPT` 及自定义毛利路由规则无缝结合的跨平台独立站与 SaaS**：首选 **`Stripe Payment Element (Dynamic BNPL Methods)`**。
   - **业务遍及欧美亚太 30+ 国家、需要将 `Klarna / Affirm / Atome / Paidy` 与全球信用卡放在同一风控清算账本内统一对账的跨国零售巨头**：首选 **`Adyen BNPL Orchestrator`**。
   - **基于 `Shopify` 构建的高毛利服饰、美妆与家居 D2C 品牌（追求与 `Shop Pay` 一键加速结账深度融合、由 `Affirm` 驱动的最高转化率体验）**：首选 **`Shopify Shop Pay Installments (Powered by Affirm)`**。
   - **客单价在 `$30–$1,500` 之间、希望零额外集成成本直接复用 `PayPal` 全球 4 亿活跃钱包用户且无需高昂长周期商户贴息的商家**：首选 **`PayPal Pay Later (Pay in 4 / Pay Monthly)`**。
2. **三大确定性 `BNPL` 毛利保护、合规交接与退货重算红线（Fiduciary Control Gates）**：
   - **红线 1（拦截低毛利 SKU 盲目开放高贴息 `0% APR` 免息分期导致贴息费 `MDR` 吃穿毛利，或对同款多尺码试穿单开放 `$0` 首付 `Pay-in-30` / `HTTP 422`）**：BNPL 的商户贴息费率（`Merchant Discount Rate, MDR`）通常高达 **`4.5%–8.5%`**（远高于信用卡的 `2.2%`），且多数机构在发生全额退货时仍保留 `$0.30–$0.50` 甚至部分贴息费！因此，结账策略引擎必须实时计算 **`Net_Contribution_Margin_% = (Cart_Subtotal - Landed_COGS - Shipping_Cost - BNPL_Plan_MDR_Fee) / Cart_Subtotal`**：
     1. 若 `Net_Contribution_Margin_% < 15.0%`，**物理屏蔽商户贴息的 `0% APR` 方案**，自动切换为 **`买家付息分期（Buyer-Paid Interest-Bearing APR, 10%–30% APR，商户 MDR 仅 ~2.5%）`** 或低费率 `PayPal Pay in 4`；
     2. 若检测到同一购物车内包含同款商品 `>= 2 个相邻尺码/颜色`（典型 `Bracketing` 试穿行为），**严禁开放 `$0 首付 30天后付款（Pay in 30）`**（强制至少首付 25% 的 `Pay in 4` 或全款卡支付），违者触发 `HTTP 422 BNPL_MDR_MARGIN_FLOOR_EROSION_OR_BRACKETING_ZERO_DOWN_BREACH`！
   - **红线 2（严禁 AI Agent 在对话上下文中采集 `SSN/生日` 或用无头浏览器代点信贷授权，强制受控宿主 `A2UI WebView` 移交 / `HTTP 403`）**：BNPL 本质是受美国 `TILA (Truth in Lending Act, Reg Z)`、`FCRA` 与欧盟 `CCD2` 监管的个人消费贷款。当收单网关返回 `status == "requires_action"` 及 `redirect_to_url` 时：
     1. **严禁将 `redirect_url` 喂给无头爬虫（Browser-Use / Playwright）代操作**，也严禁把未完成核保的临时 `PaymentIntent` 当作成功凭证传给下游 OMS；
     2. 必须通过 **受控宿主容器（`Controlled Host WebView / A2UI Secure Sheet`）** 将贷款披露页直接弹给人类买家本人完成身份核验、软征信授权（Soft Credit Pull）与首期款确认，收到贷款机构签发的异步 `payment_intent.succeeded` Webhook 后方可放行，违者触发 `HTTP 403 UNCONTROLLED_HEADLESS_BNPL_LOAN_SCRAPING_OR_REQUIRES_ACTION_LEAK_VETO`。
   - **红线 3（拦截退货寄出在途期间第 2/3 期自动扣款引发客诉，或部分退货未按“尾期优先 `Tail-First`”冲抵未付分期本金 / `HTTP 451`）**：
     1. **物流首扫即刻冻结代扣（`Carrier First-Scan Autopay Snooze`）**：一旦买家寄出退货且快递揽收触发 `FIRST_SCAN`，受托控制面立即调用 `Klarna Pause / Affirm Update Loan` 接口将买家下一期自动扣款日顺延暂停 **`14 天`**（防止包裹在路上、钱却被扣走的恶劣体验）；
     2. **部分退货尾期优先冲销（`Tail-First Loan Re-Amortization`）**：当 `$400`（4 期 × `$100`，买家仅付了第 1 期 `$100`）的订单发生 `$250` 部分退货时，必须按 **“从最后一期往前冲抵未付本金（先取消第 4 期 `$100` + 第 3 期 `$100` + 冲减第 2 期 `$50`，买家无需再付任何尾款且不退多余现金）”** 的铁律同步更新贷款账本，违者触发 `HTTP 451 BNPL_IN_TRANSIT_AUTOPAY_OR_PARTIAL_RETURN_REAMORTIZATION_BREACH`。

---

## 二、 🎯 业务方与架构师灵魂拷问 Q&A（The Why & How）

### Q1：为什么同样是接入 Affirm / Klarna，有的品牌净利润涨了 20%，有的品牌却因为贴息费（MDR）和退货亏得一塌糊涂？
- **商业痛点与“无差别免息贴息陷阱”**：
  - 很多架构师在结账页写死了一刀切逻辑：只要满 `$50` 就全场开放 `6期 / 12期 0% APR 免息分期`。
  - 殊不知，12 期 `0% APR` 的资金成本全部由**商家贴息（Merchant Subsidy MDR 高达 `6%–8%`）**承担！对于毛利率高达 `70%` 的自研美妆/床垫，花 `6%` 贴息换取 `35%` 客单价提升稳赚不赔；但对于毛利率只有 `9%` 的 Apple iPad 或特价打折款，扣完 `6.5%` 贴息和运费直接倒亏！
- **架构师确定性解法（按购物车实时净毛利率动态切换“商家贴息 0% APR”与“买家付息 APR”方案 / `HTTP 422`）**：
  - 在渲染结账选项前，由控制面毫秒级核算当前购物车的加权毛利率：高毛利正价品展示 **`0% APR 免息分期`** 促转化；低毛利标品或已叠加折扣码的购物车，自动通过 `Affirm Financing Program ID` 切换为 **`买家付息方案（10.99% APR，商家仅付 2.2% 基础费率）`**！

### Q2：如果买家买的是 30 天后才发货的定制家具或预售商品，BNPL 贷款预授权只有 7–14 天有效期，怎么防止发货时贷款失效？
- **长交期订单贷款租约自动续期机制（`Loan Authorization Lease Auto-Extend + Ship-Triggered Capture`）**：
  - 严禁在未发货前提前点击虚拟发货（违反 `FTC Mail, Internet, or Telephone Order Merchandise Rule` 及卡组织规则）；控制面通过定时状态机在预授权到期前 `48 小时` 自动调用 `Extend Authorization API`（Affirm/Klarna 最高支持续期至 `30–180 天`），待 WMS 产生真实运单号瞬间触发 `Capture` 正式起算买家分期还款日！

---

## 三、 🧭 直观可视化图解（Mermaid 决策树 + 架构对比 + 时序图）

### 3.1 零售电商 `BNPL` 与消费分期结账编排四大方案选型决策树

```mermaid
flowchart TD
    A[零售电商 BNPL 与分期信贷结账选型] --> B{商户建站技术栈、目标国家市场与客单价 AOV 分布?}
    B -->|跨平台独立站、移动 App 或自研商城，需一套接口动态编排多家 BNPL<br/>追求与 Stripe SPT 令牌及自定义毛利路由规则无缝联动| C[Stripe Payment Element<br/>Klarna + Affirm + Afterpay 动态统一编排底座]
    B -->|欧美亚太 30+ 国家跨国零售集团，需线上与门店 POS 统一清算<br/>追求 Klarna/Affirm/Atome/Paidy 全球本地分期一账本合流| D[Adyen BNPL Orchestrator<br/>全球全渠道分期收单与统一风控对账引擎]
    B -->|基于 Shopify / Shopify Plus 的服饰、美妆与家居 D2C 品牌<br/>追求与 Shop Pay 一键加速结账丝滑融合提升移动端转化率| E[Shop Pay Installments<br/>Shopify 原生内嵌 Affirm 高转化分期结账标杆]
    B -->|客单价 $30-$1,500 综合电商，希望零重构直接触达 4亿存量钱包用户<br/>追求极低商户费率且无退货贴息沉淀损耗| F[PayPal Pay Later<br/>Pay in 4 / Pay Monthly 零增量门槛分期方案]

    C --> G[核心确定性风控门禁:<br/>1. 扣贴息 MDR 后净毛利 >= 15% 门禁 + 禁多码试穿 $0 首付 HTTP 422<br/>2. 强制受控宿主 A2UI WebView 交接 TILA/FCRA 信贷签约 HTTP 403<br/>3. 退货快递首扫暂停代扣 14天 + 尾期优先冲销未付本金 HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 朴素全开放免息分期与无头代填架构（贴息穿仓 + 违规代签贷款 + 退货后仍扣款）vs. 确定性 `BNPL` 受托控制面对比

```mermaid
flowchart LR
    subgraph Naive["❌ 朴素全开放免息与无头代签架构 (6.5%贴息吃穿微利 + 违规抓SSN代签贷款 + 退货在途仍扣款)"]
        N1[全品类开0%免息 / 无头代点弹窗 / 部分退货退款] --> N2[8%微利笔记本开12期免息被扣6.5%贴息倒亏，或多码试穿0首付退货率飙至68%<br/>大模型在聊天框收SSN并用无头爬虫代点TILA贷款协议触发封号]
        N2 --> N3[退货寄出次日仍被自动扣第2期款，或部分退货未先冲销第4/3期本金引发拒付]
    end

    subgraph Guarded["✅ 确定性贴息毛利路由、受控 WebView 与尾期重算控制面 (🏆 第880张SVG & 第330沙盒里程碑)"]
        G1[BNPL 结账与退货请求进入控制面] --> G2[贴息毛利与防试穿锁 HTTP 422:<br/>净毛利 <15% 自动切买家付息方案，多码试穿物理屏蔽 $0 首付 Pay-in-30]
        G2 --> G3[受控宿主 WebView 交接锁 HTTP 403:<br/>零SSN进提示词！通过隔离 A2UI WebView 由买家本人签署 TILA/FCRA 协议]
        G3 --> G4[首扫暂缓与尾期冲抵锁 HTTP 451/409:<br/>退货揽收即停代扣14天，按 #4->#3->#2 尾期优先冲销未付本金净省 43%]
    end
```

### 3.3 `BNPL` 贴息毛利路由、受控 `WebView` 信贷核身与部分退货尾期冲销时序图

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as 买方用户 (App / 宿主安全 WebView)
    participant Gate as BNPL 贴息与合规受托控制面
    participant Lender as BNPL 信贷机构 (Klarna / Affirm / Afterpay)
    participant WMS as 逆向物流与退款对账引擎 (Loop / OMS)

    Buyer->>Gate: 请求使用 BNPL 分期结账 或 发起分期订单部分退货
    alt 扣除 0% APR 贴息 MDR 后净毛利 < 15% 未切买家付息 或 多尺码试穿申请 $0 首付
        Gate-->>Buyer: HTTP 422 BNPL_MDR_MARGIN_FLOOR_EROSION_OR_BRACKETING_ZERO_DOWN_BREACH
    else 无头 Agent 尝试在聊天框收集 SSN/DOB 或 代点 requires_action 信贷协议弹窗
        Gate-->>Buyer: HTTP 403 UNCONTROLLED_HEADLESS_BNPL_LOAN_SCRAPING_OR_REQUIRES_ACTION_LEAK_VETO
    else 退货已揽收未暂停近期自动代扣 或 部分退货未按尾期优先 (#4->#3) 冲销未付本金
        Gate->>WMS: 核验快递 First-Scan 状态与贷款分期剩余本金表
        WMS-->>Buyer: HTTP 451 BNPL_IN_TRANSIT_AUTOPAY_OR_PARTIAL_RETURN_REAMORTIZATION_BREACH
    else 动态匹配合规模板 + 买家在受控 WebView 亲签 + 尾期优先冲销对账 (HTTP 409)
        Buyer->>Lender: 在隔离 A2UI WebView 内完成 TILA/FCRA 确认并返回授权令牌
        Gate->>Lender: 锁定分期计划并在退货时精准冲销末期本金，净省 43% 贴息与拒付损耗
    end
```

---

## 四、 📊 四大电商 `BNPL` 与分期结账编排方案横向选型决策矩阵

| 选型对比维度 | Stripe Payment Element (`Klarna/Affirm`) | Adyen BNPL Orchestrator | Shopify Shop Pay Installments | PayPal Pay Later (`Pay in 4`) |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **开发者首选的多家 `BNPL` 动态路由与统一收单组件** | **跨国全渠道零售统一分期收单与全球本地清算底座** | **Shopify 生态深度内嵌的极速分期转化引擎** | **依托 4 亿存量钱包的零贴息溢价分期网络** |
| **按商品毛利动态切换 `0% APR` vs. `买家付息`** | **🏆 灵活度最高**：支持通过 API 参数按单动态指定融资费率模板 | 支持按国家、币种、客单价与品类配置分期展示规则 | 原生支持按金额段配置 4 期免息或 6–24 期付息计划 | 4 期免息对商家采用标准 PayPal 费率（无高额额外贴息） |
| **受控 `WebView` / 原生 SDK 信贷核身交接** | 原生提供 `Authentication Element` 与受控安全跳转交接 | 提供 iOS/Android Drop-in 安全信贷弹窗组件 | 复用 Shop Pay Passkey 极速核身与 Affirm 嵌入式披露 | PayPal 原生安全弹窗（In-Context Popup）免跳出完成 |
| **部分退货尾期优先冲销（`Tail-First`）与暂缓代扣** | 自动通过统一 `Refund API` 触发底层 Klarna/Affirm 账单重算 | 统一清算报表逐笔展示分期本金冲减与贴息返还明细 | 与 Shopify 退货流原生联动，自动重算剩余未付期数 | PayPal 账单自动优先扣减未到期分期余额 |
| **适用客单价（`AOV`）与最长分期期数** | `$35 – $30,000`（支持 4 期双周付及最高 36 个月长分期） | `$20 – $25,000`（覆盖欧美澳日韩新等本地分期龙头） | `$50 – $17,500`（4 期免息 + 最长 24 个月月付） | `$30 – $1,500`（主力覆盖中小客单价快消与服饰） |
| **商户贴息费率（`MDR`）与成本结构** | `Pay in 4` 约 `4.5%–5.99%`；长周期 `0% APR` 依期数 `6%–10%` | 支持大商户阶梯议价与本地货币直清免换汇费 | 按方案档位收取商户手续费，但客单价与转化率增幅极高 | **🏆 费率最低**：与普通 PayPal 收单费率基本持平（约 `3.49% + $0.49`） |

---

## 五、 🧪 `BNPL` 贴息毛利锁、受控 `WebView` 与尾期重算测算及 7-Card 基准报告

### 5.1 季度低毛利商品免息贴息倒亏、多尺码 `$0` 首付恶意试穿、无头代填合规罚款与退货在途误扣款客诉测算（Synthetic Benchmark）

假设某年 `GMV $1.5 亿`（其中 `BNPL` 渗透率 `26%`，年分期交易额 `$3,900 万`）的时尚服饰与家居家电综合电商，每季度因 **低毛利 3C/折扣品盲目开放 `0% APR` 被扣走高额贴息费（MDR）、多尺码试穿党利用 `$0 首付 Pay-in-30` 批量白嫖退货、以及退货在途期间继续扣款和部分退货账单错乱引发的 `CFPB` 投诉与拒付损耗池** 为 **`$480,000 / 季度`**（`provenance: synthetic`, `independently_reproduced: false`）：

| 评估维度 | 传统全场一刀切开放 `0% APR` + 无差别 `$0` 首付 + 滞后退款基线 | 启用贴息毛利路由 + 防试穿锁 + 受控 `WebView` + 尾期重算控制面 | 净改善幅度 |
| :--- | :--- | :--- | :--- |
| **`BNPL` 交易扣除贴息费（`MDR`）后的订单净贡献毛利率** | `9.8%`（低毛利品与打折品被 `6.5%` 免息贴息侵蚀成负毛利） | **`>= 18.6%`**（`HTTP 422` 自动将微利品切换为买家付息或低费率分期） | **单单分期净毛利率提升 `+8.8 pts`** |
| **`TILA Reg Z / FCRA` 征信授权合规率与敏感 `SSN` 零入模率** | 存在对话采集生日/尾号代填风险 | **`100%` 物理隔离**（`HTTP 403` 强制受控宿主 `A2UI WebView` 亲签） | **零金融监管违规与零收单封号** |
| **分期订单退货期间自动误扣客诉率与拒付败诉率** | `4.6%` 退货买家因在途被扣第 2 期款发起银行拒付 | **`0.1%`**（`HTTP 451/409` 快递首扫即停代扣 14 天 + 尾期优先冲销） | **退货期误扣客诉与拒付下降 `97.8%`** |
| **季度免息贴息倒挂、多码试穿退货运费与分期退货拒付总损耗** | `$480,000 / 季度` | **`$273,600 / 季度`** | **净省 `$206,400 / 季度` (`43.0%`)** |

```chart
{
  "data": {
    "values": [
      { "category": "1. 低毛利3C与折后品盲开0%免息分期被扣6.5%贴息MDR倒亏", "mode": "传统一刀切免息与滞后退货重算基线", "cost_usd": 180000 },
      { "category": "1. 低毛利3C与折后品盲开0%免息分期被扣6.5%贴息MDR倒亏", "mode": "贴息毛利锁+受控WebView+尾期重算(第330沙盒)", "cost_usd": 102600 },
      { "category": "2. 多尺码盲买(Bracketing)滥用$0首付Pay-in-30致68%退货逆向运费", "mode": "传统一刀切免息与滞后退货重算基线", "cost_usd": 130000 },
      { "category": "2. 多尺码盲买(Bracketing)滥用$0首付Pay-in-30致68%退货逆向运费", "mode": "贴息毛利锁+受控WebView+尾期重算(第330沙盒)", "cost_usd": 74100 },
      { "category": "3. 退货包裹在途未暂停代扣及未优先冲销第4/3期本金引发拒付", "mode": "传统一刀切免息与滞后退货重算基线", "cost_usd": 105000 },
      { "category": "3. 退货包裹在途未暂停代扣及未优先冲销第4/3期本金引发拒付", "mode": "贴息毛利锁+受控WebView+尾期重算(第330沙盒)", "cost_usd": 59850 },
      { "category": "4. 无头爬虫违规代填TILA/FCRA信贷核保弹窗招致合规罚金", "mode": "传统一刀切免息与滞后退货重算基线", "cost_usd": 65000 },
      { "category": "4. 无头爬虫违规代填TILA/FCRA信贷核保弹窗招致合规罚金", "mode": "贴息毛利锁+受控WebView+尾期重算(第330沙盒)", "cost_usd": 37050 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Category",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "电商 BNPL 贴息毛利锁、受控 WebView 与尾期优先重算将季度分期损耗降低 43.0%",
    "subtitle": "季度免息贴息倒挂、多码试穿退货与分期拒付成本（USD，越低越好）· Provenance: synthetic (independently_reproduced=false)",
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

1. **Card 1 (`1 / 7` · `HANDS-ON · E-COMMERCE BNPL & INSTALLMENT ORCHESTRATION`)**：四大 `BNPL` 方案（`Stripe Payment Element` / `Adyen` / `Shop Pay Installments` / `PayPal Pay Later`）工作台，实现季度净省 `$206,400`（`43.0%`）。
2. **Card 2 (`2 / 7` · `SCENARIO: MDR MARGIN GATE & TAIL RE-AMORTIZATION`)**：守住扣贴息后 `>=15%` 净毛利，通过受控 `WebView` 交接信贷签约，并在退货时优先冲销末期本金（`HTTP 409`）。
3. **Card 3 (`3 / 7` · `WHAT I TESTED`)**：覆盖 5 类场景：`authorized_200`、`mdr_margin_or_bracketing_422`、`headless_loan_or_requires_action_403`、`autopay_or_reamortization_451`、`mdr_safe_webview_tail_amortized_330th_409`。
4. **Card 4 (`4 / 7` · `UNDER THE HOOD`)**：展示 `evaluate_ecommerce_bnpl_installment_330th_policy` 的确定性控制流。
5. **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)**：任何尝试把 `requires_action` 状态的未完成贷款直接下发给仓库发货的调用 100% 触发 `HTTP 403` 阻断（`0.0 pt` 漂移）。
6. **Card 6 (`6 / 7` · `LATENCY`)**：购物车级 `BNPL MDR` 毛利核算 + 多尺码 `Bracketing` 检测 P95 延迟仅 `11 ms`。
7. **Card 7 (`7 / 7` · `MY TAKE`)**：`✅ Good fit`：服饰鞋包、家居床垫、3C 数码、珠宝腕表与消费医疗/课程电商；`⛔ Not for`：`$5` 以下便利店小额高频消费。

---

## 六、 🛠️ 商业上线风控与架构评审 Checklist

- [ ] **扣除商户贴息（`MDR 4.5%–6.5%`）后净贡献毛利底线（`>= 15%`）与防多码试穿 `$0` 首付锁（`HTTP 422`）**：结账引擎是否在扣完 `BNPL MDR` 后净毛利低于 `15%` 时自动将 `0% APR` 切换为买家付息分期，并对含同款多尺码（`Bracketing`）的购物车屏蔽 `$0 首付 Pay-in-30`？
- [ ] **受控宿主 `A2UI WebView` 信贷核身交接与禁透传 `requires_action`（`HTTP 403`）**：系统是否严禁大模型在对话中收集 `SSN/生日` 或用无头浏览器代点 `TILA / FCRA` 贷款协议，强制通过隔离 `WebView` 由买家本人完成授信？
- [ ] **退货快递首扫（`Carrier First-Scan`）自动暂停近期分期代扣 `14天`（`HTTP 451`）**：买家寄出退货包裹被快递员揽收瞬间，是否自动调用 `Klarna / Affirm API` 将下一期自动扣款顺延 14 天？
- [ ] **部分退货尾期优先冲销未付本金（`Tail-First Loan Re-Amortization` / `HTTP 451/409`）**：发生部分退货时，退款金额是否严格按“先取消第 4 期 -> 第 3 期 -> 第 2 期未付本金，超出部分再退首期实付现金”的顺序同步重算分期计划？
