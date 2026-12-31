# SaaS 计费 Agent：同一客户、同一 group key，也不保证一张发票

[English](saas-agent-subscription-invoice-grouping-eligibility-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/subscription-invoice-grouping-eligibility/study.html) · [SVG](../reports/2026-12-31-commerce-selection/subscription-invoice-grouping-eligibility/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未改订阅、客户层级、分组配置、财务单据或付款。KPI/时延：`null / not_measured`。

## 1. 执行选型结论

**业务问题**：客户成功 Agent 被要求把多个 SaaS 产品账单变成一张。它必须区分方便阅读的 account statement 与真实平台 invoice grouping/收款影响范围。

- **Chargebee Consolidated Invoicing** 要求同日、同币种、同 auto-collection 状态，开启自动收款时还需完全相同 payment method；仅同一 customer 不够。[1]
- **Zuora invoiceGroupNumber** 在 account 内工作，`Invoice Subscription Separately` 优先级更高，billing attributes 也可能分票。[4]
- **Zuora Configurable Invoice Grouping** 是另一项 **Early Availability** 功能，不是随意填 group 字符串；有 draft billing documents 不能新增/改配置，变更只向未来生效。[5]

付款义务与平台规则都支持才原生并票；否则可提供明确标注的汇总视图，保留原始权威发票。不为“一张账单”静默改付款方式、bill-to、服务日期或涉税地址。

**资格**：Chargebee 明确 selective plans，activation consolidation 要支持团队启用；Zuora 需对应 Flexible Billing 功能，configurable grouping 为 EA。[2][3][4][5] 未核验 1 月 1 日同日发布或目标生产权限。

## 2. 业务与架构师问答

### Q1：Chargebee 为什么仍会生成多张发票？

必须同时满足功能/customer 配置、同开票日、币种、auto-collection 状态，自动收款订阅还需 exact same payment method。[1] 客户层 preference 不消除这些兼容条件。

容易遗漏的是 **site taxes**：启用税后，即使 separate shipping addresses 选项关闭，不同地址仍分票；哪怕配置税区与这些地址不相关也如此。地址相等按文档逐字段比较；different PO numbers 配置也可分票。[1]

新建/激活订阅首张通常单开，除非放入 unbilled charges，或支持团队已启用 activation consolidation。[1][3] 改续费日属于另一项商业变更，不是格式美化。

本文只处理现有订阅的真实开票分组，不合并 customer records、不迁移账户身份、不转员工卡权限。

### Q2：同一个 Zuora group key 能强制所有费用合票吗？

不能。Key 仅在 account 内生效，不同 account 可复用而不变成同一 invoice owner。不同 Invoice Owner 及相关 Bill-To Contact、Payment Term、Invoice Template、Sequence Set 会分票；ISS 比相同 group number 更优先。[4]

Overview 说普通 grouping 中 Sold To/Ship To 不影响分组，与 Chargebee tax/shipping-address 分票规则不同；不能跨供应商照搬地址策略。

还要分 charge family：**Dynamic Usage Charges** 不受这些 grouping 设置控制，即使同 account 也与 subscription/OLI charges 分开发票。[4] 这特指 Zuora 产品能力，不等于所有平台所有 metered 行；Chargebee 另文档化符合前提时可合并 metered/non-metered 组件。[1]

### Q3：Agent 能“修配置”或先 finalize 单据以便并票吗？

不能仅凭客户一句请求。Zuora EA configurable grouping 可对受支持对象的 standard/custom fields 设条件，但现有 draft billing documents 会阻止配置新增/修改。文档中的 post/cancel drafts 都是真实财务操作，需另外 finance authority，不能当普通清理。[5]

更改只影响未来发票，不倒改已经生成账单。Invoice Schedule 所含订阅/charge 的属性与 grouping 值需一致，后改不一致可导致 invoice generation 失败。[5]

Chargebee 的运营取舍还包括：若 dunning 配置为失败取消订阅，则合票催收失败会取消票上的**所有订阅**。合成一张票也仍可能有多封 renewal reminders。[1] 不能承诺单一付款同时隔离各服务失败，也不能承诺只有一封邮件。

需 finance/payer 明确批准实际分组及影响；事后核对真实 invoice IDs/lines、collection 和逐订阅服务状态。配置更新或 preview 成功，都不证明“一张已付款发票”。

## 3. 决策与计费架构

```mermaid
flowchart TD
    A[Agent 被要求合并 SaaS 账单] --> B{汇总视图还是真实并票}
    B -->|视图| C[标明 statement 保留原 invoice IDs]
    B -->|真实并票| D{平台分组前提满足}
    D -->|Chargebee| E[日期 币种 自动收款 支付方式 税地址]
    D -->|Zuora| F[Invoice owner 属性 ISS Charge family]
    E --> G[Finance 批准真实建议分组]
    F --> G
    G --> H{有草稿或不支持功能}
    H -->|是| I[审核，不静默 post cancel 或改付款]
    H -->|否| J[获准向未来配置]
    J --> K[读取真实分组 行 资金与服务状态]
```

```mermaid
flowchart LR
    U[客户付款人] --> A[客户成功 Agent]
    A --> C[控制面<br/>客户范围 Payer批准 Finance权限]
    C --> B[Chargebee 路径<br/>兼容性与税地址分组]
    C --> Z[Zuora 路径<br/>ISS 属性 charge family EA资格]
    B --> D[计费数据面<br/>生成权威发票与行映射]
    Z --> D
    D --> P[Collection 与 dunning]
    D --> V[发票/statement 客户视图]
    P --> S[逐订阅服务状态]
    S --> R[财务对账]
    R --> A
```

```mermaid
sequenceDiagram
    participant U as 客户
    participant A as 计费 Agent
    participant B as 计费平台
    participant F as Finance owner
    U->>A: 合并产品账单
    A->>B: 读取范围内订阅和分组约束
    B-->>A: 兼容分组与真实例外
    A->>F: 建议发票分组及收款影响
    F-->>A: 批准有限变更或仅汇总
    A->>B: 如支持，仅获准向未来配置
    B-->>A: 设置状态，不是已付票
    A->>B: 读取生成发票 行和收款
    A->>B: 读取每项订阅服务结果
    A-->>U: 真实发票与汇总区分 未决例外
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Chargebee Consolidated Invoicing | 兼容现有续费/费用 | 税地址与激活分票、配置后的共享 dunning | Select plans、site/customer、activation 支持启用 | 合同、分组核验、税地址、催收异常 |
| Zuora ordinary Invoice Grouping | Account 内 subscription/OLI 分组 | ISS/属性可覆盖分组，Dynamic Usage 单独 | 对应 Flexible Billing Attributes/grouping | 合同、属性/规则运营、行级对账 |
| Zuora Configurable Invoice Grouping | 更细 supported standard/custom criteria | EA、草稿阻塞、Schedule 一致性 | 环境资格/配置与财务权 | 功能合同、配置变更控制、schedule/error |
| 只读汇总 statement | 不改原票的统一视图 | 不冒充替代税法票或付款成功 | 团队负责原票链接、权限和名称 | Read/model/render、对账和客服 |

未核验通用 `official_list_price`、节省或手续费下降；预算按 billing group/真实生成票计，不只按客服消息。

## 5. 指标计划与可视化学习

测试：同客户不同支付方式、site 有税但不同地址、新激活、同 Zuora group 但 ISS 开、Dynamic Usage、已有草稿、schedule 不一致、配置后 dunning 失败影响。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 正确分票与订阅映射 | `null` | `not_measured` |
| 收款完成、服务影响、P95 | `null` | `not_measured` |
| 通用原生合票费 | 未核验 | 不是 `official_list_price` |
| 分组案例与预算 | 架构示意 | `synthetic` |

`C_billing = 模型/读取 + 分组/财务审核 + 原生计费操作 + 逐票对账 + 收款/服务异常`。生成汇总文档不意味着实际票数减少。

[交互 H5](../reports/2026-12-31-commerce-selection/subscription-invoice-grouping-eligibility/study.html) · [SVG](../reports/2026-12-31-commerce-selection/subscription-invoice-grouping-eligibility/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/subscription-invoice-grouping-eligibility/index.html)。

## 6. 商业上线检查表

- [ ] 澄清 statement 与权威 invoice grouping。
- [ ] 绑定真实 customer/account、payer、finance 批准范围。
- [ ] 核验 Chargebee plan/site/customer/activation 配置。
- [ ] 校验日、币种、收款状态、exact payment method。
- [ ] 保留 tax/address 与 PO-number 分票条件。
- [ ] 不为格式改续费日或付款权。
- [ ] 核 Zuora account、ISS、属性与 charge family。
- [ ] Configurable grouping 先核 EA 资格。
- [ ] 未独立财务批准，不 post/cancel 草稿。
- [ ] 核向未来生效和 Invoice Schedule 一致性。
- [ ] 审 dunning 配置与所有受影响订阅。
- [ ] 真实发票、资金、服务分别对账。

### 官方证据

1. [Chargebee 合票前提、税、激活和 dunning](https://www.chargebee.com/docs/billing/2.0/invoices-credit-notes-and-quotes/consolidated-invoicing)
2. [Chargebee selective plans 与同日分组](https://www.chargebee.com/docs/billing/2.0/kb/billing/can-i-add-multiple-subscriptions-to-a-single-invoice)
3. [Chargebee 新订阅激活例外](https://www.chargebee.com/docs/billing/2.0/kb/billing/i-have-consolidated-invoicing-enabled-but-my-new-subscriptions-are-invoiced-separately-why-is-this-happening)
4. [Zuora ordinary grouping 与 charge-family 限制](https://docs.zuora.com/en/zuora-billing/invoicing/flexible-billing/invoice-grouping/invoice-grouping-overview)
5. [Zuora Configurable Grouping EA/单据与 schedule 限制](https://docs.zuora.com/en/zuora-billing/invoicing/flexible-billing/configurable-invoice-grouping)

AI 辅助综合，未真实测试分组、税、收款或 entitlement；finance 与 billing 负责人须核验部署规则。
