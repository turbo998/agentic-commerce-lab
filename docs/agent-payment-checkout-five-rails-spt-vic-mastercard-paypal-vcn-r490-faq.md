# 🏆 Agent 支付与结账五大协议横向选型对比：`Stripe Agent Toolkit (SPT)` vs. `Visa Intelligent Commerce (VIC)` vs. `Mastercard Agent Pay` vs. `PayPal Agentic Toolkit` vs. `企业单次虚拟卡 (JIT VCN)` 架构指南（🏆 第 490 轮研究重大里程碑！）

> **文档元数据（Document Metadata）**
> - **面向读者**：为零售电商、OTA 机酒差旅、企业 B2B 采购与跨境平台设计自主结账与受托支付网关的 **Cloud & AI Solution Architect**
> - **核心场景**：大模型上下文直接传递 16 位明文卡号（`Raw PAN`）导致整套 AI 集群坠入 `PCI-DSS v4.0.1 SAQ-D` 重度审计、跨 3 家商户的拆单购物车共用同一个支付令牌导致商户 A 超额盗刷商户 B/C 的预算、凌晨 3 点降价自动补货触发交互式 `3DS2` 短信验证码（`SMS OTP`）因买家熟睡导致 `71%` 锁价单超时作废，以及生鲜称重（`Catch-Weight`）向上浮动 `+3.8%` 被死板定额虚拟卡秒拒或结算后残留额度长期死锁企业授信池
> - **里程碑标记**：**🏆 历史性第 490 轮夜间深度研究重大里程碑（Round 490 Major Milestone · 全库第 609 篇双语指南 · SVG #933 · Sandbox #383 · Test #1,487）**
> - **双语版本**：[**中文 (当前)**](agent-payment-checkout-five-rails-spt-vic-mastercard-paypal-vcn-r490-faq.md) | [**English (`agent-payment-checkout-five-rails-spt-vic-mastercard-paypal-vcn-r490-faq.en.md`)**](agent-payment-checkout-five-rails-spt-vic-mastercard-paypal-vcn-r490-faq.en.md)

![Agent 支付与结账五大协议横向选型对比架构图](../assets/svg/933-agent-payment-five-rails-spt-vic-mastercard-r490-2026-12-04.svg)

---

## 一、📌 核心选型结论速览（Executive Summary）

当商业智能体从“帮你找商品链接”演进到“代客自动锁价、跨店拆单付款与凌晨蹲点抢票”时，**支付与结账协议是决定交易转化率、拒付责任归属（Liability Shift）与资金安全的最后一道闸门**。如果架构师直接把企业信用卡号塞进 Prompt，或者对所有场景一刀切使用同一种虚拟卡，将遭遇三大致命故障：
1. **明文卡号入模与多商户共享令牌串刷（`Raw PAN Exposure & Cross-Seller Token Drain`）**：一旦 16 位 `PAN` 或 `CVV` 进入 LLM 上下文、LangGraph 状态持久化库或日志系统，整个 AI 推理集群即被纳入 `PCI-DSS v4.0.1 CDE` 审计范围；而在多商户拆单购物车中，若生成一张总额 `$500` 的共享令牌发给 3 家卖家，卖家 A 恶意请求 `$500` 即可瞬間抽干卖家 B 和 C 的预算；
2. **凌晨 3 点无人值守交易遭遇 `3DS2 SMS OTP` 死锁（`71% Unattended MIT Abandonment`）**：当用户设定“机票降到 `$450` 以下自动买”或“限量款补货秒拍”后去睡觉，Agent 在凌晨 3 点发起扣款时，若按普通持卡人发起交易（`CIT`）上送，发卡行风控会弹出 `3DS2` 短信验证码，导致 `71%` 的高意向无人值守订单超时流产；
3. **生鲜/物流运费微幅上浮遭定额卡秒拒与僵尸余额占压（`Catch-Weight False Decline & Zombie VCN Float`）**：生鲜超市（`MCC 5411`）称重多出 `+$3.40` 或 B2B 快递（`MCC 4215`）过秤补差 `+$1.80` 时，若虚拟卡锁死 `$0.00` 容差会触发 `ISO 8583 Code 51`（余额不足）拒付；反之若一律多留 `15%` 缓冲金且结算后不主动发 `0420` 冲正，数百万美元授信额度将被永久冻结在已完结订单中。

**架构师五大支付协议选型结论一步到位**：
- **商户已接入 Stripe / Stripe Connect 多卖家平台（极致低延迟 API 级原生拆单）**：首选 **`Stripe Agent Toolkit (Shared Payment Tokens, SPT)`**，支持按 `(seller_account_id, max_amount_cents, expires_at)` 签发 `spt_` 受限单次子令牌；
- **跨收单行（Non-Stripe）开放全网零售电商与全球 OTA 机酒预订**：首选 **`Visa Intelligent Commerce (VIC) + Visa Trusted Agent Protocol (TAP)`**，基于 `VTS` 16位受限网络令牌与 `RFC 9421` 边缘代理签名，原生享有发卡行拒付责任转移（Liability Shift）；
- **高客单价消费品与企业 B2B 商务采购卡网络**：首选 **`Mastercard Agent Pay`**，通过 `MDES` 代理令牌绑定 `DSRP` 动态密码学密文与生物识别 Passkey；
- **跨境独立站（美欧中小卖家）与买家偏好免绑卡钱包 / `Pay in 4` 分期**：首选 **`PayPal Agentic Toolkit (Fastlane / Vault v3)`**，天然隔离银行卡号并继承 PayPal 卖家保护；
- **尚未改造任何 AI 接口的传统长尾网页、电话语音（`IVR`）或传统 ERP 供应商**：首选 **`企业预算单次虚拟卡（JIT VCN：Stripe Issuing / Ramp / Brex / Adyen Issuing）`**，通过 `ISO 8583` 实时授权钩子（`<100ms`）锁死商户 `MID` 与金额上限，并赚取 `1.2%–1.75%` 刷卡回佣。

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（The "Why" & Architecture Redlines）

### Q1：买家在一个对话里同时买了 Nike 跑鞋（`$120`）、索尼耳机（`$280`）和独立站咖啡豆（`$45`），怎么保证模型完全碰不到卡号，且任意一家商户绝对无法多扣一分钱？
- **根因剖析**：将支付凭证当作普通字符串传给大模型 Tool Call，或对多商户整车签发单一总额度令牌。
- **确定性架构红线（`HTTP 403 RAW_PAN_EXPOSURE_OR_UNSCOPED_MULTI_SELLER_TOKEN_VETO`）**：
  1. **零明文 `PAN` 受托控制面下沉（`Zero-PAN Out-of-Band Injection`）**：LLM 推理层只允许持有无敏感信息的 `checkout_session_id` 与 `mandate_id`；真正的 `spt_` 或 `16位网络令牌` 仅在受托网关出口（Egress Enclave）动态注入发往收单行的 HTTPS 请求体，确保 AI 集群保持最轻量的 `PCI-DSS SAQ-A` 合规级别；
  2. **`1店1独立受限子令牌` 与美分守恒锁（`1-Seller-1-Scoped-Child-Token`）**：跨 $N$ 家商户拆单时，控制面必须派生 $N$ 枚相互隔离的子令牌，每枚硬编码绑定唯一 **`Allowed_Seller_MID`**、精确到美分的 **`Max_Capture_Cents`** 与 **`TTL <= 900s`**，且严格满足 $\sum_{i=1}^{N}\text{Child\_Cap}_i \equiv \text{Cart\_Authorized\_Total}$（违反立即返回 `HTTP 403`）。

### Q2：用户在白天设好“降价到 `$400` 自动下单”，智能体在凌晨 3 点抓到好价付款时，怎么合法绕开 `3DS2` 短信验证码弹窗且不丢掉拒付保护？
- **根因剖析**：把凌晨 3 点的后台自动履约错误标记为无上下文的首次持卡人交易（`CIT`），触发发卡行强制交互挑战。
- **确定性架构红线（`HTTP 422 UNLINKED_UNATTENDED_MIT_3DS2_DEADLOCK_BREACH`）**：
  1. **白天授权时强制执行 `W3C FIDO2 SPC` 硬件 Passkey 签署初始 `CIT`（`Customer-Initiated Transaction`）**：当用户设定自动购买任务时，通过手机/电脑指纹签署包含 `(SKU_GTIN, Max_Price, Expiry)` 的加密委托令，向卡组织申请 `0100 Account Verification` 并拿回 **`15位卡网初始交易标识符（Original Network Trace ID / Visa TID）`**；
  2. **凌晨无人值守执行时以 `MIT`（`Merchant/Agent-Initiated Transaction`）挂载 `15位 Trace ID` 链式请款**：凌晨 3 点触发扣款时，报文必须携带 `MIT Indicator (Standing Instruction)` + 初始 `15位 Network Trace ID` + `FIDO2 Cryptogram`。发卡行验明正身后直接免交互放行，并维持 `100%` 欺诈责任转移（缺失初始 `CIT Trace ID` 的后台扣款一律拦截 `HTTP 422`）。

### Q3：生鲜称重商品、酒店押金或 B2B 实重运费在发货时比下单预估贵了 `$3.50`，怎么防止定额令牌拒付，又怎么避免多留的缓冲资金变成“僵尸冻结款”？
- **根因剖析**：一刀切使用 `0%` 容差导致生鲜/物流单频繁因几美元差额拒付；或者放开 `+15%` 缓冲却在请款后忘记释放差额。
- **确定性架构红线（`HTTP 451 MCC_OVER_CAPTURE_DRIFT_OR_UNSWEPT_VCN_FLOAT_BREACH`）**：
  1. **按商户类别码（`MCC`）分级预授权漂移走廊（`MCC-Tiered Drift Corridor`）**：
     - 数字商品/3C 标品（`MCC 5732 / 5817`）：允许上浮 **`0.0%`**（精确到美分锁死）；
     - B2B 货运/快递补差（`MCC 4215`）：允许凭承运商激光体积秤回执上浮 **`<= +2.0%`**；
     - 生鲜果蔬称重/餐饮（`MCC 5411 / 5812`）：允许凭电子秤签封流水上浮 **`<= +15.0%`**；
  2. **清算捕获后 `<5秒` 自动 `ISO 8583 0420` 差额冲正与虚拟卡销卡（`Sub-5s Residual Float Sweep`）**：一旦商户完成最终实扣（如预授 `$115.00`、实扣 `$103.80`），控制面必须在 `<5s` 内发送 `0420 Partial Reversal` 并将单次虚拟卡余额归零回收至母授信池（超走廊或超时未清零拦截 `HTTP 451`）。

---

## 三、🧭 直观可视化图解（Mermaid 选型决策树 + 五轨智能路由控制面架构图 + 跨昼夜 `CIT-to-MIT` 免密授权时序图）

### 3.1 Agent 支付与结账五大协议选型决策树
```mermaid
flowchart TD
    A[商业智能体支付与结账协议选型] --> B{目标商户收单生态与交易特征?}
    B -->|商户位于 Stripe / Stripe Connect 生态<br/>需 API 级毫秒拆单与平台分账| C["Stripe Agent Toolkit (SPT)<br/>(spt_ 受限单次令牌 + 卖家账户强绑定)"]
    B -->|跨 PSP 开放零售与全球机酒 OTA<br/>需卡组级防爬免验证码与拒付包赔| D["Visa Intelligent Commerce (VIC + TAP)<br/>(VTS 受限网络令牌 + RFC 9421 签名 + 责任转移)"]
    B -->|高客单消费品与企业 B2B 采购卡<br/>需硬件 Passkey 与 MDES 动态密文| E["Mastercard Agent Pay<br/>(MDES Agentic Token + DSRP 密码学密文)"]
    B -->|欧美跨境独立站 D2C<br/>买家偏好免输卡钱包与 Pay-in-4 分期| F["PayPal Agentic Toolkit<br/>(Fastlane / Vault 订单级扣款令 + 卖家保护)"]
    B -->|无 AI 接口改造的传统长尾网站/电话 IVR<br/>需兼容一切标准 Visa/MC 收银台并赚回佣| G["企业单次预算虚拟卡 (JIT VCN)<br/>(Stripe Issuing / Ramp / Brex <100ms ISO 8583 锁 MID)"]
```

### 3.2 五轨智能支付路由、`1店1令牌` 隔离与 `MCC` 漂移走廊控制面架构图
```mermaid
flowchart LR
    subgraph Planner["LLM 导购与规划层 (零 PAN 隔离区)"]
        P1["生成结构化拆单提案<br/>(仅含 checkout_hash 与 SKU 明细)"]
    end

    subgraph ControlPlane["确定性受托支付控制面 (Fiduciary Payment Enclave)"]
        G1["Gate 1: 零 PAN 隔离与 1店1子令牌门禁<br/>按 (Seller_MID, Max_Cents, 900s) 拆分 (HTTP 403)"]
        G2["Gate 2: FIDO2 CIT -> 15位 Trace ID MIT 门禁<br/>凌晨 3点自动履约免 3DS2 验证码死锁 (HTTP 422)"]
        G3["Gate 3: MCC 漂移走廊与 <5s 0420 清零门禁<br/>标品 0% / 物流 +2% / 生鲜 +15% + 秒释余额 (HTTP 451)"]
    end

    subgraph FiveRails["五大支付协议智能瀑布路由"]
        R1["Rail 1: Stripe SPT (Stripe 生态首选)"]
        R2["Rail 2/3: Visa VIC / Mastercard Agent Pay"]
        R3["Rail 4: PayPal Agentic Toolkit (跨境钱包)"]
        R4["Rail 5: 单次 JIT VCN (全网长尾兜底 + 1.5% 回佣)"]
    end

    P1 --> G1 --> G2 --> G3
    G3 -->|HTTP 409/200 签发受限凭证| R1 & R2 & R3 & R4
```

### 3.3 白天 `FIDO2 SPC` 预签 `CIT` 与凌晨 3 点 `15位 Trace ID` 免密 `MIT` 履约时序图
```mermaid
sequenceDiagram
    autonumber
    participant U as 买方用户 (FIDO2 Passkey)
    participant CP as 受托支付控制面 (Payment Enclave)
    participant NET as 卡组织网络 (Visa VIC / MC MDES / Stripe)
    participant M as 目标商户收银台 (Merchant PSP)

    U->>CP: 1. 白天 14:00 设定：“索尼耳机 <=$275 自动买”并按指纹完成 W3C FIDO2 SPC 签名
    CP->>NET: 2. 发起 CIT 账户核验并注册意图令 -> 获取 15位初始 Network Trace ID (TID_998123456789012)
    Note over CP,M: 凌晨 03:15 Microsoft Web IQ 监测到目标耳机现货降至 $269.00
    CP->>CP: 3. 核验 checkout_hash 一致 + 签发绑定 Seller_MID 限额 $269.00 (MCC 5732 0% 漂移) 子令牌
    CP->>M: 4. 注入受限令牌 + MIT Standing-Instruction 标志 + 初始 15位 TID_998123456789012
    M->>NET: 5. 收单行上送授权请求 (含 15位 CIT Trace ID 与 DSRP/VTS 密文)
    NET-->>M: 6. 发卡行识别合法 CIT-to-MIT 链 -> 免弹 3DS2 短信 OTP 秒级批准 (00 Approved + 责任转移)
    M-->>CP: 7. 实扣完成，<5s 内触发 ISO 8583 0420 释放任何残留预授敞口 (HTTP 409)
```

---

## 四、📊 五大智能体支付与结账协议横向选型决策矩阵

| 选型评估维度 | `Stripe Agent Toolkit (SPT)` | `Visa Intelligent Commerce (VIC)` | `Mastercard Agent Pay` | `PayPal Agentic Toolkit` | `企业单次虚拟卡 (JIT VCN)` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **核心技术载体** | `spt_` 受限共享支付令牌（绑定目标 Stripe Account ID） | `VTS` 16位受限代理网络令牌 + `RFC 9421 Visa TAP` 签名 | `MDES` 智能体令牌 + `DSRP` 密码学密文 + Passkey | PayPal Vault / Fastlane 订单级受限授权令 | 标准 16位临时虚拟卡号 + `<100ms ISO 8583` 实时风控钩子 |
| **商户端改造要求** | 低（已用 Stripe PaymentIntents 的商户几乎零改造） | 低–中（支持标准 EMVCo 网络令牌与 `RFC 9421` 边缘验签） | 低–中（支持 Mastercard MDES 网络令牌与 DSRP） | 低（已集成 PayPal Checkout 的商户原生支持） | **零改造**（只要商户能刷普通 Visa/MC 卡即可 100% 兼容） |
| **多商户 `1店1令牌` 与限额粒度** | **极强**（API 原生锁定 `seller_account`、`max_amount`、`expires_at`） | **极强**（卡网层锁定指定 `Merchant ID` 与单次金额上限） | **极强**（卡网层锁定商户范围、品类 `MCC` 与有效期） | 强（按 `Order_ID / Merchant_ID` 隔离扣款上限） | **极强**（首刷 `<100ms` 自动钉死 `Acquirer_MID` 与精确美分上限） |
| **拒付欺诈责任转移（Liability Shift）** | 依赖底层 `3DS2 / FIDO2 SPC` 或 Stripe Radar 包赔 | **原生支持**（通过 Visa Passkey + `CIT-to-MIT` 令牌链转移给发卡行） | **原生支持**（通过 Mastercard Biometric Passkey 转移给发卡行） | 适用 PayPal Seller / Buyer Protection 规则 | 无自动转移，但可通过单次精确定额 + 即时销卡将盗刷面降至 `0` |
| **官方/市场费率（`official_list_price`）** | 标准收单费 `2.9% + $0.30`（无额外 SPT 令牌费） | 标准卡网清算费 + 令牌服务费 | 标准卡网清算费 + MDES 服务费 | `3.49% + $0.49`（含钱包与分期生态） | 买方免收单费，且**反赚 `1.20%–1.75%` 发卡行交换费回佣** |

---

## 五、🧪 五轨支付智能路由与 `CIT-to-MIT` 测算（7-Card 报告摘要）

> **数据来源声明（Provenance Metadata）**：以下测算基于 `lab/webiq_commerce_demo.py` 中的确定性仿真函数 `evaluate_agent_payment_five_rails_r490_policy`（对应季度多商户共享令牌串刷、凌晨 3 点 `MIT` 触发 `3DS2` 死锁流单、生鲜称重误拒与虚拟卡僵尸余额占压风险池 `$520,000/季度`，`provenance: "synthetic"`, `independently_reproduced: false`；各通道费率标注为 `official_list_price`）。

| 卡片编号 | 7-Card 报告模块 | 关键量化发现与确定性门禁动作 |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | 在季度多店串刷、凌晨 `3DS2` 死锁与生鲜误拒/资金占压风险池 `$520,000` 场景下，启用 `1店1受限子令牌` + `FIDO2 CIT-to-MIT` + `MCC` 漂移走廊与 `<5s 0420` 冲正后，净损耗降至 `$296,400`，**单季净省 `$223,600`（`-43.0%`）**。 |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | 拦截向 LLM 暴露明文 `PAN` 或跨 3 店共用单一令牌的请求（`HTTP 403`），阻断缺失初始 `15位 CIT Trace ID` 的凌晨 `MIT` 盲刷（`HTTP 422`）及超 `MCC` 漂移走廊扣款（`HTTP 451`）。 |
| **Card 3** | `3/7 · WHAT I TESTED` | 验证 5 类确定性决策路径：`HTTP 200`（传统单轨基线）、`HTTP 403`（明文 `PAN` 暴露或跨多商户共用未隔离令牌否决）、`HTTP 422`（凌晨无人值守 `MIT` 未绑定初始 `FIDO2 CIT 15位 Trace ID` 触发 `3DS2` 死锁拦截）、`HTTP 451`（突破 `MCC` 实扣漂移走廊或实扣后 `>5s` 未发 `0420` 释放虚拟卡冻结款拦截）、`HTTP 409`（五轨智能路由与 `<5s` 冲正确认）。 |
| **Card 4** | `4/7 · UNDER THE HOOD` | 展示 `AgentPaymentFiveRailsR490PolicyInput` 数据契约与五轨瀑布路由算法。 |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | 在 100 组跨标品（`0%`）、物流（`+2%`）与生鲜（`+15%`）拆单测试中，子令牌美分守恒率与 `CIT-to-MIT` 免密通过率均达 `100.0%`。 |
| **Card 6** | `6/7 · LATENCY` | 边缘受托网关子令牌派生、`15位 Trace ID` 注入与 `<100ms ISO 8583` 校验 P95 `< 1.1ms`。 |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**：所有具备代客下单、自动补货、跨店比价与 B2B 尾采付款能力的交易型 Agent；**Not for**：仅提供只读商品链接跳转、完全不触碰结账流的纯资讯导购页。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist

- [ ] **物理隔离明文 `PAN` 并强制跨商户 `1店1受限子令牌`（`1-Seller-1-Scoped-Child-Token`）**：大模型上下文 100% 禁触碰卡号；每家商户独立签发绑定 `(Seller_MID, Max_Cents, <=900s TTL)` 的子令牌（防 `HTTP 403`）。
- [ ] **打通白天 `W3C FIDO2 SPC CIT` 与凌晨无人值守 `15位 Network Trace ID MIT` 证据链**：后台自动下单必须挂载初始持卡人硬件签名产生的 `15位 Trace ID`，消灭凌晨 `3DS2 SMS OTP` 死锁并保留拒付责任转移（防 `HTTP 422`）。
- [ ] **实施 `MCC` 分级漂移走廊（`0% / +2% / +15%`）与实扣后 `<5s ISO 8583 0420` 余额秒级清零**：兼顾生鲜称重免误拒与企业虚拟卡授信池零僵尸占压（防 `HTTP 451`）。
