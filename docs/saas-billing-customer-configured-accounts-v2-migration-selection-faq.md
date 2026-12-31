# SaaS 计费身份迁移：acct_ 可以代表客户，但不等于商家权限或一份新订阅

[English](saas-billing-customer-configured-accounts-v2-migration-selection-faq.en.md) · [本班目录](research/2026-12-31-commerce-peer-index.md)

> 核验：2027-01-01 BJT，归2026-12-31夜班。面向企业SaaS续费/客服Agent及ERP客户账本集成。架构 `synthetic`、业务结果 `not_measured`；未开启preview、创建账户、迁移客户或付款。

## 📌 核心选型结论速览

**把客户表示从 Customer 换成 Account，是计费身份与事件契约迁移，不是“把 cus_ 字符串改成 acct_”。** Stripe Accounts v2 的 `customer`、`merchant`、`recipient` 是不同configuration；一个Account可有多个，但ID前缀本身不证明具备哪种能力，更不证明SaaS工作区权限。[S1][S2]

在适用支持范围内，原来使用 `customer` 的集成可用 `customer_account` 引用customer-configured Account；Billing/Payments仍会混用v1端点。响应可同时有 `customer` 与 `customer_account`，不能据此再创建一份客户或订阅。[S1]

**可用性分范围**：官方称Accounts v2对Connect/Global Payouts为GA，对其他Stripe用户为public preview；preview用户需指定preview版本。标准SaaS不能只引用Connect的GA就跳过自身preview与兼容性评审。[S1]

## 🎯 Q&A：Agent看见“新账户”后，怎样避免重复开票与误判客户流失？

### Q1：同一响应里有cus_和acct_，是两个付费主体吗？

不一定。官方兼容响应会同时返回两个格式的引用；迁移适配应保留平台返回的映射，绑定既有业务客户与合同，而非按前缀另开账本，也不能按相同email盲合并不同业务主体。[S1]

建议应用身份键包含支付平台上下文、sandbox/live、业务租户/付款法人、原生对象类型及关联引用。工作区管理员、付费法人、订阅所有者与merchant权限分别核验；`configuration.customer` 不授予代理收单/收款、Connect管理或对任意工作区变更套餐的权利。

### Q2：Account没有subscriptions或invoice_credit_balance，是否代表零订阅、零余额？

不是。Account对象没有subscriptions数组；用Subscriptions API按customer/customer_account查询，并处理分页与status筛选。该列表默认排除已取消订阅；第一页面或默认列表不构成完整历史。[S1][S3]

部分功能仍需将acct_作为 `/v1/customers/{id}` 路径参数，例如cash balance与balance transactions。v2没有对应字段，不等于财务值为0。`defaults.currency`也不适用于customer configuration；不能因看到默认USD就重写现有发票/余额币种。[S1]

另有 **include-dependent null**：部分v2端点对未请求include的属性默认返回null，真实值并非null。是否依赖include取决于**端点**；请求identity或具体configuration以获取所需值，不能把未展开配置当“无资格/已关闭”。[S4]

### Q3：退出preview或收到account.created，能否按普通新客/销户流程处理？

不能。关联现有Customer后，Account.created是Account自身创建时间，不是原客户开始付费时间；映射也非所有属性一一无损，地址验证、税务配置与自定义字段限制需核对。续费挽留的tenure指标应保留真实业务历史，不因迁移把老客当新客。[S1]

开启preview会改变托管Checkout/Dashboard的新客户创建形态，并同步现有Customers；退出不会撤销已经关联的对象。preview还不支持customer cloning、组织内客户/支付方式共享与第三方税务集成。不能让Agent为修一个兼容错误自动切开关或另建Customer重扣。[S1]

事件也要拆开：Accounts v2发thin events，account创建与customer configuration是独立事件；订阅动作仍用既有v1 subscription事件。收到account.closed也不能不查合同、欠款与实际服务权利，就把应用所有商业状态默认终结。[S1][S5]

## 🧭 图解：选迁移路径、分身份、回读账本

[交互式迁移场景](../reports/2026-12-31-commerce-peer/study.html#customer-account-migration) · [文字标识架构 SVG](../reports/2026-12-31-commerce-peer/customer-account-migration/architecture.svg)

```mermaid
flowchart TD
    A["SaaS客户身份方案"] --> B{"现有Customer集成是否受支持且满足需求？"}
    B -->|是，暂不需新configuration| C["保留v1主线；不因新对象名强迁"]
    B -->|确需Account配置| D["核业务范围GA/preview与功能缺口"]
    D --> E{"共享客户/第三方税等不支持项？"}
    E -->|有| F["先解决兼容与合同，不自动开preview"]
    E -->|无，获准试点| G["映射旧引用→混合v1/v2适配→事件/账本验收"]
```

```mermaid
flowchart LR
    U["SaaS租户 / 付款法人 / 用户角色"] --> P["业务控制面：合同与变更权限"]
    P --> M["身份映射：原Customer ↔ customer-configured Account"]
    M --> A["Accounts v2：identity/configuration/include"]
    M --> B["v1 Billing：subscription/invoice/balance paths"]
    A --> E["Thin account事件"]
    B --> S["v1 subscription事件"]
    E --> L["单一商业账本/ERP投影；按原生映射去重"]
    S --> L
    L --> P
```

```mermaid
sequenceDiagram
    participant C as 客服/续费Agent
    participant G as 业务授权服务
    participant A as Stripe Accounts
    participant B as Stripe Billing
    C->>G: 指定业务客户与合同查询/变更提案
    G->>A: 按受支持版本取真实customer配置与include字段
    A-->>G: Account与已确认映射；未取字段非零值
    G->>B: 用正确customer_account/兼容v1路径回读
    B-->>G: 订阅、发票、余额与分页/状态
    G->>G: 对照既有合同与原始客户历史，核执行权限
    G-->>C: 明确结果/缺口；不是自动新建客户或重订阅
    Note over A,B: account事件与subscription事件保持各自契约
```

## 📊 三条实施路径矩阵

| 路径 | 场景 / 生态 | 接入与运维 | 风控 / 兼容边界 | 成本 |
|---|---|---|---|---|
| 继续Customers v1 | 既有SaaS账单/订阅稳定、无迁移必要 | 保留现有ID、事件与合同映射；关注适用支持 | 不因未启用新API而假定必须重建客户；按真实账户和权限 | 既有维护/平台合同，本轮无数字价目 |
| customer-configured Accounts v2 | 获准采用配置模型、且功能缺口已验 | preview/版本、参数映射、include、mixed v1/v2、thin+v1事件 | Account.created不是客户tenure；缺数组/字段不是零；退出不回滚关联 | 工程迁移、双读/对账、税务/权限评审、人工例外 |
| 隔离试点与适配层 | 多租户SaaS分批迁移、ERP需统一业务主键 | 先sandbox，显式映射、回放与账本比对；不混生产开关 | 业务主键不等email或ID前缀；一份合同不双建订阅 | 双轨运维与测试成本单列；不声称天然更便宜 |

`/v2`并不意味着所有Billing功能均有`/v2`替代端点。官方支持同集成混用命名空间；v2的分页、include与幂等语义也不能直接套用v1解析器。[S5]

## 🧪 留存数据、迁移成本与七卡报告

验收应按**同一业务付款方/合同**比较迁移前后订阅数量、余额/币种、发票关联、税务信息、权限与tenure，而不是比较cus_与acct_对象数是否相等。对象增加可能只是表示层关联，不是新增客户/收入。

`C_migration = 身份/参数适配 + 数据/税务核对 + 双事件处理 + 账本比对 + sandbox验证 + 人工例外`。没有官方数字迁移费或生产计量，不写 `official_list_price` 数字。

| 指标 | 状态 / 属性 |
|---|---|
| 留存提升、重复开票率、迁移P95、实际成本 | `not_measured` / JSON `null` |
| customer/account映射与缺失字段规则 | 官方契约；不是已迁移客户数据 |
| 回滚或跨组织支付方式共享 | 不能从对象存在推断；受preview明确限制 |
| 测量数据集 | 本轮无真实/沙盒客户操作 |

[七卡](../reports/2026-12-31-commerce-peer/customer-account-migration/index.html)列出双引用去重、缺subscriptions、未include的null、退出preview未回滚等**待测**情形，不伪造迁移成功率。

**能力雷达**：当前官方页面描述customer-configured Accounts和preview开关的影响；本次未确认首发日期或当日热度。API示例版本日期不是产品首次发布，也不是可替代租户准入验证的证据。

## 🛠️ 上线迁移评审 Checklist

- [ ] 核本业务范围GA/preview，未获准不打开租户开关。
- [ ] 盘点组织客户共享、cloning、第三方税务等不支持项。
- [ ] 绑定业务付款方/合同、支付平台上下文、模式与原生映射，不按email盲合并。
- [ ] 用customer_account/兼容路径，不对cus_/acct_做字符串替换或重复建客户。
- [ ] 区分配置、商家能力、SaaS用户权限与订阅变更批准。
- [ ] include缺失、对象不承载字段、真实null和财务零值分别处理。
- [ ] 按正确过滤/分页回读订阅、发票、余额、币种和税务信息。
- [ ] 保留原客户tenure，Account.created不触发新客优惠或流失重置。
- [ ] thin Account事件与v1 subscription事件共同验收，业务动作去重。
- [ ] 退出preview不当关联回滚；例外迁移须人工计划与账本守恒验证。

### 官方来源

- [S1 · Use Accounts as customers：兼容、映射与preview限制](https://docs.stripe.com/accounts-v2/use-accounts-as-customers)
- [S2 · Account对象与applied_configurations](https://docs.stripe.com/api/v2/core/accounts/object)
- [S3 · Subscriptions list：customer_account、分页与status默认值](https://docs.stripe.com/api/subscriptions/list)
- [S4 · Include-dependent null，按端点决定](https://docs.stripe.com/api-includable-response-values)
- [S5 · API v2命名空间、版本、分页与事件](https://docs.stripe.com/api-v2-overview)

原创 AI 辅助架构研究，不构成真实账户迁移、税务结论或扣款权限。
