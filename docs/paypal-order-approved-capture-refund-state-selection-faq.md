# PayPal 批准、请款与退款：哪个资源状态才支持下一商业动作

[English](paypal-order-approved-capture-refund-state-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪度报告](../reports/2026-12-22-commerce-selection/paypal-resource-states/index.html)

## ① 摘要：甚至 order 标成 COMPLETED，也不足以证明已收款

**读取支付资源，不只看订单级成功标签。** PayPal 当前 Orders OpenAPI 明确警告：order `COMPLETED` 表示 intent 完成且创建 payments resource，支付可能只是授权、已 capture，甚至被拒。履约前必须检查 `purchase_units[].payments.captures[].status`。买家 `APPROVED`、capture `COMPLETED`、refund `COMPLETED` 属于不同资源和业务事实。[S1–S6]

**合成案例**：普通零售助手处理已批准购买、延迟发货和后续取消。运营看到回调成功或 HTTP 响应就想标已付/已退；正确决定取决于 intent、原支付引用、当前 capture/refund 状态，以及独立的履约/取消批准。

本专题研究**资源级状态与恢复契约**，不重复五通道协议对比、PayPal Agent 产品首发或 BNPL 经济性。未操作买家、商户账户、支付、退款。`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`，商业指标 `null`，非模型 benchmark。

证据访问 **2026-12-23 BJT**。官方 API markdown 概要指明 OpenAPI JSON 是精确参数/校验权威；本研究读取 Orders **info.version 2.36**、Payments **info.version 2.12**。这是访问时 schema 版本，不是不可变固定版本或新 GA 日期。部分 HTML 仅返回导航壳，因此结论来自可读官方 markdown/schema 正文，不依赖搜索摘要。地区/币种、账户能力和伙伴准入另行核验。

## ② Q1 / Q2 / Q3：同意、资金、返还分别判断

### Q1：APPROVED 或 order COMPLETED 能推断什么？

`CHECKOUT.ORDER.APPROVED` 证明买家批准，不证明已收款；服务端仍按支付方式和 intent 执行对应动作。JavaScript 批准回调、跳转或截图不能代替服务端核验。商户/payee、币种、总额和内部订单须与批准一致，客户端不设权威价格。

`intent=CAPTURE` 仍需在满足批准/payment-source 条件后服务端 capture；`AUTHORIZE` 是先冻结、后另行 capture。即使简化 quick-start 只返回 order 状态，也不能抹掉 schema 关于 order `COMPLETED` 不足以履约的警告。[S1][S3]

逐个核验相关 purchase unit 及其支付引用、金额、状态。schema 中 capture `COMPLETED` 是款项进入 payee PayPal account，不等于商户银行 payout、包裹已发或无后续退款/冲回/争议；`PENDING` 尚未 credited，应查看 `status_details` 并 hold。`DECLINED` / `FAILED` 按方式恢复，不能标已付。[S1][S2]

### Q2：延迟履约、void 和 refund 如何区别？

按真实经营模式和方式/账户支持选一步收款或两步授权。honor 指南描述 **29 天 authorization**、**前三天 honor**，建议尽早 capture，之后成功仍依赖风险评估和资金。这是提供方生命周期，不保证库存预留，也不授权范围变化后仍扣款。重新授权会产生新 authorization ID，必须保留关联并使用当前引用；不能拼接不同指南/事件表描述编造通用到期日。[S4]

capture 前核验当前授权、批准金额、订单范围和库存/服务就绪；部分/多次 capture 按账户/方式核验并读取已 capture 和剩余额度。提供方允许的超额上限不等于买家增额批准，`final_capture` 是支付生命周期意图，不证明货全发了。

**未 capture** 取消走当前 authorization/order 支持的 void/取消，释放冻结不是现金退款；**已 capture** 则退款关联 capture，而不是仅 order/auth。HTTP `200` / `201` 只证明有退款响应，还要检查 Refund 资源。Payments schema 状态有 `PENDING`、`COMPLETED`、`FAILED`、`CANCELLED`；保留原拼写和资源含义，不把“创建”说成“客户银行已收到”。[S2]

### Q3：重试和 webhook 如何避免重复收/退？

内部 case、order、authorization、capture、refund、request 各有 ID。对支持的 API，`PayPal-Request-Id` 可在超时/5xx 后保留原动作身份重试，但有效期及支持按 endpoint；返回的是**当前**而非原始状态。不同动作类型使用不同请求身份，应用业务唯一性保留得比提供方窗口更久，不能因响应丢失就换 ID。相同 ID 并发两请求，第二个可能失败；应串行/核对，不把第二次失败当作两次都没执行。[S5]

当前资源查询配合已验证、去重事件。Payments-v2 事件表使用 `DECLINED`，APM checkout 指南使用 `DENIED`，legacy-v1 又有单独部分。**不能静默视作可互换订阅名**；在所选 API/方式/app 的沙盒验证准确支持/发出事件集，未知事件进例外队列。事件名表不是把所有 API 归一成一个成功布尔值的授权。[S6][S7]

pending/failed refund 和后续 reversal/dispute 分别保留义务。超时是未知，不是失败；退款失败也不自动授权另发支付。先核对原尝试，再取得补偿批准，直到真正履行或依法调整前保留客户义务。提供方回调是证据，不是模型可直接执行的文本指令。

## ③ 三幅图：资源决策、端到端架构与授权/订单时序

使用逻辑角色框，不是自创产品图标；文字表达全部判断。

### 支付资源决策树

下一步由资源状态和批准决定，不由 HTTP 成功/order 标签决定。

```mermaid
flowchart TD
    A["合成PayPal售后案件"] --> B["服务端读取订单与支付映射"]
    B --> C{"有什么证据？"}
    C -->|仅买家批准| D["检查intent和当前capture授权"]
    C -->|已授权未capture| E["获准capture或支持的void路径"]
    C -->|Capture待定/未知| H["财务hold与查询核对"]
    C -->|Capture完成| F["检查履约或退款批准"]
    F --> G{"已申请并批准退款？"}
    G -->|是| I["按capture退款，读Refund资源"]
    G -->|否| J["唯一获准履约"]
    I --> K{"Refund已完成？"}
    K -->|否/待定/未知| H
    K -->|是| L["记提供方完成，不承诺银行可见"]
    D --> H
    E --> H
```

### 端到端架构

Agent 提案，确定性服务把所有支付资源绑定内部商业订单。

```mermaid
flowchart LR
    subgraph CP["控制面"]
        U["买家与运营"] --> A["Agent 解释与提案"]
        A --> P["购买、履约、退款批准"]
    end
    subgraph DP["支付订单数据面"]
        O["权威订单与价格服务"] --> V["Intent与金额校验"]
        P --> V
        V --> L["Order/auth/capture/refund映射账"]
        L --> Q["唯一动作outbox"]
        Q --> X["PayPal Orders/Payments适配器"]
        X --> E["已验证事件与当前资源查询"]
        E --> L
        L --> F["幂等履约校验"]
        L --> R["退款义务与核对"]
    end
    F --> N["基于证据的买家状态"]
    R --> N
    N --> U
```

### 授权、请款与退款时序

批准购买之后仍有不同动作；取消路径取决于是否已 capture。

```mermaid
sequenceDiagram
    participant B as 买家
    participant A as Agent
    participant P as 政策订单服务
    participant X as PayPal适配器
    participant L as 资源映射账本
    participant F as 履约服务
    A->>P: 当前购买提案
    P-->>B: 商户、金额、币种和动作
    B->>X: 批准受支持提供方流程
    X-->>L: Order/auth引用与当前状态
    P->>X: 获准capture，保留动作身份
    X-->>L: Capture引用及实际状态
    alt Capture完成且释放政策满足
        L->>F: 唯一获准履约
    else 待定、拒绝、失败或未知
        L-->>B: Hold与证据化恢复
    end
    opt 后续已批准取消
        P->>L: 重读原支付与已退款
        alt 已capture资金
            P->>X: 按capture执行获准退款
            X-->>L: Refund引用与当前/后续状态
        else 仅有authorization
            P->>X: 受支持获准void路径
            X-->>L: 授权状态，不是现金退款
        end
    end
```

## ④ 对比矩阵：按资源和商业责任选动作

| 路径/状态 | 适配场景 | 集成 | 风险/前提 | 生态边界 | 成本口径 |
|---|---|---|---|---|---|
| 一步CAPTURE intent | 所选方式批准后即可收款 | 服务端Orders capture、批准金额和真实capture | Order COMPLETED不足；仍可能pending/declined/failed | 不是银行payout、履约或Agent网络准入 | 商户/方式条款、请款核对及后续服务 |
| AUTHORIZE后capture | 需先确认库存或服务 | 授权映射、honor/到期、获准后续capture | 重新/部分授权能力、报价范围变化、无保证成功 | 冻结不同于实收及物理库存预留 | 授权/请款合同、运营和资金风险 |
| Void未收授权 | 未capture前获准取消 | 当前auth与文档支持能力 | Capture竞态核对；非退款或保证即时解冻 | 改授权状态，不返还已结算现金 | 适用条款与例外，无已核验数值费率 |
| 退已capture付款 | 实收后获准返还 | Capture引用、唯一退款动作、真实Refund状态 | Pending/failed/cancelled、累计部分退款、争议和未知响应 | 提供方完成不等于客户银行可见 | 原费保留/退款条款、支持及义务核对 |
| 人工例外恢复 | 状态未知、事件不一致或范围变化 | 查询原资源、保留义务、明确补救批准 | 不盲目再capture/refund或另发款 | 应用控制层，不是新PayPal方式 | 审核、核对和真实损失 |

这是 PayPal 动作/契约比较，不是跨厂商费率排名。API 能调用不等于买家授权、卖方能力或生产伙伴准入。

## ⑤ 成本收益：处理费、运营和未结义务分开

[七卡报告](../reports/2026-12-22-commerce-selection/paypal-resource-states/index.html)为合成架构。`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`；状态/重试案例未执行。

- `C_payments = Σ(Actual_operation_i × Contract_price_i) + Other_applicable_method_entity_fees`，按真实合同计动作，不按每回调收费，也不编授权免费。
- `C_ops = Fixed_integration + Status_queries + Event_intake + Review + Reconciliation + Exceptions`；quick-start不代表完整生产控制成本。
- `Refund_obligation_close = Prior_obligation + New_approved_restitution - Confirmed_satisfaction - Approved_lawful_adjustments`；pending/failed不自动结清义务。
- `B_net = Verified_avoided_duplicate_cost + Verified_avoided_manual_work - Incremental_cost - Verified_loss`；计划重放不是实测避免损失。
- 买家批准、capture结果、履约释放、refund完成、客户可见分别计时；授权期和幂等保留期不是性能SLA。

**官方价目**：本轮未核验/引用 PayPal 处理、退款、授权数值费用。取得主体、方式、跨境、币种和合同条款；官方标价、合成用量、真实结算报表分列，未知费不是零。

## ⑥ 上线清单与官方来源

- [ ] 核验商户主体、方式、币种和真实账户能力。
- [ ] 内部order、PayPal order、auth、capture、refund ID分开。
- [ ] 服务端核验价格、payee、币种与批准范围。
- [ ] 不把买家批准/order COMPLETED当充分收款证据。
- [ ] 核验相关purchase unit全部适用capture状态和金额。
- [ ] 保存授权/honor/到期及重新授权映射。
- [ ] 变更范围需业务再批准，技术限额不授予权限。
- [ ] 取消前核对capture/void竞态。
- [ ] 按capture退款，HTTP 200/201之后继续查Refund。
- [ ] 确认endpoint幂等支持/期限，重试保留动作身份。
- [ ] 去重限制并发回调，履约独立幂等。
- [ ] 沙盒验证所选API/方式的DECLINED/DENIED准确订阅名。
- [ ] Pending/failed、冲回和争议保留未结义务。
- [ ] 规划未知超时、重放、部分退、事件顺序和改价；未执行不写通过。

官方一手来源，访问 **2026-12-23 BJT**：

- **S1** [Orders OpenAPI JSON](https://developer.paypal.com/api/orders/v2/schema.json)，观测info.version **2.36**：intent、order/capture及履约警告。
- **S2** [Payments OpenAPI JSON](https://developer.paypal.com/api/payments/v2/schema.json)，观测info.version **2.12**：auth/capture/refund、退款状态及成功响应语义。
- **S3** [Checkout集成指南](https://developer.paypal.com/checkout/integrate.md)：前后端职责，明确basic/proof-of-concept范围。
- **S4** [Authorization与honor](https://developer.paypal.com/payment-methods/auth-honor.md)：两步流程及账户限定。
- **S5** [PayPal幂等](https://developer.paypal.com/api/rest/reference/idempotency.md)：endpoint支持/保留、当前状态与并发。
- **S6** [官方事件名](https://developer.paypal.com/api/rest/webhooks/event-names.md)：批准、v2 capture/refund及独立legacy部分。
- **S7** [APM checkout事件](https://developer.paypal.com/payment-methods/webhooks.md)：pending/履约指导与本文披露的拼写差异。

AI辅助原创综合，无批量复制、秘密或付款动作。生产商业及责任决定须人工审核。
