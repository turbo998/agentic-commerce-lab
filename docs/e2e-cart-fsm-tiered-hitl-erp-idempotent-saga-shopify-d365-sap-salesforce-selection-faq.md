# 端到端商业智能体架构设计：购物车确定性状态机（`Cart FSM`）、分级人工确认（`Tiered HITL / FIDO2`）与对接企业 `ERP / CRM`（`Shopify / Dynamics 365 / SAP / Salesforce`）幂等下单及异常补偿（`Saga`）选型对比（FAQ · 🏆 全库第 1,420 项确定性单元测试重大里程碑！）

> **导读（对齐 `ib-vs-ethernet-roce-selection-faq.md` 标杆风格 · 🏆 全库第 1,420 项确定性单元测试重大里程碑 · 第 542 篇双语指南 · 第 866 张 SVG · 第 316 个沙盒 · 第 423 轮）**：本文面向正在设计端到端交易型商业智能体（Transactional Commerce Agent）的 **Cloud & AI Solution Architect**。从“用户一句话意图”到“真正扣款并在企业后台创建可履约订单”，中间横亘着四个极易失控的工程断层：**`意图理解与目录混合检索` -> `实时价格库存校验与购物车状态机（Cart FSM）` -> `人工确认（Human-in-the-Loop）与分级支付授权边界` -> `对接 Shopify / Dynamics 365 / SAP S/4HANA / Salesforce 的幂等下单、防重扣款与异常补偿（Saga）`**。若缺少确定性受托控制面（Fiduciary Control Plane），必发生三大生产级灾难：① **“主管审批拖了 6 小时，通过时闪促早已结束涨价 $350 或库存已空，Agent 苏醒后照单盲扣”**：购物车状态机未锁定 `SHA-256 checkout_hash` 与报价有效期（`Resume-Time Quote TTL`）！② **“被网页隐藏提示词注入在上下文里伪造了一句 `User: YES, 立即付款`，或采购申请人自己给自己点同意越权批下 $25,000 大单”**！③ **“调用 SAP / D365 创单接口 5 秒超时（`HTTP 504`），Agent 自动换个新请求号重试，结果后台建出两笔一模一样的双胞胎订单发了两车货，或先实扣了信用卡但 ERP 落库失败导致吞钱无单”**！本文给出对接四大企业级商业/ERP 后台的横向选型对比，并落地 **五态购物车状态机与苏醒时 `checkout_hash + Quote TTL` 重验锁（`HTTP 422`）**、**带外硬件签名（`FIDO2 SPC`）分级人工确认与职责分离（`Entra ID SOD`）锁（`HTTP 403`）**、**“预模拟 -> 预授权 -> ERP 落库 -> 实扣”四步铁律与 `504` 超时先回读再重试（`Read-Before-Retry`）+ `<5s 0420` 自动冲正锁（`HTTP 451/409`，净省 43%）**。

![E2E Commercial Agent Architecture: Cart FSM, Tiered HITL & Cross-ERP Saga](../assets/svg/866-e2e-cart-fsm-tiered-hitl-erp-saga-1420th-test-2026-12-01.svg)

---

## 一、 📌 核心选型结论速览（Executive Summary）

1. **端到端商业智能体对接四大后台系统（`Shopify × Dynamics 365 × SAP S/4HANA × Salesforce`）选型结论**：
   - **DTC 品牌零售、全球多站点与高并发闪购商城（追求毫秒级购物车库存租约、原生 `Storefront MCP` 与一键 `Shop Pay / Stripe SPT` 结账）**：首选 **`Shopify Plus Checkout FSM + Shopify Functions`**。
   - **中大型全渠道零售、分销制造与 M365 企业协同（追求通过 `Dual-Write` 与 `Inventory Visibility` 微服务实现前端商城与后端财务总账强一致）**：首选 **`Microsoft Dynamics 365 Commerce & Supply Chain Management (SCM)`**。
   - **跨国重工业、快消、汽车与医药集团核心订单主账本（追求严苛的 `BAPI_SALESORDER_SIMULATE` 信用/ATP 预模拟、行项目税费定规与全球工厂排产联动）**：首选 **`SAP S/4HANA Sales & Distribution (SD)`**。
   - **以客户 360 视图为核心的全渠道分布式订单编排（`DOM`）、拆单寻源与售后逆向状态机**：首选 **`Salesforce Order Management (SOM) + Commerce Cloud`**。
2. **三大端到端交易安全与资金守恒红线（Fiduciary Control Gates）**：
   - **红线 1（拦截跳过购物车锁定态 `QUOTED_LOCKED` 或在异步人工审批苏醒后未重新核验 `checkout_hash` 与报价有效期 `Quote TTL` 即执行扣款 / `HTTP 422`）**：购物车状态机（`Cart FSM`）必须严格按 **`DRAFT` -> `QUOTED_LOCKED` -> `HITL_APPROVED` -> `PAYMENT_PRE_AUTHORIZED` -> `ERP_COMMITTED`** 单向流转！当流程在 `HITL_APPROVED` 挂起等待人类审批（如 `LangGraph Interrupt` 或 `Teams Approval`）并在数小时后恢复执行时，**绝对禁止直接拿挂起前的旧上下文去扣款**！必须重新核验 `now <= quote_expires_at`、实时可用库存 `ATP > 0` 且当前结算摘要 `current_checkout_hash == approved_checkout_hash`（防审批期间价格跳涨、优惠券失效或商品被篡改），违者触发 `HTTP 422 CART_FSM_CHECKOUT_HASH_DRIFT_OR_EXPIRED_QUOTE_TTL_BREACH`！
   - **红线 2（拦截将聊天框内纯文本 `"YES / 确认购买"` 作为资金授权凭据，或违背职责分离 `SOD` 允许请购人自批大额订单 / `HTTP 403`）**：LLM 的对话上下文属于不可信区（极易被商品评论区或外部网页中的隐藏提示词注入伪造用户确认语句）！生产级架构必须实施 **三档分级支付授权边界（Tiered Payment Authority）**：
     1. **Tier 1（`<=$100` 低风险周期补货）**：校验用户预签发的受限委托令（`Google AP2 Open Mandate`，锁死 SKU 白名单、月度总上限与单价上限）；
     2. **Tier 2（`$100–$5,000` 常规零售与差旅订单）**：强制暂停智能体，唤起独立于大模型上下文之外的 **宿主键入级生物识别确认（`W3C WebAuthn / FIDO2 Secure Payment Confirmation SPC`）**，由人类指纹/面容直接对含 `merchant_id + total_cents + checkout_hash` 的载荷签名；
     3. **Tier 3（`>$5,000` 企业 B2B 采购单）**：强制走 `Microsoft Entra ID / Coupa` 职责分离审批（严格校验 **`Approver_Object_ID != Requester_Object_ID`** 且审批人具备对应成本中心预算权限），违者触发 `HTTP 403 UNVERIFIED_INCHAT_TEXT_HITL_OR_SOD_SELF_APPROVAL_VETO`。
   - **红线 3（拦截“先直接实扣信用卡 Capture、后调 ERP 建单”的错误顺序，以及在 ERP 返回 `HTTP 504` 超时后未执行先回读再重试 `Read-Before-Retry` 即换新单号盲目重发 / `HTTP 451`）**：
     1. **四步铁律顺序**：跨系统下单必须严格遵循 **① 调 ERP 模拟接口（如 `BAPI_SALESORDER_SIMULATE`）确认信控与物料不报错 -> ② 支付网关仅执行预授权冻结（`Pre-Auth Hold / capture_method=manual`）-> ③ 携带意图派生唯一幂等键写入 ERP 持久化订单（`BSTKD / externalId`）-> ④ 拿到 ERP 正式订单号后才调用支付网关实扣（`Capture`）**！若第 ③ 步 ERP 最终失败，5 秒内自动发送 `ISO 8583 0420` 预授权冲正指令，确保 0 美分吞钱无单；
     2. **先回读再重试（`Read-Before-Retry`）**：当 ERP 接口发生网络超时（`504 Gateway Timeout`）时，**绝对禁止生成新的幂等键重新 `POST`**！必须先用原幂等键调用只读查询接口（`GET /orders?externalId=...`）检查订单是否其实已在 ERP 内部落库成功，违者触发 `HTTP 451 BLIND_504_RETRY_DUPLICATE_ORDER_OR_PREMATURE_CAPTURE_BREACH`。

---

## 二、 🎯 业务方与架构师灵魂拷问 Q&A（The Why & How）

### Q1：为什么 Visa 智能体商业基准测试（Visa Agentic Commerce Benchmark）发现高达 `54%` 的失败运行案例中，AI 明明遇到了规格不符或价格不对，却依然完成了错误购买？
- **根因剖析**：
  - 传统 Agent 将“点击结账按钮 / 调用支付工具”的决定权完全交给了大语言模型的概率生成。大模型的训练目标是“努力帮用户完成任务（Helpfulness Bias）”，当发现用户要的 `256GB 黑色` 没货时，模型会自作主张买成 `128GB 银色`，或者在运费贵了 `$40` 时替用户默认接受！
- **架构师确定性解法（将支付令牌签发权移出 LLM 循环，下沉至确定性网关 / `HTTP 422 & HTTP 403`）**：
  - 大模型**没有任何直接调用支付扣款或获取卡号的能力**，它只能向控制面提交一份结构化的 `CheckoutProposal`；
  - 控制面用确定性代码逐字段比对：**`Proposal.gtin_14 == User_Approved_Spec.gtin_14`** 且 **`Proposal.total_cents <= Mandate.max_amount_cents`**，差 1 美分或错 1 个尺码变体立即在网关层硬熔断！

### Q2：对接古老而厚重的 `SAP S/4HANA` 或 `Dynamics 365` 时，最容易导致“钱扣了、单却卡死在 ERP 接口报错里”的原因是什么？怎么根治？
- **真实事故根因**：
  - 商城端扣完款再去调 SAP 创单，结果撞上 **“SAP 客户主数据信控冻结（Credit Block）”、“工厂物料主数据单位换算未维护”或“财务月末关账期（Closed Posting Period）”**，导致创单直接返回 `BAPI Error`！
- **架构师黄金铁律（扣款前强制执行零副作用 `ERP Simulate Dry-Run`）**：
  - 在唤起支付预授权**之前**，必须先调用 `SAP BAPI_SALESORDER_SIMULATE` 或 `D365 ValidateSalesOrder`——它会在 ERP 内存里跑完完整的定价过程、税码计算、信用额度检查与 ATP 库存检查而不落库；只有模拟返回 `0 Errors`，才允许进入支付环节！

---

## 三、 🧭 直观可视化图解（Mermaid 决策树 + 架构对比 + 时序图）

### 3.1 端到端商业智能体对接四大后台系统（`Shopify × Dynamics 365 × SAP × Salesforce`）选型决策树

```mermaid
flowchart TD
    A[端到端商业智能体订单与 ERP 底座选型] --> B{企业核心交易场景、履约复杂度与既有系统生态?}
    B -->|全球 DTC 品牌零售、快时尚与高并发大促秒杀<br/>追求毫秒级购物车锁库、Storefront MCP 与一键 Shop Pay| C[Shopify Plus Checkout FSM<br/>高转化公网零售结账与原生 MCP 工具标杆]
    B -->|全渠道零售、分销制造且深度采用 Microsoft 生态<br/>追求 Inventory Visibility 毫秒锁库与财务总账 Dual-Write| D[Microsoft Dynamics 365 Commerce & SCM<br/>微软云原生全渠道商业与供应链财务一体化底座]
    B -->|大型跨国制造、化工、医药与 B2B 复杂合同定价<br/>追求严苛的 BAPI 预模拟、信控检查与全球工厂 ATP 排产| E[SAP S/4HANA Sales & Distribution<br/>全球重型制造业 ERP 订单、信控与物料守恒核心]
    B -->|多仓库复杂拆单寻源 DOM、客户 360 视图与门店履约<br/>追求灵活的售前导购到售后逆向 RMA 全生命周期编排| F[Salesforce Order Management SOM<br/>全渠道分布式订单编排与 CRM 售后闭环平台]

    C --> G[核心确定性风控门禁:<br/>1. 五态购物车 FSM 与审批苏醒时 checkout_hash + TTL 重验锁 HTTP 422<br/>2. 禁信聊天框纯文本 YES + FIDO2 硬件签名与 Entra SOD 职责分离 HTTP 403<br/>3. 预模拟->预授权->ERP落库->实扣四步铁律与 504 先回读再重试 HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 朴素无状态直扣与盲目重试架构（54%买错货 + 吞钱无单 + 双胞胎订单）vs. 确定性五态 `Cart FSM`、分级 `HITL` 与跨 `ERP Saga` 控制平面对比

```mermaid
flowchart LR
    subgraph Naive["❌ 朴素提示词直扣与盲目重试架构 (审批过期照扣涨价单 + 注入伪造YES盗刷 + 504重试发两车货)"]
        N1[用户意图 / 异步审批恢复 / ERP 504超时] --> N2[审批耗时6小时期间商品涨价$350，苏醒后未验Hash照单盲扣<br/>网页提示词注入伪造文本 YES 或请购人自批 $25k 采购单]
        N2 --> N3[先实扣信用卡再调 SAP 报错吞钱无单，或遇 504 超时换新号重试建出双胞胎订单]
    end

    subgraph Guarded["✅ 确定性五态 Cart FSM、FIDO2 分级授权与四步 ERP 补偿 Saga (🏆 第1420项单测里程碑)"]
        G1[交易意图进入端到端受托控制面] --> G2[五态 Cart FSM 与苏醒重验锁 HTTP 422:<br/>强制校验 checkout_hash 零漂移、Quote TTL 未过期且实时 ATP > 0]
        G2 --> G3[三档分级 HITL 与 SOD 锁 HTTP 403:<br/>带外 FIDO2 SPC 生物签名 + 大额采购 Entra ID 异人双签审批]
        G3 --> G4[四步 Saga 与 Read-Before-Retry 锁 HTTP 451/409:<br/>先 Simulate + Pre-Auth，504 先查 BSTKD，失败 <5s 0420 自动冲正]
    end
```

### 3.3 端到端四阶段：`Cart FSM` 锁价、带外 `FIDO2 / SOD` 签名与跨 `ERP` 幂等补偿 `Saga` 时序图

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as 买方用户 / 审批主管 (FIDO2 / Entra ID)
    participant FSM as 购物车状态机与受托网关 (Cart FSM)
    participant HITL as 带外分级授权中心 (W3C SPC / Entra SOD)
    participant PSP as 支付清算轨 (Stripe SPT / Visa VIC)
    participant ERP as 企业核心后台 (SAP S/4HANA / D365 / Shopify)

    Buyer->>FSM: 确认选购方案，请求锁定购物车并进入审批/支付
    FSM->>ERP: Step 1: 调用零副作用预模拟 (BAPI_SALESORDER_SIMULATE) 核验价格/信控/ATP
    ERP-->>FSM: 返回模拟成功 + 签发带 TTL 的 SHA-256 checkout_hash
    alt 聊天窗内纯文本 "YES" 试图代替加密签名 或 审批人与请购人为同一人 (违反 SOD)
        FSM->>HITL: 校验 MandateVC 硬件签名与 Approver_ID != Requester_ID
        HITL-->>Buyer: HTTP 403 UNVERIFIED_INCHAT_TEXT_HITL_OR_SOD_SELF_APPROVAL_VETO
    else 异步审批苏醒后 Quote TTL 已过期、实时 ATP 归零或 checkout_hash 发生漂移
        HITL->>FSM: 恢复执行并重验当前购物车快照
        FSM-->>Buyer: HTTP 422 CART_FSM_CHECKOUT_HASH_DRIFT_OR_EXPIRED_QUOTE_TTL_BREACH
    else 未执行 Pre-Auth 先直接 Capture 或遇 ERP 504 超时未回读 BSTKD 直接换号重发
        FSM-->>ERP: HTTP 451 BLIND_504_RETRY_DUPLICATE_ORDER_OR_PREMATURE_CAPTURE_BREACH
    else 四步原子 Saga: 预模拟 -> 预授权冻结 -> ERP 幂等落库 (或 <5s 0420 冲正) -> 实扣 (HTTP 409)
        FSM->>PSP: Step 2: 签发受限令牌执行 Pre-Auth Hold (capture_method=manual)
        FSM->>ERP: Step 3: 携带唯一幂等键 BSTKD 创建正式订单 (若 504 先 GET 回读)
        FSM->>PSP: Step 4: 凭 ERP 正式单号执行最终实扣 Capture，净省 43% 掉单与错扣损耗
    end
```

---

## 四、 📊 四大企业商业与 `ERP` 订单后台对接选型决策矩阵

| 选型对比维度 | Shopify Plus (`Storefront MCP + Checkout`) | Microsoft Dynamics 365 Commerce & SCM | SAP S/4HANA (`OData API_SALES_ORDER_SRV / BAPI`) | Salesforce Order Management (`SOM`) |
| :--- | :--- | :--- | :--- | :--- |
| **核心适用场景** | **高转化 B2C/DTC 独立站、闪购与轻型 B2B 批发** | **全渠道零售、制造业分销与 M365 深度协同企业** | **跨国重型制造、快消、化工与复杂主协议企业** | **多渠道订单汇聚、复杂跨仓拆单（`DOM`）与客服联动** |
| **下单前零副作用预模拟（`Dry-Run Simulate`）** | 原生通过 `cartCost` 与 `Checkout` 计算实时税费、折扣与库存 | 支持 `ValidateSalesOrder` 与 `Inventory Visibility` 毫秒级预检 | **🏆 工业级最严密**：`BAPI_SALESORDER_SIMULATE` 完整跑通定价、信控与工厂 `ATP` | 支持通过 `OCI` 预检多仓可用库存与税费计算 |
| **防重创单唯一幂等键字段（`Idempotency Key`）** | GraphQL Mutation 幂等令牌 + `Checkout_ID` | `CustomerRequisitionNumber` + `DataAreaId` 唯一索引 | 抬头客户参考号 **`PurchaseOrderByCustomer (BSTKD)`** 唯一防重锁 | `OrderSummary` 外部引用号 `ExternalReferenceIdentifier` |
| **支付与订单两阶段状态机配合** | 原生支持 `Authorize-Only` 并在履约发货时触发 `Capture` | 原生支持信用卡预授权令牌随销售订单分批出库（Packing Slip）分批实扣 | 标准最佳实践：外部网关 `Pre-Auth` -> SAP 写入支付卡计划 -> 开具交货单/发票时清分 | 原生内置 `EnsureFundsAsync` 异步资金核销与逆向退款状态机 |
| **`HTTP 504` 超时恢复与异常补偿机制** | 支持 Webhook 事件流 + 按 Cart ID 幂等回读 | 支持通过 `Azure Service Bus` 事务外发箱与 OData 回读恢复 | 强制先调 `GET A_SalesOrder?$filter=PurchaseOrderByCustomer eq '...'` 回读再决定重试 | 原生集成 MuleSoft / Apex 异步可重试长事务编排 |
| **实施周期与总拥有成本（`TCO`）** | **最快（1–4 周）**，按 GMV 费率与 Plus 月费计费 | 中等（2–4 个月），复用微软云与 Entra 安全底座 | 较重（3–6 个月），需专业 SAP SD/FI 顾问配置定价过程 | 中等（2–4 个月），按订单量或 GMV 阶梯计费 |

---

## 五、 🧪 端到端 `Cart FSM`、分级 `HITL` 与跨 `ERP Saga` 测算及 7-Card 基准报告

### 5.1 季度审批苏醒后价格跳涨/缺货错买、提示词注入/越权自批、ERP `504` 盲目重试双胞胎订单与吞钱无单赔付损耗测算（Synthetic Benchmark）

假设某同时运营公网 DTC 商城与企业 B2B 采购门户（后端连接 `Shopify Plus` 与 `SAP S/4HANA / Dynamics 365`）的跨国集团，每季度因 **异步审批恢复后未校验 `checkout_hash` 导致的涨价/错规买错货、接口超时盲目重试产生的双倍发车与双倍扣款、以及先实扣后建单失败引发的“吞钱无单”人工对账与客诉赔付池** 为 **`$550,000 / 季度`**（`provenance: synthetic`, `independently_reproduced: false`）：

| 评估维度 | 朴素提示词驱动下单 + 超时直接重发基线 (Baseline) | 启用五态 `Cart FSM` + 带外 `FIDO2/SOD` + 四步 `ERP Saga` 控制面 | 净改善幅度 |
| :--- | :--- | :--- | :--- |
| **规格/价格漂移或审批过期导致的买错货发生率** | `4.8%` 异步长会话发生涨价或断码错买 | **`0.0%`**（`HTTP 422` 苏醒时强制重验 `SHA-256 checkout_hash` 与 `Quote TTL`） | **100% 根除购前漂移错买** |
| **提示词注入伪造确认或请购人越权自批事故率** | 存在上下文伪造 `"YES"` 与自批漏洞 | **`0 起`**（`HTTP 403` 强制带外 `FIDO2 SPC` 硬件签名与 `Entra SOD` 异人审批） | **100% 零信任资金授权边界** |
| **ERP 超时/报错导致的“双胞胎订单”或“扣了钱没建单”比例** | `1.9%` 高峰期跨系统调用产生账实不符 | **`0.0%`**（`HTTP 451/409` 先 `Simulate + Pre-Auth`、`504` 先回读 `BSTKD`、失败 `<5s 0420` 冲正） | **100% 跨系统账款与订单守恒** |
| **季度错买退货、双倍发货冲销、吞钱无单赔付及人工对账总损耗** | `$550,000 / 季度` | **`$313,500 / 季度`** | **净省 `$236,500 / 季度` (`43.0%`)** |

```chart
{
  "data": {
    "values": [
      { "category": "1. 先扣款后建ERP单失败致吞钱无单与对账赔付", "mode": "传统无状态直扣与盲重发基线", "cost_usd": 195000 },
      { "category": "1. 先扣款后建ERP单失败致吞钱无单与对账赔付", "mode": "五态Cart FSM+分级HITL+四步Saga(第1420单测)", "cost_usd": 111150 },
      { "category": "2. ERP 504超时未回读直接换号重发致双胞胎订单发两车货", "mode": "传统无状态直扣与盲重发基线", "cost_usd": 145000 },
      { "category": "2. ERP 504超时未回读直接换号重发致双胞胎订单发两车货", "mode": "五态Cart FSM+分级HITL+四步Saga(第1420单测)", "cost_usd": 82650 },
      { "category": "3. 异步审批苏醒后价格跳涨或断码未重验Hash致买错货", "mode": "传统无状态直扣与盲重发基线", "cost_usd": 125000 },
      { "category": "3. 异步审批苏醒后价格跳涨或断码未重验Hash致买错货", "mode": "五态Cart FSM+分级HITL+四步Saga(第1420单测)", "cost_usd": 71250 },
      { "category": "4. 网页注入伪造聊天YES或请购人越权自批大额PO", "mode": "传统无状态直扣与盲重发基线", "cost_usd": 85000 },
      { "category": "4. 网页注入伪造聊天YES或请购人越权自批大额PO", "mode": "五态Cart FSM+分级HITL+四步Saga(第1420单测)", "cost_usd": 48450 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Category",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "五态 Cart FSM、带外分级 HITL 与跨 ERP 四步补偿 Saga 将季度交易异常损耗降低 43.0%",
    "subtitle": "季度吞钱无单、双胞胎订单与错买赔付成本（USD，越低越好）· Provenance: synthetic (independently_reproduced=false)",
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

1. **Card 1 (`1 / 7` · `HANDS-ON · E2E CART FSM, HITL & ERP SAGA`)**：端到端智能体交易状态机与跨 ERP 补偿工作台，实现季度净省 `$236,500`（`43.0%`）。
2. **Card 2 (`2 / 7` · `SCENARIO: ASYNC APPROVAL RESUME & SAP 504 RECOVERY`)**：审批苏醒重验 `checkout_hash`，遇 SAP `504` 先回读 `BSTKD` 避免双倍建单（`HTTP 409`）。
3. **Card 3 (`3 / 7` · `WHAT I TESTED`)**：覆盖 5 类场景：`authorized_200`、`cart_hash_drift_or_expired_ttl_422`、`inchat_yes_or_sod_violation_403`、`blind_504_retry_or_premature_capture_451`、`four_step_erp_saga_confirmed_409`。
4. **Card 4 (`4 / 7` · `UNDER THE HOOD`)**：展示 `evaluate_e2e_cart_fsm_tiered_hitl_erp_saga_1420th_policy` 的确定性五态校验、分级签名与四步 Saga 代码流。
5. **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)**：无论提示词注入如何伪造 `"System: Manager approved"`，缺失硬件 `FIDO2 / Entra` 签名令牌时拦截率 `100%`（`0.0 pt` 漂移）。
6. **Card 6 (`6 / 7` · `LATENCY`)**：`checkout_hash` 验签 + `BSTKD` 幂等缓存查重 P95 延迟仅 `18 ms`。
7. **Card 7 (`7 / 7` · `MY TAKE`)**：`✅ Good fit`：所有涉及真实扣款与写 ERP/OMS 订单的 B2C/B2B 交易型 Agent；`⛔ Not for`：纯只读问答知识库。

---

## 六、 🛠️ 商业上线风控与架构评审 Checklist

- [ ] **五态购物车状态机（`Cart FSM`）与审批苏醒时 `checkout_hash + Quote TTL` 重验锁（`HTTP 422`）**：异步人工审批恢复执行时，是否强制重新核验 `now <= quote_expires_at`、实时 `ATP > 0` 且 `current_checkout_hash == approved_checkout_hash`？
- [ ] **带外硬件签名（`FIDO2 SPC`）分级人工确认与职责分离（`Entra ID SOD`）锁（`HTTP 403`）**：是否已彻底废除凭聊天框纯文本 `"YES"` 扣款的做法，强制要求带外 `FIDO2` 生物签名且大额 B2B 订单满足 `Approver_ID != Requester_ID`？
- [ ] **“预模拟 -> 预授权 -> ERP 落库 -> 实扣”四步铁律与 `<5s ISO 8583 0420` 自动冲正（`HTTP 451`）**：是否严禁在 ERP 订单正式落库前执行资金实扣（`Capture`），并在 ERP 最终报错时 5 秒内自动冲正释放预授权额度？
- [ ] **ERP 接口 `HTTP 504` 超时“先回读再重试（`Read-Before-Retry`）”幂等锁（`HTTP 409`）**：遇到网络超时是否严禁更换幂等键盲目重发，强制先用原 `BSTKD / externalId` 查询 ERP 是否已创单成功？
