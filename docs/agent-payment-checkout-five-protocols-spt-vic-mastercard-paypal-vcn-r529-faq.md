# 💳 Agent 支付与结账五大协议横向选型与分账/强核身实战指南：`Stripe Agent Toolkit (SPT)` vs. `Visa Intelligent Commerce (VIC)` vs. `Mastercard Agent Pay` vs. `PayPal Agentic Toolkit` vs. `企业预算单次虚拟卡 (JIT VCN)` 架构对比（Round 529 · 第 648 篇双语指南）

> **文档元数据（Document Metadata）**
> - **面向读者**：为多商户零售平台、OTA 差旅自动订票、企业 B2B 采购寻源与跨生态商业 Agent 设计受托支付控制面的 **Cloud & AI Solution Architect**
> - **核心场景**：跨 3 家店铺的组合穿搭/办公采购总价 `$500`，若将整张主卡或共享令牌直接交给 3 家商户，商户 A 多刷 `$80` 就会导致商户 B/C 因余额不足连环拒付；用户设定“当机票/显卡降到 `$650` 以下自动抢购”，凌晨 3 点价格触发时，Agent 发起扣款却被发卡行弹出 `3DS2` 手机短信验证码（`SMS OTP`）卡死，导致 `71%` 无人值守订单超时流产；以及按预估金额开出的企业虚拟卡（`JIT VCN`）在实扣后未立即冲正清零剩余额度，导致企业授信池长期被幽灵冻结款占满
> - **里程碑标记**：**第 529 轮夜间研究（Round 529 · #648 · SVG #972 · Sandbox #422 · Test #1,526 · Pillar 2 #76）**
> - **双语版本**：[**中文 (当前)**](agent-payment-checkout-five-protocols-spt-vic-mastercard-paypal-vcn-r529-faq.md) | [**English (`agent-payment-checkout-five-protocols-spt-vic-mastercard-paypal-vcn-r529-faq.en.md`)**](agent-payment-checkout-five-protocols-spt-vic-mastercard-paypal-vcn-r529-faq.en.md)

![Agent 支付与结账五大协议横向选型对比架构图](../assets/svg/972-agent-payment-checkout-five-protocols-spt-vic-mc-paypal-vcn-r529-2026-12-06.svg)

---

## 一、📌 核心选型结论速览（Executive Summary）

当 AI 智能体从“给用户发购买链接”进化为“代用户完成跨店结账与夜间降价自动扣款”时，传统收银台（需要人类实时看屏幕输卡号、收短信验证码）彻底失效。架构师必须在 `Stripe SPT`、`Visa VIC`、`Mastercard Agent Pay`、`PayPal Agentic Toolkit` 与 `企业预算单次虚拟卡（JIT VCN）` 五大轨道之上，建立三道确定性受托支付防线：
1. **零明文卡号（`Zero-PAN Enclave`）与跨商户“一店一独立受限子令牌（`1-Seller-1-Scoped-Sub-Token`）”物理隔离**：严禁任何 16 位明文卡号（`PAN`）或 `CVV` 进入大模型提示词、日志或工具参数（免除 AI 集群 `PCI-DSS v4.0.1 CDE` 审计）；面对多商户购物车，支付控制面必须按 **`(Seller_MID, Max_Amount_Cents, Currency, TTL <= 900s, Cart_SHA256)`** 为每家店铺派生一张独立受限子令牌，并强制校验 `sum(Child_Max_Cents) == Approved_Cart_Total_Cents`（彻底杜绝 A 店多刷挤兑 B 店额度，违者拦截 `HTTP 403`）；
2. **白天 `W3C FIDO2 SPC` 硬件签名建立首笔 `CIT` + 凌晨挂载 `15位网络追踪号（Trace ID）` 免密执行 `MIT`**：为了消灭凌晨 3 点无人值守抢购被 `3DS2` 短信验证码卡死的 `71%` 失败率，用户在白天设定预算上限与商品条件时，必须通过手机/电脑生物识别（`W3C Secure Payment Confirmation / FIDO2 Passkey`）签署首笔持卡人主动授权（`CIT`）并获取卡组织 **`15-Digit Network Trace ID`**；夜间价格触发时，Agent 发起商户代扣（`MIT`）并在 `ISO 8583 / EMVCo` 报文中强制挂载该 `15位 Trace ID` 与 `FIDO2` 密文，实现 `0` 短信打扰与发卡行欺诈责任转移（`Liability Shift`，违者拦截 `HTTP 422`）；
3. **按行业 `MCC` 分级实扣微漂移走廊（`0% / +15%`）+ 实扣后 `<5秒 ISO 8583 0420` 余额秒级冲正清零**：标品零售与 SaaS（`MCC 5311/5734`）严格执行 **`0%` 向上溢价容差**（实扣严禁超过授权分文），而生鲜称重与酒旅（`MCC 5411/7011`）允许 **`+15%` 受控浮动走廊**；一旦完成最终实扣（`Capture`），若存在未用完的预授权或虚拟卡残余额度，控制面必须在 **`<5秒`** 内自动发送 `ISO 8583 0420` 冲正并销毁单次虚拟卡（违者拦截 `HTTP 451`）。

**架构师五大 Agent 支付与结账协议横向选型结论一步到位**：
- **Stripe 生态商户、AI 平台多店铺分账（`Stripe Connect`）与微支付（`MPP Tempo`）无缝协同**：首选 **`Stripe Agent Toolkit (Shared Payment Tokens, SPT)`**；
- **跨收单行（Cross-PSP）全球大中型零售商、航司酒店 OTA 与卡组织级 `EMVCo` 免密责任转移**：首选 **`Visa Intelligent Commerce (VIC)`** 与 **`Mastercard Agent Pay`**；
- **跨境独立站（D2C）高转化钱包结账、买方履约争议保护与佣金批量打款**：首选 **`PayPal Agentic Toolkit`**；
- **尚未改造任何 AI 接口的传统 B2B 工业/尾料供应商、任意支持刷卡的存量网页收银台**：首选 **`企业预算单次虚拟卡（JIT VCN：Ramp / Brex / Stripe Issuing / Adyen Issuing）`**（立即可用，且享 `1.2%–1.75%` 刷卡返佣）。

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（The "Why" & Architecture Redlines）

### Q1：用户让 AI 导购凑齐一套“滑雪服（A店 `$220`）+ 雪镜（B店 `$130`）+ 头盔（C店 `$150`）”，为什么用同一张 `$500` 授权令牌去刷会引发连环翻车？
- **根因剖析**：共享令牌没有按收单商户号（`Seller_MID`）与子订单上限做密码学切分，一旦 A 店因运费重算刷走 `$245`，C 店刷 `$150` 时就会因剩余额度仅剩 `$125` 而遭到 `ISO 8583 Code 51 (Insufficient Funds)` 硬拒付。
- **确定性架构红线（`HTTP 403 PLAINTEXT_PAN_EXPOSURE_OR_UNSCOPED_MULTI_SELLER_TOKEN_VETO`）**：
  1. **一店一受限子令牌锁**：控制面必须按子订单派生绑定单一 `Seller_MID` 与精确 `Max_Cents` 的 `SPT / VIC / JIT VCN` 子凭证；任何跨店复用令牌或明文 `PAN` 入参一律返回 `HTTP 403`。

### Q2：为什么“降价自动入手”和“机票自动改签”功能在白天测试全通，一到半夜真实触发时超过 70% 的订单都卡在银行 `3DS2` 验证码页面超时失败？
- **根因剖析**：Agent 把夜间后台自动触发的交易当成了普通的前台首次刷卡（`Unlinked CIT`），发卡行风控引擎检测到深夜无浏览器交互，必然强制下发 `3DS2 Challenge` 短信。
- **确定性架构红线（`HTTP 422 UNCHAINED_UNATTENDED_MIT_WITHOUT_FIDO2_CIT_TRACE_ID_BREACH`）**：
  1. **`CIT-to-MIT` 15位追踪号强绑定**：所有无人值守代扣（`MIT`）必须携带用户在创建任务时经 `FIDO2 Passkey` 硬件签名的 `original_cit_network_trace_id (15-Digit)` 与 `AP2 Mandate Hash`；缺失原链 `Trace ID` 的后台扣款请求在出网前直接拦截 `HTTP 422`。

### Q3：财务部用虚拟卡（`JIT VCN`）给采购 Agent 批了 200 笔 `$1,000` 预算的询价单，实际只花了 `$140,000`，为什么另外 `$60,000` 授信额度被银行死死冻住了一个月用不了？
- **根因剖析**：商户完成 `$700` 实扣后，剩余 `$300` 授权敞口未通过 `ISO 8583 0420` 报文主动冲正，虚拟卡状态也未切换为 `CLOSED`。
- **确定性架构红线（`HTTP 451 MCC_CAPTURE_DRIFT_BREACH_OR_MISSING_SUB5S_0420_VCN_ZEROING`）**：
  1. **行业 `MCC` 漂移走廊 + `<5s 0420` 自动清零**：实扣金额超出对应 `MCC` 容差（标品 `0%` / 生鲜酒旅 `+15%`）或实扣后未在 `<5s` 释放残余授信额度，立即触发 `HTTP 451`。

---

## 三、🧭 直观可视化图解（Mermaid 选型决策树 + 五轨支付控制面架构图 + `CIT-to-MIT` 时序图）

### 3.1 五大 Agent 支付与结账协议选型决策树
```mermaid
flowchart TD
    A[商业智能体支付与结账协议选型] --> B{收款商户生态、交易场景与结算诉求?}
    B -->|Stripe 生态商户、多店铺平台拆单分账与 AI 微支付<br/>需毫秒级签发受限子令牌与 Connect 自动清分| C["Stripe Agent Toolkit (SPT)<br/>(Seller_MID + Max_Cents 子令牌 + Connect 分账 + MPP)"]
    B -->|跨收单行 (Cross-PSP) 全球零售巨擘、航司与五星酒店<br/>需卡组织底层 EMVCo 令牌与发卡行免密欺诈责任转移| D["Visa Intelligent Commerce (VIC) / Mastercard Agent Pay<br/>(FIDO2 Passkey 密文 + 15位 CIT-to-MIT Trace 链)"]
    B -->|跨境独立站 (D2C)、海外消费者钱包偏好与买方保护<br/>需免填卡号一键授权与内置物流争议调解| E["PayPal Agentic Toolkit<br/>(全球 4亿+ 活跃钱包图谱 + 官方订单/发票 MCP)"]
    B -->|尚未接入任何 Agent 协议的传统 B2B 供应商或旧版网店<br/>需零改造兼容全球任意 Visa/MC 收银台并赚取返佣| F["企业单次虚拟卡 (JIT VCN: Ramp / Brex / Stripe Issuing)<br/>(ISO 8583 实时刷卡拦截 + 实扣 <5s 自动销卡清零)"]
```

### 3.2 端到端五轨受托支付、`1店1子令牌` 与 `CIT-to-MIT` 控制面架构图
```mermaid
flowchart LR
    subgraph CartIntent["多店购物车与夜间自动抢购流"]
        C1["跨 3 店购物车 ($500) 拆单结账"]
        C2["凌晨 03:00 降价触发自动下单 (MIT)"]
    end

    subgraph ControlPlane["确定性五轨受托支付控制面 (Zero-PAN Enclave)"]
        G1["Gate 1: 零明文 PAN 与 1店1受限子令牌门禁<br/>绑定 (Seller_MID, Max_Cents, 900s TTL) (HTTP 403)"]
        G2["Gate 2: FIDO2 CIT -> 15位 Trace ID MIT 门禁<br/>白天硬件签名 + 夜间挂载 Trace 免 3DS2 死锁 (HTTP 422)"]
        G3["Gate 3: MCC 漂移走廊与 <5s 0420 销卡清零门禁<br/>标品 0% / 生鲜 +15% + 秒释残余授信 (HTTP 451)"]
    end

    subgraph Rails["五大支付清算轨道瀑布路由"]
        R1[Stripe SPT / Visa VIC / MC Agent Pay / PayPal / JIT VCN]
    end

    C1 --> G1
    C2 --> G2 --> G3
    G1 & G3 -->|HTTP 409/200 单次受托凭证| R1
```

### 3.3 白天 `W3C FIDO2 SPC` 预签 `CIT` 与凌晨 3 点 `15位 Trace ID` 免密 `MIT` 拆单结算时序图
```mermaid
sequenceDiagram
    autonumber
    participant BUY as 买方用户 / 企业采购人 (Passkey)
    participant G as 五轨支付受托控制面
    participant NET as Visa VIC / MC Agent Pay / Stripe SPT
    participant M as 目标商户收银台

    BUY->>G: 1. 白天设定授权：当商品 <= $600 时自动购买，通过 W3C FIDO2 SPC 硬件签名
    G->>NET: 2. 发起首笔 CIT 验证并注册 Agentic Mandate，获取 15位 Network Trace ID_8821
    Note over G,M: 凌晨 03:15 实时接地确认现货降至 $580
    G->>G: 3. 核验 1店1子令牌 (Seller_MID, $580, TTL=900s) (防 HTTP 403 越权)
    G->>NET: 4. 发起 MIT 扣款，强制挂载原 CIT Trace ID_8821 + FIDO2 Cryptogram (防 HTTP 422 3DS2 短信死锁)
    NET->>M: 5. 签发单次受限令牌完成 $580 实扣，并在 <5s 发送 0420 释放 $20 预算余量 (防 HTTP 451，返回 HTTP 409)
```

---

## 四、📊 五大 Agent 支付与结账协议横向选型决策矩阵

| 选型评估维度 | `Stripe Agent Toolkit (SPT)` | `Visa Intelligent Commerce (VIC)` | `Mastercard Agent Pay` | `PayPal Agentic Toolkit` | `企业单次虚拟卡 (JIT VCN)` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **最佳适用商业场景** | SaaS 订阅、AI 原生平台与多商户 `Connect` 分账 | 跨收单行全球大型零售商、航司酒店 OTA 与高客单消费 | 全球零售、数字服务与企业 B2B 供应商赋能 | 跨境独立站（D2C）、海外消费者钱包与佣金发放 | 零改造兼容传统 B2B 供应商、政府缴费与长尾采购 |
| **令牌限权粒度（`Scoping`）** | **极强**（原生绑定目标 `Stripe Account`、金额上限与秒级 `TTL`） | **行业标杆**（卡组织底层 `VTS` 绑定商户、金额区间与渠道） | **行业标杆**（`MDES` 动态口令绑定交易上下文与商户） | 强（基于 OAuth 授权范围与订单号锁死金额） | **极强**（`ISO 8583` 毫秒级拦截 `MID`、`MCC` 与精确美分） |
| **夜间无人值守（`MIT`）通过率** | **高**（Stripe 网络令牌自动优化重试） | **最高**（原生 `FIDO2` 密文 + `15位 CIT Trace` 享发卡行高通过率） | **最高**（卡组织级 Agentic Token 免除冗余 `3DS2` 挑战） | 高（钱包内预授信代扣协议） | 高（企业预存款/授信池直扣，基本无个人卡 `3DS` 拦截） |
| **欺诈拒付责任转移（`Liability Shift`）** | 依赖 `3DS2` 或 `Stripe Radar` 欺诈险 | **原生支持**（通过 `FIDO2 SPC / Passkey` 认证转移至发卡行） | **原生支持**（生物识别密码学证明触发发卡行免责） | 提供 PayPal 卖家保护与买方保护计划 | 由企业采购内控与事前审批流承担，可发起卡组织拒付 |
| **官方参考费率（`official_list_price`）** | `2.9% + $0.30`（含 `Connect` 分账附加费） | 收单行标准 `Interchange++` + 网络令牌服务费 | 收单行标准 `Interchange++` + 网络令牌服务费 | `3.49% + $0.49` 标准商业费率 | 买方发卡 **$0 手续费**，且反赚 **`1.2%–1.75%`** 交换费返点 |

---

## 五、🧪 `1店1受限子令牌`、`CIT-to-MIT` 追踪链与 `<5s 0420` 护栏测算（7-Card 报告摘要）

> **数据来源声明（Provenance Metadata）**：以下测算基于 `lab/webiq_commerce_demo.py` 中的确定性仿真函数 `evaluate_agent_payment_r529_policy`（对应季度因跨商户共享令牌超额盗刷、凌晨无人值守抢购被 `3DS2` 短信卡死流失、以及实扣越界与虚拟卡余额长期冻死风险池 `$480,000/季度`，`provenance: "synthetic"`, `independently_reproduced: false`；各协议费率标注为 `official_list_price`）。

| 卡片编号 | 7-Card 报告模块 | 关键量化发现与确定性门禁动作 |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | 在季度跨店串刷、夜间 `3DS2` 死锁弃单与虚拟卡幽灵占额风险池 `$480,000` 场景下，启用 `1店1子令牌` + `CIT-to-MIT` + `<5s 0420` 后，净损耗降至 `$273,600`，**单季净省 `$206,400`（`-43.0%`）**。 |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | 否决明文 `PAN` 入参或跨商户共享未拆分子令牌（`HTTP 403`），拦截未挂载首笔 `FIDO2 CIT 15位 Trace ID` 的凌晨 `MIT` 扣款（`HTTP 422`），并阻断超出 `MCC` 漂移走廊或未在 `<5s` 释放虚拟卡余额的结算（`HTTP 451`）。 |
| **Card 3** | `3/7 · WHAT I TESTED` | 验证 5 类确定性决策路径：`HTTP 200`（基线）、`HTTP 403`（明文 `16位 PAN` 暴露或跨店铺共享同一令牌未按 `Seller_MID` 拆分否决）、`HTTP 422`（无人值守 `MIT` 缺失首笔 `FIDO2 CIT 15位 Trace ID` 触发 `3DS2` 死锁拦截）、`HTTP 451`（实扣超 `MCC` 漂移容差或未在 `<5s` 发送 `0420` 清零虚拟卡余额拦截）、`HTTP 409`（第 529 轮五轨支付最优确认）。 |
| **Card 4** | `4/7 · UNDER THE HOOD` | 展示 `AgentPaymentR529PolicyInput` 数据契约与五轨瀑布路由器。 |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | 在 100 组含 4 店拆单凑单、凌晨 3 点航司改签与生鲜 `+12%` 称重结算测试中，串刷率与 `3DS2` 死锁率均为 `0.0%`。 |
| **Card 6** | `6/7 · LATENCY` | 子令牌美分守恒核验、`15位 Trace ID` 挂载校验与 `MCC` 漂移门禁耗时 P95 `< 0.6ms`。 |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**：跨店导购凑单、夜间降价自动抢购、OTA 自动改签与 B2B 虚拟卡采购；**Not for**：纯线下现金收银台。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist

- [ ] **物理隔离 `16位明文 PAN/CVV`，并对多商户购物车强制派生 `(Seller_MID, Max_Cents, <=900s TTL)` 独立子令牌**：杜绝 A 店超额扣款挤兑 B 店资金（防 `HTTP 403`）。
- [ ] **无人值守自动下单（`MIT`）强制在白天通过 `W3C FIDO2 SPC` 预签 `CIT` 并在夜间报文中挂载 `15位 Network Trace ID`**：消灭凌晨 3 点 `71%` 的 `3DS2` 短信验证码死锁（防 `HTTP 422`）。
- [ ] **按行业 `MCC` 锁定实扣漂移上限（标品 `0%` / 生鲜酒旅 `+15%`），并在实扣后 `<5s` 发送 `ISO 8583 0420` 冲正销毁单次虚拟卡余量**：释放企业授信池（防 `HTTP 451`）。
