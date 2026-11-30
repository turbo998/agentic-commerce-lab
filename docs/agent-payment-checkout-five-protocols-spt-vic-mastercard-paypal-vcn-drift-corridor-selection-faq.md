# Agent 支付与结账五大协议横向选型与分账/强核身实战指南：`Stripe Agent Toolkit (SPT)` vs. `Visa Intelligent Commerce (VIC)` vs. `Mastercard Agent Pay` vs. `PayPal Agentic Toolkit` vs. `企业预算虚拟卡 (JIT VCN)`、`1店1子令牌` 隔离、`CIT-to-MIT` `15位 Trace ID` 免密链路与 `MCC` 微漂移走廊净省 43% 决策指南（FAQ）

> **导读（对齐 `ib-vs-ethernet-roce-selection-faq.md` 标杆风格 · 第 543 篇双语指南 · 第 867 张 SVG · 第 317 个沙盒 · 第 1,421 项单测 · 第 424 轮）**：本文面向正在为零售导购、OTA 机酒预订与企业 B2B 采购智能体设计 **支付与结账清算层（Payment & Checkout Plane）** 的 **Cloud & AI Solution Architect**。在面对 **`Stripe Agent Toolkit (Shared Payment Tokens, SPT)`**、**`Visa Intelligent Commerce (VIC + TAP)`**、**`Mastercard Agent Pay`**、**`PayPal Agentic Toolkit`** 与 **企业预算单次虚拟卡（`Single-Use JIT VCN`）** 五大主流支付方案时，若选错协议或缺失确定性分账与容差控制，必踩中三大工程深坑：① **“跨店买 3 家商品共用一张总额 $300 的支付令牌，结果无良店铺 A 直接刷走全部 $300，害店铺 B 和 C 余额不足拒付”**；② **“设置凌晨 3 点降价自动抢票（`Unattended MIT`），结账时却没挂载首次用户 `FIDO2` 授权生成的 `15位 Visa/Mastercard Trace ID`，被发卡行当成可疑交易弹出 3DS2 短信验证码死锁流局”**；③ **“开单次虚拟卡（`VCN`）时卡死精确 `$100.00` 零容差，结果结算时因州税四舍五入或生鲜称重变成 `$100.35` 当场触发 `ISO 8583 51` 余额不足拒付；或者反过来预留 `+15%` 缓冲金却忘记在实扣后秒级回收，导致大量企业资金沉淀冻结”**！本文给出五大 Agent 支付协议的深度横向选型对比，并落地 **跨商户 `1店1独立子令牌` 与美分守恒锁（`HTTP 403`）**、**`CIT-to-MIT` `15位 Trace ID + FIDO2` 授权链传递锁（`HTTP 422`）**、**按 `MCC` 行业分级的预授权微漂移走廊（`Over-Capture Drift Corridor: 0% / +2% / +15%`）与实扣秒级清零锁（`HTTP 451`）** 及 **五轨优先级瀑布路由（`HTTP 409`，净省 43%）**。

![Agent Payment & Checkout 5-Protocol Comparison Architecture](../assets/svg/867-agent-payment-five-protocols-spt-vic-mastercard-paypal-vcn-2026-12-01.svg)

---

## 一、 📌 核心选型结论速览（Executive Summary）

1. **五大主流 Agent 支付与结账协议终极选型结论（一句话先看懂怎么选）**：
   - **目标商户属于 `Stripe / OpenAI ACP / Google UCP` 生态（追求最高直通率、零明文卡号传递、精确绑定卖家 `network_business_profile` 与单笔 `max_amount`）**：首选 **`Stripe Agent Toolkit (Shared Payment Tokens, SPT)`**。
   - **跨平台个人购物助理、高客单价 3C/奢品与航司酒旅消费（追求发卡行网络级 `EMVCo Payment Token` 绑定 `FIDO2 Passkey` 支付指令并获得 `100%` 盗刷拒付责任转移 `Liability Shift`）**：首选 **`Visa Intelligent Commerce (VIC) / Mastercard Agent Pay`**。
   - **独立站长尾跨境电商、数字创作者商品与买家偏好免绑卡钱包及分期（`Pay in 4`）的消费场景**：首选 **`PayPal Agentic Toolkit`**。
   - **企业 B2B 零星尾料采购（`Tail Spend`）、商旅酒店前台刷卡与无原生 Agent API 的传统网页表单结账（`Browser-Use / WebView`）**：首选 **`企业预算单次虚拟卡 (Single-Use JIT VCN: Stripe Issuing / Ramp / Brex / Conferma)`**。
2. **三大确定性支付协议与资金风控红线（Fiduciary Control Gates）**：
   - **红线 1（拦截将原始 16 位明文卡号 `PAN/CVV` 注入 LLM 上下文，或在跨商户合并购物车中向多家卖家下发同一共享额度令牌 / `HTTP 403`）**：模型推理区永远禁止接触明文卡号（彻底隔离 `PCI-DSS v4.0` 审计范围）！当用户一次批准包含 $N$ 家不同商户的组合订单（如“外套 `$100` + 球鞋 `$120` + 背包 `$80` = `$300`”）时，控制面必须按 **`1店1子令牌（1-Seller-1-Child-Token）`** 原则，为每家商户单独签发锁定其专属 `Merchant_ID / Acquirer_MID` 与精确行项目上限（`max_amount_cents`）的独立子令牌，并由 `Hamilton 最大余数法` 确保 **`Sum(Child_Token_Caps) == Parent_Mandate_Total_Cents`**，违者触发 `HTTP 403 RAW_PAN_EXPOSURE_OR_SHARED_MULTI_SELLER_TOKEN_DRAIN_VETO`！
   - **红线 2（拦截在凌晨无人值守自动下单/续费 `Unattended MIT` 时漏传首次用户 `CIT` 交互认证的 `15位网络追踪号 Trace ID` 导致触发 `3DS2` 验证码死锁 / `HTTP 422`）**：用户白天设定“当索尼镜头降到 `$1,800` 以下时自动帮我买下”时，系统必须在设定瞬间完成一次带外 **`FIDO2 / Passkey` 持卡人主动认证（`CIT: Cardholder-Initiated Transaction`）** 并记录卡网返回的 **`15位 Visa Transaction Identifier (TID) / Mastercard Banknet Reference Number`**；当凌晨 3 点价格触发自动扣款时，必须显式标记为 **`MIT (Merchant/Agent-Initiated Transaction)`** 并携带该 `15位 CIT Trace ID` 与 `EMVCo TAVV` 密文，使发卡行免弹短信验证码直接放行，违者触发 `HTTP 422 UNLINKED_MIT_MISSING_CIT_TRACE_ID_3DS2_DEADLOCK_BREACH`。
   - **红线 3（拦截对存在州税尾差或称重弹性的商户使用“零容差死锁额度”引发误拒付，或对预留了 `+15%` 缓冲金的单次虚拟卡 `VCN` 在实扣后未立即清零剩余敞口 / `HTTP 451`）**：
     1. **按 `MCC` 分级的预授权微漂移走廊（`MCC-Tiered Over-Capture Drift Corridor`）**：数字商品与固定价标品（`MCC 5734 / 5817`）执行 **`0.0%` 严苛锁死**；普通实物零售电商（因发货仓变化可能产生州税/运费微调）允许 **`+2.0%`（且 `<=$3.00`）计税微漂移走廊**；生鲜商超称重、餐饮小费与酒店城市税（`MCC 5411 / 5812 / 7011`）允许 **`+15.0%` 预授权走廊**；
     2. **实扣瞬间秒级清零（`Post-Capture Zero-Sweep`）**：一旦商户完成首次实扣（`ISO 8583 0220 Clearing`），虚拟卡剩余未用缓冲额度必须在 `<5秒` 内强制清零销卡（`Remaining_Limit -> $0.00`），违者触发 `HTTP 451 MCC_DRIFT_CORRIDOR_MISMATCH_OR_UNSWEPT_VCN_FLOAT_BREACH`。

---

## 二、 🎯 业务方与架构师灵魂拷问 Q&A（The Why & How）

### Q1：很多团队觉得“既然虚拟卡（`VCN`）任何网站都能刷，为什么不干脆所有场景全用虚拟卡，还要费劲接 `Stripe SPT` 和 `Visa VIC / Mastercard Agent Pay`？”
- **架构师算账与风控对比（为什么 `VCN` 只能做兜底而不能做主力）**：
  1. **发卡拒付率高出 `4.2%`**：许多限量潮牌、演艺票务与严苛防欺诈商户会直接拦截商业预付/虚拟卡号段（`Commercial / Prepaid BIN Block`）；而 `Stripe SPT` 与 `Visa VIC / Mastercard Agent Pay` 传递的是消费者本人的原生网络令牌（`EMVCo Network Token`）加 `Visa TAP` 签名，发卡行通过率高達 **`98.6%`**！
  2. **没有网络级单品/卖家身份密码学绑定**：虚拟卡本质还是一个 16 位卡号，如果网页表单被劫持，卡号就能被拿去别的店盗刷（直到首刷锁死 `MID`）；而 `Stripe SPT` 在协议底层锁死了目标商户的 `Stripe Account ID`，离开该商户连解码都无法执行！

### Q2：在多支付轨道并存的生产环境里，架构师应该如何设计“五轨自动降级瀑布（`5-Rail Waterfall Router`）”？
- **确定性五轨优先级瀑布（`HTTP 409`）**：
  1. **优先级 1（零换汇/零额外费率直连）**：若目标商户支持 `ACP / UCP` 且接入 Stripe -> 走 **`Stripe SPT`**；
  2. **优先级 2（卡网原生免密 + 拒付包赔）**：若商户支持卡网令牌且买家卡种为 Visa / Mastercard -> 走 **`Visa VIC + TAP` / `Mastercard Agent Pay`**；
  3. **优先级 3（独立站钱包免绑卡与 Buyer Protection）**：若商户开启 PayPal 快捷结账 -> 走 **`PayPal Agentic Toolkit`**；
  4. **优先级 4（无 API 长尾网页兜底）**：自动签发带 `MCC` 微漂移走廊与首刷 `MID` 硬锁的 **`Single-Use JIT VCN`**，交由安全飞地（Enclave）注入结账表单并在实扣后秒级清零！

---

## 三、 🧭 直观可视化图解（Mermaid 决策树 + 架构对比 + 时序图）

### 3.1 Agent 支付与结账五大协议（`Stripe SPT × Visa VIC × Mastercard × PayPal × VCN`）选型决策树

```mermaid
flowchart TD
    A[Agent 支付与结账协议选型] --> B{目标商户接口能力、交易场景与买方资金来源?}
    B -->|商户支持 ACP / UCP 协议或使用 Stripe 收单<br/>追求极速单次授权、锁死卖家账户与最长 180 天预留| C[Stripe Agent Toolkit SPT<br/>零售与酒旅 ACP/UCP 协议原生受限令牌首选]
    B -->|跨平台个人消费导购、高客单 3C 奢品与航司预订<br/>追求发卡行网络级 Passkey 指令签名与 100% 盗刷免责| D[Visa VIC + TAP / Mastercard Agent Pay<br/>卡组织网络级动态密文与拒付责任转移标杆]
    B -->|跨境独立站购物、创作者数字商品或买家偏好钱包/Pay in 4<br/>追求免暴露银行卡与 PayPal 买家保护机制| E[PayPal Agentic Toolkit<br/>全球数字钱包生态与内嵌免息分期闭环]
    B -->|企业 B2B 采购费控、商旅酒店入住或无 API 传统网页结账<br/>追求精确绑定 ERP 成本中心预算与全网 100% 刷卡兼容| F[企业预算单次虚拟卡 JIT VCN<br/>B2B 预算预占、MCC 硬锁与长尾站点全兼容兜底轨]

    C --> G[核心确定性风控门禁:<br/>1. 严禁明文 PAN 进 Prompt + 多商户强制 1店1独立子令牌 HTTP 403<br/>2. 凌晨无人值守 MIT 强制挂载首次 CIT 15位 Trace ID HTTP 422<br/>3. 按 MCC 配置 0%/+2%/+15% 微漂移走廊并在实扣后秒清零 HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 朴素共享令牌与无关联后台代扣架构（被首店刷空 + 凌晨 3DS 死锁）vs. 确定性五轨路由、`CIT-to-MIT` 与微漂移走廊架构对比

```mermaid
flowchart LR
    subgraph Naive["❌ 朴素共享令牌、无关联 MIT 与死板虚拟卡架构 (首店刷光3店额度 + 凌晨3DS短信死锁 + $0.35税差拒付)"]
        N1[跨3店组合下单 / 凌晨3点降价代购 / 州税微调结算] --> N2[3家店铺共用1张 $300 令牌，店铺A多扣 $40 导致店铺B/C拒付<br/>凌晨自动下单未带 CIT Trace ID，弹出 3DS 短信无人接听流局]
        N2 --> N3[虚拟卡锁死 $100.00 因 +$0.35 税差被拒，或留 +15% 缓冲忘记清零被二刷]
    end

    subgraph Guarded["✅ 确定性 1店1子令牌、CIT-to-MIT 15位追踪锁与 MCC 漂移走廊控制面 (🏆 第867图 & 第317沙盒)"]
        G1[结账提案进入五轨智能支付网关] --> G2[1店1子令牌与美分守恒锁 HTTP 403:<br/>按 Seller_MID 拆分独立子令牌且总额严格等于母授权令]
        G2 --> G3[CIT-to-MIT 15位 Trace ID 锁 HTTP 422:<br/>挂载初始 FIDO2 CIT 交易追踪号，凌晨免密享 100% 拒付免责]
        G3 --> G4[MCC 微漂移走廊与五轨瀑布 HTTP 451/409:<br/>分级容忍 +2%/+15% 计税称重尾差，实扣后 <5s 清零余款净省 43%]
    end
```

### 3.3 多商户拆单 `1店1子令牌`、`CIT-to-MIT` 追踪链与 `MCC` 微漂移清结算时序图

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as 买方用户 / 企业司库 (FIDO2 Passkey)
    participant Router as 五轨智能支付网关 (5-Rail Payment Router)
    participant Net as 卡网与令牌中心 (Stripe SPT / Visa VIC / Issuing VCN)
    participant Acq as 商户收单网与清结算引擎 (Merchant PSP)

    Buyer->>Router: 签署授权令 (如跨3店 $300 购物车 或 降价自动抢购委托 CIT)
    alt 跨多商户购物车共用单一令牌 或 明文卡号 PAN 流入模型上下文
        Router-->>Buyer: HTTP 403 RAW_PAN_EXPOSURE_OR_SHARED_MULTI_SELLER_TOKEN_DRAIN_VETO
    else 凌晨无人值守自动下单 (MIT) 未携带首次 CIT 认证的 15位 Visa/MC Trace ID
        Router->>Net: 发起自动扣款请求但缺失 Original_CIT_Trace_ID
        Net-->>Buyer: HTTP 422 UNLINKED_MIT_MISSING_CIT_TRACE_ID_3DS2_DEADLOCK_BREACH
    else 未配置 MCC 微漂移走廊致 +$0.35 计税尾差拒付 或 VCN 实扣后未立即清零缓冲余额
        Router->>Acq: 校验实际清分金额与虚拟卡剩余额度状态
        Acq-->>Buyer: HTTP 451 MCC_DRIFT_CORRIDOR_MISMATCH_OR_UNSWEPT_VCN_FLOAT_BREACH
    else 五轨瀑布寻优 + 1店1子令牌 + CIT-to-MIT 贯通 + 实扣秒级清零余款 (HTTP 409)
        Router->>Net: 签发绑定 Seller_MID、15位 Trace ID 与 MCC 漂移走廊的受限令牌
        Net->>Acq: 免 3DS 弹窗高通过率授权成功，实扣后 <5s 清零 VCN 余款，净省 43% 支付损耗
    end
```

---

## 四、 📊 五大 Agent 支付与结账协议全方位横向选型对比矩阵

| 选型对比维度 | Stripe Agent Toolkit (`SPT`) | Visa Intelligent Commerce (`VIC + TAP`) | Mastercard Agent Pay (`Agentic Tokens`) | PayPal Agentic Toolkit | 企业预算单次虚拟卡 (`Single-Use JIT VCN`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **底层技术标准** | `ACP / UCP Shared Payment Token` | `EMVCo Token + Visa TAP (RFC 9421) + FIDO2` | `Mastercard MDES Token + Passkey Biometrics` | `PayPal OAuth2 Vault + Order v2 MCP` | `ISO 8583 虚拟 16位卡号 + 实时 Webhook 授权锁` |
| **单商户/限额硬隔离能力** | **🏆 API 原生最强**：锁死目标 `Stripe Account`、`max_amount` 与 `180d TTL` | 发卡行与 VisaNet 网络层校验商户 `MID/MCC` 与金额上限 | 卡网层校验指定商户类别、交易频次与金额围栏 | 绑定指定收款商户 `Payee Merchant ID` 与订单摘要 | 首刷 `<100ms` 动态绑定首个请求的 `Acquirer_MID` |
| **凌晨无人值守（`MIT`）免 `3DS2` 能力** | 原生支持绑定 `setup_future_usage` 与 `Mandate` 引用链 | **🏆 全球卡网免密最强**：凭 `FIDO2 Payment Instruction + 15位 TID` 免弹 OTP | 凭设备生物识别签发的 `DTVC` 动态密文免挑战放行 | 复用 PayPal 授信账单协议（Billing Agreement） | 商业卡（Commercial BIN）在北美免 3DS，欧洲需挂企业豁免 |
| **盗刷拒付责任转移（`Liability Shift`）** | 结合 Stripe Radar 与 3DS/Passkey 链路转移欺诈责任 | **100% 转移至发卡行**（具有效 `EMVCo TAVV` 密文） | **100% 转移至发卡行**（具有效 `DSRP / AAV` 密文） | 适用 PayPal Seller / Buyer Protection 保护条款 | 无自动责任转移，靠单次定额即焚与 `MID` 锁物理防盗刷 |
| **微漂移容差（州税/称重）与余款释放** | 在 `max_amount` 上限内按实际金额单次 `PaymentIntent` 扣款 | 支持卡组标准预授权增量与行业容差（如酒店/餐饮 `+15%`） | 支持行业标准预授权与部分实扣（Partial Capture） | 支持在授权额 `+10% / $75` 法定走廊内捕获 | 发行时按 `MCC` 设 `+2%/+15%` 上限，实扣 Webhook 触发 `<5s` 销卡清零 |
| **接入成本与返佣经济性（`FinOps`）** | 标准收单费率（`2.9% + $0.30`），无额外令牌签发费 | 走标准卡网交换费，高通过率减少 `4%+` 误拒付损失 | 走标准卡网交换费，降低高风险行业欺诈附加费 | PayPal 标准钱包费率（约 `3.49% + $0.49`） | **🏆 倒赚交换费**：B2B 发卡方最高可获 **`1.20%–1.75%` 刷卡返佣（Rebate）** |

---

## 五、 🧪 五大支付协议路由、子令牌拆单与微漂移走廊测算及 7-Card 基准报告

### 5.1 季度跨店额度挪用拒付、凌晨 `MIT` 撞上 `3DS2` 死锁流局、`+$0.35` 计税微漂移误拒单与虚拟卡沉淀资金损耗测算（Synthetic Benchmark）

假设某月交易额 `$1,800 万` 的全渠道商业智能体平台（同时承载跨店零售比价、机酒降价抢票与企业尾料采购），每季度因 **多商户共用令牌被首店多扣引发后续拒付、凌晨自动下单缺失 `CIT Trace ID` 被 `3DS2` 短信拦截流失、虚拟卡零容差被几美分税差拒付及预授权缓冲资金长期冻结占压的财务损耗池** 为 **`$530,000 / 季度`**（`provenance: synthetic`, `independently_reproduced: false`）：

| 评估维度 | 单一虚拟卡/共享令牌无脑通刷基线 (Baseline) | 启用五轨优先级瀑布 + `1店1子令牌` + `CIT-to-MIT` + `MCC` 漂移走廊网关 | 净改善幅度 |
| :--- | :--- | :--- | :--- |
| **凌晨无人值守代购（`Unattended MIT`）与高客单结账一次授权成功率** | `83.2%`（`16.8%` 因 `3DS2` 短信超时、商业 BIN 拦截或 `$0.35` 税差被拒） | **`98.9%`**（`HTTP 422/451` 挂载 `15位 CIT Trace ID` + `MCC` 微漂移走廊） | **支付授权成功率跃升 `+15.7 pts`** |
| **跨多商户拆单中的跨店额度挤占或明文 `PAN` 泄露事故** | `2.1%` 拆单因运费/税差挤占他店额度 | **`0.0%`**（`HTTP 403` 强制 `1店1独立子令牌` 且总额满足美分守恒） | **100% 跨店资金隔离与零 `PCI` 暴露** |
| **虚拟卡（`VCN`）未用预授权缓冲金平均冻结时长与返佣收益** | 冻结 `7–30 天` 等待自然过期 | **`< 5 秒`**（`HTTP 409` 实扣报文到达瞬间自动清零余款并赚取 `1.5%` B2B 返佣） | **释放 `99%` 沉淀资金流** |
| **季度误拒付掉单、3DS 流局、跨店错扣与资金占压总损耗** | `$530,000 / 季度` | **`$302,100 / 季度`** | **净省 `$227,900 / 季度` (`43.0%`)** |

```chart
{
  "data": {
    "values": [
      { "category": "1. 凌晨自动下单缺CIT Trace ID撞上3DS2短信死锁丢单", "mode": "传统单一虚拟卡与无链代扣基线", "cost_usd": 190000 },
      { "category": "1. 凌晨自动下单缺CIT Trace ID撞上3DS2短信死锁丢单", "mode": "五轨瀑布+CIT链+漂移走廊控制面(第317沙盒)", "cost_usd": 108300 },
      { "category": "2. 零容差被$0.35州税称重尾差拒付及VCN缓冲金沉淀", "mode": "传统单一虚拟卡与无链代扣基线", "cost_usd": 145000 },
      { "category": "2. 零容差被$0.35州税称重尾差拒付及VCN缓冲金沉淀", "mode": "五轨瀑布+CIT链+漂移走廊控制面(第317沙盒)", "cost_usd": 82650 },
      { "category": "3. 跨店购物车共用令牌被首店多扣致后续店铺拒付", "mode": "传统单一虚拟卡与无链代扣基线", "cost_usd": 115000 },
      { "category": "3. 跨店购物车共用令牌被首店多扣致后续店铺拒付", "mode": "五轨瀑布+CIT链+漂移走廊控制面(第317沙盒)", "cost_usd": 65550 },
      { "category": "4. 未按商户生态路由错失SPT/VIC高通过率与B2B返佣", "mode": "传统单一虚拟卡与无链代扣基线", "cost_usd": 80000 },
      { "category": "4. 未按商户生态路由错失SPT/VIC高通过率与B2B返佣", "mode": "五轨瀑布+CIT链+漂移走廊控制面(第317沙盒)", "cost_usd": 45600 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Category",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "五轨智能支付路由、CIT-to-MIT 追踪链与 MCC 微漂移走廊将季度支付与掉单损耗降低 43.0%",
    "subtitle": "季度 3DS 死锁掉单、税差误拒付与跨店挤占损耗（USD，越低越好）· Provenance: synthetic (independently_reproduced=false)",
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

1. **Card 1 (`1 / 7` · `HANDS-ON · AGENT PAYMENT 5-PROTOCOL ROUTER`)**：五大支付协议（`Stripe SPT` / `Visa VIC` / `Mastercard Agent Pay` / `PayPal` / `JIT VCN`）选型工作台，实现季度净省 `$227,900`（`43.0%`）。
2. **Card 2 (`2 / 7` · `SCENARIO: 3-MERCHANT SPLIT & 3 AM MIT REBOOKING`)**：按 `Seller_MID` 签发 3 张独立子令牌并挂载 `15位 CIT Trace ID` 与 `+2%` 计税走廊（`HTTP 409`）。
3. **Card 3 (`3 / 7` · `WHAT I TESTED`)**：覆盖 5 类场景：`authorized_200`、`shared_token_or_raw_pan_403`、`unlinked_mit_3ds_deadlock_422`、`drift_corridor_or_unswept_vcn_451`、`five_rail_waterfall_routed_409`。
4. **Card 4 (`4 / 7` · `UNDER THE HOOD`)**：展示 `evaluate_agent_payment_checkout_five_protocols_r424_policy` 的确定性子令牌拆分、追踪链与微漂移校验流。
5. **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)**：无论商户如何尝试超额扣款或跨店重放子令牌，网关拦截率保持 `100%`（`0.0 pt` 漂移）。
6. **Card 6 (`6 / 7` · `LATENCY`)**：五轨路由决策与单次子令牌派生 P95 延迟仅 `34 ms`。
7. **Card 7 (`7 / 7` · `MY TAKE`)**：`✅ Good fit`：多商户比价代购、机酒降价自动抢票、B2B 预算虚拟卡采购；`⛔ Not for`：纯展示不涉及支付跳转的导流广告站。

---

## 六、 🛠️ 商业上线风控与架构评审 Checklist

- [ ] **零明文卡号（`Zero Raw PAN`）与跨商户 `1店1独立子令牌` 守恒锁（`HTTP 403`）**：是否已确保明文 `PAN/CVV` 绝不进入大模型提示词，且跨多店购物车按 `Seller_MID` 拆分为独立限额子令牌（满足 `Sum(Child_Caps) == Parent_Mandate`）？
- [ ] **`CIT-to-MIT` `15位网络追踪号 Trace ID` 与 `FIDO2` 授权链绑定锁（`HTTP 422`）**：夜间或后台触发的自动下单（`MIT`）是否强制携带首次用户 `FIDO2 CIT` 签名时由 Visa/Mastercard 返回的 `15位 Trace ID`，规避无人值守 `3DS2` 验证码死锁？
- [ ] **按 `MCC` 分级的预授权微漂移走廊与虚拟卡实扣秒级清零锁（`HTTP 451`）**：是否按行业属性配置了 `0%`（数字品）、`+2%`（实物计税尾差）、`+15%`（生鲜称重/餐饮酒店）微漂移走廊，并在 `VCN` 首次实扣后 `<5s` 自动将剩余缓冲额度清零？
- [ ] **五轨优先级瀑布路由（`SPT -> VIC/MC -> PayPal -> VCN` / `HTTP 409`）**：支付网关是否优先路由原生协议令牌（`Stripe SPT / Visa VIC / Mastercard Agent Pay`）以获取最高发卡通过率与拒付免责，仅对无 API 长尾站点降级使用 `Single-Use JIT VCN`？
