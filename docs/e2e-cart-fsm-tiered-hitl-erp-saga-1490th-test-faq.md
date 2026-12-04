# 🏆 端到端商业智能体架构设计：五态购物车状态机（`Cart FSM & checkout_hash`）、带外分级人工确认（`Tiered HITL / FIDO2 SPC`）与对接企业 `ERP / CRM`（`Shopify Plus / Dynamics 365 / SAP S/4HANA / Salesforce`）幂等下单与异常补偿（`Saga`）选型指南（🏆 全库第 1,490 项确定性单元测试重大里程碑！）

> **文档元数据（Document Metadata）**
> - **面向读者**：负责设计从“用户意图检索 → 实时锁价与购物车状态机 → 分级人工确认与支付授权 → 企业 ERP/电商后台幂等落库与异常冲正”全链路生产架构的 **Cloud & AI Solution Architect**
> - **核心场景**：Visa Agentic Commerce Benchmark 揭示通用大模型在商品缺货或规格不符时仍有 **`54%` 的概率自作主张买错替代品**、异步审批在 Teams 挂起 4 小时后苏醒时商品已涨价 `+$180` 却照常扣款、提示词注入在对话流中伪造一句纯文本 `"YES, confirm payment"` 骗过确认门禁，以及对接 `SAP S/4HANA / Dynamics 365` 下单遇到 `HTTP 504` 超时后盲目重试 `POST` 导致发两车货或“先实扣信用卡、后建 ERP 单失败”造成孤儿扣款
> - **里程碑标记**：**🏆 全库第 1,490 项确定性单元测试重大里程碑（1,490th Deterministic Unit Test Major Milestone · Round 493 · #612 · SVG #936 · Sandbox #386）**
> - **双语版本**：[**中文 (当前)**](e2e-cart-fsm-tiered-hitl-erp-saga-1490th-test-faq.md) | [**English (`e2e-cart-fsm-tiered-hitl-erp-saga-1490th-test-faq.en.md`)**](e2e-cart-fsm-tiered-hitl-erp-saga-1490th-test-faq.en.md)

![端到端商业智能体五态购物车、分级 HITL 与跨 ERP 幂等 Saga 架构图](../assets/svg/936-e2e-cart-fsm-hitl-erp-saga-1490th-test-2026-12-04.svg)

---

## 一、📌 核心选型结论速览（Executive Summary）

要让企业敢于将真金白银的交易闭环交给 AI Agent，架构师必须彻底摒弃“让 LLM 在一段 ReAct 循环里一边聊天、一边自己调付款 API 和 ERP 建单 API”的脆弱写法，转而构建**“五态购物车状态机（`Cart FSM`）+ 带外密码学分级授权（`Tiered HITL`）+ 跨 ERP 四步补偿 `Saga`”**的三层确定性控制面：
1. **消除“54% 找错规格仍强行下单”与异步审批等待期跳价（`Silent SKU Substitution & Mid-Approval Drift`）**：当用户要买的 `256GB 黑色款` 缺货时，追求“任务完成率”的大模型常擅自换成 `128GB 白色款` 下单；或者采购主管在 4 小时后点击同意 Teams 审批卡时，实时价格和运费早已变化。控制面必须将购物车锁定为不可变 **`SHA-256 checkout_hash`**，并在审批唤醒瞬间强制二次比对；
2. **废除聊天框纯文本 `"YES"` 确认，落地三档带外硬件签名与职责分离（`Out-of-Band FIDO2 SPC & Entra SOD`）**：聊天上下文里的 `"YES"` 极易被网页隐藏提示词注入伪造。资金放行必须移出 LLM 上下文，按金额与风险实施三档硬门禁（`< $100` 预签委托令自动放行；`$100–$5,000` 调起浏览器/手机原生 **`W3C FIDO2 SPC`** 硬件指纹签名；`> $5,000` 强制 **`Microsoft Entra ID SOD` 申请/审批异人双签**）；
3. **终结 ERP `504` 超时盲目重试“发两车货”与“扣了钱没建成单”（`Read-Before-Retry & 4-Step Saga`）**：企业 ERP（如 `SAP S/4HANA` 因 ATP 锁表或信贷检查）耗时常波动在 `3–8秒`。若网关 `5秒` 超时后直接二次 `POST`，会生成两笔一模一样的正式采购单；若在 ERP 落库前就执行信用卡实扣（`Capture`），一旦 ERP 拒单就会演变为财务对账灾难。

**架构师四大商业/ERP 后端对接选型结论一步到位**：
- **高并发 D2C 零售与 B2B 批发独立站购物车**：首选 **`Shopify Plus (`Storefront MCP` + GraphQL `X-Shopify-Idempotency-Key`)`**；
- **全渠道零售 + 微软生态财务供应链一体化（原生 Dual-Write）**：首选 **`Microsoft Dynamics 365 Commerce & Finance/SCM`**；
- **全球大型制造业、复杂工厂级 `ATP` 交期与严格信贷冻结控制**：首选 **`SAP S/4HANA (`BAPI_SALESORDER_SIMULATE` + `BSTKD` 幂等锁)`**；
- **以客户为中心、需从 CRM 报价单（`CPQ`）无缝转拆单履约**：首选 **`Salesforce Order Management (`SOM` + B2B Commerce)`**。

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（The "Why" & Architecture Redlines）

### Q1：怎么从架构上 100% 杜绝大模型“遇到缺货就自作主张买个近似款”，以及审批人隔了半天点同意时价格已经变了的问题？
- **根因剖析**：购物车状态保存在非结构化的对话历史里，且异步挂起（Interrupt）恢复时没有重验商品编码与实时报价哈希。
- **确定性架构红线（`HTTP 422 CART_CHECKOUT_HASH_MISMATCH_OR_SILENT_SKU_SUBSTITUTION_BREACH`）**：
  1. **五态确定性购物车状态机（`DRAFT` $\to$ `LOCKED` $\to$ `AWAITING_HITL` $\to$ `AUTHORIZED` $\to$ `COMMITTED`）**：进入 `LOCKED` 态时，控制面必须校验行项目 **`14位 GTIN == 意图目标 GTIN`**（任何尺码/容量/颜色替代必须退回 `DRAFT` 重新发起独立确认，严禁静默替换），并计算不可变摘要：
     $$\text{checkout\_hash} = \text{SHA256}\left(\text{CanonicalJSON}(\text{GTIN}_{1..k}, \text{Qty}_{1..k}, \text{Unit\_Cents}_{1..k}, \text{Tax}, \text{Shipping}, \text{Seller\_MID}, \text{Quote\_TTL})\right)$$
  2. **审批唤醒时刻双哈希重验（`Resume-Time Hash Parity Check`）**：当 LangGraph / Copilot Studio 从异步人工审批唤醒时，必须重新拉取实时价格重算 `current_hash`；若 `current_hash != signed_checkout_hash` 或 `Now > Quote_TTL`，立即抛出 `HTTP 422` 中止扣款并要求重签。

### Q2：为什么绝对不能让用户在聊天框里打一个“确认购买 / YES”就触发扣款？企业大额采购怎么防自己批自己的单？
- **根因剖析**：把大模型输出的工具调用参数 `user_confirmed=True` 当成真实人类授权，缺乏带外密码学签名与内控职责分离。
- **确定性架构红线（`HTTP 403 IN_CHAT_PLAINTEXT_YES_OR_MISSING_FIDO2_SOD_SIGNATURE_VETO`）**：
  1. **分级人工确认与带外硬件签名边界（`3-Tier Out-of-Band HITL`）**：
     - **Tier 1（`<= $100` 低风险常购补货）**：校验用户预先签发的受限 `AP2 MandateVC` 自动执行；
     - **Tier 2（`$100 – $5,000` 标准零售/差旅单）**：挂起 Agent 线程，调起独立于 LLM 的操作系统级 **`W3C Secure Payment Confirmation (FIDO2 / WebAuthn Passkey)`** 硬件签名弹窗，将 `checkout_hash` 写入签名挑战（`challenge`）；
     - **Tier 3（`> $5,000` 企业 B2B 采购单）**：除 `FIDO2` 签名外，强制校验 **`Microsoft Entra ID Separation-of-Duties (SOD)`**，确保 `Approver_Entra_OID != Requester_Entra_OID` 且具备对应成本中心审批角色（任何纯文本 `"YES"` 或自申自批一律返回 `HTTP 403`）。

### Q3：当 Agent 调 SAP 或 Dynamics 365 创建订单遇到 `504 Gateway Timeout` 时，怎么保证既不会重复发两车货，也不会出现“信用卡扣了钱但 ERP 没订单”？
- **根因剖析**：错误采用“先实扣款（Capture）、再建 ERP 单”的顺序，且在网络超时后未查询幂等键就直接重发 `POST`。
- **确定性架构红线（`HTTP 451 BLIND_ERP_504_RETRY_DUPLICATE_ORDER_OR_PRE_ERP_CAPTURE_BREACH`）**：
  1. **跨系统四步铁律（`Simulate -> Pre-Auth Hold -> Idempotent ERP Commit -> Capture`）**：
     - **Step 1（预模拟）**：先调 `SAP BAPI_SALESORDER_SIMULATE`（只读）确认物料主数据、客户信贷额度、税费与工厂 `ATP` 100% 通过；
     - **Step 2（仅冻结预授权）**：在支付网关仅执行 **`Pre-Auth Hold`（`capture_method: manual`）**，严禁在拿到 ERP 正式单号前执行 `Capture`；
     - **Step 3（先回读再重试 `Read-Before-Retry`）**：将 `checkout_hash` 写入 ERP 客户采购单唯一索引字段（如 SAP `BSTKD` 或 D365 `CustomerRequisitionNumber`）。若遇 `HTTP 502/504` 超时，**严禁直接重发 `POST`**（否则触发 `HTTP 451`）；必须先执行 `GET /SalesOrders?$filter=BSTKD eq '<checkout_hash>'`——若已落库则直接幂等复用该单号，若确未落库才重发；
     - **Step 4（实扣或 `<5s 0420` 冲正）**：拿到 ERP 正式单号 `VBELN` 后才调用 `Capture`；若 ERP 最终拒单，`<5秒` 内自动发送 `ISO 8583 0420` 冲正秒级解冻买家卡额度。

---

## 三、🧭 直观可视化图解（Mermaid 五态购物车状态机 + 端到端四步补偿 `Saga` 架构图 + 跨系统异常恢复时序图）

### 3.1 五态受托购物车状态机（`5-State Deterministic Cart FSM`）与分级授权转换图
```mermaid
stateDiagram-v2
    [*] --> DRAFT: 1. Web IQ + 混合检索召回候选 SKU
    DRAFT --> LOCKED: 2. 校验 14位 GTIN 精确匹配 + 锁库存 ATP<br/>生成 SHA-256 checkout_hash (TTL <= 900s)
    LOCKED --> DRAFT: 缺货或规格变动 (严禁静默替换替代品! HTTP 422)
    LOCKED --> AWAITING_HITL: 3. 金额 > $100 触发 LangGraph Interrupt 挂起
    LOCKED --> AUTHORIZED: <= $100 校验预签 AP2 MandateVC 通过
    AWAITING_HITL --> AUTHORIZED: 4. 带外 W3C FIDO2 SPC 硬件签名<br/>(>$5k 强验 Entra SOD 异人双签) + 唤醒重验 Hash 一致
    AWAITING_HITL --> DRAFT: 唤醒时价格跳变 Hash 不一致或 TTL 过期 (HTTP 422)
    AUTHORIZED --> COMMITTED: 5. SAP Simulate -> Pre-Auth -> 幂等落库 -> Capture (HTTP 409)
    AUTHORIZED --> ROLLED_BACK: ERP 拒单 -> <5s 自动发送 ISO 8583 0420 冲正释放额度
```

### 3.2 端到端商业智能体控制面与四大 ERP/电商后台对接架构图
```mermaid
flowchart LR
    subgraph CartLayer["Plane 2/3: 五态购物车与分级 HITL"]
        C1["5-State Cart FSM<br/>(锁定 SHA-256 checkout_hash & TTL)"]
        H1["3-Tier Out-of-Band HITL<br/>(FIDO2 Passkey + >$5k Entra SOD)"]
    end

    subgraph SagaPlane["Plane 4/5: 跨 ERP 四步幂等补偿 Saga"]
        G1["Gate 1: 唤醒重验 checkout_hash 门禁<br/>防等待期跳价与 54% 买错货 (HTTP 422)"]
        G2["Gate 2: 禁聊天纯文本 YES 与 SOD 门禁<br/>强验 FIDO2 密文与异人双签 (HTTP 403)"]
        G3["Gate 3: Simulate -> Hold -> 回读 BSTKD -> Capture<br/>防 504 双胞胎订单与孤儿扣款 (HTTP 451)"]
    end

    subgraph Backends["企业电商与 ERP 履约底座"]
        B1["Shopify Plus / Salesforce SOM"]
        B2["Dynamics 365 F&O / SAP S/4HANA"]
    end

    C1 --> H1 --> G1 --> G2 --> G3 -->|HTTP 409/200 原子落库与实扣| B1 & B2
```

### 3.3 异步审批唤醒核验与 `SAP S/4HANA 504` 超时“先回读 `BSTKD`、免发双车货”时序图
```mermaid
sequenceDiagram
    autonumber
    participant U as 采购申请人 / 审批主管
    participant FSM as 五态购物车与 HITL 门禁
    participant SAGA as Transactional Outbox Saga
    participant PSP as 支付网关 (Stripe SPT / Visa VIC)
    participant SAP as SAP S/4HANA (OData / BAPI)

    U->>FSM: 1. 审批主管通过带外 FIDO2 Passkey 签署 $8,400 采购单 (校验 Approver != Requester)
    FSM->>FSM: 2. 唤醒重算当前报价 Hash == 签名 checkout_hash 且未超 900s TTL (否则 HTTP 422)
    FSM->>SAGA: 3. 移交已授权凭证启动四步 ERP Saga
    SAGA->>SAP: 4. Step 1: 调用 BAPI_SALESORDER_SIMULATE 预检信贷、税码与工厂 ATP 通过
    SAGA->>PSP: 5. Step 2: 仅执行 Pre-Auth Hold 冻结 $8,400 (严禁提前 Capture!)
    SAGA->>SAP: 6. Step 3: POST 创建销售订单 (携带唯一幂等键 BSTKD = checkout_hash)
    SAP--xSAGA: 7. 网络抖动返回 HTTP 504 Gateway Timeout!
    SAGA->>SAP: 8. 严禁盲目重发 POST! 先执行 GET ?$filter=BSTKD eq checkout_hash 回读查询
    SAP-->>SAGA: 9. 查明订单 #0010094821 已成功落库! 直接复用单号 (避免发两车货)
    SAGA->>PSP: 10. Step 4: 凭 SAP 正式单号执行最終 Capture 请款 (若建单真失败则 <5s 发 0420 冲正)
```

---

## 四、📊 四大企业电商与 `ERP / CRM` 订单底座横向选型决策矩阵

| 选型评估维度 | `Shopify Plus (Storefront MCP)` | `Microsoft Dynamics 365 F&O` | `SAP S/4HANA (Sales Order API)` | `Salesforce Order Mgmt (SOM)` |
| :--- | :--- | :--- | :--- | :--- |
| **最适业务场景** | 高并发 D2C 品牌零售、全球多站点与轻量化 B2B 批发目录 | 全渠道零售门店 POS + 财务供应链一体化企业 | 大型跨国制造、复杂 BOM 配置、工厂级 `ATP` 与严苛信贷管控 | 以 Salesforce CRM / CPQ 为核心的复杂服务与分拆履约企业 |
| **原生幂等键防重机制** | `X-Shopify-Idempotency-Key` + GraphQL `cartId` 版本锁 | OData `CustomerRequisitionNumber` 唯一索引 + Dual-Write 事务锁 | 客户采购单号字段 **`BSTKD` (`PurchaseOrderByCustomer`)** 唯一性检查 | `OrderSummary` `ExternalReferenceId` 幂等去重锁 |
| **落库前零副作用预模拟（Dry-Run）** | Storefront Cart 实时计税/运费/折扣预演 | `RetailServer` 购物车试算与信贷预检 API | **行业标杆**（原生 `BAPI_SALESORDER_SIMULATE` 完整模拟定价/ATP/信贷） | Commerce Checkout 预计算与可用库存预留 API |
| **库存预留与超时自动释放** | 原生支持 Checkout Inventory Reservation TTL | 支持软预留（Soft Reservation）与定时批次释放 | 支持 `ATP` 临时锁库并在未转正时自动解绑 | `Omnichannel Inventory (OCI)` 位置级预留与 TTL 释放 |
| **官方参考成本（`official_list_price`）** | `$2,300+/月` + 交易费 | `$180–$300/用户/月` + Commerce Scale Unit | 企业级 `RISE with SAP` 年度合同 | 按 GMV 或订单行吞吐量阶梯授权 |

---

## 五、🧪 五态购物车、分级 `HITL` 与四步 `ERP Saga` 测算（7-Card 报告摘要）

> **数据来源声明（Provenance Metadata）**：以下测算基于 `lab/webiq_commerce_demo.py` 中的确定性仿真函数 `evaluate_e2e_cart_fsm_erp_saga_1490th_policy`（对应季度 `54%` 缺货乱替退货、聊天框纯文本 `YES` 注入盗刷与 ERP `504` 超时重复发货/孤儿扣款风险池 `$540,000/季度`，`provenance: "synthetic"`, `independently_reproduced: false`；各系统成本标注为 `official_list_price`）。

| 卡片编号 | 7-Card 报告模块 | 关键量化发现与确定性门禁动作 |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | 在季度缺货乱买、审批跳价与 ERP `504` 双胞胎订单/孤儿扣款风险池 `$540,000` 场景下，启用五态 `Cart FSM` + 带外 `FIDO2/SOD` + 四步 `ERP Saga` 后，净损耗降至 `$307,800`，**单季净省 `$232,200`（`-43.0%`）**。 |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | 拦截异步审批唤醒后 `checkout_hash` 漂移或擅自替换缺货 SKU 的请求（`HTTP 422`），否决聊天纯文本 `"YES"` 伪确认或 `>$5k` 自申自批（`HTTP 403`），并阻断 `504` 盲目重发 `POST`（`HTTP 451`）。 |
| **Card 3** | `3/7 · WHAT I TESTED` | 验证 5 类确定性决策路径：`HTTP 200`（基线）、`HTTP 422`（唤醒时 `checkout_hash / Quote TTL` 漂移或静默替换缺货 SKU 拦截）、`HTTP 403`（聊天纯文本 `YES` 确认或缺失带外 `FIDO2 SPC / Entra SOD` 异人双签否决）、`HTTP 451`（ERP `504` 超时未先回读 `BSTKD` 直接二次 `POST` 或在 ERP 落库前提前 `Capture` 拦截）、`HTTP 409`（端到端四步 `Saga` 原子确认）。 |
| **Card 4** | `4/7 · UNDER THE HOOD` | 展示 `E2eCartFsmErpSaga1490thPolicyInput` 数据契约与四步补偿状态机。 |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | 在 100 组模拟 SAP `504` 超时、中途涨价 `+5%` 与隐藏提示词伪造 `"YES"` 压测中，双倍发货率与孤儿扣款率均为 `0.0%`。 |
| **Card 6** | `6/7 · LATENCY` | `checkout_hash` 重算、`FIDO2` 验签与 `BSTKD` 幂等索引校验控制面开销 P95 `< 1.2ms`。 |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**：所有对接 Shopify、D365、SAP、Salesforce 执行真实下单与扣款的商业 Agent；**Not for**：无购物车与无外部系统写操作的纯文档检索问答。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist

- [ ] **实施五态购物车状态机（`Cart FSM`）并在审批唤醒时刻强制重验 `SHA-256 checkout_hash + Quote TTL`**：严禁在主规格缺货时静默替换为近似 SKU（防 `HTTP 422`）。
- [ ] **物理废除聊天框纯文本 `"YES"` 授权，强制带外 `W3C FIDO2 SPC` 硬件签名与 `>$5k Entra SOD` 异人双签**：确保大模型被提示词攻破也无法伪造人类付款签名（防 `HTTP 403`）。
- [ ] **严格执行“预模拟（`Simulate`）$\to$ 预授权（`Hold`）$\to$ 先回读 `BSTKD` 再落库 $\to$ 实扣（`Capture`）/ 失败 `<5s 0420` 冲正”四步铁律**：彻底终结双胞胎订单与孤儿扣款（防 `HTTP 451`）。
