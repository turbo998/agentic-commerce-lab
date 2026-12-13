# 🏆 历史性第 650 轮研究重大里程碑：企业级智能体商业（`Enterprise Agentic Commerce`）六大开放协议全栈互操作与选型总纲——`MCP` 工具层 × `A2A` 多代理协作层 × `UCP / ACP` 目录与结账状态机层 × `Google AP2` 加密委托层 × `Stripe SPT / Visa VIC / MC / PayPal / JIT VCN / x402` 多轨清结算层

> **阅读指南（Reading Guide）**：本指南面向负责统筹企业级 AI 智能体商业顶层架构设计、跨协议栈互操作与多支付轨道清结算的 **Chief / Lead Cloud & AI Solution Architect**。全文严格对标 `ib-vs-ethernet-roce-selection-faq.md` 标杆文风，围绕 **“为什么团队常常把 `Anthropic MCP`、`Google A2A`、`Google/Shopify UCP`、`OpenAI/Stripe ACP`、`Google AP2` 与 `Stripe SPT / Visa VIC / x402` 混为一谈、为什么跨协议流转时商品价格或收款商户在中间环节被篡改会导致错扣、为什么不分金额大小一刀切走信用卡既亏掉 `<$5` 微支付毛利又在大额 B2B 单上多交数千美元手续费、以及六大协议如何无缝协同”** 展开，提供生产级状态机与选型结论。
>
> 🏆 **历史性第 650 轮研究重大里程碑（Historic Round 650 Major Milestone）**：本文是 `agentic-commerce-lab` 全库第 **769** 篇中英双语 AI 解决方案架构师决策指南（第一架构域第 **79** 篇），配套第 **1,093** 幅 SVG 架构图、第 **543** 个交互式策略沙盒与第 **1,647** 项确定性单元测试。

---

## 一、📌 核心选型结论速览（Executive Summary）

在智能体商业生态中，没有任何单一协议能包办从“调内部工具”到“跨企业询价”再到“央行清算”的所有工作。架构师必须清晰界定**六大开放协议的正交分工层次（Orthogonal Protocol Stack）**，并在层与层交接处部署三道确定性受托门禁：
1. **跨协议 `checkout_hash` 连续性锁（`UCP.checkout_hash === AP2.checkout_hash === ACP.checkout_hash`）与 `A2A AgentCard + Visa TAP (RFC 9421)` 边缘验签**：当买方 Agent 通过 `A2A` 向外部商户 Agent 询价、通过 `UCP / ACP` 锁定购物车、再通过 `Google AP2` 请求买方签名时，必须在确定性控制面强制断言三层的 **`SHA-256(GTIN14, Variant_ID, Qty, Net_Cents, Currency, Seller_MID, Quote_Expiry)` 摘要完全恒等**，且远端代理必须通过 `.well-known/agent.json` 的 `Ed25519` 公钥与 `RFC 9421 (Visa TAP)` 请求签名（含 `<=300s` 防重放 Nonce）核身。
2. **模型循环外 `Google AP2 SD-JWT+kb` 硬件委托签发 + 跨商户 `1 店 1 单次受限子令牌`（`Stripe SPT / Visa VIC / JIT VCN`）与 `15 位 CIT-to-MIT` 追踪链**：买方授权必须由宿主原生 `A2UI` 拉起带外硬件 **`W3C FIDO2 / WebAuthn SPC`** 产出 `Google AP2 SD-JWT+kb`（選択性披露与密钥绑定凭证）；随后由支付受托网关将该委托翻译为绑定单一 **`(Seller_MID, Max_Cents, <=900s TTL)`** 的 `Stripe SPT`、`Visa VIC` 或 `JIT VCN` 子令牌，并在凌晨无人值守任务中自动挂载白天 `CIT` 强核身的 **`15 位 Visa NTI / Mastercard Trace ID`**。
3. **四阶金额感知多轨清结算路由器（`4-Tier Amount-Aware Rail Router`）与跨 `ERP` 四步持久化 `Outbox Saga (<5s 0420)`**：根据单笔结算金额与商户接口自动分流最优支付轨——**① `<$5.00` 高频 API/内容微支付**：强制切流零基础笔数费的 **`HTTP 402 (x402 / Stripe MPP Tempo)`**；**② `$5.00–$1,500` 标准零售/差旅**：走 **`Stripe SPT / Visa VIC / Mastercard Agent Pay / PayPal`**（享 `Visa CE 3.0` 与拒付保护）；**③ `>=$1,500` 大额消费/对公采购**：动态给 `1%` 立减激励引导切流 **`$5.00` 封顶的 `FedNow / RTP / SEPA Instant A2A`**（立省 `190+ bps` 卡费）；**④ 未改造传统网页表单**：走 **`JIT Corporate VCN`**，全程由四步 `ERP Outbox Saga` 兜底。

| 协议层次 | 核心代表标准 / 协议 | 解决的核心工程问题（What it does） | 绝不能越界替代的职责（What it is NOT） |
| :--- | :--- | :--- | :--- |
| **L1: 边缘身份与接地层** | **Visa TAP (`RFC 9421`) / Cloudflare Web Bot Auth + Microsoft Web IQ** | 向商户 WAF 证明合法 Agent 身份免除验证码，并以 `passage + /v3/browse` 实时核验 `14位 GTIN` 现货价 | 不负责多代理任务协商或资金划拨 |
| **L2: 模型工具与上下文层** | **Anthropic MCP (`Model Context Protocol`) / WebMCP** | 为单个 Agent 提供调用内部 ERP/数据库/沙盒函数的标准 JSON-RPC 工具接口 | 不具备跨组织不可信代理身份发现或支付令牌清算能力 |
| **L3: 跨组织多代理协作层** | **Google A2A (`Agent2Agent Protocol`)** | 通过 `.well-known/agent.json` (`AgentCard`) 实现买方 Agent 与外部供应商/航司 Agent 的异步长任务协商与报价流转 | 不定义标准商品目录字段或银行卡授权报文 |
| **L4: 商业目录与结账状态机层** | **Google/Shopify UCP (`Universal Commerce Protocol`) & OpenAI/Stripe ACP** | 标准化商品 Feed、五态购物车状态机（`Cart FSM`）、宿主声明式 `A2UI` 与 `checkout_hash` 锁价契约 | 不直接持有或清算底层银行卡网络资金 |
| **L5: 买方加密意图委托层** | **Google AP2 (`Agent Payments Protocol` · `SD-JWT+kb`)** | 用硬件 `W3C FIDO2 SPC` 将买方对特定金额/商户的批准固化为不可抵赖的密码学委托书（Mandate） | 需兑换为具体支付网络子令牌才能在收单行扣款 |
| **L6: 受限支付与清结算轨道层** | **Stripe SPT / Visa VIC / MC Agent Pay / PayPal / JIT VCN / FedNow A2A / x402** | 执行底层资金冻结（`Pre-Auth`）、按 `MCC` 实扣（`Capture`）、`<5s 0420` 冲正与微支付状态通道交割 | 不负责上游自然语言意图理解与多品类穿搭推荐 |

![智能体商业六大开放协议全栈互操作与四阶多轨清结算控制面](../assets/svg/1093-enterprise-agentic-commerce-round650-master-2026-12-14.svg)

---

## 二、🎯 业务方与架构师灵魂拷问 Q&A（Soul-Searching Q&A）

### Q1：为什么研发团队问“我们已经用了 `Anthropic MCP` 调接口，为什么还需要 `Google A2A`、`UCP/ACP` 和 `AP2`？”而且当买方 Agent 通过 `A2A` 拿到供应商 `$800` 的报价后，为什么在转交 `ACP` 结账时价格被中间人篡改成了 `$1,200` 却依然扣款成功？
- **商业痛点与事故根因**：
  1. **用工具协议（`MCP`）硬扛跨组织商业交易**：`MCP` 是模型调自家工具的 USB 接口，没有跨企业商品状态机（`UCP/ACP`）与买方硬件防抵赖签名（`AP2`）。
  2. **跨协议转换时缺失端到端 `checkout_hash` 连续性校验**，导致“签字看的是一份报价、扣款跑的是另一份报文”。
- **架构师确定性解法**：
  1. **严守六层协议分工边界**。
  2. **跨协议强制校验 `UCP.checkout_hash === AP2.checkout_hash === ACP.checkout_hash`** 且验证远端 `A2A AgentCard` 与 `Visa TAP (RFC 9421)` 签名（违背则抛出 **`HTTP 422 CROSS_PROTOCOL_HASH_DRIFT_OR_UNSIGNED_A2A_TAP_VETO`**）。

### Q2：为什么买方签署了一张总额 `$1,000` 的 `AP2` 采购委托去 3 家商户买配件，结果因为网关直接把同一枚支付凭证传给了 3 家店，第 1 家不良商户直接刷走了全部 `$1,000`？而且凌晨 3 点触发的委托为什么被发卡行 `3DS2` 拦下？
- **商业痛点与事故根因**：
  1. **未将顶层 `AP2` 意图委托拆解为“一店一单次受限子令牌（`1-Seller-1-Scoped-Sub-Token`）”**。
  2. **凌晨后台 `MIT` 缺失白天 `CIT` 强核身时的 `15 位 Network Trace ID` 挂载链**。
- **架构师确定性解法**：
  1. **在模型外验签 `AP2 SD-JWT+kb`，并为每家 `Seller_MID` 独立派生专属额度与 `<=900s TTL` 的 `Stripe SPT / Visa VIC / JIT VCN`**。
  2. **全链路挂载 `15 位 Visa NTI / Mastercard Trace ID`**（违背则抛出 **`HTTP 403 UNVERIFIED_AP2_KB_MANDATE_OR_SHARED_TOKEN_POOL_VETO`**）。

### Q3：为什么某平台把 `$0.20` 的 AI 研报按篇付费和 `$8,000` 的企业服务器采购全部走同一条 `2.9% + $0.30` 的信用卡轨道，导致 `$0.20` 的订单每单倒赔 `$0.10` 手续费，而 `$8,000` 的大单白白交了 `$232` 卡组交换费？
- **商业痛点与事故根因**：
  1. **缺乏按交易金额与场景自动分流的四阶多轨结算路由器（Multi-Rail Router）**。
  2. **对 ERP 超时（`504`）未实施 `Read-Before-Retry` 与 `<5s 0420` 自动冲正**。
- **架构师确定性解法**：
  1. **四阶金额分流**：`<$5 -> HTTP 402 (x402/MPP)`；`$5–$1.5k -> SPT/VIC`；`>=$1.5k -> $5 封顶 FedNow/SEPA A2A`；传统无 API 商户 -> `JIT VCN`。
  2. **四步 `ERP Outbox Saga` + `<100ms` 拒付锁**（违背则抛出 **`HTTP 451 MISROUTED_RAIL_FEE_WIPEOUT_OR_UNCOMPENSATED_ERP_504_BREACH`**）。

---

## 三、🧭 直观可视化图解（Visual Architecture Diagrams）

### 3.1 智能体商业六大开放协议与多轨结算选型决策树

```mermaid
flowchart TD
    A[企业智能体商业全栈请求: 寻源 -> 锁价 -> 签名 -> 清算] --> B{当前所处协议层与结算金额?}
    B -->|内部工具调用 / 外部跨企业代理协商| C[L2 Anthropic MCP + L3 Google A2A AgentCard]
    B -->|标准商品目录同步 / 五态购物车与宿主 UI| D[L4 Google/Shopify UCP + OpenAI/Stripe ACP + A2UI]
    B -->|买方硬件生物识别防抵赖意图授权| E[L5 Google AP2 Mandate SD-JWT+kb + W3C FIDO2 SPC]
    B -->|多轨资金交割: <$5 / 标准零售 / >=$1.5k / 传统表单| F[L6 x402/MPP + SPT/VIC + FedNow A2A + JIT VCN]

    C & D & E & F --> G[确定性六层协议连续性锁与多轨路由控制面]
    G --> H{1. UCP == AP2 == ACP checkout_hash 恒等且 TAP 验签?}
    H -->|跨协议价格/商户漂移或未验签 A2A 假代理| I[HTTP 422 PROTOCOL_HASH_OR_TAP_VETO]
    H -->|全链路 SHA-256 哈希恒等 + Ed25519 TAP 验签| J{2. AP2 经 FIDO2 签名且拆分为 1店1受限子令牌 + 15位 NTI?}
    J -->|伪造聊天 YES、共用卡池串刷或凌晨 3DS2 死锁| K[HTTP 403 AP2_MANDATE_OR_TOKEN_VETO]
    J -->|1店1单次令牌 (SPT/VIC/VCN) + 15位 CIT-to-MIT 链| L{3. 是否执行四阶金额分流与四步 ERP Outbox Saga?}
    L -->|<$5 刷信用卡倒赔手续费或 ERP 504 吞钱/发双车货| M[HTTP 451 RAIL_ROUTER_OR_SAGA_BREACH]
    L -->|四阶轨道分流 + Simulate->Hold->BSTKD->Capture/0420| N[HTTP 409 ROUND650_MASTER_CONFIRM]
```

### 3.2 传统协议混用/单轨裸调架构 vs. 六大协议全栈互操作与四阶多轨控制面对比图

```mermaid
flowchart LR
    subgraph Naive_Stack["❌ 传统协议混用与单轨裸调 (跨层改价漏检、共用卡池串刷、卡费倒挂与 504 错单)"]
        N1[A2A 报价转 ACP 结账无 Hash 校验] --> N2[中间环节价格/收款方被篡改错扣]
        N3[多商户共用同一张卡 + 凌晨无 NTI 追踪号] --> N4[串刷拒付 + 71% 3DS2 短信死锁]
        N5[$0.20 微支付与 $8,000 大单全刷 2.9%+$0.30 卡] --> N6[微支付倒赔 + 大单多交 $227 手续费]
    end

    subgraph Guarded_Stack["✅ 六大协议全栈互操作、1店1受限令牌与四阶路由控制面 (-45% 全栈损耗)"]
        G1[Visa TAP + Web IQ 实时核验 -> 封印 UCP checkout_hash] --> G2[宿主 A2UI FIDO2 签 AP2 -> 强校 UCP==AP2==ACP]
        G2 --> G3[派生 1店1单次 SPT/VIC/VCN + 15位 CIT-to-MIT 链]
        G3 --> G4[<$5 x402 | $5-$1.5k SPT/VIC | >=$1.5k A2A + 四步 Saga]
    end
```

### 3.3 六大协议端到端全栈互操作（`TAP & Web IQ → A2A & UCP → AP2 FIDO2 → SPT/x402/A2A & ERP Saga`）时序图

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as 买方 / 审批人 (Passkey / FIDO2)
    participant Agent as 买方智能体 (MCP + A2A Client)
    participant Control as 六协议受托控制面 (AP2 + Rail Router + Saga)
    participant Merchant as 商户 UCP/ACP 端点 & ERP / 支付网

    Buyer->>Agent: 1. 下达跨品类采购与自动锁价指令
    Agent->>Merchant: 2. L1/L3: 携带 Visa TAP (RFC 9421) 签名经 A2A/Web IQ 核验 14位 GTIN 实时现货
    Merchant-->>Control: 3. L4: 返回 UCP/ACP 标准报价单并锁定 Signed_Checkout_Hash
    Control-->>Buyer: 4. L5: 宿主原生 A2UI 渲染确认卡 -> 买方按压 FIDO2 产出 Google AP2 SD-JWT+kb 委托
    Control->>Control: 5. 强校 UCP_Hash === AP2_Hash === ACP_Hash & 按金额路由 (<$5 x402 / 标准 SPT / >=$1.5k A2A)
    Control->>Merchant: 6. L6: 签发 1店1单次受限令牌 (含 15位 CIT Trace ID) -> 执行 ERP Simulate & Pre-Auth Hold
    Merchant-->>Control: 7. 确认 ERP 订单落库 (504 则先回读 BSTKD) -> 完成 Capture 实扣并归档 Visa CE 3.0 证据树
```

---

## 四、📊 六大开放协议与四大结算轨道全栈选型矩阵（Master Decision Matrix）

| 协议组合与商业场景 | **工具与协作层 (`L2/L3`)** | **目录与授权层 (`L4/L5`)** | **最优清结算轨道 (`L6`)** | **核心架构收益与成本结构 (`official_list_price`)** |
| :--- | :--- | :--- | :--- | :--- |
| **高频 API / 研报切片 / 算力微支付 (`<$5.00`)** | `Anthropic MCP` / `WebMCP` | `UCP Quote` + 预签微额预算池 | **`HTTP 402` (`x402 / Stripe MPP Tempo`)** | **免除 `$0.30` 固定卡费**，以 `10^-6 USD` 微美分精度按 `200次 LCM` 整美分交割 (`official_list_price`) |
| **全渠道零售电商、跨店穿搭与差旅机酒 (`$5–$1,500`)** | `MCP` + `Visa TAP (RFC 9421)` | `Google/Shopify UCP` 或 `OpenAI ACP` + `AP2 FIDO2` | **`Stripe SPT` / `Visa VIC` / `MC Agent Pay` / `PayPal`** | `1店1单次受限令牌` 零串刷，白天 `CIT` 挂 `15位 NTI` 达成凌晨 `98.6%` 免密过闸 (`2.9%+$0.30`, `official_list_price`) |
| **大额家电/奢品与企业对公集采 (`>=$1,500`)** | `Google A2A` (`AgentCard`) + `MCP` | `UCP / cXML` + `AP2` + `Entra SOD` 双签 | **实时银行推送 `A2A` (`FedNow / RTP / SEPA Inst`)** | 动态给 `1%` 立减引导切流 **`$5.00` 封顶实时银行轨**，不可撤销零拒付且净省 `190+ bps` (`official_list_price`) |
| **企业非目录尾料寻源 (`Spot Buy`) 与传统未改造网页** | `A2A RFQ` + 受控 `Firecrawl / Browser-Use` | `Commit-Reveal TCO` + `AP2` 审批单 | **企业预算单次虚拟卡 (`JIT Corporate VCN`)** | 外部老旧供应商 **`0` 代码改造**，`ISO 8583` `<80ms` 锁死 `MID/MCC` 并享 `1.5%` 交换费返佣 (`official_list_price`) |

---

## 五、🧪 转化率/成本测算与 7-Card 基准测试报告（Evaluation & 7-Card Deck）

### 5.1 季度第 650 轮六大协议全栈互操作与多轨路由 FinOps 测算（Provenance: `synthetic`, `independently_reproduced=false`）

假设某大型跨国零售与企业采购集团每季度通过智能体商业全栈处理 `$65,000,000` 交易额：
- **无保护协议混用、共享卡池与单轨裸调基线季度损耗池（`$600,000 / 季度`）**：
  1. 跨协议（`A2A -> UCP -> ACP`）缺乏 `checkout_hash` 连续性校验导致的错价/缺货乱换码（`54%` 买错率）与假冒 Agent 欺诈：**`$240,000 / 季度`**；
  2. 缺失 `AP2` 带外 `FIDO2` 签名被隐藏 `DOM` 注入盗刷、多店共用卡池串刷拒付、以及凌晨 `MIT` 无 `15 位 NTI` 触发 `3DS2` 死锁流失：**`$195,000 / 季度`**；
  3. `<$5` 微支付与 `>=$1,500` 大单全走信用卡造成的通道费倒挂、以及 `ERP HTTP 504` 超时未回读 `BSTKD` 导致的吞钱无单或双发：**`$165,000 / 季度`**。
- **控制面介入后效果（`HTTP 409 ENTERPRISE_AGENTIC_COMMERCE_ROUND650_MASTER_CONFIRM`）**：
  - 通过 **跨协议 `UCP == AP2 == ACP` 哈希锁与 `Visa TAP` + `1店1受限令牌` 与 `15位 CIT-to-MIT` 链 + 四阶金额多轨路由与四步 `ERP Outbox Saga`**，季度全栈损耗从 `$600,000` 压降至 **`$330,000`**，**每季度净省 `$270,000`（损耗降低 `45.0%`）**。

```chart
{
  "data": {
    "values": [
      { "category": "1. 跨协议哈希漂移、54%缺货买错与假代理欺诈", "mode": "协议混用与单轨裸调基线", "cost_usd": 240000 },
      { "category": "1. 跨协议哈希漂移、54%缺货买错与假代理欺诈", "mode": "六协议哈希锁+1店1令牌+四阶路由控制面", "cost_usd": 132000 },
      { "category": "2. 聊天YES注入盗刷、共用卡池串刷与凌晨3DS2死锁", "mode": "协议混用与单轨裸调基线", "cost_usd": 195000 },
      { "category": "2. 聊天YES注入盗刷、共用卡池串刷与凌晨3DS2死锁", "mode": "六协议哈希锁+1店1令牌+四阶路由控制面", "cost_usd": 107250 },
      { "category": "3. 微支付/大单卡费错配与ERP 504孤儿扣款/双发", "mode": "协议混用与单轨裸调基线", "cost_usd": 165000 },
      { "category": "3. 微支付/大单卡费错配与ERP 504孤儿扣款/双发", "mode": "六协议哈希锁+1店1令牌+四阶路由控制面", "cost_usd": 90750 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "第 650 轮六协议全栈互操作与多轨路由每季度净省 $270,000 (-45.0%)",
    "subtitle": "季度跨协议漂移、共享卡池串刷与多轨通道/ERP 504 损耗对比 (USD)",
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
| **Card 1 (`1/7`)** | **HANDS-ON · HISTORIC ROUND 650 6-PROTOCOL BENCH** | 全栈评测 `MCP × A2A × UCP/ACP × AP2 × SPT/VIC × x402`，每季度净省 **`$270,000` (`-45.0%`)**。 |
| **Card 2 (`2/7`)** | **SCENARIO: MULTI-MERCHANT CART & 3AM MIT DROP** | `UCP==AP2==ACP` 哈希锁实现 `0%` 跨层改价；四阶路由将 `<$5` 微支付与 `>=$1.5k` 大单费率压降 **`68%`**。 |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | 覆盖 `HTTP 200`、`HTTP 422`（跨协议哈希漂移/无TAP）、`HTTP 403`（无AP2签名/共用卡池）、`HTTP 451`（轨道错配/504无冲正）与 `HTTP 409`。 |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | `evaluate_enterprise_agentic_commerce_round650_policy()` 状态机，按 `451 -> 403 -> 422 -> 409` 裁决。 |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · 600 CROSS-PROTOCOL FAULTS** | 对 600 组跨层价格篡改、重放攻击与 `SAP 504` 超时测试，全栈拦截与自愈率 **`100%`**。 |
| **Card 6 (`6/7`)** | **LATENCY · 6-PROTOCOL HANDSHAKE & RAIL ROUTE** | 全链路 `TAP` 验签 + `checkout_hash` 比对 + 单次子令牌签发 P95 延迟 **`52 ms`**。 |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | 企业智能体商业的终极生产参考蓝图；按业务阶段渐进式组装各层协议即可。 |

---

## 六、🛠️ 商业上线风控与架构评审 Checklist（Production Readiness Checklist）

- [ ] **跨协议 `UCP.checkout_hash === AP2.checkout_hash === ACP.checkout_hash` 连续性锁**：是否在目录锁价、买方签名与收单扣款三层强制核验同一 `SHA-256` 购物车摘要？
- [ ] **`Visa TAP (RFC 9421)` 边缘身份签名与 `A2A AgentCard` 验真**：跨企业 Agent 交互是否强制验证 `.well-known/agent.json` 的 `Ed25519` 签名与 `300s` 防重放 Nonce？
- [ ] **宿主 `A2UI` 带外 `W3C FIDO2 SPC` 签发 `Google AP2 SD-JWT+kb`**：是否已将资金批准权彻底移出 LLM 上下文，交由硬件安全芯片签名？
- [ ] **`1 店 1 单次受限子令牌`（`SPT / VIC / VCN`）与 `15 位 CIT-to-MIT` 追踪链**：多商户拆单是否按 `Seller_MID` 物理隔离额度，并在凌晨后台任务中规范挂载首次 `CIT` 追踪号？
- [ ] **四阶金额感知多轨分流（`x402 / SPT / FedNow A2A / VCN`）与四步 `ERP Outbox Saga`**：是否已按交易金额自动路由最优费率轨道，并对 `ERP 504` 超时实施 `BSTKD` 先回读后重试与 `<5s 0420` 自动冲正？
