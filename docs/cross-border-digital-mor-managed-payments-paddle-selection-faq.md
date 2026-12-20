# 跨境数字产品结账：Stripe Managed Payments vs Paddle 的 MoR 选型 FAQ

**语言**：中文 | [English](cross-border-digital-mor-managed-payments-paddle-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 10  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/mor/index.html)  
**口径**：官方定价 `official_list_price`；算例 `synthetic`；真实成本、转化与付款成功率 `not_measured`。

## ① 📌 核心选型结论速览

**MoR（Merchant of Record）改变交易责任与客户体验，不只是换一个 PSP API。** 数字 SaaS、实体商品、专业实施服务与多商户平台，需要不同接入路径。

- **已在 Stripe、销售符合资格的自动化数字产品**：评估 Managed Payments；它使用支持的 Checkout/Payment Links，并非任意 Payment Intents/Connect 替换。[S1][S2]
- **希望一体化数字产品 billing/checkout 的新项目**：评估 Paddle；核验商户资格、付款方式、交付和企业合同需求，不只比较显眼费率。[S3]
- **实体商品、人工专业服务或 marketplace**：不能因为产品叫“AI SaaS”就默认符合 Managed Payments 的数字产品与直连资格。[S2]
- **Lemon Squeezy**：不作为新的长期接入候选；官方说明已停止新用户/新店注册，并将在 **2027-03-31** 停止处理交易，包括订阅续费。[S4]

**行业能力与迁移追踪**：官方迁移指南列明 **2026-12-02** 推出迁移工具、建议最迟 **2027 年 1 月中旬** 开始；具体商户工具和资格本轮未登录验证。迁移并非只换支付链接：文件交付、许可、联盟营销、客户通知与不支持的付款方式均有差异。[S4][S5]

## ② 🎯 业务方与架构师 Q&A

### Q1：为什么实体零售、咨询套餐和数字 Agent 订阅不能共用一个 MoR 开关？

Managed Payments 支持符合资格的数字产品，但排除实体商品、专业服务与现场活动，且要求商户直售及必要分发权利。[S2] 提供自动化 AI 平台与提供一对一人工咨询不是同一产品类型；买家确认购买本身也不能被误判为“人工履约服务”。

先核验 **商户所在地、客户地区、产品类型、集成方式、付款方式和税务覆盖**。客户能在某国支付，不等于该国商户能注册，更不等于所有当地税务义务已转移。错误分类交商户法务/税务及平台资格审核，不由模型选一个低税代码。

### Q2：用了 MoR，为什么企业仍需要自己的交付、权益与客服架构？

Managed Payments 通过 Link 提供交易层支持，开发者仍负责产品层支持；数字文件/许可交付不是自动随迁移获得。[S1][S5] 支付成功、订阅成立、许可发放与产品可用分别验收。

Link 的收据、账单描述和部分客户管理会改变。企业采购 Agent 若按旧收款主体审批，需按企业政策核验新 MoR 身份与合同范围；这不是声称所有消费者都必须重新签署同样的授权。官方迁移指南说明多数卡订阅可迁移，而 PayPal 和印度发行卡等存在特殊步骤。[S4]

MoR 也可能处理退款或争议。应用应统一回读平台资金状态，避免自己与平台发起重复补偿；不能假设产品客服 Agent 拥有全部退款决策权。

### Q3：3.5% 和 5% + $0.50，为什么不能直接排序？

Managed Payments 是 **add-on fee**：官方标准 3.5% 另加标准支付处理费，订阅还有相应 Billing 成本；计费基数包含适用间接税。[S5][S6] Paddle 公布标准 checkout 费率 5% + $0.50，并说明包含支付、billing、税务及相关服务。[S3]

合格 Lemon Squeezy 迁移商户的 1.5% 是限定到 **2027-12-01** 的促销，仍另加处理费，不是任何新商户的永久价格。[S4] 本次 Stripe 公共定价页面实际重定向日本地区，显示不同的处理费示例；不能把该值当成全球费率。

比较需使用相同交易金额/税基、地区、付款方式、订阅与支持范围，加上交付、人工、退款、争议、FX 和迁移成本。官方标价不等于真实账单。

## ③ 🧭 可视化图解

选择 MoR 之前先核验业务形态与资格。

```mermaid
flowchart TD
    A["跨境数字产品销售"] --> B{"产品和商户符合 MoR 资格?"}
    B -->|未核验或不符合| C["直连 PSP + 自有税务/运营或其他方案"]
    B -->|符合| D{"既有 Lemon Squeezy?"}
    D -->|是| E["资格/付款方式/交付差异与迁移时间"]
    D -->|否| F["Managed Payments vs Paddle 能力与完整 TCO"]
    E --> G["客户/企业批准、权益与资金对账"]
    F --> G
```

MoR 与应用交付保持独立职责。

```mermaid
flowchart LR
    U["买家/企业采购确认"] --> A["商业 Agent 与报价"]
    A --> P["产品、商户与地区资格"]
    P --> M["MoR Checkout"]
    M --> T["支持范围内的税务/交易处理"]
    M --> E["交易/订阅事件"]
    E --> F["自有交付、许可与权益"]
    E --> R["ERP/CRM 与资金回读"]
    F --> C["产品支持"]
    T --> S["MoR 交易支持"]
    S --> R
```

迁移确认与新购付款不是同一动作。

```mermaid
sequenceDiagram
    participant Owner as 商户负责人
    participant Gate as 迁移/购买控制
    participant Legacy as 原平台
    participant MOR as 新 MoR
    participant App as 权益/交付
    Owner->>Gate: 核验资格、合同、客户范围与差异
    Gate->>Legacy: 读取可迁移订阅与映射
    Gate->>MOR: 按官方支持流程准备
    Gate->>App: 验证产品交付与许可映射
    alt 不支持的付款方式或范围
        Gate-->>Owner: 客户行动或替代方案
    else 条件满足且已批准
        Owner->>Gate: 确认指定批次与时间
        Gate->>MOR: 官方迁移/购买流程
        MOR-->>Gate: 真实交易/订阅状态
        Gate->>App: 按已核验事件更新权益
    end
```

## ④ 📊 平台选型决策矩阵

| 方案 | 适用场景 | 接入成本 | 风控与责任边界 | 生态覆盖 | 官方标价 / 成本 |
|---|---|---|---|---|---|
| Stripe Managed Payments | 符合资格的直售数字产品 | Checkout、Billing、交付与资格核验 | Link 交易支持；产品交付/支持仍需自有；非 Connect | 受支持商户地区、客户方式与税务范围 | 标准 add-on 3.5% + 处理/Billing 等，`official_list_price` |
| Paddle | 合格数字产品与订阅 | 产品/价格、checkout 与事件接入 | MoR 与业务交付分工；企业特殊需求需核验 | 合格商户与付款方式；非自动全球资格 | 标准 5% + $0.50/checkout，`official_list_price`；定制另议 |
| Lemon Squeezy 迁移 | 现有存量商户 | 客户通知、映射、交付替换与异常 | 停止交易期限、付款方式差异；非新项目候选 | 官方迁移资格与替代 provider | 合格迁移 MP 促销 1.5% + 处理费，到 2027-12-01 |
| 直连 PSP + 自有税务 | MoR 不适用或需自控合同 | 最高运营责任；税务/支持自建 | 自己承担适用责任与对账；不能把 Tax API 当 MoR | 具体 PSP 与法定主体 | 处理 + 税务 + 争议 + 人工 + 运维，未测 |
| Copilot Studio / Foundry 编排 | 企业购买或销售入口 | 许可、模型、连接器与业务服务 | 不替代商户资格、MoR 合同或付款批准 | 已支持的 ERP/CRM/checkout | 平台 + 模型 + 工具，`not_measured` |

这是商业责任与能力比较，不使用厂商客户案例中的收入提升百分比作为实验结果。

## ⑤ 🧪 成本算例与 7-Card

假设可计费基数为 **$100**，仅计算下列公开费率项：

| 项目 | 计算 | 合成结果 |
|---|---|---:|
| 标准 Managed Payments add-on | 100 × 3.5% | $3.50，另加处理等 |
| 合格迁移促销 add-on | 100 × 1.5% | $1.50，另加处理等 |
| Paddle 标准 checkout 费 | 100 × 5% + 0.50 | $5.50 |

这些不是同地区、同付款方式的最终账单。税基、合同、额外服务与 FX 仍需核验；不把未知处理费写成零，不把 Paddle 已包含的处理项再重复相加。

```text
完整 TCO = 合同规定的交易费用 + 交付/权益 + 人工与运维
          + 退款/争议/FX + 迁移成本
代收税与实际费用分别记账；不同 fee_base 不直接比较
真实总费用或转化无数据：not_measured
```

[七卡](../reports/2026-12-20-commerce-selection/mor/index.html)以封存 `report.json` 区分官方价格、合成金额和未测结果，未执行任何迁移或付款。

## ⑥ 🛠️ 商业上线 Checklist

- [ ] 数字产品、人工服务、实体商品和 marketplace 明确分类。
- [ ] 商户所在地、客户地区、付款方式和税务覆盖分别核验。
- [ ] 确认实际 checkout/订阅/平台集成支持，不泛用 PSP 能力表。
- [ ] 新 MoR 主体、账单描述、合同与企业采购批准已对齐。
- [ ] 交付、许可、联盟营销与通知有替代或明确保留方案。
- [ ] PayPal、印度卡等迁移例外按官方流程处理。
- [ ] 促销资格、期限、税基和附加费用纳入报价。
- [ ] 平台与自有退款/争议操作统一回读，避免重复补偿。
- [ ] 旧/新平台续费与权益切换可核验，不双重收费。
- [ ] 法务、税务、客户支持和运营责任明确，失败样本进入 TCO。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Managed Payments overview / operation](https://docs.stripe.com/payments/managed-payments/how-it-works?locale=en-US)。
- [S2 Managed Payments eligibility](https://docs.stripe.com/payments/managed-payments/eligibility?locale=en-US)。
- [S3 Paddle pricing](https://www.paddle.com/pricing)。
- [S4 Lemon Squeezy migration guide](https://docs.lemonsqueezy.com/migration)。
- [S5 Lemon Squeezy / Managed Payments comparison](https://docs.lemonsqueezy.com/migration/comparison)。
- [S6 Managed Payments pricing](https://stripe.com/managed-payments/pricing)，本次页面重定向日本地区；基准 3.5% 与地区处理费分开。
- [Paddle digital product flow](https://developer.paddle.com/get-started/how-paddle-works/digital-products/)。

检索日期不是公告发布日期。AI 辅助研究，非税务/法律意见、厂商资格认证或实际账单。
