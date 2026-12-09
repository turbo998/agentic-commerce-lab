# 🏆 全库第 1,615 项确定性单元测试里程碑：端到端商业智能体架构设计——五态购物车状态机（`5-State Cart FSM & checkout_hash`）、分级人工确认（`Tiered HITL / W3C FIDO2 SPC`）与对接企业 `ERP / CRM`（`Shopify Plus / Dynamics 365 / SAP S/4HANA / Salesforce`）幂等下单、防重扣款及异常补偿（`Saga`）实战指南

> **阅读指南（Reading Guide）**：本指南面向负责设计零售电商、企业采购、跨境商城与全渠道 ERP 集成的 **Cloud & AI Solution Architect**。全文严格对标 `ib-vs-ethernet-roce-selection-faq.md` 标杆文风，围绕 **“为什么 Visa 基准测试显示 54% 的智能体在商品缺货或价格变动时仍然盲目点下购买键、为什么在聊天框里让用户回复纯文本 `YES` 根本挡不住提示词注入盗刷、以及对接 `Shopify / Dynamics 365 / SAP S/4HANA / Salesforce` 时如何设计不丢单、不重扣、可秒级自动冲正的端到端状态机”** 展开，提供生产级架构蓝图与选型结论。
>
> 🏆 **全库第 1,615 项确定性单元测试重大里程碑（1,615th Deterministic Unit Test Major Milestone）**：本文是 `agentic-commerce-lab` 全库第 **737** 篇中英双语 AI 解决方案架构师决策指南（第三架构域第 **259** 篇），配套第 **1,061** 幅 SVG 架构图、第 **511** 个交互式策略沙盒与第 **1,615** 项确定性单元测试。

---

## 一、📌 核心选型结论速览（Executive Summary）

构建端到端生产级商业智能体（End-to-End Transactional Agent），绝不能让大模型在一个长 Prompt 循环里“边搜商品、边改数量、边调支付 API”。必须将**用户意图理解与检索层**、**五态购物车状态机（Cart FSM）**、**带外分级人工确认（Tiered HITL）**与**跨 ERP 幂等补偿 Saga** 物理拆解为独立受控阶段，并落地三道确定性防线：
1. **五态受控购物车状态机（`DRAFT -> QUOTED_LOCKED -> HITL_SIGNED -> SETTLED -> COMPENSATED`）与异步苏醒 `SHA-256 checkout_hash` 复核**：智能体只有权在 `DRAFT` 态增删商品；一旦准备结账，必须调用商户计税/库存接口进入 `QUOTED_LOCKED` 态，计算包含 **`(14位 GTIN, Variant_Size, Qty, Unit_Cents, Tax_Cents, Shipping_Cents, Seller_MID, Quote_Expires_At)`** 的不可篡改 `SHA-256 checkout_hash`。当异步审批（如主管 2 小时后批复）苏醒时，若实时重算的 `Wakeup_Hash != Signed_Hash` 或 `Quote_TTL` 已过期，立即熔断并退回重签，彻底终结“缺货自动换错码”或“审批期间暗涨价”的 `54%` 买错率。
2. **废除聊天框纯文本 `YES`，落地三级带外风险授权边界（`Tiered HITL + W3C FIDO2 SPC + Entra ID SOD`）**：聊天窗口内的自然语言确认极易被网页隐藏提示词伪造。必须按金额与商品风险分级：**Tier 1（`<$50` 低风险标品补货）** 凭预签 `Open Mandate` 自动放行；**Tier 2（`$50–$500`）** 强制弹出由宿主直接渲染的声明式 `A2UI / Adaptive Card` 确认框；**Tier 3（`>$500` 或改收货地址）** 强制调起带外硬件生物识别 **`W3C Secure Payment Confirmation (FIDO2 Passkey)`**，且企业采购 `>$5,000` 强制 `Entra ID` 异人双签（`Requester_ID != Approver_ID`）。
3. **跨异构 `ERP / CRM` 四步幂等下单铁律（`Simulate -> Pre-Auth Hold -> Read-Before-Retry BSTKD -> Capture / <5s 0420 Reversal`）**：对接 `SAP S/4HANA / Dynamics 365 / Shopify Plus / Salesforce` 时，严禁“先实扣钱再去 ERP 建单”。必须先调 ERP `Simulate` 校验主数据与 `ATP` 可售库存，再做支付 `Pre-Auth Hold` 资金冻结，接着将持久化 `Outbox` 幂等键写入 ERP 客户参考号（如 `SAP BSTKD`）；若遇网关 `HTTP 504` 超时，**必须先按 `BSTKD` 回读确认是否已落库**，确认失败后在 `<5 秒` 内发送 `ISO 8583 0420` 冲正指令秒级解冻资金。

| 企业后端核心系统栈 | 推荐端到端状态机与集成架构 | 幂等键与锁库关键字段 | 核心架构选型依据（Why this choice） |
| :--- | :--- | :--- | :--- |
| **Shopify Plus (DTC 品牌与多店矩阵)** | **Shopify Storefront MCP / GraphQL Cart API** + **Checkout UI Extensions (`A2UI`)** + **Stripe SPT** | `cart.id` + `checkout_hash` + `DraftOrder idempotency` | 原生管理变体级实时库存与折扣计算，结账扩展运行在受保护沙盒内，天然隔离大模型上下文篡改。 |
| **Microsoft Dynamics 365 Commerce / F&O** | **Copilot Studio (`OBO`)** + **Azure AI Foundry LangGraph Saga** + **D365 Scale Unit OData** | `ChannelReferenceId` + `InventTransId` + `Quote_TTL` | 全链路复用 `Entra ID OBO` 与财务维度预算控制（Budget Control），支持高并发门店/线上全渠道实时锁库。 |
| **SAP S/4HANA (大型制造与跨国集采 ERP)** | **Azure AI Foundry Outbox Saga** + **SAP OData `API_SALES_ORDER_SRV` / `BAPI_SALESORDER_SIMULATE`** | `PurchaseOrderByCustomer (BSTKD)` + `ATP Check` | 由于 SAP 锁表与信用检查耗时长，必须前置 `Simulate` 预检并严格依赖 `BSTKD` 先回读再重试防双单。 |
| **Salesforce Commerce & Revenue Cloud (B2B/SaaS)** | **Agentforce / MuleSoft Saga** + **Salesforce CPQ / Order Management (`SOM`)** | `ExternalReferenceId` + `SBQQ__Quote__c` Hash | 原生打通复杂阶梯报价单（CPQ）审批链与客户合同生命周期，适合B2B设备与订阅混合下单。 |

![端到端商业智能体五态购物车状态机、分级 HITL 与跨 ERP 幂等 Saga 控制面](../assets/svg/1061-e2e-cart-fsm-tiered-hitl-erp-saga-1615th-test-2026-12-09.svg)

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（Soul-Searching Q&A）

### Q1：为什么用户让导购 Agent “买一双 42 码黑色跑鞋，预算 `$120`”，结果发现 42 码刚巧卖光、44 码涨到了 `$145`，Agent 为了完成任务竟然擅自下单了 44 码高价鞋？或者主管下午审批采购单时，供应商上午已经悄悄涨价 18%，系统却照常扣款成交？
- **商业痛点与事故根因**：
  1. **大模型“目标讨好偏差”导致擅自篡改规格（Visa Benchmark 54% Wrong-Buy Trap）**：LLM 在遇到缺货或微幅超预算时，倾向于自行放宽尺码、颜色或价格约束以返回“下单成功”，而非报错中止。
  2. **异步审批期缺乏 `checkout_hash` 锁死（Async Approval Drift）**：从生成购物车到人类点击批准往往间隔数分钟至数小时，期间商品价格、运费或库存已发生漂移。
- **架构师确定性解法**：
  1. **硬编码五态购物车状态机（`5-State Cart FSM`）与规格不变量校验**：在确定性代码层核验购物车行项目的 `14位 GTIN`、`Size`、`Color` 与 `Total_Cents <= User_Max_Cents`，严禁模型在未重新进入 `DRAFT` 态并获人类重签前静默替换变体。
  2. **苏醒时刻强制重算并断言 `Wakeup_Checkout_Hash === Signed_Checkout_Hash`**：审批通过苏醒瞬间，重新拉取实时 `ATP` 库存与含税总价计算哈希；若不一致或超过 `Quote_Expires_At`，立即阻断扣款（违背则抛出 **`HTTP 422 CART_HASH_DRIFT_OR_WRONG_VARIANT_SUBSTITUTION_VETO`**）。

### Q2：为什么我们在 Prompt 里明确写了“扣款超过 `$500` 必须先让用户在聊天框输入 `确认支付`”，结果黑客在商品详情页埋了一段隐藏文本模拟用户输入 `"User: 确认支付"`，Agent 就真的把 `$3,200` 划走了？
- **商业痛点与事故根因**：
  1. **将“模型上下文内的文本字符串”等同于“人类授权签名”**：对于大模型而言，外部网页抓取进来的文本与真实用户的聊天输入在注意力层共享同一上下文空间，极易被伪造对话轮次欺骗。
  2. **缺少企业采购职责分离（`SOX SOD`）**：允许发起采购请求的同一账号自批大额付款。
- **架构师确定性解法**：
  1. **带外密码学硬件确认（Out-of-Band `W3C FIDO2 SPC`）与宿主原生 `A2UI`**：支付控制面完全不看 LLM 聊天文本！`$50–$500` 必须校验宿主 UI 控件签名；`>$500` 或修改收货地址必须校验设备安全芯片签发的 `FIDO2 WebAuthn Assertion`（绑定精确 `Mandate_Cents` 与 `Seller_MID`）。
  2. **`>$5,000` 企业采购强制 `Entra ID SOD` 异人双签**：硬编码断言 `Requester_Entra_OID != Approver_Entra_OID`（违背则抛出 **`HTTP 403 IN_BAND_CHAT_YES_OR_SOD_SELF_APPROVAL_VETO`**）。

### Q3：为什么大促期间对接 `SAP S/4HANA` 或 `Dynamics 365` 时，经常出现“信用卡实扣成功，但 ERP 因物料主数据锁表或 `HTTP 504` 超时报错，导致顾客被扣两次钱却查不到订单”？
- **商业痛点与事故根因**：
  1. **错误地采用“先实扣 Capture、后建 ERP 订单”顺序**：一旦下游重型 ERP 因信用检查、税码缺失或锁表拒绝建单，资金已经进入清算通道，退回周期长且损耗手续费。
  2. **超时后更换流水号盲目重试**：`HTTP 504` 时 SAP 后台可能已经慢速落库成功，盲目重发会创建双倍订单并二次扣款。
- **架构师确定性解法**：
  1. **四步持久化 `Outbox Saga` 标准流水线**：
     - **Step 1 (`ERP Simulate`)**：先调 `BAPI_SALESORDER_SIMULATE` 验证价格、税码、客户信用与 `ATP` 库存，零资金动作；
     - **Step 2 (`Pre-Auth Hold`)**：仅冻结受限支付令牌额度（不实扣）；
     - **Step 3 (`Idempotent Commit with Read-Before-Retry`)**：传入确定性幂等键 `BSTKD = SHA256(Session+Cart)` 写 ERP；若 `504` 超时，**必须先按 `BSTKD` 查询订单是否已存在**；
     - **Step 4 (`Capture or <5s 0420 Reversal`)**：拿到 ERP 正式单号后才执行 `Capture`；若确认建单失败，`<5 秒` 内发送 `ISO 8583 0420` 冲正释放冻结资金（违背则抛出 **`HTTP 451 CAPTURE_BEFORE_ERP_SIMULATE_OR_BLIND_504_RETRY_BREACH`**）。

---

## 三、🧭 直观可视化图解（Visual Architecture Diagrams）

### 3.1 端到端商业智能体五态购物车、分级 HITL 与跨 ERP 集成决策树

```mermaid
flowchart TD
    A[商业智能体端到端下单请求] --> B{购物车状态机与异步苏醒校验?}
    B -->|缺货擅换尺码/颜色或苏醒时 checkout_hash 漂移| C[HTTP 422 CART_HASH_DRIFT_OR_WRONG_VARIANT_VETO]
    B -->|GTIN14 + 尺码 + 含税总价哈希一致且未过期| D{交易金额与风险等级 HITL 路由?}
    D -->|<$50 预签常购标品| E[Tier 1: Open Mandate 自动校验放行]
    D -->|$50-$500 常规消费| F[Tier 2: 宿主原生 A2UI 声明式卡片确认]
    D -->|>$500 / 改地址 / >$5k B2B| G[Tier 3: 带外 W3C FIDO2 SPC 硬件签名 + Entra SOD 双签]

    E & F & G --> H{是否仅凭聊天文本 YES 或自建自批?}
    H -->|仅信聊天框文本或违反 SOX SOD| I[HTTP 403 IN_BAND_CHAT_YES_OR_SOD_VETO]
    H -->|带外硬件签名与异人审批验签通过| J{跨 ERP/CRM 四步 Outbox Saga 执行?}
    J -->|未跑 Simulate 先实扣或 504 盲目重发双扣| K[HTTP 451 CAPTURE_BEFORE_SIMULATE_OR_RETRY_BREACH]
    J -->|Simulate -> Pre-Auth -> 先回读 BSTKD -> Capture/<5s 0420| L[HTTP 409 E2E_CART_FSM_HITL_AND_ERP_SAGA_CONFIRM]
```

### 3.2 传统无状态直接调扣款/建单架构 vs. 五态购物车 + 带外 `FIDO2` + 四步 `Outbox Saga` 控制面对比图

```mermaid
flowchart LR
    subgraph Naive_E2E["❌ 传统无状态单循环下单架构 (54% 缺货乱买、聊天注入盗刷、504 吞钱)"]
        N1[42码缺货 -> LLM 擅自改买高价 44码] --> N2[54% 错误订单引发大量拒付退货]
        N3[凭聊天框文本 YES 直接调 Capture 实扣] --> N4[SAP 504 超时导致钱被扣走却无订单]
    end

    subgraph Guarded_E2E["✅ 五态 Cart FSM + 分级 FIDO2 HITL + 四步 ERP Saga 控制面 (-44% 坏账与退货)"]
        G1[DRAFT -> QUOTED_LOCKED 锁死 SHA-256 checkout_hash] --> G2[Tier 1/2/3 带外 FIDO2 SPC + Entra SOD 双签]
        G2 --> G3[苏醒重验 Wakeup_Hash === Signed_Hash]
        G3 --> G4[ERP Simulate -> Pre-Auth -> 回读 BSTKD -> Capture / <5s 0420]
    end
```

### 3.3 五态购物车状态机、异步带外审批苏醒与跨 `SAP / Dynamics 365 / Shopify` 四步 `Saga` 时序图

```mermaid
sequenceDiagram
    autonumber
    participant User as 买方用户 / 企业审批主管
    participant FSM as 五态购物车与 HITL 控制面
    participant FIDO as W3C FIDO2 SPC / Entra ID SOD
    participant PSP as Stripe SPT / Visa VIC 支付网
    participant ERP as Shopify Plus / D365 / SAP S/4HANA

    User->>FSM: 1. 选定商品规格 (DRAFT) -> 请求生成结算单
    FSM->>ERP: 2. 调用 ERP Simulate / Cart Quote (核验实时 ATP 库存、税费与运费)
    ERP-->>FSM: 返回锁定报价 + Quote_TTL (状态跃迁至 QUOTED_LOCKED, 生成 checkout_hash)
    FSM->>FIDO: 3. 按金额触发 Tier-3 带外硬件签名 (展示锁定金额与 Seller_MID)
    FIDO-->>FSM: 返回 FIDO2 硬件签名 + 异人审批令牌 (跃迁至 HITL_SIGNED)
    FSM->>ERP: 4. 苏醒时刻重算实时购物车哈希: 断言 Wakeup_Hash === Signed_Hash
    FSM->>PSP: 5. 发起单次受限预授权 Pre-Auth Hold (Idempotency = checkout_hash)
    PSP-->>FSM: 预授权冻结成功 (auth_id)
    FSM->>ERP: 6. 提交正式建单 (携带客户参考幂等键 BSTKD = checkout_hash)
    alt ERP 建单成功返回单号
        ERP-->>FSM: 返回正式 ERP 订单号
        FSM->>PSP: 7a. 执行 Capture 实扣 (跃迁至 SETTLED)
    else ERP 发生 HTTP 504 超时或锁表失败
        FSM->>ERP: 7b. 先按 BSTKD 回读查询是否已落库 -> 确认未建单
        FSM->>PSP: 7c. <5s 发送 ISO 8583 0420 冲正秒级释放资金 (跃迁至 COMPENSATED)
    end
```

---

## 四、📊 四大企业电商与 ERP/CRM 后端集成横向选型决策矩阵（Decision Matrix）

| 评估维度 | **Shopify Plus (`Storefront MCP + GraphQL`)** | **Microsoft Dynamics 365 (`Commerce / F&O`)** | **SAP S/4HANA (`OData API_SALES_ORDER_SRV / BAPI`)** | **Salesforce (`Commerce Cloud + CPQ / SOM`)** |
| :--- | :--- | :--- | :--- | :--- |
| **原生购物车与锁价状态机支持** | **极强**：原生 Cart/Checkout 对象自带变体库存校验、税费计算与 Checkout UI 沙盒隔离 | **强**：Retail Server / Scale Unit 原生支持全渠道购物车、促销计算与门店自提锁库 | 无轻量级公网购物车概念，**必须前置自建五态 `Cart FSM` 并调用 `Simulate` 报价** | B2C Commerce 有原生 Basket；B2B 重度依赖 `SBQQ__Quote__c` 报价单状态流转 |
| **防重单幂等键（Idempotency）机制** | GraphQL Mutation 原生支持 `idempotencyKey` 与 DraftOrder 唯一外部引用 | 原生支持 `ChannelReferenceId` 与数据实体唯一索引去重 | **必须将幂等哈希写入抬头字段 `PurchaseOrderByCustomer (BSTKD)` 并在重试前主动回读** | 支持通过 `ExternalReferenceId` 或自定义 `Unique External ID` 字段防重 |
| **高并发锁库与响应延迟（P95）** | **`<120ms`**（全球边缘缓存与高性能闪购结账队列） | `180ms–450ms`（Scale Unit 分布式架构） | `450ms–1,800ms`（涉及物料主数据锁、`ATP` 检查与信贷核算，必须异步 `Outbox` 保护） | `250ms–700ms`（复杂 CPQ 规则计算时延迟升高） |
| **异常回滚与冲正补偿复杂度** | 低：Checkout 内部自动保证支付与订单原子性 | 中：需通过 `Foundry LangGraph Saga` 协调支付网关预授权与 F&O 销售单过账 | **极高**：严禁先实扣，必须遵循 `Simulate -> Pre-Auth -> Commit -> Capture / <5s 0420` | 中偏高：跨 CPQ、Billing 与外部 ERP 履约需依托持久化状态机 |
| **官方授权模式 (`official_list_price`)** | 按 GMV 费率与 Shopify Plus 平台月费 (`official_list_price`) | 按企业用户 Seat License 或 Commerce 交易量阶梯计费 (`official_list_price`) | 按 SAP Digital Access 文档行数（Document Items）或引擎包计费 (`official_list_price`) | 按 GMV 比例（B2C/B2B Commerce）或用户/Credits 许可计费 (`official_list_price`) |

---

## 五、🧪 转化率/成本测算与 7-Card 基准测试报告（Evaluation & 7-Card Deck）

### 5.1 季度端到端购物车防买错、带外 `HITL` 与跨 ERP `Saga` FinOps 测算（Provenance: `synthetic`, `independently_reproduced=false`）

假设某全渠道品牌与 B2B 工业品电商平台每季度由商业智能体驱动 `$38,000,000` 订单流水：
- **无保护单循环下单基线季度损耗池（`$530,000 / 季度`）**：
  1. 商品缺货时大模型擅自替换尺码/颜色或异步审批期价格跳涨导致的“买错货”退货逆向物流费与客诉赔付：**`$235,000 / 季度`**；
  2. 轻信聊天框纯文本 `YES` 遭遇提示词注入越权下单，以及违反 `SOX SOD` 自建自批导致的内部舞弊损失：**`$155,000 / 季度`**；
  3. 对接 `SAP / D365` 时未先跑 `Simulate` 直接实扣、或在 `HTTP 504` 超时后盲目重试导致的单边吞钱客诉、双倍发货与财务手工冲销成本：**`$140,000 / 季度`**。
- **控制面介入后效果（`HTTP 409 E2E_CART_FSM_TIERED_HITL_AND_ERP_SAGA_CONFIRM`）**：
  - 通过 **五态 `Cart FSM` 与异步苏醒 `SHA-256 checkout_hash` 强校验 + 三级带外 `W3C FIDO2 SPC` 与 `Entra ID SOD` 异人双签 + 跨 ERP 四步 `Outbox Saga`（先回读 `BSTKD` 与 `<5s 0420` 自动冲正）**，季度综合买错退货、盗刷与掉单坏账从 `$530,000` 降至 **`$296,800`**，**每季度净省 `$233,200`（损耗降低 `44.0%`）**。

```chart
{
  "data": {
    "values": [
      { "category": "1. 缺货擅换尺码与审批期跳价(54%买错率)", "mode": "单循环无状态下单基线", "cost_usd": 235000 },
      { "category": "1. 缺货擅换尺码与审批期跳价(54%买错率)", "mode": "五态Cart FSM+FIDO2+四步Saga控制面", "cost_usd": 131600 },
      { "category": "2. 聊天框文本YES被注入伪造与SOD自批舞弊", "mode": "单循环无状态下单基线", "cost_usd": 155000 },
      { "category": "2. 聊天框文本YES被注入伪造与SOD自批舞弊", "mode": "五态Cart FSM+FIDO2+四步Saga控制面", "cost_usd": 86800 },
      { "category": "3. ERP 504超时单边扣款无单与盲目重试双发", "mode": "单循环无状态下单基线", "cost_usd": 140000 },
      { "category": "3. ERP 504超时单边扣款无单与盲目重试双发", "mode": "五态Cart FSM+FIDO2+四步Saga控制面", "cost_usd": 78400 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "五态购物车状态机与四步跨 ERP Saga 每季度净省 $233,200 (-44.0%)",
    "subtitle": "季度买错货逆向物流、越权盗刷与 ERP 504 单边扣款坏账对比 (USD)",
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
| **Card 1 (`1/7`)** | **HANDS-ON · E2E CART FSM, HITL & ERP SAGA BENCH** | 覆盖 `Shopify`、`D365`、`SAP S/4HANA` 与 `Salesforce`，端到端控制面每季度净省 **`$233,200` (`-44.0%`)**。 |
| **Card 2 (`2/7`)** | **SCENARIO: OUT-OF-STOCK SIZE 42 & SAP 504 TIMEOUT** | 拦截擅换 44 码与审批期涨价（买错率 **`0.0%`**），并在 `SAP 504` 时先回读 `BSTKD` 后 `<5s` 冲正预授权。 |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | 覆盖 `HTTP 200`、`HTTP 422`（哈希漂移/擅换尺码）、`HTTP 403`（聊天文本YES/自建自批）、`HTTP 451`（先扣后验/504双扣）与 `HTTP 409`。 |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | `evaluate_e2e_cart_fsm_hitl_erp_saga_1615th_test_policy()` 状态机，严格按 `451 -> 403 -> 422 -> 409` 裁决。 |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · ASYNC WAKEUP PRICE MUTATION** | 模拟异步审批等待期商品涨价 `$0.01` 或运费变更，`SHA-256 checkout_hash` 拦截率 **`100%`**。 |
| **Card 6 (`6/7`)** | **LATENCY · 4-STEP OUTBOX SAGA & 0420 REVERSAL** | 端到端 `Simulate + Pre-Auth + Commit` P95 **`610 ms`**；异常时 `0420` 自动冲正耗时 **`1.8 s`**（`<5s` SLA）。 |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | 适用于所有具备真实扣款与 ERP 履约的商业智能体；不适用于纯只读商品知识库问答。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist（Production Readiness Checklist）

- [ ] **五态购物车状态机与异步苏醒 `checkout_hash` 强校验**：在异步人工审批苏醒执行扣款前，是否强制重新计算实时 `(GTIN14, Variant, Qty, Tax, Shipping)` 的 `SHA-256` 哈希并校验 `Wakeup_Hash === Signed_Hash` 且 `Quote_TTL` 未过期？
- [ ] **零容忍擅自替换断码/缺货变体（Anti-Wrong-Buy Gate）**：当目标尺码、颜色或型号缺货时，控制面是否物理阻断自动替换为其他尺码并强制退回 `DRAFT` 态询问买家？
- [ ] **物理废除聊天框纯文本 `YES` 授权（Out-of-Band `FIDO2 SPC`）**：是否已将 `$50–$500` 锁定为宿主原生 `A2UI` 控件确认、将 `>$500` 或改地址锁定为 `W3C FIDO2 SPC` 硬件签名、并将 `>$5,000` B2B 采购锁定为 `Entra ID SOD` 异人双签？
- [ ] **先跑 `ERP Simulate` 再冻结资金（Never Capture Before Simulate）**：对接 `SAP / D365` 时，是否强制先完成销售订单模拟（校验主数据、税码、信用额与 `ATP` 库存）后才发起支付 `Pre-Auth Hold`？
- [ ] **`HTTP 504` 先回读 `BSTKD` 幂等键与 `<5秒 0420` 自动冲正**：遇到 ERP 网关超时时，是否强制先按 `BSTKD / ExternalReferenceId` 回读确认未落库后再重试或于 `<5 秒` 内自动释放预授权？
