# 零售代购 Agent：未扣款余额，不等于还能签发凭据的预算

[English](retail-agent-multi-purchase-reservation-budget-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [交互学习页](../reports/2026-12-31-commerce-selection/multi-purchase-reservation-budget/study.html) · [SVG](../reports/2026-12-31-commerce-selection/multi-purchase-reservation-budget/architecture.svg)

> 官方资料检索：2026-12-31 BJT。架构与算例为 `synthetic`；未执行支付、转化率、时延或生产资格测试。商业指标均为 `null / not_measured`。

## 1. 执行选型结论

**业务决策**：顾客批准购物清单、可替代商品和总预算；部分缺货后，AI Agent 建议拆成两笔购买。必须分别保存**购物批准范围、凭据预留、支付授权/扣款和商户订单**。实际扣款少，不代表凭据额度可以继续使用。

本题的关键厂商边界是 Stripe 当前的 **private preview agentic tokens**：每次 issued-token resolve 预留指定金额；省略 `amount_reserved` 会预留全部剩余额度。可重复 resolve 的依据是剩余预留容量。与之相反，**卖家获授 SPT** 的第三方处理商 resolve 只能使用一次。同名概念不能互换端点语义。[1][2]

- **已有 Stripe 商户**：优先按已确认交易发放卖家范围 SPT，绑定真实 seller profile、币种、总额和有效期；不能把整段对话的预算上限分别授予每个卖家。[2][3]
- **多笔购买 Agent 平台**：只有取得私测资格、完成卡组织注册并验证购买 mandate 后才考虑 agentic tokens；仍需应用预算账本，不能视为普遍可用的钱包。[1]
- **PayPal 存量**：区分 Agent Toolkit 的商户 API 权限与 Braintree ACP 的委托支付 allowance。工具名叫 capture 不等于顾客已经批准。[4][5]
- **企业出资采购**：公司虚拟卡属于发卡计划与卡/持卡人控制，不代替员工预算审批，也不是精确原子的跨商户预算账本。[6][7]

**有日期的动态**：Visa Acceptance **Intelligent Commerce Connect** 指南标为 **PILOT**，最后发布日期为 2026-12-15。[8] Stripe agentic-token 示例固定 `2026-12-16.preview`，这是示例 API 版本，不是已核验的发布日或 GA 公告。[1] 未核验到 12 月 31 日当日发布。

## 2. 业务与架构师问答

### Q1：顾客批准 100 美元，只扣了 40 美元，Agent 能在别处花剩下 60 美元吗？

不能只做这个减法。合成的 100 美元 mandate 可能已有 40 美元凭据预留，同时支付结果未明。即使凭据已返回，`usage_details.amount_captured` 仍可能为零。Stripe 文档按**累计预留金额**控制额度，不是“上限减已扣款”；缺失预留或支付证据必须保持未知。[1]

应用应保存批准的商品/替代规则、卖家限制、币种、总上限、到期时间和购买尝试关联。请求凭据前，先在自己的控制面账本原子预留本次预算；多个 Agent 并发时也需串行化或采用等效的总额约束。这是架构建议，不是声称 Stripe 提供跨购物车分布式事务。

不要假设 checkout 失败、商品缺货或较小扣款会恢复已预留额度：所引 agentic-token 指南没有承诺通用的释放/再分配操作。应核对提供方结果，必要时重新批准并取得新凭据；不能重放一次性凭据来“用掉余款”。

### Q2：每条支付路径究竟代表谁的身份、谁的批准？

**Stripe 卖家 SPT**：Agent 向卖家的 `network_business_profile` 授权。当前资料为 Agent、顾客、卖家列明美国、加拿大与特定欧洲国家，不是全球开放；示例使用 `2026-09-30.preview`，仍可能要求顾客额外动作。[2][3]

**Stripe agentic tokens**：令牌绑定 Agent 平台而非单一商户；仅列明 Visa/Mastercard 卡。Stripe 为平台向卡组织注册并配置 TRID。购买 mandate 包括商户/商品、顾客和设备上下文。若 enrollment 要求 step-up，顾客跳回页面不等于验证成功，必须重读 SPT 确认为 `active` 再 resolve。Stripe 明确代为集成 Visa Intelligent Commerce 和 Mastercard Agent Pay；这不意味着其他所有集成也无需自己的卡组织准入。[1]

**Visa 直连**：生产需要 solution approval，以及适用 VIC/TAP/VTS/Payment Passkeys 注册与认证；卡片须可 token 化并已加入 CTF。Agent Provider 与 Agent Enabler 模式决定谁持有 TRID。Sandbox 文档可读不代表获得生产资格。[9] 单独的 Visa Acceptance Connect pilot 不能被改写为无限制 VIC 开放。[8]

**PayPal**：Toolkit 的应用凭据代表商户 API 权限；官方示例要求用户批准后 capture，应在服务端策略执行，不只写入提示词。Braintree ACP 指南限定 ChatGPT Apps SDK/MCP 路径：一次性 nonce 绑定商户 ID、最大金额、币种和到期限制，不是可复用的顾客总预算账户。[4][5]

### Q3：企业虚拟卡的限额，能替代 Agent 的预算服务吗？

不能。Stripe Issuing 限额是有用的外层约束，但聚合属于 best effort，官方说明最多可能延迟 30 秒；后续小费/费用也可能导致超限。这是**厂商文档中的聚合边界，不是本研究实测的 Agent 时延**。MCC/类别控制不校验 SKU 或替代品；merchant-ID 限制仍为 private preview。[6]

Commercial Issuing 列明加拿大、美国、英国与支持的 EEA 国家。其他卡产品覆盖不同，不能从 consumer 或 stablecoin-backed 计划推导一般企业 VCN 资格。[7] 应确认发卡计划、持卡人、资金与商户接受能力。在员工预算负责人批准、支付路径明确前，Agent 仅提出建议。

## 3. 决策与交易架构

```mermaid
flowchart TD
    A[已批准清单但部分缺货] --> B{资金与商户路径}
    B -->|已知 Stripe 卖家| C[逐笔 seller-scoped SPT]
    B -->|获准 Agent 平台| D[私测 agentic-token 金额预留]
    B -->|Braintree ChatGPT 应用| E[一次性商户 allowance]
    B -->|企业发卡计划| F[VCN 加应用预算账本]
    C --> G{当前批准范围与可用额度明确}
    D --> G
    E --> G
    F --> G
    G -->|否| H[对账或请顾客重新确认]
    G -->|是| I[有界购买尝试并核验回执]
```

```mermaid
flowchart LR
    U[顾客或员工] --> A[Agent 建议可售商品]
    A --> C[控制面<br/>身份 批准范围 预算预留 尝试账本]
    C --> S[Stripe 卖家 SPT<br/>绑定 seller profile]
    C --> T[Stripe agentic tokens<br/>平台注册 金额预留]
    C --> P[PayPal Toolkit 或 Braintree ACP<br/>商户动作或 nonce allowance]
    C --> V[企业 VCN<br/>发卡控制与资金]
    S --> D[数据面<br/>处理商授权 扣款 商户订单]
    T --> D
    P --> D
    V --> D
    D --> R[对账<br/>已预留 已授权 已扣款 已下单]
    R --> C
```

```mermaid
sequenceDiagram
    participant U as 顾客
    participant A as Agent
    participant C as 预算控制
    participant P as 凭据提供方
    participant M as 商户与处理商
    U->>C: 批准商品 替代规则 上限和有效期
    A->>C: 可售商品建议与当前总额
    C->>C: 校验范围并预留应用额度
    C->>P: 请求正确范围凭据
    P-->>C: Active 或要求顾客动作
    C-->>U: 必要时完成托管验证
    C->>P: 重读当前状态
    C->>P: 支持时指定本次购买预留金额
    P-->>C: 敏感一次性凭据
    C->>M: 一个关联的购买尝试
    M-->>C: 授权 扣款和订单证据
    C->>C: 下一次尝试前先处理未知结果
    C-->>U: 逐项结果与未决预算
```

敏感凭据只留在支付适配器内；模型仅见不透明引用与脱敏商业状态。跳转、凭据、支付授权和订单创建是不同证据。

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Stripe 卖家 SPT | 已知商户；seller profile 准入与 checkout 集成 | 卖家、币种、总额、到期；卖家第三方 resolve 仅一次 | Stripe 或已配置第三方处理；不能复制 issued-token 语义 | 模型/API 次数、支付处理/支付方式、对账和客服 |
| Stripe agentic tokens | 获准多笔购买平台；注册与 mandate 投入较高 | 显式 `amount_reserved`；省略会占用剩余预留能力；step-up 后重读 | Private preview、仅 Visa/Mastercard；Stripe 卡组织注册；团队自有总预算 | 准入/商务条款、模型、resolve、处理商与异常成本；无统一核验价 |
| PayPal Toolkit / Braintree ACP | 商户 API 与特定 ChatGPT/Braintree checkout 是两种集成 | 工具权限不是顾客批准；nonce 校验文档中的 allowance | 商户应用凭据与委托 nonce 分开；quickstart 不证明目标区域准入 | 托管/模型、商户 API、网关/处理和人工恢复 |
| Visa VIC / 经获准 enabler 的 Mastercard | 网络级身份/购买意图凭据；直连认证工作较多 | Token 化不代表订单已付，也不等于应用总预算约束 | VIC 直连准入有文档；此处 Mastercard 角色据 Stripe 文档，非独立生产资格 | 伙伴/网络合同、认证、处理商、状态与运维 |
| 企业 VCN | 合格发卡计划内的企业出资购物 | Best-effort 聚合与后续调整；MCC 不是商品范围 | 发卡方/持卡人控制；应用负责原子预算与采购批准 | 发卡/资金/FX/处理、风险、对账与支持 |

它们是分层能力，不是五个等价 checkout API。先核验合同、地区、商户资格与整体运维责任；本文不声称统一价格或节省比例。

## 5. 指标计划与可视化学习

分别测量超出批准范围、未决预留、重复尝试、正确对账订单与顾客放弃。比较相同合格商品清单下的部分缺货与并发建议；覆盖显式/省略预留金额、错误卖家、币种变化、验证跳回、已全额预留但零扣款、处理商结果未知。

| 项目 | 值 | 证据类型 |
|---|---|---|
| 转化、支付成功率、P95、预算越界率 | `null` | `not_measured` |
| 跨平台每笔统一价格 | 未核验 | 不是 `official_list_price` |
| 100 / 40 / 60 美元 | 仅示意 | `synthetic`，非真实账单 |
| Issuing 聚合延迟 | 官方说明最多 30 秒 | 文档限制，非本次 benchmark |

`C_purchase = 模型 + 凭据/Agent 平台 + 处理商 + 预算状态/对账 + 人工异常`。金融本金与软件运维成本分开核算。

[交互 H5](../reports/2026-12-31-commerce-selection/multi-purchase-reservation-budget/study.html) · [2560×1440 SVG](../reports/2026-12-31-commerce-selection/multi-purchase-reservation-budget/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/multi-purchase-reservation-budget/index.html)。输入默认空白；勾选合成证据不授予支出权；不推导性能/概率柱状图。

## 6. 商业上线检查表

- [ ] 绑定顾客/员工、商品/替代规则、卖家、币种、上限和有效期。
- [ ] 区分应用预留、凭据预留、支付授权、扣款和订单。
- [ ] 在并发建议之间执行应用级总额约束。
- [ ] 使用正确 issued 与 seller-granted 端点及 preview 版本。
- [ ] Agentic-token resolve 明确指定本次金额，避免意外预留全部余量。
- [ ] 不根据零扣款或 checkout 失败推断额度已恢复。
- [ ] 完成托管动作后重读提供方当前状态。
- [ ] 对照实际收款方校验 seller profile 或 Braintree merchant allowance。
- [ ] 凭据、设备与顾客细节不进入模型提示或公开日志。
- [ ] 再取凭据或下单前，先对账结果不明的尝试。
- [ ] 核验目标 preview/pilot、国家、卡片和认证资格。
- [ ] 分别核算发卡/处理、Agent 运行、持久账本和异常处理。

### 官方证据

1. [Stripe agentic tokens，private preview](https://docs.stripe.com/agentic-commerce/concepts/agentic-tokens)
2. [Stripe 卖家 SPT，含一次性第三方 resolve](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens.md?agent-seller=seller)
3. [Stripe Agent SPT 与国家清单](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens.md?agent-seller=agent)
4. [PayPal Agent Toolkit quickstart](https://developer.paypal.com/ai-tools/toolkit.md)
5. [PayPal/Braintree ACP 与 allowance 校验](https://developer.paypal.com/agent-ready/agentic-commerce-protocol.md)
6. [Stripe Issuing spending controls](https://docs.stripe.com/issuing/controls/spending-controls)
7. [Stripe Issuing 区域概览](https://docs.stripe.com/issuing)
8. [Visa Acceptance Intelligent Commerce Connect，PILOT](https://docs.visaacceptance.com/experience/merchant/ai-agents/intelligent-commerce/overview-intelligent-commerce/)
9. [Visa Intelligent Commerce 入门](https://developer.visa.com/docs/visa-intelligent-commerce)

AI 辅助综合实时官方文档，未调用支付或金融 API。Mastercard 直达页面访问报错，因此不作其独立直连计划可用性承诺。部署前须由支付、采购和隐私负责人复核。
