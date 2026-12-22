# 买方 Agent Vault 与卖方 SPT：网络准入、购买授权与售后责任选型

[English](buyer-agent-vault-vs-seller-spt-network-enrollment-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪度报告](../reports/2026-12-22-commerce-selection/buyer-agent-vault/index.html)

## ① 摘要：买方平台支付凭据供应不等于卖方收单

**按经营角色选型，不按共同的“token”名称选型。** Stripe Vault for agents 面向需要取得卡组织支付凭据的买方 Agent 平台；卖方 shared payment token 向指定卖方 Stripe profile 授予受限支付访问。直接参与 Visa Intelligent Commerce / Mastercard Agent Pay 则是另一种准入和商业集成选择，不会因为发布导购工具就自动获准。三者可以参与同一笔购买，但授权、生命周期和售后责任不能互换。[S1–S5]

Stripe Vault 官方公告日期是 **2026-12-18**；agentic-token 文档明确为**面向选定用户的 private preview**。公告不能证明预览开始日期、GA 日期、普遍受理或生产 SLA。其示例采用 `2026-12-16.preview`，卖方 SPT 示例采用 `2026-09-30.preview`；应确认账户实际启用的版本和能力。**不能把卖方 SPT 的支持国家列表复制成 Vault 预览覆盖范围。** 证据访问日期为 **2026-12-23 BJT**，本研究已读取官方一手正文。

**合成案例**：面向零售或企业差旅的导购助手在多个独立商户间选择。一家商户支持卖方 SPT；另一家仅在获准结账集成中受理网络型 Agent 支付；第三家需要买家接管。卡品牌标志不能证明具体路由已受理或获授权。本专题研究**买方平台/卖方角色边界及网络准入**，不重复推荐费开票、周期扣款或密码学内部机制。未收集凭据，未执行支付。

这是原创架构就绪度研究，不是模型或商业实测 benchmark：`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标均显式为 `null`。

## ② Q1 / Q2 / Q3：先确定角色、受理和生命周期

### Q1：已有卖方 SPT，Vault 新增了什么？

卖方 SPT 向**特定卖方的 Stripe profile**授权，并带有币种、金额和有效期限制。卖方可采用获准的 Stripe 流程，或在配置及合同许可时走第三方处理商；官方对该卖方外部解析路径说明了一次性解析语义。收款、报表、退款按后续支付集成处理。能接收 SPT 的工具不等于新的商户收单协议。[S3]

Vault agentic token 绑定的是**Agent 平台**，不是单一商户。Stripe 文档说明由其代平台完成卡组织注册、取得网络 token requestor ID。买家批准的购买仍包含卖方与支出细节；平台绑定不意味着可以跨商户任意消费。当前文档支持 Visa / Mastercard 卡，且仅限该私有预览；“未来增加”的卡组织不计为当前能力。[S1][S2]

因此不是“一个 SPT 到处付款”。相似对象名称隐藏不同接收方角色。每次购买都记录 `integration_route` 与 `role_owner`，不要靠 token 字符串外观派单。支付实现使用官方提供方/库；凭据不进入模型上下文、聊天记录或通用遥测。

### Q2：Vault 是否消除了网络准入并保证结账？

**它改变由谁执行网络集成，不会消除前置条件。** Stripe 说明由其注册平台并供应网络 requestor ID。仍须确认预览准入、法律条款、资金来源、买家地区、商户/收单方受理以及具体结账集成。买家仍可能需要托管身份验证；跳转返回不等于验证成功，必须重新取得提供方当前状态。[S2]

直接参与 Visa / Mastercard 项目具有独立的准入、产品与合作伙伴要求。应以责任矩阵比较直接接入与 Stripe 代接入，不宣称哪条更便宜或更广覆盖。本研究未证明任何假设平台已获准直连，也未建立发卡行/收单行覆盖百分比。Mastercard 所引公告日期为 **2025 年**，不是 2026 年 12 月新发布。[S4][S5]

确定性控制面将批准绑定到卖方、订单/报价版本、金额、币种、期限和获准动作。运费/税费或商户变化后重新计价和批准。提供方预算上限只是技术限制，不是耗尽剩余额度或替换商户的业务授权。

### Q3：撤销、预留或提交付款能当成结算成功吗？

**不能。** Vault issued-token 流程中的状态说明凭据可用性，不能证明商户已请款、接单或出票。文档允许在已批准 mandate 的剩余预留额度内多次解析，与卖方 SPT 的一次性外部解析不同。不能把两条路由的重试和生命周期规则互相套用。[S2][S3]

撤销 Vault SPT 只停止**未来解析**，不会使已返回凭据或底层 agentic token 自动失效。因此买家点击取消后，还需订单/支付核对：停止新提交，查询现有商户订单和 PSP 交易，在适用时走原责任方取消/退款。不能承诺撤销等于商户订单取消。[S2]

分别维护 `approval`、`credential_availability`、`payment`、`merchant_order`、`servicing`。超时后按原尝试引用与状态查询排查，不立即换购买身份或追加另一条支付路由。卖方 SPT 由 Stripe 处理时，已有 PaymentMethod 式报表和退款说明；但本轮一手来源**未完全建立 Vault 专属争议分配、退款责任、费率和责任承担**。上线前指定运营责任方并取得书面合同答案。

## ③ 三幅图：角色决策、端到端架构与购买授权

以下是逻辑责任框，不是自创厂商图标；所有分支用文字说明，不依赖颜色。

### 路由决策树

先看平台角色，再看实际商户受理；缺失前提时交还买家。

```mermaid
flowchart TD
    A["合成购物提案"] --> B{"我们运营哪种角色？"}
    B -->|卖方集成| C["核验卖方 SPT 资格与 profile"]
    B -->|买方 Agent 平台| D{"Vault 预览或直连网络已获准？"}
    D -->|否或未知| H["买家接管，不自主付款"]
    D -->|是| E{"商户结账受理这一具体路由？"}
    E -->|否或未知| H
    E -->|是| F["核验买家批准、报价、卖方与限额"]
    C --> F
    F --> G{"提供方就绪且业务授权仍有效？"}
    G -->|否或已变化| H
    G -->|是| I["一次获准尝试，核对支付与订单"]
```

### 端到端架构

支付数据面与模型记忆隔离；并列路由是每次尝试的替代选项，不是双重提交。

```mermaid
flowchart LR
    subgraph CP["控制面"]
        U["买家"] --> A["Agent 比较并提案"]
        A --> P["身份、政策、报价与批准"]
        M["商户能力登记"] --> P
    end
    subgraph DP["支付与订单数据面"]
        P --> J["尝试账本与 outbox"]
        J --> R["确定性路由适配器"]
        R --> V["获准 Vault Agent 集成"]
        R --> S["卖方限定 SPT 集成"]
        R --> N["获准卡组织直连集成"]
        V --> C["商户结账与支付责任方"]
        S --> C
        N --> C
        C --> E["状态事件与查询核对"]
        E --> J
        E --> O["订单、履约与售后账本"]
    end
    O --> H["人工例外与买家状态"]
    H --> U
```

### 授权与订单时序

托管买家验证留在提供方；就绪核验先于商户提交，但不替代接单证据。

```mermaid
sequenceDiagram
    participant B as 买家
    participant A as Agent
    participant P as 政策与批准服务
    participant V as 获准支付提供方
    participant M as 商户结账
    participant L as 尝试与售后账本
    A->>P: 卖方、当前报价和拟执行动作
    P-->>B: 路由、总额、期限与取消边界
    B->>P: 批准精确购买范围
    P->>L: 保存批准范围与唯一尝试
    P->>V: 请求获准提供方流程
    opt 提供方要求托管验证
        V-->>B: 官方验证流程
        B->>V: 完成验证
        P->>V: 读取当前就绪状态
    end
    alt 当前批准和提供方就绪均确认
        P->>M: 经获准适配器提交一次
        M-->>L: 支付引用与订单状态
        L->>M: 核对未知或后续结果
        L-->>B: 分别显示支付、订单和售后状态
    else 就绪未知或报价变化
        P-->>B: 暂停，重新审核或接管
    end
```

## ④ 对比矩阵：选择责任模型，不编造受理承诺

| 路径 | 适配场景 | 集成 | 风险/前提 | 生态边界 | 成本口径 |
|---|---|---|---|---|---|
| Vault for agents | 自建支付体验的买方 Agent 平台 | Stripe 预览账户、profile、Stripe 代网络注册、获准版本 | 当前 Visa/Mastercard；买家验证、受理和售后合同待核验 | 平台绑定凭据供应；商户仍负责接单/支付受理 | 预览、处理、网络和运营条款待询；没有已核验统一数值费率 |
| 卖方 SPT + Stripe 处理 | 已用 Stripe 接入 Agent 购买的商户 | 卖方 profile、限定授权、PaymentIntent 收款 | 卖方/国家资格、限额/过期；支付状态不等于接单 | 卖方限定 grant；后续 PaymentMethod 报表/退款 | 商户协议及独立推荐费合同；不等于 Vault 定价 |
| 卖方 SPT + 第三方处理 | 已配置获准外部处理商的卖方 | 一次性卖方解析、提供方配置、PCI 责任与支付报告 | 已消耗/未知结果不盲重试；外部收退款责任 | 凭据交付与资金处理责任分离 | 处理商、配置、合规和对账成本 |
| Visa/Mastercard 直接项目 | 有网络关系与运营能力的平台 | 各项目准入、获准伙伴及受理集成 | 不假设准入、发卡/收单覆盖、地区和责任 | 卡组织参与不等于商户购物车/结账标准 | 协商项目/伙伴条款及内部工程运营 |
| 买家结账接管 | 无获准自动路由、批准变化或责任不清 | 商户支持的结账与买家确认 | 多用户步骤；保留订单关联避免重复付款 | 明确停止 Agent 付款权限，不视为安全机制失败 | 原结账成本与服务/流失测量，当前未测 |

MCP/A2A 可以暴露能力，但不会授予网络准入、买家付款授权或商户受理。本研究没有最便宜、最快或最广覆盖的胜者。

## ⑤ 成本收益：官方条款与合成预算分开

[七卡报告](../reports/2026-12-22-commerce-selection/buyer-agent-vault/index.html)用于合成架构审核。`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`；稳健性案例是计划，未执行。

- `C_route = F_contract + C_enrollment + C_integration_amortized + Σ(N_operation_i × p_operation_i) + C_compliance + C_support + C_reconciliation`。预算次数为合成假设，不是观测流量；供应、查询、商户支付和售后分开，一笔购买不一定只有一次计费调用。
- `C_portfolio = Σ(C_enabled_route) + C_routing_governance + C_cross_route_exception`。多支持一条路由会增加运营复杂性，不授权同一购买双发。
- `Expected_net_value = Verified_incremental_contribution + Verified_avoided_work - Incremental_route_cost - Verified_loss`。不得把厂商总体提升宣称当作本地转化或付款成功实测；本研究不转载或采用 Vault 公告中的宣传性总体数字。
- `O_unresolved = O_previous + New_approved_obligations - Confirmed_satisfied_or_canceled_obligations`。撤销未来凭据访问不会在缺少订单/支付证据时冲减商户义务。
- 分别量测 `T_buyer_review`、`T_provider_readiness`、`T_merchant_response`、`T_reconciled_order`；未测生产时延、SLA 或受理率。

**官方价目**：未核验 Vault 私有预览或卡组织直连的数值价格。应取得按主体、地区、路由、用量的书面报价。即使引用商户处理官方价，也必须与 Vault 准入/服务费、合成用量分列。未知费用不是零。

## ⑥ 上线清单与官方来源

- [ ] 确认买方平台或卖方角色，并记录具体路由。
- [ ] 验证私有预览准入和启用版本，不宣称 GA。
- [ ] 确认 Stripe 代接入或直连网络的注册与责任人。
- [ ] 分别验证资金来源、卡品牌、地区和商户/收单受理。
- [ ] 批准绑定卖方、报价版本、总额、币种、动作和期限。
- [ ] 保留托管验证，并在返回后读取当前状态。
- [ ] 凭据不进入提示词、聊天、截图或通用遥测。
- [ ] 唯一尝试、outbox 恢复、未知结果查询均有控制。
- [ ] 使用各路由自己的生命周期，不把卖方一次性解析规则套给 Vault。
- [ ] 明示撤销不会取消已发凭据或商户订单。
- [ ] 书面指定取消、退款、争议、报表和客户支持责任。
- [ ] 规划金额变化、过期、验证、重复事件、提交后撤销及商户超时沙盒案例。
- [ ] 官方价格、协商条款、合成用量分开，未测 KPI 保持 null。
- [ ] 生产启用前完成架构、合规和商业审核。

官方一手来源，访问日期 **2026-12-23 BJT**：

- **S1** [Stripe Vault 公告，日期 2026-12-18](https://stripe.com/gb/blog/introducing-stripe-vault)：公告、Agent 集成与处理商灵活性；不证明预览开始或普遍可用。
- **S2** [Stripe agentic tokens](https://docs.stripe.com/agentic-commerce/concepts/agentic-tokens)：私有预览、平台/网络注册、买家批准、就绪与撤销边界；滚动文档，以账户启用预览版本为准。
- **S3** [Stripe shared payment tokens 卖方视图](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens.md?agent-seller=seller)：卖方 profile、地区列表、外部一次性解析及处理/报表行为。
- **S4** [Visa Intelligent Commerce 入门](https://developer.visa.com/docs/visa-intelligent-commerce/docs-getting-started)：直接项目准入背景，不证明本平台获准。
- **S5** [Mastercard Agent Pay 2025 官方公告](https://investor.mastercard.com/investor-news/investor-news-details/2025/Mastercard-Unveils-Agent-Pay-Pioneering-Agentic-Payments-Technology-to-Power-Commerce-in-the-Age-of-AI/default.aspx)：项目和伙伴背景，不是 2026 年 12 月首发或通用合同。

AI 辅助原创综合；无批量转载、私有客户数据或凭据操作。产品、法律和商业承诺仍须人工审核。
