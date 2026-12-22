# SaaS 挽留降配 Agent：预览显示负数，就能承诺现金退款并立即改权益吗？

**语言**：中文 | [English](saas-retention-change-preview-payment-entitlement-selection-faq.en.md)

**研究班次**：2026-12-22 · Round 4 · [七卡](../reports/2026-12-22-commerce-selection/subscription-previews/index.html)

## ① 📌 核心选型结论速览

**Preview/estimate 是解释商业变化的读操作，不是已开票、已退款、已改订阅或已交付权益。** 挽留 Agent 要同时讲清现在应付、下次应付、长期 recurring 金额、credit 去向与生效日期，不能只展示一个更低数字。

| 已有底座 | 优先使用 | 不可跳过 |
|---|---|---|
| Stripe Billing | Invoice preview + 适用的 subscription update/pending update | 预览与实际 proration 时间；旧账是否已付；实际变更是否 applied |
| Paddle Billing | Subscription preview 的 immediate/next/recurring 视图 | Items 全量列表；proration 模式；付款失败时 prevent/apply change |
| Chargebee Product Catalog 2.0 | Update-subscription-for-items estimate | Invoice/next/credit note/unbilled 分开；replace-items-list 和生效选项 |

本轮三家官方正文均可读取；只研究订阅商业语义，未操作真实 SaaS 租户、退款或客户权益。未核实同范围统一价目，API 能预览不等于免平台费用。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：Stripe 预览有一笔负 proration，是不是已经退款？

不是。官方说明负 prorations 不自动现金退款，正 prorations 默认也不必立即收取。Invoice preview 尚未创建真实发票，不能通过该预览对象付款或编辑；它也不会作为已创建发票出现在 invoice list。[S1][S2]

为减少时间口径漂移，预览和实际变更应使用同一 proration 时间基准及相同变更参数；这并不冻结所有状态，FX、税务资料、其他订阅变更和未处理项目仍须复核。不要把预览整张 invoice total 都当作“本次降配差额”：它可能包含续费、原 pending items、折扣等。[S2]

旧账未付尤其需要注意。Stripe 默认 proration 假定旧发票最终会付，可能给尚未付款的高价时间 credit。官方给出禁用此类 proration、按适当方式另计新费用等处理，并警告旧账后来支付可能双收。是否 void 旧发票必须由实际会计/催收流程批准；Agent 不可为得到漂亮预览自行免除应收。[S1]

### Q2：设置 Stripe pending update 或看到 subscription active，能否立即开通升级权益？

不能把单个状态当统一门禁。Stripe 默认订阅变更可在新发票付款失败时仍生效；适用场景使用 `payment_behavior=pending_if_incomplete` 可将需付款的变更挂起。它受 `charge_automatically`、支持的付款方式及会产生发票的更新范围限制；不产生发票的设置变更不因此全部挂起。[S3]

`pending_update` 非空也不一律代表失败，付款可能仍在处理；当前文档说明 Payment Records 场景下，invoice paid 与 subscription change applied 可能不同步，应确认 `customer.subscription.pending_update_applied` 或回读已应用状态，再执行依赖该变化的业务动作。[S3]

还有明确例外：暂停订阅的 resume 尝试移动到 active/past_due 时，匹配 pending update 可能即使付款不成功也被应用。产品权益策略必须显式处理催收、信用授予、恢复例外，不能声称“pending_if_incomplete 永远保证付钱才有服务”。Schedule phase transition 也可能清除 pending update 并 void 对应 invoice，旧 pending 不能永久沿用。

### Q3：把 Stripe 的 item 更新 JSON 原样换成 Paddle/Chargebee 可以吗？

不可以。Paddle preview 要求传**希望保留的完整 recurring items 列表**，不是只传一个更改项。预览返回 `immediate_transaction`、`next_transaction`、`recurring_transaction_details` 和 `update_summary`；`past_due` 订阅通常不能预览更新，文档仅列移除 scheduled change 的例外。[S4]

Paddle 的适用即时扣费变更可设 `on_payment_failure`：默认 `prevent_change`；若显式 `apply_change`，失败仍可变更，subscription 保持 active、transaction 进入 past_due。因此 active 不能证明该项变更的钱已收妥。此行为官方 changelog 路径为 2023，不能包装成今晚新突破。[S5]

Chargebee PC 2.0 estimate 则分别返回 subscription、immediate/next invoice、credit note 和 unbilled charge estimates；`invoice_immediately=false` 的 unbilled 不是免费。`replace_items_list=false` 默认不是全量替换，设 true 才用提供列表替换。变更生效时间可选 immediately/end_of_term/specific_date；预览仍未实际执行这些操作。[S6]

## ③ 🧭 直观可视化图解

**决策树：客户要的是现在少付、下期降费，还是现金返还？**

```mermaid
flowchart TD
    A["客户请求降配/续费挽留"] --> B["核实订阅、合同、旧账、当前权益"]
    B --> C{"期望生效和资金结果?"}
    C -->|立即改| D["预览现在/下期/长期金额与credit"]
    C -->|期末改| E["预览未来变更和现期不变部分"]
    C -->|现金退款| F["独立退款资格/原付款核验"]
    D --> G["说明差额、日期、credit与退款区别"]
    E --> G
    F --> G
    G --> H["客户与适用业务权限确认"]
    H --> I["原平台执行，核invoice/payment/change applied"]
    I --> J["按真实结果同步权益与CRM"]
```

**架构比较：预览、账务和服务交付分层。**

```mermaid
flowchart LR
    Agent["挽留Agent：解释/提案"] --> Request["租户/订阅/变更列表/日期"]
    Original["原合同/已付旧账/当前items与版本"] --> Preview["Stripe / Paddle / Chargebee预览"]
    Request --> Preview
    Preview --> Explain["现在/下期/recurring/credit/税与币种"]
    Explain --> Consent["客户确认 + 企业折扣/退款权限"]
    Consent --> Recheck["重新核原状态与已批范围"]
    Recheck --> Execute["原生变更/适用pending策略"]
    Execute --> Billing["原invoice/payment/credit/unbilled结果"]
    Execute --> Applied["原subscription实际已应用变化"]
    Billing --> Policy["付款/信用/催收/恢复权益策略"]
    Applied --> Policy
    Policy --> Entitlement["幂等同步服务权益与CRM"]
```

**授权与执行时序：提交成功不提前改权益。**

```mermaid
sequenceDiagram
    participant Customer as 客户
    participant Agent
    participant Billing as 计费平台
    participant Gate as 商业控制面
    participant Product as SaaS权益服务
    Customer->>Agent: 降配/挽留诉求
    Agent->>Billing: 获准只读预览及原账单核验
    Billing-->>Agent: 现在/下次/长期金额与credit估计
    Agent-->>Customer: 明示生效、未付旧账、credit非现金退款
    Customer->>Gate: 确认具体方案
    Gate->>Billing: 按原items语义和已批参数变更
    Billing-->>Gate: 原invoice/payment/pending/applied事实
    alt 等待付款/未应用/冲突
        Gate-->>Customer: 返回真实待办，不宣称完成
    else 权益政策条件满足
        Gate->>Product: 幂等应用核准权益差额
        Product-->>Gate: 原结果回读
        Gate-->>Customer: 分别确认账务与权益结果
    end
```

## ④ 📊 平台横向选型矩阵

| 平台/路径 | 适用/生态 | 接入成本 | 关键安全/账务边界 | 费用/API 成本 |
|---|---|---|---|---|
| Stripe preview + 原生变更 | 已有 Stripe Billing，复杂计费状态可由服务端治理 | 相同参数/时间基准、items、mode/version、原账与事件 | Preview 非 invoice；负 credit 非退款；unpaid 需单独处理 | Billing/Payments/税/人工依合同和市场；未核统一价，`not_measured` |
| Stripe 适用 pending updates | 希望将某些需付款升级延后应用 | 适用 collection/payment method、pending expiry/events、恢复例外 | Pending 非失败；paid 与 applied 可能不同步；resume 有文档例外 | 不当成免费幂等或自动权益方案 |
| Paddle preview/update | 已有 Paddle Billing，需要商业 UI 显示三种金额 | 全量 items、proration、transaction 与失败模式 | Active 非已收；默认prevent与显式apply不同；past_due 限制 | 平台商业合同未比较，不给虚构单次API价 |
| Chargebee PC2 estimates | 已有 Chargebee、多项目/credit/unbilled 对账 | PC2 item-price 模型、生效选项、替换语义、实际update关联 | Estimate 非执行；unbilled 非免费；credit note estimate 非已退款 | 许可/计费/集成/财务运营，未测 |

本轮不是 Stripe、Paddle、Chargebee 全部商业/税务服务的等价替代评选。优先复用已签约底座，按客户合同、市场、支付与税务责任另做完整评审。

## ⑤ 🧪 留存/成本测算与 7-Card

**合成算例 `synthetic`**：同币种、旧周期已付、周期剩一半，原套餐 100.00、新套餐 60.00，忽略税/折扣/最小单位舍入。未用时间 credit -50.00，加新价剩余期 +30.00，净 adjustment -20.00。**这不是承诺退 20.00 现金**，最终依平台/合同 credit 与开票规则。

```text
解释层：now_due / next_due / recurring_total / credit_destination / effective_at
执行层：原invoice + payment结果 + change_applied + 权益服务原结果
留存增量 = 同口径对照下实际续费/活跃客户差异；不是接受挽留话术次数
净收入影响 = 实际已收 - 已退现金 - 已用credit - 平台费用 - 服务/人工成本
TCO = 平台 + 预览/变更集成 + 税/账务对账 + exception/催收 + 权益一致性运营
retention_lift = null; collected_revenue = null; entitlement_latency = null
measurement_status = not_measured; independently_reproduced = false
```

本轮无核准同范围 `official_list_price`，上述套餐价为合成输入。计划验收包含旧账未付、preview 后并发变更、items 遗漏、FX/税改变、付款 processing、pending 过期和 resume 例外。[七卡](../reports/2026-12-22-commerce-selection/subscription-previews/index.html)不将这些计划冒充已运行 benchmark。

## ⑥ 🛠️ 商业上线风控与架构评审 Checklist

- [ ] 确认客户可管理的原租户、subscription 和 item 范围。
- [ ] 变更前核原合同、未付旧账、当前周期与既有权益。
- [ ] 预览、开票、付款、credit/refund、实际变更和权益分开。
- [ ] 明示 now/next/recurring 金额、税/币种、生效与credit去向。
- [ ] Stripe 预览和实际变更使用匹配参数/时间基准，重新核并发状态。
- [ ] 不将负 proration 当现金退款，不为预览自行void应收。
- [ ] Pending update 适用范围、期限、事件和实际 applied 可回读。
- [ ] Stripe resume/phase transition 特例进入权益与催收策略。
- [ ] Paddle 完整 items 保留清单有校验，避免误删其他项目。
- [ ] Paddle prevent_change/apply_change 有明确商业批准。
- [ ] Chargebee PC2 replace_items_list 和生效日期语义已核。
- [ ] Unbilled/credit estimates 不当免费/已退现金。
- [ ] 平台付款与产品权益双向对账，重复事件不重复开通/退款。
- [ ] Preview 与 update 权限分离，真实扣款/退款另经授权。
- [ ] 只有真实实验才能报告留存增益、净收入和时延。

**官方来源，访问于 2026-12-22 BJT**

- [S1 Stripe prorations](https://docs.stripe.com/billing/subscriptions/prorations)
- [S2 Stripe invoice preview](https://docs.stripe.com/api/invoices/create_preview)
- [S3 Stripe pending updates](https://docs.stripe.com/billing/subscriptions/pending-updates)
- [S4 Paddle subscription preview](https://developer.paddle.com/api-reference/subscriptions/preview-subscription-update/)
- [S5 Paddle payment failure behavior](https://developer.paddle.com/changelog/2023/payment-failure-behavior-update-subscription.md)
- [S6 Chargebee PC2 update estimate](https://api-static-site.au.chargebee.com/docs/api/estimates/estimate-for-updating-a-subscription.md)

原创合成研究，无真实客户/账单/资金/权益操作；不提供法律或会计结论。
