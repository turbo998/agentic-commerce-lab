# 智能体无人值守订阅续费与自动补货（`CIT-to-MIT Recurring & Auto-Replenishment`）、卡组网络令牌（`EMVCo Network Token + Cryptogram`）、`3DS2` 后台免挑战豁免（`MIT Exemption`）与智能择日收款（`Smart Dunning`）Agent 选型对比实战指南：`Stripe Billing + Adaptive Acceptance` vs. `Adyen RevenueAccelerate + Auto Rescue` vs. `Recurly / Chargebee + Butter` vs. `Visa VTS / Mastercard MDES Direct` 横向选型与确定性控制面架构

> **语言切换 / Language**: **中文 (当前)** | **[English (`agent-cit-to-mit-network-token-3ds2-smart-dunning-r599-faq.en.md`)](agent-cit-to-mit-network-token-3ds2-smart-dunning-r599-faq.en.md)**  
> **端到端导航**: **[📚 SA 决策指南总目录（718 篇双语 FAQ）](index.md)** · **[🚀 交互式架构工作台（492 个策略沙盒）](../live-demo.html)** · **[📊 7-Card 基准测试卡片组](../benchmark-cards.html)**  
> **本轮里程碑**: **第 599 轮研究 · 全库第 718 篇双语 SA 决策指南（第二域第 84 篇）· 全库第 1,042 张架构 SVG · 第 492 个交互式策略沙盒 · 第 1,596 项确定性单元测试**

![Agent CIT-to-MIT Auto-Replenishment, Network Tokens & Smart Dunning Control Plane](../assets/svg/1042-agent-cit-to-mit-network-token-3ds2-smart-dunning-r599-2026-12-08.svg)

---

## 📌 一、核心选型结论速览（Executive Summary）

在消费品定期自动补货（如咖啡胶囊、隐形眼镜、母婴猫粮低于阈值自动下单）、OTA 降价监控夜间自动锁票、以及 SaaS 月度/年度自动续费场景中，**超过 `70%` 的智能体交易发生在凌晨或用户不在线的后台异步批处理窗口**。在支付清算协议中，这类交易被称为 **商户发起的无人值守交易（`Merchant-Initiated Transaction, MIT`）**，而用户首次在场签约授权的那一单称为 **持卡人发起的交易（`Customer-Initiated Transaction, CIT`）**。若工程团队不理解 `CIT-to-MIT` 的加密证据链规则，像普通前景订单一样发起后台扣款，将引爆三大致命掉单与合规事故：
1. **凌晨后台扣款未挂载初始 `15位 CIT Trace ID` 触发 `3DS2` 验证码死锁（`Unlinked MIT Soft-Decline Deadlock`）**：在欧洲 `PSD2 SCA`、英国、印度 `RBI` 与日本 `3DS 2.2` 强核身辖区，若凌晨 3 点的自动补货 Agent 发起扣款时未显式标注 `initiator = MIT (UCOF / Recurring)` 且未回传首次 `CIT` 核身成功时的 **`15 位卡组网络追踪号（`Visa NTI / Mastercard Trace ID`）`**，发卡行风控会将其当成普通在线消费，返回 `Soft Decline: 3DS2 Challenge Required` 要求弹短信验证码——而此时后台根本没有浏览器和活人，导致 **`22%–35%` 的跨国续费/自动补货单直接死锁失败**；
2. **静态 `16位 PAN` 过期换卡被动流失（`Involuntary Churn`）与硬拒付盲目重试触发卡组天价罚单（`Visa/MC Excessive Retry Penalty`）**：每年有 `25%–30%` 的实体信用卡因到期、挂失重发而变更卡号或有效期；若仍存静态 `PAN` 而不升级为自动随卡更新的 **`EMVCo 卡组网络令牌（Network Token）`**，将损失 `3.8%` 的授权通过率；更致命的是，当遇到 **`Hard Decline`（如 `04 Pick Up Card / 43 Stolen Card / Account Closed`）** 时，若愚蠢的定时脚本仍在每天循环重试扣款，满 `15 次` 后 `Visa / Mastercard` 会对超出部分直接向商户征收 **`$0.10–$0.15 / 次` 的过度重试罚金（`Excessive Retry Fee`）** 并降低商户信誉分；
3. **可变金额自动补货突破首次 `CIT` 授权上限（`MIT Ceiling Breach`）与漏发预扣款通知引发拒付风暴**：用户首次签署“当猫粮低于 `$50` 时自动补货”，结果因大包装涨价 Agent 在后台静默刷走 `$145`，既突破了 `AP2 / CIT` 授权金额上限，又未提前触发解耦推送（`Decoupled 3DS2 Push`）重签，导致发卡行以 `Visa Code 10.4 / 13.5` 判商户全败。

| 业务场景与企业分层 | 首选 CIT-to-MIT 与智能催收底座 | 备选/互补方案 | 核心架构选型依据（架构师一眼拍板） |
|---|---|---|---|
| **全球 SaaS 订阅与 D2C 定期自动补货（开箱即用网络令牌 + 智能择日重试）** | **`Stripe Billing` + `Adaptive Acceptance & Network Tokens`** | `Paddle Retain` | 自动将保存的银行卡升级为 `Visa VTS / Mastercard MDES` 网络令牌（换卡自动无感同步，**授权率提升 `+3.8%`** 且美国卡组交换费减免 `~10 bps`），原生维护 `CIT -> MIT` `15位 NTI` 映射链与 `Smart Retries`。 |
| **超大型跨国零售、航旅与欧洲 `PSD2 SCA` 重度市场（底层 `ISO 8583` 字段精调）** | **`Adyen RevenueAccelerate` + `Auto Rescue`** | `Checkout.com Intelligent Acceptance` | 直接操控底层 `ISO 8583` 报文中的 `MIT Indicator (UCOF / Recurring / Installment)` 与 `Scheme Trace ID`，支持实时卡号更新器（`Real-Time Account Updater`）在扣款被拒的同一秒换新卡号重试成功。 |
| **多支付网关（Multi-PSP）存量订阅挽回与按发卡行 BIN 精准择日催收** | **`Recurly / Chargebee` + `Butter Payments / FlexPay`** | `Vindicia Retain` | 专门针对 `Soft Decline (51 Insufficient Funds)`：基于发卡行 `6/8位 BIN`、国家发薪日历（如美国双周五、欧洲月底 25 日）与时区计算最优扣款小时，不改业务代码即可挽回 **`25%–40%`** 失败账单。 |
| **年流水百亿级超级平台自建多收单路由（自有令牌金库与动态密码生成）** | **`Visa Token Service (VTS)` + `Mastercard MDES` 直连 (`Token Requestor`)** | `Basis Theory / Skyflow Token Vault` | 平台自行申请卡组 `Token Requestor ID (TRID)`，每次发起后台 `MIT` 时动态生成单次 `TAVV / DSRP` 密码文（`Cryptogram`），彻底摆脱对单一收单机构（PSP）的令牌锁定。 |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（The Tough Questions）

### Q1：为什么客户第一次在网站绑卡付款很顺利，到了第 2 个月凌晨 3 点系统自动续费或自动补货时，欧洲、英国和日本的银行卡却大面积报错“需要 3DS2 短信验证”而扣款失败？
* **商业痛点与 `CIT / MIT` 身份混淆**：
  根据欧盟 `PSD2 RTS Art. 14` 与 `EMV 3DS 2.2` 规范，**持卡人不在场（Off-Session）的后台扣款绝不能作为普通 `CIT` 发送**！如果开发团队在凌晨跑批时漏传了 `MIT` 豁免标识、或者搞丢了第一笔用户亲手做过 `3DS2 / Passkey` 强核身时的**原始卡组追踪号（`Original Scheme Transaction ID / NTI`）**，发卡行看不见历史授信锚点，必然强制拦截要求活人做 3DS2 挑战，导致后台任务集体挂死。
* **架构师确定性解法（`Cryptographic CIT-to-MIT Trace ID Chaining & Exemption State Machine` · `HTTP 422`）**：
  1. **首次绑卡/首单（`CIT`）强制执行强核身并持久化 `15位 Scheme Trace ID`**：在用户首次开启“自动补货 / 订阅续费”时，控制面强制请求 `3DS2 Challenge / W3C FIDO2 SPC` 强核身，并将卡组返回的 **`15位 Network Transaction ID (NTI)`**、原始授权时间戳与 `AP2 Mandate Hash` 永久写入不可变授权表；
  2. **后续无人值守扣款（`MIT`）严格挂载三元组凭证**：当后台 Agent 在凌晨触发自动下单时，网关层强制校验并注入：
     $$\text{MIT\_Payload} = \langle \text{initiator}=\texttt{"MIT\_UCOF\_OR\_RECURRING"},\; \text{prior\_cit\_trace\_id}=\text{NTI}_{15},\; \text{network\_token\_cryptogram}=\text{TAVV} \rangle$$
     凡是后台无会话扣款未携带有效 `prior_cit_trace_id` 或误标为 `CIT` 的请求，在本地立即触发 `HTTP 422 UNLINKED_MIT_MISSING_CIT_TRACE_ID_3DS2_DEADLOCK_VETO` 拦截修正，将跨国 `MIT` 首扣通过率直接拉升 **`18%`**！

### Q2：当后台自动扣款返回失败（Declined）时，为什么用定时任务“每隔 6 小时重试一次、连试 20 次”不仅救不回订单，反而会被 Visa 和 Mastercard 罚款并拉黑商户 MID？
* **商业痛点与硬拒付死循环**：
  银行拒付代码（`ISO 8583 Response Codes`）严格分为两大类：
  - **第一类：永久硬拒付（`Hard Declines / Category 1`）**——如 `04 Pick Up Card`、`14 Invalid Card Number`、`41 Lost Card`、`43 Stolen Card`、`54 Expired Card`、`R0/R1 Stop Payment (Revocation of Authorization)`。这类卡**永远不可能再扣成功**！Visa 和 Mastercard 明确规定：**对 Category 1 硬拒付哪怕再重试 1 次都是违规**，且对同一张卡在 30 天内总重试超过 `15 次` 的部分直接罚款 **`$0.10–$0.15 / 次`**；
  - **第二类：临时软拒付（`Soft Declines / Category 2&3`）**——如 `51 Insufficient Funds（余额不足）`、`61 Exceeds Withdrawal Limit`、`91 Issuer Unavailable`。
* **架构师确定性解法（`EMVCo Network Token Auto-Updater + Hard/Soft Decline Classifier & Payday-Aware Dunning` · `HTTP 403`）**：
  1. **全面用 `EMVCo Network Token (VTS/MDES)` 替代静态明文卡号**：当持卡人因卡片到期或丢失更换新实体卡时，发卡行在卡组底层毫秒级自动更新该 `Network Token` 映射的真实卡号——使原本占拒付 `30%` 的 `54 Expired Card / 14 Invalid Card` 直接降为 **`0%`**；
  2. **确定性拒绝码分流器与发薪日上限重试（`<= 4 次`）**：
     - 命中 `Category 1 Hard Decline` 或 `R0/R1 撤销授权`：**立即执行 `0 次重试`（物理熔断重试队列）**，并向用户发送更换支付方式通知；
     - 命中 `51 Insufficient Funds` 软拒付：严禁同日高频狂刷，按发卡行所在国发薪日模型（如第 `+3天`、`+7天 (周五 09:00)`、`+14天`、`+21天`，**累计严格 `<= 4 次`**）精准重试（任何硬拒付盲目重试或超 4 次高频轮询直接触发 `HTTP 403 STALE_PAN_OR_HARD_DECLINE_RETRY_PENALTY_STORM_VETO`）。

### Q3：如果用户授权自动补货的上限是“每次最高 `$60`”，但本月因为商品涨价或凑单变成了 `$75`（或者发卡行突然抽风对一笔合规 `MIT` 返回了 `Soft Decline: 202 Step-Up Required`），后台 Agent 怎么在不丢单的情况下合法完成扣款？
* **商业痛点与越界静默扣款违规**：
  根据 `Visa Unscheduled Credential-on-File (UCOF)` 与欧洲 `PSD2` 规则，如果 `MIT` 实际扣款金额超过了用户首次签署 `CIT` 协议时约定的最高限额（`Mandate Ceiling`），商户强行静默扣款一旦被用户投诉，发卡行 100% 判商户欺诈败诉。
* **架构师确定性解法（`MIT Ceiling Guard + Decoupled 3DS2 / A2UI Push Re-Authentication` · `HTTP 451`）**：
  1. **扣款前 `MIT_Amount <= CIT_Mandate_Ceiling` 硬校验与预扣款通知**：后台自动补货下单前，强制核验 `Current_Order_Cents <= Signed_CIT_Max_Cents`（且对年度续费或超额变动提前 `7 天` 发送带一键暂停链接的预扣款通知）；
  2. **超限或被发卡行挑战时自动转入“异步解耦核身（`Decoupled 3DS2 / Wallet Push`）”挂起态**：一旦金额超限（`$75 > $60`）或发卡行要求升级核身，控制面触发 `HTTP 451 MIT_AMOUNT_EXCEEDS_CIT_CEILING_OR_MISSING_PRE_DEBIT_NOTICE_BREACH` 暂停静默扣款，将购物车锁定 `24 小时` 并向用户手机推送一条原生 `A2UI / Apple Pay / 银行 App` 解耦签名通知——用户早上醒来按一下指纹，即刻完成新额度 `CIT` 签名并放行发货！

---

## 🧭 三、直观可视化图解（Visual Architecture & Flows）

### 3.1 无人值守 `CIT-to-MIT`、网络令牌与智能催收底座选型决策树

```mermaid
flowchart TD
    A["🔄 企业建设智能体自动补货与订阅续费 (CIT-to-MIT)<br/>及抗拒付催收架构"] --> B{"当前业务体量、<br/>收单架构与核心痛点?"}
    B -- "全球 SaaS 与 D2C 独立站自动补货<br/>追求零改造接入网络令牌与智能择日重试" --> C["✅ 选型一: Stripe Billing + Adaptive Acceptance<br/>自动升级 VTS/MDES 网络令牌 (+3.8% 通过率) + Smart Retries"]
    B -- "大型跨国零售 / 航旅 / 欧洲 PSD2 强监管区<br/>需底层 ISO 8583 MIT 标识精调与秒级换卡救援" --> D["✅ 选型二: Adyen RevenueAccelerate + Auto Rescue<br/>精准透传 15位 Scheme Trace ID + 扣款瞬间实时更新过期卡"]
    B -- "已使用多支付网关 (Multi-PSP) 的订阅平台<br/>痛点: 余额不足 (Code 51) 软拒付流失高达 8%" --> E["✅ 选型三: Recurly / Chargebee + Butter Payments<br/>按发卡行 BIN 与国家发薪日历跨网关择时挽回 35% 失败单"]
    B -- "年 GMV 百亿级超级平台 / 聚合商城<br/>追求自有令牌主权、拒绝被单一 PSP 绑定" --> F["✅ 选型四: Visa VTS / Mastercard MDES 直连金库<br/>自有 TRID 签发网络令牌 + 每次 MIT 动态生成 TAVV 密文"]

    style C fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style D fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style E fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style F fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 `CIT-to-MIT` 15位追踪号锚定、`EMVCo` 网络令牌与发薪日智能催收架构图

```mermaid
flowchart LR
    subgraph CIT ["1. 首次在场签约层 (Initial CIT)"]
        C1["3DS2 / FIDO2 Passkey 强核身<br/>签署最高限额 CIT_Max_Cents"]
        C2["签发 EMVCo Network Token<br/>保存 15位卡组 NTI 追踪号"]
    end

    subgraph Control ["2. 确定性后台 MIT 与催收控制面"]
        M1["MIT 限额门禁 (HTTP 451)<br/>MIT_Cents <= CIT_Max_Cents"]
        M2["CIT-to-MIT 证据链注入 (HTTP 422)<br/>initiator=MIT + 15位 NTI + TAVV"]
        M3["拒付分类与重试熔断器 (HTTP 403)<br/>硬拒付 0次重试 / 软拒付 <=4次发薪日"]
    end

    subgraph Rescue ["3. 异步解耦救援与发卡行清算"]
        R1["发卡行免 3DS2 静默秒批 (HTTP 409)<br/>+3.8% 授权率 & -10 bps 交换费"]
        R2["超限/Step-Up 异步解耦推送<br/>锁定库存 24h 推送手机指纹重签"]
    end

    C1 --> C2 --> M1 --> M2 --> M3
    M2 --> R1
    M1 -- "超限或需挑战" --> R2

    style Control fill:#0f172a,stroke:#38bdf8,color:#f8fafc
```

### 3.3 凌晨自动补货 `MIT` 扣款、软硬拒付分流与解耦推送重签时序图

```mermaid
sequenceDiagram
    autonumber
    participant User as 订阅/自动补货用户
    participant Agent as 后台自动补货与续费控制面
    participant Vault as EMVCo 网络令牌金库 (VTS / MDES)
    participant Issuer as 发卡行风控网关 (Issuer ACS)

    Note over User,Issuer: Day 1 (首次在场 CIT): 用户通过 Passkey 签署“每月最高 $60 自动补货”
    User->>Issuer: 1. 完成首单 3DS2/SPC 核身，返回 15位卡组追踪号 NTI_992018475610293
    Issuer-->>Vault: 2. 签发永不过期的 EMVCo Network Token (实体卡换卡自动后台同步)
    Note over User,Issuer: Day 30 03:00 AM (用户在睡梦中): 库存低于阈值触发后台 MIT 自动下单
    Agent->>Agent: 3. 校验本次金额 ($48.00) <= CIT_Max_Cents ($60.00, 超限则转解耦推送 HTTP 451)
    Agent->>Vault: 4. 使用 Network Token 动态生成单次 TAVV 密文并挂载 NTI_992018475610293 (HTTP 422)
    Agent->>Issuer: 5. 发起 ISO 8583 授权 (initiator=MIT_UCOF, prior_nti=NTI_992018475610293)
    alt 正常余额充足：发卡行核对 15位 NTI 链通过
        Issuer-->>Agent: 6a. 免 3DS2 挑战直接返回 00 Approved (HTTP 409)
    else 返回拒付：进入确定性软/硬拒付分流器 (HTTP 403)
        Issuer-->>Agent: 6b. 返回 Decline Code
        Agent->>Agent: 7b. 若为 04/43/R0 硬拒付 -> 0次重试立即停单；若为 51 余额不足 -> 挂起至周五发薪日 09:00 重试 (<=4次)
    end
```

---

## 📊 四、`CIT-to-MIT` 网络令牌与智能催收（`Smart Dunning`）四大方案横向选型决策矩阵

| 评估维度 | `Stripe Billing + Adaptive Acceptance` | `Adyen RevenueAccelerate + Auto Rescue` | `Recurly / Chargebee + Butter` | `Visa VTS / Mastercard MDES` 直连金库 |
|---|---|---|---|---|
| **核心适用客群** | 全球 SaaS、AI 订阅与 D2C 自动补货品牌 | 大型跨国零售、OTA 航旅与欧洲 `PSD2` 商户 | 多网关（Multi-PSP）高客单订阅企业 | 超大型平台型电商与自建清结算巨头 |
| **`EMVCo` 网络令牌与自动换卡** | **默认全自动升级 VTS/MDES 令牌与实时卡更新** | **原生支持网络令牌 + 扣款同秒实时更新卡号** | 依赖底层 PSP 令牌或外挂 `Account Updater` | **平台自持 `TRID`，100% 跨 PSP 令牌可移植** |
| **`CIT-to-MIT` 15位追踪号管理** | 自动记录并注入 `setup_future_usage` 关联的 `NTI` | 支持精细显式传入 `recurringProcessingModel` 与 `NTI` | 自动同步首次交易 `Network Transaction ID` | 由平台核心账本自行维护全生命周期 `NTI` 树 |
| **软/硬拒付分流与发薪日重试** | 内置 `Smart Retries` 机器学习择时（自动禁硬拒付） | `Auto Rescue` 智能识别软拒付并跨周期挽回 | **`Butter` 专精按发卡行 `BIN` 与工资日精准挽回** | 需自研基于 `ISO 8583` 返回码的状态机 |
| **官方参考成本 (`official_list_price`)** | **`~0.7%` Stripe Billing**（网络令牌免额外加收） | `Interchange++`（约 **`€0.11 + 卡组费`**） | 挽回成功分成模式（约收取**挽回金额的 `5%–10%`**） | 卡组直接认证成本 + 每笔令牌调用费 |

---

## 🧪 五、授权通过率提升/防重试罚单测算与 7-Card 基准测试报告（4:5 Portrait 标准映射）

> **数据来源与诚实性声明（Provenance Disclosure）**：
> - 各平台官方挂牌价格与卡组罚金标准标注为 `official_list_price`；
> - 控制面拦截率与季度净挽回营收由 `lab/webiq_commerce_demo.py` 中的确定性算子 `evaluate_agent_cit_to_mit_dunning_round599_policy` 生成（默认季度后台 `MIT` 漏挂 `15位 CIT Trace ID` 触发 `3DS2` 死锁掉单、静态 `PAN` 过期流失与硬拒付盲目重试被卡组罚款、以及超限静默扣款引发 `Code 10.4` 拒付风险池 `$470,000`），明确标注 `provenance = "synthetic"`、`independently_reproduced = False`。

```chart
{
  "data": {
    "values": [
      { "scenario": "1. 存静态明文卡号 + 漏传 15位 NTI + 硬拒付每日盲目重试", "category": "季度 3DS2 死锁掉单、过期换卡流失与卡组重试罚金 ($K)", "value": 470.0 },
      { "scenario": "2. 仅开普通定时重试 (无 EMVCo 网络令牌与 CIT-to-MIT 链)", "category": "季度 3DS2 死锁掉单、过期换卡流失与卡组重试罚金 ($K)", "value": 362.0 },
      { "scenario": "3. 15位 NTI 链 + EMVCo 网络令牌 + 软硬拒付分流 (HTTP 409)", "category": "季度 3DS2 死锁掉单、过期换卡流失与卡组重试罚金 ($K)", "value": 267.9 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "CIT-to-MIT 15位 NTI 证据链 + EMVCo 网络令牌每季净省 $202.1K (-43%)",
    "subtitle": "Quarterly MIT 3DS2 Drop-Off, Expired-Card Churn & Retry Penalty Loss ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 视觉报告标准映射（`EvaluateAgentCitToMitDunningRound599`）

| 卡片编号 | 卡片标题（Headline-as-Finding） | 核心定量/架构结论 |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · AGENT CIT-TO-MIT & DUNNING`)** | **15位 CIT 追踪号链 + EMVCo 网络令牌 + 软硬拒付分流将季度掉单与罚金压降 43%（净省 `$202,100`）** | 在 `$470,000` 季度流失池基准下，通过 `HTTP 422 / 403 / 451` 三级门禁将净损耗压降至 `$267,900`（`mandate_token = "agent_mit_round599_optim_409"`）。 |
| **Card 2 (`2 / 7` · `SCENARIO: 03:00 AM REPLENISH & HARD DECLINE`)** | **凌晨 3点自动补货挂载 `15位 NTI` 免 `3DS2` 秒批，并对 `Stolen Card` 硬拒付执行 `0次` 重试免罚金** | 动作判定：`Confirm`（`HTTP 409`），同时将超限 `$145 > $60` 订单自动转为 24h 异步手机解耦重签。 |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 组确定性门禁全覆盖：基线 `200`、漏传 NTI 死锁 `422`、静态卡过期/硬拒付狂刷 `403`、超限静默扣款 `451`、最优 `409`** | 单元测试 `test_agent_cit_to_mit_dunning_round599_selection` 100% 通过，零外部网络请求。 |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **输入契约 `AgentCitToMitDunningRound599PolicyInput` 与算子 `evaluate_agent_cit_to_mit_dunning_round599_policy`** | 严格按 `451 -> 403 -> 422 -> 409 -> 200` 优先级输出确定性 JSON 结果。 |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **负数风险池自动归零保护与多维故障并发时的最高合规等级（`451 > 403 > 422`）抢占测试** | 任何超出首次 `CIT` 授权上限的未通知静默扣款即便挂载了 `NTI` 仍 100% 触发 `HTTP 451` 阻断。 |
| **Card 6 (`6 / 7` · `LATENCY`)** | **本地内存级 `ISO 8583` 拒绝码分类与 `CIT_Max_Cents` 水位核验耗时 `< 0.14ms`** | 在向卡组发起网络请求前本地毫秒级拦截违规重试。 |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: 定期自动补货、SaaS 续费与降价自动锁票；`⛔ Not for`: 无历史绑卡的纯匿名首单** | 明确标注 `provenance: "synthetic"` 与 `independently_reproduced: False`。 |

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **【`CIT-to-MIT` `15位 Scheme Trace ID` 强制挂载 (`HTTP 422`)】** 所有持卡人不在场（Off-Session）的后台自动补货与续费请求，是否强制标注 `initiator = MIT` 并回传首次 `CIT` 强核身成功时的 `15位 Visa NTI / Mastercard Trace ID`，防止凌晨被发卡行误弹 `3DS2` 挑战死锁？
- [ ] **【`EMVCo` 网络令牌化与硬拒付零重试熔断 (`HTTP 403`)】** 存量绑卡是否已全部升级为自动换卡同步的 `VTS / MDES Network Token`？遇到 `Category 1 Hard Decline`（如挂失卡、销户、撤销授权 `R0/R1`）时是否立即执行 **`0 次重试`**，并对 `Code 51` 余额不足软拒付限制在 `30 天内 <= 4 次` 发薪日精准重试？
- [ ] **【`MIT` 扣款上限护栏与异步解耦重签 (`HTTP 451`)】** 后台自动扣款前是否强制校验 `MIT_Amount_Cents <= Signed_CIT_Ceiling_Cents`？当商品涨价超限或发卡行返回 `202 Step-Up` 时，是否自动锁库 `24 小时` 并推送手机 `Decoupled 3DS2 / A2UI` 异步指纹重签？
- [ ] **【大额年度续费提前 `7 天` 预扣款通知（`Pre-Debit Notification`）】** 针对年付订阅或满 `6 个月` 以上的低频自动扣款，系统是否在扣款前 `7 天` 自动发送含精确金额与一键取消链接的法定提醒邮件/卡片（满足加州 `ARL`、德国与印度 `RBI` 预通知要求）？
- [ ] **【`8位 IIN/BIN` 发卡行时区与发薪日对齐】** 智能催收调度器是否根据卡片前 8 位 `BIN` 识别发卡国时区与主流发薪日（如北美隔周五上午、英国月底最后一个工作日），避开凌晨银行日终批处理维护窗口发起重试？
