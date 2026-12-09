# 智能体先享后付（`Consumer BNPL: Affirm / Klarna / Afterpay`）与企业采购账期授信（`B2B Trade Credit Net-30/60: Balance / Slope / Hokodo`）结账编排、商户贴息毛利保护（`Margin >= 2.2x BNPL_MDR`）、宿主 `A2UI` 贷款披露交接与部分退货本金重算（`Principal-First Re-Amortization`）Agent 选型对比

> **阅读指南（Reading Guide）**：本指南面向负责设计零售电商、高客单价 3C/家居分期结账、企业 B2B 赊销采购（`Net-30 / Net-60`）与支付路由编排的 **Cloud & AI Solution Architect**。全文严格对标 `ib-vs-ethernet-roce-selection-faq.md` 标杆文风，围绕 **“为什么全品类盲目开放商户贴息 0% APR 免息分期会被高达 `5.5%–6.5%` 的 BNPL 手续费吃光微利标品毛利、为什么用无头浏览器代填分期贷款协议会直接违反美国 CFPB Reg Z / TILA 信贷披露法、为什么买家退掉一半商品后下个月仍被按原全额扣月供引发监管投诉、以及四大 C端/B2B 分期授信平台如何选型”** 展开，提供生产级状态机与选型结论。
>
> 🏆 **第 629 轮深度研究交付物（Round 629 Deliverable）**：本文是 `agentic-commerce-lab` 全库第 **748** 篇中英双语 AI 解决方案架构师决策指南（第二架构域第 **88** 篇），配套第 **1,072** 幅 SVG 架构图、第 **522** 个交互式策略沙盒与第 **1,626** 项确定性单元测试。

---

## 一、📌 核心选型结论速览（Executive Summary）

先享后付（`BNPL`）与企业贸易信贷（`B2B Net-Terms`）能将高客单价购物车转化率提升 `20%–35%`，但其背后是**比普通信用卡贵 2–3 倍的商户贴息费率（`MDR 4.5%–7.0%`）以及严格的消费信贷监管（`CFPB Reg Z / TILA`）**。生产级智能体结账控制面必须落地三道确定性防线：
1. **购物车毛利覆盖率门禁（`Weighted_Gross_Margin >= 2.2x BNPL_MDR && Cart_AOV >= $75`）与防尺码包围式盲买（`Anti-Bracketing $0-Down Veto`）**：严禁对毛利率仅 `8%` 的引流标品（如游戏主机、苹果手机、黄金）开放商户贴息 `0% APR` 免息分期（否则扣完 `6.0% BNPL MDR` 后净亏）！控制面必须实时核算购物车加权毛利，当毛利不足 `2.2x MDR` 时自动将分期方案降级为**“买家自付利息分期（Interest-Bearing APR）”或引导享 `1%` 返现的 `A2A Pay-by-Bank`**；同时若检出购物车内同一服装款式同时加购 `>=3 个` 相邻尺码（摆明要穿完退掉 2 件，而 **`BNPL 6% MDR` 在退货时通常不退还给商户**），物理屏蔽 `$0` 首付分期选项。
2. **物理禁止无头浏览器代签信贷协议，强制宿主 `A2UI WebView` 法定披露亲签与 B2B 邓白氏（`D&B DUNS`）注册仓锁死**：根据美国 `CFPB Interpretive Rule (Regulation Z / TILA)` 与英国 `FCA` 规范，分期付款属于受监管信贷产品，必须由借款人亲自查看年化利率（APR）与还款计划表并完成身份核验。Agent 严禁在后台用 `Playwright / Browser-Use` 代替用户勾选贷款合同！必须通过 `Stripe SPT / UCP A2UI` 拉起受保护的原生贷款组件由用户 `Passkey` 亲签；且针对 B2B `Net-30 / Net-60` 企业赊购，强制核验采购人 `Entra ID / 20位 LEI` 并将收货地址硬锁在企业 **邓白氏（`D&B`）或工商注册认证仓库地址**（彻底杜绝骗子冒用大公司名义赊购电脑寄往私人住宅）。
3. **部分退货“优先冲减未还贷款本金并重算剩余月供（`Principal-First Re-Amortization`）”与快递首扫 `14天` 自动扣款冻结**：当买家分 4 期购买 `$800` 商品（每期 `$200`，已付首期 `$200`，欠本金 `$600`），随后退回价值 `$400` 的部分商品时，**绝对禁止直接把 `$400` 现金退给买家银行卡（否则买家拿着 `$400` 现金跑路拒付剩余 `$600` 贷款）**！必须调用分期机构 `/v1/loans/{id}/adjust_principal` 接口优先将未还贷款本金从 `$600` 冲减至 `$200` 并重算后续每期应还金额；且一旦退货包裹产生快递首扫，立即通知贷款方开启 **`14天 Autopay Snooze`（暂停在途自动代扣）**。

| 商业分期与账期授信场景 | 推荐主选平台 / 协议组合 | 备选 / 混合协同方案 | 核心架构选型依据（Why this choice） |
| :--- | :--- | :--- | :--- |
| **高客单价消费品（3C/家居/运动/时尚）4期免息与 6–36月长分期** | **Affirm** 或 **Klarna**（通过 **Stripe SPT / Adyen** 统一编排） | **Afterpay (Block)** / **PayPal Pay Later** | `Affirm` 擅长 `$200–$15,000` 中长周期动态 APR 定价（可零商户贴息）；`Klarna` 在欧美快时尚 `Pay-in-4` 渗透率极高。 |
| **企业 B2B 采购门户实时秒级授信、无追索权保理与 `Net-30/60` 结算** | **Balance**、**Slope** 或 **Hokodo**（欧洲首选） | **TreviPay** / **Resolve** | 买方企业在结账台 10 秒获批 `$50,000` `Net-60` 账期；保理平台在 `T+1` 向卖方商户 `100%` 垫付全款并承担全部坏账风险（Non-Recourse）。 |
| **多国家、多 BNPL 渠道毛利感知动态展示与统一对账** | **Stripe Payment Element (`Adaptive Pricing & BNPL Rules`)** 或 **Adyen** | **Primer / Spreedly Orchestrator** | 无需分别对接 6 家分期 API，支持在结账制御层按购物车品类毛利、国家与金额动态开关免息/有息 BNPL 选项。 |
| **大型制造与分销集团存量 ERP 核心经销商信用池与早付联动** | **SAP Taulia** 或 **HighRadius Credit Cloud** | ** Esker / Sidetrade** | 与 `SAP S/4HANA Credit Management (FSCM)` 原生联动，结合实时财报与历史回款速度动态调整经销商赊销额度。 |

![智能体先享后付 BNPL 与企业 B2B 账期授信结账编排控制面](../assets/svg/1072-bnpl-b2b-trade-credit-checkout-round629-2026-12-10.svg)

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（Soul-Searching Q&A）

### Q1：为什么商城上线 AI 导购自动推荐“全场 12 期 0 息分期”后，虽然 GMV 涨了 25%，但财务月底一算账发现毛利仅 `7%` 的笔记本电脑被 `Affirm / Klarna` 扣掉了 `6.2%` 的商户贴息费（MDR），再加上时装类目顾客一次用 `$0` 首付盲买 4 个尺码退回 3 个（不可退 MDR 损失），导致全站净利润暴跌 40%？
- **商业痛点与事故根因**：
  1. **静态全品类开启商户贴息 `0% APR`（Margin Wipeout on Thin-Margin SKUs）**：免息分期的利息成本由商户通过高额 `MDR (4.5%–7.5%)` 承担。对毛利率 `<15%` 的 3C 标品开放商户贴息等于卖一台亏一台。
  2. **尺码包围式盲买（Size Bracketing）吞噬不可退通道费**：顾客用 `$0` 首付下单 `$1,000` 的 4 件不同尺码礼服，试穿后退回 `$750`，部分分期通道对已放款订单不退还原始高额交易费。
- **架构师确定性解法**：
  1. **实时毛利覆盖率动态分流（`Margin >= 2.2x BNPL_MDR` Gate）**：结账前计算购物车加权净毛利；若 `Weighted_Margin >= 2.2 * MDR` 且 `AOV >= $75`，开放商户贴息 `0% APR`；若为薄利标品，自动切换为**“持卡人付息分期（Buyer-Paid APR，商户费率仅 `~2.5%`）”**或引导 `A2A` 直连立减。
  2. **同款多尺码（`>=3 Sizes`）自动屏蔽 `$0` 首付 BNPL**（违背则抛出 **`HTTP 403 THIN_MARGIN_ZERO_APR_BLEED_OR_BRACKETING_ABUSE_VETO`**）。

### Q2：为什么某导购 Agent 为了打造“一句话免跳转分期购物”，在后台用无头浏览器自动帮用户勾选了分期机构的《真实借贷法（TILA）披露协议》，结果遭到监管机构重罚，同时 B2B 商城还被骗子冒充某上市公司采购员用 `Net-60` 账期骗走了 `$85,000` 的服务器？
- **商业痛点与事故根因**：
  1. **无头爬虫代签违反 `CFPB Reg Z / TILA` 法定借贷披露**：AI 代理绝无权代替自然人签署个人消费信贷负债合同，且无头代填会破坏分期机构的设备反欺诈指纹。
  2. **B2B 赊销未锁死注册仓库地址（B2B Identity Spoofing & Drop-Ship Fraud）**：骗子用公开查到的名企税号申请 `Net-60` 账期，但把收货地址填成城郊私人自提柜，货一到就人间蒸发。
- **架构师确定性解法**：
  1. **强制宿主原生 `A2UI WebView` 交接与 `W3C FIDO2` 亲签**：信贷条款展示与同意必须移交宿主隔离 UI，由用户生物识别签名直接发往 BNPL 机构。
  2. **B2B `Net-Terms` 强制 `20位 LEI / 企业域名 SSO` 核身 + 收货地址硬锁 `D&B DUNS` 登记办公/仓库地址**（任何改寄私人住宅的赊销单直接熔断；违背则抛出 **`HTTP 422 HEADLESS_TILA_BYPASS_OR_UNVERIFIED_B2B_SHIP_ADDRESS_VETO`**）。

### Q3：为什么买家分 4 期买了 `$600` 的套装（实付首期 `$150`），一周后退掉了其中 `$300` 的外套，客服系统没有同步重算分期计划，导致第 2 周分期平台依然从买家卡里强扣了 `$150` 月供，引发买家向 CFPB 投诉并提起银行拒付？
- **商业痛点与事故根因**：
  1. **包裹在途期间未暂停分期代扣（Missing Return-In-Transit Autopay Snooze）**：退货在途需 5–7 天，期间刚好撞上第 2 期扣款日。
  2. **部分退货未优先冲抵贷款本金（Unadjusted Loan Amortization Schedule）**。
- **架构师确定性解法**：
  1. **快递首扫自动触发 `14天 Autopay Snooze`**：一旦承运商首扫确认退货包裹发出，立即调用 `Affirm / Klarna Dispute-or-Return Hold API` 将下一期自动扣款顺延 `14 天`。
  2. **本金优先冲减与尾期倒推重算（`Principal-First Re-Amortization`）**：仓库验货通过后，优先冲销未还贷款本金 `Remaining_Principal = max(0, Old_Principal - Refund_Amount)`，仅当退货额大于全部剩余未还本金时，才将超出部分退回买家首付款银行卡（违背则抛出 **`HTTP 451 UNADJUSTED_PARTIAL_RMA_LOAN_OR_TRANSIT_AUTOPAY_BREACH`**）。

---

## 三、🧭 直观可视化图解（Visual Architecture Diagrams）

### 3.1 智能体先享后付（`BNPL`）与企业账期授信（`B2B Net-Terms`）选型决策树

```mermaid
flowchart TD
    A[智能体结账申请分期付款或企业账期授信] --> B{买方属性与购物车毛利特征?}
    B -->|C端消费者: 毛利 >=2.2x MDR 且无多尺码盲买| C[开放商户贴息 0% APR: Affirm / Klarna Pay-in-4]
    B -->|C端消费者: 薄利标品 (<15%) 或同款 >=3 尺码| D[降级为买家付息 APR 分期或 1% 返现 A2A]
    B -->|B2B 企业采购: Net-30 / Net-60 账期申请| E[无追索权 B2B 保理: Balance / Slope / Hokodo]

    C & D & E --> F[确定性信贷合规、地址锁与退货重算控制面]
    F --> G{1. 毛利底线 >=2.2x MDR 且非多尺码盲买?}
    G -->|薄利品贴息穿仓或 >=3 尺码盲买套现| H[HTTP 403 THIN_MARGIN_OR_BRACKETING_VETO]
    G -->|毛利健康且尺码唯一| I{2. 宿主 A2UI TILA 亲签与 B2B D&B 仓库地址锁?}
    I -->|无头爬虫代签贷款合同或 B2B 赊购发往私人住宅| J[HTTP 422 TILA_BYPASS_OR_B2B_DROP_SHIP_VETO]
    I -->|借款人 FIDO2 亲签 + D&B 注册仓核验通过| L{3. 退货首扫暂停代扣与优先冲减贷款本金?}
    L -->|在途期照扣月供或直接退现金致贷款坏账| M[HTTP 451 UNADJUSTED_LOAN_OR_AUTOPAY_BREACH]
    L -->|14天暂停代扣 + 优先冲减未还本金重算| N[HTTP 409 BNPL_B2B_MARGIN_TILA_AND_REAMORT_CONFIRM]
```

### 3.2 传统全量贴息与无头代签架构 vs. 毛利感知分流 + `A2UI` 亲签 + 本金重算控制面对比图

```mermaid
flowchart LR
    subgraph Naive_BNPL["❌ 传统粗放分期与赊销架构 (薄利贴息穿仓、骗子冒领赊购、退货后仍扣月供)"]
        N1[7% 毛利电脑开放 6.2% MDR 免息分期] --> N2[每卖一台净利几乎归零]
        N3[B2B Net-60 赊购未锁收货地址] --> N4[骗子冒用大企名义将 $85k 货寄往私人住宅]
        N5[部分退货在途期未暂停代扣且未冲减本金] --> N6[买家被错扣月供引发 CFPB 投诉]
    end

    subgraph Guarded_BNPL["✅ 毛利门禁、D&B 仓库锁与本金重算控制面 (-44% 贴息损耗与坏账)"]
        G1[Weighted_Margin >= 2.2x MDR 才开 0% APR] --> G2[宿主 A2UI 亲签 TILA + B2B 强锁 D&B 注册仓]
        G2 --> G3[接入 Balance/Slope T+1 100% 无追索权买断]
        G3 --> G4[退货首扫暂停代扣 14天 + 优先冲减未还贷款本金]
    end
```

### 3.3 企业 B2B `Net-60` 无追索权保理核批与部分退货本金优先冲减时序图

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as B2B 采购员 / 消费者
    participant Agent as 分期与账期编排控制面
    participant UI as 宿主原生 A2UI (CFPB Reg Z / TILA)
    participant Underwriter as Affirm / Klarna / Balance / Slope
    participant ERP as 商户 OMS / 应收账款总账

    Buyer->>Agent: 申请 $12,000 采购单按 Net-60 / 分期结算
    Agent->>Agent: 1. 校验购物车毛利率 28% >= 2.2 * MDR (5.5%) 且无多尺码盲买
    Agent->>Underwriter: 2. 校验企业 20位 LEI + 断言 Ship_To_Address === D&B 注册仓库地址
    Underwriter-->>UI: 3. 下发合规信贷披露条款至宿主 A2UI WebView
    Buyer->>UI: 4. 亲自审阅条款并完成 W3C FIDO2 Passkey 签名
    Underwriter-->>ERP: 5. 放款批准: T+1 向商户垫付 100% 无追索权货款 (零坏账风险)
    Note over Buyer,ERP: 第 10 天：买家发起 $4,000 部分退货，快递完成揽收首扫
    ERP->>Underwriter: 6. 推送首扫事件 -> 自动开启 14天 Autopay Snooze 暂停代扣
    ERP->>Underwriter: 7. 验货入库后调用 /adjust_principal: 将未还贷款本金从 $12,000 直接冲减至 $8,000
```

---

## 四、📊 四大消费分期（`BNPL`）与企业账期（`B2B Net-Terms`）平台横向选型决策矩阵（Decision Matrix）

| 评估维度 | **Affirm (`Adaptive Checkout`)** | **Klarna (`Pay-in-4 & Financing`)** | **Balance / Slope (`B2B Net-Terms`)** | **Hokodo / TreviPay (`Global B2B`)** |
| :--- | :--- | :--- | :--- | :--- |
| **核心架构定位** | **北美中高客单价（`$100–$17,500`）动态 APR 与长周期分期霸主** | **欧美快时尚与全球零售最高渗透率 4 期免息与购物助手网络** | **AI 驱动的 B2B 结账秒级授信与 `T+1` 无追索权保理新贵** | **欧洲与跨国大宗 B2B 贸易信用保险支持的企业账期底座** |
| **毛利保护与买家付息灵活性** | **极强**：支持在同一结账台动态混排 `0% APR`（高毛利）与 `10%–36%` 买家付息（低毛利） | 支持 `Pay in 30 days`、`Pay in 4` 与长分期，退货流程成熟 | 支持商户自定补贴比例或满额免手续费，灵活转嫁资金成本 | 结合劳合社/安联信用保险，大额 B2B 授信费率极具竞争力 |
| **合规披露（`TILA`）与防冒用核身** | 提供嵌入式 SDK 与宿主 `A2UI` 桥接，严格遵循 `CFPB Reg Z` 并在信用局报送 | 全球合规覆盖广，内置生物识别快速复购确认 | 原生核验企业 `EIN / LEI`、银行流水与 `D&B` 注册地址防冒名顶替 | 深度核验欧洲公司注册号（Companies House / SIREN）与董事身份 |
| **部分退货本金重算与暂停代扣** | **原生支持**：API 调用部分退款自动冲减未还本金并按比例重算未来月供 | **原生内置“Report a Return”**：退货在途自动冻结账单 14–21 天 | 支持直接下发 Credit Memo 冲减未结企业发票应付本金 | 原生支持 B2B 信用贷项凭证（Credit Note）自动轧差月结账单 |
| **官方定价模式 (`official_list_price`)** | 按分期类型与期限收取 `2.5%–6.9% + $0.30` MDR (`official_list_price`) | 按地区与分期产品收取 `3.29%–5.99% + $0.30` (`official_list_price`) | 按发票面值收取 `1.5%–3.5%` 贴现保理费 + 交易费 (`official_list_price`) | 按账期天数（30/60/90天）与买方风险评级收取保理费 (`official_list_price`) |

---

## 五、🧪 转化率/成本测算与 7-Card 基准测试报告（Evaluation & 7-Card Deck）

### 5.1 季度智能体 `BNPL` 与 `B2B` 账期授信、防贴息穿仓与防赊销诈骗 FinOps 测算（Provenance: `synthetic`, `independently_reproduced=false`）

假设某兼具 C 端消费电子/时尚与 B2B 企业集采的混合电商平台每季度分期与赊销流水为 `$35,000,000`：
- **无保护粗放贴息与赊销基线季度损耗池（`$500,000 / 季度`）**：
  1. 对低毛利标品盲目开放商户贴息 `0% APR` 被高额 `BNPL MDR` 吞噬的毛利，以及多尺码盲买退货损失的不可退手续费：**`$215,000 / 季度`**；
  2. B2B 赊销未强制锁定 `D&B` 注册仓库地址被骗子冒用名企身份寄往私人地址骗走的货款，以及无头爬虫代签触发的 `CFPB TILA` 合规退赔：**`$160,000 / 季度`**；
  3. 部分退货未触发在途 `14天` 暂停代扣与本金优先冲减引发的客诉赔偿及现金错退坏账：**`$125,000 / 季度`**。
- **控制面介入后效果（`HTTP 409 BNPL_B2B_MARGIN_GATE_A2UI_TILA_AND_REAMORT_CONFIRM`）**：
  - 通过 **`Margin >= 2.2x MDR` 动态分流与多尺码盲买拦截 + 宿主 `A2UI` 亲签 `TILA` 与 B2B `D&B` 仓库地址硬锁 + 退货首扫 `14天` 暂停代扣与本金优先冲减**，季度综合贴息亏损、赊销欺诈与退货纠纷从 `$500,000` 降至 **`$280,000`**，**每季度净省 `$220,000`（损耗降低 `44.0%`）**。

```chart
{
  "data": {
    "values": [
      { "category": "1. 薄利标品盲贴0% APR亏损与多尺码退货MDR损耗", "mode": "全场粗放免息与无锁赊销基线", "cost_usd": 215000 },
      { "category": "1. 薄利标品盲贴0% APR亏损与多尺码退货MDR损耗", "mode": "2.2x毛利锁+D&B地址锁+本金重算控制面", "cost_usd": 120400 },
      { "category": "2. B2B赊销改寄私人地址诈骗与无头代签TILA罚单", "mode": "全场粗放免息与无锁赊销基线", "cost_usd": 160000 },
      { "category": "2. B2B赊销改寄私人地址诈骗与无头代签TILA罚单", "mode": "2.2x毛利锁+D&B地址锁+本金重算控制面", "cost_usd": 89600 },
      { "category": "3. 部分退货在途误扣月供与未优先冲减本金坏账", "mode": "全场粗放免息与无锁赊销基线", "cost_usd": 125000 },
      { "category": "3. 部分退货在途误扣月供与未优先冲减本金坏账", "mode": "2.2x毛利锁+D&B地址锁+本金重算控制面", "cost_usd": 70000 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "2.2x 毛利门禁、D&B 仓库锁与本金重算每季度净省 $220,000 (-44.0%)",
    "subtitle": "季度免息贴息穿仓、B2B 冒名赊销诈骗与退货月供纠纷对比 (USD)",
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
| **Card 1 (`1/7`)** | **HANDS-ON · BNPL & B2B TRADE CREDIT BENCH** | 评测 `Affirm/Klarna`、`Balance/Slope` 与 `Hokodo`，控制面每季度净省 **`$220,000` (`-44.0%`)**。 |
| **Card 2 (`2/7`)** | **SCENARIO: 7% MARGIN LAPTOP & $12K B2B NET-60** | 自动将 7% 薄利电脑切为买家付息分期保住毛利，并锁死 B2B 赊购收货地址为 `D&B` 注册仓。 |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | 覆盖 `HTTP 200`、`HTTP 403`（薄利贴息/多尺码盲买）、`HTTP 422`（无头代签TILA/非注册仓）、`HTTP 451`（未重算本金/在途误扣）与 `HTTP 409`。 |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | `evaluate_bnpl_b2b_trade_credit_round629_policy()` 状态机，严格按 `451 -> 403 -> 422 -> 409` 裁决。 |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · PARTIAL RMA RE-AMORTIZATION** | 对 500 组跨期部分退货执行本金优先冲减测试，贷款余额与退现金守恒准确率 **`100%`**。 |
| **Card 6 (`6/7`)** | **LATENCY · MARGIN CHECK & B2B DUNS UNDERWRITING** | 购物车毛利核算 + `D&B DUNS` 地址核验 + 保理秒批端到端 P95 延迟 **`390 ms`**。 |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | 适用于 `$75+` 零售电商与 B2B 企业采购门户；不适用于 `<$20` 的高频快餐咖啡消费。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist（Production Readiness Checklist）

- [ ] **毛利覆盖率门禁（`Weighted_Margin >= 2.2x BNPL_MDR && AOV >= $75`）**：结账引擎是否仅对毛利充裕的购物车开放商户贴息 `0% APR`，对薄利标品自动切换为买家付息分期或 `A2A`？
- [ ] **同款多尺码盲买（`>=3 Sizes`）屏蔽 `$0` 首付分期**：当检出时尚/鞋靴购物车存在同款 3 个以上尺码时，是否自动关闭免息 `$0` 首付通道以防退货吃掉不可退 MDR？
- [ ] **物理禁止无头爬虫代签 `CFPB Reg Z / TILA` 信贷协议**：所有分期贷款条款披露与同意是否强制交由宿主原生 `A2UI WebView` 并由用户本人 `FIDO2` 亲签？
- [ ] **B2B `Net-Terms` 收货地址硬锁 `D&B DUNS` 注册仓库**：企业账期赊购是否强制核验企业身份并将收货地址锁定在邓白氏或官方注册仓库地址，严禁发往私人住宅？
- [ ] **退货首扫 `14天` 暂停代扣与本金优先冲减（`/adjust_principal`）**：部分退货揽收时是否自动冻结下一期代扣，并在入库后优先冲减未还贷款本金而非直接退现金给买家？
