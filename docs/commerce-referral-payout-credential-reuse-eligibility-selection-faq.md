# 会员推荐奖金 Agent：客户存过卡，不等于已有可用收款方式或已获出款批准

[English](commerce-referral-payout-credential-reuse-eligibility-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验：2027-01-01 BJT，归2026-12-31夜班。面向会员推荐奖金、核准服务补偿等独立出款义务。案例 `synthetic`、商业KPI `not_measured`；未开通功能、创建收款人/SetupIntent或发款。本题不是客户ID迁移或通用到账状态指南。

## 📌 核心选型结论速览

**先确认奖金义务，再选资金动作；不要把“退回原交易”“复用收款凭证”“发送一笔新款”合成同一个工具。** Global Payouts credential reuse可把合格PaymentMethod投影成PayoutMethod，但投影异步、默认usage disabled；还须启用方式、核recipient capability active，并独立批准出款。[S1][S2]

当前复用范围为US/EU/UK debit cards及US ACH bank accounts；不包括Apple Pay/Google Pay带来的卡、legacy Card或Source。通用PayoutMethod schema出现某类型，不证明credential-reuse子功能支持它。[S1][S3]

**PayoutIntent创建也未必只是草稿**：文档默认confirmation_method为automatic，可能无需进一步操作即进入pending；需要逐笔人工/策略复核时显式选manual，并在创建前核授权。PayoutIntent API的发送方范围也应按文档核验，不能从“Global”名称推导任意地区可用。[S4]

## 🎯 Q&A：怎样安全地给已付费会员发推荐奖金？

### Q1：已存的付款方式为什么不能直接拿来出款？

收款与付款是不同方向的对象/资格。customer Account需recipient configuration及适用active payout capability；PaymentMethod合格后异步产生关联PayoutMethod，用明确的alternative_reference关联，而非卡尾号/email猜测。出现ID还不代表payments/transfers已eligible。[S1]

复用还受**原收集Stripe账户**范围限制，组织内共享支付方式不把这项资格转移给其他账户。India-based Stripe integration不支持该复用规则；这是发送方Stripe账户country限制，不是简单按收款人所在地判断。[S1]

### Q2：OutboundSetupIntent succeeded后，能回复客户“奖金已到账”吗？

不能。它处理PayoutMethod启用；真实发款是另一项具备来源FinancialAccount、recipient、method、金额/币种、费用/FX与批准的业务动作。资金是否可用、目的地是否合格、最终出款/退回状态都要单独核实。[S1][S4]

原路退款则针对原Charge/PaymentIntent，并只能退至原支付方式。推荐奖金不是原交易退款；失败退款的替代支付也需确认原退款已失败/资金已回，另批新的付款义务，避免双付，不让Agent随便改名为“refund”绕过审批。[S5]

### Q3：客户解绑PaymentMethod后，旧PayoutMethod是否一定立即失效？

专项credential-reuse指南描述解绑会使投影PayoutMethod archived并将usage变为ineligible；但本轮读取的通用PayoutMethod对象说明又称Stripe不会自动archive。[S1][S3] **文档存在范围/描述差异，不能把任何一段当作已实测即时撤销保证。**

应用应在解绑/状态更新时阻止新出款提案，执行前回读当前archived、restricted、对应usage_status与recipient capability，并在获准sandbox验证该版本实际投影行为。已发款是否可取消/退回须另查真实出款，不由“解绑”推导已经撤销资金转移。

## 🧭 图解：选经济义务、启用方式、单独出款

[交互式凭证与出款场景](../reports/2026-12-31-commerce-peer/study.html#payout-credential-reuse) · [文字标识架构 SVG](../reports/2026-12-31-commerce-peer/payout-credential-reuse/architecture.svg)

```mermaid
flowchart TD
    A["向会员付款诉求"] --> B{"经济义务是什么？"}
    B -->|原交易退款| R["原Charge/PaymentIntent退款路径"]
    B -->|已核准奖金/独立补偿| C{"已有可复用合格PaymentMethod？"}
    C -->|是，账户/类型/地区合格| D["异步投影 → OutboundSetupIntent → 当前eligibility"]
    C -->|否| E["独立收款人安全onboarding，不让模型采集凭据"]
    D --> G["recipient active + 资金 + 明确出款批准"]
    E --> G
    G --> P["受控PayoutIntent/适用发款流程 → 结果回读"]
```

```mermaid
flowchart LR
    E["ERP/推荐系统：真实应付奖金"] --> C["控制面：受益人/金额/币种/预算/批准"]
    PM["已收集PaymentMethod"] --> PJ["异步PayoutMethod投影：同收集账户"]
    PJ --> S["方式启用与当前usage/restricted/archived"]
    A["recipient配置与active capability"] --> C
    S --> C
    C --> P["Stripe Global Payouts：明确资金来源/确认策略"]
    P --> L["出款与退回账本"]
    L --> E
```

```mermaid
sequenceDiagram
    participant B as 商业批准方
    participant G as 业务控制面
    participant S as Stripe
    B->>G: 核准具体奖金义务与受益人
    G->>S: 读取合格PaymentMethod关联的PayoutMethod
    S-->>G: 异步投影状态；可能仍disabled/未就绪
    G->>S: 受控启用方式，核实际结果
    S-->>G: SetupIntent结果及当前usage
    G->>S: 核recipient active、资金、地区/币种与最新状态
    G-->>B: 展示具体出款、费用/FX与确认策略
    B->>G: 批准此出款版本
    G->>S: 显式选择manual或已获准自动确认策略
    S-->>G: 原生出款状态；不是Setup成功当到账
```

## 📊 执行路径选型矩阵

| 路径 | 应用 / 接入 | 资格与风控边界 | 成本 / 生态 |
|---|---|---|---|
| Global Payouts credential reuse | 已有受支持PaymentMethod，希望减少重复资料收集 | Account配置、原收集账户、异步投影、方式启用、recipient active全部核验；不覆盖所有卡/钱包 | 出款轨道/FX/核验/状态运维；本轮无数字价目 |
| Stripe-hosted recipient onboarding | 无可复用方式、需要合规安全采集收款信息 | 客户在托管页提供敏感信息；API AccountLink与Dashboard email路线有不同有效期/规则，不能互套 | 更少自建敏感表单，但仍有准入/国家/方式要求 [S2] |
| 原交易Refund | 真正退货/原交易返还，不是推荐奖金 | 绑定原Charge/PaymentIntent、余额与退款状态；不能任选其他卡/账户 | 原收单费不一定退还；退款/失败及例外另对账 [S5] |
| 其他批准的独立付款渠道 | 不满足复用或原渠道条件 | 单独收款人校验、合同/税务/预算批准，不假设共享Stripe标识可跨厂商用 | 合同/费用/资料处理需另核，未知不作免费替代 |

Hosted onboarding和credential reuse都是取得合格目的地的路线，不是资金批准的替代。数字钱包类型出现在schema，不意味着可把Apple Pay付款凭证投影复用。[S1][S3]

## 🧪 奖金转化、资料摩擦与七卡报告

评估复用应测“合格存量方式覆盖率、需要重新onboard比例、有效出款完成率、错误收款人/双付与人工复核”，不能用存卡率或Setup成功率代替。减少表单步骤可能有价值，但本轮未测转化或流失改善。

`C = payout/FX/rail条款 + 目的地与身份核验 + 异步投影/状态处理 + 资金/预算运维 + 人工例外`。应付奖金面额与平台手续费分别记账；仅因复用旧凭证不能推断总成本为零。

| 项目 | 状态 / 属性 |
|---|---|
| 复用覆盖率、出款成功率、P95、留存/推荐提升 | `not_measured` / JSON `null` |
| 支持类型、disabled→eligible与recipient active | 官方流程，非本次运行 |
| 解绑投影与generic archived说明差异 | 显式未解文档范围差异；需版本化验证 |
| 数字 `official_list_price` | 本轮未核验，未造价 |

[七卡](../reports/2026-12-31-commerce-peer/payout-credential-reuse/index.html)列为待测：投影延迟、方式仍disabled、wallet/跨收集账户不符、解绑/限制状态变化，以及create默认automatic的业务边界。无真实账户操作。

**能力雷达**：credential reuse当前页面列最早支持preview版本2026-04-22；这不是已验证首发日。当前示例或schema日期不能证明1月1日当日发布或最高热度，文档冲突保持可见。

## 🛠️ 商业上线评审 Checklist

- [ ] 奖金/补偿经济义务真实获批，不伪装成原交易退款。
- [ ] 核发送方账户、模式、收集账户、客户/recipient与受益人映射。
- [ ] 只用当前支持的PaymentMethod类型，不按schema枚举外推子功能。
- [ ] 异步PayoutMethod有明确关联；方式enabled不等实际资金已发出。
- [ ] recipient capability active且method当前usage、archived、restricted可用。
- [ ] 需要review时先明确manual；create默认automatic不当“纯草稿工具”。
- [ ] 金额、币种、费用/FX、资金来源与批准版本绑定。
- [ ] 解绑/状态变更阻止新动作并回读；不推断已发款被自动撤回。
- [ ] 托管敏感资料采集，凭据不进入模型；API live key按最小权限管理。
- [ ] 出款/退回与原退款分别对账，防止替代支付后原路再成功双付。
- [ ] 在获准sandbox验证专项/通用文档差异，不把未测当保证。

### 官方来源

- [S1 · Credential reuse：类型、投影、启用与解绑](https://docs.stripe.com/global-payouts/credential-reuse)
- [S2 · Recipient creation、capabilities及托管onboarding](https://docs.stripe.com/global-payouts/recipient-creation?dashboard-or-api=api)
- [S3 · PayoutMethod对象；通用archived说明与专项流程有差异](https://docs.stripe.com/api/v2/money-management/payout-methods/object?api-version=preview)
- [S4 · Send money：PayoutIntent范围与automatic/manual](https://docs.stripe.com/global-payouts/send-money)
- [S5 · 原交易退款与目的地限制](https://docs.stripe.com/refunds)

原创 AI 辅助研究，不构成付款批准、资金到账或合规认证。
