# 零售退款去向：新店铺余额、原支付方式与异步资金结果选型 FAQ

[English](retail-refund-destination-store-credit-original-method-selection-faq.en.md) · [本班目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡架构就绪报告](../reports/2026-12-22-commerce-selection/refund-destinations/index.html)

## ① 摘要：创建退款记录，不代表客户收到钱

**建议：把“退到哪里”“谁有权提交”“资金现在是什么状态”分开建模。** Shopify 的新店铺余额退款属于商户余额负债；原支付方式退款属于原付款链路的资金返还；两者不能用同一个 `refunded=true` 表示。Stripe 的退款不能任意改到另一张卡或银行账户。Adyen 的 `REFUND success=true` 说明校验通过并提交至卡组织，仍可能后续失败或退回。[S1–S8，见文末]

面向 Cloud & AI Solution Architect 的**合成零售客服场景**：客户先选择退成新的店铺余额，随后要求改退原卡；另一客户只看到“退款已创建”却未见银行入账。Agent 负责解释、收集偏好和生成方案；确定性服务核对订单、原交易、权限、余额流水及异步结果，例外由业务批准。本文不讨论原订单的礼品卡/积分混合支付分摊、退货资格或逆向物流；核心是**退款时新发余额与现金返还的双账本切换**。

证据截至 **2026-12-23 BJT**，已读取所列官方正文，不以搜索索引摘要单独立论。Shopify 参考固定 **2026-10** Admin GraphQL 版本；公告日期 **2025-05-20** 不是今日首发证据。所读正文未将该能力标为 preview，但不据此承诺所有店铺、地区或支付方式均可用。Stripe/Adyen 文档为滚动版本，商户实体、账户配置、支付方式和地区需逐项确认。没有执行客户、订单或支付操作，没有生产/模型 benchmark；`provenance=synthetic`、`independently_reproduced=false`，三项商业指标均为 `null / not_measured`。

## ② Q1 / Q2 / Q3：先澄清去向，再批准动作

### Q1：Shopify 的新店铺余额退款，可以直接当作原卡退款或现金吗？

**不可以。** 官方公告要求启用新的 customer accounts，且订单关联客户。退款流程可指定新发店铺余额，也可包含原支付方式退款；这些是不同的去向分配，不代表应对同一退款权益重复补偿。[S1][S3]

- `refundCreate` 官方示例明确：仅含退款商品、无交易且无新发余额指令时，可以创建退款记录而返还金额为零。因此须读取实际交易、金额、币种和余额流水，不能凭 refund ID、无 `userErrors` 或商品已退就通知“现金到账”。有 `refundMethods` 时，不能反过来把“没有原路交易”一概理解成“没有发余额”。[S2][S3]
- Shopify `refundCreate` 的 `@idempotent` 在 **2026-01** 起可选、**2026-07** 起必需；本文固定的 2026-10 集成必须提供。应用层业务唯一键、提交日志和 provider refund ID 关联仍不可少；不要给一次未知结果的重试换新业务身份。[S2][S6]
- “客户要求”“客服可调用 API”“业务与当地消费者规则允许”是三个独立条件。不得以店铺余额强制替代适用规则要求的原路返还；法律结论和商户政策须由责任团队确认。

**可解释回复示例：**“订单已生成退款记录；当前去向是店铺余额，不是银行卡。若您希望改回原付款方式，需要核对余额是否已使用并完成审批。”

### Q2：已经发了店铺余额，客户改要原卡退款，架构怎样避免重复补偿？

**作为独立、显式批准的业务例外处理，不让 Agent 自动追加一笔原卡退款。** 官方确实提供超过既有退款合计限制的特定能力，默认关闭；这只是 API 能力，不是授权，也不会证明之前店铺余额已撤销。本文不提供打开该能力的操作步骤。[S1][S3]

推荐的**应用控制流程**，不是 Shopify 提供的跨系统原子交易保证：

1. 绑定原订单、客户、币种、原退款及新发余额流水，证明有权转换的金额。账户总余额可能还包含其他充值或赠送；不能仅凭总余额足够就扣走无关权益。
2. 记录客户选择、业务批准人、政策版本、最大转换金额和补偿责任；重读已消费/过期/调整流水。无法归因或发生争议时转人工，不自行推断。
3. 经批准的服务可用 `storeCreditAccountDebit` 扣减经核准余额；它需要 `write_store_credit_account_transactions`，返回交易及 `userErrors`。`INSUFFICIENT_FUNDS`、币种不符或超时未知都必须阻断下一笔资金返还。**该操作是扣减，不是预留，也不是自动兑换现金接口。**[S4][S5]
4. 应用内部的 case 锁和 outbox 防止自身多个工作进程重复提交，但不能锁住所有商户后台、POS 或其他应用。以真实扣减结果与实时交易核对处理竞态；权限覆盖不足时，不启用自动转换。不要把 `refundCreate` 的幂等保证套到未在本轮核实同等保证的 debit mutation 上。
5. 确认扣减流水后，只有原付款责任系统可提交批准的原路返还。通过 Shopify 已处理的同一付款，不再由 Agent 直接向 Stripe/Adyen 发第二笔；独立 PSP 路线仅用于商户确实拥有并负责的原 PSP 交易。
6. 扣减后若退款 pending、请求超时或现金结果未知，保留未结客户义务并升级跟踪，不盲目恢复余额或再退现金。若确认失败，按原批准的补偿方案决定恢复余额或重试，记录新流水与原 case 关联；处理既有争议、迟到成功及业务人员手工操作。

不能承诺“余额先扣了，现金就一定到账”，也不能把技术失败导致的未结义务从账上消失。

### Q3：Stripe/Adyen 返回成功以后，可以关闭客服工单吗？

**不能仅凭请求成功关闭资金核对。** 给客服和客户显示 provider 语义，而不是自创统一的“已到账”。

| 证据 | 可以说明 | 不能推出 | 应用动作 |
|---|---|---|---|
| Shopify refund ID / 商品退款记录 | 记录已创建 | 现金或新余额必然已发放 | 核对去向、交易状态、金额与余额流水 |
| Stripe `pending` | 退款尚未完成；卡退款可能因可用余额不足 pending，其他方式可能失败 | 换张卡重退即可 | 保持未结；按原退款查询/事件处理 |
| Stripe `requires_action` | 某些方式需要客户经 provider 流程提供银行资料 | Agent 可收集并自行改绑任意账户 | 引导至正式流程，不在对话收集银行敏感信息 |
| Stripe `succeeded` / `refund.updated` | 按 provider 当前语义更新；可用时提供追踪参考 | 客户已实际看到银行入账，或后续无需核对 | 区分“provider 状态”与“客户可见”；失败/争议持续关联 |
| Adyen `REFUND success=true` | 校验成功，已发往卡组织 | 不可逆的最终现金到账 | 继续订阅并关联失败/退回事件 |
| Adyen `REFUND_FAILED` / `REFUNDED_REVERSED` | 后续失败 / 资金已返回商户账户 | 应立即另打一笔并保留原权益 | 重新打开资金核对，按原因/报告及批准方案处理 |

Stripe 限制退款到原 charge 的支付方式；过期/注销卡通常由发卡行处理，不等于允许商户任意选新卡。对于无原生退款支持的部分方式，Stripe 有 `requires_action` 的专门银行资料流程，不是通用“换去向”。退款也不会恢复已用于发票的 billing credit grants；这些 billing credits 不是 Shopify 新发店铺余额。[S7]

Adyen 退款要求已捕获付款；未捕获应按取消/冲正的文档路径分类，不把“取消授权”和“已退现金”混同。其 `REFUND_FAILED` 可在 `REFUND success=true` 后出现；`REFUNDED_REVERSED` 要结合付款会计报告核对。支付方式的可退时限、部分退款能力和到账时间均非统一 SLA；未在本文测量。[S8]

## ③ 三张图：决策、端到端架构、授权与订单时序

以下都是逻辑角色框，不是厂商图标。文字和分支含义不依赖颜色；箭头表达责任和证据流，不宣称分布式原子提交。

### 去向决策树

先识别原付款责任系统；已有余额时不进入普通现金自动退款路径。

```mermaid
flowchart TD
    A["合成退款申请"] --> B{"身份、原订单与政策通过？"}
    B -->|否或未知| H["人工核验，不执行"]
    B -->|是| C{"已经为本权益发店铺余额？"}
    C -->|是，现要求现金| D["例外审批、归因和余额扣减核对"]
    D --> E{"扣减已证实且原路返还有权执行？"}
    E -->|否或未知| H
    E -->|是| F["由原付款责任系统提交"]
    C -->|否| G{"获准的新退款去向？"}
    G -->|店铺余额且符合资格| I["Shopify 新发余额并登记负债"]
    G -->|原支付方式| F
    F --> J["异步查询、事件与账务核对"]
    J --> K{"失败、退回或未知？"}
    K -->|是| H
    K -->|否| L["按证据更新状态，不承诺银行到账"]
```

### 端到端架构

控制平面管理政策和授权；交易数据平面使用最小权限适配器。订单、余额负债与 PSP 资金记录分账、相互关联，不用模型记忆充当总账。

```mermaid
flowchart LR
    subgraph CP["控制平面"]
        U["客户与客服"] --> A["Agent：解释与方案"]
        A --> P["身份、政策与例外审批"]
    end
    subgraph DP["交易数据平面"]
        O["订单和原付款快照"] --> V["确定性校验与去向路由"]
        P --> V
        V --> L["Case 日志、唯一约束与 outbox"]
        L --> W["最小权限执行服务"]
        W --> S["Shopify Admin GraphQL：商店负责的付款与余额"]
        W --> X["原 PSP 适配器：独立 Stripe 或 Adyen 付款"]
        S --> E["事件接入、去重与状态查询"]
        X --> E
        E --> R["订单、余额和资金对账"]
        R --> L
    end
    R --> N["客户可读状态与异常人工队列"]
    N --> U
```

S 与 X 是按原交易归属互斥选择的资金路线；图中两条边不是要求双发。云上可将执行服务、持久队列、关系型事务账本和审计存储分别部署，具体云产品、容量、地区和恢复目标留待组织标准与验证决定。

### 授权与订单/资金时序

这个时序覆盖已发余额后申请现金的例外；普通原路退款省去余额转换阶段，但不省略授权和异步核对。

```mermaid
sequenceDiagram
    participant C as 客户或客服
    participant A as Agent
    participant P as 政策与批准服务
    participant L as Case 与对账账本
    participant S as 店铺余额服务
    participant F as 原付款责任系统
    C->>A: 请求将既有店铺余额改退原路
    A->>P: 提交方案与证据引用，不持支付凭据
    P->>L: 读取原订单、退款、余额归因与未结义务
    P-->>C: 明示去向、金额、限制和例外条件
    C->>P: 确认选择；业务责任人另行批准
    P->>L: 保存批准范围与唯一 case
    P->>S: 经授权扣减可归因余额
    S-->>L: 真实扣减流水或错误
    alt 扣减明确成功且执行仍获准
        L->>F: 单一路线提交原路退款
        F-->>L: 请求引用与当前状态
        loop 直到有足够证据完成对账或转异常
            F-->>L: 异步事件或状态查询结果
        end
        L-->>C: 当前状态、追踪方式或批准的异常处理
    else 不足、币种错误或结果未知
        L-->>C: 暂停新增资金动作并人工核对
    end
```

## ④ 厂商 / 路线决策矩阵：先选资金权威，再选集成

| 路线 | 适配场景 | 集成与协议选择 | 主要风险 / 前置条件 | 生态边界 | 成本口径 |
|---|---|---|---|---|---|
| Shopify 新发店铺余额 | Shopify 商户，经允许且客户选择未来店内消费权益 | 固定 2026-10 Admin GraphQL；`refundMethods`；客户账户/订单关联；退款与余额流水联查 | 不等于现金；资格、归因、消费并发、币种与当地规则 | 依附该商店客户余额；不是 Stripe billing credits 或通用银行钱包 | 店铺/应用合同、集成与余额负债管理；不把发余额面值算作利润 |
| Shopify 原支付方式退款 | 原交易由 Shopify 商店退款工作流负责 | `refundCreate`、必需的 `@idempotent`、交易状态与订单对账 | refund ID 可对应零返款；API 错误、网关状态与异步结果仍需核查 | 保留 Shopify 订单权威；不能再对底层 PSP 重复提交 | 原支付提供方及商户合同、原费用处理与人工异常成本待核 |
| Stripe 原 charge 退款 | 商户独立拥有并管理 Stripe 原交易 | Refunds API、provider SDK/标准 webhook、按原 charge/PaymentIntent 关联 | 原支付方式限定；pending/failed/requires_action；可用余额；争议并发 | 自建商城/客服可接入；不自动创建 Shopify 店铺余额 | 原处理费不返还；可能存在退款相关费用，按实体/方式/合同查价 |
| Adyen 引用原付款退款 | 已有 Adyen 集成且需要企业级付款核对的商户 | Checkout 引用退款、Standard webhooks、付款会计报告 | 必须已捕获；`REFUND` 非不可逆终态；方式/地区限制 | PSP reference 与商户账务共同治理；无引用退款另需批准，不作为 Agent 默认出口 | 合同及支付方式费、集成/报告和异常运维成本待核 |
| 已发余额改现金的受控编排 | 经责任团队允许的售后例外 | 业务批准、独立余额扣减、单一原付款执行、补偿账本 | 无跨系统原子保证；余额已消费/无关余额/未知结果一律不盲退 | 是应用控制层，不是新增支付渠道或通用退款 API | 增加审核、对账和未结义务成本；不能只算少写一张退款工单 |

不要因客服工具暴露了 mutation 或 REST 工具就扩大交易权限。优先使用组织已支持的官方 SDK/HTTP 集成与 provider 既有 webhook 验证；本专题不研究底层协议，也不声称 MCP、A2A 或支付协议自动解决退款授权。没有证据支持“最便宜”“到账最快”或普遍可用的排名。

## ⑤ 成本收益：区分运营费用、现金流与余额负债

七卡报告是[架构就绪审阅材料](../reports/2026-12-22-commerce-selection/refund-destinations/index.html)，不是生产测试、模型评测或法律认证。鲁棒性与延迟数据未测，不画虚构性能柱图。商业指标：`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。

以下为预算公式，**没有代入虚构数量或单价**：

- `C_ops = C_fixed + N × (c_model + c_tool + c_event + h_review × r_staff) + C_reconcile + C_exceptions`。`N` 为合成预算中的 case 数；人工时间、费率和调用单价需单独填入。一个 case 可能对应多次查询/事件，不能把 N 当 provider 调用次数。
- `C_payment = Σ(actual_refund_operations_i × p_refund_i) + F_original_not_returned + F_other_contract`。不同实体/方式可能不同；Stripe 正文说明原处理费用不退且退款可能收费。本文未引用任何数值 `official_list_price`，没有跨厂商价格结论。
- `L_credit_close = L_credit_open + Credit_issued + Credit_reinstated - Credit_redeemed - Credit_debited - Other_approved_reductions`。每项必须按币种和事件归因；余额负债不是本期现金收益。过期/未使用金额的会计处理由财务与当地规则决定。
- `O_customer_close = O_customer_open + Approved_obligations - Satisfied_obligations`。扣减店铺余额不会自行满足尚未完成的现金义务；失败/退回须重新核对 O，避免义务丢失。
- `B_net = Avoided_verified_service_cost + Incremental_verified_contribution - C_ops - Incremental_payment_cost - Verified_loss`。增量贡献须通过获准、可比的观察设计核验；店铺余额面值、承诺的复购和延迟付现均不能直接填入收益项。
- 分别测量 `T_explanation`、`T_authorization`、`T_provider_status`、`T_customer_visible`；不要把 Agent 响应延迟包装成银行退款到账 SLA。异步失败观察窗与结案条件按付款方式和实际合同定义，本文不捏造时长。

## ⑥ 上线检查清单

- [ ] 确认商户实体、地区、支付方式、店铺资格与固定 API 版本；不把滚动文档当全量 GA 承诺。
- [ ] 区分新发店铺余额、原支付方式返还、Stripe billing credits 与订单退款记录。
- [ ] 订单绑定客户，确认所需 customer accounts 设置及余额资格。
- [ ] 保存客户去向选择、适用规则、业务批准、币种、金额与政策版本。
- [ ] 对余额改现金建立单独权限和审批，不向 Agent 开放默认超额退款或无引用退款出口。
- [ ] 原订单、原退款、新发余额、扣减流水和 PSP 引用可关联；不借用无关余额证明可转现金。
- [ ] 验证 2026-10 `refundCreate` 的必需 `@idempotent`，并分别核实其他 mutation/PSP 的重试规则。
- [ ] 以持久唯一约束、outbox 和异常恢复阻止自身重复提交；明确跨 POS/后台并发的覆盖缺口。
- [ ] 对余额不足、币种错误、扣减超时和扣减后现金失败设计人工核对及批准的补偿流程。
- [ ] 确保同一原付款只由一个责任系统提交；不同时走 Shopify 和直接 PSP。
- [ ] 验证 provider webhook 来源、去重、乱序/迟到、重放处理与状态查询降级；不从事件文本提取执行指令。
- [ ] 在沙盒计划覆盖零金额退款记录、余额已消费、pending、requires_action、失败、退回及并发争议；未执行前不标“通过”。
- [ ] 财务批准余额负债、未结客户义务、原费用、退款费用与对账报告的记账/追踪口径。
- [ ] 客户通知区分“记录创建”“余额发放”“已提交”“provider 成功”“客户实际入账”，不暴露详细拒绝原因。
- [ ] 商业结果、费用报价和四段延迟经真实证据核验后才填数；访问银行资料走正式 provider 流程，不进入模型上下文。

## 官方来源与证据边界

下列均于 **2026-12-23 BJT** 读取官方正文；正文足够支持所引用的能力与限制。没有仅索引证据，没有生产验证或全地区/合同核验。链接中的滚动内容可能变化。

- **S1** — Shopify，[Refund to Store Credit](https://shopify.dev/changelog/posts/refund-to-store-credit)。公告标注 2025-05-20；新 customer accounts、订单关联客户及新发余额能力。公告未替商户授予超额补偿权限。
- **S2** — Shopify Admin GraphQL 2026-10，[refundCreate](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/refundCreate)。必需幂等键的版本边界、零金额退款记录示例、`userErrors` 与交易返回。
- **S3** — Shopify Admin GraphQL 2026-10，[RefundInput](https://shopify.dev/docs/api/admin-graphql/2026-10/input-objects/RefundInput)。去向指令、presentment currency 与默认关闭的特殊超额能力；本文不提供启用步骤。
- **S4** — Shopify Admin GraphQL 2026-10，[storeCreditAccountDebit](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/storeCreditAccountDebit)。扣减语义、权限和交易返回，不证明跨系统原子兑换。
- **S5** — Shopify Admin GraphQL 2026-10，[StoreCreditAccountDebitUserErrorCode](https://shopify.dev/docs/api/admin-graphql/2026-10/enums/StoreCreditAccountDebitUserErrorCode)。余额不足、币种不符等错误。
- **S6** — Shopify，[Idempotent requests](https://shopify.dev/docs/api/usage/idempotent-requests)。同参数同键重试机制；各 API 各自定义支持方式。
- **S7** — Stripe，[Refund and cancel payments](https://docs.stripe.com/refunds)。原支付方式限定、pending/failed/requires_action、billing credit grants、费用和事件；银行处理时间不作为本文 SLA。
- **S8** — Adyen，[Refund](https://docs.adyen.com/online-payments/refund/)。已捕获要求、方式限制、`REFUND`、`REFUND_FAILED`、`REFUNDED_REVERSED` 与会计报告。

原创合成架构研究，AI 辅助整理；业务、支付与财务责任团队须审阅后再实施。文中状态机、控制与公式是设计建议，不是厂商已验证方案或合规意见。
