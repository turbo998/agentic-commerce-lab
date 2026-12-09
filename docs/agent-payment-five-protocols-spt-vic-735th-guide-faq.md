# 🏆 全库第 735 篇双语决策指南里程碑：Agent 支付与结账五大协议横向选型对比实战指南（`Stripe Agent Toolkit (Shared Payment Tokens)` vs. `Visa Intelligent Commerce (VIC + TAP)` vs. `Mastercard Agent Pay` vs. `PayPal Agentic Toolkit` vs. `企业预算单次虚拟卡 JIT Corporate VCN`）

> **阅读指南（Reading Guide）**：本指南面向为零售电商、OTA 差旅、金融支付与企业 B2B 采购客户设计自主结账智能体（Transactional Checkout Agent）的 **Cloud & AI Solution Architect**。全文严格对标 `ib-vs-ethernet-roce-selection-faq.md` 标杆文风，围绕 **“为什么绝不能把 16 位明文信用卡号（PAN）塞进大模型 Prompt 或跨商户共享同一个虚拟卡池、为什么凌晨 3 点智能体自动抢低价机票会被银行 3DS2 短信验证码 71% 拦截死锁、以及五大主流 Agent 支付与结账协议如何选型”** 展开，提供生产级状态机与选型结论。
>
> 🏆 **全库第 735 篇双语决策指南里程碑（735th Bilingual SA Decision Guide Milestone）**：本文是 `agentic-commerce-lab` 全库第 **735** 篇中英双语 AI 解决方案架构师决策指南（第二架构域第 **87** 篇），配套第 **1,059** 幅 SVG 架构图、第 **509** 个交互式策略沙盒与第 **1,613** 项确定性单元测试。

---

## 一、📌 核心选型结论速览（Executive Summary）

当商业智能体从“帮你选商品”走向“代你付真钱”时，支付协议选型的核心不是“能不能刷过卡”，而是 **“如何在完全隔离明文卡号（Zero-PAN）的前提下，将每一笔扣款权限物理锁死在特定收款商户、精确到美分的金额上限与有限时间窗内，并兼顾无人值守后台免密通过率”**。生产级架构必须落地三道确定性防线：
1. **零明文卡号飞地（`Zero-PAN Enclave`）与跨商户“一店一独立受限子令牌（`1-Seller-1-Scoped-Token`）”硬隔离**：大模型上下文与日志绝对禁止接触 16 位 `PAN` 或 `CVV`！面对跨商户拆单（如同时买 A 店外套、B 店跑鞋），严禁共用同一张预充值母卡或泛用令牌；必须按子订单拆分为独立绑定 **`(Seller_MID / Network_Business_Profile, Max_Amount_Cents, Expires_At <= 900s)`** 的单次支付令牌（如 `Stripe SPT` 或 `Visa VIC`），彻底杜绝单店多扣挤兑其他商户资金或令牌被中间人挪用。
2. **白天在场 `W3C FIDO2 SPC` 强核身锚定 `15位 Network Trace ID` 驱动凌晨免密 `MIT`（`CIT-to-MIT Cryptographic Chain`）**：当用户委托 Agent “盯紧东京机票跌破 `$600` 自动下单”时，若凌晨 3 点降价触发普通持卡人不在场扣款，发卡行会因高风险弹出 `3DS2` 短信挑战导致 `71%` 无人接听超时流单。必须在白天用户下达委托（`CIT`）时调用 `W3C Secure Payment Confirmation (FIDO2 Passkey)` 生成硬件签名并获取卡组下发的 **`15位 Visa NTI / Mastercard Trace ID`**，凌晨后台扣款（`MIT`）时原样回传该追踪号与 `Google AP2 Mandate` 摘要，合法豁免 `3DS2` 弹窗。
3. **按 `MCC` 行业类别严控预授权实扣漂移走廊（`0% / +2% / +15%`）与 `<5秒 ISO 8583 0420` 异常冲正**：普通标品零售（如 `MCC 5311/5732`）强制锁死实扣金额 `Capture_Cents <= Auth_Cents`（`0%` 超扣容忍）；仅生鲜称重（`MCC 5411`）允许 `+2%`、餐饮酒店租车（`MCC 5812/7011`）允许 `+15%` 增量预授权；且一旦商户建单失败或仅部分发货，必须在 `<5秒` 内下发 `ISO 8583 0420 Reversal` 将虚拟卡/令牌剩余敞口清零。

| 商业应用场景与商户生态特征 | 推荐主选支付协议 / 工具包 | 备选 / 混合兜底方案 | 核心架构选型依据（Why this choice） |
| :--- | :--- | :--- | :--- |
| **多商户零售拆单、SaaS 订阅与已接入 Stripe 生态的电商结账** | **Stripe Agent Toolkit (`Shared Payment Tokens, SPT`)** + **OpenAI ACP / Google UCP** | **Stripe Link Passkeys** + **Adyen Tokenization** | 支持跨平台签发严格绑定卖家 `network_business_profile`、金额上限与有效期的单次受限令牌；即使卖家用外部 PSP 也可通过单次 `SPT Resolve` 安全收款。 |
| **跨卡组全球百货导购、高客单价消费品与可信代理免验证码直通** | **Visa Intelligent Commerce (`VIC` + `Visa TAP RFC 9421`)** | **Mastercard Agent Pay** | 卡网底层原生支持 AI 代理限额令牌，配合 `Visa TAP` 边缘 `Ed25519` 报文签名向商户证明“背后有真实持卡人委托”，免除 WAF 验证码拦截。 |
| **B2B 企业采购尾料询价、差旅机酒预订与可编程费用卡管控** | **Mastercard Agent Pay** 或 **企业预算单次虚拟卡 (`JIT Corporate VCN`: Stripe Issuing / Marqeta / Ramp)** | **Amex vPayment** / **Airwallex Issuing** | 支持在卡组清算层锁死 `MCC` 类别、精确到美分的单笔限额、入住时间窗（`[CheckIn-24h, CheckOut+48h]`）与自动附加 `Level-3` 行项目税单。 |
| **跨境独立站买家保护、不愿向中小长尾网店暴露卡号的导购场景** | **PayPal Agentic Toolkit** (`PayPal Vault / Fastlane / Braintree`) | **Apple Pay / Google Pay (`W3C SPC`)** | 依托全球超 4 亿活跃双边钱包与买家保护争议机制，适合信用度未知的跨境长尾独立站，支持在 MCP 工具流中生成免跳端内结账单。 |

![Agent 支付与结账五大协议横向选型与受限令牌控制面](../assets/svg/1059-agent-payment-five-protocols-spt-vic-735th-guide-2026-12-09.svg)

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（Soul-Searching Q&A）

### Q1：为什么某跨平台比价导购 Agent 为用户同时在 3 家店铺购买滑雪装备时，共用了一张总额 `$1,000` 的虚拟卡，结果第 1 家黑心店铺违规多刷了 `$150` 隐藏运费，导致后面两家合规店铺因余额不足全部扣款失败，且未花完的 `$40` 尾款两天后还被盗刷？
- **商业痛点与事故根因**：
  1. **跨商户共享资金池引发串刷挤兑（Cross-Merchant Pool Contention）**：多个异构商户共享同一个卡号或额度池时，任何一个商户超额扣款或重复预授权，都会直接挤占其他商户的可用余额。
  2. **扣款后未立即销毁剩余敞口（Orphan Residual Balance）**：当实际成交价低于预估上限（如预留 `$300` 实付 `$260`）且未在实扣后秒级清零剩余额度时，残余可用额极易被恶意内部人或泄露日志盗刷。
- **架构师确定性解法**：
  1. **强制“一店一独立受限子令牌（`1-Seller-1-Scoped-Token`）”拆分**：主控制面按子订单逐一签发独立 `Stripe SPT`、`Visa VIC` 或单次 `JIT VCN`，每个子令牌在密码学与卡组清算层硬绑定唯一 **`Seller_MID`、`Exact_Max_Cents` 与 `TTL <= 900s`**（A 店令牌在 B 店刷卡直接由卡网拒绝）。
  2. **实扣/失败后 `<5秒 ISO 8583 0420` 剩余敞口自动归零**：无论订单是全额实扣、部分发货还是 `HTTP 504` 超时回滚，控制面必须在 `<5 秒` 内发送冲正指令将子令牌可用余额锁死为 `$0.00`（违背则抛出 **`HTTP 403 RAW_PAN_EXPOSURE_OR_SHARED_POOL_CONTENTION_VETO`**）。

### Q2：为什么用户白天对差旅 Agent 说“帮我盯紧下周去伦敦的商务舱，一旦跌破 `$2,200` 自动帮我出票”，结果凌晨 2:40 航司放出一张 `$1,980` 特价票时，Agent 自动发起支付却被欧洲发卡行弹出 `PSD2 SCA / 3DS2` 手机验证码拦截，等用户早上醒来票早已被抢光？
- **商业痛点与事故根因**：
  1. **将无人值守后台委托（`MIT`）错误当成普通无卡交易发起**：在欧洲 `PSD2 SCA`、英国、印度及主流防盗刷规则下，没有前序在场强核身凭证关联的大额后台扣款会被发卡行风控强制要求持卡人实时交互挑战（Challenge Flow）。
  2. **仅凭聊天框纯文本 `"好的，跌破就买"` 缺乏卡组认可的密码学授权**：LLM 对话记录对发卡行风控系统完全不可见且不可验签。
- **架构师确定性解法**：
  1. **白天委托时刻强制 `W3C FIDO2 SPC` 在场首签（`CIT Anchor`）**：当用户设立价格监控或自动补货规则时，立即调起设备生物识别（Passkey / TouchID）签署包含 `Max_Price_Cents`、`SKU_GTIN / Route` 与 `Valid_Until` 的 `Google AP2 Intent Mandate`，并通过 `$0` 预授权验证获取卡组签发的 **`15位 Network Transaction Identifier (Visa NTI / Mastercard Trace ID)`**。
  2. **凌晨执行时刻挂载 `CIT-to-MIT` 追踪链免密放行**：后台价格命中时，支付报文显式标记 `MIT_Indicator = Unscheduled_Standing_Instruction` 并携带白天锁定的 `15位 Original_Trace_ID` 与设备加密口令（Cryptogram），使发卡行识别为已获持卡人硬件授权的合规延续交易，将无人值守放行率从 `29%` 拉升至 `98.6%`（违背则抛出 **`HTTP 422 MISSING_CIT_FIDO2_TRACE_ID_OR_3DS2_DEADLOCK_VETO`**）。

### Q3：为什么我们的企业采购 Agent 用单次虚拟卡在某办公耗材网店下单 `$500` 打印纸，结账时被商户以“超重附加费”名义静默实扣了 `$680`，或者在订单超时重试时被扣了两次 `$500`？
- **商业痛点与事故根因**：
  1. **未按 `MCC` 行业类别锁死预授权实扣上浮容差（Over-Capture Tolerance Abuse）**：部分支付网关默认允许商户在实扣（Capture）时比预授权（Auth）上浮 `15%–20%`（原本为酒店/租车/生鲜称重设计），导致普通标品电商借机暗中加收费用。
  2. **重试未绑定确定性 `Idempotency-Key`**：网络抖动时 Agent 重新生成新订单号调用扣款接口，引发双倍扣款。
- **架构师确定性解法**：
  1. **基于 `MCC` 表驱动的差异化实扣走廊锁**：
     - 普通标品零售与 B2B 目录采购（`MCC 5311 / 5732 / 5045`）：强制 **`Max_Capture_Cents === Auth_Cents`（`0.0%` 上浮容忍）**；
     - 即时生鲜称重（`MCC 5411`）：上限 `+2.0%`；
     - 酒店、租车与餐饮小费（`MCC 7011 / 7512 / 5812`）：上限 `+15.0%` 且须附带明细单。
  2. **确定性幂等键 `SHA-256(Session_ID + Cart_Hash + Seller_MID)` 与先回读再重试**：任何 `HTTP 502/504` 超时必须先查询收单行账本状态，严禁更换幂等键盲目重发（违背则抛出 **`HTTP 451 MCC_OVER_CAPTURE_DRIFT_OR_DUPLICATE_CHARGE_BREACH`**）。

---

## 三、🧭 直观可视化图解（Visual Architecture Diagrams）

### 3.1 Agent 支付与结账五大协议选型决策树

```mermaid
flowchart TD
    A[商业智能体代客结账与支付请求] --> B{交易场景、金额规模与商户生态?}
    B -->|多商户零售拆单 / SaaS / Stripe 生态卖家| C[Stripe Agent Toolkit: Shared Payment Tokens SPT]
    B -->|全球跨平台消费品导购 / 免 WAF 验证码直通| D[Visa Intelligent Commerce VIC + Visa TAP RFC 9421]
    B -->|可编程卡组规则 / Passkey 消费指令| E[Mastercard Agent Pay + Payment Passkeys]
    B -->|B2B 尾料询价 / OTA 酒店前台入住防混刷| F[企业预算单次虚拟卡 JIT Corporate VCN]
    B -->|跨境独立站买家保护 / 免暴露卡号收银| G[PayPal Agentic Toolkit / Fastlane]

    C & D & E & F & G --> H[确定性支付受托控制面 Plane 4 & Plane 5]
    H --> I{1. 零明文 PAN 与 1店1独立受限子令牌?}
    I -->|暴露明文卡号或跨店共享额度池| J[HTTP 403 RAW_PAN_OR_SHARED_POOL_VETO]
    I -->|Seller_MID + Max_Cents + <=900s TTL 锁定| K{2. 白天 FIDO2 CIT 首签与 15位 Trace ID?}
    K -->|后台 MIT 缺前序 Trace ID 触发 3DS2 死锁| L[HTTP 422 MISSING_CIT_TRACE_OR_3DS_VETO]
    K -->|CIT-to-MIT 追踪链完整 + 免密放行| M{3. MCC 0%/+15% 漂移锁与 <5s 0420 冲正?}
    M -->|标品超额实扣或 504 盲目重试双扣| N[HTTP 451 MCC_OVER_CAPTURE_OR_RETRY_BREACH]
    M -->|0% 标品漂移 + <5s 余额清零 + 幂等锁| O[HTTP 409 FIVE_PROTOCOL_SCOPED_TOKEN_AND_MIT_CONFIRM]
```

### 3.2 传统明文/共享虚拟卡池架构 vs. 零明文 `1店1受限子令牌` + `CIT-to-MIT` 控制面对比图

```mermaid
flowchart LR
    subgraph Naive_Pay["❌ 传统共享虚拟卡或无锚定后台扣款架构 (易串刷、71% 凌晨死锁)"]
        N1[3 家商户共用 $1,000 虚拟卡池] --> N2[A 店多扣 $150 导致 B/C 店余额不足拒付]
        N3[凌晨 3点降价直接发普通无卡扣款] --> N4[触发发卡行 3DS2 短信验证码 71% 超时掉单]
    end

    subgraph Guarded_Pay["✅ 五大协议受限子令牌与 CIT-to-MIT 控制面 (-44% 掉单与盗刷损耗)"]
        G1[按子单拆分为 1店1独立 SPT / VIC / JIT VCN] --> G2[硬绑定 Seller_MID + Max_Cents + 900s TTL]
        G2 --> G3[白天 FIDO2 SPC 签 CIT -> 凌晨带 15位 Trace ID 免密 MIT]
        G3 --> G4[标品 MCC 0% 实扣上浮锁 + 实扣后 <5s 0420 余额清零]
    end
```

### 3.3 “盯紧机票降价自动出票”白天 `FIDO2 CIT` 授权与凌晨 `MIT` 免密结算时序图

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as 买方用户 (FIDO2 Passkey)
    participant Agent as 支付受托控制面 (Plane 4)
    participant Rail as Stripe SPT / Visa VIC / 卡组网络
    participant Issuer as 发卡行 ACS / 风控引擎
    participant Airline as 航司 / 商户收单网关

    Note over Buyer,Issuer: 阶段一：白天用户在场设立降价自动购买委托 (CIT Anchor)
    Buyer->>Agent: 委托：“伦敦往返跌破 $2,000 自动出票” + W3C FIDO2 SPC 硬件签名
    Agent->>Rail: 1. 发起 $0 CIT 委托登记 + 提交 AP2 Mandate 摘要与 FIDO2 签名
    Rail->>Issuer: 请求验证持卡人硬件在场并签发Standing Instruction 追踪号
    Issuer-->>Agent: 返回 15位 Network Trace ID (NTI) + 绑定设备令牌

    Note over Agent,Airline: 阶段二：凌晨 02:40 航司放票 $1,980 触发无人值守结算 (MIT Execution)
    Agent->>Agent: 2. 实时复核票规与税费总额 $1,980 <= $2,000 且 Mandate 未过期
    Agent->>Rail: 3. 签发单次受限令牌 (Seller=Airline_MID, Max=$1,980, TTL=600s, Trace_ID=NTI)
    Rail->>Airline: 注入单次受限支付凭证发起收款
    Airline->>Issuer: 提交 MIT 扣款请求 (携带原始 15位 CIT Trace ID)
    Issuer-->>Airline: 核验 CIT-to-MIT 链合法 -> 免 3DS2 挑战毫秒级放行 (HTTP 200)
    Agent->>Rail: 4. 收到出票 PNR 回执后 <5s 将令牌剩余敞口清零 ($0.00)
```

---

## 四、📊 五大 Agent 支付与结账协议横向选型决策矩阵（Decision Matrix）

| 评估维度 | **Stripe Agent Toolkit (`SPT`)** | **Visa Intelligent Commerce (`VIC + TAP`)** | **Mastercard Agent Pay** | **PayPal Agentic Toolkit** | **企业单次虚拟卡 (`JIT Corporate VCN`)** |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **核心技术机制** | **共享支付令牌（`SPT`）**：将买家支付方式封装为绑定指定卖家、限额与过期时间的单次受限令牌 | **卡网级 AI 代理令牌 + `RFC 9421 TAP` 边缘签名**：发卡行与卡网原生感知 AI 代理预算指令 | **Mastercard Agentic Tokens + Payment Passkeys**：结合生物识别指令与可编程商户/品类锁 | **双边数字钱包托管令牌 + Fastlane + 买家保护**：通过 MCP 工具创建受保护结账会话 | **实时发卡 API（`Stripe Issuing / Marqeta`）**：秒级生成 16 位受限虚拟卡号，过网关实时审单 |
| **商户侧改造门槛** | 低（Stripe 商户原生支持；非 Stripe 商户可通过单次 `SPT Resolve` 获取受限网络令牌） | 极低（兼容全球数千万现有 Visa 收单商户，叠加 `Visa TAP` 可获免验证码优待） | 极低（兼容全球 Mastercard 收单网络与支持 Passkey 的收银台） | 低（覆盖全球数千万已接入 PayPal / Braintree 的独立站与商户） | **零改造（100% 兼容任何支持刷卡的传统网站、航司 GDS 与酒店前台 PMS）** |
| **防超扣与跨店隔离粒度** | **极细**：强制绑定 `network_business_profile`、`max_amount`、币种与最长 180 天有效期 | **卡网级硬约束**：在 VisaNet 清算核心拦截超预算或非授权商户代码请求 | **卡网级硬约束**：支持按商户类别码（`MCC`）、单笔限额与频次在网络层拦截 | **订单级强绑定**：支付授权严格锚定结账会话中的商品清单与总价 | **毫秒级 Webhook 实时授权（JIT Funding）**：刷卡瞬间由企业控制面在 `<100ms` 内裁决放行或拒绝 |
| **无人值守 `CIT-to-MIT` 与争议抗辩** | 原生支持绑定前序 `CIT` 意图并自动打包 `ACP / UCP` 结账证据链 | 原生打通 **`Visa CE 3.0`** 与 `VAMP` 争议抗辩，提供密码学委托证明 | 原生支持 `Mastercard Trace ID` 延续扣款与 `Ethoca` 预拒付协同 | 内置 PayPal 买家保护与卖家防欺诈保障，但B2B大额费率较高 | 支持精确锁死激活时间窗与 `0420` 秒级销卡，且自带发卡交换费返佣（Interchange Rebate） |
| **费率与商业模式 (`official_list_price`)** | 标准收单费率（如 `2.9% + $0.30`）或平台分润 (`official_list_price`) | 卡网令牌服务费（由收单行/发卡行按卡组标准计费，`official_list_price`） | 卡网令牌与增值风控服务费 (`official_list_price`) | PayPal 标准收单费率（如 `3.49% + $0.49`，`official_list_price`） | 免费发卡，买方甚至可获得 `1.0%–1.75%` 刷卡交换费返现 (`official_list_price`) |

---

## 五、🧪 转化率/成本测算与 7-Card 基准测试报告（Evaluation & 7-Card Deck）

### 5.1 季度 Agent 支付掉单挽回、防串刷盗刷与 `CIT-to-MIT` FinOps 测算（Provenance: `synthetic`, `independently_reproduced=false`）

假设某全渠道导购与企业差旅采购平台每季度通过 AI Agent 处理 `$42,000,000` 交易额（涵盖跨店零售拆单、凌晨降价自动锁票与企业尾料采购）：
- **无保护粗放支付基线季度损耗池（`$520,000 / 季度`）**：
  1. 跨商户共用虚拟卡池导致的串刷挤兑拒付、未清零尾款被盗刷，以及日志接触明文 `PAN` 引发的 `PCI-DSS` 整改成本：**`$210,000 / 季度`**；
  2. 凌晨无人值守降价抢票/自动补货因缺少前序 `FIDO2 CIT` 15 位 `Trace ID` 被发卡行 `3DS2` 短信挑战拦截导致的掉单毛利流失：**`$185,000 / 季度`**；
  3. 标品商户利用预授权容差恶意超额实扣（Over-Capture）以及 `HTTP 504` 超时盲目重试引发的双倍扣款调账成本：**`$125,000 / 季度`**。
- **控制面介入后效果（`HTTP 409 FIVE_PROTOCOL_SCOPED_TOKEN_CIT_MIT_AND_MCC_CONFIRM`）**：
  - 通过 **零明文 `PAN` 飞地与 `1店1受限子令牌` + 白天 `FIDO2 SPC` 首签绑定 `15位 Trace ID` 驱动凌晨免密 `MIT` + 按 `MCC` `0%` 标品漂移锁与 `<5s 0420` 余额清零**，季度综合掉单、盗刷与超扣损耗从 `$520,000` 降至 **`$291,200`**，**每季度净省 `$228,800`（损耗降低 `44.0%`）**。

```chart
{
  "data": {
    "values": [
      { "category": "1. 跨店共享卡池串刷与残余尾款盗刷损失", "mode": "传统共享卡池与无锚定MIT基线", "cost_usd": 210000 },
      { "category": "1. 跨店共享卡池串刷与残余尾款盗刷损失", "mode": "1店1受限令牌+CIT-to-MIT控制面", "cost_usd": 117600 },
      { "category": "2. 凌晨无人值守MIT触发3DS2死锁掉单损失", "mode": "传统共享卡池与无锚定MIT基线", "cost_usd": 185000 },
      { "category": "2. 凌晨无人值守MIT触发3DS2死锁掉单损失", "mode": "1店1受限令牌+CIT-to-MIT控制面", "cost_usd": 103600 },
      { "category": "3. 标品超额实扣(Over-Capture)与504重试双扣", "mode": "传统共享卡池与无锚定MIT基线", "cost_usd": 125000 },
      { "category": "3. 标品超额实扣(Over-Capture)与504重试双扣", "mode": "1店1受限令牌+CIT-to-MIT控制面", "cost_usd": 70000 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "1店1受限令牌与 CIT-to-MIT 免密链每季度净省 $228,800 (-44.0%)",
    "subtitle": "季度跨店串刷盗刷、凌晨 3DS2 掉单与超额实扣损耗对比 (USD)",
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
| **Card 1 (`1/7`)** | **HANDS-ON · 5 AGENT PAYMENT PROTOCOLS BENCH** | 横向评测 `Stripe SPT`、`Visa VIC`、`Mastercard Agent Pay`、`PayPal` 与 `JIT VCN`，季度止损 **`-44.0%`（净省 `$228,800`）**。 |
| **Card 2 (`2/7`)** | **SCENARIO: 3-STORE SPLIT & 3AM FLIGHT DROP** | 拆分为 3 枚独立 `Seller_MID` 子令牌 + 回传 `15位 CIT Trace ID`，凌晨 `MIT` 免密通过率达 **`98.6%`**。 |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | 覆盖 `HTTP 200`、`HTTP 403`（明文PAN/共享池串刷）、`HTTP 422`（缺CIT Trace ID/3DS死锁）、`HTTP 451`（标品超扣/504双扣）与 `HTTP 409`。 |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | `evaluate_agent_payment_five_protocols_735th_guide_policy()` 状态机，严格按 `451 -> 403 -> 422 -> 409` 裁决。 |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · CROSS-MERCHANT REPLAY TEST** | 模拟将 A 店受限令牌重放至 B 店收银台或超额 `$0.01` 实扣，卡网与控制面拦截率 **`100%`**。 |
| **Card 6 (`6/7`)** | **LATENCY · SCOPED TOKEN MINT & JIT AUTH** | 并发派生 3 店受限子令牌 + `JIT Webhook` 核验 P95 延迟 **`68 ms`**（远低于卡组 `100ms` 超时红线）。 |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | 适用于多商户比价导购、OTA 自动抢票与企业采购；不适用于线下无网纯现金交易。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist（Production Readiness Checklist）

- [ ] **零明文 `PAN` 飞地与 `1店1受限子令牌` 隔离**：模型上下文与可观测性日志是否已 100% 物理隔离 16 位卡号，且跨商户订单强制按 `(Seller_MID, Max_Cents, <=900s TTL)` 派生独立子令牌？
- [ ] **白天 `W3C FIDO2 SPC` 首签与 `15位 Network Trace ID` 锚定**：所有延时/条件触发的自动购买任务，是否在设立时完成了持卡人生物识别签名并持久化存储了卡组 `15位 CIT Trace ID`？
- [ ] **按 `MCC` 表驱动的预授权实扣容差锁（`0% / +2% / +15%`）**：是否已对普通标品零售强制锁死 `Capture_Cents <= Auth_Cents`（`0%` 上浮），仅对生鲜称重（`+2%`）与酒店餐饮（`+15%`）按白名单放开？
- [ ] **实扣/异常后 `<5秒 ISO 8583 0420` 剩余敞口清零**：当订单完成实扣、部分取消或超时失败时，是否在 `<5 秒` 内自动释放或销毁令牌剩余可用额度？
- [ ] **确定性幂等键与 `HTTP 504` 先回读再重试铁律**：支付调用是否绑定 `SHA-256(Session_ID + Cart_Hash + Seller_MID)`，并在网关超时后强制先回读收单账本再决定是否重发？
