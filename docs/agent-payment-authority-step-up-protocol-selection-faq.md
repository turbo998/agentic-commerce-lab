# Agent 支付协议：授权对象、Step-up 与资金回读选型 FAQ

**语言**：中文 | [English](agent-payment-authority-step-up-protocol-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 23  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/payment-authority/index.html)  
**口径**：官方支付契约 + `synthetic` 授权例；实际授权、capture、费用/时延 `not_measured`。

## ① 📌 核心选型结论速览

**Agent身份、消费者购买同意、支付凭证和真实资金授权是四个不同对象。** Token能被调用，不代表报价、商户、用途和账户都已被批准。

- **卖方 scoped SPT**：给具体Stripe profile有限权限；Stripe处理或第三方resolve各有契约，当前seller resolve只允许一次。[S1]
- **Stripe network agentic tokens**：绑定agent平台；issued SPT可在reserved cap内多次resolve，每次给指定金额的single-use cryptogram；当前private preview。[S2]
- **Visa VIC**：Purchase Instruction/mandate与agent验证、消费者认证、credentials和生产准入分开；TAP不是通用购买授权。[S3][S4]
- **Mastercard Agent Pay**：官方计划强调registered agents/network tokens/consent，但开发者toolkit是服务发现和文档，不是生产付款批准。[S5][S6]
- **PayPal toolkit / 企业虚拟卡**：商户API身份或卡controls不替代消费者approval与企业采购/预算权威。[S7][S8][S9]

**当前能力追踪**：SPT当前seller文档含recurring权限与单次resolve，network文档却是多次reserve；不可因同名混用。Visa当前准入要求Sandbox/Certification/Production，公共SDK或skills不表示已上线。[S1][S2][S4]

## ② 🎯 业务方与架构师 Q&A

### Q1：金额90小于100限额，可以直接买吧？

不充分。合成限额100、报价90，只验证金额条件；仍需核验批准的商户/商品/用途、币种、期限、当前报价与身份。有效standing instruction可支持有界自主执行，不必强制每笔人工，但超出范围或未知时不能自动扩大授权。

SPT/profile、VIC instruction/mandate、PayPal订单approval和企业采购批准不是同一个对象。把工具OAuth token、agent注册或“可用银行卡”当作客户购买同意，会绕过真实商业边界。

### Q2：SPT都是一次性？Revoke是否意味着没风险了？

不是同一使用契约。Seller granted SPT的resolve当前仅一次；用于recurring付款须具备对应interval/permissions，每次PaymentIntent仍用SPT。不能据支付后返回的PaymentMethod推导无限续费；`setup_future_usage`在该SPT路径不支持，off-session独立验证。[S1]

Network issued SPT可多次resolve到累计reserved cap；省略reserved amount会保留全部剩余额度。每次cryptogram单次使用，reserved不等于captured。[S2]

Network revoke只阻止未来resolve，不取消已返回credentials或底层agentic token。订单取消、支付void/refund和token生命周期需独立回读；不要说“已撤销所以绝不可能扣款”。[S2]

### Q3：Step-up回到return_url、订单COMPLETED或有预算卡，是否证明付款成功？

不是。Stripe网络enrollment需客户完成验证，redirect本身不证明成功；回读active后才继续。Seller付款也可能触发3DS/本地支付动作。[S1][S2]

PayPal Orders官方状态定义要求检查payment resource状态，不能只以order COMPLETED履约；本次直接正文不足，采用官方索引并需实施核验。[S8] 商户toolkit配置的create/capture等动作不自动产生payer approval。

虚拟卡controls也不是原子企业预算。Stripe Issuing的spend aggregation是best effort，文档有最多30秒延迟；merchant-ID controls为private preview，额外费用/小费还可能晚到。[S9] 企业账本与付款/幂等服务必须分别控制。

## ③ 🧭 可视化图解

选择与商户/生态/准入相符的路径。

```mermaid
flowchart TD
    A["Agent商业付款"] --> B{"商户、生态与准入"}
    B -->|Stripe seller profile| C["Scoped SPT"]
    B -->|获准network方案| D["Stripe agentic tokens / VIC / Agent Pay"]
    B -->|PayPal生态| E["Toolkit + payer/order approval"]
    B -->|企业采购| F["批准/预算 + 虚拟卡controls"]
    C --> G["购买范围、step-up与真实资金回读"]
    D --> G
    E --> G
    F --> G
```

四种权威分层，不把credentials交给模型处理。

```mermaid
flowchart LR
    I["Agent身份/注册"] --> P["受控支付服务"]
    C["消费者intent/购买范围"] --> P
    B["企业采购/预算"] --> P
    Q["当前报价与商户身份"] --> P
    P --> T["SPT/instruction/mandate与step-up"]
    T --> V["受限credential vault/processor"]
    V --> A["授权/capture/退款原对象"]
    A --> R["订单与资金账本"]
```

人工验证与返回后的真实状态核验。

```mermaid
sequenceDiagram
    participant Agent
    participant Gate
    participant Network
    participant Buyer
    participant PSP
    Agent->>Gate: 当前报价与原购买范围
    Gate->>Gate: 商户/金额/币种/期限/权限重验
    Gate->>Network: 对应SPT/instruction与有限凭证请求
    alt requires_action
        Network-->>Buyer: 官方验证/批准
        Buyer-->>Gate: 返回，不直接当成功
        Gate->>Network: 回读真实当前状态
    end
    Gate->>PSP: 条件满足的幂等支付
    PSP-->>Gate: 实际authorization/capture/失败
    Gate-->>Agent: 订单/资金事实，不暴露凭证
```

## ④ 📊 协议与工具决策矩阵

| 路径 | 场景/生态 | 接入成本 | 权限与成熟度边界 | 费率/TCO |
|---|---|---|---|---|
| Seller SPT | 支持地区的Stripe profile/商户 | 商户准入、支付/事件与权限 | scoped grant；seller resolve一次；recurring另核 | 区域processing/合同/referral条款，未测 |
| Stripe network token | 获准平台与Visa/MC卡 | Enrolment/TRID/step-up/processor | private preview；重复reserve不是重复captured；revoke不撤已返credentials | 平台/网络/processor/合规，未测 |
| VIC direct/enabler | 获solution approval的Agent | VTS/VPP/TAP/VARS、认证与运营 | instruction/mandate/consumer认证分开；certification后生产 | 合作条款、processor/合规/运营，未测 |
| Mastercard Agent Pay | 合作计划/registered agent | 具体网络/issuer/acquirer/merchant关系 | 官方能力说明不等于所有商户上线；toolkit仅发现/文档 | 合作/网络/处理条款，未测 |
| PayPal toolkit | 商户PayPal业务 | 商户凭证、actions与order/payer流程 | OAuth与buyer consent不同；order/payment状态分别核验 | 地区商户/处理/退款等，未测 |
| 企业预算虚拟卡 | 已批准B2B/差旅/SaaS采购 | 发卡/预算/供应商与对账 | controls非全部企业budget功能，也非原子余额保证 | 发卡/FX/处理/运维与差错，未测 |

这是授权对象和生态比较，不给未公开统一价或“免风控”承诺。AgentPay产品页本次403，功能用官方索引；具体生产接口/合作范围未验。[S5] 公共代码可用不是支付网络准入。

## ⑤ 🧪 授权与成本算例

**合成**：限额100、报价90，金额检查通过；若商户/用途未知，仍拒绝或人工。没有执行真实买卡、SPT、step-up或capture。

```text
可执行 = 范围/身份/当前报价/期限/所需验证均满足
金额条件仅是必要项之一；reserved ≠ captured
TCO = 网络/平台/processing + FX/合规/集成 + 人工/异常/退款
费用责任按合同；不能把商户referral费自动转成客户报价
```

[七卡](../reports/2026-12-20-commerce-selection/payment-authority/index.html)不含实测授权成功率或时延。官方30秒是spend aggregation说明，不是Agent延迟、支付SLA或本次测得数字。

## ⑥ 🛠️ 上线 Checklist

- [ ] 区分agent身份、consumer intent、credentials与资金授权。
- [ ] 用户范围/商户/币种/商品/期限真实匹配。
- [ ] Seller granted与network issued SPT不混用。
- [ ] Recurring/off-session权限不由保存PaymentMethod推导。
- [ ] Credential/cryptogram不进入LLM、日志或研究包。
- [ ] Step-up由用户在官方界面完成，返回后回读。
- [ ] Revoke、已返回凭证、订单取消/void/refund分开。
- [ ] Registered agent或public toolkit不当生产准入。
- [ ] 企业采购/预算与issuer controls独立控制。
- [ ] 付款原对象与order状态均回读、幂等执行。
- [ ] 资料未知/失败不扩张授权或自动重试扣款。
- [ ] 合同/区域费率与实际成功率保持未测口径。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Seller SPT](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens.md?agent-seller=seller) 与 [agent](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens.md?agent-seller=agent)。
- [S2 Network tokens](https://docs.stripe.com/agentic-commerce/concepts/agentic-tokens?locale=en-GB)。
- [S3 VIC concepts](https://developer.visa.com/docs/visa-intelligent-commerce/concepts)。
- [S4 VIC onboarding](https://developer.visa.com/docs/visa-intelligent-commerce.md)。
- [S5 Agent Pay](https://www.mastercard.com/za/en/business/artificial-intelligence/mastercard-agent-pay.html)，官方索引、直取403，非生产验收。
- [S6 Mastercard toolkit](https://github.com/Mastercard/developers-agent-toolkit/blob/main/README.md)。
- [S7 PayPal toolkit](https://github.com/paypal/agent-toolkit/blob/main/README.md)。
- [S8 Orders status](https://developer.paypal.com/api/orders/v2/definitions/order_status)，官方索引、正文直取不足。
- [S9 Issuing controls](https://docs.stripe.com/issuing/controls/spending-controls?locale=en-GB)。

AI辅助架构研究，非实际支付/网络认证或费率承诺；未采集真实凭证。
