# SaaS 集团账单 Agent：总部收票，不代表子公司 Checkout 可用总部卡

[English](saas-agent-parent-billing-payment-owner-boundary-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/parent-billing-payment-owner-boundary/study.html) · [SVG](../reports/2026-12-31-commerce-selection/parent-billing-payment-owner-boundary/architecture.svg)

> 检索：2027-01-01 BJT；归属 2026-12-31 班次。`synthetic`，未关联客户、转移订阅、开票或扣款。结果/KPI：`null / not_measured`。

## 1. 执行选型结论

**场景**：客户希望“子公司继续用服务，总部统一收票付款”。Agent 必须先分清 **subscription customer、invoice owner、payment owner、商户 business entity**；这不是改一个 company name。

- **Chargebee Account Hierarchy / API v2**：客户关系、开票与付款责任可分；但 invoice owner 一旦是 ancestor，payment owner 必须是同一 owner，且 link 的双方须在同一 business entity。[1][2]
- **Zuora**：Owner Transfer 可改 subscription owner、invoice owner 或两者；Orders 与 Subscribe and Amend 是不同路径，功能与层级/币种/权限前提要分别核验。[3][4][5]
- **Chargebee Customer Transfer across business entities** 是商户实体迁移，不是“总部代付”的同义词；有订阅克隆、未决交易等独立条件，不为省步骤误调用。[6]

选原生 owner 模型与**受批准的付款路径**，保留服务使用主体；不把集团域名当公司授权，不取消所有子订阅，也不把企业重组当一笔跨系统原子交易。

**资格/日期**：Chargebee hierarchy 仅 select plans，需联系支持启用；Zuora 需实际启用对应功能。未核验1月1日新发布或普遍可用的统一迁移 API；检索日期不是发布日期。

## 2. 业务与架构师问答

### Q1：总部、子公司、付款人与门户权限怎么映射？

Chargebee API 的 child/parent 必须属同一 business entity；invoice owner 是 child 或其 ancestor。若 child 收票，付款人可为 child 或 ancestor；若 ancestor 收票，付款人须是该 invoice owner。[2] 不允许任意“甲收票、另一个总部乙付款”的模型。

`parent_account_access` 中“parent”通常指 **payment_owner_id**，若它等于 child 才指 parent_id；不能单看字段名推断数据可见性。Hierarchy 是 merchant-level setting，客户不能直接改关系；Full/Limited/No access 对子订阅编辑、发票下载与邮件都有影响。[1][2]

Agent 只读被授权客户与商户实体的数据，输出 owner/access 变更差异；商户操作员凭业务授权批准写入。企业父子关系不是员工/应用 RBAC 的自动替代，也不是跨法律主体合同转让。

### Q2：设置 parent payment owner 后，所有结账和失败回退都自动安全？

不是。Chargebee 文档的 **Checkout 专节**明确：child 不能在 Chargebee Checkout 用 parent payment method；child 在 Checkout 新购时须提供自己的付款信息，形成 subscription override。[1] 一般 feature overview 不能覆盖这个 surface-specific 限制。

在既有已建立付款关系的处理路径，parent 为付款人时用 parent 的方式，失败用 parent backup，**不会因为 child 有卡就自动扣 child**；parent 无 payment method 则付款失败。[1] Agent 不擅自回退到员工或子公司卡，不通过收集明文卡绕过限制。

API 还区分 invoice owner's `auto_collection` 与 payment owner's payment source，交易记到 payment owner。[2] Zuora 文档则说 parent 卡只付 parent invoices，不是所有 child invoices；其重建 payment method 的建议也不是应用可任意复制卡数据的授权。[3]

因此实际 checkout/renewal/collection surface、owner、subscription override 与自动收款设置都要预览和批准；付款收据另核，不以关系建立成功代替收款。

### Q3：关联改完，旧票、税、收入与 Xero 都跟着变吗？

Chargebee **既有发票包括 pending** 保留创建时的地址、notes、line tax-exemption reason；改客户地址/关系不自动改这些字段。专用 invoice address 操作是另一项需批准的变更，pending 重算也有保留/清除与税重算语义。[1]

Chargebee→Xero **child 收票、parent 付款** 时只同步 invoices/adjustable credit notes，不同步 payments/refunds/refundable credit notes，Xero 可保持 **Payment Due**。[7] 不据此再次催扣；应核原收款与该原生映射，另经财务对账处理。

Zuora Subscribe and Amend 的 owner-transfer 文档还明确相关 revenue schedules，包括转移后创建的，继续显示 original customer account；新 owner 要查 subscription/invoice 数据。[3] 不能把该限定推广到未验证的全部 Zuora Revenue/Orders 配置，也不能假设 owner 变化自动重写会计历史。

总部收票也不保证只一张合并票，仍有原生 consolidation 条件；本专题不是发票分组重测。Receipt 保留 native owner 状态、未来账单、实际付款与会计投影四种证据。

## 3. 三张架构图

```mermaid
flowchart TD
 A[总部统一收票付款请求] --> B{客户付款层级还是商户实体迁移}
 B -->|商户实体迁移| C[独立迁移评估和批准]
 B -->|客户层级| D{原生owner组合和surface可用}
 D -->|不支持或未知| E[澄清或原生人工处理]
 D -->|支持| F[批准关系与access变更]
 F --> G[核invoice owner与真实付款]
 G --> H[核旧票和会计映射差异]
```

```mermaid
flowchart LR
 subgraph CP[控制面]
 R[客户授权与商户实体范围] --> O[订阅 收票 付款 三类owner]
 O --> H[人工审批access与付款路径]
 end
 subgraph DP[数据面]
 C[Chargebee hierarchy APIv2]
 Z[Zuora已启用的Owner Transfer路径]
 B[未来invoice和支付交易]
 X[Xero或收入投影]
 end
 H --> C --> B
 H --> Z --> B
 B --> X
 X --> Q[只读对账 不重复扣款]
```

```mermaid
sequenceDiagram
 participant A as 集团账单Agent
 participant O as 授权商户操作员
 participant B as 原生billing平台
 participant F as 财务
 A->>B: 读实体 客户层级 owners 和surface
 B-->>A: 当前关系及限制
 A->>O: Owner与access差异及付款路径
 O->>B: 批准后执行受支持变更
 B-->>A: 原生关系或order receipt
 A->>B: 核后续invoice和实际payment
 A->>F: 旧票保留与会计投影差异
 F-->>A: 对账结论而非再扣child卡
```

## 4. 平台路径与 TCO

| 路径 | 适合/集成量 | 可靠性风险 | 生态/所有权 | TCO单位 |
|---|---|---|---|---|
| Chargebee hierarchy v2 | 同商户实体下客户集中付款；中 | Checkout override、付款回退、access语义；旧票不重写 | 商户配置；客户关系与门户权限分审 | 许可、每relationship case、验证/人工分钟；金额未核 |
| Zuora Subscribe and Amend | 已用该surface的owner变更；中高 | 同币种；父卡不付任意子票；相关revenue归属限定 | feature开关；SOAP字段有版本要求 | 许可、amendment、bill run、会计核验 |
| Zuora Orders | 已启用Orders的同类业务；中高 | Customer Hierarchy/Owner Transfer/权限前提；不照抄SOAP | 实际Orders或Harmonization；商户审批 | 许可、order action、bill run、测试与运营 |
| Chargebee MBE transfer | 真正商户business entity迁移；高 | 不是parent-payment替代，克隆/未决交易单独审 | 商户实体迁移团队与支付/税务批准 | 迁移case、billing周期、支付/会计核验 |

Xero sync 兼容性可能改变自动化边界，不靠“连接器已安装”推定完成。所有具体 plan/region/merchant/gateway 资格上线前核；没有核实统一价格，`official_list_price=null`。不能把潜在少开票/少催收成本当已实现节省。

## 5. 验证计划与视觉

[七卡](../reports/2026-12-31-commerce-selection/parent-billing-payment-owner-boundary/index.html) · [学习页](../reports/2026-12-31-commerce-selection/parent-billing-payment-owner-boundary/study.html) · [SVG](../reports/2026-12-31-commerce-selection/parent-billing-payment-owner-boundary/architecture.svg)

合成用例：同实体与跨实体、child收票parent付款、ancestor收票却选另一付款人、Checkout新购override、parent失败而child有卡、旧pending票地址不变、Xero预期Payment Due、Zuora两种surface。只核路由与证据，不实际关联、授权支付或迁移。

未来授权试点才测 owner误配、未授权可见性、误催扣、账单投影差异、review时间。当前数据/分母、成功率、时延和节省全为 `null / not_measured`。学习页预算公式 `volume * (primary + operations)` 只是合成规划，不计算税或开票/付款金额；空值不变零，勾选不授予写入权限。

## 6. 上线清单与官方证据

- [ ] 澄清“实体”指客户组织还是商户business entity；查授权与币种。
- [ ] 明确 subscription/invoice/payment owner、access与实际surface。
- [ ] 核 plan/feature、same-entity与原生组合；不擅改site级策略消除阻断。
- [ ] 人工批准关系与门户数据权限；不凭域名自动合并或取消子订阅。
- [ ] 验证 Checkout override 与parent-only fallback；不收集明文卡或越权换付款人。
- [ ] 旧票、未来票、真实payment、会计投影分核；不按Xero Payment Due重复扣款。
- [ ] MBE迁移、税票修正、付款与会计入账都保持独立批准和收据。

官方正文检索日期：2027-01-01 BJT。

1. [Chargebee Account Hierarchy，含Checkout/现存发票限制](https://www.chargebee.com/docs/billing/2.0/customers/account-hierarchy)
2. [Chargebee API v2 Link customer：owner组合与业务实体](https://apidocs.chargebee.com/docs/api/customers/link-a-customer)
3. [Zuora Subscribe and Amend：owner、支付与revenue限制](https://docs.zuora.com/en/zuora-billing/subscriptions-and-orders/subscribe-and-amend/amend-subscriptions/change-owners-of-subscriptions)
4. [Zuora Orders ownership tutorial](https://docs.zuora.com/en/zuora-billing/subscriptions-and-orders/orders/order-actions-tutorials/owners-of-subscriptions-changes)
5. [Zuora Orders parent-account prerequisites](https://docs.zuora.com/en/zuora-billing/subscriptions-and-orders/orders/order-actions-tutorials/owners-of-subscriptions-changes/create-consolidated-invoices-for-parent-accounts/prerequisites-for-creating-a-consolidated-invoice)
6. [Chargebee MBE customer-transfer FAQ：不同业务操作](https://www.chargebee.com/docs/billing/2.0/multi-business-entity/mbe-customer-transfer-faq)
7. [Chargebee Xero hierarchy sync matrix](https://www.chargebee.com/docs/billing/2.0/integrations/xero-mapping#account-hierarchy-and-xero-sync)

AI辅助研究；`synthetic`，`independently_reproduced=false`。非真实账单/支付验证、税务或会计意见。
