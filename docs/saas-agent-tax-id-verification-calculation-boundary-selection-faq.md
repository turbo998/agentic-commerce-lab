# SaaS 税务调整 Agent：税额为零，不证明税号已由政府验证

[English](saas-agent-tax-id-verification-calculation-boundary-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/tax-id-verification-calculation-boundary/study.html) · [SVG](../reports/2026-12-31-commerce-selection/tax-id-verification-calculation-boundary/architecture.svg)

> 检索：2027-01-01 BJT；归属 2026-12-31 班次。`synthetic`，未提交税号查询、修改tax settings、重开发票或退款。税额/成功率：`null / not_measured`。

## 1. 执行选型结论

**场景**：企业客户补税号，要求续费按reverse charge处理，并调整已收取的上期税。Agent须拆开**格式、政府验证、姓名地址关联、计税结果、票据修正与资金批准**；reverse charge也不是“所有税务义务消失”。

- **Stripe Billing legacy Customer + Stripe Tax**：AU ABN/EU VAT/GB VAT有政府数据库验证，其他类型仅格式。即便验证结果不同，Stripe Tax仍可按正确格式及适用规则计算reverse charge/zero rate。[1]
- **Chargebee EU VAT**：VIES验证是可配置的；服务不可用的创建/续费路径及按最近验证时间触发的复核，不能概括为“一律失败即停单”或“每次续费都查”。[2]
- **企业控制面**：税务负责人核资格和证据；Agent做差异、状态解释与建议，不自行设tax-exempt、override valid、关验证、void或退钱。

选符合已批准税务政策的原生配置和人工例外，而非把某厂商的verification badge当通用税务裁决。不是客户账户模型迁移或支付方式同意专题。

**日期/资格**：EU官方VIES页标明 **2026-06-18 last checked**；这是资料核查日期，不是新税法。Stripe/Chargebee为当前产品文档，未核验1月1日发布或真实租户设置。Chargebee EU页面含旧法规/税率背景，本次不据其2019税率或旧MOSS叙述提供现行税法指南。[2][3]

## 2. 业务与架构师问答

### Q1：Verified、发票印了税号、自动税算为零分别证明什么？

Stripe明确：税号会出现在invoice上，**无论其有效与否**；政府验证只是税号有效性，不自动匹配customer name/address。ABN也不验证客户字段与GST注册状态是否匹配。其他类型如US EIN仅格式检查，不证明政府有该记录。[1]

验证有pending/verified/unverified/unavailable，异步完成后可发legacy `customer.tax_id.updated`；Stripe不持续随时间自动重验。更重要的是，Stripe Tax文档说按所需格式及适用法律计算reverse/zero，不以政府验证结果为同一门禁。[1]

因此Agent保存三项独立结论：原生verification、身份/适用性证据、实际tax calculation。不从tax=0倒推出政府已验证，也不将unavailable改写为invalid。

EU官方还解释VIES invalid可能是号码不存在、未激活intra-EU交易或注册未完成，数据更新可能延迟；不能自动给客户贴欺诈标签。国家税务机关可确认提供的name/address是否关联某号码，不提供任意号码对应个人资料的查询服务。[3]

### Q2：Chargebee启用VIES后，故障与续费都如何处理？

Detailed EU VAT guide区分：启用VAT validation时做format+VIES，未启用只做format；不能从“存了VAT number”推断已启用政府验证。[2]

VIES不可用时，默认可存号码继续创建subscription；也可由support配置限制创建。对未验证后续检查，文档描述24小时重试。续费若原来valid而服务down，保持valid；原来invalid则转undetermined。续费再验证还受**最近3个月未验证**的条件，不是所有renewals都重新查。[2]

KB概括了新增/更新/续费验证失败会影响invoice tax；部署时需结合上述详细配置、状态与时效，不能把Failure、Undetermined、down当同一种结果。[2][4] 企业额外review应保留原生状态，不伪改厂商validation记录来“修好”renewal。

### Q3：补了税号，就能追溯改票或自动返还上期税？

不能。Stripe的merchant **account tax IDs** 是卖方抬头税号，和buyer customer tax IDs不同；其account税号在invoice finalization后不能增删改，不能拿这个限制泛化成所有客户税号编辑规则。[5]

Chargebee KB给出验证后对错误invoice走void/re-issue的路径；这不是任意已付票据都适用的自动操作。需先核实际票据状态、关联payments/credits、适用税务要求及财务批准，修正票据与退款/资金分配独立保留receipt。[4]

Agent工具只读本merchant entity与customer/invoice的授权最小数据，完整税号留在受控源系统，不进公共查询、卡片或普通日志。客户声称、模型判断、VIES结果、税务负责人的批准、native修正和payment receipt分别保存；不为省税或完成工单绕过验证/审批。

## 3. 三张架构图

```mermaid
flowchart TD
 A[客户补税号要求税务调整] --> B[核商户 客户 国家与原生配置]
 B --> C{格式 政府验证与身份依据明确}
 C -->|未知或冲突| D[税务负责人复核]
 C -->|有依据| E[核适用规则和native计税结果]
 E --> F{当前续费还是历史票据}
 F -->|续费| G[批准当前计税路径]
 F -->|历史| H[财务批准原生票据修正]
 H --> I[退款和资金receipt另核]
```

```mermaid
flowchart LR
 subgraph CP[控制面]
 I[本商户客户身份与隐私范围] --> A[Agent状态差异与建议]
 A --> T[税务与财务批准]
 end
 subgraph DP[数据面]
 S[Stripe格式 验证和Tax计算]
 C[Chargebee配置 VIES状态与时效]
 V[合资格政府或人工核验依据]
 N[Native invoice与credit记录]
 end
 S --> A
 C --> A
 V --> T
 T --> N --> P[独立支付授权与对账]
```

```mermaid
sequenceDiagram
 participant A as 税务调整Agent
 participant B as Billing平台
 participant T as 税务负责人
 participant F as 财务
 A->>B: 只读customer tax状态 配置与invoice
 B-->>A: 原生验证和实际计税分开
 A->>T: 身份/国家/时效差异和未知项
 T-->>A: 适用性复核与批准的处理方案
 A->>F: 当前续费或历史票据的独立申请
 F->>B: 获批后原生操作
 B-->>F: Invoice或credit receipt
 F->>F: 退款和真实资金状态另行核对
```

## 4. 选型矩阵与 TCO

| 路径 | 适合/集成量 | 可靠性/边界 | 权属/生态 | TCO单位 |
|---|---|---|---|---|
| Stripe Billing Customer + Tax | 原生税号/计税分离；中 | 非三类仅format；validity不匹配姓名地址；不持续重验 | Merchant负责客户准确性；税务政策另核 | 许可/服务调用、每case核验、invoice与人工；金额未核 |
| Chargebee EU VAT | 原生可配置VIES和renewal时效；中高 | outage默认继续、历史valid状态、三个月条件；KB不替代细节 | Site配置与税务负责人；不得让Agent改全局policy | 许可、validation异常、renewal/invoice cases与review |
| VIES/国家核验 + 人工 | 号码及所给name/address关联证据；中高 | invalid不总等不存在；数据非实时；不是全自动税务裁决 | 官方机关与商户留存依据，隐私受限 | 核验/复核cases、证据保留、人工时间 |
| 企业Agent控制面 | 多平台状态解释与最小数据流；高 | 不把format/verified/tax0/printed等同 | 企业拥有审批和可信映射；非LLM授权 | 模型、case、readback、税务/财务复核 |

不以选某产品绕过政府核验或降低法定义务。实际plan/region/tax registration、自动税配置与权限另核。`official_list_price=null`；无统一验证时延、退税率或节省数据。

## 5. 验证计划与视觉

[七卡](../reports/2026-12-31-commerce-selection/tax-id-verification-calculation-boundary/index.html) · [学习页](../reports/2026-12-31-commerce-selection/tax-id-verification-calculation-boundary/study.html) · [SVG](../reports/2026-12-31-commerce-selection/tax-id-verification-calculation-boundary/architecture.svg)

合成例覆盖：format合规但政府unknown、号码valid但name/address未核、Stripe tax0但verification pending、Chargebee未启VIES、down时原valid/invalid、最近三月已验证、卖方/买方税号混淆、已付历史票。只核状态与handoff，不发送税号或税务写入。

未来授权试点才测错误等同/缺证据、review时间、原生计税与批准处理差异。当前金额、分子分母、率、时延和节省全为 `null / not_measured`。预算 `volume * (primary + operations)` 不计算税或退款；缺数据不变零，勾选不获税务/退款权限。

## 6. 上线清单与官方证据

- [ ] 核商户/客户、国家、买卖方税号对象与最小数据权限。
- [ ] Format、government verification、name/address、tax结果四项分别保存。
- [ ] 核原生validation开关、outage、历史状态与renewal验证时效，不猜固定失败策略。
- [ ] Invalid/unavailable交合适人工，不自动定欺诈或override valid/tax-exempt。
- [ ] 现行税法由合资格税务人员审；不复用厂商旧税率/MOSS背景作法律依据。
- [ ] 历史invoice/credit、payment allocation与退款独立批准和对账。
- [ ] 不公开完整税号/客户记录、不做真实查询或财务写入；试点另行授权。

官方正文检索日期：2027-01-01 BJT。

1. [Stripe Customer Tax IDs：范围、身份与Tax验证分离](https://docs.stripe.com/billing/customer/tax-ids)
2. [Chargebee EU VAT：配置、outage与三个月验证条件](https://www.chargebee.com/docs/billing/2.0/taxes/eu-vat)
3. [EU官方VIES说明，last checked2026-06-18](https://europa.eu/youreurope/business/finance-and-tax/vat/check-vat-number-vies/index_en.htm)
4. [Chargebee税号更新后仍收税与invoice correction KB](https://www.chargebee.com/docs/billing/2.0/kb/billing/my-customer-is-charged-taxes-on-his-invoice-even-after-the-eu-vat-number-has-been-updated-why-is-this-happening)
5. [Stripe卖方account与买方customer tax IDs、finalization限定](https://docs.stripe.com/tax/invoicing/tax-ids)

AI辅助研究，`synthetic`，`independently_reproduced=false`。非税务/法律意见、真实资格判定或税额/退款验证。
