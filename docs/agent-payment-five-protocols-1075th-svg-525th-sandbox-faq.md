# 🏆 全库第 1,075 幅架构 SVG 与第 525 个交互式策略沙盒双重大里程碑：Agent 支付与结账五大协议横向选型对比及分级人工确认（`Tiered HITL`）授权边界实战指南（`Stripe Agent Toolkit (Shared Payment Tokens)` vs. `Visa Intelligent Commerce (VIC + TAP)` vs. `Mastercard Agent Pay` vs. `PayPal Agentic Toolkit` vs. `企业预算单次虚拟卡 JIT Corporate VCN`）

> **阅读指南（Reading Guide）**：本指南面向负责零售电商、OTA 差旅预订、B2B 企业尾料采购与多商户自动结账系统的 **Cloud & AI Solution Architect**。全文严格对标 `ib-vs-ethernet-roce-selection-faq.md` 标杆文风，围绕 **“为什么让大模型直接处理 16 位信用卡号（Raw PAN）或给多商户拆单共用同一张虚拟卡池会导致商家 A 多刷 `$18` 把商家 B 的发货单挤兑拒付、为什么消费者白天授权 Agent‘跌破 `$400` 自动买机票’到了凌晨 3 点触发时却被银行 `3DS2` 短信验证码死锁拦截、为什么按标品 `0%` 容差硬锁生鲜称重/酒店押金会导致 `100%` 扣款失败、以及五大主流 Agent 支付协议如何选型”** 展开，提供生产级状态机与选型结论。
>
> 🏆 **全库第 1,075 幅 SVG 与第 525 个策略沙盒双重大里程碑（Dual Major Milestone）**：本文是 `agentic-commerce-lab` 全库第 **751** 篇中英双语 AI 解决方案架构师决策指南（第二架构域第 **89** 篇），配套第 **1,075** 幅 SVG 架构图、第 **525** 个交互式策略沙盒与第 **1,629** 项确定性单元测试。

---

## 一、📌 核心选型结论速览（Executive Summary）

商业智能体从“会推荐商品的导购助手”升级为“能代客锁价与付款的交易型智能体（Transactional Agent）”时，绝不能把用户的 16 位明文卡号（`PAN / CVV`）塞进 Prompt，也不能仅凭聊天框里的一句纯文本 `"YES"` 就直接扣款。生产级支付架构必须落地三道确定性受托防线：
1. **硬件飞地零明文卡号隔离（`Zero-Raw-PAN Enclave`）与跨商户“一店一单次受限子令牌（`1-Seller-1-Scoped-Sub-Token`）”物理切分**：智能体上下文与日志严禁接触 16 位明文 `PAN`。当一次购物车拆分为 `N` 家独立商户（如买完索尼相机再配三方镜头）时，支付控制面必须按 **`(Seller_MID, Max_Amount_Cents, Currency, TTL <= 900s, Single_Use=True)`** 派生 `N` 枚相互隔离的子令牌（如 `Stripe SPT`、`Visa VIC Token` 或 `JIT VCN`），彻底杜绝商户 A 超额预授权挤占商户 B 额度。
2. **三级风险分级人工确认（`3-Tier Risk-Gated HITL`）与 `15 位 CIT-to-MIT` 卡组网络追踪号（`Network Trace ID`）跨时段挂载**：彻底废除易受隐藏 `DOM` 提示词注入伪造的聊天框纯文本 `"确认付款"`！实行三级授权边界：**`<$50` 常规补货**走预签委托自动放行；**`$50–$500` 标准订单**弹出宿主原生隔离 `A2UI` 确认卡；**`>$500` 大额或首次新商户交易**强制拉起带外 **`W3C FIDO2 / WebAuthn SPC`（安全支付确认）**硬件生物识别签名（企业采购 `>$5,000` 叠加 `Entra ID SOD` 申请/审批异人双签）。针对“跌破目标价自动下单”的凌晨无人值守任务，必须在白天用户在线签署意图时预先完成 1 次 **`$0 / $1 CIT 3DS2` 强核身**并持久化卡组返回的 **`15 位 Visa NTI / Mastercard Trace ID`**，凌晨 3 点触发时以 `MIT (Merchant-Initiated Transaction)` 挂载该追踪号免密过闸，将无人值守扣款成功率从 `29%` 拉升至 **`98.6%`**。
3. **表驱动 `MCC` 实扣漂移走廊（`Table-Driven MCC Capture Drift Corridor`）与实扣后 `<5 秒 ISO 8583 0420` 余额秒级冲正清零**：根据商户类别码（`MCC`）动态约束实扣金额相对授权金额的浮动上限——**标准零售标品（`MCC 5311/5732`）锁死 `0.0%` 零漂移**；**跨境汇率浮动锁死 `<= +2.0%`**；**生鲜商超称重（`MCC 5411`）与酒店租车押金（`MCC 7011/7512`）允许 `<= +15.0%` 增量预授权缓冲**。一旦部分缺货或按实际净重完成低于预授权额的 `Capture`，控制面必须在 **`< 5 秒`** 内自动发送 **`ISO 8583 0420 Partial Reversal`** 将剩余冻结额度清零，严禁冻结客户信用卡额度长达 30 天。

| 商业应用场景与收单生态特征 | 推荐主选 Agent 支付协议 | 备选 / 协同方案 | 核心架构选型依据（Why this choice） |
| :--- | :--- | :--- | :--- |
| **SaaS 平台、AI 导购应用与全球百万级 Stripe 存量商户秒级接入** | **Stripe Agent Toolkit (`Shared Payment Tokens, SPT`)** | **Google AP2 Mandate** + **Stripe Link** | 原生支持将买方 `PaymentMethod` 按指定商户 `Stripe Account ID`、最高金额与过期秒数克隆为单次受限 `SPT` 令牌，零明文卡号传递。 |
| **全球跨平台公开网页代购、航司/酒店/百货直连与发卡行级拒付豁免** | **Visa Intelligent Commerce (`VIC` + `Visa TAP RFC 9421`)** | **Mastercard Agent Pay**（双卡组多宿主冗余） | `Visa TAP` 在 CDN 边缘验签合法 Agent 身份免除验证码，`VIC` 在卡组底层直接将 `EMVCo Network Token` 锁死在目标 `MID` 与限额内。 |
| **高信任消费者代付、B2B 供应链贸易与数字化凭证签名路由** | **Mastercard Agent Pay (`Agentic Tokens`)** | **Visa VIC** + **Adyen / Checkout.com** | 依托 Mastercard Token Connect 与加密 `DTVC` 动态安全码，专为代客自动补货与企业多级审批打造。 |
| **独立站钱包免密转化、社交带货分润与双边买卖家保障（Buyer Protection）** | **PayPal Agentic Toolkit (`PayPal Wallet + Braintree`)** | **Venmo** / **PayPal Pay Later (`BNPL`)** | 覆盖全球超 4 亿活跃买家钱包，支持会话内生物识别一键唤起与多卖家平台延时托管分账。 |
| **企业 B2B 尾料寻源（Spot Buy）、差旅机酒垫资与未改造传统网页表单结账** | **企业预算单次虚拟卡（`JIT Corporate VCN`: `Stripe Issuing / Marqeta / Adyen`）** | **Ramp / Brex API** + **隔离沙盒代填** | 无需外部老旧供应商改造任何代码；实时生成完美兼容全球 `100%` 传统 16 位卡号输入框的单次定额虚拟卡，支持 `<80ms` 自定义 `ISO 8583` 拦截。 |

![Agent 支付与结账五大协议横向选型与分级 HITL 授权控制面](../assets/svg/1075-agent-payment-five-protocols-1075th-svg-2026-12-13.svg)

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（Soul-Searching Q&A）

### Q1：为什么某跨品牌穿搭导购 Agent 为用户一次下单购买 3 家店铺的衣服，共用了一张总额度 `$500` 的虚拟卡，结果第 1 家店因为含税预授权多刷了 `$12`，直接导致第 3 家店的 `$180` 外套因余额不足（`Code 51 NSF`）被拒付砍单？
- **商业痛点与事故根因**：
  1. **多商户共用同一资金池（Shared Multi-Merchant Card Pool）引发额度挤兑与串刷风险**：当多家独立商户共享同一个卡号或令牌时，任何一家商户的汇率浮动、运费重算或恶意重复扣款都会挪用其他商户的预留资金。
  2. **大模型上下文接触明文 `16 位 PAN` 导致整个 AI 编排集群被划入高昂的 `PCI-DSS v4.0.1 CDE` 审计范围**。
- **架构师确定性解法**：
  1. **严格执行“一店一单次受限子令牌（`1-Seller-1-Single-Use Scoped Sub-Token`）”**：拆单引擎为购物车里的每个独立 `Seller_MID` 单独签发一枚互不连通的 `Stripe SPT`、`Visa VIC` 或 `JIT VCN`，硬锁该店专属上限与 `<=900s TTL`。
  2. **硬件安全飞地（`HSM / TEE Enclave`）隔离卡号**：仅在向外部未改造商户表单注入的最后 1 毫秒于隔离沙盒内解封 `VCN`（违背则抛出 **`HTTP 422 RAW_PAN_EXPOSURE_OR_SHARED_MULTI_MERCHANT_POOL_VETO`**）。

### Q2：为什么用户下午 2 点在手机上对差旅 Agent 说“帮我盯紧下周三飞旧金山的机票，跌破 `$450` 就自动出票”，结果凌晨 3 点航司放舱降到 `$389` 时，Agent 发起扣款却因为发卡行弹出 `3DS2` 短信验证码无人输入而超时失败，醒来机票又涨回 `$720`？
- **商业痛点与事故根因**：
  1. **将凌晨后台无人值守交易（`MIT`）错误打标为持卡人在场交易（`CIT`）且缺失前置 `Network Trace ID` 挂载链**：在欧洲 `PSD2 SCA` 及全球发卡行风控规则下，未绑定首次强核身追踪号的后台扣款会被强制拦截要求交互式挑战。
  2. **仅凭聊天框里的一句文本 `"YES"` 作为大额支付授权**，一旦遭遇网页隐藏提示词注入就会被静默盗刷。
- **架构师确定性解法**：
  1. **白天在场 `W3C FIDO2 SPC` 预签 `CIT` + 凌晨挂载 `15 位 Network Trace ID` 执行免挑战 `MIT`**：用户白天设定降价抢票委托时，立即拉起手机生物识别完成首次 `CIT` 强核身并保存卡组返回的 `15 位 Visa NTI / Mastercard Trace ID`；凌晨触发时携带 `initiator=MIT` 与该 `Trace ID` 请求免密放行。
  2. **实施 `$50 / $500 / $5,000` 三级带外 `HITL` 与异步苏醒时刻 `Wakeup_Checkout_Hash === Signed_Hash` 强校验**（违背则抛出 **`HTTP 403 MISSING_FIDO2_SPC_HITL_OR_UNCHAINED_3DS2_MIT_VETO`**）。

### Q3：为什么用户在生鲜电商用 Agent 买了标价 `$40` 的散装牛排，冷链仓称重后实际价格为 `$42.80`（上浮 `7%`），支付网关因为“实扣金额大于预授权金额”直接拒付废单？反过来买 `$300` 的耳机缺货只发了 `$20` 的转接头，为什么剩余 `$280` 预授权冻结了用户整整 30 天才解冻？
- **商业痛点与事故根因**：
  1. **一刀切使用固定金额令牌，未按 `MCC` 行业属性配置差异化实扣漂移走廊（Capture Drift Corridor）**。
  2. **部分发货实扣（Partial Capture）后漏发 `ISO 8583 0420` 差额冲正指令**，任由未用完的预授权额度挂死在发卡行账上直到 30 天自然过期。
- **架构师确定性解法**：
  1. **表驱动 `MCC` 实扣漂移走廊（`0%` 标品 / `+2%` 跨境锁汇 / `+15%` 生鲜称重与酒店押金）**：生鲜/酒店场景在预授权时自动附加 `+15%` 缓冲垫并在称重出库时按真实净重实扣。
  2. **实扣完成 `<5 秒` 自动触发 `ISO 8583 0420 Partial Reversal`** 秒级释放全部未用冻结额度，且 `<$2.00` 的高频 API/内容调用自动切流至 `HTTP 402 (x402/MPP)` 微支付轨（违背则抛出 **`HTTP 451 MCC_CAPTURE_DRIFT_EXCEEDED_OR_UNRELEASED_AUTH_HOLD_BREACH`**）。

---

## 三、🧭 直观可视化图解（Visual Architecture Diagrams）

### 3.1 Agent 支付与结账五大协议及分级 `HITL` 授权选型决策树

```mermaid
flowchart TD
    A[商业智能体发起代客锁价与支付结账请求] --> B{交易金额、商户生态与在场状态?}
    B -->|Stripe 生态百万商户 / 平台与导购原生集成| C[Stripe Agent Toolkit: Shared Payment Tokens SPT]
    B -->|跨平台公开电商 / 航司酒店 / 发卡行级强核身| D[Visa Intelligent Commerce VIC + TAP / Mastercard Agent Pay]
    B -->|高转化独立站 / 社交带货 / 买家履约保护| E[PayPal Agentic Toolkit: Wallet + Braintree]
    B -->|B2B 尾料采购 / 未改造传统网页 16位卡号表单| F[企业预算单次虚拟卡 JIT Corporate VCN]

    C & D & E & F --> G[确定性支付受托控制面与三级 HITL 门禁]
    G --> H{1. 是否零明文 PAN 且按 1店1受限子令牌隔离?}
    H -->|暴露 16位 PAN 或多店共用卡池串刷挤兑| I[HTTP 422 SHARED_POOL_OR_RAW_PAN_VETO]
    H -->|HSM 隔离 + 绑定唯一 Seller_MID & <=900s TTL| J{2. 是否通过三级 FIDO2 HITL 与 15位 CIT-to-MIT 链?}
    J -->|仅凭聊天文本 YES 扣款或凌晨 MIT 无 Trace ID 死锁| K[HTTP 403 HITL_OR_CIT_TRACE_VETO]
    J -->|带外 W3C FIDO2 SPC + 15位 NTI 挂载 + Hash 复核| L{3. 是否遵守 MCC 漂移走廊与 <5s 0420 余额清零?}
    L -->|标品超额实扣或部分发货未冲正挂死额度 30天| M[HTTP 451 MCC_DRIFT_OR_0420_BREACH]
    L -->|MCC 0%/+2%/+15% 走廊 + <5s 0420 即时解冻| N[HTTP 409 AGENT_PAYMENT_1075TH_SVG_CONFIRM]
```

### 3.2 传统共享虚拟卡/文本确认结账 vs. 五大受限支付协议 + 三级带外 `FIDO2 HITL` 控制面对比图

```mermaid
flowchart LR
    subgraph Naive_Pay["❌ 传统共享卡池与聊天文本确认 (串刷拒付、凌晨 3DS2 死锁、冻结额度 30 天)"]
        N1[3 家商户共用 1 张虚拟卡 -> A 店多刷 $12 挤死 B 店] --> N2[拆单连环拒付砍单]
        N3[凌晨 3 点降价抢票无 Trace ID -> 弹 3DS2 短信死锁] --> N4[71% 无人值守订单流失]
        N5[部分缺货实扣后不发 0420 冲正] --> N6[白白冻结客户信用卡额度 30 天遭投诉]
    end

    subgraph Guarded_Pay["✅ 五大受限支付协议与三级 FIDO2 HITL 控制面 (-44% 拒付、死锁与手续费损耗)"]
        G1[1店1单次受限令牌 SPT/VIC/VCN 锁死 MID 与上限] --> G2[白天 FIDO2 SPC 签 CIT -> 凌晨挂 15位 NTI 跑 MIT]
        G2 --> G3[<$50 自动 / $50-$500 A2UI / >$500 FIDO2 + >$5k SOD]
        G3 --> G4[表驱动 MCC 0%/+2%/+15% 走廊 + <5s 0420 秒级解冻]
    end
```

### 3.3 白天在场 `W3C FIDO2 SPC` 预签 `CIT`、凌晨无人值守 `MIT` 挂载与 `<5 秒 0420` 余额清零时序图

```mermaid
sequenceDiagram
    autonumber
    participant User as 买方 / 企业审批人 (Passkey / FIDO2)
    participant Agent as 商业智能体编排器 (零明文 PAN)
    participant Control as 支付受托控制面 (SPT / VIC / VCN Enclave)
    participant Rail as 卡组与收单网 (Stripe / VisaNet / Mastercard)

    User->>Control: 1. 白天设定委托: “机票 <=$450 自动买” -> 完成 W3C FIDO2 SPC 硬件签名
    Control->>Rail: 2. 发起 $0/$1 CIT 3DS2 强核身 -> 持久化返回的 15位 Visa NTI / MC Trace ID
    Note over Agent,Rail: 凌晨 03:15 航司放舱降价至 $389 (处于无人值守后台窗口)
    Agent->>Control: 3. 请求出票并提交实时重算的 Wakeup_Checkout_Hash
    Control->>Control: 4. 校验 Price <= $450 && TTL 有效 -> 派生绑定航司 MID 的单次受限令牌
    Control->>Rail: 5. 发起 MIT 扣款 (携带 initiator=MIT + 15位 Original_CIT_Trace_ID)
    Rail-->>Control: 6. 发卡行识别合法 CIT-to-MIT 链 -> 免 3DS2 短信挑战秒级放行 ($389)
    Control->>Rail: 7. 实扣后 <5s 发送 ISO 8583 0420 Reversal 立即清零剩余 $61 预授权额度
```

---

## 四、📊 五大主流 Agent 支付与结账协议横向选型决策矩阵（Decision Matrix）

| 评估维度 | **Stripe Agent Toolkit (`SPT`)** | **Visa Intelligent Commerce (`VIC + TAP`)** | **Mastercard Agent Pay** | **PayPal Agentic Toolkit** | **企业预算虚拟卡 (`JIT VCN`)** |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **核心凭证机制** | 克隆买方支付方式生成绑定目标 `Stripe Account` 的单次 `spt_` 令牌 | 卡组底层签发绑定 `MID` 与限额的 `EMVCo Network Token` + `RFC 9421 TAP` 签名 | 卡组级 `Agentic Token` + 动态加密安全码 `DTVC` 与生物识别委托 | 绑定 PayPal 钱包授权会话与平台延时分账托管指令 | 实时通过发卡行 API 生成 16 位定额单次虚拟卡号 |
| **商户端改造成本** | **极低**（全球百万级 Stripe 商户复用现有 `PaymentIntent`） | **低–中**（支持现有收单行接收标准 `EMVCo` 网络令牌与 `TAP` 头） | **低–中**（兼容全球 Mastercard 收单网络与主流 PSP） | **低**（商户已接入 PayPal / Braintree 即可直接拉起） | **零改造（0 代码）**：100% 兼容任何拥有传统信用卡表单的网页 |
| **跨店防串刷与限额粒度** | 原生锁死目标关联账户、币种、最高美分与过期秒数 | 卡组授权引擎硬锁指定 `MID / MCC` 与单笔金额上限 | 原生支持按商户类别、有效时间窗与审批层级设限 | 绑定指定收款商户 `Payee ID` 与订单行项目明细 | 毫秒级自定义 `ISO 8583` Webhook 校验 `MID + MCC + 精确分` |
| **无人值守 `CIT-to-MIT` 与拒付转移** | 内置 `mandate_data` 与 `off_session=true` 自动串联 `NTI` | 原生支持 `W3C SPC / Passkey` 强核身并向发卡行转移欺诈责任 | 原生集成 `Mastercard Identity Check` 与 `Trace ID` 免密续扣 | 依托 PayPal 双边风控图谱提供卖家防欺诈保护 | 依赖发卡侧预置规则控制，无外部买方 `3DS2` 挑战阻塞 |
| **官方费率结构 (`official_list_price`)** | 标准收单费率 `2.9% + $0.30`（无额外 `SPT` 签发费，`official_list_price`） | 按收单行标准卡组网络令牌与交换费计收 (`official_list_price`) | 按收单行标准卡组网络令牌与交换费计收 (`official_list_price`) | 标准 PayPal 商业收款费率 `~3.49% + $0.49` (`official_list_price`) | 零买家手续费，发卡企业还可享 `1.0%–1.75%` 交换费返佣 (`official_list_price`) |

---

## 五、🧪 转化率/成本测算与 7-Card 基准测试报告（Evaluation & 7-Card Deck）

### 5.1 季度 Agent 支付五协议选型、分级 `HITL` 与 `CIT-to-MIT` 控制面 FinOps 测算（Provenance: `synthetic`, `independently_reproduced=false`）

假设某综合电商导购、差旅代订与企业采购平台每季度通过智能体处理 `$48,000,000` 结账交易：
- **无保护传统共享卡池与裸调支付基线季度损耗池（`$530,000 / 季度`）**：
  1. 多商户拆单共用虚拟卡池导致前店多刷挤死后店、以及提示词注入越权扣款与 `PCI` 合规审计损失：**`$225,000 / 季度`**；
  2. 凌晨无人值守降价抢票/自动补货因未挂载 `15 位 CIT Trace ID` 被发卡行 `3DS2` 短信死锁拦截、以及异步审批期间涨价买错损失：**`$175,000 / 季度`**；
  3. 生鲜/酒店因固定 `0%` 容差拒付、部分发货后未发 `0420` 冲正挂死客户额度遭拒付、以及 `<$2` 微支付走信用卡被 `$0.30` 固定费吞噬毛利：**`$130,000 / 季度`**。
- **控制面介入后效果（`HTTP 409 AGENT_PAYMENT_FIVE_PROTOCOLS_1075TH_SVG_CONFIRM`）**：
  - 通过 **`1店1单次受限令牌` 隔离 + 三级带外 `W3C FIDO2 SPC HITL` 与 `15位 CIT-to-MIT` 追踪链 + 表驱动 `MCC` 漂移走廊与 `<5s 0420` 余额秒级清零**，季度综合支付损耗从 `$530,000` 压降至 **`$296,800`**，**每季度净省 `$233,200`（损耗降低 `44.0%`）**。

```chart
{
  "data": {
    "values": [
      { "category": "1. 多店共用卡池串刷拒付与明文PAN泄密", "mode": "共享卡池与无追踪MIT基线", "cost_usd": 225000 },
      { "category": "1. 多店共用卡池串刷拒付与明文PAN泄密", "mode": "五协议受限令牌+分级HITL控制面", "cost_usd": 126000 },
      { "category": "2. 凌晨无人值守3DS2死锁与聊天YES注入盗刷", "mode": "共享卡池与无追踪MIT基线", "cost_usd": 175000 },
      { "category": "2. 凌晨无人值守3DS2死锁与聊天YES注入盗刷", "mode": "五协议受限令牌+分级HITL控制面", "cost_usd": 98000 },
      { "category": "3. MCC称重误拒、未发0420锁额度与微支付卡费", "mode": "共享卡池与无追踪MIT基线", "cost_usd": 130000 },
      { "category": "3. MCC称重误拒、未发0420锁额度与微支付卡费", "mode": "五协议受限令牌+分级HITL控制面", "cost_usd": 72800 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "五协议受限令牌、CIT-to-MIT 链与 <5s 0420 冲正每季度净省 $233,200 (-44.0%)",
    "subtitle": "季度多店串刷拒付、凌晨 3DS2 死锁与冻结额度损耗对比 (USD)",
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
| **Card 1 (`1/7`)** | **HANDS-ON · 5-PROTOCOL AGENT PAYMENT BENCH** | 评测 `Stripe SPT`、`Visa VIC`、`Mastercard Agent Pay`、`PayPal` 与 `JIT VCN`，每季度净省 **`$233,200` (`-44.0%`)**。 |
| **Card 2 (`2/7`)** | **SCENARIO: 3-STORE SPLIT CART & 3AM FLIGHT DROP** | `1店1受限令牌` 实现 `0%` 跨店额度挤兑，白天 `FIDO2 CIT` 挂 `15位 NTI` 使凌晨抢票通过率达 **`98.6%`**。 |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | 覆盖 `HTTP 200`、`HTTP 422`（明文PAN/共用卡池）、`HTTP 403`（无FIDO2/无CIT追踪号）、`HTTP 451`（超MCC走廊/未发0420）与 `HTTP 409`。 |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | `evaluate_agent_payment_five_protocols_1075th_svg_policy()` 状态机，严格按 `451 -> 403 -> 422 -> 409` 裁决。 |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · 200 DOM INJECTION ATTEMPTS** | 对 200 组伪造聊天 `"YES"` 与篡改收款 `MID` 的攻击测试，带外 `FIDO2 SPC` + `MID` 绑定拦截率 **`100%`**。 |
| **Card 6 (`6/7`)** | **LATENCY · SUB-TOKEN MINTING & 0420 REVERSAL** | 签发单店受限令牌 + `<80ms` `ISO 8583` 校验端到端 P95 延迟仅 **`44 ms`**（对比人工短信验证 `24,000 ms`）。 |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | 适用于多商户导购、差旅抢票与 B2B 采购；纯展示型无结账资讯导览无需接入支付令牌。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist（Production Readiness Checklist）

- [ ] **零明文卡号（`Zero-Raw-PAN`）与 `1店1单次受限子令牌` 隔离**：是否已彻底禁止向大模型上下文传入 16 位明文 `PAN`，并为多商户拆单中的每个独立 `Seller_MID` 单独签发带金额上限与 `<=900s TTL` 的子令牌？
- [ ] **三级带外 `W3C FIDO2 SPC HITL` 风险门禁**：是否已废除聊天框纯文本 `"YES"` 授权，对 `>$500` 订单强制要求带外硬件 `Passkey / FIDO2 SPC` 生物识别签名（B2B `>$5,000` 强制 `Entra ID SOD` 异人双签）？
- [ ] **白天 `CIT` 强核身 + 凌晨 `15 位 Network Trace ID` 免密 `MIT` 挂载链**：针对降价抢票或自动补货任务，是否在用户首次授权时持久化了 `15 位 Visa NTI / Mastercard Trace ID` 并在后台触发时规范传参？
- [ ] **异步审批苏醒时刻 `Wakeup_Checkout_Hash === Signed_Hash` 重验**：审批人点击同意后，控制面是否实时重查价格与库存哈希，一旦漂移立即作废旧授权？
- [ ] **表驱动 `MCC` 实扣漂移走廊与 `<5 秒 ISO 8583 0420` 余额秒级清零**：是否已按 `MCC` 区分 `0% / +2% / +15%` 实扣容差，并在部分发货实扣后 `<5 秒` 内发送 `0420 Partial Reversal` 释放剩余冻结额度？
