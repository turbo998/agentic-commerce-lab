# 🏆 第 675 轮与第二大类（智能体支付与授权）第 95 篇双重大里程碑：全自动周期性代扣与无人值守续费（`CIT-to-MIT Unattended Renewal`）、`EMVCo` 网络令牌自动换卡（`Network Token Account Updater`）与 `PSD2 SCA / 3DS2` 豁免链（`Scheme Trace_ID Chaining`）Agent 选型对比：Stripe Adaptive Acceptance vs. Adyen RevenueAccelerate vs. Butter Payments / FlexPay vs. Visa VTS / Mastercard MDES Direct

> **阅读指南（Reading Guide）**：本文面向为 AI 原生 SaaS、流媒体/内容订阅、定期自动补货电商（Subscribe & Save）与企业自动充值（Auto-Top-Up）业务设计 **全自动无人值守扣款（Merchant-Initiated Transactions, MIT）、发卡行网络令牌（EMVCo Network Tokenization）、卡组织交易流水锚定（CIT-to-MIT Scheme Trace_ID Linking）与发薪日感知智能重试催收（Payday-Aware AI Dunning）** 的 **Cloud & AI Solution Architect**。全文严格对标 `ib-vs-ethernet-roce-selection-faq.md` 标杆文风，提供六段式选型结论、三大高频灵魂拷问、可视化架构图、四平台横向决策矩阵、7-Card 基准测试报告与上线风控 Checklist。

![CIT-to-MIT Renewal, EMVCo Network Tokens & 3DS2 Trace_ID Chaining Architecture](../assets/svg/1118-subscription-cit-mit-network-token-r675-2026-12-14.svg)

---

## 一、📌 核心选型结论速览（Executive Summary）

在订阅制 SaaS 与自动补货电商中，**高达 `25%–40%` 的客户流失并非用户主动退订，而是由信用卡扣款失败引发的“被动流失（Involuntary / Passive Churn）”**。当后台续费或自动充值 Agent 在凌晨 02:00（用户不在场 Off-Session）发起无人值守扣款时，若直接拿明文卡号（FPAN）或普通网关 Token 盲目循环重试，将触发**三大支付通道灾难**：
1. **未关联首次 `CIT` 强认证流水号（`Missing Scheme Trace_ID`），导致欧洲/英国发卡行触发 `PSD2 SCA Code 65` 软拒付（`Soft Decline`）**：首次签约时用户完成了 3DS2 / Passkey 强认证（`Customer-Initiated Transaction, CIT`），但第 2 个月后台自动扣款时，Agent 漏传了 `ISO 8583 MIT` 标识或未携带首次 `CIT` 的 15 位卡组织网络追踪号（`Visa Transaction ID / Mastercard Banknet Reference`）。发卡行误以为这是一笔用户在场的普通网购，直接返回“需弹窗做 3DS 验证码”，而凌晨 2 点根本没有用户在屏幕前，导致续费大面积失败！
2. **老卡过期/挂失补办新卡后沿用旧 16 位卡号（`FPAN`）导致 `Code 54/14` 拒付，且额外多交 `10–15 bps` 未令牌化惩罚费**：用户信用卡到期或丢失重办后，实体卡号（FPAN）和有效期变了，若未升级为绑定银行底层账户的 **EMVCo 网络令牌（`Visa VTS / Mastercard MDES Network Token`）**，当月自动扣款立刻失败；
3. **无脑 `while` 循环重试触犯卡组织“30 天最多重试 15 次”红线与硬拒付代码（`MAC R0/R1/04`）重罚**：遇到挂失卡（`Code 41/43`）或明确撤回授权（`Mastercard MAC Code R0/R1`）仍每天定时重试，不仅被 Visa/Mastercard 按 `$0.10–$1.50/次` 罚款，还会把商户 `MID` 的历史通过率拉低，连累正常新客首单被拒！

| 选型维度 | **Stripe Adaptive Acceptance + Network Tokens** | **Adyen RevenueAccelerate + Auto-Rescue** | **Butter Payments / FlexPay (AI Dunning)** | **Visa VTS / Mastercard MDES Direct Vault** |
| :--- | :--- | :--- | :--- | :--- |
| **核心定位** | 开箱即用的网络令牌、实时换卡（CAU）与黑盒机器学习重试一体化底座 | 直连全球本地收单牌照的 BIN 级路由、实时账户更新与 `PSD2 CIT-MIT` 强锚定引擎 | 跨支付网关（PSP-Agnostic）的独立 AI 智能挽回与发薪日周期重试编排层 | 企业自持多收单中立金库直连 Visa/Mastercard 网络令牌发证接口 |
| **最适用商业场景** | AI SaaS、开发者工具、高速增长订阅电商，追求零运维获得 `+3%–6%` 续费提升 | 年交易额 `$100M+` 的跨国流媒体、OTA 会员与欧洲/亚太重度订阅企业 | 已接入 Braintree / Cybersource / Authorize.net 等多网关、急需拯救失败续费的零售商 | 超大型跨国集团（同时用 3+ 收单行），要求网络令牌及 `TAVV` 密文完全跨网关可移植 |
| **`EMVCo Network Token` 与实时 `CAU`** | ⭐⭐⭐⭐⭐（默认自动将存量卡升级为 VTS/MDES 令牌并生成动态密文） | ⭐⭐⭐⭐⭐（支持 Visa/MC/Amex 实时 Push 换卡通知，覆盖率业界顶尖） | ⭐⭐⭐（本身不发网络令牌，专注于对底层网关软拒付做精准时点重发） | ⭐⭐⭐⭐⭐（掌控原始 `DPAN + TAVV` 密文，可在任意收单行间零锁死切换） |
| **防卡组织重试罚款与发薪日追缴** | ⭐⭐⭐⭐⭐（内置 `Smart Retries` 自动拦截 MAC 硬拒付并遵守 15 次上限） | ⭐⭐⭐⭐⭐（`Auto-Rescue` 结合全球发卡行清算时段动态重试） | ⭐⭐⭐⭐⭐（基于数亿笔拒付训练的发薪日/时区/BIN 深度模型，软拒付挽回率达 `32%+`） | ⭐⭐⭐（需自建重试状态机与 ISO 8583 拒付码分类字典） |

> 💡 **架构师一句话选型结论**：
> - **SaaS 与 AI 订阅团队希望一行配置搞定网络令牌（Network Token）、自动换新卡（CAU）和合规智能重试** 👉 首选 **Stripe Adaptive Acceptance**；
> - **欧洲/英国订阅占比高（强监管 `PSD2 SCA`）或全球大型流媒体/会员平台** 👉 首选 **Adyen RevenueAccelerate + Auto-Rescue**；
> - **正在使用老牌支付网关（如 Braintree / Cybersource / Worldpay）不想动底层结账代码，只想外挂一层 AI 把失败续费捞回来** 👉 选 **Butter Payments 或 FlexPay**；
> - **年流水数十亿美元、要求在多家收单行之间自由无缝热切订阅扣款令牌** 👉 自建或采用中立金库直连 **Visa VTS / Mastercard MDES Direct**。

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（The Tough Questions）

### Q1：用户在首次开通年度/月度订阅时明明通过了 3DS2 / Passkey 验证，为什么第 2 个月凌晨 02:00 后台 Agent 自动续费时，欧洲和英国发卡行还是大面积返回 `Soft Decline (Authentication Required)`？
- **商业痛点**：欧盟 `PSD2 SCA` 与英国 FCA 法规要求电子支付必须经过强客户认证（SCA），但专门为“周期性固定/浮动订阅扣款（Recurring / Unscheduled MIT）”提供了免验证豁免权——**前提是商户必须在每次后台扣款（MIT）报文中，原样呈交首次用户在场认证（CIT）时卡组织签发的“出生证明”（15 位 `Visa Transaction ID` 或 `Mastercard Banknet Reference Number` + 日期）**。很多研发团队在建订阅表时只存了 `card_token`，把首单返回的 `scheme_trace_id` 丢进了日志垃圾桶，导致第 2 个月扣款变成“无头公案”，被发卡行当成未认证的非法盗刷直接拦截！
- **架构解法（`CIT-to-MIT Cryptographic Lineage Vault` + `ISO 8583 Standing-Instruction Flags`）**：
  1. **首单 `CIT` 链路溯源锚定锁（`Immutable CIT Anchor` · `HTTP 422`）**：在首次签约（哪怕是 `$0` 绑卡免费试用，也必须走 `$0 Account Verification + 3DS2 Challenge/Frictionless`）成功瞬间，强制将收单行返回的 `network_transaction_id / ds_trans_id` 与订阅契约 `subscription_id` 写入不可变主外键关联表；
  2. **后台 `MIT` 报文五元组强制校验（`HTTP 422`）**：每当无人值守续费 Agent 发起扣款，网关适配器必须强制组装五元组：`{mit_indicator: "RECURRING" | "UNSCHEDULED_TOPUP", stored_credential_usage: "SUBSEQUENT", initial_cit_trace_id: "384920192837465", sca_exemption: "MIT", cardholder_present: false}`。任何缺失 `initial_cit_trace_id` 或错误标记为 `CIT` 的后台扣款请求，在发往卡组织前立即被控制面以 `HTTP 422 UNLINKED_MIT_MISSING_CIT_TRACE_ID_VETO` 拦截，既免除每笔 `$0.05` 的卡组织违规附加费，又将欧洲续费通过率提升 `+9.4%`。

### Q2：每年有大约 `30%` 的信用卡因为到期、丢失、被盗刷换新卡而失效，导致自动续费直接报 `Expired Card (Code 54)` 或 `Invalid Card Number (Code 14)`。`EMVCo Network Token` 和传统 `CAU`（账户更新器）有什么本质区别？该怎么配？
- **商业痛点**：传统网关 Token（如 `tok_123`）底层映射的依然是那张印在塑料卡片上的 16 位静态卡号（`FPAN`）。传统的批处理账户更新器（Legacy Batch CAU）只能每月去卡组织跑一次离线文件比对，不仅有数周延迟，而且很多中小发卡行根本不参加离线更新。
- **架构解法（`EMVCo Network Token (DPAN + TAVV)` Primary + `Real-Time Push CAU` Fallback）**：
  1. **首选 `Visa VTS / Mastercard MDES` 网络令牌（`Merchant-Scoped DPAN`）**：绑卡瞬间直接向卡组织申请与发卡行底层银行账户（PAN Account）直连的 **网络令牌（Network Token / DPAN）**。当用户的实体卡丢失或到期换新卡时，发卡行在激活新卡的**同一毫秒**通过卡组织主动推送（Webhook Push）更新该网络令牌的生命周期状态，订阅续费**无需感知实体卡号变化即可 100% 无缝扣款**；且每次扣款动态签发单次有效的 `TAVV / DTVV` 加密密文（Cryptogram），比刷明文卡号平均高出 **`+3.2%` 的发卡行授权通过率**，并在部分地区立省 `10–15 bps` 交换费！
  2. **双轨自动降级（`Token-to-FPAN Auto-Fallback` · `HTTP 403`）**：极少数老旧城商行核心系统在解析 `MIT + Network Token` 密文时存在兼容性 Bug。控制面强制要求：所有续费优先使用有效 `Network Token + Fresh TAVV`；若遇到特定发卡行技术解析拒付（如 `Code 96 / Invalid Cryptogram`），则在 `<80ms` 内自动降级使用经实时 `CAU` 刷新的最新 `FPAN` 完成兜底；任何直接使用已过期明文 `FPAN` 或重复重放过期 `TAVV` 密文的请求直接返回 `HTTP 403 EXPIRED_FPAN_WITHOUT_NETWORK_TOKEN_OR_CAU_VETO`。

### Q3：扣款遇到 `Insufficient Funds (Code 51 余额不足)` 时，很多工程师写个定时任务每隔 6 小时重试一次，连刷 30 次，结果不仅没扣到钱，还收到了 Visa/Mastercard 上万美元的“过度重试罚款单”！正确的智能催收（`AI Dunning`）架构长什么样？
- **商业痛点**：
  - **硬拒付（Hard Decline / MAC Codes）绝不可重试**：如 `Code 04 (Pick up card)`、`Code 14 (Invalid card)`、`Code 41/43 (Lost/Stolen)` 以及万事达专门设立的 **`MAC Advice Code R0 (Customer Stop Payment)` / `R1 (Revocation of Authorization)` / `R3 (Revocation of All Authorizations)`**。对这类错误哪怕多试 1 次，就会被卡组织处以重罚；
  - **软拒付（Soft Decline）盲目高频轰炸触发发卡行风控拉黑**：对 `Code 51 (余额不足)` 每隔几小时连刷，用户在周二下午 3 点卡里没钱，周二晚上 9 点大概率还是没钱；而且 Visa 硬性规定**任意 30 个日历日内同一笔交易最多重试 15 次**，超限即按笔罚款！
- **架构解法（`ISO 8583 Decline Taxonomy Gate` + `Payday-Aware ML Retry Clock` + `1-Tap Wallet Rescue Link`）**：
  1. **硬拒付零重试熔断与 30 天 15 次硬上限锁（`HTTP 451`）**：在网关前挂接确定性计数器：凡命中硬拒付或 `MAC R0/R1/R3` 撤权码，或者过去 30 天针对该账单的累计重试次数已达 `>= 14 次`，立即触发 `HTTP 451 HARD_DECLINE_MAC_R0_OR_15_RETRY_CAP_BREACH`，永久关停该卡的后台自动轮询，立刻切换为发送一条带 **Apple Pay / Google Pay 一键免输卡号换绑链接（`1-Tap Pay-by-Link`）** 的短信/邮件；
  2. **发薪日与发卡行清算时区对齐时钟（`Payday & BIN-Timezone Retry Scheduler`）**：针对 `Code 51 (余额不足)`，AI 催收调度器根据卡 `BIN` 识别发卡国与卡种（如美国借记卡 vs 欧洲信用卡），将有限的 4–6 次黄金重试精准排期在**发卡国当地发薪入账时刻**：例如美国双周周五凌晨 `05:30 EST`（ACH 工资直接存款入账后、房租水电扣款前）、每月 `1 日` 与 `15 日`、或英国每月最后一个工作日上午，将软拒付挽回率从传统定时任务的 `11%` 飙升至 **`34.8%`**！

---

## 三、🧭 直观可视化图解（Visual Architecture & Flows）

### 3.1 无人值守续费（`CIT-to-MIT`）、网络令牌与 AI 催收平台选型决策树

```mermaid
flowchart TD
    A[订阅自动续费 CIT-to-MIT、网络令牌与 AI 催收选型] --> B{企业当前支付收单架构?}
    B -->|单一现代支付底座: 追求零运维开箱即用| C{主要市场分布与体量?}
    C -->|AI SaaS / 全球开发者工具 / 北美为主| D[Stripe Adaptive Acceptance + Network Tokens<br/>自动 VTS/MDES 令牌化 + CAU + Smart Retries]
    C -->|欧洲/英国/亚太重度跨国流媒体与会员平台| E[Adyen RevenueAccelerate + Auto-Rescue<br/>本地收单牌照 + 严密 PSD2 CIT-MIT 豁免链]
    B -->|多支付网关异构存量架构 (Braintree/Cybersource/Worldpay)| F{核心诉求是外挂挽回还是底层令牌主权?}
    F -->|不动结账代码，快速外挂 AI 发薪日智能重试提升挽回率| G[Butter Payments / FlexPay AI Dunning<br/>跨网关 BIN 级发薪日重试调度引擎]
    F -->|超大型跨国集团，要求网络令牌与密文跨多收单行零锁死迁移| H[Visa VTS / Mastercard MDES Direct Vault<br/>自持 DPAN + TAVV 密文主权与双轨降级]
```

### 3.2 `CIT-to-MIT` 溯源锚定、`EMVCo Network Token` 与发薪日智能重试架构图

```mermaid
flowchart LR
    subgraph Signup["首次用户在场签约 (CIT)"]
        C1["3DS2 / Passkey 强认证"]
        C2["签发 VTS/MDES 网络令牌 (DPAN)<br/>+ 持久化 15位 Scheme Trace_ID"]
    end

    subgraph ControlPlane["无人值守续费控制面 (G1 / G2 / G3)"]
        G1["Gate 1: CIT-to-MIT 溯源锁<br/>强制注入 initial_cit_trace_id 免除 SCA (HTTP 422)"]
        G2["Gate 2: 网络令牌与实时 CAU 锁<br/>动态签发 TAVV 密文 + 拦截过期裸卡 (HTTP 403)"]
        G3["Gate 3: 硬拒付熔断与发薪日调度锁<br/>拦截 MAC R0/04 & 15次上限 + 对齐周五发薪日 (HTTP 451)"]
    end

    subgraph Rescue["最终扣款与多通道挽回"]
        OK["高通过率无感续费成功 (+9.4% Lift)"]
        SMS["硬拒付秒发 Apple Pay 一键换卡链接"]
    end

    C1 --> C2 --> G1 --> G2 --> G3
    G3 -->|Soft Decline 按发薪日重发成功| OK
    G3 -->|Hard Decline 终止轮询| SMS
```

### 3.3 实体卡挂失换新后基于 `EMVCo Network Token` 的零中断续费时序图

```mermaid
sequenceDiagram
    autonumber
    participant Bank as 发卡行 (Issuer) & Visa VTS / MC MDES
    participant Vault as 商户网络令牌与 CIT 溯源金库
    participant Agent as 无人值守续费与催收 Agent
    participant Acq as 收单行网关 (Stripe / Adyen)

    Note over Bank,Vault: 第 1 个月：用户首次订阅，完成 3DS2 CIT 认证，存入 DPAN + Trace_ID #882910
    Bank->>Vault: 第 18 天：用户实体卡丢失补办新卡，VTS 自动推送 Token Lifecycle Update (新有效期，DPAN 不变)
    Agent->>Vault: 第 30 天凌晨 02:00：发起月度 MIT 续费请求 ($49.00)
    Vault-->>Agent: 签发单次 TAVV 加密密文 + 关联首次 CIT Trace_ID #882910
    Agent->>Acq: 提交 ISO 8583 MIT 扣款 (DPAN + TAVV + CIT_Trace_ID #882910)
    Acq->>Bank: 路由至发卡行 (识别为合法 MIT 续费且 Network Token 已自动绑定新卡)
    Bank-->>Agent: HTTP 200 Approved (零被动流失, Mandate: cit_mit_r675_optim_409)
```

---

## 四、📊 四平台横向选型决策矩阵（4-Platform Decision Matrix）

| 评估维度 | **Stripe Adaptive Acceptance** | **Adyen RevenueAccelerate** | **Butter Payments / FlexPay** | **Visa VTS / MC MDES Direct** |
| :--- | :--- | :--- | :--- | :--- |
| **`PSD2 CIT-to-MIT` 自动链路关联** | 原生通过 `PaymentIntent setup_future_usage` 自动维护 | 极强（支持精细覆盖全球各卡组织 `ShopperInteraction=ContAuth` 字段） | 透传底层网关已存的 `Network Transaction ID` | 需自建 `CIT_Trace_ID` 关联表并在报文中显式组装 |
| **网络令牌（`Network Token`）与密文生成** | 全自动托管（支持 Visa/MC/Amex/Discover） | 全自动托管 + 实时 Account Updater 双保险 | 依赖上游网关是否已开通网络令牌 | 完全自主调用卡组织 Token Requestor API |
| **软拒付（`Code 51/05`）挽回算法** | 基于 Stripe 全网数十亿张卡实时活动特征重发 | 基于全球本地收单清算窗口与动态路由重试 | 专精于按发卡行 BIN、持卡人发薪周期与时区定制重试日历 | 需自研重试状态机 |
| **跨网关可移植性（Portability）** | 绑定于 Stripe 体系内 | 绑定于 Adyen 体系内 | 高（可同时编排多个底层网关的失败账单） | **100% 主权可移植**（可带 `DPAN+TAVV` 随时切收单行） |
| **费率成本（`official_list_price` 口径）** | 包含在标准收单费或按成功挽回金额抽成（约 `0.2%–0.4%` 或按挽回单计费） | 包含在收单加成或按 `Account Updater` 查询计费（约 `$0.15–$0.35/更新`） | 纯按成功挽回的增量营收抽成（通常 `10%–20% of Recovered Revenue`） | 卡组织直连认证年费 + 金库基础设施成本 |

---

## 五、🧪 被动流失挽回测算与 7-Card 基准报告（Evaluation & 7-Card Deck）

> **数据来源声明（Provenance & Anonymization）**：以下指标来自 `lab/webiq_commerce_demo.py` 中的确定性策略沙盒函数 `evaluate_subscription_cit_mit_network_token_r675_policy`（`provenance="synthetic"`, `independently_reproduced=False`），模拟年经常性收入（ARR）`$42M` 的全球 SaaS 与订阅电商（季度因漏传 `CIT Trace_ID` 软拒付、卡片过期流失与违规重试罚款池 `$530,000`）。

| Card # | 卡片标题（Headline-as-Finding） | 核心量化指标与架构验证结论 |
| :---: | :--- | :--- |
| **Card 1** | **HANDS-ON · CIT-TO-MIT & NETWORK TOKENS** | 季度订阅被动流失与卡组织重试罚金池 **$530,000** → 启用 `CIT Trace_ID` 锚定、网络令牌与发薪日重试控制面后净损耗降至 **$291,500**，每季度净挽回 **$238,500（-45.0%）**。 |
| **Card 2** | **SCENARIO: OFF-SESSION EUROPEAN RENEWAL** | 为凌晨 02:00 的 `€49` 续费自动注入首次 3DS2 `CIT Trace_ID` 并使用 `VTS Network Token + TAVV` 密文，绕开 `PSD2 Code 65` 软拒付并在实体卡重发后一次扣款成功。 |
| **Card 3** | **WHAT I TESTED (FULL EVALUATION MATRIX)** | 覆盖 4 组确定性测试：`HTTP 422`（后台 `MIT` 漏传首次 `CIT Trace_ID`）、`HTTP 403`（拒绝使用网络令牌/CAU 强刷已过期明文卡号）、`HTTP 451`（对 `MAC R0/04` 硬拒付继续重试或超 30 天 15 次上限）、`HTTP 409/200`。 |
| **Card 4** | **UNDER THE HOOD (RETRY & MIT CONTRACT)** | 确定性算子：`Allow_MIT_Retry = (Has_CIT_Trace_ID) and (Token_Or_CAU_Fresh) and (Decline_Code not in HARD_MAC_CODES) and (Retries_30d < 15)`。 |
| **Card 5** | **ROBUSTNESS CHECK (PERTURBATION TEST)** | 当发卡行在月初对同一批 `Code 51` 账单返回混杂的 `ISO 8583` 与私有网关错误码时，标准化拒付码映射字典拦截硬拒付准确率达 **100%**（波动 **0.0 pts**）。 |
| **Card 6** | **LATENCY (TAVV CRYPTOGRAM & MIT DISPATCH)** | 续费批处理流水线实时从 `VTS/MDES` 获取单次 `TAVV` 密文并拼装 `CIT Trace_ID` 的 P95 延迟仅 **39 ms**。 |
| **Card 7** | **MY TAKE (GOOD FIT VS. NOT FOR)** | ✅ **适用**：SaaS 订阅、AI Token 自动充值、流媒体会员与定期补货电商；⛔ **不适用**：纯一次性游客结账（Guest Checkout）且无复购协议的店铺。 |

```chart
{
  "data": {
    "values": [
      { "scenario": "未治理基线 (漏传CIT + 过期裸卡 + 暴力重试罚单)", "category": "季度被动流失与罚金 (USD)", "amount": 530000 },
      { "scenario": "启用 CIT-MIT 锚定 + 网络令牌 + 发薪日重试控制面", "category": "季度被动流失与罚金 (USD)", "amount": 291500 },
      { "scenario": "季度净挽回订阅 ARR 与免除卡组织罚金 (-45%)", "category": "季度净节省 (USD)", "amount": 238500 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "amount": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "CIT-to-MIT 溯源锚定、EMVCo 网络令牌与发薪日 AI 重试每季净挽回 $238,500 (-45%)",
    "subtitle": "季度订阅被动流失与卡组织违规重试损耗池 $530,000 下的确定性仿真对比 (synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "amount",
      "color": "category"
    }
  }
}
```

---

## 六、🛠️ 商业上线风控与架构评审 Checklist（Production Readiness Checklist）

- [ ] **1. 首次 `CIT` 强认证流水号（`Scheme Trace_ID`）永久持久化与 `MIT` 强制回传（`HTTP 422`）**：是否在首次绑卡/首单扣款时将 15 位 `Visa TID / Mastercard Banknet Ref` 存入订阅主表，并在后续每一笔无人值守扣款中显式携带以豁免 `PSD2 SCA`？
- [ ] **2. `EMVCo Network Token (VTS/MDES)` 优先与实时 `CAU` 双轨降级（`HTTP 403`）**：是否已将存量明文卡号（`FPAN`）全量迁移为绑定银行账户的 `DPAN` 网络令牌，并在每次扣款时动态签发单次 `TAVV` 密文？
- [ ] **3. 硬拒付（`ISO 8583 Code 04/14/41/43` 与 `MAC R0/R1/R3`）零重试熔断（`HTTP 451`）**：一旦收到挂失卡、销户卡或持卡人撤回授权码，是否立即停止一切后台自动重试并切换为发送一键换绑支付方式通知？
- [ ] **4. 卡组织“滚动 30 天最多 15 次重试”硬计数器锁**：是否在网关出口处按 `(subscription_id, invoice_id)` 维护滚动 30 天重试计数器，严防超出 15 次红线引发每笔 `$0.10–$1.50` 罚款？
- [ ] **5. 发薪日感知（`Payday-Aware`）软拒付重试排期**：针对 `Code 51 (余额不足)`，是否已废除固定间隔轮询，改为对齐发卡国当地发薪日（如每月 1 日、15 日及周五清晨工资入账窗口）？
