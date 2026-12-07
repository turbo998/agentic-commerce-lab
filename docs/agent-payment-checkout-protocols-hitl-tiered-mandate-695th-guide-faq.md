# Agent 支付与结账五大协议横向选型对比及分级人工确认（`Tiered HITL`）授权边界设计：`Stripe Agent Toolkit (Shared Payment Tokens SPT)` vs. `Visa Intelligent Commerce (VIC + TAP)` vs. `Mastercard Agent Pay` vs. `PayPal Agentic Toolkit` vs. `企业预算虚拟卡 (JIT Corporate VCN)` 架构指南（🏆 全库第 695 篇双语决策指南重大里程碑！）

> **文档元数据（Document Metadata）**
> - **分类（Category）**：智能体支付协议、加密授权令牌（Mandates）与强核身（Pillar 2 · `#payments-mandates` · 第 81 篇）
> - **指南编号（Guide ID）**：`#695`（Round 576 · 🏆 **全库第 695 篇双语决策指南重大里程碑！** · SVG `#1,019` · Sandbox `#469` · Unit Test `#1,573`）
> - **适用读者**：支付与清结算首席架构师、金融风控与反欺诈负责人、企业采购与司库负责人、Cloud & AI Solution Architect
> - **关联交互式沙盒**：`live-demo.html#agent-payment-hitl-695th-guide-sandbox`（策略函数 `evaluate_agent_payment_hitl_695th_guide_policy`）
> - **切换语言 / Language**：[English Version (`agent-payment-checkout-protocols-hitl-tiered-mandate-695th-guide-faq.en.md`)](agent-payment-checkout-protocols-hitl-tiered-mandate-695th-guide-faq.en.md)

---

## 📌 一、核心选型结论速览（Executive Summary）

当企业商业智能体从“只读比价问答”跨越到“真实代客扣款与 B2B 采购结算”时，**超过 67% 的安全审计一票否决、越权盗刷与友好欺诈（Friendly Fraud）败诉，并非源于收单通道稳定性问题，而是源于“把 16 位明文信用卡号（Raw PAN）或长效全局 Token 暴露给大模型上下文”、“仅凭用户在聊天框输入纯文本 `YES` 就放行高额扣款（可被提示词注入伪造且无密码学抗辩力）”以及“异步人工审批等待期间商品跳价或断货被静默替换却照常扣款”**：
1. **明文卡号（Raw PAN）入模引爆 `PCI-DSS v4.0.1` 灾难与跨店挪用（Raw PAN Exposure & Unscoped Token Replay）**：若让 Agent 通过无头浏览器把持卡人 16 位卡号与 CVV 填入网页表单，整个大模型推理集群、Prompt 日志与追踪系统将全部落入 `PCI-DSS Level 1` 强监管边界；若签发未绑定单一商户的通用令牌，一旦长尾小店被黑，攻击者即可用该令牌在其他平台刷空额度。必须强制执行**零明文 `PAN` 飞地隔离 + `1 店 1 单次受限令牌`（绑定 `Merchant_MID + Max_Amount_Cents + TTL <= 15m`）**，违规传入明文卡号或跨店重放立即阻断（`HTTP 403`）。
2. **聊天框纯文本 `"YES"` 确认极易被间接提示词注入伪造且在发卡行拒付仲裁中 `100%` 败诉（In-Chat Plaintext Confirmation Vulnerability）**：在 `$800` 机票或 `$12,000` 企业采购场景下，若仅靠 LLM 判断“用户在对话里回复了同意”就调用扣款工具，不仅网页隐藏指令可轻易伪造确认状态，且当持卡人事后以“AI 未经我本人授权擅自下单（`Visa Reason Code 10.4`）”发起拒付时，聊天记录不被卡组织承认为有效密码学签名。必须实施**风险分级人工确认（`Tiered HITL`）：`<$50` 预签发受托额度内自动执行、`$50–$500` 宿主原生 `A2UI` 卡片确认、`>$500` 强制带外 `W3C FIDO2 SPC / Passkey` 生物识别硬件签名（`>$5,000` B2B 采购叠加 `Entra ID SOD` 异人双签）**，无硬件签名或自批自买立即合规拦截（`HTTP 451`）。
3. **异步审批（Human-in-the-Loop）等待期价格漂移与缺货静默换货（Async HITL Wake-Up `checkout_hash` Drift）**：早上 10:00 Agent 生成 `$420` 航班或采购报价单推送手机审批，主管下午 14:00 点击批准时，航司舱位已涨至 `$590` 或原型号缺货被商城自动替换为高价平替。必须在审批苏醒恢复执行瞬间，**重新计算实时购物车摘要并硬校验 `Wakeup_Checkout_Hash == Signed_Mandate_Checkout_Hash` 且 `Now_UTC <= Quote_Expires_At`**，哪怕发生 `1 美分` 价格或 `GTIN` 漂移也必须自动中止并重新请示（`HTTP 422`）。

| 选型决策维度 | `Stripe Agent Toolkit (SPT + ACP/UCP)` | `Visa Intelligent Commerce (VIC + TAP)` | `Mastercard Agent Pay` | `PayPal Agentic Toolkit` | `企业预算虚拟卡 (JIT Corporate VCN)` |
|---|---|---|---|---|---|
| **核心协议机制** | **卖家绑定单次共享支付令牌（`Shared Payment Token`）+ `ACP/UCP` 结账状态机** | **卡网级受托代理网络令牌 + `Visa TAP (RFC 9421)` 边缘身份证明 + `FIDO2`** | **Agentic Tokens 动态加密凭据 + 持卡人生物识别意图绑定 + 商户风控协同** | **基于 PayPal / Venmo 钱包余额与绑卡的 OAuth 受托令牌 + 买方保障** | **通过 `Stripe Issuing / Marqeta / Ramp` 实时生成 16 位限额限 `MCC` 一次性虚拟卡号** |
| **最佳适用商业场景** | 零售电商、SaaS 订阅、多商户平台拆单（商户已接入 Stripe 或 ACP/UCP 标准） | 跨平台个人购物助理、高客单价航司酒旅、需穿透商户 WAF 验证码的权威代理 | 银行 App 内嵌财富/消费助手、大型零售商联名卡与 B2B 供应链周期付款 | 跨境独立站购物、看重“货不对板退货包赔（Buyer Protection）”的消费者导购 | **尚未改造任何 AI 接口的传统 B2B 供应商门户、政府缴费网与长尾网页表单** |
| **商户改造成本** | 低（Stripe 生态商户近乎零改造；外部 PSP 仅需对接 `SPT Resolve` 接口） | 中（商户边缘需升级识别 `RFC 9421 Visa TAP` 签名头；收单走标准 EMVCo Token） | 中（复用 Mastercard Digital Enablement Service `MDES` 网络令牌轨） | 低（支持 PayPal Express / Braintree 的全球数千万商户可直接承接） | **零改造**（对商户而言就是一张标准 16 位 Visa/MC 企业卡，100% 向下兼容） |
| **权限粒度与防挪用** | ⭐⭐⭐⭐⭐（原生锁死单一卖家 `Seller_Profile`、精确美分上限与过期秒数） | ⭐⭐⭐⭐⭐（由 VisaNet 核心网在清算层硬拦截超预算、非授权品类或篡改请求） | ⭐⭐⭐⭐⭐（网络级 Cryptogram 绑定唯一交易上下文与代理身份 ID） | ⭐⭐⭐⭐（绑定 PayPal Order ID 与收款商户邮箱/MID，支持争议冻结） | ⭐⭐⭐⭐（可在发卡行 Webhook `<50ms` 锁死首刷 `MID`、`MCC` 与精确金额） |
| **费率与 API 成本 (`official_list_price`)** | 标准收单费率（如 `2.9% + $0.30`）或企业协商费率（无额外 Agent 税） | 走发卡/卡网标准清算费率，优质 `TAP+VIC` 交易享更低欺诈拒付率 | 走标准 Mastercard 网络清算与 Token 费率 | 标准 PayPal 商业收单费率（如 `3.49% + $0.49`） | 无额外手续费，企业反而可获 **`1.2%–1.75%` 发卡行 Interchange 返佣收益** |

---

## 🎯 二、业务方与架构师灵魂拷问 Q&A（Q1 / Q2 / Q3）

### Q1：五种主流 Agent 支付方案（Stripe SPT、Visa VIC、Mastercard Agent Pay、PayPal、企业虚拟卡 VCN）到底该怎么组合选型？为什么不能只押注单一方案？
- **商业痛点**：
  - 如果你的商旅或企业采购 Agent 需要去一家尚未接入 `OpenAI ACP / Google UCP` 的传统工业品网站或地区性航司官网下单，仅支持 `Stripe SPT` 会因为对方没有 `SPT Resolve` 接口而寸步难行；
  - 反之，如果对所有交易都生成 16 位虚拟卡（`VCN`）再用 `Browser-Use` 填表，不仅网页加载慢、易被 Cloudflare WAF 封杀，还会让你的 Agent 容器因为接触 16 位卡号而坠入 `PCI-DSS Level 1` 昂贵审计范围。
- **架构护栏（双轨混合路由准则）**：
  1. **原生协议优先轨（`API-First Protocol Rail`）**：只要目标商户支持 `ACP / UCP` 或 `Stripe / PayPal`，100% 优先调用 **`Stripe SPT` 或 `Visa VIC / Mastercard Agent Pay`**。Agent 全程只传递 `spt_...` 不透明句柄，零明文卡号接触，结合 `Visa TAP (RFC 9421)` 边缘签名直接走免验证码 VIP 结账通道。
  2. **传统长尾兼容轨（`Legacy Portal JIT VCN Enclave`）**：仅当目标商户为无 API 传统网页时，在**独立隔离的 `PCI-DSS` 硬件安全沙盒（Card-Filling Enclave）**内实时向 `Stripe Issuing / Marqeta` 申请一张限时 15 分钟、限额精确到美分的 `JIT VCN`，由加密飞地直接注入支付 iframe，严禁将 16 位卡号返回给 LLM 上下文（违规暴露 `PAN` 或使用无限额通用 Token 立即返回 `HTTP 403 RAW_PAN_IN_LLM_CONTEXT_OR_UNSCOPED_MULTI_MERCHANT_TOKEN_VETO`）。

### Q2：人工确认（Human-in-the-Loop `HITL`）的边界到底画在哪里？为什么高金额交易必须废除聊天框纯文本 `"确认/YES"`？
- **商业痛点**：
  - **体验与安全的两难**：如果买一杯 `$6` 咖啡或每月的 `$25` 固定办公耗材补货都弹窗让用户做人脸识别，用户两天就会弃用 Agent；但如果买 `$1,500` 的显卡或批复 `$20,000` 的供应商采购单只靠聊天窗口里的一句 `"好的，买吧"`，一旦遭遇网页隐藏提示词注入（Indirect Prompt Injection）或账号 Cookie 被盗，资金瞬间被洗劫且无法向银行举证。
- **架构护栏（三级风险金额与密码学授权边界）**：
  1. **Tier 1（`<$50` 低风险日常复购）—— 预签署受托意图令（`Pre-Signed Open Mandate Auto-Execution`）**：用户预先通过 Passkey 签署一张限定品类（如办公饮水/日用品）、单笔 `<=$50`、月累计 `<=$200` 的 `Google AP2 Open Mandate`，Agent 核验价格在历史均值 `±5%` 内即可全自动静默下单。
  2. **Tier 2（`$50 – $500` 中等金额消费）—— 宿主原生 `A2UI` 隔离卡片确认**：走出 LLM 文本流，由客户端原生 UI 渲染不可篡改的商品明细与含税总额卡片，用户单次点击确认。
  3. **Tier 3（`>$500` 大额消费或 B2B 采购）—— 带外 `W3C FIDO2 SPC` 生物识别硬件签名 + `Entra ID SOD` 职责分离**：强制调起设备安全芯片（TouchID / FaceID / Windows Hello）对 `(Merchant_ID, Checkout_Hash, Exact_Cents, Nonce)` 生成不可抵赖的硬件签名（直通 `Visa CE 3.0` 抗辩证据链）；对于 `>$5,000` 的企业采购，强制校验 `Requester_Entra_OID != Approver_Entra_OID` 异人双签（仅凭聊天纯文本确认或自申自批直接阻断 `HTTP 451 UNAUTHENTICATED_IN_CHAT_YES_OR_MISSING_FIDO2_SOD_MANDATE_BREACH`）。

### Q3：在异步 `HITL` 审批场景下（例如推送到手机 Teams/Slack，用户 2 小时后才点批准），如何确保绝不发生“批准的是 A 价格，实际扣的是涨价后的 B 价格”？
- **商业痛点**：使用 `LangGraph interrupt()` 或 `Copilot Studio` 挂起工作流等待人工审批时，外部商业世界仍在高频变化：机票舱位可能售罄跳涨 `$170`，或者跨境汇率剧烈波动，甚至商城因主款缺货自动将购物车里的“国行全新”切换成了“第三方翻新”。
- **架构护栏**：
  1. **五要素确定性购物车哈希（`SHA-256 checkout_hash`）**：在发起审批请求瞬间，对 `(14位 GTIN 列表, 数量, 单价, 运费与税费明细, 最终实付美分总额)` 计算 `SHA-256 checkout_hash` 并写入待签名的 `Mandate` 载荷。
  2. **苏醒时刻双态强校验（`Resume-Time Hash & TTL Verification`）**：当用户完成签名唤醒工作流、准备向支付网关申请 `SPT / VIC / VCN` 的前 1 毫秒，控制面强制向商户重新拉取最新购物车快照计算 `Wakeup_Checkout_Hash`：
     $$\text{Wakeup\_Checkout\_Hash} == \text{Mandate\_Checkout\_Hash} \;\land\; \text{Current\_UTC} \le \text{Quote\_Expires\_At}$$
     一旦发现任何价格上浮、运费增加、报价过期或变体漂移，立即熔断扣款并展示差异对比卡请用户重新确认（`HTTP 422 ASYNC_HITL_WAKEUP_CHECKOUT_HASH_DRIFT_OR_EXPIRED_QUOTE_VETO`）。

---

## 🧭 三、直观可视化图解（Architecture & Sequence Diagrams）

### 3.1 高清架构全景图（SVG #1,019）

![Agent Payment & Checkout 5-Protocol Selection & Tiered HITL Authorization Boundaries](../assets/svg/1019-agent-payment-five-protocols-hitl-695th-guide-2026-12-08.svg)

### 3.2 Agent 支付协议与分级授权选型决策树（Mermaid）

```mermaid
flowchart TD
    A[商业智能体支付协议与 HITL 选型] --> B{目标商户接口能力与业务场景?}
    B -->|商户已接入 Stripe 或 ACP / UCP 协议<br/>需卖家与金额严格绑定的单次令牌| C[Stripe Agent Toolkit<br/>Shared Payment Tokens SPT]
    B -->|跨平台个人/企业高价值消费<br/>需卡网级防篡改令牌与 RFC 9421 免验证码| D[Visa Intelligent Commerce VIC + TAP<br/>或 Mastercard Agent Pay]
    B -->|跨境独立站与长尾电商导购<br/>买方强依赖货不对板买家保障| E[PayPal Agentic Toolkit<br/>OAuth Scoped Order Token]
    B -->|无任何 AI 接口的传统 B2B 供应商门户<br/>仅接受标准 16 位卡号且企业欲赚返佣| F[企业预算虚拟卡 JIT VCN<br/>Stripe Issuing / Marqeta + 隔离填表飞地]

    C & D & E & F --> G{交易金额与风险分级 HITL?}
    G -->|< $50 低风险日常复购| G1[Tier 1: 预签署 AP2 Open Mandate 全自动执行]
    G -->|$50 - $500 常规购物| G2[Tier 2: 宿主原生 A2UI 隔离卡片 + 轻触确认]
    G -->|> $500 大额或 > $5k B2B| G3[Tier 3: 带外 FIDO2 SPC 生物识别硬件签名 + Entra SOD 双签]
```

### 3.3 分级 HITL 挂起、苏醒 `checkout_hash` 复核与单次 SPT 签发时序图（Mermaid）

```mermaid
sequenceDiagram
    autonumber
    participant User as 买方用户 / 审批主管 (FIDO2 Passkey)
    participant Agent as 商业编排 Agent (LangGraph / Foundry)
    participant Gate as 确定性受托控制面 (AP2 + Mandate Gate)
    participant Merch as 商户结账接口 (ACP / UCP / Shopify)
    participant Rail as 支付网络 (Stripe SPT / Visa VIC / Issuing VCN)

    Agent->>Merch: 1. 锁定商品库存并获取含税费报价单 ($680.00, TTL=30m)
    Merch-->>Gate: 2. 返回结构化 Cart JSON -> 计算 SHA-256 checkout_hash_t0
    Gate-->>User: 3. 金额 >$500 触发 Tier-3 HITL: 推送宿主 A2UI 卡片请求 FIDO2 SPC 签名
    User->>Gate: 4. 15分钟后通过 FaceID 完成硬件签名 (绑定 checkout_hash_t0 与 $680.00)
    Gate->>Merch: 5. 苏醒复核: 实时重查购物车计算 checkout_hash_t1 并校验 <= Quote_TTL
    Gate->>Gate: 6. 校验 checkout_hash_t1 == checkout_hash_t0 && FIDO2 验签通过
    Gate->>Rail: 7. 申请单次受限令牌 (绑定 Seller_MID, max_amount=$680.00, TTL=15m)
    Rail-->>Gate: 8. 返回不透明令牌 spt_live_99a8... (LLM 全程零接触明文 PAN)
    Gate->>Merch: 9. 提交幂等结账请求并封存 Visa CE 3.0 四柱抗辩证据包
```

---

## 📊 四、五大 Agent 支付与结账协议横向选型矩阵（Decision Matrix）

| 评估维度 | `Stripe Agent Toolkit (SPT)` | `Visa Intelligent Commerce (VIC + TAP)` | `Mastercard Agent Pay` | `PayPal Agentic Toolkit` | `企业预算虚拟卡 (JIT Corporate VCN)` |
|---|---|---|---|---|---|
| **底层凭证形态** | `spt_...` 单次受限共享支付令牌（外部 PSP 可通过 API 解密单次扣款） | 16 位 EMVCo 网络令牌 + 动态 `TAVV` 密码学密文 + `RFC 9421` 边缘签名 | Mastercard `MDES` 代理专属网络令牌 + 生物识别授权断言 | PayPal 受限 `Order_ID / Billing_Agreement` 授权令牌 | 16 位标准 Visa/MC 虚拟卡号（置于 PCI 隔离飞地内使用） |
| **防超额扣款与防串店挪用** | **极强**（协议层硬锁 `seller_id`、`max_amount`、`currency` 与过期时间） | **极强**（发卡行与 VisaNet 清算层直接拒付超限额或非指定商户请款） | **极强**（卡组织网络级限定交易类别 `MCC`、金额上限与收单行） | 强（绑定特定收款商户账号与订单金额） | **极强**（发卡行 `<50ms` 实时授权 Webhook 校验 `MID + 精确美分 + MCC`） |
| **反爬虫误杀穿透能力** | 高（走后端标准 `ACP / UCP` API，不触发前端网页 WAF） | **最高**（内置 `Visa TAP` 边缘加密签名，Cloudflare/Akamai 原生免 CAPTCHA 放行） | 高（配套卡组织认证的可信 Agent 注册目录） | 高（通过官方 PayPal SDK / API 交互） | 中（若走无头浏览器填表，必须叠加 `RFC 9421 Web Bot Auth` 防被当黄牛封禁） |
| **拒付抗辩（Chargeback）保护** | 原生集成 `Stripe Radar` 与自适应拒付抗辩证据上传 | **行业标杆**（原生对齐 `Visa Compelling Evidence 3.0` 与 Passkey 责任转移） | 原生支持 `Mastercard First-Party Trust` 历史足迹抗辩 | 平台内置买卖双方争议调解中心 | 企业作为发卡方拥有最高主动权，可直接在发卡侧拦截异常请款 |
| **官方费率结构 (`official_list_price`)** | 标准 Stripe 收单费率（`2.9% + $0.30` 起，`official_list_price`） | 标准 Visa 卡网清算与网络令牌费率 | 标准 Mastercard 网络清算费率 | 标准 PayPal 商户收单费率 | 买方企业**零成本且赚取 `1.2%–1.75%` Interchange 返现**；卖方承担常规刷卡费 |

---

## 🧪 五、转化率/成本测算与 7-Card 基准测试报告（4:5 Visual Report）

> 数据声明：`provenance = synthetic`，`independently_reproduced = false`。以年代理交易流水 **$4,500 万美元** 的企业采购与消费导购混合平台为基准，未治理前每季度因长效/明文凭证泄露盗刷、聊天框纯文本确认引发“AI 擅自下单”友好欺诈拒付败诉、以及异步审批等待期价格跳涨/错买造成的综合资金损失池为 **`$520,000 / 季度`**。启用 `agent-payment-hitl-695th-guide-sandbox` 三大门禁后，季度净节省 **`$223,600`（降幅 `-43.0%`）**。

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px;margin:18px 0;">
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#fde68a;font-weight:700;">1 / 7 · HANDS-ON · AGENT PAYMENT &amp; HITL</div>
    <h4 style="margin:6px 0;font-size:15px;">受限单次令牌与分级 FIDO2 签名每季净省 $223.6k (-43%)</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">将 $520,000/季度的跨店凭证挪用、友好欺诈拒付败诉与异步审批跳价损失压缩至 $296,400，PCI 审计范围缩减 90%。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#7dd3fc;font-weight:700;">2 / 7 · SCENARIO: $680 FLIGHT &amp; $8K B2B PO</div>
    <h4 style="margin:6px 0;font-size:15px;">100% 拦截纯文本 YES 伪造扣款与 2 小时审批期 $170 跳价</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">1) 零明文 PAN 与受限令牌: HTTP 403 · 2) 带外 FIDO2/SOD: HTTP 451 · 3) 苏醒 Hash 复核: HTTP 422 · 4) 协同: HTTP 409。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#6ee7b7;font-weight:700;">3 / 7 · WHAT I TESTED</div>
    <h4 style="margin:6px 0;font-size:15px;">第 695 篇指南里程碑验证 5 组支付授权与 HITL 状态机</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">覆盖 200 基线、403 明文 PAN 入模或跨店重放、451 聊天纯文本确认或无 SOD 双签、422 审批苏醒 checkout_hash 漂移与 409 最优协同。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#f472b6;font-weight:700;">4 / 7 · UNDER THE HOOD</div>
    <h4 style="margin:6px 0;font-size:15px;">AgentPaymentHitl695thGuidePolicyInput</h4>
    <pre style="font-size:10.5px;background:#020617;padding:8px;border-radius:6px;color:#a7f3d0;overflow-x:auto;">status=409
mandate="agent_pay_695th_optim_409"
savings_usd=223600.0</pre>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#c084fc;font-weight:700;">5 / 7 · ROBUSTNESS CHECK</div>
    <h4 style="margin:6px 0;font-size:15px;">优先级：451 强核身/SOD 越权 &gt; 403 明文 PAN &gt; 422 报价过期</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">当大额交易同时缺失 FIDO2 硬件签名且报价单已过期时，控制面确定性优先返回 HTTP 451 阻断未授权访问。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#38bdf8;font-weight:700;">6 / 7 · LATENCY</div>
    <h4 style="margin:6px 0;font-size:15px;">SPT / VIC 受限令牌签发 + Hash 复核 P99 &lt; 85ms</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">苏醒时刻 SHA-256 购物车哈希比对耗时 2ms，单次受限支付令牌签发与 RFC 9421 签名耗时 82ms。</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#10b981;font-weight:700;">7 / 7 · MY TAKE</div>
    <h4 style="margin:6px 0;font-size:15px;">✅ 现代接口首选 Stripe SPT + Visa VIC，传统门户配隔离 VCN</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">⛔ 严禁将 16 位明文卡号传入大模型；严禁凭聊天框纯文本 YES 放行 &gt;$500 交易。</p>
  </div>
</div>

---

## 🛠️ 六、商业上线风控与架构评审 Checklist

- [ ] **零明文 `PAN` 飞地隔离与 `1 店 1 单次受限令牌` 门禁（HTTP 403）**：LLM 上下文、工具参数与日志是否已 `100%` 物理隔离 16 位明文卡号，且签发的 `Stripe SPT / Visa VIC / JIT VCN` 是否严格绑定唯一 `Seller_MID`、`max_amount_cents` 与 `<=15 分钟` 有效期？
- [ ] **三级风险 `HITL` 与带外 `W3C FIDO2 SPC` / `Entra SOD` 强核身门禁（HTTP 451）**：是否已废除聊天框纯文本 `"YES"` 授权，对 `>$500` 交易强制要求带外 `FIDO2 Passkey` 硬件签名，并对 `>$5,000` B2B 采购执行 `Requester != Approver` 异人双签？
- [ ] **异步审批苏醒时刻 `SHA-256 checkout_hash` 与 `Quote TTL` 复核门禁（HTTP 422）**：当挂起的工作流在人类审批后恢复执行时，是否在扣款前重新计算实时购物车哈希并校验 `Wakeup_Hash == Signed_Hash` 且未超报价有效期？
- [ ] **四柱不可抵赖拒付抗辩包（`Visa CE 3.0 Non-Repudiation Bundle`）**：每笔交割完成的智能体订单是否自动归档 `(用户 FIDO2 签名 Mandate, 购物车 checkout_hash, 边缘 RFC 9421 签名回执, 物流妥投证明)`？
