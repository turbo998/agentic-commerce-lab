# SaaS 账单平台迁移：不断服务、不双重续费的选型 FAQ

**语言**：中文 | [English](saas-platform-migration-renewal-cutover-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 11  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/subscription-migration/index.html)  
**口径**：官方资料 + `synthetic` SaaS 案例；迁移成功率、留存、费用与时延 `not_measured`。

## ① 📌 核心选型结论速览

**复制客户不等于迁移订阅，旧平台停止计费不等于客户取消。** 迁移 Agent 必须分别管理客户映射、付款方式资格、账单接管和权益连续性。

- **合格 Lemon Squeezy → Managed Payments**：优先官方引导流程，先核验订阅资格与例外，不独立再创建一套会自动扣款的订阅。[S1]
- **不支持的付款方式**：按官方流程安排客户行动；PayPal 订阅不能平移到 Managed Payments，印度发行卡等需要额外授权步骤。[S1][S2]
- **其他 provider / 自建 Billing**：付款数据迁移与订阅数据导入是不同工作；使用获准的安全迁移渠道，不能把卡号或长效令牌放进 Agent 上下文。[S3]
- **权益与交付**：保留已有许可、激活记录和访问能力；账单接管、产品交付与退款/争议规则各自验证。[S4]

**能力追踪**：官方交付指南明确 `subscription_migrated` 事件中的旧订阅 expired 可表示 **旧平台已停止计费，由 Stripe 在下一周期接管**，不是客户取消。[S4] 这是本轮可执行的关键架构发现，不能用统一“expired → 撤销许可”规则。

## ② 🎯 业务方与架构师 Q&A

### Q1：为什么不能导入所有客户后立刻创建新订阅？

客户、价格、周期、付款方式和税务配置要正确映射，且旧平台可能仍在续费。新的订阅创建成功也可能是 incomplete，不能自动授予或撤销权益。[S3][S5]

官方 Lemon 流程给 eligible subscriptions 提供通知和迁移步骤，不是任意 PAN/token 复制。多数卡订阅无需客户重新输入卡信息，但 PayPal、印度发行卡、Cash App Pay 等路径不同。[S1] 不根据客户语言或国籍猜测付款资格。

### Q2：怎样防止迁移当天重复扣款或中断许可？

以原订阅 ID 为迁移账本主关联，保存目标 ID、价格/周期映射、当前计费权威和批次状态。官方工具负责的步骤不与自建程序重复执行；重试先回读原/目标状态，不能以超时创建第二个目标订阅。

用 **已验证的接管证据** 切换计费权威，用 **权益政策与真实事件** 切换产品访问。不要先取消所有旧订阅再等新系统，也不要在未知结果下让两个系统同时续费。保留原许可 key/activation 语义；这些敏感记录经受控存储处理，不传给公共搜索或模型。

### Q3：迁移后旧订阅 expired，为什么不应立即停服务？

该状态的含义取决于事件来源。Lemon 的 `subscription_migrated` expired 语义是旧账单停止；Stripe 接管下一计费周期。[S4] 真正客户取消、退款、争议或产品许可变更，需要按照对应规则处理。

Stripe 的 subscription created、invoice paid、entitlement updated 是不同事件。[S5] 同时保留价格/付款/权益状态；异步事件乱序或重复不能多发许可、邮件或退款。Managed Payments 的付款方式更新也有指定客户 Portal 路径，不能照搬普通 Billing 的所有 API 操作。[S6]

## ③ 🧭 可视化图解

先判断资格与客户行动，再选择迁移路径。

```mermaid
flowchart TD
    A["存量 SaaS 订阅迁移"] --> B{"官方支持迁移?"}
    B -->|是| C["核验付款方式、周期、通知与交付映射"]
    B -->|否| D["替代 provider 或客户新购/授权流程"]
    C --> E{"需要客户行动?"}
    E -->|是| F["安全 Portal/授权交接"]
    E -->|否| G["批准批次与官方迁移"]
    F --> G
    D --> H["避免双计费并保持合法访问"]
    G --> H
```

计费权威与产品权益各有独立账本。

```mermaid
flowchart LR
    S["原客户/订阅/价格记录"] --> M["映射与迁移账本"]
    M --> P["付款资格与客户通知"]
    P --> B["批准批次"]
    B --> O["原 Billing"]
    B --> N["目标 Billing"]
    O --> R["计费接管回读"]
    N --> R
    R --> E["产品权益/许可账本"]
    E --> C["客户访问与支持"]
```

接管事件不等于客户取消。

```mermaid
sequenceDiagram
    participant Gate as 迁移服务
    participant Old as 原 Billing
    participant New as 目标 Billing
    participant Access as 权益服务
    Gate->>Old: 读取原订阅与支持的迁移状态
    Gate->>New: 官方流程或已批准导入
    New-->>Gate: 目标 ID / 待处理状态
    alt 结果未知
        Gate->>Old: 原订阅回读
        Gate->>New: 目标关联回读
        Gate-->>Access: 按已知有效权益保留访问
    else 接管已核验
        Old-->>Gate: subscription_migrated / 停止旧计费
        Gate->>Access: 更新计费来源，不把 expired 当取消
        New-->>Gate: 后续真实账单/权益事件
        Gate->>Access: 按政策处理付款、退款与取消
    end
```

## ④ 📊 迁移路径决策矩阵

| 路径 | 适用场景 | 接入成本 | 风控与连续性边界 | 生态覆盖 | 费用 / API 成本 |
|---|---|---|---|---|---|
| 官方 Lemon → MP | 合格存量商户与订阅 | 资格、通知、映射、交付准备 | 付款方式例外、官方接管事件；不重复自建 | 目标商户/产品/客户资格 | 迁移促销与处理费按合同，非永久通用费率 |
| Stripe Billing API 导入 | 获准的数据与订阅迁移 | 产品/价格/周期、付款数据与税务映射 | 一般 Billing 与 MP 限制不同；状态和付款需回读 | 受支持支付数据导入与 Billing | 处理/Billing/迁移/运维，`not_measured` |
| 客户重新订阅/授权 | 不能自动迁移的群体 | 通知、Portal 与人工支持 | 明确接受，避免旧/新重复计费和权益空档 | 具体付款方式与地区 | 新购、支持与流失成本，未测 |
| 其他 MoR / provider | 不符合目标资格或功能缺口 | 最大；双系统与合同改变 | 明确新责任、可迁移数据与客户行动 | 依目标合同与安全迁移能力 | 交易、迁移、交付、支持完整 TCO |
| Copilot Studio / Foundry | 员工编排与客户解释 | 平台、连接器与业务服务 | 不持有卡数据，不替代批次批准与迁移权威 | 已配置 Billing/CRM/Portal | 平台 + 模型 + 工具，未测 |

公开工具支持不等于本账户可自动迁移所有付款方式。

## ⑤ 🧪 成本与连续性测算、7-Card

```text
迁移完整成本 = 数据/价格映射 + 客户通知/行动 + 双运行
             + 交付/许可替换 + 对账/退款/争议 + 人工与运维
安全接管率 = 无双计费且权益正确的已核验接管 / 合格迁移订阅
通知完成、客户行动、目标创建、计费接管与权益连续分别计量
未知或缺分母：not_measured，不把“客户已复制”算迁移完成
```

按付款方式、合同周期与产品分层试点，保留需要客户行动、失败、重复和人工样本。官方通知窗口是流程要求，不是 API 延迟，也不是所有国家的通用法定规则。

[七卡](../reports/2026-12-20-commerce-selection/subscription-migration/index.html)提供接管与权益的计划验收。未访问商户数据、迁移 Hub 或执行真实订阅操作。

## ⑥ 🛠️ 商业上线 Checklist

- [ ] 客户、订阅、价格与周期映射各自校验。
- [ ] 付款方式例外按官方流程确认，不凭语言推断。
- [ ] 安全付款数据迁移不通过模型或公共搜索。
- [ ] 客户通知与企业/商户批次批准均有记录。
- [ ] 原/目标订阅共用明确迁移关联与稳定操作 ID。
- [ ] 接管前不盲目取消，未知结果不重复创建。
- [ ] expired 的事件语义区分迁移停计费与真实取消。
- [ ] 许可、激活记录与历史购买访问连续。
- [ ] 重复/乱序事件不多发许可、邮件或退款。
- [ ] 原平台关闭前完成历史访问与支持替换，完整 TCO 已评审。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Lemon migration guide](https://docs.lemonsqueezy.com/migration)。
- [S2 Lemon wind-down FAQ](https://docs.lemonsqueezy.com/migration/faq)。
- [S3 Stripe Billing subscription import](https://docs.stripe.com/billing/subscriptions/import-subscriptions?locale=en-US)。
- [S4 Digital fulfillment migration](https://docs.lemonsqueezy.com/migration/digital-fulfillment)。
- [S5 Stripe subscription events](https://docs.stripe.com/billing/subscriptions/webhooks?locale=en-US)。
- [S6 Managed Payments operation constraints](https://docs.stripe.com/payments/managed-payments/how-it-works?locale=en-US)。

AI 辅助研究；具体客户行动、数据迁移授权、合同与地区要求需目标商户核验。
