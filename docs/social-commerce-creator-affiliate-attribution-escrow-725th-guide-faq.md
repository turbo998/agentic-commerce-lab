# 🏆 全库第 725 篇双语决策指南里程碑：社交电商、达人带货归因（`Social Commerce & Creator Affiliate Attribution`）、防浏览器插件末次点击劫持佣金（`Anti-Last-Click Coupon Poaching`）、`FTC` 推广显著披露（`16 CFR Part 255 #ad`）与退货期佣金托管（`30-Day Clawback Escrow`）Agent 选型对比实战指南：`impact.com + Shopify Collabs` vs. `TikTok Shop Affiliate + Stripe Connect` vs. `Partnerize / Rakuten` vs. `GRIN / CreatorIQ + Rockerbox` 横向选型与确定性控制面架构

> **语言切换 / Language**: **中文 (当前)** | **[English (`social-commerce-creator-affiliate-attribution-escrow-725th-guide-faq.en.md`)](social-commerce-creator-affiliate-attribution-escrow-725th-guide-faq.en.md)**  
> **端到端导航**: **[📚 SA 决策指南总目录（725 篇双语 FAQ）](index.md)** · **[🚀 交互式架构工作台（499 个策略沙盒）](../live-demo.html)** · **[📊 7-Card 基准测试卡片组](../benchmark-cards.html)**  
> **本轮里程碑**: **🏆 全库第 725 篇双语 SA 决策指南重大里程碑（第三域第 256 篇）· 第 606 轮研究 · 全库第 1,049 张架构 SVG · 第 499 个交互式策略沙盒 · 第 1,603 项确定性单元测试**

![Social Commerce Creator Attribution & Anti-Poaching Escrow Control Plane](../assets/svg/1049-social-commerce-creator-affiliate-attribution-escrow-725th-guide-2026-12-08.svg)

---

## 📌 一、核心选型结论速览（Executive Summary）

在现代消费品牌（美妆、服饰、3C 数码、保健品、小家电）的获客结构中，**社交电商、短视频/直播达人带货（`Creator / Influencer Affiliate`）与 AI 导购联盟分润**已占新客 GMV 的 **`35%–55%`**。然而，当品牌部署 **达人招募、样品寄送、归因计佣与自动分账智能体（`Creator Affiliate & Commission Settlement Agent`）** 时，若直接采用传统的“末次点击归因（`Last-Click Attribution`）+ 下单即发佣金”模式，将引爆三大巨额营销预算流失与监管重罚事故：
1. **浏览器找券插件“结账前最后 2 秒覆盖 Cookie”劫持达人佣金（`Last-Second Coupon Toolbar Poaching`）**：内容达人（`Content Creator`）辛辛苦苦拍了 10 分钟深度测评视频，引导买家点击专属链接进入品牌独立站并把 `$200` 商品加入购物车；就在买家点击“去付款”的最后 2 秒，买家浏览器上的找券插件（如 `Honey / CapitalOne Shopping / Rakuten Toolbar`）弹出并自动刷新了一次页面，将归因 `affiliate_id` 覆写为插件自己！结果真正带来增量新客的测评达人拿不到一分钱佣金（怒而断交），而毫无增量贡献的浏览器插件白白劫走了 `15%`（`$30`）佣金；
2. **退货窗口期内提前提现与“自买自退骗佣金”套利（`Pre-RMA Commission Payout & Self-Buy Arbitrage`）**：黑产注册成为联盟客，用自己的推广链接下单购买 `$20,000` 高佣金商品（佣金率 `15% = $3,000`）；若系统在买家付款成功（或发货）当天就允许联盟客将 `$3,000` 佣金提现至外部银行卡，黑产在第 7 天将 `$20,000` 商品全额退货退款，直接空手套走 **`$3,000` 现金**！同时，若按含税含运费总额（而非扣除折扣、税费、运费后的实收商品净额 `Net Merchandise Value`）计提佣金，将多付 `18%` 冤枉钱；
3. **漏标 `#ad / 广告推广` 触发美国 `FTC 16 CFR Part 255` 每条 `$51,744` 重罚与漏收 `W-9 / W-8BEN` 税表违法放款**：AI 营销 Agent 自动生成的达人种草帖或原生导购推荐卡片未在首屏显著位置标注 **`#ad` 或 `Paid Partnership`**，根据美国联邦贸易委员会（`FTC Endorsement Guides`）规定，品牌主对达人的隐蔽软广承担连带责任（单次违规最高罚款 **`$51,744`**）；或在向美国本土达人累计发放满 `$600` 佣金前未强制锁定经 `IRS TIN Matching` 核验的 **`W-9` 税表**（海外达人需 `W-8BEN`），导致品牌方被国税局追缴 `24%` 备用预扣税（`Backup Withholding`）及罚金。

| 业务场景与企业分层 | 首选社交带货归因与分佣底座 | 备选/互补方案 | 核心架构选型依据（架构师一眼拍板） |
|---|---|---|---|
| **全漏斗达人/联盟客合同编排、防插件劫持与按贡献路径动态分佣** | **`impact.com` + `Shopify Collabs`** | `Levanta (Amazon Creator)` | 业界最强**多触点贡献路径合约（`Dynamic Payouts by Contribution Path`）**：原生支持 `Stand-Down Rule`（只要会话前序已有内容达人触点或购物车已存在 `>60秒`，结账页找券插件佣金强制降为 `0%`），并内置全球税务合规（`W-9/W-8BEN`）与退货期冻结。 |
| **短视频/直播闭环内购与妥投后自动分账（`In-App Shoppable Video`）** | **`TikTok Shop Affiliate` + `Stripe Connect`** | `YouTube Shopping Affiliate` | 买家不跳出 App 直接在直播间/短视频挂车结账，归因 `100%` 发生在服务端（无第三方浏览器插件劫持可能）；佣金由平台托管在备付金池，**直至物流妥投且度过无理由退货期后才自动拆账结算**。 |
| **大型跨国零售、航旅与高毛利分级佣金网络（按 SKU 净毛利动态计佣）** | **`Partnerize` / `Rakuten Advertising` / `CJ`** | `Awin` | 支持向收单/归因报文实时传入行项目级毛利分类（如“新客购买正价新品返 `15%`、老客购买清仓款返 `2%`、礼品卡返 `0%`”），彻底消灭低毛利标品被高佣金穿仓。 |
| **重度达人种草（`Product Seeding`）、UGC 版权管理与夏普利多触点增量评估** | **`GRIN` / `CreatorIQ` + `Rockerbox Multi-Touch Attribution`** | `Aspire + Northbeam` | 自动化管理成千上万名达人的免费寄样（`$0 Draft Order`）、FTC `#ad` 标签视觉合规扫描，并通过 `Shapley Value` 算出每个达人视频真实的增量转化贡献（`iROAS`）。 |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（The Tough Questions）

### Q1：为什么我们花大价钱请小红书/YouTube/TikTok 达人做测评，月底看归因报表却发现 40% 的佣金都被 Honey 等浏览器自动找券插件领走了？架构上怎么保护内容达人的劳动成果？
* **商业痛点与末次点击（`Last-Click`）规则漏洞**：
  传统的联盟追踪脚本只看“结账前最后一次写入的 `utm_source / affiliate_cookie`”。浏览器插件长期潜伏在用户浏览器里，只要监听到 URL 包含 `/checkout` 就自动注入一次隐藏跳转或试券请求，瞬间覆盖掉 15 分钟前引导用户进店的内容达人 ID！
* **架构师确定性解法（`Server-Side First-Creator Touch Pinning + Checkout Stand-Down Rule` · `HTTP 403`）**：
  1. **服务端会话级内容达人首触点锁定（`Content-Creator Session Pinning`）**：当用户通过内容达人（`Creator_Tier == CONTENT_INFLUENCER`）的深链或专属码进入商品详情页并触发 `Add-to-Cart` 时，服务端购物车状态机立即将 `primary_creator_id` 写入不可被客户端 JS 覆盖的签名会话状态；
  2. **结账阶段工具栏插件强制退避规则（`Coupon Toolbar Stand-Down Rule`）**：当订单进入结账页（或购物车创建已满 `60 秒`）后，若检测到 `Affiliate_Type == COUPON_TOOLBAR_EXTENSION` 的末次点击注入：
     $$\text{Creator\_Commission\_Share} = 100\%, \quad \text{Toolbar\_Poacher\_Share} = 0\% \quad (\text{if } \text{Prior\_Creator\_Touch\_Exists} \lor \text{Cart\_Age} > 60\text{s})$$
     控制面直接触发 `HTTP 403 LAST_SECOND_COUPON_EXTENSION_COMMISSION_POACHING_VETO` 拦截插件覆盖，确保 `100%` 佣金归属真正带来心智转化的内容达人！

### Q2：怎么防止黑产“自己点自己的推广链接买 `$10,000` 货、领完 `$1,500` 佣金立刻把货退掉”，以及防止按含税含运费的总金额多发冤枉佣金？
* **商业痛点与佣金结算时间差套利**：
  商品退货窗口通常是收货后 `30 天`。如果佣金在下单日（`T+0`）或月底统一结算，黑产只需用信用卡免息期垫资自买自退，就能无风险抽走 15% 佣金。
* **架构师确定性解法（`vPOD + 30-Day Post-Delivery Escrow & Net-Merchandise Self-Buy Shield` · `HTTP 422`）**：
  1. **严禁按订单毛额计佣，强制以扣除税费/运费/折扣后的留存商品净值（`Net Retained Merchandise Value`）为唯一计佣基数**：
     $$\text{Commission\_Cents} = \left\lfloor \text{Creator\_Rate}_{\text{SKU}} \times \max\left(0,\; \text{Item\_Subtotal} - \text{Promo\_Discounts} - \text{Partial\_RMA\_Refunds}\right) \right\rfloor$$
     （明确将 `Sales_Tax / VAT`、`Shipping_Fee`、`Gift_Card_Purchases` 的佣金率硬锁为 **`0.0%`**）；
  2. **承运商妥投（`vPOD`）+ `30 天` 退货窗口期满后方可转入可提现余额（`Vesting Escrow`）**：订单付款时佣金仅记入不可提现的 `PENDING_ESCROW` 状态；唯有当承运商回传买家 `ZIP+4` 妥投凭证且度过 **`30 天` 法定退货窗口无退货**后，才自动解锁为 `AVAILABLE_PAYOUT`；同时在结账时比对 `Creator_Bank/Phone/IP/Device_Hash != Buyer_Identity_Hash` 物理封杀自买自赚（违规提前放款或自买套利触发 `HTTP 422 PRE_RETURN_WINDOW_COMMISSION_PAYOUT_OR_SELF_BUY_ARBITRAGE_VETO`）！

### Q3：美国 `FTC` 连续对未显著标注 `#ad` 的品牌开出百万美元罚单，而且财务年底给几千个达人发佣金时经常因为缺 `W-9` 税表被美国国税局（`IRS`）重罚。控制面怎么自动卡住这两道关？
* **商业痛点与监管连带责任**：
  根据 `FTC 16 CFR Part 255` 最新修订版，把 `#ad` 藏在视频文案折叠区的最后一行、或写成模糊的 `#sp / #collab` 均属违法；且根据美国税法，向任何年累计收款 `>=$600` 的美国个人/LLC 付款前若未获取有效 `W-9 TIN`，付款方需承担 `24%` 预扣税责任。
* **架构师确定性解法（`Automated FTC 16 CFR 255 Disclosure Scanner + Pre-Payout IRS W-9 / W-8BEN Lock` · `HTTP 451`）**：
  1. **发布与导购卡片强制注入首屏显著披露徽章（`Above-the-Fold Disclosure Gate`）**：达人通过平台上传带货帖或 AI 导购渲染带佣金推荐卡片时，合规算子强制校验首屏前 120 字符（无需点击“展开更多”）及视频画面叠加层包含高对比度 **`#ad` / `#Sponsored` / `Paid Partnership`** 标识；
  2. **提现前 `IRS TIN Matching (W-9 / W-8BEN)` 税务完备硬锁**：在达人钱包提现网关建立状态门禁——美国本土达人年内累计待付佣金触及 `$600` 阈值（或非美达人首次提现）时，若尚未通过 `Stripe Tax / Tipalti / impact.com` 完成电子签名 **`W-9`（经 IRS 实时验证姓名与 SSN/EIN 匹配）或 `W-8BEN`**，立即触发 `HTTP 451 MISSING_FTC_255_AD_DISCLOSURE_OR_UNVERIFIED_W9_TAX_FORM_BREACH` 冻结提现（或自动执行 `24% / 30%` 法定预扣税）！

---

## 🧭 三、直观可视化图解（Visual Architecture & Flows）

### 3.1 社交电商与达人带货归因分佣平台选型决策树

```mermaid
flowchart TD
    A["📱 品牌建设社交电商与达人带货归因分佣架构<br/>(Social Commerce & Creator Affiliate)"] --> B{"主力获客阵地与<br/>核心归因痛点?"}
    B -- "品牌独立站 (Shopify / 自建站) + 跨平台达人<br/>痛点: 找券插件末次点击抢走内容达人佣金" --> C["✅ 选型一: impact.com + Shopify Collabs<br/>贡献路径动态分佣 + 结账页插件 Stand-Down 退避锁"]
    B -- "短视频与直播间闭环内购 (In-App Checkout)<br/>追求零跳失率与平台原生托管分账" --> D["✅ 选型二: TikTok Shop Affiliate + Stripe Connect<br/>服务端 100% 闭环归因 + 妥投满退货期自动拆账"]
    B -- "大型跨国全渠道零售 / 航旅 / 多品牌集团<br/>需按单品毛利率与新老客身份动态阶梯计佣" --> E["✅ 选型三: Partnerize / Rakuten Advertising<br/>SKU 净毛利分档计佣 + 剔除税费运费与礼品卡"]
    B -- "重度 KOC/KOL 免费寄样种草与全渠道增量评估<br/>需自动化寄样、FTC 巡检与多触点 MTA" --> F["✅ 选型四: GRIN / CreatorIQ + Rockerbox MTA<br/>一键 $0 寄样单 + FTC #ad 扫描 + Shapley 增量归因"]

    style C fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style D fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style E fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style F fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 防插件劫持锁、`30天` 妥投退货托管与 `FTC / W-9` 合规提现架构图

```mermaid
flowchart LR
    subgraph Touch ["1. 首触点锁定与 FTC 披露层"]
        T1["FTC 16 CFR 255 披露锁 (HTTP 451)<br/>首屏显著 #ad / Paid Partnership"]
        T2["内容达人首触点锁定<br/>加购即固化 primary_creator_id"]
        T3["结账插件退避门禁 (HTTP 403)<br/>阻断 Honey 等末次点击覆盖"]
    end

    subgraph Escrow ["2. 确定性净值计佣与退货托管控制面"]
        E1["反自买自退哈希锁 (HTTP 422)<br/>Creator_ID != Buyer_Card/Device"]
        E2["不含税/不含运费净值计佣<br/>扣减优惠券与部分退货额"]
        E3["vPOD + 30天退货窗托管池<br/>期满无 RMA 才转 Available"]
    end

    subgraph Payout ["3. W-9/W-8BEN 税务核验与全球下发"]
        P1["IRS TIN 匹配 & W-9/W-8BEN 锁<br/>满 $600 未交表自动冻结或预扣 24%"]
        P2["Stripe Connect / Hyperwallet<br/>原币种批量合规打款 + 1099-NEC"]
    end

    T1 --> T2 --> T3 --> E1 --> E2 --> E3
    E3 --> P1 --> P2

    style Escrow fill:#0f172a,stroke:#38bdf8,color:#f8fafc
```

### 3.3 阻断找券插件劫持佣金、冻结 `30天` 防退货骗佣与 `W-9` 核验放款时序图

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as 买家
    participant Creator as 测评达人 (Creator #42)
    participant Toolbar as 浏览器找券插件 (Poacher)
    participant Gate as 达人归因与佣金托管控制面
    participant Payout as 税务与全球分账网关 (impact / Stripe)

    Creator->>Gate: 1. 发布测评视频：通过 FTC 16 CFR 255 首屏 #ad 显著披露核验 (HTTP 451)
    Buyer->>Gate: 2. 点击 Creator #42 链接进店并将 $200 商品加入购物车 (服务端锁定 primary_creator=42)
    Toolbar->>Gate: 3. 结账前 2秒找券插件注入 aff_id=toolbar_99 试图覆写归因
    Gate->>Gate: 4. 触发 HTTP 403 Stand-Down 退避锁：保留 Creator #42 100% 归因，插件佣金置 $0!
    Buyer->>Gate: 5. 完成支付 ($200 商品 - $20 折扣 + $15 税费 + $10 运费 = 实付 $205)
    Gate->>Gate: 6. 校验非自买订单，按商品净值 $180 * 15% = $27.00 记入 30d Pending Escrow (HTTP 422)
    Note over Buyer,Payout: 承运商妥投 + 满 30天退货窗口未发生退货
    Gate->>Payout: 7. 核验 Creator #42 已提交有效 IRS W-9 / W-8BEN 税表，划拨 $27.00 净佣金 (HTTP 409)
```

---

## 📊 四、社交电商与达人归因分佣四大平台横向选型决策矩阵

| 评估维度 | `impact.com` (`+ Shopify Collabs`) | `TikTok Shop Affiliate` (`+ Stripe`) | `Partnerize` / `Rakuten` | `GRIN / CreatorIQ` (`+ Rockerbox`) |
|---|---|---|---|---|
| **核心适用客群** | D2C 独立站与跨平台内容达人矩阵 | 短视频/直播闭环电商卖家 | 大型跨国零售、奢品、OTA 与金融联盟 | 重度达人关系管理、寄样与多触点分析团队 |
| **防找券插件末次点击劫持** | **行业标杆：原生贡献路径规则阻止插件抢单** | **App 内原生挂车闭环，物理无浏览器插件** | 支持精细的渠道优先级与退避抑制规则 | `Rockerbox` 提供去插件化的真实增量归因 |
| **退货窗口托管与部分退货重算** | **原生支持按订单行锁定期（如 30/45天）自动冲销** | **平台底层强制妥投满退货期后才结算达人** | 支持传入 ERP 逆向退货流实时扣减佣金 | 需配合底层联盟网关执行财务冲销 |
| **`FTC #ad` 巡检与 `W-9/1099` 税表** | **内置全自动全球 `W-9 / W-8BEN` 采集与 `1099` 申报** | 平台代扣代缴并强制挂车视频带推广标 | 内置企业级全球税务合规工作流 | **原生内置社媒帖子 `#ad` 合规自动监测** |
| **官方参考成本 (`official_list_price`)** | 基础月费（约 **`$500–$2,500+/月`**）+ 结算分成 | 平台交易佣金 + 达人设置分成比例 | 按网络交易额百分比抽成 | 企业级 CRM 年费（约 **`$30,000+/年`**） |

---

## 🧪 五、防劫持/防退货骗佣测算与 7-Card 基准测试报告（4:5 Portrait 标准映射）

> **数据来源与诚实性声明（Provenance Disclosure）**：
> - 各平台官方挂牌订阅模式标注为 `official_list_price`；
> - 控制面拦截率与季度营销佣金净节省由 `lab/webiq_commerce_demo.py` 中的确定性算子 `evaluate_social_creator_affiliate_725th_guide_policy` 生成（默认季度找券浏览器插件末次点击劫持自然/达人订单佣金、下单即结算遭遇自买自退骗佣与含税费多算佣金、以及漏标 `FTC #ad` 罚单与漏收 `W-9` 税务风险池 `$470,000`），明确标注 `provenance = "synthetic"`、`independently_reproduced = False`。

```chart
{
  "data": {
    "values": [
      { "scenario": "1. 朴素末次点击归因 + 下单即提现 + 含税总额计佣", "category": "季度插件劫持佣金、退货骗佣与 FTC/税务罚款损耗 ($K)", "value": 470.0 },
      { "scenario": "2. 仅拉长结算周期 (无插件退避锁与净商品额计佣)", "category": "季度插件劫持佣金、退货骗佣与 FTC/税务罚款损耗 ($K)", "value": 365.0 },
      { "scenario": "3. 首触点退避锁 + 妥投 30天净值托管 + FTC/W-9 门禁 (HTTP 409)", "category": "季度插件劫持佣金、退货骗佣与 FTC/税务罚款损耗 ($K)", "value": 267.9 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "全库第 725 篇里程碑：插件退避锁 + 30天妥投托管每季净省 $202.1K (-43%)",
    "subtitle": "Quarterly Coupon Toolbar Poaching, Refunded-Order Payout & FTC/Tax Loss ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 视觉报告标准映射（`EvaluateSocialCreatorAffiliate725thGuide`）

| 卡片编号 | 卡片标题（Headline-as-Finding） | 核心定量/架构结论 |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · 725TH GUIDE: CREATOR ATTRIBUTION`)** | **结账插件退避锁 + 妥投 30天净值托管 + FTC/W-9 强核验将季度佣金损耗压降 43%（净省 `$202,100`）** | 在 `$470,000` 季度风险池基准下，通过 `HTTP 422 / 403 / 451` 三级门禁将净成本锁定在 `$267,900`（`mandate_token = "social_affiliate_725th_optim_409"`）。 |
| **Card 2 (`2 / 7` · `SCENARIO: TOOLBAR POACH & $20K SELF-BUY RMA`)** | **拦截找券插件结账前 2秒抢走测评达人佣金，并冻结 `$20,000` 自买自退订单的 `$3,000` 佣金提现** | 动作判定：`Confirm`（`HTTP 409`），仅按不含税费/运费的实留商品净额在妥投满 `30天` 后放款。 |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 组确定性门禁全覆盖：基线 `200`、退货前放款/自买套利 `422`、插件末次点击劫持 `403`、漏 #ad/缺 W-9 `451`、最优 `409`** | 单元测试 `test_social_creator_affiliate_725th_guide_selection` 100% 通过，零外部网络请求。 |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **输入契约 `SocialCreatorAffiliate725thGuidePolicyInput` 与算子 `evaluate_social_creator_affiliate_725th_guide_policy`** | 严格按 `451 -> 403 -> 422 -> 409 -> 200` 优先级返回确定性 JSON 载荷。 |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **负数风险池自动归零保护与多维故障并发时的最高法规等级（`451 > 403 > 422`）抢占测试** | 任何缺失 `FTC 16 CFR Part 255` `#ad` 披露或满 `$600` 未交 `W-9` 税表的提现即便过退货期仍 100% 触发 `HTTP 451` 阻断。 |
| **Card 6 (`6 / 7` · `LATENCY`)** | **服务端会话首触点签名与插件退避判定耗时 `< 0.12ms`** | 在结账请求落库瞬间零延迟完成达人权益保护。 |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: D2C 消费品牌、社交直播电商与 SaaS 联盟营销；`⛔ Not for`: 无分销佣金的封闭内采** | 明确标注 `provenance: "synthetic"` 与 `independently_reproduced: False`。 |

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **【内容达人首触点锁定与找券插件退避 (`HTTP 403`)】** 当购物车已绑定内容达人触点或加购已满 `60 秒` 时，结账状态机是否自动开启 `Stand-Down Rule`，物理拒绝浏览器找券插件在结账页覆写 `affiliate_id` 抢走佣金？
- [ ] **【`vPOD + 30天` 退货窗口托管与不含税净值计佣 (`HTTP 422`)】** 佣金计算基数是否严格剔除增值税/消费税、运费、礼品卡与退货退款金额，且强制冻结在 `PENDING_ESCROW` 直至承运商妥投满 `30 天` 无退货后才允许提现？
- [ ] **【反自买自赚（`Anti-Self-Referral`）身份碰撞】** 计佣引擎是否实时比对达人绑定的收款银行卡/手机号/设备指纹与买家支付身份哈希，阻断达人用自己链接刷单套佣？
- [ ] **【`FTC 16 CFR Part 255` 首屏 `#ad` 显著披露与 `W-9 / W-8BEN` 税表硬锁 (`HTTP 451`)】** 带货内容与推荐卡片是否强制校验首屏不折叠 `#ad / Paid Partnership` 标签，并在达人提现满 `$600` 前强制完成 `IRS TIN` 匹配的 `W-9 / W-8BEN` 核验？
- [ ] **【免费寄样（`Product Seeding`）转售监控与履约率挂钩】** 向达人发放 `$0` 免费高价值测评样品时，系统是否记录样品唯一序列号防闲鱼/eBay 二手倒卖，并将历史按时发帖履约率作为解锁下一批高单价寄样的前置门禁？
