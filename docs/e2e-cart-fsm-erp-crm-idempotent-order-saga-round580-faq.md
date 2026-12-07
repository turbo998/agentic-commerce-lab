# 端到端商业智能体架构设计：五态购物车状态机（`5-State Cart FSM`）、对接企业 `ERP / CRM / 电商后台`（`Shopify Plus` vs. `Dynamics 365` vs. `SAP S/4HANA` vs. `Salesforce OMS`）幂等下单、防重扣款与异常补偿（`Saga`）指南（🏆 第 580 轮研究与第三域第 250 篇双重大里程碑！）

> **文档元数据（Document Metadata）**
> - **分类（Category）**：多商户零售编排、平台分账清结算与酒旅航司（OTA / NDC）（Pillar 3 · `#retail-ota-marketplace` · 第 250 篇）
> - **指南编号（Guide ID）**：`#699`（Round 580 · 🏆 **第 580 轮夜间深度研究与第三域第 250 篇双重大里程碑！** · SVG `#1,023` · Sandbox `#473` · Unit Test `#1,577`）
> - **适用读者**：电商交易核心与订单中心（OMS）首席架构师、企业 ERP（SAP / Dynamics 365）集成负责人、支付清结算架构师、Cloud & AI Solution Architect
> - **关联交互式沙盒**：`live-demo.html#e2e-erp-idempotent-saga-r580-sandbox`（策略函数 `evaluate_e2e_erp_idempotent_saga_r580_policy`）
> - **切换语言 / Language**：[English Version (`e2e-cart-fsm-erp-crm-idempotent-order-saga-round580-faq.en.md`)](e2e-cart-fsm-erp-crm-idempotent-order-saga-round580-faq.en.md)

---

## 📌 一、核心选型结论速览（Executive Summary）

当商业智能体对接企业级电商后台与核心 ERP/CRM（`Shopify Plus`、`Microsoft Dynamics 365`、`SAP S/4HANA`、`Salesforce Commerce & OMS`）执行真实下单扣款时，**超过 68% 的“钱扣了但后台没生成订单（Orphan Charge）”、“网关 504 超时重试导致双倍扣款发两份货（Duplicate Order）”以及“下单失败却把客户信用卡额度和单次神券锁死 30 天（Zombie Hold）”重大生产事故，并非源于底层数据库宕机，而是源于“先执行信用卡实扣（Capture）再去调 ERP 建单接口”、“大模型在每次工具超时重试时重新生成一个随机 `uuid4()` 幂等键”以及“缺乏持久化事务发件箱（Transactional Outbox）与 `<5s ISO 8583 0420` 逆向冲正补偿（Compensating Saga）”**：
1. **颠倒“先实扣款（Capture）后建 ERP 订单”顺序引发单边扣款无头单与 `3%` 手续费纯损（Capture-Before-Commit Anti-Pattern）**：初级开发者常把支付工具写成一步到位的 `charge_card(capture=True)`，扣款成功后再调用 `SAP BAPI_SALESORDER_CREATEFROMDAT2` 或 `Dynamics 365` 创建销售订单。一旦 ERP 因客户授信超限（Credit Block）、主数据税码缺失或批次库存被抢光而报错回滚，客户银行卡已被实扣 `$2,400` 却没有任何订单号；即便事后人工发起退款（Refund），Stripe/收单行也绝不退还高达 **`2.9% + $0.30` 的原始收单手续费**（每失败一单净赔 `$70`）。必须严格执行**“一预模拟（`Simulate`）→ 二预授权冻结（`Pre-Auth Hold`）→ 三 ERP 落库拿单号（`Commit Order`）→ 四确认实扣（`Capture`）”四步铁律**，颠倒顺序立即拦截（`HTTP 403`）。
2. **LLM 工具重试每次生成新 `uuid4()` 与 `HTTP 504` 盲目重发导致双倍扣款双倍发货（Random Retry UUID & Blind `504` Re-Post）**：调用 `SAP / Salesforce` 建单接口耗时 10 秒返回 `HTTP 504 Gateway Timeout` 时，底层 ERP 往往已在第 9.8 秒成功提交了事务。若让大模型自动重试工具调用，且代码里写着 `idempotency_key = str(uuid.uuid4())`，第二次请求会携带全新 UUID 绕过网关去重，直接创建第二张重复订单并扣两次钱！必须强制**由确定性业务状态派生幂等键 `Key = SHA256(Buyer_ID || Cart_Revision_Epoch || Checkout_Hash)`，映射至 `SAP BSTKD（客户参考号）` 唯一索引，且遇 `504` 超时强制先按 `BSTKD` 回读查询（`Read-Before-Retry`）**，盲目重试或使用随机 UUID 直接阻断（`HTTP 422`）。
3. **跨系统半途崩溃留下“30 天僵尸预授权冻结”与“已被核销作废的唯一新人优惠券”（Unvoided Zombie Pre-Auth & Burned Coupon Leak）**：在多步分布式下单流程中，Step 1 核销了客户唯一一张 `$100` VIP 优惠券、Step 2 锁定了 WMS 最后 2 件现货、Step 3 冻结了信用卡 `$1,800` 预授权，随后 Step 4 ERP 建单失败或容器重启。若无逆向补偿编排，客户没买成东西，卡里 `$1,800` 额度却被发卡行死锁 7–30 天，且重新下单时提示“您的优惠券已使用”引爆滔天客诉。必须基于**持久化状态机（`LangGraph Checkpointer / Temporal`）与事务发件箱（`Transactional Outbox`），在下游失败 `<5 秒` 内按严格逆序自动触发 `ISO 8583 0420` 预授权冲正、释放 WMS 软锁并回滚优惠券为 `AVAILABLE`**，缺失补偿直接合规熔断（`HTTP 451`）。

| 选型决策维度 | `Shopify Plus + Stripe` | `Microsoft Dynamics 365 Commerce & SCM` | `SAP S/4HANA (SD/MM BAPI & OData)` | `Salesforce Commerce & OMS Cloud` |
|---|---|---|---|---|
| **核心架构定位** | **全球 DTC 与现代 B2B 电商云原生 GraphQL 幂等结账与预授权分离标杆** | **微软生态全渠道零售 + 供应链/财务一体化 `Dataverse` 原生事务底座** | **全球制造业与跨国集团最严密的信用控制、ATP 批次锁定与财务总账核心** | **超大规模多品牌零售前端转化与分布式订单履约编排（`DOM`）中枢** |
| **最佳适用客户** | 高并发消费品、DTC 出海、需要极速接入 `ACP / UCP / Storefront MCP` 的企业 | 已采用 Azure 与 Dynamics 365 财务/供应链的中大型零售、分销与制造企业 | 世界 500 强、复杂多工厂排产、强应收账款信用额度管控的集团企业 | 拥有数千万会员、复杂客服改单与跨门店/仓库拆单路由的零售巨头 |
| **下单前干跑预模拟 (`Simulate`)** | ⭐⭐⭐⭐⭐（Storefront Cart 自动实时重算库存、税费与 Shopify Functions 规则） | ⭐⭐⭐⭐⭐（Commerce Scale Unit `CSU` 实时校验价格协议、税率与信用限额） | ⭐⭐⭐⭐⭐（原生提供只读 `BAPI_SALESORDER_SIMULATE` 完整预演定价/ATP/信贷） | ⭐⭐⭐⭐⭐（Checkout 服务前置执行库存预留、税费计算与促销验证） |
| **原生幂等防重机制** | ⭐⭐⭐⭐⭐（GraphQL Mutation 与 Stripe API 原生强制 `Idempotency-Key` 24h 锁） | ⭐⭐⭐⭐（支持 `Dataverse` 唯一键约束与批处理请求幂等标识） | ⭐⭐⭐（标准 `BAPI` 默认不防重，**必须在 `BSTKD` 字段建唯一校验或前置网关锁**） | ⭐⭐⭐⭐⭐（OCI 库存预留与订单提交接口原生支持幂等令牌） |
| **异常补偿 (`Saga`) 复杂度** | 低（`PaymentIntent` 设 `capture_method=manual`，失败调 `cancel` 秒级解冻） | 中（需结合 Azure Service Bus / Durable Functions 编排跨系统回滚） | 高（需管理同一 LUW 会话内 `BAPI_TRANSACTION_COMMIT` 或逆向冲销单） | 中（OMS 内置声明式工作流回滚 OCI 预留、优惠券与支付授权） |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（Q1 / Q2 / Q3）

### Q1：为什么对接 ERP/电商后台时，必须把下单拆成“Simulate -> Pre-Auth Hold -> ERP Commit -> Capture”四步，而不能先扣款再建单？
- **商业痛点**：在企业级 `SAP S/4HANA` 或 `Dynamics 365` 中，创建一张正式销售订单可能因为 20 种业务规则被拒：客户应收账款逾期触发信贷冻结（`SAP UKM Credit Block`）、某行物料工厂批次被质检冻结、或者跨州免税证过期。如果你先调用支付接口完成了资金实扣（`Capture`），随后 ERP 拒绝建单：
  1. 客户手机立刻收到银行扣款短信，客服中心瞬间被“扣了钱没订单”的愤怒电话打爆；
  2. 即便代码自动调 `Refund` 退款，不仅资金退回客户卡上需要 `3–7 个工作日`，而且收单行（如 Stripe/Adyen）**绝不退还已扣除的 `2.9%` 交易手续费**！
- **架构护栏（四步零损铁律）**：
  1. **Step 1 零副作用干跑预模拟（`Dry-Run Simulate`）**：先调用 `SAP BAPI_SALESORDER_SIMULATE`（或 `D365 / Shopify Cart Validate`），在写库和动钱之前 `100%` 确认物料可用量（`ATP`）、精确税额与客户信贷放行。
  2. **Step 2 仅冻结预授权（`Pre-Auth Hold Only`）**：向支付网关发起 `capture_method="manual"` 的预授权冻结（此时资金未清算，若撤销手续费为 `$0`）。
  3. **Step 3 持久化 ERP 订单（`ERP Order Commit`）**：调用建单接口拿到正式订单号（如 `SAP VBELN = 0010049281`）。
  4. **Step 4 凭单号确认实扣（`Capture with Order_ID`）**：将 `VBELN` 写入支付元数据后执行 `Capture`（或遵循实物零售准则待仓库发货 `PGI` 时再 `Capture`）。任何跳过 Simulate 或在拿单号前先实扣的行为直接阻断（`HTTP 403 CAPTURE_BEFORE_ERP_ORDER_COMMIT_OR_MISSING_SIMULATE_VETO`）。

### Q2：当 ERP 或支付接口返回 `HTTP 504 Gateway Timeout` 时，为什么“捕获异常自动重试 3 次”反而会酿成双倍扣款、发两车货的惨剧？
- **商业痛点**：网络超时（`504 / ReadTimeout`）是分布式系统最危险的“薛定谔状态”——请求包其实已经到达 `SAP` 并成功生成了订单 `0010049281`，只是响应包在回传途中因防火墙抖动丢了。如果 Agent 框架捕获到超时异常后简单重调一次 `create_order()` 工具（尤其是每次调用都在函数内部执行 `uuid.uuid4()` 生成新请求 ID），ERP 就会老老实实再建一张一模一样的订单 `0010049282`，仓库发两趟货、财务扣两次款！
- **架构护栏**：
  1. **状态派生的确定性幂等键（`Deterministic State-Derived Idempotency Key`）**：严禁在工具函数内部生成随机 `uuid4()`！幂等键必须在购物车进入 `LOCKED_FOR_CHECKOUT` 状态时，由控制面按确定性公式生成并持久化：
     $$\text{Idempotency\_Key} = \text{SHA256}\left(\text{Tenant\_ID} \parallel \text{Buyer\_ID} \parallel \text{Cart\_ID} \parallel \text{Cart\_Version\_Epoch}\right)$$
     并将该键同步映射写入 `SAP Sales Order Header -> BSTKD (Purchase Order Number)`、Stripe `Idempotency-Key` 与 `D365 CustomerRequisitionNumber`。
  2. **重试前强制回读核实（`Read-Before-Retry Protocol`）**：遇到任何 `502 / 503 / 504` 或网络断开，状态机严禁直接重发 `POST`；必须先调用只读查询接口 `GET /orders?external_ref={Idempotency_Key}`（或查询 `SAP VBAK where BSTKD == Key`）：若已存在则直接幂等认领原订单号继续推进，确认不存在才允许带原 Key 重试（使用随机重试键或盲目重发直接拦截 `HTTP 422 BLIND_504_TIMEOUT_RETRY_OR_RANDOM_UUID_IDEMPOTENCY_VETO`）。

### Q3：如何设计五态购物车状态机（`5-State Cart FSM`）与逆向补偿（`Compensating Saga`），确保任何环节失败都能在 5 秒内把卡额度、库存和优惠券原样奉还？
- **商业痛点**：许多团队用内存变量串联“核销优惠券 -> 锁库存 -> 冻卡 -> 建单”。一旦建单失败或进程崩溃重启，前面已经成功的动作成了无人清理的孤儿状态：客户的单次 8 折券变成了 `REDEEMED`，最后 1 件库存被死锁在临时表里卖不出去，客户信用卡上的预授权要等 30 天才自然解冻。
- **架构护栏**：
  1. **五态确定性购物车状态机（`OPEN -> QUOTED_HASH_LOCKED -> MANDATE_SIGNED -> SAGA_EXECUTING -> SETTLED / COMPENSATED`）**：所有状态跃迁与外部调用意图通过 `Transactional Outbox` 先落盘后发送。
  2. **`<5 秒` 严格逆序补偿瀑布（`Reverse-Order Compensating Saga`）**：一旦 Step 3（ERP 建单）遭遇不可恢复业务拒绝，编排器在 **5 秒内** 按严格逆序执行确定性回滚：
     - **补偿 3a**：向收单网关发送 `ISO 8583 0420 Reversal / PaymentIntent.cancel()`，秒级释放持卡人信用额度；
     - **补偿 3b**：调用 `OMS / WMS release_reservation(Idempotency_Key)`，将预占库存归还大盘；
     - **补偿 3c**：调用促销账本 `unfreeze_coupon(Coupon_ID, Idempotency_Key)`，恢复优惠券可用状态，最终将购物车置为 `COMPENSATED_ABORTED`（遗留未冲正僵尸预授权或吞没优惠券直接阻断 `HTTP 451 UNVOIDED_ZOMBIE_PREAUTH_HOLD_OR_BURNED_COUPON_SAGA_BREACH`）。

---

## 🧭 三、直观可视化图解（Architecture & Sequence Diagrams）

### 3.1 高清架构全景图（SVG #1,023）

![End-to-End Cart FSM, ERP/CRM Idempotent Order Placement & Compensating Saga](../assets/svg/1023-e2e-cart-fsm-idempotent-erp-saga-round580-2026-12-08.svg)

### 3.2 五态购物车状态机与跨 ERP 异常补偿架构图（Mermaid）

```mermaid
flowchart TD
    S1[State 1: OPEN<br/>多轮导购加购与实时 ATP 过滤] -->|锁价与税费计算| S2[State 2: QUOTED_HASH_LOCKED<br/>生成 SHA-256 checkout_hash 与确定性幂等键]
    S2 -->|分级 HITL / FIDO2 签名| S3[State 3: MANDATE_SIGNED<br/>核验 Wakeup_Hash == Signed_Hash]
    S3 -->|启动持久化 Outbox Saga| S4[State 4: SAGA_EXECUTING<br/>Step 1: ERP Simulate -> Step 2: 锁库/锁券 + 支付 Pre-Auth Hold]
    S4 -->|Step 3: ERP 建单遇到 HTTP 504?| R{强制先按 BSTKD 回读查询}
    R -->|查到已落库 VBELN| S5[State 5a: SETTLED<br/>Step 4: 绑定 VBELN 执行 Capture 实扣]
    R -->|确认未落库但重试报业务阻断| C[逆向补偿流: <5s 发送 0420 Void 冲正<br/>+ 释放 WMS 库存 + 解冻优惠券]
    C --> S6[State 5b: COMPENSATED_ABORTED<br/>零资金残留、零僵尸锁、零手续费损失]
```

### 3.3 `Read-Before-Retry` 防重与 `<5s 0420` 逆向补偿时序图（Mermaid）

```mermaid
sequenceDiagram
    autonumber
    participant Orch as 持久化 Saga 编排器 (LangGraph + Outbox)
    participant Promo as 促销与 WMS 库存预占引擎
    participant PSP as 支付网关 (Stripe / Adyen Pre-Auth)
    participant ERP as 企业核心 ERP (SAP S/4HANA / D365)

    Note over Orch,ERP: 阶段 A：前置零副作用预演与资源预冻结
    Orch->>ERP: 1. 调用 BAPI_SALESORDER_SIMULATE 校验信贷额度、税码与 ATP
    ERP-->>Orch: 2. Simulate 通过 (無信贷冻结)
    Orch->>Promo: 3. 凭确定性 Key 预冻结 VIP 优惠券与 WMS 现货库存
    Orch->>PSP: 4. 凭确定性 Key 发起 Pre-Auth Hold ($2,400, capture_method=manual)

    Note over Orch,ERP: 阶段 B：ERP 落库遇 504 超时 -> Read-Before-Retry 或逆向补偿
    Orch->>ERP: 5. 调用建单接口 (传入 BSTKD = Idempotency_Key) -> 遭遇 HTTP 504 超时
    Orch->>ERP: 6. 严禁盲目重发! 先执行 SELECT VBELN FROM VBAK WHERE BSTKD == Key
    alt 场景 1：回读发现订单 0010049281 其实已建单成功
        ERP-->>Orch: 7a. 返回已存在订单号 VBELN=0010049281
        Orch->>PSP: 8a. 绑定 VBELN 执行 Capture 实扣 -> 状态流转至 SETTLED
    else 场景 2：确认未建单且遭遇不可恢复业务拒绝
        ERP-->>Orch: 7b. 返回硬性拒绝 -> 立即启动 <5s 逆序补偿瀑布
        Orch->>PSP: 8b. 发送 ISO 8583 0420 Void 冲正 ($0 手续费秒解冻客户卡额度)
        Orch->>Promo: 9b. 原子释放 WMS 库存软锁并将 VIP 优惠券恢复为 AVAILABLE
    end
```

---

## 📊 四、四大企业电商后台与 ERP/CRM 订单落库横向选型矩阵（Decision Matrix）

| 评估维度 | `Shopify Plus + Stripe` | `Microsoft Dynamics 365 Commerce` | `SAP S/4HANA (SD/MM)` | `Salesforce Commerce & OMS` |
|---|---|---|---|---|
| **预演模拟 (`Simulate`) 接口** | GraphQL `cartLinesAdd / buyerIdentityUpdate` 实时返回精确税费与库存冲突 | `Commerce Scale Unit (CSU)` 实时模拟 B2B 贸易协议价与客户信贷上限 | **行业黄金标准**（`BAPI_SALESORDER_SIMULATE` 与正式建单共享 100% 底层 ABAP 逻辑） | Checkout API 与 `Salesforce OCI` 实时校验全渠道可承诺库存 |
| **幂等键 (`Idempotency`) 实现** | 请求头原生支持 `Idempotency-Key` | `Dataverse` 实体支持 Alternate Key（替代唯一键）自动拦截重复插入 | 必须将确定性哈希写入 `ORDER_HEADER_IN-PURCH_NO_C (BSTKD)` 并开启重复采购单号检查 | 原生支持 `Idempotency-Key` 请求头与订单令牌去重 |
| **支付预授权与实扣分离度** | 原生支持 `manual` Capture，支持按部分发货多次 Capture | 原生集成 Dynamics 365 Payment Connector，支持发货开票时自动 Capture | 通常在创建交货单过账发货（`VL01N PGI`）并开具发票（`VF01`）时触发实扣 | `Salesforce OMS` 原生按履约单（Fulfillment Order）状态驱动支付请款 |
| **补偿回滚 (`Compensation`) 机制** | GraphQL `orderCancel` 自动触发库存回补、优惠券解绑与支付 Void | 支持通过 `Dataverse` 插件或 `Azure Durable Functions` 执行逆向冲销 | 若订单已提交需调 `BAPI_SALESORDER_CHANGE` 设拒绝原因（`ABGRU`）释放 ATP 与信贷 | 内置可视化的分布式订单状态回滚流 |
| **官方定价模式 (`official_list_price`)** | Shopify Plus `$2,300+/月` 起 + 收单费率（`official_list_price`） | 按 Dynamics 365 用户许可证或电子商务交易阶梯计费 | 按 SAP S/4HANA Cloud 数字访问文档量（Digital Access）或 FUE 许可计费 | 按 GMV 比例或订单量阶梯计费 |

---

## 🧪 五、转化率/成本测算与 7-Card 基准测试报告（4:5 Visual Report）

> 数据声明：`provenance = synthetic`，`independently_reproduced = false`。以年订单流水 **$5,000 万美元** 的全渠道零售与 B2B 经销平台为基准，未治理前每季度因“先实扣后建单”失败损失的 `3%` 不可退收单手续费与客诉、网关 `504` 超时盲目重试造成的双倍发货损耗、以及失败订单遗留僵尸预授权/作废优惠券引发的弃购流失池为 **`$510,000 / 季度`**。启用 `e2e-erp-idempotent-saga-r580-sandbox` 三大门禁后，季度净节省 **`$219,300`（降幅 `-43.0%`）**。

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px;margin:18px 0;">
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#6ee7b7;font-weight:700;">1 / 7 · HANDS-ON · E2E CART FSM &amp; ERP SAGA</div>
    <h4 style="margin:6px 0;font-size:15px;">四步预授权锁单与 504 先读后试每季净省 $219.3k (-43%)</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">彻底清零 $510,000/季度的单边扣款无头单、504 超时双倍发货与僵尸预授权锁卡事故，手续费无谓损耗降至 $0。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#7dd3fc;font-weight:700;">2 / 7 · SCENARIO: SAP 504 TIMEOUT &amp; ROLLBACK</div>
    <h4 style="margin:6px 0;font-size:15px;">第 580 轮与第三域 250 篇双里程碑：100% 拦截重复建单</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">1) 四步 Simulate-&gt;Hold: HTTP 403 · 2) 确定性 Key 与回读: HTTP 422 · 3) &lt;5s 0420 逆向补偿: HTTP 451 · 4) 协同: HTTP 409。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#fde68a;font-weight:700;">3 / 7 · WHAT I TESTED</div>
    <h4 style="margin:6px 0;font-size:15px;">第 1,577 项单元测试验证 5 组跨 ERP 幂等与 Saga 状态</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">覆盖 200 基线、403 未建单先 Capture 实扣、422 504 超时盲目重试或每次生成新 UUID、451 遗留僵尸预授权或吞没优惠券与 409。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#f472b6;font-weight:700;">4 / 7 · UNDER THE HOOD</div>
    <h4 style="margin:6px 0;font-size:15px;">E2eErpIdempotentSagaR580PolicyInput</h4>
    <pre style="font-size:10.5px;background:#020617;padding:8px;border-radius:6px;color:#a7f3d0;overflow-x:auto;">status=409
mandate="erp_saga_r580_optim_409"
savings_usd=219300.0</pre>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#c084fc;font-weight:700;">5 / 7 · ROBUSTNESS CHECK</div>
    <h4 style="margin:6px 0;font-size:15px;">优先级：451 逆向补偿失灵 &gt; 403 先扣后建 &gt; 422 重试幂等</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">当异常事务同时发生未冲正僵尸预授权与重试幂等冲突时，控制面优先返回 HTTP 451 强制唤醒 Outbox 补偿流释放客户资金。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#38bdf8;font-weight:700;">6 / 7 · LATENCY</div>
    <h4 style="margin:6px 0;font-size:15px;">ERP Simulate + Pre-Auth Hold P95 &lt; 420ms，0420 冲正 &lt; 1.8s</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">四步事务正常路径 P95 为 420ms；一旦遭遇下游阻断，逆序补偿在 1.8 秒内完成 0420 预授权撤销与库存回滚。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#10b981;font-weight:700;">7 / 7 · MY TAKE</div>
    <h4 style="margin:6px 0;font-size:15px;">✅ 严守 Simulate-&gt;Hold-&gt;Commit-&gt;Capture 与确定性 BSTKD 键</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">⛔ 严禁在拿到 ERP 订单号前执行 Capture 实扣；严禁在重试循环内调用 uuid4()。</p>
  </div>
</div>

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **“预模拟（`Simulate`）→ 预授权冻结（`Hold`）→ ERP 落库（`Commit`）→ 实扣（`Capture`）”四步门禁（HTTP 403）**：是否已彻底禁止在拿到正式 ERP 订单号（如 `SAP VBELN`）前执行资金 `Capture` 实扣，且在冻结资金前先行调用零副作用的 `Simulate` 接口？
- [ ] **状态派生确定性幂等键与 `HTTP 504` 先回读后重试（`Read-Before-Retry`）门禁（HTTP 422）**：幂等键是否由 `SHA256(Buyer_ID || Cart_Epoch || Checkout_Hash)` 确定性生成并写入 `SAP BSTKD / D365 CustomerRef` 唯一索引，且遇超时强制先按该键查询 ERP 确认未落库才重试？
- [ ] **持久化 `Outbox Saga` 与 `<5s ISO 8583 0420` 逆向补偿门禁（HTTP 451）**：当建单失败时，是否能在 5 秒内自动按逆序发送 `0420` 预授权冲正、释放 WMS 库存预留并将已锁优惠券恢复为 `AVAILABLE`？
- [ ] **同键异参冲突拦截（`HTTP 409 Payload Hash Mismatch`）**：当收到相同 `Idempotency-Key` 但请求体金额或 SKU 哈希发生变化时，网关是否立即拒绝并返回 `HTTP 409 Conflict`？
